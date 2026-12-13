import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(16)
material('canopy_red', color='#e8392f', metal=0.0, rough=0.6)
material('canopy_white', color='#f6f3ea', metal=0.0, rough=0.6)
material('towel_blue', color='#2f8fd8', metal=0.0, rough=0.9)
material('towel_yellow', color='#f6c843', metal=0.0, rough=0.9)

TILT = 8
PIV = (0, 0, 0)
# pole (tilted) with joint
pole = cylinder('pole', r=0.022, h=2.25, segments=8, mat='white_p').to(y=1.125)
cylinder('pole_joint', r=0.032, h=0.08, segments=8, mat='plastic_g').to(y=1.4)
cylinder('pole_tip', r=0.02, h=0.12, segments=8, mat='plastic_g').to(y=2.3)
# canopy: white cone with red slices laid over it
R, CH, CY = 1.1, 0.38, 1.9
can = cone('canopy', r=R, h=CH, segments=16, mat='canopy_white').to(y=CY + CH / 2)
for k in range(4):
    a0 = math.radians(k * 90)
    a1 = math.radians(k * 90 + 45)
    tri = [(0, 0)] + [(1.4 * math.cos(a0 + (a1 - a0) * t / 3), 1.4 * math.sin(a0 + (a1 - a0) * t / 3)) for t in range(4)]
    sl = cone(f'canopy_slice_{k}', r=R + 0.006, h=CH + 0.004, segments=16, mat='canopy_red').to(y=CY + CH / 2 + 0.004)
    intersect(sl, extrude(f'slice_tool_{k}', tri, depth=1.0, plane='xz').move(y=CY - 0.2))
# scalloped valance flaps
for k in range(16):
    a = math.radians(k * 22.5 + 11.25)
    f = box(f'flap_{k}', (0.42, 0.1, 0.012), mat='canopy_red' if k % 2 == 0 else 'canopy_white')
    f.rotate(y=-math.degrees(a) + 90).to(x=(R - 0.02) * math.cos(a), y=CY - 0.045, z=(R - 0.02) * math.sin(a))
cylinder('canopy_finial', r=0.035, h=0.06, segments=8, mat='canopy_red').to(y=CY + CH + 0.02)
# ribs underneath
for k in range(8):
    a = math.radians(k * 45 + 22.5)
    box(f'rib_{k}', (1.02, 0.014, 0.014), mat='steel_m').rotate(y=-math.degrees(a)).to(x=0.52 * math.cos(a), y=CY - 0.007, z=0.52 * math.sin(a))
for p in parts_of('pole*', 'canopy*', 'flap_*', 'rib_*'):
    p.rotate(z=-TILT, about=PIV)
# sand anchor
cone('anchor', r=0.12, h=0.06, r2=0.04, segments=8, mat='plastic_g').to(y=0.03)

# striped towel on the sand
for k in range(5):
    box(f'towel_{k}', (0.75, 0.012, 0.32), mat='towel_blue' if k % 2 == 0 else 'towel_yellow').to(x=-0.55, y=0.006, z=-0.64 + k * 0.32)
box('towel_fringe_a', (0.72, 0.008, 0.04), mat='white_p').to(x=-0.55, y=0.004, z=-0.82)
box('towel_fringe_b', (0.72, 0.008, 0.04), mat='white_p').to(x=-0.55, y=0.004, z=0.82)
# flip-flops + bottle
for i, z in enumerate((0.2, 0.32)):
    box(f'flipflop_{i}', (0.1, 0.015, 0.26), bevel=0.02, bevel_segments=1, mat='canopy_red').to(x=0.3, y=0.0075, z=z).rotate(y=10)
cylinder('sunscreen', r=0.03, h=0.16, segments=8, mat='haz_y').to(x=-0.15, y=0.08, z=0.5)
cylinder('sunscreen_cap', r=0.02, h=0.03, segments=8, mat='orange_p').to(x=-0.15, y=0.175, z=0.5)

_dy = -get('pole').min[1]
for p in parts_of('pole*', 'canopy*', 'flap_*', 'rib_*'):
    p.move(y=_dy)
export(OUT + 'beach_umbrella.glb')
