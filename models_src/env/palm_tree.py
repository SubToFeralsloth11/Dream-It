import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
material('palm_bark', color='#8a6a48', metal=0.0, rough=0.9)
material('palm_bark_dk', color='#6d5238', metal=0.0, rough=0.9)
material('frond', color='#4f9a3c', metal=0.0, rough=0.7)
material('frond_dk', color='#3f7f31', metal=0.0, rough=0.7)
material('coconut', color='#5a3d22', metal=0.0, rough=0.8)

path = spline([(0, 0, 0), (0.12, 1.5, 0.04), (0.38, 3.0, 0.1), (0.72, 4.4, 0.18), (0.95, 5.45, 0.24)], n=14)
N = len(path) - 1
for i in range(N):
    p0, p1 = path[i], path[i + 1]
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    t = i / N
    rb = 0.22 - 0.09 * t
    seg = cylinder(f'trunk_{i}', r=rb, r2=rb * 1.14, h=L * 1.02, segments=8, mat='palm_bark' if i % 2 else 'palm_bark_dk')
    seg.rotate(y=i * 11)
    seg.rotate(x=math.degrees(math.atan2(dz, dy)), z=-math.degrees(math.atan2(dx, dy)))
    seg.to(x=(p0[0] + p1[0]) / 2, y=(p0[1] + p1[1]) / 2, z=(p0[2] + p1[2]) / 2)
cylinder('trunk_flare', r=0.3, r2=0.22, h=0.25, segments=8, mat='palm_bark_dk').to(y=0.125)

C = (0.95, 5.5, 0.24)
sphere('crown', size=(0.42, 0.32, 0.42), segments=8, mat='palm_bark_dk').to(*C)
# 7 drooping fronds: folded V profile swept along an arching path
leaf = [(-0.42, 0.09), (-0.2, 0.03), (0.0, 0.0), (0.2, 0.03), (0.42, 0.09), (0.0, 0.04)]
for i in range(7):
    a = math.radians(i * 360 / 7 + 10)
    ca, sa = math.cos(a), math.sin(a)
    droop = 0.75 + 0.25 * (i % 3)
    pts = [(C[0] + ca * r, C[1] + h, C[2] + sa * r) for r, h in
           ((0.1, 0.05), (0.55, 0.32), (1.0, 0.32 - 0.1 * droop), (1.35, 0.05 - 0.4 * droop), (1.55, -0.3 - 0.55 * droop))]
    sweep(f'frond_{i}', [(-q[1], q[0]) for q in leaf], spline(pts, n=9), scale=(1.0, 0.12), mat='frond' if i % 2 else 'frond_dk')
    cylinder(f'frond_stem_{i}', r=0.035, r2=0.02, h=0.5, segments=6, mat='palm_bark').rotate(z=-60).rotate(y=-math.degrees(a)).to(x=C[0] + ca * 0.25, y=C[1] + 0.1, z=C[2] + sa * 0.25)
# coconuts under the crown
for i in range(4):
    a = math.radians(i * 90 + 30)
    sphere(f'coconut_{i}', r=0.11, segments=6, mat='coconut').to(x=C[0] + 0.17 * math.cos(a), y=C[1] - 0.2 - 0.04 * (i % 2), z=C[2] + 0.17 * math.sin(a))
# dried old frond stubs
for i in range(5):
    a = math.radians(i * 72)
    cone(f'stub_{i}', r=0.05, h=0.3, segments=5, mat='palm_bark').rotate(z=120).rotate(y=-math.degrees(a)).to(x=C[0] + 0.18 * math.cos(a), y=C[1] - 0.3, z=C[2] + 0.18 * math.sin(a))

select('*').ground()
export(OUT + 'palm_tree.glb')
