import sys, math
sys.path.insert(0, '/Users/lastminuteplays/Code/Dream It/game/models_src/parts')
from _lib import *

setup(12)
material('m_latex', color='#e23a52', metal=0.0, rough=0.25)
# teardrop body: revolve a faceted profile
prof = [(0.0, 0.0), (0.05, 0.02), (0.16, 0.1), (0.3, 0.24), (0.38, 0.38), (0.4, 0.52), (0.38, 0.66), (0.3, 0.79),
        (0.18, 0.87), (0.0, 0.9)]
revolve('body', prof, segments=12, mat='m_latex')
revolve('knot', [(0.0, -0.06), (0.03, -0.05), (0.035, -0.03), (0.02, -0.01), (0.04, 0.01), (0.0, 0.03)], segments=8, mat='m_latex')
# short tether + clip
sweep('tether', circle2d(0.004, 5), [(0, -0.05, 0), (0.01, -0.12, 0.005), (-0.005, -0.2, 0), (0, -0.28, 0)], mat='m_white')
box('clip_plate', (0.05, 0.05, 0.016), bevel=0.006, bevel_segments=1, at=(0, -0.29, 0), mat='m_steel')
torus('clip_ring', R=0.022, r=0.006, axis='z', segments=8, ring_segments=4, at=(0, -0.335, 0), mat='m_chrome')
cylinder('clip_screw', r=0.008, h=0.024, axis='z', segments=6, at=(0, -0.29, 0), mat='m_bolt')
merge('*', prefix='balloon')
expect('*', size=(0.8, 1.25, 0.8), tol=0.03)
finish('balloon')
