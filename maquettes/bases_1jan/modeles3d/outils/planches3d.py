"""Les planches de l'échantillon en modèles 3D (v3_1 à v3_4), faites avec les seuls fichiers que lira le jeu.

    HZ_MC=... python planches3d.py [1 2 3 4]"""
import copy
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene3d import F, ICI, Image, Maillage, caravane, fichiers, image, piece, survivant, tourne  # noqa: E402
import cloture as CL  # noqa: E402
import silhouettes as Z  # noqa: E402
import bases  # noqa: E402
from commun import B, CLAIR, FOND, GRIS, ImageDraw, police  # noqa: E402

M0 = bases.MARGE                                                         # coin du terrain dans le décor ; le sol est à y 1
DEC = (M0 + 11, 1, M0 + 11)                                              # coin de la caravane
_t = {}


def decor(vide=True):
    """Le terrain nu et ses arbres autour : herbe, allée de gravier du portail à la porte."""
    if "t" not in _t:
        v = bases.terrain(0)
        a, b = M0, M0 + bases.COTE
        v.a[2:, a:b, a:b] = 0
        v.boite(a, 0, a, b - 1, 0, b - 1, "grass_block")
        v.boite(M0 + 14, 0, M0 + 17, M0 + 16, 0, b - 1, "gravel")
        for x, z in ((13, 24), (17, 20), (13, 18), (17, 27), (18, 17), (12, 17)):
            v.boite(M0 + x, 0, M0 + z, M0 + x, 0, M0 + z, "coarse_dirt")
        _t["t"] = v
    return _t["t"]


def scene(version=0, ouvert=False, cloture=True, maison=True, **k):
    m = Maillage((-4, -2, -4), (78, 30, 78))
    m.volume(decor())
    if maison:
        caravane(m, DEC, version, **k)
    if cloture:
        tour(m, version, ouvert)
    return m


def tour(m, version=0, ouvert=False):
    for n, x, z, q in CL.tour(ouvert):
        d = np.array((M0 + x + .5, 1, M0 + z + .5)) - tourne(q, np.array((.5, 0, .5)))
        piece(m, "portail_ferme" if version and n == "portail_ouvert" else n, tuple(d), version, q)


def vers(o, c):
    d = np.array(c, float) - np.array(o, float)
    return math.degrees(math.atan2(-d[0], d[2])), -math.degrees(math.asin(d[1] / np.linalg.norm(d)))


def vue(m, o, c, champ, L, H, heure=6000, rep=DEC):
    """oeil et cible dans le repère de la caravane."""
    o, c = np.array(o, float) + rep, np.array(c, float) + rep
    return image(m, tuple(o), *vers(o, c), L, H, champ, heure, nuages=True)


def legende(im, t, sous=""):
    h = 74 if sous else 50
    o = Image.new("RGB", (im.width, im.height + h), (33, 35, 41))
    o.paste(im, (0, 0))
    d = ImageDraw.Draw(o)
    d.text((18, im.height + 25), t, font=police(25), fill=CLAIR, anchor="lm")
    if sous:
        d.text((18, im.height + 54), sous, font=police(19, False), fill=(200, 205, 212), anchor="lm")
    return o


def planche(nom, titre, sous, rangs):
    e = 12
    larg = max(sum(i.width for i in r) + e * (len(r) - 1) for r in rangs) + 2 * e
    im = Image.new("RGB", (larg, 110 + sum(max(i.height for i in r) + e for r in rangs)), FOND)
    d = ImageDraw.Draw(im)
    d.text((24, 38), titre, font=police(40), fill=CLAIR, anchor="lm")
    d.text((24, 82), sous, font=police(23, False), fill=GRIS, anchor="lm")
    y = 110
    for r in rangs:
        x = e
        for i in r:
            im.paste(i, (x, y))
            x += i.width + e
        y += max(i.height for i in r) + e
    q = 92
    while True:
        im.save(ICI / nom, quality=q, optimize=True, progressive=True, subsampling=0)
        if (ICI / nom).stat().st_size < 3_800_000 or q <= 70:
            break
        q -= 4
    print(nom, im.size, "%.1f Mo" % ((ICI / nom).stat().st_size / 1e6))


def p1():
    L, H = 1180, 700
    m = scene(ouvert=True, porte="fermee")
    survivant(m, DEC[0] + 1.3, 1, DEC[2] + 6.6, 30)
    a = vue(m, (-3.4, 3.3, 10.8), (4.5, 1.7, 2.3), 58, L, H)
    m = scene(ouvert=True)
    survivant(m, DEC[0] + 10.6, 1, DEC[2] - 1.6, 120)
    b = vue(m, (13.2, 3.4, -6.2), (4.9, 1.7, 1.8), 56, L, H)
    m = scene(porte="ouverte")
    survivant(m, DEC[0] + 3.0, 2, DEC[2] + 2.1, -75)
    c = vue(m, (8.55, 2.72, 2.75), (1.2, 1.95, 1.55), 74, L, H)
    m = scene()
    survivant(m, DEC[0] + 6.5, 2, DEC[2] + 1.9, 70)
    d = vue(m, (.55, 2.80, 2.55), (8, 1.85, 1.75), 74, L, H)
    e = vue(m, (3.3, 2.0, 7.0), (4.9, 1.65, 4), 62, L, H)
    m = scene()
    f = vue(m, (4.9, 2.70, 2.9), (6.6, 1.95, 0), 66, L, H)
    planche("v3_1_caravane.jpg", "La caravane (maison 1), en modèle 3D", "Plus aucun bloc : de la tôle, du bois, du tissu. Les meubles et le boîtier sont ceux déjà proposés. Images calculées, pas encore prises dans le jeu.",
            [[legende(a, "Devant", "Auvent, marches en parpaings, bouteilles de gaz, antenne, boîtier près de la porte"), legende(b, "Derrière", "Bois de chauffe, roue à plat, réparations de tôle")],
             [legende(c, "Dedans, vers le lit", "2 rangements, 1 étagère, 1 établi, 1 trousse de soins, le plan au mur"), legende(d, "Dedans, vers le coin repas", "Cuisine, réfrigérateur, cœur de clan au fond, radio")],
             [legende(e, "De près, dehors", "Boîtier à fusibles, impacts de balles, table du plan, tonneau d'eau"), legende(f, "De près, dedans", "La cuisine")]])


def p2():
    L, H = 786, 590
    etats = (("ferme", "ferme", "1. Store fermé", "On ne voit rien, et personne ne vous voit"), ("ouvert", "ferme", "2. Store ouvert", "On voit dehors à travers la vitre"), ("ouvert", "ouvert", "3. Fenêtre ouverte", "On peut tirer, et se faire tirer dessus"))
    r1, r2 = [], []
    for s, b, t, sous in etats:
        m = scene(ouvert=True, stores={"f1": s}, battants={"f1": b})
        survivant(m, DEC[0] + 8.0, 1, DEC[2] + 10.5, 170)
        r1.append(legende(vue(m, (6.75, 2.62, 1.75), (7.05, 2.36, 4), 62, L, H), t, sous))
        r2.append(legende(vue(m, (8.9, 1.75, 7.0), (6.9, 2.32, 4), 50, L, H), "Vue de dehors"))
    m = scene(ouvert=True, stores="ouvert", porte="ouverte")
    survivant(m, DEC[0] + 4.5, 2, DEC[2] + 2.6, 0)
    n1 = vue(m, (-2.2, 2.3, 8.6), (5.2, 1.9, 3.5), 52, 1185, 620, 18000)
    n2 = vue(m, (8.55, 2.72, 2.75), (1.2, 1.95, 1.55), 74, 1185, 620, 18000)
    planche("v3_2_fenetre.jpg", "Fenêtres, stores et porte", "La même fenêtre, en trois temps. Il y en a quatre dans la caravane, chacune se règle à part.",
            [r1, r2, [legende(n1, "La nuit, porte ouverte", "La lumière sort par les vitres et par la porte, jamais à travers les murs"), legende(n2, "La nuit, dedans", "Lampes allumées : aucun mur noir, aucune tache de lumière")]])


def p3():
    L, H = 1180, 680
    G = (M0, 1, M0)
    m = scene(ouvert=False)
    survivant(m, M0 + 12.4, 1, M0 + 32.0, 200)
    a = vue(m, (21.5, 2.2, 37.5), (13.6, 1.5, 28.5), 60, L, H, rep=G)
    m = scene(ouvert=True)
    survivant(m, M0 + 15.6, 1, M0 + 30.6, 190)
    b = vue(m, (10.2, 2.0, 36.0), (16.4, 1.6, 28), 60, L, H, rep=G)
    c = vue(m, (24.2, 1.75, 31.9), (21.2, 1.35, 29.5), 62, L, H, rep=G)
    f = vue(m, (15, 2.6, 46), (15, 1.6, 29), 52, L, H, rep=G)
    m = scene(1, ouvert=False)
    survivant(m, M0 + 15.6, 1, M0 + 31.6, 190)
    d = image(m, (M0 + 15, 4.0, M0 + 48.5), *vers((15, 4, 48.5), (15, 2, 29)), L, H, 70, nuages=True)
    planche("v3_3_cloture.jpg", "Le grillage et son portail, en modèle 3D", "3 blocs de grillage, barbelé au-dessus. Quatre panneaux différents, mélangés le long du tour pour que rien ne se répète.",
            [[legende(a, "Portail fermé", "Écriteau, chaîne et cadenas"), legende(b, "Portail ouvert", "Les deux vantaux se rangent vers l'intérieur")],
             [legende(c, "De près", "Poteaux dans la terre, mailles à jour, barbelé, rouille vers le bas"), legende(f, "De face, à une vingtaine de blocs", "Le dessin complet")],
             [legende(d, "La version légère, pour quand on est loin", "6 faces par panneau au lieu de 60 ; montrée ici de bien plus près que dans le jeu, pour juger"), legende(loin_(L, H), "La caravane en version légère, même remarque", "%d faces au lieu de %d" % tuple(compte()))]])


def compte():
    P = fichiers()[1]
    n = lambda nom, v: sum(len(c[v]["p"]) for c in P[nom].values())  # noqa: E731
    return n("corps", 1), n("corps", 0) + n("porte_fermee", 0) + sum(n("f%d_%s" % (i, q), 0) for i in range(1, 5) for q in ("store_ouvert", "battant_ferme"))


def loin_(L, H):
    m = scene(1)
    return vue(m, (-7.5, 4.0, 13.2), (4.3, 1.6, 2.3), 52, L, H)


def p4():
    v = decor()
    sol = v.a.copy()
    sol[2:, 17:] = 0                                                     # les arbres du fond seulement
    sol[2:, 12:, :18] = 0
    sol[2:, 12:, 55:] = 0
    sol[1] = B.ID("grass_block")
    w = copy.copy(v)
    w.a = sol
    ids = {}

    def monde(pose, car=None, larg=2):
        m = Maillage((-4, -2, -4), (67 * larg + 8, 34, 78))
        for i in range(larg):
            m.volume(w, (67 * i, 0, 0))
        for n in Z.GRIS:
            ids[n] = m.image(n, Z.image(n))
        for n, d in pose:
            l = faces(n)
            p = np.array([f.p for f in l]) + np.array(d, float)
            c = np.floor(np.array([f.p.mean(0) + f.normale() * .3 for f in l]) + np.array(d)).astype(int)
            t = np.array([ids[f.tex] for f in l])
            uv, vc = np.array([f.uv for f in l]) / 2, np.array([f.vc for f in l])
            for k in np.unique(t):
                q = t == k
                m.ajouter(p[q], uv[q], vc[q], int(k), c[q])
        if car:
            caravane(m, car)
        return m
    fait = {}

    def faces(n):
        if n not in fait:
            fait[n] = Z.TOUT[n]()
            F.eclairer(fait[n], fait[n])
        return fait[n]
    L, H = 1180, 680
    m = monde([("maison_2", (32, 1, 20)), ("maison_3", (53, 1, 17)), ("garage", (78, 1, 20))], (15, 1, 24))
    for x, z in ((21.5, 33.5), (38.3, 33), (59, 34), (81, 30.5)):
        survivant(m, x, 1, z, 20)
    a = image(m, (48, 8.5, 62), *vers((48, 8.5, 62), (49, 4.3, 20)), 2 * L + 12, 800, 50, nuages=True)
    m = monde([("maison_2", (28, 1, 22))], larg=1)
    survivant(m, 36, 1, 36, 200)
    b = image(m, (22, 5.5, 43), *vers((22, 5.5, 43), (34, 3.2, 27)), L, H, 55, nuages=True)
    m = monde([("maison_3", (26, 1, 20))], larg=1)
    survivant(m, 33, 1, 37, 200)
    c = image(m, (19, 6.5, 47), *vers((19, 6.5, 47), (34, 4.4, 27)), L, H, 58, nuages=True)
    m = monde([("garage", (30, 1, 22))], larg=1)
    survivant(m, 31, 1, 33, 200)
    d = image(m, (41, 4, 41), *vers((41, 4, 41), (33.4, 2.4, 27)), L, H, 45, nuages=True)
    m = monde([("cloture_bois", (12, 1, 28)), ("palissade_tole", (26, 1, 28)), ("mur_beton", (40, 1, 28))], larg=1)
    for x in (16, 30, 44):
        survivant(m, x, 1, 30.5, 200)
    e = image(m, (28, 4.2, 47), *vers((28, 4.2, 47), (32, 2.0, 28)), L, H, 57, nuages=True)
    planche("v3_4_la_suite.jpg", "La suite, en maquette blanche", "Seulement les volumes, pour dire oui ou non aux formes. Les vraies matières viendront ensuite, comme sur la caravane.",
            [[legende(a, "Caravane (faite), maison 2, maison 3, garage", "Les quatre côte à côte, un joueur devant chacune")], [legende(b, "Maison 2 : une vraie petite maison", "Toit en pente lisse, galerie de bois, combles"), legende(c, "Maison 3 : la grande maison", "Deux niveaux, une aile, des lucarnes")],
             [legende(d, "Garage", "Grande porte à sections et porte de service"), legende(e, "Clôture de bois, palissade de tôle, mur de béton", "3, 4 et 4 blocs de haut")]])


if __name__ == "__main__":
    for k in sys.argv[1:] or "1234":
        {"1": p1, "2": p2, "3": p3, "4": p4}[k]()
