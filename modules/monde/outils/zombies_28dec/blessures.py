"""Blessures communes à toutes les tenues (façon B du plan de démembrement) : une seule série d'images, rangée une fois dans la grande image des zombies.

Cratères (morceau « creusé »), crâne nu, cervelle, côtes, entrailles, colonne, os et gaine de chair (morceau « os à nu »), moignon et chair coupée
(morceau « parti »), impacts sur casque et gilet. Les boîtes de chaque tenue ne changent pas : en jeu, on choisit seulement quelles faces dessiner.
"""
from outils3 import *

SANS_PEAU = lambda z: np.zeros(z.a.shape, bool)


def _bruit(n, g, f=1.):
    y, x = np.mgrid[0:n, 0:n]
    u, v = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
    return u, v, lambda k, ff=f, o=3: bruit3(u * ff * 2, v * ff * 2, 0 * u + k * .37, g + k, 1., o)


def cratere(n, g, plat=1., bord=.80):
    """Trou de balle dans la chair : fond presque noir, chair à vif, bourrelet sombre, bord déchiqueté. Image n x n, vide autour."""
    u, v, b = _bruit(n, g, 1.1)
    d = np.hypot(u, v / plat) + 1.1 * b(0) + .35 * b(1, 2.6, 2)
    a = d < bord
    c = np.zeros((n, n, 3), np.float32)
    c[:] = c255(62, 22, 18)
    k = doux(bord * .80, bord * .52, d)[..., None]
    c = c * (1 - k) + c255(92, 34, 28) * (1 + 1.1 * b(2, 2.2))[..., None] * k
    k = doux(bord * .50, bord * .18, d)[..., None]
    c = c * (1 - k) + c255(34, 10, 11) * k
    c = np.where((np.abs(b(3, 2.8, 2)) < .02)[..., None] & (d < bord * .7)[..., None], c255(156, 128, 102), c)       # filets de tendon
    c = np.where((d > bord * .86)[..., None], c255(34, 11, 10), c)                                                    # liseré sombre
    return np.dstack([np.clip(c, 0, 1), a.astype(np.float32)]).astype(np.float32)


def impact(n, g):
    """Balle arrêtée par un casque ou une plaque : petit trou noir, métal à nu autour, fêlures."""
    u, v, b = _bruit(n, g, 1.)
    d = np.hypot(u, v)
    c = np.zeros((n, n, 3), np.float32)
    a = np.zeros((n, n), bool)
    r = d + .25 * b(0)
    a |= r < .62
    c[:] = c255(40, 42, 38)
    c = np.where((r < .46)[..., None], c255(176, 178, 170), c)
    c = np.where((r < .24)[..., None], c255(14, 13, 12), c)
    rg = np.random.default_rng(g)
    for _ in range(5):
        t = rg.uniform(0, 6.28)
        e = np.abs(u * np.sin(t) - v * np.cos(t)) < .07
        s = (u * np.cos(t) + v * np.sin(t))
        f = e & (s > .2) & (s < rg.uniform(.6, .98))
        a |= f
        c = np.where(f[..., None], c255(22, 24, 22), c)
    return np.dstack([c, a.astype(np.float32)]).astype(np.float32)


def perce(n, g):
    """Gilet percé : étoffe arrachée, bords effilochés, chair sombre au fond."""
    u, v, b = _bruit(n, g, 1.2)
    d = np.hypot(u, v) + 1.0 * b(0) + .3 * b(1, 3., 2)
    a = d < .84
    c = np.zeros((n, n, 3), np.float32)
    c[:] = c255(30, 30, 26)
    k = doux(.66, .40, d)[..., None]
    c = c * (1 - k) + c255(96, 34, 30) * (1 + 1.4 * b(2, 2.))[..., None] * k
    k = doux(.36, .12, d)[..., None]
    c = c * (1 - k) + c255(30, 9, 10) * k
    c = np.where(((np.abs(b(3, 3.4, 2)) < .03) & (d > .56))[..., None], c255(150, 146, 128), c)                      # fils
    return np.dstack([np.clip(c, 0, 1), a.astype(np.float32)]).astype(np.float32)


def coupe(n, g):
    """Chair coupée (le plan d'un membre ou d'un torse tranché) : muscle, sillons, bord noirci."""
    t = nu(n / N, .25, n / N)
    muscle2(t, g, "x", .85)
    q = t.dessus
    e = np.maximum(np.abs(q.x) / (t.w / 2), np.abs(q.y + t.d / 2) / (t.d / 2))
    q.fonce(doux(.55, 1., e), .45)
    q.pose(doux(.34, .0, np.hypot(q.x, q.y + t.d / 2) / (t.w / 2) + .5 * frac(q, g + 3, 1.2, 1.2, 3)), c255(30, 9, 10), .9)
    return fin(t)[DESSUS]


def vif(g):
    """Chair à vif en volume (pied ou paume écorchés) : une boîte de muscle."""
    t = nu(3.5, 1.625, 5.)
    muscle2(t, g, "x")
    for z in t.zones:
        z.pose(doux(0, 2.4, z.y + 1.2 * frac(z, g + 1, 1, 1, 3)), c255(40, 12, 12), .7)
    return fin(t)


def communs(g=900):
    """Toutes les images communes : {nom: image} ou {nom: {face: image}}."""
    C = {}
    C["cratere"] = [cratere(24, g + i, plat=(1., 1.25, .8)[i % 3]) for i in range(4)] + [cratere(32, g + 10 + i, bord=.86) for i in range(2)]
    C["impact"] = [impact(12, g + 20 + i) for i in range(3)]
    C["perce"] = [perce(28, g + 30 + i) for i in range(2)]
    C["coupe"] = [coupe(32, g + 40 + i) for i in range(2)]
    C["vif"] = vif(g + 50)
    # crâne nu : la tête sans aucune peau (mêmes orbites, mêmes dents)
    C["crane"] = tete(c255(150, 140, 120), g + 60, peau_=SANS_PEAU)[0].img
    # ce qu'on voit quand un coin de tête est parti : cervelle en haut, chair sombre en bas
    def p(t):
        cervelle(g + 70)(t)
        t.tour.pose(doux(3.2, 4.2, t.tour.y), c255(70, 24, 22), .92)
        t.dessous.c[:] = c255(46, 14, 15)
    C["cervelle"] = noyau("tete", -2.9, -7.3, -3.0, 5.8, 6.1, 6., p, None, g + 71, faces=TOUT).img
    # torse : côtes (les deux rangs du haut), entrailles derrière, tripes au ventre, colonne
    C["cotes"] = fin(cotes_t(8., 8., 4.5, g + 80))
    C["dedans"] = fin(coeur_t(6.5, 8., 3.25, g + 81))
    C["tripes"] = noyau("torse", 0, 0, 0, 6.5, 4., 3.25, tripes(g + 82, .85), None, g + 83, faces=TOUT).img
    C["colonne"] = vertebres(12., g + 84).img
    # membres : os et gaine de chair (deux dessins), moignon (deux dessins)
    C["gaine"], C["os"], C["moignon"] = [], [], []
    for i in range(2):
        ga, o = os_nus("x", g + 90 + 10 * i, 5.5, 3.25, deux=False)
        C["gaine"].append(ga.img); C["os"].append(o.img)
        oc, ch = moignon("x", g + 120 + 10 * i, 0, .9, 1.125, 3.5)
        C["moignon"].append((oc.img, ch.img))
    return C
