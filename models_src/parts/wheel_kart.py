import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(14)
# slick tire: wide, low profile, no tread blocks, two shallow grooves
make_tire('tire', 0.16, 0.105, 0.2, rows=0, lug=0.0, seg=16)
# colored rim: wide barrel + 6 spokes + hub
tube('rim_barrel', r=0.11, h=0.19, thickness=0.01, axis='x', segments=16, mat='m_blue')
tube('rim_lip_o', r=0.109, h=0.014, thickness=0.012, axis='x', segments=16, at=(0.088, 0, 0), mat='m_blue')
tube('rim_lip_i', r=0.109, h=0.014, thickness=0.012, axis='x', segments=16, at=(-0.088, 0, 0), mat='m_blue')
sp = box('spoke', (0.022, 0.075, 0.022), bevel=0.005, bevel_segments=1, at=(0.06, 0.065, 0), mat='m_blue')
radial(sp, 6, axis='x', name='spoke')
cylinder('hub', r=0.038, h=0.07, axis='x', segments=12, at=(0.045, 0, 0), mat='m_blue')
cylinder('hub_nut', r=0.022, h=0.03, axis='x', segments=6, at=(0.09, 0, 0), mat='m_chrome')
bolts_ring('bolt', 3, 0.028, 0.006, 0.012, axis='x', at=(0.082, 0, 0))
tube('bead_ring', r=0.1, h=0.012, thickness=0.01, axis='x', segments=16, at=(0.06, 0, 0), mat='m_blue')
merge('*', prefix='wheel')
group('spin', '*')
expect('spin', size=(0.2, 0.32, 0.32), tol=0.01)
finish('wheel_kart')
