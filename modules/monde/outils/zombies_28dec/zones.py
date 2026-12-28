"""Les zombies par zone de la carte : les huit de la famille de L'Éventré, plus vingt nouveaux. Chaque fonction rend (boîtes, pose).

Chaque zombie a un signe qu'on reconnaît de loin (silhouette, couleur franche, accessoire). ZONES donne, pour chacun, son signe et sa protection :
elle compte pour le démembrement (un casque protège la tête, un gilet le torse).
"""
from outils3 import *

# ------------------------------------------------------------------------------------------------ poses
_POSES = [
    {"bassin": (.06, 0, .03), "torse": (.26, .10, .04), "tete": (-.20, -.05, -.12), "brasD": (-1.0, 0, .22), "avbrasD": (-.45, 0, -.1), "brasG": (-1.25, 0, -.20), "avbrasG": (-.22, 0, 0),
     "cuisseD": (-.38, 0, .03), "tibiaD": (.34, 0, 0), "cuisseG": (.18, 0, -.05), "tibiaG": (.22, 0, 0), "piedG": (-.25, 0, 0)},
    {"bassin": (.05, .1, 0), "torse": (.20, .16, .02), "tete": (-.12, -.16, .10), "brasD": (-1.15, 0, .10), "avbrasD": (-.35, 0, -.1), "brasG": (-.55, 0, -.32), "avbrasG": (-.75, 0, .12),
     "cuisseD": (-.42, 0, .05), "tibiaD": (.40, 0, 0), "cuisseG": (.26, 0, -.03), "tibiaG": (.20, 0, 0), "piedG": (-.3, 0, 0)},
    {"bassin": (.0, -.06, 0), "torse": (.10, -.10, .05), "tete": (.06, .10, -.16), "brasD": (-1.05, 0, .34), "avbrasD": (-.45, 0, .1), "brasG": (-.25, 0, -.16), "avbrasG": (-.50, 0, .1),
     "cuisseD": (.26, 0, .04), "tibiaD": (.26, 0, 0), "piedD": (-.3, 0, 0), "cuisseG": (-.40, 0, -.04), "tibiaG": (.38, 0, 0)},
    {"bassin": (.04, .10, .05), "torse": (.30, .10, -.02), "tete": (-.10, -.22, .16), "brasD": (-.85, 0, .16), "avbrasD": (-.55, 0, 0), "brasG": (-1.4, 0, -.10), "avbrasG": (-.10, 0, 0),
     "cuisseD": (-.30, 0, .03), "tibiaD": (.32, 0, 0), "cuisseG": (.06, 0, -.10), "tibiaG": (.30, 0, .06), "piedG": (-.15, -.5, 0)},
    {"bassin": (.0, .12, -.02), "torse": (.14, .22, -.05), "tete": (.02, -.30, .05), "brasD": (-.35, 0, .20), "avbrasD": (-.85, 0, -.15), "brasG": (-.95, 0, -.42), "avbrasG": (-.45, 0, .1),
     "cuisseD": (.20, 0, .06), "tibiaD": (.22, 0, 0), "piedD": (-.2, 0, 0), "cuisseG": (-.30, 0, -.06), "tibiaG": (.26, 0, 0)},
    {"bassin": (.04, 0, -.05), "torse": (.34, -.08, .10), "tete": (-.30, .16, -.20), "brasD": (-1.10, 0, .34), "avbrasD": (-.60, 0, 0), "brasG": (-.80, 0, -.06), "avbrasG": (-.65, 0, .25),
     "cuisseD": (.16, 0, .05), "tibiaD": (.30, 0, 0), "piedD": (-.2, .3, 0), "cuisseG": (-.36, 0, -.05), "tibiaG": (.34, 0, 0)},
    {"bassin": (.02, 0, 0), "torse": (.18, .04, .03), "tete": (-.10, 0, -.08), "brasD": (-1.05, 0, .14), "avbrasD": (-.40, 0, 0), "brasG": (-.80, 0, -.22), "avbrasG": (-.50, 0, .05),
     "cuisseD": (.20, 0, .04), "tibiaD": (.26, 0, 0), "piedD": (-.25, 0, 0), "cuisseG": (-.34, 0, -.05), "tibiaG": (.24, 0, 0)},
]


def pose(i, g, **plus):
    """Une des poses de marche, mains en griffes ; plus : os à changer."""
    rg = np.random.default_rng(g)
    P = {**_POSES[i % len(_POSES)], **griffe("D", rg.uniform(.3, .55), .13, g), **griffe("G", rg.uniform(.25, .5), .15, g + 1, rg.uniform(-.1, .15))}
    P.update(plus)
    return P


# ------------------------------------------------------------------------------------------------ pièces communes
def peau_trou(g, cx, cy, rx, ry):
    """Masque de la peau du visage : un lambeau arraché autour de (cx, cy)."""
    return lambda z: ~(z.boucle & (np.hypot(dx(z, cx) / rx, (z.y - cy) / ry) + 1.4 * frac(z, g + 6, .8, .8, 3) < .9))


def base(g, ton, haut, manche, pant, T=None, M=(.2, 0.), trou=None, K=None, bD=None, bG=None, jD=None, jG=None, chauss=None, w=8, d=4.5, sang_=4.5):
    """Le corps complet. trou : (x, y, rx, ry, 'cotes' | 'boyaux' | 'vide') ouvre le torse. T, M, K, bD... : réglages de la tête, de la mâchoire, du torse, des bras, des jambes."""
    B = tete(ton, g, **(T or {}))
    if M is not None:
        B += machoire(ton, g + 60, *M[:2], **(M[2] if len(M) > 2 else {}))
    K = dict(K or {})
    ap, masque = K.pop("apres", None), K.pop("masque", None)

    def apres(t):
        if sang_:
            sang2(t.tour, coulures(t.tour, -2.6, 2.6, 0, sang_, 8, g + 11, .17), .85, True)
        if ap:
            ap(t)
    if trou:
        x, y, rx, ry, genre = trou
        if masque is None and haut is not None:
            masque = lambda z: ~dechirure(z, x, y, rx * 1.4, ry * 1.35, g + 9, .2) if z.boucle else np.ones(z.a.shape, bool)
        K["dedans"] = lambda z: dechirure(z, x, y, rx, ry, g + 9, .2, .45)
    B += tronc(w, 12., d, ton, g + 30, haut, masque, faces_=COTES | DESSUS, apres=apres, **K)
    if trou:
        B.append(boite("torse", x - rx - .6, -11.6 + y - ry - .7, -d / 2 + 1.05, coeur_t(2 * rx + 1.2, 2 * ry + 1.4, .5, g + 41), AVANT, nom="dedans"))
        if genre == "cotes":
            B.append(boite("torse", x - rx - .4, -11.6 + y - ry - .5, -d / 2 + .5, cotes_t(2 * rx + .8, 2 * ry + 1., .5, g + 40, sternum=False, ecart=1.15), AVANT, nom="cotes"))
        elif genre == "boyaux":
            B += boyaux(g + 42, x, -11.6 + y - .4, min(5.6, 14.2 - y), -d / 2 - .15)
    B += bras("D", ton, g + 100, manche, **(bD or {}))
    B += bras("G", ton, g + 140, manche, **(bG or {}))
    B += jambe("D", ton, g + 200, pant, **{"chauss": chauss, **(jD or {})})
    B += jambe("G", ton, g + 240, pant, **{"chauss": chauss, **(jG or {})})
    return B


def piece(B, os_, x, y, z, w, h, d, peint, faces=COTES | DESSUS, nom="piece", **k):
    """Ajoute une boîte peinte par peint(toile)."""
    t = nu(w, h, d)
    peint(t)
    B.append(Bt(os_, x, y, z, t.w, t.h, t.d, fin(t), faces, nom=nom, **k))
    return B


def coiffe(B, w, h, d, y, peint, faces=COTES | DESSUS, z=None, nom="coiffe", couvre=True, **k):
    """Coiffe centrée sur la tête ; couvre : le dessus de la tête n'est plus dessiné."""
    if couvre:
        sans_dessus(B)
    return piece(B, "tete", -round(w * 8) / 16, y, -round(d * 8) / 16 if z is None else z, w, h, d, peint, faces, nom, **k)


def casque_p(col, g, ouv=(3.3, 2.5), sale=.5, bande=None, brille=.3):
    """Casque : coque dure, rebord, ouverture du visage découpée dans la face avant."""
    def f(t):
        dur(t, c255(*col), g, sale, brille=brille)
        z = t.tour
        z.fonce(doux(t.h - .75, t.h - .35, z.y), .6); z.r += .2 * (z.y > t.h - .6)
        if bande:
            z.pose(rect(z, -50, bande[0], 50, bande[1]), c255(*bande[2]), .92)
        if ouv:
            m = (np.abs(z.x) < ouv[0]) & (z.y > ouv[1])
            z.fonce(np.clip(flou(m * 1., .2, True) * 2, 0, 1) * ~m, .6)
            z.a = np.where(m, 0, z.a)
    return f


def capuche_p(col, g, fen=(3.0, 3.1, 5.6), sale=.5, bord_c=None):
    """Capuche : tissu, ouverture ovale devant."""
    def f(t):
        etoffe2(t, c255(*col), g, "torse", .8, sale)
        z = t.tour
        e = np.hypot(z.x / fen[0], (z.y - fen[2]) / fen[1])
        z.pose(doux(1.22, 1.04, e) * (e >= 1), c255(*(bord_c or [v * .55 for v in col])), .9); z.r += .2 * doux(1.25, 1.0, e)
        z.a = np.where(e < 1, 0, z.a)
    return f


def pan(B, os_, w, h, d, y, peint, g, lamb=1.2, faces=COTES, nom="pan", z=None, fils=10):
    """Pan de vêtement qui pend (jupe, robe, ciré) : bas en lambeaux."""
    def p(t):
        peint(t)
        q = t.tour
        q.a = np.where(bas_lambeaux(q, t.h - 1.3 * lamb, g, lamb, fils=fils, larg=w + d), q.a, 0)
    return piece(B, os_, -round(w * 8) / 16, y, -round(d * 8) / 16 if z is None else z, w, h, d, p, faces, nom)


def algues(B, os_, x, y, z, w, h, g, r=(0, 0, 0), col=(54, 84, 40)):
    """Algues qui pendent : rubans ajourés, deux faces."""
    def p(t):
        q = t.tour
        rg = np.random.default_rng(g)
        m = np.zeros(q.a.shape, bool)
        q.c[:] = c255(*col)
        for i in range(int(w * 1.6) + 1):
            x0, l, e = rg.uniform(-w / 2 + .3, w / 2 - .3), h * rg.uniform(.45, 1), rg.uniform(.16, .30)
            on = dx(q, x0 + .35 * np.sin(q.y * rg.uniform(.9, 1.6) + i))
            m |= (np.abs(on) < e * (1 - .6 * q.y / l)) & (q.y < l) & (np.abs(q.x) < w / 2)
            q.pose((np.abs(on) < e * .35) * 1., c255(104, 132, 62), .7)
        q.c *= (1 + .8 * frac(q, g, 2, .6, 3))[..., None]
        q.fonce((np.abs((q.y / .7) % 1 - .5) < .12) * 1., .7)
        q.a = np.where(m, 1, 0)
    return piece(B, os_, x - w / 2, y, z, w, h, .25, p, AVANT | ARRIERE, "algues", r=r)


def chaine(B, os_, x, y, z, long, g, r=(0, 0, 0), w=1.25, pas=.9, piv=None):
    """Chaîne : gros maillons d'acier clair cernés de noir, découpés dans un plan, deux faces (lisible de loin)."""
    def p(t):
        q = t.tour
        q.c[:] = c255(148, 152, 160); q.b[:] = .7
        k = np.floor(q.y / pas)
        v = (q.y / pas) % 1
        u = dx(q, 0) / (w / 2)
        long_ = (k % 2 == 0)
        e = np.where(long_, np.hypot(u / .86, (v - .5) / .62), np.hypot(u / .40, (v - .5) / .74))
        m = np.where(long_, (e < 1) & (e > .40), e < 1) & (np.abs(q.x) < w / 2)
        bord_ = np.where(long_, (e > .82) | (e < .52), e > .72)
        q.c *= (1 + .5 * frac(q, g, 3, 3, 2))[..., None]
        q.pose(bord_ * 1., c255(28, 30, 36), .85)                                   # cerne sombre : le maillon se détache du torse
        q.pose((np.abs(u + .25) < .14) * ~bord_, c255(214, 218, 224), .7)            # reflet
        q.pose(doux(.12, .25, frac(q, g + 1, 1.2, 1.2, 3)), c255(120, 70, 38), .55)  # rouille
        q.a = np.where(m, 1, 0)
    return piece(B, os_, x - w / 2, y, z, w, long, .25, p, AVANT | ARRIERE, "chaine", r=r, **({"piv": piv} if piv else {}))


def rayures(pas, col, k=.9, sens="y"):
    """Décor : rayures en travers (ou en long)."""
    def f(t, d=1, dy=0):
        for z in t.zones:
            v = z.y if sens == "y" else z.s
            z.pose((((v + 50) / pas) % 1 < .5) * 1., c255(*col), k)
    return f


# ------------------------------------------------------------------------------------------------ peaux spéciales
def vase(t, g):
    """Noyé : peau gonflée, plaques vertes, lividités bleues, luisante."""
    for z in t.zones:
        a, b = frac(z, g + 80, .45, .4, 3), frac(z, g + 81, 1.6, 1.6, 3)
        z.pose(doux(.02, .2, a), c255(58, 86, 58), .6)
        z.pose(doux(.08, .2, -a), c255(150, 172, 160), .45)
        z.pose(doux(.12, .2, b), c255(40, 56, 40), .6)
        z.b[:] = .35


def cloques(t, g):
    """Irradié : cloques jaunes, certaines crevées, peau à vif autour."""
    for z in t.zones:
        a, b = frac(z, g + 84, 2.3, 2.3, 2, .4), frac(z, g + 85, .7, .7, 3)
        c = doux(.19, .25, a)
        z.pose(doux(.13, .19, a) * (1 - c), c255(150, 88, 62), .45)
        z.pose(c, c255(208, 198, 124), .8); z.r += .35 * c; z.b = np.maximum(z.b, c * .5)
        e = doux(.21, .27, b)
        z.pose(e, c255(84, 30, 24), .7); z.r -= .2 * e


def parchemin(t, g):
    """Desséché : cuir de momie, brun et lisse, tendu sur l'os ; longues rides fines dans le sens du membre, creux sombres, jamais de craquelures
    en zigzag (le premier essai faisait « liège »)."""
    for z in t.zones:
        m = z.c.reshape(-1, 3).mean(0)
        z.c = z.c * .30 + m * .70                                                   # on calme le grain de la peau
        a, b = frac(z, g + 87, .22, .18, 3), frac(z, g + 88, .9, .7, 3)
        z.pose(doux(.04, .24, a), m * np.array([.62, .56, .50], np.float32), .55)    # grandes plaques tannées
        z.pose(doux(.06, .24, -a), m * np.array([1.16, 1.10, .96], np.float32), .40)  # os qui tend la peau : plus clair
        w = np.abs(frac(z, g + 89, 1.5, .07, 2, .5))                                # rides longues et rares, dans la hauteur
        r = doux(.012, .002, w) * doux(.0, .16, b)
        z.fonce(r, .74); z.r -= .10 * r
        z.c *= (1 + .10 * frac(z, g + 90, 3.5, 3.5, 2))[..., None]
        z.b[:] = .22


# ================================================================================================ CÔTE
def noye():
    g, ton = 11000, c255(124, 150, 128)
    tee, short = habit("torse", c255(216, 214, 200), g + 1, .8, plus=rayures(1.3, (32, 44, 84))), habit("jambe", c255(46, 62, 96), g + 2, .9)
    with style(vase), carrure(1.14):
        B = base(g, ton, tee, None, short, T=dict(peau_=peau_trou(g, -2.6, 5.5, 1.5, 1.7), cheveux_=tif((36, 44, 34), g, 1.5, 3.4, 7.4, .45), lueur=(196, 240, 226), globe=1), M=(.46, .10),
                 w=8.6, d=5.5, K=dict(masque=lambda z: (z.y < 7.6 + 1.6 * frac(z, g + 3, .5, .1, 3)) if z.boucle else np.ones(z.a.shape, bool)),
                 bD=dict(long=0, plaie_av=((0, 2.6, .9, 1.5, .28),)), bG=dict(long=0), jD=dict(long=5.4), jG=dict(long=4.6, os_t=True), sang_=0)
        piece(B, "torse", -3.75, -5.0, -4.4, 7.5, 4.75, 2., lambda t: (peau2(t, ton, g + 300, .9), vase(t, g + 300), t.tour.fonce(doux(3.2, 4.75, t.tour.y), .6)), AVANT | DESSUS | DESSOUS | DROITE | GAUCHE, "ventre")

    def gil(t):
        etoffe2(t, c255(232, 92, 20), g + 70, "torse", .5, .7)
        z = t.tour
        z.fonce((np.abs(((z.s + .4) / 1.8) % 1 - .5) < .05) * 1., .62)
        for y in (1.9, 4.9):
            z.pose(rect(z, -50, y, 50, y + .6), c255(26, 26, 30)); z.pose(rect(z, -.7, y - .15, .7, y + .75), c255(40, 40, 44))
        z.pose(rect(z, -50, 3.3, 50, 3.75), c255(206, 208, 200), .85)
        z.pose(doux(.08, .22, frac(z, g + 71, .6, .6, 4)), c255(74, 84, 50), .7)
        z.a = np.where((np.abs(z.x) < .45 + .9 * np.clip(1.6 - z.y, 0, 2)) | (z.y > 6.3 + 1.2 * frac(z, g + 72, .5, .1, 3)), 0, z.a)
        q = t.dessus
        q.a = np.where(np.hypot(q.x / 2.6, (q.y + t.d / 2) / 2.3) < 1, 0, q.a)
    piece(B, "torse", -4.625, -11.95, -3.25, 9.25, 6.75, 6.5, gil, COTES | DESSUS, "gilet de sauvetage")
    algues(B, "tete", -1.6, -8.2, -3.95, 3.2, 7.5, g + 90)
    algues(B, "torse", 3.4, -12.1, -3.45, 2.6, 8.5, g + 91)
    algues(B, "avbrasD", 0, 1.5, -1.9, 2.4, 6.5, g + 92)
    return B, pose(5, g)


def pecheur():
    g, ton = 12000, c255(150, 144, 130)
    jaune, vert = c255(226, 182, 30), c255(40, 72, 60)

    def cire(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            couture(z, 0, 0, 12, None)
            for y in (1.4, 3.6, 5.8, 8., 10.2):
                z.pose(ellipse(z, .5, y, .26, .26), c255(60, 58, 50)); z.b = np.maximum(z.b, ellipse(z, .5, y, .26, .26))
        for q in t.zones:
            q.b[:] = .5
    haut, manche, pant = habit("torse", jaune, g + 1, .55, 1.2, plus=cire), habit("manche", jaune, g + 2, .55, 1.2, plus=cire), habit("jambe", vert, g + 3, .7)
    B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, 2.5, 5.8, 1.6, 1.9), cheveux_=tif((176, 172, 160), g, 2.2, 4.2, 7.2), globe=-1), M=(.22, -.08, dict(dents_=dict(manque=(1, 2, 5)))),
             trou=(-1.9, 6.2, 1.3, 2.0, "cotes"), bD=dict(long=10.4), bG=dict(long=6.2, os_av=True), jD=dict(long=12), jG=dict(long=12),
             chauss=lambda q: chaussure("", (34, 60, 48), q, semelle=(22, 26, 24), lacets=(34, 60, 48), haut=1.75))
    pan(B, "bassin", 8.75, 6.25, 5.25, -.9, lambda t: habit("torse", jaune, g + 5, .6, 1.2, plus=cire)(t), g + 6, 1.0)
    coiffe(B, 8., 2.6, 8.25, -8.7, lambda t: (etoffe2(t, jaune * .96, g + 7, "torse", .4, .5), [q.b.__setitem__(slice(None), .5) for q in t.zones]), nom="suroit")
    piece(B, "tete", -5.25, -6.3, -5., 10.5, .5, 12.5, lambda t: (etoffe2(t, jaune * .9, g + 8, "torse", .3, .6),), TOUT, "bord du suroit", r=(.12, 0, .05), piv=(0, -6.3, 0))
    # hameçon et fil dans la joue
    piece(B, "tete", 3.3, -3.4, -4.1, .25, 5.5, .25, lambda t: [q.c.__setitem__(slice(None), c255(190, 196, 200)) for q in t.zones], AVANT | GAUCHE, "fil", r=(0, 0, -.12), ombre=False)
    return B, pose(1, g)


# ================================================================================================ DÉSERT
def desseche():
    g, ton = 13000, c255(150, 112, 74)
    pagne = habit("jambe", c255(150, 132, 100), g + 2, .9)

    def cotes_peau(t):
        z = t.tour
        for i in range(6):
            y = 1.9 + i * 1.02
            q = np.exp(-((z.y - y - .10 * np.abs(z.x)) / .16) ** 2) * (np.abs(z.x) < 3.9) * (np.abs(z.x) > .5)
            z.r += .34 * q; z.fonce(np.exp(-((z.y - y - .34 - .10 * np.abs(z.x)) / .12) ** 2) * (np.abs(z.x) < 3.9), .58)
        z.fonce(ellipse(z, 0, 9.4, 2.4, 1.9, 0, 1.2), .55)                                    # ventre creux
        for s in (-1, 1):
            q = trait(z, s * .4, .5, s * 3.4, .9, .3, .2); z.r += .3 * q; z.fonce(q, 1.2)     # clavicules
    with style(parchemin), carrure(.74):
        B = base(g, ton, None, None, pagne, T=dict(peau_=peau_trou(g, 2.2, 1.6, 2.4, 2.0), globe=0, lueur=(255, 196, 96)),
                 M=(.62, .12, dict(os_=True, dents_=dict(manque=(2,)))), w=7., d=3.6, K=dict(apres=cotes_peau), trou=(1.6, 8.6, 1.2, 1.3, "vide"),
                 bD=dict(long=0), bG=dict(long=0, os_av=True), jD=dict(long=4.4), jG=dict(long=3.6, plaie_b=((.2, 2.6, .7, 1.5, .26),)), sang_=0)
    P = pose(3, g)
    for c, s in (("D", 1), ("G", -1)):
        P["bras" + c] = (*P["bras" + c][:3], s * .55, 0, 0)
    return B, P


def bedouin():
    g, ton = 14000, c255(140, 110, 80)
    sable, indigo = c255(198, 172, 122), c255(36, 52, 118)

    def gal(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            z.pose(rect(z, -.9, 0, .9, 6.2), sable * .78); z.fonce(rect(z, -.12, 0, .12, 6.2), .55)
            for y in (1., 2.2, 3.4, 4.6):
                z.pose(ellipse(z, 0, y, .2, .2), c255(120, 96, 60))
    haut, manche, pant = habit("torse", sable, g + 1, .7, 1.7, plus=gal), habit("manche", sable, g + 2, .7, 1.7), habit("jambe", sable * .9, g + 3, .8, 1.6)
    with style(parchemin):
        B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, -2.2, 4.6, 2.2, 2.6), globe=1, lueur=(255, 200, 110)), M=(.30, .10),
                 trou=(1.8, 5.0, 1.2, 1.6, "cotes"), bD=dict(long=10.4), bG=dict(long=7.4, plaie_av=((.1, 3.4, .7, 1.2, .26),)), jD=dict(long=12, chauss=None), jG=dict(long=12, chauss=None))
    pan(B, "bassin", 8.6, 10.75, 5.2, -.9, lambda t: (habit("torse", sable, g + 5, .8, 1.9)(t), [q.pose(doux(5, 11, q.y + 2 * frac(q, g + 9, .5, .5, 3)), c255(120, 96, 66), .6) for q in t.zones]), g + 6, 1.5)

    def cheche(t):
        etoffe2(t, indigo, g + 7, "torse", .6, .5)
        for z in t.zones:
            q = np.abs(((z.y + .16 * np.sin(z.s * .9)) / .62) % 1 - .5)
            z.fonce(doux(.30, .5, q), .62); z.r += .16 * (q < .3)
    coiffe(B, 8.5, 3.6, 8.75, -8.75, cheche, nom="cheche")
    # le voile du chèche : autour du cou, un pan qui tombe sur l'épaule
    piece(B, "torse", -3.4, -12.6, -3.0, 6.8, 2.0, 6.0, lambda t: (cheche(t), t.tour.__setattr__("a", np.where(bas_lambeaux(t.tour, 1.5, g + 8, .5, fils=4, larg=14), t.tour.a, 0))), COTES, "voile")
    piece(B, "torse", 2.2, -11.6, -2.9, 2.75, 7.5, .5, lambda t: (cheche(t), t.tour.__setattr__("a", np.where(bas_lambeaux(t.tour, 6.3, g + 10, 1.0, fils=5, larg=4), t.tour.a, 0))), AVANT | ARRIERE | GAUCHE, "pan du cheche")
    return B, pose(0, g)


# ================================================================================================ ZONE RADIOACTIVE
def _trefle(z, x, y, r, col):
    a, b = dx(z, x), z.y - y
    ro, an = np.hypot(a, b), np.arctan2(b, a)
    m = (ro < r * .22) | ((ro > r * .36) & (ro < r) & (np.abs(((an + np.pi / 2) % (2 * np.pi / 3)) - np.pi / 3) < np.pi / 6))
    z.pose(m * 1., col)


def liquidateur():
    g, ton = 15000, c255(150, 150, 110)
    jaune = c255(222, 194, 36)

    def fondu(t, d=1, dy=0):
        for z in t.zones:
            n = frac(z, g + 77, .55, .5, 4)
            z.pose(doux(.06, .16, n), c255(96, 78, 30), .9)
            z.pose(doux(.13, .2, n), c255(26, 22, 18), .95); z.r -= .2 * doux(.1, .2, n)
            z.b[:] = .45
        z = t.tour
        if t.w > 7:
            couture(z, 0, 0, 12, c255(40, 40, 40))
            z.pose(ellipse(z, 12, 3.4, 2.3, 2.3), c255(230, 206, 60)); _trefle(z, 12, 3.4, 2.0, c255(22, 20, 18))
            z.pose(rect(z, 1.0, 1.4, 3.3, 3.5), c255(230, 206, 60)); _trefle(z, 2.15, 2.45, .95, c255(22, 20, 18))
    haut, manche, pant = habit("torse", jaune, g + 1, .5, 1.3, plus=fondu), habit("manche", jaune, g + 2, .5, 1.3, plus=fondu), habit("jambe", jaune, g + 3, .6, 1.3, plus=fondu)
    with style(cloques):
        B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, 2.4, 5.2, 1.6, 2.0), lueur=(150, 255, 120), fissure=False), M=(.24, .05),
                 trou=(-1.6, 7.4, 1.3, 1.5, "cotes"), bD=dict(long=10.4), bG=dict(long=10.4, mains=dict(doigts=(0, 1, 2))), jD=dict(long=12), jG=dict(long=8.4, plaie_b=((0, 3.4, .7, 1.1, .28),)),
                 chauss=lambda q: chaussure("", (30, 30, 32), q, lacets=(30, 30, 32), haut=1.75, sale=.5))
    coiffe(B, 8.5, 9., 8.5, -8.6, capuche_p((222, 194, 36), g + 7, sale=.55, bord_c=(40, 40, 40)), nom="capuche")
    B.append(plan_lueur("torse", -3.4, -6.2, -2.29, 3.6, 3.6, [(.9, 1.2, 1), (1.9, 1.9, 1), (1.3, 2.6, 0), (2.6, 1.0, 0), (2.4, 2.7, 1)], (150, 255, 110)))
    B.append(plan_lueur("tibiaG", -1.2, 2.6, -1.78, 2.4, 2.4, [(.8, .6, 1), (1.4, 1.4, 0), (.9, 1.8, 0)], (150, 255, 110)))
    return B, pose(4, g)


def irradie():
    g, ton = 16000, c255(156, 156, 98)
    gris = c255(92, 104, 112)
    haut, manche, pant = habit("torse", gris, g + 1, .8), habit("manche", gris, g + 2, .8), habit("jambe", c255(70, 76, 82), g + 3, .8)

    def badge(t):
        z = t.tour
        z.pose(rect(z, 1.3, 2.2, 3.0, 3.3), c255(214, 196, 60)); _trefle(z, 2.15, 2.75, .5, c255(22, 20, 18))
    with style(cloques):
        B = base(g, ton, haut, manche, pant, T=dict(peau_=lambda z: (z.y > 1.4 + 1.6 * frac(z, g + 6, .6, .6, 3)) | (np.abs(z.x) > 6) if z.boucle else z.y > -5 + 2 * frac(z, g + 6, .6, .6, 3), lueur=(150, 255, 120), fissure=False),
                 M=(.38, -.14, dict(dents_=dict(manque=(0, 4, 5)))),
                 K=dict(masque=lambda z: ((dx(z, 0) < 1.2 + 1.5 * frac(z, g + 8, .4, .4, 3) - .25 * z.y + 2.4) | (np.abs(z.x) > 9)) & (z.y < 10.6 + 2 * frac(z, g + 9, .6, .1, 3)) if z.boucle else z.x < 0, apres=badge,
                        plaie=((2.6, 4.2, 1.2, 1.5, .0), (1.2, 8.4, 1.0, 1.0, .0))),
                 bD=dict(long=8.6), bG=dict(long=0, plaie_ht=((0, 3.0, .9, 1.2),), plaie_av=((.2, 2.6, .8, 1.4, .26),)), jD=dict(long=9.4, chauss=None), jG=dict(long=12),
                 chauss=lambda q: chaussure("", (50, 46, 44), q))
    B.append(plan_lueur("torse", 1.0, -8.9, -2.29, 3.0, 6.8, [(1.5, 1.3, 1), (1.1, 1.9, 0), (2.1, 1.7, 0), (.5, 5.2, 1), (.9, 5.8, 0)], (150, 255, 110)))
    B.append(plan_lueur("brasG", -1.2, 1.4, -1.79, 2.4, 3.0, [(1.1, 1.2, 1), (1.6, 1.9, 0)], (150, 255, 110)))
    B.append(plan_lueur("avbrasG", -1.0, 1.2, -1.54, 2.0, 3.0, [(1.0, 1.2, 1), (.6, 2.0, 0)], (150, 255, 110)))
    B.append(plan_lueur("tete", -3.0, -7.6, -3.78, 6.0, 2.0, [(1.2, .9, 0), (4.4, .6, 1), (3.3, 1.3, 0)], (150, 255, 110)))
    return B, pose(2, g)


# ================================================================================================ MILITAIRE
_CAM = [c255(92, 90, 56), c255(56, 66, 38), c255(92, 68, 42), c255(30, 30, 24)]


def _treillis(genre, g, cols=_CAM):
    def f(t, d=1, dy=0.):
        for z in t.zones:
            z.y = z.y + dy
        camouflage(t, cols, g + 7); plis(t, genre, g, 1.4); crasse(t, 6, 15, g + 1, k=.5)
        for z in t.zones:
            z.y = z.y - dy
    return f


def casque_mil():
    g, ton = 17000, c255(146, 134, 112)
    B = base(g, ton, _treillis("torse", g + 1), _treillis("manche", g + 2), _treillis("jambe", g + 3), T=dict(peau_=peau_trou(g, 2.6, 5.6, 1.5, 1.8), globe=-1), M=None,
             bD=dict(long=10.4, fin_="coude"), bG=dict(long=10.4), jD=dict(long=12, apres=lambda p: griffures(p, .4, 2.2, 2.6, g + 8, -.3)), jG=dict(long=12),
             chauss=lambda q: chaussure("", (70, 54, 38), q))
    # langue qui pend : la mâchoire est partie
    def lang(t):
        for z in t.zones:
            z.c[:] = c255(118, 62, 58); z.c *= (1 + .8 * frac(z, g + 21, 1.5, 1.2, 3))[..., None]
            z.pose(doux(0, 1.4, 1.1 - z.y), c255(50, 16, 16), .8); z.b[:] = .3
        z = t.tour
        x = np.where(np.abs(dx(z, 0)) < 1.2, dx(z, 0), dx(z, 2.375))
        z.a = np.where((np.abs(x) ** 2.4 + np.clip((z.y - 1.6) / 1.0, 0, 2) ** 2.4) < .92, 1, 0)
    piece(B, "tete", -.9, -.9, -3.5, 1.875, 2.6, .5, lang, AVANT | ARRIERE, "langue", r=(.10, 0, -.2))

    def cq(t):
        casque_p((74, 80, 52), g + 5, (3.3, 2.7), .6)(t)
        z = t.tour
        camo = nu(t.w, t.h, t.d); camouflage(camo, _CAM, g + 9)
        for a, b in zip(t.zones, camo.zones):
            a.c = a.c * .35 + b.c * .65
            n = np.abs(((a.s + a.y) / .8) % 1 - .5) < .07
            a.fonce((n | (np.abs(((a.s - a.y) / .8) % 1 - .5) < .07)) * 1., .72)                # filet
        z.pose(rect(z, -50, 2.0, 50, 2.5), c255(40, 42, 30), .9)
        z.pose(rect(z, -1.7, .9, 1.7, 2.0), c255(30, 30, 30)); z.pose(rect(z, -1.4, 1.1, -.2, 1.8), c255(84, 110, 120)); z.pose(rect(z, .2, 1.1, 1.4, 1.8), c255(84, 110, 120))   # lunettes relevées
    coiffe(B, 8.5, 5.25, 8.75, -8.8, cq, nom="casque")
    piece(B, "tete", -3.9, -3.9, -2.4, 7.8, .5, 2.0, lambda t: [q.c.__setitem__(slice(None), c255(40, 40, 30)) for q in t.zones], DROITE | GAUCHE | DESSOUS, "jugulaire", ombre=False)

    def gil(t):
        etoffe2(t, c255(120, 102, 68), g + 30, "torse", .6, .7)
        z = t.tour
        for y in (1.0, 2.0, 3.0):
            for x0 in (-3.9, 8.1):
                q = rect(z, x0, y, x0 + 7.8, y + .5); z.r += .14 * q; z.fonce(q, 1.15); z.fonce(rect(z, x0, y + .5, x0 + 7.8, y + .65), .45)
        for x in (-3.9, -1.3, 1.3):
            poche(z, x, 4.2, x + 2.5, 7.3, .9, c255(110, 92, 60), k=.3)
        z.pose(rect(z, -3.4, .15, -.9, .85), c255(40, 42, 30))
        sang2(z, coulures(z, -1.5, 3.5, 0, 5, 8, g + 31, .18), .85, True)
        q = t.dessus
        q.a = np.where(np.hypot(q.x / 2.4, (q.y + t.d / 2) / 2.) < 1, 0, q.a)
    piece(B, "torse", -4.375, -11.9, -2.75, 8.75, 7.75, 5.5, gil, COTES | DESSUS, "gilet")
    return B, pose(6, g)


def officier():
    g, ton = 18000, c255(150, 140, 126)
    vert = c255(46, 62, 44)

    def veste(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            col = poly(z, [(-1.5, 0), (1.5, 0), (.25, 3.6), (-.25, 3.6)])
            z.pose(col, c255(196, 190, 160)); z.pose(poly(z, [(-.4, .2), (.4, .2), (.25, .9), (.45, 3.4), (0, 3.9), (-.45, 3.4), (-.25, .9)]), c255(40, 38, 30))
            couture(z, 0, 3.6, 12, None)
            for y in (4.4, 6.0, 7.6, 9.2):
                for x in (-.75, .75):
                    q = ellipse(z, x, y, .24, .24); z.pose(q, c255(206, 170, 70)); z.b = np.maximum(z.b, q)
            for i in range(3):                                                             # rubans de décorations
                for j in range(4):
                    z.pose(rect(z, 1.3 + j * .6, 2.2 + i * .45, 1.82 + j * .6, 2.55 + i * .45), c255(*[(170, 40, 36), (220, 190, 60), (40, 70, 150), (230, 230, 220), (40, 110, 60)][(i * 3 + j) % 5]))
            ceinture(z, 9.9, 10.9, c255(70, 44, 26), c255(206, 170, 70), passants=False)
            q = t.dessus
            for s in (-1, 1):
                m = (np.abs(q.x - s * 3.) < .9); q.pose(m * 1., c255(206, 170, 70), .9)
        else:
            for y in (8.6, 9.1):
                z.pose(rect(z, -50, y, 50, y + .3), c255(206, 170, 70), .9)
    haut, manche, pant = habit("torse", vert, g + 1, .45, 1.2, plus=veste), habit("manche", vert, g + 2, .45, 1.2, plus=veste), habit("jambe", vert * .9, g + 3, .5, 1.3,
                                                                                                                             plus=lambda t, d, dy: t.tour.pose(rect(t.tour, 3.5 * d - .2, -1, 3.5 * d + .2, 14), c255(150, 36, 36), .9))
    B = base(g, ton, haut, manche, pant, T=dict(peau_=lambda z: (z.x < 1.4 + 1.8 * frac(z, g + 6, .7, .7, 3)) | (np.abs(z.x) > 8) if z.boucle else np.ones(z.a.shape, bool), cheveux_=tif((150, 146, 138), g, 1.6, 3., 6.4), globe=-1),
             M=(.16, .04), trou=(-.2, 9.6, 2.0, 1.4, "boyaux"), bD=dict(long=10.4), bG=dict(long=10.4, mains=dict(os_=True)), jD=dict(long=12), jG=dict(long=12, plaie_h=((2.2, 3.6, 1.2, 1.4, .3),),
                                                                                                                                                        masque_h=lambda z: ~dechirure(z, 2.2, 3.6, 1.7, 1.9, g + 8) if z.boucle else np.ones(z.a.shape, bool)),
             chauss=lambda q: chaussure("", (26, 24, 24), q, lacets=(26, 24, 24), sale=.4))

    def beret(t):
        etoffe2(t, c255(150, 26, 34), g + 5, "torse", .4, .4)
        z = t.tour
        z.pose((z.y > t.h - .45) * 1., c255(26, 24, 24)); q = ellipse(z, -2.2, .9, .55, .55); z.pose(q, c255(206, 170, 70)); z.b = np.maximum(z.b, q)
    piece(sans_dessus(B), "tete", -3.8, -8.55, -4.2, 8.9, 1.75, 8.5, beret, COTES | DESSUS, "beret", r=(0, 0, .12), piv=(0, -8, 0))
    return B, pose(2, g + 3)


def pilote():
    g, ton = 19000, c255(140, 142, 136)
    sauge = c255(96, 112, 84)

    def comb(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            z.pose(rect(z, -.16, 0, .16, 12), c255(190, 186, 170)); z.fonce((np.abs(z.x) < .16) * (np.abs((z.y / .22) % 1 - .5) < .2), .55)
            poche(z, -3.4, 2.0, -1.2, 4.2, .0, c255(84, 98, 74)); z.pose(rect(z, 1.3, 1.9, 3.2, 2.7), c255(30, 40, 90)); z.pose(rect(z, 1.5, 2.1, 3.0, 2.3), c255(220, 220, 210))
            for s in (-1, 1):                                                              # harnais
                z.pose(rect(z, s * 2.2 - .45, 0, s * 2.2 + .45, 12), c255(54, 58, 50)); z.r += .12 * rect(z, s * 2.2 - .45, 0, s * 2.2 + .45, 12)
                z.pose(rect(z, 12 + s * 2.2 - .45, 0, 12 + s * 2.2 + .45, 12), c255(54, 58, 50))
            z.pose(rect(z, -50, 5.4, 50, 6.2), c255(54, 58, 50)); q = rect(z, -.7, 5.2, .7, 6.4); z.pose(q, c255(170, 172, 168)); z.b = np.maximum(z.b, q)
    haut, manche, pant = habit("torse", sauge, g + 1, .5, 1.3, plus=comb), habit("manche", sauge, g + 2, .5, 1.3), habit("jambe", sauge, g + 3, .6, 1.3,
                                                                                                                      plus=lambda t, d, dy: poche(t.tour, d * 2.2 - 1.1, 3. - dy, d * 2.2 + 1.1, 5.6 - dy, .7))
    B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, 0, 6.4, 3.4, 1.6), fissure=False), M=(.30, .22, dict(dx_=.25, os_=True)),
             trou=(2.0, 8.0, 1.2, 1.6, "cotes"), bD=dict(long=10.4), bG=dict(long=6.0, plaie_av=((.2, 2.8, .8, 1.3, .28),)), jD=dict(long=12), jG=dict(long=12, os_t=True),
             chauss=lambda q: chaussure("", (30, 28, 28), q, lacets=(60, 58, 54), haut=1.75))

    def cq(t):
        casque_p((222, 222, 214), g + 5, (3.3, 4.3), .45, brille=.6)(t)
        z = t.tour
        m = (np.abs(z.x) < 3.9) & (z.y > 2.1) & (z.y < 4.3)
        z.c = np.where(m[..., None], c255(20, 24, 34) * (1 + .5 * frac(z, g + 6, 1, 1, 2))[..., None], z.c); z.b = np.where(m, .9, z.b)
        z.pose(m * (np.abs(dx(z, -1.4) + (z.y - 3.2) * .9) < .22), c255(120, 150, 190), .7)                      # reflet
        z.pose(trait(z, 1.2, 2.3, 2.3, 4.2, .1) * m, c255(200, 204, 210), .8); z.pose(trait(z, 1.7, 3.1, 2.9, 2.9, .08) * m, c255(200, 204, 210), .8)   # fêlure
        z.pose(rect(z, -50, .9, 50, 1.3), c255(190, 60, 40), .85)
        for s in (-1, 1):
            q = ellipse(z, s * 7.7, 4.4, 1.5, 1.5); z.pose(q, c255(60, 62, 66)); z.r += .2 * q
    coiffe(B, 8.5, 6.5, 8.75, -8.8, cq, nom="casque de vol")
    # tuyau d'oxygène qui pend
    def tuyau(t):
        for z in t.zones:
            z.c[:] = c255(50, 54, 50); z.fonce((np.abs((z.y / .5) % 1 - .5) < .2) * 1., .6); z.r += .15 * (np.abs((z.y / .5) % 1 - .5) > .2)
    piece(B, "tete", -1.6, -1.4, -4.3, 1.25, 6.5, 1.25, tuyau, COTES | DESSOUS, "tuyau", r=(.12, 0, .22))
    return B, pose(1, g + 2)


# ================================================================================================ POLICE
def antiemeute():
    g, ton = 20000, c255(138, 146, 140)
    marine = c255(26, 32, 50)

    def tenue(t, d=1, dy=0):
        z = t.tour
        if t.w < 5 and t.h < 6 and dy:                                                     # protège-tibias
            m = (np.abs(z.x) < 1.9) & (z.y > .3) & (z.y < 5.0)
            z.c = np.where(m[..., None], c255(20, 20, 24) * (1 + .5 * frac(z, g + 40, 2, 2, 2))[..., None], z.c); z.r += .25 * m; z.b = np.where(m, .5, z.b)
            for y in (1.6, 3.2):
                z.fonce((np.abs(z.y - y) < .08) * m, .5)
    haut, manche, pant = habit("torse", marine, g + 1, .5), habit("manche", marine, g + 2, .5), habit("jambe", marine, g + 3, .6, plus=tenue)
    B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, -2.4, 5.6, 1.5, 1.8), globe=1), M=(.34, -.12, dict(dents_=dict(manque=(4, 5)))),
             bD=dict(long=10.4), bG=dict(long=10.4, os_av=True), jD=dict(long=12), jG=dict(long=12, plaie_h=((2.4, 3.4, 1.3, 1.5, .34),),
                                                                                         masque_h=lambda z: ~dechirure(z, 2.4, 3.4, 1.8, 2.0, g + 8) if z.boucle else np.ones(z.a.shape, bool)),
             chauss=lambda q: chaussure("", (26, 26, 28), q, lacets=(26, 26, 28), haut=1.75))

    def cq(t):
        casque_p((28, 34, 56), g + 5, (3.45, 2.6), .4, brille=.7)(t)
        z = t.tour
        z.pose(rect(z, -50, .9, 50, 1.25), c255(214, 216, 220), .9)
        mot(z, "POLICE", 12.6, 2.2, 1.0, c255(214, 216, 220))
    coiffe(B, 8.5, 6.25, 8.75, -8.8, cq, nom="casque")

    def visiere(t):
        z = t.tour
        z.c[:] = c255(150, 176, 190)
        cadre = (z.y < .35) | (np.abs(z.x) > 3.55) | (z.y > t.h - .22)
        refl = (np.abs(((z.x + z.y * .8) / 2.6) % 1 - .5) < .035) & (z.y > .5)
        fel = (trait(z, -1.6, 1.6, -.3, 3.9, .1) + trait(z, -1.6, 1.6, -3., 2.4, .1) + trait(z, -1.6, 1.6, -1.1, .4, .1) + trait(z, -1.6, 1.6, .2, 1.2, .1) + ellipse(z, -1.6, 1.6, .28, .28)) > .5
        sg = gouttes(z, 1.8, 3.0, 1.3, g + 50, 12) > .5
        z.c = np.where(cadre[..., None], c255(24, 26, 34), z.c); z.c = np.where(fel[..., None], c255(226, 232, 236), z.c); z.c = np.where(sg[..., None], SANG, z.c)
        z.a = np.where(cadre | refl | fel | sg, 1, 0)
    piece(B, "tete", -3.75, -6.6, -4.75, 7.5, 5.0, .25, visiere, AVANT, "visiere", r=(.06, 0, 0), ombre=False)

    def gil(t):
        dur(t, c255(22, 24, 30), g + 30, .5, .6, .35)
        z = t.tour
        for y in (2.6, 5.0):
            z.fonce((np.abs(z.y - y) < .09) * 1., .5); z.r += .12 * (z.y > y)
        mot(z, "POLICE", 0, .9, 1.15, c255(222, 226, 230)); mot(z, "POLICE", 12.75, 1.2, 1.5, c255(222, 226, 230))
        q = t.dessus
        q.a = np.where(np.hypot(q.x / 2.4, (q.y + t.d / 2) / 2.) < 1, 0, q.a)
        for s in (-1, 1):
            m = trait(z, s * 1.6, 3.2, s * 2.6, 6.4, .2); z.pose(m, c255(70, 26, 22))
    piece(B, "torse", -4.375, -11.9, -2.75, 8.75, 8.0, 5.5, gil, COTES | DESSUS, "gilet pare-coups")
    for c, s in (("D", -1), ("G", 1)):
        piece(B, "bras" + c, -2.1, -1.6, -2.1, 4.25, 2.75, 4.25, lambda t: dur(t, c255(22, 24, 30), g + 33, .5, .6, .35), AVANT | ARRIERE | DESSUS | (DROITE if s < 0 else GAUCHE), "epauliere")
    return B, pose(4, g + 1)


# ================================================================================================ PRISON ET GARDIENS
def enchaine():
    g, ton = 21000, c255(150, 140, 122)
    pant = habit("jambe", ORANGE, g + 3, plus=lambda t, d, dy: t.tour.pose(rect(t.tour, 3.6 * d - .35, -1, 3.6 * d + .35, 14), c255(196, 184, 160), .8))

    def torse_nu(t):
        z = t.tour
        for s in (-1, 1):                                                                 # pectoraux, côtes sous la peau, tatouages
            z.r += .2 * ellipse(z, s * 2., 2.6, 1.7, 1.3, 0, .6)
        for i in range(4):
            y = 5.2 + i * .95
            z.fonce(np.exp(-((z.y - y - .08 * np.abs(z.x)) / .13) ** 2) * (np.abs(z.x) < 3.8) * (np.abs(z.x) > .6), .7)
        tat = c255(24, 36, 44)
        for s in (-1, 1):
            z.fonce(np.exp(-((z.y - 3.9 + .5 * np.cos(dx(z, s * 2.) * 1.2)) / .13) ** 2) * (np.abs(dx(z, s * 2.)) < 1.8), .6)
            z.pose(ellipse(z, s * 2.2, 3.1, .22, .22), c255(96, 60, 54))
        z.fonce(ellipse(z, 0, 9.4, .22, .3), .45)
        mot(z, "4072", 12, 2.4, 1.6, tat, .85); mot(z, "DZ", -2.1, 1.3, 1.2, tat, .85)
        z.pose((np.abs(np.hypot(dx(z, 2.2), z.y - 1.6) - .8) < .12) * 1., tat, .85); z.pose(trait(z, 1.65, 1.05, 2.75, 2.15, .14), tat, .85); z.pose(trait(z, 2.75, 1.05, 1.65, 2.15, .14), tat, .85)
        griffures(t, -1.6, 6.2, 3.2, g + 12, .3, 4, .7)
    B = base(g, ton, None, None, pant, T=dict(peau_=lambda z: (z.y > 6.0 - .5 * np.abs(z.x) + 1.4 * frac(z, g + 6, .7, .7, 3)) | (z.y < 2.4) | (np.abs(z.x) > 4.2) if z.boucle else np.ones(z.a.shape, bool), fissure=False),
             M=(.30, 0, dict(os_=True, dents_=dict(manque=(2, 5)))), K=dict(apres=torse_nu), bD=dict(long=0), bG=dict(long=0, plaie_ht=((0, 3.4, 1.0, 1.3, .3),)),
             jD=dict(long=12, chauss=None), jG=dict(long=8.8, chauss=None))
    fer = lambda t: (dur(t, c255(112, 116, 124), g + 40, .5, .6, .7), t.tour.pose(doux(.05, .2, frac(t.tour, g + 41, 1, 1, 3)), c255(110, 64, 34), .7))
    chaine(B, "torse", -3.6, -11.6, -2.8, 12.5, g + 42, r=(0, 0, -.62), w=3.25, pas=2.0, piv=(-3.6, -11.6, -2.8))
    chaine(B, "torse", 3.6, -11.6, -2.9, 12.5, g + 45, r=(0, 0, .62), w=3.25, pas=2.0, piv=(3.6, -11.6, -2.9))
    piece(B, "torse", -1.5, -6.9, -3.4, 3., 3.25, .875, lambda t: (dur(t, c255(196, 156, 56), g + 46, .5, .5, .7), t.tour.pose(ellipse(t.tour, 0, 2.0, .42, .6), c255(20, 18, 16))), COTES & ~ARRIERE | DESSOUS, "cadenas")
    for c in "DG":
        piece(B, "avbras" + c, -1.9, 3.3, -1.95, 3.75, 1.6, 3.9, fer, COTES, "menotte")
    chaine(B, "avbrasD", 0, 4.9, -.1, 7., g + 43, r=(.9, 0, 0), w=2.75, pas=1.75)
    chaine(B, "avbrasG", 0, 4.9, -.1, 5., g + 44, r=(.7, 0, 0), w=2.75, pas=1.75)
    piece(B, "torse", -2.1, -12.5, -2.2, 4.25, 1.5, 4.4, lambda t: (dur(t, c255(120, 124, 132), g + 47, .5, .6, .7), t.tour.fonce((t.tour.y > 1.2) * 1., .5)), COTES, "collier")   # carcan au cou
    pan(B, "bassin", 8.4, 3.75, 4.6, -1.0, lambda t: habit("torse", ORANGE, g + 50, .7, 1.6)(t), g + 51, .9)       # la veste orange nouée à la taille
    return B, pose(6, g + 1)


def gardien():
    g, ton = 22000, c255(146, 136, 118)
    beige, brun = c255(182, 164, 118), c255(72, 54, 38)

    def ch(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            couture(z, 0, 0, 12, None)
            for y in (2.0, 3.6, 5.2, 6.8, 8.4):
                z.pose(ellipse(z, .25, y, .14, .14), c255(90, 70, 50))
            for s in (-1, 1):
                poche(z, s * 2.3 - 1.1, 2.6, s * 2.3 + 1.1, 4.9, .7, bouton=c255(90, 70, 50))
            z.pose(poly(z, [(-.42, .2), (.42, .2), (.3, .9), (.6, 5.6), (0, 6.5), (-.6, 5.6), (-.3, .9)]), brun)
            st = poly(z, [(-2.3, 1.2), (-1.9, 2.0), (-1.0, 2.0), (-1.7, 2.6), (-1.4, 3.5), (-2.3, 3.0), (-3.2, 3.5), (-2.9, 2.6), (-3.6, 2.0), (-2.7, 2.0)])
            z.pose(st, c255(210, 176, 70)); z.b = np.maximum(z.b, st)
            ceinture(z, 9.8, 11., c255(34, 28, 24), c255(170, 150, 90), passants=False)
            for i, x in enumerate((3.0, 3.3, 3.6)):                                         # trousseau de clés
                z.pose(trait(z, x, 11., x + (i - 1) * .3, 12., .12), c255(206, 180, 80))
            q = t.dessus
            for s in (-1, 1):
                q.pose((np.abs(q.x - s * 3.) < .8) * 1., brun, .9)
    haut, manche, pant = habit("torse", beige, g + 1, .55, plus=ch), habit("manche", beige, g + 2, .55), habit("jambe", brun, g + 3, .6,
                                                                                                       plus=lambda t, d, dy: t.tour.pose(rect(t.tour, 3.5 * d - .16, -1, 3.5 * d + .16, 14), beige, .8))
    B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, 2.6, 4.4, 1.9, 2.4), cheveux_=tif((70, 52, 36), g, 1.4, 3.0, 6.6), globe=1), M=(.26, .14, dict(dx_=.15)),
             trou=(-1.8, 7.8, 1.4, 1.6, "cotes"), bD=dict(long=5.2, plaie_av=((0, 2.8, .8, 1.3, .28),)), bG=dict(long=5.2), jD=dict(long=12), jG=dict(long=12, apres=lambda p: griffures(p, 0, 2.2, 2.6, g + 8)),
             chauss=lambda q: chaussure("", (36, 30, 26), q, lacets=(36, 30, 26)))

    def kepi(t):
        etoffe2(t, brun, g + 5, "torse", .4, .4)
        z = t.tour
        z.pose((z.y > t.h - .6) * 1., c255(26, 22, 20)); z.pose((np.abs(z.y - (t.h - .75)) < .1) * 1., c255(210, 176, 70))
        q = ellipse(z, 0, .95, .6, .7); z.pose(q, c255(210, 176, 70)); z.b = np.maximum(z.b, q)
    coiffe(B, 8.5, 2.5, 8.5, -8.9, kepi, nom="casquette")
    piece(B, "tete", -3.5, -6.9, -5.9, 7., .375, 2.2, lambda t: dur(t, c255(22, 20, 20), g + 6, .3, .3, .6), AVANT | DESSUS | DESSOUS | DROITE | GAUCHE, "visiere", r=(.2, 0, 0))
    piece(B, "bassin", -5.1, -.8, -.6, 1., 7.5, 1., lambda t: dur(t, c255(24, 22, 22), g + 9, .4, .5, .5), COTES | DESSOUS, "matraque", r=(.12, 0, .10))
    return B, pose(3, g + 2)


def vigile():
    g, ton = 23000, c255(120, 98, 80)
    noir, fluo = c255(30, 30, 36), c255(232, 214, 40)

    def bl(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            couture(z, 0, 0, 12, c255(150, 150, 150))
            mot(z, "SECURITE", 12.75, 2.4, 1.2, fluo); mot(z, "SECURITE", -2.05, 2.5, .62, fluo)
            z.pose(rect(z, -50, 10.6, 50, 12), c255(20, 20, 24)); z.fonce((z.y > 10.6) * (np.abs((z.s / .3) % 1 - .5) < .2), .7)
            z.pose(rect(z, -50, 5.6, 50, 6.1), fluo, .9)
        else:
            z.pose(rect(z, -50, 2.6, 50, 3.1), fluo, .9)
    haut, manche, pant = habit("torse", noir, g + 1, .45, 1.6, plus=bl), habit("manche", noir, g + 2, .45, 1.6, plus=bl), habit("jambe", noir * .9, g + 3, .6)
    B = base(g, ton, haut, manche, pant, T=dict(moitie=True, peau_=lambda z: (z.x < 1.2 + 1.8 * frac(z, g + 6, .7, .7, 3)) if z.boucle else np.ones(z.a.shape, bool), fissure=False),
             M=(.18, -.06), bD=dict(long=10.4), bG=dict(long=10.4, mains=dict(doigts=(0, 3))), jD=dict(long=12, os_t=True), jG=dict(long=12),
             chauss=lambda q: chaussure("", (24, 24, 26), q, lacets=(24, 24, 26), haut=1.75), sang_=7)
    piece(B, "bassin", 4.0, -.6, -.7, 1.25, 4.5, 1.25, lambda t: (dur(t, c255(40, 40, 44), g + 9, .3, .5, .6), t.tour.pose((t.tour.y > 3.4) * 1., fluo, .8)), COTES | DESSOUS, "lampe", r=(.1, 0, -.08))
    return B, pose(1, g + 4)


# ================================================================================================ FORÊT
def bucheron():
    g, ton = 24000, c255(150, 132, 110)
    vert, noir = c255(40, 96, 56), c255(24, 28, 26)

    def car(genre, gg):
        def f(t, d=1, dy=0.):
            carreaux(t, vert, noir, c255(150, 170, 120), 2.); plis(t, genre, gg, 1.4)
            if t.w > 7:                                                                    # bretelles
                z = t.tour
                for s in (-1, 1):
                    for x in (s * 2.3, 12 + s * 2.3):
                        q = rect(z, x - .5, 0, x + .5, 12); z.pose(q, c255(232, 112, 20)); z.r += .12 * q
        return f

    def chaps(t, d=1, dy=0):
        z = t.tour
        m = (np.abs(z.x) < 2.6)
        z.c = np.where(m[..., None], c255(232, 112, 20) * (1 + .5 * frac(z, g + 44, 1.5, 1.5, 3))[..., None], z.c)
        z.pose(doux(.05, .2, frac(z, g + 45, .8, .8, 3)) * m, c255(70, 50, 30), .7)
    pant = habit("jambe", c255(40, 44, 48), g + 3, .7, plus=chaps)

    def barbe(b):
        z = b.tour
        m = (z.y > 5.3 + .35 * np.cos(z.x * .8) + .5 * frac(z, g + 15, 2.5, .3, 2)) & (np.abs(z.x) < 6.2)
        n = frac(z, g + 16, 6, .4, 2)
        z.c = np.where(m[..., None], c255(96, 62, 34) * (1 + 1.2 * n)[..., None], z.c); z.r += .3 * m * (.5 + n)
    B = base(g, ton, car("torse", g + 1), car("manche", g + 2), pant, T=dict(peau_=peau_trou(g, -2.3, 3.8, 1.4, 1.5), extra=barbe, globe=1, fissure=False), M=(.22, 0, dict(peau_=1.)),
             trou=(-2.2, 8.6, 1.3, 1.5, "boyaux"), bD=dict(long=5.0, plaie_av=((0, 2.6, .9, 1.4, .28),)), bG=dict(long=5.0), jD=dict(long=12), jG=dict(long=12, apres=lambda p: griffures(p, .3, 1.8, 3., g + 8, -.3, 4)),
             chauss=lambda q: chaussure("", (92, 62, 36), q, lacets=(200, 170, 60), haut=1.75))
    coiffe(B, 8.5, 3.6, 8.75, -8.9, casque_p((236, 116, 20), g + 5, (3.4, 2.6), .5, brille=.5), nom="casque")
    for s in (-1, 1):
        piece(B, "tete", s * 4.2 - .5, -6.2, -1.6, 1., 3., 3., lambda t: dur(t, c255(26, 26, 28), g + 6, .3, .3, .4), (DROITE if s < 0 else GAUCHE) | AVANT | ARRIERE, "antibruit")
    # la hache plantée dans l'épaule
    piece(B, "torse", 2.2, -19.4, 1.9, .875, 11., .875, lambda t: (dur(t, c255(150, 112, 66), g + 50, .5, .3, .1), [q.fonce((np.abs(frac(q, g + 51, 4, .3, 2)) < .03) * 1., .7) for q in t.zones]), COTES | DESSUS, "manche de hache", r=(-.55, 0, .8), piv=(2.6, -8.4, 2.3))
    piece(B, "torse", 2.4, -10.6, .2, .375, 3., 3.6, lambda t: (dur(t, c255(120, 124, 130), g + 52, .5, .8, .8), t.tour.pose(doux(1.4, 2.6, t.tour.y), SANG, .85)), DROITE | GAUCHE | DESSUS | ARRIERE | DESSOUS, "fer de hache", r=(-.55, 0, .8), piv=(2.6, -8.4, 2.3))
    return B, pose(0, g + 3)


def campeur():
    g, ton = 25000, c255(160, 150, 136)
    rouge = c255(196, 34, 40)

    def kw(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            z.pose(rect(z, -.14, 0, .14, 12), c255(230, 226, 214)); z.fonce((np.abs(z.x) < .14) * (np.abs((z.y / .22) % 1 - .5) < .2), .6)
            z.pose(rect(z, -50, 3.4, 50, 4.0), c255(236, 236, 230), .9)
            poche(z, -3.6, 7.2, -1.2, 9.8, .0); poche(z, 1.2, 7.2, 3.6, 9.8, .0)
        for q in t.zones:
            q.b[:] = .4
    haut, manche, short = habit("torse", rouge, g + 1, .5, 1.5, plus=kw), habit("manche", rouge, g + 2, .5, 1.5, plus=kw), habit("jambe", c255(150, 132, 96), g + 3, .7)
    B = base(g, ton, haut, manche, short, T=dict(peau_=lambda z: ~(z.boucle & (np.hypot(dx(z, 1.4) / 4.2, (z.y - 5.9) / 3.0) + 1.3 * frac(z, g + 6, .55, .55, 4) < .92)), lueur=(255, 190, 90)),
             M=(.40, .1, dict(os_=True)), trou=(1.9, 8.2, 1.3, 1.5, "cotes"), bD=dict(long=10.4), bG=dict(long=8.2), jD=dict(long=5.0, plaie_b=((.2, 2.4, .8, 1.5, .28),)), jG=dict(long=5.0, os_t=True),
             chauss=lambda q: chaussure("", (110, 84, 50), q, lacets=(60, 150, 190)))
    coiffe(B, 8.5, 9., 8.5, -8.6, capuche_p((196, 34, 40), g + 7, sale=.5, bord_c=(236, 236, 230)), nom="capuche")
    piece(B, "tete", -4.3, -7.3, -4.33, 8.6, 1.0, .25, lambda t: [q.c.__setitem__(slice(None), c255(30, 30, 34)) for q in t.zones], AVANT, "bandeau", ombre=False)
    piece(B, "tete", -.75, -7.6, -4.9, 1.5, 1.5, .75, lambda t: dur(t, c255(44, 44, 48), g + 8, .3, .3, .5), COTES & ~ARRIERE | DESSUS, "lampe frontale")
    B.append(plan_lueur("tete", -.5, -7.35, -4.92, 1., 1., [(.5, .5, 2)], (255, 244, 200)))
    return B, pose(5, g + 2)


# ================================================================================================ VILLE
def livreur():
    g, ton = 26000, c255(132, 112, 92)
    turq = c255(20, 156, 140)

    def polo(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            z.pose(poly(z, [(-1.3, 0), (1.3, 0), (0, 2.6)]), ton * .8); z.pose(rect(z, -50, 0, 50, .5), c255(240, 240, 232), .9)
            z.pose(rect(z, 1.2, 2.2, 3.2, 3.4), c255(240, 240, 232)); z.pose(trait(z, 1.5, 2.8, 2.9, 2.8, .3), turq)
    haut, manche, pant = habit("torse", turq, g + 1, .5, plus=polo), habit("manche", turq, g + 2, .5), habit("jambe", c255(32, 34, 40), g + 3, .6)
    B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, -2.8, 5.2, 1.7, 2.4), cheveux_=tif((26, 22, 22), g, 1.5, 3., 6.6), globe=1), M=(.36, .26, dict(dx_=.3, dents_=dict(manque=(0, 3)))),
             trou=(.6, 8.8, 1.9, 1.5, "boyaux"), bD=dict(long=3.6), bG=dict(long=3.6, os_av=True), jD=dict(long=6.2), jG=dict(long=6.2, plaie_b=((0, 2.8, .7, 1.2, .26),)),
             chauss=lambda q: chaussure("", (226, 226, 220), q, semelle=(236, 236, 232), lacets=(20, 156, 140)))

    def cap(t):
        etoffe2(t, turq, g + 5, "torse", .4, .5)
        z = t.tour
        z.pose(rect(z, -1.2, .5, 1.2, 1.6), c255(240, 240, 232)); z.pose(trait(z, -.8, 1.05, .8, 1.05, .28), turq)
    coiffe(B, 8., 2.2, 8.25, -8.6, cap, nom="casquette")
    piece(B, "tete", -3.2, -6.9, -5.9, 6.4, .375, 2.2, lambda t: etoffe2(t, turq * .8, g + 6, "torse", .3, .5), AVANT | DESSUS | DESSOUS | DROITE | GAUCHE, "visiere", r=(.16, 0, 0))

    def sac(t):
        etoffe2(t, turq, g + 44, "torse", .5, .6)
        z = t.tour
        for q in t.zones:
            q.b[:] = .3
        z.pose(rect(z, 12.5 + 3.2 - 3., 2.4, 12.5 + 3.2 + 3., 7.2), c255(240, 240, 232)); z.pose(trait(z, 13.6, 4.8, 17.8, 4.8, 1.3), turq); z.pose(ellipse(z, 15.7, 4.8, .9, .9), c255(240, 240, 232))
        z.fonce((np.abs(z.y - 1.2) < .08) * 1., .5); z.pose(rect(z, -50, 9.6, 50, 10.), c255(214, 216, 210), .8)
        sang2(z, tache2(z, 9.5, 6.5, 2.2, g + 45), .7, True)
    piece(B, "torse", -4.5, -13.2, 2.3, 9., 10.5, 7., sac, TOUT & ~AVANT, "sac de livraison")
    return B, pose(3, g + 5)


def mariee():
    g, ton = 27000, c255(160, 160, 158)
    blanc = c255(226, 222, 208)

    def dent(t, d=1, dy=0):
        for z in t.zones:
            u, v = (z.s / .9) % 1 - .5, (z.y / .9) % 1 - .5
            z.fonce((np.hypot(u, v) < .16) * 1., .8); z.fonce((np.abs(np.hypot(u, v) - .34) < .05) * 1., .86)
    def bust(t, d=1, dy=0):
        dent(t)
        z = t.tour
        z.fonce(np.exp(-((z.y - 2.6 + .5 * np.cos(z.x * .8)) / .12) ** 2) * (np.abs(z.x) < 4), .6)
        z.pose(rect(z, -50, 8.6, 50, 9.2), c255(206, 196, 170));
    haut = habit("torse", blanc, g + 1, .7, 1.2, plus=bust)
    jup = habit("jambe", blanc, g + 3, .8, 1.5, plus=dent)
    B = base(g, ton, haut, None, jup, T=dict(peau_=peau_trou(g, 2.7, 6.0, 1.5, 1.6), cheveux_=tif((176, 150, 96), g, 1.7, 5.4, 6.6), lueur=(210, 228, 244)), M=(.5, -.06, dict(dents_=dict(manque=(1,)))),
             K=dict(masque=lambda z: (z.y > 2.4 - .5 * np.cos(z.x * .8) + .3 * frac(z, g + 8, 1, .3, 2)) & ~dechirure(z, -2.2, 6.4, 1.8, 2.2, g + 9, .2) if z.boucle else np.zeros(z.a.shape, bool)),
             trou=(-2.2, 6.4, 1.3, 1.7, "cotes"), bD=dict(long=0, plaie_ht=((0, 3.2, .9, 1.3),)), bG=dict(long=0, os_av=True), jD=dict(long=12, chauss=None), jG=dict(long=12, chauss=None), sang_=6)

    def jupe(t):
        habit("torse", blanc, g + 5, .8, 2.2, plus=dent)(t)
        for q in t.zones:
            q.pose(doux(5.5, 12, q.y + 2.5 * frac(q, g + 9, .5, .5, 3)), c255(96, 70, 52), .75)
        sang2(t.tour, tache2(t.tour, -1.5, 2.6, 2.2, g + 10), .8, True); sang2(t.tour, coulures(t.tour, -3.5, .5, 2.6, 6., 8, g + 11, .2), .8, True)
    piece(B, "bassin", -4.6, -1.3, -3.2, 9.25, 4.5, 6.4, jupe, COTES | DESSUS, "jupe (haut)")
    pan(B, "bassin", 11., 8.25, 8.5, 3.0, lambda t: (jupe(t), [q.pose(doux(2.5, 8, q.y + 2.5 * frac(q, g + 9, .5, .5, 3)), c255(96, 70, 52), .75) for q in t.zones]), g + 6, 1.6, COTES | DESSUS, fils=14)

    def voile(t):
        z = t.tour
        z.c[:] = c255(236, 234, 226)
        u, v = (z.s / .75) % 1 - .5, (z.y / .75) % 1 - .5
        m = ((np.floor(z.s * 8) + np.floor(z.y * 8)) % 2 == 0) | (np.hypot(u, v) < .26) & ((np.floor(z.s / .75) + np.floor(z.y / .75)) % 2 == 0) | (z.y < .4)
        z.c *= (1 + .5 * frac(z, g + 20, .6, .6, 3))[..., None]
        z.pose(doux(8, 13, z.y + 3 * frac(z, g + 21, .5, .5, 3)), c255(110, 84, 60), .7)
        z.a = np.where(m & bas_lambeaux(z, t.h - 2.4, g + 22, 1.8, fils=8, larg=20), 1, 0)
    piece(B, "tete", -4.6, -8.5, 3.9, 9.25, 13.5, .5, voile, ARRIERE | AVANT, "voile", r=(-.12, 0, 0), piv=(0, -8.5, 4))
    piece(B, "tete", -4.1, -8.6, -.5, 8.25, 1.25, 4.8, lambda t: (etoffe2(t, c255(236, 234, 226), g + 23, "torse", .3, .4), [q.fonce((np.abs((q.s / .6) % 1 - .5) < .14) * 1., .8) for q in t.zones]), COTES | DESSUS, "diademe")
    return B, pose(5, g + 3)


def cuisinier():
    g, ton = 28000, c255(150, 138, 120)
    blanc = c255(224, 224, 216)

    def veste(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            z.fonce(np.exp(-((dx(z, 1.5) - .1 * z.y + .4) / .08) ** 2) * (z.y < 9), .6)
            for y in (1.6, 3.4, 5.2, 7.0):
                for x in (-1.3, 1.1):
                    q = ellipse(z, x, y, .26, .26); z.pose(q, c255(40, 40, 44))
            z.pose(rect(z, -50, 0, 50, .5), c255(196, 40, 36), .85)
    def pdp(t, d=1, dy=0):
        for z in t.zones:
            z.pose((((np.floor(z.s / .42) + np.floor((z.y + dy) / .42)) % 2) > 0) * 1., c255(30, 30, 34), .85)
    haut, manche, pant = habit("torse", blanc, g + 1, .7, 1.2, plus=veste), habit("manche", blanc, g + 2, .7, 1.2), habit("jambe", c255(206, 206, 200), g + 3, .6, plus=pdp)
    B = base(g, ton, haut, manche, pant, T=dict(peau_=lambda z: (z.y + 1.2 * frac(z, g + 6, .7, .7, 3) < 5.6 + .4 * np.abs(z.x) * (np.abs(z.x) < 4)) | (np.abs(z.x) > 5.5) if z.boucle else np.ones(z.a.shape, bool), globe=-1, fissure=False),
             M=(.44, .08, dict(os_=True)), bD=dict(long=7.4), bG=dict(long=7.4, plaie_av=((.2, 3., .8, 1.2, .28),)), jD=dict(long=12), jG=dict(long=12),
             chauss=lambda q: chaussure("", (30, 30, 32), q, lacets=(30, 30, 32), sale=.4), sang_=3)

    def toque(t):
        etoffe2(t, c255(232, 232, 226), g + 5, "torse", .3, .5)
        for z in t.zones:
            q = np.abs((z.s / .8) % 1 - .5)
            z.fonce(doux(.3, .5, q) * (z.y < t.h - 1.3), .78); z.r += .2 * (q < .3)
        z = t.tour
        z.fonce(np.exp(-((z.y - t.h + 1.3) / .08) ** 2), .6)
        sang2(z, tache2(z, 1.5, 3.4, 1.4, g + 6), .7, True)
    piece(sans_dessus(B), "tete", -3.6, -13.6, -3.7, 7.25, 5.75, 7.5, toque, COTES | DESSUS, "toque", r=(.05, 0, .09), piv=(0, -8, 0))

    def tab(t):
        etoffe2(t, c255(214, 214, 206), g + 30, "torse", 1.0, .8)
        z = t.tour
        sang2(z, tache2(z, -.6, 2.6, 2.0, g + 31), .85, True); sang2(z, tache2(z, 1.6, 5.6, 1.4, g + 32), .8, True); sang2(z, coulures(z, -2.6, 1.6, 3., 4., 7, g + 33, .2), .8, True)
        sang2(z, gouttes(z, 0, 5, 3., g + 34, 26), .8, True)
        z.a = np.where(bas_lambeaux(z, t.h - .9, g + 35, .6, fils=5, larg=8), z.a, 0)
    piece(B, "torse", -3.6, -4.2, -2.65, 7.25, 4.6, .375, tab, AVANT, "tablier (haut)")
    piece(B, "bassin", -3.6, .3, -2.55, 7.25, 8.5, .375, tab, AVANT, "tablier")
    return B, pose(2, g + 6)


def infirmiere():
    g, ton = 29000, c255(164, 160, 160)
    blanc, marine = c255(228, 228, 224), c255(30, 44, 86)

    def bl(t, d=1, dy=0):
        z = t.tour
        if t.w > 7:
            couture(z, 0, 0, 12, None)
            for y in (1.8, 3.6, 5.4, 7.2, 9.):
                z.pose(ellipse(z, .28, y, .15, .15), c255(170, 172, 176))
            cx, cy = -2.2, 2.9
            z.pose(np.maximum(rect(z, cx - .35, cy - 1.05, cx + .35, cy + 1.05), rect(z, cx - 1.05, cy - .35, cx + 1.05, cy + .35)), c255(186, 30, 34))
            poche(z, 1.2, 7.0, 3.4, 9.6, .0)
            v = nu(t.w, t.h, t.d)
            etoffe2(v, marine, g + 31, "torse", 1.2, .5)
            for q in v.zones:
                u = np.abs((q.s / .45) % 1 - .5); q.fonce(doux(.3, .5, u), .8)
            couvrir(t, v, lambda q: (np.abs(dx(q, 0)) > 2.9 + .12 * q.y) & (q.y < 10.2 + frac(q, g + 32, .7, .1, 3)) if q.boucle else np.abs(q.x) > 2.9, .22, .7)
    def mc(t, d=1, dy=0):
        for q in t.zones:
            u = np.abs((q.s / .45) % 1 - .5); q.fonce(doux(.3, .5, u), .8)
    haut, manche, jup = habit("torse", blanc, g + 1, .6, 1.2, plus=bl), habit("manche", marine, g + 2, .5, 1.2, plus=mc), habit("jambe", blanc, g + 3, .7, 1.2)
    B = base(g, ton, haut, manche, jup, T=dict(peau_=peau_trou(g, -2.5, 5.8, 1.6, 1.7), cheveux_=tif((90, 44, 30), g, 1.8, 4.6, 6.2), globe=1, lueur=(214, 230, 244)), M=(.34, .12, dict(dents_=dict(manque=(4,)))),
             trou=(1.5, 7.2, 1.2, 1.6, "cotes"), bD=dict(long=10.4), bG=dict(long=6.4, plaie_av=((.2, 2.8, .8, 1.3, .28),)), jD=dict(long=5.2), jG=dict(long=5.2, plaie_b=((0, 2.6, .7, 1.2, .26),)),
             chauss=lambda q: chaussure("", (222, 222, 216), q, semelle=(190, 190, 186), lacets=(222, 222, 216), sale=.6))

    def calot(t):
        etoffe2(t, c255(236, 236, 230), g + 5, "torse", .3, .4)
        z = t.tour
        z.pose(np.maximum(rect(z, -.28, .45, .28, 1.75), rect(z, -.9, .82, .9, 1.38)), c255(186, 30, 34))
        z.fonce(np.exp(-((z.y - t.h + .3) / .07) ** 2), .7)
    piece(sans_dessus(B), "tete", -3.3, -10.1, -3.5, 6.6, 2.25, 3.2, calot, COTES | DESSUS, "calot", r=(-.08, 0, 0), piv=(0, -8, -2))
    piece(B, "tete", -1.6, -7.4, 3.3, 3.25, 3.25, 2.4, lambda t: cheveux(t, c255(90, 44, 30), g + 9, 12, 12, 12, epais=.3), COTES & ~AVANT | DESSUS | DESSOUS, "chignon")
    return B, pose(0, g + 7)


def ouvrier():
    g, ton = 30000, c255(140, 122, 100)
    orange, gris = c255(240, 108, 16), c255(104, 110, 118)

    def gilet(t, d=1, dy=0):
        z = t.tour
        v = nu(t.w, t.h, t.d)
        etoffe2(v, orange, g + 31, "torse", .8, .6)
        q = v.tour
        for y in (4.8, 7.0):
            m = rect(q, -50, y, 50, y + .8); q.pose(m, c255(206, 210, 206)); q.b = np.maximum(q.b, m * .6); q.fonce(m * (np.abs(((q.s + q.y) / .3) % 1 - .5) < .2), .9)
        for s in (-1, 1):
            for x in (s * 2.4, 12 + s * 2.4):
                m = rect(q, x - .4, 0, x + .4, 4.8); q.pose(m, c255(206, 210, 206))
        couvrir(t, v, lambda q: ((np.abs(dx(q, 0)) > .5 + .1 * np.clip(3 - q.y, 0, 3) ** 2) & (q.y < 9.6 + .8 * frac(q, g + 33, .6, .1, 3)) & ~dechirure(q, .2, 5.2, 1.6, 1.6, g + 34)) if q.boucle else np.abs(q.x) > 1.5, .2, .7)
    haut, manche = habit("torse", gris, g + 1, .7, plus=gilet), habit("manche", gris, g + 2, .7)

    def pant(t, d=1, dy=0.):
        for z in t.zones:
            z.y = z.y + dy
        jean(t, c255(52, 74, 116), g + 3, d); crasse(t, 5, 15, g + 4, k=.7)
        for z in t.zones:
            z.y = z.y - dy
    B = base(g, ton, haut, manche, pant, T=dict(peau_=peau_trou(g, 2.4, 5.4, 1.6, 2.0), cheveux_=tif((40, 30, 24), g, 1.6, 3.2, 6.4), globe=-1), M=(.28, -.16, dict(dx_=-.2)),
             K=dict(plaie=((.2, 5.2, 1.3, 1.3, .0),)), bD=dict(long=6.4), bG=dict(long=6.4, plaie_av=((0, 2.6, .8, 1.4, .28),)), jD=dict(long=12), jG=dict(long=12, os_t=True),
             chauss=lambda q: chaussure("", (150, 112, 60), q, lacets=(60, 50, 40), haut=1.75))
    coiffe(B, 8.5, 3.4, 8.75, -8.9, casque_p((236, 196, 24), g + 5, None, .5, brille=.6), nom="casque")
    piece(B, "tete", -4.6, -6.1, -5.4, 9.25, .375, 10.4, lambda t: dur(t, c255(226, 186, 22), g + 6, .5, .5, .6), TOUT, "bord du casque", r=(.06, 0, 0))
    # la barre de fer qui le traverse
    def fer(t):
        dur(t, c255(110, 84, 66), g + 50, .6, .3, .3)
        for q in t.zones:
            q.fonce((np.abs((q.y / .45) % 1 - .5) < .14) * 1., .7)
        t.tour.pose(np.exp(-((t.tour.y - 10) / 3.) ** 2), SANG, .8)
    piece(B, "torse", -.3, -16.4, -.5, 1., 20., 1., fer, TOUT, "barre de fer", r=(1.05, .7, 0), piv=(.2, -6.4, 0))
    return B, pose(4, g + 8)


# ================================================================================================ la liste
# (nom, fonction, signe qu'on reconnaît de loin, protection)
ZONES = [
    ("CÔTE ET RIVIÈRES", (74, 150, 170), [("Le Noyé", noye, "Gonflé, verdâtre, gilet de sauvetage, algues", ""), ("Le Pêcheur", pecheur, "Ciré jaune, grand chapeau de pluie", "")]),
    ("DÉSERT", (206, 170, 96), [("Le Desséché", desseche, "Maigre, peau brune collée aux os", ""), ("Le Bédouin", bedouin, "Chèche bleu, longue robe couleur sable", "")]),
    ("ZONE RADIOACTIVE", (170, 214, 70), [("Le Liquidateur", liquidateur, "Combinaison jaune fondue, plaies qui luisent", ""), ("L'Irradié", irradie, "Chauve, peau cloquée, lueur verte", "")]),
    ("POLICE", (96, 130, 196), [("Le Policier", policier, "Casquette à damier, nuque brisée", ""), ("L'Anti-émeute", antiemeute, "Casque à visière, gilet et épaulières noirs", "casque, gilet")]),
    ("ZONE MILITAIRE", (120, 140, 84), [("Le Soldat", soldat, "Treillis, demi-crâne", "gilet"), ("Le Casqué", casque_mil, "Casque à filet, gros gilet, sans mâchoire", "casque, gilet"),
                                       ("L'Officier", officier, "Béret rouge, veste à boutons dorés", ""), ("Le Pilote", pilote, "Casque blanc à visière noire, tuyau", "casque")]),
    ("PRISON", (226, 120, 40), [("Le Détenu", detenu, "Tenue orange, ventre vide", ""), ("L'Enchaîné", enchaine, "Torse nu tatoué, chaînes et cadenas", "")]),
    ("GARDIENS", (182, 150, 100), [("Le Gardien", gardien, "Chemise beige, étoile, matraque", ""), ("Le Vigile", vigile, "Tout en noir, SECURITE en jaune", "")]),
    ("FORÊT", (84, 150, 90), [("Le Randonneur", randonneur, "Bonnet, sac à dos, tibia à nu", ""), ("Le Chasseur", chasseur, "Chapka, chemise rouge à carreaux", ""),
                              ("Le Bûcheron", bucheron, "Casque orange, barbe, hache dans l'épaule", "casque"), ("Le Campeur", campeur, "Capuche rouge, lampe frontale allumée", "")]),
    ("VILLE", (170, 176, 190), [("Le Civil", civil, "Costume gris, cravate, tripes dehors", ""), ("Le Livreur", livreur, "Gros sac carré turquoise sur le dos", ""),
                                ("La Mariée", mariee, "Robe et voile blancs", ""), ("Le Cuisinier", cuisinier, "Haute toque, tablier taché", "")]),
    ("HÔPITAL", (130, 200, 190), [("La Patiente", patiente, "Longs cheveux noirs, chemise d'hôpital", ""), ("L'Infirmière", infirmiere, "Blouse blanche, croix rouge, gilet bleu", "")]),
    ("ATELIERS ET CHANTIERS", (226, 190, 60), [("Le Mécano", mecano, "Bleu de travail, troué de part en part", ""), ("L'Ouvrier", ouvrier, "Casque jaune, gilet orange, barre de fer", "casque")]),
]
NOUVEAUX = {f.__name__ for f in (noye, pecheur, desseche, bedouin, liquidateur, irradie, casque_mil, officier, pilote, antiemeute, enchaine, gardien, vigile, bucheron, campeur, livreur, mariee, cuisinier, infirmiere, ouvrier)}


def loin(B):
    """La version de loin : sans doigts séparés ni petits détails."""
    return [b for b in B if b.loin]


if __name__ == "__main__":
    import sys, time, traceback
    for zone, _, L in ZONES:
        for nom, f, signe, prot in L:
            if sys.argv[1:] and f.__name__ not in sys.argv[1:] and not (sys.argv[1] == "nouveaux" and f.__name__ in NOUVEAUX):
                continue
            t = time.time()
            try:
                B, P = f()
            except Exception:
                print(nom); traceback.print_exc(limit=-3); continue
            P = au_sol(B, P)
            cuire(B)
            S = surfaces(B, P)
            im = Image.new("RGBA", (1500, 800), (30, 33, 40, 255))
            for i, (a, w) in enumerate(((-32, 500), (0, 400), (150, 400))):
                im.alpha_composite(vue(S, w, 800, a, 43, (0, 7.2, 0)), (sum((500, 400, 400)[:i]), 0))
            im.alpha_composite(vue(surfaces(loin(B), P), 200, 260, -32, 46, (0, 7.2, 0)), (1300, 0))
            im.alpha_composite(vue(S, 200, 260, -32, 46, (0, 7.2, 0), NUIT), (1300, 270))
            im.convert("RGB").save(TRAVAIL / f"z_{f.__name__}.png")
            print(nom, faces(B), "faces, de loin", faces(loin(B)), round(time.time() - t, 1), "s")
