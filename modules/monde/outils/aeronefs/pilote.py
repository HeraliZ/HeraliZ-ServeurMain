"""Pilote en blocs, aux proportions d'un joueur de Minecraft (tête 8 x 8 x 8, corps 8 x 12 x 4, bras et jambes 4 x 12 x 4), assis aux commandes : règle du
propriétaire, tout personnage visible reste dans le style du jeu. Une quarantaine de faces avec le siège, peinture au pixel de la peau."""
import numpy as np

import matieres as M
from maille import rot

E = 0.75 * 0.9375 / 16                               # taille d'un pixel de peau : le joueur, un peu réduit pour tenir sous la verrière
OLIVE, OMBRE, CASQUE, JAUNE, VISIERE, MASQUE, SANGLE, GANT = (M.coul(c) for c in ("#5c6540", "#48502f", "#6d7748", "#c79a34", "#1f2d3a", "#3a3d40", "#2f3f63", "#2d2723"))


def pilote(m, z, y, x=0.0, partie="body", siege=True, taille=1.0):
    """``(x, y, z)`` : centre de la tête. Nez de l'appareil vers -z."""
    T, e = np.array([x, y, z]), E * taille

    def bloc(mat, c, d, R=None, faces="XxYyzZ", **q):
        R = np.eye(3) if R is None else R
        o = T + np.asarray(c) * e
        m.boite(partie, o, np.asarray(d) * e / 2, mat, R=R, faces=faces, boite=(o, np.asarray(d, float), R, e), loin=False, densite=2.0 / taille, tol=9.0, **q)
    bloc("pil_tete", (0, 0, 0), (8, 8, 8))
    bloc("pil_corps", (0, -10, 1), (8, 12, 4), faces="XxYzZ")
    for s in (1, -1):
        bloc("pil_bras", (6 * s, -8.6, -2.6), (4, 11, 4), rot("x", 52) @ rot("z", 5 * s))
        bloc("pil_jambe", (2.1 * s, -15.2, -5.0), (4, 12, 4), rot("x", 84), faces="XxYzZy")
    if siege:
        k = dict(loin=False, tol=9.0)
        m.boite(partie, T + np.array([0, -0.36, 0.175]) * taille, np.array([0.215, 0.40, 0.035]) * taille, "siege", densite=1.0 / taille, faces="XxYz", **k)
        m.boite(partie, T + np.array([0, 0.02, 0.225]) * taille, np.array([0.12, 0.10, 0.030]) * taille, "siege", densite=0.9 / taille, faces="XxYz", **k)
        m.boite(partie, T + np.array([0, -0.80, -0.04]) * taille, np.array([0.205, 0.05, 0.22]) * taille, "siege", densite=0.8 / taille, faces="XxYz", **k)


def _pixels(c):
    """Pixel de la peau sous chaque point (gauche-droite, haut, arrière), et la face regardée."""
    o, d, R, e = c.p["boite"]
    q = (c.P - o) @ R / e + d / 2
    n = c.N @ R
    return [np.clip(np.floor(q[..., i] - n[..., i] * 0.01), 0, d[i] - 1) for i in range(3)], n


def _fin(c, rgb, i, g=0.0, br=0.12):
    t = np.sin(i[0] * 12.99 + i[1] * 78.23 + i[2] * 37.7 + g) * 43758.5
    return M.ombre(c, rgb * (0.92 + 0.16 * (t - np.floor(t)))[..., None], 0.7, 0.45, 0.10), np.full(c.x.shape, br)


def tete(c):
    """Casque olive à bande jaune, visière sombre, masque à oxygène, écouteurs."""
    (x, y, z), n = _pixels(c)
    rgb = np.broadcast_to(CASQUE, c.P.shape).copy()
    rgb[(x >= 3) & (x <= 4) & (y >= 6)] = JAUNE
    av, lat = n[..., 2] < -0.5, np.abs(n[..., 0]) > 0.5
    rgb[av & (y >= 3) & (y <= 5)] = VISIERE
    rgb[av & (y == 5) & (x >= 1) & (x <= 2)] = VISIERE * 2.6
    rgb[av & (y <= 2)] = MASQUE
    rgb[av & (y == 1) & (x >= 3) & (x <= 4)] = MASQUE * 1.8
    rgb[lat & (z <= 1) & (y >= 3) & (y <= 5)] = VISIERE
    rgb[lat & (z >= 3) & (z <= 5) & (y >= 2) & (y <= 4)] = MASQUE
    rgb[lat & (z == 4) & (y == 3)] = MASQUE * 1.8
    rgb[(y == 0) & ~av] = OMBRE
    a, br = _fin(c, rgb, (x, y, z), 1.0, 0.25)
    return a, np.where(av & (y >= 3) & (y <= 5), 0.75, br)


def corps(c):
    """Combinaison, gilet plus sombre, harnais et boucle."""
    (x, y, z), n = _pixels(c)
    rgb = np.broadcast_to(OLIVE, c.P.shape).copy()
    rgb[(y >= 3) & (y <= 10) & (x >= 1) & (x <= 6)] = OMBRE
    rgb[((x == 2) | (x == 5)) & (y >= 4)] = SANGLE
    rgb[y == 3] = SANGLE
    rgb[(y == 3) & (x >= 3) & (x <= 4)] = JAUNE
    rgb[(y >= 5) & (y <= 6) & ((x == 1) | (x == 6))] = OLIVE * 1.15
    return _fin(c, rgb, (x, y, z), 2.0)


def bras(c):
    (x, y, z), n = _pixels(c)
    rgb = np.broadcast_to(OLIVE, c.P.shape).copy()
    rgb[y <= 1] = GANT
    rgb[y == 2] = OMBRE
    rgb[(y >= 8) & (y <= 9) & (x >= 1) & (x <= 2)] = JAUNE * 0.9
    return _fin(c, rgb, (x, y, z), 3.0)


def jambe(c):
    (x, y, z), n = _pixels(c)
    rgb = np.broadcast_to(OLIVE, c.P.shape).copy()
    rgb[y <= 2] = GANT
    rgb[(y >= 6) & (y <= 8) & (x >= 1) & (x <= 2)] = OMBRE
    return _fin(c, rgb, (x, y, z), 4.0)


MATIERES = {"pil_tete": tete, "pil_corps": corps, "pil_bras": bras, "pil_jambe": jambe}
