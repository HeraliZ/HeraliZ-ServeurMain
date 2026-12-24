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
               force=0.55, decal=0.5, gigue=0.0, hauteurs=None, plan=0, mousse=0.0, usure=0.0, lait=0.0, nb=34, nettete=0.35, creux_=0.10, sobres=None):
    """Briques ou pierres : couleur par brique, grain photo, arêtes, joints en creux. Une brique à cheval sur deux blocs a la même couleur dans
    toutes les variantes, prise dans les « sobres » premiers tons : rien de voyant ne se répète à chaque bloc."""
    num, d, u, v, bord = (np.roll(a, (K // 2, K // 2), (0, 1)) for a in appareil(G, rangs, par_rang, decal, joint, arrondi, gigue, 500 + plan, hauteurs))
    r, c = np.random.default_rng(g), np.random.default_rng(900 + plan)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in palette])
    w = np.array(poids if poids is not None else [1] * len(P), float)
    ch = lambda s, w: (s.choice(len(P), k, p=w / w.sum()), s.normal(0, 1, k), s.normal(0, 1, k))  # noqa: E731
    ic, lc, tc = ch(c, w * (np.arange(len(P)) < (sobres or len(P))))
    ip, lp, tp = ch(r, w)
    lc, tc = 0.5 * lc, 0.5 * tc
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
def enduit(g, couleur, ecart=0.040, stries=0.5, froid=0.008, delave=0.0, matiere=("PaintedPlaster012", 0.55), trou=None, couche=None, traits=0, coule=0.0, sale=(0.86, 0.80, 0.70),
           nb=22):
    """Mur enduit et peint : très calme (il se répète cent fois) ; les accidents sont dans les variantes.
    trou : (part de la surface écaillée, part où la brique est à nu) ; couche : ton de l'enduit d'accroche sous la peinture."""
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
        accroche = rampe(0.8 * champ(r, G, 4) + 0.5 * champ(r, G, 11), degrade(couche or (184, 170, 146), 0.055, 0.008))
        f = champ(r, G, 21, 26) + 0.55 * champ(r, G, 9) + 0.22 * champ(r, G, 3.2)                      # écailles : formes libres, plusieurs lobes
        f = f / f.std() - 5.0 * (1 - fenetre(G, 30))
        k = lisse(-0.04, 0.04, f - np.quantile(f, 1 - trou[0]))
        img = entaille(img, None, k, accroche, 4)
        if trou[1]:                                                      # au cœur de l'écaille, la brique
            b = lisse(-0.04, 0.04, f + 0.5 * champ(r, G, 7) - np.quantile(f, 1 - trou[1]))
            img = entaille(img, None, b * k, briques_nues(g + 3), 4)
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
    gr = dict(palette=[(150, 141, 122), (145, 137, 120), (156, 146, 125), (140, 134, 120)], poids=[4, 3, 2, 2], sobres=1, mortier=(117, 109, 93), rangs=4, par_rang=2,
              joint=8, arrondi=8, photo=("Concrete036", 0.5), gr=0.013, ecart=0.010, haut=7)
    lot.bloc("stone_bricks", [(5, maconnerie(101, **gr)), (5, maconnerie(102, **gr)), (1, maconnerie(103, mousse=0.45, **gr))])
    lot.bloc("mossy_stone_bricks", [(1, maconnerie(111, mousse=1.0, **gr)), (1, maconnerie(112, mousse=1.0, **gr))])
    bl = dict(palette=[(127, 131, 129), (118, 126, 128), (137, 137, 127), (112, 121, 126), (146, 141, 126)], poids=[4, 4, 3, 2, 2], sobres=1, mortier=(101, 100, 93), rangs=3,
              par_rang=[2, 2, 2], decal=[0.0, 0.42, 0.74], gigue=0.10, hauteurs=[1.0, 1.12, 0.92], joint=8, arrondi=12, photo=("Bricks076A", 0.35), gr=0.020, ecart=0.016,
              haut=10, plan=3)
    lot.bloc("clay", [(3, maconnerie(121, **bl)), (3, maconnerie(122, **bl)), (1, maconnerie(123, mousse=0.5, **bl))])
    do = dict(palette=[(170, 148, 114), (162, 140, 108), (180, 159, 126), (152, 134, 108), (188, 170, 138)], poids=[4, 3, 3, 2, 1], sobres=2, mortier=(134, 120, 96), rangs=4,
              par_rang=[3, 2, 3, 2], decal=[0.0, 0.3, 0.55, 0.1], gigue=0.16, hauteurs=[1.0, 1.2, 0.9, 1.1], joint=8, arrondi=11, photo=("Bricks102", 0.35), gr=0.020,
              ecart=0.018, haut=9, plan=4)
    lot.bloc("brown_concrete", [(1, maconnerie(131, **do)), (1, maconnerie(132, **do))])
    so = dict(palette=[(90, 96, 101), (98, 103, 106), (83, 90, 96), (108, 110, 107)], poids=[4, 3, 3, 1], sobres=1, mortier=(72, 74, 74), rangs=3, par_rang=[2, 2, 2],
              decal=[0.2, 0.6, 0.05], gigue=0.12, joint=8, arrondi=12, photo=("Bricks076A", 0.35), gr=0.022, ecart=0.016, haut=11, plan=5)
    lot.image("minecraft/textures/block/acacia_planks", maconnerie(141, **so))


def briques(lot):
    br = dict(rangs=8, par_rang=4, joint=8, arrondi=5, photo=("Bricks101", 0.4), haut=5.5)
    rg = dict(palette=[(150, 96, 76), (141, 88, 71), (162, 108, 84), (126, 82, 70), (170, 122, 96)], poids=[4, 4, 3, 2, 1], sobres=3, mortier=(160, 146, 124), **br)
    lot.bloc("gray_terracotta", [(4, maconnerie(201, **rg)), (4, maconnerie(202, **rg)), (1, maconnerie(203, usure=0.10, lait=0.5, **rg))])
    bl = dict(palette=[(222, 211, 187), (217, 205, 180), (227, 217, 196), (210, 199, 175)], sobres=3, mortier=(192, 179, 153), ecart=0.009, **br)
    lot.bloc("white_terracotta", [(5, maconnerie(211, **bl)), (5, maconnerie(212, **bl)), (1, maconnerie(213, **{**bl, "palette": bl["palette"] + [(186, 142, 114)], "poids": [4, 4, 4, 3, 2]}))])
    ab = dict(palette=[(218, 207, 183), (212, 200, 176), (190, 150, 122), (172, 128, 102)], poids=[5, 5, 2, 1], sobres=2, mortier=(182, 167, 141), ecart=0.012, **br)
    lot.bloc("lime_concrete", [(1, maconnerie(216, usure=0.06, **ab)), (1, maconnerie(217, usure=0.06, **ab)), (1, maconnerie(218, **ab))])
    pa = dict(palette=[(197, 176, 138), (189, 167, 128), (205, 186, 149), (180, 158, 122)], sobres=3, mortier=(171, 156, 130), ecart=0.013, **br)
    lot.bloc("red_terracotta", [(1, maconnerie(221, **pa)), (1, maconnerie(222, **pa)), (1, maconnerie(223, **pa))])
    oc = dict(palette=[(182, 150, 102), (174, 141, 95), (191, 161, 114), (165, 134, 94)], sobres=3, mortier=(158, 142, 113), ecart=0.014, **br)
    lot.bloc("green_terracotta", [(1, maconnerie(231, **oc)), (1, maconnerie(232, **oc)), (1, maconnerie(233, **oc))])
    br2 = dict(palette=[(124, 94, 79), (115, 86, 75), (134, 103, 86), (106, 82, 74)], sobres=3, mortier=(128, 115, 99), ecart=0.016, **br)
    lot.bloc("nether_wart_block", [(1, maconnerie(241, **br2)), (1, maconnerie(242, mousse=0.35, **br2))])


def nus(lot):
    """Les carrés « abîmés » des façades : la brique et le mortier sous l'enduit."""
    br = dict(rangs=8, par_rang=4, joint=8, arrondi=5, photo=("Bricks097", 0.4), haut=6, palette=BRIQUE_NUE, poids=[4, 3, 3, 2, 2], sobres=3, plan=277)
    lot.bloc("gray_concrete", [(3, maconnerie(301, mortier=(154, 138, 115), usure=0.10, **br)), (3, maconnerie(302, mortier=(154, 138, 115), usure=0.14, **br))])
    br["palette"] = [tuple(int(q * 0.93) for q in c) for c in BRIQUE_NUE]
    lot.bloc("light_blue_terracotta", [(1, maconnerie(311, mortier=(146, 131, 110), usure=0.20, lait=0.7, **br)), (1, maconnerie(312, mortier=(146, 131, 110), usure=0.24, **br))])
    lot.bloc("black_concrete", [(5, mortier(321)), (5, mortier(322)), (1, mortier(323, True))])


def mortier(g, creuse=False):
    """Enduit d'accroche : gris-beige, taloché, quelques manques."""
    r = np.random.default_rng(g)
    v = 0.6 * grain("PaintedPlaster015", G, 0.5, (r.random(), r.random()), rayon=12) + 0.55 * champ(r, G, 5) + 0.5 * champ(r, G, 20) * fenetre(G, 60)
    img = rampe(v, degrade((157, 145, 125), 0.065, 0.010))
    img = eclat(img, ombre(1.6 * champ(r, G, 6), 0.5, 1.0))
    if creuse:
        k, _ = plaques(r, G, 14, 0.62, (120, 130, 74), 1.3)
        img = entaille(img, None, k, briques_nues(g + 1), 4)
    return tons(net(reduire(img, N), 0.3), 26)


def enduits(lot):
    ro = (168, 91, 74)                                                   # rouge brique passé
    lot.bloc("purple_concrete", [(7, enduit(401, ro, delave=0.8)), (7, enduit(402, ro, delave=0.8)), (2, enduit(403, ro, delave=1.0, traits=1)), (1, enduit(404, ro, delave=0.8, trou=(0.26, 0.10)))])
    cr = (226, 208, 186)                                                 # crème rosé
    lot.bloc("white_concrete", [(7, enduit(411, cr, 0.030)), (7, enduit(412, cr, 0.030)), (2, enduit(413, cr, 0.030, traits=1)), (1, enduit(414, cr, 0.030, trou=(0.24, 0.08)))])
    sa = (199, 180, 145)                                                 # sable doré
    lot.bloc("orange_concrete", [(5, enduit(421, sa, 0.032)), (5, enduit(422, sa, 0.032)), (1, enduit(423, sa, 0.032, traits=1))])
    H = "heraliz_decors"
    for nom, c, e in (("enduit_blanc", (236, 228, 210), 0.024), ("enduit_ocre", (202, 132, 85), 0.036), ("enduit_sable", (217, 191, 148), 0.030), ("enduit_bleu", (116, 151, 183), 0.036)):
        g = {"enduit_blanc": 440, "enduit_ocre": 450, "enduit_sable": 460, "enduit_bleu": 470}[nom]
        lot.bloc(nom, [(6, enduit(g, c, e, delave=0.5)), (6, enduit(g + 1, c, e, delave=0.5)), (1, enduit(g + 2, c, e, delave=0.5, traits=1))], espace=H)
        q = {"enduit_blanc": (208, 195, 170), "enduit_ocre": (196, 158, 118), "enduit_sable": (192, 168, 130), "enduit_bleu": (190, 180, 160)}[nom]
        lot.bloc(nom + "_use", [(3, enduit(g + 3, c, e, delave=0.7, trou=(0.24, 0), couche=q)), (3, enduit(g + 4, c, e, delave=0.7, trou=(0.16, 0), couche=q, traits=1)),
                                (2, enduit(g + 5, c, e, delave=0.8, trou=(0.40, 0.17), couche=q))], espace=H, miroir=True)


def dessiner(lot):
    pierres(lot)
    briques(lot)
    nus(lot)
    enduits(lot)
