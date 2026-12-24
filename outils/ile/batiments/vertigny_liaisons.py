"""Vertigny, le réseau d'en haut : arbres géants tombés d'un immeuble à l'autre, figuier de rue et ses branches, ponts de racines, passerelles de survivants, câbles, grue couchée en travers de la rivière.

Chaque liaison est une pose à part (villes/vertigny.py) : {"y": …, "chevauche": 1, "a": [x, y, z], "b": [x, y, z], …}, points dans le repère du volume ; y = hauteur où l'on marche.
L'air du passage perce les murs des immeubles ; note « sol » = « air » : le terrain et ses arbres ne changent pas. Aucun cube de feuilles : branches nues, mousse, lianes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_ruines import JAUNE  # noqa: E402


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
        k = arbre_couche(v, (a[0], a[1] - 1 - d * 0.3, a[2]), (b[0], b[1] - 1 - d * 0.3, b[2]), d, o.get("essence", "chene"), cime=o.get("cime", 0.72), racines=o.get("racines", 1), feuillage=o.get("branches", 1.0),
                         percer=True, mousse=0.45, degager=3, lianes=0.06)
        rejets(v, k, o.get("rejets", 2))
        planque(v, o)
        bouts(v, k[2], k[-3])
    return f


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
_tronc("vertigny_tronc_ile", (34, 26, 66), "arbre couché au-dessus de la rue inondée : de l'île à la place", {"a": [17, 7, 10], "b": [16, 8, 52], "d": 4})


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
        for x, y, z, _ in c:
            if v.dedans(x, y - 1, z) and v.lire(x, y - 1, z) == 0 and alea.random() < 0.16:
                v.pose(x, y - 1, z, "d:mousse_pendante")
        planque(v, o)
        bouts(v, a, b)
    return f


NS = {"a": [5, 9, 5], "b": [5, 9, 20]}
_passerelle("vertigny_passerelle_1", (12, 18, 34), "planches et câbles entre l'échafaudage du chantier et l'immeuble art déco", NS)
_passerelle("vertigny_passerelle_2", (12, 18, 36), "planches et câbles entre le toit de la banque et la tour de verre", NS)
_passerelle("vertigny_passerelle_3", (52, 18, 12), "long câble avec planches entre la tour de verre et le toit du parking", {"a": [8, 9, 5], "b": [42, 9, 5]})
_passerelle("vertigny_passerelle_4", (40, 18, 12), "passerelle entre le Grand Hôtel et le toit de la bibliothèque", {"a": [8, 9, 5], "b": [30, 9, 5]})
_passerelle("vertigny_passerelle_5", (12, 20, 30), "planches entre le centre administratif et le toit du grand magasin", NS)
_passerelle("vertigny_passerelle_6", (12, 16, 28), "planches entre la voie express et la tour coupée", NS)
_passerelle("vertigny_passerelle_7", (12, 16, 28), "planches entre la voie express et la résidence à balcons", NS)
_passerelle("vertigny_passerelle_8", (12, 16, 28), "planches entre la voie express et la tour en chantier", NS)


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
          note="grue à tour couchée au-dessus de la rivière : du dixième étage du chantier à la tour coupée ; on marche dans son treillis, coffre d'outillage au milieu")
def vertigny_grue_couchee(v, alea, o):
    a, b = o.get("a", [10, 26, 11]), o.get("b", [80, 17, 11])
    n = b[0] - a[0]
    plie = int(n * 0.55)                                             # la flèche a plié au milieu
    pas = {}
    prec = None
    for i in range(-6, n + 7):
        t = max(0.0, min(1.0, i / n))
        y = int(round(a[1] - 1 + (b[1] - a[1]) * t - (1.6 * math.sin(math.pi * max(0.0, i / plie)) if i < plie else 0)))
        if prec is not None:
            y = max(prec - 1, min(prec + 1, y))
        x, z = a[0] + i, a[2] + int(round((b[2] - a[2]) * t))
        pas[x] = (y, z)
        for w in (-2, 2):
            v.pose(x, y, z + w, JAUNE)                               # membrures basses
        for w in (-1, 0, 1):
            v.pose(x, y, z + w, "d:tole_larmee")                     # caillebotis
            for k in range(1, 4):
                v.pose(x, y + k, z + w, "air")
        for w in (-1, 1):
            v.pose(x, y + 4, z + w, JAUNE)                           # membrures hautes
        if i % 6 == 0:                                               # cadres
            for w in (-2, 2):
                v.boite(x, y + 1, z + w, x, y + 3, z + w, JAUNE)
            v.pose(x, y + 4, z, JAUNE)
        elif i % 6 in (2, 4):                                        # haubans de rive
            for w in (-2, 2):
                v.pose(x, y + (1 if i % 6 == 2 else 2), z + w, "chain[axis=x]")
        if prec is not None and y != prec:                           # une demi-marche au changement de niveau
            for w in (-1, 0, 1):
                v.pose(x if y < prec else x - 1, min(y, prec) + 1, z + w, "d:tole_larmee_dalle[type=bottom]")
        prec = y
    for x, (y, z) in pas.items():                                    # mousse et lianes sous le treillis
        for w in (-2, -1, 1, 2):
            if alea.random() < 0.20:
                for d in range(1, int(alea.integers(2, 5))):
                    if not v.dedans(x, y - d, z + w) or v.lire(x, y - d, z + w) != 0:
                        break
                    v.pose(x, y - d, z + w, "d:mousse_pendante")
        if alea.random() < 0.12:
            v.pose(x, y + 1, z + (1 if alea.random() < 0.5 else -1), "moss_carpet") if v.lire(x, y + 1, z + 1) == 1 else None
    for i, (nom, dx) in enumerate((("t4_caisse_genie", -4), ("t3_caisse_securite_civile", 4))):
        x = a[0] + plie + dx
        v.vide(x, pas[x][0] + 1, pas[x][1] - 1, x, pas[x][0] + 1, pas[x][1] - 1)
        v.conteneur(x, pas[x][0] + 1, pas[x][1] - 1, nom, "south")
    bouts(v, *[(x, pas[x][0] + 1, pas[x][1]) for x in (a[0], b[0])])


# ------------------------------------------------------------------------------------------------ figuier de rue
@batiment("vertigny_figuier", "ruine", (56, 70, 60), niveau=3, zones=ZONE, unique=True,
          note="figuier géant de la rue du Pont : tronc à contreforts sur le trottoir, une branche dans l'immeuble art déco, une autre posée au cinquième étage de la banque")
def vertigny_figuier(v, alea, o):
    x, z = o.get("pied", [22, 26])
    y0 = o.get("sol", 3)                                             # dernier bloc plein du trottoir
    A1, A2 = o.get("nord", [22, 34, 14]), o.get("sud", [24, 32, 50])     # bouts des deux branches : [x, y où l'on marche, z]
    A = Arbre(v, "figuier", False)
    A.E = dict(A.E, feuilles=())
    som = (x + 1.0, y0 + 50.0, z - 1.0)
    A.segment((x + .5, y0 - 1, z + .5), (x + .5, y0 + 24, z + .5), 2.6, 2.1, mousse=0.45)
    A.segment((x + .5, y0 + 24, z + .5), som, 2.1, 1.0, mousse=0.2)
    for k in range(8):                                               # contreforts
        t = 2 * math.pi * (k + alea.uniform(-0.25, 0.25)) / 8
        for i in range(7):
            r = 2.0 + i * 0.6
            h = 7.0 * max(0.0, 1 - i / 6.5) ** 1.7 + 0.6
            for j in range(int(round(h)) + 1):
                c = (int(math.floor(x + .5 + r * math.cos(t))), y0 + j, int(math.floor(z + .5 + r * math.sin(t))))
                A.bois.setdefault(c, avec("mangrove_wood" if A._bruit(*c) < 0.5 else "acacia_wood", axis="y"))
    for k in range(9):                                               # branches hautes, nues et moussues, qui s'étalent au-dessus des toits
        t = 2 * math.pi * k / 9 + 0.3
        c = np.array((x + .5, y0 + 34 + 2 * (k % 4) + alea.uniform(-1, 1), z + .5))
        l = alea.uniform(9, 15)
        e = c + np.array((math.cos(t) * l * 0.6, l * 0.28, math.sin(t) * l * 0.6))
        g = c + np.array((math.cos(t + 0.25) * l, l * 0.62, math.sin(t + 0.25) * l))
        A.segment(c, e, 1.1, 0.8); A.segment(e, g, 0.8, 0.5)
        for m in range(3):
            A.brin(g, g + np.array((alea.uniform(-4, 4), alea.uniform(0.5, 3.5), alea.uniform(-4, 4))))
    A.poser()
    A.lianes(0.16)
    for q in (A1, A2):
        s = 1 if q[2] > z else -1
        arbre_couche(v, (x + (0 if s < 0 else 1), q[1] - 1 - 1.9, z + s), (q[0], q[1] - 1.9, q[2]), 3, "figuier", cime=0.88, racines=False, feuillage=0.4, percer=True, marches=None, mousse=0.5, lianes=0.12, bouts=False)
    for k in range(5, abs(A2[2] - z) - 5, 4):                        # racines aériennes : elles descendent de la branche sud et cherchent le sol
        a, c = x + 1 + int(alea.integers(0, 3)), z + k
        hh = next((h for h in range(A2[1] + 2, y0, -1) if "_wood" in v.nom_de(a, h, c)), None)
        if hh:
            for h in range(hh - 1, y0 + int(alea.integers(5, 16)), -1):
                if v.lire(a, h, c) in (0, 1) or genre(v.lire(a, h, c)) == "plante":
                    v.pose(a, h, c, "andesite_wall")
    for h in range(y0 + 1, max(A1[1], A2[1]) + 1):                   # lianes sur le tronc, côté sud : on grimpe de la rue à la branche
        for w in (-1, 0, 1):
            for k in range(2, 9):
                p = (x + w, h, z + k)
                if v.lire(*p) in (0, 1) and "_wood" in v.nom_de(x + w, h, z + k - 1):
                    v.pose(*p, "vine[north=true]")
                    break
    bouts(v, (x + 1, y0 + 1, z + 9), (A2[0], A2[1], A2[2] - 2))
