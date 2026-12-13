from modelz import *
ground_plane(False)
quality(12)
FONT = '/Users/lastminuteplays/Code/Dream It/game/assets/fonts/ChakraPetch-Bold.ttf'
material('white', color='#f4f7fb', rough=0.35)
material('cyan', color='#58dcff', rough=0.3, emissive='#2fb8ff')
material('amber', color='#ffc94a', rough=0.3, emissive='#ff9a1a')
material('steel', color='#7d8894', metal=0.85, rough=0.35)
material('dark', color='#1a2533', rough=0.6)

# hex-nut emblem with a glowing 4-point spark
nut = extrude('nut', ngon2d(0.55, 6, rot=0), depth=0.16, holes=[circle2d(0.3, segments=12)], scale_top=0.9, mat='steel')
nut.to(x=-1.55, y=0, z=0, anchor='center')
ring = extrude('nut_ring', ngon2d(0.62, 6, rot=0), depth=0.08, holes=[ngon2d(0.56, 6, rot=0)], mat='cyan')
ring.to(x=-1.55, y=0, z=-0.02, anchor='center')
spark = extrude('spark', star2d(0.36, 0.09, points=4), depth=0.14, scale_top=0.6, mat='amber')
spark.to(x=-1.55, y=0, z=0.05, anchor='center')

dream = text('dream', 'DREAM', height=0.62, depth=0.18, font=FONT, mat='white')
dream.to(x=-0.95, anchor='left').to(y=0.02, z=0, anchor='center')
it = text('it', 'IT', height=0.62, depth=0.18, font=FONT, mat='amber')
it.snap('left', to=dream, at='right', offset=(0.16, 0, 0), axes='x').to(y=0.02, anchor='center')
bar = box('bar', (3.74, 0.05, 0.06), bevel=0.012, bevel_segments=1, mat='cyan')
bar.to(x=0.92, y=dream.min[1] - 0.12, z=0.03)
back = extrude('plate', [(-2.25, -0.62), (2.8, -0.62), (3.0, -0.42), (3.0, 0.62), (-2.05, 0.62), (-2.25, 0.42)], depth=0.06, mat='dark')
back.to(x=0.33, y=0.0, z=-0.11, anchor='center')
expect('dream', size=(None, 0.62, None), tol=0.05)
export('/Users/lastminuteplays/Code/Dream It/game/assets/models/logo.glb')
