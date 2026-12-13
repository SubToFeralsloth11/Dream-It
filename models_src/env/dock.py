import sys, os, random; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
random.seed(12)
material('plank_a', color='#b48a5c', metal=0.0, rough=0.85)
material('plank_b', color='#a07a50', metal=0.0, rough=0.85)
material('plank_c', color='#c29a6a', metal=0.0, rough=0.85)
material('pile_wood', color='#6e5238', metal=0.0, rough=0.9)
material('rope', color='#d8c79a', metal=0.0, rough=0.9)
material('algae', color='#3f5a3a', metal=0.0, rough=0.9)

W, L, TOP = 3.0, 12.0, 1.0
PT = 0.06
# deck planks across X, along the length Z
n = int(L / 0.2)
for i in range(n):
    z = -L / 2 + 0.1 + i * 0.2
    box(f'plank_{i}', (W, PT, 0.185), mat=random.choice(['plank_a', 'plank_b', 'plank_c'])).to(x=random.uniform(-0.02, 0.02), y=TOP - PT / 2, z=z)
# stringers + cap beams
for x in (-1.2, -0.4, 0.4, 1.2):
    box(f'stringer_{int((x+2)*10)}', (0.1, 0.18, L), mat='pile_wood').to(x=x, y=TOP - PT - 0.09)
# piles (posts down to the ground) with algae line + cross bracing
for k in range(7):
    z = -L / 2 + 0.3 + k * (L - 0.6) / 6
    box(f'cap_beam_{k}', (W + 0.1, 0.2, 0.16), mat='pile_wood').to(y=TOP - PT - 0.18 - 0.1, z=z)
    for s in (-1, 1):
        cylinder(f'pile_{k}_{s+1}', r=0.12, h=TOP - PT, segments=8, mat='pile_wood').to(x=s * 1.4, y=(TOP - PT) / 2, z=z)
        cylinder(f'pile_algae_{k}_{s+1}', r=0.125, h=0.3, segments=8, mat='algae').to(x=s * 1.4, y=0.15, z=z)
    if k % 2 == 0:
        br = box(f'brace_{k}', (math.hypot(2.8, 0.6), 0.08, 0.06), mat='pile_wood').to(y=0.45, z=z + 0.14)
        br.rotate(z=math.degrees(math.atan2(0.6, 2.8)))
# bollards on the edges with rope coils
for k, z in enumerate((-4.5, 0.0, 4.5)):
    for s in (-1, 1):
        cylinder(f'bollard_{k}_{s+1}', r=0.09, h=0.18, segments=8, mat='steel_dark').to(x=s * 1.32, y=TOP + 0.09, z=z)
        cylinder(f'bollard_cap_{k}_{s+1}', r=0.12, h=0.03, segments=8, mat='steel_dark').to(x=s * 1.32, y=TOP + 0.195, z=z)
        if (k + s) % 2 == 0:
            torus(f'rope_coil_{k}_{s+1}', R=0.11, r=0.022, segments=10, ring_segments=4, mat='rope').to(x=s * 1.32, y=TOP + 0.07, z=z)
            torus(f'rope_coil2_{k}_{s+1}', R=0.17, r=0.022, segments=10, ring_segments=4, mat='rope').to(x=s * 1.32 - s * 0.05, y=TOP + 0.022, z=z + 0.2)
# swim ladder at the far end (+Z)
for s in (-1, 1):
    cylinder(f'ladder_rail_{s+1}', r=0.025, h=1.24, segments=6, mat='chrome_m').to(x=s * 0.25, y=0.62, z=L / 2 + 0.06)
    torus(f'ladder_hand_{s+1}', R=0.12, r=0.025, axis='x', segments=8, ring_segments=4, mat='chrome_m').to(x=s * 0.25, y=1.12, z=L / 2 - 0.05)
for k in range(4):
    box(f'ladder_step_{k}', (0.5, 0.03, 0.08), mat='chrome_m').to(y=0.2 + k * 0.22, z=L / 2 + 0.06)
# life ring lying on the deck
torus('life_ring', R=0.22, r=0.05, segments=12, ring_segments=6, mat='red_p').to(x=-0.9, y=TOP + 0.043, z=5.2)
for k in range(4):
    box(f'life_ring_band_{k}', (0.07, 0.09, 0.07), mat='white_p').to(x=-0.9 + 0.22 * math.sin(k * math.pi / 2), y=TOP + 0.045, z=5.2 + 0.22 * math.cos(k * math.pi / 2))

export(OUT + 'dock.glb')
