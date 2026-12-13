import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _kit import *
palette(); quality(16)
material('enamel_green', color='#2f5d4a', metal=0.3, rough=0.35)
material('enamel_white', color='#f1efe6', metal=0.1, rough=0.3)

# conical enamel shade (outside green, inside white), open at the bottom
wall = [(0.25, 0.0), (0.245, 0.012), (0.2, 0.07), (0.12, 0.15), (0.07, 0.2), (0.07, 0.24), (0.0, 0.24), (0.0, 0.225),
        (0.06, 0.225), (0.06, 0.19), (0.11, 0.142), (0.19, 0.066), (0.235, 0.0)]
revolve('shade', wall, segments=16, mat='enamel_green')
revolve('shade_lining', [(0.232, 0.001), (0.188, 0.064), (0.108, 0.14), (0.058, 0.188), (0.052, 0.183), (0.104, 0.134), (0.183, 0.059), (0.224, 0.001)], segments=16, mat='enamel_white')
torus('shade_rim', R=0.245, r=0.006, segments=16, ring_segments=4, mat='steel_dark').to(y=0.006)
# socket + emissive bulb (group 'bulb')
cylinder('socket', r=0.035, h=0.06, segments=10, mat='brass').to(y=0.2)
cylinder('bulb_neck', r=0.022, h=0.03, segments=10, mat='glow_warm').to(y=0.158)
sphere('bulb_glass', r=0.055, segments=10, mat='glow_warm').to(y=0.11)
group('bulb', 'bulb_*')
# cap, cord with a few kinks, ceiling canopy
cylinder('cap', r=0.04, h=0.05, segments=8, mat='steel_dark').to(y=0.265)
sweep('cord', circle2d(0.006, segments=6), [(0, 0.29, 0), (0, 0.6, 0.0), (0.004, 0.9, 0.003), (0, 1.16, 0)], mat='rubber_k')
cylinder('strain_relief', r=0.012, h=0.04, segments=6, mat='rubber_k').to(y=0.3)
cylinder('canopy', r=0.06, r2=0.045, h=0.04, segments=10, mat='steel_dark').to(y=1.18)
for i in range(2):
    bolt(f'canopy_screw_{i}', (-0.035 + 0.07 * i, 1.2, 0), '+y', r=0.006, h=0.004)

export(OUT + 'hanging_lamp.glb')
