# Scènes de « Mon beau sapin » : en hiver, tous les arbres ont perdu leurs feuilles, sauf Pico le petit sapin.
# Noisette l'écureuil, Barnabé l'ourson et Plume le rouge-gorge l'emmènent en luge, dans son pot,
# jusqu'au chalet où ils le décorent. Puis ils le replantent tout en haut de la montagne, sous une aurore boréale.
from papier import *
from papier import Scenes as Base

# ---------- Outils de dessin ----------
def rond(cx, cy, R):
    return [(cx + R * 1.02 * math.sin(i / 200 * 2 * math.pi), cy - R * .96 * math.cos(i / 200 * 2 * math.pi)) for i in range(200)]

def sprite(fn, w, h, sh=(4, 8, 7, .24)):
    S = 2; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), S)
    return shadowed(grain(im.resize((w, h), Image.LANCZOS)), *sh)

def gradient(top, bot, k=1.1):
    a, b = np.array(hexc(top), np.float32), np.array(hexc(bot), np.float32)
    t = np.linspace(0, 1, H)[:, None, None] ** k
    return grain(Image.fromarray(np.repeat(a * (1 - t) + b * t, W, 1).astype(np.uint8), 'RGB').convert('RGBA'))

def eyes(d, cx, cy, Rs, blink):
    ex, ey = Rs * .36, cy - Rs * .1
    for sg in (-1, 1):
        X = cx + sg * ex
        if blink:
            d.arc((X - Rs * .17, ey - Rs * .1, X + Rs * .17, ey + Rs * .16), 200, 340, fill=INK + (255,), width=int(Rs * .05))
        else:
            d.ellipse((X - Rs * .18, ey - Rs * .23, X + Rs * .18, ey + Rs * .23), fill=(255, 255, 255, 255))
            d.ellipse((X - Rs * .115, ey - Rs * .13, X + Rs * .115, ey + Rs * .16), fill=INK + (255,))
            d.ellipse((X - Rs * .05, ey - Rs * .09, X + Rs * .03, ey - Rs * .01), fill=(255, 255, 255, 255))
        d.ellipse((X + sg * Rs * .2 - Rs * .13, ey + Rs * .28, X + sg * Rs * .2 + Rs * .13, ey + Rs * .41), fill=(255, 120, 120, 140))

def mouth_(d, cx, cy, Rs, open_, wide=1.):
    my = cy + Rs * .38
    if open_:
        d.ellipse((cx - Rs * .15 * wide, my - Rs * .08, cx + Rs * .15 * wide, my + Rs * .22), fill=(120, 26, 38, 255))
        d.ellipse((cx - Rs * .09 * wide, my + Rs * .08, cx + Rs * .09 * wide, my + Rs * .21), fill=(238, 96, 96, 255))
    else:
        d.arc((cx - Rs * .2 * wide, my - Rs * .18, cx + Rs * .2 * wide, my + Rs * .14), 25, 155, fill=INK + (255,), width=int(Rs * .05))

def critter(R, c1, c2, blink, mouth, back=None, front=None, beak=False, wide=1., feet=True):
    """Personnage rond en papier : back(d, cx, cy, Rs) dessine derrière le corps, front(...) devant."""
    body = apple(R, c1, c2, False, feet=feet, leaf=False, tige=False, contour=rond)
    w, h = body.size; S = 3; cx, cy = w * S / 2, h * .54 * S; Rs = R * S
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if back:
        bl = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); back(ImageDraw.Draw(bl), cx, cy, Rs)
        out.alpha_composite(grain(bl.resize((w, h), Image.LANCZOS)))
    out.alpha_composite(body)
    top = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(top)
    if front: front(d, cx, cy, Rs)
    eyes(d, cx, cy, Rs, blink)
    if beak:
        o = .1 if mouth else 0
        d.ellipse((cx - Rs * .26, cy + Rs * .1, cx + Rs * .26, cy + Rs * .3), fill=hexc('#f6a23a') + (255,))
        if mouth:
            d.ellipse((cx - Rs * .22, cy + Rs * .24, cx + Rs * .22, cy + Rs * (.42 + o)), fill=hexc('#d9822a') + (255,))
            d.ellipse((cx - Rs * .12, cy + Rs * .26, cx + Rs * .12, cy + Rs * .34), fill=(120, 26, 38, 255))
    else:
        mouth_(d, cx, cy, Rs, mouth, wide)
    out.alpha_composite(top.resize((w, h), Image.LANCZOS))
    return out

def put_alpha(fr, s, x, y, a):
    if a <= 0: return
    if a < 1:
        s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a)))
    put(fr, s, x, y)

def put_c(fr, s, x, y, k=1., ang=0):
    """Pose un sprite centré en (x, y), à l'échelle k."""
    if k <= .02: return
    if k != 1: s = s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.BILINEAR)
    if ang: s = s.rotate(ang, Image.BICUBIC, expand=True)
    put(fr, s, x - s.width / 2, y - s.height / 2)

# ---------- Personnages ----------
# Noisette, écureuil roux à la grande queue, écharpe verte
def noisette(blink, mouth, R):
    R = int(R * .84); c1, c2 = hexc('#f0934a'), hexc('#c4572a')
    def back(d, cx, cy, Rs):
        for k in range(16):
            a = k / 15; x = cx + Rs * (.82 + .27 * math.sin(a * 3.0)); y = cy + Rs * (.75 - 1.65 * a); q = Rs * (.16 + .23 * math.sin(a * 2.6))
            d.ellipse((x - q, y - q, x + q, y + q), fill=lerp(c2, c1, a * .6) + (255,))
        for sg in (-1, 1):
            x, y = cx + sg * Rs * .55, cy - Rs * .72
            d.polygon([(x - Rs * .24, y + Rs * .18), (x + sg * Rs * .14, y - Rs * .5), (x + Rs * .24, y + Rs * .18)], fill=c2 + (255,))
            d.polygon([(x - Rs * .11, y + Rs * .12), (x + sg * Rs * .09, y - Rs * .27), (x + Rs * .11, y + Rs * .12)], fill=hexc('#f9c9a0') + (255,))
    def front(d, cx, cy, Rs):
        d.ellipse((cx - Rs * .55, cy + Rs * .12, cx + Rs * .55, cy + Rs * .9), fill=hexc('#fde3c4') + (255,))
        g = hexc('#3f9a5c')
        d.rounded_rectangle((cx - Rs * .74, cy + Rs * .6, cx + Rs * .74, cy + Rs * .79), int(Rs * .09), fill=g + (255,))
        d.polygon([(cx + Rs * .3, cy + Rs * .7), (cx + Rs * .56, cy + Rs * .7), (cx + Rs * .6, cy + Rs * 1.06), (cx + Rs * .34, cy + Rs * 1.06)], fill=lerp(g, (0, 0, 0), .15) + (255,))
    return critter(R, c1, c2, blink, mouth, back, front)

# Barnabé, ourson brun au bonnet bleu à pompon
def barnabe(blink, mouth, R):
    R = int(R * .96); c1, c2 = hexc('#b98458'), hexc('#7d5236')
    def back(d, cx, cy, Rs):
        for sg in (-1, 1):
            x, y = cx + sg * Rs * .74, cy - Rs * .6
            d.ellipse((x - Rs * .28, y - Rs * .28, x + Rs * .28, y + Rs * .28), fill=c2 + (255,))
            d.ellipse((x - Rs * .15, y - Rs * .15, x + Rs * .15, y + Rs * .15), fill=hexc('#e8b98c') + (255,))
    def front(d, cx, cy, Rs):
        d.ellipse((cx - Rs * .42, cy + Rs * .1, cx + Rs * .42, cy + Rs * .72), fill=hexc('#ecc9a0') + (255,))
        d.ellipse((cx - Rs * .12, cy + Rs * .12, cx + Rs * .12, cy + Rs * .28), fill=INK + (255,))
        b = hexc('#3f7fc4')
        d.pieslice((cx - Rs * .72, cy - Rs * 1.12, cx + Rs * .72, cy + Rs * .1), 180, 360, fill=b + (255,))
        d.rounded_rectangle((cx - Rs * .8, cy - Rs * .6, cx + Rs * .8, cy - Rs * .4), int(Rs * .1), fill=CREAM + (255,))
        q = Rs * .19; y = cy - Rs * 1.16; d.ellipse((cx - q, y - q, cx + q, y + q), fill=CREAM + (255,))
    return critter(R, c1, c2, blink, mouth, back, front)

# Plume, rouge-gorge
def plume(blink, mouth, R, flap=0):
    R = int(R * .6); c1, c2 = hexc('#b9a183'), hexc('#85705a')
    def back(d, cx, cy, Rs):
        for sg in (-1, 1):
            x, y = cx + sg * Rs * 1.02, cy + Rs * (.12 - .5 * flap)
            d.ellipse((x - Rs * .42, y - Rs * .3, x + Rs * .42, y + Rs * .3), fill=c2 + (255,))
        d.polygon([(cx - Rs * .1, cy - Rs * .85), (cx + Rs * .04, cy - Rs * 1.3), (cx + Rs * .16, cy - Rs * .85)], fill=c2 + (255,))
    def front(d, cx, cy, Rs):
        d.ellipse((cx - Rs * .66, cy - Rs * .02, cx + Rs * .66, cy + Rs * .92), fill=hexc('#e8562f') + (255,))
    return critter(R, c1, c2, blink, mouth, back, front, beak=True)

PERSOS['noisette'] = noisette
PERSOS['barnabe'] = barnabe
PERSOS['plume'] = plume
PERSOS['plume_vol'] = lambda blink, mouth, R: plume(blink, mouth, R, 1)

# ---------- Pico, le petit sapin ----------
PW, PH = 560, 700        # taille de dessin ; le bas du pot (ou du tronc) est à y = PH - 14
TIERS = [(250, 590, 250), (160, 455, 205), (75, 325, 158), (14, 205, 108)]   # (sommet, base, demi-largeur)
BOULES = [(-150, 560, 0), (-20, 580, 1), (120, 562, 2), (-190, 505, 3), (185, 512, 0), (-110, 432, 2), (112, 436, 3), (-76, 312, 1), (70, 306, 0), (0, 196, 2)]
BONBONS = [(-72, 566, 0), (60, 575, 1), (160, 430, 0), (-160, 425, 1), (0, 318, 0)]
LUMIERES = [(-210, 556), (-95, 590), (25, 592), (190, 566), (-60, 442), (55, 446), (150, 392), (-140, 380), (-110, 280), (105, 275), (-36, 296), (40, 180), (-50, 165), (10, 120)]
ORN = ['#d92f2b', '#f1b92f', '#4f8fd6', '#e87fae']
def zig(top, base, hw, snow=False):
    """Étage de branches : triangle aux bords bombés, bas festonné."""
    c = PW / 2; n = 7; pts = [(c, top)]
    for i in range(1, 13):
        k = i / 12; pts.append((c + hw * (k ** 1.25), top + (base - top) * k))
    for i in range(n * 8 + 1):
        k = i / (n * 8); x = c + hw - 2 * hw * k
        pts.append((x, base + 22 * abs(math.sin(k * n * math.pi)) + 14 * (1 - (2 * k - 1) ** 2)))
    for i in range(12, 0, -1):
        k = i / 12; pts.append((c - hw * (k ** 1.25), top + (base - top) * k))
    return pts
def bonbon(kind):
    def f(d, S):
        if kind:
            d.polygon([(4 * S, 16 * S), (18 * S, 27 * S), (4 * S, 38 * S)], fill=hexc('#f5a3c7') + (255,)); d.polygon([(62 * S, 16 * S), (48 * S, 27 * S), (62 * S, 38 * S)], fill=hexc('#f5a3c7') + (255,))
            d.ellipse((14 * S, 10 * S, 52 * S, 44 * S), fill=hexc('#e84f8a') + (255,)); d.arc((20 * S, 16 * S, 46 * S, 38 * S), 180, 300, fill=(255, 255, 255, 255), width=4 * S)
        else:
            pts = [(26, 62), (26, 24), (29, 15), (37, 10), (46, 13), (50, 22), (50, 28)]
            for w, col in ((13, CREAM),): 
                d.line([(x * S, y * S) for x, y in pts], fill=col + (255,), width=w * S, joint='curve')
                for x, y in (pts[0], pts[-1]): d.ellipse(((x - 6.5) * S, (y - 6.5) * S, (x + 6.5) * S, (y + 6.5) * S), fill=col + (255,))
            for y in (58, 46, 34): d.polygon([(19.5 * S, (y + 3) * S), (32.5 * S, (y - 4) * S), (32.5 * S, (y + 2) * S), (19.5 * S, (y + 9) * S)], fill=RED + (255,))
            d.ellipse((31 * S, 4 * S, 43 * S, 16 * S), fill=RED + (255,)); d.ellipse((44 * S, 18 * S, 56 * S, 28 * S), fill=RED + (255,))
    return sprite(f, 66, 72, (2, 3, 3, .25))
def boule(i, r=25):
    c = hexc(ORN[i])
    def f(d, S):
        x = y = 34
        d.rectangle(((x - 6) * S, (y - r - 8) * S, (x + 6) * S, (y - r + 3) * S), fill=hexc('#c99a3a') + (255,))
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=c + (255,))
        d.ellipse(((x - r * .6) * S, (y - r * .65) * S, (x - r * .05) * S, (y - r * .1) * S), fill=(255, 255, 255, 120))
    return sprite(f, 68, 68, (2, 3, 3, .25))
def etoile(r=52, col='#ffd35a', n=5, inner=.48):
    def f(d, S):
        c = r * 1.25; pts = []
        for i in range(2 * n):
            q = r if i % 2 == 0 else r * inner; a = -math.pi / 2 + i * math.pi / n; pts.append(((c + q * math.cos(a)) * S, (c + q * math.sin(a)) * S))
        d.polygon(pts, fill=hexc(col) + (255,))
    s = int(r * 2.5); return sprite(f, s, s, (2, 3, 4, .25))
_P = {}
def pico_img(blink, mouth, deco=False, pot=True, snow=False):
    key = (blink, mouth, deco, pot, snow)
    if key in _P: return _P[key]
    S = 2; im = Image.new('RGBA', (PW * S, PH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = PW / 2
    d.rectangle(((c - 26) * S, 560 * S, (c + 26) * S, (PH - 14) * S), fill=hexc('#7a5136') + (255,))
    if pot:
        d.polygon([((c - 88) * S, 622 * S), ((c + 88) * S, 622 * S), ((c + 66) * S, (PH - 14) * S), ((c - 66) * S, (PH - 14) * S)], fill=hexc('#c9653f') + (255,))
        d.rounded_rectangle(((c - 98) * S, 606 * S, (c + 98) * S, 634 * S), 8 * S, fill=hexc('#dd7c50') + (255,))
    im = grain(im.resize((PW, PH), Image.LANCZOS))
    greens = ['#2f7d4a', '#378a52', '#40985b', '#4aa565']
    for (top, base, hw), g in zip(TIERS, greens):
        la = Image.new('RGBA', (PW * S, PH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(la)
        pts = zig(top, base, hw); d.polygon([(x * S, y * S) for x, y in pts], fill=hexc(g) + (255,))
        r = np.random.default_rng(int(top))
        for _ in range(int(hw / 5)):       # aiguilles
            k = r.uniform(.25, .9); y = top + (base - top) * k; x = c + r.uniform(-.8, .8) * hw * k ** 1.25
            d.line([(x * S, y * S), ((x + (8 if x > c else -8)) * S, (y + 15) * S)], fill=lerp(hexc(g), (10, 60, 40), .35) + (255,), width=3 * S)
        if snow:
            for sg in (-1, 1):
                for j in range(5):
                    k = .45 + j * .12; x = c + sg * hw * k ** 1.25 * .93; y = top + (base - top) * k; q = 13 + j * 2
                    d.ellipse(((x - q * 1.2) * S, (y - q * .7) * S, (x + q * 1.2) * S, (y + q * .6) * S), fill=(250, 253, 255, 255))
        im.alpha_composite(shadowed(grain(la.resize((PW, PH), Image.LANCZOS)), 0, 7, 6, .3))
    if snow:
        la = Image.new('RGBA', (PW * S, PH * S), (0, 0, 0, 0)); ImageDraw.Draw(la).ellipse(((c - 26) * S, 6 * S, (c + 26) * S, 44 * S), fill=(250, 253, 255, 255)); im.alpha_composite(la.resize((PW, PH), Image.LANCZOS))
    if deco:
        guirlandes(im, 1.)
        for x, y, i in BOULES: put_c(im, boule(i), c + x, y)
        for x, y, i in BONBONS: put_c(im, bonbon(i), c + x, y)
    la = Image.new('RGBA', (PW * 3, PH * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(la)
    eyes(d, c * 3, 400 * 3, 118 * 3, blink); mouth_(d, c * 3, 385 * 3, 118 * 3, mouth)
    im.alpha_composite(la.resize((PW, PH), Image.LANCZOS))
    _P[key] = shadowed(im, 5, 8, 8, .25); return _P[key]
def guirlandes(im, k):
    """Guirlandes dorées, dessinées de gauche à droite jusqu'à la fraction k."""
    S = 2; la = Image.new('RGBA', (PW * S, PH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(la); c = PW / 2
    for j, (y, hw) in enumerate(((522, 196), (462, 0), (340, 0), (258, 98), (150, 60))):
        if not hw: continue
        kk = clamp(k * 3 - [0, 0, 0, 1, 2][j]); n = int(40 * kk)
        for i in range(n):
            u = i / 39 * 2 - 1; x = c + u * hw; yy = y + 26 * (1 - u * u); q = 6.5
            d.ellipse(((x - q) * S, (yy - q) * S, (x + q) * S, (yy + q) * S), fill=hexc('#f6cf5e' if i % 2 else '#fff0b8') + (255,))
    im.alpha_composite(la.resize((PW, PH), Image.LANCZOS))
def pico(fr, x, foot, t, sc=1., mouth=False, deco=False, pot=True, snow=False, ang=0., sq=0.):
    blink = ((t * .41 + .3) % 1) < .035
    im = pico_img(blink, mouth, deco, pot, snow); w, h = int(PW * sc * (1 + sq)), int(PH * sc * (1 - sq))
    s = im.resize((w, h), Image.BILINEAR)
    if ang:      # rotation autour du pied
        c = Image.new('RGBA', (w, 2 * h), (0, 0, 0, 0)); c.alpha_composite(s, (0, int(14 * sc))); s = c.rotate(ang, Image.BICUBIC)
        put(fr, s, x - w / 2, foot - h); return
    put(fr, s, x - w / 2, foot - h + 14 * sc)
def lueurs(fr, x, foot, sc, t, k=1.):
    """Petites lumières qui clignotent sur Pico."""
    cs = ['#ffe27a', '#ff8f7a', '#9fe0ff', '#ffc2e0']
    for i, (u, v) in enumerate(LUMIERES):
        if i >= k * len(LUMIERES): break
        a = .45 + .55 * (math.sin(t * 4 + i * 1.9) * .5 + .5)
        put_alpha(fr, halo(cs[i % 4]), x + u * sc - 30, foot - (PH - 14 - v) * sc - 30, a)
_H = {}
def halo(col, r=30):
    if (col, r) not in _H:
        yy, xx = np.mgrid[0:2 * r, 0:2 * r]; q = np.hypot(xx - r + .5, yy - r + .5) / r
        a = np.where((q < .27) & (r < 100), 255, np.clip(1 - q, 0, 1) ** 1.6 * 190); ar = np.zeros((2 * r, 2 * r, 4), np.uint8)
        ar[..., :3] = hexc(col); ar[..., 3] = a; _H[(col, r)] = Image.fromarray(ar, 'RGBA')
    return _H[(col, r)]

# ---------- Décors d'hiver ----------
def arbre_nu(seed, h, col='#7c6251'):
    """Arbre sans feuilles, neige sur les branches."""
    S = 2; w = int(h * .95); im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); tips = []
    def br(x, y, a, l, q, n):
        x2, y2 = x + math.cos(a) * l, y - math.sin(a) * l
        d.line([(x * S, y * S), (x2 * S, y2 * S)], fill=hexc(col) + (255,), width=max(2, int(q * S)))
        d.ellipse(((x2 - q / 2) * S, (y2 - q / 2) * S, (x2 + q / 2) * S, (y2 + q / 2) * S), fill=hexc(col) + (255,))
        if n < 4 and abs(math.cos(a)) > .35: d.line([(x * S, (y - q * .55) * S), (x2 * S, (y2 - q * .55) * S)], fill=(252, 254, 255, 255), width=max(2, int(q * .5 * S)))
        if n == 0: tips.append((x2, y2)); return
        for da in (-.5, .45): br(x2, y2, a + da + r.uniform(-.15, .15), l * r.uniform(.68, .8), q * .66, n - 1)
    br(w / 2, h, math.pi / 2, h * .28, h * .062, 4)
    return shadowed(grain(im.resize((w, h), Image.LANCZOS)), 3, 5, 5, .2), tips
def sapinet(h, col, snow=True):
    def f(d, S):
        w = h * .7; c = w / 2
        d.rectangle(((c - h * .04) * S, h * .85 * S, (c + h * .04) * S, h * S), fill=hexc('#6d4c38') + (255,))
        for top, base, hw in ((.38, .9, .46), (.18, .64, .36), (0, .38, .25)):
            d.polygon([(c * S, top * h * S), ((c + hw * w) * S, base * h * S), ((c - hw * w) * S, base * h * S)], fill=hexc(col) + (255,))
            if snow: 
                k = .42; d.polygon([(c * S, top * h * S), ((c + hw * w * k) * S, (top + (base - top) * k) * h * S), (c * S, (top + (base - top) * k * .75) * h * S), ((c - hw * w * k) * S, (top + (base - top) * k) * h * S)], fill=(250, 253, 255, 255))
    return sprite(f, int(h * .7), int(h), (3, 5, 5, .2))
def monts(cols, cap, base, seed, hmin, hmax, n):
    S = 2; im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for i in range(n):
        x = (i + r.uniform(.2, .8)) * W / n; h = r.uniform(hmin, hmax); w = h * r.uniform(.85, 1.1)
        c = lerp(hexc(cols[0]), hexc(cols[1]), r.uniform(0, 1))
        d.polygon([(x * S, (base - h) * S), ((x + w) * S, base * S), ((x - w) * S, base * S)], fill=c + (255,))
        k = .34; pts = [(x, base - h), (x + w * k, base - h * (1 - k)), (x + w * k * .55, base - h * (1 - k * .78)), (x + w * .1, base - h * (1 - k * 1.1)), (x - w * k * .4, base - h * (1 - k * .75)), (x - w * k, base - h * (1 - k))]
        d.polygon([(a * S, b * S) for a, b in pts], fill=hexc(cap) + (255,))
    return shadowed(grain(im.resize((W, H), Image.LANCZOS)), 0, -4, 8, .15)
def neige(base, amp, seed, col, freq=1.):
    S = 2; r = np.random.default_rng(seed); p = r.uniform(0, 6.28, 2); im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    pts = [(x * S, (base + amp * (.7 * math.sin(x / 420 * freq + p[0]) + .3 * math.sin(x / 170 * freq + p[1]))) * S) for x in range(0, W + 20, 20)]
    ImageDraw.Draw(im).polygon([(0, H * S)] + pts + [(W * S, H * S)], fill=hexc(col) + (255,))
    return shadowed(grain(im.resize((W, H), Image.LANCZOS)), 0, -6, 9, .16)
class Flocons:
    def __init__(self, n=110, seed=4, a=255):
        r = np.random.default_rng(seed); self.a = a
        self.p = [(r.uniform(0, W), r.uniform(0, H), r.uniform(45, 130), r.uniform(0, 6.28), r.uniform(3, 8)) for _ in range(n)]
    def draw(self, fr, tl, dx=0, k=1.):
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for x, y0, sp, ph, q in self.p[:int(len(self.p) * k)]:
            y = (y0 + tl * sp) % (H + 40) - 20; xx = (x + 26 * math.sin(tl + ph) + dx * tl * (q / 5)) % (W + 40) - 20
            d.ellipse((xx - q, y - q, xx + q, y + q), fill=(255, 255, 255, self.a))
        fr.alpha_composite(L)
def luge():
    def f(d, S):
        r = hexc('#d63a33'); w = hexc('#d9a066')
        d.line([(30 * S, 112 * S), (640 * S, 112 * S)], fill=r + (255,), width=14 * S)
        d.arc((590 * S, 12 * S, 690 * S, 119 * S), -90, 90, fill=r + (255,), width=14 * S)
        for x in (120, 330, 540): d.rectangle(((x - 8) * S, 56 * S, (x + 8) * S, 110 * S), fill=lerp(w, (60, 30, 10), .3) + (255,))
        d.rounded_rectangle((20 * S, 36 * S, 600 * S, 62 * S), 10 * S, fill=w + (255,))
        d.line([(40 * S, 49 * S), (580 * S, 49 * S)], fill=lerp(w, (60, 30, 10), .25) + (255,), width=3 * S)
    return sprite(f, 710, 130)
def jouet(kind):
    def f(d, S):
        if kind == 'train':
            d.rounded_rectangle((20 * S, 60 * S, 130 * S, 112 * S), 10 * S, fill=hexc('#4f8fd6') + (255,)); d.rectangle((90 * S, 22 * S, 146 * S, 112 * S), fill=hexc('#d63a33') + (255,))
            d.rectangle((82 * S, 12 * S, 154 * S, 26 * S), fill=hexc('#f1b92f') + (255,)); d.rectangle((102 * S, 38 * S, 134 * S, 64 * S), fill=CREAM + (255,)); d.rectangle((34 * S, 30 * S, 54 * S, 62 * S), fill=hexc('#f1b92f') + (255,))
            for x in (42, 82, 126): d.ellipse(((x - 18) * S, 94 * S, (x + 18) * S, 130 * S), fill=INK + (255,)); d.ellipse(((x - 8) * S, 104 * S, (x + 8) * S, 120 * S), fill=CREAM + (255,))
        elif kind == 'tambour':
            d.rectangle((24 * S, 44 * S, 136 * S, 112 * S), fill=hexc('#3f9a5c') + (255,)); d.ellipse((24 * S, 94 * S, 136 * S, 130 * S), fill=hexc('#3f9a5c') + (255,))
            d.line([((24 + i * 112 / 6) * S, (54 if i % 2 else 112) * S) for i in range(7)], fill=CREAM + (255,), width=5 * S)
            d.ellipse((20 * S, 24 * S, 140 * S, 64 * S), fill=hexc('#f1b92f') + (255,)); d.ellipse((28 * S, 28 * S, 132 * S, 58 * S), fill=CREAM + (255,))
        else:
            d.ellipse((22 * S, 18 * S, 134 * S, 130 * S), fill=hexc('#f1b92f') + (255,))
            d.pieslice((22 * S, 18 * S, 134 * S, 130 * S), 200, 260, fill=hexc('#d63a33') + (255,)); d.pieslice((22 * S, 18 * S, 134 * S, 130 * S), 320, 380, fill=hexc('#4f8fd6') + (255,)); d.pieslice((22 * S, 18 * S, 134 * S, 130 * S), 80, 140, fill=hexc('#3f9a5c') + (255,))
            d.ellipse((64 * S, 60 * S, 92 * S, 88 * S), fill=CREAM + (255,))
    return sprite(f, 160, 140)

def salon():
    """Intérieur du chalet : lambris, fenêtre sur la nuit, cheminée, plancher et tapis."""
    S = 2; im = Image.new('RGBA', (W * S, H * S), hexc('#d9a673') + (255,)); d = ImageDraw.Draw(im); r = np.random.default_rng(6)
    for i in range(16):
        d.rectangle((i * 120 * S, 0, (i * 120 + 116) * S, 780 * S), fill=lerp(hexc('#dcab78'), hexc('#c98f5d'), r.uniform(0, 1)) + (255,))
    d.rectangle((0, 760 * S, W * S, 784 * S), fill=hexc('#8f5d3c') + (255,))
    d.rectangle((0, 784 * S, W * S, H * S), fill=hexc('#a8704a') + (255,))
    for y in (850, 930, 1010): d.line([(0, y * S), (W * S, y * S)], fill=hexc('#94603e') + (255,), width=4 * S)
    d.ellipse((470 * S, 800 * S, 1450 * S, 960 * S), fill=hexc('#b8343a') + (255,)); d.ellipse((510 * S, 812 * S, 1410 * S, 946 * S), fill=hexc('#f2d9a8') + (255,)); d.ellipse((550 * S, 824 * S, 1370 * S, 932 * S), fill=hexc('#cc4a48') + (255,))
    im = grain(im.resize((W, H), Image.LANCZOS))
    def cadre(d, S):
        d.rounded_rectangle((10 * S, 10 * S, 390 * S, 410 * S), 14 * S, fill=hexc('#8a5636') + (255,)); d.rectangle((36 * S, 36 * S, 364 * S, 384 * S), fill=hexc('#1f3468') + (255,))
        d.polygon([(36 * S, 384 * S), (36 * S, 300 * S), (130 * S, 210 * S), (220 * S, 310 * S), (290 * S, 240 * S), (364 * S, 320 * S), (364 * S, 384 * S)], fill=hexc('#dfeaf8') + (255,))
        rr = np.random.default_rng(9)
        for _ in range(26): x, y, q = rr.uniform(46, 354), rr.uniform(46, 290), rr.uniform(2, 5); d.ellipse(((x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S), fill=(255, 255, 255, 255))
        d.rectangle((192 * S, 30 * S, 208 * S, 390 * S), fill=hexc('#8a5636') + (255,)); d.rectangle((30 * S, 200 * S, 370 * S, 214 * S), fill=hexc('#8a5636') + (255,))
        d.ellipse((30 * S, 362 * S, 370 * S, 400 * S), fill=(250, 253, 255, 255)); d.rectangle((0, 396 * S, 400 * S, 420 * S), fill=hexc('#a56c45') + (255,))
    put(im, sprite(cadre, 400, 430), 130, 150)
    def chem(d, S):
        d.rectangle((90 * S, 0, 350 * S, 200 * S), fill=hexc('#b9aaa0') + (255,)); d.rectangle((20 * S, 200 * S, 420 * S, 620 * S), fill=hexc('#c9bab0') + (255,))
        rr = np.random.default_rng(3)
        for y in range(0, 620, 52):
            for x in range(20 - (y // 52 % 2) * 44, 420, 88):
                if y < 200 and (x < 90 or x + 80 > 350): continue
                d.rounded_rectangle((max(x, 22) * S, y * S, min(x + 82, 418) * S, (y + 46) * S), 8 * S, fill=lerp(hexc('#cdbfb5'), hexc('#a99a90'), rr.uniform(0, 1)) + (255,))
        d.rounded_rectangle((0, 180 * S, 440 * S, 216 * S), 8 * S, fill=hexc('#8a5636') + (255,))
        d.pieslice((90 * S, 290 * S, 350 * S, 560 * S), 180, 360, fill=hexc('#3a2622') + (255,)); d.rectangle((90 * S, 424 * S, 350 * S, 620 * S), fill=hexc('#3a2622') + (255,))
    put(im, sprite(chem, 450, 630), 1440, 160)
    return im

# ---------- Aurore boréale ----------
def aurore(fr, tl):
    w, h = 240, 80; x = np.arange(w); L = np.zeros((h, w, 4), np.float32); yy = np.arange(h)[:, None]
    for j, (col, y0, sp) in enumerate((('#5ff0b0', 40, .5), ('#7fd0ff', 30, -.37), ('#c99bff', 22, .3))):
        yb = y0 + 8 * np.sin(x / 26 + tl * sp + j) + 4 * np.sin(x / 11 - tl * sp * 1.6); up = (yb - yy)
        a = np.where(up > 0, np.exp(-up / 13.), np.exp(up / 2.2)) * (.5 + .3 * np.sin(x / 6. + tl * .8 + j * 2)) * .75
        c = np.array(hexc(col), np.float32); na = a[..., None]
        L[..., :3] = L[..., :3] * (1 - na) + c * na; L[..., 3] = 1 - (1 - L[..., 3]) * (1 - a)
    rgb = L[..., :3] / np.maximum(L[..., 3:4], .001)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), L[..., 3] * 235]).astype(np.uint8), 'RGBA').resize((W, 640), Image.BICUBIC)
    fr.alpha_composite(im, (0, 0))

# ---------- Scènes ----------
BLANC = hexc('#f4f9fd')
class Scenes(Base):
    def prepare(self):
        n = self.name; med = lambda s: font('Poppins-Medium.ttf', s)
        self.fl = Flocons()
        if n in ('intro', 'v1'):
            f = gradient('#9fd3ec', '#fdf1e2')
            f.alpha_composite(monts(('#a9c4dc', '#8fb0cf'), '#ffffff', 640, 5, 240, 400, 6))
            f.alpha_composite(neige(600, 26, 2, '#dcebf6'))
            for i in range(17): s = sapinet(int(90 + (i * 37) % 50), '#6fa394'); put(f, s, i * 118 - 30, 625 - s.height + (i * 23) % 24)
            self.nus = []
            f.alpha_composite(neige(690, 22, 8, '#e9f3fa'))
            for i, (x, h) in enumerate(((150, 470), (470, 380), (1420, 390), (1760, 500))):
                s, tips = arbre_nu(i + 3, h); y = 770 - h; put(f, s, x - s.width / 2, y); self.nus.append([(x - s.width / 2 + a, y + c) for a, c in tips])
            f.alpha_composite(neige(770, 14, 12, '#f8fcff')); self.fond = f
        if n == 'luge':
            self.ciel = gradient('#8ccbe9', '#fbeede'); self.ciel.alpha_composite(monts(('#a9c4dc', '#86a9cb'), '#ffffff', 760, 9, 300, 520, 5))
            self.sn = [sapinet(h, c) for h, c in ((240, '#4d8f72'), (300, '#3f8064'), (200, '#5a9c80'))]; self.luge = luge()
            self.oc = paper_card(560, 120); self.ot = text_img(['Tous en luge !'], lora(66), RED)
            self.sol = sun(80, hexc('#ffe08a'), hexc('#ffd05a'))
        if n == 'v2':
            self.fond = salon(); self.bo = [boule(i) for i in range(4)]; self.bb = [bonbon(0), bonbon(1)]; self.st = etoile()
            self.jo = [jouet(k) for k in ('train', 'tambour', 'ballon')]
        if n in ('v3', 'outro'):
            f = gradient('#0f1f52', '#4a5fa8'); d = ImageDraw.Draw(f); r = np.random.default_rng(5)
            self.sts = [(r.uniform(0, W), r.uniform(0, 560), r.uniform(1.5, 4), r.uniform(0, 6)) for _ in range(110)]; self.ciel = f
            m = monts(('#5c78b4', '#4a659f'), '#dfe9fb', 840, 21, 260, 430, 6)
            m.alpha_composite(neige(800, 18, 4, '#8fa8d8'))
            for i in range(20): s = sapinet(int(70 + (i * 31) % 46), '#2f5a78'); put(m, s, i * 100 - 20, 828 - s.height + (i * 17) % 26)
            S = 2; la = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))       # le sommet, au premier plan
            pts = [(x * S, (1000 - 235 * math.exp(-((x - 960) / 620) ** 2 * 1.0) + 7 * math.sin(x / 60)) * S) for x in range(0, W + 20, 20)]
            ImageDraw.Draw(la).polygon([(0, H * S)] + pts + [(W * S, H * S)], fill=hexc('#dbe7fb') + (255,))
            m.alpha_composite(shadowed(grain(la.resize((W, H), Image.LANCZOS)), 0, -7, 10, .25)); self.devant = m
            self.st = etoile(); self.ray = etoile(30, '#fff3b8', 4, .25)
        if n == 'intro':
            self.sign = paper_card(1060, 284); self.title = text_img(['Mon beau sapin'], lora(122), RED, 8); self.sub = text_img(['Chant de Noël à chanter ensemble'], med(38), INK)
        if n == 'outro':
            self.card2 = paper_card(1240, 250); self.bye = text_img(['À bientôt !'], lora(112), RED)
            self.credit = text_img(['Chanson traditionnelle · Arrangement original'], med(34), INK)

    # --- intro : la forêt blanche, Pico secoue sa neige, les amis arrivent
    def do_intro(self, fr, t, tl, b):
        fr.alpha_composite(self.fond)
        sec = 0 if b < 14 else max(0, 1 - (b - 14) / 2) * math.sin((b - 14) * 14)
        pico(fr, 960, 880, t, .72, mouth=b > 14, pot=False, snow=b < 14.6, ang=5 * sec)
        if 14 < b < 17:      # la neige tombe des branches
            d = ImageDraw.Draw(fr); r = np.random.default_rng(2); T = (b - 14) * B
            for _ in range(34):
                u, v, vx, q = r.uniform(-150, 150), r.uniform(430, 780), r.uniform(-170, 170), r.uniform(6, 15); y = v - 120 * T + 900 * T * T
                if y < 890: d.ellipse((960 + u + vx * T - q, y - q, 960 + u + vx * T + q, y + q), fill=(255, 255, 255, 255))
        for key, x0, x1, st, R in (('noisette', -200, 560, 5, 150), ('barnabe', W + 220, 1370, 7, 150)):
            k = ease((b - st) / 5); draw_char(fr, key, x0 + (x1 - x0) * k, 885, t, b, hop=30, phase=.3 * (key == 'barnabe'), R=R, scale=.95)
        k = ease((b - 9) / 5); px, py = -120 + 370 * k, 470 + 250 * k - 120 * math.sin(k * math.pi)
        draw_char(fr, 'plume_vol' if k < 1 and int(tl * 9) % 2 else 'plume', px, py + 165 * k, t, b, hop=0 if k < 1 else 16, R=150, scale=.95)
        self.fl.draw(fr, tl)
        k = back((b - .4) / 2)
        if k > 0:
            sy = 26 - (1 - k) * 700 + 5 * math.sin(tl * 2)
            put(fr, self.sign, (W - self.sign.width) / 2, sy); put(fr, self.title, (W - self.title.width) / 2, sy + 46); put(fr, self.sub, (W - self.sub.width) / 2, sy + 212)
        if b < 1: put_fade(fr, 1 - b, BLANC)
        sweep(fr, (b - (self.len - .5)) / .5, BLANC)

    # --- v1 : les autres arbres perdent leurs dernières feuilles, Pico reste vert
    def do_v1(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); d = ImageDraw.Draw(fr); r = np.random.default_rng(11)
        for tips in self.nus:
            for i, (x, y) in enumerate(tips):
                if i % 2: continue
                st = r.uniform(13, 24); ph = r.uniform(0, 6.28); q = r.uniform(9, 14); T = max(0, b - st) * B
                yy = y + 95 * T; xx = x + 34 * math.sin(T * 2.4 + ph) * min(1, T); col = hexc(['#d9772f', '#e8a53a', '#b9512c'][int(r.integers(3))])
                if yy > 850: yy = 850 + (i * 13) % 30
                wq = q * (.5 + .5 * abs(math.cos(T * 3 + ph))); d.ellipse((xx - wq, yy - q * .7, xx + wq, yy + q * .7), fill=col + (255,))
        sing = self.ly.singing(b)
        g = math.exp(-((b - 31) / 3) ** 2) + math.exp(-((b - 5) / 3) ** 2)       # Pico se redresse sur « Mon beau sapin »
        pico(fr, 960, 880, t, .86 + .05 * g, mouth=sing, pot=False, ang=2.2 * math.sin(b / 3 * 2 * math.pi), sq=-.02 * g)
        a = b / 12 * 2 * math.pi        # les trois amis tournent devant et derrière
        for i, (k, x) in enumerate((('noisette', 560), ('barnabe', 1370))):
            draw_char(fr, k, x + 45 * math.sin(a + i * math.pi), 890, t, b / 1.5, hop=34, sing=sing, phase=i * .5, R=160)
        pk = ease((b - 14) / 8); px = 270 + 1395 * pk; py = 868 - 560 * math.sin(pk * math.pi)
        draw_char(fr, 'plume_vol' if 0 < pk < 1 and int(tl * 9) % 2 else 'plume', px, py, t, b, hop=0 if 0 < pk < 1 else 18, sing=sing, R=150, phase=.2)
        self.fl.draw(fr, tl, k=.7)
        self.ly.draw(fr, b)
        sweep(fr, 1 - b / .5, BLANC, rev=True); sweep(fr, (b - (self.len - .5)) / .5, hexc('#7cc0e0'))

    # --- luge (séquence inédite) : Pico descend la montagne dans son pot
    def do_luge(self, fr, t, tl, b):
        fr.alpha_composite(self.ciel); put(fr, self.sol.rotate(tl * 8, Image.BILINEAR), 1530, 20)
        pente = .2; sc = tl * 620
        sautb = [(12, 3), (21, 3), (30, 4)]        # (temps, durée) des bosses
        def sol(x, off=0, k=1.): return 640 + off + (x - 960) * pente + 16 * math.sin((x + sc * k) / 210)
        for k, off, col, sz, gap in ((.35, -110, '#d3e5f3', 1, 430), (.65, -50, '#e4f0f8', 1.25, 560)):
            d = ImageDraw.Draw(fr)
            for i in range(-1, 8):
                x = i * gap - (sc * k) % gap; j = int((sc * k) // gap) + i; s = self.sn[j % 3]
                if sz != 1: s = s.resize((int(s.width * sz), int(s.height * sz)), Image.BILINEAR)
                put(fr, s, x - s.width / 2, sol(x, off, k) - s.height + 22)
            ImageDraw.Draw(fr).polygon([(0, H)] + [(x, sol(x, off, k)) for x in range(0, W + 20, 20)] + [(W, H)], fill=hexc(col) + (255,))
        pts = [(x, sol(x, 110)) for x in range(0, W + 20, 20)]
        d = ImageDraw.Draw(fr); d.polygon([(0, H)] + pts + [(W, H)], fill=hexc('#fafdff') + (255,)); d.line(pts, fill=hexc('#cfe0ee') + (255,), width=5)
        lx = 900 + 60 * math.sin(tl * .9); lx += -1500 * (1 - ease(b / 3)) + 1700 * ease((b - 36.5) / 2.5)
        h = 0; ang = -math.degrees(math.atan(pente))
        for st, du in sautb:
            k = (b - st) / du
            if 0 <= k < 1: h = (170 if du == 3 else 230) * 4 * k * (1 - k); ang += 20 * math.cos(k * math.pi)
        gy = sol(lx, 110) + 20
        for st, du in sautb:        # tremplin de neige qui passe sous la luge
            x = lx + 60 - (tl - st * B) * 620
            if -400 < x < W + 400:
                up = [(x - 420 + 420 * i / 20, sol(x - 420 + 420 * i / 20, 110) - 95 * (i / 20) ** 2.2) for i in range(21)]
                d.polygon(up + [(x + 26, sol(x, 110) - 70), (x + 14, sol(x, 110) - 20), (x + 50, sol(x + 50, 110) + 8), (x - 420, sol(x - 420, 110) + 8)], fill=hexc('#fafdff') + (255,))
                d.line(up + [(x + 26, sol(x, 110) - 70), (x + 14, sol(x, 110) - 20), (x + 50, sol(x + 50, 110))], fill=hexc('#c3d7e8') + (255,), width=6, joint='curve')
        G = Image.new('RGBA', (1000, 1000), (0, 0, 0, 0)); cheer = h > 10 or (b % 6) > 4
        base = 760
        draw_char(G, 'noisette', 235, base + 14, t, b, hop=14 if h < 10 else 0, sing=cheer, R=125, phase=.4)
        pico(G, 475, base + 10, t, .66, mouth=cheer, ang=4 * math.sin(tl * 5))
        draw_char(G, 'barnabe', 705, base + 18, t, b, hop=14 if h < 10 else 0, sing=cheer, R=135)
        put(G, self.luge, 150, base - 44)
        G = G.rotate(ang, Image.BICUBIC, center=(500, 860)); put(fr, G, lx - 500, gy - h - 850)
        if h < 10 and 2 < b < 37:        # gerbe de neige derrière les patins
            r = np.random.default_rng(int(tl * 30)); d = ImageDraw.Draw(fr)
            for _ in range(26):
                u = r.uniform(0, 1); x = lx - 330 - 260 * u; y = sol(x, 110) - r.uniform(0, 110) * math.sqrt(u) + 6; q = r.uniform(5, 15) * (1.2 - u); d.ellipse((x - q, y - q, x + q, y + q), fill=(255, 255, 255, 255))
        draw_char(fr, 'plume_vol' if int(tl * 9) % 2 else 'plume', lx + 520 + 60 * math.sin(tl * 1.7), 470 + 60 * math.sin(tl * 2.3), t, b, hop=0, R=150, tilt=8 * math.sin(tl * 3))
        self.fl.draw(fr, tl, dx=-260)
        k = back((b - 2) / 1.3) - 1.2 * ease((b - 10) / 1)
        if k > 0: y = 60 - (1 - min(k, 1)) * 400; put(fr, self.oc, (W - self.oc.width) / 2, y); put(fr, self.ot, (W - self.ot.width) / 2, y + 20)
        sweep(fr, 1 - b / .5, hexc('#7cc0e0'), rev=True); sweep(fr, (b - (self.len - .5)) / .5, hexc('#b8343a'))

    # --- v2 : au chalet, on décore Pico au fil des paroles
    def do_v2(self, fr, t, tl, b):
        fr.alpha_composite(self.fond); d = ImageDraw.Draw(fr)
        for j, (w, h, col) in enumerate(((74, 150, '#e8562f'), (52, 108, '#f6a23a'), (28, 64, '#ffe27a'))):       # feu
            for i in (-1, 0, 1):
                x = 1662 + i * w * .8; hh = h * (1 - .28 * abs(i)) * (1 + .13 * math.sin(tl * 9 + i * 2 + j)); sx = 7 * math.sin(tl * 7 + i + j)
                d.polygon([(x + sx, 764 - hh), (x + w * .5, 764 - hh * .35), (x + w * .3, 764), (x - w * .3, 764), (x - w * .5, 764 - hh * .35)], fill=hexc(col) + (255,))
        d.rounded_rectangle((1570, 752, 1755, 776), 10, fill=hexc('#6d4630') + (255,))
        put_alpha(fr, halo('#ffb35a', 330), 1332, 350, .34 + .06 * math.sin(tl * 8))
        X, F, S_ = 960, 880, 1.06; sing = self.ly.singing(b)
        P = lambda u, v: (X + u * S_, F - (PH - 14 - v) * S_)
        pico(fr, X, F, t, S_, mouth=sing)
        gk = clamp((b - 3) / 9)
        if gk > 0:
            g = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); guirlandes(g, gk); g = g.resize((int(PW * S_), int(PH * S_)), Image.BILINEAR); put(fr, g, X - g.width / 2, F - g.height + 14 * S_)
        for i, (u, v, c) in enumerate(BOULES): put_c(fr, self.bo[c], *P(u, v), k=S_ * back((b - 11 - i * .85) / 1.1) if b > 11 + i * .85 else 0)
        for i, (u, v, c) in enumerate(BONBONS): put_c(fr, self.bb[c], *P(u, v), k=S_ * back((b - 21.5 - i * .35) / 1.) if b > 21.5 + i * .35 else 0)
        for i, (x, y) in enumerate(((650, 818), (1225, 812), (1342, 834))):       # joujoux
            if b > 24 + i * .6: k = clamp((b - 24 - i * .6) / 1.2); put_c(fr, self.jo[i], x, y - 400 * (1 - k) ** 2, k=1.05, ang=6 * math.sin(tl * 3 + i))
        if b > 30: k = clamp((b - 30) / 2); sx, sy = P(0, 26); put_c(fr, self.st, sx - 700 * (1 - ease(k)), sy + 330 * (1 - ease(k)) - 120 * math.sin(k * math.pi), k=1.25, ang=360 * (1 - ease(k)))
        if b > 32.5: lueurs(fr, X, F, S_, t, (b - 32.5) / 3)
        for i, (k, x) in enumerate((('noisette', 420), ('barnabe', 1540))):
            draw_char(fr, k, x + 30 * math.sin(b / 6 * math.pi + i * 3), 890, t, b / 1.5, hop=34, sing=sing, phase=i * .5, R=160)
        k = clamp((b - 30) / 2)      # Plume apporte l'étoile
        px, py = (250, 330) if b < 30 else (X - 700 * (1 - ease(k)) - 100 - 150 * ease(k), 480 - 120 * math.sin(k * math.pi) - 100 * ease(k))
        if b < 30: px, py = 330 + 8 * math.sin(tl), 556
        draw_char(fr, 'plume_vol' if b > 30 and int(tl * 9) % 2 else 'plume', px, py, t, b, hop=0 if b > 30 else 12, sing=sing, R=150)
        self.ly.draw(fr, b)
        sweep(fr, 1 - b / .5, hexc('#b8343a'), rev=True); sweep(fr, (b - (self.len - .5)) / .5, hexc('#22397a'))

    def sommet(self, fr, t, tl):
        fr.alpha_composite(self.ciel); d = ImageDraw.Draw(fr)
        for x, y, q, ph in self.sts: q *= .6 + .4 * math.sin(tl * 2 + ph); d.ellipse((x - q, y - q, x + q, y + q), fill=(255, 252, 230, 255))
        aurore(fr, tl + (0 if self.name == 'v3' else self.t0 * .3)); fr.alpha_composite(self.devant)

    # --- v3 : Pico replanté au sommet, sous l'aurore
    def do_v3(self, fr, t, tl, b):
        self.sommet(fr, t, tl); sing = self.ly.singing(b)
        k = (b - 20) / 2.2       # étoile filante sur « la paix »
        if 0 < k < 1:
            x, y = 250 + 900 * k, 90 + 230 * k
            d = ImageDraw.Draw(fr); d.polygon([(x, y - 9), (x - 260 * min(1, 3 * (1 - k)), y - 66), (x, y + 9)], fill=(255, 246, 200, 190)); put_c(fr, self.ray, x, y, 1.6, tl * 200)
        a = b / 13 * 2 * math.pi; px, py = 960 + 430 * math.sin(a), 440 - 70 * math.cos(a * 2)
        draw_char(fr, 'plume_vol' if int(tl * 8) % 2 else 'plume', px, py, t, b, hop=0, sing=sing, R=150, tilt=-10 * math.cos(a))
        pico(fr, 960, 810, t, .86, mouth=sing, deco=True, pot=False); lueurs(fr, 960, 810, .86, t)
        put_alpha(fr, halo('#ffe9a0', 150), 810, 810 - 660 * .86 - 150, .6 + .25 * math.sin(tl * 4)); put_c(fr, self.st, 960, 810 - 660 * .86, 1.05)
        kx = [560, 1360]; sw = 55 * math.sin(b / 6 * math.pi)
        for i, (c, x) in enumerate((('noisette', kx[0]), ('barnabe', kx[1]))):
            xx = x + sw; foot = 1000 - 235 * math.exp(-((xx - 960) / 620) ** 2) + 12
            draw_char(fr, c, xx, foot, t, b / 1.5, hop=30, sing=sing, phase=i * .5, R=150)
        self.fl.draw(fr, tl, k=.35)
        self.ly.draw(fr, b)
        sweep(fr, 1 - b / .5, hexc('#22397a'), rev=True); sweep(fr, (b - (self.len - .5)) / .5, hexc('#22397a'))

    # --- fin
    def do_outro(self, fr, t, tl, b):
        self.sommet(fr, t, tl); calm = b >= 15
        pico(fr, 960, 1010, t, .82, mouth=not calm, deco=True, pot=False); lueurs(fr, 960, 1010, .82, t); put_c(fr, self.st, 960, 1010 - 660 * .82, 1.)
        for i, (c, x) in enumerate((('noisette', 600), ('barnabe', 1320))):
            draw_char(fr, c, x, 985, t, b / 1.5, hop=0 if calm else 30, phase=i * .5, R=160, tilt=6 * math.sin(tl * 3 + i))
        draw_char(fr, 'plume', 345, 1010, t, b, hop=0 if calm else 16, R=150)
        self.fl.draw(fr, tl, k=.35)
        k = back((b - .4) / 1.6); sy = 40 - (1 - k) * 600
        put(fr, self.card2, (W - self.card2.width) / 2, sy); put(fr, self.bye, (W - self.bye.width) / 2, sy + 36); put(fr, self.credit, (W - self.credit.width) / 2, sy + 186)
        sweep(fr, 1 - b / .5, hexc('#22397a'), rev=True)
        end = self.tend - t
        if end < .9: put_fade(fr, 1 - end / .9, CREAM)
