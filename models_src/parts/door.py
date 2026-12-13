import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_door', color='#9a6a40', rough=0.7)
material('m_door_d', color='#7c5230', rough=0.75)
material('m_brass', color='#c9a44a', metal=0.9, rough=0.3)
box('slab', (0.9, 2.0, 0.044), bevel=0.004, bevel_segments=1, mat='m_door')
# raised panels on both faces (2 columns x 3 rows) with a recessed border
for s in (-1, 1):
    for c in (-1, 1):
        for r, (y, h) in enumerate(((0.55, 0.62), (0.0, 0.28), (-0.55, 0.62))):
            box(f'panel{s}{c}{r}', (0.3, h, 0.008), bevel=0.003, bevel_segments=1, at=(c * 0.2, y, s * 0.026), mat='m_door_d')
            box(f'panel_in{s}{c}{r}', (0.24, h - 0.06, 0.012), bevel=0.004, bevel_segments=1, at=(c * 0.2, y, s * 0.026), mat='m_door')
# knob + rose on both sides (right side), keyhole
for s in (-1, 1):
    cylinder(f'rose{s}', r=0.03, h=0.006, axis='z', segments=10, at=(0.36, 0.0, s * 0.025), mat='m_brass')
    cylinder(f'neck{s}', r=0.008, h=0.02, axis='z', segments=8, at=(0.36, 0.0, s * 0.036), mat='m_brass')
    sphere(f'knob{s}', size=(0.05, 0.05, 0.03), segments=10, at=(0.36, 0.0, s * 0.055), mat='m_brass')
    box(f'keyhole{s}', (0.008, 0.02, 0.004), at=(0.36, -0.06, s * 0.023), mat='m_black')
# hinges on the left edge
for k, y in enumerate((0.75, 0.0, -0.75)):
    box(f'hinge{k}', (0.004, 0.1, 0.03), at=(-0.452, y, 0), mat='m_brass')
    cylinder(f'hinge_barrel{k}', r=0.008, h=0.1, segments=8, at=(-0.455, y, 0.024), mat='m_brass')
merge('*', prefix='door')
expect('*', size=(0.9, 2.0, None), tol=0.02)
finish('door')
