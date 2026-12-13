import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(10)
material('m_plank', color='#b07a48', rough=0.8)
material('m_plank_d', color='#8a5a33', rough=0.8)
material('m_paint', color='#2f6c8f', rough=0.6)
H = 0.55
L = 2.6


def planform(y, inset=0.0, n=9):
    t = y / H
    hw = 0.2 + 0.38 * t ** 0.6 - inset
    zb = -1.12 - 0.18 * t + inset * 1.6  # raked stem
    zs = 1.22 + 0.08 * t - inset  # raked transom
    side = []
    for i in range(n + 1):
        u = i / n
        z = zb + (zs - zb) * u
        w = hw * (math.sin(min(1.0, u / 0.55) * math.pi / 2) ** 0.85) * (1 - 0.22 * max(0.0, (u - 0.6) / 0.4) ** 1.5)
        side.append((max(w, 0.004), z))
    right = [(w, z) for w, z in side]
    left = [(-w, z) for w, z in reversed(side)]
    return right + left  # (x, z) pts, bow -> stern starboard, stern -> bow port


ys = [0.04, 0.12, 0.22, 0.33, 0.44, H]
outer = loft('hull', [(y, planform(y)) for y in ys], points=40, mat='m_plank')
inner = loft('hull_in', [(y + 0.04, planform(y + 0.04, inset=0.03)) for y in ys[:-1]] + [(H + 0.05, planform(H, inset=0.03))],
             points=40)
cut(outer, inner)
# clinker strake laps (plank lines) along the outside
for k, y in enumerate(ys[1:-1]):
    pts = [(x * 1.012, y, z) for x, z in planform(y)]
    sweep(f'strake{k}', rect2d(0.012, 0.02), pts, closed=True, mat='m_plank_d')
# gunwale rail
pts = [(x * 1.01, H - 0.012, z) for x, z in planform(H - 0.012)]
sweep('gunwale', rect2d(0.03, 0.03), pts, closed=True, mat='m_plank_d')
# keel + stem post + skeg
box('keel', (0.05, 0.045, 2.3), bevel=0.01, bevel_segments=1, at=(0, 0.03, 0.05), mat='m_plank_d')
sweep('stem', rect2d(0.05, 0.04), [(0, 0.05, -1.11), (0, 0.3, -1.22), (0, H + 0.0, -1.29)], mat='m_plank_d')
# transom board
box('transom', (0.42, 0.3, 0.04), at=(0, 0.38, 1.265), mat='m_plank').rotate(x=-8)
# inside: floor boards, ribs, thwart bench, stern seat
box('floor', (0.34, 0.02, 1.6), at=(0, 0.09, 0.05), mat='m_plank')
for i, z in enumerate((-0.6, -0.2, 0.2, 0.6)):
    sweep(f'rib{i}', rect2d(0.025, 0.02), [(-0.43, 0.48, z), (-0.32, 0.2, z), (0, 0.1, z), (0.32, 0.2, z), (0.43, 0.48, z)],
          mat='m_plank_d')
box('thwart', (1.0, 0.035, 0.24), bevel=0.008, bevel_segments=1, at=(0, 0.4, 0.0), mat='m_plank')
box('stern_seat', (0.78, 0.035, 0.3), bevel=0.008, bevel_segments=1, at=(0, 0.38, 0.95), mat='m_plank')
for s in (-1, 1):
    box(f'thwart_knee{s}', (0.04, 0.1, 0.04), at=(s * 0.45, 0.45, 0.0), mat='m_plank_d')
    cylinder(f'oarlock{s}', r=0.012, h=0.04, segments=6, at=(s * 0.52, H + 0.005, 0.32), mat='m_bolt')
    torus(f'oarlock_ring{s}', R=0.02, r=0.005, axis='x', segments=8, ring_segments=4, at=(s * 0.52, H + 0.03, 0.32), mat='m_bolt')
box('bow_ring', (0.02, 0.04, 0.04), at=(0, 0.42, -1.27), mat='m_bolt')
merge('*', prefix='hull')
expect('*', size=(1.2, 0.55, 2.6), tol=0.08)
finish('boat_hull')
