import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('kiosk_white', color='#dfe3e6', metal=0.2, rough=0.4)
material('kiosk_blue', color='#1f5fc8', metal=0.2, rough=0.35)
material('cap_blue', color='#2f7bff', metal=0.1, rough=0.3)
material('screen_glow', color='#1a4fa0', emissive='#2a7fff')

box('plinth', (1.2, 0.08, 1.0), bevel=0.015, bevel_segments=1, mat='steel_dark').ground()
b, s = hazard('plinth_haz', 1.1, 0.05, t=0.006, stripe=0.06)
for p in (b, s): p.move(0, 0.04, 0.503)
body = box('body', (0.9, 2.02, 0.6), bevel=0.03, bevel_segments=1, mat='kiosk_white').to(y=0.08 + 1.01, z=-0.15)
for sx in (-1, 1):
    box(f'side_stripe_{sx+1}', (0.006, 1.6, 0.12), mat='kiosk_blue').to(x=sx * 0.453, y=1.0, z=-0.05)
    box(f'side_vent_{sx+1}', (0.006, 0.3, 0.3), mat='steel_dark').to(x=sx * 0.453, y=0.4, z=-0.2)
    for k in range(5):
        box(f'side_vent_slot_{sx+1}_{k}', (0.008, 0.02, 0.26), mat='rubber_k').to(x=sx * 0.454, y=0.29 + k * 0.055, z=-0.2)
# canopy with a light strip
box('canopy', (1.2, 0.1, 1.0), bevel=0.02, bevel_segments=1, mat='kiosk_blue').to(y=2.15)
box('canopy_light', (1.0, 0.015, 0.06), mat='glow_warm').to(y=2.0925, z=0.4)
label('canopy_text', 'RETURN', 0.06, (0, 2.15, 0.5), depth=0.008, mat='white_p')

# screen in a chunky bezel
box('screen_bezel', (0.72, 0.52, 0.06), bevel=0.02, bevel_segments=1, mat='steel_dark').to(y=1.58, z=0.18)
box('screen', (0.62, 0.42, 0.01), mat='screen_glow').to(y=1.58, z=0.212)
house = [(-0.12, -0.1), (0.12, -0.1), (0.12, 0.03), (0.15, 0.03), (0.0, 0.13), (-0.15, 0.03), (-0.12, 0.03)]
extrude('screen_icon', house, depth=0.004, plane='xy', mat='white_p').move(0, 1.6, 0.216)
box('screen_icon_door', (0.1, 0.09, 0.005), mat='screen_glow').to(y=1.537, z=0.219)
for k in range(3):
    box(f'screen_icon_line_{k}', (0.08, 0.008, 0.005), mat='screen_glow').to(y=1.52 + k * 0.022, z=0.2195)

# console ledge with the big blue button
cons = box('console', (0.9, 0.14, 0.4), bevel=0.02, bevel_segments=1, mat='kiosk_white').to(y=1.04, z=0.3)
box('console_front', (0.9, 0.3, 0.06), bevel=0.02, bevel_segments=1, mat='kiosk_white').to(y=0.9, z=0.47)
box('console_top', (0.8, 0.01, 0.3), mat='steel_dark').to(y=1.115, z=0.3)
cylinder('button_housing', r=0.19, h=0.05, segments=12, mat='steel_dark').to(y=1.145, z=0.3)
cylinder('button_ring', r=0.2, r2=0.18, h=0.012, segments=12, mat='haz_y').to(y=1.126, z=0.3)
cylinder('cap_stem', r=0.07, h=0.03, segments=12, mat='kiosk_blue').to(y=1.185, z=0.3)
cylinder('cap_skirt', r=0.16, r2=0.165, h=0.03, segments=12, mat='kiosk_blue').to(y=1.21, z=0.3)
dome = sphere('cap_dome', size=(0.33, 0.08, 0.33), segments=12, mat='cap_blue').to(y=1.225, z=0.3)
trim(dome, 'y', 1.225, keep='above')
group('cap', 'cap_*')
label('garage_text', 'GARAGE', 0.08, (0, 0.9, 0.508), depth=0.01, mat='white_p', plate=(0.74, 0.14, 0.008), plate_mat='kiosk_blue')
for sx in (-1, 1):
    bolt(f'plate_bolt_{sx+1}', (sx * 0.34, 0.9, 0.508), '+z', r=0.01, h=0.006)
# card slot + speaker
box('speaker', (0.3, 0.12, 0.01), mat='steel_dark').to(y=1.22, z=0.155)
for k in range(4):
    box(f'speaker_slot_{k}', (0.26, 0.012, 0.004), mat='rubber_k').to(y=1.18 + k * 0.026, z=0.161)

export(OUT + 'return_kiosk.glb')
