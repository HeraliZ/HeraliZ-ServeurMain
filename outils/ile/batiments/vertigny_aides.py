"""Aides de Vertigny (aucun bâtiment ici) : façades écrites par règle, plans en lettres, cages d'escalier, gaines d'ascenseur, toits techniques, friches, petits arbres, voitures sous la mousse.

Repère : celui de volume.py (façade principale au sud). Un étage = un plancher y ; on marche à y + 1. R = (x0, z0, x1, z1), coins compris."""
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _p in (str(ICI), str(ICI.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402,F401

import blocs as B  # noqa: E402
from blocs import avec  # noqa: E402,F401
from registre import batiment  # noqa: E402,F401
from volume import CONT, DROITE, GAUCHE, OPP, VEC, Volume, cellule  # noqa: E402,F401
import _arbres3d as A3  # noqa: E402
from _degats import (ESSENCES as _ESSENCES, Arbre, arbre_couche, arbre_geant, casser, debris, enlever, g_de, genre, incendie, lierre as _lierre, mur_ouvert, plancher_effondre, tas, toit_effondre,  # noqa: E402,F401
                     trou_toit, variantes, verdure, _disque)

ZONE = ("vertigny",)
for _n in ("couche_touffe", "couche_herbe", "couche_litiere"):        # contrôle de circulation : une couche d'herbe se marche sans sauter
    B.DEFS["heraliz_decors:" + _n]["dur"] = False


def lierre(v, face="south", densite=0.4, **k):
    """Lierre de _degats, presque tout en lianes : très peu de feuillage plein (le propriétaire n'aime pas les cubes de feuilles)."""
    k["epais"] = min(0.16, k.get("epais", 0.45) * 0.3)
    _lierre(v, face, densite, **k)


FEUILLE = {k: "%s_leaves[persistent=true]" % k for k in ("oak", "dark_oak", "jungle", "azalea", "birch", "spruce", "mangrove", "flowering_azalea", "acacia")}


# ------------------------------------------------------------------------------------------------ façades
def verdure(v, x0, y0, z0, x1, y1, z1, densite=0.35, arbustes=0.03, portee=4, **_):
    """La nature entre près des ouvertures et sous les trous : tapis de mousse et couches minces d'herbe POSÉS sur le plancher (jamais à la place d'un bloc : on verrait des carrés verts au plafond du dessous)."""
    from _degats import _eclaire
    x0, x1, z0, z1 = max(0, min(x0, x1)), min(v.l - 1, max(x0, x1)), max(0, min(z0, z1)), min(v.p - 1, max(z0, z1))
    y0, y1 = max(-v.cave + 1, y0), min(v.h - 2, y1)
    a = v.alea
    for y in range(y0, y1 + 1):
        m = v.taches((z1 - z0 + 1, x1 - x0 + 1), min(1, densite * 1.5), 2.6)
        for k, i in np.argwhere(m):
            x, z = x0 + int(i), z0 + int(k)
            if v.lire(x, y + 1, z) != 1 or g_de(v, x, y, z) != "plein" or not _eclaire(v, x, y + 1, z, portee):
                continue
            n = B.base(v.lire(x, y, z))
            if any(t in n for t in ("glass", "gravel", "_log", "_wood")):
                continue
            bord = not (0 < k < m.shape[0] - 1 and 0 < i < m.shape[1] - 1 and m[k - 1, i] and m[k + 1, i] and m[k, i - 1] and m[k, i + 1])
            u = a.random()
            if bord:
                if u < 0.6:
                    v.pose(x, y + 1, z, "moss_carpet")
            elif u < arbustes and g_de(v, x, y + 2, z) == "vide":
                v.pose(x, y, z, "rooted_dirt"); v.pose(x, y + 1, z, ("azalea", "oak_sapling")[int(a.integers(2))])
            else:
                v.pose(x, y + 1, z, "d:couche_touffe[niveau=1,sol=%s,plante=%s]" % ("herbe" if u < 0.7 else "litiere", "herbe" if a.random() < 0.6 else "fougere") if u < 0.5 else "d:couche_%s[niveau=1]" % ("herbe" if u < 0.8 else "litiere"))


def cote(R, c):
    """(face, longueur, u -> (x, z)) d'un côté de R ; u va de gauche à droite pour celui qui regarde la façade de dehors. c : s, n, e, o."""
    x0, z0, x1, z1 = R
    return {"s": ("south", x1 - x0 + 1, lambda u: (x0 + u, z1)), "n": ("north", x1 - x0 + 1, lambda u: (x1 - u, z0)),
            "e": ("east", z1 - z0 + 1, lambda u: (x1, z1 - u)), "o": ("west", z1 - z0 + 1, lambda u: (x0, z0 + u))}[c]


def bloc_vers(b, face):
    """Suffixes : « x/t » escalier renversé (corniche) contre le mur, « x/b » escalier à l'endroit, « x/f » tourné vers dehors, « x/d » tourné vers le mur, « x/h » dalle haute, « x/s » dalle basse."""
    if "/" not in b:
        return b
    n, k = b.split("/")
    if k == "t":
        return avec(n, facing=OPP[face], half="top")
    if k == "b":
        return avec(n, facing=OPP[face], half="bottom")
    if k == "f":
        return avec(n, facing=face)
    if k == "d":
        return avec(n, facing=OPP[face])
    return avec(n, type="top" if k == "h" else "bottom")


def facade(v, R, c, y0, y1, regle):
    """regle(u, n, y) -> rien, « bloc », ou {profondeur: bloc} (0 : au nu du mur, 1 : en saillie, -1 : derrière)."""
    face, n, pos = cote(R, c)
    nx, nz = VEC[face]
    for u in range(n):
        x, z = pos(u)
        for y in range(y0, y1 + 1):
            r = regle(u, n, y)
            if r is None:
                continue
            for d, b in (r.items() if isinstance(r, dict) else ((0, r),)):
                if b is not None:
                    X, Z = x + nx * d, z + nz * d
                    if v.dedans(X, y, Z):
                        v.pose(X, y, Z, bloc_vers(b, face))


def facades(v, R, y0, y1, regle, cotes="nsoe"):
    """La même règle sur plusieurs côtés : regle(u, n, y, c). Les angles sont peints par le dernier côté de la liste."""
    for c in cotes:
        facade(v, R, c, y0, y1, lambda u, n, y, c=c: regle(u, n, y, c))


def dedans(R, m=1):
    """R rétréci de m blocs."""
    return R[0] + m, R[1] + m, R[2] - m, R[3] - m


def boite(v, R, y0, y1, e):
    v.boite(R[0], y0, R[1], R[2], y1, R[3], e)


def fondations(v, R, e="smooth_stone", bas=None):
    """Murs et sol enterrés sous l'emprise."""
    v.boite(R[0], -v.cave if bas is None else bas, R[1], R[2], 0, R[3], e)


def vitres_cassees(v, x0, y0, z0, x1, y1, z1, part=0.12, taille=2.4, noms=("glass",)):
    """Pans de vitres tombés : par plaques irrégulières de plusieurs carreaux, jamais un par un au hasard."""
    s = v.boite_vue(x0, y0, z0, x1, y1, z1)
    ids = [int(i) for i in np.unique(s) if i > 1 and any(n in B.NOMS[int(i)] for n in noms)]
    if ids:
        m = np.isin(s, ids) & v.taches(s.shape, part, taille)
        s[m] = 1


# ------------------------------------------------------------------------------------------------ plans en lettres
TABLES = ("table", "bureau", "pupitre", "comptoir", "paillasse", "caisse_super")
ASSIS = ("chaise", "tabouret", "fauteuil_roulant")


def _case(e):
    """« nom@1>e » -> (genre, nom complet, hauteur, face ou None) ; l: conteneur, = bloc brut, sinon meuble."""
    e = e.strip()
    f, h = None, 0
    if ">" in e:
        e, f = e.split(">")
        f = {"n": "north", "s": "south", "e": "east", "o": "west"}.get(f, f)
    if "@" in e:
        e, h = e.split("@")
    e = e.strip()
    if e[0] == "=":
        return "bloc", e[1:], int(h), f
    if e.startswith("l:"):
        return "loot", e[2:], int(h), f
    return "prop", "heraliz_decors:" + e.split(":")[-1], int(h), f


def empreinte(g, n):
    if g == "loot":
        return sorted({(c[0], c[2]) for c in CONT[n]["cellules"]})
    if g == "prop":
        t = (B.PREVUS.get(n) or {}).get("taille") or [1, 1, 1]
        return [(i, -k) for k in range(t[2]) for i in range(t[0])]
    return [(0, 0)]


def plan(v, ox, oz, y, texte, leg=None, h=3, cloison="d:enduit_blanc", sol=None, porte="d:porte_motel", vitre="glass", lampe=None, vider=True, entrouvert=0.35, garde=None):
    """Plan en lettres posé sur un plancher y : une lettre = une case, première ligne au nord, coin nord-ouest en (ox, oz).
    espace : ne rien toucher ; . libre ; # cloison ; d porte ; _ passage ; i cloison vitrée ; % poteau ; * libre avec lampe au plafond ; autre lettre : meuble de la légende.
    garde(x, z) : faux hors du bâtiment (plans arrondis) : la case est sautée."""
    g = [l for l in texte.strip("\n").split("\n")]
    W = max(map(len, g))
    g = [l.ljust(W) for l in g]
    if garde:
        g = ["".join(c if garde(ox + x, oz + z) else " " for x, c in enumerate(l)) for z, l in enumerate(g)]
    car = lambda x, z: g[z][x] if 0 <= z < len(g) and 0 <= x < W else " "  # noqa: E731
    for z, l in enumerate(g):
        for x, c in enumerate(l):
            if c == " ":
                continue
            X, Z = ox + x, oz + z
            if sol and c != "s":
                v.pose(X, y, Z, sol)
            if vider:
                for k in range(1, h + 1):
                    v.pose(X, y + k, Z, "air")
            if c in "#d%":
                for k in range(1, h + 1):
                    v.pose(X, y + k, Z, cloison)
            elif c == "i":
                for k in range(1, h + 1):
                    v.pose(X, y + k, Z, vitre if k > 1 else cloison)
            elif c == "*" and lampe:
                v.pose(X, y + h, Z, lampe)
    vus = set()
    mur = lambda x, z: car(x, z) in "#di%" or v.dedans(ox + x, y + 1, oz + z) and genre(v.lire(ox + x, y + 1, oz + z)) in ("plein", "vitre")  # noqa: E731
    for z in range(len(g)):
        for x in range(W):
            if g[z][x] != "d" or (x, z) in vus:
                continue
            horiz = mur(x - 1, z) and mur(x + 1, z)
            dx, dz = (1, 0) if horiz else (0, 1)
            run = [(x, z)]
            while car(run[-1][0] + dx, run[-1][1] + dz) == "d":
                run.append((run[-1][0] + dx, run[-1][1] + dz))
            vus.update(run)
            face = ("south" if not mur(x, z + 1) else "north") if horiz else ("east" if not mur(x + 1, z) else "west")
            for i, (a, b) in enumerate(run):
                pas = (dx, dz) == VEC[DROITE[face]]
                q = i if pas else len(run) - 1 - i
                for k in (1, 2):
                    v.pose(ox + a, y + k, oz + b, "air")
                v.porte(ox + a, y + 1, oz + b, porte, face, "left" if q % 2 == 0 else "right", bool(v.alea.random() < entrouvert))
    if leg:
        _meubler(v, ox, oz, y, g, car, mur, leg)


def _meubler(v, ox, oz, y, g, car, mur, leg):
    """Range les meubles tout seuls : dos au mur, face au vide, chaises tournées vers leur table."""
    par = {}
    for z, l in enumerate(g):
        for x, c in enumerate(l):
            if c in leg:
                par.setdefault(c, []).append((x, z))
    tables = {q for c, l in par.items() if any(t in leg[c] for t in TABLES) for q in l}
    pris = set()                                                     # cases libres du plan qu'un grand meuble a prises
    for c in sorted(par, key=lambda k: any(t in leg[k] for t in ASSIS)):
        specs = [_case(e) for e in leg[c].split(" + ")]
        reste = set(par[c])
        for p in par[c]:
            if p not in reste:
                continue
            gen, nom, _, face = specs[0]
            emp = empreinte(gen, nom)
            mieux = None
            assis = any(t in nom for t in ASSIS) and "renvers" not in nom
            for f in ((face,) if face else ("south", "north", "east", "west")):
                for o in emp:
                    d = cellule((o[0], 0, o[1]), f)
                    a = (p[0] - d[0], p[1] - d[2])
                    cel = [(a[0] + cellule((q[0], 0, q[1]), f)[0], a[1] + cellule((q[0], 0, q[1]), f)[2]) for q in emp]
                    if not all(q in reste or car(*q) in ".*" and q not in pris and v.lire(ox + q[0], y + 1, oz + q[1]) == 1 for q in cel):
                        continue
                    n = -1.6 * sum(q not in reste for q in cel)      # une seule lettre suffit : le reste du meuble prend les cases libres voisines
                    av, ar = VEC[f], VEC[OPP[f]]
                    for q in cel:
                        r = (q[0] + ar[0], q[1] + ar[1])
                        if r not in cel:
                            n += 2.0 / len(cel) ** 0.5 if mur(*r) else 0
                        r = (q[0] + av[0], q[1] + av[1])
                        if r not in cel:
                            k = car(*r)
                            n += -4 if mur(*r) and k != "d" else 1 if k in ".*_d" else 0.1
                            if assis and r in tables:
                                n += 6
                        for s in (VEC[DROITE[f]], VEC[GAUCHE[f]]):
                            r = (q[0] + s[0], q[1] + s[1])
                            if r not in cel and car(*r) in "d_":
                                n -= 0.3
                    if mieux is None or n > mieux[0] + 1e-6:
                        mieux = (n, f, a, cel)
            if mieux is None:
                v.avis.append("plan : « %s » (%s) ne tient pas en %s, plancher %d" % (c, nom, p, y))
                reste.discard(p)
                continue
            _, f, a, cel = mieux
            pris |= set(cel) - reste
            reste -= set(cel)
            for gen, nom, hh, face in specs:
                X, Y, Z = ox + a[0], y + 1 + hh, oz + a[1]
                ff = face or f
                if gen == "loot":
                    v.conteneur(X, Y, Z, nom, ff)
                elif gen == "prop":
                    v.meuble(X, Y, Z, nom, ff)
                else:
                    n, pr = B.decouper(nom)
                    if "facing" in B.DEFS[n]["p"] and "facing" not in pr:
                        nom = B.ecrire(n, dict(pr, facing=ff))
                    v.pose(X, Y, Z, nom)


# ------------------------------------------------------------------------------------------------ circulations verticales
def cage(v, x, z, ys, sens="north", larg=1, mur=None, marche="d:beton_banche_escalier", palier="smooth_stone", porte=None, milieu=True, cote_porte=None, porte_vers=None):
    """Cage d'escalier à deux volées : (x, z) = coin nord-ouest de l'intérieur ; ys : planchers à desservir. La première volée monte vers `sens`, on entre du côté opposé.
    Intérieur : (2 larg + 1) en travers, longueur 2 + n1 (larg 1) avec n1 = moitié de la hauteur d'étage arrondie. Rend (largeur en x, longueur en z) de l'intérieur."""
    Hm = max(b - a for a, b in zip(ys, ys[1:]))
    n1m = (Hm + 1) // 2
    W, L = 2 * larg + (1 if milieu else 0), 1 + n1m + larg
    lx, lz = (W, L) if sens in ("north", "south") else (L, W)

    def pos(a, b):
        return {"north": (x + a, z + L - 1 - b), "south": (x + W - 1 - a, z + b), "east": (x + b, z + a), "west": (x + L - 1 - b, z + W - 1 - a)}[sens]
    y0, y1 = ys[0], ys[-1]
    if mur:
        v.boite(x - 1, y0, z - 1, x + lx, y1 + 3, z + lz, mur)
    v.vide(x, y0 + 1, z, x + lx - 1, y1 + 3, z + lz - 1)
    v.boite(x, y0, z, x + lx - 1, y0, z + lz - 1, palier)
    for i, (a0, a1) in enumerate(zip(ys, ys[1:])):
        H = a1 - a0
        n1, n2 = (H + 1) // 2, H - (H + 1) // 2
        for a in range(larg):
            for k in range(n1):
                X, Z = pos(a, 1 + k)
                v.pose(X, a0 + 1 + k, Z, avec(marche, facing=sens, half="bottom"))
            for k in range(n2):
                X, Z = pos(W - 1 - a, n1 - k)
                v.pose(X, a0 + n1 + 1 + k, Z, avec(marche, facing=OPP[sens], half="bottom"))
        for a in range(W):
            for b in range(n1 + 1, L):
                X, Z = pos(a, b)
                v.pose(X, a0 + n1, Z, palier)
            for b in range(0, n1 - n2 + 1):
                X, Z = pos(a, b)
                v.pose(X, a1, Z, palier)
        if milieu:                                                   # mur entre les deux volées
            for b in range(1, n1 + 1):
                X, Z = pos(larg, b)
                for y in range(a0 + 1 if i == 0 else a0, a1):
                    v.pose(X, y, Z, mur or palier)
    # portes à chaque palier
    if mur:
        for y in ys:
            a, b = (W // 2, -1)
            X, Z = pos(a, b)
            if cote_porte is not None:                               # porte sur le côté du palier : -1 à gauche, 1 à droite en montant
                X, Z = pos(-1 if cote_porte < 0 else W, 0)
            for k in (1, 2):
                v.pose(X, y + k, Z, "air")
            if porte:
                f = OPP[sens] if cote_porte is None else (GAUCHE[sens] if cote_porte < 0 else DROITE[sens])
                v.porte(X, y + 1, Z, porte, f, "left", bool(v.alea.random() < 0.5))
    return lx, lz


def gaine(v, x, z, ys, face="south", mur="light_gray_concrete", cabine=None, ouvertes=0.6, echelle="ladder", fond=2, sommet=4):
    """Gaine d'ascenseur 2 x 2 ((x, z) = coin nord-ouest de l'intérieur), murs autour, portes palières de 2 vers `face`, échelle d'inspection sur toute la hauteur : deuxième chemin entre les étages.
    cabine : plancher où la cabine est restée coincée (toit ouvert : on passe par le dessus)."""
    y0, y1 = ys[0] - fond, ys[-1] + sommet
    y0 = max(-v.cave, y0)
    v.boite(x - 1, y0, z - 1, x + 2, y1, z + 2, mur)
    v.vide(x, y0 + 1, z, x + 1, y1 - 1, z + 1)
    dx, dz = VEC[face]
    # case devant la porte, côté échelle
    if dz:
        zp = z + 1 if dz > 0 else z
        ports = [(x, zp + dz), (x + 1, zp + dz)]
        ech, fe = (x, zp), "east"
    else:
        xp = x + 1 if dx > 0 else x
        ports = [(xp + dx, z), (xp + dx, z + 1)]
        ech, fe = (xp, z), "south"
    for y in range(y0 + 1, y1 - 1):
        v.pose(ech[0], y, ech[1], avec(echelle, facing=fe))
    for n, y in enumerate(ys):
        ouv = n == 0 or v.alea.random() < ouvertes or n == len(ys) - 1
        for i, (a, b) in enumerate(ports):
            for k in (1, 2):
                v.pose(a, y + k, b, "air" if ouv or i == 0 and v.alea.random() < 0.35 else "d:panneau_polaire_gris")
    if cabine is not None:                                           # cabine : plancher et parois de tôle, trappe de toit ouverte
        a, b = (x + 1, z), (x + 1, z + 1)
        for q in (a, b) if dz else ((x, z + 1), (x + 1, z + 1)):
            v.pose(q[0], cabine, q[1], "d:tole_larmee")
            v.pose(q[0], cabine + 3, q[1], avec("d:tole_larmee_dalle", type="bottom"))
        q = b if dz > 0 else a if dz else ((x + 1, z + 1) if dx > 0 else (x, z + 1))
    return ech


# ------------------------------------------------------------------------------------------------ toits et friches
def toit_technique(v, R, y, sol="gravel", parapet=None, haut=1, cap=None, objets=("groupe_ventilation", "groupe_ventilation", "antenne_parabolique"), friche=0.35, garde=()):
    """Terrasse : gravier, acrotère, groupes de ventilation, antennes, et la nature qui s'y installe (friche : part couverte de mousse et d'herbe). garde : cases (x, z) à laisser libres."""
    x0, z0, x1, z1 = R
    v.boite(x0, y, z0, x1, y, z1, sol)
    if parapet:
        v.murs(x0, y, z0, x1, y + haut, z1, parapet)
        if cap:
            v.murs(x0, y + haut + 1, z0, x1, y + haut + 1, z1, avec(cap, type="bottom"))
    a = v.alea
    if friche:
        prairie(v, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y, friche)
    n = 0
    for o in objets:
        for _ in range(12):
            x, z = int(a.integers(x0 + 2, max(x0 + 3, x1 - 2))), int(a.integers(z0 + 2, max(z0 + 3, z1 - 2)))
            if (x, z) in garde or not v.libre(x, y + 1, z) or any(genre(v.lire(x + i, y + 1, z + j)) not in ("vide", "plante") for i in (-1, 0, 1) for j in (-1, 0, 1)):
                continue
            v.pose(x, y + 1, z, "d:" + o if "facing" not in B.DEFS["heraliz_decors:" + o]["p"] else avec("d:" + o, facing=("north", "east", "south", "west")[int(a.integers(4))]))
            n += 1
            break


def prairie(v, x0, z0, x1, z1, y, part=0.5, herbe=0.42, arbustes=0.02, mousse="moss_block"):
    """Friche sur un sol plein y : terre et herbes en couches fines, plus épaisses au cœur des taches (d:couche_touffe), un peu de mousse et de fougères. Aucun cube de feuilles."""
    a = v.alea
    F = (z1 - z0 + 1, x1 - x0 + 1)
    if F[0] < 1 or F[1] < 1:
        return
    t = v.taches(F, min(1, part), 3.4)
    c1, c2 = t & v.taches(F, 0.62, 3.0), t & v.taches(F, 0.34, 3.0)
    for k in range(F[0]):
        for i in range(F[1]):
            x, z = x0 + i, z0 + k
            if not t[k, i] or not v.dedans(x, y + 1, z) or g_de(v, x, y, z) != "plein" or v.lire(x, y + 1, z) > 1:
                continue
            bord = any(not (0 <= k + q < F[0] and 0 <= i + w < F[1] and t[k + q, i + w]) for q, w in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            n = 1 if bord else 1 + int(c1[k, i]) + int(c2[k, i])
            r = a.random()
            p = "herbe" if r < 0.72 else "fougere" if r < 0.97 else ("fleur_jaune", "fleur_blanche")[int(a.integers(2))]
            if r < arbustes:
                v.pose(x, y, z, "grass_block"); v.pose(x, y + 1, z, ("azalea", "oak_sapling")[int(a.integers(2))])
            elif bord and r > 0.8:
                v.pose(x, y + 1, z, "moss_carpet")
            else:
                v.pose(x, y + 1, z, "d:couche_touffe[niveau=%d,sol=%s,plante=%s]" % (n, "herbe" if a.random() < 0.8 else "litiere", p))


def _formes(haut, sortes=("chene", "hetre", "bouleau")):
    """[(espèce, numéro)] des arbres modelés dont la hauteur est proche de `haut` (à 2 blocs près, sinon la plus proche)."""
    l = [(abs(f["hauteur"] - haut), e, i) for e in sortes if e in A3.FICHES for i, f in enumerate(A3.FICHES[e])]
    m = min(q[0] for q in l)
    return [(e, i) for d, e, i in l if d <= max(m, 2)]


def petit_arbre(v, x, y, z, haut=8, sortes=("chene", "hetre", "bouleau"), **_):
    """Arbre modelé (batiments/_arbres3d.py) qui a poussé là, chêne, hêtre ou bouleau d'environ `haut` blocs ; y : première case libre, le pied sur un bloc plein. Rend vrai s'il a la place."""
    if not isinstance(sortes, (tuple, list)):
        sortes = ("chene", "hetre", "bouleau")
    l = _formes(haut, sortes)
    for t in v.alea.permutation(len(l)):
        e, forme = l[int(t)]
        n = A3.FICHES[e][forme]["troncs"]
        for k in range(n):                                           # un brin d'herbe ne gêne pas un tronc
            if v.dedans(x, y + k, z) and (genre(v.lire(x, y + k, z)) == "plante" or "couche_" in v.nom_de(x, y + k, z)):
                v.pose(x, y + k, z, "air")
        if genre(v.lire(x, y - 1, z)) != "plein":
            v.pose(x, y - 1, z, "rooted_dirt")
        if A3.arbre(v, x, y, z, e, forme, int(v.alea.integers(4))):
            return True
    return False


def arbuste(v, x, y, z):
    """Buisson modelé posé sur un bloc plein."""
    return "buisson" in A3.FICHES and A3.arbre(v, x, y, z, "buisson", int(v.alea.integers(len(A3.FICHES["buisson"]))), int(v.alea.integers(4)))


def geant(v, x, z, y=0, haut=34, d=4, essence="figuier", percer=False, etages=((0.60, 5, 10, 5), (0.92, 3, 6, 5)), basses=(), contreforts=True, mousse=0.45, lianes=0.10, tour=None, formes=(("chene", 5), ("chene", 3), ("chene", 5)), cime=("chene", 4)):
    """Arbre géant debout : pied à contreforts et tronc noueux en blocs d'écorce, branches maîtresses qui montent, et au bout de chacune un grand chêne modelé (_arbres3d) qui la prolonge : un houppier large, ajouré, léger.
    (x, z) : milieu du tronc, y : dernier bloc plein du sol. etages : (hauteur de départ le long du tronc 0 à 1, nombre, portée, montée) ; basses : branches à part [(angle en degrés 0 est 90 sud, hauteur, portée, montée, numéro de forme)].
    Rend [(x, y, z)] des pieds de houppier."""
    A = Arbre(v, essence, percer)
    A.E = dict(A.E, feuilles=())
    a = v.alea
    R, H = d / 2.0, haut - 13.0
    base = np.array((x + .5, y - 1.0, z + .5))
    mil = np.array((x + .5 + a.uniform(-0.9, 0.9), y + H * 0.45, z + .5 + a.uniform(-0.9, 0.9)))
    som = np.array((x + .5, y + H, z + .5))
    A.segment(base, mil, R, R * 0.86, mousse=mousse)
    A.segment(mil, som, R * 0.86, max(0.8, R * 0.46), mousse=mousse * 0.5)
    if contreforts:
        n = 5 + d // 2
        for k in range(n):
            t = 2 * math.pi * (k + a.uniform(-0.25, 0.25)) / n
            l, h = R + a.uniform(2.2, 3.6), a.uniform(3.0, 5.0) + d * 0.6
            for i in range(int(math.ceil((l - R) * 2)) + 1):
                rr = R - 0.4 + i * 0.5
                hh = h * max(0.0, 1 - (rr - R + 0.4) / (l - R + 0.5)) ** 1.7 + 0.6
                for j in range(-1, int(round(hh)) + 1):
                    c = (int(math.floor(x + .5 + rr * math.cos(t))), y + j, int(math.floor(z + .5 + rr * math.sin(t))))
                    A.bois.setdefault(c, avec(A.E["mousse"] if A._bruit(*c) < mousse else A.E["bois"], axis="y"))
    axe = lambda t: base + (mil - base) * t / 0.45 if t < 0.45 else mil + (som - mil) * (t - 0.45) / 0.55  # noqa: E731
    pieds = [(som, cime)]
    touffes = []
    q0 = a.uniform(0, 6.28) if tour is None else math.radians(tour)

    def maitresse(c, an, port, mont, r, forme):
        c1 = c + np.array((math.cos(an) * port * 0.5, mont * 0.22, math.sin(an) * port * 0.5))
        c2 = c + np.array((math.cos(an + 0.12) * port * 0.88, mont * 0.55, math.sin(an + 0.12) * port * 0.88))
        c3 = c + np.array((math.cos(an + 0.16) * port, mont, math.sin(an + 0.16) * port))
        A.segment(c, c1, r, r * 0.8, mousse=mousse * 0.6)
        A.segment(c1, c2, r * 0.8, 0.66)
        A.segment(c2, c3, 0.66, 0.6)
        g = c1 + np.array((math.cos(an - 0.8) * port * 0.35, mont * 0.4, math.sin(an - 0.8) * port * 0.35))      # une fourche nue, moussue
        A.brin(c1, g)
        pieds.append((c3, forme))
        touffes.extend((c1, c2, g))
    for e, (t0, nb, port, mont) in enumerate(etages):
        for k in range(nb):
            an = q0 + 0.6 * e + 2 * math.pi * (k + a.uniform(-0.14, 0.14)) / nb
            maitresse(axe(min(0.98, t0 + a.uniform(-0.05, 0.05))), an, port * a.uniform(0.88, 1.12), mont * a.uniform(0.85, 1.2), max(0.8, R * (0.46 - 0.10 * e)), formes[(k + e) % len(formes)])
    for an, h, port, mont, forme in basses:
        maitresse(axe(min(0.95, h / H)), math.radians(an), port, mont, max(0.95, R * 0.55), formes[forme % len(formes)])
    A.poser(par_dessus=percer)
    out = []
    for c, forme in sorted(pieds, key=lambda q: -math.hypot(q[0][0] - x, q[0][2] - z)):      # ceux du tour d'abord : leur feuillage reste entier
        p = tuple(int(math.floor(t)) for t in c)
        for k in range(3):                                           # le premier cube libre au-dessus du bois
            if v.dedans(p[0], p[1] + 1 + k, p[2]) and v.lire(p[0], p[1] + 1 + k, p[2]) < 2:
                if genre(v.lire(p[0], p[1] + k, p[2])) != "plein":
                    v.pose(p[0], p[1] + k, p[2], avec(A.E["bois"], axis="y"))
                if A3.arbre(v, p[0], p[1] + 1 + k, p[2], forme[0], forme[1] % len(A3.FICHES[forme[0]]), int(a.integers(4))) or petit_arbre(v, p[0], p[1] + 1 + k, p[2], 8):
                    out.append((p[0], p[1] + 1 + k, p[2]))
                break
    for c in touffes:                                                # rejets feuillus sur les grosses branches
        p = tuple(int(math.floor(t)) for t in c)
        for k in range(1, 4):
            if v.dedans(p[0], p[1] + k, p[2]) and v.lire(p[0], p[1] + k, p[2]) < 2 and genre(v.lire(p[0], p[1] + k - 1, p[2])) == "plein":
                arbuste(v, p[0], p[1] + k, p[2])
                break
    A.lianes(lianes)
    return out


GRIS = "acacia_log"                                                   # écorce grise : les branches en blocs qui partent d'un figuier modelé
if "gris" not in _ESSENCES:
    _ESSENCES["gris"] = dict(_ESSENCES["figuier"], bois=GRIS, mousse="mangrove_wood", feuilles=())


def figuier(v, x, y, z, troncons=3, quarts=0, percer=False):
    """Figuier géant modelé (pièces « geant » de _arbres3d) : haut d'environ 8 x troncons + 30, tronc de 5 de diamètre, couronne de 15 de rayon. (x, y, z) : case du milieu du pied, au-dessus du sol.
    percer : le tronc passe à travers planchers et murs. Le feuillage ne se pose que dans le vide."""
    if "geant" not in A3.FICHES:
        geant(v, x, z, y - 1, 8 * troncons + 32, 5, percer=percer, etages=((0.80, 6, 12, 4), (0.96, 3, 6.5, 6)))
        return
    for a, b, c, e in A3.figuier(troncons, quarts):
        p = (x + a, y + b, z + c)
        if v.dedans(*p) and (v.lire(*p) < 2 or genre(v.lire(*p)) == "plante" or percer and max(abs(a), abs(c)) <= 2 or b < 0):
            v.pose(*p, e)


def fenetres_boisees(v, R, ys, n=5, faces=("south", "north", "east", "west")):
    """De jeunes bouleaux ont pris racine derrière des vitres tombées et sortent en se penchant (jeune_bouleau de _arbres3d). R : nu extérieur des murs ; ys : planchers possibles."""
    if "jeune_bouleau" not in A3.FICHES:
        return 0
    a, mis, pris = v.alea, 0, []
    ordre = ("north", "east", "south", "west")
    avant = len(v.controler(False))
    for _ in range(260):
        if mis >= n:
            break
        f, y = faces[int(a.integers(len(faces)))], int(ys[int(a.integers(len(ys)))])
        dx, dz = VEC[f]
        u = int(a.integers(3, (R[2] - R[0] if dz else R[3] - R[1]) - 2))
        m = {"south": (R[0] + u, R[3]), "north": (R[0] + u, R[1]), "east": (R[2], R[1] + u), "west": (R[0], R[1] + u)}[f]
        for k in (2, 1, 3):                                          # le pied, un à trois blocs derrière la façade
            x, z = m[0] - dx * k, m[1] - dz * k
            if g_de(v, x, y, z) != "plein" or v.lire(x, y + 1, z) != 1 or any(abs(x - p) + abs(z - q) + abs(y - r) < 9 for p, r, q in pris):
                continue
            if all(v.lire(x + dx * i, y + j, z + dz * i) < 2 for i in range(1, k + 2) for j in (2, 3)):
                garde = v.a.copy()
                if A3.arbre(v, x, y + 1, z, "jeune_bouleau", int(a.integers(len(A3.FICHES["jeune_bouleau"]))), ordre.index(f)):
                    if len(v.controler(False)) > avant:                # il boucherait une pièce : on l'enlève
                        v.a[...] = garde
                        continue
                    pris.append((x, y, z)); mis += 1
                    break
    return mis


def jardiniere(v, cases, y, feuilles="oak", pend=2, terre="rooted_dirt", part=0.8):
    """Bac planté devenu sauvage : terre et feuillage bas ; retombe devant. cases : [(x, z, face vers le vide ou None)]."""
    a = v.alea
    for x, z, f in cases:
        v.pose(x, y, z, terre)
        if a.random() < part and v.dedans(x, y + 1, z) and v.lire(x, y + 1, z) < 2:
            v.pose(x, y + 1, z, ("azalea", "fern", "azalea", "grass", "flowering_azalea")[int(a.integers(5))])
        if f:
            dx, dz = VEC[f]
            for k in range(int(a.integers(0, pend + 1))):
                q = (x + dx, y - k, z + dz)
                if v.dedans(*q) and v.lire(*q) < 2 and genre(v.lire(x, y - k, z)) == "plein":
                    v.pose(*q, "vine[%s=true]" % OPP[f])


# ------------------------------------------------------------------------------------------------ rue
VOITURES = ("voiture_civile_1_verte", "voiture_civile_1_orange", "voiture_civile_1_rouge", "voiture_civile_1_jaune", "voiture_civile_5_bleue", "voiture_civile_5_orange", "voiture_civile_5_rouge",
            "voiture_civile_5_jaune", "bus_bleu", "bus_vert", "bus_rouge", "bus_jaune", "camionnette_verte", "camionnette_rouge", "camionnette_jaune", "pick_up")


def voiture(v, x, y, z, nom=None, face="south", vert=0.6):
    """Voiture abandonnée depuis vingt ans : herbes et fougères autour, lianes sur les flancs. (x, y, z) : son milieu, au sol."""
    a = v.alea
    nom = nom or VOITURES[int(a.integers(8))]
    if not v.conteneur(x, y, z, "vehicules_" + nom.replace("vehicules_", ""), face):
        return False
    c = [cellule(k, face) for k in CONT["vehicules_" + nom.replace("vehicules_", "")]["cellules"]]
    pris = {(q[0], q[2]) for q in c}
    bord = {(i + dx, j + dz) for i, j in pris for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - pris
    for i, j in sorted(bord):
        q = (x + i, y, z + j)
        if v.dedans(*q) and v.lire(*q) < 2 and (v.lire(q[0], y - 1, q[2]) == 0 or genre(v.lire(q[0], y - 1, q[2])) == "plein") and a.random() < vert:
            v.pose(*q, ("grass", "grass", "fern", "fern", "moss_carpet")[int(a.integers(5))])
    return True


def lampadaire(v, x, y, z, haut=5, face="south", allume=False, casse=False):
    """Réverbère de rue en trois morceaux ; casse : seulement le pied tordu."""
    if casse:
        v.pose(x, y, z, avec("d:lampadaire_casse", facing=face) if "facing" in B.DEFS["heraliz_decors:lampadaire_casse"]["p"] else "d:lampadaire_casse")
        return
    for k, n in enumerate(["u:lampadaire_pied"] + ["u:lampadaire_mat"] * (haut - 2) + ["u:lampadaire_tete" + ("_allumee" if allume else "")]):
        n_ = B.decouper(n)[0]
        v.pose(x, y + k, z, avec(n, facing=face) if "facing" in B.DEFS[n_]["p"] else n)


def corde_raide(v, p, q, fleche=1.5, plancher="spruce_slab", garde=True, trous=0.12, cable="chain"):
    """Passerelle de survivants : planches sur deux câbles, qui ploie au milieu ; p, q = (x, y où l'on marche, z) des deux bouts (même axe x ou z). Rend les cases du tablier."""
    lo = abs(q[0] - p[0]) >= abs(q[2] - p[2])
    n = abs(q[0] - p[0]) if lo else abs(q[2] - p[2])
    s = 1 if (q[0] - p[0] if lo else q[2] - p[2]) > 0 else -1
    out = []
    for i in range(n + 1):
        t = i / max(1, n)
        y2 = (p[1] + (q[1] - p[1]) * t - fleche * 4 * t * (1 - t)) * 2
        y2 = int(round(y2))                                          # hauteur de marche en demi-blocs
        c = int(round((p[2] if lo else p[0]) + ((q[2] - p[2]) if lo else (q[0] - p[0])) * t))
        a = (p[0] + s * i) if lo else (p[2] + s * i)
        yb, typ = (y2 - 1) // 2, "bottom" if (y2 - 1) % 2 == 0 else "top"
        for w in (0, 1):
            P = (a, yb, c + w) if lo else (c + w, yb, a)
            if not v.dedans(*P):
                continue
            if 2 < i < n - 2 and w == 1 and v.alea.random() < trous:
                continue
            v.pose(*P, avec(plancher, type=typ))
            for k in (1, 2):
                if v.dedans(P[0], yb + k, P[2]) and v.lire(P[0], yb + k, P[2]) != 0:
                    v.pose(P[0], yb + k, P[2], "air")
            out.append((P[0], yb, P[2], typ))
        if garde:                                                    # deux câbles porteurs de chaque côté, à hauteur de main
            for w in (-1, 2):
                P = (a, yb + 1, c + w) if lo else (c + w, yb + 1, a)
                if v.dedans(*P) and v.lire(*P) < 2:
                    v.pose(*P, avec(cable, axis="x" if lo else "z"))
    return out


def butin(v, l, y=None):
    """Pose une liste [(x, y, z, conteneur, face)] et signale ceux qui ne tiennent pas (v.avis)."""
    for x, yy, z, n, f in l:
        v.conteneur(x, yy, z, n, f)


def etages(depart, n, h):
    """Planchers : depart, depart + h, … (n étages)."""
    return [depart + i * h for i in range(n)]


# ------------------------------------------------------------------------------------------------ étages à moitié vides
def tient(v, x, y, z, nom, face="south"):
    """L'objet (« l:… » conteneur ou meuble) tient-il là, posé sur du plein, sans toucher à rien ?"""
    g, n, _, _ = _case(nom)
    if g == "loot":
        c = [cellule(k, face) for k in CONT[n]["cellules"]]
    else:
        t = (B.PREVUS.get(n) or {}).get("taille") or [1, 1, 1]
        c = [cellule((i, j, -k), face) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])]
    for a, b, d in c:
        if not v.dedans(x + a, y + b, z + d) or v.lire(x + a, y + b, z + d) != 1 or b == 0 and g_de(v, x + a, y - 1, z + d) != "plein":
            return False
    return True


def poser(v, x, y, z, nom, face="south"):
    """Pose un meuble ou un conteneur s'il tient (sans rien signaler sinon)."""
    if not tient(v, x, y, z, nom, face):
        return False
    g, n, _, _ = _case(nom)
    return v.conteneur(x, y, z, n, face) if g == "loot" else v.meuble(x, y, z, n, face)


def libres(v, R, y, marge_portes=1):
    """Cases libres d'un plancher y (posées en air, sol plein) à l'intérieur de R."""
    r = []
    for z in range(R[1], R[3] + 1):
        for x in range(R[0], R[2] + 1):
            if v.lire(x, y + 1, z) == 1 and v.lire(x, y + 2, z) == 1 and g_de(v, x, y, z) == "plein":
                r.append((x, z))
    return r


def _contre(v, x, y, z):
    """Faces possibles d'un objet posé là dos à un mur plein : [face]."""
    r = []
    for f, (dx, dz) in VEC.items():
        if genre(v.lire(x - dx, y, z - dz)) == "plein" and genre(v.lire(x - dx, y + 1, z - dz)) in ("plein", "vitre") and v.lire(x + dx, y, z + dz) == 1:
            r.append(f)
    return r


def semer(v, R, y, objets, au_mur=True, essais=40, ecart=0, eviter=()):
    """Pose chaque objet de la liste une fois, au hasard : contre un mur (dos au mur) ou au milieu ; laisse toujours un passage d'un bloc devant. Rend ce qui a été posé."""
    a = v.alea
    F = libres(v, R, y)
    if not F:
        return []
    out = []
    for nom in objets:
        for _ in range(essais):
            x, z = F[int(a.integers(len(F)))]
            if any(abs(x - q[0]) <= q[2] and abs(z - q[1]) <= q[2] for q in eviter):
                continue
            fs = _contre(v, x, y + 1, z) if au_mur else [("south", "north", "east", "west")[int(a.integers(4))]]
            if not fs:
                continue
            f = fs[int(a.integers(len(fs)))]
            dx, dz = VEC[f]
            if v.lire(x + dx, y + 1, z + dz) != 1 or any("door" in B.NOMS[v.lire(x + i, y + 1, z + j)] or "porte" in B.NOMS[v.lire(x + i, y + 1, z + j)] or "ladder" in B.NOMS[v.lire(x + i, y + 1, z + j)]
                                                         for i in (-1, 0, 1) for j in (-1, 0, 1)):
                continue
            if poser(v, x, y + 1, z, nom, f):
                out.append((x, z, nom, f))
                break
    return out


def cloisons(v, R, y, h, n=3, mur="d:enduit_blanc", eviter=None):
    """Quelques cloisons de bureau qui restent, ébréchées, avec leur passage : longues de 4 à 7, perpendiculaires aux murs."""
    a = v.alea
    x0, z0, x1, z1 = R
    for _ in range(n):
        for _ in range(20):
            hor = a.random() < 0.5
            l = int(a.integers(4, 8))
            c = [(x0 + i, int(a.integers(z0 + 2, max(z0 + 3, z1 - 1)))) for i in range(l)] if hor else [(int(a.integers(x0 + 2, max(x0 + 3, x1 - 1))), z0 + i) for i in range(l)]
            if hor:
                c = [(p[0], c[0][1]) for p in c]
                if a.random() < 0.5:
                    c = [(x1 - (p[0] - x0), p[1]) for p in c]
            else:
                c = [(c[0][0], p[1]) for p in c]
                if a.random() < 0.5:
                    c = [(p[0], z1 - (p[1] - z0)) for p in c]
            if all(v.lire(p[0], y + 1, p[1]) == 1 and v.lire(p[0], y + 2, p[1]) == 1 and g_de(v, p[0], y, p[1]) == "plein" for p in c) and \
                    all(v.lire(p[0] + i, y + 1, p[1] + j) in (0, 1) or genre(v.lire(p[0] + i, y + 1, p[1] + j)) in ("plein", "vitre") for p in c for i in (-1, 0, 1) for j in (-1, 0, 1)):
                break
        else:
            continue
        for i, p in enumerate(c):
            if i == 2 and l > 5:
                continue                                             # le passage
            hh = h if i < l - 2 else int(a.integers(1, h + 1))
            for k in range(1, hh + 1):
                v.pose(p[0], y + k, p[1], mur)


def colonnes(v, pts, y0, y1, e="smooth_stone"):
    for x, z in pts:
        for y in range(y0, y1 + 1):
            if v.lire(x, y, z) < 2 or genre(v.lire(x, y, z)) != "plein":
                v.pose(x, y, z, e)


# niveau de butin et nombre de conteneurs voulu par immeuble ; pièce « signature » façon salle d'archives : (x0, z0, x1, z1 : intérieur, plancher, thème, niveau, conteneurs, cloisons « nseo », portes [(x, z)])
BUTIN = {"vertigny_tour_miroir": (3, 40), "vertigny_administration": (3, 38), "vertigny_hotel": (2, 44), "vertigny_residence": (2, 42), "vertigny_briques": (2, 40), "vertigny_art_deco": (3, 42), "vertigny_banque": (3, 42), "vertigny_grand_magasin": (3, 44),
         "vertigny_parking": (3, 30), "vertigny_hopital": (3, 44), "vertigny_bibliotheque": (3, 34), "vertigny_cinema": (2, 28), "vertigny_chantier": (3, 36), "vertigny_tour_coupee": (3, 32), "vertigny_arbre": (3, 32), "vertigny_penche": (3, 16), "vertigny_metro": (3, 30)}
SIGNATURES = {"vertigny_tour_miroir": [(6, 21, 16, 27, 14, "archives", 3, 7, "ne", [(11, 20)])], "vertigny_banque": [(7, 19, 18, 29, 19, "archives", 4, 7, "ne", [(13, 18)])], "vertigny_art_deco": [(7, 18, 18, 31, 17, "archives", 3, 7, "ne", [(12, 17), (19, 24)])],
              "vertigny_hotel": [(5, 6, 15, 12, 16, "vetements", 2, 7, "", [])], "vertigny_residence": [(6, 7, 10, 12, 0, "garage", 2, 4, "", [])], "vertigny_briques": [(6, 14, 27, 22, 15, "atelier", 3, 8, "", [])],
              "vertigny_grand_magasin": [(5, 30, 26, 37, 21, "vetements", 3, 8, "", [])], "vertigny_parking": [(30, 7, 36, 12, 0, "garage", 3, 5, "osen", [(33, 13), (29, 9)])], "vertigny_hopital": [(6, 7, 16, 11, 10, "medicale", 4, 8, "", [])],
              "vertigny_bibliotheque": [(11, 7, 31, 23, -6, "archives", 3, 9, "", [])], "vertigny_cinema": [(21, 38, 29, 43, 6, "archives", 3, 5, "", [])], "vertigny_administration": [(12, 24, 39, 30, 12, "archives", 4, 9, "", [])],
              "vertigny_chantier": [(24, 12, 30, 19, 0, "atelier", 3, 5, "", [])], "vertigny_tour_coupee": [(7, 23, 19, 30, 11, "archives", 4, 7, "ne", [(12, 22), (20, 26)])], "vertigny_arbre": [(28, 19, 40, 23, 9, "archives", 3, 6, "", [])]}


def signature(v, x0, z0, x1, z1, y, theme, niveau, butin_, murs, portes):
    """Pièce pleine d'étagères du thème, une penchée, une au sol, une allée où l'on passe (batiments/_scenes.py) ; murs : cloisons à ajouter autour, portes : passages à y laisser."""
    from _scenes import archives
    for l in list(v.loot):
        if x0 <= l[0] <= x1 and z0 <= l[2] <= z1 and y < l[1] <= y + 3:
            enlever(v, *l[:3])
    for c, box in (("n", (x0 - 1, z0 - 1, x1 + 1, z0 - 1)), ("s", (x0 - 1, z1 + 1, x1 + 1, z1 + 1)), ("o", (x0 - 1, z0 - 1, x0 - 1, z1 + 1)), ("e", (x1 + 1, z0 - 1, x1 + 1, z1 + 1))):
        if c in murs:
            for z in range(box[1], box[3] + 1):
                for x in range(box[0], box[2] + 1):
                    for k in (1, 2, 3):
                        if genre(v.lire(x, y + k, z)) not in ("plein", "vitre"):
                            casser(v, x, y + k, z)
                            v.pose(x, y + k, z, "d:enduit_blanc")
    for x, z in portes:
        for k in (1, 2):
            casser(v, x, y + k, z)
            v.pose(x, y + k, z, "air")
        for i in range(-1, 2):                                       # rien devant la porte
            for j in range(-2, 3):
                for a, c in ((x + i, z + j), (x + j, z + i)):
                    if v.dedans(a, y + 1, c) and genre(v.lire(a, y + 1, c)) == "objet":
                        enlever(v, a, y + 1, c)
    archives(v, x0, y + 1, z0, x1 - x0 + 1, z1 - z0 + 1, theme, niveau=niveau, butin=butin_, vider=True)
    if theme in ("archives", "medicale"):                            # soubassement peint tout autour, puis des casiers contre les murs restés nus
        for z in range(z0 - 1, z1 + 2):
            for x in range(x0 - 1, x1 + 2):
                if (x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)) and v.nom_de(x, y + 1, z).split(":")[-1].split("[")[0] in ("enduit_blanc", "enduit_blanc_use", "white_concrete", "lambris_blanc", "calcite"):
                    v.pose(x, y + 1, z, "d:beton_peint_vert")
    l = {"archives": ["classeur_metal"] * 5 + ["classeur_ouvert"], "medicale": ["armoire_pharmacie"] * 3 + ["classeur_metal"], "vetements": ["portant_vetements"] * 3, "atelier": ["armoire_electrique", "etabli_outils"]}.get(theme, [])
    avant, garde = len(v.controler(False)), (v.a.copy(), list(v.loot))
    while l:                                                         # s'ils gênent le passage, on en met moins
        semer(v, (x0, z0, x1, z1), y, l)
        if len(v.controler(False)) <= avant:
            break
        v.a[...], v.loot = garde[0], list(garde[1])
        l = l[:len(l) // 2]


def fouiller(v, niveau, total):
    """La moitié du butin dans les meubles eux-mêmes (bureaux, classeurs, armoires, cuisines…) : des meubles à portée de main deviennent fouillables, le surplus de vieux conteneurs s'en va."""
    from _scenes import PERMIS, a_fouiller
    a = v.alea
    neufs = {n for n, c in CONT.items() if c.get("prop")}
    boite_ = v.notes.get("salle", {}).get("boite")
    prot = lambda l: bool(boite_) and all(boite_[i] <= l[i] <= boite_[i + 3] for i in range(3))  # noqa: E731
    vieux = [l for l in v.loot if l[3] not in neufs]
    trop = len(vieux) - max(total // 2, sum(map(prot, vieux)))
    if trop > 0:
        rang = {"t1": 0, "t2": 1}
        for l in sorted((l for l in vieux if not prot(l)), key=lambda l: (rang.get(l[3][:2], 5), a.random()))[:trop]:
            enlever(v, *l[:3])
    v.controler(False)
    vu = v.vu
    H, P, L = vu.shape

    def accessible(x, y, z):
        q = y + v.cave
        return any(0 <= z + j < P and 0 <= x + i < L and 0 <= q + k < H and vu[q + k, z + j, x + i] for k in (0, -1) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    F = {}
    for i in np.unique(v.a):
        i = int(i)
        if i > 1:
            n, pr = B.decouper(B.NOMS[i])
            if n.startswith("heraliz_decors:") and n[15:] in PERMIS and pr.get("case", "0") == "0":
                F[i] = (n[15:], pr.get("facing", "south"))
    C = []
    for y, z, x in np.argwhere(np.isin(v.a, list(F))):
        x, y, z = int(x), int(y) - v.cave, int(z)
        if not prot((x, y, z)) and accessible(x, y, z):
            C.append((x, y, z) + F[v.lire(x, y, z)])
    besoin = total - len(v.loot)
    pris = [l[:3] for l in v.loot]
    doux = {"toilettes", "poubelle_bureau", "machine_a_laver", "canape_use", "comptoir_accueil", "lavabo_colonne"}          # moins souvent
    for ecart in (5, 3, 2):
        for k in a.permutation(len(C)):
            if besoin <= 0:
                return
            x, y, z, n, f = C[k]
            if n in doux and a.random() < 0.8 or any(p[1] == y and abs(p[0] - x) + abs(p[2] - z) < ecart for p in pris):
                continue
            m = a_fouiller(n, max(1, min(4, niveau + (-1, 0, 0, 1)[int(a.integers(4))])), a)
            if not m or v.lire(x, y, z) < 2 or not v.nom_de(x, y, z).startswith("heraliz_decors:" + n):
                continue
            enlever(v, x, y, z)
            if v.conteneur(x, y, z, m.split(":")[-1], f):
                pris.append((x, y, z))
                besoin -= 1


def breches(v, o):
    """Dernier geste de chaque immeuble : pièce signature, ouvertures demandées par le plan de la ville ([[x, y où l'on marche, z, face, largeur, hauteur], …], repère du bâtiment), rien ne flotte, puis le butin
    se partage entre les vieux conteneurs et les meubles à fouiller."""
    for s in SIGNATURES.get(v.nom, ()):
        signature(v, *s)
    for q in o.get("raser", ()):                                     # pièces traversées par un arbre tombé : meubles et butin retirés en entier
        raser(v, *q)
    for x, y, z, f, l, h in o.get("breches", ()):
        mur_ouvert(v, x, y, z, f, l, h, gravats=False)
        debris(v, x + VEC[OPP[f]][0] * 2, y, z + VEC[OPP[f]][1] * 2, 0.8)
    flottants(v)
    v.notes["sol"] = "air"                                           # villes/vertigny.py prépare le sol au plus juste, sous les murs seulement
    if v.nom in BUTIN:
        fouiller(v, *BUTIN[v.nom])
    rebords(v)


def rebords(v, maxi=8):
    """Appuis de fenêtres cassées, bouts de corniche : quelques cases où l'on tiendrait debout mais où l'on n'entre pas. Ce ne sont pas des pièces : leur air redevient « rien »."""
    from scipy import ndimage as nd
    v.controler(False)
    A = v.a
    plein = np.array([i > 1 and genre(i) in ("plein", "demi") for i in range(int(A.max()) + 1)])
    t = np.zeros(A.shape, bool)
    t[1:-1] = (A[1:-1] == 1) & (A[2:] == 1) & plein[A[:-2]] & ~v.vu[1:-1]
    t[:v.cave + 1] = False
    lab, n = nd.label(t, np.array([[[0, 0, 0]] * 3, [[0, 1, 0], [1, 1, 1], [0, 1, 0]], [[0, 0, 0]] * 3]))
    if n:
        petit = np.bincount(lab.ravel()) <= maxi
        petit[0] = False
        A[petit[lab]] = 0


def flottants(v):
    """Enlève ce qui ne tient plus à rien : amas de blocs qui ne touchent ni le sol ni le reste du bâtiment, même en diagonale (le butin ne bouge pas)."""
    from scipy import ndimage as nd
    m = v.a > 1
    lab, n = nd.label(m, np.ones((3, 3, 3), int))
    tient = np.zeros(n + 1, bool)
    tient[np.unique(lab[:v.cave + 2])] = True
    if m[:v.cave + 2].any():
        for x, y, z, _ in v.loot:
            tient[lab[y + v.cave, z, x]] = True
        arbres = [int(i) for i in np.unique(v.a) if i > 1 and ":arbre_" in B.NOMS[int(i)]]     # un arbre modelé a des cases de feuillage qui ne se touchent pas : on n'y touche pas
        s = m & ~tient[lab] & ~np.isin(v.a, arbres)
        v.a[s] = 0
    # herbes et tapis de mousse restés en l'air
    for i in np.unique(v.a):
        i = int(i)
        c = B.base(i).split(":")[1] if i > 1 else ""
        if c.endswith("_carpet") or i > 1 and genre(i) == "plante" and c not in ("vine", "mousse_pendante", "lily_pad", "hanging_roots", "cobweb", "glow_lichen"):
            for y, z, x in np.argwhere(v.a[1:] == i):
                if v.a[y, z, x] < 2:
                    v.a[y + 1, z, x] = v.a[y, z, x]


# ------------------------------------------------------------------------------------------------ gros œuvre
def carcasse(v, R, ys, toit, regle, sol="light_gray_concrete", fond="smooth_stone", cotes="oens", dalle_toit=None, depuis=0):
    """Fondations, planchers, vide et façades d'un immeuble rectangulaire. regle(u, n, y, c) : voir facades()."""
    boite(v, R, -v.cave, 0, fond)
    I = dedans(R, 1)
    for y in range(1, toit):
        boite(v, I, y, y, sol if y in ys else "air")
    boite(v, R, toit, toit, dalle_toit or sol)
    facades(v, R, depuis, toit, regle, cotes)


def gardecorps(v, cases, y):
    """Garde-corps sur des cases [(x, z, côtés « nseo »)] à la hauteur y."""
    for x, z, c in cases:
        if v.dedans(x, y, z) and v.lire(x, y, z) < 2:
            v.pose(x, y, z, avec("d:garde_corps", **{VEC_NOM[k]: "true" for k in c}))


VEC_NOM = {"n": "north", "s": "south", "e": "east", "o": "west"}
LETTRES = {"H": ("#.#", "#.#", "###", "#.#", "#.#"), "O": ("###", "#.#", "#.#", "#.#", "###"), "T": ("###", ".#.", ".#.", ".#.", ".#."), "E": ("###", "#..", "##.", "#..", "###"), "L": ("#..", "#..", "#..", "#..", "###"),
           "C": ("###", "#..", "#..", "#..", "###"), "I": ("#", "#", "#", "#", "#"), "N": ("#..#", "##.#", "#.##", "#..#", "#..#"), "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#"), "A": ("###", "#.#", "###", "#.#", "#.#"),
           "G": ("####", "#...", "#.##", "#..#", "####"), "R": ("###", "#.#", "##.", "#.#", "#.#"), "S": ("###", "#..", "###", "..#", "###"), "B": ("##.", "#.#", "##.", "#.#", "##."), "Q": ("###", "#.#", "#.#", "###", "..#"),
           "U": ("#.#", "#.#", "#.#", "#.#", "###"), "P": ("###", "#.#", "###", "#..", "#..")}


def enseigne(v, x, y, z, texte, e, face="south", sauf=(), echelle=1):
    """Lettres d'un bloc d'épaisseur, 5 de haut, lues depuis `face` ; (x, y, z) = bas gauche pour celui qui lit. sauf : numéros des lettres tombées. Rend la longueur."""
    dx, dz = VEC[DROITE[OPP[face]]]
    k = 0
    for n, c in enumerate(texte):
        if c == " ":
            k += 2
            continue
        m = LETTRES[c]
        if n not in sauf:
            for j, l in enumerate(m):
                for i, p in enumerate(l):
                    if p == "#":
                        for a in range(echelle):
                            for b in range(echelle):
                                q = ((k + i) * echelle + a, (4 - j) * echelle + b)
                                v.pose(x + dx * q[0], y + q[1], z + dz * q[0], e)
        k += len(m[0]) + 1
    return (k - 1) * echelle


def escalier_droit(v, x, z, y0, y1, face, bloc="d:beton_banche_escalier", larg=2, sous=None, degager=3):
    """Grande volée droite de y0 à y1 (planchers) ; perce le plancher d'arrivée au-dessus des marches."""
    n = y1 - y0
    dx, dz = VEC[face]
    rx, rz = VEC[DROITE[face]]
    for i in range(n):
        for k in range(larg):
            a, c = x + dx * i + rx * k, z + dz * i + rz * k
            for q in range(1, degager + 1):
                if v.dedans(a, y0 + 1 + i + q, c):
                    v.pose(a, y0 + 1 + i + q, c, "air")
            if y0 + 1 + i + degager < y1 + 1:                        # trémie : le plancher du dessus s'ouvre là où la tête passerait
                pass
            v.pose(a, y0 + 1 + i, c, avec(bloc, facing=face, half="bottom"))
            if sous:
                for q in range(y0 + 1, y0 + 1 + i):
                    v.pose(a, q, c, sous)


def raser(v, x0, y0, z0, x1, y1, z1):
    """Vide une boîte proprement : meubles et conteneurs retirés en entier (butin compris), cloisons abattues."""
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if v.lire(x, y, z) > 1:
                    if genre(v.lire(x, y, z)) == "objet":
                        enlever(v, x, y, z)
                    v.pose(x, y, z, "air")


def rangs(ys, toit):
    """y -> (numéro d'étage, hauteur au-dessus de son plancher, hauteur de l'étage), pour écrire une règle de façade quand les étages n'ont pas tous la même hauteur."""
    l = list(ys) + [toit]
    return {y: (i, y - a, b - a) for i, (a, b) in enumerate(zip(l, l[1:])) for y in range(a, b)}


def plafonds(v, R, ys, toit, lesquels, e="d:plafond_dalles", sauf=None):
    """Plafond clair sous la dalle du dessus, pour les étages meublés (indices de ys) : l'étage doit faire 5 de haut au moins. sauf : rectangle du noyau à ne pas toucher."""
    l = list(ys) + [toit]
    for i in lesquels:
        y = l[i + 1] - 1
        for z in range(R[1], R[3] + 1):
            for x in range(R[0], R[2] + 1):
                if sauf and sauf[0] <= x <= sauf[2] and sauf[1] <= z <= sauf[3]:
                    continue
                if v.lire(x, y, z) == 1:
                    v.pose(x, y, z, e)


# ------------------------------------------------------------------------------------------------ plans arrondis
def eroder(m):
    q = np.pad(m, 1)
    return q[1:-1, 1:-1] & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:] & q[:-2, :-2] & q[:-2, 2:] & q[2:, :-2] & q[2:, 2:]


def contour(m):
    """Bord d'un plan (masque [z, x]) dans l'ordre des aiguilles d'une montre, depuis le coin nord-ouest : [(x, z, face vers dehors)]."""
    q = np.pad(m, 1)
    zz, xx = np.nonzero(m)
    cx, cz = xx.mean(), zz.mean()
    r = []
    for z, x in zip(zz, xx):
        f = [d for d, (dx, dz) in VEC.items() if not q[z + 1 + dz, x + 1 + dx]]
        if not f:
            if all(q[z + 1 + j, x + 1 + i] for i in (-1, 1) for j in (-1, 1)):
                continue
            f = ["south" if z > cz else "north"]                     # angle rentrant
        f.sort(key=lambda d: -(VEC[d][0] * (x - cx) + VEC[d][1] * (z - cz)))
        r.append((math.atan2(z - cz, x - cx), int(x), int(z), f[0]))
    r.sort()
    i0 = min(range(len(r)), key=lambda i: r[i][1] + r[i][2])
    r = r[i0:] + r[:i0]
    return [(x, z, f) for _, x, z, f in r]


def carcasse_masque(v, plans, ys, toit, regle, sol="light_gray_concrete", fond="smooth_stone", dedans_="d:enduit_blanc", dalle_toit=None):
    """Immeuble de plan quelconque. plans : [(à partir de y, masque [z, x])] de bas en haut (retraits). regle(u, n, y, face) comme facade() ; -1 : doublage intérieur (dedans_ par défaut)."""
    plans = sorted(plans, key=lambda p: p[0])
    for i, (ya, m) in enumerate(plans):
        yb = plans[i + 1][0] if i + 1 < len(plans) else toit + 1
        s = eroder(m)
        d = s & ~eroder(s)
        c = contour(m)
        for z, x in np.argwhere(m):
            if i == 0:
                v.boite(x, -v.cave, z, x, 0, z, fond)
            for y in range(max(1, ya), yb):
                e = y in ys or y == toit
                v.pose(int(x), y, int(z), (dalle_toit if y == toit and dalle_toit else sol) if e else dedans_ if d[z, x] else "air")
        n = len(c)
        for u, (x, z, f) in enumerate(c):
            nx, nz = VEC[f]
            for y in range(ya, yb):
                r = regle(u, n, y, f)
                if r is None:
                    continue
                for k, b in (r.items() if isinstance(r, dict) else ((0, r),)):
                    if b is not None and v.dedans(x + nx * k, y, z + nz * k):
                        if k < 0 and not s[z + nz * k, x + nx * k]:
                            continue
                        v.pose(x + nx * k, y, z + nz * k, bloc_vers(b, f))
        for z, x in np.argwhere(d):                                  # embrasures : le doublage s'ouvre devant chaque vitre
            for y in range(max(1, ya), yb):
                if v.nom_de(int(x), y, int(z)) == B.etat(dedans_) and any(genre(v.lire(int(x) + a, y, int(z) + b)) == "vitre" and not s[z + b, x + a] for a, b in VEC.values()):
                    v.pose(int(x), y, int(z), "air")
        if i + 1 < len(plans):                                       # la terrasse laissée par le retrait
            for z, x in np.argwhere(m & ~plans[i + 1][1]):
                v.pose(int(x), yb, int(z), dalle_toit or sol) if v.lire(int(x), yb, int(z)) < 2 else None


def masque(v, R, coins=None):
    """Masque [z, x] d'un rectangle, coins arrondis : {"se": rayon, "so": …, "ne": …, "no": …}."""
    x0, z0, x1, z1 = R
    m = np.zeros((v.p, v.l), bool)
    m[z0:z1 + 1, x0:x1 + 1] = True
    for c, r in (coins or {}).items():
        cx = x1 - r if "e" in c[1:] else x0 + r
        cz = z1 - r if c[0] == "s" else z0 + r
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if (x > cx if "e" in c[1:] else x < cx) and (z > cz if c[0] == "s" else z < cz) and math.hypot(x - cx, z - cz) > r + 0.35:
                    m[z, x] = False
    return m


def oublier_air(v, x0, y0, z0, x1, y1, z1):
    """Dans un grand vide à ciel ouvert (atrium, cour), l'air posé redevient « rien » : rien à creuser là-haut, et une branche n'y est pas un plancher."""
    s = v.boite_vue(x0, y0, z0, x1, y1, z1)
    s[s == 1] = 0
