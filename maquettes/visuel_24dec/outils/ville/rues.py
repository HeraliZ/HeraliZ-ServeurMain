"""Rues : bitume (laines noire et verte), chapes et bétons usés (laine grise, briques fissurées), dalles de trottoir (pierre lisse).

Chaque bloc garde ses usages : les laines noire et verte sont surtout des routes, un peu des pans de mur noircis ; la pierre lisse est le
trottoir, mais aussi les encadrements de fenêtres et les corniches."""
import numpy as np
import scipy.ndimage as nd

from atelier import (K, appareil, champ, creux, degrade, eclat, fenetre, grain, lisse, melange, net, ombre, photo, rampe, reduire, regler, tons)

N = 32
G = N * K
HERBE = ((98, 118, 56), (122, 138, 66), (80, 102, 48), (148, 150, 82))


def fissure(r, n, depart, cap, long, larg=1.6, remous=0.55, branches=1):
    """Trait de fissure (0..1) sur une grande image qui se raccorde ; s'amincit aux bouts."""
    t = np.zeros((n, n))
    y, x = depart
    a, pas = cap, max(1, int(long / 2))
    pts = []
    for i in range(pas):
        a += r.normal(0, remous * 0.35)
        y, x = y + 2 * np.sin(a), x + 2 * np.cos(a)
        w = larg * (0.35 + 0.65 * np.sin(np.pi * min(1, (i + 1) / pas))) * r.uniform(0.7, 1.25)
        pts.append((y, x, w, a))
    for y, x, w, _ in pts:
        i, j = np.arange(int(y) - 5, int(y) + 6), np.arange(int(x) - 5, int(x) + 6)
        d = np.hypot(i[:, None] + 0.5 - y, j[None, :] + 0.5 - x)
        q = np.ix_(i % n, j % n)
        t[q] = np.maximum(t[q], np.clip(w + 0.5 - d, 0, 1))
    for _ in range(branches):
        y, x, w, a = pts[int(r.uniform(0.25, 0.75) * len(pts))]
        t = np.maximum(t, fissure(r, n, (y, x), a + r.choice((-1, 1)) * r.uniform(0.6, 1.2), long * r.uniform(0.25, 0.45), larg * 0.8, remous, 0))
    return t


def brins(r, img, masque, nb, taille=(9, 18), tons_herbe=HERBE):
    """Brins d'herbe vus de dessus, seulement là où masque est fort (fissures, joints)."""
    n = img.shape[0]
    ys, xs = np.nonzero(masque > 0.5)
    if not len(ys):
        return img
    out = img.copy()
    for _ in range(nb):
        k = r.integers(len(ys))
        y, x, a = ys[k], xs[k], r.uniform(0, 2 * np.pi)
        L, c = r.uniform(*taille), np.array(tons_herbe[r.integers(len(tons_herbe))], float) * r.uniform(0.9, 1.12)
        for s in np.linspace(0, 1, int(L)):
            i, j = int(y + s * L * np.sin(a)), int(x + s * L * np.cos(a))
            w = max(2, int(round(5.0 * (1 - 0.6 * s))))
            q = np.ix_(np.arange(i - w // 2, i - w // 2 + w) % n, np.arange(j - w // 2, j - w // 2 + w) % n)
            out[q] = c * (0.80 + 0.34 * s)
    return out


# ------------------------------------------------------------------------------------------------ bitume
def bitume(g, couleur, force=1.0, traits=0, herbe=0):
    """Enrobé vu de dessus : gravillons fins (photo), légères nappes usées qui s'effacent au bord du bloc."""
    r = np.random.default_rng(g)
    v = 0.55 * grain("Asphalt031", G, 0.36, (r.random(), r.random()), rayon=12) + 0.95 * champ(r, G, 2.6)
    v = v + 0.34 * champ(r, G, 20) * fenetre(G, 70)
    img = rampe(v * force, degrade(couleur, 0.090, 0.005))
    p = champ(r, G, 3.0)                                                 # quelques gravillons clairs, chauds
    img = melange(img, np.array([146, 138, 124.0]) * np.ones_like(img), 0.55 * lisse(2.15, 2.6, p))
    if traits:
        t = np.zeros((G, G))
        for i in range(traits):
            t = np.maximum(t, fissure(r, G, (r.uniform(60, 190), r.uniform(20, 70)), r.uniform(-0.7, 0.7), r.uniform(170, 240), 3.0))
        img = eclat(img, 1 - 0.55 * t)
        img = eclat(img, 1 + 0.18 * np.clip(np.roll(t, (4, 4), (0, 1)) - t, 0, 1))
        if herbe:
            img = brins(r, img, t, herbe)
    return tons(net(regler(reduire(img, N), couleur), 0.25), 24)


def bitumes(lot):
    b = (89, 94, 98)                                                     # bleu-gris
    lot.bloc("black_wool", [(6, bitume(1, b)), (5, bitume(2, b)), (1, bitume(3, b, traits=1, herbe=20)), (1, bitume(4, b, traits=2))], tours=True)
    c = (103, 106, 107)                                                  # usé, un peu plus clair
    lot.bloc("green_wool", [(5, bitume(5, c, 1.1)), (4, bitume(6, c, 1.1)), (1, bitume(7, c, 1.1, traits=2)), (1, bitume(8, c, 1.1, traits=2, herbe=30))], tours=True)


# ------------------------------------------------------------------------------------------------ chapes et bétons
def chape(g, couleur, matiere, part, ecart=0.10, froid=0.010, traits=0, herbe=0, mousse=0.0, nb=24, photo_=0.6):
    """Béton coulé : photo aplatie, taches douces, fissures, un peu de mousse."""
    r = np.random.default_rng(g)
    v = photo_ * grain(matiere, G, part, (r.random(), r.random()), rayon=22) + 0.40 * champ(r, G, 4.0)
    v = v + 0.55 * champ(r, G, 20) * fenetre(G, 60)
    img = rampe(v, degrade(couleur, ecart, froid))
    t = np.zeros((G, G))
    for _ in range(traits):
        t = np.maximum(t, fissure(r, G, (r.uniform(50, 200), r.uniform(20, 70)), r.uniform(-0.8, 0.8), r.uniform(150, 230), 2.8, branches=2))
    img = eclat(eclat(img, 1 - 0.46 * t), 1 + 0.15 * np.clip(np.roll(t, (4, 4), (0, 1)) - t, 0, 1))
    if mousse:
        m = lisse(0.5, 1.4, champ(r, G, 12) + 5 * nd.gaussian_filter(t, 8, mode="wrap") - 0.35) * fenetre(G, 26) * mousse
        img = melange(img, rampe(champ(r, G, 3.5), degrade((112, 124, 66), 0.12, 0.01)), m)
    if herbe:
        img = brins(r, img, t, herbe)
    return tons(net(regler(reduire(img, N), couleur), 0.3), nb)


def chapes(lot):
    a = (152, 146, 133)
    lot.bloc("gray_wool", [(5, chape(11, a, "Concrete048", 0.5, 0.070)), (5, chape(12, a, "Concrete048", 0.5, 0.070)), (1, chape(13, a, "Concrete048", 0.5, 0.070, traits=1))],
             tours=True)
    f = (140, 137, 128)
    lot.bloc("cracked_stone_bricks", [(3, chape(21, f, "Concrete035", 0.6, traits=2)), (3, chape(22, f, "Concrete035", 0.6, traits=1)),
                                      (2, chape(23, f, "Concrete035", 0.6, traits=2, herbe=16, mousse=0.7))], tours=True)


# ------------------------------------------------------------------------------------------------ dalles de trottoir
def dalle(g, couleur, moities=False, coin=0, mousse=0.0):
    """Une dalle d'un mètre (ou deux moitiés superposées pour le bord des demi-dalles) : joint fin, arêtes adoucies, grain de pierre."""
    r = np.random.default_rng(g)
    num, d, u, v, _ = appareil(G, 2 if moities else 1, 1, 0.0, joint=9, arrondi=10)
    w = 0.55 * grain("Concrete048", G, 0.5, (r.random(), r.random()), rayon=18) + 0.45 * champ(r, G, 3.6) + 0.55 * champ(r, G, 26)
    img = rampe(w, degrade(couleur, 0.075, 0.010))
    h = 11 * lisse(0, 15, d)
    pores = lisse(1.7, 2.3, champ(r, G, 3.0)) * lisse(8, 16, d)
    img = eclat(img, ombre(h, 0.62, 1.4) * (1 - 0.16 * pores) * creux(h, 8, 0.12))
    img = melange(img, np.array([104, 96, 80.0]) * np.ones_like(img), lisse(2.0, -3.0, d) * 0.85)   # joint : sable et terre
    if coin:                                                             # éclat de pierre dans un angle, fissure qui en part
        y, x = np.mgrid[0:G, 0:G] + 0.5
        cx, cy = ((0, 0), (G, 0), (G, G), (0, G))[coin % 4]
        e = np.hypot(x - cx, y - cy) + 9 * champ(r, G, 8)
        img = melange(img, rampe(champ(r, G, 4), degrade((128, 118, 100), 0.09)), lisse(74, 66, e))
        img = eclat(img, 1 - 0.30 * np.exp(-((e - 70) / 4) ** 2))
        t = fissure(r, G, (cy + (46 if cy == 0 else -46), cx + (46 if cx == 0 else -46)), np.arctan2(128 - cy, 128 - cx) + 0.2, 160, 2.6, branches=1)
        img = eclat(img, 1 - 0.40 * t * lisse(0, 12, d))
    if mousse:
        m = lisse(14, 1, d + 8 * champ(r, G, 9)) * lisse(-0.1, 0.9, champ(r, G, 20)) * mousse
        img = melange(img, rampe(champ(r, G, 3.5), degrade((116, 128, 66), 0.12, 0.01)), m)
    return tons(net(regler(reduire(img, N), couleur), 0.3), 26)


def trottoirs(lot):
    lot.bloc("smooth_stone", [(5, dalle(31, (168, 158, 138))), (4, dalle(32, (163, 155, 138))), (3, dalle(33, (172, 161, 137))), (1, dalle(34, (165, 155, 135), coin=2)),
                              (2, dalle(35, (162, 156, 130), mousse=0.9))])
    lot.image("minecraft/textures/block/smooth_stone_slab_side", dalle(36, (166, 156, 136), moities=True))


def peinture(g, couleur, usure=1.0):
    """Peinture routière (bande de passage piéton, ligne) : épaisse, craquelée, le bitume revient par endroits."""
    r = np.random.default_rng(g)
    fond = rampe(0.55 * grain("Asphalt031", G, 0.36, (r.random(), r.random()), rayon=12) + 0.9 * champ(r, G, 2.6), degrade((128, 126, 118), 0.07, 0.006))
    p = rampe(0.7 * champ(r, G, 3) + 0.6 * champ(r, G, 14) * fenetre(G, 50), degrade(couleur, 0.045, 0.006))
    f = champ(r, G, 7) + 0.75 * champ(r, G, 2.4) + 0.5 * champ(r, G, 20) * fenetre(G, 40)
    k = lisse(-0.25, 0.25, f / f.std() + 1.75 / usure)
    t = np.zeros((G, G))
    for _ in range(2):
        t = np.maximum(t, fissure(r, G, (r.uniform(40, 210), r.uniform(10, 60)), r.uniform(-0.8, 0.8), r.uniform(170, 240), 2.2, branches=2))
    img = melange(fond, eclat(p, 1 - 0.34 * t), k)
    img = eclat(img, 1 - 0.16 * np.clip(np.roll(k, (4, 4), (0, 1)) - k, 0, 1))
    return tons(net(reduire(img, N), 0.3), 26)


def marquages(lot):
    H = "heraliz_decors"
    b, j = (226, 222, 210), (214, 168, 62)
    lot.bloc("marquage_blanc", [(3, peinture(51, b)), (3, peinture(52, b)), (1, peinture(53, b, 1.35))], tours=True, espace=H)
    lot.bloc("marquage_jaune", [(1, peinture(55, j)), (1, peinture(56, j, 1.2))], tours=True, espace=H)


def dessiner(lot):
    marquages(lot)
    bitumes(lot)
    chapes(lot)
    trottoirs(lot)
