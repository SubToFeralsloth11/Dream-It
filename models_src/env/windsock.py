import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
material('sock_orange', color='#ff6a14', metal=0.0, rough=0.6)
material('sock_white', color='#f4f2ec', metal=0.0, rough=0.6)
material('pole_white', color='#e8e8e4', metal=0.4, rough=0.4)

# base, pole with red/white bands
box('base_slab', (0.4, 0.08, 0.4), bevel=0.01, bevel_segments=1, mat='concrete').ground()
box('base_plate', (0.24, 0.02, 0.24), mat='steel_dark').to(y=0.09)
for sx in (-1, 1):
    for sz in (-1, 1):
        bolt(f'base_bolt_{sx+1}{sz+1}', (sx * 0.09, 0.1, sz * 0.09), '+y', r=0.012, h=0.012)
cylinder('pole', r=0.04, h=4.7, segments=8, mat='pole_white').to(y=0.1 + 2.35)
for k in range(4):
    cylinder(f'pole_band_{k}', r=0.042, h=0.3, segments=8, mat='red_p').to(y=0.5 + k * 1.1)
cylinder('pole_cap', r=0.05, h=0.04, segments=8, mat='steel_dark').to(y=4.82)
sphere('obstruction_light', r=0.06, segments=8, mat='glow_red').to(y=4.9)

# swivel collar + 1 m tapered striped sock along +X (group 'sock'; rotates about the pole axis x=0,z=0)
SY = 4.55
cylinder('sock_swivel', r=0.06, h=0.12, segments=8, mat='steel_dark').to(y=SY)
cylinder('sock_arm', r=0.012, h=0.2, axis='x', segments=6, mat='steel_dark').to(x=0.13, y=SY)
torus('sock_hoop', R=0.18, r=0.012, axis='x', segments=12, ring_segments=4, mat='steel_dark').to(x=0.23, y=SY)
r0, r1, L = 0.185, 0.08, 0.95
box('sock_spoke', (0.012, 0.36, 0.012), mat='steel_dark').to(x=0.23, y=SY)
for k in range(5):
    a, b = r0 + (r1 - r0) * k / 5, r0 + (r1 - r0) * (k + 1) / 5
    s = cylinder(f'sock_band_{k}', r=a, r2=b, h=L / 5, axis='x', segments=12, mat='sock_orange' if k % 2 == 0 else 'sock_white')
    s.to(x=0.24 + L / 10 + k * L / 5, y=SY - 0.02 * k * k / 4)
    s.rotate(z=-2.5 * k, about=(0.24, SY, 0))
group('sock', 'sock_*')

export(OUT + 'windsock.glb')
