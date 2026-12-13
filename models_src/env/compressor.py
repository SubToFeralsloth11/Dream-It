import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('tank_red', color='#c9281e', metal=0.4, rough=0.35)

TR = 0.16
TY = 0.3
# horizontal tank with domed ends
cylinder('tank', r=TR, h=0.68, axis='x', segments=12, mat='tank_red').to(y=TY)
for s, nm in ((-1, 'l'), (1, 'r')):
    d = sphere(f'tank_end_{nm}', size=(0.12, 2 * TR, 2 * TR), segments=12, mat='tank_red').to(x=s * 0.34, y=TY)
    trim(d, 'x', s * 0.34, keep='above' if s > 0 else 'below')
for x in (-0.2, 0.2):
    tube(f'tank_band_{int((x+1)*10)}', r=TR + 0.004, h=0.03, thickness=0.006, axis='x', segments=12, mat='steel_dark').to(x=x, y=TY)
# wheels at the right end, rubber foot at the left
for sz in (-1, 1):
    cylinder(f'wheel_{sz+1}', r=0.1, h=0.05, axis='z', segments=12, mat='rubber_k').to(x=0.28, y=0.1, z=sz * 0.175)
    cylinder(f'wheel_hub_{sz+1}', r=0.04, h=0.054, axis='z', segments=8, mat='steel_m').to(x=0.28, y=0.1, z=sz * 0.175)
cylinder('axle', r=0.012, h=0.32, axis='z', segments=8, mat='steel_dark').to(x=0.28, y=0.1)
box('axle_bracket', (0.06, 0.08, 0.2), mat='steel_dark').to(x=0.28, y=0.135)
box('foot', (0.08, 0.14, 0.22), bevel=0.01, bevel_segments=1, mat='steel_dark').to(x=-0.27, y=0.07)
box('foot_pad', (0.09, 0.02, 0.24), mat='rubber_k').to(x=-0.27, y=0.01)
# motor + pump on top
box('deck', (0.36, 0.02, 0.24), mat='steel_dark').to(x=-0.02, y=TY + TR + 0.01)
cylinder('motor', r=0.09, h=0.22, axis='x', segments=10, mat='plastic_k').to(x=-0.1, y=TY + TR + 0.1)
for k in range(5):
    tube(f'motor_fin_{k}', r=0.095, h=0.01, thickness=0.01, axis='x', segments=10, mat='plastic_g').to(x=-0.18 + k * 0.035, y=TY + TR + 0.1)
box('pump_block', (0.1, 0.12, 0.1), bevel=0.01, bevel_segments=1, mat='steel_m').to(x=0.07, y=TY + TR + 0.08)
for k in range(4):
    box(f'pump_fin_{k}', (0.12, 0.008, 0.12), mat='steel_m').to(x=0.07, y=TY + TR + 0.06 + k * 0.025)
cylinder('pump_head', r=0.045, h=0.04, segments=8, mat='steel_dark').to(x=0.07, y=TY + TR + 0.16)
box('belt_guard', (0.06, 0.18, 0.04), bevel=0.01, bevel_segments=1, mat='haz_y').to(x=0.0, y=TY + TR + 0.09, z=-0.12)
# handle
sweep('handle', circle2d(0.012, segments=8), [(0.32, TY + 0.1, -0.12), (0.42, TY + 0.42, -0.12), (0.42, TY + 0.42, 0.12), (0.32, TY + 0.1, 0.12)], mat='chrome_m')
cylinder('grip', r=0.018, h=0.18, axis='z', segments=8, mat='rubber_k').to(x=0.42, y=TY + 0.42)
# pressure gauge, regulator, outlet + coiled hose
cylinder('manifold', r=0.02, h=0.08, segments=8, mat='brass').to(x=0.18, y=TY + TR + 0.04, z=0.06)
cylinder('gauge', r=0.04, h=0.02, axis='z', segments=10, mat='chrome_m').to(x=0.18, y=TY + TR + 0.1, z=0.08)
cylinder('gauge_face', r=0.032, h=0.003, axis='z', segments=10, mat='white_p').to(x=0.18, y=TY + TR + 0.1, z=0.0915)
box('gauge_needle', (0.003, 0.026, 0.002), mat='red_p').to(x=0.18, y=TY + TR + 0.108, z=0.094).rotate(z=-30)
cylinder('regulator_knob', r=0.02, h=0.03, axis='z', segments=8, mat='plastic_k').to(x=0.18, y=TY + TR + 0.05, z=0.095)
for k in range(3):
    torus(f'hose_coil_{k}', R=0.11 - k * 0.004, r=0.012, axis='x', segments=12, ring_segments=4, mat='haz_y').to(x=-0.405 - k * 0.015, y=TY + 0.02, z=0.0)
sweep('hose_link', circle2d(0.01, segments=6), [(0.18, TY + TR + 0.04, 0.1), (0.1, TY + TR + 0.02, 0.17), (-0.2, TY + 0.08, 0.17), (-0.4, TY + 0.13, 0.03)], mat='haz_y')
cylinder('drain_valve', r=0.012, h=0.03, segments=6, mat='brass').to(x=0.0, y=TY - TR - 0.005)
label('brand', 'AIR', 0.06, (-0.1, TY + 0.0, TR + 0.0), depth=0.006, mat='white_p')

export(OUT + 'compressor.glb')
