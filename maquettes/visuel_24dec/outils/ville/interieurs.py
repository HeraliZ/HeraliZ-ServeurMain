"""Intérieurs : papier peint des maisons, planchers, lambris, carrelages.

La laine jaune est le mur intérieur de toutes les maisons de la carte (un cinquième de ce qu'on voit dedans). Les planches de chêne, sapin,
jungle et bouleau servent aussi de branches et de barrières dans les arbres : elles gardent leur ancienne image, et le bloc de planches
(avec ses escaliers et ses dalles) reçoit la sienne à part."""
import numpy as np

from atelier import (K, NS, appareil, champ, creux, degrade, eclat, entaille, fenetre, grain, lisse, melange, net, oklab, ombre, rampe, reduire, regler, rvb,
                     tons)
from facades import fissure

N = 32
G = N * K


# ------------------------------------------------------------------------------------------------ murs
def papier(g, clair, fonce, dechire=0.0, tache=0.0, traits=0, filet=(196, 160, 104)):
    """Papier peint passé : larges raies ton sur ton, petit filet, colle et plâtre dessous quand il se déchire."""
    r = np.random.default_rng(g)
    y, x = np.mgrid[0:G, 0:G] + 0.5
    p = (x / G * 2) % 1.0                                                # deux raies par mètre
    raie = lisse(0.02, 0.05, p) * (1 - lisse(0.47, 0.50, p))
    v = 0.40 * champ(r, G, 3) + 0.45 * champ(r, G, 26, 9) * fenetre(G, 60) + 0.30 * champ(r, G, 12) * fenetre(G, 50)
    a, b = rampe(v, degrade(clair, 0.030, 0.006)), rampe(v, degrade(fonce, 0.030, 0.006))
    img = melange(b, a, raie)
    f = np.exp(-((np.abs(p - 0.745) - 0.0) / 0.022) ** 2)                  # filet au milieu de la raie foncée
    img = melange(img, rampe(v, degrade(filet, 0.03)), 0.42 * f)
    img = eclat(img, ombre(0.7 * champ(r, G, 4) + 0.9 * champ(r, G, 13) * fenetre(G, 50), 0.4, 1.0))
    if tache:                                                            # auréole d'humidité
        d = champ(r, G, 24) + 0.35 * champ(r, G, 7)
        d = d - 3.5 * (1 - fenetre(G, 40))
        k = lisse(0.9, 1.5, d)
        img = eclat(img, 1 - tache * (0.20 * k + 0.30 * np.exp(-((d - 1.0) / 0.12) ** 2)))
    if dechire:
        f = champ(r, G, 26, 15) + 0.5 * champ(r, G, 8) + 0.2 * champ(r, G, 3)
        f = f / f.std() - 5 * (1 - fenetre(G, 26))
        k = lisse(-0.04, 0.04, f - np.quantile(f, 1 - dechire))
        pl = rampe(0.7 * champ(r, G, 4) + 0.5 * champ(r, G, 12), degrade((204, 196, 178), 0.045, 0.006))
        img = entaille(img, None, k, pl, 3)
    for _ in range(traits):
        t = fissure(r, G, (r.uniform(20, 60), r.uniform(60, 190)), np.pi / 2 + r.uniform(-0.4, 0.4), 190, 2.2, 0.5, 1)
        img = eclat(img, 1 - 0.30 * t)
    return tons(net(reduire(img, N), 0.25), 24)


# ------------------------------------------------------------------------------------------------ bois
def lames(g, palette, nb=4, sens="h", bouts=1, photo=("WoodFloor040", 0.35), gr=0.026, ecart=0.022, joint=5, creux_=0.34, plan=0, couleurs=30, veines=0.6, clous=False):
    """Plancher (sens h) ou lambris (sens v) : lames d'un seul tenant, veinage dans leur longueur, joints fins, bouts décalés."""
    rp = [1] * nb if bouts else [1] * nb
    dec = np.random.default_rng(60 + plan).permutation(np.arange(nb) / nb) + 0.06 if bouts else [0.0] * nb
    num, d, u, v, bord = appareil(G, nb, rp, list(dec), joint, 1.5, 0.0, 60 + plan)
    r, c = np.random.default_rng(g), np.random.default_rng(61 + plan)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in palette])
    # une lame passe d'un bloc à l'autre : même ton dans toutes les variantes, seul le veinage change au milieu
    q = P[c.integers(0, len(P), k)][num]
    q[..., 0] += ecart * c.normal(0, 1, k)[num]
    ph = np.zeros((G, G))
    for j in range(k):                                                   # chaque lame a son propre morceau de photo
        m = num == j
        ph[m] = grain(photo[0], G, photo[1], (c.random(), c.random()), rayon=30, tourne=1)[m]
    fil = champ(r, G, 1.6, 34)
    q[..., 0] += gr * (veines * fil + 0.75 * ph + 0.35 * champ(r, G, 5, 40) * fenetre(G, 50))
    q[..., 2] += 0.004 * champ(r, G, 3, 40)
    img = rvb(q)
    a = np.minimum(v, 1 - v) * G / nb
    bout = lisse(joint / 2 + 1, 0.0, d)
    img = eclat(img, 1 - creux_ * bout)
    img = eclat(img, 1 + 0.10 * lisse(0.24, 0.10, v) * (a > joint / 2) - 0.07 * lisse(0.80, 0.95, v))
    if clous:
        for j in range(k):
            m = num == j
            for uu in (0.03, 0.97):
                e = np.hypot((u - uu) * G, (v - 0.5) * G / nb)
                img = eclat(img, 1 - 0.35 * lisse(4.5, 3, e) * m)
    if sens == "v":
        img = np.rot90(img, 1)
    img = np.roll(img, (K // 2, 0) if sens == "h" else (0, K // 2), (0, 1))
    return tons(net(reduire(img, N), 0.35), couleurs)


# ------------------------------------------------------------------------------------------------ carrelages
def carreaux(g, nb, palette, joint_, poids=None, taille=N, ecart=0.014, photo=("Tiles139", 0.3), gr=0.014, sale=0.0, eclats=0.0, damier=False, brillant=0.10, joint=7, couleurs=30, arrondi=4):
    """Carrelage : nb x nb carreaux, joint clair ou sombre, petit reflet en haut à gauche, crasse dans les joints."""
    num, d, u, v, bord = (np.roll(q, (K // 2, K // 2), (0, 1)) for q in appareil(G, nb, nb, 0.0, joint * 32 / taille, arrondi, 0.0, 1))
    r = np.random.default_rng(g)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in palette])
    p = np.array(poids or [1] * len(P), float)
    i = (np.arange(k) // nb + np.arange(k) % nb) % 2 if damier else r.choice(len(P), k, p=p / p.sum())
    q = P[i][num]
    q[..., 0] += ecart * np.clip(r.normal(0, 1, k), -1.7, 1.7)[num]
    q[..., 0] += gr * (0.6 * grain(photo[0], G, photo[1], (r.random(), r.random()), rayon=14) + 0.5 * champ(r, G, 8) + 0.4 * champ(r, G, 3))
    img = rvb(q)
    img = eclat(img, 1 + brillant * (0.5 - v) + 0.5 * brillant * (0.5 - u))
    img = eclat(img, 1 + 0.12 * lisse(5, 1, d) * ((v < 0.5) & (d > 0)) - 0.10 * lisse(5, 1, d) * ((v >= 0.5) & (d > 0)))
    jo = rampe(0.7 * champ(r, G, 4) + 0.7 * champ(r, G, 15), degrade(joint_, 0.06, 0.008))
    img = melange(img, jo, lisse(1.0, -1.0, d))
    if sale:
        s = lisse(9, 0, d) * lisse(-0.3, 1.2, champ(r, G, 16)) * sale
        img = srgb_mul(img, 1 - s[..., None] * np.array([0.22, 0.27, 0.36]))
    if eclats:
        e = lisse(-0.05, 0.05, champ(r, G, 6) - 2.0 + eclats) * lisse(0, 4, d)
        img = melange(img, rampe(champ(r, G, 3), degrade((168, 152, 130), 0.05)), e)
    return tons(net(reduire(img, taille), 0.35), couleurs)


def srgb_mul(img, f):
    from atelier import lin, srgb
    return srgb(lin(img) * f)


# ------------------------------------------------------------------------------------------------ blocs de la carte
def murs(lot):
    a, b = (223, 211, 186), (212, 198, 169)
    lot.bloc("yellow_wool", [(10, papier(601, a, b)), (10, papier(602, a, b)), (3, papier(603, a, b, traits=1)), (2, papier(604, a, b, tache=0.8)), (1, papier(605, a, b, dechire=0.20))])


def planches(lot, nom, image, autres=()):
    """Bloc de planches, escalier et dalle avec leur image à part : l'image d'origine reste aux barrières (branches des arbres)."""
    lot.image(NS + "/textures/block/ville/" + nom, image)
    t = NS + ":block/ville/" + nom
    lot.json("minecraft/models/block/%s_planks.json" % nom, {"parent": "minecraft:block/cube_all", "textures": {"all": t}})
    d = {"bottom": t, "side": t, "top": t}
    for m, p in (("stairs", "stairs"), ("stairs_inner", "inner_stairs"), ("stairs_outer", "outer_stairs"), ("slab", "slab"), ("slab_top", "slab_top")):
        if m.split("_")[0] in autres:
            lot.json("minecraft/models/block/%s_%s.json" % (nom, m), {"parent": "minecraft:block/" + p, "textures": d})


def bois(lot):
    miel = [(164, 126, 87), (153, 116, 80), (174, 136, 96), (158, 118, 84)]
    planches(lot, "oak", lames(611, miel, plan=1), ("stairs", "slab"))
    gris = [(136, 116, 88), (126, 108, 83), (146, 126, 97), (130, 113, 90)]
    planches(lot, "spruce", lames(612, gris, plan=2, photo=("Planks037A", 0.3)), ("stairs", "slab"))
    noyer = [(116, 86, 64), (107, 79, 60), (126, 95, 71), (112, 81, 62)]
    planches(lot, "dark_oak", lames(613, noyer, plan=3))
    roux = [(138, 101, 72), (129, 93, 67), (148, 110, 80), (133, 94, 70)]
    planches(lot, "jungle", lames(614, roux, plan=4), ("stairs", "slab"))
    planches(lot, "birch", lames(615, [(150, 126, 96), (140, 118, 90), (160, 136, 105)], plan=5, photo=("Planks037A", 0.3)), ("stairs", "slab"))
    lot.image("minecraft/textures/block/mangrove_planks", lames(616, [(124, 88, 62), (115, 81, 58), (133, 97, 69)], nb=4, sens="v", bouts=0, plan=6))


def velours(g, couleur):
    """Velours uni (rideaux de théâtre, tapis d'hôtel) : trame fine et reflets doux, sans bande sombre en haut et en bas du bloc."""
    r = np.random.default_rng(g)
    y, x = np.mgrid[0:G, 0:G] + 0.5
    v = 0.55 * np.sin(2 * np.pi * x / (G / 16)) * np.sin(2 * np.pi * y / (G / 16)) + 0.55 * champ(r, G, 5, 2.5) + 0.45 * champ(r, G, 16)
    return tons(net(regler(reduire(rampe(v, degrade(couleur, 0.030, 0.004)), N), couleur), 0.2), 20)


def marbre(g):
    """Dallage de marbre clair d'un mètre (halls d'hôtel, de banque, sanitaires) : deux ou trois veines douces, joint fin."""
    num, d, u, v, bord = (np.roll(q, (K // 2, K // 2), (0, 1)) for q in appareil(G, 1, 1, 0.0, 3, 4, 0.0, 1))
    r = np.random.default_rng(g)
    q = np.zeros((G, G, 3)) + oklab(np.array((208, 206, 200), float))
    f = champ(r, G, 26) + 0.45 * champ(r, G, 9)
    q[..., 0] += 0.012 * champ(r, G, 22) + 0.005 * champ(r, G, 3) - 0.045 * np.exp(-(f / 0.10) ** 2) * lisse(-0.2, 1.0, champ(r, G, 24)) - 0.020 * np.exp(-((f - 0.9) / 0.08) ** 2)
    img = eclat(rvb(q), 1 + 0.05 * lisse(5, 1, d) * ((v < 0.5) & (d > 0)) - 0.06 * lisse(5, 1, d) * ((v >= 0.5) & (d > 0)))
    return tons(net(reduire(melange(img, np.zeros((G, G, 3)) + np.array((158, 154, 146.0)), lisse(1.0, -1.0, d)), N), 0.3), 24)


def sols(lot):
    lot.image("minecraft/textures/block/red_wool", velours(671, (138, 36, 38)))
    lot.bloc("polished_diorite", [(1, marbre(661)), (1, marbre(662)), (1, marbre(663))])
    lot.bloc("white_wool", [(1, carreaux(621, 2, [(196, 184, 160), (189, 177, 153), (203, 191, 168)], (150, 138, 116), sale=0.5)), (1, carreaux(622, 2, [(196, 184, 160), (189, 177, 153), (203, 191, 168)], (150, 138, 116), sale=0.6))])
    lot.bloc("gold_ore", [(2, carreaux(631, 4, [(196, 172, 142), (188, 163, 132), (204, 181, 152), (180, 156, 128)], (150, 132, 110), sale=0.5)),
                          (2, carreaux(632, 4, [(196, 172, 142), (188, 163, 132), (204, 181, 152), (180, 156, 128)], (150, 132, 110), sale=0.5)),
                          (1, carreaux(633, 4, [(196, 172, 142), (188, 163, 132), (204, 181, 152), (180, 156, 128)], (150, 132, 110), sale=0.7, eclats=0.5))])
    for f in ("quartz_block_top", "quartz_block_side", "quartz_block_bottom"):          # plafonds et tablettes : même dalle que la laine blanche
        lot.image("minecraft/textures/block/" + f, carreaux(621, 2, [(196, 184, 160), (189, 177, 153), (203, 191, 168)], (150, 138, 116), sale=0.5))
    vert = [(163, 180, 170), (155, 173, 164), (171, 187, 177), (167, 179, 164)]
    lot.bloc("emerald_ore", [(1, carreaux(641, 4, vert, (196, 194, 178), sale=0.6, brillant=0.16)), (1, carreaux(642, 4, vert, (196, 194, 178), sale=0.6, brillant=0.16))])
    lot.image("minecraft/textures/block/light_gray_terracotta", carreaux(651, 2, [(160, 110, 88), (156, 106, 85), (164, 114, 91)], (138, 112, 95), taille=16, joint=5, couleurs=22, ecart=0.004))


def rondin_brut(g, couleur):
    """Rondin avec son écorce (cabanes de chasseurs) : plaques d'écorce allongées, gerces sombres et étroites, arrondi ombré sur les bords.
    Ni noir ni blanc : empilé en mur, l'ancien dessin grésillait."""
    from atelier import cellules
    r = np.random.default_rng(g)
    x = (np.mgrid[0:G, 0:G][1] + 0.5) / G
    num, d, u, v, _ = cellules(G, 54, g, 60, 0.30, ondule=5.0)
    q = np.array([oklab(np.array(c, float)) for c in (couleur, eclat(np.array([couleur], float), 1.10)[0], eclat(np.array([couleur], float), 0.92)[0])])[r.integers(0, 3, int(num.max()) + 1)][num]
    q[..., 0] += 0.020 * champ(r, G, 16, 2.6) + 0.010 * champ(r, G, 4, 1.6)
    plaque = lisse(1.0, 9.0, d)
    img = eclat(rvb(q), ombre(6.0 * plaque, 0.40, 1.2, angle=(-1.0, -0.2)) * (0.70 + 0.30 * plaque))
    img = eclat(img, 1.14 - 0.86 * np.abs(2 * x - 1) ** 3.0)
    return tons(net(reduire(img, N), 0.35), 28)


def rondins(lot):
    """Rondins écorcés des chalets (16 points, comme aujourd'hui) : fil du bois dans la longueur, arrondi ombré sur les bords, bouts à cernes."""
    r = np.random.default_rng(661)
    x = (np.mgrid[0:G, 0:G][1] + 0.5) / G
    v = 0.9 * champ(r, G, 40, 5) + 0.5 * champ(r, G, 26, 2.2)
    img = rampe(v, degrade((152, 118, 80), 0.055, 0.008))
    img = eclat(img, 1.08 - 0.42 * np.abs(2 * x - 1) ** 3 - 0.06 * x)
    for _ in range(2):
        img = eclat(img, 1 - 0.30 * fissure(r, G, (r.uniform(0, 80), r.uniform(70, 190)), np.pi / 2 + r.uniform(-0.05, 0.05), 200, 3.4, 0.08, 0))
    lot.image("minecraft/textures/block/stripped_spruce_log", tons(net(reduire(img, 16), 0.3), 22))
    yy, xx = np.mgrid[0:G, 0:G] + 0.5
    d = np.hypot(yy - G / 2 + 5, xx - G / 2 - 4) + 4 * champ(r, G, 26)
    c = np.maximum(np.abs(yy - G / 2), np.abs(xx - G / 2))
    im = rampe(0.95 * np.cos(d / 7.2) + 0.4 * champ(r, G, 5), degrade((172, 138, 96), 0.050, 0.008))
    im = melange(im, rampe(champ(r, G, 6), degrade((126, 95, 64), 0.05)), lisse(G / 2 - 20, G / 2 - 10, c))
    lot.image("minecraft/textures/block/stripped_spruce_log_top", tons(net(reduire(im, 16), 0.3), 22))
    lot.image("minecraft/textures/block/oak_log", rondin_brut(663, (138, 108, 78)))
    from facades import maconnerie
    t = maconnerie(671, 4, 2, [(158, 122, 94), (149, 113, 87), (167, 132, 103), (140, 107, 84)], (133, 107, 86), poids=[4, 3, 2, 2], sobres=2, joint=13, arrondi=16, plan=7, haut=9, ondule=3.0,
                   creuse=2.0, photo=("PavingStones153", 0.3))
    lot.image("minecraft/textures/block/mud_bricks", reduire(t, 16))


def porte_vitree(lot):
    """Porte vitrée des immeubles (porte de bouleau) : même forme qu'aujourd'hui, cadre d'aluminium terni, vitre sans les traits blancs et bleus."""
    for nom, haut in (("top", True), ("bottom", False)):
        r = np.random.default_rng(681 + haut)
        yy, xx = np.mgrid[0:G, 0:G] + 0.5
        b = 4 * K
        bord = np.minimum(np.minimum(xx, G - xx), yy if haut else G - yy)
        serrure = (xx > G - 9 * K) & ((yy > G - 4 * K) if haut else (yy < 4 * K))
        plein = (bord < b) | serrure
        v = 0.7 * champ(r, G, 5, 14) + 0.6 * champ(r, G, 22)
        img = rampe(v, degrade((143, 145, 142), 0.045, 0.003))
        h = 5.0 * np.minimum(lisse(0, 6, bord), lisse(b, b - 7, np.where(serrure, b - 12, bord)))
        img = eclat(img, ombre(h, 0.6, 1.0) * np.where(bord > b - 6, 0.78, 1.0))
        img = eclat(img, 1 - 0.22 * lisse(1.2, 2.2, champ(r, G, 9)))         # traces de doigts et de choc
        if haut:
            pg = (xx > G - 8 * K) & (xx < G - 2.4 * K) & (yy > G - 2.6 * K)
        else:
            pg = (xx > G - 8 * K) & (xx < G - 2.4 * K) & (yy < 1.2 * K)
        img = np.where(pg[..., None], eclat(np.ones_like(img) * np.array([176, 174, 166.0]), 1 + 0.10 * champ(r, G, 6)), img)
        im = tons(net(reduire(img, N), 0.3), 20)
        al = plein.reshape(N, K, N, K).mean((1, 3)) > 0.5
        sale = np.zeros((N, N), bool)                                    # poussière dans les coins de la vitre
        dist = np.minimum(np.minimum(np.arange(N), N - 1 - np.arange(N))[None, :], (np.arange(N) if haut else N - 1 - np.arange(N))[:, None]) - 4
        sale |= (dist < 1.5) & (r.random((N, N)) < 0.05) & ~al
        im = np.where(sale[..., None], np.array([150, 144, 130.0]) + 8 * r.standard_normal((N, N, 1)), im)
        lot.image("minecraft/textures/block/birch_door_" + nom, np.dstack([im, np.where(al | sale, 255, 0)]))


def dessiner(lot):
    porte_vitree(lot)
    rondins(lot)
    murs(lot)
    bois(lot)
    sols(lot)
