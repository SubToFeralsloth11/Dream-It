import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(8); ground_plane(False)

# wooden handle, grip at origin, along +Y
box('handle', (0.026, 0.33, 0.034), bevel=0.008, bevel_segments=1, mat='wood_h').to(y=0.08)
box('grip_sleeve', (0.034, 0.15, 0.042), bevel=0.01, bevel_segments=1, mat='rubber_k').to(y=-0.005)
for i in range(5):
    box(f'grip_rib_{i}', (0.036, 0.006, 0.044), bevel=0.002, bevel_segments=1, mat='red_p').to(y=-0.06 + i * 0.028)
box('end_knob', (0.04, 0.016, 0.05), bevel=0.006, bevel_segments=1, mat='rubber_k').to(y=-0.077)
box('ferrule', (0.03, 0.012, 0.038), bevel=0.003, bevel_segments=1, mat='steel_dark').to(y=0.228)

# steel head
box('head_eye', (0.034, 0.042, 0.046), bevel=0.005, bevel_segments=1, mat='steel_m').to(y=0.255)
box('wedge_top', (0.02, 0.003, 0.03), mat='wood_dk').to(y=0.2765)
cylinder('neck', r=0.016, h=0.03, axis='z', mat='steel_m').to(y=0.255, z=-0.035)
cylinder('face_collar', r=0.026, r2=0.02, h=0.012, axis='z', mat='steel_m').to(y=0.255, z=-0.051)
cylinder('face', r=0.028, h=0.012, axis='z', mat='steel_m').to(y=0.255, z=-0.063)
cylinder('face_chamfer', r=0.024, r2=0.028, h=0.004, axis='z', mat='chrome_m').to(y=0.255, z=-0.071)

# claw (curved, split) toward +Z
claw_prof = [(0.018, 0.276), (0.04, 0.274), (0.058, 0.266), (0.071, 0.252), (0.077, 0.234),
             (0.07, 0.232), (0.062, 0.245), (0.046, 0.252), (0.018, 0.24)]
claw = extrude('claw', claw_prof, depth=0.03, plane='zy', mat='steel_m').move(x=-0.015)
cut(claw, box('claw_slot', (0.006, 0.06, 0.06), at=(0, 0.25, 0.07)))
cut(claw, wedge('claw_v', (0.014, 0.05, 0.05), at=(0, 0.25, 0.085)).rotate(y=180))

export(OUT + 'hammer.glb')
