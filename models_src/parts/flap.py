import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_skin', color='#dcdad3', metal=0.25, rough=0.45)
# thick at the hinge (-Z), tapering to a sharp trailing edge (+Z)
prof = [(-0.115, 0.016), (-0.09, 0.019), (0.0, 0.012), (0.155, 0.001), (0.155, -0.001), (0.0, -0.01), (-0.09, -0.015), (-0.115, -0.012)]
extrude('flap', prof, depth=0.78, plane='zy', mat='m_skin', center=True)
for s in (-1, 1):
    extrude(f'cap{s}', prof, depth=0.01, plane='zy', mat='m_dark', center=True).move(s * 0.395, 0, 0)
# hinge knuckles on the -Z edge + pin
for i, x in enumerate((-0.3, 0.0, 0.3)):
    cylinder(f'knuckle{i}', r=0.02, h=0.08, axis='x', segments=8, at=(x, 0, -0.12), mat='m_steel')
    box(f'knuckle_strap{i}', (0.08, 0.004, 0.05), at=(x, 0.016, -0.1), mat='m_steel')
box('horn', (0.012, 0.012, 0.04), at=(0.15, -0.018, -0.09), mat='m_dark')
merge('*', prefix='flap')
expect('*', size=(0.8, 0.04, 0.28), tol=0.01)
finish('flap')
