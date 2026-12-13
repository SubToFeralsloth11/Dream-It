import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette()
material('sandstone', color='#c98f5a', metal=0.0, rough=0.9)
material('sandstone_dk', color='#a8704a', metal=0.0, rough=0.9)
material('sandstone_lt', color='#d9a670', metal=0.0, rough=0.9)

main = rock_hull('rock', (0, 1.0, 0), (1.9, 1.45, 1.6), n=34, seed=3, mat='sandstone')
lobe = rock_hull('rock_lobe', (1.0, 0.7, 0.7), (1.0, 0.8, 0.9), n=14, seed=8, mat='sandstone')
top = rock_hull('rock_cap', (-0.3, 1.9, -0.2), (1.2, 0.55, 1.0), n=14, seed=5, mat='sandstone_lt')
join(main, lobe)
side = rock_hull('rock_slab', (-1.2, 0.6, -0.6), (0.8, 0.75, 1.0), n=12, seed=11, mat='sandstone_dk')
for p in (main, top, side):
    trim(p, 'y', 0.0, keep='above')
rocks = select('rock*')
rocks.resize(x=3.7, y=2.5, z=3.4).ground()
b1 = rock_hull('boulder_a', (1.75, 0.3, 1.35), (0.45, 0.38, 0.42), n=16, seed=2, mat='sandstone_dk')
b2 = rock_hull('boulder_b', (-1.7, 0.22, 1.2), (0.34, 0.27, 0.36), n=14, seed=4, mat='sandstone')
for b in (b1, b2):
    trim(b, 'y', 0.0, keep='above')
    b.ground()

export(OUT + 'rock_big.glb')
