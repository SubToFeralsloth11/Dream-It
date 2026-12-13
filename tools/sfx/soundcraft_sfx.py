#!/usr/bin/env python3
"""Builds Dream It's sound effects in SoundCraft and writes them to assets/sfx/.

Every sound is its own SoundCraft session. Layers are physically modelled sources rendered here
with numpy/scipy (modal resonators for struck metal, wood, glass and plastic, stick-slip friction
for creaks, additive motors and engines, filtered noise for whooshes, hiss, fire and wind)
imported as audio clips, each with SoundCraft inserts (EQ, saturator, compressor, ...), and every
sound goes through a bus that ends in a reverb voiced for where it plays (the garage workshop, the
zero-g blue haze, the open desert test site, or close to the player).

The 32-bit float bounce is finished here: DC removed, tail trimmed with a short fade, folded to
mono for positional sounds, peak-normalised to -1 dBFS and written as 48 kHz 16-bit PCM (TPDF
dithered). Takes of the same sound are loudness-matched. Loops carry a `smpl` chunk.

Loop sources (names starting `loop_`) are built exactly periodic (whole cycles per period, noise
and grain layers tiled), rendered three periods long, and the middle period is kept with a
crossfade into the next, so the seam is clean even through the reverb.

Framework (DSP helpers, SoundCraft client, offline renderer, finishing) is shared with
~/Code/ballistic/tools/sfx/soundcraft_sfx.py; the recipes below are Dream It's.

Usage (SoundCraft running with its control server, unless --offline):
    /Applications/SoundCraft.app/Contents/MacOS/SoundCraft --no-audio --control 47123
    python3 tools/sfx/soundcraft_sfx.py [--port 47123] [--only name ...] [--report DIR]
    python3 tools/sfx/soundcraft_sfx.py --offline     # numpy stand-ins for SoundCraft's effects

Needs numpy and scipy (ffmpeg for --report). assets/sfx/README.md lists the files.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "assets" / "sfx"
WORK_DIR = Path(tempfile.gettempdir()) / "dream_it_sfx"
SR = 48000
PEAK_DBFS = -1.0

# EQ 1-Band filter types.
PEAK, LOW_SHELF, HIGH_SHELF, HIGH_PASS, LOW_PASS, NOTCH, BAND_PASS = range(7)


def at(seconds: float) -> dict:
	return {"seconds": round(seconds, 6)}


# --- SoundCraft effect shorthands: (plugin id, params) --------------------------------------------

def eq(kind: int, freq: float, q: float = 0.707, gain: float = 0.0) -> tuple:
	return ("eq_1band", {"type": kind, "freq": freq, "q": q, "gain": gain})


def hp(freq: float, q: float = 0.707) -> tuple:
	return eq(HIGH_PASS, freq, q)


def lp(freq: float, q: float = 0.707) -> tuple:
	return eq(LOW_PASS, freq, q)


def sat(drive: float, tone: float = 20000.0, mix: float = 100.0) -> tuple:
	return ("saturator", {"drive": drive, "tone": tone, "mix": mix})


def comp(threshold: float = -18.0, ratio: float = 4.0, attack: float = 1.0, release: float = 80.0,
		makeup: float = 0.0) -> tuple:
	return ("compressor", {"threshold": threshold, "ratio": ratio, "attack": attack,
		"release": release, "makeup": makeup})


def room(mix: float, decay: float = 0.8, size: float = 40.0, damping: float = 6000.0,
		pre_delay: float = 5.0, low_cut: float = 20.0) -> tuple:
	return ("room_reverb", {"mix": mix, "decay": decay, "size": size, "damping": damping,
		"pre_delay": pre_delay, "low_cut": low_cut})


def plate(mix: float, decay: float = 1.5, damping: float = 8000.0, pre_delay: float = 10.0) -> tuple:
	return ("plate_reverb", {"mix": mix, "decay": decay, "damping": damping, "pre_delay": pre_delay})


def delay(ms: float, feedback: float, mix: float, lpf: float = 6000.0) -> tuple:
	return ("mod_delay", {"time": ms, "feedback": feedback, "mix": mix, "lpf": lpf})


# --- numpy sources --------------------------------------------------------------------------------

def nsamp(dur: float) -> int:
	return max(1, int(round(dur * SR)))


def tvec(dur: float) -> np.ndarray:
	return np.arange(nsamp(dur)) / SR


def colored(n: int, rng: np.random.Generator, slope: float = 0.0, lo: float = 0.0,
		hi: float = SR / 2) -> np.ndarray:
	"""Gaussian noise with power ∝ f^slope (0 white, -1 pink, -2 brown), band-limited to lo..hi.
	Shaped in the FFT, so it repeats exactly every n samples (seamless for loops)."""
	spec = rng.standard_normal(n // 2 + 1) + 1j * rng.standard_normal(n // 2 + 1)
	f = np.fft.rfftfreq(n, 1 / SR)
	f[0] = f[1] if n > 1 else 1.0
	spec *= f ** (slope / 2)
	spec[(f < lo) | (f > hi)] = 0
	spec[0] = 0
	x = np.fft.irfft(spec, n)
	return x / (np.std(x) or 1.0)


def smooth(n: int, rng: np.random.Generator, rate: float) -> np.ndarray:
	"""Smooth random wobble (about `rate` Hz), zero mean, unit-ish deviation."""
	k = max(4, int(n * rate / SR) + 4)
	pts = rng.standard_normal(k)
	x = np.interp(np.linspace(0, k - 1, n), np.arange(k), pts)
	return x - x.mean()


def butter_f(x: np.ndarray, kind: str, freq, order: int = 2) -> np.ndarray:
	return sosfilt(butter(order, freq, kind, fs=SR, output="sos"), x)


def band(x: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
	return butter_f(x, "bandpass", [lo, hi], order)


def rbj(kind: str, f: float, q: float, gain_db: float = 0.0) -> tuple:
	"""RBJ cookbook biquad coefficients (b, a)."""
	w = 2 * math.pi * min(max(f, 10.0), SR * 0.45) / SR
	cw, sw = math.cos(w), math.sin(w)
	al = sw / (2 * q)
	A = 10 ** (gain_db / 40)
	if kind == "lowpass":
		b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]
		a = [1 + al, -2 * cw, 1 - al]
	elif kind == "highpass":
		b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
		a = [1 + al, -2 * cw, 1 - al]
	elif kind == "bandpass":
		b = [al, 0.0, -al]
		a = [1 + al, -2 * cw, 1 - al]
	else:  # peak
		b = [1 + al * A, -2 * cw, 1 - al * A]
		a = [1 + al / A, -2 * cw, 1 - al / A]
	return np.array(b) / a[0], np.array(a) / a[0]


def biquad(x: np.ndarray, kind: str, f: float, q: float, gain_db: float = 0.0) -> np.ndarray:
	b, a = rbj(kind, f, q, gain_db)
	return lfilter(b, a, x)


def tv_filter(x: np.ndarray, kind: str, fcurve, q: float, block: int = 32) -> np.ndarray:
	"""A biquad whose frequency follows `fcurve` (per sample), updated every `block` samples."""
	fcurve = np.broadcast_to(np.asarray(fcurve, float), x.shape)
	y = np.empty_like(x)
	zi = np.zeros(2)
	for i in range(0, len(x), block):
		b, a = rbj(kind, float(fcurve[i]), q)
		y[i:i + block], zi = lfilter(b, a, x[i:i + block], zi=zi)
	return y


def env_ar(n: int, attack: float, release: float, hold_to: float | None = None) -> np.ndarray:
	"""Linear attack, flat, raised-cosine release ending at `hold_to` s (default: the end)."""
	t = np.arange(n) / SR
	end = n / SR if hold_to is None else hold_to
	e = np.clip(t / max(attack, 1e-5), 0, 1)
	r = np.clip((end - t) / max(release, 1e-5), 0, 1)
	return e * (0.5 - 0.5 * np.cos(np.pi * r))


def decay(n: int, tau: float, attack: float = 0.0005) -> np.ndarray:
	t = np.arange(n) / SR
	return np.clip(t / attack, 0, 1) * np.exp(-t / tau)


def thump(f_start: float, f_end: float, tau: float, dur: float) -> np.ndarray:
	"""A low impact body: a sine falling quickly from f_start to f_end, decaying with tau."""
	t = tvec(dur)
	f = f_end + (f_start - f_end) * np.exp(-t / (tau * 0.6))
	return np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(len(t), tau, 0.0008)


def burst(dur: float, tau: float, lo: float, hi: float, rng: np.random.Generator,
		slope: float = 0.0) -> np.ndarray:
	"""A short band-passed noise transient (contact, slap, click)."""
	n = nsamp(dur)
	return band(colored(n, rng, slope), lo, min(hi, SR * 0.45)) * decay(n, tau, 0.0002)


def knock(dur: float, tau: float, cutoff: float, rng: np.random.Generator,
		f0: float | None = None) -> np.ndarray:
	"""A dull, non-tonal impact body (a floor or a torso taking a hit): low-passed pink noise
	(nothing below 35 Hz) with a fast decay and its energy front-loaded into the first few ms,
	optionally with a little falling sine for weight."""
	n = nsamp(dur)
	t = np.arange(n) / SR
	x = band(colored(n, rng, -1), 35, cutoff)
	x = x / np.std(x) * decay(n, tau, 0.001) * (1 + 2 * np.exp(-t / 0.006))
	x /= np.max(np.abs(x)) or 1.0
	if f0:
		x += thump(f0, f0 * 0.65, tau * 0.8, dur) * 0.8
	return x


def modal(dur: float, partials, rng: np.random.Generator) -> np.ndarray:
	"""Struck resonator: partials = [(freq, amp, t60 seconds), ...]."""
	t = tvec(dur)
	out = np.zeros_like(t)
	for f, a, t60 in partials:
		if f < SR * 0.45:
			out += a * np.exp(-6.91 * t / t60) * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi))
	return out * np.clip(t / 0.0003, 0, 1)


def additive_saw(phase: np.ndarray, f_top: float, f0: float) -> np.ndarray:
	"""Band-limited sawtooth from a phase in cycles (harmonics below f_top)."""
	out = np.zeros_like(phase)
	for k in range(1, max(2, int(f_top / f0)) + 1):
		out += np.sin(2 * np.pi * k * phase) / k
	return out


def square(f: float, t: np.ndarray, f_top: float = 16000.0) -> np.ndarray:
	out = np.zeros_like(t)
	for k in range(1, int(f_top / f) + 1, 2):
		out += np.sin(2 * np.pi * k * f * t) / k
	return out


def place(dur: float, events) -> np.ndarray:
	"""Mixes [(signal, start s, gain), ...] into one buffer `dur` long."""
	out = np.zeros(nsamp(dur))
	for x, start, gain in events:
		i = nsamp(start) if start > 0 else 0
		m = min(len(x), len(out) - i)
		if m > 0:
			out[i:i + m] += x[:m] * gain
	return out


def mix(*parts) -> np.ndarray:
	"""Sums (signal, gain) pairs that all start at 0; the result is as long as the longest."""
	out = np.zeros(max(len(x) for x, _ in parts))
	for x, gain in parts:
		out[:len(x)] += x * gain
	return out


def crackle(dur: float, rng: np.random.Generator, rate0: float, rate1: float, lo: float, hi: float,
		size: float = 1.0) -> np.ndarray:
	"""Granular cracking (shell, cartilage, arcing): grains at a rate falling from rate0 to rate1."""
	n = nsamp(dur)
	out = np.zeros(n)
	t = 0.0
	while t < dur:
		rate = rate0 + (rate1 - rate0) * t / dur
		t += rng.exponential(1 / rate)
		if t >= dur:
			break
		m = int(rng.uniform(0.0003, 0.003) * size * SR) + 8
		g = rng.standard_normal(m) * np.exp(-np.arange(m) / (m * 0.25))
		g = biquad(g, "bandpass", rng.uniform(lo, hi), rng.uniform(1.5, 5))
		i = int(t * SR)
		k = min(m, n - i)
		out[i:i + k] += g[:k] * rng.lognormal(0, 0.6) * (1 - 0.6 * t / dur)
	return out


def fft_band(x: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
	"""Circular Butterworth-shaped band-pass applied in the FFT (keeps a periodic loop source
	periodic, with natural roll-offs instead of brick walls)."""
	spec = np.fft.rfft(x)
	f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1e-3)
	spec *= 1 / np.sqrt((1 + (lo / f) ** (2 * order)) * (1 + (f / hi) ** (2 * order)))
	return np.fft.irfft(spec, len(x))


def lfo(t: np.ndarray, period: float, cycles: int, rng: np.random.Generator) -> np.ndarray:
	"""A sine LFO that completes `cycles` whole cycles per loop `period` (loop-safe)."""
	return np.sin(2 * np.pi * cycles * t / period + rng.uniform(0, 6.3))


# --- WAV I/O ---------------------------------------------------------------------------------------

def write_wav24(path: Path, x: np.ndarray) -> None:
	x = np.atleast_2d(np.asarray(x, float).T).T
	d = (np.clip(x, -1, 1) * 8388607).astype("<i4")
	raw = np.frombuffer(d.tobytes(), np.uint8).reshape(-1, 4)[:, :3].tobytes()
	with wave.open(str(path), "wb") as w:
		w.setnchannels(x.shape[1])
		w.setsampwidth(3)
		w.setframerate(SR)
		w.writeframes(raw)


def read_wav(path: Path) -> np.ndarray:
	"""Frames x channels float array from a 16/24-bit PCM or 32-bit float WAV (plain or
	WAVE_FORMAT_EXTENSIBLE, which SoundCraft writes)."""
	blob = path.read_bytes()
	pos, fmt, data = 12, None, None
	while pos + 8 <= len(blob):
		cid, size = blob[pos:pos + 4], struct.unpack("<I", blob[pos + 4:pos + 8])[0]
		body = blob[pos + 8:pos + 8 + size]
		if cid == b"fmt ":
			fmt = struct.unpack("<HHIIHH", body[:16])
			if fmt[0] == 0xFFFE:
				fmt = (struct.unpack("<H", body[24:26])[0],) + fmt[1:]
		elif cid == b"data":
			data = body
		pos += 8 + size + (size & 1)
	tag, ch, _, _, _, bits = fmt
	if tag == 3:
		x = np.frombuffer(data, "<f4").astype(float)
	elif bits == 16:
		x = np.frombuffer(data, "<i2").astype(float) / 32768
	else:
		b = np.frombuffer(data, np.uint8).reshape(-1, 3)
		x = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8)
			| (b[:, 2].astype(np.int8).astype(np.int32) << 16)) / 8388608
	return x.reshape(-1, ch)


def write_wav16(path: Path, x: np.ndarray, rng: np.random.Generator, loop: bool = False) -> None:
	"""16-bit PCM with TPDF dither; loops get a `smpl` chunk (forward loop over the whole file)."""
	x = np.atleast_2d(np.asarray(x, float).T).T
	frames, ch = x.shape
	tpdf = (rng.random(x.shape) - rng.random(x.shape))
	pcm = np.clip(np.round(x * 32767 + tpdf), -32768, 32767).astype("<i2").tobytes()
	fmt = struct.pack("<HHIIHH", 1, ch, SR, SR * ch * 2, ch * 2, 16)
	chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
	chunks += b"data" + struct.pack("<I", len(pcm)) + pcm + (b"\0" if len(pcm) % 2 else b"")
	if loop:
		smpl = struct.pack("<9I", 0, 0, round(1e9 / SR), 60, 0, 0, 0, 1, 0)
		smpl += struct.pack("<6I", 0, 0, 0, frames - 1, 0, 0)
		chunks += b"smpl" + struct.pack("<I", len(smpl)) + smpl
	path.write_bytes(b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks)


# --- SoundCraft session -----------------------------------------------------------------------

class SoundCraft:
	"""JSON-lines client for SoundCraft's control server."""

	def __init__(self, port: int) -> None:
		self._sock = socket.create_connection(("127.0.0.1", port))
		self._sock.settimeout(60)
		self._io = self._sock.makefile("rwb")
		self._id = 0

	def call(self, method: str, params: dict | None = None):
		self._id += 1
		request = {"id": self._id, "method": method, "params": params or {}}
		self._io.write((json.dumps(request) + "\n").encode())
		self._io.flush()
		line = self._io.readline()
		if not line:
			raise RuntimeError("SoundCraft closed the control connection")
		reply = json.loads(line)
		if not reply.get("ok"):
			raise RuntimeError(f"{method} {json.dumps(params)[:300]}: {reply.get('error')}")
		return reply.get("result")

	def run(self, command: str, **params):
		return self.call("engine.execute", {"command": command, "params": params})


class Sound:
	"""One sound: a fresh SoundCraft session that layers are added to."""

	def __init__(self, sc: SoundCraft, name: str, length: float) -> None:
		self.sc = sc
		self.name = name
		self.length = length
		self.work = WORK_DIR / name
		self.work.mkdir(parents=True, exist_ok=True)
		self._count = 0
		sc.run("session.new", name=name, sample_rate=SR)
		self._bus = sc.run("track.new", kind="master", name="Bus")["tracks"][0]
		self._bus_slots = 0

	def _setup(self, track: int, label: str, fx, db: float, pan: float) -> None:
		self._count += 1
		self.sc.run("track.rename", track=track, name=f"{label} {self._count}")
		for slot, (plugin, params) in enumerate(fx):
			self.sc.run("mix.insert", track=track, slot=slot, plugin=plugin, params=params)
		self.sc.run("mix.volume", tracks=[track], db=db)
		if pan:
			self.sc.run("mix.pan", tracks=[track], pan=pan)

	def layer(self, x: np.ndarray, start: float = 0.0, *, db: float = 0.0, fx=(), pan: float = 0.0,
			label: str = "Layer") -> None:
		"""A numpy source imported as a clip at `start`. Every layer is written at -6 dBFS peak
		(so `db` is its level in the mix) and its last 5 ms are faded so a cut tail can't click."""
		x = np.array(x, float)
		peak = np.max(np.abs(x))
		if not np.isfinite(peak) or peak == 0:
			raise ValueError(f"{self.name}: silent or invalid layer {label}")
		fade = min(nsamp(0.005), len(x))
		x[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))
		path = self.work / f"{label.lower().replace(' ', '_')}_{self._count + 1}.wav"
		write_wav24(path, x / peak * 0.5)
		track = self.sc.run("file.import_audio", path=str(path), at=at(start))["imported"][0]["track"]
		self._setup(track, label, fx, db, pan)

	def bus(self, *fx) -> None:
		"""Effects on the bus every layer plays through."""
		for plugin, params in fx:
			self.sc.run("mix.insert", track=self._bus, slot=self._bus_slots, plugin=plugin, params=params)
			self._bus_slots += 1

	def bounce(self, session: Path | None) -> np.ndarray:
		"""Bounces the mix as 32-bit float (no clipping, not normalised); returns frames x 2."""
		raw = self.work / "bounce.wav"
		self.sc.run("file.bounce_mix", path=str(raw), format="wav", bit_depth="32f", start=0,
			end=at(self.length), normalize=False, dither=False)
		if session:
			session.parent.mkdir(parents=True, exist_ok=True)
			self.sc.run("session.save_as", path=str(session), replace=True)
		self.sc.run("session.close")
		return read_wav(raw)


# --- Recipes ---------------------------------------------------------------------------------------
# recipe(s, take, rng): take counts from 0; rng is a numpy Generator seeded per take.
# RECIPES: name -> dict(length, takes, mono, period). `period` marks a seamless loop.

RECIPES: dict = {}


def sfx(name: str, length: float = 0.0, *, takes: int = 1, mono: bool = True,
		period: float | None = None):
	def register(fn):
		RECIPES[name] = {"length": length if period is None else period * 3, "takes": takes,
			"mono": mono, "period": period, "fn": fn}
		return fn
	return register


# --- Venues ---------------------------------------------------------------------------------------

def garage(mix: float = 12.0, decay: float = 0.9) -> tuple:
	"""The garage workshop: concrete floor, drywall, steel shelving and clutter. Short and boxy."""
	return room(mix, decay, 45, 6500, 8, 100)


def desert(mix: float = 3.0) -> tuple:
	"""The desert test site: open air, only a faint ground reflection."""
	return room(mix, 0.3, 25, 5000, 4, 160)


def haze(mix: float = 24.0, decay: float = 2.4) -> tuple:
	"""Zero-g building inside the blue haze: a soft, wide shimmer."""
	return plate(mix, decay, 6500, 25)


def close(mix: float = 6.0) -> tuple:
	"""Right at the player (their own body and hands)."""
	return room(mix, 0.5, 28, 7000, 3, 200)


# --- Shared sources -------------------------------------------------------------------------------

# Partial ratios of struck objects.
PLATE = (1.0, 1.59, 2.14, 2.30, 2.65, 2.92, 3.60, 4.15)  # steel plate / bracket
BAR = (1.0, 2.756, 5.404, 8.933, 13.34)  # free bar: nails, wrenches, small tools
ANVIL = (1.0, 1.43, 2.17, 2.79, 3.62, 4.87, 6.2)
WOOD = (1.0, 2.1, 3.4, 4.9, 6.7)
GLASS = (1.0, 2.32, 3.86, 5.7, 7.9)
PLASTIC = (1.0, 1.7, 2.6, 3.9, 5.3)


def mf(midi: float) -> float:
	return 440 * 2 ** ((midi - 69) / 12)


def struck(rng, dur: float, f0: float, ratios, t60: float, tilt: float = 0.7,
		spread: float = 0.015) -> np.ndarray:
	"""A struck object: partials at f0 * ratios, each quieter (tilt) and shorter than the last."""
	return modal(dur, [(f0 * r * rng.uniform(1 - spread, 1 + spread), tilt ** i, t60 / (1 + 0.5 * i))
		for i, r in enumerate(ratios)], rng)


def metal(rng, dur: float, f0: float, t60: float = 0.6, ratios=PLATE, tilt: float = 0.75) -> np.ndarray:
	return struck(rng, dur, f0, ratios, t60, tilt)


def wood(rng, dur: float, f0: float, t60: float = 0.1) -> np.ndarray:
	"""Wood: a few low, heavily damped modes over a dull knock."""
	return struck(rng, dur, f0, WOOD, t60, 0.55, 0.05) + knock(dur, t60 * 0.25, 1800, rng) * 0.7


def glass(rng, dur: float, f0: float, t60: float = 0.8) -> np.ndarray:
	return struck(rng, dur, f0, GLASS, t60, 0.7, 0.008)


def plastic(rng, dur: float, f0: float, t60: float = 0.06) -> np.ndarray:
	"""Hollow moulded plastic: short, boxy modes and a clacky contact."""
	return mix((struck(rng, dur, f0, PLASTIC, t60, 0.6, 0.04), 1.0),
		(burst(min(dur, 0.03), 0.003, 800, 7000, rng), 0.5))


def whoosh_src(rng, dur: float, f0: float, f1: float, q: float = 1.6, peak: float = 0.55) -> np.ndarray:
	"""Air moving past: noise through a band-pass sweeping f0 -> f1, swelling around `peak`."""
	n = nsamp(dur)
	t = np.arange(n) / SR
	fc = f0 * (f1 / f0) ** (t / dur)
	x = tv_filter(colored(n, rng, -0.5), "bandpass", fc, q)
	return x * np.exp(-((t / dur - peak) / 0.22) ** 2)


def chirp(dur: float, f0: float, f1: float, shape: float = 1.0) -> np.ndarray:
	"""A sine gliding exponentially from f0 to f1 (shape < 1 front-loads the glide)."""
	t = tvec(dur)
	f = f0 * (f1 / f0) ** ((t / dur) ** shape)
	return np.sin(2 * np.pi * np.cumsum(f) / SR)


def blip(f: float, dur: float, attack: float = 0.004, tau: float | None = None,
		second: float = 0.15) -> np.ndarray:
	"""A soft UI tone: sine plus a touch of octave, a gentle attack and exponential decay."""
	t = tvec(dur)
	x = np.sin(2 * np.pi * f * t) + second * np.sin(4 * np.pi * f * t)
	return x * np.clip(t / attack, 0, 1) * np.exp(-t / (tau or dur * 0.3)) * env_ar(len(t), 1e-4, dur * 0.2)


def hiss(rng, dur: float, lo: float, hi: float, attack: float, tau: float, slope: float = 0.0) -> np.ndarray:
	"""Band-limited noise with an attack, an exponential decay and a clean tail."""
	n = nsamp(dur)
	t = np.arange(n) / SR
	x = band(colored(n, rng, slope), lo, min(hi, SR * 0.45))
	return x * np.clip(t / attack, 0, 1) * np.exp(-t / tau) * env_ar(n, 1e-4, dur * 0.2)


def creak(rng, dur: float, rate0: float, rate1: float, res) -> np.ndarray:
	"""Stick-slip friction (a nail dragging out of wood, a seat shell flexing): an irregular train
	of slips at a rate gliding rate0 -> rate1, ringing the material's resonances [(f, q, gain)]."""
	n = nsamp(dur)
	t = np.arange(n) / SR
	rate = np.maximum(rate0 * (rate1 / rate0) ** (t / dur) * (1 + 0.25 * smooth(n, rng, 6)), 1)
	ph = np.cumsum(rate) / SR
	slips = np.diff(np.floor(ph), prepend=0.0) * rng.lognormal(0, 0.35, n)
	x = sum(biquad(slips, "bandpass", f, q) * g for f, q, g in res)
	return x * env_ar(n, 0.04, dur * 0.3)


def partials(phase: np.ndarray, amps, rng) -> np.ndarray:
	"""Harmonics of a phase (in cycles): amps[k] for harmonic k + 1."""
	return sum(a * np.sin(2 * np.pi * (k + 1) * phase + rng.uniform(0, 2 * np.pi))
		for k, a in enumerate(amps) if a)


def tick(rng, f: float, dur: float = 0.04) -> np.ndarray:
	t = tvec(dur)
	return np.sin(2 * np.pi * f * t) * np.exp(-t / (dur * 0.25)) + burst(dur, dur * 0.1, 2000, 12000, rng) * 0.3


def bell(rng, midi: float, dur: float, bright: float = 0.35) -> np.ndarray:
	f = mf(midi)
	return modal(dur, [(f, 1.0, dur * 0.8), (f * 2.0, bright, dur * 0.4), (f * 3.01, bright * 0.5, dur * 0.25)], rng)


def clatter(rng, dur: float, f0: float, times, t60: float = 0.08) -> np.ndarray:
	"""A small metal part bouncing: a ringing tick at each time, each one quieter."""
	return place(dur, [(mix((metal(rng, 0.3, f0 * rng.uniform(0.97, 1.03), t60, BAR), 1.0),
		(burst(0.01, 0.0015, 2500, 12000, rng), 0.5)), tt, 0.75 ** i) for i, tt in enumerate(times)])


# --- Loop sources ---------------------------------------------------------------------------------
# A loop recipe renders 3 periods; every source repeats exactly every period p.

def pt(p: float) -> np.ndarray:
	return np.arange(3 * nsamp(p)) / SR


def pq(f: float, p: float) -> float:
	"""f rounded to a whole number of cycles per period."""
	return max(1, round(f * p)) / p


def pnoise(p: float, rng, slope: float = 0.0, lo: float = 0.0, hi: float = SR / 2) -> np.ndarray:
	return np.tile(colored(nsamp(p), rng, slope, lo, hi), 3)


def pwobble(p: float, rng, rate: float) -> np.ndarray:
	"""Smooth random wobble up to about `rate` Hz that repeats every period (peak 1)."""
	t = pt(p)
	x = np.zeros(len(t))
	for c in range(1, max(1, round(rate * p)) + 1):
		x += rng.standard_normal() * np.sin(2 * np.pi * c * t / p + rng.uniform(0, 2 * np.pi))
	return x / (np.max(np.abs(x)) or 1.0)


def pphase(p: float, f: np.ndarray) -> np.ndarray:
	"""Phase (cycles) of a periodic frequency curve, nudged to whole cycles per period."""
	c = f[:nsamp(p)].sum() / SR
	return np.cumsum(f * (max(1, round(c)) / c)) / SR


def pevents(p: float, rng, count: float, grain) -> np.ndarray:
	"""About `count` grains (grain(rng) -> array) scattered around one period, wrapping."""
	n = nsamp(p)
	buf = np.zeros(n)
	for _ in range(rng.poisson(count)):
		g = grain(rng)
		np.add.at(buf, (rng.integers(n) + np.arange(len(g))) % n, g)
	return np.tile(buf, 3)


def pregular(p: float, count: int, grain, rng) -> np.ndarray:
	"""`count` grains evenly spaced around one period, wrapping."""
	n = nsamp(p)
	buf = np.zeros(n)
	for k in range(count):
		g = grain(rng)
		np.add.at(buf, (round(k * n / count) + np.arange(len(g))) % n, g)
	return np.tile(buf, 3)


def spark(r) -> np.ndarray:
	return burst(r.uniform(0.002, 0.008), 0.0015, 2000, 14000, r) * r.lognormal(0, 0.6)


# --- Player ---------------------------------------------------------------------------------------

@sfx("tool_switch", 0.5, takes=2)
def tool_switch(s, v, rng):
	# Swapping tools: a cloth/glove rustle and a small metal clink as the new tool comes up.
	s.layer(whoosh_src(rng, 0.22, 900, 2600, 1.0, 0.4), db=-3, label="Cloth")
	s.layer(metal(rng, 0.35, rng.uniform(1900, 2300), 0.25, BAR), 0.09, db=-4, fx=[hp(800)], label="Clink")
	s.layer(burst(0.02, 0.003, 2000, 10000, rng), 0.09, db=-12, label="Contact")
	s.bus(close(6), garage(6))


@sfx("pickup", 0.45, takes=2)
def pickup(s, v, rng):
	# Lifting a tool off the workbench: a glove grip, the tool knocking the bench top, a small rattle.
	s.layer(burst(0.05, 0.012, 300, 3500, rng, -1), db=-2, label="Grip")
	s.layer(wood(rng, 0.25, rng.uniform(180, 230), 0.08), 0.01, db=-4, label="Bench")
	s.layer(clatter(rng, 0.3, rng.uniform(1300, 1700), [0.03, 0.08], 0.06), 0.0, db=-10, label="Rattle")
	s.bus(garage(10))


@sfx("jump", 0.45, takes=2)
def jump(s, v, rng):
	# Pushing off: a boot scuff, a soft body knock through the legs and a quick cloth whoosh.
	s.layer(burst(0.05, 0.01, 600, 7000, rng, -0.5), db=-2, label="Scuff")
	s.layer(knock(0.2, 0.025, 600, rng, f0=75), db=-4, label="Push")
	s.layer(whoosh_src(rng, 0.3, 500, 1800, 1.1, 0.35), 0.03, db=-6, label="Cloth")
	s.bus(close(6))


@sfx("step_concrete", 0.3, takes=4)
def step_concrete(s, v, rng):
	# Work boot on the garage slab: heel strike, toe roll, a little grit.
	s.layer(knock(0.15, 0.014, 1800, rng, f0=rng.uniform(85, 110)), db=0, label="Heel")
	s.layer(burst(0.03, 0.004, 600, 9000, rng, -0.5), db=-5, label="Tap")
	s.layer(burst(0.03, 0.005, 500, 6000, rng, -0.7), rng.uniform(0.035, 0.05), db=-9, label="Toe")
	s.layer(crackle(0.08, rng, 700, 100, 3000, 11000, 0.5), 0.005, db=-17, label="Grit")
	s.bus(garage(10))


@sfx("step_sand", 0.35, takes=4)
def step_sand(s, v, rng):
	# Boot sinking into dry desert sand: a soft crunch of grains, a muffled weight, a short slide.
	s.layer(crackle(0.24, rng, 2200, 150, 800, 7000, 0.8), db=0, fx=[lp(6500)], label="Crunch")
	s.layer(knock(0.14, 0.022, 380, rng, f0=70), db=-6, label="Weight")
	s.layer(hiss(rng, 0.2, 1500, 8000, 0.01, 0.05, -0.5), 0.02, db=-14, label="Slide")
	s.bus(desert(2))


@sfx("click", 0.12)
def click(s, v, rng):
	# UI tick.
	s.layer(tick(rng, 2100, 0.04), db=0, label="Tick")
	s.layer(tick(rng, 1000, 0.05), 0.008, db=-9, label="Body")
	s.bus(close(2))


@sfx("seat", 0.9)
def seat(s, v, rng):
	# Dropping into a bucket seat: a padded thump, the shell flexing and a short strap jingle.
	s.layer(knock(0.35, 0.05, 450, rng, f0=65), db=0, label="Thump")
	s.layer(burst(0.08, 0.02, 300, 2500, rng, -1), db=-8, label="Padding")
	s.layer(creak(rng, 0.35, 70, 30, [(820, 6, 1.0), (1900, 8, 0.5), (3300, 10, 0.25)]), 0.04, db=-9, label="Shell")
	s.layer(clatter(rng, 0.4, 2400, [0.0, 0.07, 0.12], 0.05), 0.05, db=-18, label="Buckle")
	s.bus(close(8))


# --- Tractor beam and anchors ----------------------------------------------------------------------

@sfx("beam_on", 1.0)
def beam_on(s, v, rng):
	# Tractor beam engaging: a rising zap that settles into an electric hum.
	t = tvec(0.9)
	n = len(t)
	f = 160 * (12 ** np.clip(t / 0.3, 0, 1) ** 0.6)
	zap = np.sin(2 * np.pi * np.cumsum(f) / SR + 1.2 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR))
	zap *= np.clip(t / 0.004, 0, 1) * (0.35 + 0.65 * np.exp(-t / 0.18)) * env_ar(n, 1e-4, 0.35)
	ph = np.cumsum(55 + 55 * np.clip(t / 0.3, 0, 1)) / SR
	buzz = tv_filter(additive_saw(ph, 6000, 110), "lowpass", 400 + 3000 * np.clip(t / 0.3, 0, 1), 2)
	buzz *= env_ar(n, 0.02, 0.4)
	s.layer(zap, db=-2, fx=[hp(150)], label="Zap")
	s.layer(buzz, db=-6, fx=[sat(8, 6000, 40)], label="Buzz")
	s.layer(crackle(0.35, rng, 1500, 200, 2500, 12000, 0.6), db=-14, label="Sparks")
	s.bus(comp(-16, 3, 2, 80), haze(16, 1.4))


@sfx("beam_off", 0.9)
def beam_off(s, v, rng):
	# Beam released: the hum winds down and the zap falls away.
	t = tvec(0.6)
	n = len(t)
	fall = chirp(0.6, 1300, 80, 0.5) * np.exp(-t / 0.2) * env_ar(n, 0.003, 0.15)
	ph = np.cumsum(110 * (0.25 + 0.75 * np.exp(-t / 0.15))) / SR
	buzz = tv_filter(additive_saw(ph, 5000, 110), "lowpass", 3000 * np.exp(-t / 0.12) + 150, 1.5)
	s.layer(fall, db=-2, label="Fall")
	s.layer(buzz * env_ar(n, 0.002, 0.25), db=-5, fx=[sat(6, 5000, 40)], label="Wind down")
	s.layer(thump(90, 45, 0.05, 0.25), 0.4, db=-12, label="Thup")
	s.bus(haze(14, 1.2))


@sfx("beam_miss", 0.45)
def beam_miss(s, v, rng):
	# Nothing to grab: a dry trigger click and a short electrical fizz.
	s.layer(tick(rng, 1400, 0.03), db=0, label="Click")
	s.layer(crackle(0.25, rng, 2500, 150, 2500, 10000, 0.5), 0.02, db=-6, label="Fizz")
	s.layer(hiss(rng, 0.2, 3000, 11000, 0.003, 0.04), 0.02, db=-12, label="Hiss")
	s.bus(close(4))


@sfx("anchor_on", 0.8)
def anchor_on(s, v, rng):
	# Magnetic clamp locking on: a heavy thunk, a short metal clank and the coil buzzing up.
	t = tvec(0.2)
	coil = (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t) + 0.25 * np.sin(2 * np.pi * 300 * t))
	coil *= np.exp(-t / 0.08) * env_ar(len(t), 0.005, 0.05)
	s.layer(knock(0.4, 0.05, 700, rng, f0=70), db=0, label="Thunk")
	s.layer(metal(rng, 0.6, rng.uniform(320, 360), 0.25), db=-8, fx=[lp(5000)], label="Clank")
	s.layer(coil, db=-8, fx=[sat(10, 4000, 60)], label="Coil")
	s.bus(comp(-14, 3, 1, 60), haze(10, 1.0))


@sfx("anchor_off", 0.7)
def anchor_off(s, v, rng):
	# Clamp letting go: a latch click, the coil dropping out and an air-release hiss.
	s.layer(tick(rng, 900, 0.04), db=-2, label="Latch")
	s.layer(chirp(0.15, 100, 50) * np.exp(-tvec(0.15) / 0.05), db=-10, label="Coil")
	s.layer(hiss(rng, 0.55, 1500, 9000, 0.004, 0.14, -0.3), 0.015, db=0, label="Hiss")
	s.bus(haze(10, 1.0))


@sfx("fling", 0.7)
def fling(s, v, rng):
	# Throwing a part with the beam: a fast whoosh with a falling zap tail.
	s.layer(whoosh_src(rng, 0.5, 300, 4500, 1.2, 0.3), db=0, label="Whoosh")
	t = tvec(0.25)
	s.layer(chirp(0.25, 1600, 250, 0.6) * np.exp(-t / 0.07), 0.04, db=-8, label="Zap")
	s.layer(thump(140, 60, 0.04, 0.2), 0.02, db=-10, label="Push")
	s.bus(haze(18, 1.4))


# --- Hand tools and joining -----------------------------------------------------------------------

@sfx("nail_place", 0.25, takes=3)
def nail_place(s, v, rng):
	# Setting a nail's tip against wood: a tiny metal tick and a light tap.
	s.layer(metal(rng, 0.2, rng.uniform(2900, 3500), 0.05, BAR), db=0, label="Nail")
	s.layer(wood(rng, 0.15, rng.uniform(420, 520), 0.04), db=-6, label="Tap")
	s.bus(garage(8))


@sfx("swing", 0.4, takes=3)
def swing(s, v, rng):
	# A hammer swinging through the air: a short, low whoosh.
	s.layer(whoosh_src(rng, 0.28, rng.uniform(220, 280), rng.uniform(1000, 1400), 1.3, 0.55), db=0, label="Whoosh")
	s.bus(close(4))


def hammer_hit(s, rng, f_wood: float, nail_ring: float, weight: float) -> None:
	s.layer(burst(0.02, 0.002, 2000, 14000, rng), db=-4, label="Strike")
	s.layer(metal(rng, 0.5, rng.uniform(1500, 2100), nail_ring, BAR), db=-6, fx=[hp(900)], label="Nail")
	s.layer(metal(rng, 0.3, rng.uniform(2700, 3100), 0.06), db=-14, label="Head")
	s.layer(wood(rng, 0.4, f_wood, 0.12), db=0, label="Wood")
	s.layer(knock(0.3, 0.04 * weight, 500, rng, f0=80), db=-8 + 3 * weight, label="Body")


@sfx("hammer_nail", 0.6, takes=4)
def hammer_nail(s, v, rng):
	# Steel hammer driving a nail into wood: a bright strike, the nail ringing, the plank knocking.
	hammer_hit(s, rng, rng.uniform(160, 210), 0.14, 1.0)
	s.bus(comp(-14, 3, 1, 60), garage(10))


@sfx("join_nail", 0.8)
def join_nail(s, v, rng):
	# The last blow: the nail is home, a solid deep thunk with almost no ring.
	hammer_hit(s, rng, 125, 0.05, 2.0)
	s.layer(knock(0.5, 0.08, 300, rng, f0=60), 0.0, db=-4, label="Seat")
	s.bus(comp(-14, 3, 1, 80), garage(12))


@sfx("join_screw", 0.9)
def join_screw(s, v, rng):
	# Drill finishing a screw: the motor bogs as the head seats, the clutch clicks, a final tick.
	t = tvec(0.5)
	n = len(t)
	f = 280 - 150 * (t / 0.5) ** 2
	ph = np.cumsum(f) / SR
	motor_ = partials(ph, [1, 0.5, 0.35, 0.2, 0.15, 0.1, 0.12, 0.05, 0.08], rng)
	motor_ += partials(ph * 9, [0.15], rng) + band(colored(n, rng), 2500, 9000) * 0.08
	s.layer(motor_ * env_ar(n, 0.01, 0.05), db=0, fx=[sat(4, 8000, 30)], label="Motor")
	s.layer(creak(rng, 0.45, 40, 120, [(1500, 6, 1.0), (3200, 8, 0.6)]), 0.05, db=-14, label="Screw")
	for i, tt in enumerate([0.5, 0.56, 0.62]):
		s.layer(mix((metal(rng, 0.12, 3200, 0.03, BAR), 1.0), (burst(0.01, 0.0015, 2000, 12000, rng), 0.6)),
			tt, db=-4 - 3 * i, label="Clutch")
	s.layer(wood(rng, 0.2, 300, 0.05), 0.5, db=-8, label="Seat")
	s.bus(garage(10))


@sfx("join_weld", 1.3)
def join_weld(s, v, rng):
	# Weld bead finishing: the arc cuts out into a fading crackle and a hiss of cooling metal.
	s.layer(crackle(1.1, rng, 1200, 40, 1500, 9000, 0.7), db=0, label="Crackle")
	s.layer(hiss(rng, 1.2, 3000, 11000, 0.01, 0.35), db=-6, label="Hiss")
	t = tvec(0.25)
	arc = (np.sin(2 * np.pi * 120 * t) + 0.6 * np.sin(2 * np.pi * 240 * t)) * np.exp(-t / 0.05)
	s.layer(arc, db=-10, fx=[sat(12, 5000, 70)], label="Arc")
	s.bus(garage(10))


@sfx("glass_tink", 0.6, takes=2)
def glass_tink(s, v, rng):
	# A light tap on a glass panel.
	s.layer(glass(rng, 0.55, rng.uniform(2300, 2900), 0.4), db=0, label="Glass")
	s.layer(burst(0.01, 0.0015, 3000, 14000, rng), db=-8, label="Tap")
	s.bus(garage(10))


@sfx("impact_metal", 0.9, takes=4)
def impact_metal(s, v, rng):
	# A metal part landing or knocking: a bright clank that rings briefly.
	s.layer(metal(rng, 0.8, rng.uniform(250, 600), 0.45), db=0, label="Ring")
	s.layer(burst(0.03, 0.003, 1500, 12000, rng, -0.3), db=-6, label="Clank")
	s.layer(knock(0.25, 0.03, 900, rng, f0=rng.uniform(80, 110)), db=-5, label="Body")
	s.bus(garage(10))


@sfx("impact_wood", 0.6, takes=4)
def impact_wood(s, v, rng):
	# A wooden part landing or knocking: a hollow, dry knock.
	s.layer(wood(rng, 0.45, rng.uniform(140, 260), 0.13), db=0, label="Wood")
	s.layer(burst(0.025, 0.003, 800, 8000, rng, -0.5), db=-8, label="Contact")
	s.bus(garage(10))


@sfx("impact_glass", 0.9, takes=2)
def impact_glass(s, v, rng):
	# A glass panel bumping something: a thick thud and a clear ring.
	s.layer(glass(rng, 0.85, rng.uniform(1300, 1800), 0.6), db=-2, label="Ring")
	s.layer(knock(0.2, 0.025, 1200, rng, f0=120), db=-3, label="Thud")
	s.layer(burst(0.015, 0.002, 3000, 14000, rng), db=-8, label="Click")
	s.bus(garage(10))


@sfx("impact_soft", 0.4, takes=3)
def impact_soft(s, v, rng):
	# Something padded or rubbery landing: a muffled thump.
	s.layer(knock(0.3, 0.03, 500, rng, f0=rng.uniform(55, 75)), db=0, label="Thump")
	s.layer(burst(0.05, 0.012, 300, 2500, rng, -1), db=-8, label="Cloth")
	s.bus(garage(8))


@sfx("impact_plastic", 0.45, takes=3)
def impact_plastic(s, v, rng):
	# A plastic part landing: a hollow, boxy clack.
	s.layer(plastic(rng, 0.4, rng.uniform(480, 800), 0.07), db=0, label="Shell")
	s.layer(knock(0.15, 0.015, 1500, rng), db=-8, label="Knock")
	s.bus(garage(8))


@sfx("anvil_clang", 2.5, takes=3)
def anvil_clang(s, v, rng):
	# Hammer on the anvil: a hard strike and a long, bright ring.
	s.layer(metal(rng, 2.3, rng.uniform(560, 660), 2.0, ANVIL, 0.8), db=0, label="Ring")
	s.layer(metal(rng, 1.2, rng.uniform(2200, 2600), 0.5, BAR, 0.6), db=-8, label="Hammer")
	s.layer(burst(0.02, 0.002, 2000, 15000, rng), db=-6, label="Strike")
	s.layer(knock(0.3, 0.04, 600, rng, f0=110), db=-8, label="Body")
	s.bus(comp(-12, 2.5, 1, 100), garage(14, 1.2))


@sfx("saw_finish", 1.1)
def saw_finish(s, v, rng):
	# The last stroke of the hand saw, the fibres giving way, and the offcut dropping onto the bench.
	n = nsamp(0.38)
	t = np.arange(n) / SR
	u = t / t[-1]
	speed = np.sin(np.pi * u) ** 0.8
	teeth = np.abs(np.sin(np.pi * np.cumsum(30 + 150 * speed) / SR)) ** 3
	rasp = band(colored(n, rng, -0.3), 1200, 7000) * (0.3 + teeth) * speed
	s.layer(rasp, db=0, label="Stroke")
	s.layer(band(colored(n, rng, -1), 300, 1500) * speed, db=-10, label="Body")
	s.layer(crackle(0.1, rng, 1500, 300, 800, 6000, 1.2), 0.3, db=-6, label="Break")
	for i, (tt, f) in enumerate([(0.5, 230), (0.66, 260), (0.75, 280)]):
		s.layer(wood(rng, 0.3, f * rng.uniform(0.95, 1.05), 0.1), tt, db=-2 - 6 * i, label="Drop")
	s.bus(garage(10))


@sfx("pry_creak", 1.0)
def pry_creak(s, v, rng):
	# A nail being levered out of wood: a slow, rising creak with a faint metal squeal.
	s.layer(creak(rng, 0.85, 35, 90, [(700, 5, 1.0), (1500, 7, 0.6), (2900, 9, 0.3)]), db=0, label="Creak")
	n = nsamp(0.7)
	t = np.arange(n) / SR
	f = 1700 * (1 + 0.04 * smooth(n, rng, 9)) * (1 + 0.15 * t / 0.7)
	squeal = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(0.5 + smooth(n, rng, 12), 0, 1) * env_ar(n, 0.1, 0.2)
	s.layer(squeal, 0.1, db=-16, label="Squeal")
	s.bus(garage(10))


@sfx("pry_pop", 0.9)
def pry_pop(s, v, rng):
	# The nail lets go: a sharp pop of wood and the nail clattering across the floor.
	s.layer(burst(0.04, 0.006, 300, 7000, rng, -0.5), db=0, label="Pop")
	s.layer(wood(rng, 0.2, 340, 0.05), db=-4, label="Crack")
	s.layer(clatter(rng, 0.7, rng.uniform(2400, 2800), [0.0, 0.17, 0.29, 0.37, 0.42], 0.1), 0.17, db=-6, label="Clatter")
	s.bus(garage(10))


@sfx("spray", 0.8, takes=2)
def spray(s, v, rng):
	# Spray paint: a nozzle click and a short "psst".
	n = nsamp(0.55)
	t = np.arange(n) / SR
	flutter = 1 + 0.08 * smooth(n, rng, 30)
	psst = band(colored(n, rng), 2500, 14000) * flutter * env_ar(n, 0.015, 0.09, 0.5)
	s.layer(tick(rng, 1800, 0.02), db=-10, label="Nozzle")
	s.layer(psst, 0.01, db=0, label="Spray")
	s.layer(band(colored(n, rng, -0.5), 800, 2500) * env_ar(n, 0.02, 0.09, 0.5), 0.01, db=-12, label="Body")
	s.bus(garage(6))


@sfx("ratchet", 0.45, takes=2)
def ratchet(s, v, rng):
	# A ratchet wrench being cranked: a quick run of pawl clicks.
	tt = 0.0
	for i in range(int(rng.integers(5, 8))):
		c = mix((metal(rng, 0.08, rng.uniform(3300, 3700), 0.025, BAR), 1.0),
			(burst(0.008, 0.0012, 2500, 12000, rng), 0.7))
		s.layer(c, tt, db=-rng.uniform(0, 4), label="Click")
		tt += rng.uniform(0.026, 0.036)
	s.bus(garage(8))


@sfx("horn", 1.1)
def horn(s, v, rng):
	# Delivery truck air horn: a brassy three-note chord, ~0.8 s.
	t = tvec(0.8)
	n = len(t)
	out = np.zeros(n)
	for f0 in (196.0, 247.0, 311.0):
		f = f0 * (1 - 0.05 * np.exp(-t / 0.04)) * (1 + 0.003 * smooth(n, rng, 6))
		out += additive_saw(np.cumsum(f) / SR, 7000, f0)
	out = biquad(biquad(out, "peak", 700, 1.2, 8), "peak", 1700, 1.5, 5) * env_ar(n, 0.04, 0.08)
	s.layer(out, db=0, fx=[sat(8, 6000, 60), hp(150)], label="Horn")
	s.bus(room(10, 0.6, 50, 5000, 20, 150))


# --- Build mode -----------------------------------------------------------------------------------

@sfx("build_mode_on", 2.6, mono=False)
def build_mode_on(s, v, rng):
	# Entering build mode: a quick charge, a heavy whoomp with a sub drop as the power kicks in, then
	# a rising shimmer and an airy, weightless swell as gravity switches off.
	n = nsamp(0.4)
	t = np.arange(n) / SR
	f = 55 * 4 ** ((t / 0.4) ** 1.5)
	charge = tv_filter(additive_saw(np.cumsum(f) / SR, 5000, 220), "lowpass", 300 + 4000 * (t / 0.4) ** 2, 1.5)
	s.layer(charge * (t / 0.4) ** 2, 0.0, db=-8, fx=[sat(6, 8000, 50)], label="Charge")
	s.layer(band(colored(n, rng), 1500, 10000) * (t / 0.4) ** 3, 0.0, db=-14, label="Riser")
	s.layer(knock(0.9, 0.18, 260, rng, f0=48), 0.38, db=0, label="Whoomp")
	t2 = tvec(1.4)
	drop = np.sin(2 * np.pi * np.cumsum(30 + 70 * np.exp(-t2 / 0.25)) / SR) * env_ar(len(t2), 0.005, 1.0)
	s.layer(drop, 0.38, db=-1, label="Sub drop")
	for side, pan in ((0, -0.7), (1, 0.7)):
		t3 = tvec(1.9)
		glide = 2 ** (7 / 12 * t3 / 1.9)
		sh = sum(np.sin(2 * np.pi * np.cumsum(mf(m) * glide * 2 ** (side * 8 / 1200)) / SR) * 0.8 ** i
			for i, m in enumerate([76, 83, 88, 95]))
		sh *= (0.75 + 0.25 * np.sin(2 * np.pi * (9 + 2 * side) * t3)) * env_ar(len(t3), 0.6, 0.9)
		s.layer(sh, 0.45, db=-10, pan=pan, label="Shimmer")
		air = band(colored(len(t3), rng), 2000, 9000) * env_ar(len(t3), 0.5, 1.0)
		s.layer(air, 0.45, db=-18, pan=-pan, label="Air")
	t4 = tvec(1.8)
	float_ = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 - 0.02 * np.clip(t4 / 0.4, 0, 1)
		+ 0.006 * np.sin(2 * np.pi * 0.8 * t4 + i))) / SR) for i, f0 in enumerate([110, 165, 220.5, 330]))
	s.layer(float_ * env_ar(len(t4), 0.7, 0.8), 0.5, db=-9, fx=[lp(2000)], label="Weightless")
	s.bus(comp(-16, 2.5, 5, 200), haze(26, 2.2))


@sfx("build_mode_off", 2.1, mono=False)
def build_mode_off(s, v, rng):
	# Leaving build mode: the field powers down, gravity returns with a soft whump and loose parts
	# settle around you.
	n = nsamp(0.9)
	t = np.arange(n) / SR
	f = 220 * (40 / 220) ** ((t / 0.9) ** 0.7)
	down = tv_filter(additive_saw(np.cumsum(f) / SR, 5000, 220), "lowpass", 4000 * np.exp(-t / 0.25) + 120, 1.5)
	s.layer(down * env_ar(n, 0.005, 0.3), 0.0, db=-4, fx=[sat(5, 6000, 40)], label="Power down")
	for side, pan in ((0, -0.6), (1, 0.6)):
		t3 = tvec(0.9)
		glide = 2 ** (-12 * t3 / 0.9 / 12)
		sh = sum(np.sin(2 * np.pi * np.cumsum(mf(m) * glide * 2 ** (side * 8 / 1200)) / SR) * 0.8 ** i
			for i, m in enumerate([83, 88, 95]))
		s.layer(sh * np.exp(-t3 / 0.3) * env_ar(len(t3), 0.01, 0.3), 0.0, db=-12, pan=pan, label="Shimmer")
	s.layer(knock(0.7, 0.12, 250, rng, f0=50), 0.75, db=-2, label="Gravity")
	events = [(0.95, "wood", -0.5), (1.08, "metal", 0.4), (1.2, "soft", 0.0), (1.33, "metal", -0.3),
		(1.5, "wood", 0.6), (1.65, "metal", 0.2)]
	for i, (tt, kind, pan) in enumerate(events):
		if kind == "wood":
			x = wood(rng, 0.3, rng.uniform(180, 300), 0.08)
		elif kind == "metal":
			x = mix((metal(rng, 0.4, rng.uniform(700, 1400), 0.2), 1.0), (burst(0.02, 0.003, 1500, 10000, rng), 0.4))
		else:
			x = knock(0.2, 0.025, 500, rng, f0=70)
		s.layer(x, tt, db=-9 - 1.5 * i, pan=pan, label="Settle")
	s.bus(comp(-16, 2.5, 5, 200), haze(20, 1.6))


# --- Garage machinery -----------------------------------------------------------------------------

@sfx("button_press", 0.5)
def button_press(s, v, rng):
	# A big chunky mushroom button: a deep plastic clack, the spring and the switch latching.
	s.layer(plastic(rng, 0.3, 380, 0.08), db=0, label="Cap")
	s.layer(knock(0.25, 0.03, 700, rng, f0=90), db=-3, label="Thunk")
	t = tvec(0.15)
	spring = np.sin(2 * np.pi * 620 * t * (1 + 0.03 * np.sin(2 * np.pi * 40 * t))) * np.exp(-t / 0.04)
	s.layer(spring, 0.005, db=-18, label="Spring")
	s.layer(tick(rng, 2400, 0.03), 0.025, db=-8, label="Latch")
	s.bus(garage(10))


def grind(rng, dur: float, f_motor: float, gear_rate: float) -> np.ndarray:
	"""A geared electric motor under load: a buzzy saw tone, gear-tooth chatter, metal scraping."""
	n = nsamp(dur)
	t = np.arange(n) / SR
	ph = np.cumsum(f_motor * (1 + 0.02 * smooth(n, rng, 3))) / SR
	tone = biquad(additive_saw(ph, 4000, f_motor), "lowpass", 1500, 0.8)
	teeth = 0.6 + 0.4 * np.abs(np.sin(np.pi * gear_rate * t)) ** 4
	scrape = band(colored(n, rng), 1200, 4500) * np.clip(0.3 + smooth(n, rng, 7), 0, None)
	return (tone * teeth + 0.25 * scrape) * env_ar(n, 0.08, 0.12)


@sfx("hatch_open", 2.1)
def hatch_open(s, v, rng):
	# Heavy iris hatch opening: hydraulic pressure release, the unlatch clunk, the iris grinding open
	# and stopping against its end stop.
	s.layer(hiss(rng, 0.7, 800, 9000, 0.005, 0.2, -0.3), 0.0, db=-4, label="Hydraulics")
	s.layer(knock(0.4, 0.06, 500, rng, f0=60), 0.03, db=0, label="Unlatch")
	s.layer(metal(rng, 0.8, 180, 0.5), 0.03, db=-10, fx=[lp(3000)], label="Latch ring")
	s.layer(grind(rng, 1.45, 72, 18), 0.18, db=-5, fx=[sat(6, 5000, 40)], label="Iris")
	s.layer(knock(0.4, 0.06, 600, rng, f0=70), 1.62, db=-2, label="End stop")
	s.layer(metal(rng, 0.8, 240, 0.4), 1.62, db=-12, label="Stop ring")
	s.bus(comp(-14, 2.5, 5, 150), garage(14, 1.1))


@sfx("hatch_close", 1.9)
def hatch_close(s, v, rng):
	# Iris hatch closing: the motor grinding shut, a hydraulic sigh and a heavy sealing slam.
	s.layer(grind(rng, 1.1, 66, 16), 0.0, db=-5, fx=[sat(6, 5000, 40)], label="Iris")
	s.layer(hiss(rng, 0.5, 600, 7000, 0.05, 0.12, -0.3), 0.9, db=-8, label="Hydraulics")
	s.layer(knock(0.6, 0.09, 450, rng, f0=55), 1.1, db=0, label="Slam")
	s.layer(metal(rng, 1.0, 170, 0.6), 1.1, db=-10, fx=[lp(3500)], label="Ring")
	s.layer(burst(0.03, 0.004, 1000, 9000, rng), 1.1, db=-10, label="Contact")
	s.bus(comp(-14, 2.5, 5, 150), garage(14, 1.1))


@sfx("delivery_alarm", 0.9)
def delivery_alarm(s, v, rng):
	# Industrial two-tone alert: hi-lo-hi-lo beeps through a small horn speaker.
	for i, f in enumerate([880, 660, 880, 660]):
		t = tvec(0.13)
		x = square(f, t, 6000) * env_ar(len(t), 0.004, 0.02)
		s.layer(x, i * 0.16, db=0, fx=[band_fx(400, 4000), sat(6, 6000, 40)], label="Beep")
	s.bus(garage(12))


def band_fx(lo: float, hi: float) -> tuple:
	return eq(BAND_PASS, math.sqrt(lo * hi), math.sqrt(lo * hi) / (hi - lo))


@sfx("delivery_whoosh", 1.4)
def delivery_whoosh(s, v, rng):
	# Pneumatic delivery tube: the pressure kick, the capsule rushing up the pipe, a thump into the
	# receiver and the air bleeding off.
	s.layer(knock(0.2, 0.02, 900, rng, f0=90), 0.0, db=-6, label="Kick")
	n = nsamp(0.85)
	t = np.arange(n) / SR
	fc = 300 * (10 ** np.clip(t / 0.6, 0, 1)) * np.where(t > 0.6, 1 - 0.5 * np.clip((t - 0.6) / 0.2, 0, 1), 1)
	rush = tv_filter(colored(n, rng, -0.5), "bandpass", fc, 1.5) * env_ar(n, 0.3, 0.15, 0.78)
	s.layer(rush, 0.0, db=0, fx=[delay(3.5, 55, 30, 7000)], label="Rush")
	s.layer(knock(0.4, 0.05, 700, rng, f0=70), 0.75, db=-1, label="Thump")
	s.layer(metal(rng, 0.6, 260, 0.3), 0.75, db=-10, fx=[lp(4000)], label="Capsule")
	s.layer(hiss(rng, 0.5, 1500, 8000, 0.01, 0.12), 0.8, db=-10, label="Bleed")
	s.bus(garage(12))


@sfx("terminal_beep", 0.35)
def terminal_beep(s, v, rng):
	# Soft sci-fi confirm: two gentle rising tones.
	s.layer(blip(1318.5, 0.12, 0.006, 0.04), 0.0, db=-2, label="Tone")
	s.layer(blip(1760, 0.2, 0.006, 0.06), 0.06, db=0, label="Tone 2")
	s.bus(plate(16, 0.8))


@sfx("terminal_order", 1.2)
def terminal_order(s, v, rng):
	# Order confirmed: a bright three-note chime.
	for i, m in enumerate([76, 83, 88]):
		s.layer(bell(rng, m, 0.9, 0.3), i * 0.09, db=-1 - i, label="Chime")
	s.layer(blip(mf(64), 0.6, 0.01, 0.25), 0.0, db=-10, label="Pad")
	s.bus(plate(22, 1.2))


@sfx("machine_start", 1.8)
def machine_start(s, v, rng):
	# A workshop machine starting: a relay clack, then the motor spinning up to speed.
	s.layer(tick(rng, 800, 0.05), 0.0, db=-4, label="Relay")
	n = nsamp(1.7)
	t = np.arange(n) / SR
	rot = 50 * (1 - np.exp(-t / 0.4)) + 2
	ph = np.cumsum(rot) / SR
	hum = partials(ph, [0.6, 1.0, 0.5, 0.35, 0.2], rng)
	whine = partials(ph * 12, [1.0, 0.3], rng) * np.clip(rot / 50, 0, 1)
	fan = band(colored(n, rng, -0.5), 300, 4000) * (rot / 50) ** 2
	s.layer(hum * env_ar(n, 0.05, 0.3), 0.04, db=0, fx=[sat(4, 6000, 30)], label="Motor")
	s.layer(whine * env_ar(n, 0.1, 0.3), 0.04, db=-12, label="Whine")
	s.layer(fan * env_ar(n, 0.1, 0.3), 0.04, db=-14, label="Fan")
	s.bus(garage(10))


@sfx("machine_suck", 0.8)
def machine_suck(s, v, rng):
	# A machine's intake swallowing a part: a rising vacuum rush and a gulp.
	n = nsamp(0.45)
	t = np.arange(n) / SR
	rush = tv_filter(colored(n, rng, -0.5), "lowpass", 300 + 4000 * (t / 0.45) ** 2, 1.2) * (t / 0.45) ** 1.5
	s.layer(rush * env_ar(n, 0.01, 0.01), 0.0, db=0, label="Rush")
	s.layer(thump(170, 60, 0.05, 0.3), 0.44, db=-2, label="Gulp")
	s.layer(plastic(rng, 0.25, 420, 0.06), 0.46, db=-10, label="Flap")
	s.bus(garage(10))


@sfx("machine_cut_wood", 1.6)
def machine_cut_wood(s, v, rng):
	# Table saw ripping through a board: the blade whine dips under load while the wood tears.
	n = nsamp(1.55)
	t = np.arange(n) / SR
	load = np.clip((t - 0.15) / 0.1, 0, 1) * np.clip((1.3 - t) / 0.1, 0, 1)
	f = 1900 * (1 - 0.08 * load) * (1 + 0.004 * smooth(n, rng, 8))
	ph = np.cumsum(f) / SR
	blade = partials(ph, [1.0, 0.4, 0.2], rng) + partials(ph / 40, [0, 0.6, 0.3, 0.2], rng)
	s.layer(blade * env_ar(n, 0.01, 0.2), 0.0, db=-6, fx=[sat(4, 9000, 30)], label="Blade")
	rip = band(colored(n, rng, -0.5), 500, 6000) * np.clip(0.6 + 0.5 * smooth(n, rng, 25), 0, None)
	s.layer(rip * load, 0.0, db=0, label="Rip")
	s.layer(crackle(1.55, rng, 900, 900, 800, 7000, 1.0) * load, 0.0, db=-6, label="Fibres")
	s.layer(knock(0.2, 0.03, 800, rng, f0=100), 0.15, db=-8, label="Bite")
	s.bus(garage(10))


@sfx("machine_cut_metal", 1.6)
def machine_cut_metal(s, v, rng):
	# Plasma cutter through steel plate: a hissing roar, an electric buzz, a spray of sparks.
	n = nsamp(1.55)
	t = np.arange(n) / SR
	e = env_ar(n, 0.05, 0.2)
	roar = band(colored(n, rng, -0.3), 800, 10000) * (1 + 0.15 * smooth(n, rng, 20))
	buzz = biquad(additive_saw(120 * t, 5000, 120), "bandpass", 900, 1.0)
	tone = np.sin(2 * np.pi * np.cumsum(3200 * (1 + 0.01 * smooth(n, rng, 6))) / SR)
	s.layer(roar * e, db=0, label="Plasma")
	s.layer(buzz * e, db=-10, fx=[sat(8, 6000, 50)], label="Arc")
	s.layer(tone * e, db=-22, label="Whine")
	s.layer(crackle(1.55, rng, 1500, 1500, 2500, 14000, 0.6) * e, db=-6, label="Sparks")
	s.bus(garage(10))


@sfx("machine_done", 1.2)
def machine_done(s, v, rng):
	# Job finished: a clear ding and the part clunking into the output tray.
	s.layer(bell(rng, 84, 1.0, 0.3), 0.0, db=0, label="Ding")
	s.layer(bell(rng, 91, 0.8, 0.2), 0.0, db=-8, label="Ding 2")
	s.layer(knock(0.3, 0.04, 700, rng, f0=75), 0.3, db=-2, label="Clunk")
	s.layer(metal(rng, 0.5, 420, 0.25), 0.3, db=-10, label="Tray")
	s.bus(garage(12))


@sfx("forge_whoosh", 1.8)
def forge_whoosh(s, v, rng):
	# Bellows pumping the forge: a rush of air, the flame roaring up and settling.
	s.layer(whoosh_src(rng, 0.6, 200, 900, 0.9, 0.5), 0.0, db=-3, label="Bellows")
	n = nsamp(1.5)
	t = np.arange(n) / SR
	e = np.clip((t - 0.15) / 0.3, 0, 1) ** 1.5 * np.exp(-np.clip(t - 0.5, 0, None) / 0.4)
	turb = np.clip(1 + 0.5 * smooth(n, rng, 12), 0.2, None)
	roar = band(colored(n, rng, -1.5), 40, 700) * turb * e
	flame = band(colored(n, rng, -0.8), 300, 3000) * turb * e
	s.layer(roar, 0.0, db=0, label="Roar")
	s.layer(flame, 0.0, db=-8, label="Flame")
	s.layer(crackle(1.4, rng, 60, 30, 1000, 6000, 1.5), 0.2, db=-12, label="Crackle")
	s.bus(garage(10))


@sfx("sizzle", 1.4, takes=2)
def sizzle(s, v, rng):
	# Hot metal into the quench: a contact hiss that bubbles and fades.
	n = nsamp(1.3)
	bubbling = np.clip(0.5 + smooth(n, rng, 40), 0, None)
	s.layer(hiss(rng, 1.3, 2500, 12000, 0.005, 0.45) * bubbling, db=0, label="Hiss")
	s.layer(crackle(1.1, rng, 600, 60, 1500, 9000, 0.5), db=-8, label="Pops")
	s.layer(burst(0.05, 0.01, 500, 4000, rng), db=-10, label="Contact")
	s.bus(garage(8))


# --- Travel and UI --------------------------------------------------------------------------------

@sfx("teleport", 1.7, mono=False)
def teleport(s, v, rng):
	# Teleporting to the test site: a rising rush and shimmer sweeping across, a whoomp, then air.
	for side, pan in ((0, -0.6), (1, 0.6)):
		n = nsamp(0.95)
		t = np.arange(n) / SR
		rush = tv_filter(colored(n, rng, -0.5), "bandpass", 300 * 20 ** (t / 0.95), 1.4) * (t / 0.95) ** 2
		s.layer(rush * env_ar(n, 0.01, 0.03), 0.0, db=-3, pan=pan, label="Rush")
		sh = sum(chirp(0.95, mf(m) / 2, mf(m) * 2 ** (side * 10 / 1200), 1.5) * 0.8 ** i
			for i, m in enumerate([72, 79, 84]))
		s.layer(sh * (t / 0.95) ** 2 * env_ar(n, 0.01, 0.03), 0.0, db=-12, pan=-pan, label="Shimmer")
		tail = band(colored(nsamp(0.7), rng), 2500, 10000) * np.exp(-tvec(0.7) / 0.2)
		s.layer(tail, 0.95, db=-14, pan=pan, label="Air")
	s.layer(knock(0.6, 0.1, 300, rng, f0=55), 0.92, db=0, label="Whoomp")
	t2 = tvec(0.6)
	s.layer(np.sin(2 * np.pi * np.cumsum(35 + 90 * np.exp(-t2 / 0.12)) / SR) * env_ar(len(t2), 0.003, 0.4), 0.92,
		db=-3, label="Sub")
	s.layer(crackle(0.3, rng, 3000, 200, 3000, 14000, 0.4), 0.93, db=-12, label="Sparkle")
	s.bus(comp(-16, 2.5, 5, 150), haze(26, 1.8))


@sfx("notify", 0.5)
def notify(s, v, rng):
	# Soft notification blip.
	s.layer(blip(mf(84), 0.3, 0.008, 0.08), 0.0, db=-2, label="Blip")
	s.layer(blip(mf(91), 0.35, 0.008, 0.1), 0.07, db=0, label="Blip 2")
	s.bus(plate(16, 0.8))


@sfx("error", 0.5)
def error(s, v, rng):
	# Soft negative blip: two falling, slightly hollow tones.
	for i, m in enumerate([67, 63]):
		t = tvec(0.16)
		x = (np.sin(2 * np.pi * mf(m) * t) + 0.25 * np.sin(2 * np.pi * 3 * mf(m) * t)) * env_ar(len(t), 0.006, 0.08)
		s.layer(x, i * 0.12, db=-1 * i, fx=[lp(3000)], label="Tone")
	s.bus(plate(12, 0.6))


# --- Loops: tools ---------------------------------------------------------------------------------

@sfx("loop_beam", period=3.0)
def loop_beam(s, v, rng):
	# Tractor beam hum: a pulsing, detuned electric drone with a glassy shimmer and stray sparks.
	p = 3.0
	t = pt(p)
	hum = sum(additive_saw(pq(f, p) * t, 3000, f) for f in (110, 110.4, 109.6))
	hum *= 0.75 + 0.25 * np.sin(2 * np.pi * pq(6, p) * t)
	s.layer(hum, db=0, fx=[lp(1400), sat(4, 5000, 30)], label="Hum")
	sh = sum(np.sin(2 * np.pi * pq(f, p) * t + i) * (0.6 + 0.4 * np.sin(2 * np.pi * (i + 1) * t / p + i))
		for i, f in enumerate((880, 1320.4, 1761)))
	s.layer(sh, db=-12, label="Shimmer")
	s.layer(pnoise(p, rng, 0, 2000, 8000) * (0.7 + 0.3 * pwobble(p, rng, 3)), db=-22, label="Air")
	s.layer(pevents(p, rng, 12, spark), db=-20, label="Sparks")
	s.bus(haze(16, 1.4))


def drill(p: float, rng, f0: float, load: float) -> np.ndarray:
	"""Cordless drill motor at f0 (rotation) with brush noise and gearbox whine; `load` 0..1 drags
	the speed around and adds chatter."""
	t = pt(p)
	f = f0 * (1 + (0.01 + 0.04 * load) * pwobble(p, rng, 3))
	ph = pphase(p, f)
	m = partials(ph, [1.0, 0.5, 0.35, 0.25, 0.15, 0.1, 0.12, 0.05], rng)
	m += partials(ph * 9, [0.12 + 0.1 * load, 0.04], rng)
	brush = pnoise(p, rng, 0, 2500, 10000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * ph)))
	out = m + brush * 0.12
	if load:
		chatter = 1 + 0.25 * load * np.sin(2 * np.pi * pq(28, p) * t) * (0.6 + 0.4 * pwobble(p, rng, 5))
		out = out * chatter + pnoise(p, rng, -0.5, 300, 3000) * 0.3 * load * (0.7 + 0.3 * pwobble(p, rng, 6))
	return out


@sfx("loop_drill", period=2.0)
def loop_drill(s, v, rng):
	# Drill under load: the motor dragged down, chattering, the bit grinding.
	s.layer(drill(2.0, rng, 160, 1.0), db=0, fx=[sat(5, 9000, 35)], label="Drill")
	s.bus(garage(8))


@sfx("loop_drill_free", period=2.0)
def loop_drill_free(s, v, rng):
	# Drill spinning free: a higher, steady motor whine.
	s.layer(drill(2.0, rng, 260, 0.0), db=0, fx=[sat(3, 10000, 25)], label="Drill")
	s.bus(garage(8))


@sfx("loop_torch", period=2.0)
def loop_torch(s, v, rng):
	# Welding torch: a turbulent gas roar, a fizzing arc crackle and a faint mains buzz.
	p = 2.0
	t = pt(p)
	s.layer(pnoise(p, rng, -0.5, 150, 5000) * (1 + 0.25 * pwobble(p, rng, 7)), db=0, label="Roar")
	s.layer(pnoise(p, rng, 0, 4000, 12000), db=-12, label="Hiss")
	s.layer(pevents(p, rng, 800, spark), db=-6, label="Crackle")
	buzz = additive_saw(pq(120, p) * t, 4000, 120)
	s.layer(buzz, db=-20, fx=[band_fx(300, 2000)], label="Buzz")
	s.bus(garage(8))


@sfx("loop_saw", period=2.0)
def loop_saw(s, v, rng):
	# Hand saw: four strokes per loop, the push biting harder than the pull.
	p = 2.0
	n = nsamp(p)
	buf = np.zeros(n)
	body = np.zeros(n)
	k = n // 4
	for i in range(4):
		m = k if i < 3 else n - 3 * k
		u = np.arange(m) / m
		speed = np.sin(np.pi * u) ** 0.8
		teeth = np.abs(np.sin(np.pi * np.cumsum(30 + 150 * speed * rng.uniform(0.9, 1.1)) / SR)) ** 3
		g = 1.0 if i % 2 == 0 else 0.55
		buf[i * k:i * k + m] = band(colored(m, rng, -0.3), 1200, 7000) * (0.3 + teeth) * speed * g
		body[i * k:i * k + m] = band(colored(m, rng, -1), 300, 1500) * speed * g
	s.layer(np.tile(buf, 3), db=0, label="Rasp")
	s.layer(np.tile(body, 3), db=-10, label="Body")
	s.bus(garage(10))


# --- Loops: vehicles ------------------------------------------------------------------------------

@sfx("loop_engine", period=2.0)
def loop_engine(s, v, rng):
	# Electric car hub motor: a smooth rising-whine tone, an inverter whine and tyre roar.
	p = 2.0
	ph = pphase(p, 380 * (1 + 0.004 * pwobble(p, rng, 2)))
	s.layer(partials(ph, [1.0, 0.25, 0.12, 0.05], rng), db=0, label="Motor")
	s.layer(partials(ph * 7, [1.0, 0.2], rng), db=-16, label="Inverter")
	s.layer(pnoise(p, rng, -1, 80, 1500) * (1 + 0.1 * pwobble(p, rng, 4)), db=-6, label="Tyres")
	s.bus(desert(3))


@sfx("loop_thruster", period=3.0)
def loop_thruster(s, v, rng):
	# Sci-fi ion thruster: a deep exhaust roar, a beating electric drone and a fizzing pulse.
	p = 3.0
	t = pt(p)
	s.layer(pnoise(p, rng, -1.5, 40, 900), db=0, label="Roar")
	drone = sum(additive_saw(pq(f, p) * t, 3000, f) for f in (75, 75.333, 150.667))
	s.layer(drone, db=-8, fx=[lp(1200), sat(4, 5000, 30)], label="Drone")
	pulse = 0.6 + 0.4 * np.sin(2 * np.pi * pq(8, p) * t) ** 2
	s.layer(pnoise(p, rng, 0, 2500, 9000) * pulse, db=-14, label="Ions")
	s.layer(np.sin(2 * np.pi * pq(2200, p) * t) * (0.5 + 0.5 * pwobble(p, rng, 2)), db=-26, label="Whine")
	s.bus(desert(4))


@sfx("loop_rocket", period=3.0)
def loop_rocket(s, v, rng):
	# Rocket motor: a huge low roar, ragged turbulence and the crackle of the exhaust.
	p = 3.0
	s.layer(pnoise(p, rng, -2.0, 25, 1500), db=0, label="Rumble")
	s.layer(pnoise(p, rng, -0.8, 200, 7000) * np.clip(1 + 0.5 * pwobble(p, rng, 15), 0.2, None), db=-6, label="Roar")
	pop = lambda r: burst(r.uniform(0.003, 0.012), 0.003, 300, 6000, r, -0.5) * r.lognormal(0, 0.5)
	s.layer(pevents(p, rng, 300, pop), db=-6, label="Crackle")
	s.bus(sat(6, 9000, 40), comp(-16, 3, 5, 150), desert(4))


@sfx("loop_propeller", period=2.0)
def loop_propeller(s, v, rng):
	# Prop plane: a six-cylinder engine (three firings per rev) and a two-blade prop (two passes per
	# rev), so the drone beats between the blade buzz and the exhaust.
	p = 2.0
	ph = pphase(p, 39 * (1 + 0.006 * pwobble(p, rng, 2)))
	blade = partials(ph * 2, [1 / k ** 1.1 for k in range(1, 25)], rng)
	firing = partials(ph * 3, [1 / k ** 0.9 for k in range(1, 20)], rng)
	exhaust = pnoise(p, rng, -0.5, 100, 3000) * (0.5 + 0.5 * np.abs(np.sin(np.pi * 3 * ph)) ** 3)
	s.layer(blade, db=0, fx=[lp(2500)], label="Prop")
	s.layer(firing, db=-4, fx=[lp(1800), sat(6, 4000, 40)], label="Engine")
	s.layer(exhaust, db=-12, label="Exhaust")
	s.bus(desert(4))


@sfx("loop_rotor", period=2.0)
def loop_rotor(s, v, rng):
	# Helicopter: the blade chop ("whop") at 11 per second over a turbine whine and engine roar.
	p = 2.0
	t = pt(p)
	chop = lambda r: mix((knock(0.08, 0.016, 700, r, f0=70), 1.0),
		(burst(0.04, 0.008, 150, 1500, r, -1), 0.6))
	s.layer(pregular(p, 22, chop, rng), db=0, label="Chop")
	s.layer(pnoise(p, rng, -1.2, 60, 2500) * (0.85 + 0.15 * np.sin(2 * np.pi * pq(11, p) * t)), db=-8, label="Roar")
	s.layer(np.sin(2 * np.pi * pq(5200, p) * t) + 0.5 * np.sin(2 * np.pi * pq(6400, p) * t), db=-24, label="Turbine")
	s.bus(desert(4))


@sfx("loop_boat", period=2.0)
def loop_boat(s, v, rng):
	# Outboard motor: a raspy two-stroke buzz, exhaust burbling through water and hull slaps.
	p = 2.0
	ph = pphase(p, 85 * (1 + 0.02 * pwobble(p, rng, 3)))
	buzz = partials(ph, [1 / k ** 0.8 for k in range(1, 40)], rng) * (1 + 0.2 * pwobble(p, rng, 20))
	s.layer(buzz, db=0, fx=[lp(3500), sat(8, 4000, 50)], label="Two-stroke")
	s.layer(pnoise(p, rng, -1, 60, 500) * (0.4 + np.abs(np.sin(np.pi * ph)) ** 2), db=-6, label="Burble")
	s.layer(pnoise(p, rng, -0.5, 500, 6000) * np.clip(pwobble(p, rng, 3), 0, None) ** 2, db=-10, label="Water")
	s.bus(desert(4))


# --- Loops: places --------------------------------------------------------------------------------

@sfx("loop_haze", period=4.0, mono=False)
def loop_haze(s, v, rng):
	# Zero-g blue haze: an airy, softly shifting drone with twinkling shimmer, wide in stereo.
	p = 4.0
	t = pt(p)
	for pan, notes in ((-0.6, (45, 52, 64)), (0.6, (52, 59, 66))):
		pad = sum(np.sin(2 * np.pi * pq(mf(m), p) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * (i + 1) * t / p + rng.uniform(0, 6.3)))
			for i, m in enumerate(notes))
		s.layer(pad, db=-2, pan=pan, fx=[lp(1800)], label="Pad")
		tw = sum(np.sin(2 * np.pi * pq(f, p) * t) * np.clip(np.sin(2 * np.pi * c * t / p + rng.uniform(0, 6.3)), 0, None) ** 3
			for f, c in zip(rng.uniform(2400, 4200, 4), (3, 5, 7, 4)))
		s.layer(tw, db=-16, pan=pan, label="Twinkle")
		s.layer(pnoise(p, rng, -0.3, 1500, 8000) * (0.7 + 0.3 * pwobble(p, rng, 1)), db=-18, pan=pan, label="Air")
	s.bus(haze(40, 3.0))


@sfx("loop_forge", period=3.0)
def loop_forge(s, v, rng):
	# Forge fire: a low breathy roar, flickering flame, crackles and coals ticking.
	p = 3.0
	s.layer(pnoise(p, rng, -1.5, 40, 600) * (1 + 0.3 * pwobble(p, rng, 2)), db=0, label="Roar")
	s.layer(pnoise(p, rng, -0.8, 300, 2500) * np.abs(pwobble(p, rng, 9)), db=-8, label="Flicker")
	pop = lambda r: burst(r.uniform(0.002, 0.01), 0.002, 800, 8000, r, -0.3) * r.lognormal(0, 0.7)
	s.layer(pevents(p, rng, 75, pop), db=-4, label="Crackle")
	coal = lambda r: metal(r, 0.12, r.uniform(2600, 4500), 0.04, GLASS) * r.uniform(0.2, 1.0)
	s.layer(pevents(p, rng, 9, coal), db=-16, label="Coals")
	s.bus(garage(10))


@sfx("loop_garage", period=4.0, mono=False)
def loop_garage(s, v, rng):
	# Quiet garage room tone: soft air, a distant wall fan and a faint fluorescent hum.
	p = 4.0
	t = pt(p)
	for pan in (-0.7, 0.7):
		s.layer(pnoise(p, rng, -1.0, 30, 2500), db=-4, pan=pan, label="Room")
	fan_ph = pq(24, p) * t
	s.layer(partials(fan_ph, [1.0, 0.4, 0.2], rng), db=-10, fx=[lp(400)], pan=0.3, label="Fan hum")
	s.layer(pnoise(p, rng, -0.5, 200, 1500) * (0.8 + 0.2 * np.sin(2 * np.pi * fan_ph)), db=-10, pan=0.3, label="Fan air")
	s.layer(partials(pq(100, p) * t, [1.0, 0.3, 0.15], rng), db=-24, pan=-0.2, label="Lights")
	s.bus(garage(30, 1.0))


@sfx("loop_wind", period=4.0, mono=False)
def loop_wind(s, v, rng):
	# Desert wind: gusting, breathy noise with a faint whistle and blowing sand, each side its own.
	p = 4.0
	for pan in (-0.8, 0.8):
		gust = pwobble(p, rng, 1.5)
		w = tv_filter(pnoise(p, rng, -1.0), "bandpass", 450 + 300 * gust, 0.8) * (0.75 + 0.25 * gust)
		s.layer(w, db=0, pan=pan, label="Wind")
		wh = tv_filter(pnoise(p, rng), "bandpass", 1500 + 250 * pwobble(p, rng, 1), 14)
		s.layer(wh * np.clip(gust, 0, None), db=-18, pan=pan, label="Whistle")
		s.layer(pnoise(p, rng, 0, 4000, 10000) * np.clip(0.3 + gust, 0, None), db=-20, pan=pan, label="Sand")
	s.bus(desert(4))


@sfx("loop_ocean", period=4.0, mono=False)
def loop_ocean(s, v, rng):
	# Gentle waves on a beach: one small wave per loop on each side (offset), breaking, washing up
	# and fizzing back, over a constant distant surf.
	p = 4.0
	n = nsamp(p)
	u = np.arange(n) / n
	for pan, shift in ((-0.6, 0), (0.6, n // 2)):
		swell = np.exp(-(((u - 0.2 + 0.5) % 1 - 0.5) / 0.12) ** 2)
		crash = np.clip((u - 0.22) / 0.06, 0, 1) ** 2 * np.exp(-np.clip(u - 0.28, 0, None) / 0.12)
		wash = np.clip((u - 0.3) / 0.1, 0, 1) * np.clip((0.95 - u) / 0.5, 0, 1) ** 1.5
		swell, crash, wash = (np.tile(np.roll(e, shift), 3) for e in (swell, crash, wash))
		fizz = np.clip(0.6 + 0.4 * pwobble(p, rng, 30), 0, None)
		s.layer(pnoise(p, rng, -1.5, 40, 500) * swell, db=-4, pan=pan, label="Swell")
		s.layer(pnoise(p, rng, -0.7, 300, 8000) * crash, db=0, pan=pan, label="Break")
		s.layer(pnoise(p, rng, -0.2, 2000, 11000) * wash * fizz, db=-8, pan=pan, label="Wash")
	s.layer(pnoise(p, rng, -1.2, 80, 2500), db=-16, label="Surf")
	s.bus(desert(4))

# --- Offline rendering ------------------------------------------------------------------------------

def _fx_apply(x: np.ndarray, plugin: str, p: dict) -> np.ndarray:
	"""numpy stand-ins for the SoundCraft inserts (x: samples x channels)."""
	if plugin == "eq_1band":
		kind = {PEAK: "peak", HIGH_PASS: "highpass", LOW_PASS: "lowpass", BAND_PASS: "bandpass"}.get(p["type"], "peak")
		if p["type"] in (LOW_SHELF, HIGH_SHELF):
			kind, p = "peak", dict(p, q=0.5)
		b, a = rbj(kind, p["freq"], p["q"], p.get("gain", 0.0))
		return lfilter(b, a, x, axis=0)
	if plugin == "saturator":
		drive = 10 ** (p["drive"] / 20)
		y = np.tanh(x * drive) / np.tanh(drive)
		y = butter_f(y.T, "lowpass", min(p.get("tone", 20000), SR * 0.45)).T if p.get("tone", 20000) < 19000 else y
		m = p.get("mix", 100) / 100
		return x * (1 - m) + y * m
	if plugin == "compressor":
		env = np.abs(x).max(axis=1)
		rel = math.exp(-1 / (SR * p["release"] / 1000))
		env = lfilter([1 - rel], [1, -rel], env)
		lvl = 20 * np.log10(env + 1e-9)
		over = np.maximum(lvl - p["threshold"], 0)
		gain = 10 ** ((-over * (1 - 1 / p["ratio"]) + p.get("makeup", 0)) / 20)
		return x * gain[:, None]
	if plugin in ("room_reverb", "plate_reverb"):
		dec = p["decay"]
		pre = nsamp(p.get("pre_delay", 5) / 1000)
		ln = nsamp(dec * 1.5) + pre
		rng = np.random.default_rng(7)
		t = np.arange(ln) / SR
		ir = np.stack([colored(ln, rng, -0.3) for _ in range(2)], 1) * np.exp(-6.91 * t / dec)[:, None]
		ir[:pre] = 0
		ir = butter_f(ir.T, "lowpass", min(p.get("damping", 6000), SR * 0.45)).T
		ir = butter_f(ir.T, "highpass", max(p.get("low_cut", 20), 20)).T
		ir /= np.sqrt(np.sum(ir ** 2, axis=0, keepdims=True))
		wet = np.stack([fftconvolve(x[:, c % x.shape[1]], ir[:, c])[:len(x)] for c in range(2)], 1)
		dry = x if x.shape[1] == 2 else np.repeat(x, 2, 1)
		m = p["mix"] / 100
		return dry * (1 - m * 0.5) + wet * m * 0.5
	if plugin == "mod_delay":
		d = nsamp(p["time"] / 1000)
		y = x.copy()
		for k in range(1, 6):
			g = (p["feedback"] / 100) ** (k - 1) * p["mix"] / 100
			if d * k < len(x) and g > 0.01:
				y[d * k:] += x[:-d * k] * g
		return y
	return x


class OfflineSound:
	"""Same interface as Sound, rendered here with numpy (no SoundCraft session): layers with their
	inserts, level and pan, then the bus effects. Used with --offline."""

	def __init__(self, sc, name: str, length: float) -> None:
		self.name = name
		self.length = length
		self.mix = np.zeros((nsamp(length + 2.0), 2))
		self._bus = []

	def layer(self, x: np.ndarray, start: float = 0.0, *, db: float = 0.0, fx=(), pan: float = 0.0,
			label: str = "Layer") -> None:
		x = np.array(x, float)
		peak = np.max(np.abs(x))
		if not np.isfinite(peak) or peak == 0:
			raise ValueError(f"{self.name}: silent or invalid layer {label}")
		fade = min(nsamp(0.005), len(x))
		x[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))
		y = (x / peak * 0.5)[:, None]
		for plugin, params in fx:
			y = _fx_apply(y, plugin, params)
		y = y[:, 0] * 10 ** (db / 20)
		a = (pan + 1) * math.pi / 4
		i = nsamp(start)
		m = min(len(y), len(self.mix) - i)
		self.mix[i:i + m, 0] += y[:m] * math.cos(a) * math.sqrt(2)
		self.mix[i:i + m, 1] += y[:m] * math.sin(a) * math.sqrt(2)

	def bus(self, *fx) -> None:
		self._bus += list(fx)

	def bounce(self, session) -> np.ndarray:
		y = self.mix
		for plugin, params in self._bus:
			y = _fx_apply(y, plugin, params)
		return y[:nsamp(self.length)]


# --- Finishing ------------------------------------------------------------------------------------

def finish(x: np.ndarray, mono: bool, period: float | None) -> np.ndarray:
	"""DC removal, loop slicing or tail trim, mono fold and peak normalisation."""
	x = sosfilt(butter(2, 18, "highpass", fs=SR, output="sos"), x, axis=0)
	if period:
		p = nsamp(period)
		xf = nsamp(0.25)
		y = x[p:2 * p].copy()
		w = np.sin(np.linspace(0, np.pi / 2, xf))[:, None] ** 2
		y[:xf] = x[p:p + xf] * w + x[2 * p:2 * p + xf] * (1 - w)
	else:
		level = np.max(np.abs(x), axis=1)
		above = np.nonzero(level > level.max() * 10 ** (-60 / 20))[0]
		end = min(len(x), above[-1] + nsamp(0.03))
		y = x[:end].copy()
		fade = min(nsamp(0.015), end // 4)
		y[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None]
		y[:nsamp(0.0005)] *= np.linspace(0, 1, nsamp(0.0005))[:, None]
	if mono:
		y = y.mean(axis=1, keepdims=True)
	return y / np.max(np.abs(y)) * 10 ** (PEAK_DBFS / 20)


def loudness(y: np.ndarray) -> float:
	"""Short-term loudness in dB: the loudest 100 ms RMS window after an approximate K-weighting
	(2nd-order 60 Hz high-pass, +4 dB shelf above ~1.5 kHz)."""
	m = y.mean(axis=1) if y.ndim > 1 else y
	m = butter_f(m, "highpass", 60)
	b, a = rbj("peak", 4000, 0.5, 4.0)
	m = lfilter(b, a, m)
	w = nsamp(0.1)
	if len(m) < w:
		m = np.pad(m, (0, w - len(m)))
	power = np.convolve(m ** 2, np.ones(w) / w, "valid")
	return 10 * math.log10(power.max() + 1e-12)


def stats(path: Path, loop: bool) -> dict:
	x = read_wav(path)
	m = x.mean(axis=1)
	d = {"file": path.name, "seconds": round(len(x) / SR, 3), "channels": x.shape[1],
		"peak_db": round(20 * math.log10(np.max(np.abs(x)) + 1e-12), 2),
		"rms_db": round(20 * math.log10(np.sqrt(np.mean(m ** 2)) + 1e-12), 2),
		"clipped": int(np.sum(np.abs(x) >= 0.999))}
	if loop:
		steps = np.abs(np.diff(m))
		d["seam_step"] = round(float(abs(m[0] - m[-1]) / (np.percentile(steps, 99) + 1e-12)), 3)
	return d


def take_stems(name: str, takes: int) -> list[str]:
	return [name] + [f"{name}_{k}" for k in range(2, takes + 1)]


def build(sc: SoundCraft, name: str, sessions: Path | None) -> list[dict]:
	"""Builds every take of a sound. Takes are loudness-matched to the quietest one, so a random
	pick never jumps in level."""
	r = RECIPES[name]
	finished = []
	for take, stem in enumerate(take_stems(name, r["takes"])):
		rng = np.random.default_rng(list(f"{name}:{take}".encode()))
		s = (OfflineSound if sc is None else Sound)(sc, stem, r["length"])
		r["fn"](s, take, rng)
		raw = s.bounce(sessions / stem / f"{stem}.scraft" if sessions else None)
		finished.append((stem, finish(raw, r["mono"], r["period"]), rng))
	quietest = min(loudness(y) for _, y, _ in finished)
	out = []
	for stem, y, rng in finished:
		path = OUT_DIR / f"{stem}.wav"
		write_wav16(path, y * 10 ** ((quietest - loudness(y)) / 20), rng, loop=bool(r["period"]))
		out.append(stats(path, bool(r["period"])))
		print(json.dumps(out[-1]), flush=True)
	return out


def report(stems: list[str], out: Path) -> None:
	"""Per file: a linear waveform over a labelled log-frequency spectrogram (ffmpeg), for
	listening-by-eye checks."""
	out.mkdir(parents=True, exist_ok=True)
	for stem in stems:
		src = OUT_DIR / f"{stem}.wav"
		subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex",
			"[0:a]asplit[a][b];"
			"[a]aformat=channel_layouts=mono,showwavespic=s=1000x160:colors=0x40c0ff:scale=lin[w0];"
			"[b]aformat=channel_layouts=mono,showspectrumpic=s=1000x300:legend=1:scale=log:fscale=log"
			":start=30:stop=20000[s];"
			"[w0][s]scale2ref=w=iw:h=160[w][s2];[w][s2]vstack", "-frames:v", "1",
			str(out / f"{stem}.png")], check=True)


def main() -> int:
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument("--port", type=int, default=47123)
	ap.add_argument("--only", nargs="*", help="sound names to build (default: all)")
	ap.add_argument("--sessions", type=Path, help="also save each SoundCraft session under this folder")
	ap.add_argument("--report", type=Path, help="write a waveform/spectrogram PNG per file here")
	ap.add_argument("--keep-work", action="store_true", help=f"keep the source layers in {WORK_DIR}")
	ap.add_argument("--offline", action="store_true",
		help="render with the numpy stand-ins for SoundCraft's effects (no SoundCraft window)")
	args = ap.parse_args()
	names = args.only or list(RECIPES)
	unknown = [n for n in names if n not in RECIPES]
	if unknown:
		print(f"unknown sounds: {', '.join(unknown)}", file=sys.stderr)
		return 2
	OUT_DIR.mkdir(parents=True, exist_ok=True)
	sc = None if args.offline else SoundCraft(args.port)
	for name in names:
		build(sc, name, args.sessions)
	if args.report:
		report([st for nm in names for st in take_stems(nm, RECIPES[nm]["takes"])], args.report)
	if not args.keep_work and not args.sessions:
		shutil.rmtree(WORK_DIR, ignore_errors=True)
	return 0


if __name__ == "__main__":
	sys.exit(main())
