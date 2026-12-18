# Scènes de « En passant par la Lorraine » : Margot la petite ânesse marche en sabots parmi les mirabelliers.
# Trois coqs capitaines la traitent de « vilaine » ; un prince faon, arrivé en carrosse-mirabelle, lui offre
# un bouquet de marjolaine. Elle le plante sur la plaine, il fleurit, et Margot devient reine.
import papier
from papier import *
from papier import Scenes as Base

def C_(h, a=255): return hexc(h) + (a,)
def foncer(c, k=.15): return lerp(c, (30, 15, 40), k)

# ---------- Outils de dessin ----------
def rond(cx, cy, R):
    return [(cx + R * 1.02 * math.sin(i / 200 * 2 * math.pi), cy - R * .96 * math.cos(i / 200 * 2 * math.pi)) for i in range(200)]
def sprite(fn, w, h, sh=(4, 8, 7, .24), S=2):
    im = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), S)
    im = grain(im.resize((int(w), int(h)), Image.LANCZOS))
    return shadowed(im, *sh) if sh else im
def gradient(top, bot, k=1.1):
    a, b = np.array(hexc(top), np.float32), np.array(hexc(bot), np.float32)
    t = np.linspace(0, 1, H)[:, None, None] ** k
    return grain(Image.fromarray(np.repeat(a * (1 - t) + b * t, W, 1).astype(np.uint8), 'RGB').convert('RGBA'))
def put_c(fr, s, x, y, k=1., ang=0):
    if k <= .02: return
    if k != 1: s = s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.BILINEAR)
    if ang: s = s.rotate(ang, Image.BICUBIC, expand=True)
    put(fr, s, x - s.width / 2, y - s.height / 2)
def put_b(fr, s, x, y, k=1., ang=0):
    """Pose un sprite par le bas, à l'échelle k."""
    if k <= .02: return
    if k != 1: s = s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.BILINEAR)
    if ang: s = s.rotate(ang, Image.BICUBIC, expand=True)
    put(fr, s, x - s.width / 2, y - s.height)
def bande(w, fn, col, sh=True):
    """Couche de terrain : fn(x) donne la hauteur du bord supérieur."""
    im = Image.new('RGBA', (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, H)] + [(x, fn(x)) for x in range(0, w + 8, 8)] + [(w, H)], fill=col + (255,))
    im = grain_large(im)
    return shadowed(im, 0, -5, 7, .16) if sh else im
def grain_large(im):
    a = np.array(im).astype(np.float32); g = np.tile(GRAIN, (1, im.width // GRAIN.shape[1] + 1))[:im.height, :im.width]
    a[..., :3] = np.clip(a[..., :3] * g[..., None], 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')

# ---------- Personnages ----------
def eyes(d, cx, cy, Rs, blink):
    ex, ey = Rs * .36, cy - Rs * .1
    for sg in (-1, 1):
        X = cx + sg * ex
        if blink: d.arc((X - Rs * .17, ey - Rs * .1, X + Rs * .17, ey + Rs * .16), 200, 340, fill=INK + (255,), width=int(Rs * .05))
        else:
            d.ellipse((X - Rs * .18, ey - Rs * .23, X + Rs * .18, ey + Rs * .23), fill=(255, 255, 255, 255))
            d.ellipse((X - Rs * .115, ey - Rs * .13, X + Rs * .115, ey + Rs * .16), fill=INK + (255,))
            d.ellipse((X - Rs * .05, ey - Rs * .09, X + Rs * .03, ey - Rs * .01), fill=(255, 255, 255, 255))
        d.ellipse((X + sg * Rs * .2 - Rs * .13, ey + Rs * .28, X + sg * Rs * .2 + Rs * .13, ey + Rs * .41), fill=(255, 120, 120, 140))
def bouche(d, cx, my, Rs, ouverte, triste=False):
    if ouverte: d.ellipse((cx - Rs * .14, my - Rs * .06, cx + Rs * .14, my + Rs * .2), fill=(120, 26, 38, 255)); d.ellipse((cx - Rs * .08, my + Rs * .07, cx + Rs * .08, my + Rs * .19), fill=(238, 96, 96, 255))
    elif triste: d.arc((cx - Rs * .18, my, cx + Rs * .18, my + Rs * .26), 205, 335, fill=INK + (255,), width=int(Rs * .05))
    else: d.arc((cx - Rs * .2, my - Rs * .18, cx + Rs * .2, my + Rs * .13), 25, 155, fill=INK + (255,), width=int(Rs * .05))
def sabot_pts(x, y, L, sg=1):
    """Sabot de bois vu de côté, pointe relevée vers sg ; (x, y) = milieu de la semelle, L = longueur."""
    p = [(-.5, 0), (-.5, -.3), (-.44, -.42), (-.3, -.44), (-.12, -.38), (.02, -.36), (.2, -.34), (.36, -.34), (.5, -.46), (.56, -.44), (.55, -.28), (.46, -.1), (.32, 0)]
    return [(x + sg * a * L, y + b * L) for a, b in p]
def sabot_dessin(d, x, y, L, sg, col):
    d.polygon(sabot_pts(x, y, L, sg), fill=col + (255,))
    d.ellipse((x + sg * (-.28) * L - .17 * L, y - .47 * L, x + sg * (-.28) * L + .17 * L, y - .37 * L), fill=foncer(col, .45) + (255,))
    d.arc((x - .02 * L, y - .36 * L, x + .3 * L, y - .1 * L) if sg > 0 else (x - .3 * L, y - .36 * L, x + .02 * L, y - .1 * L), 200, 340, fill=foncer(col, .25) + (255,), width=max(2, int(L * .035)))
    d.rectangle((x - .42 * L, y - .05 * L, x + .3 * L, y) if sg > 0 else (x - .3 * L, y - .05 * L, x + .42 * L, y), fill=foncer(col, .3) + (255,))
def creature(R, c1, c2, blink, back, front, feet=False):
    body = apple(R, c1, c2, False, feet=feet, leaf=False, tige=False, contour=rond)
    w0, h0 = body.size; S = 3; w, h = w0, h0
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); cx, cy = w * S / 2, h * .54 * S; Rs = R * S
    for k, fn in enumerate((back, front)):
        if k == 1: out.alpha_composite(body)
        l = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(l); fn(d, cx, cy, Rs)
        l = grain(l.resize((w, h), Image.LANCZOS)); out.alpha_composite(shadowed(l, 2, 4, 4, .2))
        if k == 1:
            l = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); eyes(ImageDraw.Draw(l), cx, cy, Rs, blink); out.alpha_composite(l.resize((w, h), Image.LANCZOS))
    return out

def fleurette(d, x, y, q, col):
    for i in range(5):
        a = i / 5 * 6.283 - 1.57; d.ellipse((x + math.cos(a) * q * .62 - q * .5, y + math.sin(a) * q * .62 - q * .5, x + math.cos(a) * q * .62 + q * .5, y + math.sin(a) * q * .62 + q * .5), fill=col + (255,))
    d.ellipse((x - q * .34, y - q * .34, x + q * .34, y + q * .34), fill=C_('#fff0b0'))
MAUVES = ['#d58be0', '#b574d6', '#f0a6dc', '#9c6bd0', '#f3c0e6']

# Margot, petite ânesse gris-mauve : longues oreilles, foulard rouge à pois, sabots jaunes
def margot(blink, mouth, R, humeur='gaie', reine=False):
    R = int(R * .9); c1, c2 = hexc('#bdb6cf'), hexc('#7f7598'); bas = humeur == 'triste'
    def back(d, cx, cy, Rs):
        for sg in (-1, 1):
            x0, y0 = cx + sg * Rs * .48, cy - Rs * .7
            x1, y1 = (cx + sg * Rs * 1.3, cy - Rs * .25) if bas else (cx + sg * Rs * .78, cy - Rs * 1.42)
            for q, col, k in ((.23, c2, 1.), (.13, hexc('#f2b9c4'), .9)):
                for i in range(26):
                    a = i / 25 * k; qq = Rs * q * (.75 + .5 * math.sin(a * 3.0)) * (1 - .55 * max(0, a - .7))
                    x, y = x0 + (x1 - x0) * a + (sg * Rs * .1 * math.sin(a * 3.14) if not bas else 0), y0 + (y1 - y0) * a - (Rs * .18 * math.sin(a * 3.14) if bas else 0)
                    d.ellipse((x - qq, y - qq, x + qq, y + qq), fill=col + (255,))
        for sg in (-1, 1): sabot_dessin(d, cx + sg * Rs * .42, cy + Rs * 1.12, Rs * .74, sg, hexc('#f2c14b'))
    def front(d, cx, cy, Rs):
        for i, (x, y, q) in enumerate([(-.16, -.9, .17), (.02, -.98, .2), (.18, -.88, .16), (.04, -.78, .16)]):
            d.ellipse((cx + (x - q) * Rs, cy + (y - q) * Rs, cx + (x + q) * Rs, cy + (y + q) * Rs), fill=C_('#5b4f78'))
        d.ellipse((cx - Rs * .5, cy + Rs * .1, cx + Rs * .5, cy + Rs * .74), fill=C_('#efe9f2'))
        for sg in (-1, 1): d.ellipse((cx + sg * Rs * .17 - Rs * .045, cy + Rs * .21, cx + sg * Rs * .17 + Rs * .045, cy + Rs * .31), fill=C_('#7f7598'))
        bouche(d, cx, cy + Rs * .43, Rs, mouth, bas)
        r = hexc('#d92f2b')
        d.polygon([(cx - Rs * .72, cy + Rs * .68), (cx + Rs * .72, cy + Rs * .68), (cx + Rs * .5, cy + Rs * .84), (cx, cy + Rs * 1.1), (cx - Rs * .5, cy + Rs * .84)], fill=r + (255,))
        for x, y in ((-.42, .76), (-.14, .78), (.14, .78), (.42, .76), (0, .95)): d.ellipse((cx + (x - .04) * Rs, cy + (y - .04) * Rs, cx + (x + .04) * Rs, cy + (y + .04) * Rs), fill=CREAM + (255,))
        if reine:
            for i in range(9):
                a = math.pi * (1.16 + .68 * i / 8); x, y = cx + math.cos(a) * Rs * .92, cy + math.sin(a) * Rs * .95
                d.ellipse((x - Rs * .16, y - Rs * .06, x + Rs * .1, y + Rs * .12), fill=C_('#5f9d4c'))
            for i in range(8):
                a = math.pi * (1.18 + .64 * i / 7); fleurette(d, cx + math.cos(a) * Rs * .95, cy + math.sin(a) * Rs * .98, Rs * .15, hexc(MAUVES[i % 5]))
    return creature(R, c1, c2, blink, back, front)

# Les trois capitaines : coqs en uniforme bleu, bicorne et queue en panache
def coq(c1, c2, queue):
    def f(blink, mouth, R):
        R = int(R * .78); a, b = hexc(c1), hexc(c2)
        def back(d, cx, cy, Rs):
            for i, q in enumerate(queue):
                x, y = cx + Rs * .68, cy + Rs * .1
                for k in range(18):
                    t = k / 17; X = x + Rs * (.1 + .12 * i) * t; Y = y - Rs * (.92 - i * .25) * t; qq = Rs * .16 * (1 - .35 * t)
                    d.ellipse((X - qq + Rs * .2 * t * t, Y - qq, X + qq + Rs * .2 * t * t, Y + qq), fill=C_(q))
            d.ellipse((cx - Rs * 1.12, cy - Rs * .1, cx - Rs * .6, cy + Rs * .62), fill=b + (255,))
        def front(d, cx, cy, Rs):
            u = hexc('#2f5fa6')
            d.chord((cx - Rs * 1.02, cy - Rs * .96, cx + Rs * 1.02, cy + Rs * .96), 24, 156, fill=u + (255,))
            d.polygon([(cx - Rs * .78, cy + Rs * .42), (cx - Rs * .56, cy + Rs * .42), (cx + Rs * .46, cy + Rs * .82), (cx + Rs * .3, cy + Rs * .9)], fill=CREAM + (255,))
            for x in (.1, .34): d.ellipse((cx + (x - .05) * Rs, cy + Rs * .5, cx + (x + .05) * Rs, cy + Rs * .6), fill=GOLD + (255,))
            for sg in (-1, 1): d.ellipse((cx + sg * Rs * .09 - Rs * .1, cy + Rs * .27, cx + sg * Rs * .09 + Rs * .1, cy + Rs * .55), fill=RED + (255,))
            if mouth: d.polygon([(cx - Rs * .2, cy + Rs * .2), (cx + Rs * .2, cy + Rs * .2), (cx, cy + Rs * .46)], fill=C_('#d98a1e'))
            d.polygon([(cx - Rs * .24, cy + Rs * .16), (cx, cy + Rs * .04), (cx + Rs * .24, cy + Rs * .16), (cx, cy + Rs * .32)], fill=C_('#f6b233'))
            n = hexc('#27335c'); pts = []
            for i in range(31):
                t = i / 30; pts.append((cx + (t * 2 - 1) * Rs * .98, cy - Rs * (.5 + .52 * math.sin(t * math.pi) ** .8)))
            for i in range(31):
                t = 1 - i / 30; pts.append((cx + (t * 2 - 1) * Rs * .98, cy - Rs * (.5 + .06 * math.sin(t * math.pi))))
            for i, x in enumerate((-.16, 0, .16)): d.ellipse((cx + (x - .12) * Rs, cy - Rs * (1.2 - abs(x) * .4), cx + (x + .12) * Rs, cy - Rs * .9), fill=RED + (255,))
            d.polygon(pts, fill=n + (255,)); d.line(pts[:31], fill=GOLD + (255,), width=int(Rs * .05), joint='curve')
            for q, col in ((.15, CREAM), (.09, RED)): d.ellipse((cx - Rs * q, cy - Rs * (.78 + q), cx + Rs * q, cy - Rs * (.78 - q)), fill=col + (255,))
        return creature(R, a, b, blink, back, front, feet=True)
    return f

# Le prince Mirabel, faon à la cape bleue et à la couronne d'or
def prince(blink, mouth, R):
    R = int(R * .84); c1, c2 = hexc('#f0b374'), hexc('#bd763a')
    def back(d, cx, cy, Rs):
        d.polygon([(cx - Rs * .7, cy + Rs * .1), (cx + Rs * .7, cy + Rs * .1), (cx + Rs * 1.25, cy + Rs * 1.1), (cx - Rs * 1.25, cy + Rs * 1.1)], fill=C_('#3567b8'))
        for x in (-1.0, -.78, .78, 1.0): d.ellipse((cx + (x - .05) * Rs, cy + Rs * (.8 + .1 * abs(x)), cx + (x + .05) * Rs, cy + Rs * (.9 + .1 * abs(x))), fill=GOLD + (255,))
        for sg in (-1, 1):
            for q, col in ((1, c2), (.6, hexc('#ffe0c0'))):
                x, y = cx + sg * Rs * .98, cy - Rs * .5
                d.polygon([(x - sg * Rs * .34, y - Rs * .16 * q), (x + sg * Rs * .05, y - Rs * .24 * q), (x + sg * Rs * .34 * q, y - Rs * .16 * q), (x + sg * Rs * .06, y + Rs * .17 * q), (x - sg * Rs * .3, y + Rs * .2 * q)], fill=col + (255,))
            d.line([(cx + sg * Rs * .4, cy - Rs * .8), (cx + sg * Rs * .52, cy - Rs * 1.22)], fill=C_('#8a5a34'), width=int(Rs * .1))
            d.line([(cx + sg * Rs * .48, cy - Rs * 1.04), (cx + sg * Rs * .68, cy - Rs * 1.16)], fill=C_('#8a5a34'), width=int(Rs * .08))
    def front(d, cx, cy, Rs):
        for x, y, q in ((-.72, .2, .06), (-.6, .42, .05), (.72, .2, .06), (.6, .42, .05), (-.66, -.46, .05), (.66, -.46, .05), (-.8, -.1, .045), (.8, -.1, .045)):
            d.ellipse((cx + (x - q) * Rs, cy + (y - q) * Rs, cx + (x + q) * Rs, cy + (y + q) * Rs), fill=CREAM + (255,))
        d.ellipse((cx - Rs * .36, cy + Rs * .12, cx + Rs * .36, cy + Rs * .68), fill=C_('#ffe9cf'))
        d.ellipse((cx - Rs * .11, cy + Rs * .13, cx + Rs * .11, cy + Rs * .28), fill=INK + (255,)); bouche(d, cx, cy + Rs * .4, Rs, mouth)
        y0 = cy - Rs * .7; w = .42
        d.polygon([(cx - Rs * w, y0), (cx - Rs * (w + .06), y0 - Rs * .42), (cx - Rs * .2, y0 - Rs * .2), (cx, y0 - Rs * .52), (cx + Rs * .2, y0 - Rs * .2), (cx + Rs * (w + .06), y0 - Rs * .42), (cx + Rs * w, y0)], fill=GOLD + (255,))
        for x, y, c in ((0, .52, RED), (-w - .06, .42, hexc('#4f8fd6')), (w + .06, .42, hexc('#4f8fd6'))): d.ellipse((cx + (x - .07) * Rs, y0 - (y + .07) * Rs, cx + (x + .07) * Rs, y0 - (y - .07) * Rs), fill=c + (255,))
        d.rectangle((cx - Rs * w, y0 - Rs * .08, cx + Rs * w, y0 + Rs * .04), fill=C_('#d99a1c'))
        d.polygon([(cx - Rs * .12, cy + Rs * .8), (cx - Rs * .3, cy + Rs * .68), (cx - Rs * .3, cy + Rs * .92)], fill=GOLD + (255,)); d.polygon([(cx + Rs * .12, cy + Rs * .8), (cx + Rs * .3, cy + Rs * .68), (cx + Rs * .3, cy + Rs * .92)], fill=GOLD + (255,))
        d.ellipse((cx - Rs * .12, cy + Rs * .7, cx + Rs * .12, cy + Rs * .9), fill=C_('#d99a1c'))
    return creature(R, c1, c2, blink, back, front, feet=True)

PERSOS['margot'] = margot
PERSOS['margot_triste'] = lambda b, m, R: margot(b, m, R, 'triste')
PERSOS['margot_reine'] = lambda b, m, R: margot(b, m, R, 'gaie', True)
PERSOS['cap0'] = coq('#f3ead8', '#cdb796', ['#2f7d6b', '#1f5a66', '#d0452f'])
PERSOS['cap1'] = coq('#e3763a', '#a8431f', ['#2b4d7c', '#2f7d6b', '#f1b92f'])
PERSOS['cap2'] = coq('#8f8fa8', '#56566f', ['#b8352c', '#f1b92f', '#2f7d6b'])
PERSOS['prince'] = prince
CAPS = ['cap0', 'cap1', 'cap2']

# ---------- Décors ----------
PAL['lorraine'] = dict(sky=('#6cc3ea', '#fdf3cf'), hills=('#b9d98a', '#93c765', '#7cb552'), canopy=('#5a9c48', '#74b455', '#468a41'), trunk='#7d5638')
PAL['porte'] = dict(PAL['lorraine'], sky=('#8fd0e6', '#fff2d2'))
PAL['jardin'] = dict(sky=('#f58f7c', '#ffe3a6'), hills=('#d9a56a', '#a9a05a', '#8c9a50'), canopy=('#6f8a41', '#8a9c48', '#5b7638'), trunk='#6a4632')
PAL['scene'] = dict(PAL['lorraine'], sky=('#4b2350', '#8a3b63'))
PAL['plaine'] = dict(PAL['lorraine'], sky=('#a9dff0', '#fff6da'))
PAL['lilas'] = dict(sky=('#7a68c2', '#ffc9b4'), hills=('#9d8ccb', '#8aa877', '#6f9a63'), canopy=('#5d8459', '#739a66', '#4c744f'), trunk='#5f4656')
def mirabellier(pal, seed, sc=1.):
    """Arbre rond chargé de mirabelles dorées."""
    r = np.random.default_rng(seed); cs = [hexc(x) for x in pal['canopy']]
    def f(d, S):
        k = sc * S; c = 190 * k
        d.polygon([(c - 26 * k, 480 * k), (c - 15 * k, 250 * k), (c + 15 * k, 250 * k), (c + 26 * k, 480 * k)], fill=hexc(pal['trunk']) + (255,))
        for i, (x, y, q) in enumerate([(0, 180, 150), (-80, 215, 88), (80, 215, 88), (-62, 120, 92), (62, 120, 92), (0, 88, 84), (-20, 165, 96)]):
            d.ellipse((c + (x - q) * k, (y - q) * k + 10 * k, c + (x + q) * k, (y + q) * k + 10 * k), fill=cs[(2, 2, 0, 0, 1, 1, 1)[i]] + (255,))
        for _ in range(24):
            a, rr = r.uniform(0, 6.28), r.uniform(.1, 1) ** .5; x, y = c + math.cos(a) * rr * 138 * k, (172 + math.sin(a) * rr * 128) * k; q = 11 * k
            d.ellipse((x - q, y - q, x + q, y + q), fill=C_('#f7c83a')); d.ellipse((x - q * .5, y - q * .6, x, y - q * .1), fill=(255, 255, 255, 130))
    return sprite(f, 380 * sc, 480 * sc, (3, 5, 5, .2))
papier.tree = mirabellier

def maison(seed):
    r = np.random.default_rng(seed); mur = ['#fbe6c0', '#f6d6b0', '#fff1d8'][seed % 3]; toit = ['#cf5a3c', '#b94b36', '#d96f45'][seed % 3]; w = 120 + int(r.integers(50))
    def f(d, S):
        d.rectangle((20 * S, 90 * S, (20 + w) * S, 190 * S), fill=C_(mur)); d.polygon([(4 * S, 94 * S), ((20 + w / 2) * S, 20 * S), ((36 + w) * S, 94 * S)], fill=C_(toit))
        d.rectangle((40 * S, 130 * S, 66 * S, 190 * S), fill=C_('#8a5a39'))
        d.rectangle((86 * S, 118 * S, 112 * S, 146 * S), fill=C_('#6fb3cf')); d.rectangle((98 * S, 118 * S, 100 * S, 146 * S), fill=C_('#fff4dc'))
    return sprite(f, w + 44, 194)
def eglise():
    def f(d, S):
        d.rectangle((80 * S, 130 * S, 220 * S, 230 * S), fill=C_('#f3dcb2')); d.polygon([(66 * S, 132 * S), (150 * S, 80 * S), (234 * S, 132 * S)], fill=C_('#b94b36'))
        d.rectangle((30 * S, 90 * S, 90 * S, 230 * S), fill=C_('#f7e4bf')); d.polygon([(22 * S, 92 * S), (60 * S, 6 * S), (98 * S, 92 * S)], fill=C_('#57708f')); d.ellipse((48 * S, 108 * S, 72 * S, 132 * S), fill=C_('#57708f'))
        for x in (110, 150, 190): d.pieslice((x * S, 160 * S, (x + 20) * S, 200 * S), 180, 360, fill=C_('#6fb3cf')); d.rectangle((x * S, 179 * S, (x + 20) * S, 205 * S), fill=C_('#6fb3cf'))
    return sprite(f, 250, 234)
def cigogne():
    out = []
    for up in (-1, 0, 1):
        def f(d, S, up=up):
            d.line([(60 * S, 92 * S), (6 * S, 104 * S)], fill=C_('#e0552f'), width=5 * S); d.ellipse((50 * S, 72 * S, 150 * S, 108 * S), fill=C_('#fffaf0'))
            d.line([(140 * S, 86 * S), (186 * S, 76 * S)], fill=C_('#fffaf0'), width=12 * S); d.ellipse((176 * S, 62 * S, 204 * S, 88 * S), fill=C_('#fffaf0')); d.polygon([(202 * S, 71 * S), (244 * S, 80 * S), (202 * S, 81 * S)], fill=C_('#e0552f'))
            d.ellipse((188 * S, 69 * S, 194 * S, 75 * S), fill=INK + (255,)); y = 84 - up * 62
            d.polygon([(82 * S, 84 * S), (126 * S, 84 * S), (92 * S, y * S), (56 * S, (y + up * 6) * S)], fill=C_('#f3eee2')); d.polygon([(92 * S, y * S), (56 * S, (y + up * 6) * S), (64 * S, (y + 24 * up) * S), (96 * S, (y + 18 * up) * S)], fill=C_('#33304a'))
        out.append(sprite(f, 250, 170, (2, 4, 4, .18)))
    return out
def nuage(seed, k=1.):
    r = np.random.default_rng(seed)
    def f(d, S):
        for i, (x, q) in enumerate(((90, 46), (150, 66), (225, 80), (300, 62), (355, 44))): q *= r.uniform(.88, 1.1); d.ellipse(((x - q) * k * S, (128 - q) * k * S, (x + q) * k * S, (128 + q * .55) * k * S), fill=C_('#fffaf0'))
        d.rounded_rectangle((44 * k * S, 118 * k * S, 400 * k * S, 168 * k * S), 25 * k * S, fill=C_('#fffaf0'))
    return sprite(f, 444 * k, 190 * k, (3, 7, 7, .16))
def vosges(col, base=520, w=LW):
    return bande(w, lambda x: base - 46 * math.sin(x / w * 12.566 + 1) - 22 * math.sin(x / w * 31.416) - 10 * abs(math.sin(x / w * 188.5)), hexc(col), False)
def route(col, bord, w=LW):
    im = bande(w, lambda x: 800 + 8 * math.sin(x / w * 25.13), hexc(bord)); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
    l = bande(w, lambda x: 826 + 7 * math.sin(x / w * 25.13 + .5), hexc(col), True); im.alpha_composite(l)
    for _ in range(150):
        x, y, q = r.uniform(20, w - 20), r.uniform(850, 1060), r.uniform(5, 14); d.ellipse((x - q * 1.5, y - q * .7, x + q * 1.5, y + q * .7), fill=lerp(hexc(col), (110, 80, 60), r.uniform(.1, .3)) + (255,))
    for _ in range(110):
        x = r.uniform(20, w - 20); y = 812 + r.uniform(-4, 8); c = hexc(['#ffffff', '#f7c83a', '#e8627a', '#b574d6'][int(r.integers(4))])
        d.line([(x, y), (x, y - 20)], fill=C_('#4d8a3e'), width=3); d.ellipse((x - 7, y - 28, x + 7, y - 14), fill=c + (255,)); d.ellipse((x - 3, y - 24, x + 3, y - 18), fill=C_('#fff0b0'))
    return im
def porte_ville():
    """Porte fortifiée en pierre dorée, deux tours rondes aux toits d'ardoise."""
    def f(d, S):
        p, p2, ar = C_('#efc574'), C_('#d9a852'), C_('#566f94')
        d.rectangle((0, 300 * S, 1000 * S, 640 * S), fill=C_('#e8bb66'))
        for x in range(0, 1000, 64): d.rectangle((x * S, 268 * S, (x + 38) * S, 304 * S), fill=C_('#e8bb66'))
        for xt in (230, 590):
            d.rectangle((xt * S, 180 * S, (xt + 180) * S, 640 * S), fill=p); d.rectangle(((xt + 140) * S, 180 * S, (xt + 180) * S, 640 * S), fill=p2)
            d.rectangle(((xt - 10) * S, 166 * S, (xt + 190) * S, 198 * S), fill=p2); d.polygon([((xt - 24) * S, 170 * S), ((xt + 90) * S, 8 * S), ((xt + 204) * S, 170 * S)], fill=ar)
            for y in (236,): d.rounded_rectangle(((xt + 66) * S, y * S, (xt + 100) * S, (y + 66) * S), 16 * S, fill=C_('#5d4a52'))
        d.rectangle((410 * S, 230 * S, 590 * S, 640 * S), fill=p); d.pieslice((425 * S, 360 * S, 575 * S, 560 * S), 180, 360, fill=C_('#70503f')); d.rectangle((425 * S, 458 * S, 575 * S, 640 * S), fill=C_('#70503f'))
        for x in (455, 495, 535): d.rectangle((x * S, 372 * S, (x + 8) * S, 640 * S), fill=C_('#4b352c'))
        for y in (470, 540): d.rectangle((427 * S, y * S, 573 * S, (y + 8) * S), fill=C_('#4b352c'))
        r = np.random.default_rng(2)
        for _ in range(130):
            x, y = r.uniform(4, 960), r.uniform(310, 620)
            if 400 < x < 590: continue
            d.rounded_rectangle((x * S, y * S, (x + 34) * S, (y + 14) * S), 4 * S, fill=C_('#d9a852'))
        for x, c in ((286, '#d92f2b'), (646, '#d92f2b')): d.polygon([(x * S, 336 * S), ((x + 56) * S, 336 * S), ((x + 56) * S, 500 * S), ((x + 28) * S, 470 * S), (x * S, 500 * S)], fill=C_(c))
    return sprite(f, 1000, 640, (5, 8, 9, .24))
def chateau():
    def f(d, S):
        m, m2, t = C_('#ffe2c4'), C_('#f0c39c'), C_('#7c6aa8')
        for x, w, y in ((20, 90, 200), (560, 90, 200), (130, 100, 120), (440, 100, 120), (280, 110, 92)):
            d.rectangle((x * S, y * S, (x + w) * S, 470 * S), fill=m); d.rectangle(((x + w * .74) * S, y * S, (x + w) * S, 470 * S), fill=m2)
            d.polygon([((x - 14) * S, (y + 4) * S), ((x + w / 2) * S, (y - 48 - w * .5 + 14) * S), ((x + w + 14) * S, (y + 4) * S)], fill=t)
            d.rounded_rectangle(((x + w * .34) * S, (y + 40) * S, (x + w * .62) * S, (y + 84) * S), 12 * S, fill=C_('#fff0a6'))
        d.rectangle((60 * S, 310 * S, 610 * S, 470 * S), fill=C_('#f9d4b0'))
        for x in range(60, 600, 46): d.rectangle((x * S, 290 * S, (x + 26) * S, 314 * S), fill=C_('#f9d4b0'))
        for x in (110, 190, 450, 530): d.rounded_rectangle((x * S, 346 * S, (x + 34) * S, 400 * S), 14 * S, fill=C_('#fff0a6'))
        d.pieslice((285 * S, 340 * S, 385 * S, 450 * S), 180, 360, fill=C_('#a8607a')); d.rectangle((285 * S, 394 * S, 385 * S, 470 * S), fill=C_('#a8607a'))
    return sprite(f, 680, 474, (4, 8, 8, .2))
def carrosse():
    """Carrosse taillé dans une mirabelle géante (sans les roues)."""
    b = apple(190, hexc('#ffdb62'), hexc('#e79b28'), feet=False, contour=rond)
    out = Image.new('RGBA', b.size, (0, 0, 0, 0)); out.alpha_composite(b); c, cy = b.width / 2, b.height * .54
    def f(d, S):
        x, y = c * S, cy * S
        d.ellipse((x - 92 * S, y - 108 * S, x + 92 * S, y + 72 * S), fill=C_('#c9761c')); d.ellipse((x - 78 * S, y - 94 * S, x + 78 * S, y + 58 * S), fill=C_('#fff0c8'))
        for sg in (-1, 1): d.polygon([(x + sg * 78 * S, y - 60 * S), (x + sg * 20 * S, y - 92 * S), (x + sg * 60 * S, y - 10 * S), (x + sg * 74 * S, y + 30 * S)], fill=C_('#d92f2b'))
        d.rounded_rectangle((x - 190 * S, y + 122 * S, x + 190 * S, y + 146 * S), 12 * S, fill=C_('#8a5a39'))
    out.alpha_composite(sprite(f, b.width, b.height, None)); return out
def roue(R=66):
    def f(d, S):
        c = (R + 6) * S; d.ellipse((c - R * S, c - R * S, c + R * S, c + R * S), fill=C_('#8a5a39')); q = R * .72 * S; d.ellipse((c - q, c - q, c + q, c + q), fill=C_('#ffe9b8'))
        for i in range(4):
            a = i * math.pi / 4; d.line([(c - math.cos(a) * q, c - math.sin(a) * q), (c + math.cos(a) * q, c + math.sin(a) * q)], fill=C_('#a8703f'), width=9 * S)
        q = R * .22 * S; d.ellipse((c - q, c - q, c + q, c + q), fill=GOLD + (255,))
    return sprite(f, 2 * R + 12, 2 * R + 12, None)
def brin(d, x, y, h, S, seed=0, pen=0., ouvert=1.):
    """Brin de marjolaine : tige, petites feuilles rondes, têtes de fleurs mauves."""
    r = np.random.default_rng(seed); pt = lambda t: (x + pen * h * t * t, y - h * t)
    d.line([pt(i / 12) for i in range(13)], fill=C_('#5c8f47'), width=max(2, int(h * .026)), joint='curve')
    for i in range(2, 8):
        X, Y = pt(i / 10); q = h * .055
        for sg in (-1, 1): d.ellipse((X + sg * q * 1.4 - q * 1.3, Y - q * .75, X + sg * q * 1.4 + q * 1.3, Y + q * .75), fill=C_(['#7fb35c', '#69a24f'][i % 2]))
    if ouvert <= 0: return
    X, Y = pt(1)
    for i, (dx, dy) in enumerate([(-.16, .1), (.16, .1), (-.09, -.05), (.1, -.04), (0, -.16), (0, .06)]): fleurette(d, X + dx * h * 1.0, Y + dy * h, h * .085 * ouvert, hexc(MAUVES[(i + seed) % 5]))
def bouquet():
    def f(d, S):
        for i, p in enumerate((-.5, .5, -.32, .32, -.14, .14, 0)): brin(d, 170 * S, 300 * S, (215 + 14 * (i % 3) + (18 if i == 6 else 0)) * S, S, i, p)
        d.polygon([(92 * S, 218 * S), (248 * S, 218 * S), (190 * S, 384 * S), (150 * S, 384 * S)], fill=CREAM + (255,)); d.polygon([(170 * S, 218 * S), (248 * S, 218 * S), (190 * S, 384 * S)], fill=C_('#f1dfb9'))
        for sg in (-1, 1): d.polygon([(170 * S, 300 * S), ((170 + sg * 62) * S, 268 * S), ((170 + sg * 62) * S, 330 * S)], fill=RED + (255,)); d.polygon([(170 * S, 304 * S), ((170 + sg * 34) * S, 378 * S), ((170 + sg * 10) * S, 378 * S)], fill=C_('#b8241f'))
        d.ellipse((154 * S, 284 * S, 186 * S, 316 * S), fill=C_('#b8241f'))
    return sprite(f, 340, 396)
def touffe(seed, h=120, ouvert=1.):
    def f(d, S):
        for i, p in enumerate((-.42, .42, -.2, .2, 0)): brin(d, h * .8 * S, (h * 1.35) * S, h * (.85 + .1 * ((i + seed) % 3)) * S, S, seed * 5 + i, p, ouvert)
    return sprite(f, h * 1.6, h * 1.38, (2, 4, 4, .2))
def arrosoir():
    def f(d, S):
        c = C_('#3f9aa6'); c2 = C_('#2d7782')
        d.arc((84 * S, 10 * S, 200 * S, 130 * S), 170, 20, fill=c2, width=12 * S); d.polygon([(96 * S, 70 * S), (190 * S, 70 * S), (204 * S, 170 * S), (82 * S, 170 * S)], fill=c)
        d.polygon([(92 * S, 140 * S), (90 * S, 108 * S), (26 * S, 58 * S), (16 * S, 70 * S)], fill=c); d.polygon([(34 * S, 44 * S), (4 * S, 76 * S), (14 * S, 88 * S), (44 * S, 58 * S)], fill=c2); d.rectangle((92 * S, 84 * S, 193 * S, 96 * S), fill=CREAM + (255,))
    return sprite(f, 220, 180)
def cadeau(ouvert=False):
    def f(d, S):
        d.rounded_rectangle((20 * S, 90 * S, 220 * S, 230 * S), 10 * S, fill=C_('#4f8fd6')); d.rectangle((104 * S, 90 * S, 136 * S, 230 * S), fill=GOLD + (255,))
        if not ouvert:
            d.rounded_rectangle((8 * S, 66 * S, 232 * S, 108 * S), 8 * S, fill=C_('#3567b8')); d.rectangle((104 * S, 66 * S, 136 * S, 108 * S), fill=C_('#d99a1c'))
            for sg in (-1, 1): d.polygon([(120 * S, 66 * S), ((120 + sg * 66) * S, 16 * S), ((120 + sg * 74) * S, 66 * S)], fill=GOLD + (255,))
            d.ellipse((102 * S, 46 * S, 138 * S, 78 * S), fill=C_('#d99a1c'))
        else: d.rectangle((24 * S, 90 * S, 216 * S, 104 * S), fill=C_('#2a4f90'))
    return sprite(f, 240, 236)
def bulle(txt, gauche=True):
    t = text_img([txt], lora(74), RED); w, h = t.width + 60, 130
    def f(d, S):
        x = 70 if gauche else w - 70
        d.rounded_rectangle((8 * S, 8 * S, (w - 8) * S, (h - 8) * S), 46 * S, fill=CREAM + (255,)); d.polygon([((x - 22) * S, (h - 14) * S), ((x + 24) * S, (h - 14) * S), ((x + (-44 if gauche else 44)) * S, (h + 46) * S)], fill=CREAM + (255,))
    im = sprite(f, w, h + 50); im.alpha_composite(t, (30, 12)); return im
def coeur(R, col='#e8406a'):
    def f(d, S):
        pts = []
        for i in range(60):
            a = i / 60 * 6.283; pts.append(((R * 1.2 + R * math.sin(a) ** 3) * S, (R * 1.1 - R / 16 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) * S))
        d.polygon(pts, fill=C_(col))
    return sprite(f, R * 2.4, R * 2.5, (2, 4, 4, .2))
def sabot(col, sg=1, L=170):
    return sprite(lambda d, S: sabot_dessin(d, L * .62 * S, L * .62 * S, L * S, sg, hexc(col)), L * 1.24, L * .72, (3, 6, 5, .28))
def couronne_fleurs():
    def f(d, S):
        c = 130 * S
        for i in range(12):
            a = math.pi * (1 + i / 11); d.ellipse((c + math.cos(a) * 100 * S - 22 * S, 92 * S + math.sin(a) * 40 * S - 9 * S, c + math.cos(a) * 100 * S + 22 * S, 92 * S + math.sin(a) * 40 * S + 12 * S), fill=C_('#5f9d4c'))
        for i in range(9):
            a = math.pi * (1 + i / 8); fleurette(d, c + math.cos(a) * 98 * S, 90 * S + math.sin(a) * 44 * S, 23 * S, hexc(MAUVES[i % 5]))
    return sprite(f, 260, 130)
def petales(fr, tl, n, seed=4, vit=70):
    d = ImageDraw.Draw(fr); r = np.random.default_rng(seed)
    for i in range(n):
        x, y, p, q = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 6.28), r.uniform(7, 14); c = hexc(MAUVES[i % 5])
        X = (x + 60 * math.sin(tl * .9 + p) + tl * 24) % (W + 60) - 30; Y = (y + tl * vit * (.7 + q / 25)) % (H + 60) - 30; a = tl * 2 + p; w = q * (.4 + .6 * abs(math.sin(tl * 2.2 + p)))
        pts = [(X + math.cos(a) * math.cos(t) * q - math.sin(a) * math.sin(t) * w, Y + math.sin(a) * math.cos(t) * q + math.cos(a) * math.sin(t) * w) for t in np.linspace(0, 6.28, 14)]
        d.polygon(pts, fill=c + (255,))
def etincelles(fr, x, y, R, tl, n=10):
    d = ImageDraw.Draw(fr)
    for i in range(n):
        a = i / n * 6.283 + tl * .8; q = 7 + 7 * abs(math.sin(tl * 4 + i * 1.7)); X, Y = x + math.cos(a) * R, y + math.sin(a) * R * .9
        d.polygon([(X, Y - q * 1.7), (X + q * .4, Y - q * .4), (X + q * 1.7, Y), (X + q * .4, Y + q * .4), (X, Y + q * 1.7), (X - q * .4, Y + q * .4), (X - q * 1.7, Y), (X - q * .4, Y - q * .4)], fill=C_('#ffe48a'))

T3 = 3.       # un saut = 3 croches
SW = dict(intro='#fff4dc', v1='#f7c83a', v2='#f2a25c', v3='#8a3b63', inter='#fdf3cf', v4='#c79be0', v5='#f3c0e6')

class Scenes(Base):
    def prepare(self):
        n = self.name; P = self.pal
        self.clouds = [(nuage(i, (.95, .7, .85, .6, .75)[i]), (200, 700, 1250, 1700, 2250)[i], (60, 170, 110, 230, 40)[i]) for i in range(5)]
        self.halo = sun(92, hexc('#ffd84d'), hexc('#ffc533'))
        if n in ('intro', 'v1'):
            self.ciel = gradient(*P['sky']); self.loin = vosges('#9db9da'); self.route = route('#f3dfb0', '#7cb552'); self.cig = cigogne()
            vil = self.h[0]
            for x, s in ((620, 0), (760, 1), (2300, 2), (2460, 0), (3300, 1)): vil.alpha_composite(maison(s), (x, 470 + (s * 7) % 12))
            vil.alpha_composite(eglise(), (890, 432)); vil.alpha_composite(eglise(), (2610, 440))
        if n == 'v2':
            f = gradient(*P['sky']); f.alpha_composite(vosges('#9db9da', 470, W)); f.alpha_composite(self.h[0].crop((900, 0, 900 + W, H)), (0, 60))
            put(f, porte_ville(), 460, 190); r = route('#f3dfb0', '#8cbd5c').crop((0, 0, W, H)); f.alpha_composite(r)
            self.fond = f; self.bul = [bulle('Vilaine !', True), bulle('Vilaine !', False)]; self.goutte = coeur(26)
        if n == 'v3':
            f = gradient(*P['sky']); put(f, sun(150, hexc('#ffc46b')), 250, 230); f.alpha_composite(vosges('#d59a94', 540, W)); f.alpha_composite(bande(W, lambda x: 640 - 130 * math.exp(-((x - 1330) / 420) ** 2), hexc('#c7a864')))
            put(f, chateau(), 990, 78); f.alpha_composite(bande(W, lambda x: 690 + 16 * math.sin(x / 260), hexc('#a9a05a')))
            def buis(d, S):
                d.rectangle((62 * S, 150 * S, 78 * S, 250 * S), fill=C_('#6a4632'))
                for x, y, q in ((70, 178, 62), (70, 96, 46), (70, 38, 30)): d.ellipse(((x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S), fill=C_('#6f8a41'))
                d.rectangle((34 * S, 236 * S, 106 * S, 290 * S), fill=C_('#d96f45'))
            bu = sprite(buis, 140, 294)
            for x in (40, 330, 1560, 1770): put(f, bu, x, 530)
            f.alpha_composite(route('#f7d9a8', '#8c9a50').crop((700, 0, 700 + W, H))); self.fond = f
            self.car = carrosse(); self.roue = roue(); self.coeurs = [coeur(q, c) for q, c in ((24, '#e8406a'), (34, '#f0708e'), (18, '#d92f2b'))]; self.cad, self.cado = cadeau(), cadeau(True); self.bq = bouquet()
        if n == 'inter':
            self.fond = self.theatre(); cs = ['#f2c14b', '#e0552f', '#4f9fb8', '#7cb552', '#c978c9', '#f08f5a', '#5f7fd0', '#e8627a']
            self.sab = [(sabot(c, -1), sabot(c, 1)) for c in cs]; self.gr = [sabot(c, 1, 230) for c in cs]
        if n in ('v4', 'v5', 'outro'):
            soir = n != 'v4'; f = gradient(*P['sky'])
            put(f, self.halo if not soir else sun(150, hexc('#ffdca0')), 1420 if not soir else 800, 50 if not soir else 190)
            f.alpha_composite(vosges('#9db9da' if not soir else '#a58fc4', 500, W))
            cols = ('#f0d264', '#a9d06c', '#8cc05b') if not soir else ('#b79ac0', '#93a886', '#7a9f6b')
            f.alpha_composite(bande(W, lambda x: 560 - 40 * math.sin(x / 520 + .4), hexc(cols[0]))); put(f, maison(1), 260, 400); put(f, eglise(), 90, 366); put(f, maison(2), 400, 430)
            f.alpha_composite(bande(W, lambda x: 650 + 34 * math.sin(x / 430), hexc(cols[1])))
            for x, s in ((1500, .62), (1690, .7)): put(f, mirabellier(P, x, s), x, 690 - 480 * s)
            f.alpha_composite(bande(W, lambda x: 762 + 12 * math.sin(x / 300 + 1), hexc(cols[2]))); self.fond = f
            self.butte = sprite(lambda d, S: d.pieslice((4 * S, 6 * S, 256 * S, 150 * S), 180, 360, fill=C_('#8a5c3c')), 260, 82)
            self.bq = bouquet(); self.arr = arrosoir(); self.cour = couronne_fleurs(); self.coeurs = [coeur(24), coeur(32, '#f0708e')]
            self.conf = [(touffe(i, 92), touffe(i + 4, 120)) for i in range(4)]
            r = np.random.default_rng(21); L = []
            for rang, (y0, n_, k0) in enumerate(((640, 22, .42), (720, 20, .62), (800, 17, .86), (905, 15, 1.08))):
                for i in range(n_): L.append((y0 + r.uniform(-16, 16), (i + .5 + r.uniform(-.35, .35)) / n_ * W, k0 * r.uniform(.85, 1.15), int(r.integers(4)), rang))
            self.champ = sorted(L)
            def geante(d, S):
                for i, p in enumerate((-.46, .46, -.26, .26, 0)): brin(d, 330 * S, 600 * S, (370 + (60 if i == 4 else 14 * i)) * S, S, i + 3, p)
            self.geante = sprite(geante, 660, 610); self.pousse = touffe(2, 150, 0)
            self.stars = np.random.default_rng(1).uniform(0, 1, (90, 4))
        if n in ('intro', 'outro'):
            self.title = text_img(['En passant', 'par la Lorraine'], lora(118), RED, 10); self.sub = text_img(['Comptine à chanter ensemble'], font('Poppins-Medium.ttf', 40), INK); self.sign = paper_card(1120, 430)
            self.bye = text_img(['À bientôt !'], lora(120), RED); self.credit = text_img(['Comptine traditionnelle française · Arrangement original'], font('Poppins-Medium.ttf', 32), INK); self.card2 = paper_card(1160, 290)
    def theatre(self):
        f = gradient('#3f1d48', '#93406a')
        def rideau(d, S):
            for i in range(9):
                x = i * 46; d.polygon([(x * S, 0), ((x + 46) * S, 0), ((x * .62 + 30) * S, 860 * S), (x * .62 * S, 860 * S)], fill=C_(['#c22d33', '#a52230'][i % 2]))
        rd = sprite(rideau, 420, 860, (6, 8, 10, .35)); put(f, rd, 0, 0); put(f, rd.transpose(Image.FLIP_LEFT_RIGHT), W - rd.width, 0)
        def fest(d, S):
            for i in range(9): d.pieslice(((i * 220 - 40) * S, -110 * S, (i * 220 + 200) * S, 120 * S), 0, 180, fill=C_(['#d43a3e', '#b92a35'][i % 2])); d.arc(((i * 220 - 40) * S, -110 * S, (i * 220 + 200) * S, 120 * S), 0, 180, fill=GOLD + (255,), width=8 * S)
        put(f, sprite(fest, W, 150, (3, 8, 8, .3)), 0, -10)
        def planches(d, S):
            d.rectangle((0, 0, W * S, 260 * S), fill=C_('#c98a50'))
            for i in range(-12, 13): d.line([((960 + i * 84) * S, 0), ((960 + i * 150) * S, 200 * S)], fill=C_('#a56c3c'), width=4 * S)
            d.rectangle((0, 200 * S, W * S, 260 * S), fill=C_('#8a5430'))
        put(f, sprite(planches, W, 260, None), 0, 820); return f
    # --- petits assemblages
    def perso(self, fr, key, x, foot, t, b, **k):
        k.setdefault('hop', 34); draw_char(fr, key, x, foot, t, b / T3, **k)
    def entree(self, fr, b, prev):
        sweep(fr, 1 - b / 1.5, hexc(SW[prev]), rev=True)
    def sortie(self, fr, b): sweep(fr, (b - (self.len - 1.5)) / 1.5, hexc(SW[self.name]))
    def pays(self, fr, t, tl, off):
        fr.alpha_composite(self.ciel); put(fr, self.halo.rotate(tl * 9, Image.BILINEAR), 1560, 20)
        for c, x, y in self.clouds: put(fr, c, (x - tl * 14 - off * .08) % (W + 600) - 460, y)
        blit_scroll(fr, self.loin, 300 + off * .1); blit_scroll(fr, self.h[0], 300 + off * .3, top=40); blit_scroll(fr, self.h[1], 500 + off * .6, top=60); blit_scroll(fr, self.route, off)
    def vol(self, fr, x, y, tl, k=.8):
        i = [0, 1, 2, 1][int(tl * 5) % 4]; put_c(fr, self.cig[i], x, y + 14 * math.sin(tl * 2), k)
    # --- intro : la route des mirabelliers
    def do_intro(self, fr, t, tl, b):
        self.pays(fr, t, tl, tl * 150)
        x = -220 + 640 * ease(b / 14)
        self.perso(fr, 'margot', x - 60, 880, t, b, hop=30, R=180, sing=(b > 18 and int(b / 3) % 2 == 0))
        self.vol(fr, -200 + (W + 500) * b / 36, 640, tl, .75)
        k = back((b - 1) / 4.5)
        if k > 0:
            sy = 60 - (1 - k) * 900 + 6 * math.sin(tl * 2); X = 1080
            put(fr, self.sign, X - self.sign.width / 2, sy); put(fr, self.title, X - self.title.width / 2, sy + 46); put(fr, self.sub, X - self.sub.width / 2, sy + 340)
        if b < 2: put_fade(fr, 1 - b / 2)
        self.sortie(fr, b)
    # --- v1 : la marche, puis la rencontre des trois capitaines
    def do_v1(self, fr, t, tl, b):
        stop = 62.; v = 34.; off = 1100 + (v * b if b < 50 else v * 50 + v * 12 * (ease((b - 50) / 24) if b < 74 else 1) * 1.0)
        self.pays(fr, t, tl, off); sing = self.ly.singing(b)
        self.vol(fr, -160 + (b - 8) * 42, 330, tl, .7)
        k = ease((b - 47) / 15); mx = 760 - 320 * k
        for i in (0, 1, 2): self.perso(fr, CAPS[i], 1100 + i * 270 + (1 - ease((b - 48 - i * 2) / 13)) * 1150, 872, t, b, hop=26 if b < 66 else 14, phase=0 if b < 66 else i * .33, R=180, sing=sing and b > 52 and i == int(b / 6) % 3)
        self.perso(fr, 'margot', mx, 880, t, b, hop=36, R=190, sing=sing)
        self.ly.draw(fr, b); self.entree(fr, b, 'intro'); self.sortie(fr, b)
    # --- v2 : « Vilaine ! » devant la porte de la ville
    def do_v2(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); sing = self.ly.singing(b); fiere = b >= 50
        recul = ease((b - 52) / 5) * 70 if fiere else 0
        for i in (0, 1, 2): self.perso(fr, CAPS[i], 1120 + i * 270 + recul, 872, t, b, hop=20 if not fiere else 6, phase=i * .33, R=180, sing=sing and not fiere and i != 1 or (sing and i == 1 and not fiere), tilt=0 if not fiere else -7 * ease((b - 52) / 5))
        mx = 430 + (120 * ease((b - 50) / 6) if fiere else -50 * ease((b - 14) / 6))
        self.perso(fr, 'margot' if fiere or b < 13 else 'margot_triste', mx, 880, t, b, hop=58 if fiere else 12, R=195, sing=sing and fiere, tilt=4 if 13 < b < 50 else 0)
        for k0, j, x, y in ((12.5, 0, 1090, 470), (15, 1, 1650, 440), (36.5, 1, 1390, 430), (39, 0, 1000, 480)):
            k = back((b - k0) / 2) * (1 - ease((b - k0 - 10) / 2))
            if b > k0 and k > 0: put_c(fr, self.bul[j], x, y, k, 3 * math.sin(tl * 5 + k0))
        if fiere: etincelles(fr, mx, 660, 250, tl, 9)
        self.ly.draw(fr, b); self.entree(fr, b, 'v1'); self.sortie(fr, b)
    # --- v3 : le prince et son carrosse-mirabelle
    def do_v3(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); sing = self.ly.singing(b)
        x = 1380 + (1 - ease((b - 1) / 17)) * 1000; y = 640 + 5 * abs(math.sin(b * .8)) * (1 if b < 18 else 0); ang = (x - 1380) * .9
        put_c(fr, self.car, x, y - 6)
        if b < 22: 
            p = char('prince', False, sing, 120); s = p.resize((int(p.width * .66), int(p.height * .66)), Image.BILINEAR); put_c(fr, s.crop((0, 0, s.width, int(s.height * .72))), x, y - 22)
        for sg in (-1, 1): put_c(fr, self.roue, x + sg * 118, y + 168, 1, ang)
        self.perso(fr, 'margot', 480, 884, t, b, hop=30, R=195, sing=sing)
        if b >= 22:
            k = ease((b - 22) / 5); px = 1380 - 420 * k; self.perso(fr, 'prince', px, 884 - 130 * math.sin(k * math.pi), t, b, hop=26 * k, phase=.5, R=195, sing=sing, scale=.66 + .34 * k)
        for i in range(12):
            a = (b - 24 - i * 2.6) / 9
            if 0 < a < 1: put_c(fr, self.coeurs[i % 3], 715 + 70 * math.sin(i * 2.4) + 24 * math.sin(tl * 3 + i), 600 - 330 * a, math.sin(a * math.pi) ** .5)
        if b > 53:
            k = ease((b - 53) / 5); ox, oy = 1380 - 640 * k, 560 + 300 * k - 260 * math.sin(k * math.pi)
            ouv = b > 75; put_b(fr, self.cado if ouv else self.cad, ox, oy + 30, .9 + .04 * math.sin(tl * 9) * (b > 66 and not ouv))
            if ouv:
                q = back((b - 75) / 4); put_c(fr, self.bq, 740, 720 - 260 * q, .95 * max(.05, q), 4 * math.sin(tl * 2)); etincelles(fr, 740, 720 - 260 * q, 220, tl, 12)
                put_b(fr, self.cado.crop((0, 104, self.cado.width, self.cado.height)), ox, oy + 30, .9)
        self.ly.draw(fr, b); self.entree(fr, b, 'v2'); self.sortie(fr, b)
    # --- séquence inédite : la danse des sabots
    def do_inter(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); d = ImageDraw.Draw(fr); n = len(self.sab)
        ov = Image.new('RGBA', (W // 2, H // 2), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        for i, sg in ((0, 1), (1, -1)):
            cx = 480 + sg * 60 * math.sin(tl * 1.6); o.polygon([(480 - sg * 330, 20), (480 - sg * 290, 20), (cx + 190, 450), (cx - 190, 450)], fill=(255, 236, 170, 44))
        fr.alpha_composite(ov.resize((W, H), Image.BILINEAR))
        tour = b >= 21
        if tour:        # ronde : les sabots volent en cercle autour de Margot
            k = ease((b - 21) / 3); rot = (b - 21) * .16
            for i in range(16):
                a = i / 16 * 6.283 + rot; R_ = 400 * k * (1 + .07 * math.sin(b * 2.094)); X, Y = 960 + math.cos(a) * R_ * 1.45, 500 + math.sin(a) * R_ * .88
                put_c(fr, self.gr[i % n], X, Y, .62 + .1 * math.sin(b * 2.094 + i), -math.degrees(a) - 90)
            etincelles(fr, 960, 520, 300, tl, 14)
        else:           # alignement : talon, pointe, deux par deux
            for i in range(n):
                x = 115 + i * 188 if i < 4 else 1240 + (i - 4) * 188; st = b + i * .0; p = (st % 3) / 3; actif = (int(b // 3) + i) % 2 == 0
                kk = back((b - i * .35) / 2)
                for j, sg in ((0, -1), (1, 1)):
                    lev = (74 * 4 * p * (1 - p) if actif else 22 * 4 * ((p * 2) % 1) * (1 - (p * 2) % 1) * (j == int(p * 2))); s = self.sab[i][j]
                    put_c(fr, s, x + sg * 46, 862 - lev - (1 - kk) * 700, 1 * .56, sg * (16 if actif else 0) * math.sin(p * 3.14))
        self.perso(fr, 'margot', 960, 1010 if not tour else 800, t, b, hop=66 if tour else 50, R=230 if not tour else 210, scale=1., sing=int(b / 3) % 2 == 0)
        for i in range(13):
            x = 90 + i * 145; q = 15 + 5 * ((int(b / 3) + i) % 2); ImageDraw.Draw(fr).ellipse((x - q, 1040 - q, x + q, 1040 + q), fill=C_('#ffe48a' if (int(b / 3) + i) % 2 else '#f1b92f'))
        self.entree(fr, b, 'v3'); self.sortie(fr, b)
    # --- v4 : le bouquet planté sur la plaine
    def do_v4(self, fr, t, tl, b):
        fr.alpha_composite(self.fond)
        for c, x, y in self.clouds[:3]: put(fr, c, (x + tl * 20) % (W + 600) - 460, y * .6)
        sing = self.ly.singing(b); pl = ease((b - 56) / 9); arr = ease((b - 66) / 6)
        for i in (0, 1, 2):
            q = ease((b - 60 - i * 1.5) / 9); self.perso(fr, CAPS[i], 1575 + i * 140 + (1 - q) * 900, 850 + (i == 1) * 16, t, b, hop=18, phase=i * .33, R=150, sing=sing and b > 72)
        bx = 960; by = 430 + 8 * math.sin(tl * 2.4) + 350 * pl
        if b < 56: etincelles(fr, bx, by, 235, tl, 14)
        kb = (1.12 - .22 * pl) * max(.05, back((b - 1) / 3)); sb = self.bq.resize((int(self.bq.width * kb), int(self.bq.height * kb)), Image.BILINEAR).rotate(5 * math.sin(tl * 1.8) * (1 - pl), Image.BICUBIC, expand=True); y0 = by - sb.height / 2
        put(fr, sb.crop((0, 0, sb.width, max(1, min(sb.height, int(872 - y0))))) if pl > 0 else sb, bx - sb.width / 2, y0)
        put_b(fr, self.butte, bx, 886, ease((b - 50) / 4))
        self.perso(fr, 'margot', 520, 884, t, b, hop=34, R=190, sing=sing); self.perso(fr, 'prince', 1300, 884, t, b, hop=28, phase=.5, R=180, sing=sing)
        if arr > 0:
            ax, ay = 1130, 455 - (1 - arr) * 600; put_c(fr, self.arr, ax, ay, 1., 22 * ease((b - 72) / 3)); d = ImageDraw.Draw(fr)
            if b > 74:
                for i in range(16):
                    p = (tl * 1.7 + i / 16) % 1; X = 1036 - 70 * p - (i % 4) * 12; Y = 455 + 260 * p * p + 30 * p; d.ellipse((X - 5, Y - 8, X + 5, Y + 8), fill=C_('#6fc0e0'))
        self.ly.draw(fr, b); self.entree(fr, b, 'inter'); self.sortie(fr, b)
    def fleurs(self, fr, b, debut, fin, tl):
        """La marjolaine gagne toute la plaine, de proche en proche depuis la butte."""
        for y, x, k, i, rang in self.champ:
            d_ = abs(x - 960) / 960 * .8 + (3 - rang) * .07; a = (b - (debut + (fin - debut) * d_)) / 5
            if a > 0: put_b(fr, self.conf[i][1], x, y, k * back(a), 4 * math.sin(tl * 2 + x * .01))
    # --- v5 : tout fleurit, Margot est reine
    def do_v5(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); sing = self.ly.singing(b); reine = b >= 67
        self.fleurs(fr, b, 30, 62, tl); g = ease((b - 4) / 22); fl = back((b - 53.5) / 4)
        if fl < .05 or b < 53.5: put_b(fr, self.pousse, 960, 850, .5 + 1.3 * g, 4 * math.sin(tl * 3))
        else: put_b(fr, self.geante, 960, 856, .55 + .45 * fl, 2 * math.sin(tl * 2)); etincelles(fr, 960, 500, 270, tl, 14)
        put_b(fr, self.butte, 960, 886)
        for i in (0, 1, 2): self.perso(fr, CAPS[i], 1440 + i * 180, 850 + (i == 1) * 16, t, b, hop=24 if not reine else 8, phase=i * .33, R=150, sing=sing, tilt=14 * ease((b - 68) / 4))
        self.perso(fr, 'prince', 1210, 884, t, b, hop=30, phase=.5, R=180, sing=sing)
        hop = 34 if not reine else 46; self.perso(fr, 'margot_reine' if reine else 'margot', 560, 884, t, b, hop=hop, R=205, sing=sing)
        if 57 < b < 67:
            k = ease((b - 57) / 10); put_c(fr, self.cour, 960 - 400 * k, 330 - 130 * math.sin(k * 3.14) + 215 * k, 1 + .05 * math.sin(tl * 8), 12 * math.sin(tl * 4) * (1 - k))
        if reine: etincelles(fr, 560, 660, 270, tl, 12)
        if b > 52: petales(fr, tl, int(60 * clamp((b - 52) / 14)))
        self.ly.draw(fr, b); self.entree(fr, b, 'v4'); self.sortie(fr, b)
    # --- fin
    def do_outro(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); d = ImageDraw.Draw(fr)
        for x, y, ph, sz in self.stars:
            q = (1.4 + 2.6 * sz) * (.55 + .45 * math.sin(tl * 2 + ph * 6.28)); d.ellipse((x * W - q, y * 330 - q, x * W + q, y * 330 + q), fill=C_('#fff5cd'))
        self.fleurs(fr, 999, 0, 1, tl); calm = b > 32
        for i, x in ((0, 230), (2, 1690)): self.perso(fr, CAPS[i], x, 905, t, b, hop=0 if calm else 24, phase=i * .3, R=170)
        self.perso(fr, 'cap1', 1430, 930, t, b, hop=0 if calm else 24, phase=.3, R=170)
        self.perso(fr, 'margot_reine', 760, 950, t, b, hop=0 if calm else 38, R=205, tilt=5 * math.sin(tl * 3)); self.perso(fr, 'prince', 1130, 950, t, b, hop=0 if calm else 32, phase=.5, R=195, tilt=-5 * math.sin(tl * 3))
        petales(fr, tl, 50); k = back((b - 1) / 4.5); sy = 80 + (1 - k) * -700
        put(fr, self.card2, (W - self.card2.width) / 2, sy); put(fr, self.bye, (W - self.bye.width) / 2, sy + 52); put(fr, self.credit, (W - self.credit.width) / 2, sy + 222)
        self.entree(fr, b, 'v5'); end = self.tend - t
        if end < .9: put_fade(fr, 1 - end / .9, CREAM)
