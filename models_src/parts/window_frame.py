import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_frame', color='#e9e4d8', rough=0.6)
D = 0.07
# outer frame
box('frame_t', (1.0, 0.07, D), bevel=0.006, bevel_segments=1, at=(0, 0.965, 0), mat='m_frame')
box('frame_b', (1.0, 0.07, D), bevel=0.006, bevel_segments=1, at=(0, 0.075, 0), mat='m_frame')
for s in (-1, 1):
    box(f'frame_s{s}', (0.07, 0.96, D), bevel=0.006, bevel_segments=1, at=(s * 0.465, 0.52, 0), mat='m_frame')
# mullions (cross) dividing 4 panes
box('mullion_v', (0.04, 0.85, 0.05), bevel=0.004, bevel_segments=1, at=(0, 0.52, 0), mat='m_frame')
box('mullion_h', (0.86, 0.04, 0.05), bevel=0.004, bevel_segments=1, at=(0, 0.52, 0), mat='m_frame')
# glass panes
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f'glass{sx}{sy}', (0.4, 0.4, 0.008), at=(sx * 0.215, 0.52 + sy * 0.215, 0), mat='m_glass')
        # glazing beads
        for k in (-1, 1):
            box(f'bead_h{sx}{sy}{k}', (0.41, 0.012, 0.012), at=(sx * 0.215, 0.52 + sy * 0.215 + k * 0.2, 0.012), mat='m_frame')
            box(f'bead_v{sx}{sy}{k}', (0.012, 0.41, 0.012), at=(sx * 0.215 + k * 0.2, 0.52 + sy * 0.215, 0.012), mat='m_frame')
# sill (sticks out to the front)
box('sill', (1.0, 0.04, 0.1), bevel=0.008, bevel_segments=1, at=(0, 0.02, 0.015), mat='m_wood')
box('sill_drip', (0.9, 0.012, 0.012), at=(0, 0.0, 0.055), mat='m_wood_d')
# latch
box('latch', (0.03, 0.05, 0.02), at=(0.03, 0.6, 0.03), mat='m_chrome')
merge('*', prefix='window')
expect('*', size=(1.0, 1.0, 0.1), tol=0.02)
finish('window_frame')
