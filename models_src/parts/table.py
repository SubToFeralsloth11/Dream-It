import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
# top: 4 planks with small gaps + breadboard ends
for k in range(4):
    box(f'plank{k}', (1.1, 0.04, 0.168), bevel=0.005, bevel_segments=1, at=(0, 0.73, -0.2565 + k * 0.171),
        mat='m_wood' if k % 2 == 0 else 'm_wood_l')
for s in (-1, 1):
    box(f'breadboard{s}', (0.05, 0.04, 0.7), bevel=0.005, bevel_segments=1, at=(s * 0.575, 0.73, 0), mat='m_wood_d')
# apron
for s in (-1, 1):
    box(f'apron_z{s}', (1.0, 0.09, 0.025), at=(0, 0.665, s * 0.29), mat='m_wood_d')
    box(f'apron_x{s}', (0.025, 0.09, 0.56), at=(s * 0.5, 0.665, 0), mat='m_wood_d')
# legs (chamfered, slightly tapered)
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'leg{sx}{sz}', (0.065, 0.71, 0.065), bevel=0.008, bevel_segments=1, at=(sx * 0.5, 0.355, sz * 0.27), mat='m_wood_d')
# stretchers
for s in (-1, 1):
    box(f'stretch_x{s}', (0.03, 0.04, 0.5), at=(s * 0.5, 0.15, 0), mat='m_wood')
box('stretch_mid', (1.0, 0.04, 0.03), at=(0, 0.15, 0), mat='m_wood')
# dowel pegs on top
for s in (-1, 1):
    for k in range(3):
        cylinder(f'peg{s}{k}', r=0.008, h=0.004, segments=6, at=(s * 0.575, 0.75, -0.2 + 0.2 * k), mat='m_wood_l')
merge('*', prefix='table')
expect('*', size=(1.2, 0.75, 0.7), tol=0.02)
finish('table')
