"""Démembrement, deuxième version : « on détruit l'endroit précis ».

Le corps est coupé en 31 morceaux ; chaque morceau a quatre états (intact, creusé, os à nu, parti). Une blessure est une forme posée
sur un os (une boule, un pavé) : tout ce qui est dedans est peint en chair à vif (creusé) ou enlevé (os à nu, parti), sur toutes les
boîtes de cet os ; dessous, des boîtes du dedans (cervelle, côtes, tripes, os) se voient par les trous. Ici tout est calculé une fois
par image ; en jeu, chaque état serait un modèle déjà prêt (voir PLAN_DEMEMBREMENT.md).
"""
from demembre import *
from outils3 import *
from moteur2 import _quads

BASE = 96                                                                       # faces du zombie d'essai intact


# ------------------------------------------------------------------------------------------------ outils
def _points(b, quad):
    ff, O, A, Bb, N = quad
    h, w = b.img[ff].shape[:2]
    u, v = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h
    P = np.array(O, float) + u[None, :, None] * np.array(A, float) + v[:, None, None] * np.array(Bb, float)
    if any(b.r):
        P = (P - b.piv) @ rot(*b.r).T + b.piv
    return P[..., 0], P[..., 1], P[..., 2]


def blesser(B, os_, f, g, trou=True, rug=.9, noms=None, sauf=()):
    """Blessure sur toutes les boîtes d'un os : bord noirci, bourrelet de chair ; dedans, un trou (trou=True) ou de la chair à vif peinte."""
    for b in B:
        if b.os != os_ or (noms and b.nom not in noms) or b.nom in sauf:
            continue
        b.img = dict(b.img)
        for q in _quads(b):
            if not b.faces & q[0]:
                continue
            im = b.img[q[0]].copy()
            x, y, z = _points(b, q)
            d = f(x, y, z) + rug * 2 * bruit3(x, y, z, g, .5) + .45 * bruit3(x, y, z, g + 1, 1.9, 2)
            if b.lueur:
                im[..., 3] = np.where(d < .5, 0, im[..., 3]); b.img[q[0]] = im
                continue
            im[..., :3] *= 1 - .5 * doux(1.5, .4, d)[..., None]
            for a0, a1, col, k in ((.62, .26, c255(92, 32, 27), .95), (.28, .04, c255(30, 9, 10), .92)):
                a = (doux(a0, a1, d) * k)[..., None]
                im[..., :3] = im[..., :3] * (1 - a) + col * a
            if trou:
                im[..., 3] = np.where(d < 0, 0, im[..., 3])
            else:
                n = bruit3(x, y, z, g + 2, 1.5, 3)
                p = doux(0, -1.1, d)[..., None]
                col = (c255(112, 40, 34) * (1 - p) + c255(38, 11, 12) * p) * (1 + 1.5 * n)[..., None]
                col = np.where((np.abs(bruit3(x, y, z, g + 3, 2.6, 2)) < .016)[..., None], c255(150, 124, 100), col)      # filets de tendon
                im[..., :3] = np.where((d < 0)[..., None], col, im[..., :3])
            b.img[q[0]] = im
    return B


def enfants(os_):
    out, encore = set(), True
    while encore:
        encore = False
        for n, (par, _) in OS.items():
            if (par == os_ or par in out) and n not in out:
                out.add(n); encore = True
    return out


def couper(B, os_, y, g, larg=3., bout=.9):
    """Le membre part à la hauteur y de cet os : tout ce qui est plus bas disparaît, un bout d'os cassé dépasse."""
    blesser(B, os_, pave((-30, y, -30), (30, 90, 30)), g, rug=.3)
    bas = enfants(os_)
    B[:] = [b for b in B if b.os not in bas]
    B += moignon(os_, g, y, y + bout, larg_=larg)
    return B


def sans(B, *os_, noms=()):
    B[:] = [b for b in B if b.os not in os_ and b.nom not in noms]
    return B


def dedans_tete(B, g, f=None):
    def p(t):
        cervelle(g)(t)
        t.tour.pose(doux(3.0, 3.9, t.tour.y), c255(70, 24, 22), .92)
    B.append(noyau("tete", -2.9, -7.3, -3.0, 5.8, 6.1, 6., p, f, g + 5, faces=COTES | DESSUS, nom="cervelle"))
    return B


def dedans_torse(B, g, f=None, cage=True, ventre=True):
    if cage:
        t = cotes_t(7., 6.8, 3.6, g)
        if f is not None:
            mordre(t, (-3.5, -11.2, -1.8), f, g + 6, chair=False)
        B.append(Bt("torse", -3.5, -11.2, -1.8, t.w, t.h, t.d, fin(t), COTES, nom="cotes"))
        c = coeur_t(5.8, 6.4, 2.2, g + 1)
        B.append(Bt("torse", -2.9, -11., -1.1, c.w, c.h, c.d, fin(c), COTES, nom="dedans"))
    if ventre:
        B.append(noyau("torse", -3.2, -4.5, -1.6, 6.4, 4.6, 3.2, tripes(g + 2, .85), f, g + 7, faces=COTES, nom="tripes"))
    B.append(vertebres(11.4, g + 3, y=-11.3, z=.3))
    return B


def os_barre(B, os_, y0, y1, g, l=1.2):
    t = nu(l, y1 - y0, l * .8)
    os2(t, g, .6, .3, .4)
    z = t.tour
    z.pose(doux(.9, .1, np.minimum(z.y, t.h - z.y)), c255(70, 22, 20), .75)
    B.append(Bt(os_, -l / 2, y0, -l * .4, t.w, t.h, t.d, fin(t), COTES, nom="os"))
    return B


# ------------------------------------------------------------------------------------------------ protections
def casque(B, g, impacts=(), sol=None):
    t = nu(8.75, 4.8, 9.)
    dur(t, c255(98, 100, 74), g, .55, .5, .2)
    z = t.tour
    z.fonce((z.y > t.h - .6) * 1., .62)                                         # le rebord
    z.pose((np.abs(z.y - 2.9) < .32) * 1., c255(54, 50, 38), .9)                # la sangle du filet
    for q in t.zones:
        q.fonce((np.abs(frac(q, g + 9, 1.1, 1.1, 2)) < .02) * 1., .75)          # mailles
    for (x, y, r) in impacts:
        e = ellipse(z, x, y, r, r * .85, 0, .2)
        z.pose(ellipse(z, x, y, r * 2.2, r * 1.9, 0, .5), c255(34, 36, 30), .7)
        z.pose(ellipse(z, x, y, r * 1.35, r * 1.2, 0, .2), c255(176, 178, 168), .9)
        z.pose(e, c255(14, 13, 12))
        for k in range(5):                                                      # fêlures
            a = k * 1.3 + x
            z.pose(trait(z, x, y, x + np.cos(a) * r * 3.2, y + np.sin(a) * r * 2.6, .09), c255(24, 26, 22), .9)
    if sol is None:
        B.append(Bt("tete", -4.375, -8.75, -4.5, t.w, t.h, t.d, fin(t), COTES | DESSUS, nom="casque"))
    else:
        B.append(Bt("monde", sol[0], SOL - 4.9, sol[1], t.w, t.h, t.d, fin(t), COTES | DESSUS, r=(.0, .7, 2.75), piv=(sol[0] + 4.4, SOL - 2.5, sol[1] + 4.5), nom="casque"))
    return B


def gilet(B, g, impacts=()):
    t = nu(8.9, 7.8, 5.6)
    dur(t, c255(92, 98, 70), g, .6, .2, .1)
    z = t.tour
    for (x0, y0, x1, y1) in ((-3.6, 4.6, -1.4, 7.2), (-1.1, 4.6, 1.1, 7.2), (1.4, 4.6, 3.6, 7.2)):       # poches
        z.pose(rect(z, x0, y0, x1, y1, .05, .1), c255(66, 72, 50), .95); z.fonce(rect(z, x0, y0, x1, y0 + .35, .05, .1), .7)
    z.fonce((np.abs(z.y - 1.2) < .14) * 1., .6); z.fonce((np.abs(z.y - 4.1) < .14) * 1., .6)
    for (x, y, r) in impacts:
        z.pose(ellipse(z, x, y, r * 2., r * 1.8, 0, .5), c255(26, 28, 22), .75)
        z.pose(ellipse(z, x, y, r * 1.2, r * 1.1, 0, .2), c255(150, 152, 150), .9)                         # la plaque, dessous
        z.pose(ellipse(z, x, y, r * .6, r * .55, 0, .2), c255(14, 13, 12))
    B.append(Bt("torse", -4.45, -11.5, -2.8, t.w, t.h, t.d, fin(t), COTES | DESSUS, nom="gilet"))
    return B


# ------------------------------------------------------------------------------------------------ les blessures
COIN = boule((3.5, -7.7, -3.5), 3.2)
ORBITE = boule((1.75, -4.25, -4.), (1.75, 1.6, 2.2))
DESSUS_T = pave((-30, -30, -30), (30, -6.2, 30))
MOITIE = pave((.5, -30, -30), (30, -1.4, 30))
ARRIERE_T = boule((-.6, -4.8, 4.3), (3.2, 3., 2.8))
FRONT = boule((-1.3, -6.7, -3.9), (2.1, 1.1, 1.2))
JOUE = boule((-3.7, -2.6, -2.), (1.2, 1.9, 2.2))

POITRINE = boule((1.7, -8., -2.6), (2.5, 2.6, 1.9))
VENTRE = boule((-.4, -3.3, 0), (2.3, 2.2, 6.))
FLANC = boule((4.7, -4.1, 0), (2.7, 3.2, 6.))
EPAULE = boule((4.9, -10.6, 0), (2.5, 2.7, 6.))


def b_coin(B, g=1):
    dedans_tete(blesser(B, "tete", COIN, 500 + g, sauf=("machoire",)), 510)


def b_orbite(B):
    dedans_tete(blesser(B, "tete", ORBITE, 520, rug=.5, sauf=("machoire",)), 510)


def b_machoire(B):
    sans(B, noms=("machoire",))
    blesser(B, "tete", boule((0, -.2, -3.7), (3.1, 1.5, 1.6)), 530, trou=False, rug=.6)
    t = nu(1.6, 2.6, .5)
    viscere(t, 531)
    t.tour.a = np.where(np.abs(u_face(t.tour, t)) < 1 - .5 * (t.tour.y / t.h) ** 2, t.tour.a, 0)
    B.append(Bt("tete", -.8, -.5, -3.4, t.w, t.h, t.d, fin(t), AVANT | ARRIERE, r=(.25, 0, .1), nom="langue"))


def b_dessus(B):
    dedans_tete(blesser(B, "tete", DESSUS_T, 540, rug=.55), 510)


def b_moitie(B):
    blesser(B, "tete", MOITIE, 550, rug=.6)
    dedans_tete(B, 510, grossir(MOITIE, -1.5))


def b_arriere(B):
    dedans_tete(blesser(B, "tete", ARRIERE_T, 560), 510)


def b_front(B):
    blesser(B, "tete", FRONT, 570, trou=False, rug=.5)


def b_poitrine(B):
    dedans_torse(blesser(B, "torse", POITRINE, 600, noms=("torse",)), 610, ventre=False)


def b_ventre(B):
    dedans_torse(blesser(B, "torse", VENTRE, 620, noms=("torse",)), 610, grossir(VENTRE, -.3), cage=False)


def b_flanc(B):
    dedans_torse(blesser(B, "torse", FLANC, 630, noms=("torse",)), 610, grossir(FLANC, -1.2), cage=False)


def b_epaule(B, c="G"):
    s = 1 if c == "G" else -1
    sans(B, "bras" + c, *enfants("bras" + c))
    f = boule((s * 4.9, -10.6, 0), (2.5, 2.7, 6.))
    dedans_torse(blesser(B, "torse", f, 640, noms=("torse",)), 610, grossir(f, -1.4), ventre=False)


def b_main(B, c="G"):
    couper(B, "avbras" + c, 4.5, 700, 2.6)


def b_coude(B, c="G"):
    couper(B, "bras" + c, 3.9, 710, 3.1)


def b_avbras_creux(B, c="G"):
    blesser(B, "avbras" + c, boule((.6, 2.4, -1.5), (1.5, 1.8, 1.4)), 720, trou=False, rug=.5)


def b_avbras_os(B, c="G"):
    blesser(B, "avbras" + c, pave((-30, 1.1, -30), (30, 4.0, 30)), 730, rug=.45)
    os_barre(B, "avbras" + c, .6, 4.6, 731, 1.)


def b_cuisse(B, c="G", etat=2):
    if etat == 1:
        blesser(B, "cuisse" + c, boule((.3, 2.6, -1.95), (1.6, 2., 1.3)), 740, trou=False, rug=.5)
    elif etat == 2:
        blesser(B, "cuisse" + c, pave((-30, 1.5, -30), (30, 4.5, 30)), 741, rug=.5)
        os_barre(B, "cuisse" + c, .9, 5.1, 742, 1.3)
    else:
        couper(B, "cuisse" + c, 2.6, 743, 3.3, 1.3)


def b_genou(B, c="G"):
    blesser(B, "cuisse" + c, pave((-30, 4.9, -30), (30, 30, 30)), 750, rug=.4)
    blesser(B, "tibia" + c, pave((-30, -30, -30), (30, 1.2, 30)), 751, rug=.4)
    os_barre(B, "cuisse" + c, 4.2, 6.4, 752, 1.5)
    os_barre(B, "tibia" + c, -.4, 1.8, 753, 1.3)


def b_pied(B, c="G"):
    couper(B, "tibia" + c, 4.3, 760, 3., 1.1)


BRAS_BAS = {"brasD": (-.62, 0, .40), "avbrasD": (-.35, 0, 0), "brasG": (-.50, 0, -.52), "avbrasG": (-.42, 0, .05)}      # bras écartés : on voit le torse


def zombie(*ops, base=None, pose=None, sol=True):
    B, P = cobaye(**(base or {}))
    for op in ops:
        op(B)
    if not (base or {}).get("jambe_") == "perdue":
        P = {**P, **BRAS_BAS}
    P = {**P, **(pose or {})}
    if sol:
        P = au_sol([b for b in B if b.os != "monde"], P)
    cuire(B)
    return B, P


# ------------------------------------------------------------------------------------------------ le schéma des 31 morceaux
PALETTE = [(226, 96, 80), (240, 170, 70), (236, 220, 90), (130, 200, 110), (90, 190, 200), (100, 140, 230), (170, 120, 220), (230, 130, 190)]


def _morceau(os_, x, y, z):
    """Numéro du morceau (0 à 30) de chaque point d'une boîte."""
    c = 0 if os_[-1] == "D" else 1
    if os_ == "tete":
        return (x > 0) * 1 + (y > -4) * 2 + (z > 0) * 4
    if os_ == "torse":
        cou = (y < -10.5) & (np.abs(x) < 2.2)
        return np.where(cou, 8, 9 + (x > 0) * 1 + np.clip(((y + 11.6) / 4).astype(int), 0, 2) * 2)
    if os_.startswith("bras"):
        return 15 + c * 4 + (y > 1.6) * 1
    if os_.startswith("avbras"):
        return 17 + c * 4 + 0 * x.astype(int)
    if os_.startswith(("main", "rang", "d0", "d1", "d2", "d3", "pouce")):
        return 18 + c * 4 + 0 * x.astype(int)
    if os_.startswith("cuisse"):
        return 23 + c * 4 + (y > 4.3) * 1
    if os_.startswith("tibia"):
        return np.where(y < 1.1, 24, 25) + c * 4
    return 26 + c * 4 + 0 * x.astype(int)


def schema():
    B, P = cobaye()
    COL = [PALETTE[i] for i in (0, 1, 2, 3, 4, 5, 6, 7,  2,  5, 0, 3, 6, 1, 4,  3, 1, 4, 6,  0, 2, 5, 7,  5, 2, 0, 3,  6, 4, 1, 7)]
    for b in B:
        b.img = dict(b.img)
        if b.lueur:
            b.faces = 0
            continue
        for q in _quads(b):
            if b.faces & q[0]:
                im = b.img[q[0]].copy()
                x, y, z = _points(b, q)
                n = np.asarray(_morceau(b.os, x, y, z)) + np.zeros(x.shape, int)
                gris = im[..., :3].mean(-1, keepdims=True)
                im[..., :3] = (.25 + .75 * gris / max(gris.max(), .01)) * (np.array(COL, np.float32)[n] / 255) ** 1.6
                b.img[q[0]] = im
    P = {"brasD": (0, 0, .30), "brasG": (0, 0, -.30), "avbrasD": (-.15, 0, 0), "avbrasG": (-.15, 0, 0), **griffe("D", .15, .1, 61), **griffe("G", .15, .1, 62)}
    P = au_sol(B, P)
    cuire(B)
    return B, P


ETIQUETTES_G = [("Tête : 8 morceaux", "tete", (-3.6, -6, -3.7)), ("Cou", "torse", (-1.2, -11.2, -2.2)), ("Épaule", "brasD", (-1.7, 0, -1.7)), ("Bras", "brasD", (-1.7, 3.2, -1.7)), ("Avant-bras", "avbrasD", (-1.4, 2.6, -1.5)),
                ("Main", "mainD", (-1.3, 1.6, -.5)), ("Cuisse", "cuisseD", (-1.9, 2, -1.9)), ("Genou", "tibiaD", (-1.7, 0, -1.7)), ("Tibia", "tibiaD", (-1.7, 3.2, -1.7)), ("Pied", "piedD", (-1.7, .6, -3))]
ETIQUETTES_D = [("Poitrine (droite, gauche)", "torse", (3., -9.6, -2.25)), ("Côtes (droite, gauche)", "torse", (3., -5.6, -2.25)), ("Ventre (droite, gauche)", "torse", (3., -1.6, -2.25))]


# ------------------------------------------------------------------------------------------------ la planche
def planche():
    from planches3 import page, garder, decor, MENTION, CLAIR, GRIS, OR, lignes, pastille, BLEU, ROUGE, VERT
    W = 2720
    H = 176 + 700 + 500 + 500 + 720 + 170
    im, d = page(W, H, "Démembrement : on détruit l'endroit précis où la balle touche", [MENTION, "Un seul zombie d'essai (chemise beige, jean), 96 faces intact. Sous chaque image : le nombre de faces dans cet état."])
    M = lambda P: reperes(P)

    def montrer(B, P, x, y, w, h, yaw, cadre, centre, titre, sous=None, pitch=6, nb=True, ombre=True):
        S = surfaces(B, P)
        im.alpha_composite(vue(S, w, h, yaw, cadre, centre, pitch=pitch), (x, y))
        d.text((x + w / 2, y + h + 4), titre, font=pol(21, True), fill=OR, anchor="ma")
        n = faces(B)
        t = (sous + " · " if sous else "") + (f"{n} faces" if nb else "")
        d.text((x + w / 2, y + h + 31), t, font=pol(17), fill=GRIS, anchor="ma")

    def centre_de(P, os_, loc):
        R, o = M(P)[os_]
        return tuple(R @ np.array(loc, float) + o)

    # ---- 1. le schéma et les quatre états
    y = 176
    d.text((40, y), "1. Le corps est coupé en 31 morceaux", font=pol(30, True), fill=CLAIR)
    d.text((1010, y), "2. Chaque morceau a quatre états (ici : la cuisse gauche)", font=pol(30, True), fill=CLAIR)
    decor(im, 40, y + 48, 950, 590)
    B, P = schema()
    S = surfaces(B, P)
    cx, cw, chh, cad, cen = 215, 520, 590, 35, (0, 7.8, 0)
    im.alpha_composite(vue(S, cw, chh, -24, cad, cen), (40 + cx, y + 48))
    Mm = M(P)
    for cote, L in ((0, ETIQUETTES_G), (1, ETIQUETTES_D)):
        for i, (t, os_, loc) in enumerate(L):
            R, o = Mm[os_]
            px, py = projeter(R @ np.array(loc, float) + o, cw, chh, -24, 6., cad, cen)
            px, py = px + 40 + cx, py + y + 48
            ty = y + 48 + 40 + i * 52 if not cote else y + 48 + 130 + i * 76
            tx = 60 if not cote else 716
            d.text((tx, ty - 13), t, font=pol(20, True), fill=CLAIR)
            x0 = tx + d.textlength(t, font=pol(20, True)) + 8 if not cote else tx - 8
            d.line((x0, ty, px, py), fill=(230, 232, 238), width=2); d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 255, 255))
    for i, l in enumerate(["Tête 8, cou 1, torse 6,", "chaque bras 4, chaque jambe 4.", "La balle abîme le morceau", "qu'elle touche, et lui seul."]):
        d.text((716, y + 48 + 440 + 26 * i), l, font=pol(18), fill=GRIS)
    x = 1010
    ETATS = [("Intact", None, "rien ne change"), ("Creusé", 1, "chair à vif peinte, aucune face en plus"), ("Os à nu", 2, "la chair part, on voit l'os"), ("Parti", 3, "le membre tombe, un bout d'os dépasse")]
    decor(im, x, y + 48, W - 40 - x, 520)
    for i, (t, e, s) in enumerate(ETATS):
        B, P = zombie(*([lambda B, e=e: b_cuisse(B, "G", e)] if e else []))
        montrer(B, P, x + i * 418, y + 48, 418, 520, -34, 27, centre_de(P, "cuisseG", (-1.2, 4.6, 0)), t, s)
    # ---- 2. la tête
    y += 700
    d.text((40, y), "3. La tête : huit blessures différentes (laquelle ? cela dépend du coin touché, et un peu du hasard)", font=pol(30, True), fill=CLAIR)
    decor(im, 40, y + 48, W - 80, 360)
    TETES = [("Front creusé", [b_front], None, -28), ("Coin du crâne emporté", [b_coin], None, -32), ("Orbite éclatée", [b_orbite], None, -24), ("Mâchoire partie", [b_machoire], None, -28),
             ("Dessus scalpé", [b_dessus], None, -30), ("Moitié de tête", [b_moitie], None, -40), ("Arrière emporté (vu de dos)", [b_arriere], None, 150), ("Tête entière partie", [], dict(tete_="perdue"), -28)]
    pas = (W - 80) // 8
    for i, (t, ops, base, yaw) in enumerate(TETES):
        B, P = zombie(*ops, base=base)
        c = centre_de(P, "tete", (0, -3.5, 0)) if base is None else centre_de(P, "torse", (0, -14.6, 0))
        montrer(B, P, 40 + i * pas, y + 48, pas, 360, yaw, 12.6, c, t, pitch=14 if "scalp" in t else 6)
    # ---- 3. bras, torse, jambes
    y += 500
    d.text((40, y), "4. Bras, torse, jambes", font=pol(30, True), fill=CLAIR)
    decor(im, 40, y + 48, W - 80, 360)
    CORPS = [("Main arrachée", [b_main], "h"), ("Avant-bras à l'os", [b_avbras_os], "h"), ("Bras parti au coude", [b_coude], "h"), ("Épaule emportée", [b_epaule], "h"),
             ("Poitrine trouée : les côtes", [b_poitrine], "t"), ("Ventre troué : la colonne", [b_ventre], "t"), ("Flanc emporté", [b_flanc], "t"),
             ("Cuisse à l'os", [b_cuisse], "b"), ("Genou éclaté", [b_genou], "b"), ("Pied parti", [b_pied], "b")]
    pas = (W - 80) // 10
    for i, (t, ops, ou) in enumerate(CORPS):
        B, P = zombie(*ops)
        if ou == "h":
            c, cad, yaw = centre_de(P, "brasG", (-.6, 3.6, -1.5)), 19, -38
        elif ou == "t":
            c, cad, yaw = centre_de(P, "torse", (.6, -5.6, 0)), 19, -22
        else:
            c, cad, yaw = centre_de(P, "cuisseG", (-1., 6., 0)), 23, -34
        montrer(B, P, 40 + i * pas, y + 48, pas, 360, yaw, cad, c, t)
    # ---- 4. le même zombie, balle après balle ; les protections
    y += 500
    d.text((40, y), "5. Le même zombie, de plus en plus abîmé : 1, 3, 6 puis 10 endroits détruits", font=pol(30, True), fill=CLAIR)
    d.text((1330, y), "6. Avec un casque et un gilet : la protection prend les balles d'abord", font=pol(30, True), fill=CLAIR)
    decor(im, 40, y + 48, 1270, 560, ombres=[(318 * i + 159, 520, 80) for i in range(4)])
    SUITE = [("1 endroit", "poitrine", [b_poitrine], None),
             ("3 endroits", "+ main, coin du crâne", [b_poitrine, b_main, b_coin], None),
             ("6 endroits", "+ flanc, mâchoire, cuisse droite", [lambda B: (blesser(B, "torse", POITRINE, 600, noms=("torse",)), blesser(B, "torse", FLANC, 630, noms=("torse",)), dedans_torse(B, 610, grossir(FLANC, -1.2))),
                                                               b_main, b_coin, b_machoire, lambda B: b_cuisse(B, "D", 2)], None),
             ("10 endroits", "+ coude, dessus du crâne, ventre, tibia cassé", [lambda B: (blesser(B, "torse", union(POITRINE, FLANC, VENTRE), 600, noms=("torse",)), dedans_torse(B, 610, grossir(union(FLANC, VENTRE), -.8))),
                                                                            b_coude, lambda B: dedans_tete(blesser(B, "tete", union(COIN, DESSUS_T), 540, rug=.6, sauf=("machoire",)), 510), b_machoire, lambda B: b_cuisse(B, "D", 2)], dict(jambe_="cassee"))]
    for i, (t, s, ops, base) in enumerate(SUITE):
        B, P = zombie(*ops, base=base)
        S = surfaces(B, P)
        im.alpha_composite(vue(S, 400, 560, -30, 38, (0, 7.8, 0)), (40 + i * 318 - 40, y + 48))
        d.text((40 + i * 318 + 159, y + 48 + 564), f"{t} · {faces(B)} faces", font=pol(21, True), fill=OR, anchor="ma")
        for k, l in enumerate(lignes(d, s, pol(17), 300)[:2]):
            d.text((40 + i * 318 + 159, y + 48 + 592 + 21 * k), l, font=pol(17), fill=GRIS, anchor="ma")
    x = 1330
    decor(im, x, y + 48, W - 40 - x, 560)
    I2 = [(-2.6, 1.8, .5), (1.4, 2.4, .45)]
    G4 = [(-2., 2.2, .42), (1.6, 3.2, .45), (-.4, 5.6, .4), (2.6, 1.6, .4)]
    PROT = [("Casque et gilet neufs", "", [lambda B: casque(B, 800), lambda B: gilet(B, 810)]),
            ("2 balles dans le casque", "il se cabosse, la tête n'a rien", [lambda B: casque(B, 800, I2), lambda B: gilet(B, 810)]),
            ("3e balle : le casque saute", "la tête est à nu", [lambda B: casque(B, 800, I2 + [(.2, 1.4, .5)], sol=(-4.5, -12.)), lambda B: gilet(B, 810)]),
            ("Balle suivante", "la tête s'abîme comme les autres", [b_coin, lambda B: casque(B, 800, I2 + [(.2, 1.4, .5)], sol=(-4.5, -12.)), lambda B: gilet(B, 810)]),
            ("4 balles dans le gilet", "puis il est percé : le torse dessous s'abîme", [b_coin, lambda B: (blesser(B, "torse", boule((1.7, -8., -2.8), (1.5, 1.6, 2.4)), 600, noms=("torse",)), dedans_torse(B, 610, ventre=False)),
                                                                                    lambda B: casque(B, 800, I2 + [(.2, 1.4, .5)], sol=(-4.5, -12.)), lambda B: gilet(B, 810, G4),
                                                                                    lambda B: blesser(B, "torse", boule((1.7, -8., -2.8), (1.5, 1.6, 2.4)), 820, noms=("gilet",), rug=.4)])]
    pas = (W - 40 - x) // 5
    for i, (t, s, ops) in enumerate(PROT):
        B, P = zombie(*ops)
        S = surfaces(B, P)
        im.alpha_composite(vue(S, pas + 70, 560, -30, 40, (1.2, 7.2, 0)), (x + i * pas - 35, y + 48))
        d.text((x + i * pas + pas / 2, y + 48 + 564), t, font=pol(20, True), fill=OR, anchor="ma")
        for k, l in enumerate(lignes(d, (s + " · " if s else "") + f"{faces(B)} faces", pol(17), pas - 16)[:2]):
            d.text((x + i * pas + pas / 2, y + 48 + 592 + 21 * k), l, font=pol(17), fill=GRIS, anchor="ma")
    # ---- notes
    y += 720
    t = ["Ce qui est montré : la balle abîme le morceau touché, pas un autre. La même balle au même endroit ne donne pas toujours la même blessure (plusieurs dessins par état, tirés au sort une fois par zombie).",
         "Faces : un zombie très abîmé en a souvent MOINS qu'un zombie intact (les membres partis ne sont plus dessinés) ; un trou en ajoute 4 à 13 (cervelle, côtes, tripes, os). Jamais plus de 125 dans ces essais.",
         "Règles proposées (dégâts, vitesse, sans jambe, sans bras, sans tête, protections) et questions : PLAN_DEMEMBREMENT.md. Rien de tout cela n'est encore dans le jeu ; le coût en images par seconde n'est pas mesuré.",
         "Le sang reste sombre, presque brun. Le casque et le gilet ici sont des essais de forme : en jeu, ce seront ceux des zombies protégés de la planche des zones."]
    for i, l in enumerate(t):
        d.text((40, y + 34 * i), "•  " + l, font=pol(21), fill=GRIS)
    garder(im, "demembrement_v2.jpg")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["essai"]:
        L = [("coin", [b_coin]), ("orbite", [b_orbite]), ("machoire", [b_machoire]), ("dessus", [b_dessus]), ("moitie", [b_moitie]), ("front", [b_front]), ("poitrine", [b_poitrine]), ("ventre", [b_ventre]),
             ("flanc", [b_flanc]), ("epaule", [b_epaule]), ("avbras", [b_avbras_os]), ("genou", [b_genou])]
        out = Image.new("RGBA", (6 * 420, 2 * 620), (30, 33, 40, 255))
        for i, (n, ops) in enumerate(L):
            B, P = zombie(*ops)
            out.alpha_composite(vue(surfaces(B, P), 420, 620, -30, 30 if i < 6 else 42, (0, -2, 0) if i < 6 else (0, 7.4, 0)), ((i % 6) * 420, (i // 6) * 620))
            print(n, faces(B))
        out.convert("RGB").save(TRAVAIL / "d_essai.png")
    else:
        planche()
