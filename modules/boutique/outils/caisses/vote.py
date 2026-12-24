"""Caisse de vote : bureau de vote (sol de marbre à filet bleu et or, table drapée de velours, urne de verre cerclée de laiton,
isoloir de chêne à rideau bleu roi). Écrit textures/crate/vote.png et vote_glow.png."""
from peinture import *

BLEU, NUIT, OR = rvb(34, 74, 190), rvb(20, 40, 112), rvb(238, 192, 98)


def sol(h, w):
    """La dalle occupe x et z de -5 à 21 : points 48 à 464 de la tuile de 512 (16 points par unité, décalage de 8)."""
    c = marbre(h, w, rvb(240, 241, 245), rvb(128, 138, 158), 11, 1.0, 1.0)
    y, x = (np.mgrid[0:h, 0:w] + .5) / D
    b = np.minimum(np.minimum(x - 48, 464 - x), np.minimum(y - 48, 464 - y))
    bleu = marbre(h, w, rvb(22, 46, 122), rvb(120, 150, 220), 21, .8, .8)
    bd = doux(17, 18, b) * doux(44, 43, b)
    c = mel(c, bleu, bd)
    lait = laiton(h, w, 5)
    for e in (17.5, 43.5):
        m = np.exp(-((b - e) / 1.7) ** 6)
        c = mel(c, relief(lait, m * 2.0, .8), m)
    return c


def jupe(h, w):
    """Devant de table : velours en plis, galon et franges d'or au bas."""
    c = drape(h, w, BLEU, 31, 13, .95, .25, rvb(120, 158, 250))
    x, y = grille(h, w)
    c = c * (1 - .55 * doux(.14, 0, y))[..., None]                              # ombre sous le plateau
    g = laiton(h, w, 6)
    ga = doux(.735, .745, y) * doux(.822, .812, y)
    tresse = np.sin(2 * np.pi * (x * 60 + np.where((y * 40) % 1 < .5, .25, -.25))) * ga
    c = c * (1 - .45 * doux(.70, .74, y) * doux(.76, .74, y))[..., None]
    c = mel(c, relief(g, tresse * 2.2, .9), ga)
    n = bruit(h, w, 2, 90, 7, 2)
    fr = doux(.818, .826, y) * 1.0
    fil = .5 + .5 * np.sin(2 * np.pi * x * 120 + n * 5)
    c = mel(c, g * (.92 + .42 * fil)[..., None] * (1.0 - .25 * doux(.84, .82, y))[..., None], fr)
    return c


def rideau(h, w):
    c = drape(h, w, BLEU, 41, 6, 1.0, .10, rvb(116, 156, 252))
    x, y = grille(h, w)
    c = c * (1 - .50 * doux(.10, 0, y) - .28 * doux(.80, 1, y))[..., None]
    ou = doux(.968, .972, y) * doux(.992, .988, y)
    return mel(c, laiton(h, w, 8) * (c.max(-1, keepdims=True) / c.max() * .6 + .5), ou)


def enseigne(h, w):
    """Peinte d'un seul tenant (512 x 128), puis rangée en deux moitiés."""
    c = laque(h, w, NUIT, 51, .12)
    x, y = grille(h, w)
    q = w / h
    b = np.minimum(np.minimum(x, 1 - x) * q, np.minimum(y, 1 - y))
    cadre = doux(.115, .105, b)
    c = pose_relief(c, cadre, laiton(h, w, 9), 3.2, .5, .25)
    c = c * (1 - .30 * doux(.21, .11, b) * (1 - cadre))[..., None]
    fi = np.exp(-((b - .175) / .010) ** 4)
    c = mel(c, OR, fi * .9)
    t = Dessin(h, w).texte("BUREAU  DE  VOTE", .5, .53, .36, .72, .05).m()
    et = Dessin(h, w).etoile(.085, .53, .11).etoile(.915, .53, .11).m()
    m = np.maximum(t, et)
    c = pose_relief(c, m, laiton(h, w, 10, (250, 212, 128)), 2.2, .7, .35)
    l = np.zeros((h, w, 3), np.float32) + rvb(150, 118, 60) * (m * .75)[..., None]
    return c, l


def verre(h, w):
    """Vitre : presque rien au milieu, chants clairs, deux reflets obliques."""
    x, y = grille(h, w)
    b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    r = x + y * .55
    ref = np.exp(-((r - .52) / .070) ** 2) * .34 + np.exp(-((r - .70) / .022) ** 2) * .30 + np.exp(-((r - 1.20) / .05) ** 2) * .16
    a = .055 + ref * (.55 + .45 * (1 - y)) + .30 * np.exp(-(b / .018) ** 2)
    return np.ones((h, w, 3), np.float32) * rvb(226, 240, 255), a


def cadenas(h, w):
    c = laque(h, w, rvb(26, 58, 160), 61, .10)
    x, y = grille(h, w)
    r = np.hypot(x - .5, y - .5)
    c = c * (1.18 - .75 * r)[..., None]
    an = doux(.455, .447, r) * doux(.395, .403, r)
    c = pose_relief(c, an, laiton(h, w, 12), 3, .5, .3)
    v = Dessin(h, w).ligne([(.30, .50), (.44, .64), (.72, .34)], .085).m()
    c = pose_relief(c, v, rvb(255, 226, 150), 3, .5, .3)
    return c, (np.zeros((h, w, 3), np.float32) + rvb(120, 96, 52)) * np.maximum(v, an * .5)[..., None]


def enveloppe(h, w):
    c = np.ones((h, w, 3), np.float32) * rvb(248, 248, 244)
    x, y = grille(h, w)
    c = c * (1 - .06 * bruit(h, w, 6, 6, 71, 3))[..., None]
    vol = Dessin(h, w).poly([(0, 0), (1, 0), (.5, .60)]).m()                    # rabat
    c = c * (1 - .22 * np.clip(np.roll(flou(vol, 5), 5, 0) * (1 - vol) * 1.8, 0, 1))[..., None]
    c = c * (1 + .03 * vol)[..., None]
    b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    c = c * (1 - .20 * doux(.03, .0, b))[..., None]
    s = Dessin(h, w).rond(.5, .58, .12).m()
    return pose_relief(c, s, rvb(206, 26, 34), 4, .5, .35)


def main(dossier=None):
    a = Atlas().garde("vote", "DECAL_B")
    a.pose("MAIN", sol(*a.taille("MAIN")))
    a.pose((512, 0, 512, 192), jupe(192 * D, 512 * D))
    a.pose((512, 192, 320, 320), rideau(320 * D, 320 * D))
    a.pose((832, 192, 192, 320), velours(320 * D, 192 * D, rvb(34, 74, 182), 33))
    a.pose("TRIM", laiton(*a.taille("TRIM"), 1))
    a.pose("ACCENT", laque(*a.taille("ACCENT"), rvb(26, 54, 146), 2, .10))
    c, l = enseigne(128 * D, 512 * D)
    a.pose((512, 512, 256, 128), c[:, :256 * D], lueur=l[:, :256 * D])
    a.pose((512, 640, 256, 128), c[:, 256 * D:], lueur=l[:, 256 * D:])
    c, l = cadenas(*a.taille("LOCK"))
    a.pose("LOCK", c, lueur=l)
    c, al = verre(*a.taille("DECAL_A"))
    a.pose("DECAL_A", c, al)
    a.pose("INTERIOR", photo("Wood060", *a.taille("INTERIOR"), rvb(176, 116, 62), .9, .9, tourne=True))
    a.pose("GEM", enveloppe(*a.taille("GEM")))
    a.pose("DARK", laque(*a.taille("DARK"), rvb(30, 31, 38), 3, .06))
    a.pose("SPECIAL", laiton(*a.taille("SPECIAL"), 4))
    b = np.ones(a.taille("WHITE") + (3,), np.float32)
    a.pose("WHITE", b, lueur=b)
    a.ecrire("vote", dossier)


if __name__ == "__main__":
    main()
