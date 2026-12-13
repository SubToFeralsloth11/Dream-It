import sys, os, random; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(10)
random.seed(9)
material('cactus', color='#5f9645', metal=0.0, rough=0.7)
material('cactus_lt', color='#73a852', metal=0.0, rough=0.7)
material('spine', color='#e9d6a0', metal=0.0, rough=0.6)
material('petal_pink', color='#f06aa8', metal=0.0, rough=0.5)
material('pebble', color='#b9926a', metal=0.0, rough=0.9)

def barrel(name, x, z, R, H, m='cactus', ribs=14):
    secs = []
    for t in (0.0, 0.15, 0.4, 0.7, 0.9, 1.0):
        rr = R * (0.55 + 0.45 * math.sin(math.pi * min(0.999, 0.25 + t * 0.75))) if t < 1.0 else R * 0.25
        secs.append((t * H, star2d(rr, rr * 0.85, points=ribs)))
    b = loft(name, secs, points=ribs * 2, mat=m).move(x, 0, z)
    return b

barrel('barrel_big', 0.0, 0.0, 0.3, 0.82)
barrel('barrel_mid', 0.27, 0.2, 0.19, 0.48, m='cactus_lt', ribs=12)
barrel('barrel_small', -0.25, 0.16, 0.14, 0.32, ribs=10)
barrel('barrel_tiny', 0.05, -0.28, 0.1, 0.2, m='cactus_lt', ribs=10)

# pink flower on the big barrel
FY = 0.82
for i in range(7):
    a = math.radians(i * 360 / 7)
    p = sphere(f'petal_{i}', size=(0.1, 0.03, 0.05), segments=6, mat='petal_pink')
    p.rotate(z=25).to(x=0.05, y=FY + 0.02).rotate(y=math.degrees(a), about=(0, 0, 0))
cylinder('flower_center', r=0.03, h=0.03, segments=8, mat='haz_y').to(y=FY + 0.035)
# a second bud
sphere('bud', size=(0.05, 0.07, 0.05), segments=6, mat='petal_pink').to(x=0.27, y=0.5, z=0.2)
# spine tufts on the rib tips of the big barrel
for i in range(14):
    a = math.radians(i * 360 / 14 + 90)
    for k, (yy, rr) in enumerate(((0.25, 0.29), (0.5, 0.27))):
        box(f'spine_{i}_{k}', (0.025, 0.025, 0.025), mat='spine').to(x=rr * math.cos(a), y=yy, z=rr * math.sin(a)).rotate(y=45)
# pebbles
for i in range(6):
    a = random.uniform(0, 6.28)
    r = random.uniform(0.32, 0.4)
    s = random.uniform(0.04, 0.07)
    sphere(f'pebble_{i}', size=(s * 1.4, s * 0.8, s), segments=5, mat='pebble').to(x=r * math.cos(a), z=r * math.sin(a)).ground()

export(OUT + 'cactus_small.glb')
