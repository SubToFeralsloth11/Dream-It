import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(10); ground_plane(False)
material('grab_white', color='#e4e6e8', metal=0.1, rough=0.45)
material('grab_orange', color='#ff8a1c', metal=0.1, rough=0.45)

# pistol grip (along Y, slight rake), origin = hand grip point
grip = box('grip', (0.034, 0.13, 0.044), bevel=0.008, bevel_segments=1, mat='plastic_k').to(y=-0.03, z=0.012)
grip.rotate(x=-12, about=(0, 0.03, 0.01))
for s in (-1, 1):
    box(f'grip_pad_{"l" if s < 0 else "r"}', (0.006, 0.09, 0.034), bevel=0.002, bevel_segments=1,
        mat='rubber_k').to(x=s * 0.018, y=-0.035, z=0.014).rotate(x=-12, about=(0, 0.03, 0.01))
for i in range(3):
    box(f'finger_{i}', (0.03, 0.008, 0.01), bevel=0.002, bevel_segments=1, mat='rubber_k') \
        .to(y=-0.005 - i * 0.025, z=-0.012).rotate(x=-12, about=(0, 0.03, 0.01))
box('grip_cap', (0.04, 0.014, 0.052), bevel=0.004, bevel_segments=1, mat='grab_orange') \
    .to(y=-0.097, z=0.012).rotate(x=-12, about=(0, 0.03, 0.01))

# main body housing
body = box('body', (0.08, 0.07, 0.27), bevel=0.012, bevel_segments=1, mat='grab_white').to(y=0.075, z=-0.075)
box('body_top', (0.06, 0.02, 0.2), bevel=0.006, bevel_segments=1, mat='grab_white').to(y=0.115, z=-0.08)
box('back_cap', (0.07, 0.06, 0.02), bevel=0.008, bevel_segments=1, mat='gunmetal').to(y=0.075, z=0.068)
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'side_panel_{nm}', (0.004, 0.04, 0.16), bevel=0.002, bevel_segments=1, mat='grab_orange') \
        .to(x=s * 0.041, y=0.07, z=-0.07)
    for k in range(4):
        box(f'vent_{nm}_{k}', (0.004, 0.028, 0.006), mat='plastic_k').to(x=s * 0.0425, y=0.07, z=-0.02 - k * 0.022)
    # energy cell on each side
    cylinder(f'cell_{nm}', r=0.012, h=0.09, axis='z', mat='gunmetal').to(x=s * 0.05, y=0.055, z=-0.11)
    cylinder(f'cell_glow_{nm}', r=0.0125, h=0.012, axis='z', mat='glow_cyan').to(x=s * 0.05, y=0.055, z=-0.11)
    for zz in (-0.07, -0.15):
        cylinder(f'cell_clip_{nm}_{int(-zz*100)}', r=0.014, h=0.006, axis='z', mat='steel_dark') \
            .to(x=s * 0.05, y=0.055, z=zz)
    for zz in (0.0, -0.16):
        bolt(f'bolt_{nm}_{int(-zz*100)}', (s * 0.04, 0.095, zz), normal=('+x' if s > 0 else '-x'), r=0.004, h=0.003)

# trigger + guard
box('trigger', (0.012, 0.03, 0.012), bevel=0.003, bevel_segments=1, mat='grab_orange').to(y=0.025, z=-0.035).rotate(x=-15)
guard = sweep('guard', rect2d(0.01, 0.006), [(0, 0.04, 0.008), (0, -0.005, -0.012), (0, 0.0, -0.06), (0, 0.04, -0.07)],
              mat='plastic_k')

# barrel with coil rings
cylinder('barrel', r=0.028, h=0.14, axis='z', mat='steel_dark').to(y=0.075, z=-0.27)
for i in range(4):
    torus(f'coil_{i}', R=0.032, r=0.007, axis='z', mat='copper').to(y=0.075, z=-0.225 - i * 0.03)
# emitter head
cylinder('emitter', r=0.042, h=0.03, r2=0.036, axis='z', mat='gunmetal').to(y=0.075, z=-0.35)
torus('emitter_ring', R=0.04, r=0.005, axis='z', mat='grab_orange').to(y=0.075, z=-0.338)
for i in range(3):
    a = math.radians(90 + i * 120)
    cx, cy = 0.034 * math.cos(a), 0.075 + 0.034 * math.sin(a)
    pr = cylinder(f'prong_{i}', r=0.004, r2=0.009, h=0.05, axis='z', segments=4, mat='steel_m').to(x=cx, y=cy, z=-0.385)
    pr.rotate(z=math.degrees(a) - 45)
    # tip lean inward
    pr.rotate(x=-14 * math.sin(a), y=14 * math.cos(a), about=(cx, cy, -0.36))
cylinder('core_socket', r=0.016, h=0.02, axis='z', mat='plastic_k').to(y=0.075, z=-0.37)
sphere('core_orb', r=0.019, mat='glow_cyan', segments=10).to(y=0.075, z=-0.385)
group('core', 'core_orb')

# top screen (faces the player, +Z) tilted back
box('screen_housing', (0.05, 0.022, 0.06), bevel=0.005, bevel_segments=1, mat='gunmetal').to(y=0.135, z=-0.005).rotate(x=-20)
box('screen', (0.04, 0.002, 0.045), mat='glow_cyan').to(y=0.1465, z=-0.003).rotate(x=-20, about=(0, 0.135, -0.005))
cylinder('antenna', r=0.003, h=0.04, mat='steel_m').to(x=0.03, y=0.13, z=-0.15)
sphere('antenna_tip', r=0.005, mat='grab_orange', segments=8).to(x=0.03, y=0.152, z=-0.15)

export(OUT + 'grabber.glb')
