import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(10); ground_plane(False)
AY = 0.085  # motor axis height

# grip (yellow core, black overmold), origin = grip point
R = dict(x=-8, about=(0, 0.04, 0.02))
box('grip', (0.036, 0.17, 0.046), bevel=0.01, bevel_segments=1, mat='yellow_p').to(y=-0.02, z=0.02).rotate(**R)
box('grip_back', (0.038, 0.12, 0.02), bevel=0.006, bevel_segments=1, mat='rubber_k').to(y=-0.03, z=0.04).rotate(**R)
for s, nm in ((-1, 'l'), (1, 'r')):
    box(f'grip_side_{nm}', (0.004, 0.1, 0.03), bevel=0.002, bevel_segments=1, mat='rubber_k').to(x=s * 0.018, y=-0.03, z=0.02).rotate(**R)

# motor housing body
box('body', (0.066, 0.08, 0.16), bevel=0.014, bevel_segments=1, mat='yellow_p').to(y=AY, z=-0.02)
cylinder('motor_back', r=0.04, h=0.03, axis='z', mat='rubber_k').to(y=AY, z=0.06)
cylinder('motor_cap', r=0.032, r2=0.024, h=0.01, axis='z', mat='plastic_k').to(y=AY, z=0.08)
box('top_stripe', (0.03, 0.004, 0.13), mat='rubber_k').to(y=AY + 0.041, z=-0.02)
for s, nm in ((-1, 'l'), (1, 'r')):
    for k in range(5):
        box(f'vent_{nm}_{k}', (0.004, 0.034, 0.005), mat='rubber_k').to(x=s * 0.033, y=AY + 0.005, z=0.04 - k * 0.012)
    box(f'logo_{nm}', (0.003, 0.02, 0.06), bevel=0.001, bevel_segments=1, mat='rubber_k').to(x=s * 0.033, y=AY - 0.012, z=-0.05)
    box(f'logo_stripe_{nm}', (0.0035, 0.006, 0.05), mat='white_p').to(x=s * 0.033, y=AY - 0.012, z=-0.05)
    bolt(f'screw_{nm}', (s * 0.033, AY + 0.025, -0.075), normal='+x' if s > 0 else '-x', r=0.003, h=0.002, seg=8)
cylinder('dir_switch', r=0.006, h=0.074, axis='x', mat='plastic_k').to(y=0.05, z=-0.03)

# gearbox + clutch collar
cylinder('gearbox', r=0.034, r2=0.03, h=0.03, axis='z', mat='rubber_k').to(y=AY, z=-0.115)
cylinder('clutch', r=0.031, h=0.016, axis='z', segments=16, mat='plastic_k').to(y=AY, z=-0.135)
for i in range(8):
    a = math.radians(i * 45 + 22.5)
    box(f'clutch_rib_{i}', (0.006, 0.004, 0.016), mat='yellow_p').to(x=0.032 * math.cos(a), y=AY + 0.032 * math.sin(a), z=-0.135).rotate(z=i * 45 + 22.5 + 90)

# trigger
box('trigger', (0.016, 0.034, 0.016), bevel=0.004, bevel_segments=1, mat='rubber_k').to(y=0.012, z=-0.007).rotate(x=-8)

# battery pack
box('battery', (0.074, 0.05, 0.11), bevel=0.008, bevel_segments=1, mat='rubber_k').to(y=-0.125, z=0.02)
box('battery_top', (0.066, 0.012, 0.1), bevel=0.004, bevel_segments=1, mat='yellow_p').to(y=-0.096, z=0.02)
box('battery_tab', (0.03, 0.01, 0.012), bevel=0.003, bevel_segments=1, mat='plastic_g').to(y=-0.11, z=0.078)
for i in range(3):
    box(f'charge_led_{i}', (0.008, 0.004, 0.004), mat='glow_green').to(x=-0.012 + i * 0.012, y=-0.13, z=0.077)
box('work_light', (0.016, 0.006, 0.006), mat='glow_warm').to(y=-0.103, z=-0.034)

# chuck + bit (group, symmetric around Z axis through y=AY)
cylinder('chuck_body', r=0.016, r2=0.024, h=0.05, axis='z', mat='rubber_k').to(y=AY, z=-0.168)
cylinder('chuck_nose', r=0.011, r2=0.016, h=0.012, axis='z', mat='chrome_m').to(y=AY, z=-0.199)
rib = box('chuck_rib', (0.004, 0.004, 0.036), mat='plastic_g').to(y=AY + 0.022, z=-0.165)
rib.rotate(x=-4.5, about=(0, AY, -0.165))
radial(rib, 8, axis='z', center=(0, AY, -0.165))
cylinder('bit_shank', r=0.0045, h=0.02, axis='z', segments=6, mat='steel_m').to(y=AY, z=-0.212)
bit = box('bit', (0.006, 0.006, 0.035), mat='steel_dark').to(y=AY, z=-0.2375)
cylinder('bit_tip', r=0.0042, r2=0.0, h=0.014, axis='z', segments=6, mat='steel_dark').rotate(y=180).to(y=AY, z=-0.262)
for i in range(3):
    box(f'bit_flute_{i}', (0.009, 0.002, 0.006), mat='steel_m').to(y=AY, z=-0.228 - i * 0.011).rotate(z=i * 45)
group('chuck', 'chuck_*', 'bit*')

export(OUT + 'drill.glb')
