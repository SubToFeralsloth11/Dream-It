import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_zinc', color='#b4b9bf', metal=0.85, rough=0.35)
T = 0.006
hp = box('plate_h', (0.12, T, 0.05), bevel=0.002, bevel_segments=1, at=(0, -0.06 + T / 2, 0), mat='m_zinc')
vp = box('plate_v', (T, 0.12, 0.05), bevel=0.002, bevel_segments=1, at=(-0.06 + T / 2, 0, 0), mat='m_zinc')
# gusset
extrude('gusset', [(-0.057, -0.057), (-0.0, -0.057), (-0.057, 0.0)], depth=0.006, plane='xy', mat='m_zinc').move(0, 0, -0.003)
holes_h = [cylinder(f'hh{i}', r=0.0055, h=0.03, segments=8, at=(x, -0.06, 0)) for i, x in enumerate((0.0, 0.035))]
holes_v = [cylinder(f'hv{i}', r=0.0055, h=0.03, axis='x', segments=8, at=(-0.06, y, 0)) for i, y in enumerate((0.0, 0.035))]
cut(hp, *holes_h)
cut(vp, *holes_v)
# bolts in all 4 holes (hex head + washer + shank)
for i, x in enumerate((0.0, 0.035)):
    cylinder(f'washer_h{i}', r=0.009, h=0.0015, segments=8, at=(x, -0.06 + T + 0.00075, 0), mat='m_steel')
    cylinder(f'bolt_h{i}', r=0.0075, h=0.004, segments=6, at=(x, -0.06 + T + 0.0035, 0), mat='m_bolt')
    cylinder(f'shank_h{i}', r=0.004, h=T, segments=6, at=(x, -0.06 + T / 2, 0), mat='m_bolt')
for i, y in enumerate((0.0, 0.035)):
    cylinder(f'washer_v{i}', r=0.009, h=0.0015, axis='x', segments=8, at=(-0.06 + T + 0.00075, y, 0), mat='m_steel')
    cylinder(f'bolt_v{i}', r=0.0075, h=0.004, axis='x', segments=6, at=(-0.06 + T + 0.0035, y, 0), mat='m_bolt')
    cylinder(f'shank_v{i}', r=0.004, h=T, axis='x', segments=6, at=(-0.06 + T / 2, y, 0), mat='m_bolt')
merge('*', prefix='bracket')
expect('*', size=(0.12, 0.12, 0.05), tol=0.005)
finish('l_bracket')
