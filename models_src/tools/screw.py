import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(8); ground_plane(False)
material('zinc', color='#cdb76a', metal=0.85, rough=0.3)

# countersunk head (top face at +Z) with a cross recess
head = cylinder('head', r=0.0023, r2=0.006, h=0.0045, axis='z', segments=12, mat='zinc').to(z=0.02775)
for i, sz in enumerate(((0.0075, 0.0014, 0.004), (0.0014, 0.0075, 0.004))):
    cut(head, box(f'cross_{i}', sz, at=(0, 0, 0.03)))
# core shank + point
cylinder('shank', r=0.0018, h=0.042, axis='z', mat='zinc').to(z=0.0045)
cone('point', r=0.0018, h=0.01, axis='z', mat='zinc').rotate(y=180).to(z=-0.0215)
# helical thread ridge (twisted), tapering into the point
pts = []
turns, n = 11, 10
for i in range(turns * n + 1):
    t = i / (turns * n)
    z = 0.0225 - t * 0.048
    a = 2 * math.pi * turns * t
    rr = 0.0024 if z > -0.016 else 0.0024 * max(0.25, (z + 0.0265) / 0.0105)
    pts.append((rr * math.cos(a), rr * math.sin(a), z))
sweep('thread', [(-0.0007, -0.0008), (0.0007, -0.0008), (0.0, 0.0012)], pts, mat='zinc')

export(OUT + 'screw.glb')
