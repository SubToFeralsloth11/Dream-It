import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(10)
material('m_skin', color='#e9e7e1', metal=0.25, rough=0.45)
SPAN, CH, T = 3.0, 0.85, 0.1
af, top = airfoil(CH, T, n=8)
cap_w = 0.03
extrude('wing', af, depth=SPAN - 2 * cap_w, plane='zy', mat='m_skin', center=True)
for s in (-1, 1):
    extrude(f'cap{s}', af, depth=cap_w, plane='zy', mat='m_red', center=True).move(s * (SPAN - cap_w) / 2, 0, 0)
# red nav light on the left (-X) tip
capsule('nav_light', r=0.022, h=0.12, axis='z', segments=8, at=(-SPAN / 2 + 0.02, 0.0, -0.22), mat='m_glow_red')
box('nav_base', (0.01, 0.03, 0.12), at=(-SPAN / 2 + 0.002, 0.0, -0.22), mat='m_dark')
for i, z in enumerate((-0.2, 0.1)):
    y = top(z)
    box(f'seam{i}', (SPAN - 2 * cap_w, 0.007, 0.008), at=(0, y - 0.002, z), mat='m_dsteel')
    r = cylinder(f'rivet{i}', r=0.005, h=0.008, segments=6, at=(-1.4, top(z + 0.02) - 0.002, z + 0.02), mat='m_bolt')
    array(r, 29, step=(0.1, 0, 0), name=f'rivet{i}')
for i, x in enumerate((-1.0, -0.4, 0.4, 1.0)):
    box(f'rib{i}', (0.008, 0.007, 0.55), at=(x, top(-0.06) - 0.002, -0.06), mat='m_dsteel')
box('flap_seam', (2.2, 0.007, 0.008), at=(0, top(0.28) - 0.002, 0.28), mat='m_dark')
for s in (-1, 1):
    box(f'walk{s}', (0.3, 0.006, 0.4), at=(s * 0.2, top(-0.05) - 0.001, -0.05), mat='m_dark')
box('roundel', (0.16, 0.006, 0.16), at=(1.1, top(-0.05) - 0.001, -0.05), mat='m_blue').rotate(y=45)
merge('*', prefix='wing')
expect('*', size=(3.0, 0.1, 0.85), tol=0.01)
finish('wing_large')
