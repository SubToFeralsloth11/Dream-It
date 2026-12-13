import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(10)
material('m_lamp_body', color='#e3b51e', rough=0.5)
# base + socket
revolve('base', [(0.0, 0.0), (0.085, 0.0), (0.09, 0.008), (0.08, 0.03), (0.04, 0.045), (0.0, 0.045)], mat='m_lamp_body')
cylinder('socket', r=0.025, h=0.03, segments=10, at=(0, 0.058, 0), mat='m_alu')
# bulb (group 'bulb')
revolve('bulb_glass', [(0.0, 0.07), (0.018, 0.075), (0.04, 0.1), (0.05, 0.13), (0.045, 0.16), (0.025, 0.178), (0.0, 0.182)],
        segments=10, mat='m_glow_white')
group('bulb', 'bulb_glass')
# cage: rings + wires
for i, (y, R) in enumerate(((0.04, 0.072), (0.12, 0.07), (0.19, 0.045))):
    torus(f'cage_ring{i}', R=R, r=0.004, segments=10, ring_segments=4, at=(0, y, 0), mat='m_dsteel')
w = sweep('cage_wire', circle2d(0.004, 4), [(0.072, 0.04, 0), (0.074, 0.12, 0), (0.06, 0.17, 0), (0.0, 0.2, 0)], mat='m_dsteel')
radial(w, 6, axis='y', name='cage_wire')
# top hook
cylinder('hook_base', r=0.014, h=0.02, segments=8, at=(0, 0.207, 0), mat='m_dsteel')
torus('hook', R=0.02, r=0.005, axis='z', segments=8, ring_segments=4, at=(0, 0.234, 0), mat='m_dsteel')
box('switch', (0.02, 0.015, 0.02), at=(0.07, 0.035, 0), mat='m_red')
merge('base', 'socket', 'cage*', 'hook*', 'switch', prefix='lamp')
expect('*', size=(0.18, 0.25, 0.18), tol=0.02)
finish('lamp')
