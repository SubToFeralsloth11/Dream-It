import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(16)
material('m_nacelle', color='#d9dbdf', metal=0.35, rough=0.4)
material('m_fan', color='#30343a', metal=0.7, rough=0.35)
material('m_hot', color='#6b5a4c', metal=0.7, rough=0.5)
# nacelle: hollow intake at -Z, solid core with a recessed fan face, recessed exhaust at +Z
revolve('nacelle', [(0.245, -0.75), (0.272, -0.75), (0.293, -0.725), (0.3, -0.68), (0.3, -0.2), (0.285, 0.25),
                    (0.25, 0.48), (0.215, 0.6), (0.19, 0.6), (0.19, 0.48), (0.0, 0.48), (0.0, -0.56),
                    (0.245, -0.56)], axis='z', mat='m_nacelle')
torus('lip', R=0.26, r=0.016, axis='z', ring_segments=6, at=(0, 0, -0.745), mat='m_chrome')
# panel seams + rivet rings
for i, (z, r) in enumerate(((-0.45, 0.301), (-0.05, 0.296), (0.3, 0.278))):
    tube(f'seam{i}', r=r + 0.002, h=0.012, thickness=0.006, axis='z', at=(0, 0, z), mat='m_dsteel')
    rv = cylinder(f'rivet{i}', r=0.006, h=0.008, axis='y', segments=6, at=(0, r + 0.001, z + 0.025), mat='m_bolt')
    radial(rv, 20, axis='z', name=f'rivet{i}')
sm = box('long_seam', (0.008, 0.006, 0.38), at=(0, 0.3, -0.25), mat='m_dsteel')
radial(sm, 4, axis='z', name='long_seam')
box('pylon_pad', (0.12, 0.012, 0.5), bevel=0.004, bevel_segments=1, at=(0, 0.297, -0.15), mat='m_dsteel')
for k in range(4):
    cylinder(f'pad_bolt{k}', r=0.009, h=0.01, segments=6, at=(0.04 * (1 if k % 2 else -1), 0.305, -0.35 + 0.13 * (k // 2) * 3), mat='m_bolt')
# warning chevron decal near intake
extrude('decal', [(-0.05, 0), (0.05, 0), (0, 0.07)], depth=0.004, plane='xz', mat='m_red').move(0, 0.299, -0.62)
box('decal2', (0.12, 0.004, 0.02), at=(-0.21, 0.21, -0.62), mat='m_red').rotate(z=45, about=(-0.21, 0.21, -0.62))
# fan: spinner + 18 pitched blades inside the intake
revolve('fan_spinner', [(0.0, -0.71), (0.03, -0.69), (0.06, -0.64), (0.075, -0.585), (0.075, -0.565), (0.0, -0.565)],
        axis='z', mat='m_fan')
fb = make_blade('fan_blade', 0.06, 0.18, 0.05, 0.065, 0.06, 0.008, pitch=35, twist_deg=-15, mat='m_fan', z=-0.6)
radial(fb, 18, axis='z', name='fan_blade')
merge('fan_*', prefix='fan')
group('spin', 'fan_*')
# exhaust: inner glow + cone
torus('exhaust_glow', R=0.181, r=0.01, axis='z', ring_segments=6, at=(0, 0, 0.5), mat='m_glow_orange')
revolve('exhaust_cone', [(0.0, 0.48), (0.13, 0.48), (0.12, 0.56), (0.08, 0.66), (0.03, 0.73), (0.0, 0.75)],
        axis='z', mat='m_hot')
tube('nozzle_ring', r=0.215, h=0.03, thickness=0.03, axis='z', at=(0, 0, 0.59), mat='m_hot')
merge('nacelle', 'lip', 'seam*', 'rivet*', 'long_seam*', 'pylon_pad', 'pad_bolt*', 'decal*', 'exhaust_*', 'nozzle_ring', prefix='body')
expect('*', size=(0.6, 0.6, 1.5), tol=0.03)
finish('jet_engine')
