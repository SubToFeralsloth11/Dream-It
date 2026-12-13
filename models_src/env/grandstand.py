import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
material('stand_concrete', color='#b9b6ae', metal=0.0, rough=0.85)
material('stand_steel', color='#5b646c', metal=0.6, rough=0.45)
material('roof_white', color='#e9e7e1', metal=0.3, rough=0.45)
material('seat_red', color='#d0302a', metal=0.0, rough=0.5)
material('seat_blue', color='#2a62c9', metal=0.0, rough=0.5)
material('seat_yellow', color='#f2c12e', metal=0.0, rough=0.5)

W = 20.0
ROWS = 6
RH, RD = 0.42, 0.75          # riser height, tread depth
Z0 = 2.4                     # front edge z of the lowest tier
# stepped concrete tiers (each tier a block from the ground up)
for r in range(ROWS):
    h = 0.45 + r * RH
    z = Z0 - r * RD - RD / 2
    box(f'tier_{r}', (W, h, RD), mat='stand_concrete').to(y=h / 2, z=z)
    box(f'tier_edge_{r}', (W, 0.05, 0.04), mat='haz_y').to(y=h - 0.025, z=z + RD / 2 + 0.02)
ZBACK = Z0 - ROWS * RD
box('back_wall', (W, 3.0, 0.25), mat='stand_concrete').to(y=1.5, z=ZBACK - 0.125)
# seats: one part per row and colour block
SEAT_W = 0.5
cols = ['seat_blue', 'seat_red', 'seat_yellow', 'seat_red']
for r in range(ROWS):
    h = 0.45 + r * RH
    z = Z0 - r * RD - RD / 2
    blocks = {}
    n = int((W - 2.0) / SEAT_W)
    for i in range(n):
        x = -W / 2 + 1.0 + SEAT_W / 2 + i * SEAT_W
        if abs(x) < 0.6 or abs(abs(x) - 6.5) < 0.6:
            continue  # aisles
        m = cols[(i // 6 + r) % len(cols)]
        s = box(f'seat_{r}_{i}', (0.42, 0.08, 0.38), mat=m).to(x=x, y=h + 0.2, z=z + 0.05)
        join(s, box(f'seatb_{r}_{i}', (0.42, 0.36, 0.06), mat=m).to(x=x, y=h + 0.38, z=z - 0.15).rotate(x=-8),
             box(f'seatp_{r}_{i}', (0.06, 0.16, 0.06), mat=m).to(x=x, y=h + 0.08, z=z + 0.02))
        blocks.setdefault(m, []).append(s)
    for m, lst in blocks.items():
        join(lst[0], *lst[1:])
        lst[0].rename(f'seats_{r}_{m}')
# aisle steps (half-height) in the three aisles
for x in (-6.5, 0.0, 6.5):
    for r in range(ROWS):
        h = 0.45 + r * RH
        box(f'aisle_step_{int(x+10)}_{r}', (1.0, 0.04, RD), mat='haz_y').to(x=x, y=h + 0.02, z=Z0 - r * RD - RD / 2)
# front railing
for i in range(11):
    box(f'rail_post_{i}', (0.06, 1.0, 0.06), mat='stand_steel').to(x=-W / 2 + 0.1 + i * (W - 0.2) / 10, y=0.95, z=Z0 - 0.08)
box('rail_top', (W, 0.06, 0.06), mat='stand_steel').to(y=1.45, z=Z0 - 0.08)
box('rail_mid', (W, 0.04, 0.04), mat='stand_steel').to(y=1.1, z=Z0 - 0.08)
RY = 4.45
# roof: columns at the back, cantilever beams, sloped roof slab
for i in range(6):
    x = -W / 2 + 1.0 + i * (W - 2.0) / 5
    box(f'column_{i}', (0.3, RY - 0.25, 0.3), mat='stand_steel').to(x=x, y=(RY - 0.25) / 2, z=ZBACK + 0.15)
    beam = box(f'roof_beam_{i}', (0.2, 0.35, 5.6), mat='stand_steel').to(x=x, y=RY - 0.25, z=ZBACK + 2.6)
    beam.rotate(x=-4, about=(x, RY - 0.25, ZBACK))
    brace = box(f'roof_brace_{i}', (0.12, 0.12, 2.2), mat='stand_steel').to(x=x, y=RY - 1.0, z=ZBACK + 0.9)
    brace.rotate(x=40, about=(x, RY - 1.0, ZBACK + 0.9))
roof = box('roof', (W + 0.4, 0.15, 6.0), bevel=0.03, bevel_segments=1, mat='roof_white').to(y=RY - 0.06, z=ZBACK + 2.8)
roof.rotate(x=-4, about=(0, RY - 0.25, ZBACK))
fascia = box('roof_fascia', (W + 0.4, 0.3, 0.1), mat='seat_blue').to(y=RY - 0.2, z=ZBACK + 5.75)
fascia.rotate(x=-4, about=(0, RY - 0.25, ZBACK))
# floodlights under the roof edge
for i in range(5):
    x = -8.0 + i * 4.0
    box(f'roof_light_{i}', (0.6, 0.12, 0.3), mat='glow_warm').to(x=x, y=RY - 0.18, z=ZBACK + 5.0).rotate(x=-4, about=(0, RY - 0.25, ZBACK))

export(OUT + 'grandstand.glb')
