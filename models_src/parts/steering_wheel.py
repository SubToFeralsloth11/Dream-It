import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_grip', color='#2a2522', rough=0.85)
# wheel (spin around Z through the origin), face toward +Z
torus('rim', R=0.18, r=0.02, axis='z', segments=16, ring_segments=6, mat='m_grip')
torus('rim_mark', R=0.18, r=0.0215, axis='z', segments=16, ring_segments=6, mat='m_yellow')
trim('rim_mark', 'y', 0.165, keep='above')
for s in (-1, 1):
    sp = box(f'spoke{s}', (0.13, 0.03, 0.012), bevel=0.004, bevel_segments=1, at=(s * 0.105, -0.01, 0.0), mat='m_alu')
sp = box('spoke_d', (0.03, 0.13, 0.012), bevel=0.004, bevel_segments=1, at=(0, -0.105, 0.0), mat='m_alu')
cylinder('hub', r=0.05, h=0.04, axis='z', segments=10, at=(0, 0, -0.005), mat='m_dark')
cylinder('horn_pad', r=0.04, h=0.012, axis='z', segments=10, at=(0, 0, 0.018), mat='m_red')
bolts_ring('hub_bolt', 6, 0.045, 0.005, 0.01, axis='z', at=(0, 0, 0.012))
merge('rim', 'rim_mark', 'spoke*', 'hub', 'horn_pad', 'hub_bolt*', prefix='wheel')
group('spin', 'wheel_*')
# column toward -Z, elbow down to a base plate
cylinder('column', r=0.025, h=0.21, axis='z', segments=8, at=(0, 0, -0.13), mat='m_steel')
cylinder('column_shroud', r=0.04, h=0.1, axis='z', segments=8, at=(0, 0, -0.09), mat='m_black')
box('stalk', (0.07, 0.012, 0.012), at=(0.07, 0.01, -0.07), mat='m_black')
box('elbow', (0.07, 0.07, 0.07), bevel=0.01, bevel_segments=1, at=(0, 0, -0.255), mat='m_dsteel')
box('leg', (0.05, 0.2, 0.05), bevel=0.008, bevel_segments=1, at=(0, -0.135, -0.255), mat='m_dsteel')
box('base_plate', (0.18, 0.015, 0.12), bevel=0.004, bevel_segments=1, at=(0, -0.2425, -0.255), mat='m_dsteel')
for sx in (-1, 1):
    for sz in (-1, 1):
        cylinder(f'base_bolt{sx}{sz}', r=0.008, h=0.008, segments=6, at=(sx * 0.07, -0.231, -0.255 + sz * 0.04), mat='m_bolt')
merge('column*', 'stalk', 'elbow', 'leg', 'base_plate', 'base_bolt*', prefix='mount')
expect('*', size=(0.4, 0.45, 0.35), tol=0.03)
finish('steering_wheel', axes='z')
