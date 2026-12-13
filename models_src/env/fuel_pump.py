import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('pump_red', color='#c92a22', metal=0.3, rough=0.35)
material('pump_cream', color='#f1e7cf', metal=0.1, rough=0.4)
material('globe', color='#fff6e0', emissive='#ffe9b0')

box('plinth', (0.56, 0.08, 0.46), bevel=0.012, bevel_segments=1, mat='concrete').ground()
body = box('body', (0.46, 1.25, 0.36), bevel=0.05, bevel_segments=1, mat='pump_red').to(y=0.08 + 0.625)
box('top_cap', (0.4, 0.08, 0.3), bevel=0.03, bevel_segments=1, mat='chrome_m').to(y=1.37)
cylinder('globe_base', r=0.1, h=0.05, segments=12, mat='chrome_m').to(y=1.435)
sphere('globe', size=(0.34, 0.3, 0.14), segments=12, mat='globe').to(y=1.6)
torus('globe_ring', R=0.165, r=0.015, axis='z', segments=12, ring_segments=4, mat='pump_red').to(y=1.6)
label('globe_text', 'GAS', 0.07, (0, 1.6, 0.06), depth=0.012, mat='red_p')
for p in label('globe_text_b', 'GAS', 0.07, (0, 1.6, 0.06), depth=0.012, mat='red_p'):
    p.rotate(y=180, about=(0, 1.6, 0))
# dial face with numbers + price window
box('dial_bezel', (0.36, 0.36, 0.03), bevel=0.02, bevel_segments=1, mat='chrome_m').to(y=1.05, z=0.18)
box('dial_face', (0.3, 0.3, 0.01), mat='pump_cream').to(y=1.05, z=0.198)
for k in range(12):
    a = math.radians(90 - k * 30)
    box(f'dial_tick_{k}', (0.012, 0.03, 0.004), mat='haz_k').to(x=0.12 * math.cos(a), y=1.05 + 0.12 * math.sin(a), z=0.205).rotate(z=-k * 30)
box('dial_needle', (0.008, 0.1, 0.004), mat='red_p').to(y=1.09, z=0.205).rotate(z=-35, about=(0, 1.05, 0.205))
cylinder('dial_hub', r=0.015, h=0.01, axis='z', segments=8, mat='haz_k').to(y=1.05, z=0.207)
box('price_window', (0.28, 0.08, 0.012), mat='screen_k').to(y=0.8, z=0.186)
for k in range(4):
    box(f'price_digit_{k}', (0.04, 0.05, 0.004), mat='glow_orange').to(x=-0.09 + k * 0.06, y=0.8, z=0.193)
# stripes + brand plate
for y in (0.3, 0.38):
    box(f'stripe_{int(y*100)}', (0.462, 0.03, 0.362), mat='pump_cream').to(y=y)
box('brand_plate', (0.3, 0.14, 0.01), bevel=0.01, bevel_segments=1, mat='pump_cream').to(y=0.58, z=0.185)
label('brand_text', 'FUEL', 0.06, (0, 0.58, 0.19), depth=0.008, mat='red_p')
# nozzle holster on the right side + hose
box('holster', (0.06, 0.14, 0.1), bevel=0.01, bevel_segments=1, mat='chrome_m').to(x=0.26, y=0.95)
box('nozzle_grip', (0.04, 0.16, 0.05), bevel=0.01, bevel_segments=1, mat='plastic_k').to(x=0.3, y=0.9).rotate(z=10)
cylinder('nozzle_spout', r=0.012, h=0.14, segments=8, mat='chrome_m').rotate(z=-70).to(x=0.33, y=1.0, z=0.0)
sweep('hose', circle2d(0.018, segments=6), [(0.24, 0.6, -0.1), (0.3, 0.45, -0.12), (0.31, 0.3, -0.05), (0.29, 0.5, 0.05), (0.3, 0.83, 0.0)], mat='rubber_k')
cylinder('hose_port', r=0.03, h=0.04, axis='x', segments=8, mat='chrome_m').to(x=0.24, y=0.6, z=-0.1)

export(OUT + 'fuel_pump.glb')
