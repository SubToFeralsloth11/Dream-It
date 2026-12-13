import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(10)
# two trumpets, bells at -Z, one shorter
for i, (x, z0, L) in enumerate(((-0.09, 0.175, 0.35), (0.09, 0.175, 0.28))):
    zb = z0 - L
    revolve(f'trumpet{i}', [(0.0, z0), (0.016, z0), (0.016, z0 - 0.06), (0.02, z0 - L * 0.5), (0.03, zb + 0.06),
                            (0.05, zb + 0.015), (0.056, zb), (0.05, zb), (0.0, zb + 0.03)], axis='z', segments=10, mat='m_chrome')
    torus(f'bell_rim{i}', R=0.053, r=0.004, axis='z', segments=10, ring_segments=4, at=(x * 0, 0, zb + 0.002), mat='m_chrome')
    for n in (f'trumpet{i}', f'bell_rim{i}'):
        get(n).move(x, 0.015, 0)
# valve block + bracket
box('valve', (0.22, 0.05, 0.06), bevel=0.008, bevel_segments=1, at=(0, 0.015, 0.14), mat='m_dsteel')
cylinder('air_in', r=0.01, h=0.03, axis='z', segments=6, at=(0, 0.015, 0.175), mat='m_bolt')
for i, z in enumerate((-0.03, 0.08)):
    box(f'strap{i}', (0.26, 0.012, 0.02), at=(0, -0.012, z), mat='m_dsteel')
box('bracket', (0.16, 0.012, 0.2), bevel=0.003, bevel_segments=1, at=(0, -0.05, 0.05), mat='m_black')
for i, z in enumerate((-0.03, 0.08)):
    box(f'riser{i}', (0.02, 0.04, 0.02), at=(0, -0.03, z), mat='m_black')
for s in (-1, 1):
    cylinder(f'bracket_bolt{s}', r=0.008, h=0.008, segments=6, at=(s * 0.06, -0.04, 0.12), mat='m_bolt')
merge('*', prefix='horn')
expect('*', size=(0.3, 0.15, 0.35), tol=0.03)
finish('horn')
