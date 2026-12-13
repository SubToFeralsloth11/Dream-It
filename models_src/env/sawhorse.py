import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(8)
material('pine_h', color='#d6b27a', metal=0.0, rough=0.75)
material('pine_dk', color='#b58e55', metal=0.0, rough=0.8)

H = 0.75
box('beam', (1.0, 0.09, 0.09), bevel=0.006, bevel_segments=1, mat='pine_h').to(y=H - 0.045)
box('beam_saw_cut_a', (0.004, 0.02, 0.092), mat='wood_dk').to(x=-0.2, y=H - 0.01)
box('beam_saw_cut_b', (0.004, 0.015, 0.092), mat='wood_dk').to(x=0.13, y=H - 0.008)
# splayed legs
LL = 0.72
for sx, nx in ((-1, 'l'), (1, 'r')):
    for sz, nz in ((-1, 'b'), (1, 'f')):
        leg = box(f'leg_{nx}{nz}', (0.07, LL, 0.038), bevel=0.004, bevel_segments=1, mat='pine_dk')
        leg.rotate(x=-sz * 15, z=sx * 4)
        leg.to(x=sx * 0.42, z=sz * 0.155).ground()
    # end brace (A cross piece) + metal bracket at the top joint
    box(f'end_brace_{nx}', (0.03, 0.08, 0.34), mat='pine_h').to(x=sx * 0.4 + sx * 0.025, y=0.28)
    box(f'bracket_{nx}', (0.1, 0.11, 0.2), mat='steel_dark').to(x=sx * 0.4, y=H - 0.1)
    for sz in (-1, 1):
        bolt(f'bracket_bolt_{nx}{sz+1}', (sx * 0.4, H - 0.1, sz * 0.1), '+z' if sz > 0 else '-z', r=0.01, h=0.006)
# long stretcher between the leg pairs
for sz, nz in ((-1, 'b'), (1, 'f')):
    box(f'stretcher_{nz}', (0.78, 0.07, 0.025), mat='pine_h').to(y=0.32, z=sz * 0.13)
# pencil + offcut on top
cylinder('pencil', r=0.005, h=0.12, axis='x', segments=6, mat='haz_y').to(x=0.3, y=H + 0.005, z=0.02)

export(OUT + 'sawhorse.glb')
