import sys, os, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(16)
W = 0.24
# tire body: chamfered sidewalls
tire = revolve('tire', [(0.215, -0.105), (0.285, -0.12), (0.318, -0.112), (0.332, -0.095),
                        (0.332, 0.095), (0.318, 0.112), (0.285, 0.12), (0.215, 0.105)],
               axis='x', mat='m_rubber')
# tread blocks, two staggered rows
for i, xo in enumerate((-0.052, 0.052)):
    b = box(f'tread{i}', (0.088, 0.03, 0.075), bevel=0.006, bevel_segments=1, mat='m_rubber2',
            at=(xo, 0.335, 0))
    if i:
        b.rotate(x=360 / 32, about=(0, 0, 0))
    radial(b, 16, axis='x', name=f'tread{i}')
# sidewall ring bead
# rim barrel
rim = tube('rim_barrel', r=0.222, h=0.215, thickness=0.018, axis='x', mat='m_alu')
lip = tube('rim_lip', r=0.232, h=0.02, thickness=0.03, axis='x', at=(0.1, 0, 0), mat='m_chrome')
lip2 = tube('rim_lip_in', r=0.232, h=0.02, thickness=0.03, axis='x', at=(-0.1, 0, 0), mat='m_alu')
# rim face with 5 spoke windows
face = cylinder('rim_face', r=0.21, h=0.03, axis='x', at=(0.07, 0, 0), mat='m_alu')
wins = []
for k in range(5):
    a0 = math.radians(k * 72 + 11)
    a1 = math.radians(k * 72 + 61)
    pts = []
    for j in range(5):
        a = a0 + (a1 - a0) * j / 4
        pts.append((0.185 * math.cos(a), 0.185 * math.sin(a)))
    am = (a0 + a1) / 2
    pts += [(0.085 * math.cos(a1 - 0.12), 0.085 * math.sin(a1 - 0.12)),
            (0.075 * math.cos(am), 0.075 * math.sin(am)),
            (0.085 * math.cos(a0 + 0.12), 0.085 * math.sin(a0 + 0.12))]
    w = extrude(f'win{k}', pts, depth=0.08, plane='zy')
    w.move(x=0.03)
    wins.append(w)
cut(face, *wins)
hub = cylinder('hub', r=0.07, h=0.05, axis='x', at=(0.075, 0, 0), mat='m_alu', segments=10)
cap = cylinder('center_cap', r=0.038, r2=0.03, h=0.018, axis='x', at=(0.108, 0, 0), mat='m_chrome', segments=10)
bolts_ring('lug', 5, 0.05, 0.009, 0.02, axis='x', at=(0.105, 0, 0))
# brake disc + hat behind the spokes
disc = cylinder('brake_disc', r=0.165, h=0.022, axis='x', at=(0.0, 0, 0), mat='m_dsteel')
vents = []
for k in range(12):
    v = box(f'drill{k}', (0.04, 0.012, 0.012), at=(0, 0.125, 0)).rotate(x=k * 30, about=(0, 0, 0))
    vents.append(v)
cut(disc, *vents)
hat = cylinder('disc_hat', r=0.09, h=0.07, axis='x', at=(0.035, 0, 0), mat='m_dsteel', segments=10)

merge('*', prefix='wheel')
group('spin', '*')
expect('spin', size=(0.24, 0.7, 0.7), tol=0.02)
finish('wheel_car')
