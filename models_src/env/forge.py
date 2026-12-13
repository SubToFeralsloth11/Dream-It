import sys, os, random; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(12)
random.seed(5)
material('brick_t', color='#ffffff', rough=0.9, texture=os.path.join(os.path.dirname(__file__), 'tex_brick.png'), uv_scale=2.2)
material('stone_q', color='#8d8a83', rough=0.9)
material('stone_dk', color='#5e5b56', rough=0.9)
material('soot', color='#1d1a18', rough=0.95)
material('hood_steel', color='#3e4248', metal=0.75, rough=0.5)
material('blower_green', color='#2f5a3c', metal=0.4, rough=0.5)

CX = -0.15            # firebox center x
BW, BD = 1.3, 1.1     # body width / depth
BT = 1.25             # body top
ZF = BD / 2           # front face z
OW, R_ = 0.56, 0.28   # opening width, arch radius
Y0, YS = 0.62, 0.8    # hearth level, arch spring line

# plinth + brick body
box('plinth', (BW + 0.1, 0.12, BD + 0.1), bevel=0.02, bevel_segments=1, mat='stone_dk').to(x=CX, y=0.06)
body = box('body', (BW, BT - 0.12, BD), mat='brick_t').to(x=CX, y=(BT + 0.12) / 2)
arch = [(-OW / 2, Y0)] + [(OW / 2, Y0)] + [(R_ * math.cos(math.radians(a)), YS + R_ * math.sin(math.radians(a))) for a in range(0, 181, 20)]
arch = [(x + CX, y) for x, y in arch]
cut(body, extrude('arch_tool', arch, depth=0.4, plane='xy').move(z=ZF - 0.35))
cut(body, box('cavity_tool', (0.7, 0.52, 0.72), at=(CX, Y0 + 0.26, 0.0)))
box('cavity_soot', (0.7, 0.01, 0.72), mat='soot').to(x=CX, y=Y0 + 0.52 - 0.005)
box('cavity_back', (0.7, 0.52, 0.01), mat='soot').to(x=CX, y=Y0 + 0.26, z=-0.355)
box('hearth_floor', (0.7, 0.01, 0.95), mat='stone_dk').to(x=CX, y=Y0 + 0.005, z=0.11)

# stone voussoirs around the arch + keystone
for i, a in enumerate(range(0, 181, 30)):
    r = math.radians(a)
    v = box(f'voussoir_{i}', (0.11 if a != 90 else 0.14, 0.17 if a != 90 else 0.2, 0.06), bevel=0.012, bevel_segments=1, mat='stone_q')
    v.rotate(z=a - 90).to(x=CX + (R_ + 0.07) * math.cos(r), y=YS + (R_ + 0.07) * math.sin(r), z=ZF + 0.02)
for s in (-1, 1):
    box(f'jamb_{s+1}', (0.12, 0.2, 0.06), bevel=0.012, bevel_segments=1, mat='stone_q').to(x=CX + s * (OW / 2 + 0.06), y=Y0 + 0.08, z=ZF + 0.02)
box('hearth_ledge', (0.9, 0.08, 0.2), bevel=0.015, bevel_segments=1, mat='stone_q').to(x=CX, y=Y0 - 0.04, z=ZF + 0.07)
# corner quoins
for sx in (-1, 1):
    for sz in (-1, 1):
        for k in range(5):
            wide = k % 2 == 0
            box(f'quoin_{sx+1}{sz+1}_{k}', (0.24 if wide else 0.14, 0.2, 0.14 if wide else 0.24), bevel=0.015, bevel_segments=1, mat='stone_q') \
                .to(x=CX + sx * (BW / 2 - (0.11 if wide else 0.06)), y=0.24 + k * 0.215, z=sz * (BD / 2 - (0.06 if wide else 0.11))).move(x=sx * 0.01, z=sz * 0.01)
box('cap_slab', (BW + 0.08, 0.07, BD + 0.08), bevel=0.015, bevel_segments=1, mat='stone_q').to(x=CX, y=BT - 0.035)

# coals (group 'coals'), top around y=0.85
hot, ash = [], []
for i in range(26):
    gx = CX + random.uniform(-0.25, 0.25)
    gz = random.uniform(-0.25, 0.25)
    rr = random.uniform(0.045, 0.075)
    hgt = 0.85 - 0.18 * ((gx - CX) ** 2 / 0.08 + gz ** 2 / 0.08) - rr * 0.6
    gy = max(Y0 + rr * 0.6, min(0.85 - rr * 0.7, hgt))
    m = 'coal_glow' if i % 3 != 0 else 'coal_dark'
    c = sphere(f'c_{i}', r=rr, segments=5, mat=m).to(x=gx, y=gy, z=gz).rotate(x=random.uniform(0, 90), y=random.uniform(0, 90))
    (hot if m == 'coal_glow' else ash).append(c)
join(hot[0], *hot[1:]); hot[0].rename('coals_hot')
join(ash[0], *ash[1:]); ash[0].rename('coals_ash')
box('coals_bed', (0.62, 0.07, 0.62), mat='coal_glow').to(x=CX, y=Y0 + 0.035)
group('coals', 'coals_*')

# steel hood (square frustum) + chimney
hood = cylinder('hood', r=0.8, r2=0.22, h=0.5, segments=4, mat='hood_steel').rotate(y=45).to(x=CX, y=BT + 0.25)
box('hood_rim', (1.16, 0.06, 1.16), bevel=0.01, bevel_segments=1, mat='hood_steel').to(x=CX, y=BT + 0.03)
bolt_ring('hood_rivet', (CX, BT + 0.06, 0), 0.5, 12, axis='y', r=0.015, h=0.01, phase=15)
cylinder('chimney', r=0.15, h=1.34, segments=10, mat='hood_steel').to(x=CX, y=BT + 0.48 + 0.67)
for k, yy in enumerate((BT + 0.62, BT + 1.15, BT + 1.62)):
    cylinder(f'chimney_band_{k}', r=0.165, h=0.04, segments=10, mat='steel_dark').to(x=CX, y=yy)
for i in range(4):
    a = math.radians(45 + 90 * i)
    box(f'cap_leg_{i}', (0.02, 0.1, 0.02), mat='steel_dark').to(x=CX + 0.12 * math.cos(a), y=3.06, z=0.12 * math.sin(a))
cone('chimney_cap', r=0.26, h=0.11, segments=10, mat='hood_steel').to(x=CX, y=3.2, anchor='top')

# hand-crank blower ('bellows') on the right side, with tuyere pipe into the firebox
BX = CX + BW / 2       # right face x = 0.5
box('blower_bracket', (0.06, 0.62, 0.12), bevel=0.01, bevel_segments=1, mat='steel_dark').to(x=BX + 0.03, y=0.43, z=0.18)
cylinder('blower_drum', r=0.21, h=0.12, axis='x', segments=12, mat='blower_green').to(x=BX + 0.13, y=0.78, z=0.18)
cylinder('blower_hub', r=0.06, h=0.04, axis='x', segments=8, mat='steel_dark').to(x=BX + 0.21, y=0.78, z=0.18)
box('blower_outlet', (0.1, 0.13, 0.2), bevel=0.01, bevel_segments=1, mat='blower_green').to(x=BX + 0.13, y=0.66, z=-0.0)
cylinder('tuyere', r=0.045, h=0.12, axis='x', segments=8, mat='steel_dark').to(x=BX + 0.04, y=0.66, z=-0.02)
crank = box('crank_arm', (0.025, 0.22, 0.03), bevel=0.006, bevel_segments=1, mat='steel_m').to(x=BX + 0.24, y=0.87, z=0.18)
crank.rotate(x=30, about=(BX + 0.24, 0.78, 0.18))
p = crank.point('top', offset=(0, -0.015, 0))
cylinder('crank_handle', r=0.02, h=0.1, axis='x', segments=8, mat='wood_h').to(x=BX + 0.3, y=p[1], z=p[2])
cylinder('crank_pin', r=0.008, h=0.02, axis='x', segments=6, mat='steel_m').to(x=BX + 0.25, y=p[1], z=p[2])

# tongs hanging on a hook on the left face
LX = CX - BW / 2     # left face x = -0.8
cylinder('tong_hook', r=0.012, h=0.08, axis='x', segments=6, mat='steel_dark').to(x=LX - 0.04, y=1.05, z=0.15)
cylinder('tong_hook_tip', r=0.012, h=0.05, segments=6, mat='steel_dark').to(x=LX - 0.07, y=1.07, z=0.15)
for i, ang in enumerate((-6, 6)):
    t = box(f'tong_arm_{i}', (0.016, 0.62, 0.02), mat='iron').to(x=LX - 0.065, y=0.74, z=0.15)
    t.rotate(z=ang * 0.1, x=ang, about=(LX - 0.065, 0.9, 0.15))
cylinder('tong_pivot', r=0.018, h=0.05, axis='x', segments=8, mat='steel_m').to(x=LX - 0.065, y=0.9, z=0.15)
for i, dz in enumerate((-0.035, 0.035)):
    box(f'tong_jaw_{i}', (0.018, 0.05, 0.035), mat='iron').to(x=LX - 0.065, y=1.0, z=0.15 + dz)

expect('coals_hot', max=(None, 0.85, None), tol=0.02)
export(OUT + 'forge.glb')
