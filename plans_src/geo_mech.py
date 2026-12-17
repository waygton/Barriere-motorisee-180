"""Géométrie du mécanisme (mm, origine = centre du pignon ③, x vers le vérin, y vers le haut).
Contours de la platine et du carter = courroie de cercles (arcs + tangentes), comme la chaîne."""
import math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union

P = 12.7
def rp(n): return P / 2 / math.sin(math.pi / n)

# pignons: nom, dents, centre, sens d'enroulement de la chaîne, rayon extérieur Kramp
SP = [dict(k='1', n=15, c=(0, 160), d=1, ro=33.7),
      dict(k='3', n=12, c=(0, 0), d=1, ro=27.7),
      dict(k='4', n=12, c=(184, 0), d=1, ro=27.7),
      dict(k='2', n=9, c=(10, 65), d=-1, ro=21.7)]
for s in SP: s['r'] = rp(s['n'])

PINS = [(30, 20), (120, 10), (190, -84), (290, -84), (-10, 110)]
YROD = -56

def belt(C, step=0.02):
    """C: liste de dict(c, r, d). Retourne (points, segments) ; segments = arcs et droites."""
    n = len(C); tan = []
    for i in range(n):
        A, B = C[i], C[(i + 1) % n]
        Dx, Dy = B['c'][0] - A['c'][0], B['c'][1] - A['c'][1]
        L = math.hypot(Dx, Dy); phi = math.atan2(Dy, Dx)
        k = B['r'] * B['d'] - A['r'] * A['d']
        best = None
        for sg in (1, -1):
            al = phi + sg * math.acos(k / L); w = (math.cos(al), math.sin(al)); u = (w[1], -w[0])
            if u[0] * Dx + u[1] * Dy > 0: best = w
        nA = (-A['d'] * best[0], -A['d'] * best[1]); nB = (-B['d'] * best[0], -B['d'] * best[1])
        tan.append((math.atan2(nA[1], nA[0]), math.atan2(nB[1], nB[0])))
    pts, segs = [], []
    for i in range(n):
        S = C[i]; aIn = tan[(i - 1) % n][1]; aOut = tan[i][0]
        sw = ((aOut - aIn) * S['d']) % (2 * math.pi)
        p0 = (S['c'][0] + S['r'] * math.cos(aIn), S['c'][1] + S['r'] * math.sin(aIn))
        p1 = (S['c'][0] + S['r'] * math.cos(aOut), S['c'][1] + S['r'] * math.sin(aOut))
        segs.append(dict(t='arc', c=S['c'], r=S['r'], a0=aIn, sweep=sw * S['d'], p0=p0, p1=p1, name=S.get('name', '')))
        m = max(4, int(math.ceil(sw / step)))
        for j in range(m + 1):
            a = aIn + S['d'] * sw * j / m
            pts.append((S['c'][0] + S['r'] * math.cos(a), S['c'][1] + S['r'] * math.sin(a)))
        B = C[(i + 1) % n]; q = (B['c'][0] + B['r'] * math.cos(tan[i][1]), B['c'][1] + B['r'] * math.sin(tan[i][1]))
        segs.append(dict(t='line', p0=p1, p1=q))
    return pts, segs

chain_pts, _ = belt([dict(c=s['c'], r=s['r'], d=s['d']) for s in SP])
CHAIN_LINE = LineString(chain_pts + [chain_pts[0]])
CHAIN_FILL = Polygon(chain_pts)

def parts(with_pins=True):
    g = [CHAIN_LINE.buffer(5.15), CHAIN_FILL]
    g += [Point(s['c']).buffer(s['ro']) for s in SP]
    g += [box(160, -72, 300, -38.5),                       # corps du vérin + étiquette
          box(225, -93, 255, -67),                          # boîte moteur
          box(302, -77, 318, -35),                          # chape arrière + axe
          LineString([(120, YROD), (160, YROD)]).buffer(11),  # tube du vérin
          LineString([(40, YROD), (160, YROD)]).buffer(5),    # tige (course complète)
          box(36, YROD, 140, -24.5), box(30, -30.5, 146, -18.5)]  # biellette + attache (course complète)
    if with_pins: g += [Point(p).buffer(5) for p in PINS]
    return unary_union(g)

def C(x, y, r, d=1, name=''): return dict(c=(x, y), r=r, d=d, name=name)

# ---------- PLATINE 6 mm : 20 mm autour de tout ----------
PLATINE = [C(0, 160, 56, 1, 'R56 autour du pignon ①'),
           C(0, 0, 50, 1, 'R50 autour du pignon ③'),
           C(36, -61, 20, 1, 'R20'),
           C(170, -93, 20, 1, 'R20'),
           C(318, -93, 20, 1, 'R20'),
           C(318, -35, 20, 1, 'R20'),
           C(184, 0, 50, 1, 'R50 autour du pignon ④'),
           C(92, 92, 30, -1, 'R30 congé intérieur')]

# ---------- CARTER : jeu 5 mm + tôle 1,5 mm ----------
CARTER = [C(0, 160, 43, 1, 'R43'),
          C(0, 0, 37, 1, 'R37'),
          C(44, -54, 18, 1, 'R18'),
          C(175, -84, 16, 1, 'R16'),
          C(314, -84, 16, 1, 'R16'),
          C(312, -41, 16, 1, 'R16'),
          C(184, 0, 37, 1, 'R37'),
          C(72, 73, 20, -1, 'R20 congé intérieur')]

if __name__ == '__main__':
    import sys
    allp = parts(); nopin = parts(False)
    for nm, Cs, need in (('platine', PLATINE, 20), ('carter', CARTER, 6.5)):
        pts, segs = belt(Cs); poly = Polygon(pts)
        print(nm, 'valid', poly.is_valid, 'bounds', [round(v, 1) for v in poly.bounds])
        # marge minimale entre les pièces et le bord
        ring = poly.exterior
        inside = poly.contains(nopin)
        mind = ring.distance(nopin)
        from shapely.ops import nearest_points
        a, b = nearest_points(ring, nopin); print('  point critique bord', [round(a.x), round(a.y)], 'pièce', [round(b.x), round(b.y)])
        out = nopin.difference(poly)
        if not out.is_empty: print('  DEHORS:', [round(v) for v in out.bounds], 'aire', round(out.area))
        print('  pièces dedans:', inside, ' marge min bord→pièces: %.1f mm (exigé %.1f)' % (mind, need))
        for p in PINS:
            print('   pion', p, 'marge %.1f' % (ring.distance(Point(p)) - 5), 'dedans', poly.contains(Point(p)))

    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 9))
    def draw(g, **k):
        for gg in getattr(g, 'geoms', [g]):
            x, y = gg.exterior.xy; ax.fill(x, y, **k)
    draw(nopin, color='#888', alpha=.6)
    for p in PINS: draw(Point(p).buffer(5), color='brown')
    for Cs, col in ((PLATINE, 'green'), (CARTER, 'orange')):
        pts, _ = belt(Cs); x, y = zip(*pts); ax.plot(x + (x[0],), y + (y[0],), color=col)
        for c in Cs: ax.add_patch(plt.Circle(c['c'], c['r'], fill=False, ls=':', color=col))
    ax.set_aspect('equal'); ax.grid(True, alpha=.3); fig.savefig('geo_check.png', dpi=70)
