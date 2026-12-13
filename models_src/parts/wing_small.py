import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(10)
material('m_skin', color='#e9e7e1', metal=0.25, rough=0.45)
SPAN, CH, T = 1.6, 0.55, 0.08
af, top = airfoil(CH, T, n=7)
cap_w = 0.02
extrude('wing', af, depth=SPAN - 2 * cap_w, plane='zy', mat='m_skin', center=True)
for s in (-1, 1):
    extrude(f'cap{s}', af, depth=cap_w, plane='zy', mat='m_blue', center=True).move(s * (SPAN - cap_w) / 2, 0, 0)
# spanwise seams (spar lines) + rivet rows on top
for i, z in enumerate((-0.12, 0.08)):
    y = top(z)
    box(f'seam{i}', (SPAN - 2 * cap_w, 0.007, 0.006), at=(0, y - 0.002, z), mat='m_dsteel')
    r = cylinder(f'rivet{i}', r=0.004, h=0.008, segments=6, at=(-0.72, top(z + 0.015) - 0.002, z + 0.015), mat='m_bolt')
    array(r, 19, step=(0.08, 0, 0), name=f'rivet{i}')
# chordwise rib seams
for i, x in enumerate((-0.4, 0.0, 0.4)):
    for j, z in enumerate((-0.2, -0.05, 0.1, 0.2)):
        pass
    box(f'rib{i}', (0.006, 0.007, 0.4), at=(x, top(-0.02) - 0.002, -0.02), mat='m_dsteel')
# aileron seam near trailing edge + stripe
box('aileron_seam', (1.2, 0.007, 0.006), at=(0, top(0.18) - 0.002, 0.18), mat='m_dark')
box('stripe', (0.08, 0.006, 0.25), at=(0.6, top(0.0) - 0.001, -0.06), mat='m_blue')
merge('*', prefix='wing')
expect('*', size=(1.6, 0.08, 0.55), tol=0.01)
finish('wing_small')
