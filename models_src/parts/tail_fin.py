import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_skin', color='#e9e7e1', metal=0.25, rough=0.45)
# fixed fin (front) and rudder (back) in the YZ plane, leading edge -Z, swept back
fin = [(-0.35, 0.03), (0.12, 0.03), (0.17, 0.62), (0.02, 0.62)]
rud = [(0.135, 0.03), (0.35, 0.03), (0.33, 0.6), (0.185, 0.6)]
extrude('fin', fin, depth=0.034, plane='zy', mat='m_skin', center=True).to(z=-0.35 + (0.17 + 0.35) / 2, y=0.325, anchor='center')
f = get('fin'); f.to(z=-0.35, anchor='back').to(y=0.03, anchor='bottom')  # placed by its own bbox
extrude('rudder', rud, depth=0.028, plane='zy', mat='m_red', center=True)
get('rudder').to(z=0.135, anchor='back').to(y=0.03, anchor='bottom')
# leading edge strip + tip cap
sweep('le_strip', rect2d(0.036, 0.01), [(0, 0.03, -0.345), (0, 0.62, 0.025)], mat='m_alu')
box('tip_cap', (0.04, 0.03, 0.33), bevel=0.008, bevel_segments=1, at=(0, 0.63, 0.17), mat='m_dark')
cylinder('tip_light', r=0.012, h=0.03, axis='z', segments=8, at=(0, 0.63, 0.34), mat='m_glow_white')
# hinge seam + knuckles
for i, y in enumerate((0.15, 0.32, 0.5)):
    cylinder(f'hinge{i}', r=0.012, h=0.05, axis='y', segments=8, at=(0, y, 0.135 + (y - 0.03) * 0.05 / 0.57), mat='m_steel')
# root mounting flange (base)
box('flange', (0.06, 0.03, 0.72), bevel=0.008, bevel_segments=1, at=(0, 0.015, 0.0), mat='m_dsteel')
r = cylinder('flange_bolt', r=0.007, h=0.006, axis='x', segments=6, at=(0.03, 0.015, -0.3), mat='m_bolt')
array(r, 7, step=(0, 0, 0.1), name='flange_bolt')
merge('*', prefix='fin')
expect('*', size=(0.06, 0.65, 0.7), tol=0.03)
finish('tail_fin')
