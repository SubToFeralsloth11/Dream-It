import sys, os, random; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
random.seed(11)
material('shelf_grey', color='#6f7880', metal=0.6, rough=0.45)
material('upright_blue', color='#2d4f7c', metal=0.5, rough=0.45)

W, H, D = 2.0, 2.2, 0.6
# angle-iron uprights (two flanges each)
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = sx * (W / 2 - 0.02), sz * (D / 2 - 0.02)
        box(f'upright_{sx+1}{sz+1}_a', (0.04, H, 0.006), mat='upright_blue').to(x=x, y=H / 2, z=z + sz * 0.017)
        box(f'upright_{sx+1}{sz+1}_b', (0.006, H, 0.04), mat='upright_blue').to(x=x + sx * 0.017, y=H / 2, z=z)
        box(f'foot_{sx+1}{sz+1}', (0.06, 0.01, 0.06), mat='rubber_k').to(x=x, y=0.005, z=z)
LEVELS = (0.12, 0.62, 1.12, 1.62, 2.12)
for i, y in enumerate(LEVELS):
    box(f'shelf_{i}', (W, 0.02, D), mat='shelf_grey').to(y=y)
    for sz in (-1, 1):
        box(f'shelf_lip_{i}_{sz+1}', (W - 0.02, 0.05, 0.012), mat='shelf_grey').to(y=y - 0.015, z=sz * (D / 2 - 0.006))
# back X brace
for k, ang in enumerate((1, -1)):
    br = box(f'brace_{k}', (2.15, 0.015, 0.006), mat='upright_blue').to(y=1.12, z=-D / 2 + 0.01)
    br.rotate(z=ang * math.degrees(math.atan2(2.0, W - 0.1)))
    intersect(br, box(f'brace_clip_{k}', (W - 0.04, H - 0.1, 0.1), at=(0, H / 2, -D / 2 + 0.01)))

def top_of(i): return LEVELS[i] + 0.01

def can(name, x, z, lvl, r=0.09, h=0.19, m='red_p'):
    y = top_of(lvl)
    cylinder(name, r=r, h=h, mat='steel_m').to(x=x, y=y + h / 2, z=z)
    cylinder(name + '_label', r=r + 0.002, h=h * 0.6, mat=m).to(x=x, y=y + h * 0.45, z=z)
    cylinder(name + '_lid', r=r - 0.01, h=0.01, mat='steel_dark').to(x=x, y=y + h + 0.005, z=z)
    torus(name + '_bail', R=r * 0.9, r=0.004, axis='x', segments=10, ring_segments=4, mat='steel_m').to(x=x, y=y + h, z=z)

def cbox(name, x, z, lvl, sz, rot=0, m='cardboard'):
    b = box(name, sz, bevel=0.008, bevel_segments=1, mat=m).to(x=x, y=top_of(lvl) + sz[1] / 2, z=z).rotate(y=rot)
    box(name + '_tape', (sz[0] + 0.004, 0.004, 0.05), mat='#c9b27a').to(x=x, y=top_of(lvl) + sz[1] + 0.002, z=z).rotate(y=rot)
    return b

def spool(name, x, z, lvl, m):
    y = top_of(lvl) + 0.124
    for s in (-1, 1):
        cylinder(f'{name}_flange_{s+1}', r=0.13, h=0.02, axis='z', segments=10, mat='plywood').to(x=x, y=y, z=z + s * 0.09)
    cylinder(name + '_wire', r=0.1, h=0.16, axis='z', segments=10, mat=m).to(x=x, y=y, z=z)
    cylinder(name + '_hole', r=0.03, h=0.22, axis='z', segments=8, mat='rubber_k').to(x=x, y=y, z=z)

# level 0: big boxes + bucket
cbox('box_a', -0.6, 0.0, 0, (0.55, 0.4, 0.45), 4)
cbox('box_b', 0.05, 0.02, 0, (0.45, 0.32, 0.4), -6)
cylinder('bucket', r=0.15, r2=0.17, h=0.3, mat='orange_p').to(x=0.65, y=top_of(0) + 0.15, z=0.0)
# level 1: paint cans
for i, (x, z, m) in enumerate(((-0.8, 0.05, 'red_p'), (-0.58, -0.08, 'blue_p'), (-0.6, 0.15, 'green_p'), (-0.35, 0.05, 'yellow_p'), (0.65, -0.05, 'white_p'), (0.82, 0.1, 'orange_p'))):
    can(f'can_{i}', x, z, 1, m=m)
cbox('box_c', 0.1, 0.0, 1, (0.5, 0.3, 0.4), 3, m='#7a8a99')
# level 2: cable spools + small boxes
spool('spool_a', -0.7, 0.0, 2, 'orange_p')
spool('spool_b', -0.35, 0.0, 2, 'blue_p')
cbox('box_d', 0.2, 0.05, 2, (0.35, 0.22, 0.3), 10)
cbox('box_e', 0.65, -0.03, 2, (0.4, 0.28, 0.4), -4)
# level 3: toolbox + jars + coffee mug
box('toolbox', (0.5, 0.2, 0.25), bevel=0.012, bevel_segments=1, mat='red_p').to(x=-0.55, y=top_of(3) + 0.1, z=0.0)
box('toolbox_lid_line', (0.51, 0.01, 0.26), mat='steel_dark').to(x=-0.55, y=top_of(3) + 0.15, z=0.0)
box('toolbox_handle', (0.22, 0.03, 0.03), bevel=0.01, bevel_segments=1, mat='plastic_k').to(x=-0.55, y=top_of(3) + 0.21, z=0.0)
for i in range(4):
    cylinder(f'jar_{i}', r=0.05, h=0.13, mat='glass_c').to(x=0.05 + i * 0.13, y=top_of(3) + 0.065, z=0.05)
    cylinder(f'jar_lid_{i}', r=0.052, h=0.02, mat='steel_m').to(x=0.05 + i * 0.13, y=top_of(3) + 0.14, z=0.05)
    cylinder(f'jar_fill_{i}', r=0.046, h=0.07, mat=['brass', 'steel_dark', 'copper', 'steel_m'][i]).to(x=0.05 + i * 0.13, y=top_of(3) + 0.04, z=0.05)
cylinder('mug', r=0.045, h=0.1, mat='white_p').to(x=0.78, y=top_of(3) + 0.05, z=0.12)
cylinder('mug_coffee', r=0.04, h=0.005, mat='wood_dk').to(x=0.78, y=top_of(3) + 0.098, z=0.12)
cylinder('mug_band', r=0.046, h=0.025, mat='red_p').to(x=0.78, y=top_of(3) + 0.06, z=0.12)
torus('mug_handle', R=0.03, r=0.008, axis='z', segments=8, ring_segments=4, mat='white_p').to(x=0.83, y=top_of(3) + 0.05, z=0.12)
# level 4 (top): long boxes + coil of rope
cbox('box_f', -0.5, 0.0, 4, (0.7, 0.06, 0.45), 2, m='#c6a272')
torus('rope', R=0.15, r=0.035, segments=12, ring_segments=6, mat='#c7b48a').to(x=0.5, y=top_of(4) + 0.0303, z=0.0)
torus('rope_2', R=0.13, r=0.035, segments=12, ring_segments=6, mat='#c7b48a').to(x=0.5, y=top_of(4) + 0.0906, z=0.0)

export(OUT + 'shelf_unit.glb')
