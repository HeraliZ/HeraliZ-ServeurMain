"""Les planches des bases en modèles 3D (v4_1 à v4_4), faites avec les seuls fichiers que lira le jeu.

    HZ_MC=... python planches3d.py [1 2 3 4]"""
import copy
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene3d import ICI, Image, Maillage, coin, fichiers, image, piece, pose, survivant, tour  # noqa: E402
import cloture as CL  # noqa: E402
import bases  # noqa: E402
from commun import B, CLAIR, FOND, GRIS, ImageDraw, police  # noqa: E402

M0 = bases.MARGE                                                         # coin du terrain dans le décor ; le sol est à y 1
TERRAIN = (M0, 1, M0)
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


def scene(version=0, ouvert=False, **k):
    m = Maillage((-4, -2, -4), (78, 30, 78))
    m.volume(decor())
    pose(m, "caravane", DEC, version, **k)
    tour(m, "grillage", TERRAIN, version, ouvert)
    return m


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
    m = scene(ouvert=True, portes="fermee")
    survivant(m, DEC[0] + 1.3, 1, DEC[2] + 6.6, 30)
    a = vue(m, (-3.4, 3.3, 10.8), (4.5, 1.7, 2.3), 58, L, H)
    m = scene(ouvert=True)
    survivant(m, DEC[0] + 10.6, 1, DEC[2] - 1.6, 120)
    b = vue(m, (13.2, 3.4, -6.2), (4.9, 1.7, 1.8), 56, L, H)
    m = scene(portes="ouverte")
    survivant(m, DEC[0] + 3.0, 2, DEC[2] + 2.1, -75)
    c = vue(m, (8.55, 2.72, 2.75), (1.2, 1.95, 1.55), 74, L, H)
    m = scene()
    survivant(m, DEC[0] + 6.5, 2, DEC[2] + 1.9, 70)
    d = vue(m, (.55, 2.80, 2.55), (8, 1.85, 1.75), 74, L, H)
    e = vue(m, (1.6, 2.1, 7.6), (4.4, 1.75, 4), 62, L, H)
    m = scene()
    f = vue(m, (4.9, 2.70, 2.9), (6.6, 1.95, 0), 66, L, H)
    planche("v4_1_caravane.jpg", "La caravane, retouchée", "Bouts arrondis, bois des murs plus brun et taché, vieux lino gris-vert à la place du damier, un peu de désordre de survivant.",
            [[legende(a, "Devant", "Coins arrondis, auvent, marches en parpaings, boîtier près de la porte"), legende(b, "Derrière", "Bois de chauffe, roue à plat, réparations")],
             [legende(c, "Dedans, vers le lit", "Lino usé, plancher visible dans les trous, papiers par terre"), legende(d, "Dedans, vers le coin repas", "Établi, plan de la base au mur, cuisine")],
             [legende(e, "De près, dehors", "Boîtier à fusibles, porte, tôle réparée"), legende(f, "De près, dedans", "La cuisine, les murs tachés")]])


MAISON = (M0 + 9, 1, M0 + 4)


def scene2(stores="ouvert", portes="fermee", ouvert=True, clot="grillage", coupe=99, version=0):
    m = Maillage((-4, -2, -4), (78, 30, 78))
    m.volume(decor())
    pose(m, "maison_2", MAISON, version, stores=stores, portes=portes, coupe=coupe)
    tour(m, clot, TERRAIN, version, ouvert)
    return m


def noms_du_plan(im, oeil, champ, l):
    """Écrit les pièces sur le plan vu de dessus : (texte, x, z) du modèle."""
    d = ImageDraw.Draw(im)
    f = im.height / 2 / math.tan(math.radians(champ) / 2)
    for t, x, z in l:
        k = f / (oeil[1] - 1.2)
        px, py = im.width / 2 + (x - oeil[0]) * k, im.height / 2 + (z - oeil[2]) * k
        p = police(24)
        w = d.textlength(t, font=p) / 2 + 12
        d.rounded_rectangle((px - w, py - 19, px + w, py + 19), 8, fill=(24, 26, 31))
        d.text((px, py), t, font=p, fill=CLAIR, anchor="mm")
    return im


def p2():
    L, H = 1180, 680
    l, h = 786, 560
    m = scene2()
    survivant(m, MAISON[0] + 4.1, 1, MAISON[2] + 13.4, 30)
    a = vue(m, (-1.5, 4.0, 20), (6.6, 2.9, 7), 60, L, H, rep=MAISON)
    m = scene2()
    survivant(m, MAISON[0] + 9.5, 1, MAISON[2] - 1.9, 120)
    b = vue(m, (17.2, 4.2, -3.5), (6.3, 3.3, 5.5), 78, L, H, rep=MAISON)
    m = scene2()
    survivant(m, MAISON[0] + 8.3, 2, MAISON[2] + 9.9, 20)
    g = vue(m, (3.9, 2.9, 14.6), (6.9, 2.35, 8), 64, L, H, rep=MAISON)
    m = scene2(portes="ouverte")
    n = vue(m, (-1.2, 3.2, 17.2), (6.3, 2.6, 7.5), 60, L, H, 18000, rep=MAISON)
    m = scene2()
    V = lambda o, c, ch=78: vue(m, o, c, ch, l, h, rep=MAISON)  # noqa: E731
    r1 = V((7.45, 2.62, 8.4), (1.3, 1.75, 5.1))
    r2 = V((3.7, 2.62, 7.4), (1.8, 2.0, 4), 74)
    r3 = V((4.4, 2.62, 3.6), (.9, 1.7, 1.0), 82)
    r4 = V((5.25, 2.62, 3.75), (7, 1.9, .5), 80)
    r5 = V((8.5, 2.62, 8.6), (11.5, 1.8, 4.3), 84)
    r6 = V((9.1, 2.62, 3.8), (11, 1.8, 0), 84)
    m = scene2(coupe=3.6)
    o = (6.5, 16.5, 5.3)
    q = image(m, (MAISON[0] + o[0], MAISON[1] + o[1], MAISON[2] + o[2]), 180, 90, 2 * L + 12, 1150, 52)
    q = noms_du_plan(q, o, 52, (("Cuisine", 2.6, 5.35), ("Séjour", 3.3, 7.05), ("Chambre", 2.9, 3.2), ("Salle de bains", 6.5, 1.95), ("Réserve", 10.2, 2.2), ("Atelier", 10.4, 6.6), ("Galerie", 6.5, 10.1), ("Entrée", 6.5, 8.2)))
    planche("v4_2_maison.jpg", "La maison 2, en modèle 3D", "Une vraie petite maison de plain-pied : 7 rangements, 2 étagères, 2 établis, 1 trousse de soins, le cœur de clan. Images calculées, pas encore prises dans le jeu.",
            [[legende(a, "Devant", "Galerie de bois, boîtier à fusibles à gauche de la porte, trois alarmes"), legende(b, "Derrière", "Bois de chauffe sous sa tôle, réparations, cheminée de pierre")],
             [legende(g, "L'entrée", "Table du plan, sacs de sable, volets"), legende(n, "La nuit, porte ouverte", "La lumière sort par les fenêtres et la porte")],
             [legende(r1, "Le séjour", "Canapé, table, cœur de clan dans le coin"), legende(r2, "La cuisine", "Évier, cuisinière, placards, hotte"), legende(r3, "La chambre", "Grand lit, commode, deux rangements")],
             [legende(r4, "La salle de bains", "Baignoire, lavabo, toilettes, trousse de soins"), legende(r5, "L'atelier", "Deux établis, vue vers la réserve"), legende(r6, "La réserve", "Deux étagères, quatre rangements")],
             [legende(q, "Vue de dessus, toit enlevé", "On entre par la galerie, au milieu. Tous les passages font au moins un bloc, rien ne gêne une porte.")]])


def p3():
    L, H = 1180, 680
    G = (M0 + 2, 1, M0 + 16)

    def sc(portes, **k):
        m = Maillage((-4, -2, -4), (78, 30, 78))
        m.volume(decor())
        pose(m, "garage", G, portes=portes, **k)
        return m
    m = sc("fermee")
    survivant(m, G[0] + 8.6, 1, G[2] + 10.2, 30)
    a = vue(m, (-1.8, 2.6, 17.5), (4.1, 2.35, 6), 58, L, H, rep=G)
    m = sc({"grande_porte": "ouverte"})
    survivant(m, G[0] + 7.9, 1, G[2] + 10.2, 40)
    b = vue(m, (1.0, 2.1, 16.8), (3.7, 1.9, 6), 55, L, H, rep=G)
    m = sc("fermee")
    survivant(m, G[0] + 9.3, 1, G[2] + 3.2, 100)
    c = vue(m, (14.0, 3.8, -4.5), (4.0, 2.2, 4), 54, L, H, rep=G)
    m = sc("fermee", sans=("v1",))
    survivant(m, G[0] + 4.6, 1, G[2] + 3.0, -160)
    d = vue(m, (3.9, 1.72, 7.6), (3.2, 1.55, 0), 80, L, H, rep=G)
    m = sc({"grande_porte": "ouverte"})
    e = vue(m, (6.4, 1.9, .9), (2.2, 1.2, 8), 80, L, H, rep=G)
    m = Maillage((-4, -2, -4), (78, 30, 78))
    m.volume(decor())
    pose(m, "maison_2", MAISON)
    pose(m, "garage", (M0 + 2, 1, M0 + 24), q=3, portes={"grande_porte": "ouverte"})
    tour(m, "bois", TERRAIN, ouvert=True)
    survivant(m, M0 + 16, 1, M0 + 24, 20)
    f = image(m, (M0 + 31, 15, M0 + 47), *vers((31, 15, 47), (13.5, 1.5, 15.5)), 2 * L + 12, 1000, 52, nuages=True)
    planche("v4_3_garage.jpg", "Le garage, en modèle 3D", "Une voiture, 2 rangements, 1 étagère. Grande porte de 5 blocs sur 3, qui se range sous le plafond, et une porte de service sur le côté.",
            [[legende(a, "Porte fermée", "Bois goudronné, toit de tôle grise, boîtier et alarme en façade"), legende(b, "Porte ouverte", "La voiture entre tout droit")],
             [legende(c, "Derrière", "Porte de service, fenêtre, tôles rangées contre le mur"), legende(d, "Dedans, sans la voiture", "Roues au mur, palan, caisses")],
             [legende(e, "Dedans, vers la sortie", "La porte est à plat sous le plafond, sans gêner"), legende(vue_loin(L, H), "Le garage et la maison 2 vus de loin", "Version légère : 79 et 194 faces")],
             [legende(f, "Sur le terrain", "Maison 2, garage tourné vers l'allée, clôture de bois. Le garage tient dans l'emplacement déjà prévu à gauche.")]])


def vue_loin(L, H):
    m = Maillage((-4, -2, -4), (78, 30, 78))
    m.volume(decor())
    pose(m, "maison_2", MAISON, 1)
    pose(m, "garage", (M0 + 2, 1, M0 + 24), 1, q=3)
    tour(m, "bois", TERRAIN, 1)
    return image(m, (M0 + 27.5, 5.5, M0 + 50), *vers((27.5, 5.5, 50), (14.5, 2.6, 22)), L, H, 50, nuages=True)


def section(m, s, x, z, ouvert=False):
    """Douze blocs de clôture vus de dehors (au sud), portail au milieu."""
    pan, coin_, f, o = CL.noms(s)
    for n, i in ((pan + "b", 12), (o if ouvert else f, 8), (pan + "c", 4)):
        piece(m, n, coin((x + i, 1, z), 2), 0, 2)
    for i in (0, 12):
        piece(m, coin_, coin((x + i, 1, z), 2), 0, 2)


def p4():
    sortes = (("bois", "1. Bois"), ("grillage", "2. Grillage"), ("tole", "3. Tôle"), ("beton", "4. Béton"))
    v = decor()
    sol = v.a.copy()
    sol[2:, 14:] = 0                                                     # les arbres du fond seulement
    sol[1] = B.ID("grass_block")
    w = copy.copy(v)
    w.a = sol
    m = Maillage((-4, -2, -4), (138, 34, 78))
    for i in range(2):
        m.volume(w, (67 * i, 0, 0))
    for i, (s, _) in enumerate(sortes):
        section(m, s, 32 + 16 * i, 26, ouvert=False)
        survivant(m, 32 + 16 * i + 4.4, 1, 28.2, 20)
    o, c = (62.5, 3.4, 59), (62.5, 3.4, 26)
    a = image(m, o, *vers(o, c), 2372, 420, 19.3, nuages=True)
    d = ImageDraw.Draw(a)
    for i, (_, t) in enumerate(sortes):
        x = 1186 + (32 + 16 * i + 6.5 - 62.5) * 420 / 2 / math.tan(math.radians(9.65)) / 33
        q = d.textlength(t, font=police(30)) / 2 + 16
        d.rounded_rectangle((x - q, 20, x + q, 68), 8, fill=(24, 26, 31))
        d.text((x, 44), t, font=police(30), fill=CLAIR, anchor="mm")
    L, H = 1180, 640
    G, rangs = (M0, 1, M0), []
    dit = {"bois": ("Planches de récupération, poteaux et traverses du côté de la base", "3 blocs de haut"), "grillage": ("Une seule épaisseur de mailles, deux fils de barbelé", "3 blocs et le barbelé"),
           "tole": ("Grandes tôles de dos et de face, poteaux et jambes d'acier", "4 blocs de haut"), "beton": ("Blocs de béton à large pied, portail blindé", "4 blocs et le barbelé")}
    nf = lambda n: sum(len(c[0]["p"]) for c in fichiers()[1][n].values())  # noqa: E731
    for s, t in sortes:
        m = Maillage((-4, -2, -4), (78, 30, 78))
        m.volume(decor())
        tour(m, s, TERRAIN, 0, False)
        survivant(m, M0 + 12.2, 1, M0 + 31.6, 200)
        b = vue(m, (21.0, 1.9, 36.2), (14.2, 1.95, 28.5), 62, L, H, rep=G)
        m = Maillage((-4, -2, -4), (78, 30, 78))
        m.volume(decor())
        tour(m, s, TERRAIN, 0, True)
        survivant(m, M0 + 15.3, 1, M0 + 27.0, 60)
        e = vue(m, (21.5, 1.75, 22.5), (15.2, 1.75, 29.5), 66, L, H, rep=G)
        p = CL.noms(s)[0]
        rangs.append([legende(b, t + ", dehors, portail fermé", dit[s][0]), legende(e, t + ", dedans, portail ouvert", "%s ; %d à %d faces par panneau" % (dit[s][1], min(nf(p + v) for v in "abcd"), max(nf(p + v) for v in "abcd")))])
    planche("v4_4_clotures.jpg", "Les quatre clôtures et leurs portails", "Le même passage de 4 blocs partout, assez large pour une voiture. Les deux vantaux se rangent vers l'intérieur.",
            [[legende(a, "Côte à côte, à la même échelle", "Un joueur devant chacune")]] + rangs)


if __name__ == "__main__":
    for k in sys.argv[1:] or "1234":
        {"1": p1, "2": p2, "3": p3, "4": p4}[k]()
