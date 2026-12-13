import sys; sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/env')
from _kit import *
palette(); quality(10); ground_plane(False)

# knurled handle along Z, grip at origin
cylinder('handle', r=0.016, h=0.2, axis='z', segments=8, mat='steel_dark').to(z=0.0)
for i in range(8):
    a = math.radians(i * 45 + 22.5)
    box(f'knurl_{i}', (0.005, 0.005, 0.16), mat='gunmetal').to(x=0.0158 * math.cos(a), y=0.0158 * math.sin(a), z=-0.005).rotate(z=i * 45 + 22.5)
for zz, nm in ((-0.095, 'front'), (0.085, 'rear')):
    cylinder(f'collar_{nm}', r=0.019, h=0.012, axis='z', segments=8, mat='brass').to(z=zz)

# valve block at rear with two side knobs (oxygen green / fuel red)
box('valve_block', (0.03, 0.03, 0.04), bevel=0.004, bevel_segments=1, mat='brass').to(z=0.11)
for s, nm, m in ((-1, 'l', 'green_p'), (1, 'r', 'red_p')):
    cylinder(f'valve_stem_{nm}', r=0.004, h=0.008, axis='x', mat='brass').to(x=s * 0.019, z=0.11)
    cylinder(f'valve_knob_{nm}', r=0.011, h=0.008, axis='x', segments=8, mat=m).to(x=s * 0.027, z=0.11)
    for k in range(6):
        a = math.radians(k * 60)
        box(f'knob_rib_{nm}_{k}', (0.009, 0.003, 0.003), mat=m).to(x=s * 0.027, y=0.0115 * math.cos(a), z=0.11 + 0.0115 * math.sin(a))
# hose stubs out the back (+Z)
for s, nm, m in ((-1, 'l', 'green_p'), (1, 'r', 'red_p')):
    cylinder(f'hose_nut_{nm}', r=0.0075, h=0.012, axis='z', segments=6, mat='brass').to(x=s * 0.008, z=0.136)
    cylinder(f'hose_{nm}', r=0.0065, h=0.03, axis='z', segments=8, mat=m).to(x=s * 0.008, z=0.156)
    torus(f'hose_clamp_{nm}', R=0.007, r=0.0015, axis='z', segments=8, ring_segments=4, mat='steel_m').to(x=s * 0.008, z=0.152)

# mixer tube + gooseneck to the nozzle tip
cylinder('mixer', r=0.0085, h=0.05, axis='z', segments=8, mat='brass').to(z=-0.125)
cylinder('mixer_nut', r=0.011, h=0.01, axis='z', segments=6, mat='brass').to(z=-0.105)
path = [(0, 0, -0.145), (0, 0, -0.185), (0, -0.01, -0.212), (0, -0.032, -0.232), (0, -0.058, -0.241)]
sweep('gooseneck', circle2d(0.006, segments=8), spline(path, n=10), mat='copper')
cylinder('tip_nut', r=0.009, h=0.01, segments=6, mat='brass').to(y=-0.06, z=-0.2415)
cylinder('tip_nozzle', r=0.0045, r2=0.0075, h=0.022, segments=8, mat='copper').to(y=-0.076, z=-0.2415)
cylinder('tip_orifice', r=0.002, h=0.002, segments=6, mat='rubber_k').to(y=-0.0875, z=-0.2415)
group('tip', 'tip_*')

export(OUT + 'torch.glb')
