import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('mach_blue', color='#3b4a5e', metal=0.45, rough=0.45)
material('mach_blue_dk', color='#28323f', metal=0.5, rough=0.5)
material('accent_orange', color='#f2761e', metal=0.2, rough=0.4)
material('window_clear', color='#ffb070', metal=0.0, rough=0.05, opacity=0.3)
material('recess_dark', color='#141619', metal=0.2, rough=0.6)

W, D = 2.0, 0.9
TOP = 1.0
ZF = D / 2

box('skid', (W + 0.06, 0.1, D + 0.04), bevel=0.01, bevel_segments=1, mat='mach_blue_dk').to(y=0.05)
b, s = hazard('skid_haz', W - 0.1, 0.06, t=0.006, stripe=0.08, mat_a='accent_orange')
for p in (b, s): p.move(0, 0.05, ZF + 0.023)
box('body', (W, 0.9, D), bevel=0.03, bevel_segments=1, mat='mach_blue').to(y=0.55)
box('top_deck', (W + 0.02, 0.03, D + 0.02), bevel=0.008, bevel_segments=1, mat='mach_blue_dk').to(y=TOP + 0.005)
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'corner_{sx+1}{sz+1}', (0.06, 0.9, 0.06), bevel=0.01, bevel_segments=1, mat='mach_blue_dk').to(x=sx * (W / 2 - 0.02), y=0.55, z=sz * (D / 2 - 0.02))
box('accent_stripe', (W + 0.004, 0.04, D + 0.004), mat='accent_orange').to(y=0.93)

# ---- intake hopper (group 'intake') top left ----
HX = -0.65
hop = cylinder('intake_funnel', r=0.25, r2=0.46, h=0.4, segments=4, mat='mach_blue').rotate(y=45).to(x=HX, y=TOP + 0.02 + 0.2)
cut(hop, cylinder('intake_cut', r=0.2, r2=0.41, h=0.4, segments=4).rotate(y=45).to(x=HX, y=TOP + 0.04 + 0.2))
box('intake_rim', (0.69, 0.04, 0.69), mat='accent_orange').to(x=HX, y=TOP + 0.44)
cut('intake_rim', box('intake_rim_cut', (0.57, 0.1, 0.57), at=(HX, TOP + 0.44, 0)))
group('intake', 'intake_*')

# ---- cutting chamber with window, slatted bed and gantry ----
CX0, CX1 = -0.22, 0.96
CW = CX1 - CX0
CC = (CX0 + CX1) / 2
CH = 0.55
box('chamber_back', (CW, CH, 0.03), mat='mach_blue_dk').to(x=CC, y=TOP + CH / 2, z=-ZF + 0.05)
box('chamber_roof', (CW + 0.04, 0.04, D - 0.04), bevel=0.01, bevel_segments=1, mat='mach_blue').to(x=CC, y=TOP + CH + 0.02, z=0.015)
for sx, x in ((-1, CX0), (1, CX1)):
    box(f'chamber_side_{sx+1}', (0.03, CH, D - 0.1), mat='window_clear').to(x=x, y=TOP + CH / 2)
    for sz in (-1, 1):
        box(f'chamber_post_{sx+1}{sz+1}', (0.05, CH, 0.05), mat='accent_orange').to(x=x, y=TOP + CH / 2, z=sz * (ZF - 0.05))
box('window', (CW - 0.04, CH - 0.04, 0.012), mat='window_clear').to(x=CC, y=TOP + CH / 2, z=ZF - 0.05)
box('window_sill', (CW, 0.04, 0.06), mat='accent_orange').to(x=CC, y=TOP + 0.02, z=ZF - 0.05)
label('laser_text', 'LASER', 0.05, (CC, TOP + CH + 0.02, ZF - 0.01), depth=0.006, mat='haz_k', plate=(0.3, 0.07, 0.006), plate_mat='haz_y')
# slatted bed
box('bed_tray', (CW - 0.08, 0.04, D - 0.2), mat='rubber_k').to(x=CC, y=TOP + 0.04, z=0.0)
for i in range(14):
    box(f'bed_slat_{i}', (0.006, 0.07, D - 0.22), mat='steel_m').to(x=CX0 + 0.08 + i * (CW - 0.16) / 13, y=TOP + 0.09)
cut(f'bed_slat_0', box('slat_notch_tool', (0.02, 0.02, 0.02), at=(CX0 + 0.08, TOP + 0.125, 0.0)))
box('sheet_metal', (0.45, 0.006, 0.4), mat='steel_m').to(x=CC + 0.05, y=TOP + 0.128, z=-0.05).rotate(y=6)
# gantry rails + bridge
for sz in (-1, 1):
    box(f'gantry_rail_{sz+1}', (CW, 0.04, 0.04), mat='steel_dark').to(x=CC, y=TOP + 0.43, z=sz * 0.3)
GX = CC + 0.1
box('gantry_beam', (0.1, 0.08, 0.66), bevel=0.01, bevel_segments=1, mat='accent_orange').to(x=GX, y=TOP + 0.47)
for sz in (-1, 1):
    box(f'gantry_truck_{sz+1}', (0.14, 0.06, 0.08), mat='steel_dark').to(x=GX, y=TOP + 0.43, z=sz * 0.3)
# laser head (group 'head')
HZ = 0.05
box('head_carriage', (0.14, 0.1, 0.1), bevel=0.01, bevel_segments=1, mat='mach_blue_dk').to(x=GX, y=TOP + 0.47, z=HZ)
box('head_body', (0.08, 0.16, 0.08), bevel=0.01, bevel_segments=1, mat='steel_m').to(x=GX, y=TOP + 0.35, z=HZ)
cylinder('head_nozzle', r=0.012, r2=0.03, h=0.07, segments=8, mat='copper').to(x=GX, y=TOP + 0.235, z=HZ)
cylinder('head_beam', r=0.006, h=0.06, segments=6, mat='glow_red').to(x=GX, y=TOP + 0.17, z=HZ)
cylinder('head_ring', r=0.045, h=0.015, segments=8, mat='glow_orange').to(x=GX, y=TOP + 0.28, z=HZ)
group('head', 'head_*')
# cable chain from carriage to the back wall
for i in range(6):
    box(f'cable_link_{i}', (0.06, 0.04, 0.06), mat='plastic_k').to(x=GX + 0.08 + i * 0.06, y=TOP + 0.52, z=-0.2)

# ---- control panel with empty recess (group 'panel') ----
PY = 0.62
ph = box('panel_housing', (0.86, 0.44, 0.07), bevel=0.015, bevel_segments=1, mat='mach_blue_dk').to(x=-0.05, y=PY, z=ZF + 0.035)
cut(ph, box('panel_pocket', (0.7, 0.3, 0.06), at=(-0.05, PY, ZF + 0.07)))
box('panel_recess', (0.7, 0.3, 0.01), mat='recess_dark').to(x=-0.05, y=PY, z=ZF + 0.045)
group('panel', 'panel_recess')
box('panel_accent', (0.86, 0.02, 0.072), mat='accent_orange').to(x=-0.05, y=PY + 0.2, z=ZF + 0.036)
for sx in (-1, 1):
    for sy in (-1, 1):
        bolt(f'panel_bolt_{sx+1}{sy+1}', (-0.05 + sx * 0.39, PY + sy * 0.18, ZF + 0.07), '+z', r=0.01, h=0.006)
label('panel_title', 'METAL CUTTER', 0.035, (-0.65, 0.88, ZF + 0.008), depth=0.006, mat='haz_k', plate=(0.5, 0.07, 0.008), plate_mat='haz_y')

# ---- output tray (group 'output') front right ----
OX = 0.66
box('output_tray', (0.56, 0.03, 0.26), mat='steel_m').to(x=OX, y=0.42, z=ZF + 0.13)
for sx in (-1, 1):
    box(f'output_side_{sx+1}', (0.02, 0.12, 0.26), mat='steel_m').to(x=OX + sx * 0.27, y=0.475, z=ZF + 0.13)
box('output_lip', (0.56, 0.1, 0.02), mat='steel_m').to(x=OX, y=0.46, z=ZF + 0.25)
box('output_chute', (0.5, 0.2, 0.04), mat='accent_orange').to(x=OX, y=0.54, z=ZF + 0.02)
group('output', 'output_*')
for sx in (-1, 1):
    box(f'tray_bracket_{sx+1}', (0.03, 0.2, 0.22), mat='steel_dark').to(x=OX + sx * 0.25, y=0.3, z=ZF + 0.11)

# ---- stickers, vents, extraction duct, beacon ----
def sticker(name, x, y, z=ZF + 0.001, s=0.13):
    tri = [(-s / 2, -s * 0.43), (s / 2, -s * 0.43), (0, s * 0.43)]
    extrude(name, tri, depth=0.004, plane='xy', mat='haz_y').move(x, y, z)
    box(name + '_bar', (0.012, s * 0.35, 0.002), mat='haz_k').move(x, y, z + 0.004)
    box(name + '_dot', (0.012, 0.012, 0.002), mat='haz_k').move(x, y - s * 0.28, z + 0.004)
sticker('sticker_a', 0.66, 0.78)
sticker('sticker_b', -0.75, 0.62)
for k in range(5):
    box(f'vent_{k}', (0.4, 0.02, 0.01), mat='rubber_k').to(x=-0.65, y=0.22 + k * 0.05, z=ZF + 0.005)
cylinder('fan_housing', r=0.14, h=0.06, segments=10, mat='steel_m').to(x=0.7, y=TOP + CH + 0.07, z=-0.15)
for k in range(4):
    box(f'fan_grill_{k}', (0.24, 0.01, 0.02), mat='rubber_k').to(x=0.7, y=TOP + CH + 0.1, z=-0.21 + k * 0.04)
cylinder('beacon_base', r=0.05, h=0.04, segments=8, mat='plastic_k').to(x=-0.92, y=TOP + 0.04, z=0.33)
cylinder('beacon_lens', r=0.04, h=0.08, segments=8, mat='glow_orange').to(x=-0.92, y=TOP + 0.1, z=0.33)

expect('panel_recess', size=(0.7, 0.3, None))
export(OUT + 'metal_cutter.glb')
