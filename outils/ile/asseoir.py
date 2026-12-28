"""Dernière passe avant d'écrire une région : ce qui est posé touche le sol, ce qui pend touche son plafond, ce qui ne tient à rien s'en va (24/12 ; appelée par monde.region).

  - un objet posé sur une couche basse flottait d'un à trois huitièmes de bloc : la couche monte jusqu'à lui ;
  - lampe, néon, crochet… sous un vide : la chaîne descend du plafond ; sous une dalle haute : la dalle devient pleine à cet endroit ;
  - poutre à plat sous un tablier, sans le toucher : elle remonte contre lui ;
  - montant ou traverse qui s'arrête à un quart de bloc de la poutre voisine : son bout va jusqu'à elle ;
  - fer ou chaîne qui dépasse d'une cassure : une tige droite ; petit morceau qui ne touche plus rien : retiré (jamais un contenant, une porte, un grand objet : ceux-là, le contrôle accroches.py les signale)."""
import re
from collections import Counter

import numpy as np

import accroches as AC

COUCHE = re.compile(r"^heraliz_decors:couche_(?!touffe)\w+\[niveau=([1-7])\]$")
PAS_POSE = re.compile(r":(voie_pleine|rail\w*|partie|ambiance|light|barrier|structure_void|vehicules_\w+|arbre_\w+|passerelle_\w+|cable_pente|.*_leaves|bout_poutre|couche_\w+|snow|marquage_\w+|eau_\w+)$")
RETIRER = re.compile(r":(chain|cable_pente|cables_pendants|chemin_cables|echaf_croix|barricade|ampoule_fil|corde|vanne|conduit|tuyau|lightning_rod|iron_bars|glass|\w*glass_pane|bone_block|lantern|end_rod|"
                     r"neon_\w+|lampe_\w+|lanterne_\w+|gyrophare|treillis_\w+|poutre_\w+|bout_poutre|mousse_pendante|gravats|jonchee|papiers_au_sol|garde_corps\w*|grillage\w*|gaine_\w+|gros_tuyau_\w+|"
                     r"\w+_(?:slab|dalle|fence|fence_gate|wall|mur|trapdoor|planks|button|carpet|wool|stairs|escalier))$")
# dans une ville reprise de l'ancienne carte (28/12) : seulement ce qui tenait à un ancien arbre en blocs, retiré ; jamais un toit posé une demi-case au-dessus de ses poteaux
ANCIEN = re.compile(r":(chain|cable_pente|cables_pendants|chemin_cables|ampoule_fil|corde|lightning_rod|iron_bars|lantern|end_rod|mousse_pendante|\w+_(?:fence|fence_gate|wall|mur|trapdoor|button))$")
MONTER = re.compile(r":(neon_plafonnier|neon_plafonnier_eteint|neon_plafond|lampe_urgence|chemin_cables|faux_plafond|glacons)$")
# jamais touchés, vérifié case par case à la fin : contenants, portes, lecteurs de carte, bornes, recycleurs, drapeaux, blocs des autres mods (« :partie » : le reste d'un grand objet)
GARDER = re.compile(r"^(?!minecraft:|heraliz_decors:|heralisz_utils:|heralizcasino:)|_door|porte(?!_serviettes)|:partie$|coffre|chest|barrel|keypad|clavier|lecteur|borne(?!_incendie)|terminal|drapeau|recycleur|bourse|distributeur|vehicule|voie_|rail|command|spawner")
BASSE = re.compile(r"_(?:slab|dalle)\[(?:.*,)?type=bottom")
HAUTE = re.compile(r"_(?:slab|dalle)\[(?:.*,)?type=top")
_F = None


def asseoir(a, noms, ident, anciens=None):
    """a [haut, sud, est] : numéros d'états, rangs dans noms ; ident(état) -> numéro. Modifie a ; rend le compte des corrections.
    `anciens` [haut, sud, est] bool : cases écrites par une ville reprise de l'ancienne carte ; un morceau en l'air qui en contient n'est retiré que s'il est fait
    de clôtures, murets, trappes ou chaînes (les restes d'un ancien arbre en blocs)."""
    global _F
    _F = _F or AC.Formes()
    n = Counter()
    la = np.flatnonzero(np.bincount(a.ravel(), minlength=len(noms)))
    pr = {i: noms[i] for i in la.tolist() if noms[i] and noms[i] != "minecraft:air"}

    def tables():
        return _F.tables([noms[i] if i in pr else "" for i in range(len(noms))])
    P, R, S, L, C, T = tables()
    garde = np.zeros(len(noms), bool)
    garde[[i for i, e in pr.items() if GARDER.search(e.split("[")[0])]] = True
    gardes = np.flatnonzero(garde[a.ravel()])
    valeurs = a.ravel()[gardes]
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
        n["cases"] += len(y)

    def nouveau(e):
        nonlocal P, R, S, L, C, T
        i = ident(e)
        n["cases"] += 1
        if i not in pr:
            pr[i] = e
            P, R, S, L, C, T = tables()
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
            if chaine:                                                # fers dressés sur leur cassure, un ou plusieurs l'un sur l'autre
                b = y - 1
                while b >= 0 and int(a[b, z, x]) in pr and pr[int(a[b, z, x])].startswith("minecraft:chain[axis=y"):
                    b -= 1
                k = int(a[b, z, x]) if b >= 0 else 0
                if k in pr and P[k, 0] & R[i, 1] and not AC.PEND.search(pr[k].split("[")[0]) and pr[k].split("[")[0] != "heraliz_decors:pneu":
                    a[b + 1:y + 1, z, x] = nouveau("heraliz_decors:cable_pente[facing=east,pente=droite,suspente=false]")
                    n["cases"] += y - b - 1
                    n["fer droit"] += y - b
                    continue
            tient = False
            for d in range(1, 15):
                if y + d >= a.shape[0]:
                    break
                j = int(a[y + d, z, x])
                if j not in pr:
                    continue
                f = pr[j]
                if HAUTE.search(f):
                    a[y + d, z, x] = j = nouveau(f.replace("type=top", "type=double"))
                if d == 1 and ":poutre_pente_" in f and "pente=plate," in f + ",":                               # sous une poutre qui passe au milieu de sa case : une patte la rejoint
                    if chaine:
                        a[y, z, x] = nouveau(f.split("[")[0] + "[bout=haut,facing=east,pente=droite,waterlogged=false]")
                        n["patte sous une poutre"] += 1
                    tient = True
                    break
                if not (P[j, 1] | S[j, 1]) or AC.PLANTE.search(f.split("[")[0]):
                    break
                tient = True
                if d == 1:
                    n["plafond rempli au-dessus"] += 1
                elif MONTER.search(nom) and d <= 4:
                    a[y + d - 1, z, x], a[y, z, x] = i, 0
                    n["remonté au plafond"] += 1
                elif not MONTER.search(nom):
                    a[y + 1:y + d, z, x] = nouveau("minecraft:chain[axis=y,waterlogged=false]")
                    n["cases"] += d - 2
                    n["chaîne jusqu'au plafond"] += 1
                else:
                    tient = False
                break
            if not tient and not GARDER.search(nom) and not (y + 1 < a.shape[0] and int(a[y + 1, z, x]) in pr):
                a[y, z, x] = 0
                n["cases"] += 1
                n["pendait à rien, retiré"] += 1
    # 4. montants et traverses : le bout va jusqu'à la poutre voisine ; chaîne couchée au bout libre : une tige de fer
    F6 = {"east": 4, "west": 5, "south": 2, "north": 3}
    for i, e in list(pr.items()):
        pi = dict(q.split("=") for q in e[e.index("[") + 1:-1].split(",")) if "[" in e else {}
        poutre = ":poutre_pente_" in e and pi["pente"] in ("droite", "plate")
        if not poutre and not (e.startswith("minecraft:chain[") and pi["axis"] in "xz"):
            continue
        fa, fb = (1, 0) if poutre and pi["pente"] == "droite" else (F6[pi["facing"]] ^ 1, F6[pi["facing"]]) if poutre else (5, 4) if pi["axis"] == "x" else (3, 2)
        for y, z, x in np.argwhere(a == i).tolist():
            t = []
            for f in (fa, fb):
                dx, dy, dz = AC.FACES[f]
                b, c, d = y + dy, z + dz, x + dx
                j = int(a[b, c, d]) if 0 <= b < a.shape[0] and 0 <= c < a.shape[1] and 0 <= d < a.shape[2] else -1
                t.append(3 if j < 0 else 0 if j not in pr else 1 if AC._colle(i, j, f, f ^ 1, P, R, S, L) else 2)      # 0 vide, 1 touche, 2 voisin sans contact, 3 bord
            if poutre and 2 in t:
                veut = {(False, False): "non", (True, False): "bas", (False, True): "haut", (True, True): "deux"}[pi["bout"] in ("bas", "deux") or t[0] == 2, pi["bout"] in ("haut", "deux") or t[1] == 2]
                if veut != pi["bout"]:
                    a[y, z, x] = nouveau(e.replace("bout=" + pi["bout"], "bout=" + veut))
                    n["bout de poutre rejoint"] += 1
            elif not poutre and sorted(t) in ([0, 1], [1, 2]):
                dx, dy, dz = AC.FACES[(fa, fb)[t.index(1)]]
                if not pr[int(a[y + dy, z + dz, x + dx])].startswith("minecraft:chain"):
                    a[y, z, x] = nouveau("heraliz_decors:cable_pente[facing=%s,pente=plate,suspente=false]" % ("east" if pi["axis"] == "x" else "south"))
                    n["fer droit"] += 1
    # 5. ce qui ne touche rien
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
        elif any(y and BASSE.search(pr.get(int(a[y - 1, z, x]), "")) and R[a[y, z, x], 1] for y, z, x in g):                      # posé sur une demi-dalle : elle devient pleine sous lui
            for y, z, x in g:
                q = pr.get(int(a[y - 1, z, x]), "") if y else ""
                if BASSE.search(q) and R[a[y, z, x], 1]:
                    a[y - 1, z, x] = nouveau(q.replace("type=bottom", "type=double"))
            n["demi-dalle remplie sous un objet"] += 1
        elif anciens is not None and any(anciens[k] for k in g) and not (len(g) <= 60 and all(ANCIEN.search(q.split("[")[0]) for q in e)):
            n["morceau d'une ville reprise laissé"] += 1
        elif len(g) <= 60 and all(RETIRER.search(q.split("[")[0]) for q in e) or len(g) <= 24 and not any(GARDER.search(q) for q in e):
            for k in g:
                a[k] = 0
            n["cases"] += len(g)
            n["morceau en l'air retiré"] += 1
        elif not all(AC.PLANTE.search(q.split("[")[0]) for q in e):
            n["objet en l'air laissé"] += 1
    q = a.reshape(-1)[gardes] if a.flags["C_CONTIGUOUS"] else a.ravel()[gardes]
    m = q != valeurs
    if m.any():                                                        # n'arrive jamais ; si une règle nouvelle s'y trompait, tout est remis
        a.reshape(-1)[gardes[m]] = valeurs[m]
        n["contenant ou porte remis en place"] += int(m.sum())
    return n
