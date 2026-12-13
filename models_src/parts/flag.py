import sys, math
import numpy as np
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_cloth_a', color='#e0462b', rough=0.9)
material('m_cloth_b', color='#f3efe4', rough=0.9)
material('m_cloth_c', color='#2a5fb8', rough=0.9)
PX = -0.32
# pole + finial + base clamp
cylinder('pole', r=0.018, h=1.52, segments=8, at=(PX, 0.8, 0), mat='m_alu')
sphere('finial', r=0.03, segments=8, at=(PX, 1.57, 0), mat='m_brass' if False else 'm_yellow')
box('clamp', (0.1, 0.06, 0.09), bevel=0.01, bevel_segments=1, at=(PX, 0.03, 0), mat='m_dsteel')
box('clamp_jaw', (0.1, 0.02, 0.1), bevel=0.004, bevel_segments=1, at=(PX, 0.075, 0), mat='m_dsteel')
cylinder('clamp_screw', r=0.008, h=0.07, axis='x', segments=6, at=(PX + 0.07, 0.04, 0), mat='m_chrome')
box('clamp_t', (0.012, 0.05, 0.012), at=(PX + 0.105, 0.04, 0), mat='m_chrome')
for y in (1.45, 1.06):
    cylinder(f'ring{y}', r=0.024, h=0.02, segments=8, at=(PX, y, 0), mat='m_dsteel')
# cloth: 3 horizontal stripes, waved along X (amplitude grows away from the pole)
X0, X1 = PX + 0.02, 0.36


def wave(P):
    P = P.copy()
    u = (P[:, 0] - X0) / (X1 - X0)
    P[:, 2] += 0.04 * u * np.sin(u * 2.6 * np.pi + 0.3) + 0.012 * np.sin(P[:, 1] * 6.0) * u
    P[:, 1] -= 0.05 * u ** 2
    return P


H = 0.42 / 3
for i, m in enumerate(('m_cloth_a', 'm_cloth_b', 'm_cloth_c')):
    c = box(f'cloth{i}', (X1 - X0, H, 0.008), at=((X0 + X1) / 2, 1.46 - H / 2 - i * H, 0), mat=m)
    subdivide(c, 6)
    warp(c, wave, edge=10.0)
star = extrude('cloth_star', star2d(0.05, 0.022, 5), depth=0.012, plane='xy', mat='m_yellow').move(-0.1, 1.32, -0.006)
subdivide(star, 3)
warp(star, wave, edge=10.0)
merge('*', prefix='flag')
expect('*', size=(0.7, 1.6, 0.1), tol=0.05)
finish('flag')
