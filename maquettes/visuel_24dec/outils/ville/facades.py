"""Façades : briques, pierres, enduits peints et leurs parties abîmées.

Chaque lieu garde sa matière et sa couleur d'aujourd'hui, en plus clair, plus net et plus vivant. Sur la carte, les constructeurs ont mélangé
dans un même mur un bloc principal et des blocs « abîmés », par carrés d'un mètre (comptés sur la vraie carte, voir le compte rendu) : brique
blanche avec brique claire et ocre, enduit rouge avec brique grise, enduits avec bétons gris et noir. Ces blocs ont donc ici les mêmes rangs de
briques et des lambeaux d'enduit sur les bords : le carré se lit comme un enduit tombé."""
import numpy as np
import scipy.ndimage as nd

from atelier import (K, appareil, cellules, champ, coulures, creux, degrade, eclat, entaille, fenetre, grain, lin, lisse, melange, net, oklab, ombre, rampe, reduire,
                     regler, rvb, srgb, tons)

N = 32
G = N * K
MOUSSE = degrade((116, 124, 74), 0.11, 0.008)
ACCROCHE = (190, 176, 152)                                               # enduit gris-beige sous la peinture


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
    m = int(larg * 1.3) + 4
    for y, x, w, _ in pts:
        i, j = np.arange(int(y) - m, int(y) + m + 1), np.arange(int(x) - m, int(x) + m + 1)
        d = np.hypot(i[:, None] + 0.5 - y, j[None, :] + 0.5 - x)
        q = np.ix_(i % n, j % n)
        t[q] = np.maximum(t[q], np.clip(w + 0.5 - d, 0, 1))
    for _ in range(branches):
        y, x, w, a = pts[int(r.uniform(0.25, 0.75) * len(pts))]
        t = np.maximum(t, fissure(r, n, (y, x), a + r.choice((-1, 1)) * r.uniform(0.6, 1.2), long * r.uniform(0.25, 0.45), larg * 0.8, remous, 0))
    return t


def patiner(r, img, force=1.0, coups=1.0):
    """Vieille pierre : grandes taches d'eau et de fumée qui passent d'une pierre à l'autre, coulures, éclats et petits trous. Tout s'efface au
    bord du bloc : les variantes se touchent sans raccord."""
    w = fenetre(G, 44)
    q = oklab(img)
    t = 0.75 * champ(r, G, 20, 15) + 0.55 * champ(r, G, 34) + 0.35 * champ(r, G, 8)
    q[..., 0] += force * (0.020 * t * w - 0.030 * coulures(r, G, 4, (70, 160), (6, 15)) * w)
    q[..., 2] += force * 0.0035 * champ(r, G, 24) * w
    img = rvb(q)
    f = champ(r, G, 5.5) + 0.35 * champ(r, G, 2.4)                        # éclats : creux sombres, lèvre claire en bas à droite
    k = lisse(2.0, 2.35, f / f.std()) * coups
    img = eclat(img, 1 - 0.26 * k + 0.14 * np.clip(np.roll(k, (5, 5), (0, 1)) - k, 0, 1))
    return img


def graver(img, t, force=0.46):
    """Fissure : trait sombre et filet clair sur sa lèvre basse."""
    return eclat(eclat(img, 1 - force * t), 1 + 0.12 * np.clip(np.roll(t, (4, 4), (0, 1)) - t, 0, 1))


# ------------------------------------------------------------------------------------------------ briques et pierres
def maconnerie(g, rangs=8, par_rang=4, palette=(), mortier=(160, 146, 124), joint=8, arrondi=6, poids=None, ecart=0.022, gr=0.018, photo=("Bricks101", 0.4), haut=7.0,
               force=0.55, decal=0.5, gigue=0.0, hauteurs=None, plan=0, mousse=0.0, usure=0.0, nb=36, nettete=0.35, creux_=0.10, sobres=None, restes=None, suie=0.0,
               fentes=0, ondule=0.0, creuse=0.0, bosses=0.5, ton_joint=0.8, ciment=0.0, patine=0.0):
    """Couleur par brique, grain photo, arêtes, joints en creux. Une brique à cheval sur deux blocs a la même couleur dans toutes les variantes,
    prise dans les « sobres » premiers tons : rien de voyant ne se répète à chaque bloc."""
    num, d, u, v, bord = (np.roll(a, (K // 2, K // 2), (0, 1)) for a in appareil(G, rangs, par_rang, decal, joint, arrondi, gigue, 500 + plan, hauteurs, ondule, creuse))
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
    q[..., 2] += 0.0025 * np.clip(t, -1.2, 1.2)
    ph = grain(photo[0], G, photo[1], (r.random(), r.random()), rayon=10)
    q[..., 0] += gr * (0.7 * ph + 0.6 * champ(r, G, 3.5) + 0.35 * (v - 0.5) * -2)
    img = rvb(q)
    h = haut * lisse(0, arrondi + 2, d) + bosses * champ(r, G, 3) + 2.0 * bosses * champ(r, G, 8) * lisse(2, 14, d)
    img = eclat(img, ombre(h, force, 1.3))
    m = lisse(1.2, -1.2, d)
    mor = rampe(0.8 * champ(r, G, 3.0) + ton_joint * champ(r, G, 9), degrade(mortier, 0.06, 0.006))
    img = melange(img, mor, m)
    img = eclat(img, creux(h, 6, creux_))
    if patine:
        img = patiner(r, img, patine)
    if usure:                                                            # briques érodées ou manquantes, loin des bords
        e = (r.random(k) < usure)[num] & ~bord
        img = melange(img, eclat(mor, 0.80 + 0.06 * champ(r, G, 5)), lisse(0, 8, d) * e * 0.9)
    if fentes:
        f = np.zeros((G, G))
        for _ in range(fentes):
            f = np.maximum(f, fissure(r, G, (r.uniform(20, 70), r.uniform(50, 200)), np.pi / 2 + r.uniform(-0.8, 0.8), r.uniform(150, 220), 3.0, 0.8, 2))
        img = graver(img, f)
    if ciment:                                                           # reprise au ciment : une tache libre au milieu du bloc, fendue
        f = champ(r, G, 24, 30) + 0.5 * champ(r, G, 9) + 0.2 * champ(r, G, 3)
        f = f / f.std() + 2.4 * fenetre(G, 90) - 5.0 * (1 - fenetre(G, 34))
        w = lisse(-0.05, 0.05, f - np.quantile(f, 1 - ciment))
        o = np.clip(np.roll(w, (4, 4), (0, 1)) - w, 0, 1)
        cim = rampe(0.7 * champ(r, G, 3.4) + 0.6 * champ(r, G, 13), degrade((150, 145, 133), 0.055, 0.006))
        fi = fissure(r, G, (r.uniform(40, 80), r.uniform(80, 170)), np.pi / 2 + r.uniform(-0.5, 0.5), 210, 2.8, 0.7, 2)
        img = melange(eclat(img, 1 - 0.34 * nd.gaussian_filter(o, 1.0, mode="wrap")), graver(eclat(cim, ombre(1.2 * champ(r, G, 7), 0.5, 1.0)), fi, 0.42), w)
    if suie:
        img = eclat(img, 1 - suie * lisse(-0.6, 1.4, champ(r, G, 24) * fenetre(G, 60) + 0.4))
    if restes:                                                           # lambeaux d'enduit accrochés aux bords
        y, x = np.mgrid[0:G, 0:G] + 0.5
        f = np.full((G, G), -9.0)
        for cote, f_ in restes.items():
            f = np.maximum(f, f_ - {"h": y, "b": G - y, "g": x, "d": G - x}[cote] / G * 4.2)
        f = f + 0.42 * champ(r, G, 15) + 0.22 * champ(r, G, 6) + 0.10 * champ(r, G, 2.6)
        w = lisse(-0.05, 0.05, f)
        en = rampe(0.7 * champ(r, G, 4) + 0.5 * champ(r, G, 12), degrade(ACCROCHE, 0.05, 0.008))
        o = nd.gaussian_filter(np.clip(np.roll(w, (4, 4), (0, 1)) - w, 0, 1), 1.0, mode="wrap")         # épaisseur de l'enduit : ombre portée
        img = melange(eclat(img, 1 - 0.40 * o), eclat(en, 1 + 0.12 * np.clip(w - np.roll(w, (4, 4), (0, 1)), 0, 1)), w)
    if mousse:
        z = lisse(0.2, 1.3, champ(r, G, 13) + 0.7 * lisse(3, -3, d)) * fenetre(G, 20) * mousse
        img = melange(img, rampe(champ(r, G, 3.5), MOUSSE), z)
    return tons(net(reduire(img, N), nettete), nb)


def moellons(g, nb, palette, mortier, poids=None, joint=3.4, arrondi=11, aplati=1.35, plan=0, photo=("Bricks102", 0.3), gr=0.017, ecart=0.016, haut=6.0, mousse=0.0, sobres=2, nb_tons=42,
             n=N, ton_joint=1.4, creux_=0.06, patine=0.8):
    """Mur de pierres tout-venant, sans rangs, à joints beurrés."""
    num, d, u, v, bord = cellules(G, nb, g, plan, aplati)
    d = d - joint / 2 - 1.8 * champ(3200 + plan, G, 9) - 1.0 * champ(3250 + plan, G, 3.5)
    r, c = np.random.default_rng(g), np.random.default_rng(3300 + plan)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in palette])
    w = np.array(poids or [1] * len(P), float)
    ic = c.choice(len(P), k, p=(w * (np.arange(len(P)) < sobres)) / (w * (np.arange(len(P)) < sobres)).sum())
    ip = r.choice(len(P), k, p=w / w.sum())
    q = P[np.where(bord, ic[num], ip[num])] + 0
    q[..., 0] += ecart * np.where(bord, 0.5 * c.normal(0, 1, k)[num], np.clip(r.normal(0, 1, k), -1.7, 1.7)[num])
    q[..., 0] += gr * (0.7 * grain(photo[0], G, photo[1], (r.random(), r.random()), rayon=10) + 0.6 * champ(r, G, 3.4)) - 0.016 * v
    h = haut * lisse(0, arrondi, d) + 1.0 * champ(r, G, 4) + 1.6 * champ(r, G, 9)
    img = eclat(rvb(q), ombre(h, 0.55, 1.3))
    mor = rampe(0.8 * champ(r, G, 3) + ton_joint * champ(r, G, 9), degrade(mortier, 0.06, 0.006))
    img = patiner(r, eclat(melange(img, mor, lisse(1.2, -1.2, d)), creux(h, 6, creux_)), patine)
    if mousse:
        z = lisse(0.1, 1.2, champ(r, G, 12) + 0.8 * lisse(4, -3, d)) * mousse
        img = melange(img, rampe(champ(r, G, 3.5), MOUSSE), z)
    return tons(net(reduire(img, n), 0.4), nb_tons)


# ------------------------------------------------------------------------------------------------ enduits peints
def enduit(g, couleur, ecart=0.040, stries=0.5, froid=0.008, delave=0.0, matiere=("PaintedPlaster012", 0.55), trou=None, couche=None, traits=0, coule=0.0,
           sale=(0.86, 0.80, 0.70), nb=22, eclats=None):
    """Mur enduit et peint : très calme (il se répète cent fois) ; les accidents sont dans les variantes.
    trou : (part de la surface écaillée, part où la brique est à nu) ; couche : ton de l'enduit d'accroche sous la peinture ;
    eclats : part de la surface en petits éclats de peinture, au milieu du bloc (jamais coupés par son bord, donc pas de tache carrée sur un grand mur)."""
    r = np.random.default_rng(g)
    w = fenetre(G, 70)
    v = 0.60 * grain(matiere[0], G, matiere[1], (r.random(), r.random()), rayon=9) + 0.45 * champ(r, G, 4.2)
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
        img = srgb(lin(img) * (1 - coule * c[..., None] * (1 - np.array(sale))))
    for _ in range(traits):
        img = graver(img, fissure(r, G, (r.uniform(20, 60), r.uniform(60, 190)), np.pi / 2 + r.uniform(-0.5, 0.5), r.uniform(150, 210), 2.4, 0.5, 1), 0.34)
    if eclats:
        i = (np.arange(G) + 0.5) / G - 0.5
        d = np.hypot(i[:, None] * r.uniform(1.0, 1.5) - r.uniform(-0.08, 0.08), i[None, :] * r.uniform(1.0, 1.5) - r.uniform(-0.08, 0.08))
        f = champ(r, G, 15) + 0.40 * champ(r, G, 6) + 0.15 * champ(r, G, 2.6)
        f = f / f.std() - 4.5 * lisse(0.16, 0.44, d)
        k = lisse(-0.04, 0.04, f - np.quantile(f, 1 - eclats))
        img = entaille(img, None, k, rampe(0.8 * champ(r, G, 4) + 0.5 * champ(r, G, 11), degrade(couche or ACCROCHE, 0.040, 0.008)), 3)
    if trou is not None:
        accroche = rampe(0.8 * champ(r, G, 4) + 0.5 * champ(r, G, 11), degrade(couche or ACCROCHE, 0.055, 0.008))
        f = champ(r, G, 28, 34) + 0.42 * champ(r, G, 9) + 0.18 * champ(r, G, 3.2)                      # écailles : grandes formes libres
        f = f / f.std() - 5.0 * (1 - fenetre(G, 30))
        k = lisse(-0.04, 0.04, f - np.quantile(f, 1 - trou[0]))
        img = entaille(img, None, k, accroche, 4)
        if trou[1]:                                                      # au cœur de l'écaille, la brique
            b = lisse(-0.04, 0.04, f + 0.5 * champ(r, G, 7) - np.quantile(f, 1 - trou[1]))
            img = entaille(img, None, b * k, briques_nues(g + 3), 4)
    return tons(net(reduire(img, N), 0.30), nb)


BRIQUE_NUE = [(150, 98, 75), (162, 110, 84), (137, 88, 70), (170, 124, 96), (124, 84, 70)]


def briques_nues(g):
    """Brique de chantier sous l'enduit, en grand : les rangs sont ceux de tous les murs de brique."""
    num, d, u, v, bord = (np.roll(a, (K // 2, K // 2), (0, 1)) for a in appareil(G, 8, 4, 0.5, 8, 5, 0.0, 777, None, 1.4, 1.0))
    r, c = np.random.default_rng(g), np.random.default_rng(778)
    k = int(num.max()) + 1
    P = np.array([oklab(np.array(q, float)) for q in BRIQUE_NUE])
    i = np.where(bord, c.integers(0, len(P), k)[num], r.integers(0, len(P), k)[num])
    q = P[i] + 0
    q[..., 0] += 0.02 * (0.7 * grain("Bricks097", G, 0.4, (r.random(), r.random()), rayon=10) + 0.6 * champ(r, G, 3.5))
    img = eclat(rvb(q), ombre(6 * lisse(0, 7, d), 0.5, 1.2))
    return melange(img, rampe(champ(r, G, 3.4), degrade((168, 151, 126), 0.05, 0.006)), lisse(1.2, -1.2, d))


# ------------------------------------------------------------------------------------------------ blocs de la carte
# pierre taillée des soubassements, garages et murets : gris-beige ; rangs et pierres de tailles inégales, joints fins, tantôt pleins, tantôt creusés
PIERRE = dict(palette=[(146, 139, 126), (140, 135, 124), (152, 144, 129), (136, 133, 126), (143, 134, 118)], poids=[5, 4, 3, 2, 2], sobres=2, mortier=(114, 107, 94), rangs=4,
              par_rang=[2, 3, 2, 2], decal=[0.0, 0.30, 0.55, 0.18], gigue=0.20, hauteurs=[1.05, 0.78, 1.22, 0.95], joint=4.6, arrondi=8, photo=("Bricks076A", 0.30), gr=0.015,
              ecart=0.013, haut=5.0, force=0.5, ondule=2.2, creuse=2.0, bosses=0.75, ton_joint=1.6, creux_=0.06, nettete=0.45, patine=0.8, plan=1, nb=44)
# vieux mur de grosses pierres : gris-beige, quelques pierres plus froides ou plus chaudes
VIEUX = dict(palette=[(140, 134, 122), (133, 129, 119), (145, 139, 126), (133, 131, 123), (145, 138, 124)], poids=[5, 4, 3, 2, 1], sobres=2, mortier=(104, 98, 87),
             rangs=3, par_rang=[2, 2, 3], decal=[0.0, 0.42, 0.74], gigue=0.22, hauteurs=[1.0, 1.22, 0.80], joint=5.4, arrondi=11, photo=("Bricks076A", 0.35), gr=0.017, ecart=0.015,
             haut=6.5, force=0.5, ondule=3.0, creuse=2.3, bosses=0.9, ton_joint=1.6, creux_=0.08, nettete=0.45, patine=0.9, plan=3, nb=44)


def pierres(lot):
    lot.bloc("stone_bricks", [(4, maconnerie(101, **PIERRE)), (4, maconnerie(102, **PIERRE)), (4, maconnerie(105, **PIERRE)), (1, maconnerie(103, mousse=0.45, **PIERRE)),
                              (1, maconnerie(104, fentes=1, **PIERRE))])
    lot.bloc("mossy_stone_bricks", [(1, maconnerie(111, mousse=1.0, **PIERRE)), (1, maconnerie(112, mousse=1.0, **PIERRE))])
    lot.bloc("clay", [(4, maconnerie(2012, **VIEUX)), (4, maconnerie(2016, **VIEUX)), (4, maconnerie(2009, **VIEUX)), (1, maconnerie(2016, mousse=0.5, **VIEUX))])
    do = dict(palette=[(160, 141, 111), (152, 134, 106), (170, 152, 122), (143, 128, 105), (170, 154, 126)], poids=[4, 3, 3, 2, 1], sobres=2, mortier=(124, 112, 91), rangs=4,
              par_rang=[3, 2, 3, 2], decal=[0.0, 0.3, 0.55, 0.1], gigue=0.18, hauteurs=[1.0, 1.2, 0.9, 1.1], joint=5.0, arrondi=10, photo=("Bricks102", 0.35), gr=0.016,
              ecart=0.018, haut=6, plan=4, ondule=2.8, creuse=2.0, bosses=0.8, creux_=0.08, nettete=0.45, patine=0.7, ton_joint=1.5)
    lot.bloc("brown_concrete", [(1, maconnerie(2012, **do)), (1, maconnerie(2015, **do))])
    so = dict(palette=[(103, 101, 95), (111, 108, 100), (96, 95, 91), (119, 113, 101)], poids=[4, 3, 3, 1], sobres=1, mortier=(86, 83, 75), rangs=3, par_rang=[2, 2, 2],
              decal=[0.2, 0.6, 0.05], gigue=0.14, joint=5.2, arrondi=11, photo=("Bricks076A", 0.35), gr=0.017, ecart=0.016, haut=7, plan=5, ondule=3.4, creuse=2.4, bosses=1.3, creux_=0.08, nettete=0.4,
              patine=0.8, ton_joint=1.4)
    lot.image("minecraft/textures/block/acacia_planks", maconnerie(141, **so))


def tout_venant(lot):
    """Pierre brute : murs d'église et de château (granit), murets et vieilles maisons (pierre taillée), parfois avec de la mousse."""
    gr = dict(nb=26, palette=[(163, 148, 122), (154, 139, 115), (172, 158, 133), (146, 134, 114), (147, 139, 123), (178, 160, 128)], poids=[5, 4, 3, 3, 1, 1], mortier=(150, 137, 114), plan=1)
    lot.bloc("granite", [(1, moellons(151, **gr)), (1, moellons(152, **gr)), (1, moellons(153, **gr))])
    co = dict(nb=22, palette=[(138, 133, 122), (129, 125, 116), (147, 141, 128), (122, 121, 117), (152, 142, 122)], poids=[5, 4, 3, 2, 1], mortier=(110, 105, 94), plan=2, aplati=1.2)
    # tirages choisis un par un : aucune pierre plus claire ou plus sombre que les autres, sinon elle fait un motif sur toute la rue
    lot.bloc("cobblestone", [(1, moellons(2012, **co)), (1, moellons(2008, **co)), (1, moellons(2000, mousse=0.35, **co))])
    lot.image("minecraft/textures/block/mossy_cobblestone", moellons(171, mousse=1.0, n=16, nb_tons=26, **{**co, "nb": 12, "plan": 3}))


BLANC = [(224, 216, 197), (219, 210, 190), (229, 222, 205), (213, 205, 187)]
PAILLE = [(195, 176, 143), (187, 167, 133), (203, 186, 154), (178, 159, 127)]
OCRE = [(178, 151, 108), (170, 142, 101), (187, 161, 119), (161, 135, 98)]
# mêmes rangs pour toutes les briques : dans un mur mélangé, elles se suivent d'un bloc à l'autre
RANGS = dict(rangs=8, par_rang=4, joint=7, arrondi=5, photo=("Bricks101", 0.4), haut=5.5, ondule=1.3, creuse=1.0)


def briques(lot):
    """Brique blanche, claire et ocre sont mélangées dans les mêmes murs : c'est la même brique, peinte puis écaillée. Quelques briques nues dans
    la blanche, quelques briques encore peintes dans les autres."""
    rg = dict(palette=[(148, 98, 79), (139, 90, 74), (160, 110, 87), (124, 84, 73), (168, 123, 98)], poids=[4, 4, 3, 2, 1], sobres=3, mortier=(160, 147, 126), **RANGS)
    lot.bloc("gray_terracotta", [(7, maconnerie(201, **rg)), (7, maconnerie(202, **rg)), (1, maconnerie(203, usure=0.10, **rg)), (1, maconnerie(204, usure=0.14, **rg))])
    bl = dict(sobres=3, mortier=(197, 187, 165), ecart=0.009, **RANGS)
    m = BLANC + [(212, 200, 174), (206, 192, 165)]                       # à peine plus chaudes : des briques ocre dans la blanche faisaient des taches
    lot.bloc("white_terracotta", [(5, maconnerie(211, palette=BLANC, **bl)), (4, maconnerie(212, palette=m, poids=[5, 5, 4, 3, 1, 1], **bl)), (2, maconnerie(213, palette=m, poids=[5, 5, 4, 3, 2, 2], **bl))])
    ab = dict(palette=[(224, 216, 197), (219, 210, 190), (212, 194, 172), (204, 183, 160)], poids=[6, 6, 2, 1], sobres=2, mortier=(192, 181, 158), ecart=0.012, **RANGS)
    lot.bloc("lime_concrete", [(1, maconnerie(216, usure=0.06, **ab)), (1, maconnerie(217, usure=0.06, **ab)), (1, maconnerie(218, **ab))])
    pa, m = dict(sobres=3, mortier=(174, 160, 136), ecart=0.013, **RANGS), PAILLE + [(211, 196, 167), (206, 190, 160)]
    lot.bloc("red_terracotta", [(6, maconnerie(221, palette=PAILLE, **pa)), (5, maconnerie(222, palette=m, poids=[6, 6, 5, 4, 1, 1], **pa)), (1, maconnerie(223, palette=m, poids=[3, 3, 2, 2, 2, 2], **pa))])
    oc, m = dict(sobres=3, mortier=(160, 146, 120), ecart=0.014, **RANGS), OCRE + [(187, 163, 124), (184, 158, 117)]
    lot.bloc("green_terracotta", [(6, maconnerie(231, palette=OCRE, **oc)), (5, maconnerie(232, palette=m, poids=[6, 6, 5, 4, 1, 1], **oc)), (1, maconnerie(233, palette=m, poids=[3, 3, 2, 2, 2, 2], **oc))])
    b2 = dict(palette=[(120, 96, 83), (112, 88, 78), (130, 105, 90), (104, 85, 78)], sobres=3, mortier=(127, 116, 101), ecart=0.016, **RANGS)
    lot.bloc("nether_wart_block", [(1, maconnerie(241, **b2)), (1, maconnerie(242, mousse=0.35, **b2))])


def trous(g, restes=None, sombre=1.0, **o):
    """Brique à nu sous un enduit tombé (mêmes rangs partout), avec des lambeaux d'enduit sur certains bords."""
    q = dict(RANGS, photo=("Bricks097", 0.4), haut=6, palette=[tuple(int(v * sombre) for v in c) for c in BRIQUE_NUE], poids=[4, 3, 3, 2, 2], sobres=3, plan=0,
             mortier=tuple(int(v * (0.5 + 0.5 * sombre)) for v in (157, 142, 119)), usure=0.10)
    return maconnerie(g, restes=restes, **{**q, **o})


def mortier(g, creuse=False):
    """Enduit d'accroche : gris-beige, taloché, quelques manques."""
    r = np.random.default_rng(g)
    v = 0.6 * grain("PaintedPlaster015", G, 0.5, (r.random(), r.random()), rayon=12) + 0.55 * champ(r, G, 5) + 0.5 * champ(r, G, 20) * fenetre(G, 60)
    img = eclat(rampe(v, degrade((156, 146, 128), 0.065, 0.008)), ombre(1.6 * champ(r, G, 6), 0.5, 1.0))
    if creuse:
        i = (np.arange(G) + 0.5) / G - 0.5                                # au milieu du bloc, jamais coupé par son bord
        f = champ(r, G, 18, 24) + 0.5 * champ(r, G, 8) + 0.2 * champ(r, G, 3)
        f = f / f.std() - 4.5 * lisse(0.18, 0.46, np.hypot(i[:, None], i[None, :]))
        img = entaille(img, None, lisse(-0.04, 0.04, f - np.quantile(f, 0.90)), briques_nues(g + 1), 4)
    return tons(net(reduire(img, N), 0.3), 26)


def nus(lot):
    """Les carrés « abîmés » des façades : la brique et le mortier sous l'enduit."""
    from rues import chape
    sol = [(1, chape(371, (124, 117, 105), "Concrete032", 0.5, 0.07)), (1, chape(372, (124, 117, 105), "Concrete032", 0.5, 0.07, traits=1))]
    plafond = "heralisz_utils:block/ville/gray_concrete_plafond"
    lot.bloc("gray_concrete", sol, tours=True, dessous=chape(373, (134, 126, 113), "Concrete048", 0.5, 0.055), cotes=[(6, trous(301)), (6, trous(305, None, usure=0.18)), (1, trous(302, None, usure=0.24)), (1, trous(303, None, usure=0.14))], fois=2)
    lot.bloc("light_blue_terracotta", [(1, chape(374, (120, 112, 99), "Concrete032", 0.5, 0.07))], tours=True, dessous=plafond, cotes=[(6, trous(312, None, 0.95, usure=0.22)), (1, trous(311, None, 0.95, usure=0.18)), (1, trous(313, None, 0.95))], fois=2)
    lot.bloc("black_concrete", [(5, mortier(321)), (5, mortier(322)), (1, mortier(323, True))])


def enduits(lot):
    ro = (156, 98, 84)                                                   # rouge passé
    lot.bloc("purple_concrete", [(7, enduit(401, ro, delave=0.8)), (7, enduit(402, ro, delave=0.8)), (2, enduit(403, ro, delave=1.0, traits=1)), (1, enduit(404, ro, delave=0.8, eclats=0.040, couche=(169, 114, 100)))])
    cr = (229, 216, 200)                                                 # crème à peine rosé
    lot.bloc("white_concrete", [(7, enduit(411, cr, 0.030)), (7, enduit(412, cr, 0.030)), (2, enduit(413, cr, 0.030, traits=1)), (1, enduit(414, cr, 0.030, eclats=0.045, couche=(216, 202, 183)))])
    sa = (196, 180, 149)                                                 # sable
    lot.bloc("orange_concrete", [(5, enduit(421, sa, 0.032)), (5, enduit(422, sa, 0.032)), (1, enduit(423, sa, 0.032, traits=1))])
    oc = (176, 137, 108)                                                 # ocre rosé des façades de couleur : c'étaient des carreaux d'un mètre, on voyait de grands carrés
    lot.bloc("light_gray_terracotta", [(6, enduit(481, oc, 0.034, delave=0.7)), (6, enduit(482, oc, 0.034, delave=0.7)), (1, enduit(483, oc, 0.034, delave=0.7, traits=1))])
    H = "heraliz_decors"
    for g, nom, c, e, q in ((440, "enduit_blanc", (235, 228, 212), 0.024, (221, 213, 195)), (450, "enduit_ocre", (199, 129, 84), 0.036, (196, 141, 101)),
                            (460, "enduit_sable", (217, 191, 148), 0.030, (204, 180, 140)), (470, "enduit_bleu", (112, 149, 184), 0.036, (142, 160, 176))):
        lot.bloc(nom, [(6, enduit(g, c, e, delave=0.5)), (6, enduit(g + 1, c, e, delave=0.5)), (1, enduit(g + 2, c, e, delave=0.5, traits=1))], espace=H)
        # « usé » : le même ton que l'enduit neuf (les deux sont mêlés dans un mur, un ton différent ferait des carrés), une fissure ou un petit éclat pâle ;
        # ni grande écaille ni brique à nu, qui revenaient à l'identique sur tout le mur
        d = tuple(int(0.5 * x + 0.5 * y) for x, y in zip(c, q))
        lot.bloc(nom + "_use", [(8, enduit(g + 3, c, e, delave=0.5, eclats=0.030, couche=d)), (8, enduit(g + 4, c, e, delave=0.5, traits=1)),
                                (8, "heralisz_utils:block/ville/%s_2" % nom), (1, enduit(g + 5, c, e, delave=0.5, traits=1, eclats=0.055, couche=q))], espace=H, miroir=True)


def dessiner(lot):
    pierres(lot)
    tout_venant(lot)
    briques(lot)
    nus(lot)
    enduits(lot)
