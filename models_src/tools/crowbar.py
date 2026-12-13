import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(8); ground_plane(False)

hexp = ngon2d(0.012, 6, rot=0)
# main red hex bar: straight from the chisel end to the gooseneck hook
path = [(0, 0, 0.115), (0, 0, -0.2), (0, 0, -0.46), (0, -0.004, -0.5), (0, -0.022, -0.535),
        (0, -0.052, -0.55), (0, -0.078, -0.538), (0, -0.088, -0.515)]
sweep('bar', hexp, spline(path, n=24), mat='red_p')

# flattened claw at the hook end with a V nail slot
claw = box('claw', (0.034, 0.008, 0.04), bevel=0.002, bevel_segments=1, mat='steel_m').to(y=-0.09, z=-0.5)
claw.rotate(x=-14, about=(0, -0.088, -0.515))
cut(claw, wedge('claw_v', (0.008, 0.04, 0.04), at=(0, -0.084, -0.484)).rotate(x=90).rotate(x=-14, about=(0, -0.088, -0.515)))
cylinder('hook_band', r=0.0135, h=0.012, axis='z', segments=6, mat='steel_dark').to(z=-0.44)

# chisel at +Z end, slightly cranked up
ch = wedge('chisel', (0.03, 0.022, 0.05), mat='steel_m').rotate(y=180).rotate(x=180)
ch.to(y=0.002, z=0.14)
ch.rotate(x=10, about=(0, 0, 0.115))
cylinder('chisel_band', r=0.0135, h=0.012, axis='z', segments=6, mat='steel_dark').to(z=0.11)

# rubber grip around origin
cylinder('grip', r=0.016, h=0.15, axis='z', segments=8, mat='rubber_k').to(z=0.0)
for i in range(6):
    cylinder(f'grip_ring_{i}', r=0.0175, h=0.006, axis='z', segments=8, mat='rubber_k').to(z=-0.06 + i * 0.024)
cylinder('grip_end_f', r=0.018, h=0.008, axis='z', segments=8, mat='haz_y').to(z=-0.078)
cylinder('grip_end_b', r=0.018, h=0.008, axis='z', segments=8, mat='haz_y').to(z=0.078)
box('stamp', (0.002, 0.006, 0.06), mat='white_p').to(x=0.0108, z=-0.26)

export(OUT + 'crowbar.glb')
