import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_spring', color='#4f8fd6', metal=0.7, rough=0.35)
R, WR, TURNS = 0.08, 0.014, 6
y0, y1 = -0.152, 0.152
pts = []
N = TURNS * 10
for i in range(N + 1):
    t = i / N
    a = 2 * math.pi * TURNS * t
    # flattened (closed) end coils
    y = y0 + WR + (y1 - y0 - 2 * WR) * t
    pts.append((R * math.cos(a), y, R * math.sin(a)))
sweep('coil', circle2d(WR, 6), pts, mat='m_spring')
for s, y in ((-1, -0.1625), (1, 0.1625)):
    cylinder(f'plate{s}', r=0.1, h=0.025, segments=10, at=(0, y, 0), mat='m_dsteel')
    cylinder(f'boss{s}', r=0.035, h=0.025, segments=8, at=(0, y - s * 0.02, 0), mat='m_steel')
    bolts_ring(f'plate_bolt{s}', 4, 0.075, 0.008, 0.032, axis='y', at=(0, y, 0))
merge('*', prefix='spring')
expect('*', size=(0.2, 0.35, 0.2), tol=0.02)
finish('spring')
