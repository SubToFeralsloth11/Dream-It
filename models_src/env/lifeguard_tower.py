import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
material('hut_blue', color='#6fc3e0', metal=0.0, rough=0.6)
material('trim_white', color='#f3f1ea', metal=0.0, rough=0.6)
material('post_wood', color='#a77a4c', metal=0.0, rough=0.8)
material('deck_wood', color='#c49a67', metal=0.0, rough=0.8)
material('roof_red', color='#d8453a', metal=0.0, rough=0.6)
material('tube_red', color='#e8261d', metal=0.0, rough=0.5)

DY = 2.0                     # deck top
# stilts + cross bracing
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'post_{sx+1}{sz+1}', (0.2, DY - 0.12, 0.2), mat='post_wood').to(x=sx * 1.1, y=(DY - 0.12) / 2, z=-0.2 + sz * 0.85)
        box(f'post_foot_{sx+1}{sz+1}', (0.32, 0.08, 0.32), mat='concrete').to(x=sx * 1.1, y=0.04, z=-0.2 + sz * 0.85)
for sx in (-1, 1):
    for k, ang in enumerate((1, -1)):
        b = box(f'brace_side_{sx+1}_{k}', (0.06, math.hypot(1.7, 1.6), 0.12), mat='post_wood').to(x=sx * 1.21, y=0.95, z=-0.2)
        b.rotate(x=ang * math.degrees(math.atan2(1.7, 1.6)))
for k, ang in enumerate((1, -1)):
    b = box(f'brace_back_{k}', (math.hypot(2.2, 1.6), 0.12, 0.06), mat='post_wood').to(y=0.95, z=-1.11)
    b.rotate(z=ang * math.degrees(math.atan2(1.6, 2.2)))

# deck (planks) incl. a front porch
for i in range(12):
    box(f'plank_{i}', (2.7, 0.1, 0.2), mat='deck_wood').to(y=DY - 0.05, z=-1.1 + 0.1 + i * 0.21)
box('deck_beam_l', (0.12, 0.16, 2.6), mat='post_wood').to(x=-1.1, y=DY - 0.18, z=0.15)
box('deck_beam_r', (0.12, 0.16, 2.6), mat='post_wood').to(x=1.1, y=DY - 0.18, z=0.15)

# hut
HZ0, HZ1 = -1.05, 0.55
HC = (HZ0 + HZ1) / 2
hut = box('hut', (2.3, 1.6, HZ1 - HZ0), mat='hut_blue').to(y=DY + 0.8, z=HC)
cut(hut, box('hut_inside', (2.18, 1.5, HZ1 - HZ0 - 0.12), at=(0, DY + 0.8, HC)))
cut(hut, box('front_opening', (1.9, 0.8, 0.3), at=(0, DY + 1.15, HZ1)))
for sx in (-1, 1):
    cut(hut, box(f'side_opening_{sx+1}', (0.3, 0.7, 1.0), at=(sx * 1.15, DY + 1.15, HC)))
box('front_sill', (2.0, 0.06, 0.14), mat='trim_white').to(y=DY + 0.72, z=HZ1 + 0.03)
box('window_frame_top', (2.0, 0.06, 0.1), mat='trim_white').to(y=DY + 1.58, z=HZ1 + 0.02)
for sx in (-1, 1):
    box(f'corner_trim_{sx+1}', (0.08, 1.6, 0.08), mat='trim_white').to(x=sx * 1.15, y=DY + 0.8, z=HZ1)
    box(f'corner_trim_b_{sx+1}', (0.08, 1.6, 0.08), mat='trim_white').to(x=sx * 1.15, y=DY + 0.8, z=HZ0)
for k in range(4):
    box(f'siding_{k}', (2.32, 0.03, HZ1 - HZ0 + 0.02), mat='trim_white').to(y=DY + 0.15 + k * 0.17, z=HC)
# roof: gabled prism + overhang + flag
roof_p = [(-1.55, 0.0), (1.55, 0.0), (0.0, 0.75)]
extrude('roof', roof_p, depth=2.1, plane='xy', mat='roof_red').move(y=DY + 1.6, z=HZ0 - 0.25)
extrude('roof_gable', [(-1.2, 0.0), (1.2, 0.0), (0.0, 0.55)], depth=HZ1 - HZ0, plane='xy', mat='trim_white').move(y=DY + 1.6, z=HZ0)
cylinder('flag_pole', r=0.025, h=0.45, segments=6, mat='trim_white').to(x=0.0, y=DY + 2.3 + 0.2, z=HC)
box('flag', (0.4, 0.25, 0.01), mat='roof_red').to(x=0.21, y=DY + 2.58, z=HC)
box('flag_stripe', (0.4, 0.06, 0.012), mat='haz_y').to(x=0.21, y=DY + 2.58, z=HC)

# railing around the porch
PZ = HZ1 + 0.95
for sx in (-1, 1):
    for z in (HZ1 + 0.05, PZ - 0.05):
        box(f'rail_post_{sx+1}_{int(z*10)+20}', (0.08, 1.0, 0.08), mat='trim_white').to(x=sx * 1.3, y=DY + 0.5, z=z)
    box(f'rail_side_{sx+1}', (0.06, 0.06, PZ - HZ1), mat='trim_white').to(x=sx * 1.3, y=DY + 0.95, z=(HZ1 + PZ) / 2)
    box(f'rail_front_{sx+1}', (0.75, 0.06, 0.06), mat='trim_white').to(x=sx * 0.93, y=DY + 0.95, z=PZ - 0.05)
    box(f'rail_post_front_{sx+1}', (0.08, 1.0, 0.08), mat='trim_white').to(x=sx * 0.55, y=DY + 0.5, z=PZ - 0.05)

# number sign on the porch rail
box('sign', (0.5, 0.36, 0.04), bevel=0.02, bevel_segments=1, mat='trim_white').to(x=-0.93, y=DY + 0.76, z=PZ + 0.0)
label('sign_text', '3', 0.25, (-0.93, DY + 0.76, PZ + 0.02), depth=0.03, mat='roof_red')

# cleated ramp down toward +Z
RZ0, RZ1 = PZ, 2.9
rl = math.hypot(RZ1 - RZ0, DY)
ang = math.degrees(math.atan2(DY, RZ1 - RZ0))
ramp = box('ramp', (1.0, 0.08, rl), mat='deck_wood').to(y=DY / 2, z=(RZ0 + RZ1) / 2)
ramp.rotate(x=ang)
trim(ramp, 'y', 0.0, keep='above')
for i in range(9):
    t = (i + 0.5) / 9
    cl = box(f'cleat_{i}', (0.95, 0.05, 0.05), mat='post_wood').to(y=DY * (1 - t) + 0.06, z=RZ0 + (RZ1 - RZ0) * t)
for sx in (-1, 1):
    hr = box(f'ramp_rail_{sx+1}', (0.05, 0.05, rl), mat='trim_white').to(x=sx * 0.55, y=DY / 2 + 0.9, z=(RZ0 + RZ1) / 2)
    hr.rotate(x=ang)
    box(f'ramp_rail_post_{sx+1}', (0.06, 0.95, 0.06), mat='trim_white').to(x=sx * 0.55, y=0.47, z=RZ1 - 0.1)

# rescue tube hanging on the porch rail
box('rescue_tube', (0.12, 0.7, 0.08), bevel=0.04, bevel_segments=1, mat='tube_red').to(x=1.33, y=DY + 0.6, z=(HZ1 + PZ) / 2)

export(OUT + 'lifeguard_tower.glb')
