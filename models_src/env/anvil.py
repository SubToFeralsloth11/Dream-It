import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
material('anvil_iron', color='#3a3d42', metal=0.85, rough=0.45)
material('anvil_face', color='#aab0b6', metal=0.95, rough=0.2)
material('stump_bark', color='#5b3d24', rough=0.95)
material('stump_top', color='#c49a62', rough=0.8)

# wooden stump with iron bands
cylinder('stump', r=0.2, h=0.54, segments=10, mat='stump_bark').ground()
cylinder('stump_top', r=0.185, h=0.01, segments=10, mat='stump_top').to(y=0.545)
for i in range(3):
    cylinder(f'stump_ring_{i}', r=0.06 + i * 0.05, h=0.002, segments=10, mat='wood_dk').to(y=0.551)
for k, y in enumerate((0.1, 0.44)):
    tube(f'band_{k}', r=0.207, h=0.045, thickness=0.012, segments=10, mat='iron').to(y=y)
    for i in range(4):
        a = math.radians(i * 90 + 18)
        sphere(f'band_rivet_{k}_{i}', r=0.012, segments=6, mat='bolt').to(x=0.205 * math.cos(a), y=y, z=0.205 * math.sin(a))

# anvil: foot, waist, body, face
Y = 0.55
box('foot', (0.42, 0.06, 0.3), bevel=0.015, bevel_segments=1, mat='anvil_iron').to(y=Y + 0.03)
lo = box('waist_lo', (0.34, 0.01, 0.22)).to(y=Y + 0.065)
hi = box('waist_hi', (0.22, 0.01, 0.13)).to(y=Y + 0.165)
hull('waist', lo, hi, mat='anvil_iron', keep=False)
box('body', (0.5, 0.11, 0.16), bevel=0.012, bevel_segments=1, mat='anvil_iron').to(y=Y + 0.225)
face = box('face', (0.5, 0.04, 0.16), bevel=0.006, bevel_segments=1, mat='anvil_face').to(y=0.83)
# heel (tail) toward -X with hardy + pritchel holes
heel = box('heel', (0.14, 0.06, 0.12), bevel=0.01, bevel_segments=1, mat='anvil_iron').to(x=-0.31, y=0.82)
cut(face, box('hardy', (0.028, 0.1, 0.028), at=(-0.215, 0.83, 0)))
cut(heel, cylinder('pritchel', r=0.01, h=0.1, segments=8, at=(-0.31, 0.82, 0)))
cut(heel, box('hardy2', (0.026, 0.1, 0.026), at=(-0.345, 0.82, 0)))
box('heel_top', (0.14, 0.01, 0.12), mat='anvil_face').to(x=-0.31, y=0.845)
cut('heel_top', cylinder('pritchel_b', r=0.01, h=0.1, segments=8, at=(-0.31, 0.82, 0)))
cut('heel_top', box('hardy_b', (0.026, 0.1, 0.026), at=(-0.345, 0.82, 0)))
# step + horn toward +X
box('step', (0.09, 0.08, 0.13), bevel=0.008, bevel_segments=1, mat='anvil_face').to(x=0.285, y=0.77)
horn = cone('horn', r=0.065, r2=0.012, h=0.13, axis='x', segments=10, mat='anvil_iron').to(x=0.395, y=0.78)
# feet corners + straps bolted to the stump
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'strap_{sx+1}{sz+1}', (0.05, 0.012, 0.09), mat='iron').to(x=sx * 0.17, y=Y + 0.066, z=sz * 0.12)
        box(f'strap_dn_{sx+1}{sz+1}', (0.05, 0.08, 0.012), mat='iron').to(x=sx * 0.17, y=Y + 0.03, z=sz * 0.16)
        bolt(f'strap_bolt_{sx+1}{sz+1}', (sx * 0.17, Y + 0.072, sz * 0.12), '+y', r=0.012, h=0.01)

expect('face', max=(None, 0.85, None))
export(OUT + 'anvil.glb')
