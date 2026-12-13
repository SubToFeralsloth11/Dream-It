import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_pad', color='#2f5d8a', rough=0.9)
material('m_pad_seam', color='#1f3c5a', rough=0.9)
material('m_tube', color='#2b2d31', metal=0.6, rough=0.4)
# metal frame: two side frames (sweep tubes) + cross bars
for s in (-1, 1):
    x = s * 0.47
    sweep(f'frame_side{s}', circle2d(0.018, 6),
          [(x, 0.0, -0.24), (x, 0.36, -0.24), (x, 0.38, -0.2), (x, 0.38, 0.17), (x, 0.4, 0.2), (x, 0.79, 0.245)], mat='m_tube')
    sweep(f'frame_leg{s}', circle2d(0.018, 6), [(x, 0.0, 0.2), (x, 0.38, 0.2)], mat='m_tube')
    box(f'foot{s}', (0.06, 0.012, 0.5), bevel=0.003, bevel_segments=1, at=(x, 0.006, -0.02), mat='m_tube')
    box(f'armrest{s}', (0.05, 0.03, 0.3), bevel=0.008, bevel_segments=1, at=(x, 0.58, 0.0), mat='m_tube')
    box(f'arm_post{s}', (0.03, 0.2, 0.03), at=(x, 0.48, -0.12), mat='m_tube')
for z in (-0.2, 0.17):
    sweep(f'cross{z}', circle2d(0.015, 6), [(-0.47, 0.37, z), (0.47, 0.37, z)], mat='m_tube')
sweep('cross_back', circle2d(0.015, 6), [(-0.47, 0.7, 0.233), (0.47, 0.7, 0.233)], mat='m_tube')
# two seat pads + two back pads (2 persons)
for s in (-1, 1):
    box(f'seat_pad{s}', (0.44, 0.08, 0.42), bevel=0.02, bevel_segments=1, at=(s * 0.225, 0.43, -0.02), mat='m_pad')
    box(f'seat_seam{s}', (0.38, 0.004, 0.006), at=(s * 0.225, 0.4705, -0.12), mat='m_pad_seam')
    box(f'seat_seam2{s}', (0.38, 0.004, 0.006), at=(s * 0.225, 0.4705, 0.08), mat='m_pad_seam')
    box(f'back_pad{s}', (0.44, 0.3, 0.07), bevel=0.02, bevel_segments=1, at=(s * 0.225, 0.63, 0.2), mat='m_pad').rotate(x=6)
merge('*', prefix='bench')
expect('*', size=(1.0, 0.8, 0.55), tol=0.05)
finish('bench_seat')
