"""Plans de fabrication — Barrière motorisée 180° (lit articulé).
Style plan d'atelier : A4/A3 paysage, cartouche en bas à droite, cotes en mm."""
import math, sys, datetime
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import black, white, Color
from geo_mech import belt, PLATINE, CARTER, PINS, SP, YROD

OUT = sys.argv[1] if len(sys.argv) > 1 else 'plans.pdf'
ISO_IMG = sys.argv[2] if len(sys.argv) > 2 else None
A4 = (297, 210); A3 = (420, 297)
TODAY = datetime.date.today().strftime('%d.%m.%Y')
PROJ = 'Barrière motorisée 180°'
THIN, MED, THICK = 0.18, 0.25, 0.5
RED = Color(0.85, 0.1, 0.1)

c = canvas.Canvas(OUT, pagesize=(A3[0] * mm, A3[1] * mm))
c.setTitle('Barrière motorisée 180° — plans de fabrication'); c.setAuthor('')
PAGES = []          # (fonction, format)
NSHEETS = [0]
TOTAL = [0]

# ---------------------------------------------------------------- primitives (coordonnées papier en mm)
def lw(w): c.setLineWidth(w * mm)
def L(x1, y1, x2, y2, w=THICK):
    lw(w); c.line(x1 * mm, y1 * mm, x2 * mm, y2 * mm)
def poly(pts, w=THICK, close=True, dash=None, fill=None):
    lw(w)
    if dash: c.setDash([d * mm for d in dash])
    p = c.beginPath(); p.moveTo(pts[0][0] * mm, pts[0][1] * mm)
    for x, y in pts[1:]: p.lineTo(x * mm, y * mm)
    if close: p.close()
    if fill: c.setFillColor(fill); c.drawPath(p, stroke=1, fill=1); c.setFillColor(black)
    else: c.drawPath(p, stroke=1, fill=0)
    if dash: c.setDash([])
def circ(x, y, r, w=THICK, dash=None):
    lw(w)
    if dash: c.setDash([d * mm for d in dash])
    c.circle(x * mm, y * mm, r * mm, stroke=1, fill=0)
    if dash: c.setDash([])
def T(x, y, s, size=2.5, anchor='c', rot=0, bold=False, col=black):
    c.saveState(); c.setFillColor(col); c.translate(x * mm, y * mm); c.rotate(rot)
    c.setFont('Helvetica-Bold' if bold else 'Helvetica', size * mm / 0.3528 * 0.3528 / 0.3528 * 0.3528 * 2.835 / 2.835)
    f = c.drawCentredString if anchor == 'c' else (c.drawRightString if anchor == 'r' else c.drawString)
    f(0, 0, s); c.restoreState()
def fs(size): return size * mm  # taille de police en points pour une hauteur ≈ size mm
def text(x, y, s, size=2.5, anchor='c', rot=0, bold=False, col=black):
    c.saveState(); c.setFillColor(col); c.translate(x * mm, y * mm); c.rotate(rot)
    c.setFont('Helvetica-Bold' if bold else 'Helvetica', size * mm * 1.4)
    {'c': c.drawCentredString, 'r': c.drawRightString, 'l': c.drawString}[anchor](0, 0, s); c.restoreState()
def arrow(x, y, ang, size=2.2):
    """pointe de flèche en (x,y) orientée vers ang (rad, direction de la pointe)"""
    a1, a2 = ang + math.pi - 0.28, ang + math.pi + 0.28
    p = c.beginPath(); p.moveTo(x * mm, y * mm)
    p.lineTo((x + size * math.cos(a1)) * mm, (y + size * math.sin(a1)) * mm)
    p.lineTo((x + size * math.cos(a2)) * mm, (y + size * math.sin(a2)) * mm); p.close()
    c.setFillColor(black); c.drawPath(p, stroke=0, fill=1)
def centre(x, y, r, ext=2.5):
    lw(THIN); c.setDash([4 * mm, 1 * mm, 0.8 * mm, 1 * mm])
    c.line((x - r - ext) * mm, y * mm, (x + r + ext) * mm, y * mm); c.line(x * mm, (y - r - ext) * mm, x * mm, (y + r + ext) * mm)
    c.setDash([])
def axis(x1, y1, x2, y2):
    lw(THIN); c.setDash([6 * mm, 1.2 * mm, 1 * mm, 1.2 * mm]); c.line(x1 * mm, y1 * mm, x2 * mm, y2 * mm); c.setDash([])

def dim(p1, p2, off, txt, tsize=2.5, inside=True):
    """cote alignée entre p1 et p2 (papier), ligne de cote décalée de 'off' (mm, côté gauche de p1→p2)."""
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1; Ln = math.hypot(dx, dy) or 1
    ux, uy = dx / Ln, dy / Ln; nx, ny = -uy, ux
    a1 = (x1 + nx * off, y1 + ny * off); a2 = (x2 + nx * off, y2 + ny * off)
    s = 1 if off >= 0 else -1
    L(x1 + nx * s * 1, y1 + ny * s * 1, a1[0] + nx * s * 1.5, a1[1] + ny * s * 1.5, THIN)
    L(x2 + nx * s * 1, y2 + ny * s * 1, a2[0] + nx * s * 1.5, a2[1] + ny * s * 1.5, THIN)
    ang = math.atan2(uy, ux)
    if Ln > 9:
        L(*a1, *a2, THIN); arrow(*a1, ang + math.pi); arrow(*a2, ang)
    else:   # flèches extérieures
        L(a1[0] - ux * 5, a1[1] - uy * 5, a2[0] + ux * 5, a2[1] + uy * 5, THIN); arrow(*a1, ang); arrow(*a2, ang + math.pi)
    deg = math.degrees(ang)
    if deg > 90.1 or deg < -89.9: deg += 180; nx, ny = -nx, -ny
    mx, my = (a1[0] + a2[0]) / 2, (a1[1] + a2[1]) / 2
    text(mx + nx * 1.0 - (0 if True else 0), my + ny * 1.0, txt, tsize, 'c', deg)
def dimH(x1, x2, y, yline, txt, **k):
    """cote horizontale: points (x1,y) (x2,y) [ou y = (ya, yb)], ligne à yline"""
    ya, yb = (y, y) if not isinstance(y, tuple) else y
    s = 1 if yline >= max(ya, yb) else -1
    L(x1, ya + s * 1, x1, yline + s * 1.5, THIN); L(x2, yb + s * 1, x2, yline + s * 1.5, THIN)
    xa, xb = min(x1, x2), max(x1, x2)
    if xb - xa > 9: L(xa, yline, xb, yline, THIN); arrow(xa, yline, math.pi); arrow(xb, yline, 0)
    else: L(xa - 5, yline, xb + 5, yline, THIN); arrow(xa, yline, 0); arrow(xb, yline, math.pi)
    text((xa + xb) / 2, yline + 1.0, txt, k.get('tsize', 2.5))
def dimV(y1, y2, x, xline, txt, **k):
    xa_, xb_ = (x, x) if not isinstance(x, tuple) else x
    s = 1 if xline >= max(xa_, xb_) else -1
    L(xa_ + s * 1, y1, xline + s * 1.5, y1, THIN); L(xb_ + s * 1, y2, xline + s * 1.5, y2, THIN)
    ya, yb = min(y1, y2), max(y1, y2)
    if yb - ya > 9: L(xline, ya, xline, yb, THIN); arrow(xline, ya, -math.pi / 2); arrow(xline, yb, math.pi / 2)
    else: L(xline, ya - 5, xline, yb + 5, THIN); arrow(xline, ya, math.pi / 2); arrow(xline, yb, -math.pi / 2)
    text(xline - 1.0, (ya + yb) / 2, txt, k.get('tsize', 2.5), 'c', 90)
def leader(px, py, tx, ty, txt, tsize=2.5, arrowhead=True):
    L(px, py, tx, ty, THIN)
    if arrowhead: arrow(px, py, math.atan2(py - ty, px - tx))
    right = tx >= px
    w = c.stringWidth(txt, 'Helvetica', tsize * mm * 1.4) / mm
    L(tx, ty, tx + (w + 1 if right else -w - 1), ty, THIN)
    text(tx + (0.5 if right else -0.5), ty + 0.8, txt, tsize, 'l' if right else 'r')
def rad(V, cx, cy, r, ang, txt, out=12):
    """cote de rayon: flèche sur l'arc à l'angle ang (rad), texte vers l'extérieur"""
    px, py = V(cx + r * math.cos(ang), cy + r * math.sin(ang))
    ox, oy = V(cx, cy)
    lw(THIN); L(ox, oy, px, py, THIN); arrow(px, py, ang)
    tx, ty = px + out * math.cos(ang), py + out * math.sin(ang)
    leader(px, py, tx, ty, txt, arrowhead=False)

def View(ox, oy, s): return lambda x, y: (ox + x * s, oy + y * s)

def frame(fmt, titre, plan, echelle, matiere='—', traitement='—', masse='—', qte=''):
    W, H = fmt
    c.setPageSize((W * mm, H * mm))
    lw(0.35); c.rect(10 * mm, 10 * mm, (W - 20) * mm, (H - 20) * mm)
    # cartouche 180 × 42
    x0, y0, bw, bh = W - 10 - 180, 10, 180, 42
    lw(0.35); c.rect(x0 * mm, y0 * mm, bw * mm, bh * mm)
    L(x0 + 90, y0, x0 + 90, y0 + bh, 0.35)
    # gauche: projet + tableau
    L(x0, y0 + 28, x0 + 90, y0 + 28, 0.35)
    text(x0 + 4, y0 + 35.5, PROJ, 4.2, 'l', bold=True)
    text(x0 + 4, y0 + 30.5, 'Lit articulé motorisé 890 × 2000 — protection latérale', 1.9, 'l')
    cols = [x0, x0 + 12, x0 + 33, x0 + 50, x0 + 62, x0 + 90]
    rows = [y0 + 28, y0 + 23, y0 + 18, y0 + 13, y0 + 8, y0 + 3.5, y0]
    for cx_ in cols[1:-1]: L(cx_, y0, cx_, y0 + 28, THIN)
    for ry in rows[1:-1]: L(x0, ry, x0 + 62, ry, THIN)
    for i, h in enumerate(['', 'NOM', 'Remarque', 'DATE']): text((cols[i] + cols[i + 1]) / 2, rows[1] + 1.4, h, 1.6)
    for j, lab in enumerate(['AUTEUR', 'Modif.', 'Modif.', 'Modif.']):
        text(cols[0] + 1, rows[j + 2] + 1.4, lab, 1.5, 'l')
    text(cols[3] + 6, rows[2] + 1.4, TODAY, 1.5)
    for j in range(3): text(cols[1] + 10, rows[j + 3] + 1.4, '...', 1.5); text(cols[3] + 6, rows[j + 3] + 1.4, '...', 1.5)
    L(x0 + 62, y0 + 19, x0 + 90, y0 + 19, THIN); L(x0 + 62, y0 + 9.5, x0 + 90, y0 + 9.5, THIN)
    text(x0 + 63, y0 + 25.5, 'MATÉRIAU:', 1.5, 'l'); text(x0 + 63, y0 + 21, matiere, 2.0, 'l')
    text(x0 + 63, y0 + 16.5, 'Traitement de surface:', 1.5, 'l'); text(x0 + 63, y0 + 12, traitement, 1.8, 'l')
    text(x0 + 63, y0 + 7, 'MASSE:', 1.5, 'l'); text(x0 + 63, y0 + 2.5, masse, 1.8, 'l')
    # droite: titre, n° de plan, échelle
    L(x0 + 90, y0 + 22, x0 + 180, y0 + 22, 0.35); L(x0 + 90, y0 + 8, x0 + 180, y0 + 8, 0.35)
    text(x0 + 91, y0 + 39.5, 'TITRE:', 1.5, 'l'); text(x0 + 135, y0 + 28, titre, 4.6 if len(titre) < 26 else 3.6)
    text(x0 + 91, y0 + 19.5, 'No. DE PLAN', 1.5, 'l'); text(x0 + 93, y0 + 11.5, plan, 4.0, 'l')
    if qte: text(x0 + 178, y0 + 11.5, 'Qté: ' + qte, 3.0, 'r', bold=True)
    L(x0 + 130, y0, x0 + 130, y0 + 8, THIN); L(x0 + 168, y0, x0 + 168, y0 + 8, THIN)
    text(x0 + 91, y0 + 2.5, 'Echelle:  ' + echelle, 2.0, 'l')
    text(x0 + 131, y0 + 2.5, 'FEUILLE %d sur %d' % (NSHEETS[0] + 1, TOTAL[0]), 1.6, 'l')
    text(x0 + 174, y0 + 2.5, 'A3' if W > 300 else 'A4', 2.6)
    # mentions générales
    text(12, 12.5, 'Cotes en mm — tolérances générales ISO 2768-m — arêtes cassées 0,5 × 45° — ne pas mesurer sur le plan', 1.7, 'l')
    return x0, y0
def note_block(x, y, lines, size=2.2, title='REMARQUES'):
    text(x, y, title, size + 0.3, 'l', bold=True); yy = y - size * 1.9
    for ln in lines:
        text(x, yy, ln, size, 'l'); yy -= size * 1.75
    return yy
def endpage():
    NSHEETS[0] += 1; c.showPage()

# ---------------------------------------------------------------- géométrie des contours
def belt_draw(V, Cs, w=THICK):
    pts, segs = belt(Cs, 0.01)
    poly([V(*p) for p in pts], w)
    return segs

# =========================================================================== PLAN 01 — ENSEMBLE / NOMENCLATURE
BOM = [  # rep, qté, désignation, matière / référence, plan
    ('1', '1', 'Platine du mécanisme ép. 6', 'Acier S235 / inox', 'BM-02'),
    ('2', '1', 'Carter de protection (face + bande)', 'Inox 1,5', 'BM-03'),
    ('3', '5', 'Entretoise Ø10 × 38,5, taraudée M6', 'Inox / acier', 'BM-06'),
    ('4', '1', 'Barrière (cadre + 2 traverses + axe)', 'Tube inox Ø33 × 2', 'BM-04'),
    ('5', '2', 'Fourreau soudé Ø42 × 2 × 25 (1 tamponné)', 'Tube inox Ø42 × 2', 'BM-06'),
    ('6', '2', 'Bague nylon Ø38 × Ø33 × 25', 'PA6 / POM', 'BM-06'),
    ('7', '1', 'Support côté tête (oreille + patte)', 'Inox ép. 6', 'BM-05'),
    ('8', '1', 'Pignon 15 dents chaîne 083, moyeu tourné', 'Kramp SE1231615', 'BM-07'),
    ('9', '2', 'Pignon 12 dents chaîne 083, alésé Ø12 H7', 'Kramp SE1231612', 'BM-07'),
    ('10', '1', 'Pignon 9 dents chaîne 083, alésé Ø12 H7', 'Kramp SE1231609', 'BM-07'),
    ('11', '3', 'Bague Ø12 × Ø10 × 10 (achetée)', 'Kramp ZB101210BDA', 'BM-07'),
    ('12', '3', 'Axe pignon Ø10 (2 soudés, 1 tendeur)', 'Acier C45', 'BM-06'),
    ('13', '1', 'Chaîne ISO 083 (1/2" × 3/16"), 68 maillons', 'Standard', '—'),
    ('14', '1', 'Vérin LINAK 12 V 750 N, course 100', 'LINAK', '—'),
    ('15', '2', 'Chape de vérin ép. 4', 'Acier / inox', 'BM-07'),
    ('16', '1', 'Attache tige vérin / chaîne (maillon à patte K1)', 'Standard 083', '—'),
    ('17', '5', 'Vis M6 × 16 + rondelle (fixation platine)', 'A2', '—'),
    ('18', '5', 'Vis M6 × 12 tête bombée ISO 7380 (carter)', 'A2', '—'),
    ('19', '2', 'Vis sans tête M6 × 8 DIN 913 + écrou à souder', 'A2', '—'),
    ('20', '3', 'Écrou bas M10 DIN 439 + rondelle', 'A2', '—'),
]
def plan01():
    W, H = A3
    frame(A3, 'Ensemble mécanisme', 'BM-01', '—', 'Divers', '—', '—')
    if ISO_IMG:
        c.drawImage(ISO_IMG, 14 * mm, 112 * mm, 236 * mm, 170 * mm, preserveAspectRatio=True, anchor='c', mask='auto')
    # nomenclature
    x0, y0 = W - 10 - 180, 56
    cw = [10, 10, 82, 50, 28]; heads = ['Rep.', 'Qté', 'DÉSIGNATION', 'MATIÈRE / RÉFÉRENCE', 'PLAN']
    rh = 6.2; n = len(BOM)
    top = y0 + rh * (n + 1)
    lw(0.35); c.rect(x0 * mm, y0 * mm, 180 * mm, (rh * (n + 1)) * mm)
    xs = [x0]; [xs.append(xs[-1] + w_) for w_ in cw]
    for xx in xs[1:-1]: L(xx, y0, xx, top, THIN)
    for i in range(n + 1): L(x0, top - rh * (i + 1), x0 + 180, top - rh * (i + 1), THIN if i else 0.35)
    for i, h in enumerate(heads): text((xs[i] + xs[i + 1]) / 2, top - rh + 2, h, 1.9, bold=True)
    for r_, row in enumerate(BOM):
        yy = top - rh * (r_ + 2) + 2
        for i, v in enumerate(row):
            if i in (2, 3): text(xs[i] + 1.2, yy, v, 1.9, 'l')
            else: text((xs[i] + xs[i + 1]) / 2, yy, v, 1.9)
    note_block(16, 100, [
        'Fonction: le vérin tire la chaîne ISO 083 sur 4 pignons; le pignon 15 dents tourne l\'axe de la barrière de 180°',
        '(12 h en haut → 9 h dehors → 6 h en bas). Course vérin 100 mm = 180° (rayon primitif pignon 15 dents 30,5 mm).',
        'La platine (rep. 1) se fixe directement sur la tôle de pied inox existante (non dessinée, déjà fabriquée):',
        'percer la tôle en face des 5 trous Ø6,5, du trou Ø43 du fourreau et de la rainure du tendeur (voir BM-02).',
        'Chaîne: 68 maillons, attache rapide. Tension par le pignon 12 dents tendeur (rainure 24 mm).',
        'Plan de la chaîne à 29,5 mm de l\'arrière de la platine (≤ 20 mm du devant de la platine au bord de la chaîne).',
        'Le moyeu du pignon 15 dents est tourné Ø29 et entre dans le tube Ø33 × 2 de l\'axe; 2 vis sans tête M6 à 90°.',
        'Pignons libres 12 et 9 dents: alésés Ø12 H7, bague Kramp Ø12 × Ø10 × 10 sur axe Ø10.',
        'Carter: jeu 10 mm autour de la chaîne, ≥ 5 mm avec pignons et vérin; dépasse de 5 mm la platine tout autour; 5 vis M6.',
    ], 2.1, 'PRINCIPE / MONTAGE')
    endpage()

# ---------------------------------------------------------------- outils contour / tableaux / gabarit
def contour_info(Cs):
    pts, segs = belt(Cs, 0.005)
    arcs = [s_ for s_ in segs if s_['t'] == 'arc']
    P = []
    for a in arcs: P += [a['p0'], a['p1']]
    return pts, segs, arcs, P
def f1(v): return ('%.1f' % v).replace('.', ',').replace(',0', '') if abs(v - round(v)) > 0.04 else '%d' % round(v)
def table(tx, ty, heads, rows, cw, rh=4.6, size=1.75, title=None):
    if title: text(tx, ty + 2.2, title, 2.4, 'l', bold=True)
    n = len(rows) + 1
    lw(0.35); c.rect(tx * mm, (ty - rh * n) * mm, sum(cw) * mm, (rh * n) * mm)
    xs = [tx]
    for w_ in cw: xs.append(xs[-1] + w_)
    for xx in xs[1:-1]: L(xx, ty, xx, ty - rh * n, THIN)
    for i in range(1, n): L(tx, ty - rh * i, tx + sum(cw), ty - rh * i, THIN if i > 1 else 0.35)
    for j, h in enumerate(heads): text((xs[j] + xs[j + 1]) / 2, ty - rh + 1.4, h, size, bold=True)
    for i, row in enumerate(rows):
        for j, v in enumerate(row): text((xs[j] + xs[j + 1]) / 2, ty - rh * (i + 2) + 1.4, v, size)
    return ty - rh * n
def point_labels(V, P, ctr, size=2.0, s=0.5):
    for k, (x, y) in enumerate(P):
        px, py = V(x, y); c.setFillColor(RED); c.circle(px * mm, py * mm, 0.55 * mm, stroke=0, fill=1); c.setFillColor(black)
        ux, uy = x - ctr[0], y - ctr[1]; n_ = math.hypot(ux, uy) or 1
        text(px + ux / n_ * 4.2, py + uy / n_ * 4.2 - 0.8, 'P%d' % (k + 1), size, col=RED, bold=True)
def ordinates(V, xs, ys, ymin, xmin, gap=12):
    by = V(0, ymin)[1] - gap; bx = V(xmin, 0)[0] - gap
    for x, yf in xs:
        px, py = V(x, yf); L(px, py - 1, px, by, THIN); L(px - 0.8, by, px + 0.8, by, THIN)
        text(px + 0.7, by - 1.2, f1(x), 1.8, 'r', rot=90)
    for xf, y in ys:
        px, py = V(xf, y); L(px - 1, py, bx, py, THIN); L(bx, py - 0.8, bx, py + 0.8, THIN)
        text(bx - 1.2, py - 0.7, f1(y), 1.8, 'r')
    text(V(0, 0)[0], by - 12, 'cotes X depuis O', 1.6); text(bx - 6, V(0, ymin)[1] - 4, 'cotes Y depuis O', 1.6, 'r')
def elem_rows(arcs, P):
    rows = []; n = len(arcs)
    for i, a in enumerate(arcs):
        k0, k1 = 2 * i + 1, 2 * i + 2
        sw = abs(math.degrees(a['sweep'])); Larc = abs(a['sweep']) * a['r']
        rows.append(('A%d' % (i + 1), 'arc %s' % ('creux' if a['sweep'] < 0 else 'convexe'), 'P%d → P%d' % (k0, k1),
                     '%s ; %s' % (f1(a['c'][0]), f1(a['c'][1])), 'R%s' % f1(a['r']), f1(Larc), '%s°' % f1(sw)))
        q0 = P[k1 - 1]; q1 = P[(k1) % len(P)]
        Ll = math.hypot(q1[0] - q0[0], q1[1] - q0[1]); ang = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0]))
        rows.append(('D%d' % (i + 1), 'droite', 'P%d → P%d' % (k1, (k1 % len(P)) + 1), '—', '—', f1(Ll), '%s°' % f1(ang)))
    return rows

GAB = dict(W=281, H=180, ov=12)
def gab_tiles(bounds):
    xmin, ymin, xmax, ymax = bounds; m = 6
    Wr, Hr = xmax - xmin + 2 * m, ymax - ymin + 2 * m
    nx = max(1, math.ceil((Wr - GAB['ov']) / (GAB['W'] - GAB['ov']))); ny = max(1, math.ceil((Hr - GAB['ov']) / (GAB['H'] - GAB['ov'])))
    return xmin - m, ymin - m, nx, ny
def gabarit(Cs, holes, slot, title, plan, P, ctr, dash_outline=None):
    pts, _, _, _ = contour_info(Cs)
    xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
    x0r, y0r, nx, ny = gab_tiles((min(xs_), min(ys_), max(xs_), max(ys_)))
    for j in range(ny - 1, -1, -1):
        for i in range(nx):
            c.setPageSize((297 * mm, 210 * mm))
            rx = x0r + i * (GAB['W'] - GAB['ov']); ry = y0r + j * (GAB['H'] - GAB['ov'])
            V = lambda x, y, rx=rx, ry=ry: (8 + x - rx, 22 + y - ry)
            c.saveState(); p_ = c.beginPath(); p_.rect(8 * mm, 22 * mm, GAB['W'] * mm, GAB['H'] * mm); c.clipPath(p_, stroke=0, fill=0)
            # grille 50 mm
            c.setStrokeColor(Color(.75, .75, .75)); lw(0.12)
            for gx in range(int(rx // 50) * 50, int(rx + GAB['W']) + 50, 50):
                L(*V(gx, ry - 5), *V(gx, ry + GAB['H'] + 5), 0.12)
                for gy in range(int(ry // 50) * 50, int(ry + GAB['H']) + 50, 50): text(V(gx, gy)[0] + 1, V(gx, gy)[1] + 1, '%d;%d' % (gx, gy), 1.5, 'l', col=Color(.55, .55, .55))
            for gy in range(int(ry // 50) * 50, int(ry + GAB['H']) + 50, 50): L(*V(rx - 5, gy), *V(rx + GAB['W'] + 5, gy), 0.12)
            c.setStrokeColor(black)
            poly([V(*q) for q in pts], 0.35)
            if dash_outline:
                dp, _ = belt(dash_outline, 0.01); poly([V(*q) for q in dp], THIN, dash=[3, 1, 0.6, 1])
            for (hx, hy, hr) in holes:
                circ(*V(hx, hy), hr, 0.3); L(V(hx, hy)[0] - hr - 3, V(hx, hy)[1], V(hx, hy)[0] + hr + 3, V(hx, hy)[1], THIN); L(V(hx, hy)[0], V(hx, hy)[1] - hr - 3, V(hx, hy)[0], V(hx, hy)[1] + hr + 3, THIN)
            if slot:
                sx, sy, sl, sw = slot; r_ = sw / 2
                a, b = V(sx - sl / 2 + r_, sy), V(sx + sl / 2 - r_, sy)
                lw(0.3); p2 = c.beginPath(); p2.moveTo(a[0] * mm, (a[1] + r_) * mm); p2.lineTo(b[0] * mm, (b[1] + r_) * mm)
                p2.arcTo((b[0] - r_) * mm, (b[1] - r_) * mm, (b[0] + r_) * mm, (b[1] + r_) * mm, 90, -180); p2.lineTo(a[0] * mm, (a[1] - r_) * mm)
                p2.arcTo((a[0] - r_) * mm, (a[1] - r_) * mm, (a[0] + r_) * mm, (a[1] + r_) * mm, 270, -180); c.drawPath(p2, stroke=1, fill=0)
            point_labels(V, P, ctr, 2.2)
            text(*V(-3, -5), '0 ; 0 (coin de la tôle)', 2.4, 'r', bold=True)
            c.restoreState()
            # zones de recouvrement
            lw(THIN); c.setDash([2 * mm, 1.5 * mm])
            if i > 0: L(8 + GAB['ov'], 22, 8 + GAB['ov'], 22 + GAB['H'], THIN)
            if j > 0: L(8, 22 + GAB['ov'], 8 + GAB['W'], 22 + GAB['ov'], THIN)
            c.setDash([])
            lw(0.3); c.rect(8 * mm, 22 * mm, GAB['W'] * mm, GAB['H'] * mm)
            tag = '%s%d' % ('ABCDEF'[ny - 1 - j], i + 1)
            text(12, 15.5, 'GABARIT 1:1 — %s — %s — feuille %s  (%d × %d feuilles: lignes A, B… de haut en bas, colonnes 1, 2… de gauche à droite)' % (plan, title, tag, ny, nx), 2.2, 'l', bold=True)
            text(12, 11.5, 'Imprimer en TAILLE RÉELLE (100 %, sans "ajuster à la page"). Contrôler la règle de 100 mm. Coller les feuilles en superposant la grille 50 mm (recouvrement 12 mm, trait tireté).', 1.9, 'l')
            text(12, 8, 'Coller sur la tôle, pointer les centres des trous, découper au trait fort. Grille: X;Y en mm depuis le coin bas-gauche de la tôle rectangulaire.', 1.9, 'l')
            L(240, 17, 340 - 50, 17, 0.4)
            for k in range(11): L(240 + k * 5, 17, 240 + k * 5, 18.5 if k % 2 else 19.5, 0.25)
            text(265, 20.5, '100 mm', 1.8)
            text(290 - 2, 15.5, tag, 6, 'r', bold=True)
            NSHEETS[0] += 1; c.showPage()

# =========================================================================== PLAN 02 / 03 — traçage depuis le coin d'une tôle rectangulaire
def shiftC(Cs, ox, oy): return [dict(c=(q['c'][0] + ox, q['c'][1] + oy), r=q['r'], d=q['d']) for q in Cs]
PO = (43, 95)     # platine: coin bas-gauche de la tôle brute 368 × 298
CO = (48, 100)    # carter : coin bas-gauche de la tôle brute 378 × 308
PLs = shiftC(PLATINE, *PO); CAs = shiftC(CARTER, *CO); CAonPL = shiftC(CARTER, *PO)
PL_HOLES = [(0 + PO[0], 160 + PO[1], 21.25, 'Ø42,5', 'fourreau Ø42 traversant, soudé'), (0 + PO[0], 0 + PO[1], 5, 'Ø10 H7', 'axe pignon 12 dents'),
            (10 + PO[0], 65 + PO[1], 5, 'Ø10 H7', 'axe pignon 9 dents')] + [(x + PO[0], y + PO[1], 3.25, 'Ø6,5', 'vis M6 + entretoise') for x, y in PINS]
PL_SLOT = (184 + PO[0], 0 + PO[1], 24, 10.5)
CA_HOLES = [(x + CO[0], y + CO[1], 3.25, 'Ø6,5', 'vis M6 × 12 ISO 7380') for x, y in PINS]
CTRp = (186, 143); CTRc = (173, 130)
def slot_draw(V, s, sx, sy, sl, sw):
    a, b = V(sx - sl / 2 + sw / 2, sy), V(sx + sl / 2 - sw / 2, sy); rr = sw / 2 * s
    lw(THICK); p = c.beginPath()
    p.moveTo(a[0] * mm, (a[1] + rr) * mm); p.lineTo(b[0] * mm, (b[1] + rr) * mm)
    p.arcTo((b[0] - rr) * mm, (b[1] - rr) * mm, (b[0] + rr) * mm, (b[1] + rr) * mm, 90, -180)
    p.lineTo(a[0] * mm, (a[1] - rr) * mm)
    p.arcTo((a[0] - rr) * mm, (a[1] - rr) * mm, (a[0] + rr) * mm, (a[1] + rr) * mm, 270, -180)
    c.drawPath(p, stroke=1, fill=0)
def tag(px, py, dx, dy, t, col=black, size=2.1):
    L(px, py, px + dx, py + dy, THIN); text(px + dx + (1 if dx >= 0 else -1), py + dy - 0.7, t, size, 'l' if dx >= 0 else 'r', bold=True, col=col)
def trace_sheet(fmt_title, plan, mat, masse, Cs, holes, slot, Wb, Hb, tagdirs, ctr, extra=None, chapes=None):
    W, H = A3; s = 0.5
    frame(A3, fmt_title, plan, '1:2', mat, '—', masse, '1')
    ox, oy = 45, 78
    V = View(ox, oy, s)
    pts, segs, arcs, P = contour_info(Cs)
    # tôle brute (rectangle) en trait fin mixte + coin de référence
    poly([V(0, 0), V(Wb, 0), V(Wb, Hb), V(0, Hb)], THIN, dash=[6, 1.2, 1, 1.2])
    c.setFillColor(Color(.2, .4, .9)); c.circle(V(0, 0)[0] * mm, V(0, 0)[1] * mm, 1.3 * mm, stroke=0, fill=1); c.setFillColor(black)
    text(V(0, 0)[0] - 2, V(0, 0)[1] - 4.5, '0 ; 0', 2.4, 'r', bold=True, col=Color(.2, .4, .9))
    arrow(V(40, 0)[0], V(0, 0)[1] - 2.5, 0); L(V(0, 0)[0], V(0, 0)[1] - 2.5, V(40, 0)[0], V(0, 0)[1] - 2.5, THIN); text(V(44, 0)[0], V(0, 0)[1] - 3.3, 'X', 2.4, 'l', bold=True)
    arrow(V(0, 0)[0] - 2.5, V(0, 40)[1], math.pi / 2); L(V(0, 0)[0] - 2.5, V(0, 0)[1], V(0, 0)[0] - 2.5, V(0, 40)[1], THIN); text(V(0, 0)[0] - 3.5, V(0, 44)[1], 'Y', 2.4, 'c', bold=True)
    poly([V(*q) for q in pts], THICK)
    if extra: pe, _ = belt(extra, 0.02); poly([V(*q) for q in pe], THIN, dash=[3, 1, 0.6, 1])
    if chapes:
        for (x, y) in chapes: poly([V(x - 8, y - 2), V(x + 8, y - 2), V(x + 8, y + 2), V(x - 8, y + 2)], THIN, dash=[1.5, 1])
    # centres des rayons C1…
    for k, q in enumerate(Cs):
        cx_, cy_ = V(*q['c']); L(cx_ - 2.5, cy_, cx_ + 2.5, cy_, THIN); L(cx_, cy_ - 2.5, cx_, cy_ + 2.5, THIN)
        text(cx_ + 1.2, cy_ + 1.2, 'C%d' % (k + 1), 2.0, 'l', bold=True, col=Color(.2, .4, .9))
    # rayons
    for k, a in enumerate(arcs):
        m_ = a['a0'] + a['sweep'] / 2; px, py = V(a['c'][0] + a['r'] * math.cos(m_), a['c'][1] + a['r'] * math.sin(m_))
        oxp, oyp = V(*a['c']); L(oxp, oyp, px, py, THIN); arrow(px, py, m_ if a['sweep'] > 0 else m_ + math.pi)
        tx, ty = px + 5 * math.cos(m_), py + 5 * math.sin(m_)
        text(tx, ty - 0.8, 'R%s' % f1(a['r']), 2.2, 'c', bold=True)
    # trous T1…
    for k, h in enumerate(holes):
        hx, hy, hr = h[:3]; px, py = V(hx, hy); circ(px, py, hr * s); centre(px, py, hr * s, 1.2)
        dx, dy = tagdirs[k]; tag(px + (hr * s) * (1 if dx > 0 else -1) * 0.7, py + (hr * s) * (1 if dy > 0 else -1) * 0.7, dx, dy, 'T%d' % (k + 1))
    if slot:
        slot_draw(V, s, *slot); px, py = V(slot[0], slot[1]); centre(px, py, 6.5 * s, 1.2); tag(px + 6, py + 2.5, 5, 5, 'T%d' % (len(holes) + 1))
    point_labels(V, P, ctr, 1.9)
    # cotes hors tout
    dimH(V(0, 0)[0], V(Wb, 0)[0], V(0, 0)[1] - 2, V(0, 0)[1] - 11, '%d' % Wb)
    dimV(V(0, 0)[1], V(0, Hb)[1], V(0, 0)[0] - 4, V(0, 0)[0] - 12, '%d' % Hb)
    # tableaux à droite
    tx1, tx2, ty = 256, 336, 278
    y1 = table(tx1, ty, ['Centre', 'X', 'Y', 'Rayon'], [('C%d' % (k + 1), f1(q['c'][0]), f1(q['c'][1]), 'R%s%s' % (f1(q['r']), ' creux' if q['d'] < 0 else '')) for k, q in enumerate(Cs)],
               [14, 15, 15, 24], title='1 — CENTRES DES RAYONS')
    rows = [('T%d' % (k + 1), f1(h[0]), f1(h[1]), h[3]) for k, h in enumerate(holes)]
    if slot: rows.append(('T%d' % (len(holes) + 1), f1(slot[0]), f1(slot[1]), 'rainure 24×10,5'))
    y2 = table(tx1, y1 - 8, ['Trou', 'X', 'Y', 'Ø'], rows, [14, 15, 15, 24], title='2 — TROUS (centre)')
    table(tx2, ty, ['Point', 'X', 'Y'], [('P%d' % (k + 1), f1(x), f1(y)) for k, (x, y) in enumerate(P)], [16, 18, 18], title='3 — POINTS DE RACCORD')
    return y2, P
def plan02():
    yb, P = trace_sheet('Platine du mécanisme', 'BM-02', 'Acier S235 ép. 6 (ou inox)', '≈ 2,4 kg', PLs, PL_HOLES, PL_SLOT, 368, 298,
                        [(-8, 6), (-9, -6), (-9, 5), (6, 5), (6, 5), (6, 5), (6, 5), (-7, 5)], CTRp, extra=CAonPL,
                        chapes=[(310 + PO[0], -74 + PO[1]), (310 + PO[0], -38 + PO[1])])
    note_block(256, yb - 6, [
        'Mesures en mm depuis le COIN bas-gauche (0;0)',
        'de la tôle rectangulaire 368 × 298 (trait mixte).',
        '1. Couper la tôle à 368 × 298, bords d\'équerre.',
        '2. Pointer les centres C1…C8 (X depuis le bord',
        '    gauche, Y depuis le bord bas).',
        '3. Pointer et percer les trous T1…T9; rainure T9:',
        '    2 trous Ø10,5 à X 233,25 et 246,75, scier entre.',
        '4. Tracer les rayons au compas depuis C1…C8.',
        '    C8 = rayon CREUX R22,5 (centre hors pièce).',
        '5. Relier les arcs par des droites (points P).',
        '6. Découper au trait fort, ébavurer.',
        'Trait mixte fin = contour du carter (BM-03).',
        'Chapes soudées (trait tireté): voir BM-07.',
        'Détail des droites/arcs: BM-02/2. Gabarit: BM-02/G.',
    ], 1.95, 'MÉTHODE')
    endpage()
def plan02b():
    frame(A3, 'Platine — droites et arcs', 'BM-02/2', '—', 'Acier S235 ép. 6', '—', '—')
    pts, segs, arcs, P = contour_info(PLs)
    table(16, 276, ['Élém.', 'Type', 'De → à', 'Centre X ; Y', 'Rayon', 'Longueur', 'Angle'], elem_rows(arcs, P), [12, 22, 24, 26, 15, 17, 15],
          title='ÉLÉMENTS DU CONTOUR (mesures depuis le coin 0;0 de la tôle 368 × 298)')
    note_block(16, 140, [
        'Arc: "Angle" = ouverture de l\'arc. Droite: "Angle" = inclinaison par rapport au bord bas (X), sens anti-horaire.',
        '"Longueur" = longueur de l\'arc ou de la droite, pour contrôle au mètre ruban.',
        'Contrôles: chaque droite touche ses deux arcs sans faire d\'angle (raccord tangent).',
        'Côtés de la tôle brute: le bas de la platine (de P8 à P9) est sur le bord Y = 0, le haut de l\'arc C1 touche Y = 298,',
        'le côté gauche de l\'arc C1 touche X = 0 (en P2), le côté droit de l\'arc C5 touche X = 368.',
        'Tôle de pied inox existante: reporter et percer en face T4…T8 (Ø6,5), un trou Ø43 pour T1 et la rainure T9.',
    ], 2.1, 'REMARQUES')
    V = View(240, 138, 0.4)
    poly([V(0, 0), V(368, 0), V(368, 298), V(0, 298)], THIN, dash=[6, 1.2, 1, 1.2])
    poly([V(*q) for q in pts], 0.35); point_labels(V, P, CTRp, 1.7)
    for a_i, a in enumerate(arcs):
        m_ = a['a0'] + a['sweep'] / 2; px, py = V(a['c'][0] + a['r'] * math.cos(m_), a['c'][1] + a['r'] * math.sin(m_))
        text(px - 3.5 * math.cos(m_), py - 3.5 * math.sin(m_) - 0.6, 'A%d' % (a_i + 1), 1.7, bold=True)
    for i in range(len(P)):
        q0, q1 = P[(2 * i + 1) % len(P)], P[(2 * i + 2) % len(P)] if i < len(P) // 2 else (None, None)
    for i in range(len(arcs)):
        q0, q1 = P[2 * i + 1], P[(2 * i + 2) % len(P)]
        mx, my = V((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2); text(mx, my + 1, 'D%d' % (i + 1), 1.7, bold=True, col=Color(.2, .4, .9))
    text(240, 138 + 298 * 0.4 + 5, 'Repérage arcs A, droites D, points P (éch. 1:2,5)', 2.0, 'l', bold=True)
    endpage()
def plan03():
    yb, P = trace_sheet('Carter de protection — face', 'BM-03', 'Inox 1.4301 ép. 1,5', '≈ 1,2 kg', CAs, CA_HOLES, None, 378, 308,
                        [(-7, 5), (6, 5), (6, 5), (6, 5), (-7, 5)], CTRc)
    note_block(256, yb - 6, [
        'Mesures en mm depuis le COIN bas-gauche (0;0)',
        'de la tôle rectangulaire 378 × 308.',
        '1. Couper la tôle à 378 × 308, bords d\'équerre.',
        '2. Pointer les centres C1…C8, puis les trous T1…T5.',
        '3. Tracer les rayons au compas; C8 = rayon CREUX.',
        '4. Relier les arcs par des droites (points P).',
        '5. Découper, ébavurer. Les trous T1…T5 tombent',
        '    en face des trous T4…T8 de la platine.',
        'Bande (paroi) et repères de cintrage: BM-03/2.',
        'Gabarit taille réelle: BM-03/G.',
    ], 1.95, 'MÉTHODE')
    endpage()
def plan03b():
    frame(A3, 'Carter — droites, arcs, bande', 'BM-03/2', '—', 'Inox 1.4301 ép. 1,5', '—', '—')
    pts, segs, arcs, P = contour_info(CAs)
    table(16, 276, ['Élém.', 'Type', 'De → à', 'Centre X ; Y', 'Rayon', 'Longueur', 'Angle'], elem_rows(arcs, P), [12, 22, 24, 26, 15, 17, 15],
          title='ÉLÉMENTS DU CONTOUR DE LA FACE (depuis le coin 0;0 de la tôle 378 × 308)')
    mid = [dict(c=q['c'], r=q['r'] - 0.75 * q['d'], d=q['d']) for q in CAs]
    _, msegs = belt(mid, 0.005)
    rows = []; cum = 0
    for k, sg in enumerate(msegs):
        if sg['t'] == 'arc':
            Ls = abs(sg['sweep']) * sg['r']; nm = 'A%d cintrer R%s int.' % (k // 2 + 1, f1(sg['r'] - (0.75 if sg['sweep'] > 0 else -0.75)))
        else:
            Ls = math.hypot(sg['p1'][0] - sg['p0'][0], sg['p1'][1] - sg['p0'][1]); nm = 'D%d droit' % (k // 2 + 1)
        rows.append((nm, f1(cum), f1(cum + Ls), f1(Ls))); cum += Ls
    yb = table(16, 150, ['Zone de la bande', 'de (mm)', 'à (mm)', 'longueur'], rows, [44, 18, 18, 18], rh=4.4, title='BANDE 38,5 × 1,5: repères de cintrage (départ au point P1)')
    text(16, yb - 5, 'Longueur totale développée L = %s mm (fibre neutre).' % f1(cum), 2.0, 'l', bold=True)
    note_block(130, 150, [
        'BANDE (paroi du carter)',
        '1. Couper une bande 38,5 × %s mm, ép. 1,5.' % f1(cum),
        '2. Tracer sur la bande les repères du tableau (depuis le bout = point P1).',
        '3. Cintrer chaque zone A au rayon intérieur indiqué (sur un tube/rouleau de ce rayon); zones D droites.',
        '4. Le rayon creux (A8) se cintre dans l\'autre sens.',
        '5. Présenter la bande sous la face, pointer puis souder; joint de la bande au point P1.',
        '6. Hauteur totale du carter 40 mm (bande 38,5 + face 1,5).',
    ], 2.1, 'MÉTHODE')
    V = View(300, 128, 0.27)
    poly([V(0, 0), V(378, 0), V(378, 308), V(0, 308)], THIN, dash=[6, 1.2, 1, 1.2])
    poly([V(*q) for q in pts], 0.35); point_labels(V, P, CTRc, 1.7)
    for a_i, a in enumerate(arcs):
        m_ = a['a0'] + a['sweep'] / 2; px, py = V(a['c'][0] + a['r'] * math.cos(m_), a['c'][1] + a['r'] * math.sin(m_))
        text(px - 3 * math.cos(m_), py - 3 * math.sin(m_) - 0.6, 'A%d' % (a_i + 1), 1.6, bold=True)
    text(285, 128 + 308 * 0.27 + 6, 'Repérage (éch. ≈ 1:4)', 2.0, 'l', bold=True)
    endpage()
    return cum

def perim(Cs, off):
    pts, _ = belt([dict(c=q['c'], r=q['r'] - off * q['d'], d=q['d']) for q in Cs], 0.002)
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)) + math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
# =========================================================================== PLAN 04 — BARRIÈRE
def offset_line(pts, d):
    """décalage d'une polyligne (joints en onglet), d > 0 à gauche du sens de parcours"""
    out = []
    for k, (x, y) in enumerate(pts):
        ns = []
        for a_, b_ in ((pts[k - 1], pts[k]) if k > 0 else (None, None), (pts[k], pts[k + 1]) if k < len(pts) - 1 else (None, None)):
            if a_ is None: continue
            dx, dy = b_[0] - a_[0], b_[1] - a_[1]; n_ = math.hypot(dx, dy); ns.append((-dy / n_, dx / n_))
        nx = sum(n[0] for n in ns); ny = sum(n[1] for n in ns); m_ = math.hypot(nx, ny); nx, ny = nx / m_, ny / m_
        cosh = nx * ns[0][0] + ny * ns[0][1]
        out.append((x + nx * d / cosh, y + ny * d / cosh))
    return out

# géométrie du cadre en gomos (mm, axe du poteau gauche = 0, axe du tube du bas = 0)
GP, GYt, GR, Gr = 1367, 347, 80, 16.5
GA = GR * (1 - math.tan(math.pi / 8))            # 46,86: du coin théorique à la coupe
GK = Gr * 2 * math.tan(math.pi / 8)               # 13,67: écart côté long / côté court pour 2 coupes à 22,5°
GPTS = [(0, 0), (0, GYt - GA), (GA, GYt), (GP - GA, GYt), (GP, GYt - GA), (GP, 0)]
G_POST = (GYt - GA + GK / 2, GYt - GA - GK / 2)     # 307,0 / 293,3
G_GOMO = (GA * math.sqrt(2) + GK, GA * math.sqrt(2) - GK)
G_TOP = (GP - 2 * GA + GK, GP - 2 * GA - GK)

def f1(v): return ('%.1f' % v).replace('.', ',')

def plan04():
    W, H = A3; s = 0.2
    frame(A3, 'Barrière tube Ø33', 'BM-04', '1:5', 'Tube inox 1.4301 Ø33 × 2', 'Brossé / poli', '≈ 5,6 kg', '1')
    P, Yt, r = GP, GYt, Gr; ax0, ax1 = -57, 1367 + 53.75   # axe: depuis l'axe du poteau gauche
    V = View(55, 105, s)
    poly([V(ax0, -r), V(ax1, -r), V(ax1, r), V(ax0, r)], THICK)
    axis(*V(ax0 - 15, 0), *V(ax1 + 15, 0))
    # cadre en gomos: contours extérieur / intérieur, traits de coupe aux joints
    outer = offset_line(GPTS, -r); inner = offset_line(GPTS, r)   # parcours gauche→droite: gauche = intérieur
    for o in (outer, inner):
        o[0] = (o[0][0], r); o[-1] = (o[-1][0], r)
        poly([V(*q) for q in o], THICK, close=False)
    for k in range(1, 5): L(*V(*outer[k]), *V(*inner[k]), MED)
    poly([V(*q) for q in GPTS], THIN, close=False, dash=[6, 1.2, 1, 1.2])
    for yy in (Yt / 3, Yt * 2 / 3):
        poly([V(r, yy - r), V(P - r, yy - r), V(P - r, yy + r), V(r, yy + r)], THICK)
    # cotes
    dimH(V(-r, 0)[0], V(P + r, 0)[0], V(0, Yt + r)[1], V(0, Yt + r)[1] + 12, '1400 hors tout')
    dimH(V(0, 0)[0], V(P, 0)[0], V(0, Yt)[1], V(0, Yt + r)[1] + 5, '1367 (axes des poteaux)')
    dimV(V(0, -r)[1], V(0, Yt + r)[1], V(P + r, 0)[0], V(P + r, 0)[0] + 22, '380 hors tout')
    dimV(V(0, 0)[1], V(0, Yt)[1], V(P, 0)[0], V(P, 0)[0] + 12, '347')
    dimV(V(0, 0)[1], V(0, Yt / 3)[1], V(-r, 0)[0], V(-r, 0)[0] - 10, '115,7')
    dimV(V(0, Yt / 3)[1], V(0, 2 * Yt / 3)[1], V(-r, 0)[0], V(-r, 0)[0] - 10, '115,7')
    dimV(V(0, 2 * Yt / 3)[1], V(0, Yt)[1], V(-r, 0)[0], V(-r, 0)[0] - 10, '115,7')
    dimH(V(ax0, 0)[0], V(ax1, 0)[0], V(0, -r)[1], V(0, -r)[1] - 14, '1478 (axe, tube du bas)')
    dimH(V(ax0, 0)[0], V(0, 0)[0], V(0, -r)[1], V(0, -r)[1] - 6, '57')
    dimH(V(P, 0)[0], V(ax1, 0)[0], V(0, -r)[1], V(0, -r)[1] - 6, '53,75')
    leader(*V(P - GA / 2, Yt - GA / 2), *V(P - 160, Yt - 120), 'gomo 22,5° (voir détail B)', 2.0)
    text(*V(-57, -60), 'côté TÊTE (support BM-05)', 2.2, 'l'); text(*V(1420, -60), 'côté PIEDS (mécanisme)', 2.2, 'r')
    # ---- DÉTAIL B: coin en gomos, éch. 1:2
    B = View(40, 80, 0.5)
    text(26, 281, 'DÉTAIL B — coin en gomos (éch. 1:2)', 2.6, 'l', bold=True)
    cpts = [(0, 260), (0, Yt - GA), (GA, Yt), (125, Yt)]
    oc = offset_line(cpts, -r); ic = offset_line(cpts, r)
    for o in (oc, ic): poly([B(*q) for q in o], THICK, close=False)
    for k in (1, 2): L(*B(*oc[k]), *B(*ic[k]), MED)
    poly([B(*q) for q in cpts], THIN, close=False, dash=[4, 1, 0.8, 1])
    L(*B(0, Yt - GA), *B(0, Yt), THIN); L(*B(0, Yt), *B(GA, Yt), THIN)       # coin théorique
    text(*B(-6, Yt + 4), 'coin théorique', 1.6, 'r')
    dimH(B(0, 0)[0], B(GA, 0)[0], B(0, Yt + r)[1], B(0, Yt + r)[1] + 6, '46,9')
    dimV(B(0, Yt - GA)[1], B(0, Yt)[1], B(-r, 0)[0], B(-r, 0)[0] - 6, '46,9')
    dim(B(0, Yt - GA), B(GA, Yt), -7, '66,3 (axe)', 1.9)
    dim(B(*ic[1]), B(*ic[2]), 6, ('%.1f' % G_GOMO[0]).replace('.', ','), 1.9)
    leader(*B((oc[1][0] + oc[2][0]) / 2, (oc[1][1] + oc[2][1]) / 2), *B(70, Yt - 50), ('côté court %.1f' % G_GOMO[1]).replace('.', ','), 1.9)
    leader(*B(*ic[1]), *B(40, Yt - 80), 'joint à 22,5°', 1.9)
    text(118, 229, 'Détail B: les 2 coupes du gomo sont inclinées en sens opposé (trapèze).', 1.8, 'l')
    text(118, 225.5, 'Soudure tout autour puis meulée et arrondie à l\'extérieur.', 1.8, 'l')
    # ---- liste de débit
    table(118, 277, ['Rep.', 'Pièce', 'Qté', 'Côté long', 'Côté court', 'Bouts'], [
        ('4a', 'Poteau', '2', f1(G_POST[0]), f1(G_POST[1]), '22,5° haut / gueule Ø33 bas'),
        ('4b', 'Gomo de coin', '4', f1(G_GOMO[0]), f1(G_GOMO[1]), '2 × 22,5° (trapèze)'),
        ('4c', 'Traverse haute', '1', f1(G_TOP[0]), f1(G_TOP[1]), '2 × 22,5° (trapèze)'),
        ('4d', 'Traverse milieu', '2', '1334', '1334', 'gueule Ø33 aux 2 bouts'),
        ('4e', 'Axe (tube du bas)', '1', '1478', '1478', 'droit, détail C'),
    ], [9, 32, 9, 18, 18, 52], rh=5.0, size=1.8, title='LISTE DE DÉBIT — tube inox Ø33 × 2 (cotes avant soudure)')
    text(118, 241, 'Côté long = génératrice extérieure du cadre. Poteau: côté long mesuré depuis', 1.8, 'l')
    text(118, 237.5, 'le bout droit, AVANT la gueule de loup (profondeur 16,5). Total ≈ 6,0 m de tube.', 1.8, 'l')
    text(118, 234, 'Gabarits 1:1 à enrouler sur le tube: feuille BM-04/G.', 1.8, 'l', bold=True)
    # détail bout côté mécanisme
    dx, dy, ds = 330, 240, 1.5
    D = View(dx, dy, ds)
    text(270, 281, 'DÉTAIL C — bout côté pieds (1:1,5)', 2.6, 'l', bold=True)
    poly([D(-40, -16.5), D(0, -16.5), D(0, 16.5), D(-40, 16.5)], THICK, close=False)
    poly([D(-40, -14.5), D(0, -14.5)], THIN, close=False, dash=[1.5, 1]); poly([D(-40, 14.5), D(0, 14.5)], THIN, close=False, dash=[1.5, 1])
    axis(*D(-45, 0), *D(8, 0))
    L(*D(-6, -12), *D(-6, -21), MED); L(*D(-9, -16.5), *D(-3, -16.5), MED)
    dimH(D(-6, 0)[0], D(0, 0)[0], D(0, -16.5)[1], D(0, -16.5)[1] - 8, '6')
    leader(*D(-6, -16.5), *D(14, -28), '2 × M6 à 90° (écrous à souder)', 2.0)
    dimV(D(0, -16.5)[1], D(0, 16.5)[1], D(0, 0)[0], D(0, 0)[0] + 9, 'Ø33')
    text(352, 232, 'Moyeu Ø29 du pignon 15 dents:', 1.9, 'l')
    text(352, 228.5, 'entre de 11,5 mm dans le tube', 1.9, 'l')
    text(352, 225, '(Ø int. 29 — à vérifier).', 1.9, 'l')
    note_block(20, 72, [
        'Cadre SANS cintrage: 2 poteaux + 4 gomos + 1 traverse haute, coupés à 22,5° et soudés (2 plis de 45° par coin).',
        'Le coin en gomos remplace le R80: retraits de 46,9 depuis le coin théorique, gomo 66,3 à l\'axe. Hors tout inchangé.',
        '2 traverses Ø33 entre poteaux: longueur 1334 entre faces, extrémités profilées (gueule de loup Ø33).',
        'Axe = tube du bas Ø33 × 2, longueur 1478; les poteaux sont soudés dessus (gueule de loup Ø33).',
        'Assembler à plat sur un marbre / table, pointer, contrôler les diagonales, puis souder. Meuler toutes les soudures.',
        'Côté tête: le bout de l\'axe entre dans le fourreau tamponné du support (BM-05), arrêt 2 mm avant la tampon.',
        'Côté pieds: l\'axe traverse le fourreau de la platine (bague nylon). Poteau à 10 mm de la tôle; axe à 5 mm du metalon.',
    ], 2.1, 'REMARQUES')
    endpage()

def plan04g():
    W, H = A4
    frame(A4, 'Gabarits tube Ø33', 'BM-04/G', '1:1', 'papier — à enrouler', '—', '—')
    C_ = math.pi * 33; x0 = 25
    def strip(y0, hh, f, title, keep, lab):
        text(x0, y0 + hh + 9, title, 2.6, 'l', bold=True)
        poly([(x0, y0), (x0 + C_, y0), (x0 + C_, y0 + hh), (x0, y0 + hh)], THIN)
        poly([(x0 + C_, y0), (x0 + C_ + 10, y0), (x0 + C_ + 10, y0 + hh), (x0 + C_, y0 + hh)], THIN, dash=[1.5, 1])
        text(x0 + C_ + 5, y0 + hh / 2, 'coller ici', 1.6, 'c', 90)
        pts = [(x0 + C_ * k / 200, f(2 * math.pi * k / 200)) for k in range(201)]
        poly(pts, 0.6, close=False)
        for k in range(9):
            xx = x0 + C_ * k / 8; L(xx, y0, xx, y0 + hh, THIN)
            text(xx, y0 - 3.5, '%d°' % (45 * k), 1.6)
        for xx, t in lab: text(x0 + C_ * xx, y0 + hh + 2, t, 1.7, 'c', bold=True)
        text(x0 + C_ / 2, y0 + 3, keep, 1.8)
    # 1) coupe à 22,5°
    A_ = 16.5 * math.tan(math.pi / 8)
    strip(135, 36, lambda a: 135 + 18 + A_ * math.cos(a), '1 — Coupe à 22,5° (poteaux, gomos, traverse haute)',
          'TUBE (garder) — chute au-dessus du trait', [(0, 'EXT. (long)'), (0.5, 'INT. (court)'), (1, 'EXT.')])
    dimV(135 + 18 - A_, 135 + 18 + A_, x0 + C_ + 10, x0 + C_ + 18, '13,7')
    # 2) gueule de loup Ø33 sur Ø33
    strip(62, 36, lambda a: 62 + 30 - 16.5 * (1 - abs(math.cos(a))), '2 — Gueule de loup Ø33 sur Ø33 (bas des poteaux, traverses du milieu)',
          'TUBE (garder) — enlever sous le trait', [(0, 'plan du cadre'), (0.5, 'plan du cadre'), (1, '')])
    dimV(62 + 13.5, 62 + 30, x0 + C_ + 10, x0 + C_ + 18, '16,5')
    # contrôle d'échelle
    L(160, 190, 260, 190, 0.5); L(160, 188, 160, 192, 0.5); L(260, 188, 260, 192, 0.5)
    text(210, 192, 'doit mesurer 100 mm (imprimer à 100 %)', 1.8)
    note_block(160, 175, [
        'Développement = périmètre extérieur Ø33: 103,7 mm.',
        'Découper la bande, l\'enrouler serrée sur le tube,',
        'coller sur la languette, tracer au feutre le long du trait.',
        'Coupe 22,5°: aligner 0° (EXT.) sur la génératrice',
        'extérieure du cadre. Pour un gomo / la traverse haute,',
        'les 2 coupes ont le côté long du même côté (trapèze).',
        'Gueule de loup: 0° et 180° dans le plan du cadre;',
        'couper à la meuleuse un peu à l\'extérieur du trait,',
        'finir à la lime ronde en présentant sur le tube.',
    ], 1.9, 'MODE D\'EMPLOI')
    endpage()

# =========================================================================== PLAN 05 — SUPPORT CÔTÉ TÊTE
def plan05():
    W, H = A4; s = 1.0
    frame(A4, 'Support côté tête', 'BM-05', '1:2', 'Inox 1.4301 ép. 6', 'Brossé', '≈ 0,5 kg', '1')
    s = 0.5
    # oreille (u, v) mm, v0 = 0
    uC, vC, Rr, u0, ub = 21.5, 145, 40, 6, 22
    phi = math.atan2(0 - vC, ub - uC); thT = phi + math.acos(Rr / math.hypot(ub - uC, vC)); thL = math.acos((u0 - uC) / Rr)
    V = View(45, 70, s)
    pts = [(u0, 0), (ub, 0), (uC + Rr * math.cos(thT), vC + Rr * math.sin(thT))]
    for k in range(1, 61):
        a = thT + (thL - thT) * k / 60; pts.append((uC + Rr * math.cos(a), vC + Rr * math.sin(a)))
    poly([V(*p) for p in pts], THICK)
    circ(*V(uC, vC), 21.25 * s); centre(*V(uC, vC), 21.25 * s)
    text(*V(20, -22), 'OREILLE ép. 6', 2.6, bold=True)
    dimH(V(u0, 0)[0], V(ub, 0)[0], V(0, 0)[1], V(0, 0)[1] - 6, '16')
    dimV(V(0, 0)[1], V(0, vC)[1], V(u0, 0)[0], V(u0, 0)[0] - 12, '145')
    dimV(V(0, 0)[1], V(0, vC + Rr)[1], V(u0, 0)[0], V(u0, 0)[0] - 20, '185')
    dimH(V(u0, 0)[0], V(uC, 0)[0], V(0, vC + Rr)[1], V(0, vC + Rr)[1] + 8, '15,5')
    rad(V, uC, vC, Rr, 0.6, 'R40', 10)
    leader(*V(uC + 15, vC - 15), *V(uC + 70, vC - 50), 'Ø42,5', 2.4)
    tang = math.degrees(math.atan2(pts[2][1] - 0, pts[2][0] - ub))
    text(*V(ub + 14, 40), 'bord droit tangent à R40', 2.0, 'l'); text(*V(ub + 14, 30), '(%.1f° / horizontale)' % tang, 2.0, 'l')
    # patte 90 × 50
    P = View(150, 128, s)
    text(150 + 22.5, 128 + 40, 'PATTE ép. 6', 2.6, bold=True)
    rr = 10
    pp = []
    for (cx_, cy_, a0) in [(45 - rr, rr, -90), (45 - rr, 50 - rr, 0), (-45 + rr, 50 - rr, 90), (-45 + rr, rr, 180)]:
        for k in range(11): a = math.radians(a0 + 9 * k); pp.append((cx_ + rr * math.cos(a), cy_ + rr * math.sin(a)))
    poly([P(x + 45, y) for x, y in pp], THICK)
    for dx_ in (-26, 26): circ(*P(45 + dx_, 25), 4.25 * s); centre(*P(45 + dx_, 25), 4.25 * s)
    poly([P(45 - 3, 0), P(45 + 3, 0), P(45 + 3, 50), P(45 - 3, 50)], THIN, dash=[1.5, 1])
    dimH(P(0, 0)[0], P(90, 0)[0], P(0, 0)[1], P(0, 0)[1] - 7, '90')
    dimV(P(0, 0)[1], P(0, 50)[1], P(90, 0)[0], P(90, 0)[0] + 8, '50')
    dimH(P(19, 0)[0], P(71, 0)[0], P(0, 25)[1], P(0, 50)[1] + 6, '52')
    dimV(P(0, 0)[1], P(0, 25)[1], P(0, 0)[0], P(0, 0)[0] - 7, '25')
    leader(*P(71 + 3, 25 + 3), *P(100, 70), '2 × Ø8,5 (vis M8 dans le metalon)', 2.0)
    rad(P, 80, 40, 10, 0.78, 'R10', 7)
    note_block(150, 112, [
        'Oreille soudée perpendiculaire au milieu de la patte',
        '(trait mixte), bas de l\'oreille = bas de la patte.',
        'Fourreau Ø42 × 2 × 25 TAMPONNÉ (BM-06) traversant',
        'le trou Ø42,5, soudé des 2 côtés; tampon côté tête.',
        'Bague nylon Ø38 × Ø33 × 25 dans le fourreau.',
        'Patte vissée sur la face extérieure du metalon 40×20,',
        'axe de l\'oreille à 34 mm avant le poteau de la barrière.',
    ], 2.0)
    endpage()

# =========================================================================== PLAN 06 — PIÈCES TOURNÉES
def plan06():
    W, H = A4
    frame(A4, 'Pièces tournées', 'BM-06', '1:1', 'voir chaque pièce', '—', '—')
    s = 1.0
    def tube_part(ox, oy, L_, D_, d_, title, qty, mat, notes=(), cap=0, thread=None):
        V = View(ox, oy, s)
        poly([V(0, -D_ / 2), V(L_, -D_ / 2), V(L_, D_ / 2), V(0, D_ / 2)], THICK)
        if d_:
            x1 = cap if cap else 0
            poly([V(x1, -d_ / 2), V(L_, -d_ / 2)], THIN, close=False, dash=[1.5, 1]); poly([V(x1, d_ / 2), V(L_, d_ / 2)], THIN, close=False, dash=[1.5, 1])
            if cap: L(*V(cap, -d_ / 2), *V(cap, d_ / 2), THIN)
        axis(*V(-4, 0), *V(L_ + 4, 0))
        dimH(V(0, 0)[0], V(L_, 0)[0], V(0, -D_ / 2)[1], V(0, -D_ / 2)[1] - 6, '%g' % L_)
        dimV(V(0, -D_ / 2)[1], V(0, D_ / 2)[1], V(L_, 0)[0], V(L_, 0)[0] + 7, 'Ø%g' % D_)
        if d_: text(V(L_, 0)[0] + 12, V(0, 0)[1], 'Ø%g int.' % d_, 2.0, 'l')
        text(ox, oy + D_ / 2 * s + 9, title, 2.4, 'l', bold=True)
        text(ox, oy + D_ / 2 * s + 5, '%s — %s' % (qty, mat), 2.0, 'l')
        yy = oy - D_ / 2 * s - 12
        for n in notes: text(ox, yy, n, 1.8, 'l'); yy -= 3.4
    tube_part(20, 168, 25, 42, 38, 'Rep. 5 — Fourreau soudé', '2 pièces (1 tamponnée)', 'tube inox Ø42 × 2',
              ['tampon: disque Ø42 ép. 2 soudé', '(seulement côté tête)'])
    tube_part(95, 168, 25, 38, 33, 'Rep. 6 — Bague nylon', '2 pièces', 'PA6 ou POM',
              ['ajustée dans Ø38, glissante sur Ø33', 'à confirmer: tube réel Ø33,7?'])
    tube_part(165, 172, 38.5, 10, 0, 'Rep. 3 — Entretoise', '5 pièces', 'inox Ø10',
              ['taraudage M6 × 12 aux 2 bouts', 'faces parallèles, L = 38,5 ±0,1'])
    tube_part(20, 108, 10, 12, 10, 'Rep. 11 — Bague (achetée)', '3 pièces', 'Kramp ZB101210BDA',
              ['acier + couche glissante, ne pas usiner', 'emmanchée côté denture (BM-07)'])
    tube_part(95, 108, 39, 10, 0, 'Rep. 12 — Axe pignon (soudé)', '2 pièces', 'acier C45 Ø10 h7',
              ['6 mm dans la platine (H7/p6) + soudure', 'bout fileté M10 × 10 (écrou bas)'])
    tube_part(170, 108, 55, 10, 0, 'Rep. 12b — Axe tendeur', '1 pièce', 'acier C45 Ø10 h7',
              ['fileté M10 × 20 arrière (écrou derrière', 'la tôle) et M10 × 10 avant'])
    note_block(14, 64, [
        'Fourreau pieds: traverse la platine, 8 derrière / 11 devant.',
        'Fourreau tamponné: traverse l\'oreille du support BM-05.',
        'Bague nylon Ø38 × Ø33 = paroi 2,5 (tube 42 × 2).',
        'Paroi 3 mm: tube Ø44,5 × 2 (int. 40,5) — à décider.',
        'Entretoises: vis M6 × 16 par l\'arrière (tôle + platine);',
        'carter vissé devant (M6 × 12 ISO 7380).',
    ], 2.0)
    endpage()

# =========================================================================== PLAN 07 — USINAGE PIGNONS + CHAPES
def plan07():
    W, H = A4
    frame(A4, 'Usinage pignons / chapes', 'BM-07', '1:1', 'C45 (pignons) / acier ép. 4', '—', '—')
    s = 1.0
    # pignon 15 dents coupe
    V = View(40, 140, s)
    text(20, 186, 'Pignon 15 dents (Kramp SE1231615) — 1 pièce', 2.4, 'l', bold=True)
    D2, D3, B, tw = 67.4, 47, 16, 4.5
    # dent
    poly([V(0, -D2 / 2), V(tw, -D2 / 2), V(tw, D2 / 2), V(0, D2 / 2)], THICK)
    # moyeu tourné Ø29 (avant Ø47 en trait mixte)
    poly([V(tw, -14.5), V(B, -14.5), V(B, 14.5), V(tw, 14.5)], THICK)
    poly([V(tw, -D3 / 2), V(B, -D3 / 2), V(B, D3 / 2), V(tw, D3 / 2)], THIN, dash=[3, 1, 0.6, 1])
    axis(*V(-5, 0), *V(B + 6, 0))
    dimH(V(tw, 0)[0], V(B, 0)[0], V(0, -D2 / 2)[1], V(0, -D2 / 2)[1] - 6, '11,5')
    dimV(V(0, -14.5)[1], V(0, 14.5)[1], V(B, 0)[0], V(B, 0)[0] + 8, 'Ø29 h8')
    dimV(V(0, -D2 / 2)[1], V(0, D2 / 2)[1], V(0, 0)[0], V(0, 0)[0] - 8, 'Ø67,4')
    leader(*V(B, 23.5), *V(B + 15, 32), 'moyeu d\'origine Ø47 (à tourner)', 1.9)
    leader(*V(tw + 6, 14.5), *V(B + 22, 12), '2 × pointage Ø5 à 90°, à 6 mm de la denture', 1.9)
    text(20, 96, 'Moyeu tourné au Ø intérieur réel du tube (Ø29 pour tube 33 × 2),', 1.9, 'l')
    text(20, 92.5, 'entre de 11,5 mm dans l\'axe de la barrière; 2 vis sans tête M6.', 1.9, 'l')
    # pignons libres
    text(160, 112, 'Pignons libres 12 dents (×2) et 9 dents (×1)', 2.4, 'l', bold=True)
    V2 = View(40, 62, s)
    for i, (D2_, D3_, B_) in enumerate([(55.4, 35, 16), (43.4, 25, 14)]):
        V2 = View(175 + i * 55, 80, s * 0.8)
        poly([V2(0, -D2_ / 2), V2(tw, -D2_ / 2), V2(tw, D2_ / 2), V2(0, D2_ / 2)], THICK)
        poly([V2(tw, -D3_ / 2), V2(B_, -D3_ / 2), V2(B_, D3_ / 2), V2(tw, D3_ / 2)], THICK)
        poly([V2(0, -6), V2(B_, -6)], THIN, close=False, dash=[1.5, 1]); poly([V2(0, 6), V2(B_, 6)], THIN, close=False, dash=[1.5, 1])
        for sg in (-1, 1):   # bague 10 mm, rente à la face de la denture
            poly([V2(0, sg * 5), V2(10, sg * 5), V2(10, sg * 6), V2(0, sg * 6)], THICK)
        axis(*V2(-5, 0), *V2(B_ + 6, 0))
        dimV(V2(0, -6)[1], V2(0, 6)[1], V2(B_, 0)[0], V2(B_, 0)[0] + 8, 'Ø12 H7')
        dimH(V2(0, 0)[0], V2(10, 0)[0], V2(0, -D2_ / 2)[1], V2(0, -D2_ / 2)[1] - 5, '10')
        text(V2(0, 0)[0] - 8, V2(0, D2_ / 2)[1] + 3, ('12 dents' if i == 0 else '9 dents') + ' — B = %d' % B_, 1.9, 'l')
    text(20, 84, 'Pignons libres: alésage Ø12 H7 traversant. 1 bague Kramp ZB101210BDA (rep. 11)', 1.9, 'l')
    text(20, 80.5, 'emmanchée à la presse, rentrée de 0 à 0,5 mm côté denture (où tire la chaîne).', 1.9, 'l')
    text(20, 77, 'Ne pas aléser ni poncer la bague après emmanchement. Mesurer B réel des pignons.', 1.9, 'l')
    # chape
    text(165, 186, 'Rep. 15 — Chape de vérin, ép. 4 — 2 pièces', 2.4, 'l', bold=True)
    C_ = View(190, 140, 1.5)
    pts = [(0, 0), (16, 0), (16, 16)]
    for k in range(21): a = math.radians(0 + 180 * k / 20); pts.append((8 + 8 * math.cos(a), 16 + 8 * math.sin(a)))
    pts.append((0, 16)); poly([C_(*p) for p in pts], THICK)
    circ(*C_(8, 15), 5.1 * 1.5); centre(*C_(8, 15), 5.1 * 1.5)
    dimH(C_(0, 0)[0], C_(16, 0)[0], C_(0, 0)[1], C_(0, 0)[1] - 6, '16')
    dimV(C_(0, 0)[1], C_(0, 15)[1], C_(0, 0)[0], C_(0, 0)[0] - 7, '15')
    dimV(C_(0, 0)[1], C_(0, 24)[1], C_(16, 0)[0], C_(16, 0)[0] + 8, '24')
    rad(C_, 8, 16, 8, 0.7, 'R8', 8)
    leader(*C_(8 + 3.6, 15 - 3.6), *C_(30, 0), 'Ø10,2 (axe du vérin — à vérifier)', 1.9)
    text(20, 66, 'Chapes: soudées sur la platine, écartement intérieur 32 mm', 1.9, 'l')
    text(20, 62.5, '(adapter à l\'œil arrière du vérin LINAK).', 1.9, 'l')
    endpage()

def ntiles(Cs):
    pts, _ = belt(Cs, 0.05); xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
    _, _, nx, ny = gab_tiles((min(xs_), min(ys_), max(xs_), max(ys_))); return nx * ny
TOTAL[0] = 10 + ntiles(PLATINE) + ntiles(CARTER)
plan01(); plan02(); plan02b()
gabarit(PLs, [h[:3] for h in PL_HOLES], PL_SLOT, 'Platine ép. 6', 'BM-02/G', contour_info(PLs)[3], CTRp, CAonPL)
plan03(); Lmid = plan03b()
gabarit(CAs, [h[:3] for h in CA_HOLES], None, 'Carter face ép. 1,5', 'BM-03/G', contour_info(CAs)[3], CTRc)
plan04(); plan04g(); plan05(); plan06(); plan07()
c.save()
print('ok', OUT, 'bande carter L = %.1f' % Lmid)
