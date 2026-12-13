import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(24)
material('pad_plate', color='#7b838c', metal=0.8, rough=0.4)

R = 4.15
cylinder('base', r=R, h=0.16, segments=6, mat='steel_dark').ground()
cylinder('base_skirt', r=R + 0.0, r2=R - 0.1, h=0.03, segments=6, mat='gunmetal').to(y=0.175)
cylinder('top_plate', r=R - 0.32, h=0.03, segments=6, mat='pad_plate').to(y=0.205)
# hazard edge: one striped strip per hex side, lying flat on the skirt
apo = (R - 0.17) * math.cos(math.radians(30))
side = 2 * (R - 0.17) * math.sin(math.radians(30))
for i in range(6):
    ang = 30 + i * 60     # direction from center to side midpoint (corner at 0 deg)
    b, s = hazard(f'edge_haz_{i}', side - 0.15, 0.24, t=0.02, stripe=0.18)
    for p in (b, s):
        p.rotate(x=-90).move(0, 0.2, apo).rotate(y=90 - ang, about=(0, 0, 0))
# diamond-plate grip pattern: rows of small raised bars on the top plate
for i in range(-5, 6):
    for j in range(-4, 5):
        x, z = i * 0.6 + (0.3 if j % 2 else 0), j * 0.62
        if math.hypot(x, z) < 2.6 and math.hypot(x, z) > 0.9:
            box(f'tread_{i+5}_{j+4}', (0.16, 0.012, 0.04), mat='pad_plate').to(x=x, y=0.226, z=z).rotate(y=45 if (i + j) % 2 else -45)
# glowing cyan ring + inner ring
tube('glow_ring', r=3.0, h=0.025, thickness=0.12, mat='glow_cyan').to(y=0.2275)
tube('glow_ring_inner', r=0.8, h=0.025, thickness=0.06, mat='glow_cyan').to(y=0.2275)
tube('ring_trim', r=3.08, h=0.02, thickness=0.04, mat='steel_dark').to(y=0.23)
# center emblem: chevrons pointing +Z
for k in range(2):
    chev = extrude(f'chevron_{k}', [(-0.35, 0), (0, 0.3), (0.35, 0), (0.35, 0.12), (0, 0.42), (-0.35, 0.12)], depth=0.02, plane='xz', mat='glow_cyan')
    chev.rotate(y=180, about=(0, 0, 0)).move(0, 0.22, -0.2 + k * 0.3)
# corner light pylons + bolts
for i in range(6):
    a = math.radians(i * 60)
    x, z = (R - 0.45) * math.cos(a), (R - 0.45) * math.sin(a)
    box(f'pylon_{i}', (0.18, 0.03, 0.18), bevel=0.01, bevel_segments=1, mat='gunmetal').to(x=x, y=0.235, z=z).rotate(y=-math.degrees(a))
    cylinder(f'pylon_light_{i}', r=0.06, h=0.015, segments=8, mat='glow_cyan').to(x=x, y=0.2575, z=z)
for i in range(24):
    a = math.radians(i * 15 + 7.5)
    bolt(f'plate_bolt_{i}', (3.2 * math.cos(a), 0.218, 3.2 * math.sin(a)), '+y', r=0.03, h=0.012)

export(OUT + 'spawn_pad.glb')
