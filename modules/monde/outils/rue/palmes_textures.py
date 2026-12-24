"""Images des palmiers, dessinées par le programme : demi-palmes (dessus, dessous, sèche), écorce en écailles, racines, moignons de palmes, dattes.

Une demi-palme est une bande : u le long de la nervure (base à gauche, pointe à droite), v de la nervure (haut) vers le bout des folioles (bas).
Les deux moitiés d'une palme prennent la même bande, en miroir. Entre deux folioles, l'opacité n'est pas nulle mais faible (sous le seuil de 0,5) :
de près c'est un trou, et au loin les petites versions de l'image (mipmaps) gardent une palme pleine au lieu de la faire disparaître."""
import math

import numpy as np

D = 4                                                                 # points de texture par pixel de modèle (64 par bloc)
SUR = 4                                                               # finesse du dessin avant réduction


def bruit(alea, forme, pas):
    """Bruit lisse à une dimension ou deux."""
    n = [max(2, int(math.ceil(f / p)) + 2) for f, p in zip(forme, pas)]
    g = alea.random(n)
    o = g
    for ax, (f, p) in enumerate(zip(forme, pas)):
        x = (np.arange(f) + 0.5) / p
        i = np.floor(x).astype(int)
        t = x - i
        t = t * t * (3 - 2 * t)
        t = t.reshape([-1 if a == ax else 1 for a in range(o.ndim)])
        o = np.take(o, i, ax) * (1 - t) + np.take(o, i + 1, ax) * t
    return o


def enveloppe(t):
    """Demi-largeur de la palme (0..1) à la fraction t de sa longueur : pétiole nu, puis large, puis pointe."""
    t = np.asarray(t, float)
    m = np.clip((t - 0.10) / 0.24, 0, 1)
    f = np.clip((1.0 - t) / 0.52, 0, 1)
    return (m * m * (3 - 2 * m)) ** 0.7 * (0.16 + 0.84 * f ** 0.72)


def demi_palme(L, H, alea, clair, fonce, nervure, bout=None, dessous=False, seche=0.0, pas=4.7, large=2.7, manque=0.03, trou=0.36):
    """Image (H, L, 4) en 0..1 (sRGB) d'une demi-palme ; L et H en points. seche : 0 verte, 1 morte (folioles repliées, cassées)."""
    s = SUR
    W, Q = L * s, H * s
    im = np.zeros((Q, W, 3))
    prof = np.full((Q, W), -1.0)                                      # hauteur (la foliole du dessus gagne)
    yy, xx = np.mgrid[0:Q, 0:W].astype(np.float32)
    xx = (xx + 0.5) / s
    yy = (yy + 0.5) / s
    clair, fonce, nervure = (np.array(c, float) for c in (clair, fonce, nervure))
    bout = clair if bout is None else np.array(bout, float)
    u = L * 0.115
    i = 0
    while u < L * 0.985:
        t = u / L
        e = float(enveloppe(t)) * (H - 1.5)
        i += 1
        if alea.random() < manque * (1 + 2 * seche):
            u += pas * alea.uniform(0.9, 1.2)
            continue
        ang = math.radians(66 - 40 * t ** 1.15 + alea.normal(0, 3 + 6 * seche))
        lon = e / max(0.35, math.sin(ang)) * alea.uniform(0.86, 1.04) * (1 - seche * alea.uniform(0, 0.45))
        if t < 0.2:
            lon *= 0.55 + 0.45 * (t - 0.1) / 0.1                       # folioles courtes (épines) près du pétiole
        lon = max(3.0, min(lon, (L - u) / max(math.cos(ang), 0.2) * 0.97))   # les dernières folioles se rejoignent en pointe
        w0 = large * alea.uniform(0.86, 1.12) * (0.72 + 0.28 * min(1, e / 12)) * (1 - 0.35 * seche) * (1.04 - 0.30 * t)
        courbe = alea.normal(0.16, 0.05) * (1 if not seche else alea.uniform(-1, 2))
        # boîte utile
        x0, x1 = int(max(0, (u - 6) * s)), int(min(W, (u + lon * 1.25 + 8) * s))
        y1 = int(min(Q, (lon + 4) * s))
        X, Y = xx[:y1, x0:x1] - u, yy[:y1, x0:x1]
        ca, sa = math.cos(ang), math.sin(ang)
        a, b = X * ca + Y * sa, -X * sa + Y * ca                       # le long, en travers
        k = np.clip(a / lon, 0, 1)
        b = b + courbe * lon * k * k                                    # se courbe vers la pointe
        l2 = 0.5 * w0 * np.where(k < 0.35, 0.72 + 0.28 * k / 0.35, ((1 - k) / 0.65) ** 0.75)
        d = np.abs(b) / np.maximum(l2, 1e-3)
        m = (a > -1) & (a < lon) & (d < 1)
        if not m.any():
            u += pas
            continue
        z = alea.random() * 0.3 + (0.5 if i % 2 else 0.0)
        # couleur : pli central clair, bords foncés, base dans l'ombre, bout jauni
        g = alea.uniform(0.86, 1.10)
        pli = 1 - 0.55 * d
        c = fonce + (clair - fonce) * np.clip(pli * (0.45 + 0.62 * k) + 0.10, 0, 1)[..., None]
        c = c * (1 - np.clip((k - 0.62) / 0.38, 0, 1)[..., None] ** 1.5) + bout * np.clip((k - 0.62) / 0.38, 0, 1)[..., None] ** 1.5
        c = c * g
        cote = np.where(b > 0, 1.06, 0.92)                              # un versant plus clair que l'autre
        c = c * cote[..., None]
        P, I = prof[:y1, x0:x1], im[:y1, x0:x1]
        v = m & (z > P)
        P[v] = z
        I[v] = c[v]
        u += pas * alea.uniform(0.86, 1.14) * (0.94 + 0.42 * t)
    # nervure et pétiole
    X = xx / L
    r = np.where(X < 0.16, 4.6 - 2.4 * (X / 0.16), 2.2 - 1.3 * (X - 0.16) / 0.84) * (1.0 if not dessous else 1.15)
    m = (yy < r) & (X < 0.995)
    q = np.clip(yy / np.maximum(r, 1e-3), 0, 1)
    c = nervure * (1.06 - 0.42 * q ** 1.6)[..., None]
    grain = bruit(alea, (Q, W), (2.0 * s, 26 * s))
    c = c * (0.90 + 0.2 * grain)[..., None]
    base = np.clip(1 - X / 0.13, 0, 1)[..., None]                      # la base du pétiole brunit
    c = c * (1 - 0.55 * base) + np.array([0.47, 0.36, 0.23]) * 0.55 * base
    im[m] = c[m]
    prof[m] = 9
    # réduction
    pris = (prof >= 0).reshape(H, s, L, s)
    cov = pris.mean((1, 3))
    som = (im * (prof >= 0)[..., None]).reshape(H, s, L, s, 3).sum((1, 3))
    rgb = som / np.maximum(pris.sum((1, 3)), 1)[..., None]
    plein = cov > 0.42
    # points vides : couleur sombre d'une foliole dans l'ombre, opacité sous le seuil, plus faible vers le bord
    t = (np.arange(L) + 0.5) / L
    e = np.maximum(enveloppe(t) * (H - 1.5), 2.0)
    v = (np.arange(H) + 0.5)[:, None] / e[None]
    fond = np.clip(1.15 - v, 0, 1) ** 0.6 * trou
    fond = np.where(v > 1.0, 0, fond)
    alpha = np.where(plein, 1.0, fond)
    ombre = fonce * 0.82
    rgb = np.where(plein[..., None], rgb, ombre)
    alpha[(~plein) & (v > 1.0)] = 0
    return np.dstack([np.clip(rgb, 0, 1), alpha])


# ------------------------------------------------------------------------------------------------ écorce
def ecorce(cotes, alea, rangs, haut, large, pointe, tons, creux, levre, dent=0.0, fibre=0.35, vert=None):
    """Écailles du tronc (bases de palmes coupées), qui se raccordent tout autour.

    cotes : nombre de pans ; large : points par pan ; rangs : rangs d'écailles ; haut : points par rang ; pointe : hauteur en points des pointes
    du rang du haut (découpées sur le ciel) ; dent : 0 carré, 1 pointu. Renvoie (rangs * haut + pointe, cotes * large, 4)."""
    s = SUR
    W, H = cotes * large, rangs * haut + pointe
    w, h = W * s, H * s
    im, prof = np.zeros((h, w, 3)), np.full((h, w), -9.0)
    tons, creux, levre = [np.array(t, float) for t in tons], np.array(creux, float), np.array(levre, float)
    im[:] = creux
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    xx = (xx + 0.5) / s
    yy = (h / s) - (yy + 0.5) / s                                      # hauteur depuis le bas
    fil = bruit(alea, (h, w), (16 * s, 0.9 * s))
    gros = bruit(alea, (h, w), (7 * s, 5 * s))
    for r in range(-1, rangs):
        y0 = r * haut                                                   # bas du rang ; chaque écaille dépasse sur le rang du dessus
        for c in range(cotes):
            cx = (c + 0.5 + (0.5 if r % 2 else 0.0)) * large + alea.normal(0, 0.35)
            hh = haut * 1.0 + pointe * alea.uniform(0.72, 1.0)
            ww = large * 0.5 * alea.uniform(0.94, 1.06)
            t = tons[alea.integers(len(tons))] * alea.uniform(0.88, 1.10)
            dx = (xx - cx + W / 2) % W - W / 2
            k = (yy - y0) / hh
            # forme : large en bas, se resserre vers une pointe arrondie
            bord = ww * np.where(k < 0.55, 1.0, np.sqrt(np.clip(1 - (np.clip(k - 0.55, 0, None) / 0.45) ** (2.6 - 1.2 * dent), 0, 1)))
            d = np.abs(dx) / np.maximum(bord, 1e-3)
            m = (k > -0.25) & (k < 1) & (d < 1)
            z = -(r) + 0.0
            v = m & (z > prof - 1e-6)                                   # les rangs du bas passent devant ceux du dessus
            v = m & (z >= prof)
            bombe = 1 - 0.42 * d ** 2.2
            lum = bombe * (0.62 + 0.50 * np.clip(k, 0, 1))
            lum = lum * (1 - fibre * 0.5 + fibre * fil) * (0.90 + 0.2 * gros)
            col = t * lum[..., None]
            bl = np.clip((k - 0.80) / 0.13, 0, 1) * np.clip((1.02 - k) / 0.05, 0, 1) * (1 - 0.5 * d)
            col = col * (1 - 0.62 * bl[..., None]) + levre * 0.62 * bl[..., None] * (0.86 + 0.28 * gros)[..., None]
            if vert is not None:
                g = np.clip(k * 1.1 - 0.35, 0, 1)[..., None] * vert[1] * (r + 1) / rangs
                col = col * (1 - g) + np.array(vert[0]) * lum[..., None] * g
            im[v] = col[v]
            prof[v] = z
    # ombre portée par la pointe des écailles du dessous sur le rang du dessus
    lum = np.zeros((h, w))
    p = prof
    for e, f in ((1, 0.30), (2, 0.22), (3, 0.14)):
        dec = np.roll(p, -e * s, 0)
        lum += f * (dec > p + 0.5)
    im *= (1 - np.clip(lum, 0, 0.6))[..., None]
    pris = (prof > -8).reshape(H, s, W, s)
    cov = pris.mean((1, 3))
    som = (im * (prof > -8)[..., None]).reshape(H, s, W, s, 3).sum((1, 3))
    rgb = som / np.maximum(pris.sum((1, 3)), 1)[..., None]
    a = np.where(cov > 0.45, 1.0, 0.0)
    rgb = np.where(a[..., None] > 0, rgb, creux)
    a[pointe:] = 1.0                                                  # seules les pointes sont découpées : jamais de jour à travers le tronc
    return np.dstack([np.clip(rgb, 0, 1), a])


def racines(W, H, alea, tons, creux):
    """Pied du palmier : racines serrées qui descendent, se raccorde tout autour."""
    s = SUR
    w, h = W * s, H * s
    im = np.zeros((h, w, 3))
    creux = np.array(creux, float)
    im[:] = creux
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    xx, yy = (xx + 0.5) / s, (yy + 0.5) / s
    n = int(W / 2.1)
    ordre = alea.permutation(n)
    for i in ordre:
        cx = (i + alea.uniform(-0.3, 0.3)) * W / n
        y0 = alea.uniform(-4, H * 0.35)
        l = alea.uniform(1.7, 2.9)
        on = cx + np.sin(yy / H * math.pi * alea.uniform(0.6, 1.8) + alea.uniform(0, 6)) * alea.uniform(0.3, 1.2)
        dx = (xx - on + W / 2) % W - W / 2
        d = np.abs(dx) / (l * 0.5)
        m = (d < 1) & (yy > y0)
        t = np.array(tons[alea.integers(len(tons))], float) * alea.uniform(0.82, 1.1)
        lum = (1.05 - 0.6 * d ** 2) * (1.08 - 0.30 * yy / H)
        im[m] = (t * lum[..., None])[m]
    rgb = im.reshape(H, s, W, s, 3).mean((1, 3))
    return np.dstack([np.clip(rgb, 0, 1), np.ones((H, W))])


def dattes(L, H, alea):
    """Un régime de dattes vu de côté : brins et fruits (orange brun)."""
    s = SUR
    w, h = L * s, H * s
    im, a = np.zeros((h, w, 3)), np.zeros((h, w), bool)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    xx, yy = (xx + 0.5) / s, (yy + 0.5) / s
    brins = []
    for i in range(9):
        x1 = L / 2 + (i - 4) / 4 * (L / 2 - 2.4) + alea.normal(0, 0.5)
        y1 = H * (0.94 - 0.20 * abs(i - 4) / 4) * alea.uniform(0.92, 1.0)
        brins.append((x1, y1))
        t = np.clip(yy / y1, 0, 1)
        on = L / 2 + (x1 - L / 2) * np.sqrt(t)
        m = (np.abs(xx - on) < 0.55) & (yy < y1)
        im[m] = np.array([0.78, 0.55, 0.22]) * 0.85
        a |= m
    fr = []
    for x1, y1 in brins:
        for k in np.arange(0.24, 1.0, 0.095):
            t = k + alea.normal(0, 0.02)
            fr.append((L / 2 + (x1 - L / 2) * math.sqrt(max(t, 0)) + alea.normal(0, 0.7), y1 * t, alea.random()))
    for x, y, z in sorted(fr, key=lambda q: q[2]):
        rx, ry = alea.uniform(1.0, 1.35), alea.uniform(1.35, 1.75)
        d = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2
        m = d < 1
        t = np.array([(0.62, 0.30, 0.10), (0.72, 0.40, 0.13), (0.50, 0.20, 0.09), (0.80, 0.52, 0.18)][alea.integers(4)])
        lum = 1.12 - 0.55 * d + 0.28 * np.clip(1 - (((xx - x + 0.4) / (rx * 0.5)) ** 2 + ((yy - y + 0.6) / (ry * 0.5)) ** 2), 0, 1)
        im[m] = (t * lum[..., None])[m]
        a |= m
    p = a.reshape(H, s, L, s)
    cov = p.mean((1, 3))
    rgb = (im * a[..., None]).reshape(H, s, L, s, 3).sum((1, 3)) / np.maximum(p.sum((1, 3)), 1)[..., None]
    al = np.where(cov > 0.42, 1.0, 0.0)
    rgb = np.where(al[..., None] > 0, rgb, np.array([0.42, 0.2, 0.08]))
    return np.dstack([np.clip(rgb, 0, 1), al])
