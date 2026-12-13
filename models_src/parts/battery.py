import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_case', color='#232428', rough=0.6)
material('m_lid', color='#33353a', rough=0.55)
material('m_lead', color='#a7a9a6', metal=0.6, rough=0.5)
material('m_label', color='#2a7ad1', rough=0.5)
box('case', (0.3, 0.17, 0.18), bevel=0.008, bevel_segments=1, at=(0, 0.085, 0), mat='m_case')
box('lid', (0.3, 0.02, 0.18), bevel=0.006, bevel_segments=1, at=(0, 0.18, 0), mat='m_lid')
box('lid_ridge', (0.2, 0.012, 0.06), bevel=0.003, bevel_segments=1, at=(0, 0.196, 0.0), mat='m_lid')
for k in range(6):
    cylinder(f'vent_cap{k}', r=0.011, h=0.006, segments=6, at=(-0.075 + k * 0.03, 0.205, 0.0), mat='m_black')
# terminals
for s, m in ((-1, 'm_red'), (1, 'm_black')):
    cylinder(f'post{s}', r=0.012, h=0.03, segments=8, at=(s * 0.11, 0.205, -0.05), mat='m_lead')
    box(f'boot{s}', (0.045, 0.02, 0.045), bevel=0.006, bevel_segments=1, at=(s * 0.11, 0.2, -0.05), mat=m)
    cylinder(f'clamp{s}', r=0.016, h=0.008, segments=6, at=(s * 0.11, 0.216, -0.05), mat='m_lead')
text('plus', '+', height=0.03, depth=0.003, mat='m_red').rotate(x=-90).to(x=-0.11, y=0.1915, z=0.03, anchor='bottom')
box('minus', (0.024, 0.003, 0.007), at=(0.11, 0.1915, 0.03), mat='m_white')
# front label
box('label', (0.24, 0.1, 0.004), at=(0, 0.09, 0.091), mat='m_label')
box('label_band', (0.24, 0.02, 0.005), at=(0, 0.06, 0.091), mat='m_yellow')
text('label_text', '12V', height=0.03, depth=0.003, mat='m_white').to(x=-0.06, y=0.105, z=0.092, anchor='back')
# carry handle lugs on the ends
for s in (-1, 1):
    box(f'lug{s}', (0.008, 0.03, 0.06), at=(s * 0.152, 0.15, 0), mat='m_case')
for k in range(4):
    box(f'rib{k}', (0.004, 0.13, 0.004), at=(-0.12 + k * 0.08, 0.08, -0.091), mat='m_lid')
merge('*', prefix='battery')
expect('*', size=(0.3, 0.22, 0.18), tol=0.02)
finish('battery')
