import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(8); ground_plane(False)
material('nail_steel', color='#a9afb5', metal=0.9, rough=0.35)

cylinder('shank', r=0.0022, h=0.088, axis='z', mat='nail_steel').to(z=0.0035)
cone('point', r=0.0022, h=0.0115, axis='z', mat='nail_steel').rotate(y=180).to(z=-0.0442)
cylinder('head', r=0.006, h=0.0016, axis='z', segments=12, mat='nail_steel').to(z=0.0492)
cylinder('head_under', r=0.0035, r2=0.006, h=0.0012, axis='z', segments=12, mat='nail_steel').to(z=0.0478)
for i in range(3):
    cylinder(f'grip_ring_{i}', r=0.0025, h=0.0012, axis='z', mat='steel_dark').to(z=0.04 - i * 0.003)

export(OUT + 'nail.glb')
