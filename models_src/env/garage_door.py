import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
material('door_white', color='#e7e5df', metal=0.25, rough=0.4)
material('door_trim', color='#cfccc4', metal=0.25, rough=0.45)
material('frame_grey', color='#4a4f55', metal=0.5, rough=0.5)
material('window_dark', color='#4a6470', metal=0.0, rough=0.05, opacity=0.6)

W, H, T = 6.0, 4.5, 0.15
DW = 5.7
NS = 5
SH = (H - 0.08 - 0.02) / NS
# frame: jambs + header
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'jamb_{nm}', (0.15, H, T), bevel=0.01, bevel_segments=1, mat='frame_grey').to(x=s * (W / 2 - 0.075), y=H / 2)
    for k in range(6):
        bolt(f'jamb_bolt_{nm}_{k}', (s * (W / 2 - 0.075), 0.3 + k * 0.75, T / 2), '+z', r=0.015, h=0.008)
box('header', (W, 0.08, T), bevel=0.01, bevel_segments=1, mat='frame_grey').to(y=H - 0.04)
box('bottom_seal', (DW, 0.02, 0.07), mat='rubber_k').to(y=0.01)

# sections
for i in range(NS):
    y0 = 0.02 + i * SH
    box(f'section_{i}', (DW, SH - 0.012, 0.06), mat='door_white').to(y=y0 + SH / 2)
    box(f'seam_{i}', (DW, 0.012, 0.05), mat='frame_grey').to(y=y0 + SH - 0.006)
    if i < NS - 1:
        # raised panels
        for j in range(6):
            x = -DW / 2 + DW / 12 + j * DW / 6
            box(f'panel_{i}_{j}', (DW / 6 - 0.12, SH - 0.22, 0.02), bevel=0.01, bevel_segments=1, mat='door_trim').to(x=x, y=y0 + SH / 2, z=0.035)
    else:
        # top row: windows
        for j in range(6):
            x = -DW / 2 + DW / 12 + j * DW / 6
            box(f'win_frame_{i}_{j}', (DW / 6 - 0.1, SH - 0.2, 0.02), bevel=0.008, bevel_segments=1, mat='door_trim').to(x=x, y=y0 + SH / 2, z=0.035)
            box(f'window_{i}_{j}', (DW / 6 - 0.2, SH - 0.32, 0.024), mat='window_dark').to(x=x, y=y0 + SH / 2, z=0.035)
            box(f'win_mullion_{i}_{j}', (0.03, SH - 0.32, 0.03), mat='door_trim').to(x=x, y=y0 + SH / 2, z=0.035)
    # hinges along the seam
    if i < NS - 1:
        for j in range(5):
            box(f'hinge_{i}_{j}', (0.08, 0.1, 0.012), mat='steel_m').to(x=-DW / 2 + DW / 5 * (j + 0.5), y=y0 + SH, z=0.034)
# handle + lock on the bottom section
box('handle_bar', (0.4, 0.04, 0.04), bevel=0.01, bevel_segments=1, mat='chrome_m').to(y=0.55, z=0.075)
for s in (-1, 1):
    box(f'handle_post_{s+1}', (0.04, 0.04, 0.04), mat='chrome_m').to(x=s * 0.18, y=0.55, z=0.045)
box('handle_plate', (0.5, 0.1, 0.006), mat='steel_dark').to(y=0.55, z=0.033)
cylinder('lock', r=0.025, h=0.01, axis='z', segments=8, mat='chrome_m').to(y=0.68, z=0.035)
box('lock_slot', (0.004, 0.025, 0.004), mat='haz_k').to(y=0.68, z=0.041)

# back side: reinforcing struts, roller brackets and inside handle
for i in range(NS):
    y0 = 0.02 + i * SH
    box(f'strut_{i}', (DW - 0.3, 0.07, 0.03), mat='steel_m').to(y=y0 + SH * 0.5, z=-0.045)
    for s in (-1, 1):
        box(f'roller_bracket_{i}_{s+1}', (0.1, 0.14, 0.03), mat='steel_dark').to(x=s * (DW / 2 - 0.08), y=y0 + SH - 0.02, z=-0.045)
        cylinder(f'roller_{i}_{s+1}', r=0.035, h=0.03, axis='x', segments=8, mat='rubber_k').to(x=s * (DW / 2 - 0.02), y=y0 + SH - 0.02, z=-0.045)
box('inside_handle', (0.3, 0.05, 0.04), bevel=0.01, bevel_segments=1, mat='steel_dark').to(y=0.6, z=-0.05)
box('lock_bar', (1.2, 0.03, 0.02), mat='steel_m').to(x=-0.6, y=0.75, z=-0.04)

export(OUT + 'garage_door.glb')
