import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('tube_steel', color='#7d868f', metal=0.8, rough=0.4)
material('lamp_housing', color='#2b2e33', metal=0.5, rough=0.5)
SEG = 24

# main tube (hollow), bottom ring narrows the opening to dia 1.2
tube('tube', r=0.75, h=1.8, thickness=0.05, segments=SEG, mat='tube_steel').to(y=0.06 + 0.9)
tube('bottom_ring', r=0.8, h=0.07, thickness=0.2, segments=SEG, mat='steel_dark').to(y=0.085)
tube('mid_flange', r=0.8, h=0.06, thickness=0.06, segments=SEG, mat='steel_dark').to(y=1.0)
tube('top_flange', r=0.8, h=0.07, thickness=0.1, segments=SEG, mat='steel_dark').to(y=1.865)
bolt_ring('top_bolt', (0, 1.9, 0), 0.77, 16, axis='y', r=0.02, h=0.015, phase=11.25)
bolt_ring('mid_bolt', (0, 1.03, 0), 0.775, 16, axis='y', r=0.018, h=0.012, phase=11.25)
bolt_ring('bot_bolt', (0, 0.12, 0), 0.74, 16, axis='y', r=0.018, h=0.012, phase=11.25)

# rivet rings
for ry, nm in ((0.62, 'a'), (1.4, 'b'), (1.72, 'c')):
    for i in range(24):
        a = 2 * math.pi * i / 24
        sphere(f'rivet_{nm}_{i}', r=0.014, segments=6, mat='bolt').to(x=0.75 * math.cos(a), y=ry, z=0.75 * math.sin(a))
# vertical stiffener ribs
for i in range(8):
    a = 2 * math.pi * (i + 0.5) / 8
    r = box(f'rib_{i}', (0.06, 0.78, 0.04), mat='tube_steel').to(x=0.775 * math.cos(a), y=1.42, z=0.775 * math.sin(a))
    r.rotate(y=-math.degrees(a) + 90)

# warning stripes band near the bottom
tube('stripe_band', r=0.758, h=0.24, thickness=0.01, segments=SEG, mat='haz_k').to(y=0.25)
for i in range(18):
    a = 360 * i / 18
    s = box(f'stripe_{i}', (0.11, 0.3, 0.012), mat='haz_y').rotate(z=35)
    s.to(z=0.758)
    intersect(s, box(f'stripe_clip_{i}', (0.4, 0.24, 0.1), at=(0, 0, 0.758)))
    s.move(y=0.25).rotate(y=a, about=(0, 0, 0))

# orange emissive lamp ring (group 'lamp') in a housing
tube('lamp_housing', r=0.8, h=0.08, thickness=0.05, segments=SEG, mat='lamp_housing').to(y=0.45)
torus('lamp_ring', R=0.795, r=0.028, segments=SEG, ring_segments=6, mat='glow_orange').to(y=0.45)
group('lamp', 'lamp_ring')
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12
    box(f'lamp_cage_{i}', (0.02, 0.1, 0.03), mat='lamp_housing').to(x=0.81 * math.cos(a), y=0.45, z=0.81 * math.sin(a)).rotate(y=-math.degrees(i * 30 + 15) + 90)

# DELIVERY sign plate on +Z side
plate = box('sign_plate', (0.56, 0.14, 0.02), bevel=0.01, bevel_segments=1, mat='haz_y').to(y=1.22, z=0.75)
label('sign_text', 'DELIVERY', 0.07, (0, 1.22, 0.76), depth=0.012, mat='haz_k')
for sx in (-1, 1):
    bolt(f'sign_bolt_{sx+1}', (sx * 0.25, 1.22, 0.76), '+z', r=0.01, h=0.006)

# hinge brackets at the outer edges of the hatches (static)
for s, nm in ((-1, 'l'), (1, 'r')):
    for z in (-0.25, 0.25):
        box(f'hinge_bracket_{nm}_{int((z+1)*10)}', (0.06, 0.05, 0.1), bevel=0.008, bevel_segments=1, mat='steel_dark').to(x=s * 0.62, y=0.05, z=z)

# hatch doors: half discs y 0..0.05, hazard striped underside
for s, nm in ((-1, 'l'), (1, 'r')):
    d = cylinder(f'hatch_{nm}_door', r=0.62, h=0.048, segments=SEG, mat='steel_dark').ground(0.002)
    trim(d, 'x', -0.004 if s < 0 else 0.004, keep='below' if s < 0 else 'above')
    under_b, under_s = hazard(f'hatch_{nm}_haz', 1.3, 1.3, t=0.002, stripe=0.12)
    under_b.delete()
    for p in (under_s,):
        p.rotate(x=90).ground(0)
        intersect(p, cylinder(p.name + '_clip', r=0.61, h=0.002, at=(0, 0.001, 0), segments=SEG))
        trim(p, 'x', -0.004 if s < 0 else 0.004, keep='below' if s < 0 else 'above')
    group(f'hatch_{nm}', f'hatch_{nm}_*')

expect('tube', size=(1.5, None, 1.5))
export(OUT + 'delivery_pipe.glb')
