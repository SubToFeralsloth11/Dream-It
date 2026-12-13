import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_gear', color='#8f979f', metal=0.85, rough=0.35)
N, RO, RR = 12, 0.25, 0.205
pts = []
for k in range(N):
    a = 2 * math.pi * k / N
    da = 2 * math.pi / N
    for f, r in ((-0.27, RR), (-0.15, RO), (0.15, RO), (0.27, RR)):
        pts.append((r * math.cos(a + f * da), r * math.sin(a + f * da)))
    pts.append((RR * math.cos(a + 0.5 * da), RR * math.sin(a + 0.5 * da)))
extrude('rim', pts, depth=0.06, plane='xy', holes=[circle2d(0.165, 12)], center=True, mat='m_gear')
torus('rim_chamfer_f', R=0.17, r=0.008, axis='z', segments=12, ring_segments=4, at=(0, 0, 0.03), mat='m_dsteel')
torus('rim_chamfer_b', R=0.17, r=0.008, axis='z', segments=12, ring_segments=4, at=(0, 0, -0.03), mat='m_dsteel')
sp = box('spoke', (0.035, 0.13, 0.04), bevel=0.006, bevel_segments=1, at=(0, 0.11, 0), mat='m_gear')
radial(sp, 6, axis='z', name='spoke')
hub = cylinder('hub', r=0.06, h=0.08, axis='z', segments=12, mat='m_dsteel')
cut(hub, cylinder('bore', r=0.02, h=0.1, axis='z', segments=8))
box('keyway', (0.008, 0.008, 0.081), at=(0, 0.022, 0), mat='m_black')
bolts_ring('hub_bolt', 4, 0.042, 0.007, 0.084, axis='z', at=(0, 0, 0))
merge('*', prefix='gear')
group('spin', 'gear_*')
expect('*', size=(0.5, 0.5, 0.08), tol=0.01)
finish('gear')
