"""Façades : briques, pierres, enduits peints et leurs parties abîmées.

Sur la carte, chaque façade mélange un bloc principal (enduit, brique) et des blocs « abîmés » posés au hasard par carrés d'un mètre :
bétons gris et noir, terre cuite bleu clair et grise. Ces carrés deviennent la maçonnerie mise à nu sous l'enduit : même brique, mêmes
rangs d'un bloc à l'autre, pour qu'une zone abîmée se lise comme un seul trou."""
import numpy as np
import scipy.ndimage as nd

from atelier import (K, appareil, champ, coulures, creux, degrade, eclat, entaille, fenetre, grain, lisse, melange, net, oklab, ombre, plaques, rampe,
                     reduire, regler, rvb, tons)
from rues import brins, fissure

N = 32
G = N * K
MOUSSE = degrade((112, 126, 68), 0.12, 0.01)


def aplat(c):
    return np.ones((G, G, 3)) * np.asarray(c, float)


def maconnerie(g, rangs, par_rang, palette, mortier, moyenne=None, joint=8, arrondi=6, poids=None, ecart=0.022, gr=0.018, photo=("Bricks101", 0.5), haut=7.0,
               force=0.55, decal=0.5, gigue=0.0, hauteurs=None, plan=0, mousse=0.0, usure=0.0, lait=0.0, nb=34, nettete=0.35, creux_=0.10, joint_clair=0.0):
    """Briques ou pierres : couleur par brique (les mêmes au bord du bloc pour toutes les variantes), grain photo, arêtes, joints en creux."""
    num, d, u, v, bord = (np.roll(a, (K // 2, K // 2), (0, 1)) for a in appareil(G, rangs, par_rang, decal, joint, arrondi, gigue, 500 + plan, hauteurs))
    r, c = np.random.default_rng(g), np.random.default_rng(900 + plan)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in palette])
    ch = lambda s: (s.choice(len(palette), k, p=None if poids is None else np.array(poids, float) / sum(poids)), s.normal(0, 1, k), s.normal(0, 1, k))  # noqa: E731
    (ic, lc, tc), (ip, lp, tp) = ch(c), ch(r)
    i, l, t = (np.where(bord, a[num], b[num]) for a, b in ((ic, ip), (lc, lp), (tc, tp)))
    q = P[i]
    q[..., 0] += ecart * np.clip(l, -1.8, 1.8)
    q[..., 2] += 0.006 * t
    ph = grain(photo[0], G, photo[1], (r.random(), r.random()), rayon=10)
    q[..., 0] += gr * (0.7 * ph + 0.6 * champ(r, G, 3.5) + 0.35 * (v - 0.5) * -2)
    img = rvb(q)
    h = haut * lisse(0, arrondi + 2, d) + 0.5 * champ(r, G, 3)
    img = eclat(img, ombre(h, force, 1.3))
    m = lisse(1.2, -1.2, d)
    mor = rampe(0.8 * champ(r, G, 3.0) + 0.5 * champ(r, G, 9), degrade(mortier, 0.06, 0.006))
    if joint_clair:
        mor = eclat(mor, 1 + joint_clair * lisse(-1, -4, d))
    img = melange(img, mor, m)
    img = eclat(img, creux(h, 6, creux_))
    if usure:                                                            # briques érodées ou manquantes, loin des bords
        e = (r.random(k) < usure)[num] & ~bord
        w = lisse(0, 8, d) * e
        img = melange(img, eclat(mor, 0.80 + 0.06 * champ(r, G, 5)), w * 0.9)
    if lait:                                                             # restes de peinture ou d'enduit
        p, _ = plaques(r, G, 16, 1.05)
        img = melange(img, rampe(champ(r, G, 5), degrade((206, 194, 170), 0.05)), p * lait)
    if mousse:
        z = lisse(0.2, 1.3, champ(r, G, 13) + 0.7 * lisse(3, -3, d)) * fenetre(G, 20) * mousse
        img = melange(img, rampe(champ(r, G, 3.5), MOUSSE), z)
    a = net(reduire(img, N), nettete)
    return tons(regler(a, moyenne) if moyenne is not None else a, nb)


# ------------------------------------------------------------------------------------------------ enduits peints
def enduit(g, couleur, ecart=0.040, stries=0.5, froid=0.008, delave=0.0, matiere=("PaintedPlaster012", 0.55), trou=None, mur="brique", traits=0, coule=0.0, sale=(0.86, 0.80, 0.70),
           nb=22):
    """Mur enduit et peint : très calme (il se répète cent fois) ; les accidents sont dans les variantes. trou : (haut, gauche, rayon)."""
    r = np.random.default_rng(g)
    w = fenetre(G, 70)
    v = 0.60 * grain(*matiere[:1], G, matiere[1], (r.random(), r.random()), rayon=9) + 0.45 * champ(r, G, 4.2)
    v = v + (0.50 * champ(r, G, 22, 7) * stries + 0.55 * champ(r, G, 26)) * w
    img = rampe(v, degrade(couleur, ecart, froid))
    if delave:                                                           # peinture passée : plus claire, plus terne
        f = lisse(0.1, 1.5, 0.7 * champ(r, G, 18, 9) + 0.6 * champ(r, G, 6)) * w
        q = oklab(img)
        q[..., 0] += 0.045 * f * delave
        q[..., 1:] *= (1 - 0.35 * f * delave)[..., None]
        img = rvb(q)
    img = eclat(img, ombre(1.1 * champ(r, G, 5) + 1.4 * champ(r, G, 13) * w, 0.45, 1.0))
    if coule:
        c = coulures(r, G, 5) * w
        img = srgb_mul(img, 1 - coule * c[..., None] * (1 - np.array(sale)))
    for _ in range(traits):
        t = fissure(r, G, (r.uniform(20, 60), r.uniform(60, 190)), np.pi / 2 + r.uniform(-0.5, 0.5), r.uniform(150, 210), 2.4, 0.5, 1)
        img = eclat(eclat(img, 1 - 0.34 * t), 1 + 0.10 * np.clip(np.roll(t, (4, 4), (0, 1)) - t, 0, 1))
    if trou is not None:
        k, _ = plaques(r, G, 13, 0.62, trou, 1.35)
        k2, _ = plaques(np.random.default_rng(g + 7), G, 13, 0.62, (trou[0], trou[1], trou[2] * 1.35), 1.35)
        gris = rampe(0.8 * champ(r, G, 4) + 0.5 * champ(r, G, 11), degrade((172, 158, 134), 0.06, 0.008))
        img = entaille(img, None, np.maximum(k, k2 * 0.9), gris, 4)        # couche d'accroche, puis la brique
        img = entaille(img, None, k, briques_nues(g + 3, grand=True), 4)
    return tons(net(reduire(img, N), 0.30), nb)


def srgb_mul(img, f):
    from atelier import lin, srgb
    return srgb(lin(img) * f)


BRIQUE_NUE = [(150, 96, 72), (164, 110, 82), (136, 84, 66), (172, 124, 94), (122, 80, 66)]


def briques_nues(g, grand=False):
    """Brique de chantier sous l'enduit : même plan pour tous les blocs abîmés, les rangs se suivent d'un bloc à l'autre."""
    num, d, u, v, bord = (np.roll(a, (K // 2, K // 2), (0, 1)) for a in appareil(G, 8, 4, 0.5, 8, 5, 0.0, 777))
    r, c = np.random.default_rng(g), np.random.default_rng(778)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in BRIQUE_NUE])
    i = np.where(bord, c.integers(0, len(P), k)[num], r.integers(0, len(P), k)[num])
    q = P[i] + 0
    q[..., 0] += 0.02 * (0.7 * grain("Bricks097", G, 0.4, (r.random(), r.random()), rayon=10) + 0.6 * champ(r, G, 3.5))
    h = 6 * lisse(0, 7, d)
    img = eclat(rvb(q), ombre(h, 0.5, 1.2))
    return melange(img, rampe(champ(r, G, 3.4), degrade((168, 150, 124), 0.05, 0.006)), lisse(1.2, -1.2, d))


# ------------------------------------------------------------------------------------------------ blocs de la carte
def pierres(lot):
    gr = dict(palette=[(146, 137, 119), (152, 141, 120), (138, 131, 117), (158, 147, 126), (132, 128, 118)], mortier=(112, 105, 90), rangs=4, par_rang=2,
              joint=8, arrondi=8, photo=("Concrete036", 0.5), gr=0.015, ecart=0.013, haut=7, moyenne=(142, 133, 116))
    lot.bloc("stone_bricks", [(5, maconnerie(101, **gr)), (5, maconnerie(102, **gr)), (2, maconnerie(103, usure=0.0, mousse=0.45, **gr))])
    m = {**gr, "moyenne": (128, 128, 98)}
    lot.bloc("mossy_stone_bricks", [(1, maconnerie(111, mousse=1.0, **m)), (1, maconnerie(112, mousse=1.0, **m))])
    bl = dict(palette=[(116, 124, 128), (128, 134, 134), (108, 116, 122), (138, 141, 136), (134, 130, 118)], poids=[4, 3, 3, 2, 1], mortier=(98, 98, 92), rangs=3,
              par_rang=[2, 2, 2], decal=[0.0, 0.42, 0.74], gigue=0.10, hauteurs=[1.0, 1.12, 0.92], joint=8, arrondi=12, photo=("Bricks076A", 0.35), gr=0.022, ecart=0.02,
              haut=10, plan=3, moyenne=(119, 124, 124))
    lot.bloc("clay", [(3, maconnerie(121, **bl)), (3, maconnerie(122, **bl)), (1, maconnerie(123, mousse=0.5, **bl))])
    do = dict(palette=[(168, 140, 98), (178, 152, 108), (152, 126, 90), (186, 164, 122), (146, 128, 102)], mortier=(136, 118, 88), rangs=4, par_rang=[3, 2, 3, 2],
              decal=[0.0, 0.3, 0.55, 0.1], gigue=0.16, hauteurs=[1.0, 1.2, 0.9, 1.1], joint=8, arrondi=11, photo=("Bricks102", 0.35), gr=0.022, ecart=0.022, haut=9,
              plan=4, moyenne=(158, 134, 97))
    lot.bloc("brown_concrete", [(1, maconnerie(131, **do)), (1, maconnerie(132, **do))])
    so = dict(palette=[(84, 90, 96), (96, 101, 105), (76, 83, 90), (108, 110, 108)], mortier=(70, 72, 72), rangs=3, par_rang=[2, 2, 2], decal=[0.2, 0.6, 0.05], gigue=0.12,
              joint=8, arrondi=12, photo=("Bricks076A", 0.35), gr=0.024, ecart=0.02, haut=11, plan=5, moyenne=(86, 91, 95))
    lot.image("minecraft/textures/block/acacia_planks", maconnerie(141, **so))


def briques(lot):
    br = dict(rangs=8, par_rang=4, joint=8, arrondi=5, photo=("Bricks101", 0.4), haut=5.5)
    rg = dict(palette=[(150, 92, 72), (138, 82, 66), (164, 106, 80), (122, 76, 66), (172, 120, 92)], poids=[4, 4, 3, 2, 1], mortier=(158, 144, 122), moyenne=(140, 98, 78), **br)
    lot.bloc("gray_terracotta", [(3, maconnerie(201, **rg)), (3, maconnerie(202, **rg)), (1, maconnerie(203, usure=0.10, lait=0.5, **rg))])
    bl = dict(palette=[(222, 211, 186), (216, 204, 178), (227, 217, 195), (209, 197, 172)], mortier=(188, 175, 148), ecart=0.010, moyenne=(212, 201, 176), **br)
    lot.bloc("white_terracotta", [(4, maconnerie(211, **bl)), (4, maconnerie(212, **bl)), (1, maconnerie(213, **{**bl, "palette": bl["palette"] + [(182, 132, 102)], "poids": [4, 4, 4, 3, 2],
                                                                                                                 "moyenne": (206, 190, 164)}))])
    ab = dict(palette=[(214, 203, 178), (222, 212, 190), (186, 142, 112), (168, 120, 94)], poids=[4, 4, 2, 1], mortier=(176, 160, 134), ecart=0.014, moyenne=(200, 184, 158), **br)
    lot.bloc("lime_concrete", [(1, maconnerie(216, usure=0.06, **ab)), (1, maconnerie(217, usure=0.06, **ab))])
    pa = dict(palette=[(198, 172, 126), (188, 160, 114), (208, 184, 140), (178, 150, 110)], mortier=(170, 154, 126), ecart=0.016, moyenne=(190, 167, 126), **br)
    lot.bloc("red_terracotta", [(1, maconnerie(221, **pa)), (1, maconnerie(222, **pa)), (1, maconnerie(223, **pa))])
    oc = dict(palette=[(184, 142, 82), (174, 132, 78), (196, 156, 96), (164, 122, 76)], mortier=(158, 138, 104), ecart=0.018, moyenne=(176, 141, 88), **br)
    lot.bloc("green_terracotta", [(1, maconnerie(231, **oc)), (1, maconnerie(232, **oc)), (1, maconnerie(233, **oc))])
    br2 = dict(palette=[(122, 88, 74), (112, 80, 70), (134, 98, 80), (102, 76, 70)], mortier=(126, 112, 96), ecart=0.02, moyenne=(114, 88, 75), **br)
    lot.bloc("nether_wart_block", [(1, maconnerie(241, **br2)), (1, maconnerie(242, mousse=0.35, **br2))])


def nus(lot):
    """Les carrés « abîmés » des façades : la brique et le mortier sous l'enduit."""
    br = dict(rangs=8, par_rang=4, joint=8, arrondi=5, photo=("Bricks097", 0.4), haut=6, palette=BRIQUE_NUE, plan=277)
    lot.bloc("gray_concrete", [(3, maconnerie(301, mortier=(150, 134, 112), usure=0.10, moyenne=(134, 101, 80), **br)), (3, maconnerie(302, mortier=(150, 134, 112), usure=0.14, moyenne=(134, 101, 80), **br))])
    lot.bloc("light_blue_terracotta", [(1, maconnerie(311, mortier=(142, 126, 106), usure=0.22, moyenne=(124, 97, 79), **br)), (1, maconnerie(312, mortier=(142, 126, 106), usure=0.2, moyenne=(124, 97, 79), **br))])
    lot.bloc("black_concrete", [(1, mortier(321)), (1, mortier(322)), (1, mortier(323, True))])


def mortier(g, creuse=False):
    """Enduit d'accroche : gris-beige, taloché, quelques manques."""
    r = np.random.default_rng(g)
    v = 0.6 * grain("PaintedPlaster015", G, 0.5, (r.random(), r.random()), rayon=12) + 0.55 * champ(r, G, 5) + 0.5 * champ(r, G, 20) * fenetre(G, 60)
    img = rampe(v, degrade((156, 142, 120), 0.075, 0.010))
    img = eclat(img, ombre(1.6 * champ(r, G, 6), 0.5, 1.0))
    if creuse:
        k, _ = plaques(r, G, 14, 0.62, (120, 130, 74), 1.3)
        img = entaille(img, None, k, briques_nues(g + 1), 4)
    return tons(net(reduire(img, N), 0.3), 26)


def enduits(lot):
    ro = (170, 88, 71)                                                   # rouge brique passé
    lot.bloc("purple_concrete", [(6, enduit(401, ro, delave=0.8)), (6, enduit(402, ro, delave=0.8)), (2, enduit(403, ro, delave=1.0, traits=1)), (1, enduit(404, ro, delave=0.8, trou=(120, 130, 62)))],
             miroir=False)
    cr = (228, 208, 184)                                                 # crème rosé
    lot.bloc("white_concrete", [(6, enduit(411, cr, 0.034)), (6, enduit(412, cr, 0.034)), (2, enduit(413, cr, 0.034, traits=1)), (1, enduit(414, cr, 0.034, trou=(140, 110, 58)))])
    sa = (203, 180, 140)                                                 # sable doré
    lot.bloc("orange_concrete", [(5, enduit(421, sa, 0.034)), (5, enduit(422, sa, 0.034)), (1, enduit(423, sa, 0.034, traits=1))])
    H = "heraliz_decors"
    for nom, c, e in (("enduit_blanc", (236, 228, 209), 0.026), ("enduit_ocre", (203, 131, 82), 0.040), ("enduit_sable", (218, 191, 146), 0.034), ("enduit_bleu", (112, 152, 190), 0.040)):
        g = 430 + 10 * len(nom)
        lot.bloc(nom, [(5, enduit(g, c, e, delave=0.5)), (5, enduit(g + 1, c, e, delave=0.5)), (1, enduit(g + 2, c, e, delave=0.5, traits=1))], parent="minecraft:block/cube_all", espace=H)
        lot.bloc(nom + "_use", [(1, enduit(g + 3, c, e, delave=0.7, trou=(100, 120, 78))), (1, enduit(g + 4, c, e, delave=0.7, trou=(150, 140, 66), traits=1)), (1, enduit(g + 5, c, e, delave=0.8, trou=(128, 100, 90)))],
                 espace=H)


def dessiner(lot):
    pierres(lot)
    briques(lot)
    nus(lot)
    enduits(lot)
