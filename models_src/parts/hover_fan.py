import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(16)
material('m_duct', color='#e8e5dd', metal=0.2, rough=0.45)
# ring duct (axis Y), rounded intake lip on top
revolve('duct', [(0.3, -0.15), (0.34, -0.15), (0.35, -0.13), (0.35, 0.1), (0.34, 0.135), (0.32, 0.15),
                 (0.3, 0.15), (0.285, 0.13), (0.28, 0.1), (0.29, -0.15)], mat='m_duct')
tube('duct_band', r=0.352, h=0.04, thickness=0.006, at=(0, -0.08, 0), mat='m_yellow')
for k in range(12):
    box(f'band_stripe{k}', (0.004, 0.042, 0.04), at=(0.354, -0.08, 0), mat='m_black').rotate(x=35).rotate(y=k * 30, about=(0, 0, 0))
rv = cylinder('rivet', r=0.006, h=0.008, axis='x', segments=6, at=(0.351, 0.06, 0), mat='m_bolt')
radial(rv, 16, axis='y', name='rivet')
# grille over the top
grille = []
for i in range(-4, 5):
    z = i * 0.06
    L = 2 * math.sqrt(max(0.295 ** 2 - z ** 2, 0.0)) + 0.01
    grille.append(box(f'grille{i + 4}', (L, 0.008, 0.008), at=(0, 0.14, z), mat='m_dsteel'))
box('grille_cross', (0.008, 0.008, 0.6), at=(0, 0.14, 0), mat='m_dsteel')
torus('grille_ring', R=0.18, r=0.005, segments=16, ring_segments=4, at=(0, 0.14, 0), mat='m_dsteel')
# motor pod + 4 struts (below the fan)
revolve('motor', [(0.0, -0.15), (0.05, -0.15), (0.075, -0.12), (0.08, -0.04), (0.0, -0.04)], mat='m_dark')
cylinder('motor_cap', r=0.04, h=0.012, segments=10, at=(0, -0.155, 0), mat='m_red')
st = box('strut', (0.22, 0.025, 0.025), bevel=0.006, bevel_segments=1, at=(0.185, -0.09, 0), mat='m_dsteel')
radial(st, 4, axis='y', name='strut')
box('status_light', (0.03, 0.015, 0.006), at=(0, 0.0, 0.353), mat='m_glow_blue')
merge('duct', 'duct_band', 'band_stripe*', 'rivet*', 'grille*', 'motor', 'motor_cap', 'strut*', 'status_light', prefix='duct')
# inner fan (spin, axis Y): hub + 8 pitched blades
cylinder('fan_hub', r=0.06, h=0.05, segments=12, at=(0, 0.0, 0), mat='m_alu')
cylinder('fan_shaft', r=0.015, h=0.04, segments=8, at=(0, -0.035, 0), mat='m_chrome')
cylinder('fan_nut', r=0.025, h=0.02, segments=6, at=(0, 0.035, 0), mat='m_chrome')
b = make_blade('fan_blade', 0.05, 0.225, 0.06, 0.085, 0.07, 0.008, pitch=30, twist_deg=-12, mat='m_dark', z=0.0)
b.rotate(x=-90, about=(0, 0, 0))  # blade now lies along -Z... radial around Y
radial(b, 8, axis='y', name='fan_blade')
merge('fan_*', prefix='fan')
group('spin', 'fan_*')
expect('*', size=(0.7, 0.3, 0.7), tol=0.02)
finish('hover_fan')
