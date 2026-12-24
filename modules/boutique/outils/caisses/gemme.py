"""Caisse Gemme : reliquaire de joaillier (marbre noir veiné d'or, laque noire, laiton poli et cannelé, cristal net, pierres taillées
franches). Écrit textures/crate/gemme.png et gemme_glow.png."""
from peinture import *

PIERRES = [rvb(230, 24, 60), rvb(34, 96, 240), rvb(240, 248, 255), rvb(24, 196, 104), rvb(140, 84, 240)]


def godrons(h, w):
    """Laiton cannelé : godrons arrondis, frise perlée en haut."""
    x, y = grille(h, w)
    c = laiton(h, w, 7, (240, 194, 100), .04, 1)
    u = (x * 16) % 1 - .5
    H = np.sqrt(np.clip(.25 - u * u, 0, 1)) * 11
    p = np.sqrt(np.clip(1 - (((x * 32) % 1 - .5) * 2) ** 2 - ((y - .09) / .055) ** 2, 0, 1)) * 5
    m = doux(.17, .19, y)
    return relief(c, flou(H * m + p, 1.2), .85, brille=.22)


def plaque(h, w):
    """Flanc d'un gradin (8,6 x 1,7 px) : émail noir, double filet d'or, cinq pierres serties."""
    x, y = grille(h, w)
    kx, ky = 8.57, 1.7
    c = laque(h, w, rvb(16, 16, 24), 5, .10)
    b = np.minimum(np.minimum(x, 1 - x) * kx, np.minimum(y, 1 - y) * ky)
    m = np.maximum(doux(.17, .15, b), doux(.25, .27, b) * doux(.33, .31, b))
    l = np.zeros((h, w, 3), np.float32)
    lait = laiton(h, w, 8, (242, 198, 108))
    X, Y = (x - .5) * kx, (y - .5) * ky
    for i, p in enumerate(PIERRES):
        cx = (i - 2) * 1.55
        r = np.hypot(X - cx, Y)
        R = .36 if i != 2 else .42
        m = np.maximum(m, doux(R + .12, R + .10, r))
    for sg in (-1, 1):
        m = np.maximum(m, doux(.05, .035, np.abs(Y)) * doux(3.62, 3.60, np.abs(X)) * doux(.0, .01, np.abs(np.abs(X) - 9)))
        m = np.maximum(m, doux(.20, .18, np.abs(X - sg * 3.72) + np.abs(Y)))
    H = flou(m, 1.6) * 5
    c = mel(c, relief(lait, H, 1.0, brille=.3), m)
    for i, p in enumerate(PIERRES):
        cx = (i - 2) * 1.55
        dx, dy = X - cx, Y
        r = np.hypot(dx, dy)
        R = .36 if i != 2 else .42
        q = doux(R, R - .02, r)
        an = np.arctan2(dy, dx)
        fac = .55 + .30 * np.sign(np.sin(an * 4)) * (r > R * .5) + .25 * (r < R * .5)
        ecl = np.exp(-(((dx + R * .32) / (R * .22)) ** 2 + ((dy + R * .34) / (R * .20)) ** 2))
        c = mel(c, np.clip(p * (fac * (1.15 - .5 * dy / R))[..., None] + ecl[..., None] * .8, 0, 1), q)
        l = l + p * (q * .28)[..., None]
    return c, l


def cadenas(h, w):
    x, y = grille(h, w)
    c = laque(h, w, rvb(16, 16, 24), 9, .10)
    r = np.hypot(x - .5, y - .5)
    an = doux(.480, .470, r) * doux(.395, .405, r)
    c = pose_relief(c, an, laiton(h, w, 3, (242, 198, 108)), 3.5, .5, .35)
    l = np.zeros((h, w, 3), np.float32)
    for (cx, cy), p in zip(((.24, .24), (.76, .24), (.24, .76), (.76, .76)), (PIERRES[0], PIERRES[1], PIERRES[3], PIERRES[4])):
        q = np.hypot(x - cx, y - cy)
        c = pose_relief(c, doux(.062, .056, q), laiton(h, w, 4), 2, .4, .3)
        e = np.exp(-(((x - cx + .012) / .012) ** 2 + ((y - cy + .014) / .010) ** 2))
        c = mel(c, p + e[..., None] * .7, doux(.044, .040, q))
        l = l + p * (doux(.044, .040, q) * .3)[..., None]
    D_ = Dessin(h, w)
    contour = [(.35, .30), (.65, .30), (.76, .42), (.5, .74), (.24, .42)]
    c = pose_relief(c, D_.poly(contour).m(), rvb(196, 232, 250), 2.5, .5, .3)
    for pts, k in (([(.35, .30), (.42, .42), (.24, .42)], .82), ([(.35, .30), (.5, .30), (.42, .42)], 1.12), ([(.5, .30), (.65, .30), (.58, .42)], .92),
                   ([(.65, .30), (.76, .42), (.58, .42)], .78), ([(.5, .30), (.58, .42), (.42, .42)], 1.25), ([(.24, .42), (.42, .42), (.5, .74)], .88),
                   ([(.42, .42), (.58, .42), (.5, .74)], 1.14), ([(.58, .42), (.76, .42), (.5, .74)], .72)):
        m = Dessin(h, w).poly(pts).m()
        c = c * (1 + (k - 1) * m)[..., None]
    l = l + rvb(60, 84, 96) * Dessin(h, w).poly(contour).m()[..., None]
    return c, l


def cristal(h, w):
    """Pan du cristal : verre clair, chants lumineux, reflets droits ; plus aucun éclair brouillon."""
    x, y = grille(h, w)
    bx = np.minimum(x, 1 - x)
    ref = np.exp(-((x + y * .10 - .30) / .055) ** 2) * .42 + np.exp(-((x + y * .10 - .44) / .018) ** 2) * .30 + np.exp(-((x + y * .10 - .82) / .030) ** 2) * .22
    a = .06 + ref * (.45 + .55 * np.sin(np.pi * np.clip(y * 1.05, 0, 1))) + .34 * np.exp(-(bx / .022) ** 2)
    c = mel(np.ones((h, w, 3), np.float32) * rvb(186, 226, 250), np.ones((h, w, 3), np.float32), np.clip(a * 1.6, 0, 1))
    l = (rvb(150, 200, 235) * (.05 + ref * .55 + .30 * np.exp(-(bx / .016) ** 2))[..., None])
    return c, a, l


def taille(h, w):
    """Intérieur d'une pierre : éclats plans, clairs et sombres (la couleur vient du modèle)."""
    x, y = grille(h, w)
    rg = np.random.default_rng(12)
    P = rg.random((22, 2))
    d = np.full((h, w), 9.0, np.float32)
    d2 = d.copy()
    k = np.zeros((h, w), int)
    for i, (a, b) in enumerate(P):
        dx, dy = np.abs(x - a), np.abs(y - b)
        q = np.minimum(dx, 1 - dx) * 1.0 + np.minimum(dy, 1 - dy) * 1.2
        d2 = np.where(q < d, d, np.minimum(d2, q))
        k = np.where(q < d, i, k)
        d = np.minimum(d, q)
    v = rg.uniform(.62, 1.0, 22)[k]
    ar = np.exp(-((d2 - d) / .012) ** 2)
    c = np.ones((h, w, 3), np.float32) * np.clip(v + ar * .35, 0, 1)[..., None]
    l = np.ones((h, w, 3), np.float32) * (ar * .22 + .05 * (v > .93))[..., None]
    return c, l


def main(dossier=None):
    a = Atlas().garde("gemme", "DECAL_A")
    h, w = a.taille("MAIN")
    m = marbre(h, w, rvb(22, 22, 28), rvb(196, 146, 66), 15, 1.15, .75, rvb(255, 222, 150))
    x, y = grille(h, w)
    m = m + (.045 * (.5 + .5 * np.cos(2 * np.pi * (x + y))) ** 4)[..., None]                       # poli : un reflet large et doux
    a.pose("MAIN", m)
    a.pose("MAIN2", laque(*a.taille("MAIN2"), rvb(22, 20, 34), 3, .16))
    a.pose("TRIM", laiton(*a.taille("TRIM"), 1, (244, 198, 104), .05))
    a.pose("ACCENT", godrons(*a.taille("ACCENT")))
    c, l = plaque(*a.taille("EMBLEM"))
    a.pose("EMBLEM", c, lueur=l)
    c, l = cadenas(*a.taille("LOCK"))
    a.pose("LOCK", c, lueur=l)
    c, al, l = cristal(*a.taille("DECAL_B"))
    a.pose("DECAL_B", c, al, l)
    a.pose("INTERIOR", velours(*a.taille("INTERIOR"), rvb(92, 30, 140), 5))
    c, l = taille(*a.taille("GEM"))
    a.pose("GEM", c, lueur=l)
    a.pose("DARK", laque(*a.taille("DARK"), rvb(18, 18, 24), 6, .04))
    a.pose("SPECIAL", laiton(*a.taille("SPECIAL"), 9, (214, 218, 226)))
    b = np.ones(a.taille("WHITE") + (3,), np.float32)
    a.pose("WHITE", b, lueur=b)
    a.ecrire("gemme", dossier)


if __name__ == "__main__":
    main()
