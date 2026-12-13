import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(8); ground_plane(False)
material('forged', color='#b4bac0', metal=0.9, rough=0.3)

# profiles in (z, y), extruded along x
handle_p = [(-0.17, -0.012), (0.11, -0.016), (0.126, -0.011), (0.131, 0.0), (0.126, 0.011), (0.11, 0.016), (-0.17, 0.012)]
handle = extrude('handle', handle_p, depth=0.012, plane='zy', holes=[circle2d(0.006, 8, center=(0.112, 0.0))], mat='forged').move(x=-0.006)
head_p = [(-0.14, 0.012), (-0.185, 0.036), (-0.215, 0.05), (-0.245, 0.053), (-0.262, 0.045), (-0.264, 0.018),
          (-0.236, 0.018), (-0.232, 0.0), (-0.228, -0.012), (-0.215, -0.036), (-0.19, -0.042), (-0.165, -0.028), (-0.14, -0.012)]
head = extrude('head', head_p, depth=0.018, plane='zy', mat='forged').move(x=-0.009)
cut(head, box('worm_slot', (0.03, 0.03, 0.022), at=(0, -0.024, -0.2)))
jaw_p = [(-0.234, -0.005), (-0.264, -0.005), (-0.262, -0.03), (-0.246, -0.048), (-0.224, -0.046), (-0.214, -0.032), (-0.226, -0.014)]
extrude('jaw_lower', jaw_p, depth=0.016, plane='zy', mat='steel_m').move(x=-0.008)
cylinder('worm', r=0.009, h=0.028, segments=8, mat='steel_dark').to(y=-0.024, z=-0.2)
for i in range(5):
    cylinder(f'worm_thread_{i}', r=0.0102, h=0.0022, segments=8, mat='steel_m').to(y=-0.035 + i * 0.0055, z=-0.2)
cylinder('worm_pin', r=0.0025, h=0.044, segments=6, mat='chrome_m').to(y=-0.024, z=-0.2)

# rubber grip with ridges
box('grip', (0.024, 0.036, 0.15), bevel=0.007, bevel_segments=1, mat='red_p').to(z=0.03)
for i in range(6):
    box(f'grip_ridge_{i}', (0.026, 0.038, 0.006), bevel=0.003, bevel_segments=1, mat='rubber_k').to(z=-0.03 + i * 0.024)
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'scale_mark_{nm}', (0.0015, 0.004, 0.03), mat='haz_k').to(x=s * 0.0094, y=0.0, z=-0.13)
    for k in range(5):
        box(f'tick_{nm}_{k}', (0.0015, 0.006, 0.0012), mat='haz_k').to(x=s * 0.0094, y=0.004, z=-0.142 + k * 0.006)

export(OUT + 'wrench.glb')
