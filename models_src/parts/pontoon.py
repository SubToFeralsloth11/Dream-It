import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_float', color='#e8c22a', metal=0.2, rough=0.45)
# body (bow at -Z)
revolve('body', [(0.0, -1.0), (0.05, -0.97), (0.1, -0.9), (0.145, -0.78), (0.172, -0.6), (0.18, -0.4),
                 (0.18, 0.78), (0.165, 0.88), (0.12, 0.96), (0.06, 0.995), (0.0, 1.0)], axis='z', mat='m_float')
# keel strip, nose bumper
box('keel', (0.03, 0.03, 1.5), bevel=0.008, bevel_segments=1, at=(0, -0.185, 0.05), mat='m_dark')
cylinder('bumper', r=0.05, r2=0.0, h=0.06, axis='z', at=(0, 0, -0.975), mat='m_rubber')
# seam rings + rivets
for i, z in enumerate((-0.55, 0.0, 0.6)):
    tube(f'seam{i}', r=0.183, h=0.012, thickness=0.006, axis='z', at=(0, 0, z), mat='m_dsteel')
# strap mounts on top: band around the body + saddle plate + eye
for i, z in enumerate((-0.4, 0.45)):
    tube(f'strap{i}', r=0.186, h=0.05, thickness=0.01, axis='z', at=(0, 0, z), mat='m_dark')
    box(f'saddle{i}', (0.14, 0.03, 0.1), bevel=0.008, bevel_segments=1, at=(0, 0.19, z), mat='m_steel')
    torus(f'eye{i}', R=0.018, r=0.006, axis='z', segments=8, ring_segments=4, at=(0, 0.215, z), mat='m_chrome')
    for s in (-1, 1):
        cylinder(f'saddle_bolt{i}{s}', r=0.008, h=0.006, segments=6, at=(s * 0.05, 0.207, z), mat='m_bolt')
box('stripe', (0.004, 0.06, 1.0), at=(0.176, 0.0, 0.1), mat='m_red')
box('stripe2', (0.004, 0.06, 1.0), at=(-0.176, 0.0, 0.1), mat='m_red')
cylinder('drain_plug', r=0.015, h=0.01, axis='z', segments=6, at=(0, 0.06, 0.985), mat='m_chrome')
merge('*', prefix='pontoon')
expect('*', size=(0.4, 0.4, 2.0), tol=0.04)
finish('pontoon')
