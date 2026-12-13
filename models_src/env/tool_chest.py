import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
material('chest_red', color='#c41f1a', metal=0.35, rough=0.35)

W, D = 0.92, 0.48
ZF = D / 2
# casters
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = sx * (W / 2 - 0.07), sz * (D / 2 - 0.07)
        box(f'caster_plate_{sx+1}{sz+1}', (0.08, 0.012, 0.08), mat='steel_dark').to(x=x, y=0.104, z=z)
        box(f'caster_fork_{sx+1}{sz+1}', (0.05, 0.04, 0.04), mat='steel_m').to(x=x, y=0.078, z=z)
        cylinder(f'caster_wheel_{sx+1}{sz+1}', r=0.042, h=0.03, axis='x', segments=10, mat='rubber_k').to(x=x, y=0.042, z=z + 0.01)
        cylinder(f'caster_hub_{sx+1}{sz+1}', r=0.015, h=0.034, axis='x', segments=8, mat='steel_m').to(x=x, y=0.042, z=z + 0.01)
# lower roll cabinet
box('cabinet', (W, 0.6, D), bevel=0.015, bevel_segments=1, mat='chest_red').to(y=0.11 + 0.3)
box('cabinet_base', (W + 0.01, 0.03, D + 0.01), mat='steel_dark').to(y=0.125)
rows = [(0.66, 0.07), (0.585, 0.07), (0.51, 0.07), (0.41, 0.12), (0.255, 0.18)]
for i, (y, h) in enumerate(rows):
    box(f'drawer_{i}', (W - 0.06, h - 0.008, 0.012), bevel=0.004, bevel_segments=1, mat='chest_red').to(y=y, z=ZF + 0.006)
    box(f'handle_{i}', (W - 0.16, 0.016, 0.022), bevel=0.006, bevel_segments=1, mat='chrome_m').to(y=y + h / 2 - 0.02, z=ZF + 0.022)
# top chest
box('top_chest', (W - 0.02, 0.26, D - 0.03), bevel=0.015, bevel_segments=1, mat='chest_red').to(y=0.71 + 0.13)
box('top_trim', (W, 0.02, D), mat='steel_dark').to(y=0.715)
trows = [(0.92, 0.055), (0.86, 0.055), (0.79, 0.075)]
for i, (y, h) in enumerate(trows):
    for j, x in enumerate((-0.22, 0.22)):
        box(f'top_drawer_{i}_{j}', (0.42, h - 0.008, 0.012), bevel=0.004, bevel_segments=1, mat='chest_red').to(x=x, y=y, z=ZF - 0.009)
        box(f'top_handle_{i}_{j}', (0.3, 0.012, 0.018), bevel=0.004, bevel_segments=1, mat='chrome_m').to(x=x, y=y + h / 2 - 0.016, z=ZF + 0.005)
lid = box('lid', (W, 0.07, D - 0.01), bevel=0.02, bevel_segments=1, mat='chest_red').to(y=0.97 + 0.035)
box('lid_seam', (W + 0.004, 0.006, D - 0.006), mat='steel_dark').to(y=0.972)
box('lid_badge', (0.24, 0.035, 0.004), mat='chrome_m').to(y=1.0, z=(D - 0.01) / 2 + 0.002)
box('lock', (0.03, 0.03, 0.01), mat='chrome_m').to(y=0.95, z=ZF - 0.012)
# side push handle
for sz in (-1, 1):
    cylinder(f'side_post_{sz+1}', r=0.012, h=0.06, axis='x', segments=8, mat='chrome_m').to(x=W / 2 + 0.03, y=0.62, z=sz * 0.16)
cylinder('side_bar', r=0.015, h=0.36, axis='z', segments=8, mat='chrome_m').to(x=W / 2 + 0.06, y=0.62)
box('side_vent', (0.004, 0.2, 0.3), mat='steel_dark').to(x=-W / 2 - 0.002, y=0.4)

select('*').ground()
export(OUT + 'tool_chest.glb')
