import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(8)
material('m_cells', color='#14275a', metal=0.4, rough=0.25)
material('m_busbar', color='#9ea7b5', metal=0.8, rough=0.3)
material('m_backsheet', color='#e6e6e2', rough=0.7)
# aluminium frame
for s in (-1, 1):
    box(f'frame_z{s}', (1.0, 0.035, 0.03), bevel=0.004, bevel_segments=1, at=(0, 0.0, s * 0.285), mat='m_alu')
    box(f'frame_x{s}', (0.03, 0.035, 0.54), bevel=0.004, bevel_segments=1, at=(s * 0.485, 0.0, 0), mat='m_alu')
box('backsheet', (0.94, 0.006, 0.54), at=(0, -0.008, 0), mat='m_backsheet')
box('cells', (0.94, 0.012, 0.54), at=(0, 0.004, 0), mat='m_cells')
# cell grid gaps (busbars) 10 x 6
for i in range(1, 10):
    box(f'grid_x{i}', (0.004, 0.0125, 0.54), at=(-0.47 + i * 0.094, 0.0045, 0), mat='m_busbar')
for j in range(1, 6):
    box(f'grid_z{j}', (0.94, 0.0125, 0.004), at=(0, 0.0045, -0.27 + j * 0.09), mat='m_busbar')
# corner brackets, junction box underneath, cable glands
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f'corner{sx}{sz}', (0.05, 0.036, 0.05), at=(sx * 0.475, 0.0, sz * 0.275), mat='m_dsteel')
box('junction', (0.12, 0.014, 0.08), bevel=0.003, bevel_segments=1, at=(0, -0.0175, 0.15), mat='m_black')
for s in (-1, 1):
    cylinder(f'gland{s}', r=0.008, h=0.02, axis='x', segments=6, at=(s * 0.07, -0.0175, 0.15), mat='m_black')
merge('*', prefix='solar')
expect('*', size=(1.0, 0.05, 0.6), tol=0.1)
finish('solar_panel')
