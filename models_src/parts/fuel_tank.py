import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_can', color='#b8261d', metal=0.35, rough=0.45)
box('body', (0.35, 0.37, 0.15), bevel=0.02, bevel_segments=1, at=(0, 0.185, 0), mat='m_can')
box('weld_seam', (0.354, 0.374, 0.01), bevel=0.004, bevel_segments=1, at=(0, 0.185, 0), mat='m_can')
# embossed X on both faces
for s in (-1, 1):
    for a in (1, -1):
        box(f'x{s}{a}', (0.4, 0.035, 0.01), at=(0, 0.185, s * 0.077), mat='m_can').rotate(z=a * 46.5)
    box(f'frame_t{s}', (0.3, 0.02, 0.01), at=(0, 0.33, s * 0.077), mat='m_can')
    box(f'frame_b{s}', (0.3, 0.02, 0.01), at=(0, 0.04, s * 0.077), mat='m_can')
    box(f'frame_l{s}', (0.02, 0.29, 0.01), at=(-0.15, 0.185, s * 0.077), mat='m_can')
    box(f'frame_r{s}', (0.02, 0.29, 0.01), at=(0.15, 0.185, s * 0.077), mat='m_can')
for k in (-1, 1):
    trim(f'x{-1}{k}', 'x', 0.15, keep='below'); trim(f'x{-1}{k}', 'x', -0.15, keep='above')
    trim(f'x{1}{k}', 'x', 0.15, keep='below'); trim(f'x{1}{k}', 'x', -0.15, keep='above')
    for s in (-1, 1):
        trim(f'x{s}{k}', 'y', 0.33, keep='below'); trim(f'x{s}{k}', 'y', 0.04, keep='above')
# triple handle on top (3 bars between 4 posts)
for k, x in enumerate((-0.075, 0.0, 0.075)):
    box(f'handle_post{k}', (0.02, 0.07, 0.03), at=(x - 0.0375 if k == 0 else x - 0.0375, 0.4, 0), mat='m_can')
box('handle_post3', (0.02, 0.07, 0.03), at=(0.1125, 0.4, 0), mat='m_can')
sweep('handle_bar', circle2d(0.012, 6), [(-0.12, 0.43, 0), (0.12, 0.43, 0)], mat='m_can')
# spout cap with locking lever at a top corner
cylinder('spout', r=0.03, h=0.03, segments=8, at=(-0.13, 0.385, 0), mat='m_can')
cylinder('cap', r=0.034, h=0.02, segments=8, at=(-0.13, 0.405, 0), mat='m_dsteel')
box('cap_lever', (0.07, 0.012, 0.02), at=(-0.1, 0.42, 0.0), mat='m_dsteel').rotate(z=-15)
box('air_vent', (0.03, 0.01, 0.03), at=(0.14, 0.375, 0.0), mat='m_dsteel')
text('fuel_label', 'FUEL', height=0.03, depth=0.003, mat='m_yellow').to(x=0, y=0.0, z=0.0)
get('fuel_label').to(x=0, y=0.295, z=0.074, anchor='back')
trim('fuel_label', 'z', 1.0, keep='below')
merge('*', prefix='can')
expect('*', size=(0.35, 0.45, 0.17), tol=0.04)
finish('fuel_tank')
