import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('tower_white', color='#e6e4dd', metal=0.1, rough=0.6)
material('tower_trim', color='#c0392b', metal=0.2, rough=0.5)
material('tower_glass', color='#3d6f86', metal=0.2, rough=0.05, opacity=0.6)
material('stair_steel', color='#6e767d', metal=0.6, rough=0.45)

S = 2.2            # shaft width
SH = 7.8           # shaft height
box('foundation', (3.0, 0.2, 3.0), bevel=0.03, bevel_segments=1, mat='concrete').to(y=0.1)
box('shaft', (S, SH, S), bevel=0.05, bevel_segments=1, mat='tower_white').to(y=0.2 + SH / 2)
for k in range(4):
    box(f'shaft_band_{k}', (S + 0.02, 0.15, S + 0.02), mat='tower_trim').to(y=2.2 + k * 2.0)
# shaft windows + door
for k in range(3):
    box(f'shaft_win_{k}', (0.5, 0.8, 0.04), mat='tower_glass').to(y=2.9 + k * 2.0, z=S / 2 + 0.01)
box('door', (0.9, 2.0, 0.05), mat='steel_dark').to(y=1.2, z=S / 2 + 0.01)
box('door_canopy', (1.2, 0.08, 0.5), mat='tower_trim').to(y=2.35, z=S / 2 + 0.25)

# zig-zag exterior stairs on the +X side, 6 flights with landings
FL = 6
RISE = SH / FL
SX = S / 2 + 0.45
for i in range(FL):
    y0 = 0.2 + i * RISE
    st = stairs(f'flight_{i}', steps=9, size=(0.8, RISE, 1.5), mat='stair_steel')
    if i % 2:
        st.rotate(y=180)
    st.to(x=SX, z=0.0).ground(y0)
    zl = -1.0 if i % 2 == 0 else 1.0
    box(f'landing_{i}', (0.8, 0.08, 0.6), mat='stair_steel').to(x=SX, y=y0 + RISE - 0.04, z=zl * 1.05)
    box(f'rail_{i}', (0.04, 0.04, 1.7), mat='haz_y').to(x=SX + 0.4, y=y0 + RISE / 2 + 0.9, z=0).rotate(x=(-1 if i % 2 == 0 else 1) * math.degrees(math.atan2(RISE, 1.5)))
    box(f'rail_post_{i}', (0.04, 1.0, 0.04), mat='haz_y').to(x=SX + 0.38, y=y0 + RISE + 0.5, z=zl * 1.3)

# cab: octagonal base, balcony with railing, slanted glass, roof
CY = 0.2 + SH
cylinder('cab_floor', r=2.05, h=0.3, segments=8, mat='tower_white').rotate(y=22.5).to(y=CY + 0.15)
cylinder('cab_lower', r=1.7, h=0.9, segments=8, mat='tower_white').rotate(y=22.5).to(y=CY + 0.75)
cylinder('cab_glass', r=1.65, r2=1.9, h=1.4, segments=8, mat='tower_glass').rotate(y=22.5).to(y=CY + 1.9)
for i in range(8):
    a = math.radians(i * 45)
    m = box(f'mullion_{i}', (0.08, 1.45, 0.08), mat='steel_dark').to(x=1.77 * math.cos(a), y=CY + 1.9, z=1.77 * math.sin(a))
    m.rotate(z=-7 * math.cos(a), x=7 * math.sin(a))
cylinder('cab_roof', r=2.0, h=0.25, segments=8, mat='tower_trim').rotate(y=22.5).to(y=CY + 2.725)
cylinder('cab_roof_top', r=1.2, r2=0.6, h=0.25, segments=8, mat='tower_white').rotate(y=22.5).to(y=CY + 2.975)
for i in range(16):
    a = math.radians(i * 22.5)
    box(f'balcony_post_{i}', (0.05, 0.8, 0.05), mat='steel_m').to(x=1.95 * math.cos(a), y=CY + 0.7, z=1.95 * math.sin(a))
tube('balcony_rail', r=1.98, h=0.06, thickness=0.06, segments=16, mat='steel_m').to(y=CY + 1.1)
# antenna mast + beacon
cylinder('mast', r=0.05, h=0.6, segments=6, mat='steel_m').to(y=CY + 3.1 + 0.3)
for k in range(3):
    box(f'mast_arm_{k}', (0.6, 0.03, 0.03), mat='steel_m').to(y=CY + 3.3 + k * 0.15).rotate(y=k * 60)
sphere('beacon', r=0.13, segments=8, mat='glow_red').to(y=CY + 3.7 + 0.05)
box('radar_dish', (0.9, 0.25, 0.06), bevel=0.02, bevel_segments=1, mat='white_p').to(x=0.5, y=CY + 3.3, z=0.3).rotate(y=30)
cylinder('radar_post', r=0.04, h=0.25, segments=6, mat='steel_m').to(x=0.5, y=CY + 3.15, z=0.3)

export(OUT + 'control_tower.glb')
