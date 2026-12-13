import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
material('mach_yellow', color='#f2b318', metal=0.25, rough=0.45)
material('blade_steel', color='#c9ced3', metal=0.95, rough=0.2)
material('guard_clear', color='#bfe3f0', metal=0.0, rough=0.05, opacity=0.3)
material('recess_dark', color='#141619', metal=0.2, rough=0.6)

W, D = 2.0, 0.9
TOP = 1.1
ZF = D / 2

# skid base + main body
box('skid', (W + 0.06, 0.1, D + 0.04), bevel=0.01, bevel_segments=1, mat='steel_dark').to(y=0.05)
b, s = hazard('skid_haz', W - 0.1, 0.06, t=0.006, stripe=0.08)
for p in (b, s): p.move(0, 0.05, ZF + 0.023)
box('body', (W, 1.0, D), bevel=0.03, bevel_segments=1, mat='mach_yellow').to(y=0.6)
box('top_deck', (W + 0.02, 0.04, D + 0.02), bevel=0.01, bevel_segments=1, mat='steel_m').to(y=TOP + 0.0)
# panel seams + corner posts
for x in (-0.5, 0.5):
    box(f'seam_{int((x+1)*10)}', (0.012, 0.9, 0.006), mat='steel_dark').to(x=x, y=0.6, z=ZF + 0.002)
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'corner_{sx+1}{sz+1}', (0.06, 1.0, 0.06), bevel=0.01, bevel_segments=1, mat='steel_dark').to(x=sx * (W / 2 - 0.02), y=0.6, z=sz * (D / 2 - 0.02))

# ---- intake hopper (group 'intake') top left ----
HX = -0.62
hop = cylinder('intake_funnel', r=0.27, r2=0.5, h=0.34, segments=4, mat='mach_yellow').rotate(y=45).to(x=HX, y=TOP + 0.02 + 0.17)
inner = cylinder('intake_cut', r=0.22, r2=0.45, h=0.34, segments=4).rotate(y=45).to(x=HX, y=TOP + 0.04 + 0.17)
cut(hop, inner)
box('intake_rim', (0.74, 0.04, 0.74), mat='steel_dark').to(x=HX, y=TOP + 0.38)
cut('intake_rim', box('intake_rim_cut', (0.62, 0.1, 0.62), at=(HX, TOP + 0.38, 0)))
b, s = hazard('intake_haz', 0.6, 0.06, t=0.004, stripe=0.06)
for p in (b, s): p.rotate(x=-20).move(HX, TOP + 0.3, 0.32)
group('intake', 'intake_*')

# ---- conveyor rollers on the deck from hopper to blade ----
for i in range(9):
    cylinder(f'roller_{i}', r=0.03, h=0.5, axis='z', segments=8, mat='chrome_m').to(x=-0.3 + i * 0.13, y=TOP + 0.045)
for sz in (-1, 1):
    box(f'roller_rail_{sz+1}', (1.25, 0.06, 0.03), mat='steel_dark').to(x=0.22, y=TOP + 0.05, z=sz * 0.27)

# ---- circular saw blade (group 'blade', axis X) under a clear guard ----
BX = 0.25
BR = 0.3
disc = cylinder('blade_disc', r=BR - 0.02, h=0.006, axis='x', segments=24, mat='blade_steel').to(x=BX, y=TOP)
teeth = []
for i in range(24):
    a = 360 * i / 24
    t = wedge(f'blade_t{i}', (0.006, 0.03, 0.05), mat='blade_steel').to(y=BR - 0.012)
    t.rotate(x=a, about=(0, 0, 0)).move(BX, TOP, 0)
    teeth.append(t)
join(teeth[0], *teeth[1:]); teeth[0].rename('blade_teeth')
cylinder('blade_hub', r=0.07, h=0.03, axis='x', segments=8, mat='steel_dark').to(x=BX, y=TOP)
cylinder('blade_nut', r=0.035, h=0.05, axis='x', segments=6, mat='bolt').to(x=BX, y=TOP)
group('blade', 'blade_*')
guard = box('guard', (0.32, 0.38, 0.76), bevel=0.02, bevel_segments=1, mat='guard_clear').to(x=BX, y=TOP + 0.21)
box('guard_frame_top', (0.34, 0.03, 0.78), mat='mach_yellow').to(x=BX, y=TOP + 0.4)
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'guard_post_{sx+1}{sz+1}', (0.03, 0.4, 0.03), mat='mach_yellow').to(x=BX + sx * 0.155, y=TOP + 0.2, z=sz * 0.385)

# ---- control panel housing with an empty recess (group 'panel') ----
PY = 0.74
ph = box('panel_housing', (0.86, 0.44, 0.07), bevel=0.015, bevel_segments=1, mat='steel_dark').to(x=-0.05, y=PY, z=ZF + 0.035)
cut(ph, box('panel_pocket', (0.7, 0.3, 0.06), at=(-0.05, PY, ZF + 0.07)))
box('panel_recess', (0.7, 0.3, 0.01), mat='recess_dark').to(x=-0.05, y=PY, z=ZF + 0.045)
group('panel', 'panel_recess')
for sx in (-1, 1):
    for sy in (-1, 1):
        bolt(f'panel_bolt_{sx+1}{sy+1}', (-0.05 + sx * 0.39, PY + sy * 0.18, ZF + 0.07), '+z', r=0.01, h=0.006)
label('panel_title', 'WOOD CUTTER', 0.035, (-0.05, PY + 0.29, ZF + 0.008), depth=0.006, mat='haz_k', plate=(0.5, 0.07, 0.008))

# ---- output tray (group 'output') front right ----
OX = 0.66
box('output_tray', (0.56, 0.03, 0.26), mat="steel_m").to(x=OX, y=0.5, z=ZF + 0.13)
for sx in (-1, 1):
    box(f'output_side_{sx+1}', (0.02, 0.12, 0.26), mat="steel_m").to(x=OX + sx * 0.27, y=0.555, z=ZF + 0.13)
box('output_lip', (0.56, 0.1, 0.02), mat='steel_m').to(x=OX, y=0.54, z=ZF + 0.25)
box('output_chute', (0.5, 0.2, 0.04), mat='steel_dark').to(x=OX, y=0.62, z=ZF + 0.02)
group('output', 'output_*')
for sx in (-1, 1):
    box(f'tray_bracket_{sx+1}', (0.03, 0.2, 0.22), mat="steel_dark").to(x=OX + sx * 0.25, y=0.38, z=ZF + 0.11)

# ---- sawdust bin drawer (front left) ----
box('dust_drawer', (0.55, 0.32, 0.03), bevel=0.01, bevel_segments=1, mat='mach_yellow').to(x=-0.62, y=0.3, z=ZF + 0.015)
box('dust_handle', (0.3, 0.04, 0.04), bevel=0.01, bevel_segments=1, mat='plastic_k').to(x=-0.62, y=0.4, z=ZF + 0.05)
label('dust_text', 'SAWDUST', 0.04, (-0.62, 0.27, ZF + 0.032), depth=0.004, mat='haz_k', plate=(0.32, 0.07, 0.004))

# ---- warning stickers (triangles with !) ----
def sticker(name, x, y, z=ZF + 0.001, s=0.14):
    tri = [(-s / 2, -s * 0.43), (s / 2, -s * 0.43), (0, s * 0.43)]
    extrude(name, tri, depth=0.004, plane='xy', mat='haz_y').move(x, y, z)
    extrude(name + '_rim', [(p[0] * 1.15, p[1] * 1.15) for p in tri], depth=0.003, plane='xy', mat='haz_k').move(x, y + 0.004, z - 0.001)
    box(name + '_bar', (0.012, s * 0.35, 0.002), mat='haz_k').move(x, y + 0.0, z + 0.004)
    box(name + '_dot', (0.012, 0.012, 0.002), mat='haz_k').move(x, y - s * 0.28, z + 0.004)
sticker('sticker_a', 0.66, 0.95)
sticker('sticker_b', -0.62, 0.8)

# ---- beacon + motor housing on the back ----
cylinder('beacon_base', r=0.06, h=0.05, segments=8, mat='plastic_k').to(x=0.88, y=TOP + 0.045)
cylinder('beacon_lens', r=0.05, h=0.1, segments=8, mat='glow_orange').to(x=0.88, y=TOP + 0.12)
box('motor_box', (0.7, 0.5, 0.06), bevel=0.015, bevel_segments=1, mat="steel_dark").to(x=BX, y=0.6, z=-ZF - 0.03)
for k in range(6):
    box(f'motor_vent_{k}', (0.5, 0.02, 0.01), mat='rubber_k').to(x=BX, y=0.45 + k * 0.06, z=-ZF - 0.061)

expect('panel_recess', size=(0.7, 0.3, None))
export(OUT + 'wood_cutter.glb')
