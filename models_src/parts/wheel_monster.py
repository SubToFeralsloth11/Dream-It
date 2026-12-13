import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(16)
make_tire('tire', 0.6, 0.33, 0.5, n=14, rows=2, lug=0.07, seg=16, chev=22, lug_len=0.45)
# shoulder lugs on the sidewalls
for s in (-1, 1):
    b = box(f'shoulder{s}', (0.05, 0.09, 0.1), bevel=0.012, bevel_segments=1, mat='m_rubber2',
            at=(s * 0.222, 0.49, 0)).rotate(x=180 / 14 if s > 0 else 0, about=(0, 0, 0))
    radial(b, 14, axis='x', name=f'shoulder{s}')
# deep dish rim: outer flange, dish cone, centre plate
rim = revolve('rim', [(0.345, -0.24), (0.36, -0.24), (0.36, -0.215), (0.335, -0.2), (0.335, 0.2),
                      (0.36, 0.215), (0.36, 0.232), (0.345, 0.232), (0.31, 0.22), (0.31, -0.2)],
              axis='x', segments=16, mat='m_chrome')
plate = cylinder('rim_plate', r=0.315, h=0.03, axis='x', segments=16, at=(-0.08, 0, 0), mat='m_red')
holes = [cylinder(f'h{k}', r=0.05, h=0.1, axis='x', segments=8, at=(-0.08, 0.21, 0)).rotate(x=k * 45, about=(0, 0, 0))
         for k in range(8)]
cut(plate, *holes)
bolts_ring('rim_bolt', 16, 0.33, 0.012, 0.03, axis='x', at=(0.232, 0, 0))
cylinder('hub', r=0.12, h=0.1, axis='x', segments=12, at=(-0.03, 0, 0), mat='m_dsteel')
cylinder('hub_cap', r=0.08, r2=0.05, h=0.06, axis='x', segments=12, at=(0.05, 0, 0), mat='m_chrome')
bolts_ring('lug_nut', 8, 0.095, 0.014, 0.04, axis='x', at=(0.025, 0, 0))
merge('*', prefix='wheel')
group('spin', '*')
expect('spin', size=(0.5, 1.2, 1.2), tol=0.02)
finish('wheel_monster')
