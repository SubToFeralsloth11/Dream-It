import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
material('alu', color='#c4cacf', metal=0.85, rough=0.3)
material('ladder_orange', color='#f0741d', metal=0.1, rough=0.45)

TOPY = 1.74
ZF0, ZF1 = 0.43, 0.07     # front rail foot z -> top z
ZB0, ZB1 = -0.43, -0.07
ANG = math.degrees(math.atan2(ZF0 - ZF1, TOPY))
L = math.hypot(ZF0 - ZF1, TOPY)

def zf(y): return ZF0 - (ZF0 - ZF1) * y / TOPY
def zb(y): return ZB0 - (ZB0 - ZB1) * y / TOPY

for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'rail_front_{nm}', (0.045, L, 0.022), mat='alu').rotate(x=-ANG).to(x=s * 0.215, y=TOPY / 2, z=(ZF0 + ZF1) / 2)
    box(f'rail_back_{nm}', (0.035, L, 0.02), mat='alu').rotate(x=ANG).to(x=s * 0.2, y=TOPY / 2, z=(ZB0 + ZB1) / 2)
    box(f'foot_front_{nm}', (0.055, 0.04, 0.05), bevel=0.008, bevel_segments=1, mat='rubber_k').to(x=s * 0.215, y=0.02, z=ZF0 + 0.004)
    box(f'foot_back_{nm}', (0.045, 0.04, 0.045), bevel=0.008, bevel_segments=1, mat='rubber_k').to(x=s * 0.2, y=0.02, z=ZB0 - 0.004)
    # spreader arms (folding braces) front<->back at mid height
    sy = 0.88
    a = (s * 0.235, sy, zf(sy)); b = (s * 0.225, sy, zb(sy))
    box(f'spreader_{nm}_a', (0.008, 0.025, (a[2] - b[2]) / 2 + 0.01), mat='steel_m').to(x=s * 0.235, y=sy, z=(a[2] + (a[2] + b[2]) / 2) / 2)
    box(f'spreader_{nm}_b', (0.008, 0.025, (a[2] - b[2]) / 2 + 0.01), mat='steel_m').to(x=s * 0.229, y=sy - 0.015, z=(b[2] + (a[2] + b[2]) / 2) / 2).rotate(x=4)
    cylinder(f'spreader_pivot_{nm}', r=0.012, h=0.02, axis='x', segments=8, mat='steel_dark').to(x=s * 0.236, y=sy - 0.006, z=(a[2] + b[2]) / 2)

# treads on the front section
for k, y in enumerate((0.34, 0.68, 1.02, 1.36)):
    box(f'step_{k}', (0.41, 0.03, 0.1), mat='alu').to(y=y, z=zf(y) - 0.02)
    for i in range(3):
        box(f'step_grip_{k}_{i}', (0.39, 0.004, 0.012), mat='steel_dark').to(y=y + 0.017, z=zf(y) - 0.05 + i * 0.03)
# rear cross braces
for k, y in enumerate((0.45, 1.1)):
    box(f'back_brace_{k}', (0.39, 0.03, 0.015), mat='alu').to(y=y, z=zb(y))
# top cap with tool tray + paint hook
box('top_cap', (0.5, 0.06, 0.22), bevel=0.012, bevel_segments=1, mat='ladder_orange').to(y=TOPY + 0.03, z=0.0)
cut('top_cap', box('tray_cut', (0.18, 0.04, 0.12), at=(-0.1, TOPY + 0.05, 0.0)))
cut('top_cap', box('tray_cut_b', (0.12, 0.04, 0.12), at=(0.12, TOPY + 0.05, 0.0)))
box('paint_hook', (0.04, 0.012, 0.08), mat='steel_m').to(x=0.0, y=TOPY + 0.02, z=-0.14)
box('label', (0.2, 0.035, 0.003), mat='haz_y').to(y=TOPY + 0.03, z=0.1115)
box('label_text', (0.14, 0.008, 0.004), mat='haz_k').to(y=TOPY + 0.03, z=0.113)

select('*').ground()
export(OUT + 'ladder.glb')
