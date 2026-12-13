import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_body', color='#e6e4de', metal=0.2, rough=0.45)
# mounting plate at -Z (nose)
box('mount_plate', (0.24, 0.24, 0.02), bevel=0.01, bevel_segments=1, at=(0, 0, -0.29), mat='m_dsteel')
for sx in (-1, 1):
    for sy in (-1, 1):
        cylinder(f'mount_bolt{sx}{sy}', r=0.011, h=0.014, axis='z', segments=6, at=(sx * 0.095, sy * 0.095, -0.275), mat='m_bolt')
cylinder('neck', r=0.07, h=0.04, axis='z', at=(0, 0, -0.26), mat='m_dsteel')
# main body
body = revolve('body', [(0.0, -0.245), (0.1, -0.245), (0.112, -0.23), (0.112, 0.02), (0.1, 0.04), (0.0, 0.04)],
               axis='z', mat='m_body')
cylinder('band', r=0.115, h=0.035, axis='z', at=(0, 0, -0.2), mat='m_yellow')
for k in range(6):
    box(f'band_stripe{k}', (0.03, 0.012, 0.036), at=(0, 0.11, -0.2), mat='m_black').rotate(z=20).rotate(z=k * 60, about=(0, 0, -0.2))
cylinder('collar', r=0.118, h=0.02, axis='z', at=(0, 0, 0.03), mat='m_dsteel')
# cooling fins
fin = box('fin', (0.01, 0.042, 0.17), bevel=0.003, bevel_segments=1, at=(0, 0.128, -0.07), mat='m_alu')
radial(fin, 10, axis='z', name='fin')
# feed pipes + panel seams
for s in (-1, 1):
    sweep(f'pipe{s}', circle2d(0.009, 6), [(s * 0.05, 0.075, -0.25), (s * 0.05, 0.085, -0.15), (s * 0.03, 0.1, 0.0), (s * 0.02, 0.09, 0.05)],
          mat='m_chrome')
box('panel_light', (0.03, 0.012, 0.03), at=(0, -0.113, -0.14), mat='m_glow_blue')
# bell nozzle (+Z)
revolve('nozzle', [(0.07, 0.04), (0.088, 0.04), (0.1, 0.12), (0.125, 0.22), (0.148, 0.3),
                   (0.134, 0.3), (0.112, 0.22), (0.086, 0.12), (0.065, 0.06)], axis='z', mat='m_dsteel')
torus('nozzle_rim', R=0.141, r=0.008, axis='z', ring_segments=6, at=(0, 0, 0.295), mat='m_chrome')
cylinder('throat_glow', r=0.07, h=0.01, axis='z', at=(0, 0, 0.055), mat='m_glow_blue')
torus('glow_ring', R=0.083, r=0.007, axis='z', ring_segments=6, at=(0, 0, 0.13), mat='m_glow_blue')
torus('glow_ring2', R=0.066, r=0.006, axis='z', ring_segments=6, at=(0, 0, 0.08), mat='m_glow_blue')
merge('*', prefix='thruster')
expect('*', size=(0.3, 0.3, 0.6), tol=0.02)
finish('thruster_small')
