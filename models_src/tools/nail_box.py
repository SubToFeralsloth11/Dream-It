import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
import random
from _kit import *
palette(); quality(6)
material('nail_steel', color='#a9afb5', metal=0.9, rough=0.35)
random.seed(7)

W, H, D = 0.16, 0.075, 0.11
box_ = box('carton', (W, H, D), mat='cardboard').ground()
shell(box_, 0.003, open='top')
box('carton_floor_fill', (W - 0.008, 0.045, D - 0.008), mat='steel_dark').ground(0.003)
# folded-down back flap
box('flap_back', (W - 0.004, 0.03, 0.002), mat='cardboard').to(y=H - 0.015, z=-D / 2 - 0.001)
# label on +Z face
box('label', (0.12, 0.045, 0.002), mat='label_w').to(y=0.038, z=D / 2 + 0.001)
box('label_band', (0.12, 0.012, 0.0025), mat='red_p').to(y=0.052, z=D / 2 + 0.00125)
t = text('label_text', 'NAILS', height=0.012, depth=0.0015, mat='haz_k')
t.to(x=0, y=0.031, anchor='center').to(z=D / 2 + 0.002, anchor='back')
box('label_nail_icon', (0.05, 0.003, 0.0025), mat='haz_k').to(y=0.02, z=D / 2 + 0.00125)
box('label_nail_icon_head', (0.003, 0.008, 0.0025), mat='haz_k').to(x=0.025, y=0.02, z=D / 2 + 0.00125)

# loose nails heaped on top of the fill
def nail(name):
    s = cylinder(name, r=0.0022, h=0.085, axis='z', mat='nail_steel')
    join(s, cylinder(name + '_h', r=0.0055, h=0.0015, axis='z', at=(0, 0, 0.0425), mat='nail_steel'),
         cone(name + '_p', r=0.0022, h=0.01, axis='z', at=(0, 0, -0.0475), mat='nail_steel').rotate(y=180))
    return s
for i in range(26):
    n = nail(f'nail_{i}')
    n.rotate(x=random.uniform(-12, 12), y=random.uniform(0, 180))
    n.to(x=random.uniform(-0.035, 0.035), y=0.052 + random.uniform(0, 0.012), z=random.uniform(-0.025, 0.025))
    # keep inside the walls
    lo, hi = n.min, n.max
    dx = max(0, -W / 2 + 0.004 - lo[0]) - max(0, hi[0] - (W / 2 - 0.004))
    dz = max(0, -D / 2 + 0.004 - lo[2]) - max(0, hi[2] - (D / 2 - 0.004))
    n.move(dx, 0, dz)

export(OUT + 'nail_box.glb')
