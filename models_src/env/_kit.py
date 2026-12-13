"""Shared helpers for Dream It tool/env models (palette, bolts, hazard stripes, text plates)."""
import math
from modelz import *

OUT = '/Users/lastminuteplays/Code/Dream It/game/assets/models/'


def palette():
    material('steel_m', color='#9aa1a8', metal=0.85, rough=0.35)
    material('steel_dark', color='#4b5058', metal=0.8, rough=0.45)
    material('gunmetal', color='#33373d', metal=0.7, rough=0.5)
    material('chrome_m', color='#d8dde2', metal=1.0, rough=0.12)
    material('bolt', color='#7c8189', metal=0.9, rough=0.3)
    material('rubber_k', color='#1b1c1f', metal=0.0, rough=0.9)
    material('plastic_k', color='#24262a', metal=0.0, rough=0.55)
    material('plastic_g', color='#5d636b', metal=0.0, rough=0.5)
    material('yellow_p', color='#f0b319', metal=0.15, rough=0.45)
    material('haz_y', color='#f5c21b', metal=0.0, rough=0.5)
    material('haz_k', color='#17181b', metal=0.0, rough=0.6)
    material('red_p', color='#c8231d', metal=0.2, rough=0.4)
    material('green_p', color='#2bb34a', metal=0.1, rough=0.4)
    material('blue_p', color='#2366d1', metal=0.1, rough=0.4)
    material('orange_p', color='#f07a1e', metal=0.15, rough=0.45)
    material('bluegrey', color='#3d4b5c', metal=0.5, rough=0.45)
    material('white_p', color='#e9e6df', metal=0.0, rough=0.5)
    material('wood_h', color='#b07440', metal=0.0, rough=0.7)
    material('wood_dk', color='#7a4b26', metal=0.0, rough=0.75)
    material('wood_lt', color='#d1a66d', metal=0.0, rough=0.7)
    material('cardboard', color='#b98d58', metal=0.0, rough=0.9)
    material('label_w', color='#f2efe6', metal=0.0, rough=0.6)
    material('screen_k', color='#0b1418', metal=0.0, rough=0.15)
    material('glass_c', color='#a9d8e8', metal=0.0, rough=0.05, opacity=0.35)
    material('glow_cyan', color='#5cf2ff', emissive='#38e8ff')
    material('glow_orange', color='#ffa040', emissive='#ff7a1a')
    material('glow_warm', color='#fff2c8', emissive='#ffe6a8')
    material('glow_red', color='#ff5040', emissive='#ff2a1a')
    material('glow_green', color='#60ff80', emissive='#30ff60')
    material('coal_glow', color='#ff6a10', emissive='#ff4a00')
    material('coal_dark', color='#2a1a14', metal=0.0, rough=0.9)


def bolt(name, surf, normal='+z', r=0.006, h=0.004, mat='bolt', seg=6):
    """Hex bolt head sitting on a surface point, sticking out along normal ('+z','-x',...)."""
    sgn = -1.0 if normal[0] == '-' else 1.0
    ax = normal[-1]
    c = list(surf)
    c['xyz'.index(ax)] += sgn * h / 2
    return cylinder(name, r=r, h=h, axis=ax, segments=seg, at=tuple(c), mat=mat)


def bolt_ring(prefix, center, R, n, axis='y', side=1.0, r=0.008, h=0.006, mat='bolt', phase=0.0):
    """n bolts on a circle radius R around axis through center, heads pointing +axis*side."""
    out = []
    for i in range(n):
        a = math.radians(phase + 360.0 * i / n)
        u, v = R * math.cos(a), R * math.sin(a)
        x, y, z = center
        if axis == 'y':
            p = (x + u, y + side * h / 2, z + v)
        elif axis == 'z':
            p = (x + u, y + v, z + side * h / 2)
        else:
            p = (x + side * h / 2, y + u, z + v)
        out.append(cylinder(f'{prefix}_{i}', r=r, h=h, axis=axis, segments=6, at=p, mat=mat))
    return out


def hazard(name, w, h, t=0.004, stripe=None, mat_a='haz_y', mat_b='haz_k'):
    """Flat hazard-stripe plate w*h*t centered on origin, facing +Z. Returns (base, stripes) parts."""
    stripe = stripe or min(w, h) * 0.5
    base = box(name, (w, h, t), mat=mat_b)
    x0 = -w / 2 - h
    i = 0
    tools = []
    while x0 + i * 2 * stripe < w / 2 + h:
        xs = x0 + i * 2 * stripe
        prof = [(xs, -h / 2), (xs + stripe, -h / 2), (xs + stripe + h, h / 2), (xs + h, h / 2)]
        tools.append(extrude(f'{name}_s{i}', prof, depth=t + 0.002, plane='xy', at=None, mat=mat_a)
                     .move(z=-(t + 0.002) / 2))
        i += 1
    s = tools[0]
    if len(tools) > 1:
        join(s, *tools[1:])
    clip = box(f'{name}_clip', (w, h, t + 0.002))
    intersect(s, clip)
    s.rename(f'{name}_y')
    return base, s


def place(parts, rot=None, at=(0, 0, 0)):
    """Rotate a list of parts (built around origin) as one unit about origin, then move by at."""
    for p in parts:
        if rot:
            p.rotate(*rot, about=(0, 0, 0))
        p.move(*at)
    return parts


def label(name, s, height, at, depth=0.004, mat='haz_k', plate=None, plate_mat='label_w', pad=0.3):
    """Extruded text facing +Z centered at `at` (center of the plate front if plate)."""
    t = text(name, s, height=height, depth=depth, mat=mat)
    t.to(x=at[0], y=at[1], z=at[2], anchor='back')
    t.to(x=at[0], y=at[1], anchor='center')
    out = [t]
    if plate:
        pw, ph, pt = plate
        p = box(name + '_plate', (pw, ph, pt), bevel=min(pw, ph) * 0.06, bevel_segments=1, mat=plate_mat)
        p.to(x=at[0], y=at[1], z=at[2], anchor='front')
        out.append(p)
    return out


def rock_hull(name, center, radii, n=14, seed=1, mat='default', squash_bottom=True):
    """Chunky faceted rock: convex hull of jittered points on an ellipsoid."""
    import random as _r
    rng = _r.Random(seed)
    pts = []
    for i in range(n):
        u = rng.uniform(-1, 1)
        a = rng.uniform(0, 2 * math.pi)
        s = math.sqrt(1 - u * u)
        k = rng.uniform(0.75, 1.0)
        x, y, z = s * math.cos(a) * k, u * k, s * math.sin(a) * k
        if squash_bottom and y < -0.3:
            y = -0.3 - (y + 0.3) * 0.15
        pts.append((center[0] + x * radii[0], center[1] + y * radii[1], center[2] + z * radii[2]))
    return hull(name, *pts, mat=mat)
