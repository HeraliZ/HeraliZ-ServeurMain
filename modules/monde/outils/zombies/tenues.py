"""Les dix zombies de la survie : une histoire et des couleurs par tenue (mêmes noms de fichiers et même ordre qu'en jeu).

    python modules/monde/outils/zombies/tenues.py [--dossier DOSSIER] [tenue ...]

Écrit <tenue>.png (256 x 256, même découpage que la peau 64 x 64 d'un joueur) et machoire_<tenue>.png (128 x 128, même découpage que
la 32 x 32) dans textures/entity/zombies/.
"""
import sys
from pathlib import Path
from etoffe import *

RACINE = Path(__file__).resolve().parents[4]
DOSSIER = RACINE / "modules/monde/src/client/resources/assets/heralisz_utils/textures/entity/zombies"
PLACES = {"tete": (0, 0, 32, 0), "corps": (16, 16, 16, 32), "brasD": (40, 16, 40, 32), "brasG": (32, 48, 48, 48), "jambeD": (0, 16, 0, 32), "jambeG": (16, 48, 0, 48)}
TAILLES = {"tete": (8, 8, 8), "corps": (8, 12, 4), "brasD": (4, 12, 4), "brasG": (4, 12, 4), "jambeD": (4, 12, 4), "jambeG": (4, 12, 4)}


class Zombie:
    """Peau (couche de base) et vêtements du dessus (seconde couche) de chaque pièce, mâchoire comprise."""

    def __init__(self, ton, g, **k):
        self.ton, self.g = np.asarray(ton, np.float32), g
        self.b, self.h = {}, {}
        for i, (n, d) in enumerate(TAILLES.items()):
            self.b[n] = Toile(*d)
            self.h[n] = Toile(*d).vide()
            peau(self.b[n], ton, g + 100 * i, **k)
        for n in ("brasD", "brasG"):
            main(self.b[n], g + (7 if n == "brasD" else 8))
        self.m = None
        self.force_h = {}

    def neuf(self, n):
        return Toile(*TAILLES[n])

    def fini(self):
        atlas = np.zeros((64 * K, 64 * K, 4), np.float32)
        for n in TAILLES:
            u, v, u2, v2 = PLACES[n]
            for t in (self.b[n], self.h[n]):
                for z in t.zones:                                   # ombre douce : dessous de bras, entrejambe, bas du corps
                    if n.startswith("bras"):
                        z.fonce(ellipse(z, 4 if n == "brasD" else -4, 5, 1.9, 7, 0, 1.6), .80)
                    if n.startswith("jambe"):
                        z.fonce(ellipse(z, 4 if n == "jambeD" else -4, 4, 1.9, 7, 0, 1.6), .74)
                    if n == "corps":
                        z.fonce(doux(1.3, 0, z.y) * (z is t.tour), .66)
                eclairer(t, 1.0)
            poser(atlas, self.b[n], u, v)
            poser(atlas, self.h[n], u2, v2, a_dur=n not in self.force_h)
        am = np.zeros((32 * K, 32 * K, 4), np.float32)
        eclairer(self.m, 1.0)
        poser(am, self.m, 0, 0)
        return image(atlas), image(am)


# ------------------------------------------------------------------------------------------------ ville
def bucheron():
    """ville_1 : chemise de bûcheron ouverte sur un maillot, pantalon de toile, grosse barbe brune."""
    g = 1100
    ton = c255(160, 158, 134)
    q = Zombie(ton, g, marbre=.55)
    poil = c255(58, 38, 24)
    visage(q.b["tete"], ton, g, ("vif", "sang"), age=.3, sourcils=poil, bouche_sang=1.1)
    z = q.b["tete"].tour                                              # barbe : joues et menton
    n = bruit(z, g + 70, 5.5, 2.0, 3)
    m = doux(5.2, 6.2, z.y + (n - .5) * 1.4 + 1.1 * doux(2.3, 3.7, np.abs(z.x)) - .5) * doux(8.0, 6.6, np.abs(z.x)) * (1 - rect(z, -2.3, 5.4, 2.3, 8, .1))
    z.pose(m, poil * .85, .96)
    z.fonce(m * doux(.45, .72, n), 1.7)
    z.r += m * n * .20
    cheveux(q.h["tete"], poil, g + 1, 1.35, 4.6, 6.6, epais=.7)
    q.h["tete"].tour.fonce(np.ones_like(z.a), 1.05)
    q.m = machoire(ton, g + 2, poil, 1.0)
    # maillot crème taché
    t = q.neuf("corps")
    tissu(t, c255(206, 196, 172), g + 3, .05, .05)
    plis(t, "torse", g + 3, .8)
    zt = t.tour
    zt.a = 1 - ellipse(zt, 0, -.1, 1.55, 1.25)
    zt.fonce(ellipse(zt, 0, -.1, 1.85, 1.55, 0, .05) * zt.a, .80)
    sang(zt, np.maximum(tache(zt, .5, 2.0, 1.25, g + 5, 0, 1, 1.0), coulees(zt, -.9, 1.6, 1.4, 6.8, 5, g + 5)), .45, .92, True)
    crasse(t, 9.5, 14, g + 6, k=.5)
    vetir(q.b["corps"], t)
    # chemise ouverte (couche du dessus)
    t = q.neuf("corps")
    carreaux(t, c255(176, 30, 25), c255(58, 22, 24), c255(206, 110, 84))
    plis(t, "torse", g + 8, 1.0)
    z = t.tour
    ouv = 1.05 + .11 * z.y + .20 * np.sin(z.y * .9 + 1)
    z.a = 1 - bord(np.abs(z.x) - ouv)
    for sg in (-1, 1):
        bd = np.exp(-((np.abs(z.x - sg * (ouv + .30)) - .30) / .05) ** 2)
        z.fonce(bd, .62)
        z.r += bord(np.abs(z.x - sg * (ouv + .30)) - .30) * .06
        for k in range(5 if sg > 0 else 0):
            yy = 2.6 + k * 1.9
            b = ellipse(z, sg * (1.05 + .11 * yy + .20 * np.sin(yy * .9 + 1) + .32), yy, .14, .14)
            z.pose(b, c255(214, 196, 160))
        col = poly(z, [(sg * .9, -.2), (sg * 3.3, -.2), (sg * 2.6, 1.35), (sg * 1.25, 1.9)])
        z.fonce(np.clip(flou(col, .12, True) * 1.8, 0, 1) * (1 - col), .55)
        z.r += col * .10
        z.fonce(col, 1.10)
    poche(z, 1.7, 3.0, 3.6, 5.2, .55, bouton=c255(222, 206, 176))
    for zz in (t.dessus, t.dessous):
        zz.a = 1 - bord(np.abs(zz.x) - 1.1)
    bas_dechire(t, 11.6, g + 9, .55, .7)
    trou(t, -5.4, 7.6, 1.1, 1.5, g + 10)
    trou(t, 10.4, 5.2, 1.3, 1.0, g + 11, .5)
    sang(z, tache(z, 10.2, 5.0, 1.7, g + 12, 3, 2.6) * z.a, .4, .9, True)
    plaie(q.b["corps"].tour, 10.4, 5.2, 1.0, .75, g + 13)
    vetir(q.b["corps"], t, True)
    q.h["corps"] = t
    # manches : droite longue, gauche arrachée au coude (morsure à l'avant-bras)
    for n in ("brasD", "brasG"):
        t = q.neuf(n)
        carreaux(t, c255(176, 30, 25), c255(58, 22, 24), c255(206, 110, 84))
        plis(t, "manche", g + (14 if n == "brasD" else 15), 1.0)
        t.dessous.a[:] = 0
        if n == "brasD":
            ourlet(t.tour, 9.9, g, .8)
            bas_dechire(t, 9.9, g + 16, .28, .6)
            trou(t, -4.4, 5.6, .9, .7, g + 17, .3)
        else:
            bas_dechire(t, 5.4, g + 18, 1.0, .5)
            plaie(q.b[n].tour, 1.0, 7.7, 1.15, .85, g + 19, .2, os=True)
            sang(q.b[n].tour, tache(q.b[n].tour, 1.0, 8.4, 1.3, g + 20, 4, 2.2) * .9, .6, .85)
            sang(t.tour, tache(t.tour, .6, 5.4, 1.2, g + 21, 0) * t.tour.a, .4, .9, True)
        vetir(q.b[n], t, True)
        q.h[n] = t
    # pantalon de toile brun, genou ouvert, grosses chaussures
    for n, o in (("jambeD", -1), ("jambeG", 1)):
        t = q.neuf(n)
        tissu(t, c255(112, 82, 50), g + 22, .08, .07)
        plis(t, "jambe", g + 23 + o, 1.0)
        z = t.tour
        couture(z, o * 4, 0, 12, c255(176, 140, 92))
        couture(z, o * 4 - .34, 0, 12)
        usure(t, g + 24, 0, 5.4, 1.3, 1.8, .45)
        if o == -1:
            trou(t, .1, 5.7, 1.15, .95, g + 25, 0, c255(176, 150, 112))
            plaie(q.b[n].tour, .3, 5.7, .55, .40, g + 26)
        poche(z, o * 4 - 1.2, 3.4, o * 4 + 1.2, 6.2, .7)
        crasse(t, 8.0, 12.5, g + 27)
        vetir(q.b[n], t)
        h = q.neuf(n).vide()
        bottes(h, 8.5, c255(92, 58, 32), c255(36, 28, 22), g + 28 + o, c255(196, 170, 120))
        crasse(h, 10.2, 13.5, g + 29, k=.5)
        vetir(q.b[n], h, True)
        q.h[n] = h
    z = q.b["corps"].tour
    ceinture(z, 10.7, 11.75, c255(48, 32, 22), g=g)
    return q


def capuche(t, c, g, front=1.15, cote=1.0, bas=99, fourrure=None, dedans=.30):
    """Capuche relevée sur la couche du dessus de la tête : ouverture autour du visage, intérieur sombre, bord épais."""
    tissu(t, c, g, .07, .06)
    z = t.tour
    x, y = np.abs(z.x), z.y
    lx, r = 4 - cote * .55, 1.5                                       # ouverture aux coins ronds
    qx, qy = x - (lx - r), front + r - y
    ov = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    ouvert = bord(ov) * (y < bas)
    z.a = 1 - ouvert
    b = np.exp(-((ov - .30) / .16) ** 2)
    if fourrure is None:
        z.r += np.clip(1 - np.abs(ov - .32) / .34, 0, 1) * .14
        z.fonce(np.exp(-((ov - .72) / .06) ** 2) * (ov > 0), .55)
    else:
        n = bruit(z, g + 3, 3.0, 3.0, 3, .6)
        f = bord(ov - 1.05 + (n - .5) * .9)
        z.pose(f, np.asarray(fourrure, np.float32)[None, None] * (.55 + .85 * n)[..., None])
        z.r = z.r * (1 - f) + f * (.10 + .32 * n)
        t.dessus.pose(doux(-1.5, -.7, t.dessus.y + (bruit(t.dessus, g + 3, 3, 3, 3) - .5) * .7), np.asarray(fourrure) * .85)
    couture(z, 16, 0, 8)
    zd = t.dessus
    zd.r += np.exp(-(zd.x / .09) ** 2) * -.06
    zd.fonce(np.exp(-(zd.x / .08) ** 2), .66)
    for sg in (-1, 1):
        pli(z, sg * 7.5, 3.0, 3.0, sg * 1.1, 0, .16, .40)
        pli(z, sg * 9.5, 5.5, 2.6, sg * .7, 0, .16, .40)
        pli(z, 16 + sg * 2, 6.6, 2.6, sg * .2, .05, .14, .35)
    t.dessous.a[:] = 0
    return t


def sweat():
    """ville_0 : sweat gris à capuche, zippé, jean bleu ouvert aux genoux, baskets rouges."""
    g = 1200
    ton = c255(150, 158, 132)
    q = Zombie(ton, g, marbre=.6, veines=.7)
    visage(q.b["tete"], ton, g, ("vif", "vif"), age=.1, sourcils=c255(46, 36, 30), bouche_sang=1.25, iris=c255(150, 160, 120))
    q.b["tete"].tour.fonce(doux(2.2, .6, q.b["tete"].tour.y), .60)      # ombre de la capuche sur le front
    q.m = machoire(ton, g + 2, None, 1.4)
    gris = c255(140, 142, 148)
    t = q.neuf("tete")
    capuche(t, gris, g + 1)
    vetir(q.b["tete"], t, True)
    q.h["tete"] = t
    t = q.neuf("corps")                                               # sweat (dessous) : zip, cordons, poche kangourou
    tissu(t, gris, g + 3, .08, .07)
    plis(t, "torse", g + 4, 1.1)
    z = t.tour
    z.fonce(rect(z, -.36, 0, .36, 11.4, .05), .58)
    z.pose(rect(z, -.125, 0, .125, 11.3), c255(196, 196, 200))
    z.fonce(rect(z, -.125, 0, .125, 11.3) * (np.abs((z.y / .5) % 1 - .5) < .25), .45)
    z.pose(rect(z, -.25, 1.5, .25, 2.4, .03, .1), c255(214, 214, 220))
    for sg in (-1, 1):
        z.pose(trait(z, sg * 1.0, .2, sg * 1.12, 3.4 + .5 * sg, .25), c255(226, 224, 214))
        z.pose(rect(z, sg * 1.12 - .14, 3.3 + .5 * sg, sg * 1.12 + .14, 3.8 + .5 * sg), c255(90, 90, 96))
        po = poly(z, [(sg * .4, 7.2), (sg * 2.5, 7.2), (sg * 3.7, 10.6), (sg * .4, 10.6)])
        z.fonce(np.clip(flou(po, .12, True) * 1.8, 0, 1) * (1 - po), .60)
        z.r += po * .09
        z.fonce(trait(z, sg * 2.45, 7.35, sg * 3.6, 10.4, .16), .55)
    ourlet(z, 12, g, .95)
    z.r += doux(11.0, 11.1, z.y) * .04 * np.sin(z.s * 2 * np.pi / .5)
    trou(t, -3.0, 5.2, .75, 1.0, g + 5, .4)
    sang(z, np.maximum(tache(z, -.2, 1.4, 1.3, g + 6, 0, 1, .8), coulees(z, -1.8, 1.4, 1.4, 7.2, 6, g + 7)), .5, .9, True)
    crasse(t, 9.0, 14.5, g + 8, k=.45)
    vetir(q.b["corps"], t)
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        tissu(t, gris, g + 9, .08, .07)
        plis(t, "manche", g + 10 + o, 1.1)
        z = t.tour
        z.r += doux(9.0, 9.1, z.y) * .05 * np.sin(z.s * 2 * np.pi / .5)
        ourlet(z, 10.2, g, 1.1)
        t.dessous.a[:] = 0
        if o < 0:
            bas_dechire(t, 7.6, g + 12, .9, .5)
            plaie(q.b[n].tour, .4, 9.0, .9, .7, g + 13)
            sang(q.b[n].tour, coulees(q.b[n].tour, -.8, 1.4, 9.2, 11.6, 4, g + 14), .6, .85)
        else:
            z.a *= bord(z.y - 10.2)
            trou(t, 3.6, 5.6, 1.0, .75, g + 15, .2)
            sang(z, tache(z, .6, 9.4, 1.3, g + 16, 0) * z.a, .5, .9, True)
        vetir(q.b[n], t, True)
        q.h[n] = t
    bleu = c255(62, 92, 142)
    for n, o in (("jambeD", -1), ("jambeG", 1)):
        t = q.neuf(n)
        jean(t, bleu, g + 20, o)
        trou(t, .1, 5.6 + .4 * o, 1.35, .85, g + 21 + o, 0, c255(206, 214, 224), .26)
        if o > 0:
            trou(t, -.4, 2.6, .6, .5, g + 24, .3, c255(206, 214, 224), .3)
        ourlet(t.tour, 10.6, g, .5, c255(196, 140, 70))
        crasse(t, 8.4, 13.0, g + 25, k=.65)
        vetir(q.b[n], t)
        plaie(q.b[n].tour, .3, 5.7 + .4 * o, .42, .30, g + 26) if o < 0 else None
        h = q.neuf(n).vide()
        baskets(h, c255(176, 36, 34), g + 27 + o)
        crasse(h, 10.8, 13.6, g + 28, k=.45)
        vetir(q.b[n], h, True)
        q.h[n] = h
    return q


def baskets(t, c, g, blanc=c255(224, 218, 204)):
    """Baskets basses : bout blanc, lacets, semelle claire."""
    for z in t.zones:
        n = bruit(z, g, 1.4, 1.4, 3)
        haut = 10.25 - .35 * doux(3, 7, np.abs(z.x)) if z.boucle else 10
        m = bord(haut - z.y)
        z.c[:] = np.asarray(c, np.float32)
        z.c = z.c * (.86 + .28 * n)[..., None]
        z.a = m.astype(np.float32) if z.boucle else (np.ones_like(z.a) if z is t.dessous else np.zeros_like(z.a))
        if z.boucle:
            b = ellipse(z, 0, 11.6, 1.7, .55, 0, .04)
            z.pose(b, blanc)
            z.r += b * .06
            for k in range(2):
                z.pose(rect(z, -.75, 10.25 + k * .5, .75, 10.5 + k * .5), blanc, .95)
            z.pose(bord(11.5 - z.y), blanc)
            z.fonce(np.exp(-((z.y - 11.46) / .06) ** 2), .55)
            z.pose(trait(z, 5, 11.2, 3.2, 10.4, .25), blanc, .9)
            z.pose(trait(z, -5, 11.2, -3.2, 10.4, .25), blanc, .9)
        else:
            z.pose(np.ones_like(z.a), c255(120, 112, 100))
    return t


def police():
    """police : chemise bleu ciel, gilet pare-balles noir « POLICE », casquette, ceinturon ; trois griffures sur le visage."""
    g = 1300
    ton = c255(156, 156, 140)
    q = Zombie(ton, g, marbre=.5)
    visage(q.b["tete"], ton, g, ("trouble", "vif"), age=.2, sourcils=c255(40, 32, 28), bouche_sang=1.0, iris=c255(130, 160, 180))
    z = q.b["tete"].tour
    for k in range(3):                                                # griffures
        m = trait(z, -.6 + k * .85, 1.5, 1.2 + k * .85, 5.4, .26, .05, .10)
        z.pose(np.clip(flou(m, .12, True) * 1.8, 0, 1), c255(110, 34, 38), .8)
        z.pose(m, c255(60, 10, 14))
        z.r -= m * .12
    cheveux(q.b["tete"], c255(40, 32, 28), g + 1, .6, 3.4, 5.6, epais=.3) if False else None
    q.m = machoire(ton, g + 2, None, 1.0)
    marine = c255(30, 42, 82)
    t = q.neuf("tete")                                                # casquette
    tissu(t, marine, g + 3, .05, .05)
    z = t.tour
    z.a = bord(z.y - 2.75)
    dam = ((np.floor(z.s / .5) + np.floor(z.y / .5)) % 2)[..., None]
    bd = rect(z, -50, 1.5, 50, 2.5)
    z.c = z.c * (1 - bd[..., None]) + (dam * c255(226, 230, 236) + (1 - dam) * c255(22, 24, 34)) * bd[..., None]
    z.r += bd * .05
    vis = bord(np.abs(z.x) - 4.2) * bord(2.5 - z.y)
    z.pose(vis, c255(16, 16, 22))
    z.b = vis * .9
    ecu = poly(z, [(-.75, .25), (.75, .25), (.75, 1.1), (0, 1.75), (-.75, 1.1)])
    z.pose(ecu, c255(206, 210, 218))
    z.pose(ellipse(z, 0, .85, .28, .28), c255(196, 160, 70))
    z.r += ecu * .10
    z.b = np.maximum(z.b, ecu * .9)
    d = t.dessus
    d.r += np.exp(-(np.hypot(d.x, d.y + 4) - 3.2) ** 2 / .05) * .06
    d.pose(ellipse(d, 0, -4, .25, .25), c255(16, 20, 40))
    t.dessous.a[:] = 0
    vetir(q.b["tete"], t, True)
    q.b["tete"].tour.fonce(doux(4.2, 2.6, q.b["tete"].tour.y), .62)
    q.h["tete"] = t
    ciel = c255(122, 160, 206)
    t = q.neuf("corps")                                               # chemise
    tissu(t, ciel, g + 4, .05, .05)
    plis(t, "torse", g + 5, .8)
    z = t.tour
    z.a = 1 - poly(z, [(-.8, -.3), (.8, -.3), (0, 1.0)])
    for sg in (-1, 1):
        col = poly(z, [(sg * .7, -.3), (sg * 2.4, -.3), (sg * 1.9, 1.1), (sg * .3, 1.1)])
        z.fonce(np.clip(flou(col, .1, True) * 1.8, 0, 1) * (1 - col), .6)
        z.r += col * .08
    ceinture(z, 10.5, 11.85, c255(20, 20, 24), c255(186, 188, 196), g, False)
    for x0 in (-3.6, 2.2, 5.4, -6.6, 9.4, -10.6):                     # étuis du ceinturon
        poche(z, x0, 10.1, x0 + 1.5, 11.95, .5, c255(26, 26, 32), c255(150, 152, 160), .10)
    vetir(q.b["corps"], t)
    h = q.neuf("corps")                                               # gilet
    noir = c255(38, 40, 48)
    tissu(h, noir, g + 6, .07, .06)
    z = h.tour
    z.a = np.maximum(bord(np.abs(z.x) - 3.75), bord(8.25 - np.abs(z.x))) * bord(z.y - 9.6) * bord(.35 - z.y)
    for sg in (-1, 1):
        z.a = np.maximum(z.a, bord(np.abs(z.x - sg * 6) - 2.6) * bord(3.4 - z.y) * bord(z.y - 9.2))
        z.a *= 1 - ellipse(z, sg * 6, 1.6, 2.2, 2.2) * (np.abs(z.x) > 3.7) * (np.abs(z.x) < 8.3)
    z.a *= 1 - poly(z, [(-1.5, -.3), (1.5, -.3), (.9, 1.6), (-.9, 1.6)])
    z.a *= 1 - poly(z, [(12 - 1.5, -.3), (12 + 1.5, -.3), (12 + .9, .9), (12 - .9, .9)])
    z.r += z.a * .08
    pan = rect(z, -3.2, 2.0, 3.2, 3.9, .03)
    z.fonce(np.clip(flou(pan, .08, True) * 1.8, 0, 1) * (1 - pan), .55)
    lettres(z, "POLICE", 0, 2.25, 1.25, c255(236, 238, 242))
    for x0 in (-3.3, -1.1, 1.1):
        poche(z, x0, 5.2, x0 + 2.1, 8.6, .9, c255(46, 48, 58), None, .12)
    pan = rect(z, 12 - 3.4, 2.6, 12 + 3.4, 5.4, .03)
    z.pose(pan, c255(28, 30, 38))
    lettres(z, "POLICE", 12, 3.1, 1.75, c255(236, 238, 242))
    for yy in (6.6, 7.7, 8.8):
        z.fonce(rect(z, 12 - 3.3, yy, 12 + 3.3, yy + .12), .55)
    ra = rect(z, 2.2, .7, 3.4, 2.0)                                   # radio d'épaule
    z.pose(ra, c255(18, 18, 22))
    z.fonce(ra * (np.abs((z.y / .25) % 1 - .5) < .25), 2.2)
    ec = poly(z, [(-3.1, 4.1), (-1.9, 4.1), (-1.9, 4.8), (-2.5, 5.3), (-3.1, 4.8)])
    z.pose(ec, c255(214, 178, 84))
    z.b = np.maximum(z.b, ec * .9)
    sang(z, tache(z, 2.7, 8.0, 1.2, g + 8, 3, 1.8) * z.a, .5, .9)
    h.dessus.a = (bord(np.abs(h.dessus.x) - 3.4) * bord(1.6 - np.abs(h.dessus.x))).astype(np.float32)
    h.dessous.a[:] = 0
    vetir(q.b["corps"], h, True)
    q.h["corps"] = h
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        tissu(t, ciel, g + 9, .05, .05)
        plis(t, "manche", g + 10 + o, .9)
        z = t.tour
        t.dessous.a[:] = 0
        ec = rect(z, o * 4 - .9, 1.6, o * 4 + .9, 3.7, .02, .3)
        z.pose(ec, c255(26, 34, 70))
        z.pose(ellipse(z, o * 4, 2.6, .55, .7), c255(214, 178, 84))
        z.r += ec * .06
        gal = rect(z, -20, .2, 20, .75)
        z.pose(gal * (np.abs(z.x) < 4.2), marine)
        if o < 0:
            ourlet(z, 10.1, g, 1.0)
            z.a *= bord(z.y - 10.1)
            sang(z, tache(z, -.6, 8.6, 1.2, g + 12, 0) * z.a, .5, .9, True)
        else:
            bas_dechire(t, 6.4, g + 13, 1.0, .5)
            sang(q.b[n].tour, np.maximum(tache(q.b[n].tour, .4, 9.8, 1.4, g + 14, 0), coulees(q.b[n].tour, -1.5, 1.8, 9.0, 11.8, 5, g + 15)), .6, .85)
        vetir(q.b[n], t, True)
        q.h[n] = t
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        tissu(t, marine * .92, g + 16, .06, .06)
        plis(t, "jambe", g + 17 + o, 1.0)
        z = t.tour
        z.pose(rect(z, o * 4 - .3, 0, o * 4 + .3, 12, .03), c255(122, 160, 206), .85)
        if o > 0:
            trou(t, .2, 5.4, 1.0, 1.1, g + 19, .2, c255(120, 130, 160))
            plaie(q.b[j].tour, .3, 5.5, .6, .5, g + 20)
        crasse(t, 9.0, 13.5, g + 21, k=.55)
        vetir(q.b[j], t)
        h = q.neuf(j).vide()
        bottes(h, 8.75, c255(34, 34, 40), c255(18, 18, 20), g + 22 + o, c255(120, 120, 128), .8)
        crasse(h, 10.6, 13.6, g + 23, k=.4)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


def tricot(t, c, g, pas=.5):
    """Laine tricotée : côtes fines et mailles."""
    for z in t.zones:
        n1, n2 = bruit(z, g, .35, .35, 3), bruit(z, g + 1, 4, 4, 2)
        z.c[:] = np.asarray(c, np.float32)
        z.c = z.c * (1 + (n1 - .5) * .28 + (n2 - .5) * .16)[..., None]
        co = np.cos(z.s * 2 * np.pi / pas)
        ma = np.cos((z.y * 2 + np.abs(((z.s / pas) % 1) - .5) * 2) * 2 * np.pi)
        z.r += co * .035 + ma * .018
        z.fonce(doux(-.6, -1, co), .74)


def vieux():
    """ville_2 : vieil homme chauve, couronne de cheveux gris, un œil perdu, pull de laine vert, chemise blanche, pantalon beige."""
    g = 1400
    ton = c255(172, 160, 142)
    q = Zombie(ton, g, marbre=.75, veines=.8, violet=c255(112, 74, 92))
    visage(q.b["tete"], ton, g, ("vide", "trouble"), age=1.0, sourcils=c255(176, 174, 168), bouche_sang=.9, iris=c255(150, 176, 190), cernes=1.1)
    z = q.b["tete"].tour
    for k in range(3):                                                # rides au coin des yeux
        z.fonce(trait(z, 3.1, 3.4 + k * .35, 3.9, 3.1 + k * .55, .10, .1), .7)
        z.fonce(trait(z, -3.1, 3.4 + k * .35, -3.9, 3.1 + k * .55, .10, .1), .7)
    d = q.b["tete"].dessus
    d.pose(doux(.62, .74, bruit(d, g + 5, 1.1, 1.1, 3)), c255(120, 86, 66), .6)
    q.m = machoire(ton, g + 2, None, .9)
    gris = c255(168, 166, 162)
    t = cheveux(q.neuf("tete"), gris, g + 1, -9, 4.3, 6.0, epais=.9, clair=1.25)
    z = t.tour
    z.a *= bord(1.7 + .5 * (bruit(z, g + 6, 1.4, .1, 2) - .5) - z.y) * bord(4.3 - np.abs(z.x))
    t.dessus.a[:] = 0
    vetir(q.b["tete"], t)
    vert = c255(44, 118, 70)
    chem = c255(222, 220, 208)
    t = q.neuf("corps")
    tricot(t, vert, g + 7)
    plis(t, "torse", g + 8, 1.1)
    z = t.tour
    v = poly(z, [(-2.0, -.3), (2.0, -.3), (0, 2.9)])
    z.r += np.clip(1 - np.abs(v - .5) * 2, 0, 1) * .05
    cad = poly(z, [(-2.5, -.3), (2.5, -.3), (0, 3.6)]) * (1 - v)
    z.fonce(cad, .72)
    z.pose(v, chem)
    for sg in (-1, 1):
        col = poly(z, [(sg * .35, -.3), (sg * 1.95, -.3), (sg * 1.35, 1.5), (sg * .5, .9)])
        z.fonce(np.clip(flou(col, .1, True) * 1.8, 0, 1) * (1 - col), .6)
        z.pose(col, chem * 1.04)
        z.r += col * .08
    z.pose(ellipse(z, 0, 1.9, .13, .13), c255(140, 134, 120))
    z.r += doux(10.8, 10.9, z.y) * .06 * np.cos(z.s * 2 * np.pi / .5)
    z.fonce(np.exp(-((z.y - 10.8) / .07) ** 2), .6)
    trou(t, 2.4, 7.6, 1.15, 1.35, g + 9, .3, vert * 1.35)
    trou(t, 13.6, 4.6, .9, .8, g + 10, 0, vert * 1.35)
    sang(z, np.maximum(tache(z, .3, 2.0, 1.1, g + 11, 0, 1, .8), coulees(z, -1.3, 1.5, 1.8, 6.6, 5, g + 12)) * z.a, .5, .9, True)
    sang(z, tache(z, 2.4, 7.4, 1.7, g + 13, 3, 2.0) * z.a, .4, .8, True)
    vetir(q.b["corps"], t)
    plaie(q.b["corps"].tour, 2.4, 7.7, .75, .85, g + 14)
    beige = c255(176, 152, 108)
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        tricot(t, vert, g + 15)
        plis(t, "manche", g + 16 + o, 1.1)
        z = t.tour
        z.r += doux(9.0, 9.1, z.y) * .06 * np.cos(z.s * 2 * np.pi / .5)
        z.fonce(np.exp(-((z.y - 9.0) / .07) ** 2), .6)
        t.dessous.a[:] = 0
        pi = rect(z, o * 4 - 1.1, 4.6, o * 4 + 1.1, 7.4, .04, .7)     # coudières de cuir
        z.pose(pi, c255(120, 78, 44))
        z.r += pi * .05
        if o < 0:
            z.a *= bord(z.y - 10.0)
            sang(z, tache(z, -.4, 9.0, 1.1, g + 18, 0) * z.a, .5, .85, True)
        else:
            bas_dechire(t, 8.6, g + 19, .8, .55)
            trou(t, -.2, 5.0, .7, 1.1, g + 20, .3, vert * 1.35)
        vetir(q.b[n], t, True)
        q.h[n] = t
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        tissu(t, beige, g + 21, .07, .06)
        plis(t, "jambe", g + 22 + o, 1.0)
        z = t.tour
        couture(z, o * 4, 0, 12)
        z.r += np.exp(-((z.x) / .16) ** 2) * .06                       # pli du pantalon
        if o < 0:
            trou(t, .4, 6.0, .85, 1.2, g + 24, .2)
            plaie(q.b[j].tour, .5, 6.0, .5, .65, g + 25)
        crasse(t, 7.5, 12.8, g + 26, k=.7)
        if o > 0:
            sang(z, tache(z, 2.6, 3.0, 1.2, g + 27 + o, 3, 3.0), .3, .8, True)
        ourlet(z, 10.9, g, .5)
        vetir(q.b[j], t)
        h = q.neuf(j).vide()
        bottes(h, 10.1, c255(66, 44, 32), c255(24, 20, 18), g + 28 + o, c255(120, 96, 70), .8)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


def rouquine():
    """ville_3 : jeune femme rousse aux cheveux longs, débardeur blanc taché, jean slim bleu nuit, bras nus mordus."""
    g = 1500
    ton = c255(196, 176, 156)
    q = Zombie(ton, g, marbre=.8, veines=.9, violet=c255(120, 84, 116))
    roux = c255(196, 82, 26)
    visage(q.b["tete"], ton, g, ("vif", "vif"), age=0, sourcils=c255(130, 62, 26), bouche_sang=1.0, iris=c255(110, 170, 130), joue=1, femme=True)
    z = q.b["tete"].tour
    n = bruit(z, g + 5, 4.5, 4.5, 1)
    z.pose(doux(.80, .88, n) * ellipse(z, 0, 4.6, 3.4, .9, 0, .6), c255(150, 84, 50), .7)
    q.m = machoire(ton, g + 2, None, 1.1)
    t = cheveux(q.neuf("tete"), roux, g + 1, 1.0, 8.6, 8.6, epais=.8, clair=1.35)
    z = t.tour
    z.a = np.maximum(z.a, bord(3.25 - np.abs(z.x) + (bruit(z, g + 6, .2, .9, 2) - .5) * 1.2) * (np.abs(z.x) < 5))
    raie = np.exp(-((z.x - .8) / .10) ** 2) * (z.y < 1.2)
    z.fonce(raie, .5)
    vetir(q.b["tete"], t, True)
    q.h["tete"] = t
    # longues mèches sur le dos et les épaules (couche du dessus du corps)
    t = cheveux(q.neuf("corps"), roux, g + 1, -9, -9, 5.2, epais=1.4, clair=1.35)
    z = t.tour
    n = bruit(z, g + 7, 1.6, .15, 2)
    dos = bord(np.abs(dx(z, 12)) - 3.7) * bord(z.y - 4.6 - (n - .5) * 3.4)
    av = np.maximum(bord(np.abs(z.x + 3.1) - .75 + (n - .5) * .5) * bord(z.y - 4.4 - (n - .5) * 2.6), bord(np.abs(z.x - 3.2) - .6 + (n - .5) * .5) * bord(z.y - 3.2 - (n - .5) * 2.6))
    z.a = np.maximum(dos, av)
    t.dessous.a[:] = 0
    t.dessus.a = (np.maximum(bord(t.dessus.y + 2.6), 0)).astype(np.float32)
    meches = t
    blanc = c255(226, 220, 206)
    t = q.neuf("corps")
    tissu(t, blanc, g + 8, .05, .05)
    plis(t, "torse", g + 9, 1.0)
    z = t.tour
    z.a = 1 - np.maximum(ellipse(z, 0, -.4, 2.3, 2.4), ellipse(z, 12, -.4, 2.3, 1.4))
    for sg in (-1, 1):
        z.a *= 1 - ellipse(z, sg * 6, .2, 2.7, 3.1)
    z.fonce(np.exp(-((flou(z.a, .12, True) - .82) / .10) ** 2) * z.a, .72)
    z.r += doux(10.9, 11.0, z.y) * .05
    sang(z, np.maximum(tache(z, .6, 3.4, 1.5, g + 10, 0, 1, .9), coulees(z, -1.4, 2.8, 3.0, 8.8, 7, g + 11)) * z.a, .55, .92, True)
    trou(t, -2.2, 8.2, .95, .8, g + 12, .3)
    crasse(t, 9.4, 14.5, g + 13, k=.5)
    bas_dechire(t, 11.2, g + 14, .7, .6)
    vetir(q.b["corps"], t)
    plaie(q.b["corps"].tour, -2.2, 8.2, .65, .5, g + 15)
    nuit = c255(38, 52, 98)
    zb = q.b["corps"].tour
    zb.pose(doux(11.35, 11.4, zb.y) * (zb.y > 11.3), nuit)
    vetir(q.b["corps"], meches, True)
    q.h["corps"] = meches
    for n, o in (("brasD", -1), ("brasG", 1)):
        z = q.b[n].tour
        if o > 0:
            plaie(z, 2.4, 2.4, 1.5, 1.2, g + 16, .3, os=True)
            sang(z, np.maximum(tache(z, 2.4, 3.4, 1.2, g + 17, 0), coulees(z, .6, 4.2, 3.0, 10.0, 6, g + 18)), .6, .9)
        else:
            plaie(z, -1.6, 7.4, 1.0, .75, g + 19, -.3)
            sang(z, coulees(z, -2.6, -.4, 7.8, 11.4, 4, g + 20), .6, .85)
            br = rect(z, -20, 9.3, 20, 9.75, .03)                     # bracelet
            z.pose(br, c255(40, 150, 150))
            z.r += br * .06
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        jean(t, nuit, g + 21, o, c255(170, 130, 90), .35)
        trou(t, .1, 5.4 + .3 * o, 1.4, .6, g + 22 + o, 0, c255(180, 190, 214), .24)
        trou(t, -.2, 3.2 - .3 * o, 1.0, .35, g + 24 + o, 0, c255(180, 190, 214), .24)
        ourlet(t.tour, 11.0, g, .4)
        crasse(t, 9.0, 13.5, g + 26, k=.5)
        vetir(q.b[j], t)
        h = q.neuf(j).vide()
        baskets(h, c255(222, 214, 200), g + 27 + o, c255(240, 236, 226))
        crasse(h, 10.8, 13.4, g + 28, k=.5)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


def motard():
    """ville_4 : blouson de cuir noir ouvert sur un maillot gris clair, crâne tondu et crête noire, jean noir, bottes à boucles."""
    g = 1600
    ton = c255(168, 160, 172)
    q = Zombie(ton, g, marbre=.6, veines=1.2, violet=c255(96, 70, 112))
    noir = c255(26, 24, 30)
    visage(q.b["tete"], ton, g, ("sang", "sang"), age=0, sourcils=noir, bouche_sang=1.3, iris=c255(186, 60, 40), nez="ronge")
    z = q.b["tete"].tour
    n = bruit(z, g + 5, 5, 5, 2)                                      # crâne tondu
    m = doux(1.9, 1.2, z.y - 2.2 * doux(3.6, 4.6, np.abs(z.x)) - 1.6 * doux(7.8, 9.0, np.abs(z.x)))
    z.pose(m * (.75 + .5 * (n - .5)), noir, .66)
    d = q.b["tete"].dessus
    d.pose(.75 + .5 * (bruit(d, g + 5, 5, 5, 2) - .5), noir, .66)
    q.m = machoire(ton, g + 2, None, 1.3)
    t = cheveux(q.neuf("tete"), noir, g + 1, 1.5, -9, 3.6, epais=.9, clair=2.1)
    for z in (t.tour, t.dessus):
        cr = np.minimum(np.abs(z.x), np.abs(dx(z, 16)))
        z.a *= bord(cr - 1.15 + (bruit(z, g + 7, 1.2, 1.2, 2) - .5) * .5)
    vetir(q.b["tete"], t, True)
    q.h["tete"] = t
    t = q.neuf("corps")
    tissu(t, c255(170, 168, 164), g + 8, .06, .06)
    plis(t, "torse", g + 9, .8)
    z = t.tour
    z.a = 1 - ellipse(z, 0, -.2, 1.7, 1.3)
    sang(z, np.maximum(tache(z, -.2, 2.6, 1.5, g + 10, 0), coulees(z, -1.4, 1.4, 2.2, 8.4, 6, g + 11)), .5, .92, True)
    ceinture(z, 10.6, 11.8, c255(24, 22, 26), c255(196, 198, 206), g)
    vetir(q.b["corps"], t)
    cuir = c255(40, 38, 46)
    t = q.neuf("corps")
    tissu(t, cuir, g + 12, .06, .10)
    plis(t, "torse", g + 13, 1.6)
    z = t.tour
    ouv = 1.35 + .05 * z.y
    z.a = 1 - bord(np.abs(z.x) - ouv)
    for zz in t.zones:
        zz.b[:] = .85
        zz.r += bruit(zz, g + 14, 1.0, 1.0, 2) * .06
    for sg in (-1, 1):
        rv = poly(z, [(sg * 1.2, -.3), (sg * 3.7, -.3), (sg * 3.2, 1.7), (sg * 2.7, 1.9), (sg * 3.0, 2.5), (sg * 1.45, 5.0)])
        z.fonce(np.clip(flou(rv, .12, True) * 1.8, 0, 1) * (1 - rv), .45)
        z.r += rv * .12
        z.fonce(rv, 1.35)
        zi = np.exp(-((np.abs(z.x) - ouv - .16) / .10) ** 2) * (np.sign(z.x) == sg) * (z.y > 4.6)
        z.pose(zi * (np.abs((z.y / .25) % 1 - .5) < .3), c255(206, 208, 214), .95)
        z.pose(trait(z, sg * 2.3, 7.4, sg * 3.5, 6.4, .20), c255(190, 192, 200), .95)
        z.pose(ellipse(z, sg * 2.2, .9, .16, .16), c255(214, 214, 220))
    z.pose(rect(z, -20, 10.9, 20, 11.15), cuir * .5)
    trou(t, 13.0, 5.4, 1.2, 1.5, g + 15, .4)
    trou(t, -5.8, 7.4, .9, 1.2, g + 16)
    plaie(q.b["corps"].tour, 13.0, 5.4, .9, 1.1, g + 17)
    vetir(q.b["corps"], t, True)
    q.h["corps"] = t
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        tissu(t, cuir, g + 18, .06, .10)
        plis(t, "manche", g + 19 + o, 1.7)
        z = t.tour
        for zz in t.zones:
            zz.b[:] = .85
            zz.r += bruit(zz, g + 20, 1.0, 1.0, 2) * .06
        ep = rect(z, o * 4 - 1.5, 0, o * 4 + 1.5, .8, .03)
        z.r += ep * .08
        z.pose(ellipse(z, o * 4, .5, .16, .16), c255(214, 214, 220))
        z.pose(trait(z, o * 2.6, 7.6, o * 2.6, 9.8, .16), c255(190, 192, 200), .9)
        t.dessous.a[:] = 0
        if o < 0:
            z.a *= bord(z.y - 10.1)
            trou(t, -3.6, 6.0, 1.0, .85, g + 21, .2)
        else:
            bas_dechire(t, 9.0, g + 22, .9, .5)
            sang(q.b[n].tour, coulees(q.b[n].tour, -1.8, 2.0, 8.6, 11.6, 6, g + 23), .6, .88)
        vetir(q.b[n], t, True)
        q.h[n] = t
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        jean(t, c255(44, 44, 52), g + 24, o, c255(120, 116, 120), .5)
        trou(t, .1, 5.5 - .5 * o, 1.35, 1.0, g + 25 + o, 0, c255(176, 176, 184), .26)
        crasse(t, 8.4, 13.4, g + 28, k=.5)
        vetir(q.b[j], t)
        if o > 0:
            plaie(q.b[j].tour, .1, 5.4, .5, .4, g + 27)
        h = q.neuf(j).vide()
        bottes(h, 7.8, c255(32, 30, 36), c255(16, 16, 18), g + 29 + o, None, 1.0)
        z = h.tour
        for yy in (8.6, 10.0):
            sa = rect(z, -20, yy, 20, yy + .5, .03)
            z.pose(sa, c255(52, 50, 58))
            z.r += sa * .08
            z.pose(rect(z, o * 1.2 - .4, yy - .1, o * 1.2 + .4, yy + .6), c255(204, 206, 212))
            z.pose(rect(z, o * 1.2 - .15, yy + .12, o * 1.2 + .15, yy + .38), c255(40, 38, 44))
        crasse(h, 10.9, 13.6, g + 30, k=.4)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


def militaire():
    """militaire : treillis camouflé, casque couvert, gilet porte-plaques kaki à chargeurs, moitié du visage brûlée."""
    g = 1700
    ton = c255(160, 150, 124)
    cam = [c255(134, 138, 84), c255(82, 104, 58), c255(142, 104, 66), c255(48, 50, 38)]
    kaki = c255(124, 122, 82)
    q = Zombie(ton, g, marbre=.6)
    visage(q.b["tete"], ton, g, ("vif", "sang"), age=.2, sourcils=c255(60, 46, 34), bouche_sang=1.0, iris=c255(120, 130, 90))
    z = q.b["tete"].tour                                              # brûlure sur sa joue gauche
    n = bruit(z, g + 5, 1.3, 1.3, 4, .6)
    m = bord((.52 - n) * 1.4 + .10 * (np.hypot(z.x - 3.6, (z.y - 4.8) * .9) - 2.6), .25)
    z.pose(m * (1 - rect(z, .7, 3.2, 2.8, 4.3, .2)), c255(120, 48, 42), .80)
    z.pose(m * doux(.55, .75, bruit(z, g + 6, 3, 3, 3)) * (1 - rect(z, .7, 3.2, 2.8, 4.3, .2)), c255(56, 24, 24), .8)
    z.r += m * (bruit(z, g + 7, 2.4, 2.4, 3) - .5) * .35
    q.m = machoire(ton, g + 2, None, 1.0)
    t = q.neuf("tete")                                                # casque
    camouflage(t, cam, g + 8, .30)
    z = t.tour
    bas = np.interp(np.abs(z.x), [0, 3.4, 4.6, 6.2, 9.6, 11, 16], [2.35, 2.35, 3.0, 5.0, 5.0, 4.2, 4.4])
    z.a = bord(z.y - bas)
    z.r += np.clip(1 - np.abs(z.y - bas + .18) / .22, 0, 1) * .12
    z.fonce(np.exp(-((z.y - bas + .42) / .06) ** 2), .55)
    band = rect(z, -20, 1.1, 20, 1.6, .03)                            # sangle élastique du couvre-casque
    z.pose(band, c255(58, 60, 42))
    z.r += band * .05
    sup = rect(z, -.8, .35, .8, 1.75, .03, .15)                       # platine de lunettes
    z.pose(sup, c255(34, 35, 34))
    z.r += sup * .12
    z.pose(rect(z, -.35, .7, .35, 1.35, .03), c255(16, 17, 17))
    for sg in (-1, 1):                                                # jugulaire
        ju = trait(z, sg * 5.2, 4.7, sg * 4.1, 7.9, .42)
        z.a = np.maximum(z.a, ju)
        z.pose(ju, c255(48, 48, 38))
        z.r += ju * .05
    for zz in (t.dessus,):
        zz.r += .10 * np.exp(-((np.hypot(zz.x, zz.y + 4) - 3.0) / .15) ** 2)
    t.dessous.a[:] = 0
    vetir(q.b["tete"], t, True)
    q.h["tete"] = t
    t = q.neuf("corps")
    camouflage(t, cam, g + 9, .36)
    plis(t, "torse", g + 10, .9)
    z = t.tour
    z.a = 1 - poly(z, [(-1.1, -.3), (1.1, -.3), (0, 1.1)])
    ceinture(z, 10.7, 11.8, c255(52, 50, 38), c255(30, 30, 28), g, False)
    vetir(q.b["corps"], t)
    h = q.neuf("corps")                                               # porte-plaques
    tissu(h, kaki, g + 11, .10, .07)
    z = h.tour
    z.a = np.maximum(bord(np.abs(z.x) - 3.3), bord(np.abs(dx(z, 12)) - 3.3)) * bord(z.y - 9.4) * bord(1.0 - z.y)
    for sg in (-1, 1):
        for c0 in (0, 12):
            z.a = np.maximum(z.a, rect(z, c0 + sg * 2.4 - .7, -.4, c0 + sg * 2.4 + .7, 1.4))
        z.a = np.maximum(z.a, rect(z, sg * 6 - 2.8, 5.0, sg * 6 + 2.8, 8.4))
        z.r += rect(z, sg * 6 - 2.8, 5.0, sg * 6 + 2.8, 8.4) * .02
    z.r += z.a * .06
    for c0 in (0, 12):                                                # sangles cousues (passants)
        for yy in (2.2, 3.3, 4.4) if c0 == 0 else (2.2, 3.4, 4.6, 5.8, 7.0, 8.2):
            b = rect(z, c0 - 3.0, yy, c0 + 3.0, yy + .5, .02)
            z.fonce(b, 1.16)
            z.r += b * .05
            z.fonce(b * (np.abs((z.s / 1.0) % 1 - .5) < .09), .5)
    for x0 in (-3.15, -1.0, 1.15):                                    # chargeurs
        ch = rect(z, x0 + .15, 4.7, x0 + 1.85, 6.2, .02, .1)
        z.pose(ch, c255(40, 40, 38))
        z.r += ch * .10
        poche(z, x0, 5.6, x0 + 2.0, 8.9, 0, c255(132, 128, 88), None, .13)
        z.pose(rect(z, x0 + .75, 5.3, x0 + 1.25, 6.6), c255(44, 44, 34))
    po = rect(z, 1.3, 1.9, 2.9, 3.2, .02, .1)                         # écusson
    z.pose(po, c255(60, 62, 42))
    sang(z, tache(z, -2.4, 3.4, 1.3, g + 12, 4, 3.0) * z.a, .5, .9, True)
    h.dessus.a = (bord(np.abs(np.abs(h.dessus.x) - 2.4) - .7)).astype(np.float32)
    h.dessous.a[:] = 0
    vetir(q.b["corps"], h, True)
    q.h["corps"] = h
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        camouflage(t, cam, g + 13, .36)
        plis(t, "manche", g + 14 + o, 1.0)
        z = t.tour
        poche(z, o * 4 - 1.2, 2.0, o * 4 + 1.2, 4.4, .6)
        t.dessous.a[:] = 0
        ga = q.neuf(n)                                                # mitaine : main gantée, doigts nus
        if o < 0:
            ourlet(z, 9.4, g, .7)
            z.a *= bord(z.y - 9.4)
        else:
            bas_dechire(t, 7.2, g + 16, .9, .5)
            plaie(q.b[n].tour, .2, 8.7, .9, .8, g + 17, .4)
            sang(q.b[n].tour, coulees(q.b[n].tour, -1.0, 1.4, 9.0, 11.6, 4, g + 18), .6, .85)
        for zz in ga.zones:
            zz.c[:] = c255(44, 44, 38)
            zz.a = (bord(9.0 - zz.y) * bord(zz.y - 10.6)).astype(np.float32) * (o < 0)
            zz.r += bruit(zz, g + 19, 2, 2, 2) * .05
        vetir(q.b[n], ga)
        vetir(q.b[n], t, True)
        q.h[n] = t
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        camouflage(t, cam, g + 20, .36)
        plis(t, "jambe", g + 21 + o, 1.0)
        z = t.tour
        couture(z, o * 4 + 1.6, 0, 12)
        trou(t, -.6 * o, 7.2, .8, .7, g + 23 + o, .3)
        crasse(t, 8.4, 13.2, g + 25, k=.55)
        vetir(q.b[j], t)
        h = q.neuf(j).vide()
        bottes(h, 8.2, c255(40, 36, 32), c255(20, 18, 18), g + 26 + o, c255(108, 100, 84), .6)
        z = h.tour
        pc = rect(z, o * 4 - 1.5, 2.2, o * 4 + 1.5, 5.6, .02, .1)     # poche de cuisse
        z.a = np.maximum(z.a, pc)
        z.pose(pc, kaki * .95)
        poche(z, o * 4 - 1.5, 2.2, o * 4 + 1.5, 5.6, .9, None, c255(40, 40, 30), .05)
        gn = rect(z, -1.55, 4.6, 1.55, 7.0, .02, .7)                  # genouillère
        z.a = np.maximum(z.a, gn)
        z.pose(gn, c255(66, 68, 50))
        z.r += gn * .14 + ellipse(z, 0, 5.7, .9, .7, 0, .4) * .10
        for yy in (5.0, 6.4):
            st = rect(z, -20, yy, 20, yy + .35) * (1 - gn) * (1 - pc)
            z.a = np.maximum(z.a, st)
            z.pose(st, c255(36, 36, 28))
        crasse(h, 10.4, 13.6, g + 28, k=.45)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


def hazmat():
    """hazmat : combinaison étanche jaune, visière embuée et brisée, gants et bottes noirs, ruban noir, trèfle radioactif."""
    g = 1800
    ton = c255(170, 172, 110)
    q = Zombie(ton, g, marbre=.9, veines=.9, violet=c255(120, 130, 60))
    visage(q.b["tete"], ton, g, ("trouble", "trouble"), age=0, sourcils=None, bouche_sang=1.1, iris=c255(190, 214, 120), nez="ronge")
    z = q.b["tete"].tour
    for k, (x, y, r) in enumerate(((-2.9, 2.2, .5), (2.6, 5.2, .42), (.7, 1.5, .4), (-3.1, 5.0, .34), (3.3, 2.7, .34), (-1.0, 1.0, .3))):   # cloques
        m = ellipse(z, x, y, r, r * .9, 0, .08)
        z.pose(ellipse(z, x, y, r * 1.6, r * 1.5, 0, .3), c255(150, 76, 60), .7)
        z.pose(m, c255(216, 208, 130))
        z.r += m * .25
        z.b = np.maximum(z.b, m * .8)
    q.m = machoire(ton, g + 2, None, 1.1)
    jaune = c255(232, 186, 28)
    noir = c255(34, 34, 36)

    def caoutchouc(t, c, gg, k=1.0):
        for z in t.zones:
            n1, n3 = bruit(z, gg, .3, .3, 3), bruit(z, gg + 2, 1.2, 1.2, 2)
            z.c[:] = np.asarray(c, np.float32)
            z.c = z.c * (1 + (n1 - .5) * .22 + (n3 - .5) * .10)[..., None]
            z.b[:] = .28 * k

    t = q.neuf("tete")                                                # cagoule et visière
    caoutchouc(t, jaune, g + 3)
    z = t.tour
    vit = rect(z, -3.2, 1.9, 3.2, 5.5, .02, .7)
    cadre = rect(z, -3.6, 1.5, 3.6, 5.9, .02, .9) * (1 - vit)
    bas = bord(5.75 + .35 * np.abs(np.sin(z.s * 2.4)) - z.y) * bord(np.abs(z.x) - 3.05 + .3 * bruit(z, g + 4, 2, 2, 2))    # arraché sous le masque
    z.pose(cadre, noir)
    z.r += cadre * .16
    bris = vit * poly(z, [(.4, 5.6), (.9, 4.3), (.2, 3.9), (1.4, 3.2), (1.6, 2.3), (2.5, 3.0), (3.3, 2.9), (3.3, 5.6)])     # éclat manquant
    fis = np.zeros_like(z.a)
    for (a, b, c, d) in ((.2, 3.9, -1.2, 3.1), (-1.2, 3.1, -2.4, 3.4), (-1.2, 3.1, -1.5, 2.0), (1.4, 3.2, .7, 2.0), (.9, 4.3, -.9, 5.3)):
        fis = np.maximum(fis, trait(z, a, b, c, d, .10))
    z.pose(vit, c255(104, 138, 122))
    z.fonce(vit * doux(2.0, 5.4, z.y), .72)
    ref = vit * (np.abs((z.x + z.y * .7) - .2) < .42)
    z.pose(ref, c255(222, 238, 228), .8)
    z.pose(fis, c255(236, 244, 238))
    z.a = 1 - np.maximum(bris, bas)
    z.a = np.where((vit > .5) & (bris < .5), np.where(fis > .4, .95, np.where(ref > .5, .62, .42)), z.a)
    z.b *= 1 - vit
    for sg in (-1, 1):                                                # plis de la cagoule, valve
        pli(z, sg * 7.4, 2.6, 2.6, sg * .9, 0, .16, .4)
        pli(z, sg * 9.5, 5.4, 2.8, sg * .5, 0, .16, .4)
        pli(z, 16 + sg * 2.2, 3.2, 2.8, sg * .6, 0, .15, .4)
    couture(z, 16, 0, 8)
    t.dessus.fonce(np.exp(-(t.dessus.x / .08) ** 2), .66)
    t.dessous.a[:] = 0
    vetir(q.b["tete"], t, True, .25)
    b = q.b["tete"].tour
    b.c = b.c / np.maximum(1 - .5 * z.a[..., None], .4) if False else b.c
    q.h["tete"] = t
    q.force_h["tete"] = True
    t = q.neuf("corps")
    caoutchouc(t, jaune, g + 5)
    plis(t, "torse", g + 6, 1.5)
    z = t.tour
    rab = rect(z, -.75, 0, .75, 11.4, .02)                            # rabat étanche et fermeture
    z.fonce(np.clip(flou(rab, .1, True) * 1.8, 0, 1) * (1 - rab), .6)
    z.r += rab * .08
    z.fonce(rect(z, .28, 0, .42, 11.2), .5)
    nz = rect(z, -20, 10.2, 20, 11.2, .02)
    z.pose(nz, noir)
    z.r += nz * .06
    z.b = np.maximum(z.b, nz * .4)
    z.fonce(nz * (np.abs((z.y * 1.0 / .34) % 1 - .5) < .12), 1.6)
    for x0, y0, r in ((-1.95, 3.3, 1.05), (12, 4.6, 2.3)):            # trèfle radioactif
        dsq = ellipse(z, x0, y0, r, r, 0, .02)
        z.pose(dsq, noir)
        a, bb = dx(z, x0), z.y - y0
        rr, an = np.hypot(a, bb), np.arctan2(bb, a)
        pet = bord(rr - r * .82) * bord(r * .28 - rr) * (np.cos(3 * (an + np.pi / 2 + np.pi)) > 0)
        z.pose(np.maximum(pet, bord(rr - r * .17)), jaune * 1.06)
    trou(t, 2.4, 6.9, 1.05, 1.3, g + 7, .3)
    sang(z, tache(z, 2.3, 6.7, 1.5, g + 8, 4, 2.4) * z.a, .5, .9, True)
    sang(z, coulees(z, -1.6, 1.8, 0, 4.0, 6, g + 9) * z.a, .5, .85, True)
    plaie(q.b["corps"].tour, 2.4, 6.9, .8, .95, g + 10)
    vetir(q.b["corps"], t)
    # appareil respiratoire : sangles et bouteille aplatie dans le dos (couche du dessus)
    h = q.neuf("corps").vide()
    z = h.tour
    for sg in (-1, 1):
        for c0 in (0, 12):
            s_ = rect(z, c0 + sg * 3.45 - .38, -.3, c0 + sg * 3.45 + .38, 9.6 if c0 == 0 else 3.4)
            z.a = np.maximum(z.a, s_)
            z.pose(s_, c255(52, 54, 58))
            z.r += s_ * .06
        z.pose(rect(z, sg * 3.45 - .45, 4.75, sg * 3.45 + .45, 5.5), c255(150, 152, 158))
    h.dessus.a = (bord(np.abs(np.abs(h.dessus.x) - 3.45) - .38)).astype(np.float32)
    h.dessus.c[:] = c255(52, 54, 58)
    vetir(q.b["corps"], h, True)
    q.h["corps"] = h
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        caoutchouc(t, jaune, g + 11)
        plis(t, "manche", g + 12 + o, 1.6)
        z = t.tour
        t.dessous.a[:] = 0
        z.a *= bord(z.y - 8.9)
        if o > 0:
            trou(t, 3.4, 4.6, 1.2, 1.5, g + 14, .3)
            sang(z, tache(z, 3.2, 5.6, 1.3, g + 15, 3, 2.0) * z.a, .5, .85, True)
            plaie(q.b[n].tour, 3.4, 4.7, .8, 1.0, g + 16)
        vetir(q.b[n], t)
        h = q.neuf(n).vide()                                          # gant long, ruban noir
        for zz in h.zones:
            m = bord(8.2 - zz.y)
            zz.a = m.astype(np.float32)
            nn = bruit(zz, g + 17, 1.4, 1.4, 3)
            zz.c[:] = noir
            zz.c = zz.c * (.9 + .5 * nn)[..., None]
            zz.b[:] = .7
        z = h.tour
        for f in range(16):
            m = trait(z, f - 2, 10.4, f - 2, 12.4, .13)
            z.fonce(m, .4)
            z.r -= m * .14
        ru = rect(z, -20, 8.2, 20, 9.1)
        z.pose(ru, c255(58, 60, 64))
        z.r += ru * .05
        if o > 0:                                                     # bouts des doigts percés
            z.a *= 1 - bord(10.9 - z.y + (bruit(z, g + 18, 1.2, .2, 2) - .5) * 1.2) * (np.abs(z.x) < 6)
            h.dessous.a[:] = 0
        else:
            d = h.dessous
            for f in range(4):
                d.fonce(rect(d, f - 1.5 - .5, 12, f - 1.5 - .42, 14.2, .08), .3)
                d.r += rect(d, f - 1.92, 12, f - 1.08, 14.1, .1, .3) * .14
            sang(d, doux(.55, .65, bruit(d, g + 19, .9, .9, 3)), .5, .8)
        vetir(q.b[n], h, True)
        q.h[n] = h
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        caoutchouc(t, jaune, g + 20)
        plis(t, "jambe", g + 21 + o, 1.6)
        z = t.tour
        if o < 0:
            trou(t, -.6, 4.4, .9, 1.3, g + 23, .2)
            plaie(q.b[j].tour, -.6, 4.4, .55, .8, g + 24)
        ru = rect(z, -20, 7.7, 20, 8.6)
        z.pose(ru, c255(44, 45, 48))
        crasse(t, 5.6, 12.5, g + 25, k=.45)
        vetir(q.b[j], t)
        h = q.neuf(j).vide()
        bottes(h, 8.3, c255(38, 38, 40), c255(200, 160, 30), g + 26 + o, None, 1.0)
        crasse(h, 10.0, 13.8, g + 28, k=.5)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


def arctique():
    """arctique : parka bleu vif à capuche de fourrure, givre et neige, peau gelée, moufles, pantalon noir de neige."""
    g = 1900
    ton = c255(150, 172, 190)
    q = Zombie(ton, g, marbre=.8, veines=1.1, violet=c255(92, 100, 146))
    visage(q.b["tete"], ton, g, ("trouble", "trouble"), age=.4, sourcils=c255(226, 236, 244), bouche_sang=.8, iris=c255(120, 190, 226), levres=c255(70, 70, 104))
    z = q.b["tete"].tour
    z.pose(ellipse(z, 0, 4.8, .85, .55, 0, .3), c255(52, 48, 66), .75)    # nez noirci par le gel
    n = bruit(z, g + 5, 3.0, 2.0, 3)
    giv = doux(.52, .68, n) * (doux(1.7, .8, z.y) + doux(5.0, 6.4, z.y) * doux(2.3, 3.4, np.abs(z.x))) * (np.abs(z.x) < 4.2)
    z.pose(np.clip(giv, 0, 1), c255(232, 242, 250), .92)
    z.fonce(doux(2.0, .5, z.y) * (np.abs(z.x) < 4.2), .80)
    glace = np.zeros_like(z.a)
    for k, (x, l) in enumerate(((-.42, .7), (.36, .95), (-1.7, .5), (1.8, .6))):      # glaçons
        glace = np.maximum(glace, trait(z, x, 5.1, x, 5.1 + l, .24, 0, .06))
    z.pose(glace, c255(214, 236, 250), .92)
    q.m = machoire(ton, g + 2, c255(206, 220, 232), .8)
    bleu = c255(36, 96, 176)
    four = c255(222, 204, 172)
    t = q.neuf("tete")
    capuche(t, bleu, g + 1, 1.0, 1.0, 99, four)
    for zz in (t.tour, t.dessus):
        nn = bruit(zz, g + 6, .9, .9, 3)
        zz.pose(doux(.60, .70, nn) * doux(4.0, 1.0, zz.y), c255(240, 246, 252), .95)
    vetir(q.b["tete"], t, True)
    q.h["tete"] = t
    t = q.neuf("corps")                                               # parka
    tissu(t, bleu, g + 7, .05, .06)
    plis(t, "torse", g + 8, .8)
    z = t.tour
    for yy in (2.9, 5.6, 8.3):                                        # matelassage
        z.fonce(np.exp(-((z.y - yy) / .07) ** 2), .55)
        z.r += np.exp(-((z.y - yy + 1.3) / 1.0) ** 2) * .22
    rab = rect(z, -.6, 0, .6, 12, .02)
    z.fonce(np.clip(flou(rab, .1, True) * 1.8, 0, 1) * (1 - rab), .55)
    z.fonce(rab, 1.12)
    z.r += rab * .06
    for k in range(5):
        z.pose(ellipse(z, 0, 1.3 + k * 2.4, .2, .2), c255(222, 226, 232))
    for sg in (-1, 1):
        poche(z, sg * 2.3 - 1.25, 7.6, sg * 2.3 + 1.25, 10.4, .8, None, c255(222, 226, 232))
    bl = rect(z, -20, 3.9, 20, 4.5)                                   # bande claire
    z.pose(bl, c255(226, 230, 236))
    ec = rect(z, 1.4, 1.2, 3.0, 2.4, .02, .15)
    z.pose(ec, c255(236, 120, 30))
    z.r += ec * .05
    sang(z, np.maximum(tache(z, -.4, 1.8, 1.3, g + 9, 0), coulees(z, -1.8, 1.0, 1.6, 7.6, 6, g + 10)), .35, .9, True)
    trou(t, -2.6, 6.8, .9, .8, g + 11, .2, c255(236, 236, 232))
    vetir(q.b["corps"], t)
    h = q.neuf("corps").vide()                                        # col de fourrure et neige sur les épaules
    for zz in (h.tour, h.dessus):
        nn = bruit(zz, g + 12, 3.0, 3.0, 3, .6)
        f = bord(zz.y - 1.15 + (nn - .5) * 1.3) if zz is h.tour else np.ones_like(zz.a)
        zz.a = f.astype(np.float32)
        zz.c = four[None, None] * (.55 + .85 * nn)[..., None]
        zz.r += .3 * nn
    vetir(q.b["corps"], h, True)
    q.h["corps"] = h
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        tissu(t, bleu, g + 13, .05, .06)
        plis(t, "manche", g + 14 + o, .8)
        z = t.tour
        for yy in (2.6, 5.2, 7.8):
            z.fonce(np.exp(-((z.y - yy) / .07) ** 2), .55)
            z.r += np.exp(-((z.y - yy + 1.3) / 1.0) ** 2) * .22
        z.pose(rect(z, -20, 3.6, 20, 4.2), c255(226, 230, 236))
        for zz in (t.tour, t.dessus):
            nn = bruit(zz, g + 16, .8, .8, 3)
            zz.pose(doux(.50, .60, nn) * doux(2.6, .2, zz.y), c255(240, 246, 252), .95)
        t.dessous.a[:] = 0
        if o < 0:
            z.a *= bord(z.y - 9.3)
        else:
            bas_dechire(t, 8.0, g + 17, .9, .5)
            sang(q.b[n].tour, np.maximum(tache(q.b[n].tour, .2, 9.4, 1.2, g + 18, 0), coulees(q.b[n].tour, -1.4, 1.8, 9.0, 11.6, 4, g + 19)), .5, .85)
        vetir(q.b[n], t, True)
        if o < 0:                                                     # moufle
            mo = q.neuf(n)
            for zz in mo.zones:
                nn = bruit(zz, g + 20, 1.6, 1.6, 3)
                zz.c[:] = c255(52, 56, 66)
                zz.c = zz.c * (.8 + .5 * nn)[..., None]
                zz.a = bord(9.0 - zz.y).astype(np.float32)
                zz.r += nn * .08
            z2 = mo.tour
            z2.fonce(trait(z2, 1.0, 10.2, 1.2, 12.2, .16), .45)
            sang(mo.dessous, doux(.52, .62, bruit(mo.dessous, g + 21, .9, .9, 3)), .5, .85)
            vetir(q.b[n], mo)
        q.h[n] = t
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        tissu(t, c255(50, 54, 66), g + 22, .06, .08)
        plis(t, "jambe", g + 23 + o, 1.1)
        z = t.tour
        z.pose(rect(z, o * 4 - .35, 0, o * 4 + .35, 12), c255(36, 96, 176), .95)
        nn = bruit(z, g + 25, .9, .6, 4)
        z.pose(doux(.50, .62, nn) * doux(5.4, 9.4, z.y), c255(236, 243, 250), .94)
        if o > 0:
            trou(t, .2, 4.6, .9, .9, g + 26, .2, c255(120, 126, 140))
        vetir(q.b[j], t)
        h = q.neuf(j).vide()
        bottes(h, 8.6, c255(120, 86, 56), c255(38, 34, 34), g + 27 + o, c255(230, 224, 206), .3)
        z = h.tour
        fr = bord(8.6 - z.y + (bruit(z, g + 29, 3, 3, 3) - .5) * .5) * bord(z.y - 9.2 + (bruit(z, g + 30, 3, 3, 3) - .5) * .6)
        z.pose(fr, four[None, None] * (.55 + .85 * bruit(z, g + 31, 3, 3, 3))[..., None])
        z.pose(doux(.52, .62, bruit(z, g + 32, .9, .9, 3)) * doux(9.8, 11.4, z.y), c255(238, 244, 250), .94)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


def prisonnier():
    """prisonnier : combinaison orange vif ouverte sur un maillot blanc, numéro noir, menotte brisée, crâne rasé recousu, tennis blanches."""
    g = 2000
    ton = c255(164, 150, 130)
    q = Zombie(ton, g, marbre=.6, veines=.7)
    visage(q.b["tete"], ton, g, ("vif", "vif"), age=.2, sourcils=c255(44, 34, 30), bouche_sang=1.15, iris=c255(170, 150, 90), joue=-1)
    z = q.b["tete"].tour
    n = bruit(z, g + 5, 5, 5, 2)
    m = doux(2.0, 1.3, z.y - 2.0 * doux(3.6, 4.6, np.abs(z.x)) - 1.4 * doux(7.8, 9.0, np.abs(z.x)))
    z.pose(m * (.75 + .5 * (n - .5)), c255(62, 52, 48), .42)
    d = q.b["tete"].dessus
    d.pose(.75 + .5 * (bruit(d, g + 5, 5, 5, 2) - .5), c255(62, 52, 48), .42)
    def cicatrice(z, x0, y0, x1, y1, k):                              # balafre recousue
        c = trait(z, x0, y0, x1, y1, .16, .04)
        z.pose(np.clip(flou(c, .10, z.boucle) * 2, 0, 1), c255(120, 40, 44), .8)
        z.pose(c, c255(52, 14, 18))
        for i in range(k):
            u = (i + .5) / k
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            nx, ny = -(y1 - y0), x1 - x0
            l = np.hypot(nx, ny)
            nx, ny = nx / l * .42, ny / l * .42
            z.pose(trait(z, cx - nx, cy - ny, cx + nx, cy + ny, .10), c255(24, 20, 24))
    cicatrice(z, 1.0, 0, 3.1, 2.7, 4)
    cicatrice(d, .9, 0, -1.6, -5.4, 7)
    for k in range(3):                                                # tatouage au cou
        z.pose(trait(z, -8.6 + k * .7, 6.4, -8.2 + k * .7, 7.7, .18), c255(40, 52, 72), .7)
    q.m = machoire(ton, g + 2, None, 1.2)
    orange = c255(232, 104, 22)
    t = q.neuf("corps")                                               # maillot blanc
    tissu(t, c255(216, 212, 202), g + 6, .05, .05)
    z = t.tour
    z.a = 1 - ellipse(z, 0, -.2, 1.7, 1.3)
    sang(z, np.maximum(tache(z, 0, 2.2, 1.2, g + 7, 0), coulees(z, -1.4, 1.4, 1.8, 6.0, 6, g + 8)), .5, .9, True)
    vetir(q.b["corps"], t)
    t = q.neuf("corps")
    tissu(t, orange, g + 9, .06, .06)
    plis(t, "torse", g + 10, 1.2)
    z = t.tour
    v = poly(z, [(-2.3, -.3), (2.1, -.3), (.35, 5.4), (-.35, 5.4)])
    z.a = 1 - v
    z.fonce(np.exp(-((flou(v, .1, True) - .2) / .12) ** 2) * (1 - v), .7)
    couture(z, 0, 5.4, 12)
    for k in range(3):
        z.pose(ellipse(z, .42, 6.4 + k * 1.8, .16, .16), c255(240, 226, 206))
    for sg in (-1, 1):
        col = poly(z, [(sg * 2.2, -.3), (sg * 3.6, -.3), (sg * 3.1, 2.0), (sg * 1.6, 2.2)])
        z.fonce(np.clip(flou(col, .1, True) * 1.8, 0, 1) * (1 - col), .6)
        z.r += col * .10
    ti = rect(z, 1.5, 4.3, 3.7, 5.6, .02, .1)                         # étiquette et numéros
    z.pose(ti, c255(232, 228, 216))
    lettres(z, "407", 2.6, 4.55, .8, c255(26, 24, 26))
    lettres(z, "4071", 12, 2.8, 2.2, c255(30, 26, 26), .92)
    ceint = rect(z, -20, 10.3, 20, 10.5)
    z.fonce(ceint, .6)
    trou(t, 14.0, 7.4, 1.1, 1.0, g + 11, .4)
    plaie(q.b["corps"].tour, 14.0, 7.4, .8, .7, g + 12)
    sang(z, tache(z, 13.8, 7.0, 1.6, g + 13, 3, 2.4) * z.a, .4, .85, True)
    trou(t, -2.6, 8.4, .8, 1.1, g + 14, .3)
    crasse(t, 9.4, 14.5, g + 15, k=.5)
    vetir(q.b["corps"], t)
    for n, o in (("brasD", -1), ("brasG", 1)):
        t = q.neuf(n)
        tissu(t, orange, g + 16, .06, .06)
        plis(t, "manche", g + 17 + o, 1.2)
        z = t.tour
        t.dessous.a[:] = 0
        if o < 0:
            bas_dechire(t, 5.0, g + 19, 1.0, .5)
            b = q.b[n].tour                                           # tatouages de l'avant-bras
            for k in range(3):
                b.pose(np.abs(ellipse(b, -3.6, 7.2, 1.3 - k * .4, 1.7 - k * .5, 0, .05) - .5) < .3, c255(38, 48, 70), .75)
            b.pose(trait(b, .2, 5.8, .8, 8.6, .22), c255(38, 48, 70), .7)
            b.pose(trait(b, .8, 5.8, .2, 8.6, .22), c255(38, 48, 70), .7)
        else:
            z.a *= bord(z.y - 9.2)
            ourlet(z, 9.2, g, .7)
            sang(z, tache(z, -.2, 8.0, 1.3, g + 20, 0) * z.a, .5, .88, True)
        for k, (yy, h_) in enumerate(((9.5, .8),)):                   # menotte
            if o > 0:
                b = q.b[n].tour
                me = rect(b, -20, yy, 20, yy + h_, .02)
                b.fonce(np.clip(flou(me, .1, True) * 1.8, 0, 1) * (1 - me), .55)
                b.pose(me, c255(176, 180, 190))
                b.r += me * .14
                b.b = np.maximum(b.b, me)
                b.pose(rect(b, 2.9, yy + .1, 5.1, yy + h_ - .1, .02), c255(120, 124, 134))
        vetir(q.b[n], t, True)
        q.h[n] = t
        j = "jambeD" if o < 0 else "jambeG"
        t = q.neuf(j)
        tissu(t, orange, g + 21, .06, .06)
        plis(t, "jambe", g + 22 + o, 1.2)
        z = t.tour
        couture(z, o * 4, 0, 12)
        z.pose(rect(z, o * 4 - .5, 0, o * 4 + .5, 12, .02), c255(232, 228, 216), .92)
        if o > 0:
            trou(t, .2, 5.6, 1.1, .9, g + 24, .2)
            plaie(q.b[j].tour, .2, 5.6, .6, .5, g + 25)
        crasse(t, 7.8, 12.6, g + 26, k=.65)
        if o < 0:
            bas_dechire(t, 9.8, g + 27, .7, .6)
        vetir(q.b[j], t)
        h = q.neuf(j).vide()
        baskets(h, c255(232, 228, 218), g + 28 + o, c255(240, 238, 230))
        crasse(h, 10.7, 13.4, g + 30, k=.5)
        vetir(q.b[j], h, True)
        q.h[j] = h
    return q


TENUES = {"ville_0": sweat, "ville_1": bucheron, "ville_2": vieux, "ville_3": rouquine, "ville_4": motard, "police": police,
          "militaire": militaire, "hazmat": hazmat, "arctique": arctique, "prisonnier": prisonnier}


def main_prog():
    a = sys.argv[1:]
    d = DOSSIER
    if "--dossier" in a:
        i = a.index("--dossier")
        d = Path(a[i + 1])
        del a[i:i + 2]
    d.mkdir(parents=True, exist_ok=True)
    for n in a or TENUES:
        p, m = TENUES[n]().fini()
        p.save(d / f"{n}.png", optimize=True)
        m.save(d / f"machoire_{n}.png", optimize=True)
        print("écrit", n, (d / f"{n}.png").stat().st_size, (d / f"machoire_{n}.png").stat().st_size)


if __name__ == "__main__":
    main_prog()
