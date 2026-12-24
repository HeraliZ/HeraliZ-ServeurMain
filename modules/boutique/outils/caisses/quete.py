"""Caisse de Quêtes : grand livre relié de cuir bordeaux doré aux petits fers, laiton poli, boussole d'ivoire, lutrin de noyer tourné.
Écrit textures/crate/quete.png et quete_glow.png."""
from peinture import *

OR = (240, 190, 92)


def cuir(h, w, g, teinte=(136, 34, 28)):
    n, f, r = bruit(h, w, 4, 4, g, 4), bruit(h, w, 46, 46, g + 1, 3), bruit(h, w, 12, 12, g + 2, 3)
    c = np.ones((h, w, 3), np.float32) * rvb(*teinte) * (1 + (n - .5) * .22)[..., None]
    H = -doux(.58, .40, f) * 2.4 + r * 1.5
    return relief(c, flou(H, .8), .8, brille=.05)


def plat(h, w):
    """Plat de couverture (22 x 16 px) : filets, écoinçons et rosace dorés."""
    x, y = grille(h, w)
    X, Y = (x - .5) * 22, (y - .5) * 16
    c = cuir(h, w, 3)
    b = np.minimum(11 - np.abs(X), 8 - np.abs(Y))
    c = c * (1 - .38 * doux(1.6, 0, b))[..., None]
    def fil(d, e):
        return doux(e, e - .05, np.abs(d))
    ax, ay = np.abs(X), np.abs(Y)
    coin = np.hypot(ax - 9.9, ay - 6.9)
    q = np.minimum(np.minimum(9.9 - ax, 6.9 - ay), coin - 2.1)                      # cadre aux angles rentrants
    m = np.maximum.reduce([fil(b - .62, .09), fil(q, .10), fil(q - .42, .055)])
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    m = np.maximum.reduce([m, fil(r - 5.55, .10), fil(r - 5.95, .05)])
    for k in range(16):                                                             # rayons de la rosace
        t = k * np.pi / 8
        u, v = X * np.cos(t) + Y * np.sin(t), -X * np.sin(t) + Y * np.cos(t)
        l = 1.75 if k % 4 == 0 else (1.15 if k % 2 == 0 else .62)
        m = np.maximum(m, doux(.03, -.03, np.abs(v) - .34 * (1 - np.clip((u - 6.0) / l, 0, 1)) + 9 * ((u < 6.0) | (u > 6.0 + l))) * (ay < 6.9))
    for sx in (-1, 1):                                                              # fers des côtés : palmettes
        for i in range(7):
            t = (i - 3) * .36
            u = (X * sx - 8.75) * np.cos(t) + Y * np.sin(t)
            v = -(X * sx - 8.75) * np.sin(t) + Y * np.cos(t)
            m = np.maximum(m, doux(.05, -.02, np.hypot((u + .75) / .62, v / .16) - 1))
    m = np.maximum(m, doux(.05, -.03, np.minimum(np.hypot(ax - 8.75, ay) - .20, coin - 1.05)) * ((coin < 1.05) | (np.hypot(ax - 8.75, ay) < .3)) * 1.0)
    m = np.maximum(m, fil(coin - 1.35, .05) * (ax < 9.9) * (ay < 6.9))
    c = c * (1 - .45 * np.clip(flou(m, 4) * 2.2, 0, 1) * (1 - m))[..., None]
    c = mel(c, relief(laiton(h, w, 5, OR), -flou(m, 1.2) * 3, .9, brille=.25), m)
    return c, rvb(120, 86, 34) * (m * .22)[..., None]


def noyer(h, w):
    """Noyer verni : fil du bois en cercles autour du socle, brun chaud, satiné."""
    c = photo("Wood049", h, w, rvb(112, 66, 38), .94, .75)
    n = bruit(h, w, 60, 2, 21, 3)
    return c * (1 + (n - .5) * .16)[..., None]


def boussole(h, w):
    x, y = grille(h, w)
    X, Y = (x - .5) * 2, (y - .5) * 2
    r, a = np.hypot(X, Y), np.arctan2(Y, X)
    c = np.ones((h, w, 3), np.float32) * rvb(244, 232, 200) * (1.05 - .30 * r ** 2 - .05 * bruit(h, w, 5, 5, 31, 4))[..., None]
    lait = laiton(h, w, 9, OR)
    c = pose_relief(c, doux(.86, .88, r), lait, 3, .5, .3)
    gr = doux(.022, .010, np.abs(((a / (2 * np.pi) * 32) % 1) - .5) * 2 * np.pi * r / 32) * 0
    pas = np.abs(((a / (2 * np.pi) * 32 + .5) % 1) - .5) * 2 * np.pi * r / 32
    gr = doux(.012, .006, pas) * doux(.70, .705, r) * doux(.81, .805, r)
    gr = np.maximum(gr, np.maximum(doux(.008, .003, np.abs(r - .70)), doux(.008, .003, np.abs(r - .815))))
    c = mel(c, rvb(70, 42, 24), gr)
    l = np.zeros((h, w, 3), np.float32)
    for k in range(8):                                                              # rose des vents à deux tons
        t = k * np.pi / 4 - np.pi / 2
        lo, la = (.78, .150) if k % 2 == 0 else (.50, .105)
        u, v = X * np.cos(t) + Y * np.sin(t), -X * np.sin(t) + Y * np.cos(t)
        e = la * np.clip(np.minimum(u / (la * 1.2), (lo - u) / (lo - la * 1.2)), 0, 1)
        d = np.abs(v) - e
        m = doux(.006, -.006, d) * (u > 0) * (u < lo)
        col = rvb(158, 26, 24) if k == 0 else (rvb(28, 52, 96) if k % 2 == 0 else rvb(176, 128, 52))
        c = mel(c, np.where((v > 0)[..., None], col * 1.35, col * .72), m)
        l = l + col * (m * .25)[..., None]
    c = pose_relief(c, doux(.085, .078, r), lait, 2.5, .5, .4)
    return c, doux(1.0, .99, r), l


def ecusson(h, w):
    x, y = grille(h, w)
    c = laiton(h, w, 11, OR) * (1.10 - .34 * y + .26 * np.exp(-((x + .55 * y - .42) / .13) ** 2))[..., None]    # reflet oblique
    b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    c = relief(c, doux(.0, .05, b) * 6, .9)
    s = Dessin(h, w).poly([(.30, .05), (.70, .05), (.70, .34), (.62, .42), (.5, .47), (.38, .42), (.30, .34)]).m()
    c = pose_relief(c, s, rvb(120, 26, 24), -2.5, .3, .1)
    e = Dessin(h, w).poly([(.455, .085), (.545, .085), (.526, .235), (.474, .235)]).rond(.5, .290, .034).m()
    return pose_relief(c, e, rvb(255, 214, 90), 3, .5, .4), rvb(255, 190, 70) * (e * .8)[..., None]


def tranche(h, w):
    """Tranche des pages : feuillets fins, crème, un peu plus sombres par endroits."""
    f, n = bruit(h, w, 150, 2, 41, 2), bruit(h, w, 6, 3, 42, 3)
    return np.ones((h, w, 3), np.float32) * rvb(240, 228, 196) * (.86 + .28 * f + (n - .5) * .12)[..., None]


def main(dossier=None):
    a = Atlas().garde("quete", "DECAL_B", "INTERIOR")
    carte = a.gardees[0][1]                                                       # carte du rouleau : la mer à la place de notre nom
    carte.paste(carte.crop((122, 14, 212, 32)), (30, 17))
    a.pose("MAIN", noyer(*a.taille("MAIN")))
    c, l = plat(372 * D, 512 * D)
    a.pose((512, 0, 512, 372), c, lueur=l)
    a.pose((512, 372, 140, 140), cuir(140 * D, 140 * D, 13))
    a.pose("TRIM", laiton(*a.taille("TRIM"), 1, OR))
    a.pose("ACCENT", laiton(*a.taille("ACCENT"), 7, OR))
    c, m, l = boussole(*a.taille("EMBLEM"))
    a.pose("EMBLEM", c, m, l)
    c, l = ecusson(*a.taille("LOCK"))
    a.pose("LOCK", c, lueur=l)
    a.pose("DECAL_A", tranche(*a.taille("DECAL_A")))
    h, w = a.taille("GEM")
    n = bruit(h, w, 3, 3, 51, 4)
    c = mel(np.ones((h, w, 3), np.float32) * rvb(196, 84, 8), rvb(255, 190, 60), doux(.35, .70, n))
    a.pose("GEM", c, lueur=c * .35)
    a.pose("DARK", cuir(*a.taille("DARK"), 15, (74, 44, 30)))
    a.pose("SPECIAL", velours(*a.taille("SPECIAL"), rvb(196, 20, 34), 16))
    b = np.ones(a.taille("WHITE") + (3,), np.float32)
    a.pose("WHITE", b, lueur=b)
    a.ecrire("quete", dossier)


if __name__ == "__main__":
    main()
