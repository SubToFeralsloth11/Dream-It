import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
material('truss', color='#c9ced3', metal=0.85, rough=0.3)
material('check_w', color='#f4f4f0', metal=0.0, rough=0.6)
material('check_k', color='#151515', metal=0.0, rough=0.6)
material('arch_red', color='#d42a22', metal=0.2, rough=0.4)

W, H, D = 14.0, 6.5, 1.0
PX = W / 2 - 0.5     # pillar centers
TW = 0.8             # truss width

def truss_column(name, x, y0, y1):
    h = y1 - y0
    for sx in (-1, 1):
        for sz in (-1, 1):
            cylinder(f'{name}_chord_{sx+1}{sz+1}', r=0.045, h=h, segments=6, mat='truss').to(x=x + sx * TW / 2, y=y0 + h / 2, z=sz * TW / 2)
    n = int(h / 0.8)
    for k in range(n + 1):
        y = y0 + k * h / n
        for sz in (-1, 1):
            box(f'{name}_rung_{k}_{sz+1}', (TW, 0.04, 0.04), mat='truss').to(x=x, y=y, z=sz * TW / 2)
        for sx in (-1, 1):
            box(f'{name}_rungz_{k}_{sx+1}', (0.04, 0.04, TW), mat='truss').to(x=x + sx * TW / 2, y=y)
        if k < n:
            for sz in (-1, 1):
                d = box(f'{name}_diag_{k}_{sz+1}', (0.03, math.hypot(TW, h / n), 0.03), mat='truss').to(x=x, y=y + h / n / 2, z=sz * TW / 2)
                d.rotate(z=(1 if k % 2 else -1) * math.degrees(math.atan2(TW, h / n)))

BY = 5.0     # beam center
for s, nm in ((-1, 'l'), (1, 'r')):
    x = s * PX
    box(f'base_{nm}', (1.0, 0.3, D), bevel=0.03, bevel_segments=1, mat='concrete').to(x=x, y=0.15)
    b, st = hazard(f'base_haz_{nm}', 0.96, 0.2, t=0.01, stripe=0.12)
    for p in (b, st): p.move(x, 0.15, D / 2 + 0.005)
    truss_column(f'col_{nm}', x, 0.3, BY - TW / 2)
# horizontal top truss beam
LB = 2 * PX + TW
for sy in (-1, 1):
    for sz in (-1, 1):
        cylinder(f'beam_chord_{sy+1}{sz+1}', r=0.05, h=LB, axis='x', segments=6, mat='truss').to(y=BY + sy * TW / 2, z=sz * TW / 2)
nseg = 16
for k in range(nseg + 1):
    x = -LB / 2 + k * LB / nseg
    for sz in (-1, 1):
        box(f'beam_post_{k}_{sz+1}', (0.04, TW, 0.04), mat='truss').to(x=x, y=BY, z=sz * TW / 2)
    if k < nseg:
        for sz in (-1, 1):
            d = box(f'beam_diag_{k}_{sz+1}', (math.hypot(LB / nseg, TW), 0.03, 0.03), mat='truss').to(x=x + LB / nseg / 2, y=BY, z=sz * TW / 2)
            d.rotate(z=(1 if k % 2 else -1) * math.degrees(math.atan2(TW, LB / nseg)))

# checkered banner hanging under the beam (front face) - white base + joined black squares
BW, BH, SQ = 2 * PX - TW - 0.2, 1.2, 0.3
BC = BY - TW / 2 - BH / 2
box('banner', (BW, BH, 0.04), mat='check_w').to(y=BC, z=TW / 2 + 0.06)
sq = []
nx, ny = int(BW / SQ), int(BH / SQ)
x0 = -nx * SQ / 2 + SQ / 2
for i in range(nx):
    for j in range(ny):
        if (i + j) % 2 == 0:
            sq.append(box(f'sq_{i}_{j}', (SQ, SQ, 0.05), mat='check_k').to(x=x0 + i * SQ, y=BC - BH / 2 + SQ / 2 + j * SQ, z=TW / 2 + 0.06))
join(sq[0], *sq[1:]); sq[0].rename('banner_checks')
for i in range(8):
    cylinder(f'banner_tie_{i}', r=0.02, h=0.12, segments=6, mat='rubber_k').to(x=-BW / 2 + 0.2 + i * (BW - 0.4) / 7, y=BC + BH / 2 + 0.03, z=TW / 2 + 0.03)
# FINISH sign on top of the beam
box('sign_board', (5.0, 0.9, 0.12), bevel=0.03, bevel_segments=1, mat='arch_red').to(y=BY + TW / 2 + 0.05 + 0.45 - 0.45, z=0.0).to(y=BY + TW / 2 + 0.05, anchor='bottom')
label('sign_text', 'FINISH', 0.6, (0, BY + TW / 2 + 0.5, 0.06), depth=0.05, mat='check_w')
for i, x in enumerate((-2.0, 2.0)):
    box(f'sign_foot_{i}', (0.15, 0.1, 0.9), mat='truss').to(x=x, y=BY + TW / 2 + 0.05)
# race lights on the beam front
for i in range(5):
    x = -2.4 + i * 1.2
    box(f'light_box_{i}', (0.5, 0.3, 0.15), bevel=0.02, bevel_segments=1, mat='rubber_k').to(x=x - 2.5 if False else x, y=BY, z=TW / 2 + 0.07)
for i in range(5):
    x = -2.4 + i * 1.2
    for j, m in enumerate(('glow_red', 'glow_green')):
        cylinder(f'race_light_{i}_{j}', r=0.08, h=0.03, axis='z', segments=8, mat=m).to(x=x - 0.12 + j * 0.24, y=BY, z=TW / 2 + 0.16)
# floodlights on top of the pillars
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'flood_{nm}', (0.6, 0.35, 0.3), bevel=0.03, bevel_segments=1, mat='steel_dark').to(x=s * PX, y=BY + 0.615, z=TW / 2)
    box(f'flood_lens_{nm}', (0.5, 0.26, 0.02), mat='glow_warm').to(x=s * PX, y=BY + 0.615, z=TW / 2 + 0.16)

export(OUT + 'finish_arch.glb')
