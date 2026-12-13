import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
material('cactus', color='#5f9645', metal=0.0, rough=0.7)
material('cactus_dk', color='#4b7a36', metal=0.0, rough=0.75)
material('spine', color='#e8dcb0', metal=0.0, rough=0.6)

RIB = 12
def ribbed(r):
    return star2d(r, r * 0.86, points=RIB)

# trunk: ribbed column + domed top
extrude('trunk', ribbed(0.26), depth=3.15, plane='xz', mat='cactus')
extrude('trunk_top', ribbed(0.26), depth=0.2, plane='xz', scale_top=0.75, mat='cactus').move(y=3.15)
extrude('trunk_top2', ribbed(0.195), depth=0.14, plane='xz', scale_top=0.35, mat='cactus').move(y=3.35)
extrude('trunk_base', ribbed(0.29), depth=0.12, plane='xz', scale_top=0.88, mat='cactus_dk')

def arm(name, y0, dirx, dirz, out, up, r=0.15):
    # elbow arm: horizontal stub out of the trunk, then rising
    pts = [(0, y0, 0), (dirx * out * 0.6, y0 + 0.05, dirz * out * 0.6), (dirx * out, y0 + 0.3, dirz * out),
           (dirx * out, y0 + up * 0.6, dirz * out), (dirx * out, y0 + up, dirz * out)]
    sweep(name, ribbed(r), spline(pts, n=12), mat='cactus')
    extrude(name + '_tip', ribbed(r), depth=0.12, plane='xz', scale_top=0.7, mat='cactus').move(dirx * out, y0 + up, dirz * out)
    extrude(name + '_tip2', ribbed(r * 0.7), depth=0.1, plane='xz', scale_top=0.35, mat='cactus').move(dirx * out, y0 + up + 0.12, dirz * out)

arm('arm_r', 1.25, 0.85, 0.5, 0.6, 1.1, r=0.17)
arm('arm_l', 1.7, -0.88, -0.45, 0.55, 0.95, r=0.15)
# a bud starting on the trunk
extrude('bud', ribbed(0.07), depth=0.14, plane='xz', scale_top=0.3, mat='cactus').rotate(z=60).move(-0.24, 2.5, 0.1)
# rows of spine clusters along a few ribs
for i in range(RIB):
    a = math.radians(i * 360 / RIB + 90)
    if i % 2:
        continue
    for k in range(6):
        y = 0.4 + k * 0.45
        box(f'spine_{i}_{k}', (0.02, 0.02, 0.02), mat='spine').to(x=0.262 * math.cos(a), y=y, z=0.262 * math.sin(a))

export(OUT + 'cactus_tall.glb')
