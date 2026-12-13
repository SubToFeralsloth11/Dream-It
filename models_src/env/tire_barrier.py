import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('tire_red', color='#cf2a22', metal=0.0, rough=0.75)
material('tire_white', color='#efede6', metal=0.0, rough=0.75)

RO, RI, H = 0.33, 0.19, 0.33
prof = [(RI, 0.02), (RI + 0.03, 0.0), (RO - 0.04, 0.0), (RO - 0.005, 0.035), (RO, H / 2), (RO - 0.005, H - 0.035),
        (RO - 0.04, H), (RI + 0.03, H), (RI, H - 0.02)]
for row in range(3):
    for col in range(3):
        x = -0.665 + col * 0.665
        m = 'tire_red' if (row + col) % 2 == 0 else 'tire_white'
        t = revolve(f'tire_{row}_{col}', prof, segments=12, mat=m).move(x, row * H, 0)
        cylinder(f'tire_hole_{row}_{col}', r=RI + 0.002, h=0.01, segments=12, mat='rubber_k').to(x=x, y=row * H + 0.03)
# vertical retaining straps + top rail
for col in range(4):
    x = -1.0 + 0.0 + col * 0.665 if col < 3 else 0.998
    x = [-0.995, -0.333, 0.333, 0.995][col]
    box(f'strap_{col}', (0.05, 3 * H + 0.02, 0.012), mat='steel_dark').to(x=x, y=(3 * H + 0.02) / 2, z=0.29)
    box(f'strap_back_{col}', (0.05, 3 * H + 0.02, 0.012), mat='steel_dark').to(x=x, y=(3 * H + 0.02) / 2, z=-0.29)
box('top_belt', (2.0, 0.06, 0.012), mat='rubber_k').to(y=2.5 * H, z=0.302)
for col in range(4):
    bolt(f'belt_bolt_{col}', ([-0.995, -0.333, 0.333, 0.995][col], 2.5 * H, 0.308), '+z', r=0.015, h=0.01)

export(OUT + 'tire_barrier.glb')
