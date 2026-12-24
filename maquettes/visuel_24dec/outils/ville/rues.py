"""Rues : bitume (laines noire et verte), chapes et bétons usés (laine grise, briques fissurées), dalles de trottoir (pierre lisse), peinture routière.

Beaucoup de ces blocs servent de sol ET de mur : les laines noire et verte sont la route, mais bouchent aussi les murs abîmés ; la pierre lisse
est le trottoir, mais aussi les linteaux et les corniches. Le dessus et les côtés ont donc chacun leur dessin."""
import numpy as np
import scipy.ndimage as nd

from atelier import (K, appareil, cellules, champ, creux, degrade, eclat, fenetre, grain, lisse, melange, net, oklab, ombre, rampe, reduire, regler, rvb, tons)
from facades import MOUSSE, PIERRE, fissure, graver, maconnerie, trous

N = 32
G = N * K
HERBE = ((102, 118, 62), (124, 136, 72), (86, 102, 54), (146, 146, 88))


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
def gravillons(r, n=G, nb=2100, taille=(3.0, 6.0)):
    """Enrobé : cailloux serrés, chacun avec sa clarté, son arête éclairée et son ombre. Rend (écart de clarté, chaleur, relief)."""
    v, t, h = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
    for _ in range(nb):
        y, x, a = r.uniform(0, n), r.uniform(0, n), r.uniform(*taille)
        b, ang = a * r.uniform(0.6, 1.0), r.uniform(0, np.pi)
        m = int(a) + 2
        i, j = np.arange(int(y) - m, int(y) + m + 1), np.arange(int(x) - m, int(x) + m + 1)
        dy, dx = i[:, None] + 0.5 - y, j[None, :] + 0.5 - x
        p, q = dx * np.cos(ang) + dy * np.sin(ang), -dx * np.sin(ang) + dy * np.cos(ang)
        e = 1 - np.sqrt((p / a) ** 2 + (q / b) ** 2)
        k = np.ix_(i % n, j % n)
        m_ = e > 0
        v[k] = np.where(m_, r.normal(0.0, 1.0), v[k])
        t[k] = np.where(m_, r.normal(0.0, 1.0), t[k])
        h[k] = np.where(m_, np.sqrt(np.maximum(e, 0)), h[k])
    return v, t, h


def bitume(g, couleur, force=1.0, traits=0, herbe=0, colmate=0, reprise=0.0):
    """Route usée : gravillons gris, à peine froids, nappes polies par les roues ; fissures fines, joints de goudron plus sombres, reprises."""
    r = np.random.default_rng(g)
    v, t, h = gravillons(r)
    q = np.zeros((G, G, 3)) + oklab(np.array(couleur, float))
    nappe = champ(r, G, 22) * fenetre(G, 70)
    q[..., 0] += force * (0.036 * v + 0.012 * champ(r, G, 3) + 0.014 * nappe)
    q[..., 1] += 0.0022 * t
    q[..., 2] += 0.0060 * t
    img = eclat(rvb(q), ombre(3.2 * h, 0.55, 0.8))
    img = eclat(img, creux(3.2 * h, 5, 0.16))
    clair = lisse(2.0, 2.4, v)                                           # quelques cailloux clairs
    img = melange(img, np.array([158, 152, 140.0]) * np.ones_like(img), 0.6 * clair)
    if reprise:                                                          # rustine d'enrobé plus noir et plus lisse
        f = champ(r, G, 24, 30) + 0.35 * champ(r, G, 7)
        f = f / f.std() - 5 * (1 - fenetre(G, 34))
        k = lisse(-0.05, 0.05, f - np.quantile(f, 1 - reprise))
        img = melange(img, eclat(img, 0.70), k)
        img = eclat(img, 1 - 0.25 * np.clip(np.roll(k, (3, 3), (0, 1)) - k, 0, 1))
    for _ in range(colmate):                                             # fissure colmatée au goudron : trait sombre, doux, sinueux
        c = fissure(r, G, (r.uniform(20, 230), r.uniform(5, 40)), r.uniform(-0.6, 0.6), r.uniform(210, 290), 7.0, 0.5, 1)
        img = melange(img, rampe(0.5 * champ(r, G, 5), degrade((58, 58, 58), 0.05, 0.002)), 0.86 * c)
    if traits:
        c = np.zeros((G, G))
        for i in range(traits):
            c = np.maximum(c, fissure(r, G, (r.uniform(60, 190), r.uniform(20, 70)), r.uniform(-0.7, 0.7), r.uniform(170, 240), 2.6, branches=2))
        img = graver(img, c, 0.60)
        if herbe:
            img = brins(r, img, c, herbe)
    return tons(net(regler(reduire(img, N), couleur) if not (colmate or reprise) else reduire(img, N), 0.25), 30)


def bitumes(lot):
    """Côtés : ces deux laines bouchent aussi les murs abîmés, au milieu des briques à nu ; elles y montrent la même brique noircie, dans les mêmes
    rangs (essai d'un remblai de gravats : le carré se voyait de nouveau). Dessous : plafond de béton."""
    murs = [(8, trous(341, None, 0.74, suie=0.30, usure=0.20)), (1, trous(342, None, 0.74, suie=0.26, usure=0.16)), (1, trous(343, None, 0.74, suie=0.28))]
    plafond = chape(351, (130, 126, 117), "Concrete048", 0.5, 0.055)
    b = (93, 93, 91)                                                     # gris moyen, à peine froid
    lot.bloc("black_wool", [(6, bitume(1, b)), (5, bitume(2, b)), (2, bitume(3, b)), (1, bitume(4, b, herbe=0)), (1, bitume(9, b))], tours=True,
             cotes=murs, dessous=plafond)
    c = (108, 106, 101)                                                  # plus ancien, plus clair
    lot.bloc("green_wool", [(5, bitume(5, c, 1.05)), (4, bitume(6, c, 1.05)), (2, bitume(7, c, 1.05, traits=2)), (1, bitume(8, c, 1.05, traits=1)), (1, bitume(10, c, 1.05))],
             tours=True, cotes=[(8, "heralisz_utils:block/ville/black_wool_mur"), (1, "heralisz_utils:block/ville/black_wool_mur_2"), (1, "heralisz_utils:block/ville/black_wool_mur_3")], dessous="heralisz_utils:block/ville/black_wool_plafond")


# ------------------------------------------------------------------------------------------------ chapes et bétons
def chape(g, couleur, matiere, part, ecart=0.10, froid=0.008, traits=0, herbe=0, mousse=0.0, nb=24, photo_=0.6):
    """Béton coulé : photo aplatie, taches douces, fissures, un peu de mousse."""
    r = np.random.default_rng(g)
    v = photo_ * grain(matiere, G, part, (r.random(), r.random()), rayon=22) + 0.55 * champ(r, G, 2.8)
    v = v + 0.50 * champ(r, G, 20) * fenetre(G, 60)
    img = rampe(v, degrade(couleur, ecart, froid))
    t = np.zeros((G, G))
    for _ in range(traits):
        t = np.maximum(t, fissure(r, G, (r.uniform(50, 200), r.uniform(20, 70)), r.uniform(-0.8, 0.8), r.uniform(150, 230), 2.8, branches=2))
    img = graver(img, t)
    if mousse:
        m = lisse(0.5, 1.4, champ(r, G, 12) + 5 * nd.gaussian_filter(t, 8, mode="wrap") - 0.35) * fenetre(G, 26) * mousse
        img = melange(img, rampe(champ(r, G, 3.5), MOUSSE), m)
    if herbe:
        img = brins(r, img, t, herbe)
    return tons(net(regler(reduire(img, N), couleur), 0.3), nb)


def chapes(lot):
    a = (150, 145, 134)
    lot.bloc("gray_wool", [(5, chape(11, a, "Concrete048", 0.5, 0.070)), (5, chape(12, a, "Concrete048", 0.5, 0.070)), (1, chape(13, a, "Concrete048", 0.5, 0.070, traits=1))], tours=True)
    f = (139, 136, 128)
    murs = [(2, maconnerie(361, ciment=0.42, **PIERRE)), (1, maconnerie(362, ciment=0.30, **PIERRE)), (1, maconnerie(363, fentes=1, mousse=0.5, **PIERRE)),
            (1, maconnerie(364, ciment=0.52, **PIERRE))]
    lot.bloc("cracked_stone_bricks", [(3, chape(21, f, "Concrete035", 0.6, traits=2)), (3, chape(22, f, "Concrete035", 0.6, traits=1)),
                                      (2, chape(23, f, "Concrete035", 0.6, traits=2, herbe=16, mousse=0.7))], tours=True, cotes=murs)


# ------------------------------------------------------------------------------------------------ dalles de trottoir
def dalle(g, couleur, moities=False, coin=0, mousse=0.0):
    """Une dalle d'un mètre (ou deux moitiés superposées pour le bord des demi-dalles) : joint fin, arêtes usées, grain de pierre."""
    r = np.random.default_rng(g)
    num, d, u, v, _ = appareil(G, 2 if moities else 1, 1, 0.0, joint=7, arrondi=12, g=30, ondule=1.6, creuse=1.4)
    w = 0.55 * grain("Concrete048", G, 0.5, (r.random(), r.random()), rayon=18) + 0.45 * champ(r, G, 3.6) + 0.55 * champ(r, G, 26)
    img = rampe(w, degrade(couleur, 0.075, 0.008))
    h = 11 * lisse(0, 15, d)
    pores = lisse(1.7, 2.3, champ(r, G, 3.0)) * lisse(8, 16, d)
    img = eclat(img, ombre(h, 0.62, 1.4) * (1 - 0.16 * pores) * creux(h, 8, 0.12))
    img = melange(img, np.array([105, 99, 87.0]) * np.ones_like(img), lisse(2.0, -3.0, d) * 0.85)   # joint : sable et terre
    if coin:                                                             # éclat de pierre dans un angle, fissure qui en part
        y, x = np.mgrid[0:G, 0:G] + 0.5
        cx, cy = ((0, 0), (G, 0), (G, G), (0, G))[coin % 4]
        e = np.hypot(x - cx, y - cy) + 9 * champ(r, G, 8)
        img = melange(img, rampe(champ(r, G, 4), degrade((130, 122, 106), 0.09)), lisse(74, 66, e))
        img = eclat(img, 1 - 0.30 * np.exp(-((e - 70) / 4) ** 2))
        t = fissure(r, G, (cy + (46 if cy == 0 else -46), cx + (46 if cx == 0 else -46)), np.arctan2(128 - cy, 128 - cx) + 0.2, 160, 2.6, branches=1)
        img = graver(img, t * lisse(0, 12, d), 0.40)
    if mousse:
        m = lisse(14, 1, d + 8 * champ(r, G, 9)) * lisse(-0.1, 0.9, champ(r, G, 20)) * mousse
        img = melange(img, rampe(champ(r, G, 3.5), MOUSSE), m)
    return tons(net(regler(reduire(img, N), couleur), 0.3), 26)


def encadrement(g, couleur):
    """Côtés de la pierre lisse : linteaux, appuis, corniches et bandeaux de façade. Joint à peine marqué, pour qu'un bandeau se lise d'un trait."""
    r = np.random.default_rng(g)
    num, d, u, v, _ = appareil(G, 1, 1, 0.0, joint=4, arrondi=6, g=31, ondule=1.2, creuse=1.0)
    w = 0.5 * grain("Concrete048", G, 0.5, (r.random(), r.random()), rayon=18) + 0.45 * champ(r, G, 3.6) + 0.5 * champ(r, G, 24) * fenetre(G, 60)
    img = eclat(rampe(w, degrade(couleur, 0.055, 0.007)), ombre(6 * lisse(0, 9, d), 0.45, 1.4))
    return tons(net(regler(reduire(img, N), couleur), 0.3), 22)


def trottoirs(lot):
    lot.bloc("smooth_stone", [(5, dalle(31, (163, 158, 146))), (4, dalle(32, (159, 154, 144))), (3, dalle(33, (167, 160, 146))), (1, dalle(34, (160, 155, 143))),
                              (2, dalle(35, (158, 155, 140), mousse=0.9))], cotes=[(3, encadrement(41, (171, 165, 153))), (2, encadrement(42, (167, 162, 151)))])
    lot.image("minecraft/textures/block/smooth_stone_slab_side", dalle(36, (161, 156, 144), moities=True))


# ------------------------------------------------------------------------------------------------ peinture routière
def peinture(g, couleur, usure=1.0):
    """Peinture épaisse et craquelée (passages piétons, lignes) : le bitume revient par endroits."""
    r = np.random.default_rng(g)
    v, t, h = gravillons(r)
    fond = 0.45 * rampe(0.8 * v, degrade((128, 126, 119), 0.07, 0.005)) + 0.55 * np.array(couleur, float)
    p = rampe(0.7 * champ(r, G, 3) + 0.6 * champ(r, G, 14) * fenetre(G, 50), degrade(couleur, 0.045, 0.006))
    p = eclat(p, ombre(1.6 * h, 0.4, 1.0))
    f = champ(r, G, 13) + 0.30 * champ(r, G, 4) + 0.5 * champ(r, G, 24) * fenetre(G, 40)
    k = lisse(-0.45, 0.45, f / f.std() + 2.35 / usure)
    c = np.zeros((G, G))
    c = np.maximum(c, fissure(r, G, (r.uniform(40, 210), r.uniform(10, 60)), r.uniform(-0.8, 0.8), r.uniform(170, 240), 1.8, branches=1))
    img = melange(fond, eclat(p, 1 - 0.18 * c), k)
    img = eclat(img, 1 - 0.16 * np.clip(np.roll(k, (4, 4), (0, 1)) - k, 0, 1))
    return tons(net(reduire(img, N), 0.3), 26)


def marquages(lot):
    H = "heraliz_decors"
    b, j = (229, 227, 219), (213, 170, 66)
    lot.bloc("marquage_blanc", [(3, peinture(51, b)), (3, peinture(52, b)), (1, peinture(53, b, 1.35))], tours=True, espace=H)
    lot.bloc("marquage_jaune", [(1, peinture(55, j)), (1, peinture(56, j, 1.2))], tours=True, espace=H)


def sable(g):
    """Sable tassé (cours, pistes et ruelles du désert) : grain fin, quelques petits cailloux semés, jamais au même endroit d'un dessin à l'autre."""
    r = np.random.default_rng(g)
    v = 0.55 * grain("Ground037", G, 0.45, (r.random(), r.random()), rayon=12) + 0.45 * champ(r, G, 3) + (0.45 * champ(r, G, 24) + 0.30 * champ(r, G, 11)) * fenetre(G, 60)
    img = rampe(v, degrade((203, 183, 131), 0.034, 0.007))
    y, x = np.mgrid[0:G, 0:G] + 0.5
    for _ in range(9):
        cy, cx, a, b = r.uniform(24, G - 24), r.uniform(24, G - 24), r.uniform(5, 9), r.uniform(0.6, 1.0)
        e = np.hypot((x - cx) / a, (y - cy) / (a * b))
        o = np.hypot((x - cx - 3) / a, (y - cy - 4) / (a * b))
        img = eclat(img, 1 - 0.16 * lisse(1.25, 0.7, o))
        img = melange(img, np.zeros((G, G, 3)) + np.array(((212, 193, 147), (180, 158, 114), (190, 169, 124))[r.integers(3)], float), lisse(1.05, 0.8, e) * 0.8)
    return tons(net(regler(reduire(img, N), (203, 183, 131)), 0.25), 24)


def cailloux(g, plan, nb, palette, fond, part=1.0, taille=(0.0, 8.0), joint=3.0, ecart=0.022, gr=0.010, lumiere=0.040):
    """Sol de petits cailloux : pierres arrondies de tailles inégales, éclairées en haut, ombre douce en bas, sur une terre de ton voisin (jamais de noir ni de
    blanc : de loin, ça grésillait). part : part des pierres présentes, le reste est de la terre. Les pierres du bord sont les mêmes dans toutes les variantes :
    de ton moyen et moins nombreuses, sinon elles dessinaient une grille."""
    r, c = np.random.default_rng(g), np.random.default_rng(4200 + plan)
    num, d, u, v, bord = cellules(G, nb, g, 40 + plan, 1.1, ondule=2.4, marge=0.13)
    k = int(num.max()) + 1
    choix = lambda a, b: np.where(bord, a[num], b[num])  # noqa: E731
    P = np.array([oklab(np.array(q, float)) for q in palette])
    q = P[choix(c.choice(2, k), r.choice(len(P), k))] + 0
    q[..., 0] += ecart * choix(0.35 * np.clip(c.normal(0, 1, k), -1.2, 1.2), np.clip(r.normal(0, 1, k), -1.6, 1.6))
    q[..., 0] += lumiere * np.clip(-v, -1, 1) + gr * champ(r, G, 3)
    e = d - joint / 2 - choix(c.uniform(*taille, k), r.uniform(*taille, k)) - 1.1 * champ(r, G, 6)
    e = np.where(choix(c.random(k), r.random(k)) < np.where(bord, part * 0.85 if part < 1 else 1.0, part), e, -9.0)
    pierre = eclat(rvb(q), ombre(7.0 * lisse(0, 12, e), 0.55, 1.2))
    m = lisse(-1.3, 1.3, e)
    terre = rampe(0.9 * champ(r, G, 2.6) + 0.7 * champ(r, G, 7) + 0.5 * champ(r, G, 22) * fenetre(G, 60), degrade(fond, 0.038, 0.006))
    bas = nd.gaussian_filter(np.roll(m, (6, 2), (0, 1)), 2.5, mode="wrap") * (1 - m)
    return tons(net(reduire(melange(eclat(terre, 1 - 0.34 * bas), pierre, m), N), 0.35), 30)


def racines(g):
    """Terre caillouteuse traversée de quelques radicelles pâles (sous les arbres, bords de fossé)."""
    a = np.array(cailloux(g, 3, 88, [(154, 134, 109), (149, 129, 104), (161, 142, 118)], (133, 111, 86), part=0.45, taille=(1.0, 8.0))).astype(float)
    r = np.random.default_rng(g + 9)
    for _ in range(4):
        x, y, s = r.uniform(0, N), r.uniform(4, N - 4), r.choice([-0.5, 0.0, 0.5])
        for _ in range(int(r.integers(9, 17))):
            i, j = int(y) % N, int(x) % N
            a[i, j] += (np.array((190, 164, 126.0)) - a[i, j]) * 0.62
            a[(i + 1) % N, j] *= 0.93
            s = float(np.clip(s + r.normal(0, 0.25), -0.8, 0.8))
            x, y = x + 1, float(np.clip(y + s, 3, N - 4))
    return a


def graviers(lot):
    """Gravier (bords de route, ballast, allées) gris-beige chaud, et terre caillouteuse (chemins, champs) brun clair : quatre dessins chacun, sans rotation."""
    lot.bloc("rooted_dirt", [(1, racines(621 + i)) for i in range(3)])
    lot.bloc("gravel", [(1, cailloux(601 + i, 1, 74, [(168, 159, 142), (161, 152, 136), (180, 171, 154), (152, 143, 127), (173, 163, 146)], (130, 119, 102))) for i in range(4)])
    lot.bloc("coarse_dirt", [(1, cailloux(611 + i, 2, 88, [(156, 137, 112), (151, 131, 106), (167, 148, 124), (159, 142, 120), (146, 126, 102)], (137, 115, 90), part=0.70, taille=(1.0, 9.0)))
                             for i in range(4)])


def piste(g):
    """Dalle de béton lissé d'un mètre (pistes, quais, plateformes) : joint fin en haut et à gauche, grain calme. Aucun trou : ils revenaient au même endroit sur chaque dalle."""
    r = np.random.default_rng(g)
    v = 0.55 * grain("Concrete048", G, 0.5, (r.random(), r.random()), rayon=18) + 0.45 * champ(r, G, 3.2) + 0.55 * champ(r, G, 26) * fenetre(G, 50)
    img = regler(rampe(v, degrade((172, 170, 161), 0.040, 0.006)), (172, 170, 161))
    y, x = np.mgrid[0:G, 0:G] + 0.5
    d = np.minimum(x, y)
    img = eclat(img, 1 + 0.05 * lisse(26, 14, d))
    return tons(net(reduire(melange(img, np.zeros((G, G, 3)) + np.array((124, 122, 115.0)), lisse(11, 8, d) * 0.92), N), 0.3), 24)


def sables(lot):
    lot.bloc("sable_tasse", [(1, sable(71)), (1, sable(72)), (1, sable(73))], tours=True, espace="heraliz_decors")
    lot.bloc("beton_piste", [(1, piste(81)), (1, piste(82)), (1, piste(83))], espace="heraliz_decors")


def rustines(lot):
    """Petits carrés posés dans les rues : laine gris clair (rustine de béton) et mousse (16 points, comme aujourd'hui)."""
    # version usée du béton clair (light_gray_concrete) : même ton que lui, sinon chaque bloc usé se voyait comme un carré collé sur le mur
    lot.bloc("light_gray_wool", [(1, chape(61, (148, 144, 131), "Concrete036", 0.5, 0.034)), (1, chape(62, (148, 144, 131), "Concrete036", 0.5, 0.034))], tours=True)
    r = np.random.default_rng(63)
    v = 1.1 * champ(r, G, 8) + 0.35 * champ(r, G, 15)
    img = eclat(rampe(v, degrade((99, 113, 60), 0.085, 0.012)), ombre(2.4 * champ(r, G, 8), 0.6, 1.0))
    lot.image("minecraft/textures/block/moss_block", tons(net(reduire(img, 16), 0.3), 20))


def dessiner(lot):
    rustines(lot)
    sables(lot)
    graviers(lot)
    marquages(lot)
    bitumes(lot)
    chapes(lot)
    trottoirs(lot)
