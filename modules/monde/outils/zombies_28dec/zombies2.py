"""Les huit zombies de la famille de L'Éventré. Chaque fonction rend (boîtes, pose)."""
from corps import *

ORANGE = c255(206, 88, 18)


def habit(genre, col, g, sale=.6, k=1.5, plus=None):
    def f(t, d=1, dy=0.):
        if dy:
            for z in t.zones:
                z.y = z.y + dy
        etoffe2(t, col, g, genre, k, sale)
        if plus:
            plus(t, d, dy)
        if dy:
            for z in t.zones:
                z.y = z.y - dy
    return f


def bas_sale(p, y, g, h):
    for q in p.zones:
        q.pose(doux(y, h, q.y + 2.4 * frac(q, g, .8, .5, 4)), c255(54, 42, 32), .7)


def tronc(w, h, d, ton, g, hab, masque, y=-11.6, dedans=None, faces_=TOUT, plaie=(), apres=None, coeur=True, nom="torse", z0=0):
    """Boîte du torse : peau, plaie, vêtement ; dedans : masque du grand trou (à jour) avec les entrailles derrière."""
    t = membre(w, h, d, ton, g, hab, masque, plaie, veines=.6)
    B = []
    if dedans is not None:
        z = t.tour
        m = dedans(z) > .5
        c = champ(m, True)
        n = frac(z, g + 50, 2, 2, 3)
        z.pose(doux(-.50, -.16, c + n * .35) * ~m, c255(92, 34, 30), .95)
        z.pose(doux(-.20, -.02, c + n * .15) * ~m, c255(34, 11, 12), .9)
        sang2(z, coulures(z, -3, 3, lambda x: h * .72, 2.6, 6, g + 51, .16) * ~m, .8, True)
        z.a = np.where(m, 0, z.a)
    if apres:
        apres(t)
    B.append(Bt("torse", -w / 2, y, -d / 2 + z0, w, h, d, fin(t), faces_, nom=nom))
    return B


def bassin(col_f, ton, g, haut=2.0, ouvert=False, ceint=None, d=3.9, w=7.6):
    t = nu(w, haut, d)
    col_f(t)
    z = t.tour
    if ceint is not None:
        ceinture(z, .35, 1.15, c255(*ceint), c255(120, 104, 70), passants=False)
    if ouvert:
        muscle2_ = nu(w, haut, d); muscle2(muscle2_, g + 4)
        q = t.dessus
        q.c[:] = muscle2_.dessus.c * .8; q.r[:] = muscle2_.dessus.r; q.b[:] = .4
        q.pose(ellipse(q, 0, -d / 2, w * .3, d * .28, 0, .6, .3, g), c255(22, 8, 9), .95)
        sang2(z, coulures(z, -11, 11, 0, 2.6, 22, g + 5, .17), .85, True)
        z.pose(doux(.28 + .3, .0, z.y + .5 * frac(z, g + 6, 1, .1, 2)), c255(70, 22, 20), .95)
    return [Bt("bassin", -w / 2, -haut + .75, -d / 2, w, haut, d, fin(t), COTES | (DESSUS if ouvert else 0), nom="bassin")]


# ------------------------------------------------------------------------------------------------ 1. le détenu, L'Éventré refait
def detenu():
    g, ton = 510, c255(158, 146, 124)
    def num(t, d, dy):
        if t.w > 7:
            lettres(t.tour, "4071", 11.5, 2.0, 1.5, c255(34, 24, 20))
    haut = habit("torse", ORANGE, g + 1, plus=num)
    manche = habit("manche", ORANGE, g + 2)
    def pj(t, d, dy):
        z = t.tour
        z.pose(rect(z, 3.6 * d - .35, -1, 3.6 * d + .35, 14), c255(196, 184, 160), .8)
    pant = habit("jambe", ORANGE, g + 3, plus=pj)
    B = tete(ton, g, peau_=lambda z: ~((z.boucle) & (np.hypot((z.x - 1.9) / 1.5, (z.y - 1.0) / 1.5) + 1.4 * frac(z, g + 6, .8, .8, 3) < .9)))
    B += machoire(ton, g + 60, .20, -.05)
    # thorax ouvert : veste écartée, côtes en avant du trou
    ouv = lambda z: (poly(z, [(-2.5, .55), (2.3, .55), (3.15, 2.8), (2.95, 9), (-3.3, 9), (-3.1, 2.6)]) > .5)
    B += tronc(8, 6.75, 4, ton, g + 70, haut, lambda z: (bas_lambeaux(z, 6.5, g + 71, .7, fils=10) & ~((np.abs(z.x) < 4) & (np.abs(z.x + .1) < 2.6 + .25 * np.minimum(z.y, 4) + .5 * frac(z, g + 72, .8, .8, 3)))) if z.boucle else np.full(z.a.shape, z.y.max() < .1), dedans=ouv, faces_=COTES | DESSUS)
    B.append(boite("torse", -3.2, -11.1, -2.5, cotes_t(6.4, 5.5, 2.25, g + 80, casse=((2, .6, 3.4),)), COTES, nom="cotes"))
    B.append(boite("torse", -2.9, -11.4, -.55, coeur_t(5.8, 6, 1.75, g + 81), AVANT | DESSOUS, nom="dedans"))
    B += [vertebres(5.5, g + 82, y=-5.7, z=-.2)]
    B += bassin(pant, ton, g + 90, 2.25, True)
    B += bras("D", ton, g + 100, manche, 4.4, plaie_av=((0, 2.6, .9, 1.5, .28),))
    B += bras("G", ton, g + 140, manche, 7.0)
    B += jambe("D", ton, g + 200, pant, 10.6, chauss=lambda q: pied_nu(ton, q))
    B += jambe("G", ton, g + 240, pant, 7.6, chauss=lambda q: pied_nu(ton, q))
    P = {"bassin": (.06, 0, .03), "torse": (.26, .10, .04), "tete": (-.20, -.05, -.12), "brasD": (-1.0, 0, .22), "avbrasD": (-.45, 0, -.1), "brasG": (-1.25, 0, -.20), "avbrasG": (-.22, 0, 0),
         "cuisseD": (-.38, 0, .03), "tibiaD": (.34, 0, 0), "cuisseG": (.18, 0, -.05), "tibiaG": (.22, 0, 0), "piedG": (-.25, 0, 0), **griffe("D", .42, .13, 1), **griffe("G", .3, .15, 2, -.1)}
    return B, P


# ------------------------------------------------------------------------------------------------ outils communs
def tif(col, g, haut, cote, nuque, trous=0., epais=.6):
    def f(b):
        h = nu(b.w, b.h, b.d)
        cheveux(h, c255(*col), g, haut, cote, nuque, epais=epais, trous=trous, clair=1.25)
        couvrir(b, h, lambda z: np.ones(z.a.shape, bool), .12, .5)
    return f


def sans_dessus(B, nom="tete"):
    for b in B:
        if b.nom == nom:
            b.faces &= ~DESSUS
    return B


def cotes_visibles(g, w=6.4, y=-11.1, h=6.1, casse=(), dedans=True, x=0, ep=2.25, z=-2.5):
    B = [boite("torse", x - w / 2, y, z, cotes_t(w, h, ep, g, casse=casse, sternum=w > 4), AVANT | DROITE | GAUCHE, nom="cotes")]
    if dedans:
        B.append(boite("torse", x - w / 2 + .3, y - .3, -.55, coeur_t(w - .6, h, 1.75, g + 1), AVANT | DESSOUS, nom="dedans"))
    return B


def boyaux(g, x, y, long, z=-2.5, os="torse"):
    t = nu(2.5, long, .75)
    for q in t.zones:
        on = .34 * np.sin(q.y * 1.7 + 1) + .16 * np.sin(q.y * 3.9)
        a = np.abs(dx(q, -.45) - on); b = np.abs(dx(q, .5) - .28 * np.sin(q.y * 2.3))
        m = (a < .52) & (q.y < long - .2) | (b < .44) & (q.y < long * .62)
        e = np.where(a < .52, a / .52, b / .44)
        q.c[:] = c255(112, 62, 56); q.pose(doux(0, .2, frac(q, g, 1.2, 1.2, 3)), c255(70, 30, 30), .8)
        q.c *= (1.1 - .6 * np.clip(e, 0, 1) ** 2)[..., None]
        q.fonce((np.abs((q.y / .85 + .4 * e) % 1 - .5) < .10) * 1., .55)
        q.pose(doux(long * .7, long, q.y), SEC, .6)
        q.r += .3 * np.sqrt(np.clip(1 - e ** 2, 0, 1)); q.b[:] = .35
        if q.boucle:
            q.a = np.where(m, 1, 0)
    return [boite(os, x - 1.25, y, z, t, AVANT | ARRIERE, nom="boyaux")]


def plein(col, g, k=1.):
    def f(t, d=1, dy=0):
        etoffe2(t, c255(*col), g, "torse", k, .5)
    return f


# ------------------------------------------------------------------------------------------------ 2. le policier : nuque brisée, bras arraché
def policier():
    g, ton = 1200, c255(136, 146, 138)
    ciel, marine = c255(92, 124, 168), c255(30, 38, 62)
    def ch(t, d, dy):
        z = t.tour
        couture(z, 0, 0, 12, None)
        for y in (2.2, 3.8, 5.4, 7.):
            z.pose(ellipse(z, .25, y, .13, .13), c255(210, 204, 186))
        for s in (-1, 1):
            poche(z, s * 2.2 - 1.05, 2.7, s * 2.2 + 1.05, 4.9, .7, bouton=c255(190, 186, 170))
        z.pose(poly(z, [(1.7, 1.2), (2.7, 1.2), (2.6, 2.1), (2.2, 2.5), (1.8, 2.1)]), c255(196, 160, 72)); z.r += .1 * poly(z, [(1.7, 1.2), (2.7, 1.2), (2.6, 2.1), (2.2, 2.5), (1.8, 2.1)])
        z.pose(poly(z, [(-.42, .2), (.42, .2), (.3, .9), (.62, 5.4), (0, 6.4), (-.62, 5.4), (-.3, .9)]), c255(24, 28, 42))     # cravate
        z.r += .16 * poly(z, [(-.42, .2), (.42, .2), (.3, .9), (.62, 5.4), (0, 6.4), (-.62, 5.4), (-.3, .9)])
        lettres(z, "POLICE", 12, 2.2, 1.25, c255(222, 226, 230))
        ceinture(z, 9.7, 11., c255(24, 22, 24), c255(150, 146, 130), passants=False)
        poche(z, 4.4, 9.2, 6.2, 11.6, .6, c255(26, 24, 26))
    def pl(t, d, dy):
        z = t.tour
        z.pose(rect(z, 3.4 * d - .22, -1, 3.4 * d + .22, 14), c255(110, 142, 184), .9)
    haut, manche, pant = habit("torse", ciel, g, .5, plus=ch), habit("manche", ciel, g + 1), habit("jambe", marine, g + 2, .5, plus=pl)
    B = tete(ton, g, peau_=lambda z: ~(z.boucle & (np.hypot((dx(z, -5.2)) / 2.1, (z.y - 5.6) / 1.9) + 1.4 * frac(z, g + 6, .8, .8, 3) < .9)), cheveux_=tif((36, 28, 26), g, 1.3, 2.9, 6.8), globe=0)
    B += machoire(ton, g + 60, .30, .16, dx_=.1)
    # casquette
    c = nu(7.75, 1.9, 8)
    etoffe2(c, marine, g + 5, "torse", .5, .4)
    z = c.tour
    i = (z.y > 1.05)
    z.c = np.where(i[..., None], np.where((((np.floor(z.s / .42) + np.floor((z.y - 1.05) / .425)) % 2) > 0)[..., None], c255(196, 196, 190), c255(22, 26, 40)), z.c)
    z.pose(ellipse(z, 0, .75, .62, .62), c255(186, 150, 66)); z.r += .15 * ellipse(z, 0, .75, .62, .62)
    v = nu(6.75, .375, 2.)
    for q in v.zones:
        q.c[:] = c255(20, 21, 28); q.b[:] = .5
    B = sans_dessus(B) + [Bt("tete", -3.875, -8.45, -4., 7.75, 1.9, 8, fin(c), COTES | DESSUS, nom="casquette"),
                          boite("tete", -3.375, -6.75, -5.7, v, AVANT | DESSUS | DESSOUS, r=(.18, 0, 0), nom="visiere")]
    # le cou ouvert : vertèbres dehors
    B.append(vertebres(3., g + 20, y=-13.4, x=-.9, z=-.6))
    trou_ = lambda z: dechirure(z, 1.7, 7.6, 1.7, 2.0, g + 9, .3)
    def cous(t):
        z = t.dessus
        z.pose(ellipse(z, -.8, -2, 2., 1.5, 0, .3, .3, g), c255(70, 22, 22)); z.pose(ellipse(z, -.8, -2, 1.1, .9, 0, .3, .3, g), c255(24, 8, 9))
        sang2(t.tour, coulures(t.tour, -3.4, .8, 0, 5.5, 8, g + 11, .17), .85, True)
        q = t.tour
        bas_sale(t, 9, g + 12, 14)
    B += tronc(8, 12., 4.5, ton, g + 30, haut, lambda z: ~(trou_(z) if z.boucle else np.zeros(z.a.shape, bool)), dedans=lambda z: dechirure(z, 1.7, 7.5, 1.15, 1.5, g + 9, .3, .4), faces_=COTES | DESSUS, apres=cous)
    B.append(boite("torse", -.4, -6.6, -1.75, cotes_t(3.6, 4.2, .5, g + 40, sternum=False, ecart=1.15), AVANT, nom="cotes"))
    B.append(boite("torse", -.6, -6.8, -1.2, coeur_t(4, 4.5, .5, g + 41), AVANT, nom="dedans"))
    B += bras("D", ton, g + 100, manche, 12, fin_="coude")
    B += bras("G", ton, g + 140, manche, 3.8, plaie_av=((.2, 2.8, .8, 1.3),))
    bo = lambda q: chaussure("", (34, 32, 34), q, lacets=(120, 116, 106))
    B += jambe("D", ton, g + 200, pant, 12, chauss=bo)
    B += jambe("G", ton, g + 240, pant, 8.2, chauss=bo, plaie_b=((0, 3.6, .7, 1.1, .28),))
    P = {"bassin": (.02, 0, -.04), "torse": (.16, -.14, -.06), "tete": (.10, .28, .88, 1.6, -.9, -.5), "brasD": (-.75, 0, .30), "brasG": (-1.35, 0, -.12), "avbrasG": (-.30, 0, .08),
         "cuisseD": (.22, 0, .04), "tibiaD": (.30, 0, 0), "piedD": (-.2, 0, 0), "cuisseG": (-.34, 0, -.05), "tibiaG": (.30, 0, 0), **griffe("G", .45, .12, 4)}
    return B, P


# ------------------------------------------------------------------------------------------------ 3. le soldat : demi-crâne, avant-bras décharné
def soldat():
    g, ton = 2300, c255(150, 132, 104)
    cam = [c255(190, 164, 116), c255(150, 120, 80), c255(112, 88, 60), c255(214, 196, 156)]      # treillis sable : le Casqué garde le vert
    def treillis(genre, gg):
        def f(t, d=1, dy=0.):
            for z in t.zones:
                z.y = z.y + dy
            camouflage(t, cam, g + 7); plis(t, genre, gg, 1.4); crasse(t, 6, 15, gg + 1, k=.5)
            for z in t.zones:
                z.y = z.y - dy
        return f
    def gilet(t, d=1, dy=0):
        treillis("torse", g + 1)(t)
        v = nu(t.w, t.h, t.d)
        etoffe2(v, c255(76, 78, 54), g + 3, "torse", .7, .6)
        z = v.tour
        for y in (3.4, 4.3, 5.2):
            for x0 in (-3.4, 8.6):
                q = rect(z, x0, y, x0 + 6.8, y + .42); z.r += .12 * q; z.fonce(q, 1.16); z.fonce(rect(z, x0, y + .42, x0 + 6.8, y + .56), .45)
        for x in (-3.3, -1.1, 1.1):
            poche(z, x, 6.4, x + 2.1, 9.6, .8, c255(70, 70, 48), k=.22)
        z.pose(rect(z, -3.0, 2.1, -.6, 2.9), c255(38, 40, 30)); z.pose(rect(z, 1., 2.1, 2.6, 2.9), c255(120, 108, 78), .7)
        couvrir(t, v, lambda q: ((q.y > 1.5) & (q.y < 10.2)) | (np.abs(np.abs(dx(q, 0)) - 2.6) < .75) & (q.y < 2) if q.boucle else (q.y.max() < .1) & (np.abs(np.abs(q.x) - 2.6) < .75), .3, .7)
        ceinture(t.tour, 10.4, 11.4, c255(62, 58, 40), None, passants=False)
    B = tete(ton, g, moitie=True, peau_=lambda z: (z.x < 1.2 + 1.8 * frac(z, g + 6, .7, .7, 3)) if z.boucle else np.ones(z.a.shape, bool), cheveux_=tif((62, 46, 32), g, 1.2, 2.4, 6), fissure=False)
    B += machoire(ton, g + 60, .10, -.03, dents_=dict(manque=(5, 6)))
    def coul(t):
        sang2(t.tour, coulures(t.tour, -1, 3.6, 0, 7, 9, g + 11, .18), .85, True)
        t.dessus.fonce(ellipse(t.dessus, 0, -2, 3, 1.8, 0, .8), .4)
    B += tronc(8, 12., 4.5, ton, g + 30, gilet, None, faces_=COTES | DESSUS, apres=coul)
    man = treillis("manche", g + 20)
    B += bras("D", ton, g + 100, man, 10.2)
    B += bras("G", ton, g + 140, man, 4.6, os_av=True)
    pan = treillis("jambe", g + 26)
    bo = lambda q: chaussure("", (74, 56, 38), q, haut=1.65)
    B += jambe("D", ton, g + 200, pan, 12, chauss=bo, apres=lambda p: griffures(p, -.6, 2.0, 2.8, g + 8))
    B += jambe("G", ton, g + 240, pan, 9.6, chauss=bo)
    P = {"bassin": (.05, .1, 0), "torse": (.20, .16, .02), "tete": (-.12, -.16, .10), "brasD": (-1.15, 0, .10), "avbrasD": (-.35, 0, -.1), "brasG": (-.55, 0, -.32), "avbrasG": (-.75, 0, .12),
         "cuisseD": (-.42, 0, .05), "tibiaD": (.40, 0, 0), "cuisseG": (.26, 0, -.03), "tibiaG": (.20, 0, 0), "piedG": (-.3, 0, 0), **griffe("D", .35, .14, 7), **griffe("G", .55, .16, 8, .1)}
    return B, P


# ------------------------------------------------------------------------------------------------ 4. la patiente : courbée, cheveux longs, bras trop longs
def patiente():
    g, ton = 3400, c255(158, 160, 164)
    vert = c255(128, 156, 148)
    def pois(t, d, dy):
        for z in t.zones:
            u, v = z.s / 1.0 % 1 - .5, (z.y + (np.floor(z.s / 1.0) % 2) * .5) / 1.0 % 1 - .5
            z.fonce((np.abs(u) + np.abs(v) < .17) * 1., .62)
    def rob(t, d=1, dy=0):
        habit("torse", vert, g + 1, .7, 1.7, plus=pois)(t)
        z = t.tour
        z.fonce(np.exp(-((z.y - .5 - .12 * np.abs(z.x)) / .1) ** 2), .6)
    B = tete(ton, g, peau_=lambda z: ~(z.boucle & (np.hypot((z.x - 2.6) / 1.5, (z.y - 6.0) / 1.6) + 1.4 * frac(z, g + 6, .8, .8, 3) < .95)), lueur=(206, 226, 240))
    B += machoire(ton, g + 60, .52, .05, dents_=dict(manque=(1, 4)))
    # cheveux : rideau ajouré autour de la tête
    c = nu(7.75, 10.75, 8.)
    cheveux(c, c255(34, 26, 26), g + 3, 12, 12, 12, epais=.3, clair=1.7)
    z = c.tour
    x = dx(z, 0)
    me = frac(z, g + 4, 1.1, .03, 3)
    lim = np.where(np.abs(x) < 3.9, 7.8, 9.6) + 9 * me + 3 * frac(z, g + 6, 3.2, .03, 2)
    raie = (x > -.5 + .9 * me) & (x < 3.3 + 2.6 * me) & (z.y > 1.5 + .7 * np.abs(x - 1.3) ** 1.5 + 2.5 * frac(z, g + 9, 2.5, .03, 2))
    fente = (np.abs(frac(z, g + 5, 1.9, .10, 3)) < .006 + .010 * np.clip(z.y - 4, 0, 6)) & (z.y > 4)
    fil = np.abs(dx(z, 1.25 + .15 * np.sin(z.y))) < .07
    z.a = np.where(((z.y < lim) & ~raie & ~fente) | (fil & (z.y < 8)), 1, 0)
    n1, n2 = frac(z, g + 7, 1.3, .08, 3), frac(z, g + 8, 5.5, .12, 2)
    z.c[:] = c255(40, 31, 30); z.c *= (1 + 1.5 * n1 + 1.3 * n2)[..., None]; z.r += .55 * n1 + .25 * n2
    z.pose(doux(.12, .3, n1 + n2 * .6), c255(92, 74, 66), .55); z.fonce(doux(2, 0, z.y) * .0, 1)
    c.dessus.a[:] = 1; c.dessus.c = c.dessus.c * .55 + c255(40, 31, 30) * .55; c.dessus.r *= .5
    B = sans_dessus(B) + [Bt("tete", -3.875, -8.3, -4.05, 7.75, 10.75, 8, fin(c), COTES | DESSUS, nom="cheveux")]
    tr = lambda z: dechirure(z, -2.4, 6.0, 1.9, 3.0, g + 9, .15)
    B += tronc(7.5, 12., 4.5, ton, g + 30, rob, lambda z: ~tr(z) if z.boucle else np.ones(z.a.shape, bool), dedans=lambda z: dechirure(z, -2.3, 6.0, 1.25, 2.4, g + 9, .15, .45), faces_=COTES | DESSUS,
               apres=lambda t: (sang2(t.tour, coulures(t.tour, -2.2, 2.2, 0, 4.5, 7, g + 11, .17), .8, True), sang2(t.tour, tache2(t.tour, 1.4, 8.2, 1.2, g + 12), .7, True)))
    B.append(boite("torse", -3.9, -9.0, -1.9, cotes_t(3.6, 6.2, 1.25, g + 40, sternum=False, ecart=1.15), AVANT | DROITE, nom="cotes"))
    B.append(boite("torse", -3.4, -9.2, -.8, coeur_t(4.2, 6.6, .5, g + 41), AVANT, nom="dedans"))
    m = habit("manche", vert, g + 60, .7, plus=pois)
    ves = lambda t: sang2(t.tour, tache2(t.tour, 0, 3.8, .7, g + 61), .6)
    B += bras("D", ton, g + 100, m, 3.0, plaie_av=((.1, 3.2, .8, 1.5, .26),))
    B += bras("G", ton, g + 140, m, 3.4)
    jupe = lambda k, d, dy: k.vide() if dy else (habit("jambe", vert, g + 50, .8, 1.7, plus=pois)(k), sang2(k.tour, tache2(k.tour, .6 * d, 1.6, 1.0, g + 52), .7, True))
    B += jambe("D", ton, g + 200, jupe, 5, masque_h=lambda z: bas_lambeaux(z, 4.4, g + int(z.s.max()), 1.1, fils=9) if z.boucle else np.ones(z.a.shape, bool))
    B += jambe("G", ton, g + 240, jupe, 5, masque_h=lambda z: bas_lambeaux(z, 4.4, g + int(z.s.max()), 1.1, fils=9) if z.boucle else np.ones(z.a.shape, bool))
    P = {"bassin": (.10, 0, 0), "torse": (.52, .06, .06), "tete": (-.22, .12, .24), "brasD": (-.62, 0, .14), "avbrasD": (-.30, 0, 0, 0, .3, 0), "brasG": (-.95, 0, -.16), "avbrasG": (-.25, 0, 0, 0, .3, 0),
         "cuisseD": (-.46, 0, .02), "tibiaD": (.56, 0, .05), "cuisseG": (-.16, 0, -.03), "tibiaG": (.52, 0, 0), "piedG": (-.22, 0, 0), **griffe("D", .22, .2, 11, .05), **griffe("G", .3, .18, 12, .25)}
    return B, P


# ------------------------------------------------------------------------------------------------ 5. le mécano : troué de part en part, sans mâchoire
def mecano():
    g, ton = 4500, c255(132, 108, 84)
    bleu = c255(44, 78, 128)
    def cb(t, d, dy):
        z = t.tour
        couture(z, 0, 0, 12, c255(150, 160, 170))
        z.pose(rect(z, -3., 2.4, -.9, 3.5), c255(186, 178, 156)); z.pose(rect(z, -2.7, 2.8, -1.2, 3.1), c255(96, 30, 28))
        poche(z, .9, 2.2, 3.1, 4.6, .6)
        for q in t.zones:
            q.pose(doux(.10, .22, frac(q, g + 77, .8, .8, 4)), c255(22, 22, 26), .7)
        ceinture(z, 10.2, 11.2, c255(70, 48, 30), c255(150, 130, 84), passants=False)
    hab = habit("torse", bleu, g + 1, .5, plus=cb)
    B = tete(ton, g, peau_=lambda z: (z.y + 1.2 * frac(z, g + 6, .7, .7, 3) < 5.6 + .4 * np.abs(z.x) * (np.abs(z.x) < 4)) | (np.abs(z.x) > 5.5) if z.boucle else np.ones(z.a.shape, bool), cheveux_=tif((30, 26, 26), g, 1.0, 2.6, 6), globe=-1, fissure=False)
    # langue qui pend, plus de mâchoire
    l = nu(1.875, 3., .5)
    for z in l.zones:
        z.c[:] = c255(118, 62, 58); z.c *= (1 + .8 * frac(z, g + 21, 1.5, 1.2, 3))[..., None]
        z.pose(doux(0, 1.4, 1.1 - z.y), c255(50, 16, 16), .8); z.pose(doux(1.8, 3.2, z.y), c255(66, 40, 46), .7); z.b[:] = .3
    z = l.tour
    x = np.where(np.abs(dx(z, 0)) < 1.2, dx(z, 0), dx(z, 2.375))
    z.fonce((np.abs(x + .1 * np.sin(z.y * 2)) < .07) * 1., .6); z.r += .2 * np.sqrt(np.clip(1 - x ** 2, 0, 1))
    z.a = np.where((np.abs(x) ** 2.4 + np.clip((z.y - 1.9) / 1.05, 0, 2) ** 2.4) < .92, 1, 0)
    B.append(boite("tete", -1.1, -.9, -3.5, l, AVANT | ARRIERE, r=(.10, 0, .30), nom="langue"))
    # casquette à l'envers
    c = nu(7.75, 2.25, 8)
    etoffe2(c, c255(46, 44, 46), g + 5, "torse", .5, .8)
    c.tour.fonce(np.exp(-((c.tour.y - 1.6) / .07) ** 2), .55)
    c.tour.pose(rect(c.tour, -1.1, .5, 1.1, 1.4) * .8, c255(112, 104, 88)); c.tour.pose(rect(c.tour, -.8, .85, .8, 1.05), c255(90, 34, 28))
    for x in (-3.87, 0, 3.87):
        c.tour.fonce(np.exp(-(dx(c.tour, x) / .06) ** 2) * (c.tour.y < .5), .6)
    v = nu(6., .375, 2.25)
    for q in v.zones:
        q.c[:] = c255(40, 38, 40)
    B = sans_dessus(B) + [Bt("tete", -3.875, -8.4, -4., 7.75, 2.25, 8, fin(c), COTES | DESSUS, nom="casquette"), boite("tete", -3, -6.6, 3.8, v, ARRIERE | DESSUS, r=(-.2, 0, 0), nom="visiere")]
    p = lambda k: (lambda z: np.maximum(ellipse(z, .7, 6.0, 2.2 * k, 2.3 * k, .2, 0, .30, g + 9, .9), ellipse(z, 11.3, 6.0, 2.2 * k, 2.3 * k, -.2, 0, .30, g + 9, .9)) > .5)
    B += tronc(8, 12., 4.5, ton, g + 30, hab, lambda z: ~p(1.22)(z) if z.boucle else np.ones(z.a.shape, bool), dedans=p(1.0), faces_=COTES | DESSUS,
               apres=lambda t: (sang2(t.tour, coulures(t.tour, -2.4, 2.4, 0, 3.0, 8, g + 11, .17), .85, True)))
    # paroi du trou : quatre pans de chair
    B.append(boite("torse", -1.75, -8.1, -1.875, _anneau(g), TOUT & ~AVANT, nom="paroi"))
    B.append(boite("torse", -1.65, -7.7, -1.95, cotes_t(4.75, 3.4, .5, g + 40, sternum=False, ecart=1.15, casse=((0, -1.0, 2.6), (1, -1.5, 1.4), (2, -1.2, 9))), AVANT, nom="cotes"))
    pj = habit("jambe", bleu, g + 2, .8)
    m = habit("manche", bleu, g + 3, .8)
    B += bras("D", ton, g + 100, m, 5.6)
    B += bras("G", ton, g + 140, m, 8.6, mains=dict(doigts=(0, 1)))
    bo = lambda q: chaussure("", (56, 44, 36), q)
    B += jambe("D", ton, g + 200, pj, 12, chauss=bo)
    B += jambe("G", ton, g + 240, pj, 10.6, chauss=bo, apres=lambda p: griffures(p, .2, 2.6, 2.4, g + 8, -.4))
    P = {"bassin": (.0, -.06, 0), "torse": (.10, -.10, .05), "tete": (.06, .10, -.16), "brasD": (-1.05, 0, .34), "avbrasD": (-.45, 0, .1), "brasG": (-.25, 0, -.16), "avbrasG": (-.50, 0, .1),
         "cuisseD": (.26, 0, .04), "tibiaD": (.26, 0, 0), "piedD": (-.3, 0, 0), "cuisseG": (-.40, 0, -.04), "tibiaG": (.38, 0, 0), **griffe("D", .5, .12, 21), **griffe("G", .3, .12, 22)}
    return B, P


def _anneau(g):
    t = nu(4.875, 5., 3.75)
    muscle2(t, g, "x")
    for z in t.zones:
        z.c *= .6
    q = t.tour
    q.a = np.where(ellipse(q, 9.3 - 1.05, 2.45, 2.1, 2.2, -.2, 0, .3, 7, .9) > .5, 0, 1)
    return t


# ------------------------------------------------------------------------------------------------ 6. le randonneur : tibia à nu, sac au dos, mâchoire arrachée d'un côté
def randonneur():
    g, ton = 5600, c255(164, 150, 118)
    rouge = c255(34, 88, 98)
    def dou(t, d, dy):
        z = t.tour
        for i in range(8):
            y = 1.35 * i + .6
            q = np.exp(-((z.y - y) / .09) ** 2); z.r -= .34 * q; z.fonce(q, .68)
        z.r += .10 * np.abs(np.sin((z.y - .6) / 1.35 * np.pi))
        if t.w > 7:
            z.fonce(rect(z, -.14, 0, .14, 12), .35); z.pose(rect(z, -.05, 0, .05, 12), c255(150, 140, 120), .8)
            for s in (-1, 1):
                z.pose(rect(z, s * 2.7 - .5, 0, s * 2.7 + .5, 7.5), c255(38, 40, 38)); z.r += .2 * rect(z, s * 2.7 - .5, 0, s * 2.7 + .5, 7.5)
            z.pose(rect(z, -2.4, 3.5, 2.4, 3.9), c255(38, 40, 38)); z.pose(rect(z, -.4, 3.35, .4, 4.05), c255(150, 146, 130))
    hab = habit("torse", rouge, g + 1, .6, .8, plus=dou)
    B = tete(ton, g, peau_=lambda z: ~(z.boucle & (np.hypot((z.x + 2.7) / 1.7, (z.y - 5.0) / 2.6) + 1.4 * frac(z, g + 6, .8, .8, 3) < .95)), globe=1, cheveux_=tif((92, 66, 38), g, 2.0, 4.6, 7.4), fissure=False)
    B += machoire(ton, g + 60, .34, .30, dx_=.35, dents_=dict(manque=(0, 3)))
    # bonnet
    c = nu(7.875, 3., 8.125)
    etoffe2(c, c255(158, 104, 34), g + 5, "torse", .3, .5)
    for z in c.zones:
        q = np.abs((z.s / .5) % 1 - .5); z.fonce(doux(.32, .5, q), .72); z.r += .12 * (q < .3)
    z = c.tour; z.fonce(np.exp(-((z.y - 1.75) / .09) ** 2), .45); z.pose((z.y > 1.85) * .5, c255(150, 146, 124)); z.r += .15 * (z.y > 1.85)
    B = sans_dessus(B) + [Bt("tete", -3.94, -8.55, -4.06, 7.875, 3., 8.125, fin(c), COTES | DESSUS, nom="bonnet")]
    tr = lambda z: dechirure(z, .9, 9.2, 2.1, 1.7, g + 9, 0)
    B += tronc(8, 12., 4.5, ton, g + 30, hab, lambda z: ~tr(z) if z.boucle else np.ones(z.a.shape, bool), dedans=lambda z: dechirure(z, .9, 9.2, 1.4, 1.1, g + 9, 0, .4), faces_=(COTES | DESSUS) & ~ARRIERE,
               apres=lambda t: (sang2(t.tour, coulures(t.tour, -2.4, 1.2, 0, 5.0, 8, g + 11, .17), .85, True)))
    B.append(boite("torse", -1.5, -4.2, -1.5, coeur_t(4.6, 3.8, .5, g + 41), AVANT, nom="dedans"))
    B += boyaux(g + 42, 1.1, -2.4, 4.6, -2.4)
    s = nu(7., 9.5, 3.)
    etoffe2(s, c255(74, 84, 48), g + 44, "torse", 1.2, .7)
    z = s.tour
    poche(z, 6.6, 4.6, 13.4, 8.6, 1.1, k=.25); z.pose(rect(z, 7.6, 1.2, 8.1, 9.5), c255(40, 36, 30)); z.pose(rect(z, 11.9, 1.2, 12.4, 9.5), c255(40, 36, 30))
    z.fonce(np.exp(-((z.y - 1.9) / .08) ** 2), .4)
    B.append(Bt("torse", -3.5, -11.0, 1.95, 7, 9.5, 3, fin(s), TOUT & ~AVANT, nom="sac"))
    r = nu(7.75, 1.75, 1.75)                                                             # tapis de sol roulé
    etoffe2(r, c255(60, 96, 128), g + 46, "torse", .4, .6)
    for z in (r.tour,):
        for x in (7.6, 11.9):
            z.pose(rect(z, x, 0, x + .5, 2), c255(40, 36, 30))
        q = np.hypot(np.abs(dx(z, 0)) - 4.75, z.y - .87); z.fonce((np.abs(dx(z, 0)) > 3.87) * (np.abs(dx(z, 0)) < 5.6) * (np.abs((q / .3) % 1 - .5) < .2), .5)
    B.append(Bt("torse", -3.875, -12.4, 2.4, 7.75, 1.75, 1.75, fin(r), TOUT & ~(AVANT | DESSOUS), nom="tapis"))
    pj = habit("jambe", c255(116, 98, 66), g + 2, .8)
    m = habit("manche", rouge, g + 3, .6, .8, plus=dou)
    B += bras("D", ton, g + 100, m, 9.6)
    B += bras("G", ton, g + 140, m, 5.0)
    bo = lambda q: chaussure("", (104, 70, 40), q, lacets=(168, 44, 34))
    B += jambe("D", ton, g + 200, pj, 12, chauss=bo)
    B += jambe("G", ton, g + 240, pj, 5.4, chauss=bo, os_t=True, lamb=1.)
    P = {"bassin": (.04, .10, .05), "torse": (.30, .10, -.02), "tete": (-.10, -.22, .16), "brasD": (-.85, 0, .16), "avbrasD": (-.55, 0, 0), "brasG": (-1.4, 0, -.10), "avbrasG": (-.10, 0, 0),
         "cuisseD": (-.30, 0, .03), "tibiaD": (.32, 0, 0), "cuisseG": (.06, 0, -.10), "tibiaG": (.30, 0, .06), "piedG": (-.15, -.5, 0), **griffe("D", .4, .12, 31), **griffe("G", .35, .15, 32)}
    return B, P


# ------------------------------------------------------------------------------------------------ 7. le chasseur : le visage arraché, un bras entier à l'os
def chasseur():
    g, ton = 6700, c255(142, 128, 108)
    def car(genre, gg):
        def f(t, d=1, dy=0.):
            for z in t.zones:
                z.y = z.y + dy
            carreaux(t, c255(118, 34, 28), c255(34, 22, 24), c255(170, 140, 100), 2.); plis(t, genre, gg, 1.4)
            for z in t.zones:
                z.pose(doux(.05, .25, frac(z, gg + 3, .6, .6, 4)), c255(40, 26, 22), .5)
                z.y = z.y - dy
        return f
    def ves(t, d=1, dy=0):
        car("torse", g + 1)(t)
        v = nu(t.w, t.h, t.d)
        etoffe2(v, c255(94, 88, 50), g + 3, "torse", 1.1, .6)
        z = v.tour
        for x in (-3.8, 1.9):
            for i in range(5):                                                         # cartouches rouges à culot de laiton
                z.pose(rect(z, x + .1 + i * .38, 2.6, x + .36 + i * .38, 4.0), c255(138, 32, 26)); z.pose(rect(z, x + .1 + i * .38, 3.6, x + .36 + i * .38, 4.0), c255(186, 146, 66))
        poche(z, -3.8, 6.8, -1.7, 9.6, .8); poche(z, 1.7, 6.8, 3.8, 9.6, .8)
        couvrir(t, v, lambda q: (np.abs(dx(q, 0)) > 1.25 + .06 * q.y) & (q.y < 11 + frac(q, g + 5, .8, .1, 3)) if q.boucle else np.abs(q.x) > 1.2, .24, .7)
    nu_ = lambda z: ~(z.boucle & (np.hypot((dx(z, 1.6)) / 5.0, (z.y - 5.6) / 4.6) + 1.3 * frac(z, g + 6, .55, .55, 4) < .92)) if z.boucle else np.ones(z.a.shape, bool)
    B = tete(ton, g, peau_=nu_, lueur=(255, 190, 90))
    B += machoire(ton, g + 60, .12, 0, os_=True, dents_=dict())
    # chapka
    c = nu(8., 2.5, 8.25)
    etoffe2(c, c255(72, 74, 44), g + 5, "torse", .5, .5)
    z = c.tour
    f = (z.y > .5) 
    fo_ = 1 + .9 * frac(z, g + 8, 3, 1.4, 3)
    z.c = np.where(f[..., None], c255(120, 88, 56) * fo_[..., None], z.c); z.r += .4 * frac(z, g + 8, 3, 1.4, 3) * f + .2 * f
    B = sans_dessus(B) + [Bt("tete", -4, -8.6, -4.2, 8, 2.5, 8.25, fin(c), COTES | DESSUS, nom="chapka")]
    for s in (-1, 1):
        o = nu(.5, 4.25, 2.75)
        for z in o.zones:
            z.c[:] = c255(112, 80, 50); z.c *= (1 + .9 * frac(z, g + 9, 3, 1.4, 3))[..., None]; z.r += .4 * frac(z, g + 9, 3, 1.4, 3)
        B.append(boite("tete", s * 3.95 - .25, -6.4, -1.6, o, (DROITE if s < 0 else GAUCHE) | AVANT | ARRIERE, r=(0, 0, s * -.16), nom="oreille"))
    B += tronc(8, 12., 4.5, ton, g + 30, ves, None, faces_=COTES | DESSUS, dedans=lambda z: dechirure(z, 3.4, 4.6, 1.9, 2.6, g + 9, 0, .45),
               apres=lambda t: (sang2(t.tour, coulures(t.tour, -2., 2., 0, 6.0, 8, g + 11, .17), .85, True)))
    B.append(boite("torse", .9, -9.8, -1.85, cotes_t(3.0, 5.4, 3.75, g + 40, sternum=False, ecart=1.15), AVANT | GAUCHE, nom="cotes"))
    B.append(boite("torse", .4, -10.2, -1.2, coeur_t(3.0, 6.2, 2.75, g + 41), AVANT | GAUCHE, nom="dedans"))
    pj = habit("jambe", c255(66, 58, 42), g + 2, .8)
    B += bras("D", ton, g + 100, car("manche", g + 20), 8.4, plaie_ht=())
    B += bras("G", ton, g + 140, car("manche", g + 21), 3.4, os_av=True)
    bo = lambda q: chaussure("", (62, 66, 44), q, lacets=(40, 40, 34))
    B += jambe("D", ton, g + 200, pj, 12, chauss=bo)
    B += jambe("G", ton, g + 240, pj, 12, chauss=bo, plaie_h=((2.6, 3.4, 1.9, 1.7, .4),), masque_h=lambda z: ~dechirure(z, 2.6, 3.4, 2.4, 2.1, g + 8) if z.boucle else np.ones(z.a.shape, bool))
    P = {"bassin": (.0, .12, -.02), "torse": (.14, .22, -.05), "tete": (.02, -.30, .05), "brasD": (-.35, 0, .20), "avbrasD": (-.85, 0, -.15), "brasG": (-.95, 0, -.42), "avbrasG": (-.45, 0, .1),
         "cuisseD": (.20, 0, .06), "tibiaD": (.22, 0, 0), "piedD": (-.2, 0, 0), "cuisseG": (-.30, 0, -.06), "tibiaG": (.26, 0, 0), **griffe("D", .5, .1, 41), **griffe("G", .25, .2, 42, -.1)}
    return B, P


# ------------------------------------------------------------------------------------------------ 8. le civil : costume, scalpé, ventre ouvert
def civil():
    g, ton = 7800, c255(116, 92, 74)
    gris = c255(66, 68, 78)
    def cos(t, d=1, dy=0):
        etoffe2(t, c255(176, 170, 152), g + 1, "torse", 1., .8)
        z = t.tour
        crv = poly(z, [(-.45, .2), (.45, .2), (.28, .95), (.75, 6.6), (.1, 7.6), (-.6, 6.8), (-.28, .95)])
        z.pose(crv, c255(116, 30, 30)); z.r += .2 * crv; z.fonce(crv * (np.abs(((z.x + z.y) / .8) % 1 - .5) < .14), .5)
        v = nu(t.w, t.h, t.d)
        etoffe2(v, gris, g + 3, "torse", 1.4, .5)
        for q in v.zones:
            q.fonce((np.abs((q.s / 1.) % 1 - .5) < .05) * 1., 1.35)
        q = v.tour
        for s in (-1, 1):
            r = poly(q, [(s * 1.2, 0), (s * 2.7, .2), (s * 2.6, 2.6), (s * .9, 5.8)]); q.r += .2 * r; q.fonce(np.exp(-((r - .5) / .3) ** 2), .45)
        q.pose(rect(q, 2.1, 3.1, 3.3, 3.45), c255(190, 184, 166), .9)
        couvrir(t, v, lambda q: (np.abs(dx(q, 0)) > np.clip(1.9 - .17 * q.y, .55, 3) + .25 * np.clip(q.y - 6, 0, 9)) & (q.y < 11.2 + 2 * frac(q, g + 5, .7, .05, 3)) if q.boucle else np.abs(q.x) > 1.6, .26, .75)
    B = tete(ton, g, peau_=lambda z: (z.y > 1.9 + 1.7 * frac(z, g + 6, .6, .6, 3) - .10 * np.abs(z.x)) if z.boucle else np.zeros(z.a.shape, bool), cheveux_=None, globe=-1)
    B += machoire(ton, g + 60, .26, -.12, dx_=-.1)
    B += tronc(8, 12., 4.5, ton, g + 30, cos, None, faces_=COTES | DESSUS, dedans=lambda z: dechirure(z, -.3, 9.1, 2.5, 1.9, g + 9, 0, .45),
               apres=lambda t: (sang2(t.tour, coulures(t.tour, -2.6, 2.6, 0, 4.0, 9, g + 11, .17), .85, True), sang2(t.tour, tache2(t.tour, -.3, 7., 1.6, g + 12), .5, True)))
    B.append(boite("torse", -3.2, -4.8, -1.2, coeur_t(6., 4.4, .5, g + 41), AVANT, nom="dedans"))
    B += boyaux(g + 42, -.6, -2.7, 6.2, -2.3) 
    pj = habit("jambe", gris, g + 2, .8, 1.6, plus=lambda t, d, dy: [q.fonce((np.abs((q.s / 1.) % 1 - .5) < .05) * 1., 1.35) for q in t.zones])
    m = habit("manche", gris, g + 3, .6)
    B += bras("D", ton, g + 100, m, 6.4)
    B += bras("G", ton, g + 140, m, 9.8, mains=dict(doigts=(1, 2, 3)))
    bo = lambda q: chaussure("", (44, 30, 26), q, lacets=(26, 20, 20), haut=1.5)
    B += jambe("D", ton, g + 200, pj, 7.2, chauss=lambda q: pied_nu(ton, q), plaie_b=((.3, 3.0, .8, 1.3, .28),))
    B += jambe("G", ton, g + 240, pj, 12, chauss=bo)
    P = {"bassin": (.04, 0, -.05), "torse": (.34, -.08, .10), "tete": (-.30, .16, -.20), "brasD": (-1.10, 0, .34), "avbrasD": (-.60, 0, 0), "brasG": (-.80, 0, -.06), "avbrasG": (-.65, 0, .25),
         "cuisseD": (.16, 0, .05), "tibiaD": (.30, 0, 0), "piedD": (-.2, .3, 0), "cuisseG": (-.36, 0, -.05), "tibiaG": (.34, 0, 0), **griffe("D", .4, .15, 51, -.1), **griffe("G", .5, .1, 52)}
    return B, P


TOUS = [("Le Détenu", detenu), ("Le Policier", policier), ("Le Soldat", soldat), ("La Patiente", patiente), ("Le Mécano", mecano), ("Le Randonneur", randonneur), ("Le Chasseur", chasseur), ("Le Civil", civil)]


def au_sol(B, P):
    """Descend ou monte le bassin pour que le pied le plus bas touche le sol."""
    bas = max(max(o[1], o[1] + a[1], o[1] + b[1], o[1] + a[1] + b[1]) for o, a, b, *_ in surfaces(B, P))
    p = tuple(P.get("bassin", (0, 0, 0))) + (0, 0, 0)
    return {**P, "bassin": (*p[:3], p[3], p[4] + SOL - bas, p[5])}
