import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
material('term_body', color='#4a5560', metal=0.5, rough=0.45)
material('term_bezel', color='#2a2f35', metal=0.3, rough=0.55)

HY = 0.42          # housing center height
HW, HH = 0.9, 0.6  # housing size
FZ = 0.075         # bezel front face z

# stand: base plate + angled neck
box('base_plate', (0.52, 0.035, 0.3), bevel=0.01, bevel_segments=1, mat='term_body').to(y=0.0175, z=-0.0)
box('base_trim', (0.46, 0.008, 0.28), mat='haz_k').to(y=0.039)
for x in (-0.2, 0.2):
    for z in (-0.1, 0.1):
        bolt(f'base_bolt_{int((x+1)*10)}_{int((z+1)*10)}', (x, 0.035, z), '+y', r=0.012, h=0.008)
neck = box('neck', (0.16, 0.3, 0.07), bevel=0.01, bevel_segments=1, mat='term_body').to(y=0.17, z=-0.1)
neck.rotate(x=-12, about=(0, 0.035, -0.06))
box('neck_hinge', (0.24, 0.06, 0.06), bevel=0.012, bevel_segments=1, mat='steel_dark').to(y=0.32, z=-0.14)
cylinder('neck_knob_l', r=0.035, h=0.03, axis='x', segments=8, mat='orange_p').to(x=-0.135, y=0.32, z=-0.14)
cylinder('neck_knob_r', r=0.035, h=0.03, axis='x', segments=8, mat='orange_p').to(x=0.135, y=0.32, z=-0.14)

# housing + thick bezel
box('housing', (HW, HH, 0.17), bevel=0.02, bevel_segments=1, mat='term_body').to(y=HY, z=-0.035)
box('housing_back', (0.6, 0.4, 0.04), bevel=0.02, bevel_segments=1, mat='term_body').to(y=HY + 0.02, z=-0.13)
bez = box('bezel', (HW - 0.01, HH - 0.01, 0.03), bevel=0.012, bevel_segments=1, mat='term_bezel').to(y=HY, z=FZ - 0.015)
SCY = HY + HH / 2 - 0.04 - 0.24   # screen center
cut(bez, box('bezel_window', (0.8, 0.5, 0.1), at=(0, SCY, FZ)))
box('screen_recess', (0.8, 0.5, 0.012), mat='haz_k').to(y=SCY, z=FZ - 0.026)
box('screen_panel', (0.78, 0.48, 0.005), mat='screen_k').to(y=SCY, z=FZ - 0.018)
group('screen', 'screen_panel')
# corner bumpers
for sx, nx in ((-1, 'l'), (1, 'r')):
    for sy, ny in ((-1, 'b'), (1, 't')):
        box(f'bumper_{nx}{ny}', (0.06, 0.09, 0.2), bevel=0.012, bevel_segments=1, mat='rubber_k') \
            .to(x=sx * (HW / 2 - 0.0), y=HY + sy * (HH / 2 - 0.035), z=-0.025)
        bolt(f'bezel_bolt_{nx}{ny}', (sx * (HW / 2 - 0.05), HY + sy * (HH / 2 - 0.022), FZ), '+z', r=0.009, h=0.006)

# button row under the screen
BY = HY - HH / 2 + 0.042
for i, m in enumerate(('red_p', 'yellow_p', 'green_p', 'blue_p', 'plastic_g')):
    x = -0.3 + i * 0.075
    box(f'btn_well_{i}', (0.058, 0.044, 0.006), mat='haz_k').to(x=x, y=BY, z=FZ + 0.003)
    box(f'btn_{i}', (0.046, 0.032, 0.014), bevel=0.005, bevel_segments=1, mat=m).to(x=x, y=BY, z=FZ + 0.009)
for i in range(3):
    cylinder(f'led_{i}', r=0.007, h=0.006, axis='z', segments=8, mat=['glow_green', 'glow_orange', 'glow_red'][i]).to(x=0.1 + i * 0.035, y=BY, z=FZ + 0.003)
for i in range(5):
    box(f'grille_{i}', (0.13, 0.005, 0.004), mat='haz_k').to(x=0.3, y=BY - 0.016 + i * 0.008, z=FZ + 0.002)

# side vents
for sx, nx in ((-1, 'l'), (1, 'r')):
    for k in range(7):
        box(f'vent_{nx}_{k}', (0.006, 0.012, 0.11), mat='haz_k').to(x=sx * (HW / 2 + 0.002), y=HY - 0.15 + k * 0.05, z=-0.035)
# hazard strip on top + antenna
box('top_strip_k', (0.5, 0.008, 0.06), mat='haz_k').to(y=HY + HH / 2 + 0.004, z=-0.03)
cylinder('antenna_base', r=0.02, h=0.025, segments=8, mat='steel_dark').to(x=0.33, y=HY + HH / 2 + 0.0125, z=-0.08)
ant = cylinder('antenna', r=0.005, h=0.07, segments=6, mat='steel_m').to(x=0.33, y=HY + HH / 2 + 0.055, z=-0.08)
ant.rotate(z=-25, about=(0.33, HY + HH / 2 + 0.02, -0.08))
sphere('antenna_tip', r=0.01, segments=8, mat='glow_red').to(*ant.point('top'))

expect('screen_panel', size=(0.78, 0.48, None))
export(OUT + 'terminal_monitor.glb')
