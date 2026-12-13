"""Big pedestal push button (BUILD / TEST). build(cap_color, label)."""
from _kit import *


def build(cap_color, cap_dark, word, out_id):
    palette(); quality(12)
    material('cap_main', color=cap_color, metal=0.1, rough=0.3)
    material('cap_rim', color=cap_dark, metal=0.1, rough=0.4)
    material('post_steel', color='#8c939b', metal=0.8, rough=0.4)

    # base plate + gussets
    box('base_plate', (0.6, 0.05, 0.6), bevel=0.012, bevel_segments=1, mat='steel_dark').ground()
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(f'base_bolt_{sx+1}{sz+1}', (sx * 0.24, 0.05, sz * 0.24), '+y', r=0.02, h=0.015)
    for i, ry in enumerate((0, 90, 180, 270)):
        g = wedge(f'gusset_{i}', (0.03, 0.16, 0.11), mat='post_steel').ground(0.05)
        g.to(z=0.145).rotate(y=ry, about=(0, 0, 0))
    # post with hazard stripes
    P = 0.18
    box('post', (P, 1.0, P), bevel=0.012, bevel_segments=1, mat='post_steel').to(y=0.55)
    for band, (yc, h) in enumerate(((0.3, 0.42), (0.86, 0.16))):
        for i, ry in enumerate((0, 90, 180, 270)):
            b, s = hazard(f'haz_{band}_{i}', P - 0.02, h, t=0.004, stripe=0.045)
            for p in (b, s):
                p.move(0, yc, P / 2 + 0.002).rotate(y=ry, about=(0, 0, 0))
    # back cable conduit
    box('conduit', (0.05, 0.9, 0.03), bevel=0.006, bevel_segments=1, mat='steel_dark').to(y=0.5, z=-P / 2 - 0.015)
    for k in range(3):
        box(f'conduit_clip_{k}', (0.07, 0.02, 0.035), mat='bolt').to(y=0.2 + k * 0.3, z=-P / 2 - 0.0175)

    # square top housing
    box('housing', (0.42, 0.15, 0.42), bevel=0.02, bevel_segments=1, mat='steel_dark').to(y=1.07)
    box('housing_trim', (0.43, 0.02, 0.43), bevel=0.006, bevel_segments=1, mat='haz_y').to(y=1.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(f'top_bolt_{sx+1}{sz+1}', (sx * 0.17, 1.145, sz * 0.17), '+y', r=0.014, h=0.01)
    cylinder('collar', r=0.17, h=0.03, segments=12, mat='haz_k').to(y=1.16)
    cylinder('collar_ring', r=0.18, r2=0.17, h=0.012, segments=12, mat='haz_y').to(y=1.151)

    # BUILD/TEST plate on the +Z face of the housing
    label('label_text', word, 0.055, (0, 1.07, 0.21 + 0.008), depth=0.008, mat='haz_k', plate=(0.34, 0.1, 0.008), plate_mat='label_w')
    for sx in (-1, 1):
        bolt(f'plate_bolt_{sx+1}', (sx * 0.155, 1.07, 0.218), '+z', r=0.008, h=0.005)

    # mushroom cap (group 'cap')
    cylinder('cap_stem', r=0.08, h=0.03, segments=12, mat='cap_rim').to(y=1.19)
    cylinder('cap_skirt', r=0.2, r2=0.21, h=0.03, segments=12, mat='cap_rim').to(y=1.215)
    dome = sphere('cap_dome', size=(0.42, 0.1, 0.42), segments=12, mat='cap_main').to(y=1.23)
    trim(dome, 'y', 1.23, keep='above')
    group('cap', 'cap_*')

    expect('post', size=(None, 1.0, None))
    export(OUT + out_id + '.glb')
