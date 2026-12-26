"""Caisse d'Événement : la scène du champion (fronton rouge à ampoules, plancher noir à rayons et filets d'or, podium de marbre blanc,
coupes polies). Écrit textures/crate/event.png et event_glow.png."""
from peinture import *

ROUGE, OR, ARGENT, BRONZE = rvb(200, 22, 40), (250, 202, 102), (226, 230, 238), (224, 142, 82)


def fronton(h, w):
    """Enseigne de spectacle (25,9 x 4,5 px) : cadre d'or, ampoules tout autour, lettres claires en relief."""
    x, y = grille(h, w)
    kx, ky = 25.9, 4.5
    b = np.minimum(np.minimum(x, 1 - x) * kx, np.minimum(y, 1 - y) * ky)
    c = laque(h, w, ROUGE, 3, .08)
    c = c * (1.16 - .42 * np.abs(y - .45))[..., None]
    c = c * (1 - .45 * doux(.95, .62, b))[..., None]
    lait = laiton(h, w, 4, OR)
    c = pose_relief(c, doux(.70, .66, b), lait, 3, .55, .30)
    X, Y = x * kx, y * ky
    l = np.zeros((h, w, 3), np.float32)
    amp = np.zeros((h, w), np.float32)
    n = 37
    for i in range(n):
        cx = .36 + i * (kx - .72) / (n - 1)
        for cy in (.34, ky - .34):
            amp = np.maximum(amp, doux(.215, .17, np.hypot(X - cx, Y - cy)))
    for i in range(1, 6):
        for cx in (.36, kx - .36):
            amp = np.maximum(amp, doux(.215, .17, np.hypot(X - cx, Y - (.34 + i * (ky - .68) / 6))))
    c = mel(c, rvb(255, 240, 196), amp)
    l = l + rvb(255, 214, 130) * (np.clip(amp * .75 + flou(amp, 5) * .5, 0, 1))[..., None]
    t = Dessin(h, w).texte("EVENT", .5, .5, .50, .46, .06).m()
    e = Dessin(h, w).etoile(.165, .5, .27).etoile(.835, .5, .27).m()
    c = pose_relief(c, e, laiton(h, w, 5, (255, 214, 120)), 3, .6, .4)
    c = pose_relief(c, t, rvb(255, 250, 236), 3, .65, .3)
    l = l + rvb(255, 236, 200) * (t * .42)[..., None] + rvb(255, 200, 90) * (e * .30)[..., None]
    return c, l


def plancher(h, w):
    """Disque de la scène : rayons noirs, deux filets d'or, lumière chaude des projecteurs devant."""
    x, y = grille(h, w)
    X, Y = (x - .5) * 2, (y - .5) * 2
    r, a = np.hypot(X, Y), np.arctan2(Y, X)
    c = np.ones((h, w, 3), np.float32) * rvb(30, 27, 34)
    ray = doux(-.02, .02, np.sin(a * 18)) * doux(.985, .975, r)
    c = mel(c, rvb(58, 20, 28), ray)
    c = c * (1 + (bruit(h, w, 3, 3, 6, 4) - .5) * .16)[..., None]
    lum = np.exp(-((X / .72) ** 2 + ((Y - .62) / .40) ** 2)) * .85 + np.exp(-((X / .95) ** 2 + ((Y - .1) / .8) ** 2)) * .25
    c = c * (1 + lum * 1.0)[..., None] + (rvb(255, 214, 150) * .10) * lum[..., None]
    lait = laiton(h, w, 7, OR)
    f = np.maximum(doux(.012, .006, np.abs(r - .885)), doux(.022, .015, np.abs(r - .925)))
    c = mel(c, relief(lait, flou(f, 1.2) * 4, .8, brille=.2), f)
    return c


def chiffres(h, w):
    c = np.zeros((h, w, 3), np.float32)
    l = np.zeros((h, w, 3), np.float32)
    H_, W_ = h // 2, w // 2
    for i, (s, m) in enumerate((("2", ARGENT), ("1", OR), ("3", BRONZE), ("*", OR))):
        x, y = grille(H_, W_)
        b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
        q = laque(H_, W_, rvb(26, 24, 32), 8 + i, .10)
        met = laiton(H_, W_, 9 + i, m, .02)
        q = pose_relief(q, doux(.085, .078, b), met, 3, .5, .3)
        d = Dessin(H_, W_)
        t = (d.etoile(.5, .54, .33) if s == "*" else d.texte(s, .5, .5, .54, .30 if s != "1" else .20)).m()
        q = pose_relief(q, t, met * 1.05, 3, .6, .35)
        a, e = (i // 2) * H_, (i % 2) * W_
        c[a:a + H_, e:e + W_] = q
        l[a:a + H_, e:e + W_] = rvb(*m) * (t * .30)[..., None]
    return c, l


def medaille(h, w):
    x, y = grille(h, w)
    r = np.hypot(x - .5, y - .5)
    c = np.ones((h, w, 3), np.float32) * ROUGE * (1.2 - .6 * r)[..., None]
    lait = laiton(h, w, 12, OR)
    H = 10 * doux(.475, .44, r) - 6 * doux(.40, .38, r)
    c = mel(c, relief(lait, flou(H, 2), 1, brille=.3), doux(.478, .470, r))
    e = Dessin(h, w).etoile(.5, .52, .30).m()
    return pose_relief(c, e, ROUGE, -3, .2, .2), (rvb(120, 90, 40) * doux(.44, .42, r)[..., None]) * .3


def plaque(h, w):
    x, y = grille(h, w)
    b = np.minimum(np.minimum(x, 1 - x) * 3.0, np.minimum(y, 1 - y) * 1.2)
    lait = laiton(h, w, 13, OR)
    c = relief(lait * (1.05 - .15 * y)[..., None], doux(.0, .10, b) * 5, .8)
    t = Dessin(h, w).texte("CHAMPION", .5, .5, .40, .80, .02).m()
    return mel(c, rvb(40, 26, 14), t)


def pilier(h, w):
    """Treillis d'aluminium ajouré (1,6 x 21,6 px)."""
    x, y = grille(h, w)
    X, Y = (x - .5) * 1.6, y * 21.6
    pas = 21.6 / 12
    k = np.floor(Y / pas)
    fy = Y / pas - k
    t = np.where(k % 2 == 0, fy, 1 - fy) * 1.6 - .8
    d = np.abs(X - t) * .75
    m = doux(.105, .075, d)
    tr = doux(.10, .07, np.abs(np.where(fy < .5, fy, 1 - fy)) * pas)
    m = np.maximum(m, tr)
    ro = np.sqrt(np.clip(1 - (np.minimum(d, np.where(fy < .5, fy, 1 - fy) * pas) / .105) ** 2, 0, 1))
    c = np.ones((h, w, 3), np.float32) * rvb(196, 202, 212) * (.50 + .62 * ro)[..., None]
    return c, m


def main(dossier=None):
    a = Atlas()
    a.pose("MAIN", marbre(*a.taille("MAIN"), rvb(244, 243, 240), rvb(150, 142, 130), 61, .85, 1.0))
    c, l = fronton(104 * D, 512 * D)
    a.pose((512, 0, 512, 104), c, lueur=l)
    a.pose((512, 112, 400, 400), plancher(400 * D, 400 * D))
    a.pose("TRIM", laiton(*a.taille("TRIM"), 1, OR))
    a.pose("ACCENT", velours(*a.taille("ACCENT"), rvb(206, 20, 38), 2))
    c, l = chiffres(*a.taille("EMBLEM"))
    a.pose("EMBLEM", c, lueur=l)
    c, l = medaille(*a.taille("LOCK"))
    a.pose("LOCK", c, lueur=l)
    a.pose("DECAL_A", plaque(*a.taille("DECAL_A")))
    c, m = pilier(256 * D, 64 * D)
    a.pose((256, 768, 64, 256), c, m)
    a.pose("INTERIOR", laiton(*a.taille("INTERIOR"), 14, (200, 206, 216), .03, 1))
    a.pose("GEM", laiton(*a.taille("GEM"), 15, ARGENT, .015))
    a.pose("DARK", laque(*a.taille("DARK"), rvb(34, 32, 40), 16, .08))
    a.pose("SPECIAL", laiton(*a.taille("SPECIAL"), 17, BRONZE, .015))
    b = np.ones(a.taille("WHITE") + (3,), np.float32)
    a.pose("WHITE", b, lueur=b)
    a.ecrire("event", dossier)


if __name__ == "__main__":
    main()
