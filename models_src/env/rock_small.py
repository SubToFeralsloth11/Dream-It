import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette()
material('sandstone', color='#c08a58', metal=0.0, rough=0.9)
material('sandstone_lt', color='#d6a36e', metal=0.0, rough=0.9)

r = rock_hull('rock', (0, 0.3, 0), (0.5, 0.36, 0.45), n=26, seed=21, mat='sandstone')
c = rock_hull('rock_chip', (0.15, 0.45, -0.05), (0.3, 0.17, 0.28), n=12, seed=6, mat='sandstone_lt')
for p in (r, c):
    trim(p, 'y', 0.0, keep='above')
select('rock*').resize(x=1.0, y=0.6, z=0.9).ground()

export(OUT + 'rock_small.glb')
