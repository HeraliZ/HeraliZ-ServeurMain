#!/usr/bin/env python3
"""
La règle « branche ou vrai portillon » (la même que Branches.java), essayée sur toute la carte.

    python maquettes/visuel_24dec/outils/paysage/regle_branches.py [--sortie fichier.pkl]

Un portillon, une barrière ou une trappe de sapin (ou chêne noir, jungle, bouleau, chêne) ne devient une branche que si :
  1. il FLOTTE : sous lui, de l'air ou des feuilles (ou une autre branche qui flotte elle-même, portillons et trappes) ;
  2. il ne touche AUCUN bloc de construction ou de sol, sur les côtés et dessous ;
  3. il est DANS UN ARBRE : une feuille à deux blocs ou moins (portillon : ou bien il touche un tronc ou une autre branche ; barrière :
     il doit en plus toucher une feuille ou un tronc).
Un portillon de clôture est posé sur le sol : il échoue toujours à la règle 1.
Exception, en plein arbre seulement : un portillon ou une trappe posé contre le tronc (donc pas « flottant », ou sans feuille proche) devient
aussi une branche s'il touche un tronc, une feuille ou une branche et que PAS UN bloc de construction ou de sol n'est à deux blocs ou moins,
dans toutes les directions (125 blocs regardés) : impossible dans un village.

De plus, l'ANDÉSITE, les ESCALIERS (andésite, sapin) et les DALLES (andésite, sapin, diorite) dont les arbres sont aussi faits prennent
l'écorce du tronc, seulement si pas un bloc de construction n'est à deux blocs ou moins, et :
  - andésite : du bois de tronc au-dessus ou au-dessous (à deux blocs au plus, à travers une autre andésite), ou sur un côté si elle ne
    pose ni sur le sol ni sur de la pierre ;
  - escalier : il touche du bois de tronc, ou l'andésite d'un pied de tronc ;
  - dalle, ou andésite et escalier en l'air : un tronc ou une feuille à côté, et pas de sol non plus à deux blocs ou moins.
Une barrière cachée au pied d'un buisson (une feuille dessus, deux autour, rien de construit à côté) devient une simple tige.
Falaises, trottoirs, clochers et maisons gardent leur pierre et leurs planches."""
import argparse
import pickle
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from numba import njit

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[2] / "visuel_23dec/outils")]
import mesures_carte as M  # noqa: E402

AIR, FEUILLE, TRONC, BRANCHE, MOU, CONSTRUCTION, BOIS, TRONC_BOIS, SOL = range(9)
MURS = ("andesite_wall", "mud_brick_wall", "diorite_wall", "mossy_cobblestone_wall")
# blocs dont les arbres de la carte sont aussi faits, et neige posée dessus : tolérés à côté, ne prouvent rien
TOLERES = ("andesite", "andesite_slab", "andesite_stairs", "spruce_slab", "spruce_stairs", "diorite_slab", "snow_block")
MOUS = ("snow", "grass", "fern", "tall_grass", "large_fern", "vine", "water", "light", "dead_bush", "cobweb")
SOLS = ("grass_block", "dirt", "coarse_dirt", "podzol", "rooted_dirt", "mud", "sand", "gravel", "stone", "moss_block", "moss_carpet", "farmland", "dirt_path")
ECORCE = {"andesite": 4, "andesite_stairs": 5, "spruce_stairs": 5, "andesite_slab": 6, "spruce_slab": 6, "diorite_slab": 6}
ESSENCES = ("spruce", "dark_oak", "jungle", "birch")
PORTILLONS = tuple(e + "_fence_gate" for e in ESSENCES)
BARRIERES = tuple(e + "_fence" for e in (*ESSENCES, "oak"))
TRAPPES = ("spruce_trapdoor",)


def categorie(cle):
    e, n = cle.split("[")[0].split(":")
    if n in ("air", "cave_air", "void_air"):
        return AIR
    if n.endswith("_leaves"):
        return FEUILLE
    if e == "minecraft":
        if n.endswith("_wood"):
            return TRONC_BOIS
        if n.endswith("_log") or n in MURS:
            return TRONC
        if n in PORTILLONS or n in BARRIERES or n in TRAPPES:
            return BRANCHE
        if n in TOLERES:
            return BOIS
        if n in MOUS:
            return MOU
        if n in SOLS:
            return SOL
    return CONSTRUCTION


def genre(cle):
    """1 portillon, 2 barrière, 3 trappe ; 4 andésite, 5 escalier, 6 dalle (0 : pas concerné ; trappe ouverte : jamais)."""
    e, n = cle.split("[")[0].split(":")
    if e != "minecraft":
        return 0
    if n in ECORCE:
        return ECORCE[n]
    return 1 if n in PORTILLONS else 2 if n in BARRIERES else 3 if n in TRAPPES and "open=true" not in cle else 0


@njit(cache=True)
def _plein_arbre(b, cats, y, z, x, sol):
    """Pas un bloc de construction (sol vrai : ni de sol) à deux blocs ou moins."""
    H, N, X = b.shape
    for yy in range(max(0, y - 2), min(H, y + 3)):
        for zz in range(max(0, z - 2), min(N, z + 3)):
            for xx in range(max(0, x - 2), min(X, x + 3)):
                c = cats[b[yy, zz, xx]]
                if c == CONSTRUCTION or (sol and c == SOL):
                    return False
    return True


@njit(cache=True)
def est_ecorce(b, cats, g, y, z, x):
    """Andésite (4), escalier (5) ou dalle (6) d'un arbre : en écorce ?"""
    H, N, X = b.shape
    if y < 2 or y >= H - 2:
        return False
    bois, arbre, bas = False, False, cats[b[y - 1, z, x]]
    libre = bas == AIR or bas == FEUILLE or bas == BRANCHE or bas == TRONC or bas == TRONC_BOIS
    for q in range(6):
        dy, zz, xx = (1 if q == 4 else -1 if q == 5 else 0), z + (-1 if q == 0 else 1 if q == 1 else 0), x + (-1 if q == 2 else 1 if q == 3 else 0)
        if zz < 0 or xx < 0 or zz >= N or xx >= X:
            continue
        c = cats[b[y + dy, zz, xx]]
        if c == TRONC_BOIS:
            bois = bois or g != 4 or dy != 0 or libre
        elif c == BOIS:
            if g == 4 and dy != 0:
                bois = bois or cats[b[y + 2 * dy, z, x]] == TRONC_BOIS
            if g == 5 and dy == 0:
                bois = bois or cats[b[y + 1, zz, xx]] == TRONC_BOIS or cats[b[y + 2, zz, xx]] == TRONC_BOIS
        elif c == FEUILLE or c == TRONC:
            arbre = arbre or libre or g == 6
    return (bois or arbre) and _plein_arbre(b, cats, y, z, x, g == 6 or not bois)


@njit(cache=True)
def _feuille_proche(b, cats, y, z, x):
    H, N, X = b.shape
    for yy in range(max(0, y - 2), min(H, y + 3)):
        for zz in range(max(0, z - 2), min(N, z + 3)):
            for xx in range(max(0, x - 2), min(X, x + 3)):
                if cats[b[yy, zz, xx]] == FEUILLE:
                    return True
    return False


@njit(cache=True)
def coeur_de_buisson(b, cats, y, z, x):
    """Barrière au pied d'un buisson : une feuille dessus, au moins deux autour, aucun bloc de construction à côté ni dessous."""
    H, N, X = b.shape
    if y < 2 or y >= H - 2 or cats[b[y + 1, z, x]] != FEUILLE or cats[b[y - 1, z, x]] == CONSTRUCTION:
        return False
    n = 0
    for q in range(4):
        zz, xx = z + (-1 if q == 0 else 1 if q == 1 else 0), x + (-1 if q == 2 else 1 if q == 3 else 0)
        if zz < 0 or xx < 0 or zz >= N or xx >= X:
            continue
        c = cats[b[y, zz, xx]]
        if c == CONSTRUCTION:
            return False
        n += c == FEUILLE
    return n >= 2


@njit(cache=True)
def est_branche(b, cats, g, y, z, x):
    if g >= 4:
        return est_ecorce(b, cats, g, y, z, x)
    H, N, X = b.shape
    if y < 2 or y >= H - 1:
        return False
    bas = cats[b[y - 1, z, x]]
    flotte = bas == AIR or bas == FEUILLE
    if not flotte and g != 2 and bas == BRANCHE:
        b2 = cats[b[y - 2, z, x]]
        flotte = b2 == AIR or b2 == FEUILLE or b2 == BRANCHE
    if not flotte and (g == 2 or bas == CONSTRUCTION or bas == SOL):
        return False
    touche, voisine = False, False
    for q in range(6):
        yy, zz, xx = y + (1 if q == 4 else -1 if q == 5 else 0), z + (-1 if q == 0 else 1 if q == 1 else 0), x + (-1 if q == 2 else 1 if q == 3 else 0)
        if zz < 0 or xx < 0 or zz >= N or xx >= X:
            continue
        c = cats[b[yy, zz, xx]]
        if (c == CONSTRUCTION or c == SOL) and q != 4:
            return False
        if c == FEUILLE or c == TRONC or c == TRONC_BOIS:
            touche = True
        elif c == BRANCHE:
            voisine = True
    if flotte and g == 1 and (touche or voisine):
        return True
    if g == 2 and not touche:
        return False
    if flotte and _feuille_proche(b, cats, y, z, x):
        return True
    return g != 2 and (touche or voisine) and _plein_arbre(b, cats, y, z, x, True)


@njit(cache=True)
def appliquer(b, cats, genres):
    """1 là où le jeu dessinera une branche ou de l'écorce, 2 pour la tige au pied d'un buisson."""
    H, N, X = b.shape
    o = np.zeros((H, N, X), np.uint8)
    for y in range(H):
        for z in range(N):
            for x in range(X):
                g = genres[b[y, z, x]]
                if g and est_branche(b, cats, g, y, z, x):
                    o[y, z, x] = 1
                elif g == 2 and coeur_de_buisson(b, cats, y, z, x):
                    o[y, z, x] = 2
    return o


@njit(cache=True)
def _bilan(b, cats, genres, e, nb):
    """Par état : [hors arbre, refusé], [hors arbre, branche], [arbre, refusé], [arbre, branche] ; lieux des branches hors arbre."""
    H, N, X = b.shape
    r, lieux, n = np.zeros((nb, 4), np.int64), np.zeros((20000, 4), np.int64), 0
    for y in range(H):
        for z in range(N):
            for x in range(X):
                i = b[y, z, x]
                g = genres[i]
                if g:
                    ok = est_branche(b, cats, g, y, z, x)
                    a = e[y, z, x] == 1
                    r[i, (2 if a else 0) + (1 if ok else 0)] += 1
                    if ok and not a and n < 20000:
                        lieux[n, 0], lieux[n, 1], lieux[n, 2], lieux[n, 3] = x, y, z, i
                        n += 1
    return r, lieux[:n]


def _region(f):
    b, table = M.region_entiere(f)
    cles = sorted(table, key=table.get)
    noms = [k.split("[")[0].split(":")[1] for k in cles]
    arbre = np.array([n in M.ARBRES or n.endswith(("_wood", "_log", "_fence_gate")) for n in noms])
    e = M._suivre(b, arbre, np.array([n.endswith("_leaves") for n in noms]))
    r, l = _bilan(b, np.array([categorie(k) for k in cles]), np.array([genre(k) for k in cles]), e, len(cles))
    rx, rz = (int(v) * 512 for v in f.stem.split(".")[1:3])
    return {cles[i]: r[i] for i in np.flatnonzero(r.sum(1))}, [(int(q[0]) + rx, int(q[1]) - 64, int(q[2]) + rz, noms[q[3]]) for q in l]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", type=Path)
    o = ap.parse_args()
    from vues24 import chemins
    tot, lieux = defaultdict(lambda: np.zeros(4, np.int64)), []
    with Pool(2) as p:
        for r, l in p.imap_unordered(_region, sorted(Path(chemins()[0]).glob("*.mca"))):
            for k, v in r.items():
                tot[k] += v
            lieux += l
    par = defaultdict(lambda: np.zeros(4, np.int64))
    for k, v in tot.items():
        par[k.split("[")[0]] += v
    for k, v in sorted(par.items(), key=lambda q: -q[1].sum()):
        print("%-32s dans un arbre : %7d branches sur %7d (%.1f %%) ; ailleurs : %5d sur %5d" % (k, v[3], v[2] + v[3], 100 * v[3] / max(1, v[2] + v[3]), v[1], v[0] + v[1]))
    morte = {q for q in lieux if 1180 < q[0] < 1760 and 1060 < q[2] < 1720}
    print("Branches sans feuille : %d, dont %d arbres morts de la zone morte ; les autres :" % (len(lieux), len(morte)))
    d = defaultdict(list)
    for q in lieux:
        if q not in morte:
            d[q[3], q[0] // 32, q[2] // 32].append(q)
    for k, v in sorted(d.items(), key=lambda q: -len(q[1]))[:40]:
        print("   ", k[0], len(v), "vers", v[0][:3])
    if o.sortie:
        pickle.dump((dict(tot), lieux), open(o.sortie, "wb"))


if __name__ == "__main__":
    main()
