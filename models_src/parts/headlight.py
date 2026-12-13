import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
# housing (round-backed bucket), lens on -Z
revolve('housing', [(0.0, 0.1), (0.04, 0.1), (0.07, 0.085), (0.088, 0.05), (0.09, 0.0), (0.09, -0.06), (0.0, -0.06)],
        axis='z', segments=12, mat='m_black')
torus('bezel', R=0.083, r=0.012, axis='z', segments=12, ring_segments=6, at=(0, 0, -0.068), mat='m_chrome')
cylinder('lens', r=0.077, h=0.016, axis='z', segments=12, at=(0, 0, -0.07), mat='m_glow_white')
sphere('lens_dome', size=(0.15, 0.15, 0.03), segments=12, at=(0, 0, -0.078), mat='m_glow_white')
# lens grid lines
for k in (-1, 1):
    box(f'lens_line{k}', (0.13, 0.004, 0.004), at=(0, k * 0.03, -0.092), mat='m_chrome')
# mounting bracket (U yoke + foot) below
for s in (-1, 1):
    box(f'yoke{s}', (0.012, 0.05, 0.04), at=(s * 0.096, -0.05, 0.01), mat='m_dsteel')
    cylinder(f'pivot{s}', r=0.014, h=0.012, axis='x', segments=6, at=(s * 0.103, -0.02, 0.01), mat='m_bolt')
box('yoke_base', (0.21, 0.012, 0.04), at=(0, -0.081, 0.01), mat='m_dsteel')
box('foot', (0.06, 0.012, 0.08), at=(0, -0.09, 0.02), mat='m_dsteel')
cylinder('foot_bolt', r=0.008, h=0.01, segments=6, at=(0, -0.095, 0.05), mat='m_bolt')
# wire out the back
sweep('wire', circle2d(0.006, 5), [(0, -0.02, 0.095), (0, -0.04, 0.105), (0.0, -0.075, 0.1)], mat='m_rubber')
merge('*', prefix='headlight')
expect('*', size=(0.22, 0.18, 0.2), tol=0.02)
finish('headlight')
