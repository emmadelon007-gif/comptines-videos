# Scènes de "Savez-vous planter les choux" : le potager de Prune la taupe.
# Au petit matin, Prune (taupe ronde au chapeau de paille) et son ami Bertin l'escargot
# plantent des choux, rangée après rangée : avec la main, avec le pied... Une averse de printemps
# fait pousser les choux d'un coup, qui ouvrent les yeux et se mettent à chanter (séquence inédite).
# Puis on plante avec le coude, le genou et le nez, jusqu'au grand bal des choux au soleil couchant.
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

def eyes(d, cx, cy, Rs, blink, ey_=-.1):
    ex, ey = Rs * .36, cy + Rs * ey_
    for sg in (-1, 1):
        X = cx + sg * ex
        if blink:
            d.arc((X - Rs * .17, ey - Rs * .1, X + Rs * .17, ey + Rs * .16), 200, 340, fill=INK + (255,), width=int(Rs * .05))
        else:
            d.ellipse((X - Rs * .18, ey - Rs * .23, X + Rs * .18, ey + Rs * .23), fill=(255, 255, 255, 255))
            d.ellipse((X - Rs * .115, ey - Rs * .13, X + Rs * .115, ey + Rs * .16), fill=INK + (255,))
            d.ellipse((X - Rs * .05, ey - Rs * .09, X + Rs * .03, ey - Rs * .01), fill=(255, 255, 255, 255))
        d.ellipse((X + sg * Rs * .2 - Rs * .13, ey + Rs * .28, X + sg * Rs * .2 + Rs * .13, ey + Rs * .41), fill=(255, 120, 120, 140))

def mouth_(d, cx, cy, Rs, open_, wide=1., my_=.38):
    my = cy + Rs * my_
    if open_:
        d.ellipse((cx - Rs * .15 * wide, my - Rs * .08, cx + Rs * .15 * wide, my + Rs * .22), fill=(120, 26, 38, 255))
        d.ellipse((cx - Rs * .09 * wide, my + Rs * .08, cx + Rs * .09 * wide, my + Rs * .21), fill=(238, 96, 96, 255))
    else:
        d.arc((cx - Rs * .2 * wide, my - Rs * .18, cx + Rs * .2 * wide, my + Rs * .14), 25, 155, fill=INK + (255,), width=int(Rs * .05))

def critter(R, c1, c2, blink, mouth, back=None, front=None, face=True, feet=True, wide=1., my_=.38, feetcol=None):
    """Personnage rond en papier : back(d, cx, cy, Rs) dessine derrière le corps, front(...) devant."""
    body = apple(R, c1, c2, False, feet=feet, leaf=False, tige=False, contour=rond)
    w, h = body.size; S = 3; cx, cy = w * S / 2, h * .54 * S; Rs = R * S
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if back:
        bl = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); back(ImageDraw.Draw(bl), cx, cy, Rs)
        out.alpha_composite(shadowed(grain(bl.resize((w, h), Image.LANCZOS)), 3, 5, 5, .18))
    out.alpha_composite(body)
    top = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(top)
    if front: front(d, cx, cy, Rs)
    if face:
        eyes(d, cx, cy, Rs, blink)
        mouth_(d, cx, cy, Rs, mouth, wide, my_)
    out.alpha_composite(top.resize((w, h), Image.LANCZOS))
    return out

def put_alpha(fr, s, x, y, a):
    if a <= 0: return
    if a < 1:
        s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a)))
    put(fr, s, x, y)

def scaled(s, k):
    k = max(.02, k); return s.resize((max(1, int(s.width * k)), max(1, int(s.height * k))), Image.BILINEAR)

# ---------- Personnages ----------
# Prune, taupe ronde gris velours, museau rose, chapeau de paille à ruban rouge
def prune(blink, mouth, R):
    c1, c2 = hexc('#8f7f8c'), hexc('#5d4c58')
    def back(d, cx, cy, Rs):
        for sg in (-1, 1):   # petites pattes roses
            x, y = cx + sg * Rs * .98, cy + Rs * .25
            d.ellipse((x - Rs * .2, y - Rs * .16, x + Rs * .2, y + Rs * .16), fill=hexc('#f3a6ad') + (255,))
    def front(d, cx, cy, Rs):
        d.ellipse((cx - Rs * .5, cy + Rs * .38, cx + Rs * .5, cy + Rs * .92), fill=hexc('#b9a9b2') + (255,))
        # chapeau de paille
        hy = cy - Rs * .78
        d.ellipse((cx - Rs * .95, hy - Rs * .12, cx + Rs * .95, hy + Rs * .2), fill=hexc('#e7c063') + (255,))
        d.chord((cx - Rs * .55, hy - Rs * .62, cx + Rs * .55, hy + Rs * .3), 180, 360, fill=hexc('#efcf74') + (255,))
        d.rectangle((cx - Rs * .55, hy - Rs * .1, cx + Rs * .55, hy + Rs * .04), fill=hexc('#d63a33') + (255,))
        for k in range(-3, 4):
            d.line([(cx + k * Rs * .12, hy - Rs * .3), (cx + k * Rs * .14, hy - Rs * .14)], fill=hexc('#c99a3e') + (255,), width=int(Rs * .02))
        # museau rose
        d.ellipse((cx - Rs * .13, cy + Rs * .12, cx + Rs * .13, cy + Rs * .3), fill=hexc('#f07f93') + (255,))
        d.ellipse((cx - Rs * .07, cy + Rs * .14, cx - Rs * .01, cy + Rs * .19), fill=(255, 255, 255, 150))
    return critter(R, c1, c2, blink, mouth, back, front, my_=.46)

# Bertin, petit escargot crème à la coquille orange en spirale
def bertin(blink, mouth, R):
    R = int(R * .7); c1, c2 = hexc('#f6e2ad'), hexc('#d9b46a')
    def back(d, cx, cy, Rs):
        sx, sy, sr = cx + Rs * .75, cy - Rs * .2, Rs * .78
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=hexc('#ee8a3c') + (255,))
        pts = [(sx + math.cos(a) * sr * (1 - a / 19) * .85, sy + math.sin(a) * sr * (1 - a / 19) * .85) for a in np.linspace(0, 16, 120)]
        d.line(pts, fill=hexc('#b85a22') + (255,), width=int(Rs * .07), joint='curve')
        for sg in (-1, 1):
            x0, y0 = cx + sg * Rs * .22, cy - Rs * .8; x1, y1 = cx + sg * Rs * .38, cy - Rs * 1.35
            d.line([(x0, y0), (x1, y1)], fill=c2 + (255,), width=int(Rs * .08))
            q = Rs * .1; d.ellipse((x1 - q, y1 - q, x1 + q, y1 + q), fill=c2 + (255,))
    return critter(R, c1, c2, blink, mouth, back, None, feet=False)

# Les choux : boules vertes aux feuilles de papier, avec ou sans visage
def chou(blink, mouth, R, face=True, tint=0.):
    c1 = lerp(hexc('#a9d86a'), hexc('#7cb85a'), tint); c2 = lerp(hexc('#5e9e45'), hexc('#3f7f3c'), tint)
    leaf = lerp(hexc('#8cc85c'), hexc('#5f9e48'), tint); vein = lerp(hexc('#d9f0b0'), hexc('#b6dc8a'), tint)
    def back(d, cx, cy, Rs):
        for k, a in enumerate((-2.4, -1.6, -.8, 0, .8, 1.6, 2.4)):
            x, y = cx + math.sin(a) * Rs * .78, cy - math.cos(a) * Rs * .55 + Rs * .25
            q = Rs * .62
            d.ellipse((x - q, y - q * .8, x + q, y + q * .8), fill=lerp(leaf, (40, 90, 40), .15 * (k % 2)) + (255,))
    def front(d, cx, cy, Rs):
        for sg in (-1, 1):
            d.arc((cx - Rs * .95 + sg * Rs * .2, cy - Rs * .9, cx + Rs * .95 + sg * Rs * .2, cy + Rs * .95), 200 if sg < 0 else 250, 290 if sg < 0 else 340, fill=vein + (255,), width=int(Rs * .05))
        d.arc((cx - Rs * .6, cy - Rs * .95, cx + Rs * .6, cy - Rs * .2), 200, 340, fill=vein + (255,), width=int(Rs * .05))
        if not face:
            d.arc((cx - Rs * .5, cy - Rs * .3, cx + Rs * .5, cy + Rs * .6), 20, 160, fill=vein + (255,), width=int(Rs * .05))
    return critter(R, c1, c2, blink, mouth, back, front, face=face, feet=False)

PERSOS['prune'] = lambda blink, mouth, R: prune(blink, mouth, R)
PERSOS['bertin'] = lambda blink, mouth, R: bertin(blink, mouth, R)
PERSOS['chou'] = lambda blink, mouth, R: chou(blink, mouth, R)
PERSOS['chou2'] = lambda blink, mouth, R: chou(blink, mouth, R, tint=.6)

def pousse(sc=1.):
    def f(d, S):
        g = hexc('#6cb84e')
        d.line([(40 * S, 70 * S), (40 * S, 34 * S)], fill=hexc('#4f8f3c') + (255,), width=5 * S)
        d.ellipse((6 * S, 14 * S, 42 * S, 38 * S), fill=g + (255,)); d.ellipse((38 * S, 8 * S, 76 * S, 34 * S), fill=lerp(g, (255, 255, 200), .2) + (255,))
    return sprite(f, int(82 * sc), int(76 * sc), (2, 3, 3, .2))

# ---------- Décor : le potager ----------
SKY = {'day': ('#8ad2ef', '#f4f8d8'), 'sunset': ('#ef7466', '#ffd58c'), 'rain': ('#7f93ad', '#cfd8d8')}
def landscape(mode):
    """Ciel, collines, petite ferme au toit rouge, haie, barrière de bois et terre du potager."""
    S = 2; L = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    dk = {'day': 0, 'sunset': .28, 'rain': .3}[mode]
    def col(h): return lerp(hexc(h), (70, 60, 90), dk)
    pts = [(x * S, (520 + 50 * math.sin(x / 300 + 1) + 25 * math.sin(x / 120)) * S) for x in range(0, W + 21, 20)]
    d.polygon([(0, 700 * S)] + pts + [(W * S, 700 * S)], fill=col('#b9df7c') + (255,))
    # ferme au loin
    fx, fy = 1430, 520
    d.rectangle(((fx) * S, (fy - 90) * S, (fx + 170) * S, (fy + 20) * S), fill=col('#f4e6c8') + (255,))
    d.polygon([((fx - 18) * S, (fy - 88) * S), ((fx + 85) * S, (fy - 165) * S), ((fx + 188) * S, (fy - 88) * S)], fill=col('#d24b3c') + (255,))
    d.rectangle(((fx + 65) * S, (fy - 40) * S, (fx + 105) * S, (fy + 20) * S), fill=col('#8a5a39') + (255,))
    for wx in (fx + 18, fx + 125):
        d.rectangle((wx * S, (fy - 60) * S, (wx + 28) * S, (fy - 32) * S), fill=col('#ffe7a0' if mode == 'sunset' else '#9fd3ee') + (255,))
    pts2 = [(x * S, (610 + 30 * math.sin(x / 210 + 3) + 14 * math.sin(x / 70)) * S) for x in range(0, W + 21, 20)]
    d.polygon([(0, 760 * S)] + pts2 + [(W * S, 760 * S)], fill=col('#93cc5e') + (255,))
    # haie de buissons ronds
    r = np.random.default_rng(6)
    for k in range(22):
        x = k * 92 + r.uniform(-20, 20); y = 640 + r.uniform(-8, 8); q = r.uniform(46, 66)
        d.ellipse(((x - q) * S, (y - q) * S, (x + q) * S, (y + q * .8) * S), fill=col(['#5fa64a', '#6db455', '#4f9640'][k % 3]) + (255,))
    # barrière de bois
    wood = col('#c9935a'); wd = col('#9e6a3a')
    for x in range(-10, W + 40, 64):
        d.rounded_rectangle((x * S, 610 * S, (x + 26) * S, 712 * S), 8 * S, fill=wood + (255,))
        d.polygon([(x * S, 616 * S), ((x + 13) * S, 598 * S), ((x + 26) * S, 616 * S)], fill=wood + (255,))
    for y in (636, 680):
        d.rectangle((0, y * S, W * S, (y + 14) * S), fill=wd + (255,))
    # terre du potager, avec sillons
    d.rectangle((0, 712 * S, W * S, H * S), fill=col('#a8714a') + (255,))
    for k, y in enumerate((760, 832, 904, 976, 1048)):
        d.rounded_rectangle((-20 * S, (y - 14) * S, (W + 20) * S, (y + 12) * S), 14 * S, fill=col('#8c5a39') + (255,))
        d.line([(0, (y - 16) * S), (W * S, (y - 16) * S)], fill=col('#c08a5c') + (255,), width=3 * S)
    L = L.resize((W, H), Image.LANCZOS)
    return gradient(*SKY[mode]), shadowed(grain(L), 3, 6, 6, .2)

def rain_cloud():
    return cloud(41, 1.6, (210, 218, 232))

def rainbow():
    S = 2; w, h = 1500, 560; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, c in enumerate(['#ef5a4a', '#f5a03a', '#f6d24a', '#7cc35e', '#4fa6d6', '#8a6fd0']):
        q = k * 42
        d.arc(((40 + q) * S, (40 + q) * S, (w - 40 - q) * S, (2 * h - 40 - q) * S), 180, 360, fill=hexc(c) + (230,), width=40 * S)
    return grain(im.resize((w, h), Image.LANCZOS))

BADGES = {'main': 'Avec la main', 'pied': 'Avec le pied', 'coude': 'Avec le coude', 'genou': 'Avec le genou', 'nez': 'Avec le nez'}

# ---------- Scènes ----------
class Scenes(Base):
    def prepare(self):
        n = self.name
        mode = {'pluie': 'rain', 'genou': 'sunset', 'nez': 'sunset', 'outro': 'sunset'}.get(n, 'day')
        self.mode = mode
        self.skyim, self.land = landscape(mode)
        if mode == 'rain': self.sky_sun, self.land_sun = landscape('day')
        self.sun_d = sun(88, hexc('#ffd84d'), hexc('#ffc533')); self.sun_s = sun(150, hexc('#ffb347'))
        self.clouds2 = [(cloud(i + 3, np.random.default_rng(i).uniform(.6, 1.05), (255, 252, 240) if mode == 'day' else (255, 226, 200)), np.random.default_rng(i * 7).uniform(0, W + 500), np.random.default_rng(i * 9).uniform(40, 260)) for i in range(4)]
        self.sprout = pousse(1.)
        self.chou_plain = chou(False, False, 52, face=False)
        if n in BADGES:
            self.badge = paper_card(560, 120)
            self.badge_t = text_img([BADGES[n]], lora(64), RED)
        if n in ('intro', 'outro'):
            self.sign = paper_card(1260, 420)
            self.title = text_img(["Savez-vous planter", "les choux ?"], lora(112), RED, 10)
            self.sub = text_img(["Comptine à chanter ensemble"], font('Poppins-Medium.ttf', 40), INK)
            self.card2 = paper_card(1160, 280)
            self.bye = text_img(["À bientôt !"], lora(118), RED)
            self.credit = text_img(["Comptine traditionnelle française · Arrangement original"], font('Poppins-Medium.ttf', 32), INK)
            self.conf = Confetti(120, 9)
        if n == 'pluie':
            self.rc = rain_cloud(); self.bow = rainbow()
            self.drops = np.random.default_rng(5).uniform(0, 1, (140, 3))
            self.card_p = paper_card(800, 120); self.card_t = text_img(["Une averse de printemps !"], lora(60), RED); self.card_t2 = text_img(["Les choux se réveillent !"], lora(60), RED)
        if n in ('nez', 'outro'): self.conf = Confetti(150, 4)

    # --- éléments communs
    def sky_bits(self, fr, tl, sun_=True):
        fr.alpha_composite(self.skyim)
        if sun_:
            if self.mode == 'day': put(fr, self.sun_d.rotate(tl * 9, Image.BILINEAR), 1540, 30)
            elif self.mode == 'sunset': put(fr, self.sun_s, 1080, 230)
        for c, x, y in self.clouds2:
            put(fr, c, (x + tl * 20) % (W + 600) - 460, y)
        fr.alpha_composite(self.land)

    def rows(self, fr, b, plan, grown=0., faces=False, sing=False, t=0.):
        """plan : liste (x, rang, temps d'apparition). grown 0 = pousses, 1 = gros choux."""
        ys = (760, 832)
        for x, rg, st in plan:
            k = back((b - st) / .9)
            if k <= 0: continue
            y = ys[rg]
            if grown <= 0:
                s = scaled(self.sprout, k * (1 - .15 * rg))
                put(fr, s, x - s.width / 2, y - s.height + 6)
            else:
                g = grown
                if faces and g >= 1:
                    key = 'chou' if int(x) % 2 else 'chou2'
                    draw_char(fr, key, x, y + 8, t, b, hop=10, sing=sing, scale=(.36 if rg == 0 else .42), phase=(x % 7) / 7, R=165)
                else:
                    s = scaled(self.chou_plain, (.35 + .65 * g) * k * (.9 if rg == 0 else 1))
                    put(fr, s, x - s.width / 2, y - s.height * .9 + 8)

    def plan_for(self, start, n, seed):
        r = np.random.default_rng(seed); out = []
        for i in range(n):
            out.append((160 + (i % 8) * 230 + r.uniform(-30, 30), i // 8 % 2, start + i * (28 / max(1, n))))
        return out

    def badge_draw(self, fr, b):
        k = back((b - 15.2) / 1.0) if b < 30.5 else 1 - ease((b - 30.5) / .8)
        if k <= 0: return
        x = 70; y = 40 - (1 - k) * 260
        put(fr, self.badge, x, y); put(fr, self.badge_t, x + (self.badge.width - self.badge_t.width) / 2, y + 30)

    def couplet(self, fr, t, tl, b, part, plan, prev=None, grown=0., faces=False, sweep_in='#fff4dc', sweep_out='#fff4dc', conf=0.):
        self.sky_bits(fr, tl)
        if prev: self.rows(fr, 99, prev, grown, faces, self.ly.singing(b), t)
        self.rows(fr, b, plan, grown, faces, self.ly.singing(b), t)
        sing = self.ly.singing(b); verse = b >= 16
        # action de Prune pendant le couplet (sur chaque « On les plante avec... »)
        ph = (b % 16) / 16 if verse else 0
        act = verse and ((16 <= b < 20) or (24 <= b < 28))
        beat = b % 1
        px, foot = 760, 905
        tilt = 0; hop = 30; dy = 0; sc = 1.
        if act:
            if part == 'main': hop = 14
            elif part == 'pied': hop = 46
            elif part == 'coude': tilt = 16 * math.sin(b * math.pi); hop = 18
            elif part == 'genou': dy = 34 * (.5 + .5 * math.sin(b * math.pi * 2)); hop = 0
            elif part == 'nez': tilt = -14 - 10 * math.sin(b * math.pi * 2); hop = 10
        draw_char(fr, 'prune', px, foot + dy, t, b, hop=hop, sing=sing, tilt=tilt, R=150)
        if act and part == 'main':   # la patte qui tapote la terre
            dd = ImageDraw.Draw(fr); yy = foot - 70 + 40 * abs(math.sin(b * math.pi))
            dd.ellipse((px + 140, yy - 26, px + 196, yy + 22), fill=hexc('#f3a6ad') + (255,))
        if act and part == 'pied':   # petits nuages de poussière
            dd = ImageDraw.Draw(fr); k = 1 - beat
            for sg in (-1, 1):
                q = 16 + 30 * (1 - k)
                dd.ellipse((px + sg * (110 + 60 * (1 - k)) - q, foot - 20 - q * .6, px + sg * (110 + 60 * (1 - k)) + q, foot - 20 + q * .6), fill=(214, 180, 140, int(200 * k)))
        draw_char(fr, 'bertin', 1220, foot - 4, t, b, hop=12, sing=sing, phase=.5, R=150, tilt=4 * math.sin(tl * 2))
        if conf > 0: self.conf.draw(fr, tl, conf)
        self.badge_draw(fr, b)
        self.ly.draw(fr, b)
        sweep(fr, 1 - b / .5, hexc(sweep_in), rev=True)
        sweep(fr, (b - (self.len - .5)) / .5, hexc(sweep_out))

    # --- intro : le potager au petit matin
    def do_intro(self, fr, t, tl, b):
        self.sky_bits(fr, tl)
        self.rows(fr, b, [(300 + i * 220, 0, 2 + i * 1.3) for i in range(7)])
        draw_char(fr, 'prune', 230, 905, t, b, hop=30 * ease((b - 6) / 1), R=150)
        draw_char(fr, 'bertin', 1700, 900, t, b, hop=12 * ease((b - 7) / 1), phase=.5, R=150)
        k = back((b - .4) / 2.2)
        if k > 0:
            sy = 70 - (1 - k) * 900 + 8 * math.sin(tl * 2)
            put(fr, self.sign, (W - self.sign.width) / 2, sy)
            put(fr, self.title, (W - self.title.width) / 2, sy + 62)
            put(fr, self.sub, (W - self.sub.width) / 2, sy + 352)
        if b < 1: put_fade(fr, 1 - b)
        sweep(fr, (b - (self.len - .5)) / .5, hexc('#fff4dc'))

    def do_main(self, fr, t, tl, b):
        self.couplet(fr, t, tl, b, 'main', self.plan_for(1, 8, 1), sweep_out='#f4f8d8')
    def do_pied(self, fr, t, tl, b):
        self.couplet(fr, t, tl, b, 'pied', self.plan_for(1, 8, 2), prev=None, sweep_in='#f4f8d8', sweep_out='#cfd8d8')

    # --- séquence inédite : l'averse de printemps fait pousser les choux, qui se réveillent
    def do_pluie(self, fr, t, tl, b):
        sunny = ease((b - 18) / 3)
        fr.alpha_composite(self.skyim)
        if sunny > 0:
            ov = self.sky_sun.copy(); ov.putalpha(ov.getchannel('A').point(lambda v: int(v * sunny))); fr.alpha_composite(ov)
            put_alpha(fr, self.bow, (W - self.bow.width) / 2, 120, ease((b - 20) / 4))
            put(fr, self.sun_d.rotate(tl * 9, Image.BILINEAR), 1540, 30 - (1 - sunny) * 300)
        fr.alpha_composite(self.land)
        if sunny > 0:
            ov = self.land_sun.copy(); ov.putalpha(ov.getchannel('A').point(lambda v: int(v * sunny))); fr.alpha_composite(ov)
        cx = 400 + tl * 70; cy = 60 - 300 * ease((b - 18) / 3)
        put(fr, self.rc, cx - self.rc.width / 2, cy)
        put(fr, self.rc, cx + 700 - self.rc.width / 2, cy + 30)
        rain = clamp(b / 2) * (1 - ease((b - 17) / 2))
        if rain > 0:
            d = ImageDraw.Draw(fr)
            for x, y, sp in self.drops[:int(140 * rain)]:
                xx = x * W; yy = (y * 900 + tl * (700 + 300 * sp)) % 900 + 150
                d.line([(xx, yy), (xx - 6, yy + 26)], fill=(120, 170, 230, 255), width=4)
        plan = self.plan_for(-10, 8, 2)
        grow = ease((b - 4) / 10)
        faces = b >= 20
        if not faces: self.rows(fr, 99, plan, max(.01, grow) if b >= 4 else 0)
        else: self.rows(fr, 99, plan, 1., True, (b % 2) < 1.2, t)
        if b < 18:   # parapluie rouge, tenu derrière Prune
            d = ImageDraw.Draw(fr)
            d.line([(800, 500), (800, 800)], fill=INK + (255,), width=7)
            d.pieslice((620, 400, 980, 600), 180, 360, fill=hexc('#d63a33') + (255,))
            for k in range(1, 4): d.line([(620 + k * 90, 500), (800, 404)], fill=hexc('#a82a28') + (255,), width=4)
        draw_char(fr, 'prune', 760, 905, t, b, hop=0 if b < 18 else 26, R=150, tilt=0)
        draw_char(fr, 'bertin', 1220, 900, t, b, hop=0 if b < 18 else 14, phase=.5, R=150)
        k = back((b - 21) / 1) if b < 30.5 else 1 - ease((b - 30.5) / .8)
        if k > 0 and b >= 21:
            y = 960 + (1 - k) * 200
            put(fr, self.card_p, (W - self.card_p.width) / 2, y - 60)
            put(fr, self.card_t2, (W - self.card_t2.width) / 2, y - 30)
        k2 = back((b - .8) / 1) if b < 16 else 1 - ease((b - 16) / .8)
        if k2 > 0 and b < 17:
            y = 960 + (1 - k2) * 200
            put(fr, self.card_p, (W - self.card_p.width) / 2, y - 60)
            put(fr, self.card_t, (W - self.card_t.width) / 2, y - 30)
        sweep(fr, 1 - b / .5, hexc('#cfd8d8'), rev=True)
        sweep(fr, (b - (self.len - .5)) / .5, hexc('#f4f8d8'))

    def do_coude(self, fr, t, tl, b):
        self.couplet(fr, t, tl, b, 'coude', self.plan_for(1, 8, 3), prev=self.plan_for(-40, 8, 2), grown=1., faces=True, sweep_in='#f4f8d8', sweep_out='#ffd58c')
    def do_genou(self, fr, t, tl, b):
        self.couplet(fr, t, tl, b, 'genou', self.plan_for(1, 8, 4), prev=self.plan_for(-40, 8, 2), grown=1., faces=True, sweep_in='#ffd58c', sweep_out='#ef7466')
    def do_nez(self, fr, t, tl, b):
        self.couplet(fr, t, tl, b, 'nez', self.plan_for(1, 8, 5), prev=self.plan_for(-40, 8, 2), grown=1., faces=True, sweep_in='#ef7466', sweep_out='#fff4dc', conf=clamp((b - 16) / 4) * .6)

    def do_outro(self, fr, t, tl, b):
        self.sky_bits(fr, tl)
        self.rows(fr, 99, self.plan_for(-40, 8, 2), 1., True, False, t)
        self.conf.draw(fr, tl, .5)
        k = back((b - .4) / 1.6)
        sy = 120 + (1 - k) * 800
        put(fr, self.card2, (W - self.card2.width) / 2, sy)
        put(fr, self.bye, (W - self.bye.width) / 2, sy + 52)
        put(fr, self.credit, (W - self.credit.width) / 2, sy + 210)
        calm = b >= 12
        draw_char(fr, 'prune', 700, 905, t, b, hop=0 if calm else 30, R=150, tilt=8 * math.sin(tl * 3))
        draw_char(fr, 'bertin', 1220, 900, t, b, hop=0 if calm else 14, phase=.5, R=150, tilt=-8 * math.sin(tl * 3))
        sweep(fr, 1 - b / .5, hexc('#fff4dc'), rev=True)
        end = self.tend - t
        if end < .9: put_fade(fr, 1 - end / .9, CREAM)
