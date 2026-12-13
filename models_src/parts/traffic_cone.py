import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_cone', color='#f26a1b', rough=0.55)
material('m_reflect', color='#f4f4f0', metal=0.3, rough=0.2)
box('base', (0.35, 0.03, 0.35), bevel=0.012, bevel_segments=1, at=(0, 0.015, 0), mat='m_cone')
box('base_top', (0.26, 0.012, 0.26), bevel=0.006, bevel_segments=1, at=(0, 0.034, 0), mat='m_cone')
revolve('cone', [(0.0, 0.03), (0.125, 0.03), (0.12, 0.05), (0.03, 0.49), (0.022, 0.5), (0.0, 0.5)], mat='m_cone')
def r_at(y):
    return 0.12 + (0.03 - 0.12) * (y - 0.05) / 0.44
for i, (y0, y1) in enumerate(((0.2, 0.26), (0.33, 0.38))):
    revolve(f'band{i}', [(0.0, y0), (r_at(y0) + 0.003, y0), (r_at(y1) + 0.003, y1), (0.0, y1)], mat='m_reflect')
merge('*', prefix='cone')
expect('*', size=(0.35, 0.5, 0.35), tol=0.02)
finish('traffic_cone')
