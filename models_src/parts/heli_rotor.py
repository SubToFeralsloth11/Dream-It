import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(10)
material('m_rblade', color='#3c4046', metal=0.3, rough=0.5)
# mounting base + gearbox (bottom)
box('base', (0.34, 0.04, 0.34), bevel=0.01, bevel_segments=1, at=(0, -0.23, 0), mat='m_dsteel')
for sx in (-1, 1):
    for sz in (-1, 1):
        cylinder(f'base_bolt{sx}{sz}', r=0.012, h=0.014, segments=6, at=(sx * 0.14, -0.204, sz * 0.14), mat='m_bolt')
revolve('gearbox', [(0.0, -0.21), (0.14, -0.21), (0.14, -0.15), (0.1, -0.1), (0.06, -0.08), (0.0, -0.08)], mat='m_alu')
fin = box('gb_fin', (0.01, 0.05, 0.05), at=(0.12, -0.17, 0), mat='m_alu')
radial(fin, 8, axis='y', name='gb_fin')
cylinder('mast', r=0.03, h=0.28, segments=8, at=(0, 0.04, 0), mat='m_chrome')
# swashplate (static lower + rotating upper) with pitch links
cylinder('swash_low', r=0.11, h=0.02, at=(0, -0.02, 0), mat='m_dsteel')
cylinder('swash_up', r=0.1, h=0.018, at=(0, 0.002, 0), mat='m_red')
for s in (-1, 1):
    box(f'swash_arm{s}', (0.02, 0.06, 0.02), at=(s * 0.09, -0.06, 0), mat='m_dsteel')
# hub, grips, blades (spin)
box('hub', (0.3, 0.05, 0.1), bevel=0.012, bevel_segments=1, at=(0, 0.17, 0), mat='m_dsteel')
cylinder('hub_nut', r=0.04, h=0.06, segments=6, at=(0, 0.22, 0), mat='m_chrome')
cylinder('hub_cap', r=0.025, r2=0.012, h=0.016, segments=6, at=(0, 0.258, 0), mat='m_red')
af = [(-0.09, 0.0), (-0.085, 0.008), (-0.06, 0.013), (0.0, 0.01), (0.09, 0.002), (0.09, -0.002),
      (0.0, -0.007), (-0.06, -0.008), (-0.085, -0.005)]
for s in (-1, 1):
    g = box(f'grip{s}', (0.12, 0.06, 0.12), bevel=0.012, bevel_segments=1, at=(s * 0.2, 0.17, 0), mat='m_alu')
    for k in (-1, 1):
        cylinder(f'grip_bolt{s}{k}', r=0.012, h=0.07, segments=6, at=(s * 0.2 + k * 0.03, 0.17, 0), mat='m_bolt')
    sweep(f'pitch_link{s}', circle2d(0.007, 6), [(s * 0.095, 0.01, 0.0), (s * 0.12, 0.08, 0.05), (s * 0.16, 0.15, 0.065)],
          mat='m_chrome')
    bl = extrude(f'blade{s}', af, depth=1.24, plane='zy', mat='m_rblade')  # along +x from 0
    bl.move(0.14 if s > 0 else -1.38, 0.17, 0)
    tip = extrude(f'blade_tip{s}', af, depth=0.12, plane='zy', mat='m_yellow')
    tip.move(1.38 if s > 0 else -1.5, 0.17, 0)
    box(f'blade_root{s}', (0.12, 0.03, 0.16), bevel=0.008, bevel_segments=1, at=(s * 0.3, 0.17, 0), mat='m_dsteel')
    box(f'blade_seam{s}', (0.004, 0.022, 0.182), at=(s * 0.9, 0.17, 0), mat='m_dsteel')
merge('hub', 'hub_nut', 'hub_cap', 'grip*', 'pitch_link*', 'blade*', 'swash_up', prefix='rotor')
group('spin', 'rotor_*')
merge('base', 'base_bolt*', 'gearbox', 'gb_fin*', 'mast', 'swash_low', 'swash_arm*', prefix='mount')
expect('*', size=(3.0, 0.5, None), tol=0.03)
finish('heli_rotor')
