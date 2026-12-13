import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('ext_red', color='#d0201a', metal=0.3, rough=0.3)

R = 0.075
# wall bracket (back plate at -Z) + strap
box('wall_plate', (0.1, 0.42, 0.01), bevel=0.003, bevel_segments=1, mat='steel_dark').to(y=0.27, z=-0.095)
for i, y in enumerate((0.1, 0.45)):
    bolt(f'wall_bolt_{i}', (0, y, -0.09), '+z', r=0.008, h=0.005)
box('bracket_arm', (0.06, 0.02, 0.04), mat='steel_dark').to(y=0.4, z=-0.075)
tube('bracket_strap', r=R + 0.006, h=0.03, thickness=0.004, segments=12, mat='steel_dark').to(y=0.25, z=0.0)
box('bracket_shelf', (0.12, 0.01, 0.12), mat='steel_dark').to(y=0.005, z=-0.02)
# cylinder body + domed top
cylinder('body', r=R, h=0.4, segments=12, mat='ext_red').to(y=0.01 + 0.2)
sphere('dome', size=(2 * R, 0.07, 2 * R), segments=12, mat='ext_red').to(y=0.41)
trim('dome', 'y', 0.41, keep='above')
cylinder('base_ring', r=R + 0.003, h=0.02, segments=12, mat='plastic_k').to(y=0.02)
# label band
cylinder('label', r=R + 0.002, h=0.14, segments=12, mat='label_w').to(y=0.24)
box('label_band', (0.07, 0.02, 0.004), mat='ext_red').to(y=0.27, z=R + 0.003)
box('label_icon', (0.03, 0.04, 0.004), mat='haz_k').to(y=0.22, z=R + 0.003)
# valve head, lever, handle, gauge, pin
cylinder('neck', r=0.022, h=0.03, segments=8, mat='brass').to(y=0.46)
box('valve', (0.05, 0.05, 0.05), bevel=0.008, bevel_segments=1, mat='steel_m').to(y=0.495)
lever = box('lever', (0.03, 0.012, 0.14), bevel=0.004, bevel_segments=1, mat='plastic_k').to(y=0.532, z=0.03).rotate(x=-10)
box('handle', (0.03, 0.012, 0.13), bevel=0.004, bevel_segments=1, mat='plastic_k').to(y=0.515, z=0.045)
cylinder('gauge', r=0.018, h=0.012, axis='x', segments=10, mat='chrome_m').to(x=0.031, y=0.5)
cylinder('gauge_face', r=0.014, h=0.002, axis='x', segments=10, mat='glow_green').to(x=0.038, y=0.5)
cylinder('pin_ring', r=0.012, h=0.003, axis='x', segments=8, mat='haz_y').to(x=-0.0265, y=0.505, z=0.0)
# hose down the side to a nozzle clipped to the body
sweep('hose', circle2d(0.008, segments=6), [(0, 0.495, -0.025), (0, 0.48, -0.06), (-0.04, 0.42, -0.08), (-0.075, 0.33, -0.03), (-0.08, 0.2, 0.0)], mat='rubber_k')
cylinder('nozzle', r=0.012, r2=0.016, h=0.07, segments=8, mat='plastic_k').to(x=-0.08, y=0.15)

export(OUT + 'fire_extinguisher.glb')
