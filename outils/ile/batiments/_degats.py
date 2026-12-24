"""Dégâts et végétation : aides communes pour abîmer un bâtiment DÉJÀ construit. À appeler tout à la fin de la fonction du bâtiment (après murs, toits et meubles).

    from _degats import trou_toit, toit_effondre, plancher_effondre, mur_ouvert, incendie, lierre, verdure, arbre_couche, arbre_geant, buisson, tas, enlever
    trou_toit(v, 8, 6, rayon=3)                                   le toit crève, ses morceaux sont par terre dans la pièce du dessous, une poutre pend
    toit_effondre(v, 2, 2, 9, 11, vers="east")                    tout un pan bascule : accroché à l'ouest, l'autre bout posé sur le plancher
    plancher_effondre(v, 4, 3, 10, 6, y=4, vers="east")           le plancher y=4 s'écroule ; rampe où l'on marche, du rez-de-chaussée vers l'étage (elle monte vers l'est)
    mur_ouvert(v, 12, 1, 5, "east", largeur=4, hauteur=4)         brèche dans un mur extérieur, (x, y, z) = milieu du bas, là où l'on marche
    incendie(v, 1, 0, 1, 8, 5, 8, force=0.6)                      un foyer par étage : noir au centre, gris, puis la matière d'origine ; le plafond et le haut des murs plus noirs que le bas
    lierre(v, "south", densite=0.4)                               lierre qui monte du sol et retombe du toit ; "tout" : les quatre façades
    verdure(v, 1, 0, 1, 8, 5, 8, densite=0.4)                     mousse, herbes et arbustes sur les sols qui voient le ciel ou une ouverture
    arbre_couche(v, (2, 1, 5), (30, 14, 9), diametre=3)           arbre tombé (souche -> cime), dessus plat où l'on marche ; perce ce qu'il traverse
    arbre_geant(v, x, z, haut=32, diametre=4)                     géant debout en blocs (cubes de feuilles : seulement s'il n'y a pas de modèle dans _arbres3d.py)

Tout est rangé : ce qui est tombé est par terre dessous, le butin et les meubles d'à côté restent en place, et l'on circule toujours (vérifiez avec v.controler()).
`matiere` : celle des morceaux tombés (par défaut celle qui a été cassée). `vegetal` de 0 à 1 : mousse et fougères sur les gravats (Vertigny, forêt), 0 ailleurs.
Feuilles posées « persistent », lianes accrochées à un vrai mur : rien ne se défait dans le jeu. Aucun bloc animé."""
import heapq
import json
import math
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _p in (str(ICI), str(ICI.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

import blocs as B  # noqa: E402
from blocs import avec  # noqa: E402
from volume import CONT, DROITE, GAUCHE, OPP, PROPS, VEC, Volume, cellule  # noqa: E402,F401

# ------------------------------------------------------------------------------------------------ ce qu'est un bloc
_G = {}
_PLANTES = {"vine", "grass", "fern", "tall_grass", "large_fern", "moss_carpet", "dead_bush", "hanging_roots", "lily_pad", "azalea", "flowering_azalea", "big_dripleaf", "big_dripleaf_stem",
            "small_dripleaf", "glow_lichen", "cave_vines", "cave_vines_plant", "sugar_cane", "brown_mushroom", "red_mushroom", "mousse_pendante", "cobweb", "snow"}
_FIN = ("_pane", "iron_bars")
_MINCE = ("garde_corps", "grillage", "grillage_haut", "chain", "conduit", "gaine_calorifugee", "grille_toit", "corde", "pont_corde", "pont_corde_tete")


def genre(i):
    """vide, plein (cube), demi (dalle), marche (escalier), vitre, mince (clôture, muret, garde-corps), feuille, plante, objet (meuble, conteneur, lampe, porte)."""
    r = _G.get(i)
    if r is None:
        r = _G[i] = _genre(i)
    return r


def _genre(i):
    if i < 2:
        return "vide"
    n = B.base(i)
    c = n.split(":")[1]
    if c.endswith("_leaves"):
        return "feuille"
    if c in _PLANTES or c.endswith("_sapling"):
        return "plante"
    if c.endswith(_FIN) or c.endswith("glass"):
        return "vitre"
    if c.endswith(("_slab", "_dalle")):
        return "demi"
    if c.endswith(("_stairs", "_escalier")):
        return "marche"
    if c in _MINCE or B.famille(i)[0] in ("cloture", "mur", "portillon", "grillage", "conduit"):
        return "mince"
    if B.DEFS[n]["plein"]:
        return "plein"
    return "objet"


BATI = ("plein", "demi", "marche", "vitre", "mince")
PORTEUR = ("plein", "demi", "marche")


def g_de(v, x, y, z):
    return genre(v.lire(x, y, z))


_PROCHES = {"smooth_stone": ("d:beton_banche_escalier", "smooth_stone_slab"), "light_gray_concrete": ("d:beton_banche_escalier", "smooth_stone_slab"), "beton_piste": ("d:beton_banche_escalier", "d:beton_piste_dalle"),
            "white_concrete": ("quartz_stairs", "quartz_slab"), "enduit_blanc": ("quartz_stairs", "quartz_slab"), "enduit_blanc_use": ("quartz_stairs", "quartz_slab"), "enduit_gris": ("d:beton_banche_escalier", "d:beton_banche_dalle"),
            "gray_terracotta": ("brick_stairs", "brick_slab"), "gray_concrete": ("brick_stairs", "brick_slab"), "light_blue_terracotta": ("brick_stairs", "brick_slab"), "black_wool": ("brick_stairs", "brick_slab"),
            "white_terracotta": ("d:beton_banche_escalier", "d:beton_banche_dalle"), "red_terracotta": ("sandstone_stairs", "smooth_sandstone_slab"), "green_terracotta": ("sandstone_stairs", "smooth_sandstone_slab"),
            "brown_concrete": ("granite_stairs", "granite_slab"), "orange_concrete": ("d:pierre_sable_escalier", "d:enduit_sable_dalle"), "enduit_sable": ("d:pierre_sable_escalier", "d:enduit_sable_dalle"),
            "cyan_terracotta": ("d:panneau_polaire_gris_escalier", "d:panneau_polaire_gris_dalle"), "gravel": ("cobblestone_stairs", "cobblestone_slab"), "quartz_bricks": ("quartz_stairs", "quartz_slab"),
            "quartz_pillar": ("quartz_stairs", "quartz_slab"), "parpaing": ("d:beton_banche_escalier", "d:beton_banche_dalle"), "polished_deepslate": ("polished_deepslate_stairs", "polished_deepslate_slab")}


def variantes(nom):
    """(cube, escalier, dalle) de la même matière ; la plus proche quand elle n'a ni escalier ni dalle."""
    n = B.base(nom)
    ns, c = n.split(":")
    for f in ("_stairs", "_slab", "_escalier", "_dalle"):            # à partir d'un escalier ou d'une dalle : retrouver le cube
        if c.endswith(f):
            r = c[:-len(f)]
            cube = next((ns + ":" + t for t in (r, r + "s", r + "_planks", r + "_block", r.replace("smooth_", "") + "_block") if ns + ":" + t in B.DEFS and B.DEFS[ns + ":" + t]["plein"]), "minecraft:cobblestone")
            e = next((ns + ":" + r + t for t in ("_stairs", "_escalier") if ns + ":" + r + t in B.DEFS), None)
            d = next((ns + ":" + r + t for t in ("_slab", "_dalle") if ns + ":" + r + t in B.DEFS), None)
            q = variantes(cube)
            return cube, e or q[1], d or q[2]
    e = d = None
    for r in (c, c[:-1] if c.endswith("s") else c, c.replace("_planks", ""), c.replace("_block", "")):
        e = e or next((ns + ":" + r + t for t in ("_stairs", "_escalier") if ns + ":" + r + t in B.DEFS), None)
        d = d or next((ns + ":" + r + t for t in ("_slab", "_dalle") if ns + ":" + r + t in B.DEFS), None)
    p = _PROCHES.get(c, ("cobblestone_stairs", "cobblestone_slab"))
    return n, e or B.etat(p[0]).split("[")[0], d or B.etat(p[1]).split("[")[0]


def enlever(v, x, y, z):
    """Retire en entier ce qui occupe la case : meuble de plusieurs cases, conteneur (et son butin), porte, lit, plante double. Laisse de l'air."""
    i = v.lire(x, y, z)
    if i < 2:
        return
    n, pr = B.decouper(B.NOMS[i])
    ns, c = n.split(":")
    if n == "heraliz_loot:partie":
        x, y, z = x - int(pr["dx"]) + 3, y - int(pr["dy"]), z - int(pr["dz"]) + 3
        n, pr = B.decouper(v.nom_de(x, y, z) or "air")
        ns, c = n.split(":")
    lieux = [(0, 0, 0)]
    if ns == "heraliz_loot" and c in CONT:
        lieux = [cellule(k, pr.get("facing", "south")) for k in CONT[c]["cellules"]]
        v.loot = [l for l in v.loot if tuple(l[:3]) != (x, y, z)]
    elif "case" in pr:
        t = (B.PREVUS.get(n) or PROPS.get(n) or {}).get("taille") or [1, 1, 1]
        l = [cellule((a, b, -k), pr.get("facing", "south")) for b in range(t[1]) for k in range(t[2]) for a in range(t[0])]
        o = l[int(pr["case"])] if int(pr["case"]) < len(l) else (0, 0, 0)
        lieux = [(q[0] - o[0], q[1] - o[1], q[2] - o[2]) for q in l]
    elif pr.get("half") in ("lower", "upper"):
        lieux = [(0, 0, 0), (0, 1 if pr["half"] == "lower" else -1, 0)]
    elif pr.get("part") in ("foot", "head") and "facing" in pr:
        d = VEC[pr["facing"]]
        s = 1 if pr["part"] == "foot" else -1
        lieux = [(0, 0, 0), (d[0] * s, 0, d[1] * s)]
    for d in lieux:
        p = (x + d[0], y + d[1], z + d[2])
        if v.dedans(*p):
            if d == (0, 0, 0) or B.base(v.lire(*p)) in (n, "heraliz_loot:partie") if v.lire(*p) > 1 else False:
                v.pose(*p, "air")
                v.donnees.pop(p, None)


def casser(v, x, y, z):
    """Ôte un bloc (objet entier compris) : de l'air à la place. Rend la matière qui était là (cube, dalle ou escalier), sinon None."""
    if not v.dedans(x, y, z):
        return None
    i = v.lire(x, y, z)
    g = genre(i)
    if g == "vide":
        v.a[y + v.cave, z, x] = 1
        return None
    if g == "objet":
        enlever(v, x, y, z)
        return None
    n = B.base(i)
    v.pose(x, y, z, "air")
    return n if g in PORTEUR else None


def _pareil(a, b, ecart=22):
    """Même clarté, à peu près : un éclat d'une autre couleur au bord d'un trou ferait une tache."""
    return abs(clarte(a) - clarte(b)) <= ecart


def _principale(c, defaut="cobblestone"):
    return c.most_common(1)[0][0] if c else B.etat(defaut).split("[")[0]


def _bord(v, n=5):
    """Contour irrégulier d'un trou : rayon relatif selon l'angle (ondulations larges, jamais un rond parfait)."""
    a = v.alea
    q = [(k, a.uniform(0.05, 0.20) / k ** 0.5, a.uniform(0, 2 * math.pi)) for k in range(2, 2 + n)]
    return lambda t: 1 + sum(p * math.cos(k * t + f) for k, p, f in q)


def _disque(v, cx, cz, rx, rz=None):
    """{(x, z): distance relative de 0 à 1} d'une tache irrégulière."""
    rz = rz or rx
    f = _bord(v)
    r = {}
    for z in range(int(cz - rz * 1.5) - 1, int(cz + rz * 1.5) + 2):
        for x in range(int(cx - rx * 1.5) - 1, int(cx + rx * 1.5) + 2):
            if 0 <= x < v.l and 0 <= z < v.p:
                a, b = (x - cx) / rx, (z - cz) / rz
                d = math.hypot(a, b) / f(math.atan2(b, a))
                if d < 1:
                    r[(x, z)] = d
    return r


# ------------------------------------------------------------------------------------------------ jamais de damier
# Règle du propriétaire (24/12) : une surface abîmée reste d'une seule matière par palier, en fondu continu, sans case isolée d'une autre couleur. Tout passe par ces trois outils.
def _clartes():
    f = ICI.parent / "donnees/clartes.json"
    return {k: int(n) for k, n in json.loads(f.read_text()).items()} if f.exists() else {}


_CLAIRE = _clartes()


def clarte(nom):
    """Clarté moyenne d'un cube, de 0 (noir) à 255 (blanc) ; 150 si elle n'a pas été mesurée."""
    return _CLAIRE.get(B.base(nom) if isinstance(nom, (int, np.integer)) else B.etat(nom).split("[")[0], 150)


def _lisse(v, F, taille=3.2):
    """Hasard lisse, sans grain, à peu près entre -1 et 1 ; F : dimensions."""
    o = v.alea.normal(size=[int(n / taille) + 3 for n in F])
    for ax, n in enumerate(F):
        i = np.arange(n) / taille + v.alea.random()
        k = np.floor(i).astype(int)
        f = i - k
        f = (f * f * (3 - 2 * f)).reshape([-1 if j == ax else 1 for j in range(o.ndim)])
        o = np.take(o, k, ax) * (1 - f) + np.take(o, k + 1, ax) * f
    return o


def _voisines(m):
    """Nombre de voisines (par une face) vraies de chaque case d'un masque à 2 ou 3 dimensions."""
    n = np.zeros(m.shape, np.int8)
    for ax in range(m.ndim):
        a, b = [slice(None)] * m.ndim, [slice(None)] * m.ndim
        a[ax], b[ax] = slice(1, None), slice(None, -1)
        n[tuple(a)] += m[tuple(b)]
        n[tuple(b)] += m[tuple(a)]
    return n


def _groupee(m, mini=2):
    """Le masque sans ses cases seules : chacune garde au moins `mini` voisines."""
    m = m.copy()
    while True:
        seul = m & (_voisines(m) < mini)
        if not seul.any():
            return m
        m[seul] = False


# ------------------------------------------------------------------------------------------------ gravats
def sol_sous(v, x, y, z, bas=None):
    """Hauteur où l'on marche en descendant depuis y : première case libre posée sur du dur (le terrain, sous 0, porte aussi). None : rien."""
    for k in range(y, (bas if bas is not None else -v.cave) - 1, -1):
        if not v.dedans(x, k, z):
            continue
        g = g_de(v, x, k, z)
        dessous = v.lire(x, k - 1, z) if v.dedans(x, k - 1, z) else 0
        if g in ("vide", "plante") and (genre(dessous) in PORTEUR or dessous == 0 and k - 1 <= 0):
            return k
        if g in PORTEUR or g == "vitre":
            return None if k < y else None
    return None


def debris(v, x, y, z, part=1.0, vegetal=0.0):
    """Petit prop de gravats posé en (x, y, z) si la place est libre et le sol plein."""
    if v.dedans(x, y, z) and v.lire(x, y, z) in (0, 1) and (g_de(v, x, y - 1, z) == "plein" or v.lire(x, y - 1, z) == 0 and y == 1) and v.alea.random() < part:
        if vegetal and v.alea.random() < vegetal * 0.5:
            v.pose(x, y, z, ("fern", "grass", "moss_carpet", "grass")[int(v.alea.integers(4))])
        else:
            v.pose(x, y, z, "d:gravats[taille=%s]" % ("petit", "petit", "moyen", "grand")[int(v.alea.integers(4))])


_BRIQUE = ("brick", "gray_terracotta", "gray_concrete", "light_blue_terracotta", "black_wool", "green_wool", "briques")
_CHARPENTE = ("plank", "tuile", "tile", "bardeau", "chaume", "spruce", "oak", "bardage", "parquet")


def matieres_gravats(mat):
    """(matière de fond, sa dalle, son escalier, morceaux reconnaissables de ce qui est tombé, terre et poussière)."""
    c = B.base(mat).split(":")[1]
    if any(t in c for t in _CHARPENTE):
        return "cobblestone", "spruce_slab", "spruce_stairs", variantes(mat)[0], "spruce_planks"
    if any(t in c for t in _BRIQUE) and "stone" not in c and "deepslate" not in c:
        return "cobblestone", "cobblestone_slab", "cobblestone_stairs", variantes(mat)[0], "gravel"
    return "cobblestone", "cobblestone_slab", "cobblestone_stairs", variantes(mat)[0], "gravel"


def _melange(v, cases, mat):
    """{case (x, z): cube de gravats} du cœur vers le bord : les morceaux tombés, les pierres, puis la poussière ; trois anneaux, jamais de taches."""
    if not cases:
        return {}
    f, _, _, m, p = matieres_gravats(mat)
    xs, zs = [q[0] for q in cases], [q[1] for q in cases]
    x0, z0 = min(xs) - 1, min(zs) - 1
    F = (max(zs) - min(zs) + 1, max(xs) - min(xs) + 1)
    v.taches(F, 0.30, 1.7), v.taches(F, 0.22, 1.7)                    # tirages d'avant le 24/12, gardés : la suite du bâtiment ne change pas
    d = np.zeros((max(zs) - z0 + 2, max(xs) - x0 + 2), bool)
    for x, z in cases:
        d[z - z0, x - x0] = True
    r, reste = np.zeros(d.shape, np.int16), d.copy()                 # distance au bord, en cases
    while reste.any():
        r[reste] += 1
        reste = reste & (_voisines(reste) == 4)
    coeur = _groupee(r > max(1, 0.55 * r.max()))
    return {(x, z): m if coeur[z - z0, x - x0] else p if r[z - z0, x - x0] <= 1 and r.max() > 2 else f for x, z in cases}


def tas(v, x, y, z, rayon=2.5, haut=1.5, matiere="cobblestone", vegetal=0.0, garder=2, rz=None, bords=True):
    """Tas de gravats en pente douce (demi-blocs), posé sur le sol trouvé sous y ; ne touche ni aux meubles ni aux conteneurs. garder : blocs libres laissés au-dessus."""
    dalle = matieres_gravats(matiere)[1]
    d = _disque(v, x, z, rayon + 0.6, (rz or rayon) + 0.6)
    if not d:
        return
    n = _melange(v, list(d), matiere)
    for (a, c), q in sorted(d.items()):
        k = sol_sous(v, a, y + 1, c, y - 3)
        if k is None:
            continue
        if any(genre(v.lire(a, k + j, c)) == "objet" for j in (0, 1)):
            continue
        h = haut * (1 - q) ** 0.75 * v.alea.uniform(0.85, 1.12)
        libre = 0
        while libre < 6 and v.dedans(a, k + libre, c) and g_de(v, a, k + libre, c) in ("vide", "plante"):
            libre += 1
        if libre < 6:
            h = min(h, libre - garder)
        e = int(round(h * 2))
        if e <= 0:
            if bords:
                debris(v, a, k, c, 0.45, vegetal)
            continue
        for j in range(e // 2):
            v.pose(a, k + j, c, n[(a, c)])
        if e % 2:
            v.pose(a, k + e // 2, c, avec(dalle, type="bottom"))
        elif vegetal and v.alea.random() < vegetal * 0.6 and v.dedans(a, k + e // 2, c):
            v.pose(a, k + e // 2, c, ("moss_carpet", "fern", "grass")[int(v.alea.integers(3))])
        elif v.alea.random() < 0.15:
            debris(v, a, k + e // 2, c)


# ------------------------------------------------------------------------------------------------ toits
def _colonne(v, x, z, dessus=None):
    """(haut, bas, sol) du toit au-dessus de (x, z) : plus haut bloc bâti, plus bas bloc avant la pièce, plancher de cette pièce. None si rien."""
    y = v.h - 1 if dessus is None else dessus
    while y > -v.cave and g_de(v, x, y, z) not in ("plein", "demi", "marche", "vitre"):
        y -= 1
    if y <= -v.cave:
        return None
    haut = bas = y
    while y > -v.cave:
        if g_de(v, x, y, z) in ("plein", "demi", "marche", "vitre"):
            bas = y
        elif g_de(v, x, y - 1, z) not in ("plein", "demi", "marche", "vitre"):
            break                                                    # deux cases sans mur l'une sous l'autre : la pièce commence
        y -= 1
    while y > -v.cave and g_de(v, x, y, z) not in PORTEUR:
        y -= 1
    return haut, bas, y


def _pendants(v, x, y, z):
    """Ce qui pendait au plafond disparu (lampes, faux plafonds, goulottes) s'en va aussi."""
    for k in (1, 2):
        i = v.lire(x, y - k, z) if v.dedans(x, y - k, z) else 0
        if i > 1 and (genre(i) in ("objet", "plante")) and genre(v.lire(x, y - k - 1, z)) == "vide":
            enlever(v, x, y - k, z)


def trou_toit(v, x, z, rayon=3, matiere=None, poutres=True, vegetal=0.0, dessus=None, haut=1.5, percer=1):
    """Trou aux bords irréguliers dans le toit (plat ou en pente) ; les morceaux tombent dans la pièce du dessous, deux poutres pendent. percer=2 : le plancher de cette pièce a cédé aussi.
    Rend {"sol", "plafond", "matiere"} : y du plancher où sont les gravats et du plafond crevé."""
    c = _colonne(v, x, z, dessus)
    if c is None:
        v.avis.append("trou_toit : pas de toit en %s" % ((x, z),))
        return None
    haut0, bas0, sol0 = c
    pris = Counter()
    d = _disque(v, x, z, rayon)
    for (a, b), q in d.items():
        e = _colonne(v, a, b, dessus)
        if e is None or e[0] < bas0 - rayon - 2:
            continue
        mur = e[1] < bas0 - rayon - 2 or e[2] < sol0 - 2             # au-dessus d'un mur : on n'ébrèche que le haut
        bas = max(bas0 - (0 if mur else rayon + 2), e[1]) if not mur else max(bas0, e[0] - (1 if q > 0.6 else 2))
        for k in range(e[0] + 3, bas - 1, -1):
            if v.dedans(a, k, b) and v.lire(a, k, b) != 0:
                m = casser(v, a, k, b)
                if m:
                    pris[m] += 1
        if not mur:
            _pendants(v, a, bas, b)
    mat = matiere or _principale(pris)
    cube, marche, dalle = variantes(mat)
    # bord dentelé : quelques demi-blocs accrochés
    for (a, b), q in _disque(v, x, z, rayon + 1.2).items():
        if (a, b) in d:
            continue
        e = _colonne(v, a, b, dessus)
        if e and abs(e[0] - haut0) <= rayon and g_de(v, a, e[0], b) == "plein" and v.alea.random() < 0.4:
            q = v.nom_de(a, e[0], b)
            if _pareil(q, variantes(q)[2]):
                v.pose(a, e[0], b, avec(variantes(q)[2], type="bottom"))
    bois = any(t in mat for t in ("plank", "tuile", "tile", "bardeau", "chaume", "spruce", "oak", "brick_stairs"))
    if poutres:
        _poutres(v, d, x, z, bas0, sol0, "stripped_dark_oak_log" if bois else None)
    tas(v, x, sol0 + 2, z, rayon * 0.85, min(haut, max(0.5, bas0 - sol0 - 2.5)), mat, vegetal=vegetal, garder=2)
    if percer > 1:
        trou_toit(v, x, z, max(1.5, rayon - 1), matiere, poutres, vegetal, sol0, haut, percer - 1)
    return {"sol": sol0, "plafond": bas0, "matiere": mat}


def _poutres(v, d, cx, cz, plafond, sol, bois):
    """Une poutre encore en place au bord du trou, une autre cassée qui plonge vers les gravats ; béton : ferrailles et câbles."""
    if not d:
        return
    ax = "x" if v.alea.random() < 0.5 else "z"
    ps = sorted({p[1] if ax == "x" else p[0] for p in d})
    if len(ps) < 3:
        return
    for n, c in enumerate((ps[len(ps) // 4], ps[(3 * len(ps)) // 4])):
        l = sorted((p[0] if ax == "x" else p[1]) for p in d if (p[1] if ax == "x" else p[0]) == c)
        if len(l) < 3:
            continue
        sens = 1 if v.alea.random() < 0.5 else -1
        if sens < 0:
            l = l[::-1]
        coupe = max(1, int(len(l) * (0.45 if n == 0 else 0.3)))
        y = plafond
        for i, t in enumerate(l):
            p = (t, y, c) if ax == "x" else (c, y, t)
            if i >= coupe:
                if n == 0 or bois is None:
                    break
                y -= 1
                p = (p[0], y, p[2])
            if y <= sol + 1 or not v.dedans(*p) or g_de(v, *p) != "vide":
                break
            v.pose(*p, avec(bois, axis=ax) if bois else avec("chain", axis=ax))
            if bois is None and i >= 1:
                break


def toit_effondre(v, x0, z0, x1, z1, vers="east", matiere=None, dessus=None, vegetal=0.0, dehors=False):
    """Tout un pan de toit bascule dans la pièce : il reste accroché du côté opposé à `vers`, son autre bout repose sur le plancher (on peut monter dessus). dehors : laisse aussi tomber les murs hauts."""
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    c = _colonne(v, cx, cz, dessus)
    if c is None:
        v.avis.append("toit_effondre : pas de toit en %s" % ((cx, cz),))
        return None
    haut0, bas0, sol0 = c
    lo = vers in ("east", "west")
    L, l = (x1 - x0 + 1, z1 - z0 + 1) if lo else (z1 - z0 + 1, x1 - x0 + 1)
    # coordonnées : t le long de la chute (0 = charnière), w en travers
    def case(t, w):
        a = (x0 + t if vers == "east" else x1 - t, z0 + w) if lo else (x0 + w, z0 + t if vers == "south" else z1 - t)
        return a
    # bords irréguliers
    r0 = _onde(v, l, 0, 1.6)
    r1 = _onde(v, l, 0, 1.6)
    pris = Counter()
    for w in range(l):
        for t in range(int(r0[w]), L - int(r1[w])):
            a, b = case(t, w)
            if (w in (0, l - 1)) and v.alea.random() < 0.45:
                continue
            e = _colonne(v, a, b, dessus)
            if e is None or e[1] < bas0 - 3:
                continue
            for k in range(e[0] + 3, e[1] - 1, -1):
                if v.dedans(a, k, b) and v.lire(a, k, b) != 0:
                    m = casser(v, a, k, b)
                    if m:
                        pris[m] += 1
            _pendants(v, a, e[1], b)
    mat = matiere or _principale(pris)
    cube, marche, dalle = variantes(mat)
    H = bas0 - sol0
    doux = L >= 2 * H
    n = min(L, 2 * H - 1 if doux else H)
    for w in range(1, l - 1):
        creux = 1 if w in (1, l - 2) and v.alea.random() < 0.5 else 0
        for t in range(creux, n):
            a, b = case(t, w)
            v.alea.random()                                           # tirage gardé : la suite du bâtiment ne change pas
            if doux:
                y, e = bas0 - 1 - t // 2, avec(dalle, type="top") if t % 2 == 0 else avec(dalle, type="bottom")
            else:
                y, e = bas0 - 1 - t, avec(marche, facing=OPP[vers], half="bottom")
            if y <= sol0:
                break
            if v.dedans(a, y, b) and g_de(v, a, y, b) in ("vide", "plante"):
                v.pose(a, y, b, e)
                for k in (1, 2, 3):
                    if v.dedans(a, y + k, b) and g_de(v, a, y + k, b) in ("objet", "plante"):
                        enlever(v, a, y + k, b)
    a, b = case(min(n, L - 1), l // 2)
    tas(v, a, sol0 + 1, b, 1.8, 1.0, mat, vegetal=vegetal, rz=max(1.6, l / 2 - 1) if lo else 1.8)
    return {"sol": sol0, "plafond": bas0, "matiere": mat, "rampe": [case(0, l // 2), case(n - 1, l // 2)]}


def _onde(v, n, bas, haut):
    """Suite de n valeurs lisses entre bas et haut."""
    k = max(2, n // 3 + 2)
    g = v.alea.uniform(bas, haut, k)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), g)


# ------------------------------------------------------------------------------------------------ planchers
def plancher_effondre(v, x0, z0, x1, z1, y, vers="east", matiere=None, large=2, vegetal=0.0, cables=True):
    """Le plancher y (hauteur du bloc) s'effondre dans la boîte (x0, z0)-(x1, z1) : trou irrégulier et rampe de gravats qui MONTE vers `vers`, du niveau du dessous au plancher resté en place
    juste après la boîte. Il faut dans ce sens autant de blocs que d'écart entre les deux planchers (le double : pente douce en demi-blocs). large : largeur du passage."""
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    lo = vers in ("east", "west")
    L, l = (x1 - x0 + 1, z1 - z0 + 1) if lo else (z1 - z0 + 1, x1 - x0 + 1)

    def case(t, w):                                                  # t = 0 en haut de la rampe (côté `vers`), w en travers
        return (x1 - t if vers == "east" else x0 + t, z0 + w) if lo else (x0 + w, z1 - t if vers == "south" else z0 + t)
    m0 = max(0, (l - large) // 2)
    voie = range(m0, min(l, m0 + large))
    a, b = case(L // 2, m0)
    q = y - 1
    while q > -v.cave and g_de(v, a, q, b) not in PORTEUR:
        q -= 1
    H = y - q
    if L < H:
        v.avis.append("plancher_effondre : %d blocs de long pour monter de %d" % (L, H))
    pris = Counter()
    r = _onde(v, L, 0, 1.7), _onde(v, L, 0, 1.7)
    trou = set()
    for t in range(L):
        for w in range(l):
            if w not in voie and (w < r[0][t] - 0.2 or w > l - 1 - r[1][t] + 0.2) or w not in voie and t == L - 1 and v.alea.random() < 0.6:
                continue
            a, b = case(t, w)
            if g_de(v, a, y, b) not in PORTEUR:
                continue
            for k in (y + 2, y + 1):                                 # ce qui était posé dessus est tombé
                if v.dedans(a, k, b) and g_de(v, a, k, b) in ("objet", "plante"):
                    enlever(v, a, k, b)
            m = casser(v, a, y, b)
            if m:
                pris[m] += 1
            trou.add((a, b))
            k = y - 1
            while k > q + 2 and g_de(v, a, k, b) in PORTEUR:         # plafond de l'étage du dessous
                casser(v, a, k, b)
                k -= 1
            _pendants(v, a, k + 1, b)
    mat = matiere or _principale(pris)
    _, dalle, marche, _, _ = matieres_gravats(mat)
    plaque = variantes(mat)
    doux = L >= 2 * H - 1
    n = 2 * H - 1 if doux else H
    mel = _melange(v, [case(t, w) for t in range(min(n, L)) for w in range(-1, l + 1)], mat)
    for t in range(min(n, L)):
        for w in range(-1, l + 1):
            a, b = case(t, w)
            if not v.dedans(a, q + 1, b):
                continue
            ec = 0 if w in voie else min(abs(w - voie[0]), abs(w - voie[-1]))
            if doux:                                                 # demi-blocs : 2H-1 colonnes
                e = 2 * H - 1 - t
            else:
                e = 2 * (H - t)
            if ec:
                e = int(e - ec * v.alea.uniform(1.6, 3.0))
                if (a, b) not in trou and e > 2 * (H - 2):
                    e = 2 * (H - 2)
                if e <= 0:
                    if ec == 1:
                        k = sol_sous(v, a, q + 1, b, q)
                        if k is not None:
                            debris(v, a, k, b, 0.6, vegetal)
                    continue
            if ec and any(g_de(v, a, q + 1 + k, b) in ("objet",) + BATI for k in range(0, (e + 1) // 2)):
                continue                                             # un mur ou un meuble : on ne l'enterre pas
            for k in range(1, H + 3):
                if v.dedans(a, q + k, b) and g_de(v, a, q + k, b) in ("objet", "plante") and not ec:
                    enlever(v, a, q + k, b)
            dl = plaque[2] if w in voie and t < n * 0.6 and (t // 3 + w) % 3 else dalle       # de grands morceaux du plancher ont glissé sur les gravats
            for k in range(e // 2):
                v.pose(a, q + 1 + k, b, mel[(a, b)])
            if ec == 0 and not doux:
                v.pose(a, q + e // 2, b, avec(plaque[1] if dl != dalle else marche, facing=vers, half="bottom"))
            elif e % 2:
                v.pose(a, q + 1 + e // 2, b, avec(dl, type="bottom"))
            elif ec and vegetal and v.alea.random() < vegetal * 0.5:
                v.pose(a, q + 1 + e // 2, b, ("moss_carpet", "fern", "grass")[int(v.alea.integers(3))])
    for w in range(l):                                               # le bas de la rampe se perd dans les gravats
        for t in (n, n + 1):
            a, b = case(t, w)
            if v.dedans(a, q + 1, b) and w not in voie:
                debris(v, a, q + 1, b, 0.5, vegetal)
    if cables:
        for a, b in sorted(trou):
            if v.alea.random() < 0.05 and v.dedans(a, y - 1, b) and g_de(v, a, y - 1, b) == "vide" and g_de(v, a, y - 2, b) == "vide" \
                    and any(g_de(v, a + dx, y, b + dz) == "plein" for dx, dz in VEC.values()):
                v.pose(a, y - 1, b, "d:cables_pendants")
    return {"bas": q + 1, "haut": y + 1, "matiere": mat, "pied": case(min(n, L - 1), voie[0]), "tete": case(0, voie[0])}


# ------------------------------------------------------------------------------------------------ murs
def mur_ouvert(v, x, y, z, face="south", largeur=4, hauteur=4, epaisseur=3, matiere=None, vegetal=0.0, gravats=True, fond=0):
    """Brèche irrégulière dans un mur extérieur : (x, y, z) = milieu du bas, y = hauteur où l'on marche ; `face` = côté dehors. fond : blocs de profondeur ouverts vers l'intérieur (0 : juste le mur)."""
    nx, nz = VEC[face]
    rx, rz = VEC[DROITE[face]]
    f = _bord(v, 4)
    pris = Counter()
    ouverts = set()
    for k in range(-1, hauteur + 2):
        for u in range(-largeur, largeur + 1):
            t = math.atan2(max(k, 0) + 0.3, u or 0.01)
            d = math.hypot(u / (largeur / 2 + 0.25), max(k, 0) / hauteur) / f(t)
            if d >= 1 or k < 0:
                continue
            for n in range(epaisseur, -epaisseur - fond, -1):
                p = (x + rx * u + nx * n, y + k, z + rz * u + nz * n)
                if not v.dedans(*p):
                    continue
                g = g_de(v, *p)
                if g in ("plein", "vitre", "marche", "demi", "mince") or g == "objet" and ("door" in v.nom_de(*p) or "porte" in v.nom_de(*p) or "barricade" in v.nom_de(*p) or "rideau" in v.nom_de(*p)):
                    m = casser(v, *p)
                    if m:
                        pris[m] += 1
                    ouverts.add(p)
                elif g == "vide" and n < 0 and ouverts:
                    break
    mat = matiere or _principale(pris)
    cube, marche, dalle = variantes(mat)
    intacts = set()
    for p in sorted(ouverts):                                        # bords ébréchés
        for du, dk in ((1, 0), (-1, 0), (0, 1)):
            q = (p[0] + rx * du, p[1] + dk, p[2] + rz * du)
            if q in ouverts or q in intacts or not v.dedans(*q) or g_de(v, *q) != "plein" or v.alea.random() > 0.3:
                continue
            e = variantes(v.nom_de(*q))
            if not _pareil(v.nom_de(*q), e[2]):
                intacts.add(q)
                v.alea.random() if not dk else None                  # le tirage est gardé : la suite du bâtiment ne change pas
                continue
            if dk:
                v.pose(*q, avec(e[2], type="top"))
            else:
                v.pose(*q, avec(e[1], facing=DROITE[face] if du > 0 else GAUCHE[face], half="top" if v.alea.random() < 0.6 else "bottom"))
    if gravats:
        for n, h in ((2, 1.4), (-2, 0.8)):
            tas(v, x + nx * n, y + 1, z + nz * n, largeur / 2 + 0.3, h, mat, vegetal=vegetal, rz=1.6 if nz else None) if nz else \
                tas(v, x + nx * n, y + 1, z + nz * n, 1.6, h, mat, vegetal=vegetal, rz=largeur / 2 + 0.3)
    return {"matiere": mat, "ouverts": len(ouverts)}


# ------------------------------------------------------------------------------------------------ feu
_BOIS = ("plank", "wood", "_log", "parquet", "lambris", "moquette", "wool", "bardeau", "bardage", "bookshelf", "palettes", "oak", "spruce", "birch", "jungle", "mangrove", "bois_", "rondin", "plancher", "chaume", "palmes")
_TISSU = ("moquette", "wool")                                                                           # brûle comme le bois, ne roussit pas
SUIE, SUIE_CLAIRE, VOILE = "smooth_red_sandstone", "polished_deepslate", "light_gray_concrete"      # noir de fumée, gris de fumée, voile gris (sur les murs clairs seulement)
CHARBON, ROUSSI = "acacia_planks", "dark_oak_planks"                                                   # bois brûlé, bois roussi
_FIXE = ("ladder", "echelle", "trapdoor", "portillon", "gate", "garde_corps", "escalier", "rampe", "ascenseur")
PALIERS = (0.50, 0.80, 1.05)                                                                           # noir, gris, voile : part du rayon


def _foyers(v, A, y0, y1):
    """Un foyer par étage de la boîte A (genres [y, z, x]) : [(sol, plafond, z, x, distances par les pièces, surface)]. Le feu part du milieu de la plus grande pièce et passe par les portes."""
    passe = ~np.isin(A, ("plein", "demi", "marche", "vitre", "rien"))
    dur = np.isin(A, PORTEUR)
    H, P, L = A.shape
    sols = []
    for j in range(H - 2):
        m = (dur[j] if j else dur[0] | (A[0] == "rien")) & passe[j + 1] & passe[j + 2]
        sols.append((int(m.sum()), j, m))
    plus = max([n for n, _, _ in sols], default=0)
    pris = []
    for n, j, m in sorted(sols, key=lambda t: (-t[0], t[1])):
        if n >= max(6, 0.3 * plus) and all(abs(j - k) >= 3 for k, _ in pris):
            pris.append((j, m))
    r = []
    pris.sort(key=lambda t: t[0])
    for q, (j, m) in enumerate(pris):
        haut = pris[q + 1][0] if q + 1 < len(pris) else H
        vus, piece = np.zeros(m.shape, bool), None
        for z, x in np.argwhere(m):                                  # plus grande pièce de l'étage
            if vus[z, x]:
                continue
            c, file = [], [(int(z), int(x))]
            vus[z, x] = True
            while file:
                e = file.pop()
                c.append(e)
                for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    s = (e[0] + dz, e[1] + dx)
                    if 0 <= s[0] < P and 0 <= s[1] < L and m[s] and not vus[s]:
                        vus[s] = True
                        file.append(s)
            if piece is None or len(c) > len(piece):
                piece = c
        dans = np.zeros((P + 2, L + 2), bool)
        for z, x in piece:
            dans[z + 1, x + 1] = True
        prof, reste = np.zeros(dans.shape, np.int16), dans.copy()
        while reste.any():
            prof[reste] += 1
            reste &= _voisines(reste) == 4
        coeur = [(z, x) for z, x in piece if prof[z + 1, x + 1] >= max(1, prof.max() - 1)]
        z, x = coeur[int(v.alea.integers(len(coeur)))]
        libre = passe[j + 1] | (passe[j + 2] if j + 2 < H else False)
        d = np.full((P, L), np.inf)
        d[z, x] = 0
        tas_ = [(0.0, z, x)]
        while tas_:                                                  # plus court chemin dans l'air : la fumée contourne les murs
            t, a, b = heapq.heappop(tas_)
            if t > d[a, b]:
                continue
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    e = (a + da, b + db)
                    if (da or db) and 0 <= e[0] < P and 0 <= e[1] < L and libre[e] and (not (da and db) or libre[a, e[1]] and libre[e[0], b]):
                        n = t + (1.414 if da and db else 1.0)
                        if n < d[e]:
                            d[e] = n
                            heapq.heappush(tas_, (n, *e))
        r.append((j, haut, z, x, d, int(np.isfinite(d).sum())))
    return r


def incendie(v, x0, y0, z0, x1, y1, z1, force=0.6, suie=True, meubles=True):
    """Feu ancien dans une boîte (étage ou pièce). À chaque étage il part d'un foyer et s'éteint en fondu : noir au centre, gris, un voile sur les murs clairs, puis la matière d'origine ; le plafond
    et le haut des murs sont plus noirs que le bas, le sol ne l'est qu'autour du foyer. Une seule matière par palier, jamais une case seule : chaque case de suie en touche au moins deux autres.
    Vitres éclatées par fenêtres entières, meubles proches réduits en cendres ; le butin reste. force : étendue. suie : traînées sur la façade, au-dessus des fenêtres seulement."""
    x0, x1, y0, y1, z0, z1 = max(0, min(x0, x1)), min(v.l - 1, max(x0, x1)), max(-v.cave, min(y0, y1)), min(v.h - 1, max(y0, y1)), max(0, min(z0, z1)), min(v.p - 1, max(z0, z1))
    # boîte de travail : une case de plus tout autour (sol sous la boîte, façade devant les fenêtres), jamais modifiée hors des traînées
    ox, oy, oz = max(0, x0 - 1), max(-v.cave, y0 - 1), max(0, z0 - 1)
    ex, ey, ez = min(v.l - 1, x1 + 1), min(v.h - 1, y1 + 1), min(v.p - 1, z1 + 1)
    I = np.array(v.boite_vue(ox, oy, oz, ex, ey, ez))
    H, P, L = I.shape
    us, inv = np.unique(I, return_inverse=True)
    G = np.array([("rien" if int(i) == 0 else genre(int(i))) for i in us], object)[inv].reshape(I.shape)
    dedans = np.zeros(I.shape, bool)
    dedans[y0 - oy:y1 - oy + 1, z0 - oz:z1 - oz + 1, x0 - ox:x1 - ox + 1] = True
    A = np.where(dedans | (np.arange(H)[:, None, None] < y0 - oy), G, "plein")                      # au-delà de la boîte : comme un mur
    dur, vitre = np.isin(G, PORTEUR), G == "vitre"
    if not (dur & dedans).any():                                       # boîte donnée au ras des murs : on brûle aussi ce qui l'entoure
        dedans[:] = True
        A = G
    foyers = _foyers(v, A, y0, y1)
    if not foyers:
        return
    # ---- force de la suie sur chaque surface : 0 au foyer, 1 là où elle s'arrête
    U, N = np.full(I.shape, np.inf), _lisse(v, I.shape, 3.4)
    air = {}
    for sol, haut, fz, fx, d, surface in foyers:
        R = max(3.6, 1.22 * math.sqrt(min(1.0, force + 0.3) * surface / math.pi))
        air[sol] = (haut, d, R)
        for z, x in np.argwhere(np.isfinite(d)):
            top = sol + 1
            while top < haut and top < H and A[top, z, x] not in PORTEUR:
                top += 1
            for y in range(sol + 1, top):
                h = (y - sol - 1) / max(1, top - sol - 2)
                r = R * (0.50 + 0.50 * h)
                for b, a in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
                    if 0 <= b < P and 0 <= a < L and dur[y, b, a]:
                        U[y, b, a] = min(U[y, b, a], (d[z, x] + 0.5) / r)
            if top < H and dur[top, z, x]:
                U[top, z, x] = min(U[top, z, x], d[z, x] / (R * 1.04))
            if dur[sol, z, x]:
                U[sol, z, x] = min(U[sol, z, x], (d[z, x] + 0.2) / max(4.0, 0.58 * R))
    for y in range(H):                                                 # sous un poteau ou un mur, le sol et le plafond suivent leurs voisins : la suie d'un poteau tient à quelque chose
        c = np.pad(U[y], 1, constant_values=np.inf)
        c = np.stack([c[2:, 1:-1], c[:-2, 1:-1], c[1:-1, 2:], c[1:-1, :-2]])
        cache = dur[y] & np.isinf(U[y]) & (np.isfinite(c).sum(0) >= 2)
        U[y][cache] = c.min(0)[cache]
    U = U + 0.10 * N
    facade = np.zeros(I.shape, bool)
    for y, z, x in np.argwhere(dur & np.isfinite(U)):
        facade[y, z, x] = any(_dehors(v, x + ox + dx, y + oy, z + oz + dz) for dx, dz in VEC.values())
    U[facade | ~dedans] = np.inf                                       # un mur de façade d'une seule épaisseur se voit de dehors : il ne noircit qu'autour de ses fenêtres
    # ---- fenêtres : entières ou éclatées, et leurs traînées dehors
    fen, vues = [], np.zeros(I.shape, bool)
    for y, z, x in np.argwhere(vitre & dedans):
        if vues[y, z, x]:
            continue
        c, file = [], [(int(y), int(z), int(x))]
        vues[y, z, x] = True
        while file:
            e = file.pop()
            c.append(e)
            for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                s = tuple(e[k] + q[k] for k in range(3))
                if all(0 <= s[k] < I.shape[k] for k in range(3)) and vitre[s] and dedans[s] and not vues[s]:
                    vues[s] = True
                    file.append(s)
        fen.append(c)
    for c in fen:
        u = np.inf
        for sol, (haut, d, R) in air.items():
            for y, z, x in c:
                if sol < y < haut:
                    u = min([u] + [d[z + dz, x + dx] / R for dx, dz in VEC.values() if 0 <= z + dz < P and 0 <= x + dx < L])
        if u > 1.0:
            continue
        if suie:
            for f, (dx, dz) in VEC.items():
                k = [e[2] if dz else e[1] for e in c]                  # le long de la façade
                n = {e[1] if dz else e[2] for e in c}
                if len(n) != 1 or not any(_dehors(v, e[2] + ox + dx * q, e[0] + oy, e[1] + oz + dz * q) for e in c for q in (1, 2)):
                    continue
                n, k0, k1, yb = n.pop(), min(k), max(k), max(e[0] for e in c)
                for q in (0, 1):                                       # le plan de la vitre et celui de devant
                    for t in range(k0 - 2, k1 + 3):
                        for y in range(min(e[0] for e in c), yb + 5):
                            p = (y, n + dz * q, t) if dz else (y, t, n + dx * q)
                            if not all(0 <= p[j] < I.shape[j] for j in range(3)) or not dur[p] or not _dehors(v, p[2] + ox + dx, p[0] + oy, p[1] + oz + dz):
                                continue
                            e = max(0, k0 - t, t - k1)
                            U[p] = min(U[p], (0.46 * e + 0.25 * (y - yb) if y > yb else 0.72 + 0.46 * (e - 1)) + 0.25 * min(1.0, u) + 0.05 * N[p])
        if v.alea.random() < 0.4 + force:
            for y, z, x in c:
                v.pose(x + ox, y + oy, z + oz, "air")
    # ---- paliers : une matière chacun ; pas de gris sur ce qui est déjà gris, pas de voile sur ce qui n'est pas clair
    T = np.zeros(I.shape, np.int8)
    T[U < PALIERS[2]], T[U < PALIERS[1]], T[U < PALIERS[0]] = 3, 2, 1
    bois = np.array([int(i) > 1 and any(t in B.base(int(i)).split(":")[1] for t in _BOIS) for i in us])[inv].reshape(I.shape)
    tissu = np.array([int(i) > 1 and any(t in B.base(int(i)) for t in _TISSU) for i in us])[inv].reshape(I.shape)
    cl = np.array([clarte(int(i)) if int(i) > 1 else 0 for i in us])[inv].reshape(I.shape)
    cube = G == "plein"
    T[(T == 3) & ~np.where(bois, (cl > 112) & ~tissu, (cl > 150) & cube)] = 0
    T[(T == 2) & ~bois & (cl < 118)] = 0
    T[~dur] = 0
    cote = np.zeros(I.shape, bool)
    for ax in (1, 2):
        for k in (1, -1):
            cote |= np.roll(np.pad(dur, 1), k, ax)[1:-1, 1:-1, 1:-1]
    for sol, *_ in foyers:                                             # un poteau entre un sol et un plafond noircis l'est de haut en bas, les autres restent nets
        for z, x in np.argwhere(dur[sol + 1] & ~cote[sol + 1]):
            y = sol + 1
            while y < H and dur[y, z, x] and not cote[y, z, x]:
                y += 1
            if y < H and T[sol, z, x] and T[y, z, x]:
                T[sol + 1:y, z, x] = np.where(T[sol + 1:y, z, x] == 1, 1, 2)
    vu = dur & np.isfinite(U)
    for _ in range(3):
        for k in (1, 2, 3):                                            # une case d'un palier au milieu d'un autre rejoint ses voisines
            seul = (T == k) & (_voisines(T == k) < 1)
            T[seul] = np.where(_voisines(T == 1)[seul] >= 2, 1, np.where(_voisines(T == 2)[seul] >= 1, 2, T[seul]))
        trou = vu & (T == 0) & (_voisines(T > 0) >= 4)
        T[trou & (cl >= 118)] = 2
    T[~_groupee(T > 0)] = 0
    for y, z, x in np.argwhere(T > 0):
        t, b, g = int(T[y, z, x]), bool(bois[y, z, x]), G[y, z, x]
        m = (CHARBON, CHARBON, ROUSSI)[t - 1] if b else (SUIE, SUIE_CLAIRE, VOILE)[t - 1]
        q = (x + ox, y + oy, z + oz)
        if g != "plein":
            p = B.decouper(B.NOMS[int(I[y, z, x])])[1]
            if g == "demi":
                m = avec(m.replace("_planks", "") + "_slab", type=p.get("type", "bottom"))
            else:
                m = avec(m.replace("_planks", "") + "_stairs", facing=p["facing"], half=p["half"])
        v.pose(*q, m)
    # ---- meubles, portes, plantes : ce qui était près du foyer
    for sol, (haut, d, R) in air.items():
        for z, x in np.argwhere(d < R * (0.45 + 0.6 * force)):
            for y in range(sol + 1, min(haut, H)):
                if not dedans[y, z, x]:
                    continue
                X, Y, Z = int(x) + ox, int(y) + oy, int(z) + oz
                i = v.lire(X, Y, Z)
                if i < 2:
                    continue
                g, n = genre(i), B.base(i)
                c = n.split(":")[1]
                if g in ("plante", "feuille"):
                    v.pose(X, Y, Z, "air")
                elif g != "objet" or n.startswith(("heraliz_loot", "heralisz_bunker")) or any(t in c for t in _FIXE):
                    continue
                elif "hinge" in B.DEFS[n]["p"]:
                    if d[z, x] < R * 0.6 * force:
                        enlever(v, X, Y, Z)
                elif meubles:
                    grand = "lit_" in c or "bed" in c or "canape" in c or "matelas" in c
                    enlever(v, X, Y, Z)
                    if genre(v.lire(X, Y - 1, Z)) == "plein" and v.libre(X, Y, Z) and (grand or v.alea.random() < 0.5):
                        v.pose(X, Y, Z, "d:jonchee[taille=%s]" % ("grand" if grand or d[z, x] < 0.35 * R else "moyen" if d[z, x] < 0.7 * R else "petit"))


def _dehors(v, x, y, z):
    return not v.dedans(x, y, z) or v.lire(x, y, z) == 0


# ------------------------------------------------------------------------------------------------ lierre et verdure
FEUILLES_LIERRE = ("dark_oak_leaves[persistent=true]", "oak_leaves[persistent=true]")


def _portes(v):
    return [tuple(e["p"]) for e in v.notes.get("entrees", [])]


def _peau(v, face, y0, y1, profondeur=99):
    """Case libre devant la façade, vue de dehors : {(u, y): (x, z, plein ?)} ; u = x pour une façade nord ou sud, z sinon."""
    dx, dz = VEC[face]
    ns = dz != 0
    U, N = (v.l, v.p) if ns else (v.p, v.l)
    A = v.a[y0 + v.cave:y1 + v.cave + 1]
    r = {}
    ordre = range(N - 1, -1, -1) if (dz > 0 or dx > 0) else range(N)
    for j in range(A.shape[0]):
        for u in range(U):
            p = 0
            for n in ordre:
                i = int(A[j, n, u] if ns else A[j, u, n])
                g = genre(i)
                if g in ("plein", "vitre", "demi", "marche"):
                    q = n + (dz if ns else dx)
                    if 0 <= q < N:
                        r[(u, y0 + j)] = ((u, q) if ns else (q, u)) + (g == "plein",)
                    break
                p += 1
                if p > profondeur:
                    break
    return r


def lierre(v, face="south", densite=0.4, y0=1, y1=None, feuilles=None, monte=True, descend=True, profondeur=99, laisser_vitres=0.7, epais=0.45, pendants=True):
    """Lierre par grandes langues de lianes : elles montent du sol en s'amincissant et retombent du bord du toit (on peut y grimper). Portes et entrées dégagées.
    face : "south", "north", "east", "west", "tout" ou une liste. densite 0 à 1 : part de la façade prise. epais : part de feuillage dans le cœur. profondeur : ne va pas au-delà de ce retrait."""
    if face == "tout" or not isinstance(face, str):
        for f in (VEC if face == "tout" else face):
            lierre(v, f, densite, y0, y1, feuilles, monte, descend, profondeur, laisser_vitres, epais, pendants)
        return
    feuilles = feuilles or FEUILLES_LIERRE[0]
    P = _peau(v, face, y0, (y1 if y1 is not None else v.h - 1), profondeur)
    if not P:
        return
    a = v.alea
    us = sorted({u for u, _ in P})
    u0, u1 = us[0], us[-1]
    haut = {u: max(y for w, y in P if w == u) for u in us}
    H = max(haut.values()) - y0 + 1
    force = {}

    def langue(u, y, sens, longueur, large):
        """Une langue qui part de (u, y) et s'étend de `longueur` vers le haut (sens 1) ou le bas (-1), en ondulant et en s'amincissant."""
        derive, ph, am = a.uniform(-0.18, 0.18), a.uniform(0, 6.28), a.uniform(0.6, 1.8)
        for k in range(int(longueur)):
            t = k / max(1, longueur)
            c = u + derive * k + am * math.sin(k * 0.35 + ph) * min(1, k / 5)
            w = large * (1 - t) ** 0.6 + 0.35
            yy = y + sens * k
            for q in range(int(c - w - 1), int(c + w + 2)):
                d = abs(q - c) / w
                if d < 1.0:
                    s = (1 - d) * (1 - 0.55 * t) + a.normal() * 0.07
                    if s > force.get((q, yy), 0):
                        force[(q, yy)] = s
    surface = 0
    voulu = densite * len(P) * 0.62
    essais = 0
    while surface < voulu and essais < 90:
        essais += 1
        u = a.uniform(u0, u1)
        bas_ = monte and (not descend or a.random() < 0.58)
        L_ = H * a.uniform(0.25, 0.5 + 0.55 * densite) if bas_ else min(H * 0.8, a.uniform(3, 5 + 12 * densite))
        w = a.uniform(1.6, 2.6 + 3.2 * densite)
        if bas_:
            langue(u, y0, 1, L_, w)
        else:
            h = haut.get(int(u)) or max(haut.values())
            langue(u, h, -1, L_, w)
        surface = sum(1 for k in force if k in P)
    dos = OPP[face]
    dx, dz = VEC[face]
    portes = _portes(v)
    poses = {}
    for (u, y), s in force.items():
        q = P.get((u, y))
        if q is None:
            continue
        x, z, plein = q
        if not v.dedans(x, y, z) or v.lire(x, y, z) > 1:
            continue
        if any(abs(x - p[0]) <= 2 and abs(z - p[2]) <= 3 and p[1] - 1 <= y <= p[1] + 2 for p in portes):
            continue
        m = v.lire(x - dx, y, z - dz)
        if not plein:                                                # une vitre se couvre avec sa colonne, jamais au hasard
            a.random()                                                # tirage gardé : la suite du bâtiment ne change pas
            if genre(m) != "vitre" or s < 0.10 + 0.40 * laisser_vitres:
                continue
            c = "liane"
        elif "door" in B.NOMS[m] or "porte" in B.NOMS[m]:
            continue
        else:
            c = "liane"                                              # plus de cœur en cubes de feuilles : le lierre reste contre le mur
        poses[(x, y, z)] = c
    lat = lambda p: ((p[0], p[1] + 1, p[2]), (p[0], p[1] - 1, p[2]), (p[0] + dz, p[1], p[2] + dx), (p[0] - dz, p[1], p[2] - dx))  # noqa: E731
    for _ in range(2):                                               # pas de cube de feuilles isolé : une touffe a au moins deux voisines
        for p in [p for p, c in poses.items() if c == "feuille" and sum(poses.get(q) == "feuille" for q in lat(p)) < 2]:
            poses[p] = "liane"
    for _ in range(2):                                               # une liane seule ne tient à rien et fait une tache : elle prolonge celle du dessus ou du dessous (on peut donc y grimper)
        for p in [p for p in poses if not any((p[0], p[1] + k, p[2]) in poses for k in (1, -1)) and sum(q in poses for q in lat(p)) < 2]:
            del poses[p]
    for p, c in poses.items():
        v.pose(*p, feuilles if c == "feuille" else "vine[%s=true]" % dos)
    if pendants:                                                     # sous le feuillage qui finit : une liane qui pend
        for (x, y, z), c in poses.items():
            if c == "feuille" and (x, y - 1, z) not in poses and v.dedans(x, y - 1, z) and v.lire(x, y - 1, z) == 0 and y > 2 and a.random() < 0.35:
                for k in range(1, int(a.integers(2, 5))):
                    if v.dedans(x, y - k, z) and v.lire(x, y - k, z) == 0 and genre(v.lire(x - dx, y - k, z - dz)) == "plein":
                        v.pose(x, y - k, z, "vine[%s=true]" % dos)
                    else:
                        break


def verdure(v, x0, y0, z0, x1, y1, z1, densite=0.35, mousse="moss_block", arbustes=0.06, portee=4):
    """La nature entre près des ouvertures et sous les trous : un coussin de mousse, puis une couche qui s'amincit jusqu'au sol d'origine ; fougères, herbes et petits arbustes dans le coussin.
    Pas de tache seule : chaque case de mousse en touche au moins deux autres. Ne touche ni aux meubles ni au butin."""
    x0, x1, z0, z1 = max(0, min(x0, x1)), min(v.l - 1, max(x0, x1)), max(0, min(z0, z1)), min(v.p - 1, max(z0, z1))
    y0, y1 = max(-v.cave + 1, y0), min(v.h - 2, y1)
    a = v.alea
    F = (z1 - z0 + 1, x1 - x0 + 1)
    fine = mousse == "moss_block"
    for y in range(y0, y1 + 1):
        n = _lisse(v, F, 3.6)
        m = n >= np.quantile(n, 1 - min(1, densite * 1.5))
        for z, x in np.argwhere(m):
            X, Z = int(x) + x0, int(z) + z0
            m[z, x] = v.lire(X, y + 1, Z) == 1 and g_de(v, X, y, Z) == "plein" and not any(t in B.base(v.lire(X, y, Z)) for t in ("glass", "gravel", "dirt", "_log", "_wood")) and _eclaire(v, X, y + 1, Z, portee)
        pris = _groupee(m)
        if not pris.any():
            continue
        coeur = _groupee(pris & (_voisines(pris) == 4)) if fine else pris       # le bord de la nappe n'est qu'un tapis
        touffes = set()
        for z, x in np.argwhere(pris):
            X, Z = int(x) + x0, int(z) + z0
            r = a.random()
            if not coeur[z, x]:
                v.pose(X, y + 1, Z, "moss_carpet")
                continue
            if fine and v.dedans(X, y - 1, Z) and v.lire(X, y - 1, Z) == 1:       # plancher d'un seul bloc : la mousse reste dessus, le plafond de la pièce du dessous garde sa matière
                autour = [(X + i, Z + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
                if r < 0.30 and not any(q in touffes for q in autour) and all(g_de(v, i, y + 1, j) in ("vide", "plante") for i, j in autour):
                    touffe_sol(v, X, y + 1, Z)
                    touffes.add((X, Z))
                else:
                    v.pose(X, y + 1, Z, "moss_carpet")
                continue
            v.pose(X, y, Z, mousse)
            if r < arbustes and g_de(v, X, y + 2, Z) == "vide":
                v.pose(X, y + 1, Z, ("azalea", "oak_sapling", "azalea", "jungle_sapling")[int(a.integers(4))])
            elif r < 0.24:
                v.pose(X, y + 1, Z, "fern")
            elif r < 0.50:
                v.pose(X, y + 1, Z, "grass")


def _eclaire(v, x, y, z, portee):
    """Voit-on le ciel ou une ouverture (case jamais posée, dehors) à moins de `portee` blocs ?"""
    k = y
    while k < v.h and v.lire(x, k, z) < 2:
        k += 1
    if k >= v.h:
        return True
    for dx, dz in VEC.values():
        for n in range(1, portee + 1):
            q = (x + dx * n, y, z + dz * n)
            if not v.dedans(*q) or v.lire(*q) == 0:
                return True
            if v.lire(*q) > 1 and genre(v.lire(*q)) not in ("plante", "objet"):
                break
    return False


# ------------------------------------------------------------------------------------------------ arbres
def petit_arbre(v, x, y, z, alea=None, sortes=("chene",), haut=9, face=None, houppier=False):
    """Un petit arbre modelé (`_arbres3d`), pied en (x, y, z) sur un bloc plein : formes de moins de `haut` blocs, de préférence dans les espèces données. face : côté vers lequel il penche.
    houppier : une forme sans tronc si l'équipe des arbres en a livré une. Rend faux si la place manque ou si aucune forme ne va."""
    import _arbres3d as T
    a = alea if alea is not None else v.alea
    if houppier and "houppier" in T.FICHES:
        sortes = ("houppier",)
    L = [(e, i) for e in sortes if e in T.FICHES for i, f in enumerate(T.FICHES[e]) if f["hauteur"] <= haut]
    if not L or not v.dedans(x, y - 1, z) or genre(v.lire(x, y - 1, z)) != "plein":
        return False
    q = {"north": 0, "east": 1, "south": 2, "west": 3}.get(face)
    for i in a.permutation(len(L)):
        e, f = L[int(i)]
        if T.arbre(v, x, y, z, e, f, int(a.integers(4)) if q is None else q):
            return True
    return False


ESSENCES = {"chene": dict(bois="dark_oak_wood", mousse="mangrove_wood", feuilles=("oak_leaves", "oak_leaves", "dark_oak_leaves"), branche="andesite_wall"),
            "figuier": dict(bois="acacia_wood", mousse="mangrove_wood", feuilles=("jungle_leaves", "jungle_leaves", "dark_oak_leaves"), branche="mud_brick_wall"),
            "platane": dict(bois="acacia_wood", mousse="oak_wood", feuilles=("birch_leaves", "birch_leaves", "oak_leaves"), branche="andesite_wall"),
            "mort": dict(bois="acacia_wood", mousse="mangrove_wood", feuilles=(), branche="andesite_wall")}


def _axe(d):
    k = max(range(3), key=lambda i: abs(d[i]))
    return "xyz"[k]


class Arbre:
    """Bois et feuilles d'un arbre, posés à la fin : le bois d'abord, les feuilles seulement là où c'est libre."""

    def __init__(self, v, essence="chene", percer=False):
        self.v, self.E, self.bois, self.feu, self.percer = v, ESSENCES[essence], {}, {}, percer
        self.houppiers = []
        self.a = v.alea

    def segment(self, p, q, r0, r1, plat=False, mousse=0.0):
        """Tronc ou branche de p à q, rayon r0 puis r1."""
        p, q = np.array(p, float), np.array(q, float)
        d = q - p
        L = float(np.linalg.norm(d)) or 1.0
        u = d / L
        ax = _axe(u)
        R = max(r0, r1) + 1
        lo, hi = np.floor(np.minimum(p, q) - R).astype(int), np.ceil(np.maximum(p, q) + R).astype(int)
        for y in range(lo[1], hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):
                for x in range(lo[0], hi[0] + 1):
                    c = np.array((x + .5, y + .5, z + .5)) - p
                    t = float(np.clip(c @ u, 0, L))
                    r = r0 + (r1 - r0) * t / L
                    if float(np.linalg.norm(c - u * t)) <= r:
                        m = self.E["mousse"] if mousse and self._bruit(x, y, z) < mousse else self.E["bois"]
                        self.bois[(x, y, z)] = avec(m, axis=ax)

    def _bruit(self, x, y, z):
        """Hasard lisse, par taches de 2 à 3 blocs, entre 0 et 1."""
        s = 0.0
        for k, (f, g) in enumerate(((0.9, 1.7), (0.47, 0.6))):
            s += math.sin(x * f + 1.3 * k) * math.cos(z * f * 0.9 + 0.7) * 0.5 + math.sin(y * f * g + x * 0.31 + z * 0.27) * 0.5
        return 0.5 + s / 4

    def brin(self, p, q):
        """Rameau d'un bloc d'épaisseur (murets d'écorce : fins)."""
        p, q = np.array(p, float), np.array(q, float)
        n = int(np.abs(q - p).max()) + 1
        for i in range(n + 1):
            c = tuple(int(math.floor(t)) for t in p + (q - p) * i / max(1, n))
            self.bois.setdefault(c, self.E["branche"] if abs(q[1] - p[1]) < 0.4 * np.abs(q - p).max() + 0.01 else avec(self.E["bois"], axis=_axe(q - p)))

    def touffe(self, c, rh=3.0, rv=1.6, plein=0.86, essence=0):
        """Feuillage au bout d'une branche : un houppier modelé (petit arbre de _arbres3d) planté sur le bois ; jamais de cubes de feuilles (refusés par le propriétaire, 24/12)."""
        if self.E["feuilles"]:
            self.houppiers.append((int(math.floor(c[0])), int(math.floor(c[1])), int(math.floor(c[2]))))
        return
        f = ()
        e = avec(f[essence % len(f)], persistent=True)
        a = self.a
        bord = [a.uniform(0.82, 1.12) for _ in range(8)]
        for y in range(int(-rv) - 1, int(rv) + 2):
            for z in range(int(-rh) - 1, int(rh) + 2):
                for x in range(int(-rh) - 1, int(rh) + 2):
                    t = math.atan2(z, x) / math.pi * 4 % 8
                    k = int(t)
                    rr = rh * (bord[k] * (1 - t + k) + bord[(k + 1) % 8] * (t - k))
                    d = math.sqrt((x * x + z * z) / rr ** 2 + (y / rv) ** 2)
                    if d > 1 or d > 0.7 and a.random() > plein:
                        continue
                    if y < 0 and d < 0.8 or 0 <= y and (x * x + z * z) / rr ** 2 + ((y + 1) / rv) ** 2 <= 0.8:       # creux : ni feuille dans la feuille
                        continue
                    self.feu.setdefault((int(c[0]) + x, int(c[1]) + y, int(c[2]) + z), e)

    def lianes(self, part=0.12, long=5):
        """Lianes et mousse qui pendent sous le feuillage et les branches."""
        v, a = self.v, self.a
        for (x, y, z) in list(self.feu) + list(self.bois):
            if a.random() < part and (x, y - 1, z) not in self.feu and (x, y - 1, z) not in self.bois and v.dedans(x, y - 1, z) and v.lire(x, y - 1, z) < 2:
                v.pose(x, y - 1, z, "d:mousse_pendante")

    def poser(self, par_dessus=False):
        v = self.v
        for (x, y, z), e in self.bois.items():
            if v.dedans(x, y, z) and (par_dessus or self.percer or v.lire(x, y, z) < 2 or genre(v.lire(x, y, z)) in ("feuille", "plante")):
                v.pose(x, y, z, e)
        pris = []
        for x, y, z in sorted(self.houppiers, key=lambda q: -q[1]):  # du haut vers le bas, sans les serrer
            if any(abs(x - a) + abs(z - c) < 4 and abs(y - b) < 5 for a, b, c in pris):
                continue
            for dx, dy, dz in ((0, 0, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 2, 0)):
                p = (x + dx, y + dy, z + dz)
                if v.dedans(*p) and v.lire(*p) < 2 and v.dedans(p[0], p[1] + 1, p[2]) and v.lire(p[0], p[1] + 1, p[2]) < 2:
                    v.pose(*p, avec(self.E["bois"], axis="y"))
                    if petit_arbre(v, p[0], p[1] + 1, p[2], self.a, houppier=True):
                        pris.append(p)
                        break


def _base(d):
    """Repère d'une direction : (u, côté horizontal, haut)."""
    u = np.array(d, float)
    u /= np.linalg.norm(u)
    c = np.cross(u, (0, 1, 0))
    c = np.array((1.0, 0, 0)) if np.linalg.norm(c) < 1e-3 else c / np.linalg.norm(c)
    return u, c, np.cross(c, u)


def arbre_couche(v, depart, arrivee, diametre=3, essence="chene", cime=0.62, racines=True, feuillage=1.0, percer=True, marches="spruce_slab", mousse=0.35, degager=3, lianes=0.05, bouts=True, feuilles=False, houppier=True):
    """Arbre géant tombé : `depart` = souche arrachée (centre du tronc), `arrivee` = bout du tronc marchable ; le houppier s'ouvre après `cime` (part de la longueur). Dessus plat d'au moins 2 blocs,
    pente d'un bloc au plus à la fois ; `marches` : planches clouées en demi-bloc dans la montée (None : rien). percer : traverse murs et planchers et dégage `degager` blocs au-dessus du passage.
    feuillage : nombre de branches de la cime (1 : normal). Tombé depuis vingt ans : branches nues, mousse et lianes ; feuilles=True remettrait des cubes de feuilles (refusés par le propriétaire le 24/12).
    Rend la ligne du dessus [(x, y où l'on marche, z)], pour raccorder les planchers."""
    A = Arbre(v, essence, percer)
    if not feuilles:
        A.E = dict(A.E, feuilles=())
    a = v.alea
    p, q = np.array(depart, float) + .5, np.array(arrivee, float) + .5
    d = q - p
    L = float(np.linalg.norm(d))
    u, cote, _ = _base(d)
    R0 = diametre / 2.0
    lo = abs(d[0]) >= abs(d[2])                                      # sens principal au sol
    n = int(round(abs(d[0]) if lo else abs(d[2])))
    s = 1 if (d[0] if lo else d[2]) > 0 else -1
    ligne = []
    prec = None
    larg_ = max(2, diametre)
    passage = {}
    for i in range(n + 1):
        t = i / max(1, n)
        c = p + d * t
        r = R0 * (1 - 0.30 * max(0.0, t - 0.25))
        haut_ = int(math.floor(c[1] + R0 * 0.55))                    # dessus du tronc (dernière rangée pleine)
        if prec is not None:
            haut_ = max(prec - 1, min(prec + 1, haut_))
        prec = haut_
        f = c[2] if lo else c[0]
        w = larg_ if t < 0.55 else max(2, larg_ - 1)
        g0 = int(math.floor(f - w / 2 + 0.5))
        rangs = max(1, int(round(2 * r)))
        for k in range(rangs):
            y = haut_ - k
            ret = 0 if k == 0 or k < rangs - 1 else (1 if w > 2 else 0)
            for j in range(g0 + ret, g0 + w - ret):
                P = (int(math.floor(c[0])), y, j) if lo else (j, y, int(math.floor(c[2])))
                m = A.E["mousse"] if mousse and A._bruit(*P) < mousse else A.E["bois"]
                A.bois[P] = avec(m, axis="x" if lo else "z")
        if diametre >= 4:                                            # flancs arrondis
            for j in (g0 - 1, g0 + w):
                for k in range(1, rangs - 1):
                    P = (int(math.floor(c[0])), haut_ - k, j) if lo else (j, haut_ - k, int(math.floor(c[2])))
                    A.bois[P] = avec(A.E["bois"], axis="x" if lo else "z")
        m = g0 + w // 2
        ligne.append((int(math.floor(c[0])), haut_ + 1, m) if lo else (m, haut_ + 1, int(math.floor(c[2]))))
        for j in range(g0, g0 + w):
            passage[(int(math.floor(c[0])), j) if lo else (j, int(math.floor(c[2])))] = haut_ + 1
    # racines arrachées : disque de terre et bras qui rayonnent
    if racines:
        c = p - u * 0.6
        rr = R0 + 1.6 + diametre * 0.35
        for y in range(int(c[1] - rr) - 1, int(c[1] + rr) + 2):
            for z in range(int(c[2] - rr) - 2, int(c[2] + rr) + 3):
                for x in range(int(c[0] - rr) - 2, int(c[0] + rr) + 3):
                    e = np.array((x + .5, y + .5, z + .5)) - c
                    al = float(e @ u)
                    ra = float(np.linalg.norm(e - u * al)) * (1 + 0.18 * math.sin(3.1 * math.atan2(e[1], e @ cote) + 1.0))
                    if -1.7 < al < 0.75 and ra < rr * (1.0 if al > -0.8 else 0.72):
                        A.bois.setdefault((x, y, z), "rooted_dirt" if ra < rr * 0.7 else "mangrove_roots" if a.random() < 0.55 else "muddy_mangrove_roots")
        haut = np.cross(cote, u)
        for k in range(7 + diametre):
            t = 2 * math.pi * (k + a.uniform(-0.3, 0.3)) / (7 + diametre)
            v1 = cote * math.cos(t) + haut * math.sin(t) - u * a.uniform(0.15, 0.7)
            l1 = a.uniform(1.8, 3.4)
            A.brin(c + v1 * rr * 0.7, c + v1 * (rr * 0.7 + l1))
    # houppier : branches maîtresses qui s'ouvrent, coussins de feuilles au bout (houppier=False : aucune branche en cubes, la cime s'est brisée ; à garnir d'arbustes modelés)
    if feuillage > 0 and houppier:
        nb = int(round((5 + diametre) * feuillage))
        for k in range(nb):
            t = cime + (1 - cime) * (k + a.uniform(0.1, 0.9)) / nb
            c = p + d * t
            sg = 1 if k % 2 else -1
            an = a.uniform(0.5, 1.1)
            v1 = u * math.cos(an) + cote * sg * math.sin(an)
            v1[1] += a.uniform(-0.15, 0.55)
            l1 = a.uniform(4.5, 7.5) * (0.75 + diametre / 10)
            e = c + v1 * l1
            A.segment(c + cote * sg * R0 * 0.6 - np.array((0, 0.8, 0)), e, 0.75, 0.45)
            for m_ in range(2):
                f = e + (v1 * a.uniform(0.5, 2.0) + cote * a.uniform(-2, 2) + np.array((0, a.uniform(-0.5, 1.6), 0)))
                A.brin(e, f)
                A.touffe(f, a.uniform(2.3, 3.4), a.uniform(1.2, 1.9), essence=k)
        if bouts:
            for k in range(3):                                       # le bout du tronc finit en éventail
                an = (k - 1) * 0.55 + a.uniform(-0.15, 0.15)
                v1 = u * math.cos(an) + cote * math.sin(an) + np.array((0, 0.25, 0))
                e = q + v1 * a.uniform(4, 6.5)
                A.segment(q, e, 0.8, 0.45)
                A.touffe(e, a.uniform(2.6, 3.6), a.uniform(1.4, 2.0), essence=k)
    if percer:                                                       # le passage : tout ce qui gêne au-dessus du tronc est tombé
        for (x, z), y in passage.items():
            for k in range(degager):
                if v.dedans(x, y + k, z) and v.lire(x, y + k, z) != 0:
                    casser(v, x, y + k, z)
        A.feu = {k: e for k, e in A.feu.items() if not (k[0], k[2]) in passage or not 0 <= k[1] - passage[(k[0], k[2])] < degager}
        A.bois = {k: e for k, e in A.bois.items() if not (k[0], k[2]) in passage or not 0 <= k[1] - passage[(k[0], k[2])] < degager}
        vu = {k for x, y, z in ligne for k in [(x, y - 1, z)] if k in A.bois}      # une branche coupée par le passage ne flotte pas : on ne garde que ce qui tient au tronc
        pile = list(vu)
        while pile:
            x, y, z = pile.pop()
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for l_ in (-1, 0, 1):
                        k = (x + i, y + j, z + l_)
                        if k in A.bois and k not in vu:
                            vu.add(k)
                            pile.append(k)
        A.bois = {k: e for k, e in A.bois.items() if k in vu}
        A.feu = {k: e for k, e in A.feu.items() if any((k[0] + i, k[1] + j, k[2] + l_) in vu for i in range(-4, 5) for j in range(-3, 4) for l_ in range(-4, 5))}
    A.poser(par_dessus=percer)
    if marches:                                                      # demi-marches de planches dans la montée, pour ne pas sauter
        for i in range(len(ligne) - 1):
            (x, y, z), (x2, y2, z2) = ligne[i], ligne[i + 1]
            if y2 != y:
                b = (x, y, z) if y2 > y else (x2, y2, z2)
                for j in (-1, 0):
                    c = (b[0], b[1], b[2] + j) if lo else (b[0] + j, b[1], b[2])
                    if v.dedans(*c) and genre(v.lire(*c)) in ("vide", "plante") and genre(v.lire(c[0], c[1] - 1, c[2])) == "plein":
                        v.pose(*c, avec(marches, type="bottom"))
    if mousse:                                                       # tapis de mousse sur le dos du tronc
        for (x, z), y in passage.items():
            if v.dedans(x, y, z) and v.lire(x, y, z) < 2 and genre(v.lire(x, y - 1, z)) == "plein" and A._bruit(x, y + 7, z) < mousse:
                v.pose(x, y, z, "moss_carpet")
    if lianes:
        A.lianes(lianes)
    if feuillage > 0 and larg_ >= 3:                                 # rejets : de jeunes arbres ont poussé sur le tronc, au bord, sans jamais prendre le passage
        cote_ = 1
        i = 4 + int(a.integers(3))
        while i < len(ligne) - 3:
            x, y, z = ligne[i]
            m = larg_ - larg_ // 2 - 1 if cote_ > 0 else -(larg_ // 2)
            c = (x, y, z + m) if lo else (x + m, y, z)
            if all(v.dedans(c[0], c[1] + k, c[2]) and v.lire(c[0], c[1] + k, c[2]) < 2 for k in range(7)) and petit_arbre(v, *c, a, ("chene", "bouleau", "arbuste"), 9):
                cote_ = -cote_
                i += 7 + int(a.integers(4))
            else:
                i += 1
    return ligne


def arbre_geant(v, x, z, y=0, haut=32, diametre=4, essence="chene", contreforts=True, etages=3, large=1.0, percer=False, lianes=0.04, mousse=0.3, penche=(0.0, 0.0), premier=0.38):
    """Grand arbre debout : pied à contreforts, tronc qui s'affine, branches maîtresses par couronnes (`etages`), houppier en coussins légers. (x, z) = milieu du tronc, y = hauteur du sol (bloc plein).
    ATTENTION : houppier en cubes de feuilles, refusé par le propriétaire (24/12) ; pour tout arbre normal, `_arbres3d.arbre`. À n'utiliser que pour un géant sans modèle.
    premier : hauteur relative des premières grosses branches ; penche : décalage (x, z) du sommet. Rend la liste des bouts de branches."""
    A = Arbre(v, essence, percer)
    a = v.alea
    R = diametre / 2.0
    base = np.array((x + .5, y - 1.0, z + .5))
    som = base + np.array((penche[0], haut * 0.80 + 1, penche[1]))
    pts = [base, base + (som - base) * 0.4 + np.array((a.uniform(-0.8, 0.8), 0, a.uniform(-0.8, 0.8))), som]
    A.segment(pts[0], pts[1], R, R * 0.82, mousse=mousse)
    A.segment(pts[1], pts[2], R * 0.82, max(0.7, R * 0.42), mousse=mousse * 0.4)
    if contreforts:
        n = 4 + diametre // 2
        for k in range(n):
            t = 2 * math.pi * (k + a.uniform(-0.25, 0.25)) / n
            l, h = R + a.uniform(1.6, 2.8), a.uniform(2.5, 4.5) + diametre * 0.4
            for i in range(int(math.ceil((l - R) * 2)) + 1):
                rr = R - 0.4 + i * 0.5
                hh = h * max(0.0, 1 - (rr - R + 0.4) / (l - R + 0.5)) ** 1.6 + 0.6
                for j in range(int(round(hh)) + 1):
                    c = (int(math.floor(x + .5 + rr * math.cos(t))), y + j, int(math.floor(z + .5 + rr * math.sin(t))))
                    A.bois.setdefault(c, avec(A.E["mousse"] if A._bruit(*c) < mousse * 1.5 else A.E["bois"], axis="y"))
    bouts = []
    axe = lambda t: pts[0] + (pts[1] - pts[0]) * t / 0.4 if t < 0.4 else pts[1] + (pts[2] - pts[1]) * (t - 0.4) / 0.6  # noqa: E731
    for e in range(etages):
        t0 = premier + (0.97 - premier) * e / max(1, etages - 1) if etages > 1 else 0.8
        nb = 4 if e < etages - 1 else 3
        tour = a.uniform(0, 6.28)
        for k in range(nb):
            an = tour + 2 * math.pi * (k + a.uniform(-0.22, 0.22)) / nb
            c = axe(min(0.97, t0 + a.uniform(-0.05, 0.05)))
            port = haut * (0.36 - 0.16 * e / max(1, etages - 1)) * large * a.uniform(0.8, 1.15)
            mont = port * (0.35 + 0.35 * e / max(1, etages - 1)) + a.uniform(-0.6, 1.2)
            q1 = c + np.array((math.cos(an) * port * 0.55, mont * 0.42, math.sin(an) * port * 0.55))
            q2 = c + np.array((math.cos(an + 0.2) * port, mont, math.sin(an + 0.2) * port))
            r1 = max(0.62, R * (0.52 - 0.12 * e / max(1, etages - 1)))
            A.segment(c, q1, r1, r1 * 0.8)
            A.segment(q1, q2, r1 * 0.8, 0.5)
            bouts.append(tuple(q2))
            for m in range(3):
                f = q2 + np.array((a.uniform(-3, 3), a.uniform(-0.4, 2.4), a.uniform(-3, 3))) * (0.7 + port / 18)
                A.brin(q2, f)
                A.touffe(f, a.uniform(2.6, 3.8) * (0.8 + haut / 160), a.uniform(1.3, 2.1), essence=k + m)
            if port > 6:
                f = q1 + np.array((math.cos(an - 0.9), 0.35, math.sin(an - 0.9))) * a.uniform(3, 5)
                A.brin(q1, f)
                A.touffe(f, a.uniform(2.2, 3.0), 1.4, essence=k)
    A.touffe(som + np.array((0, 2, 0)), 3.6, 2.2, essence=1)
    A.brin(som, som + np.array((0, 2, 0)))
    A.poser(par_dessus=percer)
    if lianes:
        A.lianes(lianes)
    return bouts


def buisson(v, x, y, z, rayon=1.6, feuilles=None):
    """Buisson bas posé au sol (y = hauteur où l'on marche) : arbuste modelé s'il existe, sinon une azalée ; touffes d'herbe et fougères autour. Aucun cube de feuilles."""
    if not v.dedans(x, y, z) or v.lire(x, y, z) > 1 and genre(v.lire(x, y, z)) != "plante":
        return
    if not petit_arbre(v, x, y, z, v.alea, ("arbuste",), 4) and genre(v.lire(x, y - 1, z)) == "plein":
        v.pose(x, y, z, "azalea")
    for (a, c), d in _disque(v, x, z, rayon + 0.4).items():
        if (a, c) != (x, z) and v.dedans(a, y, c) and v.lire(a, y, c) < 2 and genre(v.lire(a, y - 1, c)) == "plein" and v.alea.random() < 0.75 - 0.3 * d:
            touffe_sol(v, a, y, c)


def touffe_sol(v, x, y, z, niveau=None):
    """Touffe d'herbe, de fougère ou de fleurs sur n'importe quel bloc plein (mince couche de terre et plante) ; y : hauteur où l'on marche."""
    a = v.alea
    v.pose(x, y, z, "d:couche_touffe[niveau=%d,sol=%s,plante=%s]" % (niveau or int(a.integers(1, 4)), "herbe" if a.random() < 0.7 else "litiere",
                                                                  ("herbe", "fougere", "fougere", "herbe", "fleur_jaune", "fleur_blanche")[int(a.integers(6))]))
