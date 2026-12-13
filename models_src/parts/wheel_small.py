import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
make_tire('tire', 0.2, 0.125, 0.12, n=11, rows=2, lug=0.018, seg=12, lug_len=0.5)
# pressed steel rim: barrel + dished disc with round holes
tube('rim_barrel', r=0.13, h=0.11, thickness=0.012, axis='x', segments=14, mat='m_yellow')
tube('rim_lip_o', r=0.136, h=0.012, thickness=0.02, axis='x', segments=14, at=(0.05, 0, 0), mat='m_yellow')
tube('rim_lip_i', r=0.136, h=0.012, thickness=0.02, axis='x', segments=14, at=(-0.05, 0, 0), mat='m_yellow')
disc = revolve('rim_disc', [(0.0, -0.01), (0.122, -0.01), (0.122, 0.006), (0.09, 0.02), (0.05, 0.026),
                            (0.0, 0.026)], axis='x', segments=14, mat='m_yellow')
holes = [cylinder(f'h{k}', r=0.018, h=0.1, axis='x', segments=8, at=(0, 0.088, 0)).rotate(x=k * 72 + 36, about=(0, 0, 0))
         for k in range(5)]
cut(disc, *holes)
cylinder('hub', r=0.04, h=0.03, axis='x', segments=10, at=(0.035, 0, 0), mat='m_dsteel')
cylinder('axle_cap', r=0.022, r2=0.016, h=0.012, axis='x', segments=8, at=(0.055, 0, 0), mat='m_chrome')
bolts_ring('bolt', 5, 0.058, 0.008, 0.016, axis='x', at=(0.032, 0, 0))
cylinder('hub_in', r=0.035, h=0.03, axis='x', segments=10, at=(-0.02, 0, 0), mat='m_dsteel')
merge('*', prefix='wheel')
group('spin', '*')
expect('spin', size=(0.12, 0.4, 0.4), tol=0.01)
finish('wheel_small')
