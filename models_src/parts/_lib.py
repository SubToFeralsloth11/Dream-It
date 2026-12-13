"""Shared materials + helpers for Dream It part models."""
from modelz import *

OUT = '/Users/lastminuteplays/Code/Dream It/game/assets/models/'


def mats():
    material('m_rubber', color='#26272b', rough=0.9)
    material('m_rubber2', color='#34363b', rough=0.85)
    material('m_steel', color='#9aa1a8', metal=0.8, rough=0.35)
    material('m_dsteel', color='#5d636b', metal=0.75, rough=0.45)
    material('m_chrome', color='#d8dde2', metal=1.0, rough=0.12)
    material('m_alu', color='#c4c9cf', metal=0.7, rough=0.3)
    material('m_bolt', color='#7c8188', metal=0.85, rough=0.3)
    material('m_wood', color='#a9774a', rough=0.75)
    material('m_wood_d', color='#7a5131', rough=0.8)
    material('m_wood_l', color='#c79a66', rough=0.75)
    material('m_red', color='#c8322b', metal=0.2, rough=0.45)
    material('m_orange', color='#ef7a1a', rough=0.5)
    material('m_yellow', color='#f2c21b', rough=0.5)
    material('m_blue', color='#2f6fcf', metal=0.2, rough=0.45)
    material('m_white', color='#ecebe6', rough=0.5)
    material('m_black', color='#1c1d20', rough=0.6)
    material('m_dark', color='#3a3e44', metal=0.4, rough=0.5)
    material('m_fabric', color='#2b2e35', rough=0.95)
    material('m_glow_blue', color='#7fd8ff', emissive='#39b8ff')
    material('m_glow_orange', color='#ffb36b', emissive='#ff7a1f')
    material('m_glow_red', color='#ff4a3a', emissive='#ff2010')
    material('m_glow_white', color='#fff7df', emissive='#fff1c4')
    material('m_glass', color='#a8d4e6', metal=0.1, rough=0.05, opacity=0.35)


def setup(q=10):
    ground_plane(False)
    quality(q)
    mats()


def finish(id_, axes='xyz', pivot=None):
    """Center the whole model on the origin (only along `axes`) and export.
    pivot = {'y': v}: that axis is shifted so world coordinate v lands on 0 instead (spin axis through origin)."""
    s = select('*')
    c = s.center
    pivot = pivot or {}
    d = []
    for i, a in enumerate('xyz'):
        if a in pivot:
            d.append(-pivot[a])
        elif a in axes:
            d.append(-c[i])
        else:
            d.append(0.0)
    s.move(*d)
    export(OUT + id_ + '.glb')


def merge(*items, prefix=None):
    """Join the given parts per material (fewer meshes / draw calls in game). Returns new names."""
    by = {}
    for p in parts_of(*items):
        by.setdefault(p.mat, []).append(p)
    names = []
    for m, ps in by.items():
        t = ps[0]
        if len(ps) > 1:
            join(t, *ps[1:])
        if prefix:
            t.rename(f'{prefix}_{m}')
        names.append(t.name)
    return names


def make_tire(name, R, Rin, W, n=16, rows=2, lug=0.02, seg=16, mat='m_rubber', lug_mat='m_rubber2',
              chev=0.0, lug_len=0.55, x=0.0):
    """Tire around the X axis: chamfered body (outer radius R-lug) + tread lug rows reaching R."""
    import math
    Rb = R - lug
    c = min(W * 0.12, (Rb - Rin) * 0.3)
    prof = [(Rin, x - W / 2 + c * 0.4), (Rb - c, x - W / 2), (Rb - c * 0.25, x - W / 2 + c * 0.6),
            (Rb, x - W / 2 + c * 1.2), (Rb, x + W / 2 - c * 1.2), (Rb - c * 0.25, x + W / 2 - c * 0.6),
            (Rb - c, x + W / 2), (Rin, x + W / 2 - c * 0.4)]
    body = revolve(name, prof, axis='x', segments=seg, mat=mat)
    out = [body]
    if lug > 0 and rows > 0:
        sink = Rb * (1 - math.cos(math.pi / seg)) + 0.003
        rw = (W - 2 * c * 0.6) / rows
        tl = 2 * math.pi * Rb / n * lug_len
        for i in range(rows):
            xo = x - W / 2 + c * 0.6 + rw * (i + 0.5)
            b = box(f'{name}_lug{i}', (rw * 0.86, lug + sink, tl), bevel=min(lug, tl) * 0.25,
                    bevel_segments=1, mat=lug_mat, at=(xo, Rb + (lug - sink) / 2, 0))
            if chev:
                b.rotate(y=chev if i % 2 == 0 else -chev)
            if i % 2:
                b.rotate(x=180 / n, about=(0, 0, 0))
            out += radial(b, n, axis='x', name=f'{name}_lug{i}')
    return out


def make_blade(name, r0, L, rw, mw, tw, thick, pitch=20.0, twist_deg=0.0, mat='m_dark', z=0.0):
    """Flat faceted blade along +Y from radius r0 to r0+L, thickness along Z, pitched about Y."""
    pts = [(rw / 2, r0), (mw / 2, r0 + 0.35 * L), (tw / 2, r0 + 0.85 * L), (tw * 0.25, r0 + L),
           (-tw * 0.25, r0 + L), (-tw / 2, r0 + 0.85 * L), (-mw / 2, r0 + 0.35 * L), (-rw / 2, r0)]
    b = extrude(name, pts, depth=thick, plane='xy', mat=mat).move(0, 0, z - thick / 2)
    if twist_deg:
        import numpy as np
        subdivide(b, 4)

        def tw(P):
            P = P.copy()
            a = np.radians(twist_deg) * np.clip((P[:, 1] - r0) / L, 0, 1)
            x, zz = P[:, 0].copy(), P[:, 2] - z
            P[:, 0] = x * np.cos(a) + zz * np.sin(a)
            P[:, 2] = z - x * np.sin(a) + zz * np.cos(a)
            return P
        warp(b, tw, edge=10.0)
    b.rotate(y=pitch, about=(0, 0, z))
    return b


def airfoil(chord, thick, n=7, up=1.15, z0=0.0):
    """Faceted airfoil (z, y) points: leading edge at z0 - chord/2 (-Z), trailing edge at +Z.
    Returns (points, top_y(z) function)."""
    import math

    def yt(x):
        return thick / 0.2 * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    xs = [0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]
    lo = 2.0 - up
    top = [(z0 - chord / 2 + x * chord, yt(x) * up) for x in xs]
    bot = [(z0 - chord / 2 + x * chord, -yt(x) * lo) for x in reversed(xs[1:-1])]
    pts = top + bot
    # orient CCW in (z, y)
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if a < 0:
        pts = pts[::-1]

    def top_y(z):
        x = min(max((z - (z0 - chord / 2)) / chord, 0.0), 1.0)
        return yt(x) * up
    return pts, top_y


def bolts_ring(name, n, R, r, h, axis='x', at=(0, 0, 0), mat='m_bolt', seg=6):
    """Hex bolt heads arranged in a ring around `axis` through `at`."""
    x, y, z = at
    if axis == 'x':
        b = cylinder(name, r=r, h=h, axis='x', segments=seg, at=(x, y + R, z), mat=mat)
    elif axis == 'y':
        b = cylinder(name, r=r, h=h, axis='y', segments=seg, at=(x, y, z + R), mat=mat)
    else:
        b = cylinder(name, r=r, h=h, axis='z', segments=seg, at=(x, y + R, z), mat=mat)
    return radial(b, n, axis=axis, center=at, name=name)
