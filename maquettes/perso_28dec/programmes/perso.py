"""Le personnage proposé : mêmes choix et mêmes couleurs que le créateur (lus dans Catalog.java), même squelette, même atlas de 512 points.

Ce qui change : une vraie palette par matière (ombres froides, lumières chaudes, neuf tons francs au lieu d'un flou), un visage dessiné au pixel,
des mèches, et un léger relief : nez, oreilles, barbe, col, revers de manche, poches, tige des bottes.
"""
import re

from peinture import *

M = 8
CAT = (RACINE / "modules/voix/src/commun/java/com/caracrea/character/Catalog.java").read_text(encoding="utf-8")


def palette(nom):
    bloc = CAT[CAT.index("List<Swatch> " + nom):]
    bloc = bloc[:bloc.index("));") + 2]
    return {a: c255(int(r), int(g), int(b)) for a, r, g, b in re.findall(r'Swatch.of\("(\w+)", (\d+), (\d+), (\d+)\)', bloc)}


PEAUX, CHEVEUX, YEUX, TISSUS, LEVRES = [palette(n) for n in ("SKIN_TONES", "HAIR_COLORS", "EYE_COLORS", "CLOTH_COLORS", "LIP_COLORS")]
TONS = np.array([.50, .62, .73, .83, .92, 1.0, 1.08, 1.17, 1.28], np.float32)


def ton(c, k):
    """La couleur c sous une lumière k : ombres tirées vers le violet, lumières vers le jaune."""
    c = np.asarray(c, np.float32)
    k = np.asarray(k, np.float32)[..., None]
    s, l = np.clip(1 - k, 0, 1), np.clip(k - 1, 0, 1)
    f = 1 + s * np.array([-.06, -.14, .16], np.float32) + l * np.array([.12, .02, -.18], np.float32)
    return np.clip(c * k * f, 0, 1)


def cuire(t, force=1.0, creux=.9, pente=.30, dur=True, arete=.10):
    """Relief -> lumière en neuf tons francs, puis les six faces à 8 points par unité."""
    out = {}
    for z in t.zones:
        h = flou(z.r, .05, z.boucle)
        gy, gx = np.gradient(h * E)
        nn = 1 / np.sqrt(gx * gx + gy * gy + 1)
        L = np.array([-.42, -.70, .80]); L /= np.linalg.norm(L)
        k = 1 + ((-(gx * L[0]) - gy * L[1] + L[2]) * nn / L[2] - 1) * force
        k = k * (1 - np.clip((flou(h, .3, z.boucle) - h) * 2.4, 0, .5) * creux)
        if z.boucle:
            y = (z.y - z.y.min()) / max(1e-3, z.y.max() - z.y.min())
            k = k * (1 + pente * (.42 - y))
        z.lum = np.clip(k * getattr(z, "ombre", 1.0), .4, 1.35)
        q = z.c
        z.c = np.repeat(z.lum[..., None], 3, 2)
        kk = reduit(z, M, dur)[..., 0]
        z.c = q
        c = reduit(z, M, dur)
        kk = TONS[np.abs(kk[..., None] - TONS).argmin(-1)]
        z.fini = np.dstack([ton(c[..., :3], kk), c[..., 3]]).astype(np.float32)
    r, d, w = t.tour.fini, int(round(t.d * M)), int(round(t.w * M))
    out = {DROITE: r[:, :d].copy(), AVANT: r[:, d:d + w].copy(), GAUCHE: r[:, d + w:2 * d + w].copy(), ARRIERE: r[:, 2 * d + w:].copy(), DESSUS: t.dessus.fini, DESSOUS: t.dessous.fini}
    if arete:                                                       # arêtes accrochées par la lumière : le volume se lit de loin
        for f in (DROITE, AVANT, GAUCHE, ARRIERE):
            out[f][:, 0, :3] *= 1 + arete
            out[f][:, -1, :3] *= 1 - arete * 1.4
            out[f][0, :, :3] *= 1 + arete
        out = {f: np.clip(i, 0, 1) for f, i in out.items()}
    return out


def ombre(z, m, k):
    z.ombre = getattr(z, "ombre", 1.0) * (1 - np.clip(m, 0, 1) * (1 - k))


def bo(os, x, y, z, w, h, d, t, f=TOUT, **k):
    return Boite(os, x, y, z, w, h, d, faces=f, img=cuire(t) if isinstance(t, Toile) else t, **k)


def draper(t, genre, g, k=1.0):
    """Plis larges, là où le tissu travaille : ils partent du coude, de l'aisselle, de la taille, du genou."""
    rg = np.random.default_rng(g)
    u, z = rg.uniform, t.tour
    if genre == "manche":
        for x0, y0, l, a, h in ((-1.6, 4.6, 2.4, .35, 1), (1.4, 5.4, 2.2, -.30, .9), (5.5, 4.9, 2.6, .28, .8), (-6, 5.6, 2.4, -.32, .8), (7.8, 6.6, 2.2, .2, .7), (0, 1.5, 1.8, .75, .55), (5, 1.8, 2, -.7, .55), (0, 8.3, 2.4, .12, .8), (7, 8.6, 2.4, -.12, .7)):
            pli(z, x0 + u(-.4, .4), y0 + u(-.3, .3), l, a, u(-.05, .05), .23 * k * h, u(.34, .55))
    elif genre == "torse":
        for s in (-1, 1):
            for x0, y0, l, a, h in ((3.3, 2.3, 2.2, -.80, 1), (3.1, 3.9, 2.4, -.55, .8), (2.6, 8.6, 2.2, .35, .8), (2.4, 9.9, 2.4, .18, .9), (3.4, 6.6, 1.4, -.2, .5)):
                pli(z, s * (x0 + u(-.3, .3)), y0 + u(-.3, .3), l, s * a, 0, .21 * k * h, u(.36, .58))
                pli(z, 12 + s * (x0 + u(-.3, .3)), y0 + u(-.3, .3), l, s * -a, 0, .21 * k * h, u(.36, .58))
    elif genre == "jambe":
        for x0, y0, l, a, h in ((-.9, 4.9, 1.9, .30, .9), (1.0, 5.7, 1.9, -.28, .9), (0, 7.9, 2.2, .14, .7), (.4, 9.3, 2.4, -.10, .9), (8, 5.4, 2.2, .2, .7), (8, 8.6, 2.4, -.12, .8), (4.2, 6.2, 1.8, .3, .7), (-4.2, 6.4, 1.8, -.3, .7), (-1.4, 1.2, 1.4, -.6, .6), (1.4, 1.2, 1.4, .6, .6)):
            pli(z, x0 + u(-.3, .3), y0 + u(-.3, .3), l, a, u(-.05, .05), .23 * k * h, u(.34, .52))


# ------------------------------------------------------------------------------------------------ peau
def peau_t(w, h, d, c, g):
    t = T(w, h, d)
    for z in t.zones:
        n = bruit(z, g, .5, .4, 2)
        z.c[:] = c
        z.pose(doux(.55, .8, n), c * np.array([1.0, .90, .86], np.float32), .5)
        z.r += .06 * n
    return t


def main_(t, bas, c):
    """Poing : dos de la main, quatre doigts, pouce, ongles."""
    z = t.tour
    for f in range(16):
        x = f - 2.0
        m = trait(z, x, bas - 1.55, x, bas + .4, .11, .03)
        ombre(z, m, .66)
        z.pose(rect(z, x + .30, bas - .42, x + .70, bas - .16, .02), np.clip(c * 1.18, 0, 1), .7)
    z.r += doux(bas - 1.75, bas - 1.6, z.y) * .06
    for f in range(16):
        ombre(z, rect(z, f - 1.8, bas - 1.72, f - 1.25, bas - 1.60, .02), .80)
    z.r += ellipse(z, 0, bas - 2.6, 1.4, .8, 0, .4) * .08
    t.dessous.c[:] = c * .82
    for f in range(5):
        ombre(t.dessous, rect(t.dessous, f - 2.06, -99, f - 1.94, 99), .7)


# ------------------------------------------------------------------------------------------------ visage
def tete(a, B):
    c = PEAUX[a["skin_tone"]]
    chev = CHEVEUX[a["hair_color"]]
    t = peau_t(8, 8, 8, c, 11)
    z = t.tour
    rouge = c * np.array([1.03, .80, .74], np.float32)
    for s in (-1, 1):
        z.pose(ellipse(z, s * 2.6, 5.15, 1.25, .8, 0, .7), rouge, .30)                       # joues
        ombre(z, ellipse(z, s * 1.75, 3.55, 1.5, .62, 0, .5), .84)                         # creux des yeux
        ombre(z, poly(z, [(s * 4.0, 5.2), (s * 3.0, 6.6), (s * 2.1, 8), (s * 4.4, 8)], .25), .84)   # mâchoire
        ombre(z, ellipse(z, s * 4.0, 2.6, .5, 1.3, 0, .4), .88)
        z.r += trait(z, s * .7, 2.9, s * 2.9, 2.75, .5, .5) * .10
    ombre(z, doux(7.2, 8.0, z.y) * (np.abs(dx(z, 0)) > 4.2), .80)
    ombre(z, doux(5.6, 8, z.y) * (np.abs(dx(z, 0)) > 8), .84)
    im = cuire(t, pente=.12, arete=.05)
    f = im[AVANT]
    som, clair, lig = ton(c, .74), ton(c, 1.12), ton(c, .60)
    # nez : ombre portée, puis relief
    px(f, 26, 42, 13, 3, ton(c, .83)); px(f, 38, 28, 2, 14, ton(c, .88)); px(f, 25, 26, 14, 3, ton(c, .92))
    yeux(f, a, c, chev)
    # bouche
    st = a.get("mouth_style", "neutral")
    lev = LEVRES[a.get("lip_color", "natural")]
    lev = c * np.array([.86, .60, .58], np.float32) if a.get("lip_color", "natural") == "natural" else lev
    lw = {"full": 20, "thin": 18}.get(st, 18)
    y0 = 50
    px(f, 32 - lw // 2, y0, lw, 2, ton(c, .46) * np.array([.9, .6, .62], np.float32))
    px(f, 32 - lw // 2 + 3, y0 + 2, lw - 6, 2 if st != "full" else 3, np.clip(lev * 1.05, 0, 1))
    px(f, 32 - lw // 2 + 4, y0 - 1 - (st == "full"), lw - 8, 1 + (st == "full"), lev * .88)
    px(f, 32 - lw // 2 + 5, y0 + 5, lw - 10, 1, ton(c, .82))
    d = {"smile": -1, "frown": 1}.get(st, 0)
    for s in (0, 1):
        x = 32 - lw // 2 - 2 if not s else 32 + lw // 2
        px(f, x, y0 + d, 2, 2, ton(c, .60)); px(f, x + (-1 if not s else 2), y0 + 2 * d, 1, 1, ton(c, .78))
    if "scar_brow" in a.get("marks", ()):
        for i in range(12):
            px(f, 43 - i // 4, 17 + i, 1, 1, ton(rouge, .74)); px(f, 44 - i // 4, 17 + i, 1, 1, clair)
    if "scar_right" in a.get("marks", ()):
        for i in range(13):
            px(f, 11 + i // 3, 36 + i, 1, 1, ton(rouge, .70)); px(f, 12 + i // 3, 36 + i, 1, 1, clair)
    barbe(im, a, c, chev, B)
    B.append(Boite("head", -4, -8, -4, 8, 8, 8, img=im, nom="tête"))
    n = T(1.5, 2.25, .5)
    for z in n.zones:
        z.c[:] = c
    i = cuire(n, pente=0, arete=0)
    e = i[AVANT]
    px(e, 0, 0, 12, 18, ton(c, 1.0)); px(e, 3, 2, 5, 13, ton(c, 1.08)); px(e, 10, 1, 2, 17, ton(c, .83)); px(e, 1, 12, 10, 4, ton(c * np.array([1.03, .92, .89], np.float32), 1.0)); px(e, 3, 12, 4, 2, ton(c, 1.17))
    px(e, 0, 16, 12, 2, ton(c, .73)); px(e, 2, 16, 2, 2, lig * .8); px(e, 8, 16, 2, 2, lig * .8)
    i[DROITE][..., :3] = ton(c, .92); i[GAUCHE][..., :3] = ton(c, .73); i[DESSOUS][..., :3] = lig
    B.append(Boite("head", -.75, -4.95, -4.45, 1.5, 2.25, .47, faces=AVANT | DROITE | GAUCHE | DESSOUS, img=i, nom="nez"))
    for s, x in ((-1, -4.42), (1, 4.0)):
        o = T(.5, 2, 1.25)
        for z in o.zones:
            z.c[:] = c * np.array([1.0, .92, .90], np.float32)
        i = cuire(o, pente=.3)
        q = i[DROITE if s < 0 else GAUCHE]
        px(q, 2, 3, 6, 9, ton(c * np.array([1, .8, .76], np.float32), .68)); px(q, 3 if s < 0 else 4, 5, 3, 7, ton(c, .5)); px(q, 1, 1, 8, 1, clair)
        B.append(Boite("head", x, -5.0, -.55, .42, 2, 1.25, faces=AVANT | ARRIERE | (DROITE if s < 0 else GAUCHE), img=i, nom="oreille"))


def yeux(f, a, c, chev):
    """Regard posé : paupière lourde, blanc cassé, iris en trois tons sous l'ombre des cils."""
    sh = a.get("eye_shape", "almond")
    h = {"round": 8, "almond": 7, "narrow": 5, "hooded": 6, "upturned": 7, "downturned": 7}[sh] + (int(a.get("eye_size", 2)) - 2 > 0)
    iris = np.clip(YEUX[a.get("eye_color", "brown")] * 1.05, 0, 1)
    l, bas = 11, 36
    paup = ton(c * np.array([1, .86, .82], np.float32), .74)
    for s in (-1, 1):
        x0 = 32 + (-7 - l if s < 0 else 7)
        y0 = bas - h
        ext = (lambda i: i) if s > 0 else (lambda i: l - 1 - i)                              # i : du nez vers la tempe
        blanc = c255(226, 218, 206) * (.72 + .28 * min(1, float(c.mean()) / .75))
        pt = {"upturned": -1, "downturned": 1}.get(sh, 0)
        for i in range(l):
            d0, d1 = (2 if i == 0 else 1 if i in (1, l - 1) else 0) + (max(0, pt) * (i > 8)), (1 if i in (0, l - 1) else 0) + (max(0, -pt) * (i > 8))
            x = x0 + ext(i)
            px(f, x, y0 + d0, 1, h - d0 - d1, blanc)
            px(f, x, y0 + d0, 1, 1, blanc * np.array([.62, .62, .70], np.float32))
            px(f, x, y0 + d0 - 1, 1, 1, ton(chev * .35 + c * .12, .62))                        # cils
            px(f, x, y0 + d0 - 2, 1, 1, paup)
            px(f, x, bas - d1, 1, 1, paup, .9)
        px(f, x0 + ext(l - 1) + s, y0 + max(0, pt), 1, 2, paup)
        ix = x0 + 2
        px(f, ix, y0, 7, h, iris * .50)
        px(f, ix + 1, y0 + 1, 5, h - 1, iris * .88)
        px(f, ix + 1, bas - 3, 5, 2, np.clip(iris * 1.40 + .06, 0, 1))
        px(f, ix + 2, y0 + 1, 3, h - 3, c255(14, 12, 16))
        px(f, ix, y0, 7, 1, iris * .30)
        px(f, ix + 2, y0 + 1, 1, 2, (1, 1, 1), .9)
        if sh in ("hooded", "narrow"):
            px(f, x0 + 1, y0 - 3, l - 2, 1, ton(c, .83))
        px(f, x0 + 2, bas + 2, l - 4, 1, ton(c, .88), .7)                                     # cerne léger
        st = a.get("brow_style", "natural")
        e = {"thick": 5, "thin": 3, "natural": 4, "arched": 4, "straight": 4, "angled": 4}[st]
        for i in range(-1, l + 2):                                                           # sourcil en bloc, qui s'affine vers la tempe
            m = {"angled": -(i * 3) // 8, "arched": -(4 - abs(i - 8) // 2) if i > 1 else -1, "straight": 0}.get(st, -(1 if 2 < i < 10 else 0))
            y = 23 + m + (1 if i > 10 else 0)
            hh = e - (1 if i in (-1, 0) or i > 9 else 0) - (i > 11)
            x = x0 + ext(i)
            for j in range(hh):
                k = 1.18 if j == 0 and i % 3 else .74 if j == hh - 1 else (.92 if (i + j) % 4 else 1.10)
                px(f, x, y + j, 1, 1, ton(chev * .86, k))
        px(f, x0 + 1, 23 + e, l - 2, 1, ton(c, .83), .8)


def barbe(im, a, c, chev, B):
    st = a.get("facial_hair", "none")
    if st == "none":
        return
    f = im[AVANT]
    rg = np.random.default_rng(5)
    if st == "stubble":
        for q, x0, x1 in ((AVANT, 0, 64), (DROITE, 40, 64), (GAUCHE, 0, 24)):
            for x in range(x0, x1):
                bord_ = 43 + (6 if q == AVANT and 14 < x < 50 else 0)
                for y in range(bord_, 64):
                    if q == AVANT and abs(x - 32) < 11 and 48 < y < 56:
                        continue
                    k = .20 + .16 * (rg.random() > .6) + .08 * min(1, (y - bord_) / 6)
                    im[q][y, x, :3] = im[q][y, x, :3] * (1 - k) + chev * .8 * k
        return
    # barbe en relief : une boîte ajourée autour du menton (devant et côtés)
    long = {"full_beard": 1.4, "short_beard": .45, "goatee": .55, "chinstrap": .3, "mustache": .0}[st]
    w, h, d = 8.5, 3.75 + long, 4.75
    t = T(w, h, d)
    z = t.tour
    for y in t.zones:
        me, fi = bruit(y, 31, 1.9, .30, 2), bruit(y, 32, 6, .8, 2)
        y.c[:] = chev
        y.r += .30 * me + .10 * fi
        y.pose(doux(.62, .8, fi), chev * 1.35, .55); y.pose(doux(.38, .2, fi), chev * .6, .6)
    x, ax = dx(z, 0), np.abs(dx(z, 0))
    haut = np.interp(ax, [0, 2.6, 3.0, 3.9, 4.3, 6.4, 7.4, 8.6, 9], [1.95, 1.95, 1.9, 1.25, .9, .3, .0, .0, .0]) + (bruit(z, 33, 3.0, .1, 1) - .5) * .5
    m = z.y > haut
    m &= ax < 4.25 + 3.2
    m &= ~((ax < 1.30) & (z.y > 1.95) & (z.y < 2.60))                                       # la bouche reste libre
    m |= (z.y > 1.0 + .35 * (ax / 1.7) ** 2) & (z.y < 1.75 + .12 * ax) & (ax < 1.95)        # moustache
    if st == "goatee":
        m &= ax < 1.9
    if st == "mustache":
        m &= (z.y < 1.95) & (ax < 1.9)
    bas = h - .25 - .40 * (ax > 2.6) - .5 * (ax > 3.5) - np.clip(ax - 4.4, 0, 3) * .55 * (1 + long) + (bruit(z, 34, 2.4, .1, 1) - .5) * .5
    m &= z.y < bas
    z.a[:] = m
    ombre(z, doux(h - 1.6, h, z.y), .80)
    B.append(bo("head", -4.25, -3.45, -4.32, 8.5, h, 4.75, t, AVANT | DROITE | GAUCHE, nom="barbe"))


# ------------------------------------------------------------------------------------------------ cheveux
def meches(t, c, g, larg=.55, bas=None, pointe=.7, penche=0., boucle=False, anneau=None):
    """Mèches dessinées une à une : un ton par mèche, un côté clair, un côté sombre, un anneau de lumière, des pointes."""
    for z in t.zones:
        if z is t.dessous:
            z.c[:] = c * .4
            continue
        s = z.s if z.boucle else z.x + 100
        n = max(3, round(z.tour / larg)) if z.boucle else None
        u = (s + penche * z.y + (bruit(z, g, .9, .5, 2) - .5) * .8) / (z.tour / n if z.boucle else larg)
        i = np.floor(u).astype(int)
        i = i % n if z.boucle else i
        fr = u - np.floor(u)
        tb = np.random.default_rng(g).random(512)
        al, be = tb[i % 512], tb[(i * 7 + 13) % 512]
        z.c[:] = c
        k = .78 + .44 * al
        k = k * np.where(fr < .22, 1.16, np.where(fr > .78, .74, 1.0))
        if boucle:
            e = np.sin((z.y * 1.0 + be * 3) * 5.0 + np.sin(s * 5) * 1.2)
            k = k * (1 + .22 * np.sign(e) * (np.abs(e) > .35))
        an = anneau if anneau is not None else 1.35
        if z.boucle:
            k = k * (1 + .42 * np.exp(-((z.y - an - be * .7) / .30) ** 2))
        else:
            k = k * (1 + .30 * np.exp(-((z.y + 5.6 + be * 1.2) / .8) ** 2))
        z.c = z.c * np.clip(k, .5, 1.7)[..., None]
        if bas is not None and z.boucle:
            lim = np.interp(np.abs(dx(z, 0)), *bas) + (be - .5) * pointe * 1.3 - np.abs(fr - .5) * pointe
            z.a[:] = z.y < lim
            ombre(z, doux(1.0, .0, lim - z.y), .74)
    return t


def cheveux_(a, B, im):
    st, c = a["hair_style"], CHEVEUX[a["hair_color"]]
    V = COTES | DESSUS

    def ras(k0, y0, y1, cotes=True):
        """Cheveux ras peints sur le crâne, en dégradé."""
        rg = np.random.default_rng(9)
        for q in (AVANT, DROITE, GAUCHE, ARRIERE):
            H = 9 if q == AVANT else 28 if q != ARRIERE else 40
            for x in range(64):
                dev = x if q == GAUCHE else 63 - x
                hh = H if q in (AVANT, ARRIERE) else int(np.interp(dev, [0, 7, 8, 22, 23, 40, 63], [12, 12, 27, 27, 16, 24, 40]))
                if q == AVANT:
                    hh = 9 + (3 if x < 5 or x > 58 else 0) + int(rg.integers(0, 2))
                for y in range(hh):
                    k = k0 * (1 - .75 * (y / max(1, hh)) ** 2) * (1 if rg.random() > .25 else .82)
                    im[q][y, x, :3] = im[q][y, x, :3] * (1 - k) + ton(c, .74 + .26 * (rg.random() > .7)) * k
        im[DESSUS][..., :3] = im[DESSUS][..., :3] * (1 - k0) + c * (.8 + .25 * rg.random((64, 64, 1))) * k0

    if st == "buzz":
        ras(.86, 0, 0)
    elif st == "crew":
        ras(.80, 0, 0)
        t = meches(T(8.75, 2.75, 8.75), c, 41, .5, ([0, 3.6, 4.4, 6, 9, 17], [1.55, 1.7, 2.3, 1.9, 2.1, 2.4]), .5)
        B.append(bo("head", -4.4, -8.5, -4.4, 8.8, 2.75, 8.8, t, V, nom="cheveux"))
        t = meches(T(7.75, .5, 7.75), c * 1.06, 42, .5)
        B.append(bo("head", -3.9, -9.0, -4.1, 7.8, .55, 7.9, t, V, nom="cheveux"))
    elif st == "fade":
        ras(.92, 0, 0)
        t = meches(T(8.5, 1.75, 8.5), c, 44, .5, ([0, 4.2, 17], [1.55, 1.35, 1.3]), .35, boucle=True, anneau=.5)
        B.append(bo("head", -4.25, -9.35, -4.25, 8.5, 1.75, 8.5, t, V, nom="cheveux"))
        t = meches(T(6.75, .75, 6.75), c * 1.08, 45, .5, boucle=True, anneau=.2)
        B.append(bo("head", -3.5, -9.95, -3.6, 7.0, .7, 7.0, t, V, nom="cheveux"))
    elif st == "quiff":
        ras(.8, 0, 0)
        t = meches(T(8.75, 4, 8.75), c, 47, .6, ([0, 3.7, 4.0, 5.2, 6.4, 8.4, 11, 17], [.9, 1.0, 3.5, 3.4, 2.1, 2.6, 3.3, 3.6]), .8)
        B.append(bo("head", -4.4, -8.5, -4.4, 8.8, 4, 8.8, t, V, nom="cheveux"))
        t = meches(T(8, 1.25, 8), c * 1.05, 48, .7, penche=.3, anneau=.3)
        B.append(bo("head", -4.0, -9.5, -3.6, 8.0, 1.25, 7.8, t, V, nom="cheveux"))
        for k, (x, w, h, y, r) in enumerate(((-4.1, 3.25, 1.75, -10.15, .10), (-1.2, 3.25, 2.25, -10.75, -.04), (1.7, 2.5, 1.5, -10.0, -.14))):
            t = meches(T(w, h, 3.25), c * (1.0 + .07 * k), 50 + k, .6, penche=.35, anneau=.35)
            B.append(bo("head", x, y, -4.85, w, h, 3.25, t, V & ~ARRIERE, piv=(x + w / 2, -8.6, -3), r=(-.16, 0, r), nom="mèche"))
    elif st == "undercut":
        ras(.72, 0, 0)
        t = meches(T(8.75, 1.75, 8.75), c, 54, .7, ([0, 4.4, 17], [1.6, 1.45, 1.6]), .5, anneau=.5)
        B.append(bo("head", -4.4, -9.4, -4.4, 8.8, 1.75, 8.8, t, V, nom="cheveux"))
        # la grande mèche couchée d'un côté : devant, et le long de la tempe gauche
        t = T(6.5, 3.75, 1)
        meches(t, c * 1.05, 55, .6, penche=-.75, anneau=.8)
        z = t.tour
        z.a[:] = z.y < np.interp(z.x, [-3.3, -2.0, 1.6, 3.3], [.5, 1.2, 3.0, 3.8]) + .35 * np.sin(z.x * 5.2)
        B.append(bo("head", -2.0, -9.55, -4.75, 6.6, 3.75, 1.0, t, V, r=(0, 0, 0), nom="mèche"))
        t = T(1, 5, 5.75)
        meches(t, c, 56, .6, penche=-.25, anneau=1.1)
        z = t.tour
        z.a[:] = z.y < np.interp(z.s, [0, 6.75, 12.5], [4.2, 4.6, 2.2]) + .4 * np.sin(z.s * 5)
        B.append(bo("head", 3.75, -9.3, -4.6, .95, 5, 5.75, t, GAUCHE | AVANT | ARRIERE | DESSUS, nom="mèche"))


# ------------------------------------------------------------------------------------------------ tissus
def etoffe_(t, a, g, qui="shirt"):
    """La matière d'un vêtement du créateur."""
    st, c, c2 = a[qui + "_style"], TISSUS[a[qui + "_color"]], TISSUS[a.get("shirt_color2", "white")]
    if st == "flannel":
        for z in t.zones:
            p = 2.0
            u, v = (z.s / p) % 1, ((z.y + .4) / p) % 1
            mu, mv = (np.abs(u - .5) < .26) * 1., (np.abs(v - .5) < .26) * 1.
            z.c[:] = np.clip(c * 1.08, 0, 1)
            z.pose((mu + mv) == 1, c * .60, .95); z.pose((mu + mv) == 2, c * .13 + c2 * .75)
            z.pose(np.maximum(np.abs(u - .06) < .032, np.abs(v - .06) < .032) * 1., np.clip(c * 1.1 + .28, 0, 1), .55)
    elif st == "camo":
        camouflage(t, [c, c2, c * .52 + .02, np.clip(c * 1.35 + c255(24, 14, 0), 0, 1)], g, .42)
        for z in t.zones:
            z.r *= 0
    else:
        for z in t.zones:
            n = bruit(z, g, .5, .5, 2)
            z.c[:] = c
            z.pose(doux(.55, .75, n), c * 1.10, .5)
            if st == "sweater":
                z.fonce((np.abs(z.y * 2 % 1 - .5) < .14) * 1., .94)
            if st in ("jeans", "ripped_jeans"):
                z.fonce((bruit(z, g + 3, 6, 1.2, 1) > .6) * 1., 1.10)
    return t


AMPLES = ("hoodie", "jacket", "sweater")


def torse(a, B):
    st, c = a["shirt_style"], TISSUS[a["shirt_color"]]
    c2 = TISSUS[a.get("shirt_color2", "white")]
    peau_c = PEAUX[a["skin_tone"]]
    ample = st in AMPLES
    g = 200
    t = etoffe_(T(8, 12, 4), a, g)
    draper(t, "torse", g + 3)
    z = t.tour
    s_ = np.clip(c * 1.0, 0, 1)
    if st == "flannel":
        m = poly(z, [(-1.15, 0), (1.15, 0), (.35, 3.1), (0, 3.5), (-.35, 3.1)])                # chemise ouverte sur un t-shirt
        z.pose(m, c255(214, 208, 196)); z.r -= m * .12; ombre(z, m * doux(1.6, 0, z.y), .74)
        z.pose(poly(z, [(-.95, 0), (.95, 0), (0, .8)]), peau_c)
        z.r += rect(z, -.35, 3.2, .35, 12) * .07
        for y in np.arange(4.1, 11, 1.7):
            z.pose(rect(z, -.13, y, .13, y + .26), c255(236, 228, 208)); ombre(z, rect(z, -.13, y + .26, .25, y + .38), .6)
        poche(z, 1.0, 3.1, 3.2, 5.8, .75, None, c255(236, 228, 208))
    elif st == "hoodie":
        z.pose(rect(z, -50, 10.9, 50, 12), c * .82)
        ombre(z, (np.abs(z.s * 2 % 1 - .5) < .2) * (z.y > 10.95), .80); z.r += rect(z, -50, 10.9, 50, 12, .05) * -.06
        ombre(z, rect(z, -2.4, 0, 2.4, .7, .2), .62)
    elif st == "jacket":
        ouv = poly(z, [(-1.5, 0), (1.5, 0), (1.25, 12), (-1.25, 12)])
        z.fonce(rect(z, -50, 0, 50, 2.5), .84); coutureh(z, 2.5, -40, 40, np.clip(c * 1.6 + .1, 0, 1), creux=.7)   # empiècement des épaules
        for s in (-1, 1):
            poche(z, s * 2.75 - .95, 3.3, s * 2.75 + .95, 5.7, .8, None, c255(206, 176, 110))
            ombre(z, trait(z, s * 2.1, 7.9, s * 3.3, 9.3, .20), .5); z.r += trait(z, s * 1.9, 7.6, s * 3.2, 9.0, .36, .05) * .09
            couture(z, s * 2.0, 6.2, 11)
        z.pose(ouv, c2); z.r = z.r * (1 - ouv) + ouv * (-.20 + .10 * bruit(z, g, .8, .5, 2))
        ombre(z, ouv * doux(2.4, 0, z.y), .66); ombre(z, ouv * (doux(.55, .0, np.abs(np.abs(z.x) - 1.4))), .66)
        z.pose(poly(z, [(-1.1, 0), (1.1, 0), (0, .9)]), peau_c)
        for s in (-1, 1):
            m = trait(z, s * 1.55, 0, s * 1.32, 12, .30)
            z.pose(m, c255(120, 108, 84)); z.pose(m * (np.abs(z.y * 3 % 1 - .5) < .26), c255(232, 214, 168))
            z.r += m * .08
    else:                                                                                  # t-shirt (camouflage compris)
        m = ellipse(z, 0, -.1, 1.7, 1.0)
        z.pose(m, peau_c); ombre(z, m, .82)
        z.pose(np.clip(ellipse(z, 0, -.1, 2.0, 1.3) - m, 0, 1), c * .72)
        ourlet(z, 12, g, .4)
    if a.get("wear") in ("dirty", "dusty"):
        crasse(t, 6, 15, g + 21, c255(92, 74, 50), .75)
    if st == "jacket":
        ombre(z, np.clip(ellipse(z, 0, -.1, 1.5, 1.15) - ellipse(z, 0, -.1, 1.25, .9), 0, 1), .7)
    ombre(z, doux(1.3, 0, z.y) * (np.abs(dx(z, 0)) < 4.2), .74)                              # la tête fait de l'ombre
    ombre(z, ellipse(z, 6, 5, 1.7, 6, 0, 1.2), .78); ombre(z, ellipse(z, -6, 5, 1.7, 6, 0, 1.2), .78)
    w, p = (8.1, 4.4) if ample else (7.9, 4.2)
    B.append(bo("body", -w / 2, 0, -p / 2, w, 12, p, t, COTES | DESSUS, nom="torse"))
    if ample:                                                                              # bas en côtes, en relief : il casse la boîte du torse et couvre la ceinture
        q = T(8.5, 1.5, 4.75)
        for y in q.zones:
            y.c[:] = c * .80
        z = q.tour
        z.r += .10 * (np.abs(z.s * 1.75 % 1 - .5) < .26)
        if st == "jacket":
            z.pose(rect(z, -1.25, 0, 1.25, 2), c2 * .8); ombre(z, rect(z, -1.25, 0, 1.25, 2, .1), .7)
            z.pose(rect(z, 1.35, .45, 1.8, .9), c255(206, 176, 110))
        B.append(bo("body", -4.25, 10.6, -2.375, 8.5, 1.5, 4.75, q, COTES | DESSUS | DESSOUS, nom="bas"))
    if st in ("flannel", "jacket"):                                                        # col : deux pans relevés, un seul tour dans la nuque
        for s in (-1, 1):
            q = etoffe_(T(2.75, 1.5, .5), a, g + 9)
            z = q.tour
            if st == "jacket":
                for y in q.zones:
                    y.c = y.c * .88
            z.r += rect(z, -50, .18, 50, 1.3, .04) * .06
            B.append(bo("body", -.0 + (-3.35 if s < 0 else .6), -.35, -2.5, 2.75, 1.5, .45, q, AVANT | DROITE | GAUCHE | DESSUS | DESSOUS, piv=(s * 2, 0, -2.2), r=(.06, 0, s * -.12), nom="col"))
        q = etoffe_(T(7, 1.25, .75), a, g + 10)
        B.append(bo("body", -3.5, -.5, 1.65, 7, 1.3, .75, q, COTES & ~AVANT | DESSUS, nom="col"))
    if st == "hoodie":
        q = etoffe_(T(7.75, 3.75, 2.25), a, g + 11)
        draper(q, "torse", g + 12)
        z = q.tour
        z.r += np.exp(-((z.y - .5) / .3) ** 2) * .1
        ombre(q.dessus, rect(q.dessus, -3, -9, 3, 9), .45)
        couture(z, 9.9, 0, 3.75)
        B.append(bo("body", -3.9, .05, 1.9, 7.8, 3.75, 2.2, q, COTES & ~AVANT | DESSUS | DESSOUS, r=(.10, 0, 0), piv=(0, 0, 2), nom="capuche"))
        q = etoffe_(T(6.5, 1.25, .75), a, g + 13)
        z = q.tour
        z.a[:] = (np.abs(z.x) > .5 + .7 * (1.3 - z.y)) | (z.y > 1.0)
        z.r += .06 * np.sin(z.y * 4)
        B.append(bo("body", -3.25, -.35, -2.65, 6.5, 1.25, .75, q, AVANT | DROITE | GAUCHE | DESSUS, nom="encolure"))
        q = etoffe_(T(5.75, 3.25, .5), a, g + 14)
        z = q.tour
        z.a[:] = np.where(np.abs(z.x) < 2.9, np.abs(z.x) < 2.0 + .75 * np.clip(z.y / 1.4, 0, 1), 1)
        coutureh(z, .35, -2.0, 2.0, creux=.8); ombre(z, (np.abs(np.abs(z.x) - (1.85 + .75 * np.clip(z.y / 1.4, 0, 1))) < .07) * 1., .78)
        B.append(bo("body", -2.9, 7.3, -2.5, 5.8, 3.25, .35, q, AVANT | DROITE | GAUCHE | DESSUS, nom="poche"))
        f = [b for b in B if b.nom == "torse"][0].img[AVANT]
        for x in (26, 36):
            px(f, x, 6, 2, 26 if x == 26 else 21, c255(226, 222, 212)); px(f, x + 2, 7, 1, 25 if x == 26 else 20, ton(c, .6)); px(f, x, 31 if x == 26 else 26, 2, 3, c255(150, 140, 120))


def bras_(a, B):
    st = a["shirt_style"]
    peau_c = PEAUX[a["skin_tone"]]
    long = {"tshirt": 4.5, "camo": 4.5, "flannel": 7.5}.get(st, 9.5)
    larg = 4.25 if st in ("hoodie", "jacket") else 4.1
    for os, axe, g in (("right_arm", -1, 300), ("left_arm", 1, 320)):
        sg = 1 if axe < 0 else -1
        t = etoffe_(T(4, long, 4), a, g)
        draper(t, "manche", g + 1)
        z = t.tour
        couture(z, 4 * -sg, 0, long)
        z.r += doux(.9, .2, z.y) * .08
        ombre(z, ellipse(z, 4 * sg, 5, 1.8, 7, 0, 1.4), .78)
        ombre(t.dessous, np.ones_like(t.dessous.a), .5)
        B.append(bo(os, axe - larg / 2, -2, -larg / 2, larg, long, larg, t, COTES | DESSUS, nom="manche"))
        h = 12 - long + .5
        t = peau_t(3.5, h, 3.5, peau_c, g + 5)
        z = t.tour
        ombre(z, doux(1.5, 0, z.y), .66)
        z.r += trait(z, -.6, .6, -.4, h - 2.4, .7, .5) * .10
        ombre(z, ellipse(z, 3.5 * sg, 2, 1.4, 5, 0, 1.2), .84)
        main_(t, h, peau_c)
        B.append(bo(os, axe - 1.75, -2 + long - .5, -1.75, 3.5, h, 3.5, t, COTES | DESSOUS, nom="avant-bras"))
        hc = {"flannel": 1.5, "hoodie": 1.0, "jacket": 1.0}.get(st, .5)                      # revers de manche, en relief
        t = etoffe_(T(4.5, hc, 4.5), a, g + 8)
        z = t.tour
        if st in ("hoodie", "jacket"):
            for y in t.zones:
                y.c = y.c * .84
            ombre(z, (np.abs(z.s * 2 % 1 - .5) < .2) * 1., .8)
        else:
            z.r += np.exp(-((z.y - hc * .5) / .12) ** 2) * -.07
            for y in t.zones:
                y.c = y.c * 1.06
        z.r += .05
        cl = larg + .3
        rev = cuire(t) if axe < 0 else rev
        B.append(bo(os, axe - cl / 2, -2 + long - hc + .1, -cl / 2, cl, hc, cl, rev, COTES | DESSOUS, nom="revers"))


def jambes(a, B):
    st, c = a["pants_style"], TISSUS[a["pants_color"]]
    sh, cs = a["shoes_style"], TISSUS[a["shoes_color"]]
    haut = {"combat_boots": 6.5, "boots": 8.0, "hiking_boots": 8.5}.get(sh, 10.2)
    ceint = st in ("jeans", "cargo", "trousers", "ripped_jeans") and a["shirt_style"] not in AMPLES
    if ceint:
        t = T(8.25, 1.25, 4.5)
        for z in t.zones:
            z.c[:] = c255(74, 48, 32); z.c = z.c * (.9 + .25 * bruit(z, 5, 1.6, 2, 2))[..., None]
        z = t.tour
        z.pose((np.abs(z.y - .15) < .07) + (np.abs(z.y - 1.08) < .07) * 1., c255(118, 80, 52), .7)
        for x in (-2.9, 2.9, 6.1, -6.1, 10, -10):
            m = rect(z, x - .22, 0, x + .22, 1.25); z.pose(m, c * .92); z.r += m * .1
        i = cuire(t)
        f = i[AVANT]
        px(f, 27, 0, 13, 10, c255(120, 92, 46)); px(f, 28, 1, 11, 8, c255(214, 178, 104)); px(f, 30, 3, 7, 4, c255(60, 38, 26)); px(f, 28, 1, 11, 1, c255(248, 222, 160)); px(f, 33, 4, 5, 2, c255(236, 206, 140))
        B.append(Boite("body", -4.12, 10.75, -2.3, 8.24, 1.25, 4.6, faces=COTES, img=i, nom="ceinture"))
    for os, g, sg in (("right_leg", 400, 1), ("left_leg", 420, -1)):
        L = haut + .4
        t = etoffe_(T(4, L, 4), a, g, "pants")
        draper(t, "jambe", g + 1)
        z = t.tour
        fil = c255(206, 156, 88) if st in ("jeans", "ripped_jeans") else None
        couture(z, -4 * sg, 0, L, fil)
        if st in ("jeans", "ripped_jeans"):
            for x0, k in ((.1, .5), (8, .3)):
                z.pose(ellipse(z, x0, 4.4, 1.2, 3.0, 0, 1.0), np.clip(c * 1.5 + .06, 0, 1), k)
            x = -sg * 1.0                                                                   # poche de devant en biais
            z.pose(trait(z, -sg * 2.0, 1.9, -sg * .5, .2, .10) * 1., c255(206, 156, 88), .7); ombre(z, trait(z, -sg * 2.0, 2.05, -sg * .4, .35, .16), .66)
            poche(z, 8 - 1.3, 1.0, 8 + 1.3, 3.8, k=.08)
        if st == "ripped_jeans":
            m = ellipse(z, .1, 5.6, 1.35, .75, 0, .05, .3, g + 7, 1.5) if sg < 0 else ellipse(z, .3, 3.4, .8, .35, .2, .05, .3, g + 7, 1.5)
            z.pose(np.clip(flou(m, .15, True) * 2, 0, 1), np.clip(c * 1.2 + .30, 0, 1), .8)
            z.pose(m, PEAUX[a["skin_tone"]]); z.r = z.r * (1 - m) - m * .1; ombre(z, m * doux(.4, -.4, z.y - 5.3), .74)
            for y in (5.3, 5.7, 6.05):
                z.pose(rect(z, -1.2, y, 1.3, y + .1) * m, np.clip(c * .8 + .5, 0, 1), .9)
        if st == "trousers":
            ombre(z, trait(z, 0, 0, 0, L, .12, .08), .84); poche(z, 8 - 1.2, 1.0, 8 + 1.2, 1.4, k=.03)
        if a.get("wear") in ("dirty", "dusty"):
            crasse(t, 4, 13, g + 21, c255(92, 74, 50), .8)
        ombre(z, ellipse(z, 4 * sg, 3, 1.8, 7, 0, 1.4), .74)
        ombre(z, doux(1.0, 0, z.y), .84)
        if haut < 10:
            ombre(z, doux(L - 1.3, L - .4, z.y), .68)
        B.append(bo(os, -1.95, 0, -1.97, 3.9, L, 3.94, t, COTES | DESSUS, nom="jambe"))
        if st == "cargo":                                                                    # poche de cuisse, en relief côté extérieur
            q = etoffe_(T(.5, 3.25, 2.75), a, g + 9, "pants")
            z = q.tour
            z.r += rect(z, -50, 0, 50, 1.0, .03) * .09
            ombre(z, rect(z, -50, 1.0, 50, 1.16), .55)
            z.pose(rect(z, 1.55 * sg * -1 - .15, .5, 1.55 * sg * -1 + .15, .8), c * .5)
            B.append(bo(os, -2.35 if sg > 0 else 1.9, 4.2, -1.35, .45, 3.25, 2.75, q, AVANT | ARRIERE | DESSUS | (DROITE if sg > 0 else GAUCHE), nom="poche"))
        # chaussures
        semelle = c255(226, 220, 206) if sh == "sneakers" else ton(cs, .5) * .7 + .02
        if haut < 10:
            H = 10.6 - haut + .3
            t = T(4.25, H, 4.25)
            for z in t.zones:
                z.c[:] = cs; z.c = z.c * (.88 + .3 * bruit(z, g + 11, 1.3, 1.0, 2))[..., None]
            z = t.tour
            z.r += np.exp(-((z.y - .35) / .22) ** 2) * .14                                    # bourrelet du haut
            ombre(z, rect(z, -50, .72, 50, .85), .62)
            for i, y in enumerate(np.arange(1.0, H - .2, .55)):
                pli(z, 8, y, 3, 0, 0, .05, .12)
            ombre(z, rect(z, -.85, .5, .85, H), .72)
            for y in np.arange(.75, H - .15, .5):
                for s in (-1, 1):
                    z.pose(trait(z, s * .75, y, -s * .75, y + .34, .15), c255(222, 212, 186) if sh != "combat_boots" else c255(120, 118, 116))
                    z.pose(rect(z, s * .95 - .1, y, s * .95 + .1, y + .2), c255(190, 170, 120))
            tige = cuire(t) if sg > 0 else tige
            B.append(bo(os, -2.1, haut, -2.1, 4.2, H, 4.2, tige, COTES | DESSUS, nom="tige"))
        hf = 1.75 if sh != "sneakers" else 2.0
        t = T(4.5, hf, 5)
        for z in t.zones:
            z.c[:] = cs; z.c = z.c * (.90 + .26 * bruit(z, g + 13, 1.2, 1.2, 2))[..., None]
        z = t.tour
        sem = rect(z, -50, hf - .55, 50, hf)
        z.pose(sem, semelle); ombre(z, rect(z, -50, hf - .62, 50, hf - .5), .6)
        if sh != "sneakers":
            ombre(z, sem * (np.abs(z.s * 1.25 % 1 - .5) < .18) * (z.y > hf - .35), .55)
            m = rect(z, -2.3, .3, 2.3, hf - .6, .02, .2); z.r += m * .09                       # bout renforcé
        else:
            for s in (-1, 1):
                z.pose(trait(z, s * 4.2, .5, s * 6.0, 1.2, .26), c255(232, 228, 218))
            z.pose(rect(z, -1.6, .9, 1.6, hf - .5, .02, .2), c255(224, 218, 206))
        d_ = t.dessus
        if sh == "sneakers":
            for y in (-3.6, -3.0, -2.4):
                d_.pose(rect(d_, -.9, y, .9, y + .25), c255(236, 232, 222))
        ombre(d_, doux(-2.6, -1.2, d_.y), .8) if sh == "sneakers" else None
        pied = cuire(t) if sg > 0 else pied
        B.append(bo(os, -2.2, 12 - hf, -2.75, 4.4, hf, 4.95, pied, COTES | DESSUS, nom="chaussure"))


def personnage(a):
    B = []
    tete(a, B)
    im = [b for b in B if b.nom == "tête"][0].img
    cheveux_(a, B, im)
    torse(a, B)
    bras_(a, B)
    jambes(a, B)
    return B


def choix(a):
    """La même apparence, écrite pour Export.java (rendu « aujourd'hui »)."""
    return "+".join(f"{k}={x}" for k, v in a.items() for x in (v if isinstance(v, (tuple, list)) else [v]))
