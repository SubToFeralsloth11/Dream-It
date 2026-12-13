import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(8); ground_plane(False)
material('saw_blade', color='#c3c9cf', metal=0.95, rough=0.22)

# steel blade with sawtooth bottom edge (profile in z,y; extruded along x)
prof = [(-0.07, 0.045), (-0.07, -0.066)]
z = -0.075
pitch = 0.011
while z - pitch > -0.57:
    prof.append((z - pitch * 0.35, -0.0765))  # tooth tip (raked)
    prof.append((z - pitch, -0.067))
    z -= pitch
prof += [(-0.575, -0.066), (-0.578, -0.03), (-0.572, -0.018)]
blade = extrude('blade', prof[::-1], depth=0.002, plane='zy', mat='saw_blade').move(x=-0.001)
cut(blade, cylinder('hang_hole', r=0.006, h=0.01, axis='x', at=(0, -0.034, -0.545)))
box('blade_label', (0.0026, 0.018, 0.09), mat='red_p').to(y=-0.035, z=-0.2)
box('blade_label_txt', (0.003, 0.004, 0.06), mat='white_p').to(y=-0.035, z=-0.2)
box('blade_spine', (0.004, 0.006, 0.12), mat='steel_dark').to(y=0.04, z=-0.115).rotate(x=-7)

# wooden D handle with finger hole; grip bar at origin
outer = [(-0.12, 0.0), (-0.11, 0.035), (-0.085, 0.052), (-0.05, 0.063), (-0.01, 0.066), (0.02, 0.058),
         (0.03, 0.03), (0.032, -0.04), (0.026, -0.066), (0.0, -0.075), (-0.07, -0.074), (-0.1, -0.062),
         (-0.112, -0.035)]
hole = [(-0.09, 0.0), (-0.075, 0.034), (-0.03, 0.043), (-0.012, 0.034), (-0.012, -0.045), (-0.03, -0.052),
        (-0.085, -0.046)]
handle = extrude('handle', outer[::-1], depth=0.022, plane='zy', holes=[hole[::-1]], mat='wood_h').move(x=-0.011)
cut(handle, box('blade_slot', (0.0022, 0.2, 0.06), at=(0, 0, -0.1)))
for i, (zz, yy) in enumerate(((-0.1, 0.02), (-0.105, -0.03), (-0.06, 0.05))):
    cylinder(f'rivet_{i}', r=0.006, h=0.025, axis='x', segments=8, mat='brass').to(y=yy, z=zz)
box('grip_inlay', (0.024, 0.06, 0.012), bevel=0.003, bevel_segments=1, mat='wood_dk').to(y=-0.008, z=0.026)

export(OUT + 'saw.glb')
