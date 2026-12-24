"""Meubler sans se tromper (thème maritime, mais tout le monde peut s'en servir) :

    ranger(v, (x0, y, z0, x1, z1), ["t3_etagere_scelles", "t3_etagere_scelles_penchee", "bureau_travail"])   contre les murs, dos au mur, devant libre
    ranger(v, boite, ["t3_etagere_archives_tombee"], milieu=True)                                          au milieu de la pièce, le passage reste ouvert
    echanger(v, {"t5_casier_gris_18": "t5_casier_militaire_ouvert"})                                       un ancien conteneur devient un meuble neuf, au même mur
    fouiller(v, {"bureau_travail": "t3", "classeur_ouvert": ("t2", 1)})                                    un décor déjà posé devient fouillable (mêmes cases)

ranger ne bouche jamais une porte, un escalier, une échelle ni une fenêtre (pour les meubles hauts), et refuse une place qui couperait la pièce en deux.
Un nom suivi de « @south » impose le côté montré. Les noms t1_… à t6_…, soins, munitions, nourriture sont des conteneurs, le reste des décors."""
import re
from collections import deque

import numpy as np

import blocs as B
from volume import CONT, PROPS, SANS_CORPS, VEC, cellule

FACES = ("south", "west", "north", "east")
_VITRES = ("pane", "glass", "verriere", "hublot", "bars", "grillage", "barreaux")


def _est_loot(nom):
    return re.match(r"(t\d|soins\d|munitions\d|nourriture\d)_", nom) is not None


def cases(nom, face):
    """Décalages occupés par un meuble ou un conteneur."""
    if _est_loot(nom):
        if nom not in CONT:
            import difflib
            raise B.BlocInconnu("conteneur inconnu : %s ; proches : %s" % (nom, ", ".join(difflib.get_close_matches(nom, CONT, 6, 0.5))))
        return [cellule(k, face) for k in CONT[nom]["cellules"]]
    full = "heraliz_decors:" + nom
    if full not in B.DEFS:
        B.etat(full)
    t = (B.PREVUS.get(full) or PROPS.get(full) or {}).get("taille") or [1, 1, 1]
    return [cellule((i, j, -k), face) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])]


def _mur(v, x, y, z):
    """Vrai si la case arrête un meuble : bloc plein (pas un meuble, pas une porte, pas une vitre)."""
    i = v.lire(x, y, z)
    return i > 1 and B.DEFS[B.base(i)]["plein"]


def _passage(v, x, y, z):
    """Case qu'il faut laisser libre autour d'elle : porte, escalier, échelle."""
    i = v.lire(x, y, z)
    if i < 2:
        return False
    n = B.base(i)
    c = n.split(":")[1]
    return "hinge" in B.DEFS[n]["p"] or "part_role" in B.DEFS[n]["p"] or c in ("ladder", "universal_machine_part") or c.startswith("echelle") or c.endswith(("_stairs", "_escalier")) and "half=bottom" in B.NOMS[i]


def _franchit(v, x, y, z):
    """Vrai si l'on passe par cette case (vide ou décor sans corps), pieds et tête."""
    for k in (0, 1):
        i = v.lire(x, y + k, z)
        if i > 1 and B.base(i).split(":")[1] not in SANS_CORPS and not _passage(v, x, y + k, z) and "garde_corps" not in B.NOMS[i] and "papiers_au_sol" not in B.NOMS[i]:
            return False
    return v.dedans(x, y, z)


def _morceaux(lib):
    """Taille du plus grand morceau d'un ensemble de cases (x, z)."""
    lib, m = set(lib), 0
    while lib:
        f, n = deque([lib.pop()]), 1
        while f:
            x, z = f.popleft()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, z + b)
                if q in lib:
                    lib.discard(q); f.append(q); n += 1
        m = max(m, n)
    return m


def ranger(v, boite, noms, milieu=False, reserve=None):
    """Voir l'en-tête du fichier. Renvoie la liste des noms qui n'ont pas trouvé de place (et le signale dans les avis)."""
    x0, y, z0, x1, z1 = boite
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    garde = set(reserve or ()) | getattr(v, "_reserve", set())           # cases à laisser libres
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if any(_passage(v, x, y + k, z) for k in (0, 1, -1)):
                for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    garde.add((x + a, y, z + b))
    rate = []
    for nom in noms:
        nom, _, impose = nom.partition("@")
        choix = []
        lib = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if _franchit(v, x, y, z)]
        avant = _morceaux(lib)
        for face in ((impose,) if impose else FACES):
            cel = cases(nom, face)
            haut = max(c[1] for c in cel)
            dx, dz = VEC[face]
            pied = {(c[0], c[2]) for c in cel if c[1] == 0}
            dos = {(a - dx, b - dz) for a, b in pied} - pied
            devant = {(a + dx, b + dz) for a, b in pied} - pied
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if any(not (x0 <= x + a <= x1 and z0 <= z + b <= z1) or (x + a, y, z + b) in garde for a, b in pied):
                        continue
                    if any(not v.dedans(x + c[0], y + c[1], z + c[2]) or not v.libre(x + c[0], y + c[1], z + c[2]) for c in cel):
                        continue
                    if any(not (_mur(v, x + a, y - 1, z + b) or "dalle" in v.nom_de(x + a, y - 1, z + b) or "slab" in v.nom_de(x + a, y - 1, z + b)) for a, b in pied):
                        continue                                          # rien dessous
                    if any(not _franchit(v, x + a, y, z + b) for a, b in devant):
                        continue
                    contre = sum(_mur(v, x + a, y, z + b) for a, b in dos)
                    note = 0.0
                    if milieu:
                        if contre:
                            continue
                        note += min(x - x0, x1 - x, z - z0, z1 - z) * 0.6
                    else:
                        if contre < len(dos):
                            continue
                        if haut and any(any(k in v.nom_de(x + a, y + 1, z + b) for k in _VITRES) for a, b in dos):
                            continue
                    cote = 0
                    for a, b in pied:
                        for c, d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            q = (a + c, b + d)
                            if q not in pied and q not in devant and q not in dos and not v.libre(x + q[0], y, z + q[1]):
                                cote += 1
                    note += (0.8 if not milieu else -0.5) * cote + float(v.alea.random()) * 0.7
                    choix.append((note, x, z, face, pied, devant))
        ok = False
        for note, x, z, face, pied, devant in sorted(choix, key=lambda c: -c[0])[:24]:
            pris = {(x + a, z + b) for a, b in pied}
            reste = [q for q in lib if q not in pris]
            if _morceaux(reste) < len(reste) - (len(lib) - avant):
                continue                                                 # la pièce serait coupée en deux
            ok = v.conteneur(x, y, z, nom, face) if _est_loot(nom) else v.meuble(x, y, z, nom, face)
            if ok:
                garde |= {(x + a, y, z + b) for a, b in devant}
                break
        if not ok:
            rate.append(nom)
    if rate:
        v.avis.append("pas de place dans la pièce %s pour : %s" % ((x0, y, z0, x1, z1), ", ".join(rate)))
    return rate


def _lieux(v, plein):
    """(x, y, z, face) de chaque meuble ou conteneur de ce nom complet."""
    l = []
    for i in np.unique(v.a):
        if i > 1:
            n, pr = B.decouper(B.NOMS[i])
            if n == plein and pr.get("case", "0") == "0":
                l += [(int(x), int(y) - v.cave, int(z), pr.get("facing", "south")) for y, z, x in np.argwhere(v.a == i)]
    return sorted(l)


def _tient(v, x, y, z, nom, face):
    return all(v.dedans(x + c[0], y + c[1], z + c[2]) and v.libre(x + c[0], y + c[1], z + c[2]) for c in cases(nom, face))


def echanger(v, regles):
    """{ancien conteneur: nouveau} : au même endroit, sinon décalé d'une ou deux cases le long du mur. « None » : retiré."""
    from _degats import enlever
    suite = []
    for ancien, neuf in regles.items():
        neufs = list(neuf) if isinstance(neuf, (tuple, list)) else [neuf]
        for k, (x, y, z, f) in enumerate(_lieux(v, "heraliz_loot:" + ancien)):
            n = neufs[k] if k < len(neufs) else ancien
            if n is None:                                                # d'abord ce qui part, pour faire de la place
                enlever(v, x, y, z)
            elif n != ancien:
                suite.append((ancien, n, x, y, z, f))
    for ancien, n, x, y, z, f in suite:
        enlever(v, x, y, z)
        a, b = cellule((1, 0, 0), f)[0], cellule((1, 0, 0), f)[2]
        for s in (0, -1, 1, -2, 2):
            q = (x + a * s, y, z + b * s)
            if _tient(v, *q, n, f) and all(_mur(v, q[0] + c[0], y - 1, q[2] + c[2]) for c in cases(n, f) if c[1] == 0):
                v.conteneur(*q, n, f) if _est_loot(n) else v.meuble(*q, n, f)
                break
        else:
            v.avis.append("échange impossible : %s -> %s en %s" % (ancien, n, (x, y, z)))
            v.conteneur(x, y, z, ancien, f)


def fouiller(v, niveaux):
    """Des décors déjà posés deviennent fouillables : {"bureau_travail": "t3", "classeur_ouvert": ("t2", 1)} ; le nombre limite combien changent ; "t2|t3" alterne."""
    from _degats import enlever
    for m, r in niveaux.items():
        niv, reste = (r, 99) if isinstance(r, str) else r
        niv = niv.split("|")
        for k, (x, y, z, f) in enumerate(_lieux(v, "heraliz_decors:" + m)[:reste]):
            enlever(v, x, y, z)
            v.conteneur(x, y, z, "%s_%s" % (niv[k % len(niv)], m), f)


def compte(v):
    """(butin, dont meubles neufs)"""
    return len(v.loot), sum(1 for l in v.loot if "heraliz_loot:" + l[3] in B.FOUILLABLES)


# ------------------------------------------------------------------------------------------------ lumière
_LUM = {"lampe_urgence": 11, "lampe_suspendue": 14, "projecteur": 15, "lanterne_fer": 14, "ampoule_fil": 13, "neon_plafond": 14, "neon_plafonnier": 13, "poele_a_bois_arctique": 7, "phare_lanterne": 15}


def _tables():
    n = len(B.NOMS)
    op = np.array([False, False] + [B.DEFS[B.base(i)]["plein"] and B.DEFS[B.base(i)]["opaque"] for i in range(2, n)])
    lu = np.array([0, 0] + [max(B.DEFS[B.base(i)].get("lum", 0) or 0, _LUM.get(B.base(i).split(":")[1], 0)) for i in range(2, n)], np.int16)
    return op, lu


def _etendre(l, O, garde):
    for _ in range(15):
        m = l.copy()
        for ax in range(3):
            for s in (1, -1):
                q = np.roll(l, s, ax) - 1
                np.maximum(m, np.where(O & ~garde, 0, q), out=m)
        if (m == l).all():
            break
        l = m
    return l


def lumiere(v, mer=None):
    """Lumière du jeu dans tout le volume (lampes et ciel) ; mer : hauteur du dernier bloc d'eau, sous lequel le jour n'arrive pas."""
    op, lu = _tables()
    O, l = op[v.a], lu[v.a].copy()
    if mer is None:
        O[:v.cave + 1][v.a[:v.cave + 1] == 0] = True
    jour = np.ones(v.a.shape[1:], bool)
    for y in range(v.a.shape[0] - 1, -1, -1):
        jour &= ~O[y]
        if mer is not None and y - v.cave <= mer:
            break
        l[y][jour] = 15
    return _etendre(l, O, l > 0), O


def eclairer(v, boite, bloc="d:lampe_urgence", seuil=4, maxi=10, mer=None, reste=5, _etat=None, pend=0):
    """Pose des lampes au plafond jusqu'à ce qu'on voie clair partout où l'on marche dans la boîte (x0, y0, z0, x1, y1, z1).
    Plusieurs pièces d'un coup (bien plus rapide) : eclairer(v, [(boite, bloc, maxi[, reste[, pend]]), ...], seuil=4, mer=...).
    pend : sous un plafond haut, la lampe descend au bout d'une chaîne, à tant de blocs au-dessus des pieds (0 : collée au plafond)."""
    T, O = _etat or lumiere(v, mer)
    if isinstance(boite, list):
        return sum(eclairer(v, q[0], q[1], seuil, q[2], mer, q[3] if len(q) > 3 else reste, (T, O), q[4] if len(q) > 4 else pend) for q in boite)
    x0, y0, z0, x1, y1, z1 = boite
    c = v.cave
    lum = _LUM.get(bloc.split(":")[-1].split("[")[0], 13)
    A = v.a
    sol = np.zeros(A.shape, bool)
    sol[1:] = O[:-1] | np.isin(A[:-1], [i for i in range(2, len(B.NOMS)) if B.base(i).endswith(("_dalle", "_slab", "_escalier", "_stairs"))])
    m = (A == 1) & sol
    m[:-1] &= A[1:] == 1
    B0 = np.zeros(A.shape, bool)
    B0[y0 + c:y1 + c + 1, z0:z1 + 1, x0:x1 + 1] = True
    m &= B0
    n = 0
    while n < maxi:
        noir = np.argwhere(m & (T < seuil))
        if len(noir) <= reste:
            break
        choix = []
        for y, z, x in noir[:: max(1, len(noir) // 70)]:
            h = y
            while h + 1 < A.shape[0] and A[h + 1, z, x] == 1 and h - y < 12:
                h += 1
            if h - y < 2 or h + 1 >= A.shape[0] or not (O[h + 1, z, x] or "type=bottom" in B.NOMS[A[h + 1, z, x]] or B.DEFS[B.base(int(A[h + 1, z, x]))]["plein"]):
                continue
            hl = min(h, y + pend) if pend else h
            d = np.abs(noir[:, 0] - hl) + np.abs(noir[:, 1] - z) + np.abs(noir[:, 2] - x)
            choix.append((int((d <= lum - seuil).sum()), int(x), int(hl) - c, int(z), int(h) - c))
        if not choix:
            break
        _, x, y, z, h = max(choix)
        v.pose(x, y, z, bloc)
        for k in range(y + 1, h + 1):
            v.pose(x, k, z, "chain")
        n += 1
        a = [(max(0, k - 15), k + 16) for k in (y + c, z, x)]             # la lumière de cette lampe seule, dans une fenêtre
        f = tuple(slice(*k) for k in a)
        l = np.zeros(T[f].shape, np.int16)
        l[y + c - a[0][0], z - a[1][0], x - a[2][0]] = lum
        T[f] = np.maximum(T[f], _etendre(np.pad(l, 1), np.pad(O[f], 1, constant_values=True), np.zeros([k + 2 for k in l.shape], bool))[1:-1, 1:-1, 1:-1])
    return n
