import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(10)
material('m_shell', color='#27292e', rough=0.55)
material('m_cush', color='#5d626d', rough=0.95)
material('m_belt', color='#d23a2a', rough=0.8)
# --- rails base ---
for s in (-1, 1):
    box(f'rail{s}', (0.035, 0.03, 0.56), bevel=0.005, bevel_segments=1, at=(s * 0.17, 0.015, 0), mat='m_dsteel')
    box(f'slider{s}', (0.03, 0.03, 0.42), bevel=0.004, bevel_segments=1, at=(s * 0.17, 0.045, 0.0), mat='m_steel')
    for zz in (-0.24, 0.24):
        box(f'rail_foot{s}{zz}', (0.07, 0.008, 0.05), at=(s * 0.17, 0.004, zz), mat='m_dsteel')
        cylinder(f'rail_bolt{s}{zz}', r=0.008, h=0.01, segments=6, at=(s * 0.17 + 0.025, 0.012, zz), mat='m_bolt')
box('lever', (0.25, 0.015, 0.02), bevel=0.005, bevel_segments=1, at=(0, 0.05, -0.23), mat='m_steel')
box('cross', (0.36, 0.025, 0.04), at=(0, 0.07, 0.15), mat='m_dsteel')
# --- seat pan ---
box('pan_shell', (0.46, 0.05, 0.5), bevel=0.012, bevel_segments=1, at=(0, 0.085, -0.02), mat='m_shell')
box('pan_cushion', (0.32, 0.05, 0.44), bevel=0.015, bevel_segments=1, at=(0, 0.13, -0.03), mat='m_cush')
for s in (-1, 1):
    b = box(f'pan_bolster{s}', (0.07, 0.11, 0.48), bevel=0.02, bevel_segments=1, at=(s * 0.195, 0.14, -0.02), mat='m_shell')
    b.rotate(z=-s * 8)
    box(f'pan_pad{s}', (0.04, 0.09, 0.42), bevel=0.012, bevel_segments=1, at=(s * 0.16, 0.15, -0.03), mat='m_cush').rotate(z=-s * 12)
box('pan_seam', (0.33, 0.004, 0.006), at=(0, 0.156, -0.12), mat='m_shell')
box('pan_seam2', (0.33, 0.004, 0.006), at=(0, 0.156, 0.08), mat='m_shell')
# --- backrest (built upright, then tilted) ---
y0 = 0.11
prof = [(-0.235, 0), (0.235, 0), (0.25, 0.46), (0.2, 0.56), (0.13, 0.6), (0.13, 0.82), (0.1, 0.84),
        (-0.1, 0.84), (-0.13, 0.82), (-0.13, 0.6), (-0.2, 0.56), (-0.25, 0.46)]
back = extrude('back_shell', prof, depth=0.06, plane='xy', mat='m_shell').move(0, y0, 0.19)
slots = [box(f'slot{s}', (0.06, 0.025, 0.2), at=(s * 0.07, y0 + 0.64, 0.2)) for s in (-1, 1)]
cut(back, *slots)
box('back_cushion', (0.3, 0.5, 0.04), bevel=0.012, bevel_segments=1, at=(0, y0 + 0.31, 0.175), mat='m_cush')
box('back_head_pad', (0.2, 0.13, 0.035), bevel=0.01, bevel_segments=1, at=(0, y0 + 0.75, 0.18), mat='m_cush')
for s in (-1, 1):
    bb = box(f'back_bolster{s}', (0.07, 0.48, 0.12), bevel=0.02, bevel_segments=1, at=(s * 0.205, y0 + 0.27, 0.16), mat='m_shell')
    bb.rotate(y=s * 15)
    box(f'back_wing{s}', (0.05, 0.1, 0.1), bevel=0.012, bevel_segments=1, at=(s * 0.11, y0 + 0.75, 0.16), mat='m_shell').rotate(y=s * 20)
    # shoulder belt: from the slot over the cushion down to the buckle
    sweep(f'back_belt{s}', rect2d(0.006, 0.045),
          [(s * 0.07, y0 + 0.66, 0.205), (s * 0.07, y0 + 0.62, 0.15), (s * 0.06, y0 + 0.3, 0.148), (s * 0.03, y0 + 0.08, 0.1)],
          mat='m_belt')
    box(f'back_adjuster{s}', (0.055, 0.03, 0.012), at=(s * 0.065, y0 + 0.4, 0.145), mat='m_chrome')
box('back_logo', (0.12, 0.04, 0.004), at=(0, y0 + 0.5, 0.252), mat='m_belt')
select('back_*').rotate(x=8, about=(0, y0, 0.19))
# lap belts and buckle
for s in (-1, 1):
    sweep(f'lap_belt{s}', rect2d(0.006, 0.045),
          [(s * 0.2, 0.19, 0.12), (s * 0.15, 0.165, 0.06), (s * 0.04, 0.162, 0.0)], mat='m_belt')
sweep('crotch_belt', rect2d(0.006, 0.045), [(0, 0.157, -0.19), (0, 0.162, -0.08), (0, 0.162, -0.01)], mat='m_belt')
cylinder('buckle', r=0.04, h=0.016, segments=10, at=(0, 0.168, 0.0), mat='m_chrome')
cylinder('buckle_btn', r=0.022, h=0.008, segments=10, at=(0, 0.178, 0.0), mat='m_belt')
merge('*', prefix='seat')
expect('*', size=(0.55, 0.95, 0.6), tol=0.06)
finish('driver_seat')
