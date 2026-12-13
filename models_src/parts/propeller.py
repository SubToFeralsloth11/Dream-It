import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_blade', color='#2b2a28', rough=0.55)
material('m_housing', color='#4a4f57', metal=0.5, rough=0.45)
ZB = -0.11
# 3 blades with yellow tips
b = make_blade('blade', 0.07, 0.53, 0.06, 0.115, 0.06, 0.022, pitch=22, twist_deg=-18, mat='m_blade', z=ZB)
tip = make_blade('blade_tip', 0.53, 0.07, 0.068, 0.068, 0.05, 0.024, pitch=22 - 16, mat='m_yellow', z=ZB)
radial(b, 3, axis='z', name='blade')
radial(tip, 3, axis='z', name='blade_tip')
cuff = cylinder('cuff', r=0.026, h=0.1, axis='y', segments=8, at=(0, 0.11, ZB), mat='m_dsteel')
radial(cuff, 3, axis='z', name='cuff')
# spinner (nose, -Z) + backplate
revolve('spinner', [(0.0, -0.225), (0.028, -0.215), (0.058, -0.19), (0.083, -0.15), (0.1, -0.1), (0.104, -0.075),
                    (0.0, -0.075)], axis='z', mat='m_red')
cylinder('backplate', r=0.108, h=0.014, axis='z', at=(0, 0, -0.068), mat='m_chrome')
cylinder('shaft', r=0.025, h=0.04, axis='z', segments=8, at=(0, 0, -0.045), mat='m_steel')
merge('blade*', 'cuff*', 'spinner', 'backplate', 'shaft', prefix='prop')
group('spin', 'prop_*')
# motor housing (+Z)
revolve('housing', [(0.0, -0.03), (0.08, -0.03), (0.1, -0.01), (0.12, 0.06), (0.13, 0.17), (0.13, 0.2), (0.0, 0.2)],
        axis='z', mat='m_housing')
rib = box('rib', (0.012, 0.016, 0.15), bevel=0.004, bevel_segments=1, at=(0, 0.128, 0.11), mat='m_alu').rotate(x=-5, about=(0, 0.128, 0.11))
radial(rib, 12, axis='z', name='rib')
cylinder('stripe', r=0.124, h=0.02, axis='z', at=(0, 0, 0.03), mat='m_yellow')
box('flange', (0.29, 0.29, 0.025), bevel=0.012, bevel_segments=1, at=(0, 0, 0.2125), mat='m_dsteel')
for sx in (-1, 1):
    for sy in (-1, 1):
        cylinder(f'fl_bolt{sx}{sy}', r=0.012, h=0.012, axis='z', segments=6, at=(sx * 0.115, sy * 0.115, 0.195), mat='m_bolt')
box('label', (0.06, 0.004, 0.05), at=(0, -0.128, 0.13), mat='m_white').rotate(x=-5)
merge('housing', 'rib*', 'stripe', 'flange', 'fl_bolt*', 'label', prefix='motor')
expect('*', size=(None, 0.92, 0.45), tol=0.04)
finish('propeller', axes='z')
