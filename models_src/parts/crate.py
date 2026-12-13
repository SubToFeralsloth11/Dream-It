import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_paintstencil', color='#232220', rough=0.9)
S = 0.6
box('core', (0.54, 0.54, 0.54), mat='m_wood_d')
# corner posts
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'post{sx}{sz}', (0.06, S, 0.06), bevel=0.006, bevel_segments=1, at=(sx * 0.27, 0, sz * 0.27), mat='m_wood_d')
# side slats (3 per side), with a gap between each
for k, y in enumerate((-0.19, 0.0, 0.19)):
    shade = 'm_wood' if k % 2 == 0 else 'm_wood_l'
    for sz in (-1, 1):
        box(f'slat_z{k}{sz}', (0.48, 0.17, 0.025), bevel=0.004, bevel_segments=1, at=(0, y, sz * 0.2825), mat=shade)
    for sx in (-1, 1):
        box(f'slat_x{k}{sx}', (0.025, 0.17, 0.48), bevel=0.004, bevel_segments=1, at=(sx * 0.2825, y, 0), mat=shade)
# top + bottom boards
for k, z in enumerate((-0.18, 0.0, 0.18)):
    for sy in (-1, 1):
        box(f'board{k}{sy}', (0.6, 0.025, 0.17), bevel=0.004, bevel_segments=1, at=(0, sy * 0.2875, z), mat='m_wood' if k != 1 else 'm_wood_l')
# diagonal brace on the two X sides
for sx in (-1, 1):
    box(f'brace{sx}', (0.012, 0.07, 0.62), bevel=0.003, bevel_segments=1, at=(sx * 0.3, 0, 0), mat='m_wood_d').rotate(x=45)
# nails
for k, y in enumerate((-0.19, 0.0, 0.19)):
    for sz in (-1, 1):
        for sx in (-1, 1):
            cylinder(f'nail_z{k}{sz}{sx}', r=0.006, h=0.006, axis='z', segments=6, at=(sx * 0.215, y + 0.04, sz * 0.296), mat='m_bolt')
            cylinder(f'nail_zb{k}{sz}{sx}', r=0.006, h=0.006, axis='z', segments=6, at=(sx * 0.215, y - 0.04, sz * 0.296), mat='m_bolt')
for k, z in enumerate((-0.18, 0.0, 0.18)):
    for sx in (-1, 1):
        cylinder(f'nail_t{k}{sx}', r=0.006, h=0.006, segments=6, at=(sx * 0.27, 0.3, z), mat='m_bolt')
# stencil mark on the front (+Z) and back
text('stencil', 'DREAM IT', height=0.055, depth=0.004, mat='m_paintstencil').to(x=0, y=0.0, z=0.296, anchor='back')
text('stencil_b', 'DREAM IT', height=0.055, depth=0.004, mat='m_paintstencil').rotate(y=180).to(x=0, y=0.0, z=-0.296, anchor='front')
box('arrow_up', (0.03, 0.08, 0.004), at=(0.16, 0.19, 0.296), mat='m_paintstencil')
extrude('arrow_head', [(-0.035, 0), (0.035, 0), (0, 0.04)], depth=0.004, plane='xy', mat='m_paintstencil').move(0.16, 0.23, 0.294)
merge('*', prefix='crate')
expect('*', size=(0.6, 0.6, 0.6), tol=0.03)
finish('crate')
