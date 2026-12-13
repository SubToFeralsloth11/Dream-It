import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(10); ground_plane(False)
material('cup_paint', color='#f4f4f4', metal=0.0, rough=0.35)
material('alu_cast', color='#b9bec4', metal=0.75, rough=0.4)
BY = 0.07  # body axis height

R = dict(x=-10, about=(0, 0.05, 0.02))
box('grip', (0.03, 0.15, 0.04), bevel=0.009, bevel_segments=1, mat='alu_cast').to(y=-0.015, z=0.02).rotate(**R)
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'grip_pad_{nm}', (0.004, 0.1, 0.03), bevel=0.002, bevel_segments=1, mat='rubber_k').to(x=s * 0.016, y=-0.035, z=0.02).rotate(**R)
cylinder('air_inlet', r=0.008, h=0.025, segments=6, mat='brass').to(y=-0.095, z=0.035).rotate(**R)
cylinder('air_inlet_tip', r=0.006, h=0.012, segments=8, mat='brass').to(y=-0.113, z=0.035).rotate(**R)

box('body', (0.036, 0.05, 0.14), bevel=0.01, bevel_segments=1, mat='alu_cast').to(y=BY, z=-0.025)
box('body_badge', (0.0372, 0.014, 0.04), mat='blue_p').to(y=BY - 0.005, z=-0.02)
cylinder('barrel', r=0.017, h=0.03, axis='z', segments=10, mat='alu_cast').to(y=BY, z=-0.105)
cylinder('fluid_nozzle', r=0.012, h=0.012, axis='z', segments=8, mat='brass').to(y=BY, z=-0.125)
cylinder('air_cap', r=0.02, r2=0.016, h=0.012, axis='z', segments=10, mat='chrome_m').to(y=BY, z=-0.135)
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'air_horn_{nm}', (0.008, 0.01, 0.022), bevel=0.002, bevel_segments=1, mat='chrome_m').to(x=s * 0.018, y=BY, z=-0.145)
cylinder('nozzle_hole', r=0.003, h=0.002, axis='z', segments=6, mat='rubber_k').to(y=BY, z=-0.1415)

# rear adjustment knobs
cylinder('needle_stem', r=0.005, h=0.03, axis='z', segments=8, mat='chrome_m').to(y=BY + 0.005, z=0.06)
cylinder('needle_knob', r=0.012, h=0.016, axis='z', segments=8, mat='plastic_k').to(y=BY + 0.005, z=0.078)
cylinder('fan_stem', r=0.004, h=0.025, axis='x', segments=8, mat='chrome_m').to(x=0.026, y=BY + 0.012, z=0.02)
cylinder('fan_knob', r=0.009, h=0.012, axis='x', segments=8, mat='plastic_k').to(x=0.042, y=BY + 0.012, z=0.02)
cylinder('air_valve_knob', r=0.007, h=0.016, axis='z', segments=8, mat='red_p').to(y=BY - 0.022, z=0.051)

# long trigger
trig = box('trigger', (0.026, 0.085, 0.008), bevel=0.003, bevel_segments=1, mat='chrome_m').to(y=0.015, z=-0.045)
trig.rotate(x=-14, about=(0, 0.055, -0.045))
box('trigger_pivot', (0.04, 0.012, 0.012), bevel=0.003, bevel_segments=1, mat='steel_dark').to(y=0.056, z=-0.045)

# gravity paint cup on top (group: game tints it)
cylinder('cup_neck', r=0.009, h=0.02, segments=8, mat='alu_cast').to(y=BY + 0.035, z=-0.055)
cylinder('cup_nut', r=0.013, h=0.008, segments=6, mat='alu_cast').to(y=BY + 0.03, z=-0.055)
cylinder('cup_body', r=0.03, r2=0.038, h=0.045, segments=12, mat='cup_paint').to(y=BY + 0.0765, z=-0.055)
cylinder('cup_base', r=0.022, r2=0.03, h=0.012, segments=12, mat='cup_paint').to(y=BY + 0.048, z=-0.055)
cylinder('cup_lid', r=0.04, h=0.01, segments=12, mat='plastic_k').to(y=BY + 0.104, z=-0.055)
cylinder('cup_vent', r=0.006, h=0.01, segments=8, mat='plastic_k').to(y=BY + 0.113, z=-0.055)
for i in range(1):
    torus(f'cup_ring_{i}', R=0.0375, r=0.002, segments=12, ring_segments=4, mat='cup_paint').to(y=BY + 0.097, z=-0.055)
group('cup', 'cup_*')

export(OUT + 'paint_gun.glb')
