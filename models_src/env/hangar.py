import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('hangar_skin', color='#9aa3a8', metal=0.6, rough=0.45)
material('hangar_rib', color='#5d666c', metal=0.6, rough=0.5)
material('hangar_floor', color='#8f8f8a', metal=0.0, rough=0.85)
material('door_blue', color='#3c5d80', metal=0.5, rough=0.45)
material('sign_bg', color='#1d2a38', metal=0.2, rough=0.5)

W, L = 16.0, 18.0
HW = W / 2
WALL = 3.0          # straight wall height
RISE = 3.0          # vault rise above the walls -> peak 6.4
T = 0.18
NA = 14             # arc facets

def vault(off=0.0):
    pts = [(-HW - off, 0.0), (-HW - off, WALL)]
    for i in range(1, NA):
        th = math.pi - math.pi * i / NA
        pts.append(((HW + off) * math.cos(th), WALL + (RISE + off) * math.sin(th)))
    pts += [(HW + off, WALL), (HW + off, 0.0)]
    return pts

outer = vault(0.0)
inner = vault(-T)
band = outer + inner[::-1]
ZB, ZF = -L / 2, L / 2
box('floor', (W + 0.6, 0.12, L + 0.4), mat='hangar_floor').to(y=0.06, z=0.2)
extrude('shell', band, depth=L, plane='xy', mat='hangar_skin').move(z=ZB).move(y=0.12)
extrude('back_wall', inner, depth=0.2, plane='xy', mat='hangar_skin').move(z=ZB).move(y=0.12)
# arch ribs (outside) every 3 m + heavy front portal rib
rib_band = vault(0.12) + outer[::-1]
for k, z in enumerate((-9.0, -6.0, -3.0, 0.0, 3.0, 6.0)):
    extrude(f'rib_{k}', rib_band, depth=0.25, plane='xy', mat='hangar_rib').move(z=z).move(y=0.12)
portal_band = vault(0.25) + vault(-0.35)[::-1]
extrude('portal', portal_band, depth=0.4, plane='xy', mat='hangar_rib').move(z=ZF - 0.4).move(y=0.12)
# hazard stripe on the portal bottom pillars
for s in (-1, 1):
    b, st = hazard(f'portal_haz_{s+1}', 0.58, 1.2, t=0.02, stripe=0.25)
    for p in (b, st): p.move(s * (HW - 0.05), 0.75, ZF + 0.011)

# sliding doors pushed open to the sides (in front of the walls), on top/bottom rails
for s, nm in ((-1, 'l'), (1, 'r')):
    for k in range(2):
        x = s * (HW - 1.0 - k * 1.9)
        d = box(f'door_{nm}_{k}', (1.9, 4.4, 0.14), bevel=0.03, bevel_segments=1, mat='door_blue').to(x=x, y=0.12 + 2.2, z=ZF + 0.25 + k * 0.16)
        for j in range(3):
            box(f'door_rib_{nm}_{k}_{j}', (1.9, 0.08, 0.04), mat='hangar_rib').to(x=x, y=0.12 + 0.7 + j * 1.5, z=ZF + 0.34 + k * 0.16)
        box(f'door_window_{nm}_{k}', (1.2, 0.5, 0.03), mat='window_dark' if False else 'glass_c').to(x=x, y=3.6, z=ZF + 0.33 + k * 0.16)
    box(f'door_rail_top_{nm}', (4.2, 0.15, 0.5), mat='hangar_rib').to(x=s * (HW - 2.0), y=4.59, z=ZF + 0.3)
    box(f'door_rail_bot_{nm}', (4.2, 0.08, 0.5), mat='hangar_rib').to(x=s * (HW - 2.0), y=0.16, z=ZF + 0.3)

# side wall windows strip + small personnel door
for s in (-1, 1):
    for k in range(5):
        box(f'side_window_{s+1}_{k}', (0.06, 0.6, 1.6), mat='glass_c').to(x=s * (HW + 0.01), y=2.5, z=-7.0 + k * 3.0)
box('side_door', (0.08, 2.1, 1.0), mat='door_blue').to(x=HW + 0.02, y=0.12 + 1.05, z=-1.5)
box('side_door_light', (0.2, 0.1, 0.3), mat='glow_warm').to(x=HW + 0.1, y=2.5, z=-1.5)

# lights: floodlights on the portal + hanging lamps inside
for k in range(5):
    x = -5.0 + k * 2.5
    th = math.acos(max(-1, min(1, x / (HW + 0.25))))
    y = 0.12 + WALL + (RISE + 0.25) * math.sin(th)
    box(f'flood_{k}', (0.5, 0.25, 0.25), bevel=0.03, bevel_segments=1, mat='steel_dark').to(x=x, y=y - 0.35, z=ZF + 0.12)
    box(f'flood_lens_{k}', (0.42, 0.18, 0.02), mat='glow_warm').to(x=x, y=y - 0.38, z=ZF + 0.25).rotate(x=20)
for i in range(2):
    for k in range(3):
        x, z = -4.0 + i * 8.0, -5.0 + k * 5.0
        cylinder(f'lamp_cord_{i}_{k}', r=0.02, h=1.6, segments=6, mat='rubber_k').to(x=x, y=6.1 - 0.8 - 0.3 * (abs(x) / HW) ** 2, z=z)
        cone(f'lamp_shade_{i}_{k}', r=0.4, h=0.3, segments=10, mat='hangar_rib').to(x=x, y=4.45, z=z)
        sphere(f'lamp_bulb_{i}_{k}', r=0.14, segments=8, mat='glow_warm').to(x=x, y=4.3, z=z)

# roof sign
sx, sy = 6.0, 0.75
box('sign_board', (sx, sy, 0.15), bevel=0.04, bevel_segments=1, mat='sign_bg').to(y=6.1 + sy / 2, z=ZF - 1.0)
box('sign_frame', (sx + 0.2, 0.12, 0.25), mat='orange_p').to(y=6.1 + sy + 0.06, z=ZF - 1.0)
label('sign_text', 'DREAM IT', 0.48, (0, 6.1 + sy / 2, ZF - 1.0 + 0.075), depth=0.08, mat='orange_p')
for s in (-1, 1):
    box(f'sign_leg_{s+1}', (0.15, 0.5, 0.15), mat='hangar_rib').to(x=s * 2.4, y=5.95, z=ZF - 1.0)
# roof vents
for k in range(3):
    cylinder(f'roof_vent_{k}', r=0.35, h=0.4, segments=8, mat='steel_m').to(y=6.3, z=-6.0 + k * 4.0)
    cone(f'roof_vent_cap_{k}', r=0.5, h=0.25, segments=8, mat='steel_dark').to(y=6.62, z=-6.0 + k * 4.0)

export(OUT + 'hangar.glb')
