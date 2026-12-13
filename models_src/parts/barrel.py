import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_drum', color='#b92a22', metal=0.35, rough=0.45)
# drum with rolled rims and two rolling hoops
prof = [(0.0, 0.0), (0.28, 0.0), (0.3, 0.012), (0.3, 0.03), (0.285, 0.04), (0.285, 0.29), (0.3, 0.3),
        (0.3, 0.33), (0.285, 0.34), (0.285, 0.56), (0.3, 0.57), (0.3, 0.6), (0.285, 0.61), (0.285, 0.86),
        (0.3, 0.87), (0.3, 0.888), (0.28, 0.9), (0.27, 0.9), (0.27, 0.885), (0.0, 0.885)]
revolve('drum', prof, mat='m_drum')
# lid: bung + vent cap
cylinder('bung', r=0.035, h=0.02, segments=6, at=(0.15, 0.893, 0.0), mat='m_steel')
cylinder('vent', r=0.022, h=0.016, segments=6, at=(-0.17, 0.891, 0.05), mat='m_steel')
box('lid_seam', (0.4, 0.004, 0.006), at=(0, 0.886, -0.1), mat='m_dsteel')
# hazard label on +Z side
box('label', (0.22, 0.24, 0.01), at=(0, 0.45, 0.284), mat='m_white')
box('label_diamond', (0.13, 0.13, 0.012), at=(0, 0.45, 0.285), mat='m_yellow').rotate(z=45)
box('label_diamond_in', (0.1, 0.1, 0.014), at=(0, 0.45, 0.285), mat='m_black').rotate(z=45)
extrude('flame', [(-0.025, -0.035), (0.025, -0.035), (0.015, 0.0), (0.02, 0.03), (0.0, 0.01), (-0.012, 0.04), (-0.02, 0.0)],
        depth=0.004, plane='xy', mat='m_yellow').move(0, 0.445, 0.291)
for k in range(3):
    box(f'stripe{k}', (0.05, 0.02, 0.012), at=(-0.06 + k * 0.06, 0.35, 0.285), mat='m_black').rotate(z=30)
merge('*', prefix='barrel')
expect('*', size=(0.6, 0.9, 0.6), tol=0.02)
finish('barrel')
