"""Vertigny, le réseau d'en haut : arbres géants tombés d'un immeuble à l'autre, figuier de rue et ses branches, ponts de racines, passerelles de survivants, câbles, grue couchée en travers de la rivière.

Chaque liaison est une pose à part (villes/vertigny.py) : {"y": …, "chevauche": 1, "a": [x, y, z], "b": [x, y, z], …}, points dans le repère du volume ; y = hauteur où l'on marche.
L'air du passage perce les murs des immeubles ; note « sol » = « air » : le terrain et ses arbres ne changent pas. Aucun cube de feuilles : branches nues, mousse, lianes."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from diagonales import croix, poutre  # noqa: E402


def bouts(v, *pts):
    """Les bouts d'une liaison sont ses entrées (le contrôle de circulation part de là)."""
    for i, (x, y, z) in enumerate(pts):
        v.entree(int(x), int(z), "south", int(y), principale=i == 0)
    v.notes["sol"] = "air"


def planque(v, o):
    for x, y, z, n, face in o.get("butin", ()):
        v.vide(x, y, z, x, y + 1, z)
        v.conteneur(x, y, z, n, face)


# ------------------------------------------------------------------------------------------------ arbres tombés
def _tronc(nom, taille, note, defaut):
    @batiment(nom, "ruine", taille, niveau=3, zones=ZONE, unique=True, note=note)
    def f(v, alea, o):
        o = {**defaut, **o}
        a, b, d = o["a"], o["b"], int(o.get("d", 3))
        modele = len(A3.FICHES.get("geant", ())) > 6
        k = arbre_couche(v, (a[0], a[1] - 1 - d * 0.3, a[2]), (b[0], b[1] - 1 - d * 0.3, b[2]), d, o.get("essence", "chene"), cime=o.get("cime", 0.72), racines=not modele, feuillage=o.get("branches", 1.0),
                         percer=True, mousse=0.45, degager=3, lianes=0.06, houppier=False)
        reprises(v, k, abs(b[0] - a[0]) >= abs(b[2] - a[2]), o.get("abri", 2))
        if modele:
            motte(v, k, a, b, d)
            montee(v, k, d, abs(b[0] - a[0]) >= abs(b[2] - a[2]), o.get("cote", 1), o.get("sol"), o.get("pied", 6))
        rejets(v, k, o.get("rejets", 2))
        for x, y, z, e in o.get("appuis", ()):                       # marches de fortune pour monter sur le tronc
            v.pose(x, y, z, e)
        planque(v, o)
        miettes(v)
        bouts(v, k[2], k[-3])
    return f


def reprises(v, ligne, lo, abri=2):
    """Là où la cime s'est brisée : arbustes et jeunes arbres modelés qui ont pris sur les deux flancs du tronc et débordent dans le vide. abri : derniers blocs, déjà dans l'immeuble."""
    a, cote, i = v.alea, 1, int(len(ligne) * 0.52)
    while i < len(ligne) - abri:
        x, y, z = ligne[i]
        f = ("south" if cote > 0 else "north") if lo else ("east" if cote > 0 else "west")
        dx, dz = VEC[f]
        e = ("arbuste_penche", "arbuste_penche", "jeune_tordu", "arbuste")[int(a.integers(4))]
        p = (x + dx, y, z + dz)
        if e in A3.FICHES and v.dedans(*p) and genre(v.lire(p[0], y - 1, p[2])) == "plein":
            if v.lire(*p) > 1 and v.nom_de(*p).endswith("moss_carpet"):
                v.pose(*p, "air")
            A3.arbre(v, *p, e, int(a.integers(len(A3.FICHES[e]))), ("north", "east", "south", "west").index(f))
        cote = -cote
        i += 2 + int(a.integers(2))


def motte(v, ligne, a, b, d):
    """Motte de racines arrachées (pièce modelée « geant » 7 de _arbres3d) au bout du tronc, tournée vers l'extérieur."""
    lo = abs(b[0] - a[0]) >= abs(b[2] - a[2])
    f = ("east" if a[0] > b[0] else "west") if lo else ("south" if a[2] > b[2] else "north")
    x, y, z = ligne[0]
    dx, dz = VEC[f]
    y0 = int(round(y - 1 - (d - 1) / 2 - 2))
    for i, j, k, e in A3.blocs("geant", 6, ("north", "east", "south", "west").index(f)):
        p = (x + dx + i, y0 + j, z + dz + k)
        if v.dedans(*p) and "_wood" not in v.nom_de(*p):
            v.pose(*p, e)


def montee(v, ligne, d, lo, cote=1, sol=None, pied=6):
    """La terre soulevée contre le tronc, près de la motte : un tertre d'herbe en pente douce, d'où l'on monte dessus. sol : hauteur où l'on marche au pied (toit plat) ; None : la ville lève
    elle-même le terrain à cet endroit (note « tertre »)."""
    larg = max(2, d)
    x, y, z = ligne[pied]
    w = larg - larg // 2 + 1 if cote > 0 else -(larg // 2) - 2       # milieu du tertre, à deux cases du tronc
    c = (x, z + w) if lo else (x + w, z)
    v.notes["tertre"] = [c[0], y, c[1]]
    for i in range(-1, 2):                                           # au sommet, la place de se tenir debout
        for j in range(-1, 2):
            for q in range(y, y + 3):
                if v.dedans(c[0] + i, q, c[1] + j) and v.lire(c[0] + i, q, c[1] + j) < 2:
                    v.pose(c[0] + i, q, c[1] + j, "air")
    if sol is None:
        return
    for i in range(-7, 8):
        for j in range(-7, 8):
            p = (c[0] + i, c[1] + j)
            s = y - 0.4 - 0.62 * max(0.0, math.hypot(i, j) - 1.4) - 0.25 * float(v.alea.random())
            for q in range(sol, int(math.floor(s)) + 1):
                n = min(8, int(round((s - q) * 8)))
                if n > 0 and v.dedans(p[0], q, p[1]) and v.lire(p[0], q, p[1]) < 2:
                    v.pose(p[0], q, p[1], ("grass_block" if s - q < 2 else "dirt") if n >= 8 else "d:couche_herbe[niveau=%d]" % n)


def miettes(v, mini=5):
    """Bouts de racine ou de branche détachés du tronc : enlevés."""
    from scipy import ndimage as nd
    lab, n = nd.label(v.a > 1, np.ones((3, 3, 3), int))
    t = np.bincount(lab.ravel())
    for i in range(1, n + 1):
        if t[i] < mini:
            m = lab == i
            if any("_wood" in B.NOMS[int(k)] or "dirt" in B.NOMS[int(k)] or "wall" in B.NOMS[int(k)] for k in np.unique(v.a[m])):
                v.a[m] = 0


def rejets(v, ligne, n):
    """Vingt ans après : fougères sur le dos du tronc, et de jeunes chênes qui ont pris racine sur le côté du passage."""
    a = v.alea
    for i in range(3, len(ligne) - 3):
        x, y, z = ligne[i]
        if a.random() < 0.10:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y, z + dz)
                if v.dedans(*q) and genre(v.lire(*q)) == "vide" and genre(v.lire(q[0], y - 1, q[2])) == "plein" and v.lire(x - dx, y, z - dz) < 2 and a.random() < 0.6:
                    v.pose(*q, "fern")
                    break


_tronc("vertigny_tronc_riviere", (92, 44, 40), "géant tombé en travers de la rivière : de la place au troisième étage de la banque", {"a": [82, 6, 20], "b": [24, 21, 18], "d": 4})
_tronc("vertigny_tronc_toit", (66, 36, 36), "arbre du toit de l'hôpital, couché jusque dans la tour en chantier", {"a": [10, 14, 18], "b": [52, 11, 18], "d": 3})
_tronc("vertigny_tronc_ile", (34, 30, 66), "arbre couché au-dessus de la rue inondée : de l'île à la place", {"a": [17, 7, 10], "b": [16, 8, 52], "d": 4})


_tronc("vertigny_tronc_tilleuls", (74, 36, 36), "vieux chêne tombé en travers de la rue des Tilleuls : il a emporté le coin de l'immeuble de brique et sa cime est entrée à la banque", {"a": [12, 12, 13], "b": [61, 19, 23], "d": 4})


# ------------------------------------------------------------------------------------------------ passerelles de survivants
def _passerelle(nom, taille, note, defaut):
    @batiment(nom, "ruine", taille, niveau=3, zones=ZONE, unique=True, note=note)
    def f(v, alea, o):
        o = {**defaut, **o}
        a, b = o["a"], o["b"]
        c = corde_raide(v, tuple(a), tuple(b), o.get("fleche", 1.2), o.get("planches", "spruce_slab"), True, o.get("trous", 0.08))
        lo = abs(b[0] - a[0]) >= abs(b[2] - a[2])
        for q, s in ((a, 1), (b, -1)):                               # têtes : deux poteaux, câbles noués ; le mur est ouvert derrière
            dx, dz = ((1 if b[0] > a[0] else -1) * s, 0) if lo else (0, (1 if b[2] > a[2] else -1) * s)
            for i in range(1, o.get("dedans", 3) + 1):
                for w in (0, 1):
                    x, z = (q[0] - dx * i, q[2] + w) if lo else (q[0] + w, q[2] - dz * i)
                    for k in range(3):
                        if v.dedans(x, q[1] + k, z):
                            v.pose(x, q[1] + k, z, "air")
            for w in (-1, 2):
                x, z = (q[0], q[2] + w) if lo else (q[0] + w, q[2])
                for k in range(-1, 2):
                    if v.dedans(x, q[1] + k, z):
                        v.pose(x, q[1] + k, z, "spruce_log")
        for x, y, z, t in c:                                         # la mousse pend au ras des planches : jamais sous une demi-planche haute
            if t == "bottom" and v.dedans(x, y - 1, z) and v.lire(x, y - 1, z) == 0 and alea.random() < 0.28:
                v.pose(x, y - 1, z, "d:mousse_pendante")
        planque(v, o)
        bouts(v, a, b)
    return f


NS = {"a": [5, 9, 5], "b": [5, 9, 20]}
_passerelle("vertigny_passerelle_1", (12, 18, 34), "planches et câbles entre l'échafaudage du chantier et l'immeuble art déco", NS)
_passerelle("vertigny_passerelle_2", (12, 18, 36), "planches et câbles entre le toit de la banque et la tour de verre", NS)
_passerelle("vertigny_passerelle_3", (52, 18, 12), "long câble avec planches entre la tour de verre et le toit du parking", {"a": [8, 9, 5], "b": [42, 9, 5]})
_passerelle("vertigny_passerelle_4", (12, 20, 32), "passerelle entre le Grand Hôtel et la voie express", NS)
_passerelle("vertigny_passerelle_5", (34, 20, 12), "planches entre le centre administratif et le toit du grand magasin", {"a": [8, 9, 5], "b": [24, 9, 5]})
_passerelle("vertigny_passerelle_6", (12, 16, 28), "planches entre la voie express et la tour coupée", NS)
_passerelle("vertigny_passerelle_7", (12, 16, 28), "planches entre la voie express et la résidence à balcons", NS)
_passerelle("vertigny_passerelle_8", (12, 16, 28), "planches entre la voie express et la tour en chantier", NS)


_passerelle("vertigny_passerelle_9", (90, 26, 12), "long câble avec planches au-dessus de la rivière, de la tour de verre au centre administratif", {"a": [9, 14, 5], "b": [80, 9, 5], "fleche": 4.0})
_passerelle("vertigny_passerelle_10", (12, 24, 58), "planches et câbles au-dessus de l'avenue, du toit du parking à celui du cinéma", {"a": [5, 14, 9], "b": [5, 8, 48], "fleche": 2.0})
_passerelle("vertigny_passerelle_11", (28, 16, 12), "planches entre le toit du cinéma et celui de la bibliothèque", {"a": [9, 8, 5], "b": [18, 7, 5], "fleche": 0.4})


# ------------------------------------------------------------------------------------------------ pont de racines
@batiment("vertigny_pont_racines", "ruine", (20, 24, 44), niveau=3, zones=ZONE, unique=True, note="racines et lianes épaisses tressées d'un balcon à l'autre au-dessus de la rue du Pont : on y marche comme sur un hamac de bois")
def vertigny_pont_racines(v, alea, o):
    a, b = o.get("a", [9, 16, 6]), o.get("b", [9, 10, 34])
    n = b[2] - a[2]
    prec = None
    for i in range(-4, n + 5):
        t = max(0.0, min(1.0, i / n))
        y = int(round(a[1] - 1 + (b[1] - a[1]) * t - 2.2 * 4 * t * (1 - t)))
        if prec is not None:
            y = max(prec - 1, min(prec + 1, y))
        prec = y
        z, c = a[2] + i, a[0] + (b[0] - a[0]) * t + 0.9 * math.sin(i * 0.28)
        x0 = int(math.floor(c - 1))
        for x in range(x0, x0 + 3):
            v.pose(x, y, z, avec("mangrove_wood" if (i // 3 + x) % 3 else "acacia_wood", axis="z"))
            for k in (1, 2, 3):
                v.pose(x, y + k, z, "air")
        for x, k in ((x0 - 1, 1), (x0 + 3, 1)):                      # deux grosses lianes à hauteur de main, tressées de brins
            v.pose(x, y + k, z, "andesite_wall" if i % 5 else avec("acacia_wood", axis="y"))
        if i % 5 == 0:
            for x in (x0 - 1, x0 + 3):
                v.pose(x, y, z, avec("acacia_wood", axis="y"))
        for x in range(x0 - 1, x0 + 4):
            if alea.random() < 0.28 and v.dedans(x, y - 1, z) and v.lire(x, y - 1, z) == 0:
                v.pose(x, y - 1, z, "d:mousse_pendante" if alea.random() < 0.7 else "andesite_wall")
        if alea.random() < 0.2:
            v.pose(x0 + int(alea.integers(3)), y + 1, z, "moss_carpet")
    for s, q in ((-1, a), (1, b)):                                   # les racines s'agrippent au mur en éventail
        for k in range(7):
            x, y, z = q[0] + int(alea.integers(-5, 6)), q[1] + int(alea.integers(-6, 5)), q[2] + s * -1
            for d in range(int(alea.integers(2, 5))):
                if v.dedans(x, y - d, z) and v.lire(x, y - d, z) == 0:
                    v.pose(x, y - d, z, "andesite_wall")
    bouts(v, a, b)


# ------------------------------------------------------------------------------------------------ grue couchée
@batiment("vertigny_grue_couchee", "ruine", (96, 40, 22), niveau=4, zones=ZONE, unique=True,
          note="grue à tour couchée au-dessus de la rivière : du dixième étage du chantier à la tour coupée ; pliée deux fois, on marche dans son treillis, coffre d'outillage au milieu")
def vertigny_grue_couchee(v, alea, o):
    a, b = o.get("a", [10, 26, 11]), o.get("b", [80, 16, 11])
    n, chute, z = b[0] - a[0], a[1] - b[1], a[2]
    p1 = (n - 2 * chute) // 2                                        # à plat, puis pliée (un bloc pour deux), puis à plat
    p2 = p1 + 2 * chute

    def sol(i):
        """(case du plancher, dessus en demi-blocs) au rang i"""
        h2 = 2 * a[1] - max(0, min(2 * chute, i - p1))
        return h2
    cadres = [i for i in range(-5, n + 7) if i % 4 == 0]
    for i in range(-5, n + 7):
        x, h2 = a[0] + i, sol(i)
        demi = h2 % 2
        y = h2 // 2 if demi else h2 // 2 - 1                         # case qui porte la tôle
        for w in (-1, 0, 1):
            v.pose(x, y, z + w, "d:tole_larmee_dalle[type=%s]" % ("bottom" if demi else "top"))
            for k in range(1, 4):
                v.pose(x, y + k, z + w, "air")
    plat1, plat2 = (-5, p1), (p2, n + 7)
    for w in (-2, 2):                                                # quatre membrures lisses, montants tous les quatre blocs, croix entre les deux
        for (i0, i1), y in ((plat1, a[1] - 1), (plat2, b[1] - 1)):
            poutre(v, a[0] + i0, y, z + w, "east", "plate", i1 - i0, "jaune"); poutre(v, a[0] + i0, y + 4, z + w, "east", "plate", i1 - i0, "jaune")
        for dy in (0, 4):
            poutre(v, a[0] + p2 - 1, b[1] - 1 + dy, z + w, "west", "1x2", 2 * chute, "jaune")
        for i in cadres:
            y = (sol(i) + 1) // 2 - 1
            for k in range(1, 4):
                v.pose(a[0] + i, y + k, z + w, "d:poutre_pente_jaune[bout=non,facing=east,pente=droite]")
            if (i + 4 <= p1 or i >= p2) and i + 4 < n + 7 and alea.random() < 0.8:
                croix(v, a[0] + i + 1, y + 1, z + w, "east", 3, "jaune")
    for i in cadres:                                                 # traverses en haut
        y = (sol(i) + 1) // 2 + 3
        for w in (-1, 0, 1):
            v.pose(a[0] + i, y, z + w, "d:poutre_pente_jaune[bout=non,facing=south,pente=plate]")
    for i in range(-4, n + 6):                                       # mousse et lianes sous le treillis, herbe dans la tôle
        x, h2 = a[0] + i, sol(i)
        y = h2 // 2 if h2 % 2 else h2 // 2 - 1
        for w in (-2, 2):                                            # elle s'accroche aux membrures
            if alea.random() < 0.24:
                for d in range(1, int(alea.integers(2, 5))):
                    if not v.dedans(x, y - d, z + w) or v.lire(x, y - d, z + w) != 0:
                        break
                    v.pose(x, y - d, z + w, "d:mousse_pendante")
        if h2 % 2 == 0 and alea.random() < 0.10:
            v.pose(x, y + 1, z + (1 if alea.random() < 0.5 else -1), "moss_carpet")
    for i, (nom, dx) in enumerate((("t4_caisse_genie", -6), ("t3_caisse_securite_civile", 5))):
        x, y = a[0] + (p1 if i == 0 else p2) + dx, (a if i == 0 else b)[1]
        v.vide(x, y, z - 1, x, y, z - 1)
        v.conteneur(x, y, z - 1, nom, "south")
    bouts(v, tuple(a), tuple(b))


# ------------------------------------------------------------------------------------------------ figuier de rue
@batiment("vertigny_figuier", "ruine", (56, 76, 60), niveau=3, zones=ZONE, unique=True,
          note="figuier géant de la rue du Pont : tronc à contreforts sur le trottoir, une branche dans l'immeuble art déco, une autre posée au cinquième étage de la banque")
def vertigny_figuier(v, alea, o):
    x, z = o.get("pied", [22, 26])
    y0 = o.get("sol", 3)                                             # dernier bloc plein du trottoir
    A1, A2 = o.get("nord", [22, 34, 14]), o.get("sud", [24, 32, 50])     # bouts des deux branches : [x, y où l'on marche, z]
    figuier(v, x, y0 + 1, z, 4, o.get("quarts", 1))
    A = Arbre(v, "figuier", False)                                   # la grosse branche passe à l'est du tronc, d'un immeuble à l'autre ; deux fourches la portent
    A.E = dict(A.E, bois=GRIS, mousse="mangrove_wood")
    ym = (A1[1] + A2[1]) / 2 - 2
    for dz in (-3, 3):
        A.segment((x + .5, ym - 7, z + .5), (A1[0] + .5, ym - 0.6, z + .5 + dz), 1.5, 1.2, mousse=0.4)
    A.poser()
    arbre_couche(v, (A1[0], A1[1] - 1.9, A1[2]), (A2[0], A2[1] - 1.9, A2[2]), 3, "gris", cime=0.93, racines=False, feuillage=0.2, percer=True, marches=None, mousse=0.5, lianes=0.12, bouts=False)
    for k in range(5, abs(A2[2] - z) - 5, 4):                        # racines aériennes : elles descendent de la branche sud et cherchent le sol
        a, c = A1[0] - 1 + int(alea.integers(0, 3)), z + k
        hh = next((h for h in range(A2[1] + 2, y0, -1) if "_wood" in v.nom_de(a, h, c) or GRIS in v.nom_de(a, h, c)), None)
        if hh:
            for h in range(hh - 1, y0 + int(alea.integers(5, 16)), -1):
                if v.lire(a, h, c) in (0, 1) or genre(v.lire(a, h, c)) == "plante":
                    v.pose(a, h, c, "andesite_wall")
    # une racine aérienne épaisse, contre la branche, couverte de lianes : on grimpe de la rue jusqu'en haut
    c = z + 7
    yb = next(h for h in range(max(A1[1], A2[1]) + 3, y0, -1) if v.lire(A1[0], h, c) > 1 and genre(v.lire(A1[0], h, c)) == "plein") + 1
    e = next(a for a in range(A1[0], A1[0] + 6) if all(v.lire(a, h, c) < 2 or genre(v.lire(a, h, c)) == "plante" for h in range(yb - 4, yb + 2)))
    for h in range(y0 + 1, yb + 1):
        v.pose(e + 1, h, c, avec(GRIS, axis="y")); v.pose(e, h, c, "vine[east=true]")
    v.pose(e, yb + 1, c, "air")
    bouts(v, (e, y0 + 1, c), (A2[0], A2[1], A2[2] - 2), (A1[0], A1[1], A1[2] + 2))
