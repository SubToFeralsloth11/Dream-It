import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
# rubber bar: chamfered profile (z, y) extruded along X; face toward -Z, mounts toward +Z
prof = [(-0.05, -0.05), (-0.035, -0.075), (0.05, -0.075), (0.05, 0.075), (-0.035, 0.075), (-0.05, 0.05)]
extrude('bar', prof, depth=0.92, plane='zy', center=True, mat='m_rubber').move(0, 0, -0.04)   # z -0.09 .. 0.01
small = [(z * 0.8, y * 0.8) for z, y in prof]
for s in (-1, 1):
    extrude(f'cap{s}', small, depth=0.045, plane='zy', center=True, mat='m_rubber').move(s * 0.4775, 0, -0.042)
# grooves + reflective stripe on the face
for k in (-1, 1):
    box(f'groove{k}', (0.9, 0.012, 0.012), at=(0, k * 0.035, -0.091), mat='m_rubber2')
box('stripe', (0.7, 0.016, 0.006), at=(0, 0.0, -0.091), mat='m_yellow')
# steel mounts behind (+Z)
for s in (-1, 1):
    box(f'mount_arm{s}', (0.06, 0.08, 0.06), bevel=0.006, bevel_segments=1, at=(s * 0.3, 0, 0.025), mat='m_steel')
    box(f'mount_plate{s}', (0.12, 0.14, 0.012), bevel=0.003, bevel_segments=1, at=(s * 0.3, 0, 0.056), mat='m_steel')
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f'mount_bolt{s}{sx}{sy}', r=0.008, h=0.008, axis='z', segments=6, at=(s * 0.3 + sx * 0.042, sy * 0.05, 0.064),
                     mat='m_bolt')
merge('*', prefix='bumper')
expect('*', size=(1.0, 0.16, 0.16), tol=0.02)
finish('bumper')
