"""Rues : bitume (laines noire et verte), chapes et bétons usés (laine grise, briques fissurées), dalles de trottoir (pierre lisse).

Chaque bloc garde ses usages : les laines noire et verte sont surtout des routes, un peu des pans de mur noircis ; la pierre lisse est le
trottoir, mais aussi les encadrements de fenêtres et les corniches."""
import numpy as np
import scipy.ndimage as nd

from atelier import (K, appareil, champ, creux, eclat, fenetre, grain, lisse, melange, net, ombre, photo, reduire, regler, tons, variante)

N = 32
G = N * K


def fissure(r, n, depart, cap, long, larg=1.6, remous=0.55, branches=1):
    """Trait de fissure (0..1) sur une grande image qui se raccorde ; s'amincit aux bouts."""
    t = np.zeros((n, n))
    y, x = depart
    a, pas = cap, max(1, int(long / 2))
    pts = []
    for i in range(pas):
        a += r.normal(0, remous * 0.35)
        a += 0.10 * np.sin(i * 0.23)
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


def brins(r, img, masque, nb, tons_herbe=((92, 112, 52), (118, 134, 64), (74, 96, 46), (142, 146, 78)), taille=(9, 18)):
    """Touffes d'herbe vues de dessus, seulement là où masque est fort (fissures, joints)."""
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
            w = max(1, int(round(3.2 * (1 - 0.7 * s))))
            q = np.ix_(np.arange(i - w // 2, i - w // 2 + w) % n, np.arange(j - w // 2, j - w // 2 + w) % n)
            out[q] = c * (0.82 + 0.3 * s)
    return out


# ------------------------------------------------------------------------------------------------ bitume
def bitume(g, couleur, clair=0.0, traits=0, herbe=0, contraste=0.028):
    """Enrobé vu de dessus : gravillons fins (photo), légères nappes usées qui s'effacent au bord du bloc."""
    r = np.random.default_rng(g)
    grav = grain("Asphalt031", G, 0.36, (r.random(), r.random()), rayon=14)
    gros = grain("Gravel022", G, 0.42, (r.random(), r.random()), rayon=20)
    v = 0.62 * grav + 0.38 * gros
    img = np.full((G, G, 3), 128.0)
    img = eclat(img, np.exp(0.17 * v))
    img[..., 0] += 5.5 * champ(r, G, 5)                                   # gravillons un peu chauds ou froids
    img[..., 2] -= 5.0 * champ(r, G, 6)
    nappe = champ(r, G, 26) * fenetre(G, 60)
    img = eclat(img, 1 + 0.055 * nappe + clair * lisse(0.6, 1.6, nappe))
    if traits:
        t = np.zeros((G, G))
        for _ in range(traits):
            t = np.maximum(t, fissure(r, G, (r.uniform(50, 200), r.uniform(20, 90)), r.uniform(-0.9, 0.9), r.uniform(150, 230), 2.4))
        img = eclat(img, 1 - 0.50 * t)
        img = eclat(img, 1 + 0.16 * np.clip(np.roll(t, (3, 3), (0, 1)) - t, 0, 1))
        if herbe:
            img = brins(r, img, t, herbe)
    return tons(net(regler(reduire(img, N), couleur, contraste if not traits else None), 0.35), 26)


def bitumes(lot):
    b = (83, 88, 95)                                                     # bleu-gris clair : route neuve par endroits
    lot.bloc("black_wool", [(4, bitume(1, b)), (4, bitume(2, (84, 88, 93))), (1, bitume(3, b, traits=2, herbe=26))], tours=True)
    c = (99, 100, 101)                                                   # usé, plus clair, un peu plus chaud
    lot.bloc("green_wool", [(4, bitume(5, c, 0.05)), (3, bitume(6, (97, 99, 102), 0.05)), (1, bitume(7, c, traits=2)), (1, bitume(8, c, traits=2, herbe=34))],
             tours=True)


# ------------------------------------------------------------------------------------------------ chapes et bétons
def chape(g, couleur, matiere, part, taches=0.05, traits=0, herbe=0, mousse=0.0, contraste=0.030, nb=30):
    r = np.random.default_rng(g)
    p = photo(matiere, G, part, (r.random(), r.random()))
    c = champ(977, G, 9) * 0.35 + champ(978, G, 26) * 0.5                  # même bord pour toutes les variantes
    v = variante(c, champ(r, G, 10) * 0.45 + champ(r, G, 30) * 0.8, G, 70)
    img = eclat(p, 1 + taches * v)
    img[..., 0] += 6 * variante(c, champ(r, G, 34), G, 70)
    img[..., 2] -= 6 * variante(c, champ(r, G, 34), G, 70)
    t = np.zeros((G, G))
    for _ in range(traits):
        t = np.maximum(t, fissure(r, G, (r.uniform(40, 210), r.uniform(20, 80)), r.uniform(-0.8, 0.8), r.uniform(140, 230), 2.2, branches=2))
    img = eclat(eclat(img, 1 - 0.42 * t), 1 + 0.12 * np.clip(np.roll(t, (3, 3), (0, 1)) - t, 0, 1))
    if mousse:
        m = lisse(0.35, 1.3, champ(r, G, 13) + 1.6 * nd.gaussian_filter(t, 9, mode="wrap") * 4 - 0.4) * fenetre(G, 26) * mousse
        img = melange(img, photo("Moss002", G, 0.5, (r.random(), 0.3)) * 1.05, m)
    if herbe:
        img = brins(r, img, t, herbe)
    return tons(net(regler(reduire(img, N), couleur, None if (traits or mousse) else contraste), 0.4), nb)


def chapes(lot):
    a = (152, 143, 128)
    lot.bloc("gray_wool", [(4, chape(11, a, "Concrete036", 0.5)), (4, chape(12, (150, 143, 131), "Concrete036", 0.5)), (1, chape(13, a, "Concrete036", 0.5, traits=1))],
             tours=True)
    f = (138, 135, 126)
    lot.bloc("cracked_stone_bricks", [(3, chape(21, f, "Concrete035", 0.6, traits=2)), (3, chape(22, f, "Concrete035", 0.6, traits=1)),
                                      (2, chape(23, f, "Concrete035", 0.6, traits=2, herbe=18, mousse=0.55))], tours=True)


# ------------------------------------------------------------------------------------------------ dalles de trottoir
def dalle(g, couleur, moities=False, coin=0, mousse=0.0, ton=1.0):
    """Une dalle d'un mètre (ou deux moitiés superposées pour le bord des demi-dalles) : joint fin, arêtes adoucies, grain de pierre."""
    r = np.random.default_rng(g)
    num, d, u, v, _ = appareil(G, 2 if moities else 1, 1, 0.0, joint=9, arrondi=9)
    p = photo("Concrete048", G, 0.5, (r.random(), r.random()))
    img = eclat(p, 1 + 0.05 * champ(r, G, 5) + 0.035 * champ(r, G, 24))
    img[..., 0] += 5 * champ(r, G, 30)
    img[..., 2] -= 4 * champ(r, G, 36)
    h = 10 * lisse(0, 13, d) + 0.9 * champ(r, G, 2.2)
    f = ombre(h, 0.55, 1.2)
    pores = lisse(1.55, 2.2, champ(r, G, 2.6))
    img = eclat(img, f * (1 - 0.18 * pores) * creux(h, 7, 0.16) * ton)
    img = melange(img, np.array([96, 90, 76.0]) * np.ones_like(img), lisse(1.5, -3.5, d) * 0.80)   # joint : sable et terre
    if coin:                                                             # éclat de pierre dans un angle
        y, x = np.mgrid[0:G, 0:G] + 0.5
        cx, cy = ((0, 0), (G, 0), (G, G), (0, G))[coin % 4]
        e = np.hypot(x - cx, y - cy) + 9 * champ(r, G, 8)
        k = lisse(76, 68, e)
        img = melange(img, eclat(np.array([118, 110, 94.0]) * np.ones_like(img), 1 + 0.10 * champ(r, G, 5)), k)
        img = eclat(img, 1 - 0.30 * np.exp(-((e - 72) / 4) ** 2))
        t = fissure(r, G, (cy + (46 if cy == 0 else -46), cx + (46 if cx == 0 else -46)), np.arctan2(128 - cy, 128 - cx) + 0.2, 150, 2.0, branches=1)
        img = eclat(img, 1 - 0.38 * t * lisse(0, 12, d))
    if mousse:
        m = lisse(16, 0, d + 7 * champ(r, G, 9)) * lisse(-0.2, 1.0, champ(r, G, 22)) * mousse
        img = melange(img, photo("Moss002", G, 0.5, (0.2, r.random())) * 1.12, m)
    return tons(net(regler(reduire(img, N), couleur), 0.35), 34)


def trottoirs(lot):
    c = (166, 156, 135)
    lot.bloc("smooth_stone", [(5, dalle(31, c)), (4, dalle(32, (160, 152, 134))), (3, dalle(33, (170, 158, 133))), (1, dalle(34, (162, 152, 131), coin=2)),
                              (2, dalle(35, (158, 153, 126), mousse=0.85))])
    lot.image("minecraft/textures/block/smooth_stone_slab_side", dalle(36, (163, 153, 132), moities=True))


def dessiner(lot):
    bitumes(lot)
    chapes(lot)
    trottoirs(lot)
