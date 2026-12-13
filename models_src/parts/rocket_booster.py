import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_rbody', color='#efeee9', rough=0.5)
# body + nose cone (-Z)
revolve('body', [(0.0, -0.8), (0.04, -0.78), (0.09, -0.72), (0.14, -0.62), (0.17, -0.52), (0.18, -0.44),
                 (0.18, 0.58), (0.165, 0.6), (0.0, 0.6)], axis='z', mat='m_rbody')
for i, z in enumerate((-0.38, -0.1, 0.18)):
    cylinder(f'stripe{i}', r=0.183, h=0.1, axis='z', at=(0, 0, z), mat='m_black' if i != 1 else 'm_orange')
cylinder('nose_tip', r=0.035, r2=0.0, h=0.05, axis='z', at=(0, 0, -0.79), mat='m_dsteel')
torus('nose_ring', R=0.18, r=0.008, axis='z', ring_segments=4, at=(0, 0, -0.44), mat='m_dsteel')
# rivet rings
for i, z in enumerate((-0.43, 0.42)):
    rv = cylinder(f'rivet{i}', r=0.006, h=0.008, axis='y', segments=6, at=(0, 0.182, z), mat='m_bolt')
    radial(rv, 16, axis='z', name=f'rivet{i}')
# raceway (cable tunnel) on the side
box('raceway', (0.02, 0.03, 0.8), bevel=0.006, bevel_segments=1, at=(0.188, 0.0, 0.0), mat='m_rbody')
# fins at the back
fin = extrude('fin', [(0.2, 0.17), (0.55, 0.17), (0.56, 0.3), (0.42, 0.3)], depth=0.02, plane='zy', mat='m_red').move(-0.01, 0, 0)
radial(fin, 4, axis='z', name='fin')
# nozzle (+Z)
revolve('nozzle', [(0.09, 0.59), (0.11, 0.6), (0.125, 0.66), (0.16, 0.75), (0.175, 0.8), (0.16, 0.8),
                   (0.14, 0.74), (0.1, 0.66), (0.075, 0.62)], axis='z', mat='m_dsteel')
cylinder('nozzle_core', r=0.08, h=0.01, axis='z', at=(0, 0, 0.62), mat='m_glow_orange')
text('label', 'DREAM IT', height=0.05, depth=0.004, mat='m_black').rotate(x=-90).rotate(y=90).move(0, 0.181, 0.0)
merge('*', prefix='booster')
expect('*', size=(0.6, 0.6, 1.6), tol=0.03)
finish('rocket_booster')
