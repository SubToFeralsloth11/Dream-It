import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(14)
material('m_old_rubber', color='#2e2c2a', rough=0.95)
material('m_worn', color='#3b3835', rough=1.0)
material('m_dust', color='#7a6a55', rough=1.0)
make_tire('tire', 0.325, 0.2, 0.22, n=16, rows=2, lug=0.016, seg=16, mat='m_old_rubber', lug_mat='m_worn', lug_len=0.6)
# hollow inside: inner bead lip
tube('bead', r=0.21, h=0.17, thickness=0.02, axis='x', segments=16, mat='m_old_rubber')
# sidewall raised letters / ribs
for s in (-1, 1):
    r = box(f'rib{s}', (0.008, 0.03, 0.012), mat='m_worn', at=(s * 0.103, 0.26, 0))
    radial(r, 12, axis='x', name=f'rib{s}')
# dried mud patch
merge('*', prefix='tire')
select('*').rotate(z=90)
expect('*', size=(0.65, 0.22, 0.65), tol=0.02)
finish('tire')
