import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
material('pegboard', color='#ffffff', rough=0.85, texture=os.path.join(os.path.dirname(__file__), 'tex_pegboard.png'), uv_scale=20)
material('frame_paint', color='#2f3a44', metal=0.6, rough=0.45)
material('drawer_paint', color='#b8261f', metal=0.3, rough=0.4)
material('vise_blue', color='#2557a8', metal=0.4, rough=0.4)
material('outline_paint', color='#f2f2ea', rough=0.6)

TOP = 0.95
# ---- butcher block top: alternating slats ----
for i in range(9):
    box(f'top_slat_{i}', (3.2, 0.08, 0.1), bevel=0.006, bevel_segments=1,
        mat='wood_lt' if i % 2 == 0 else 'wood_h').to(y=TOP - 0.04, z=-0.4 + i * 0.1)

# ---- steel frame ----
for x in (-1.52, -0.55, 0.52, 1.52):
    for z, zn in ((-0.38, 'b'), (0.38, 'f')):
        box(f'leg_{zn}_{int((x+2)*100)}', (0.07, 0.83, 0.07), bevel=0.006, bevel_segments=1, mat='frame_paint').to(x=x, y=0.415 + 0.025, z=z)
        cylinder(f'foot_{zn}_{int((x+2)*100)}', r=0.045, h=0.025, segments=8, mat='rubber_k').to(x=x, y=0.0125, z=z)
for z, zn in ((-0.4, 'back'), (0.4, 'front')):
    box(f'apron_{zn}', (3.12, 0.07, 0.04), bevel=0.004, bevel_segments=1, mat='frame_paint').to(y=0.835, z=z)
    box(f'stretcher_{zn}', (3.12, 0.05, 0.04), bevel=0.004, bevel_segments=1, mat='frame_paint').to(y=0.15, z=z)
for x in (-1.52, -0.55, 0.52, 1.52):
    box(f'side_rail_{int((x+2)*100)}', (0.05, 0.05, 0.72), mat='frame_paint').to(x=x, y=0.835)
# bolts on the front apron
for i, x in enumerate((-1.52, -0.55, 0.52, 1.52)):
    for dy in (-0.018, 0.018):
        bolt(f'apron_bolt_{i}_{int(dy*1000)+50}', (x, 0.835 + dy, 0.42), '+z', r=0.008, h=0.005)

# ---- lower shelf ----
box('shelf', (3.08, 0.03, 0.8), bevel=0.004, bevel_segments=1, mat='plywood').to(y=0.19)

# ---- drawer cabinet (right) ----
box('cabinet', (0.92, 0.6, 0.76), bevel=0.01, bevel_segments=1, mat='drawer_paint').to(x=1.04, y=0.505, z=0.0)
for i, (y, h) in enumerate(((0.725, 0.12), (0.57, 0.16), (0.37, 0.22))):
    box(f'drawer_{i}', (0.86, h, 0.02), bevel=0.006, bevel_segments=1, mat='drawer_paint').to(x=1.04, y=y, z=0.385)
    box(f'drawer_handle_{i}', (0.4, 0.018, 0.022), bevel=0.005, bevel_segments=1, mat='chrome_m').to(x=1.04, y=y + h / 2 - 0.03, z=0.41)
    for s in (-1, 1):
        box(f'drawer_handle_post_{i}_{s+1}', (0.02, 0.018, 0.02), mat='chrome_m').to(x=1.04 + s * 0.19, y=y + h / 2 - 0.03, z=0.397)
    box(f'drawer_label_{i}', (0.08, 0.03, 0.004), mat='label_w').to(x=1.04, y=y - 0.01, z=0.397)

# ---- clutter on the lower shelf ----
for i, (x, z, r, h, m) in enumerate(((-1.35, 0.15, 0.09, 0.2, 'blue_p'), (-1.12, 0.2, 0.08, 0.17, 'green_p'),
                                    (-1.2, -0.15, 0.1, 0.22, 'red_p'))):
    cylinder(f'paint_can_{i}', r=r, h=h, mat=m).to(x=x, y=0.205 + h / 2, z=z)
    cylinder(f'paint_lid_{i}', r=r + 0.004, h=0.012, mat='steel_m').to(x=x, y=0.205 + h + 0.006, z=z)
    torus(f'paint_bail_{i}', R=r * 0.95, r=0.004, axis='x', segments=10, ring_segments=4, mat='steel_m').to(x=x, y=0.205 + h, z=z)
box('cardboard_box', (0.42, 0.26, 0.36), bevel=0.01, bevel_segments=1, mat='cardboard').to(x=-0.72, y=0.335, z=0.05).rotate(y=8)
box('box_tape', (0.43, 0.004, 0.06), mat='#c9b27a').to(x=-0.72, y=0.467, z=0.05).rotate(y=8)
cylinder('bucket', r=0.15, r2=0.17, h=0.3, mat='orange_p').to(x=-0.15, y=0.355, z=0.0)
cylinder('bucket_in', r=0.15, h=0.01, mat='plastic_k').to(x=-0.15, y=0.5, z=0.0)
torus('hose_coil', R=0.17, r=0.03, segments=12, ring_segments=6, mat='rubber_k').to(x=0.25, y=0.2305, z=0.1)
torus('hose_coil_2', R=0.15, r=0.03, segments=12, ring_segments=6, mat='rubber_k').to(x=0.25, y=0.29, z=0.1).rotate(x=6)
for i in range(4):
    cylinder(f'pipe_offcut_{i}', r=0.025, h=0.8, axis='x', segments=8, mat='steel_m').to(x=0.05, y=0.23 + (i // 2) * 0.045, z=-0.25 + (i % 2) * 0.052)

# ---- bench vise on the left end ----
VX, VZ = -1.38, 0.18
cylinder('vise_swivel', r=0.1, h=0.03, segments=12, mat='vise_blue').to(x=VX, y=TOP + 0.015, z=VZ - 0.05)
for k in range(4):
    a = math.radians(45 + k * 90)
    bolt(f'vise_bolt_{k}', (VX + 0.085 * math.cos(a), TOP + 0.03, VZ - 0.05 + 0.085 * math.sin(a)), '+y', r=0.01, h=0.01)
box('vise_body', (0.14, 0.11, 0.2), bevel=0.012, bevel_segments=1, mat='vise_blue').to(x=VX, y=TOP + 0.085, z=VZ - 0.05)
box('vise_fixed_jaw', (0.22, 0.09, 0.06), bevel=0.01, bevel_segments=1, mat='vise_blue').to(x=VX, y=TOP + 0.16, z=VZ - 0.08)
box('vise_anvil', (0.12, 0.02, 0.07), bevel=0.004, bevel_segments=1, mat='steel_dark').to(x=VX, y=TOP + 0.215, z=VZ - 0.12)
box('vise_slide', (0.1, 0.07, 0.28), bevel=0.008, bevel_segments=1, mat='vise_blue').to(x=VX, y=TOP + 0.09, z=VZ + 0.07)
box('vise_move_jaw', (0.22, 0.09, 0.06), bevel=0.01, bevel_segments=1, mat='vise_blue').to(x=VX, y=TOP + 0.16, z=VZ + 0.02)
for nm, z in (('vise_plate_fixed', VZ - 0.047), ('vise_plate_move', VZ - 0.013)):
    box(nm, (0.2, 0.06, 0.008), mat='steel_dark').to(x=VX, y=TOP + 0.17, z=z)
cylinder('vise_screw', r=0.014, h=0.12, axis='z', segments=8, mat='chrome_m').to(x=VX, y=TOP + 0.1, z=VZ + 0.26)
cylinder('vise_screw_hub', r=0.025, h=0.04, axis='z', segments=8, mat='vise_blue').to(x=VX, y=TOP + 0.1, z=VZ + 0.21)
cylinder('vise_tbar', r=0.009, h=0.24, axis='x', segments=8, mat='chrome_m').to(x=VX, y=TOP + 0.1, z=VZ + 0.3)
for s, nm in ((-1, 'l'), (1, 'r')):
    sphere(f'vise_ball_{nm}', r=0.016, segments=8, mat='chrome_m').to(x=VX + s * 0.125, y=TOP + 0.1, z=VZ + 0.3)

# ---- pegboard back panel ----
PZ = -0.42
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'peg_post_{nm}', (0.06, 1.42, 0.05), bevel=0.006, bevel_segments=1, mat='frame_paint').to(x=s * 1.54, y=TOP + 0.71, z=PZ)
box('pegboard', (3.02, 1.24, 0.016), mat='pegboard').to(y=1.65, z=PZ)
for nm, sz, pos in (('peg_trim_top', (3.1, 0.04, 0.03), (0, 2.27, PZ)), ('peg_trim_bottom', (3.1, 0.04, 0.03), (0, 1.03, PZ))):
    box(nm, sz, bevel=0.005, bevel_segments=1, mat='wood_h').to(*pos)
FZ = PZ + 0.008  # pegboard front face

def outline(name, prof, x, y, rot=0):
    """Painted tool silhouette (flat white shape) on the pegboard + a hook holding it."""
    p = extrude(name, prof, depth=0.002, plane='xy', mat='outline_paint').rotate(z=rot, about=(0, 0, 0))
    p.to(x=x, y=y).to(z=FZ, anchor='back')
    return p

def hook(name, x, y, l=0.07):
    cylinder(name, r=0.004, h=l, axis='z', segments=6, mat='chrome_m').to(x=x, y=y, z=FZ + l / 2)
    cylinder(name + '_up', r=0.004, h=0.03, segments=6, mat='chrome_m').to(x=x, y=y + 0.013, z=FZ + l - 0.004)

hammer_p = [(-0.015, -0.17), (0.015, -0.17), (0.015, 0.1), (0.07, 0.1), (0.07, 0.14), (-0.08, 0.14), (-0.06, 0.1), (-0.015, 0.1)]
wrench_p = [(-0.015, -0.17), (0.015, -0.17), (0.015, 0.12), (0.04, 0.14), (0.035, 0.19), (0.012, 0.17), (-0.012, 0.17), (-0.035, 0.19), (-0.04, 0.14), (-0.015, 0.12)]
saw_p = [(-0.05, -0.25), (0.02, -0.25), (0.06, 0.12), (0.06, 0.22), (-0.04, 0.22), (-0.05, 0.12)]
driver_p = [(-0.02, -0.12), (0.02, -0.12), (0.02, 0.0), (0.004, 0.0), (0.004, 0.13), (-0.004, 0.13), (-0.004, 0.0), (-0.02, 0.0)]
pliers_p = [(-0.03, -0.12), (-0.01, -0.12), (0.0, 0.03), (0.01, -0.12), (0.03, -0.12), (0.012, 0.06), (0.008, 0.14), (-0.008, 0.14), (-0.012, 0.06)]
items = [('hammer', hammer_p, -1.1), ('wrench', wrench_p, -0.82), ('saw', saw_p, -0.5), ('driver_a', driver_p, -0.2),
         ('driver_b', driver_p, -0.08), ('pliers', pliers_p, 0.08), ('wrench_b', wrench_p, 0.3), ('hammer_b', hammer_p, 0.55)]
for nm, prof, x in items:
    outline(f'outline_{nm}', prof, x, 1.7)
    hook(f'hook_{nm}_a', x - 0.04, 1.86)
    hook(f'hook_{nm}_b', x + 0.04, 1.86)
# real hanging items on the right half
torus('cord_coil', R=0.14, r=0.025, axis='z', segments=12, ring_segments=6, mat='orange_p').to(x=0.95, y=1.62, z=FZ + 0.03)
hook('hook_cord', 0.95, 1.78, 0.09)
for i, x in enumerate((1.2, 1.32)):
    cl = extrude(f'clamp_{i}', [(0, 0), (0.03, 0), (0.03, 0.18), (0.12, 0.18), (0.12, 0.21), (0, 0.21)], depth=0.02, plane='xy', mat='red_p')
    cl.to(x=x, y=1.66).to(z=FZ, anchor='back')
    cylinder(f"clamp_screw_{i}", r=0.006, h=0.17, segments=6, mat="chrome_m").to(x=x + 0.045, y=1.65, z=FZ + 0.01)
    hook(f'hook_clamp_{i}', x + 0.015, 1.9)
cylinder('tape_measure', r=0.04, h=0.03, axis='z', segments=10, mat='yellow_p').to(x=0.75, y=1.962, z=FZ + 0.03)
box('tape_measure_tab', (0.02, 0.012, 0.03), mat='plastic_k').to(x=0.79, y=1.932, z=FZ + 0.03)
hook('hook_tape', 0.75, 2.0)
# small jar shelf
box('jar_shelf', (0.7, 0.025, 0.14), bevel=0.004, bevel_segments=1, mat='wood_h').to(x=1.15, y=2.08, z=FZ + 0.07)
for i in range(5):
    cylinder(f'jar_{i}', r=0.04, h=0.1, mat='glass_c').to(x=0.9 + i * 0.12, y=2.143, z=FZ + 0.07)
    cylinder(f'jar_lid_{i}', r=0.042, h=0.015, mat=['red_p', 'blue_p', 'green_p', 'yellow_p', 'orange_p'][i]).to(x=0.9 + i * 0.12, y=2.2, z=FZ + 0.07)
# power strip
box('power_strip', (0.5, 0.05, 0.04), bevel=0.006, bevel_segments=1, mat='plastic_k').to(x=-0.3, y=1.1, z=FZ + 0.02)
for i in range(5):
    box(f'socket_{i}', (0.035, 0.03, 0.004), mat='plastic_g').to(x=-0.5 + i * 0.1, y=1.1, z=FZ + 0.041)
box('power_switch', (0.02, 0.015, 0.006), mat='glow_red').to(x=-0.07, y=1.1, z=FZ + 0.042)

# ---- strip light hood on top ----
box('hood', (3.1, 0.05, 0.24), bevel=0.008, bevel_segments=1, mat='frame_paint').to(y=2.375, z=PZ + 0.1)
box('hood_lip', (3.1, 0.06, 0.012), mat='frame_paint').to(y=2.33, z=PZ + 0.214)
cylinder('strip_light', r=0.018, h=2.8, axis='x', segments=8, mat='glow_warm').to(y=2.33, z=PZ + 0.12)
for x in (-1.4, 1.4):
    cylinder(f'light_cap_{int(x*10)+20}', r=0.024, h=0.03, axis='x', segments=8, mat='plastic_g').to(x=x + (0.015 if x > 0 else -0.015), y=2.33, z=PZ + 0.12)
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'hood_bracket_{nm}', (0.04, 0.12, 0.2), mat='frame_paint').to(x=s * 1.5, y=2.3, z=PZ + 0.08)

export(OUT + 'workbench.glb')
