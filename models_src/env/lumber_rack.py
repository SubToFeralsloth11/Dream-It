import sys, os, random; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
random.seed(4)
material('rack_paint', color='#33404d', metal=0.6, rough=0.45)
material('pine_h', color='#d8b47b', metal=0.0, rough=0.75)
material('pine_dk', color='#b98f58', metal=0.0, rough=0.8)
material('ply', color='#c9a46a', metal=0.0, rough=0.8)

W, H, D = 2.4, 2.0, 0.5
ZB = -D / 2
UX = (-1.1, 0.0, 1.1)
LEV = (0.35, 0.8, 1.25, 1.7)
for i, x in enumerate(UX):
    box(f'upright_{i}', (0.08, H, 0.06), bevel=0.006, bevel_segments=1, mat='rack_paint').to(x=x, y=H / 2, z=ZB + 0.03)
    for k in range(5):
        bolt(f'wall_bolt_{i}_{k}', (x, 0.15 + k * 0.42, ZB + 0.06), '+z', r=0.012, h=0.008)
    for k, y in enumerate(LEV):
        box(f'arm_{i}_{k}', (0.05, 0.05, D - 0.07), bevel=0.004, bevel_segments=1, mat='rack_paint').to(x=x, y=y, z=ZB + 0.06 + (D - 0.07) / 2)
        box(f'arm_tip_{i}_{k}', (0.05, 0.07, 0.025), mat='haz_y').to(x=x, y=y + 0.05, z=D / 2 - 0.0125)
        wedge(f'arm_gusset_{i}_{k}', (0.02, 0.1, 0.12), mat='rack_paint').to(x=x, y=y - 0.075, z=ZB + 0.12)

def top(k): return LEV[k] + 0.025

# level 0: thick 2x6 beams
for j in range(4):
    box(f'beam_{j}', (2.3, 0.045, 0.14), bevel=0.004, bevel_segments=1, mat='pine_dk' if j % 2 else 'pine_h') \
        .to(x=random.uniform(-0.03, 0.03), y=top(0) + 0.0225 + (j // 2) * 0.045, z=-0.13 + (j % 2) * 0.15)
# level 1: 2x4 studs stacked
for j in range(6):
    box(f'stud_{j}', (2.25, 0.04, 0.09), bevel=0.004, bevel_segments=1, mat='pine_h' if j % 3 else 'pine_dk') \
        .to(x=random.uniform(-0.05, 0.05), y=top(1) + 0.02 + (j // 3) * 0.04, z=-0.15 + (j % 3) * 0.12)
# level 2: metal rods and tubes
for j in range(7):
    cylinder(f'rod_{j}', r=0.012 + (j % 3) * 0.004, h=2.2, axis='x', segments=8, mat='steel_m').to(x=random.uniform(-0.06, 0.06), y=top(2) + 0.012 + (j % 3) * 0.004, z=-0.17 + j * 0.05)
for j in range(2):
    box(f'square_tube_{j}', (2.1, 0.04, 0.04), mat='steel_dark').to(x=0.05, y=top(2) + 0.045, z=-0.1 + j * 0.14)
# level 3: thin trim boards + plywood strip
box('plywood', (2.2, 0.018, 0.4), mat='ply').to(y=top(3) + 0.009, z=0.0)
for j in range(5):
    box(f'trim_{j}', (2.15, 0.02, 0.06), mat='pine_h').to(x=random.uniform(-0.05, 0.05), y=top(3) + 0.028, z=-0.15 + j * 0.075)

export(OUT + 'lumber_rack.glb')
