import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
# seat (faces -Z, backrest at +Z)
box('seat', (0.45, 0.035, 0.44), bevel=0.006, bevel_segments=1, at=(0, 0.4325, -0.03), mat='m_wood')
box('seat_seam', (0.004, 0.036, 0.42), at=(0, 0.433, -0.03), mat='m_wood_d')
# legs: front straight, back legs run up into the backrest (slightly raked)
for s in (-1, 1):
    box(f'leg_f{s}', (0.04, 0.415, 0.04), bevel=0.005, bevel_segments=1, at=(s * 0.195, 0.2075, -0.21), mat='m_wood_d')
    box(f'leg_b{s}', (0.04, 0.9, 0.04), bevel=0.005, bevel_segments=1, at=(s * 0.195, 0.45, 0.2), mat='m_wood_d').rotate(x=4, about=(s * 0.195, 0.0, 0.2))
    box(f'rail_side{s}', (0.025, 0.05, 0.38), at=(s * 0.195, 0.385, -0.005), mat='m_wood_d')
    box(f'stretch{s}', (0.02, 0.025, 0.38), at=(s * 0.195, 0.12, -0.005), mat='m_wood_d')
box('rail_front', (0.37, 0.05, 0.025), at=(0, 0.385, -0.21), mat='m_wood_d')
box('rail_back', (0.37, 0.05, 0.025), at=(0, 0.385, 0.2), mat='m_wood_d')
# backrest: top rail + 3 vertical slats (follow the rake)
box('back_top', (0.42, 0.09, 0.03), bevel=0.006, bevel_segments=1, at=(0, 0.83, 0.205), mat='m_wood')
for k in (-1, 0, 1):
    box(f'back_slat{k}', (0.05, 0.31, 0.018), bevel=0.003, bevel_segments=1, at=(k * 0.1, 0.63, 0.205), mat='m_wood')
box('back_low', (0.37, 0.04, 0.025), at=(0, 0.48, 0.205), mat='m_wood')
select('back_*').rotate(x=4, about=(0, 0.0, 0.2))
merge('*', prefix='chair')
expect('*', size=(0.45, 0.9, 0.5), tol=0.04)
finish('chair')
