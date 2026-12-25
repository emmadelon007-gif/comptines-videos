# Scènes de « Le bon roi Dagobert » : Dagobert, petit roi lionceau très distrait, vit dans un château de jouets.
# Sa culotte est à l'envers dans la chambre royale ; un lapin le poursuit sur la plaine d'Anvers pour lui rendre
# sa couronne ; course des portes dans le grand couloir (séquence inédite) ; il prend la mer au soleil couchant
# et tout le monde crie « Le roi boit ! » ; fête de la galette au château, où la culotte repart à l'envers.
# Éloi, l'oie orfèvre du roi, veille sur lui à chaque couplet.
import papier
from papier import *
from papier import Scenes as Base

def C_(h, a=255): return (hexc(h) if isinstance(h, str) else tuple(h)) + (a,)
def foncer(c, k=.15): return lerp(c, (30, 15, 40), k)

# ---------- Outils de dessin ----------
def rond(cx, cy, R):
    return [(cx + R * 1.02 * math.sin(i / 200 * 2 * math.pi), cy - R * .96 * math.cos(i / 200 * 2 * math.pi)) for i in range(200)]
def sprite(fn, w, h, sh=(4, 8, 7, .24), S=2):
    im = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), S)
    im = grain(im.resize((int(w), int(h)), Image.LANCZOS))
    return shadowed(im, *sh) if sh else im
def grain_large(im):
    a = np.array(im).astype(np.float32); g = np.tile(GRAIN, (1, im.width // GRAIN.shape[1] + 1))[:im.height, :im.width]
    a[..., :3] = np.clip(a[..., :3] * g[..., None], 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')
def gradient(top, bot, k=1.1, w=W):
    a, b = np.array(hexc(top), np.float32), np.array(hexc(bot), np.float32)
    t = np.linspace(0, 1, H)[:, None, None] ** k
    return grain_large(Image.fromarray(np.repeat(a * (1 - t) + b * t, w, 1).astype(np.uint8), 'RGB').convert('RGBA'))
def put_c(fr, s, x, y, k=1., ang=0):
    if k <= .02: return
    if k != 1: s = s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.BILINEAR)
    if ang: s = s.rotate(ang, Image.BICUBIC, expand=True)
    put(fr, s, x - s.width / 2, y - s.height / 2)
def bande(w, fn, col, sh=True):
    im = Image.new('RGBA', (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, H)] + [(x, fn(x)) for x in range(0, w + 8, 8)] + [(w, H)], fill=col + (255,))
    im = grain_large(im)
    return shadowed(im, 0, -5, 7, .16) if sh else im

# ---------- Visages ----------
def eyes(d, cx, cy, Rs, blink, ey_k=-.1, lunettes=False):
    ex, ey = Rs * .36, cy + Rs * ey_k
    for sg in (-1, 1):
        X = cx + sg * ex
        if blink: d.arc((X - Rs * .17, ey - Rs * .1, X + Rs * .17, ey + Rs * .16), 200, 340, fill=INK + (255,), width=int(Rs * .05))
        else:
            d.ellipse((X - Rs * .18, ey - Rs * .23, X + Rs * .18, ey + Rs * .23), fill=(255, 255, 255, 255))
            d.ellipse((X - Rs * .115, ey - Rs * .13, X + Rs * .115, ey + Rs * .16), fill=INK + (255,))
            d.ellipse((X - Rs * .05, ey - Rs * .09, X + Rs * .03, ey - Rs * .01), fill=(255, 255, 255, 255))
        if lunettes: d.ellipse((X - Rs * .25, ey - Rs * .27, X + Rs * .25, ey + Rs * .27), outline=C_('#8a5a2b'), width=int(Rs * .045))
        d.ellipse((X + sg * Rs * .2 - Rs * .13, ey + Rs * .28, X + sg * Rs * .2 + Rs * .13, ey + Rs * .41), fill=(255, 120, 120, 140))
    if lunettes: d.line([(cx - ex + Rs * .25, ey - Rs * .04), (cx + ex - Rs * .25, ey - Rs * .04)], fill=C_('#8a5a2b'), width=int(Rs * .045))
def bouche(d, cx, my, Rs, ouverte):
    if ouverte: d.ellipse((cx - Rs * .14, my - Rs * .06, cx + Rs * .14, my + Rs * .2), fill=(120, 26, 38, 255)); d.ellipse((cx - Rs * .08, my + Rs * .07, cx + Rs * .08, my + Rs * .19), fill=(238, 96, 96, 255))
    else: d.arc((cx - Rs * .2, my - Rs * .18, cx + Rs * .2, my + Rs * .13), 25, 155, fill=INK + (255,), width=int(Rs * .05))
def creature(R, c1, c2, blink, back, front, ey_k=-.1, lunettes=False):
    body = apple(R, c1, c2, False, feet=False, leaf=False, tige=False, contour=rond)
    w, h = body.size; S = 3; cx, cy = w * S / 2, h * .54 * S; Rs = R * S
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for k, fn in enumerate((back, front)):
        if k == 1: out.alpha_composite(body)
        l = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(l); fn(d, cx, cy, Rs)
        l = grain(l.resize((w, h), Image.LANCZOS)); out.alpha_composite(shadowed(l, 2, 4, 4, .2))
        if k == 1:
            l = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); eyes(ImageDraw.Draw(l), cx, cy, Rs, blink, ey_k, lunettes); out.alpha_composite(l.resize((w, h), Image.LANCZOS))
    return out
def etoile_pts(x, y, q, n=5, k=.45, a0=-math.pi / 2):
    return [(x + math.cos(a0 + i * math.pi / n) * q * (1 if i % 2 == 0 else k), y + math.sin(a0 + i * math.pi / n) * q * (1 if i % 2 == 0 else k)) for i in range(2 * n)]
def couronne_dessin(d, cx, top, Rs, k=1., col='#f4c430'):
    w = Rs * .5 * k; h = Rs * .36 * k; y0 = top
    pts = [(cx - w, y0), (cx - w, y0 - h), (cx - w * .5, y0 - h * .55), (cx, y0 - h * 1.15), (cx + w * .5, y0 - h * .55), (cx + w, y0 - h), (cx + w, y0)]
    d.polygon(pts, fill=C_(col))
    for x, y in ((cx - w, y0 - h), (cx, y0 - h * 1.15), (cx + w, y0 - h)): q = Rs * .055 * k; d.ellipse((x - q, y - q, x + q, y + q), fill=C_('#fff3b0'))
    q = Rs * .07 * k; d.ellipse((cx - q, y0 - h * .42 - q, cx + q, y0 - h * .42 + q), fill=C_('#d92f2b'))
    d.rectangle((cx - w, y0 - h * .16, cx + w, y0), fill=C_(lerp(hexc(col), (150, 90, 20), .25)))

# ---------- Personnages ----------
# Dagobert : petit roi lionceau doré, crinière orange, cape rouge à hermine, culotte bleue
def dagobert(blink, mouth, R, culotte='endroit', couronne=True, papier_c=False):
    c1, c2 = hexc('#ffd76a'), hexc('#e9a23b')
    def back(d, cx, cy, Rs):
        for i in range(22):
            a = i / 22 * 2 * math.pi; x, y = cx + math.cos(a) * Rs * 1.02, cy + math.sin(a) * Rs * .97; q = Rs * .3
            d.ellipse((x - q, y - q, x + q, y + q), fill=C_('#e0772d' if i % 2 else '#cf6526'))
        d.chord((cx - Rs * 1.22, cy - Rs * .2, cx + Rs * 1.22, cy + Rs * 1.12), 0, 180, fill=C_('#c9312c'))
        d.chord((cx - Rs * 1.22, cy + Rs * .7, cx + Rs * 1.22, cy + Rs * 1.12), 0, 180, fill=C_('#fffaf0'))
        for i in range(9): x = cx + (i - 4) * Rs * .24; y = cy + Rs * (.98 - .1 * abs(i - 4) / 4); d.ellipse((x - Rs * .03, y - Rs * .05, x + Rs * .03, y + Rs * .03), fill=C_('#2b2430'))
        for sg in (-1, 1):
            fx = cx + sg * Rs * .38; fy = cy + Rs * 1.12
            d.ellipse((fx - Rs * .24, fy - Rs * .12, fx + Rs * .24, fy + Rs * .14), fill=C_('#7a4a2a'))
    def front(d, cx, cy, Rs):
        for sg in (-1, 1): d.ellipse((cx + sg * Rs * .62 - Rs * .2, cy - Rs * .86 - Rs * .2, cx + sg * Rs * .62 + Rs * .2, cy - Rs * .86 + Rs * .2), fill=C_('#e9a23b')); d.ellipse((cx + sg * Rs * .62 - Rs * .1, cy - Rs * .86 - Rs * .1, cx + sg * Rs * .62 + Rs * .1, cy - Rs * .86 + Rs * .1), fill=C_('#f6b9a8'))
        # culotte bouffante
        bl = C_('#4a6fd0'); y0, y1 = cy + Rs * .5, cy + Rs * 1.02
        d.chord((cx - Rs * .98, y0 - Rs * .6, cx + Rs * .98, y1 + Rs * .1), 0, 180, fill=bl)
        d.rectangle((cx - Rs * .9, y0 - Rs * .02, cx + Rs * .9, y0 + Rs * .1), fill=C_('#3a59ad'))
        if culotte == 'envers':
            for sg in (-1, 1):   # les poches du derrière... devant !
                px = cx + sg * Rs * .38; py = cy + Rs * .76
                d.rounded_rectangle((px - Rs * .2, py - Rs * .15, px + Rs * .2, py + Rs * .15), Rs * .06, fill=C_('#6f8fe6'))
                d.line([(px - Rs * .14, py - Rs * .08), (px + Rs * .14, py - Rs * .08)], fill=C_('#2d4a96'), width=int(Rs * .03))
            d.polygon(etoile_pts(cx, cy + Rs * .8, Rs * .13), fill=C_('#f4c430'))
            d.polygon([(cx - Rs * .1, y0 - Rs * .02), (cx + Rs * .1, y0 - Rs * .02), (cx + Rs * .12, y0 - Rs * .24), (cx - Rs * .08, y0 - Rs * .26)], fill=C_('#ffffff'))   # l'étiquette qui dépasse
        else:
            for sg in (-1, 1): q = Rs * .07; d.ellipse((cx + sg * Rs * .22 - q, y0 + Rs * .2 - q, cx + sg * Rs * .22 + q, y0 + Rs * .2 + q), fill=C_('#f4c430'))
            d.polygon([(cx, y0 + Rs * .05), (cx - Rs * .2, y0 - Rs * .08), (cx - Rs * .2, y0 + Rs * .18)], fill=C_('#d92f2b')); d.polygon([(cx, y0 + Rs * .05), (cx + Rs * .2, y0 - Rs * .08), (cx + Rs * .2, y0 + Rs * .18)], fill=C_('#d92f2b'))
        # museau
        d.ellipse((cx - Rs * .36, cy + Rs * .02, cx + Rs * .36, cy + Rs * .46), fill=C_('#fff1cf'))
        d.polygon([(cx - Rs * .1, cy + Rs * .08), (cx + Rs * .1, cy + Rs * .08), (cx, cy + Rs * .19)], fill=C_('#8a4a3a'))
        bouche(d, cx, cy + Rs * .3, Rs * .8, mouth)
        if couronne: couronne_dessin(d, cx, cy - Rs * .8, Rs, col='#f8e08a' if papier_c else '#f4c430')
    return creature(R, c1, c2, blink, back, front, -.2)

# Éloi : oie blanche, orfèvre du roi, petites lunettes, tablier de cuir et auréole dorée
def eloi(blink, mouth, R, inquiet=False):
    R = int(R * .9); c1, c2 = hexc('#fffdf6'), hexc('#d9d2c6')
    def back(d, cx, cy, Rs):
        d.ellipse((cx - Rs * .42, cy - Rs * 1.32, cx + Rs * .42, cy - Rs * 1.12), outline=C_('#f4c430'), width=int(Rs * .07))
        for sg in (-1, 1):
            d.ellipse((cx + sg * Rs * .82 - Rs * .35, cy - Rs * .1, cx + sg * Rs * .82 + Rs * .35, cy + Rs * .6), fill=C_('#e6e0d4'))
            fx = cx + sg * Rs * .36; fy = cy + Rs * 1.1
            d.polygon([(fx - Rs * .26, fy + Rs * .12), (fx + Rs * .26, fy + Rs * .12), (fx, fy - Rs * .12)], fill=C_('#f0923a'))
        d.polygon([(cx - Rs * .12, cy - Rs * .92), (cx + Rs * .02, cy - Rs * 1.12), (cx + Rs * .12, cy - Rs * .9)], fill=C_('#f6f2ea'))
    def front(d, cx, cy, Rs):
        ap = C_('#a86a3a'); d.rounded_rectangle((cx - Rs * .5, cy + Rs * .38, cx + Rs * .5, cy + Rs * .98), Rs * .12, fill=ap)
        d.line([(cx - Rs * .5, cy + Rs * .42), (cx - Rs * .78, cy + Rs * .1)], fill=ap, width=int(Rs * .06)); d.line([(cx + Rs * .5, cy + Rs * .42), (cx + Rs * .78, cy + Rs * .1)], fill=ap, width=int(Rs * .06))
        d.rectangle((cx - Rs * .03, cy + Rs * .56, cx + Rs * .03, cy + Rs * .84), fill=C_('#6e4a2a')); d.rounded_rectangle((cx - Rs * .13, cy + Rs * .5, cx + Rs * .13, cy + Rs * .6), Rs * .03, fill=C_('#9aa3ad'))
        if mouth:
            d.polygon([(cx - Rs * .24, cy + Rs * .1), (cx + Rs * .24, cy + Rs * .1), (cx, cy + Rs * .26)], fill=C_('#f0923a'))
            d.polygon([(cx - Rs * .2, cy + Rs * .3), (cx + Rs * .2, cy + Rs * .3), (cx, cy + Rs * .4)], fill=C_('#e07a28'))
            d.ellipse((cx - Rs * .1, cy + Rs * .22, cx + Rs * .1, cy + Rs * .32), fill=(120, 26, 38, 255))
        else:
            d.polygon([(cx - Rs * .24, cy + Rs * .1), (cx + Rs * .24, cy + Rs * .1), (cx, cy + Rs * .34)], fill=C_('#f0923a'))
            d.line([(cx - Rs * .2, cy + Rs * .17), (cx + Rs * .2, cy + Rs * .17)], fill=C_('#c96a20'), width=int(Rs * .03))
        if inquiet:
            for sg in (-1, 1): d.line([(cx + sg * Rs * .2, cy - Rs * .48), (cx + sg * Rs * .5, cy - Rs * .38)], fill=INK + (255,), width=int(Rs * .05))
    return creature(R, c1, c2, blink, back, front, -.16, lunettes=True)

# Pompon : petit lapin blanc à écharpe bleue
def lapin(blink, mouth, R, couronne=False, papier_c=False):
    R = int(R * .72); c1, c2 = hexc('#ffffff'), hexc('#ddd5e6')
    def back(d, cx, cy, Rs):
        for sg in (-1, 1):
            ax = cx + sg * Rs * .38
            d.ellipse((ax - Rs * .22, cy - Rs * 1.85, ax + Rs * .22, cy - Rs * .5), fill=C_('#f4f0f7'))
            d.ellipse((ax - Rs * .11, cy - Rs * 1.68, ax + Rs * .11, cy - Rs * .7), fill=C_('#f6b9c8'))
            fx = cx + sg * Rs * .4; fy = cy + Rs * 1.1
            d.ellipse((fx - Rs * .26, fy - Rs * .12, fx + Rs * .26, fy + Rs * .14), fill=C_('#eae4ef'))
    def front(d, cx, cy, Rs):
        d.polygon([(cx - Rs * .09, cy + Rs * .12), (cx + Rs * .09, cy + Rs * .12), (cx, cy + Rs * .22)], fill=C_('#f08aa4'))
        d.rectangle((cx - Rs * .08, cy + Rs * .3, cx + Rs * .08, cy + Rs * .42), fill=C_('#ffffff'), outline=C_('#cfc6d8'))
        bouche(d, cx, cy + Rs * .26, Rs * .8, mouth)
        bl = C_('#5aa9d6'); d.chord((cx - Rs * .78, cy + Rs * .38, cx + Rs * .78, cy + Rs * .8), 0, 180, fill=bl)
        d.polygon([(cx + Rs * .3, cy + Rs * .6), (cx + Rs * .55, cy + Rs * 1.05), (cx + Rs * .2, cy + Rs * 1.0)], fill=bl)
        if couronne: couronne_dessin(d, cx, cy - Rs * .8, Rs * .9, col='#f8e08a' if papier_c else '#f4c430')
    return creature(R, c1, c2, blink, back, front, -.1)

PERSOS['roi'] = lambda b, m, R: dagobert(b, m, R)
PERSOS['roi_envers'] = lambda b, m, R: dagobert(b, m, R, 'envers')
PERSOS['roi_nu'] = lambda b, m, R: dagobert(b, m, R, couronne=False)
PERSOS['roi_papier'] = lambda b, m, R: dagobert(b, m, R, 'envers', papier_c=True)
PERSOS['roi_papier_ok'] = lambda b, m, R: dagobert(b, m, R, papier_c=True)
PERSOS['eloi'] = eloi
PERSOS['eloi_inquiet'] = lambda b, m, R: eloi(b, m, R, True)
PERSOS['lapin'] = lapin
PERSOS['lapin_roi'] = lambda b, m, R: lapin(b, m, R, True, True)

# ---------- Décors ----------
PAL['chateau'] = dict(sky=('#7fcdee', '#fdf2d2'), hills=('#b7dc86', '#93c86a', '#79b257'), canopy=('#5a9c48', '#74b455', '#468a41'), trunk='#7d5638')
PAL['chambre'] = dict(PAL['chateau'])
PAL['plaine'] = dict(PAL['chateau'], sky=('#8fd3f0', '#fff6da'))
PAL['couloir'] = dict(PAL['chateau'])
PAL['mer'] = dict(sky=('#f2766b', '#ffd98c'), hills=('#e0a860', '#b98a48', '#8a6a3c'), canopy=('#6a7c3c', '#80903f', '#566731'), trunk='#5d3d2b')
PAL['fete'] = dict(sky=('#3b2f6e', '#8c4f8f'), hills=('#5a4f8c', '#4a4577', '#3a3a66'), canopy=('#3b5a5a', '#4a6a66', '#2e4a4a'), trunk='#3a2f3f')
T3 = 3.
SW = dict(intro='#fff4dc', v1='#f7c83a', v2='#9fd36f', inter='#f2a25c', v3='#7a5aa8', v4='#f3c0e6', outro='#fff4dc')

def nuage(seed, k=1.):
    r = np.random.default_rng(seed)
    def f(d, S):
        for x, q in ((90, 46), (150, 66), (225, 80), (300, 62), (355, 44)): q *= r.uniform(.88, 1.1); d.ellipse(((x - q) * k * S, (128 - q) * k * S, (x + q) * k * S, (128 + q * .55) * k * S), fill=C_('#fffaf0'))
        d.rounded_rectangle((44 * k * S, 118 * k * S, 400 * k * S, 168 * k * S), 25 * k * S, fill=C_('#fffaf0'))
    return sprite(f, 444 * k, 190 * k, (3, 7, 7, .16))
def drapeau(col, ph):
    def f(d, S):
        d.rectangle((4 * S, 0, 9 * S, 120 * S), fill=C_('#7a5a3a'))
        pts = [((9 + x) * S, (6 + 6 * math.sin(x / 14 + ph)) * S) for x in range(0, 70, 4)] + [((9 + x) * S, (40 + 6 * math.sin(x / 14 + ph)) * S) for x in range(68, -1, -4)]
        d.polygon(pts, fill=C_(col))
    return sprite(f, 84, 124, (2, 4, 4, .15))
def chateau_jouet():
    def f(d, S):
        def tour(x, y, w, h, toit):
            d.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), fill=C_('#f4e3c3'))
            for i in range(int(w // 26)): d.rectangle(((x + 4 + i * 26) * S, (y - 16) * S, (x + 18 + i * 26) * S, y * S), fill=C_('#f4e3c3'))
            d.polygon([((x - 14) * S, (y - 8) * S), ((x + w / 2) * S, (y - 8 - w * 1.0) * S), ((x + w + 14) * S, (y - 8) * S)], fill=C_(toit))
            d.rounded_rectangle(((x + w / 2 - 14) * S, (y + 40) * S, (x + w / 2 + 14) * S, (y + 84) * S), 14 * S, fill=C_('#5b6bb0'))
        tour(40, 170, 120, 330, '#d9473a'); tour(500, 150, 130, 350, '#4f7fd0'); tour(230, 90, 170, 410, '#f1b92f')
        d.rectangle((150 * S, 290 * S, 520 * S, 500 * S), fill=C_('#efd9b4'))
        for i in range(14): d.rectangle(((154 + i * 26) * S, 274 * S, (168 + i * 26) * S, 290 * S), fill=C_('#efd9b4'))
        d.rounded_rectangle((270 * S, 380 * S, 360 * S, 500 * S), 45 * S, fill=C_('#8a5a3a'))
        d.ellipse((290 * S, 200 * S, 340 * S, 250 * S), fill=C_('#ffffff')); d.polygon(etoile_pts(315 * S, 225 * S, 20 * S), fill=C_('#f1b92f'))
    return sprite(f, 670, 510)
def moulin():
    def f(d, S):
        d.polygon([(40 * S, 300 * S), (60 * S, 90 * S), (120 * S, 90 * S), (140 * S, 300 * S)], fill=C_('#f2e6d0'))
        d.polygon([(48 * S, 96 * S), (90 * S, 30 * S), (132 * S, 96 * S)], fill=C_('#b5523a'))
        d.rounded_rectangle((76 * S, 240 * S, 104 * S, 300 * S), 14 * S, fill=C_('#7a5a3a')); d.rectangle((80 * S, 140 * S, 100 * S, 162 * S), fill=C_('#5b6bb0'))
    return sprite(f, 180, 304)
def ailes(k=1.):
    def f(d, S):
        c = 160 * k
        for i in range(4):
            a = i * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
            def P(u, v): return ((c + ca * u - sa * v) * S, (c + sa * u + ca * v) * S)
            d.polygon([P(14 * k, -6 * k), P(150 * k, -6 * k), P(150 * k, 6 * k), P(14 * k, 6 * k)], fill=C_('#7a5a3a'))
            d.polygon([P(40 * k, 6 * k), P(150 * k, 6 * k), P(150 * k, 40 * k), P(40 * k, 34 * k)], fill=C_('#fffaf0'))
        d.ellipse(((c - 12 * k) * S, (c - 12 * k) * S, (c + 12 * k) * S, (c + 12 * k) * S), fill=C_('#5a3a2a'))
    return sprite(f, 320 * k, 320 * k, (2, 4, 4, .14))
def tulipes(w, y0, cols, seed, q=14, pas=34):
    im = Image.new('RGBA', (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for x in range(10, w, pas):
        xx = x + r.uniform(-6, 6); yy = y0 + r.uniform(-4, 4); c = hexc(cols[int(r.integers(len(cols)))])
        d.line([(xx, yy), (xx, yy + q * 2.6)], fill=C_('#4d8a3e'), width=max(2, q // 5))
        d.ellipse((xx - q * .7, yy - q, xx + q * .7, yy + q * .4), fill=c + (255,)); d.polygon([(xx - q * .7, yy - q * .4), (xx - q * .35, yy - q * 1.2), (xx, yy - q * .6), (xx + q * .35, yy - q * 1.2), (xx + q * .7, yy - q * .4)], fill=c + (255,))
    return grain_large(im)
def porte(ouv):
    """Porte de couloir ; ouv = 0 fermée, 1 grande ouverte."""
    def f(d, S):
        d.rounded_rectangle((0, 0, 260 * S, 420 * S), 120 * S, fill=C_('#b98a5a'))
        d.rounded_rectangle((20 * S, 20 * S, 240 * S, 420 * S), 108 * S, fill=C_('#2c1f3a'))
        w = 220 * (1 - ouv)
        if w > 4:
            d.rounded_rectangle((20 * S, 20 * S, (20 + w) * S, 420 * S), int(min(108, w / 2) * S), fill=C_('#d9473a'))
            for yy in (90, 250):
                d.rounded_rectangle(((20 + w * .15) * S, yy * S, (20 + w * .85) * S, (yy + 120) * S), int(min(16, w * .1) * S), fill=C_('#c23a30'))
            q = 12; xk = 20 + w * .82; d.ellipse(((xk - q) * S, (250 - q) * S, (xk + q) * S, (250 + q) * S), fill=C_('#f4c430'))
    return sprite(f, 260, 420)
def bateau():
    def f(d, S):
        d.polygon([(10 * S, 300 * S), (420 * S, 300 * S), (370 * S, 390 * S), (60 * S, 390 * S)], fill=C_('#a8643a'))
        d.rectangle((10 * S, 300 * S, 420 * S, 318 * S), fill=C_('#f4e3c3'))
        for x in (110, 210, 310): d.ellipse(((x - 14) * S, (340 - 14) * S, (x + 14) * S, (340 + 14) * S), fill=C_('#f4e3c3'))
        d.rectangle((236 * S, 20 * S, 248 * S, 300 * S), fill=C_('#6a4632'))
        for i in range(5):
            y = 40 + i * 44; d.polygon([(248 * S, y * S), ((248 + 150 - i * 6) * S, (y + 22 + i * 6) * S) if i < 4 else ((248 + 150 - i * 6) * S, (y + 26) * S), (248 * S, (y + 44) * S)], fill=C_('#d9473a' if i % 2 == 0 else '#fff4dc'))
        d.polygon([(248 * S, 40 * S), (400 * S, 250 * S), (248 * S, 260 * S)], fill=None)
        d.polygon([(242 * S, 4 * S), (242 * S, 30 * S), (290 * S, 17 * S)], fill=C_('#f1b92f'))
    return sprite(f, 430, 394)
def phare():
    def f(d, S):
        d.polygon([(30 * S, 460 * S), (60 * S, 90 * S), (130 * S, 90 * S), (160 * S, 460 * S)], fill=C_('#fff4dc'))
        for y in (160, 300): d.polygon([((30 + (460 - y) * .0) * S, y * S), (160 * S, y * S), (160 * S, (y + 60) * S), (30 * S, (y + 60) * S)], fill=C_('#d9473a'))
        d.rectangle((50 * S, 50 * S, 140 * S, 92 * S), fill=C_('#ffe48a')); d.polygon([(40 * S, 52 * S), (95 * S, 6 * S), (150 * S, 52 * S)], fill=C_('#3a3a66'))
    im = sprite(f, 190, 464)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([(0, 0), (190, 0), (190, 464), (0, 464)], fill=255)
    return im
def mouette():
    def f(d, S):
        d.arc((0, 10 * S, 50 * S, 50 * S), 200, 340, fill=C_('#fffaf0'), width=6 * S); d.arc((44 * S, 10 * S, 94 * S, 50 * S), 200, 340, fill=C_('#fffaf0'), width=6 * S)
    return sprite(f, 96, 40, (1, 3, 3, .12))
def tasse():
    def f(d, S):
        d.rounded_rectangle((10 * S, 20 * S, 90 * S, 110 * S), 20 * S, fill=C_('#f4c430'))
        d.arc((70 * S, 40 * S, 120 * S, 90 * S), 270, 90, fill=C_('#f4c430'), width=12 * S)
        d.ellipse((14 * S, 12 * S, 86 * S, 34 * S), fill=C_('#7a4a2a'))
        d.polygon(etoile_pts(50 * S, 66 * S, 18 * S), fill=C_('#d92f2b'))
    return sprite(f, 128, 116, (2, 4, 4, .18))
def galette():
    def f(d, S):
        d.ellipse((10 * S, 40 * S, 410 * S, 190 * S), fill=C_('#c8843c')); d.ellipse((10 * S, 20 * S, 410 * S, 170 * S), fill=C_('#e8ac52'))
        for i in range(-5, 6):
            d.line([((210 + i * 34 - 60) * S, 34 * S), ((210 + i * 34 + 60) * S, 156 * S)], fill=C_('#d9963e'), width=4 * S)
            d.line([((210 + i * 34 + 60) * S, 34 * S), ((210 + i * 34 - 60) * S, 156 * S)], fill=C_('#d9963e'), width=4 * S)
        m = Image.new('L', (420 * S, 200 * S), 0)
    im = sprite(f, 420, 200)
    a = np.array(im); mm = Image.new('L', (420, 200), 0); ImageDraw.Draw(mm).ellipse((4, 14, 416, 196), fill=255)
    a[..., 3] = np.minimum(a[..., 3], np.array(mm)); return Image.fromarray(a, 'RGBA')
def table():
    def f(d, S):
        d.rounded_rectangle((0, 0, 1500 * S, 60 * S), 20 * S, fill=C_('#fff4dc'))
        for i in range(16): d.pieslice(((i * 94) * S, 20 * S, (i * 94 + 94) * S, 100 * S), 0, 180, fill=C_('#f6d78a' if i % 2 else '#fff4dc'))
        d.rectangle((60 * S, 60 * S, 1440 * S, 230 * S), fill=C_('#a86a3a'))
    return sprite(f, 1500, 232)
def guirlande(cols):
    S = 2; im = Image.new('RGBA', (W * S, 260 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for row, (y0, amp) in enumerate(((30, 90), (10, 60))):
        pts = [(x * S, (y0 + amp * math.sin(x / W * math.pi * (2 if row else 1))) * S) for x in range(0, W + 20, 20)]
        d.line(pts, fill=(240, 225, 200, 255), width=4 * S)
        for i in range(0, 40):
            x = i * 50 + 25 + row * 25; y = y0 + amp * math.sin(x / W * math.pi * (2 if row else 1))
            d.polygon([((x - 20) * S, y * S), ((x + 20) * S, y * S), (x * S, (y + 46) * S)], fill=hexc(cols[(i + row) % len(cols)]) + (255,))
    return shadowed(grain(im.resize((W, 260), Image.LANCZOS)), 3, 6, 6, .2)
def bulle(txt, gauche=True, taille=70):
    t = text_img([txt], lora(taille), RED); w, h = t.width + 60, t.height + 24
    def f(d, S):
        x = 70 if gauche else w - 70
        d.rounded_rectangle((8 * S, 8 * S, (w - 8) * S, (h - 8) * S), 46 * S, fill=CREAM + (255,)); d.polygon([((x - 22) * S, (h - 14) * S), ((x + 24) * S, (h - 14) * S), ((x + (-44 if gauche else 44)) * S, (h + 46) * S)], fill=CREAM + (255,))
    im = sprite(f, w, h + 50); im.alpha_composite(t, (30, 12)); return im
def etincelles(fr, x, y, R, tl, n=10):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        a = i / n * 6.283 + tl * .8; q = 7 + 7 * abs(math.sin(tl * 4 + i * 1.7)); X, Y = x + math.cos(a) * R, y + math.sin(a) * R * .9
        d.polygon([(X, Y - q * 1.7), (X + q * .4, Y - q * .4), (X + q * 1.7, Y), (X + q * .4, Y + q * .4), (X, Y + q * 1.7), (X - q * .4, Y + q * .4), (X - q * 1.7, Y), (X - q * .4, Y - q * .4)], fill=C_('#ffe48a'))
def gouttes(fr, x, y, tl):
    d = ImageDraw.Draw(fr)
    for i, (dx, ph) in enumerate(((-120, 0), (130, .4), (-90, .7))):
        k = (tl * 1.6 + ph) % 1; X = x + dx * (1 + .4 * k); Y = y + 140 * k; q = 16 * (1 - .4 * k)
        d.polygon([(X, Y - q * 1.6), (X + q, Y), (X, Y + q), (X - q, Y)], fill=(120, 190, 240, int(255 * (1 - k))))

class Scenes(Base):
    def prepare(self):
        n = self.name; P = self.pal
        self.clouds = [(nuage(i, (.95, .7, .85, .6, .75)[i]), (200, 700, 1250, 1700, 2250)[i], (60, 170, 110, 230, 40)[i]) for i in range(5)]
        self.halo = sun(92, hexc('#ffd84d'), hexc('#ffc533'))
        if n == 'intro':
            self.ciel = gradient(*P['sky']); f = Image.new('RGBA', (W, H), (0, 0, 0, 0)); f.alpha_composite(bande(W, lambda x: 640 - 120 * math.exp(-((x - 1450) / 380) ** 2) - 20 * math.sin(x / 300), hexc('#a9d47a')))
            put(f, chateau_jouet(), 1450 - 335, 640 - 120 - 470)
            f.alpha_composite(bande(W, lambda x: 800 + 16 * math.sin(x / 260), hexc('#8cc865'))); f.alpha_composite(tulipes(W, 812, ['#e8406a', '#f7c83a', '#ffffff', '#f08f5a'], 3, 12, 40))
            f.alpha_composite(bande(W, lambda x: 880 + 10 * math.sin(x / 200 + 1), hexc('#79b257'))); self.fond = f
            self.dr = [drapeau('#d9473a', i * .7) for i in range(8)]
            self.title = text_img(['Le bon roi', 'Dagobert'], lora(124), RED, 10); self.sub = text_img(['Comptine à chanter ensemble'], font('Poppins-Medium.ttf', 40), INK); self.sign = paper_card(1000, 440)
        if n == 'v1':
            f = gradient('#ffe9b0', '#f7c96c'); d = ImageDraw.Draw(f)
            for j in range(9):
                for i in range(14):
                    x = i * 150 + (75 if j % 2 else 0); y = j * 120 + 40; d.polygon(etoile_pts(x, y, 16), fill=(250, 214, 120, 255))
            fen = sprite(lambda d, S: (d.rounded_rectangle((0, 0, 380 * S, 460 * S), 190 * S, fill=C_('#f4e3c3')), d.rounded_rectangle((24 * S, 24 * S, 356 * S, 460 * S), 166 * S, fill=C_('#8fd3f0')), d.rectangle((182 * S, 24 * S, 198 * S, 460 * S), fill=C_('#f4e3c3')), d.rectangle((24 * S, 250 * S, 356 * S, 266 * S), fill=C_('#f4e3c3'))), 380, 470)
            put(f, fen, 770, 110)
            lit = sprite(lambda d, S: (d.rectangle((20 * S, 0, 40 * S, 560 * S), fill=C_('#8a5a3a')), d.rectangle((420 * S, 0, 440 * S, 560 * S), fill=C_('#8a5a3a')), d.chord((0, -120 * S, 460 * S, 200 * S), 0, 180, fill=C_('#c9312c')), d.rounded_rectangle((30 * S, 330 * S, 430 * S, 470 * S), 30 * S, fill=C_('#f4f0f7')), d.rounded_rectangle((30 * S, 400 * S, 430 * S, 520 * S), 20 * S, fill=C_('#4f7fd0')), d.ellipse((50 * S, 300 * S, 190 * S, 380 * S), fill=C_('#ffffff'))), 460, 560)
            put(f, lit, 40, 330)
            f.alpha_composite(bande(W, lambda x: 860, hexc('#b07a4a')))
            tap = sprite(lambda d, S: (d.ellipse((0, 0, 1100 * S, 180 * S), fill=C_('#d9473a')), d.ellipse((60 * S, 20 * S, 1040 * S, 160 * S), fill=C_('#f1b92f')), d.ellipse((120 * S, 40 * S, 980 * S, 140 * S), fill=C_('#d9473a'))), 1100, 180, (2, 4, 6, .15))
            put(f, tap, 410, 860); self.fond = f
            self.miroir = sprite(lambda d, S: (d.ellipse((0, 0, 330 * S, 440 * S), fill=C_('#f4c430')), d.ellipse((24 * S, 24 * S, 306 * S, 416 * S), fill=C_('#cfe8f2')), d.ellipse((60 * S, 60 * S, 140 * S, 160 * S), fill=C_('#e8f6fb'))), 330, 440)
            self.bul = bulle('À l\'envers !', False); self.bul2 = bulle('Hop !', True)
        if n == 'v2':
            self.ciel = gradient(*P['sky']); LWp = LW
            loin = bande(LWp, lambda x: 600 + 6 * math.sin(x / LWp * 31.4), hexc('#bfe09a'), False)
            for i, x in enumerate(range(200, LWp, 640)): loin.alpha_composite(moulin(), (x, 600 - 296))
            self.loin = loin; self.moulins = [x for x in range(200, LWp, 640)]; self.aile = ailes(.9)
            mid = bande(LWp, lambda x: 700 + 4 * math.sin(x / 300), hexc('#9fd36f'))
            for k, (y, cols) in enumerate(((708, ['#e8406a']), (760, ['#f7c83a']), (812, ['#f08f5a', '#ffffff']))): mid.alpha_composite(tulipes(LWp, y, cols, 10 + k, 11 + k * 3, 26 + k * 6))
            self.mid = mid
            route = bande(LWp, lambda x: 860, hexc('#79b257')); d = ImageDraw.Draw(route)
            d.rectangle((0, 900, LWp, 1080), fill=C_('#f3dfb0')); r = np.random.default_rng(5)
            for _ in range(120): x, y, q = r.uniform(0, LWp), r.uniform(920, 1070), r.uniform(5, 12); d.ellipse((x - q * 1.5, y - q * .7, x + q * 1.5, y + q * .7), fill=C_('#e2c690'))
            self.route = route; self.bul = bulle('Ma couronne !', False, 62)
        if n == 'inter':
            f = gradient('#f7d6a8', '#eab27a'); d = ImageDraw.Draw(f)
            for i in range(0, W, 120): d.rectangle((i, 0, i + 60, 760), fill=(240, 196, 140, 255))
            f.alpha_composite(bande(W, lambda x: 760, hexc('#8a5a3a')))
            dam = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dam)
            for j in range(4):
                for i in range(-2, 22):
                    y0 = 790 + j * 75; sk = (j * 75) * .5
                    if (i + j) % 2 == 0: dd.polygon([(i * 100 - sk * (i - 9.6) / 10, y0), ((i + 1) * 100 - sk * (i - 8.6) / 10, y0), ((i + 1) * 100 - (sk + 37) * (i - 8.6) / 10, y0 + 75), (i * 100 - (sk + 37) * (i - 9.6) / 10, y0 + 75)], fill=C_('#fff4dc'))
            f.alpha_composite(grain_large(dam)); self.fond = f
            self.portes = [porte(k / 6) for k in range(7)]
            self.titre = text_img(['La course des portes'], lora(84), RED); self.carte = paper_card(self.titre.width + 40, 150)
        if n == 'v3':
            f = gradient(*P['sky']); put(f, sun(170, hexc('#ffb347')), 760, 330); self.ciel = f
            self.phare = phare(); self.bateau = bateau(); self.tasse = tasse(); self.mou = mouette()
            self.ponton = sprite(lambda d, S: (d.rectangle((0, 0, 420 * S, 40 * S), fill=C_('#a86a3a')), [d.rectangle(((30 + i * 120) * S, 40 * S, (52 + i * 120) * S, 300 * S), fill=C_('#7a4a2a')) for i in range(4)]), 420, 300)
            self.bul = bulle('Le roi boit !', True); self.bul2 = bulle('Oh !', False)
        if n in ('v4', 'outro'):
            f = gradient('#5b3f7e', '#c26f8a'); d = ImageDraw.Draw(f)
            for i in range(0, W, 240): d.rectangle((i + 40, 120, i + 200, 520), fill=(110, 80, 140, 255)); d.rounded_rectangle((i + 52, 132, i + 188, 508), 68, fill=(42, 34, 90, 255))
            st = np.random.default_rng(3).uniform(0, 1, (60, 3))
            for x, y, s in st:
                i = int(x * 8); xx = i * 240 + 52 + 10 + (x * 8 - i) * 116; yy = 150 + y * 340; q = 2 + 3 * s; d.ellipse((xx - q, yy - q, xx + q, yy + q), fill=(255, 245, 205, 255))
            f.alpha_composite(bande(W, lambda x: 760, hexc('#6a3f5a'))); self.fond = f
            self.guir = guirlande(['#ef3b34', '#f1b92f', '#7ccc6b', '#fff4dc', '#5aa9d6']); self.table = table(); self.gal = galette(); self.conf = Confetti()
            self.bul = bulle('Encore !', True)
            self.bye = text_img(['À bientôt !'], lora(120), RED); self.credit = text_img(['Comptine traditionnelle française · Arrangement original'], font('Poppins-Medium.ttf', 32), INK); self.card2 = paper_card(1160, 290)
    # --- petits assemblages
    def perso(self, fr, key, x, foot, t, b, **k):
        k.setdefault('hop', 34); draw_char(fr, key, x, foot, t, b / T3, **k)
    def entree(self, fr, b, prev): sweep(fr, 1 - b / 1.5, hexc(SW[prev]), rev=True)
    def sortie(self, fr, b):
        if self.name != 'outro': sweep(fr, (b - (self.len - 1.5)) / 1.5, hexc(SW[self.name]))
    # --- intro : le château de jouets
    def do_intro(self, fr, t, tl, b):
        fr.alpha_composite(self.ciel); put(fr, self.halo.rotate(tl * 9, Image.BILINEAR), 120, 30)
        for c, x, y in self.clouds: put(fr, c, (x + tl * 18) % (W + 600) - 460, y * .7)
        fr.alpha_composite(self.fond)
        for i, (x, y) in enumerate(((1172, 220), (1409, 150), (1690, 205))): put(fr, self.dr[int(tl * 6 + i * 3) % 8], x, y - 98)
        k = ease((b - 2) / 12)
        self.perso(fr, 'roi', -250 + 600 * k, 975, t, b, hop=34 if 0 < k < 1 else 14, R=180, sing=b > 26 and int(b / 3) % 2 == 0)
        self.perso(fr, 'lapin', W + 200 - 560 * ease((b - 8) / 12), 940, t, b, hop=40, phase=.5, R=170)
        k = back((b - 1) / 4.5)
        if k > 0:
            sy = 70 - (1 - k) * 900 + 6 * math.sin(tl * 2); X = 820
            put(fr, self.sign, X - self.sign.width / 2, sy); put(fr, self.title, X - self.title.width / 2, sy + 50); put(fr, self.sub, X - self.sub.width / 2, sy + 352)
        if b < 2: put_fade(fr, 1 - b / 2)
        self.sortie(fr, b)
    # --- v1 : la culotte à l'envers dans la chambre royale
    def do_v1(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); sing = self.ly.singing(b)
        envers = b < 64
        tour = clamp((b - 61) / 4)   # le roi tourne sur lui-même pour remettre sa culotte
        put(fr, self.miroir, 1520, 200)
        rk = 'roi_envers' if envers else 'roi'
        sx = abs(math.cos(tour * math.pi * 2)) if 0 < tour < 1 else 1
        # reflet dans le miroir
        s = char(rk, False, False, 120); s = s.transpose(Image.FLIP_LEFT_RIGHT); s = s.resize((int(s.width * .62), int(s.height * .62)), Image.BILINEAR)
        m = Image.new('L', (330, 440), 0); ImageDraw.Draw(m).ellipse((24, 24, 306, 416), fill=255)
        ref = Image.new('RGBA', (330, 440), (0, 0, 0, 0)); ref.alpha_composite(s, (int(165 - s.width / 2), int(300 - s.height * .62)))
        a = np.array(ref); a[..., 3] = (a[..., 3] * (np.array(m) / 255.) * .8).astype(np.uint8); put(fr, Image.fromarray(a, 'RGBA'), 1520, 200)
        x_roi = 700
        if sx < 1:
            sp = char(rk, False, sing, 180); w = max(2, int(sp.width * max(.06, sx)))
            im = sp.resize((w, sp.height), Image.BILINEAR); put(fr, im, x_roi - w / 2, 872 - int(sp.height * .9))
        else: self.perso(fr, rk, x_roi, 872, t, b, hop=30 if b < 24 or b > 66 else 10, R=180, sing=sing and (b < 24 or b > 59))
        ke = ease((b - 22) / 6); xe = W + 260 - 880 * ke
        self.perso(fr, 'eloi', xe, 872, t, b, hop=30 if 0 < ke < 1 else 8, phase=.5, R=180, sing=sing and 24 < b < 50)
        kb = back((b - 43) / 2) * (1 - ease((b - 56) / 2))
        if b > 43 and kb > 0: put_c(fr, self.bul, xe - 330, 400, kb, 3 * math.sin(tl * 5))
        kb = back((b - 65) / 2) * (1 - ease((b - 72) / 1.5))
        if b > 65 and kb > 0: put_c(fr, self.bul2, x_roi + 60, 440, kb)
        if b > 65: etincelles(fr, x_roi, 720, 240, tl, 10)
        self.ly.draw(fr, b); self.entree(fr, b, 'intro'); self.sortie(fr, b)
    # --- v2 : la plaine d'Anvers, un lapin court après le roi
    def do_v2(self, fr, t, tl, b):
        stop = 66; v = 26.; off = v * min(b, stop) + v * 4 * ease((b - stop) / 4) * 0
        fr.alpha_composite(self.ciel); put(fr, self.halo.rotate(tl * 9, Image.BILINEAR), 1560, 20)
        for c, x, y in self.clouds: put(fr, c, (x - tl * 14 - off * .08) % (W + 600) - 460, y * .8)
        lo = off * .25; blit_scroll(fr, self.loin, lo)
        for x in self.moulins:
            for xx in (x - lo % LW, x - lo % LW + LW):
                if -200 < xx < W + 200: put_c(fr, self.aile.rotate(tl * 60 + x, Image.BILINEAR), xx + 90, 600 - 296 + 120)
        blit_scroll(fr, self.mid, off * .6); blit_scroll(fr, self.route, off)
        sing = self.ly.singing(b); fin = b >= stop
        xr = 1150 if not fin else 1150 - 40 * ease((b - stop) / 3)
        xl = 520 if not fin else 520 + 260 * ease((b - stop) / 3)
        hop = 44 if not fin else 16
        self.perso(fr, 'roi_nu' if not fin or b < stop + 3 else 'roi', xr, 880, t, b, hop=hop, R=170, sing=sing, tilt=-6 if not fin else 0)
        if b > 42 and b < 56: gouttes(fr, xr, 500, tl)
        self.perso(fr, 'lapin', xl, 890, t, b, hop=hop + 10, phase=.5, R=160, tilt=-8 if not fin else 0)
        if not fin or b < stop + 3:
            p = (b / T3 + .5) % 1; y = (hop + 10) * 4 * p * (1 - p)
            # la couronne que le lapin rapporte
            sp = Image.new('RGBA', (160, 120), (0, 0, 0, 0)); dd = ImageDraw.Draw(sp); couronne_dessin(dd, 80, 110, 160); put(fr, shadowed(sp, 2, 4, 4, .2), xl + 30, 890 - y - 300)
        kb = back((b - 4) / 2) * (1 - ease((b - 18) / 2))
        if b > 4 and kb > 0: put_c(fr, self.bul, xr + 40, 520, kb)
        # Éloi vole au-dessus d'eux
        xe = -200 + 1800 * ease((b - 22) / 8); ye = 300 + 26 * math.sin(tl * 3)
        if b > 20: self.perso(fr, 'eloi', xe, ye + 200, t, b, hop=0, R=130, sing=sing and 24 < b < 50, tilt=8 * math.sin(tl * 6))
        if fin: etincelles(fr, xr, 600, 220, tl, 9)
        self.ly.draw(fr, b); self.entree(fr, b, 'v1'); self.sortie(fr, b)
    # --- interlude inédit : la course des portes
    def do_inter(self, fr, t, tl, b):
        fr.alpha_composite(self.fond)
        xs = [250, 730, 1210, 1690]; who = ['roi', 'lapin', 'eloi', 'lapin', 'roi', 'eloi', 'lapin', 'roi']; ordre = [0, 2, 1, 3, 2, 0, 3, 1]
        bar = int(b // 6); ph = (b % 6) / 6
        final = b >= 42
        for i, x in enumerate(xs):
            o = 0.
            if final: o = ease((b - 42) / 1.5) if i < 3 else 0.
            elif ordre[bar % 8] == i: o = math.sin(math.pi * clamp(ph * 1.25))
            pid = int(round(o * 6)); put(fr, self.portes[pid], x - 130, 760 - 420)
            if o > .3:
                k = clamp((o - .3) / .5)
                if final: key = ['roi', 'eloi', 'lapin', 'roi_nu'][i] if i != 3 else 'eloi'
                else: key = who[bar % 8]
                if final: key = ['roi', 'lapin', 'eloi', 'lapin'][i]
                self.perso(fr, key, x, 760 + (1 - k) * 60, t, b, hop=10, R=130, phase=i * .3, sing=k > .9 and int(b) % 2 == 0)
        # le personnage qui court dans le couloir entre deux portes
        if not final:
            a = ordre[bar % 8]; nb = ordre[(bar + 1) % 8]; kk = ease(clamp((ph - .55) / .45))
            if kk > 0 and bar < 7:
                key = who[(bar + 1) % 8]; x = xs[a] + (xs[nb] - xs[a]) * kk
                self.perso(fr, key, x, 1000, t, b, hop=40, R=120, tilt=-10 if xs[nb] > xs[a] else 10)
        k = back((b - 1) / 3) * (1 - ease((b - 40) / 2))
        if k > 0:
            y = 40 - (1 - k) * 300; put(fr, self.carte, (W - self.carte.width) / 2, y); put(fr, self.titre, (W - self.titre.width) / 2, y + 22)
        self.entree(fr, b, 'v2'); self.sortie(fr, b)
    # --- v3 : le roi prend la mer au soleil couchant
    def do_v3(self, fr, t, tl, b):
        fr.alpha_composite(self.ciel); d = ImageDraw.Draw(fr)
        put(fr, self.phare, 1640, 600 - 464 + 40)
        for i in range(3):
            xx = (300 + i * 420 + tl * 60 * (1 + i * .3)) % (W + 300) - 150; put(fr, self.mou, xx, 160 + i * 70 + 12 * math.sin(tl * 2 + i))
        sing = self.ly.singing(b)
        # mer : bandes de vagues
        cols = ['#5b7fc7', '#4a6ab4', '#3d5aa0']
        vague = clamp(1 - abs(b - 46) / 5) * 1.0
        roll = 6 * math.sin(tl * 1.6) + 16 * vague * math.sin(tl * 5)
        kb = ease((b - 6) / 14); bx = 760 + 320 * kb; by = 690 + 10 * math.sin(tl * 1.6) - 30 * vague * abs(math.sin(tl * 5))
        for j, c in enumerate(cols[:1]):
            y0 = 640; pts = [(0, H)] + [(x, y0 + 10 * math.sin(x / 90 + tl * 2)) for x in range(0, W + 20, 20)] + [(W, H)]; d.polygon(pts, fill=C_(c))
        # bateau + passagers
        boat = Image.new('RGBA', (700, 760), (0, 0, 0, 0)); sp = char('roi', False, sing, 120); boat.alpha_composite(sp.resize((int(sp.width * .9), int(sp.height * .9))), (60, 345))
        if b > 59:
            ku = ease((b - 59) / 2); boat.alpha_composite(self.tasse.rotate(-30 * ku, expand=True), (270, int(520 - 70 * ku)))
        boat.alpha_composite(self.bateau, (130, 330))
        rb = boat.rotate(roll, Image.BICUBIC); put(fr, rb, bx - 350, by - 600)
        # ponton et Éloi
        put(fr, self.ponton, -40, 700)
        for j, c in enumerate(cols[1:]):
            y0 = 790 + j * 110; pts = [(0, H)] + [(x, y0 + 14 * math.sin(x / 70 - tl * (2.4 + j)) + 10 * vague * math.sin(x / 40 + tl * 6)) for x in range(0, W + 20, 20)] + [(W, H)]; d.polygon(pts, fill=C_(c))
            for x in range(0, W, 140): xx = (x + tl * 40 * (j + 1)) % W; yy = y0 + 14 * math.sin(xx / 70 - tl * (2.4 + j)); d.arc((xx - 30, yy - 8, xx + 30, yy + 18), 200, 340, fill=C_('#cfe0ff'), width=5)
        inq = 40 < b < 52
        self.perso(fr, 'eloi_inquiet' if inq else 'eloi', 200, 716, t, b, hop=6 if inq else 22, R=150, sing=sing and 24 < b < 50, tilt=6 * math.sin(tl * 8) if inq else 0)
        if b > 18: self.perso(fr, 'lapin', 330, 716, t, b, hop=26, phase=.5, R=130)
        k = back((b - 44) / 2) * (1 - ease((b - 54) / 2))
        if b > 44 and k > 0: put_c(fr, self.bul2, 330, 360, k)
        k = back((b - 62) / 2) * (1 - ease((b - 73) / 1.5))
        if b > 62 and k > 0: put_c(fr, self.bul, 470, 330, k, 3 * math.sin(tl * 4))
        self.ly.draw(fr, b); self.entree(fr, b, 'inter'); self.sortie(fr, b)
    # --- v4 : la fête de la galette, la culotte repart à l'envers
    def salle(self, fr, tl, b):
        fr.alpha_composite(self.fond); put(fr, self.guir, 0, 8)
    def do_v4(self, fr, t, tl, b):
        self.salle(fr, tl, b); sing = self.ly.singing(b)
        envers = b < 64; tour = clamp((b - 61) / 4); sx = abs(math.cos(tour * math.pi * 2)) if 0 < tour < 1 else 1
        put(fr, self.table, (W - 1500) / 2, 600)
        put(fr, self.gal, 1300, 470 + 4 * math.sin(tl * 2))
        rk = 'roi_papier' if envers else 'roi_papier_ok'
        if sx < 1:
            sp = char(rk, False, sing, 180); w = max(2, int(sp.width * max(.06, sx))); put(fr, sp.resize((w, sp.height), Image.BILINEAR), 760 - w / 2, 880 - int(sp.height * .9))
        else: self.perso(fr, rk, 760, 880, t, b, hop=36, R=180, sing=sing)
        self.perso(fr, 'eloi', 1130, 880, t, b, hop=30, phase=.33, R=170, sing=sing and 24 < b < 58)
        self.perso(fr, 'lapin_roi', 400, 890, t, b, hop=40, phase=.66, R=160)
        if b > 66: etincelles(fr, 760, 660, 240, tl, 10)
        self.conf.draw(fr, tl, clamp(b / 10) * .8)
        self.ly.draw(fr, b); self.entree(fr, b, 'v3'); self.sortie(fr, b)
    # --- fin
    def do_outro(self, fr, t, tl, b):
        self.salle(fr, tl, b); calm = b > 30
        put(fr, self.table, (W - 1500) / 2, 640)
        self.perso(fr, 'lapin_roi', 520, 960, t, b, hop=0 if calm else 30, phase=.5, R=160)
        self.perso(fr, 'roi_papier_ok', 960, 950, t, b, hop=0 if calm else 34, R=180, tilt=5 * math.sin(tl * 3))
        self.perso(fr, 'eloi', 1400, 950, t, b, hop=0 if calm else 28, phase=.3, R=170, tilt=-5 * math.sin(tl * 3))
        self.conf.draw(fr, tl, .5)
        k = back((b - 1) / 4.5); sy = 70 + (1 - k) * -700
        put(fr, self.card2, (W - self.card2.width) / 2, sy); put(fr, self.bye, (W - self.bye.width) / 2, sy + 52); put(fr, self.credit, (W - self.credit.width) / 2, sy + 222)
        self.entree(fr, b, 'v4'); end = self.tend - t
        if end < .9: put_fade(fr, 1 - end / .9, CREAM)
