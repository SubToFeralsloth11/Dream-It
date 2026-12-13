import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(16)
material('tire_rubber', color='#1e1f21', metal=0.0, rough=0.85)

RO, RI, H = 0.34, 0.2, 0.22
prof = [(RI, 0.02), (RI + 0.03, 0.0), (RO - 0.04, 0.0), (RO - 0.005, 0.03), (RO, H / 2), (RO - 0.005, H - 0.03),
        (RO - 0.04, H), (RI + 0.03, H), (RI, H - 0.02)]
offs = [(0.0, 0.0, 0), (0.012, -0.01, 12), (-0.01, 0.008, 25), (0.006, 0.012, 40)]
for k, (dx, dz, rot) in enumerate(offs):
    y0 = k * H
    t = revolve(f'tire_{k}', prof, segments=16, mat='tire_rubber').move(dx, y0, dz)
    # tread blocks around the outer face
    blocks = []
    for i in range(16):
        a = math.radians(i * 22.5 + rot)
        for j, yy in enumerate((0.065, 0.155)):
            b = box(f'tread_{k}_{i}_{j}', (0.03, 0.06, 0.07), mat='tire_rubber')
            b.rotate(y=-math.degrees(a)).to(x=dx + (RO - 0.002) * math.cos(a), y=y0 + yy, z=dz + (RO - 0.002) * math.sin(a))
            blocks.append(b)
    join(blocks[0], *blocks[1:]); blocks[0].rename(f'tire_{k}_tread')
    # white sidewall lettering stripe on top
    tube(f'tire_{k}_stripe', r=RO - 0.06, h=0.004, thickness=0.02, segments=16, mat='white_p' if k % 2 == 0 else 'haz_y').to(x=dx, y=y0 + H + 0.001, z=dz)
expect('tire_0', on_ground=True)
export(OUT + 'tire_stack.glb')
