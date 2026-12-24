"""Aides des petits lieux : sols naturels, rochers, arbres, rondins, clôtures, feux de camp, tas de bois, tôles froissées, surprises."""
import functools
import math
import os
import re
from pathlib import Path

import numpy as np

import blocs as B
from blocs import avec
from volume import VEC, OPP, DROITE, GAUCHE

SOLS = {"minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol", "minecraft:gravel", "minecraft:sand", "minecraft:dirt_path", "minecraft:mud",
        "minecraft:moss_block", "minecraft:rooted_dirt", "minecraft:snow_block", "heraliz_decors:litiere", "heraliz_decors:mousse_sol", "heraliz_decors:sable_tasse"}
_DESSINS = {}


def dessine(nom):
    """Vrai quand l'objet heraliz_decors:<nom> a déjà son dessin ; sinon le lieu garde sa version en blocs (l'objet serait invisible en jeu). DESSINE=1 : comme si tout l'était."""
    if nom not in _DESSINS:
        ile = Path(__file__).resolve().parents[1]
        r = [ile / "props/assets"] + [p for d in (ile / "modules", Path("modules")) if d.is_dir() for p in d.glob("*/src/client/resources/assets")]
        _DESSINS[nom] = bool(os.environ.get("DESSINE")) or any((p / "heraliz_decors/blockstates" / (nom + ".json")).exists() for p in r)
    return _DESSINS[nom]


FEUILLE = "[persistent=true]"
ECORCE = {"oak": "mud_brick_wall", "spruce": "andesite_wall", "birch": "diorite_wall", "dark_oak": "andesite_wall", "moussu": "mossy_cobblestone_wall"}


def dessine_grand(nom):
    """Le grand objet (plusieurs morceaux, _grands.py) est-il entièrement dessiné ?"""
    from _grands import GRANDS
    return nom in GRANDS and all(dessine(o[0].split(":")[-1]) for o in GRANDS[nom]["objets"])


VERDURE = re.compile(r":(grass|fern|tall_grass|large_fern|dandelion|poppy|azure_bluet|oxeye_daisy|cornflower|allium|\w*tulip|lily_of_the_valley|rose_bush|peony|lilac|sunflower|azalea|moss_carpet|sweet_berry_bush|vine)(\[|$)")
TERREAU = re.compile(r":(grass_block|dirt|coarse_dirt|rooted_dirt|podzol|gravel|moss_block|couche_herbe|couche_terre|couche_mousse)(\[|$)")


def acclimater(v, climat):
    """Un lieu de campagne posé dans le désert ou dans la neige : plus d'herbe verte ni de terre brune, mais du sable tassé et des broussailles sèches, ou de la neige."""
    if climat not in ("desert", "neige"):
        return
    sol = B.ID("d:sable_tasse" if climat == "desert" else "snow_block")
    for i in np.unique(v.a):
        n = str(B.NOMS[int(i)]) if i > 1 else ""
        if VERDURE.search(n):
            m = v.a == i
            v.a[m] = 0
            if climat == "desert" and ":vine" not in n and "moss" not in n:
                for y, z, x in np.argwhere(m)[::4]:
                    v.a[y, z, x] = B.ID("dead_bush")
        elif TERREAU.search(n):
            v.a[v.a == i] = B.ID(re.sub(r"couche_\w+", "couche_sable" if climat == "desert" else "couche_neige", n)) if "couche_" in n else sol


def batiment(nom, *a, **k):
    """Le registre commun, plus une option pour tous les petits lieux : climat="desert" ou "neige" (posée toute seule par le placeur quand le sol le demande)."""
    from registre import batiment as inscrire
    poser = inscrire(nom, *a, **k)

    def decor(f):
        @functools.wraps(f)
        def lieu(v, alea, o):
            r = f(v, alea, o)
            acclimater(v, o.get("climat"))
            return r
        return poser(lieu)
    return decor


def st(m, f, h="bottom"):
    return "%s[facing=%s,half=%s]" % (m, f, h)


def sl(m, t="bottom"):
    return "%s[type=%s]" % (m, t)


def tr(m, f, ouverte=False, h="bottom"):
    return "%s[facing=%s,half=%s,open=%s]" % (m, f, h, str(ouverte).lower())


def esc(m):
    """Escalier d'une matière de toit (« d:bardeau » ou « deepslate_tile »)."""
    return m + ("_escalier" if m.startswith("d:") else "_stairs")


def dal(m):
    return m + ("_dalle" if m.startswith("d:") else "_slab")


def ple(m):
    return m if m.startswith("d:") else {"deepslate_tile": "deepslate_tiles"}.get(m, m + "_planks")


def choix(v, o, cle, l):
    """Option de la variante : celle qu'on impose (o), sinon tirée au sort."""
    k = int(v.alea.integers(len(l)))
    return o[cle] if cle in o else l[k]


def chance(v, o=None, cle="surprise", part=0.67):
    k = v.alea.random() < part
    return bool(o[cle]) if o and cle in o else bool(k)


def surprise(v, o, l, combien=1, part=0.67):
    """Un ou deux conteneurs d'un niveau bien au-dessus, pas toujours : l = [(x, y, z, nom, face), …] ; un lieu sur trois n'a rien."""
    k = v.alea.permutation(len(l))
    if not chance(v, o, part=part):
        return []
    r = []
    for i in k:
        x, y, z, n, f = l[i]
        if len(r) < combien and v.conteneur(x, y, z, n, f):
            r.append([x, y, z, n])
    v.notes["surprise"] = v.notes.get("surprise", []) + [{"p": q[:3], "nom": q[3]} for q in r]
    return r


# ------------------------------------------------------------------------------------------------ bruit et sols
def champ(v, l=None, p=None, ech=4.0, octaves=2, alea=None):
    """Bruit doux entre -1 et 1, tableau [p, l]."""
    l, p, g = l or v.l, p or v.p, alea or v.alea
    o, a = np.zeros((p, l)), 1.0
    for k in range(octaves):
        e = max(1.0, ech / 2 ** k)
        n = g.normal(size=(int(p / e) + 3, int(l / e) + 3))
        z, x = np.arange(p) / e + g.random(), np.arange(l) / e + g.random()
        iz, ix = z.astype(int), x.astype(int)
        fz, fx = (z - iz)[:, None], (x - ix)[None]
        fz, fx = fz * fz * (3 - 2 * fz), fx * fx * (3 - 2 * fx)
        m = lambda a_, b_: n[np.ix_(iz + a_, ix + b_)]  # noqa: E731
        o += a * ((m(0, 0) * (1 - fx) + m(0, 1) * fx) * (1 - fz) + (m(1, 0) * (1 - fx) + m(1, 1) * fx) * fz)
        a *= 0.5
    return o / max(1e-6, np.abs(o).max())


def _sol(v, x, y, z, e, sur=None):
    if not v.dedans(x, y, z):
        return
    i = v.lire(x, y, z)
    if i == 0 or (i > 1 and B.base(i) in SOLS) or (sur and i > 1 and B.base(i) in sur):
        v.pose(x, y, z, e)


def tache(v, cx, cz, rx, rz, e, y=0, flou=0.45, ech=3.0, sous=None):
    """Tache de sol aux bords naturels. e : bloc, ou [(bloc, rayon 0..1), …] du centre vers le bord."""
    n = champ(v, ech=ech)
    l = [(e, 1.0)] if isinstance(e, str) else e
    for z in range(max(0, int(cz - rz * 1.6)), min(v.p, int(cz + rz * 1.6) + 2)):
        for x in range(max(0, int(cx - rx * 1.6)), min(v.l, int(cx + rx * 1.6) + 2)):
            d = math.hypot((x - cx) / max(rx, .1), (z - cz) / max(rz, .1)) + n[z, x] * flou
            for b, r in l:
                if d <= r:
                    _sol(v, x, y, z, b)
                    if sous and v.lire(x, y - 1, z) == 0 and v.dedans(x, y - 1, z):
                        v.pose(x, y - 1, z, sous)
                    break


def courbe(pts, pas=0.4):
    """Courbe douce (Catmull-Rom) qui passe par les points."""
    P = [np.array(p, float) for p in pts]
    if len(P) < 3:
        n = max(2, int(np.linalg.norm(P[-1] - P[0]) / pas))
        return [tuple(P[0] + (P[-1] - P[0]) * t) for t in np.linspace(0, 1, n)]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    r = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        n = max(2, int(np.linalg.norm(c - b) / pas))
        for t in np.linspace(0, 1, n, endpoint=False):
            r.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return r + [tuple(P[-2])]


def chemin(v, pts, e="coarse_dirt", larg=1.6, y=0, flou=0.35, bord=None):
    """Chemin courbe ; bord : bloc des lisières (une case sur deux environ)."""
    c = np.array(courbe(pts))
    n = champ(v, ech=2.5)
    for z in range(v.p):
        for x in range(v.l):
            d = np.hypot(c[:, 0] - x, c[:, 1] - z).min() + n[z, x] * flou
            if d <= larg / 2 + 0.3:
                _sol(v, x, y, z, e)
            elif bord and d <= larg / 2 + 1.0:
                _sol(v, x, y, z, bord)


def terre(v, x, z):
    """Vrai si la case est du sol nu ou pas encore posé, avec de la place au-dessus."""
    i = v.lire(x, 0, z)
    return v.dedans(x, 1, z) and v.lire(x, 1, z) == 0 and (i == 0 or B.base(i) in SOLS)


def plante(v, x, z, e, y=1, sol="grass_block"):
    """Plante posée sur de la vraie terre (le bloc de sol est posé s'il ne l'est pas)."""
    if not v.dedans(x, y, z) or v.lire(x, y, z) > 1:
        return
    i = v.lire(x, y - 1, z)
    if i == 0:
        v.pose(x, y - 1, z, sol)
    elif B.base(i) not in SOLS or B.base(i) in ("minecraft:dirt_path", "minecraft:gravel", "minecraft:sand"):
        return
    v.plante(x, y, z, e)


def herbes(v, n, e=("grass", "grass", "fern"), boite=None, y=1, contre=False, sol="grass_block"):
    """n touffes au hasard (contre : seulement au pied d'un mur ou d'un objet)."""
    x0, z0, x1, z1 = boite or (0, 0, v.l - 1, v.p - 1)
    for _ in range(n * 12):
        if n <= 0:
            break
        x, z = int(v.alea.integers(x0, x1 + 1)), int(v.alea.integers(z0, z1 + 1))
        if v.lire(x, y, z) != 0 or (v.lire(x, y - 1, z) > 1 and B.base(v.lire(x, y - 1, z)) not in ("minecraft:grass_block", "heraliz_decors:litiere", "minecraft:moss_block", "minecraft:coarse_dirt")):
            continue
        if contre and not any(v.dedans(x + a, y, z + b) and v.lire(x + a, y, z + b) > 1 for a, b in VEC.values()):
            continue
        plante(v, x, z, e[int(v.alea.integers(len(e)))], y, sol)
        n -= 1


# ------------------------------------------------------------------------------------------------ pierres
def rocher(v, cx, cz, rx, rz, h, y=1, e=("stone", "andesite"), mousse=None, puiss=2.4, bas=2, flou=0.22, sol=False):
    """Rocher naturel : bosse irrégulière, deux roches par veines, mousse par taches au-dessus. y : première case au-dessus du sol."""
    n, m = champ(v, ech=2.6), champ(v, ech=4.5)
    t = champ(v, ech=2.2) if mousse else None
    for z in range(v.p):
        for x in range(v.l):
            d = math.hypot((x - cx) / rx, (z - cz) / rz) + n[z, x] * flou
            if d >= 1:
                continue
            k = max(1, int(round(h * (1 - d ** puiss) ** 0.6)))
            for q in range(y - bas, y + k):
                if v.dedans(x, q, z) and (q >= y or v.lire(x, q, z) == 0 or B.base(v.lire(x, q, z)) in SOLS):
                    v.pose(x, q, z, e[0] if m[z, x] + 0.25 * math.sin(q * 1.3) < 0.18 else e[1])
            if t is not None and t[z, x] > 0.15 and v.dedans(x, y + k, z):
                v.pose(x, y + k - 1, z, mousse)


def butte(v, h, y=1, dessus="grass_block", dessous="dirt", couche="d:couche_herbe", garde=None):
    """Butte de terre aux pentes douces : h[z, x] hauteur réelle (0 : rien) ; finie par des couches fines d'un huitième de bloc.
    garde : fonction (x, z) -> vrai là où la terre ne va pas (façade, entrée)."""
    H = np.zeros((v.p, v.l), int)
    for z in range(v.p):
        for x in range(v.l):
            k = float(h[z, x])
            if k <= 0.06 or garde and garde(x, z):
                continue
            n, r = int(k), int(round((k - int(k)) * 8))
            if r == 8:
                n, r = n + 1, 0
            for q in range(y - 1 if n else y, y + n):
                if v.lire(x, q, z) == 0:
                    v.pose(x, q, z, dessus if q == y + n - 1 and (not r) else dessous)
            if n and r and v.lire(x, y + n - 1, z) > 1 and B.base(v.lire(x, y + n - 1, z)) == "minecraft:grass_block":
                v.pose(x, y + n - 1, z, dessous)
            if r and couche and v.lire(x, y + n, z) == 0:
                v.pose(x, y + n, z, "%s[niveau=%d]" % (couche, r))
            H[z, x] = n
    return H


def cailloux(v, pts, taille="petit"):
    for x, z in pts:
        if v.dedans(x, 1, z) and v.lire(x, 1, z) == 0:
            v.pose(x, 1, z, "d:rocher[taille=%s]" % taille)


# ------------------------------------------------------------------------------------------------ bois
def rondins(v, x0, y0, z0, x1, y1, z1, e="oak_log"):
    """Murs en rondins, bouts croisés qui dépassent d'un bloc aux quatre coins."""
    for y in range(y0, y1 + 1):
        k = (y - y0) % 2
        for z in (z0, z1):
            v.boite(x0 - 1 + 2 * k, y, z, x1 + 1 - 2 * k, y, z, avec(e, axis="x"))
        for x in (x0, x1):
            v.boite(x, y, z0 + 1 - 2 * k, x, y, z1 - 1 + 2 * k, avec(e, axis="z"))


def buches(v, x, y, z, l, h, face, e="oak_log", creux=0.25):
    """Tas de bûches l de large et h de haut, bouts sciés tournés vers `face` ; (x, y, z) : bas à gauche pour celui qui le regarde."""
    dx, dz = VEC[GAUCHE[face]]
    ax = "x" if face in ("east", "west") else "z"
    for i in range(l):
        k = h - (1 if h > 1 and v.alea.random() < creux else 0)
        for j in range(k):
            v.pose(x + dx * i, y + j, z + dz * i, avec(e, axis=ax))


def souche(v, x, z, e="spruce_log"):
    v.pose(x, 1, z, e)


def tronc_couche(v, x, z, axe, l, e="oak_log", y=1):
    for i in range(l):
        q = (x + i, y, z) if axe == "x" else (x, y, z + i)
        if v.dedans(*q):
            v.pose(*q, avec(e, axis=axe))


def cloture(v, pts, e, y=1, trous=()):
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(abs(c - a), abs(d - b), 1)
        for k in range(n + 1):
            x, z = round(a + (c - a) * k / n), round(b + (d - b) * k / n)
            if (x, z) not in trous and v.dedans(x, y, z) and v.libre(x, y, z):
                v.pose(x, y, z, e)


def muret(v, pts, e="granite", dalle="granite_slab", h=1, ecroule=0.12, trous=(), y=1):
    """Mur de pierre sèche : arase irrégulière, quelques brèches avec des pierres au pied."""
    fait = set()
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(abs(c - a), abs(d - b), 1)
        for k in range(n + 1):
            x, z = round(a + (c - a) * k / n), round(b + (d - b) * k / n)
            if (x, z) in trous or (x, z) in fait or not v.dedans(x, y, z):
                continue
            fait.add((x, z))
            if v.alea.random() < ecroule:
                if v.libre(x, y, z):
                    v.pose(x, y, z, sl(dalle))
                continue
            for q in range(h):
                v.pose(x, y + q, z, e)
            if v.alea.random() < 0.55 and v.dedans(x, y + h, z):
                v.pose(x, y + h, z, sl(dalle))
            if v.lire(x, y - 1, z) == 0 or B.base(v.lire(x, y - 1, z)) in SOLS:
                v.pose(x, y - 1, z, e)


def feu(v, x, z, y=1, pierres=True, allume=False, sol="coal_block"):
    """Foyer éteint entouré de pierres (les places prises sont sautées)."""
    v.pose(x, y, z, "campfire[lit=%s]" % str(allume).lower())
    _sol(v, x, y - 1, z, sol)
    if pierres:
        for i, (a, b) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1), (1, 0), (0, -1))):
            if v.dedans(x + a, y, z + b) and v.lire(x + a, y, z + b) == 0 and (i < 4 or v.alea.random() < 0.4):
                v.pose(x + a, y, z + b, "d:rocher[taille=petit]")


# ------------------------------------------------------------------------------------------------ arbres modelés (batiments/_arbres3d.py) : plus jamais de cubes de feuilles
def modele(v, x, z, espece, h, y=1, part=.93, quarts=None):
    """Arbre modelé : la forme la plus proche de h blocs de haut qui tient ici (tronc libre, au moins `part` du feuillage dans le volume et dans l'air). Faux si rien ne va."""
    import _arbres3d as A
    m = None
    for i, f in enumerate(A.FICHES.get(espece, ())):
        for q in ([quarts] if quarts is not None else v.alea.permutation(4)):
            l = A.blocs(espece, i, int(q))
            d = [v.dedans(x + a, y + b, z + c) and v.libre(x + a, y + b, z + c) for a, b, c, _ in l]
            if not all(d[:f["troncs"]]):
                continue
            k = sum(d) / len(d)
            n = 4 * k - abs(f["hauteur"] - h) / 5
            if k >= part and (m is None or n > m[0]):
                m = (n, i, int(q))
    return bool(m) and A.arbre(v, x, y, z, espece, m[1], m[2])


def chene(v, x, z, h=13, y=1, part=.93):
    return modele(v, x, z, "chene", h, y, part) or part > .8 and modele(v, x, z, "chene", 8, y, .78)


def sapin(v, x, z, h=12, y=1, part=.93):
    return modele(v, x, z, "epicea", h, y, part) or part > .8 and modele(v, x, z, "epicea", 8, y, .78)


def bouleau(v, x, z, h=10, y=1, part=.93):
    return modele(v, x, z, "bouleau", h, y, part) or chene(v, x, z, 8, y, part)


def houppier(v, x, y, z, h=8):
    """Bouquet de feuillage au bout d'une grosse branche : un petit arbre modelé planté sur le bois."""
    return modele(v, x, z, "houppier", h, y, .5) or modele(v, x, z, "chene", h, y, .5)


def arbre_mort(v, x, z, h=8, y=1, part=.7):
    """Arbre mort modelé : de la souche de trois blocs au grand squelette de quinze."""
    return modele(v, x, z, "arbre_mort", h, y, part)


def saule(v, x, z, h=9, y=1, part=.8):
    return modele(v, x, z, "saule", h, y, part) or chene(v, x, z, 8, y, part)


def buisson(v, x, z, r=1.3, y=1):
    """Buisson modelé quand il existe, sinon une touffe de fougères."""
    if modele(v, x, z, "buisson", 1 + r, y, .6):
        return True
    for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        if (a == b == 0 or v.alea.random() < .55) and v.dedans(x + a, y, z + b) and v.lire(x + a, y, z + b) == 0 and v.lire(x + a, y - 1, z + b) > 1 or y == 1 and v.dedans(x + a, y, z + b) and v.lire(x + a, y, z + b) == 0 and v.lire(x + a, 0, z + b) == 0 and v.alea.random() < .7:
            plante(v, x + a, z + b, "fern" if (a + b) % 2 else "large_fern", y)
    return True


# ------------------------------------------------------------------------------------------------ toits et murs simples
def appentis(v, x0, z0, x1, z1, y, dalle, vers="south", raide=False, esc=None):
    """Toit à une pente ; vers : côté du bord bas ; y : hauteur du bord bas."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k = {"south": z1 - z, "north": z - z0, "east": x1 - x, "west": x - x0}[vers]
            v.pose(x, y + (k if raide else k >> 1), z, st(esc, OPP[vers]) if raide else sl(dalle, "top" if k & 1 else "bottom"))


def trous_toit(v, y0, y1, part, garde=(), boite=None):
    """Toit crevé : des taches de blocs du toit disparaissent (air dessous déjà posé)."""
    x0, z0, x1, z1 = boite or (0, 0, v.l - 1, v.p - 1)
    n = champ(v, ech=3.2)
    s = np.quantile(n[z0:z1 + 1, x0:x1 + 1], 1 - part)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if n[z, x] > s:
                for y in range(y0, y1 + 1):
                    i = v.lire(x, y, z)
                    if i > 1 and any(k in B.NOMS[i] for k in ("_slab", "_stairs", "_dalle", "_escalier")) and not any(g in B.NOMS[i] for g in garde):
                        v.pose(x, y, z, "air")


def combles(v, y):
    """Sous un toit ouvert (charpente visible), l'air posé au-dessus de y redevient « rien » : ce n'est pas une pièce."""
    a = v.a[y + v.cave:]
    a[a == 1] = 0


def boucher(v, e="sand"):
    """Remplit les recoins où l'on tiendrait debout mais où l'on ne peut pas aller."""
    for _ in range(3):
        v.controler(False)
        A = v.a
        dur = np.zeros(len(B.NOMS), bool)
        for i in np.unique(A):
            if i > 1:
                dur[i] = B.DEFS[B.base(int(i))]["dur"]
        sol = np.zeros(A.shape, bool)
        sol[1:] = dur[A[:-1]]
        t = (A == 1) & sol & ~v.vu
        t[:-1] &= (A[1:] == 1)
        if not t.any():
            return
        for y, z, x in np.argwhere(t):
            v.pose(int(x), int(y) - v.cave, int(z), e)


def fondations(v, e="cobblestone", bas=None):
    """Prolonge vers le bas les murs et la dalle posés à y = 0."""
    bas = -v.cave if bas is None else bas
    for z in range(v.p):
        for x in range(v.l):
            i = v.lire(x, 0, z)
            if i > 1 and B.DEFS[B.base(i)]["plein"] and B.base(i) not in SOLS and B.base(i) not in ("minecraft:coal_block", "minecraft:farmland"):
                for q in range(bas, 0):
                    if v.lire(x, q, z) == 0:
                        v.pose(x, q, z, e)


def fenetre(v, x, y, z, face, l=1, h=1, vitre="glass_pane", volet=None, appui=None):
    """Ouverture vitrée dans un mur déjà posé ; volets ouverts de chaque côté, dehors."""
    dx, dz = VEC[DROITE[face]]
    ox, oz = VEC[face]
    for i in range(l):
        for j in range(h):
            v.pose(x + dx * i, y + j, z + dz * i, vitre)
        if appui and v.libre(x + dx * i + ox, y - 1, z + dz * i + oz):
            v.pose(x + dx * i + ox, y - 1, z + dz * i + oz, appui)
    if volet:
        for i in (-1, l):
            for j in range(h):
                q = (x + dx * i + ox, y + j, z + dz * i + oz)
                if v.dedans(*q) and v.libre(*q):
                    v.pose(*q, tr(volet, face, True))
