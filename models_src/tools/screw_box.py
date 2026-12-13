import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
import random
from _kit import *
palette(); quality(6)
material('case_orange', color='#f26b1d', metal=0.0, rough=0.4)
material('case_clear', color='#cfe6ee', metal=0.0, rough=0.05, opacity=0.4)
material('zinc', color='#cdb76a', metal=0.85, rough=0.3)
random.seed(3)

W, D = 0.16, 0.11
# base tray (open top) with compartments
tray = box('tray', (W, 0.05, D), bevel=0.004, bevel_segments=1, mat='case_orange').ground()
cut(tray, box('tray_cavity', (W - 0.008, 0.05, D - 0.008), at=(0, 0.029, 0)))
for i, x in enumerate((-0.026, 0.026)):
    box(f'divider_x_{i}', (0.002, 0.044, D - 0.008), mat='case_orange').ground(0.004).to(x=x)
box('divider_z', (W - 0.008, 0.044, 0.002), mat='case_orange').ground(0.004)
# clear lid
lid = box('lid', (W, 0.018, D), bevel=0.004, bevel_segments=1, mat='case_clear').to(y=0.059)
cut(lid, box('lid_cavity', (W - 0.006, 0.018, D - 0.006), at=(0, 0.056, 0)))
box('lid_rim', (W + 0.002, 0.004, D + 0.002), bevel=0.0015, bevel_segments=1, mat='case_orange').to(y=0.051)
# hinges at back, latch at front
for x in (-0.05, 0.05):
    cylinder(f'hinge_{int((x+1)*100)}', r=0.004, h=0.022, axis='x', segments=8, mat='case_orange').to(x=x, y=0.05, z=-D / 2 - 0.002)
box('latch', (0.03, 0.02, 0.006), bevel=0.002, bevel_segments=1, mat='plastic_k').to(y=0.05, z=D / 2 + 0.002)
box('handle', (0.06, 0.006, 0.012), bevel=0.002, bevel_segments=1, mat='plastic_k').to(y=0.07, z=0.0)
for x in (-0.03, 0.03):
    box(f'handle_post_{int((x+1)*100)}', (0.006, 0.004, 0.01), mat='plastic_k').to(x=x, y=0.066)
# front label
box('label', (0.1, 0.024, 0.0015), mat='label_w').to(y=0.025, z=D / 2 + 0.0007)
t = text('label_text', 'SCREWS', height=0.009, depth=0.0012, mat='haz_k')
t.to(x=0, y=0.028, anchor='center').to(z=D / 2 + 0.0015, anchor='back')
box('label_stripe', (0.1, 0.004, 0.0018), mat='blue_p').to(y=0.016, z=D / 2 + 0.0009)

# screws lying in the six compartments
k = 0
for cx in (-0.053, 0.0, 0.053):
    for cz in (-0.026, 0.026):
        for j in range(4):
            s = cylinder(f'screw_{k}', r=0.0018, h=0.04, axis='z', segments=6, mat='zinc')
            join(s, cylinder(f'screw_{k}_h', r=0.0018, r2=0.0045, h=0.003, axis='z', segments=8,
                             at=(0, 0, 0.0215), mat='zinc'))
            s.rotate(y=random.uniform(-25, 25) + (90 if (cx == 0.0) else 0), x=random.uniform(-8, 8))
            s.to(x=cx + random.uniform(-0.004, 0.004), y=0.012 + j * 0.0035, z=cz + random.uniform(-0.004, 0.004))
            k += 1

export(OUT + 'screw_box.glb')
