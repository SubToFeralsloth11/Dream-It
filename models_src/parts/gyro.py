import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_case', color='#3d6f8f', metal=0.4, rough=0.45)
# base box with vents
box('base', (0.35, 0.09, 0.35), bevel=0.012, bevel_segments=1, at=(0, -0.13, 0), mat='m_case')
for s in (-1, 1):
    for k in range(5):
        box(f'vent_z{s}{k}', (0.03, 0.05, 0.006), at=(-0.1 + k * 0.05, -0.13, s * 0.175), mat='m_black')
        box(f'vent_x{s}{k}', (0.006, 0.05, 0.03), at=(s * 0.175, -0.13, -0.1 + k * 0.05), mat='m_black')
box('display', (0.08, 0.004, 0.05), at=(0.09, -0.0845, 0.11), mat='m_glow_blue')
# cage: 4 posts + top frame
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'post{sx}{sz}', (0.022, 0.26, 0.022), bevel=0.004, bevel_segments=1, at=(sx * 0.15, 0.045, sz * 0.15), mat='m_dsteel')
for s in (-1, 1):
    box(f'top_x{s}', (0.32, 0.02, 0.022), at=(0, 0.165, s * 0.15), mat='m_dsteel')
    box(f'top_z{s}', (0.022, 0.02, 0.32), at=(s * 0.15, 0.165, 0), mat='m_dsteel')
box('top_bar', (0.32, 0.02, 0.03), at=(0, 0.165, 0), mat='m_dsteel')
cylinder('bearing_top', r=0.03, h=0.03, segments=10, at=(0, 0.14, 0), mat='m_steel')
cylinder('bearing_bot', r=0.035, h=0.03, segments=10, at=(0, -0.07, 0), mat='m_steel')
merge('base', 'vent*', 'display', 'post*', 'top_*', 'bearing*', prefix='frame')
# rotor ring (spin about Y)
cylinder('rotor_shaft', r=0.012, h=0.2, segments=8, at=(0, 0.035, 0), mat='m_chrome')
revolve('rotor_ring', [(0.09, 0.0), (0.125, 0.0), (0.13, 0.012), (0.13, 0.038), (0.125, 0.05), (0.09, 0.05), (0.085, 0.025)],
        segments=16, mat='m_orange').move(0, 0.01, 0)
cylinder('rotor_hub', r=0.03, h=0.04, segments=10, at=(0, 0.035, 0), mat='m_steel')
sp = box('rotor_spoke', (0.07, 0.012, 0.02), at=(0.06, 0.035, 0), mat='m_steel')
radial(sp, 4, axis='y', name='rotor_spoke')
for k in range(4):
    box(f'rotor_mark{k}', (0.004, 0.03, 0.02), at=(0.131, 0.035, 0), mat='m_black').rotate(y=k * 90 + 45, about=(0, 0.035, 0))
merge('rotor_*', prefix='rotor')
group('spin', 'rotor_*')
expect('*', size=(0.35, 0.35, 0.35), tol=0.02)
finish('gyro')
