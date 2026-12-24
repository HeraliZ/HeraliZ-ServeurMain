"""Dernière passe avant d'écrire une région : ce qui est posé touche le sol, ce qui pend touche son plafond, ce qui ne tient à rien s'en va (24/12 ; appelée par monde.region).

  - un objet posé sur une couche basse flottait d'un à trois huitièmes de bloc : la couche monte jusqu'à lui ;
  - lampe, néon, crochet… sous un vide : la chaîne descend du plafond ; sous une dalle haute : la dalle devient pleine à cet endroit ;
  - poutre à plat sous un tablier, sans le toucher : elle remonte contre lui ;
  - fer ou chaîne qui dépasse d'une cassure : une tige droite ; morceau de charpente, planche, câble qui ne touche plus rien : retiré (jamais un meuble, un contenant, une porte : ceux-là, le contrôle accroches.py les signale)."""
import re
from collections import Counter

import numpy as np

import accroches as AC

COUCHE = re.compile(r"^heraliz_decors:couche_(?!touffe)\w+\[niveau=([1-7])\]$")
PAS_POSE = re.compile(r":(voie_pleine|rail\w*|partie|ambiance|light|barrier|structure_void|vehicules_\w+|arbre_\w+|passerelle_\w+|cable_pente|.*_leaves|bout_poutre|couche_\w+|snow|marquage_\w+|eau_\w+)$")
RETIRER = re.compile(r":(chain|cable_pente|cables_pendants|chemin_cables|echaf_croix|barricade|ampoule_fil|corde|vanne|conduit|tuyau|lightning_rod|iron_bars|glass|\w*glass_pane|bone_block|lantern|end_rod|"
                     r"neon_\w+|lampe_\w+|lanterne_\w+|gyrophare|treillis_\w+|poutre_\w+|bout_poutre|mousse_pendante|gravats|jonchee|papiers_au_sol|garde_corps\w*|grillage\w*|gaine_\w+|gros_tuyau_\w+|"
                     r"\w+_(?:slab|dalle|fence|fence_gate|wall|mur|trapdoor|planks|button|carpet|wool|stairs|escalier))$")
MONTER = re.compile(r":(neon_plafonnier|neon_plafonnier_eteint|neon_plafond|lampe_urgence|chemin_cables|faux_plafond|glacons)$")
HAUTE = re.compile(r"_(?:slab|dalle)\[(?:.*,)?type=top")
_F = None


def asseoir(a, noms, ident):
    """a [haut, sud, est] : numéros d'états, rangs dans noms ; ident(état) -> numéro. Modifie a ; rend le compte des corrections."""
    global _F
    _F = _F or AC.Formes()
    n = Counter()
    la = np.flatnonzero(np.bincount(a.ravel(), minlength=len(noms)))
    pr = {i: noms[i] for i in la.tolist() if noms[i] and noms[i] != "minecraft:air"}

    def tables():
        return _F.tables([noms[i] if i in pr else "" for i in range(len(noms))])
    P, R, S, L, C, T = tables()
    air = np.ones(len(noms), bool)
    air[list(pr)] = False
    # 1. posé sur une couche basse
    bas = np.zeros(len(noms), np.int64)
    for i, e in pr.items():
        m = COUCHE.match(e)
        if m:
            bas[i] = ident(e.replace("niveau=" + m[1], "niveau=8"))
    pose = np.zeros(max(len(noms), bas.max() + 1), bool)
    for i, e in pr.items():
        k = _F.rang.get(e)
        pose[i] = T[i] == 2 and k is not None and R[i, 1] != 0 and not PAS_POSE.search(e.split("[")[0]) and not AC.PLANTE.search(e.split("[")[0])
    if bas.any() and pose.any():
        y, z, x = np.nonzero((bas[a[:-1]] > 0) & pose[a[1:]])
        a[y, z, x] = bas[a[y, z, x]]
        n["couche montée sous un objet"] += len(y)

    def nouveau(e):
        nonlocal P, R, S, L, C, T, air
        i = ident(e)
        if i not in pr:
            pr[i] = e
            P, R, S, L, C, T = tables()
            air = np.ones(len(noms), bool)
            air[list(pr)] = False
        return i
    # 2. vanne sur une conduite couchée : la conduite monte jusqu'à elle
    v = [i for i, e in pr.items() if e.startswith("heralisz_utils:vanne")]
    if v:
        for y, z, x in np.argwhere(np.isin(a, v)).tolist():
            e = pr.get(int(a[y - 1, z, x]), "") if y else ""
            if e.startswith("heraliz_decors:conduit[") and "up=false" in e:
                a[y - 1, z, x] = nouveau(e.replace("up=false", "up=true"))
                n["vanne raccordée"] += 1
    # 3. ce qui pend
    for i, e in list(pr.items()):
        nom = e.split("[")[0]
        chaine = e.startswith("minecraft:chain") and "axis=y" in e
        if not (AC.PEND.search(nom) or MONTER.search(nom) or chaine or nom.endswith("lantern") and "hanging=true" in e) or "partie=" in e and "partie=0" not in e and "partie=haut" not in e or "case=" in e and "case=0" not in e:
            continue
        for y, z, x in np.argwhere(a == i).tolist():
            if y + 1 >= a.shape[0]:
                continue
            j = int(a[y + 1, z, x])
            if j in pr and AC._colle(i, j, 0, 1, P, R, S, L):
                continue
            if chaine and y and int(a[y - 1, z, x]) in pr and AC._colle(i, int(a[y - 1, z, x]), 1, 0, P, R, S, L) and pr[int(a[y - 1, z, x])].split("[")[0] != "minecraft:chain" and T[a[y - 1, z, x]] and not AC.PEND.search(pr[int(a[y - 1, z, x])].split("[")[0]):
                a[y, z, x] = nouveau("heraliz_decors:cable_pente[facing=east,pente=droite,suspente=false]")      # fer dressé sur sa cassure
                n["fer droit"] += 1
                continue
            for d in range(1, 9):
                if y + d >= a.shape[0]:
                    break
                j = int(a[y + d, z, x])
                if j not in pr:
                    continue
                f = pr[j]
                if HAUTE.search(f):
                    a[y + d, z, x] = j = nouveau(f.replace("type=top", "type=double"))
                if not (P[j, 1] | S[j, 1]) or AC.PLANTE.search(f.split("[")[0]):
                    break
                if d == 1:
                    n["plafond rempli au-dessus"] += 1
                elif MONTER.search(nom) and d <= 4:
                    a[y + d - 1, z, x], a[y, z, x] = i, 0
                    n["remonté au plafond"] += 1
                elif not MONTER.search(nom) and d <= (4 if chaine else 8):
                    a[y + 1:y + d, z, x] = nouveau("minecraft:chain[axis=y,waterlogged=false]")
                    n["chaîne jusqu'au plafond"] += 1
                break
    # 4. ce qui ne touche rien
    vu = AC._inonder(a, P, R, S, L, C, T, np.array(AC.FACES, np.int64), np.array(AC.ARETES, np.int64), 62 - AC.H0)
    reste = set(map(tuple, np.argwhere(vu == 2).tolist()))
    while reste:
        q = reste.pop()
        g, p = [q], [q]
        while p:
            y, z, x = p.pop()
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        k = (y + dy, z + dz, x + dx)
                        if k in reste:
                            reste.remove(k)
                            g.append(k)
                            p.append(k)
        e = [pr[int(a[k])] for k in g]
        if all(":poutre_pente_" in q and "pente=plate," in q + "," for q in e) and any(int(a[y + 1, z, x]) in pr and P[a[y + 1, z, x], 1] for y, z, x in g):
            for k, q in zip(g, e):
                a[k] = nouveau(q.replace("pente=plate", "pente=plate_haut"))
            n["poutre remontée sous son tablier"] += 1
        elif len(g) <= 60 and all(RETIRER.search(q.split("[")[0]) for q in e):
            for k in g:
                a[k] = 0
            n["morceau en l'air retiré"] += 1
        elif not all(AC.PLANTE.search(q.split("[")[0]) for q in e):
            n["objet en l'air laissé"] += 1
    return n
