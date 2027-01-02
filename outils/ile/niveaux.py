"""Montée de niveau des conteneurs (24/12) : l'île a quatre fois moins de conteneurs que l'ancienne carte et manquait de T3 et de T4. Des meubles déjà posés montent
d'un niveau (même meuble, même forme, même aspect : t2_etabli_outils -> t3_etabli_outils). Réglé sur l'île du 24/12 (13 288 conteneurs) : T3 845 -> 1 700, T4 863 -> 1 050.
  - les surprises : un T3, parfois un T4, dans une partie des petits lieux et des plages, jamais deux au même endroit ;
  - les ateliers, garages, magasins, postes de police et de secours, et le centre des villes plutôt que leurs bords.
La place décide (mélange de ses coordonnées) : un bâtiment qui n'a pas bougé garde ses conteneurs, quoi qu'on ajoute ailleurs.

    montee = niveaux.monter(pj, T)             fin de preparer(), avant d'écrire poses.json : change les noms dans pj[...]["loot"], rend la liste des changements
    niveaux.poser(A, x0, z0, montee)           fin de zone(), avant « return A, be » : change les blocs"""
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

import blocs as B
import plan as PLAN

ICI = Path(__file__).resolve().parent
SEUILS = {(3, 4): 0.95, (2, 4): 0.08, (2, 3): 1.29}                 # (niveau, niveau voulu) : plus c'est grand, plus il en monte (tirage de 0 à 1 divisé par le poids de l'endroit)
SURPRISES = {"plage": (0.65, 0.25), "petit": (0.45, 0.15)}           # part des petits lieux avec un gros lot (T3 ou T4), et part de ceux-là... en T4
SERVICE = re.compile(r"commissariat|gendarm|pompiers|hopital|clinique|pharmacie|infirmerie|garage|atelier|station_service|entrepot|hangar|scierie|usine|supermarche|magasin|"
                     r"armurerie|epicerie|boutique|vetements|librairie|fret|douane|capitainerie|halle|casse|naval|barrage|conteneurs")
# valeur moyenne voulue d'un conteneur, par lieu (hérals, revente ; salles à carte à part) : « plus les zones sont hautes, plus le loot doit être bon » (propriétaire, 24/12, 18 h 45).
# Hameaux 12 à 16, puis les villes, le port, Vertigny, le gaz, la prison, et enfin les lieux militaires et secrets. (valeur voulue, plus haut niveau permis dans ces montées)
VALEURS = {1: 9, 2: 14, 3: 27, 4: 54, 5: 113, 6: 232}
OBJECTIFS = {"clairval": (17.5, 3), "valmont": (17.5, 3), "marbois": (18.0, 3), "belcourt": (18.5, 4), "tcherno": (18.5, 4), "mirage": (20.0, 4), "port": (23.0, 4), "vertigny": (26.0, 5),
             "gaz": (33.0, 4), "prison": (38.0, 5), "plateforme": (88.0, 6), "aerodrome": (56.0, 5), "labo": (92.0, 6)}
PART_HAUTE = {5: 0.34, 6: 0.14}                                     # part de T5 et de T6 au plus dans un lieu relevé ainsi
# un jerrican donne de l'essence : seuls les T3 en ont dans leurs tables (T1 et T4 : jamais). Ceux-là deviennent des jerricans T3 ou un autre objet de garage (24/12)
SANS_ESSENCE = {"t4_jerricans": (("t3_jerricans_essence", 1.0),), "t1_jerricans": (("t3_jerricans_essence", 0.25), ("t1_pots_peinture", 0.6), ("t1_caisses_biere", 1.0))}
# lieux les plus dangereux où il y avait peu d'armoires à fusils depuis que les meubles ont un contenu logique : tant de meubles de même taille y deviennent des meubles à armes
VERS_ARMES = {"casier_militaire": "armoire_fusils_ouverte", "casier_militaire_ouvert": "armoire_fusils_ouverte", "caisse_scellee": "caisse_prototype", "valise_diplomatique": "caisse_prototype",
              "bidons_eau_onu": "caisse_armes_onu", "cantine_onu": "caisse_armes_onu", "sacs_sable": "caisse_fusils"}
ARMURERIES = {"radio": 26, "plateforme": 7, "bunker_bois": 4, "silo": 7}
# lot C (24/12, EN ATTENTE du choix du propriétaire : False = aucun effet) : valeur voulue d'une salle à carte pleine, par bâtiment (hérals, plus haut palier) ; vertes 600 à 800, les deux
# bleues les plus pauvres vers 1 600. Mêmes places, mêmes tailles : seuls le palier ou l'objet changent, les tables t1 à t6 ne bougent pas
SALLES_RELEVEES = True
SALLES_BUT = {"sanatorium": (650, 5), "ville_mairie": (640, 5), "gaz_controle": (680, 5), "capitainerie": (600, 5), "ville_commissariat": (650, 5), "prison_administration": (740, 5),
              "desert_fort": (1600, 6), "cargo_echoue": (1600, 6)}
SALLES_AUTRES = {"caisse_cartouches": "t5_caisse_optiques", "gilet_caisse": "t4_gilets_pare_balles", "sac_secours": "t5_caisse_medicale_onu", "trousse_soins": "t5_glaciere_vaccins",
                 "malle_pompier": "t5_caisse_medicale_onu", "caisse_securite_civile": "t5_caisse_transmissions", "caisse_radio": "t5_caisse_transmissions", "sac_tactique": "t5_caisse_optiques",
                 "caisses_munitions": "t5_caisse_munitions_lourdes", "caisse_grenades": "t5_caisse_fusees", "caisse_preuves": "t5_caisse_optiques", "cage_scelles": "t5_caisse_munitions_lourdes",
                 "caisse_medicale": "t5_caisse_medicale_onu", "caisse_explosifs": "t5_caisse_fusees", "caisse_munitions_bois": "t5_caisse_munitions_lourdes", "caisse_obus": "t5_caisse_munitions_lourdes",
                 "caisse_fusees": "t6_caisse_scellee", "caisse_optiques": "t6_caisse_prototype", "caisse_transmissions": "t6_boite_noire", "caisse_munitions_lourdes": "t6_caisse_scellee", "etagere_scelles": "t5_etagere_militaire", "etagere_scelles_tombee": "t5_etagere_militaire_tombee",
                 "caisse_medicale_onu": "t6_capsule_echantillons", "armoire_armes": "t6_armoire_forte", "armoire_fusils_ouverte": "t6_armoire_forte", "casier_militaire": "t6_armoire_forte",
                 "casier_militaire_ouvert": "t6_armoire_forte"}
NOM = re.compile(r"^([a-z]+)(\d)(_.*)$")


def tirage(*q):
    """Nombre entre 0 et 1 tiré de coordonnées ou d'un nom, toujours le même."""
    h = 0xCBF29CE484222325
    for c in repr(q).encode():
        h = ((h ^ c) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    h ^= h >> 31
    return ((h * 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF) / 2.0 ** 64


def connus():
    n = set(json.loads((ICI / "donnees/conteneurs.json").read_text(encoding="utf-8")))
    f = ICI / "donnees/meubles_fouillables.json"
    return n | (set(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else set())


def niveau(n):
    m = NOM.match(n)
    return int(m[2]) if m else 0


def jumeau(n, niv, tous):
    """Le même meuble au niveau `niv`, ou None."""
    m = NOM.match(n)
    j = "%s%d%s" % (m[1], niv, m[3]) if m else None
    return j if j in tous else None


def lieu(x, z):
    best = None
    for q in PLAN.ZONES + PLAN.LIEUX + PLAN.HAMEAUX:
        d = math.hypot(x - q["x"], z - q["z"]) / (q["r"] * 1.15 + 10)
        if d < 1 and (best is None or d < best[0]):
            best = (d, q)
    return best or (9.0, None)


def _cases(n):
    from volume import CONT
    return sorted(map(tuple, CONT[n]["cellules"])) if n in CONT else None


def relever_salles(pj, tous, echanger):
    """Lot C : monte un à un les conteneurs les plus bas d'une salle à carte trop pauvre, jusqu'à la valeur voulue."""
    out = []
    for p in pj:
        but, haut = SALLES_BUT.get(p["nom"], (0, 0))
        l = p.get("notes", {}).get("salle") or []
        for s in (l if isinstance(l, list) else [l]) if but else ():
            b = [s["boite"][k] + (p["x"], p["y"], p["z"])[k % 3] for k in range(6)]
            cs = [c for c in p["loot"] if b[0] <= c[0] <= b[3] and b[1] <= c[1] <= b[4] and b[2] <= c[2] <= b[5]]
            v0 = v = sum(VALEURS[niveau(c[3])] for c in cs)
            while v < but:
                mieux = []
                for c in cs:
                    k = niveau(c[3])
                    q = NOM.match(c[3])
                    j = jumeau(c[3], k + 1, tous) or SALLES_AUTRES.get(q[3][1:])
                    if j in tous and k < niveau(j) <= haut and _cases(j) == _cases(c[3]):
                        mieux.append((niveau(j), abs(v + VALEURS[niveau(j)] - VALEURS[k] - but), tirage(c[0], c[1], c[2]), c, j))
                if not mieux:
                    break
                _, _, _, c, j = min(mieux, key=lambda q: q[:3])
                v += VALEURS[niveau(j)] - VALEURS[niveau(c[3])]
                echanger(c, j)
            out.append("%s %d -> %d" % (p["nom"], v0, v))
    return out


def bord_de_mer(T, r=24):
    """Cases de 4 blocs à moins de `r` blocs de la mer (l'eau reliée au bord du monde par plus large qu'une rivière)."""
    eau = np.pad((T["eau"] > T["h"])[2::4, 2::4], 8, constant_values=True)
    lab, _ = nd.label(nd.binary_erosion(eau, iterations=4))
    b = np.unique(np.concatenate([lab[5], lab[-6], lab[:, 5], lab[:, -6]]))
    mer = nd.binary_dilation(np.isin(lab, b[b > 0]), iterations=6) & eau
    return (nd.distance_transform_edt(~mer) * 4 <= r)[8:-8, 8:-8]


def monter(pj, T=None, dire=print):
    """pj : ce qui part dans poses.json (« loot » de chaque pose changé sur place) ; T : terrain fini (pour reconnaître les plages). -> [(x, y, z, ancien nom, nouveau nom)]"""
    cote = bord_de_mer(T) if T is not None else None
    DEMI = 2048

    def mer(x, z):
        return cote is not None and 0 <= x + DEMI < 4 * cote.shape[1] and 0 <= z + DEMI < 4 * cote.shape[0] and bool(cote[(z + DEMI) // 4, (x + DEMI) // 4])
    tous = connus()
    n = Counter(niveau(c[3]) for p in pj for c in p["loot"])
    avant = dict(n)
    grands = {q["id"] for q in PLAN.ZONES}
    lot, petits = [], defaultdict(list)                              # lot : (poids de l'endroit, tirage, conteneur)
    faits = []

    def changer(c, niv):
        j = jumeau(c[3], niv, tous)
        n[niveau(c[3])] -= 1
        n[niv] += 1
        faits.append((int(c[0]), int(c[1]), int(c[2]), c[3], j))
        c[3] = j

    for p in pj:
        salles = p.get("notes", {}).get("salle") or []
        boites = [[s["boite"][k] + (p["x"], p["y"], p["z"])[k % 3] for k in range(6)] for s in (salles if isinstance(salles, list) else [salles])]
        for c in p["loot"]:
            if any(b[0] <= c[0] <= b[3] and b[1] <= c[1] <= b[4] and b[2] <= c[2] <= b[5] for b in boites):
                continue                                              # salle à carte : son mélange est voulu
            d, q = lieu(c[0], c[2])
            if q is None or q["id"] not in grands:
                plage = c[1] < 70 and mer(c[0], c[2])
                petits["plage" if plage else "petit", p["nom"], p["x"], p["z"]].append(c)
                if q is None:
                    continue
            service = bool(SERVICE.search(p["nom"]))
            if q["id"] not in grands:
                poids = 0.6 if service else 0.12
            elif q["genre"] != "ville":
                poids = 0.8
            else:
                poids = 1.0 if service else 0.6 if d < 0.4 else 0.3 if d < 0.7 else 0.12
            lot.append((poids, tirage(c[0], c[1], c[2]), c))
    # petits postes au bord des routes et dans les bois : pas plus d'un T5 sur quatre (ils valaient plus que la prison) ; le reste passe en T4
    baisse = 0
    for (genre, nom, x, z), l in petits.items():
        cinq = sorted((c for c in l if niveau(c[3]) == 5), key=lambda c: tirage(c[0], c[1], c[2], "baisse"))
        if genre == "petit" and lieu(x, z)[1] is None and not nom.startswith("bunker"):
            for c in cinq[max(1, round(len(l) * 0.25)):]:
                if jumeau(c[3], 4, tous):
                    changer(c, 4)
                    baisse += 1
    # surprises
    s = Counter()
    for (genre, nom, x, z), l in sorted(petits.items()):
        part, haut = SURPRISES[genre]
        t = tirage(nom, x, z, "surprise")
        if t >= part or max(niveau(c[3]) for c in l) >= 3:             # tiré au sort, et seulement là où il n'y a rien de mieux
            continue
        for niv in (4, 3) if t < part * haut / part else (3, 4):
            r = [c for c in l if niveau(c[3]) < niv and jumeau(c[3], niv, tous)]
            if r:
                changer(min(r, key=lambda c: tirage(c[0], c[1], c[2], niv)), niv)
                s[genre, niv] += 1
                break
    # T3 -> T4 et T2 -> T4 (services, industrie et bases seulement), puis T2 -> T3
    for (bas, niv), seuil in SEUILS.items():
        for w, t, c in lot:
            if niveau(c[3]) == bas and t / w < seuil and (niv == 3 or w >= 0.8) and jumeau(c[3], niv, tous):
                changer(c, niv)
    # lieu par lieu : un cran de plus sur les conteneurs tirés au sort (services et centre d'abord) jusqu'à la valeur voulue
    par = defaultdict(list)
    for w, t, c in lot:
        par[lieu(c[0], c[2])[1]["id"]].append((t / w, c))
    releves = []
    for id_, (but, haut) in OBJECTIFS.items():
        l = sorted(par.get(id_, ()), key=lambda q: q[0])
        if not l:
            continue
        v0 = v = sum(VALEURS[niveau(c[3])] for _, c in l) / len(l)
        parts = Counter(niveau(c[3]) for _, c in l)
        for tour in range(3):
            for _, c in l:
                k = niveau(c[3]) + 1
                if v >= but or k > haut or (k in PART_HAUTE and parts[k] >= PART_HAUTE[k] * len(l)) or not jumeau(c[3], k, tous):
                    continue
                v += (VALEURS[k] - VALEURS[k - 1]) / len(l)
                parts[k - 1] -= 1
                parts[k] += 1
                changer(c, k)
        releves.append("%s %.0f -> %.0f" % (id_, v0, v))
    def echanger(c, neuf):
        n[niveau(c[3])] -= 1
        n[niveau(neuf)] += 1
        faits.append((int(c[0]), int(c[1]), int(c[2]), c[3], neuf))
        c[3] = neuf
    ess = Counter()
    for p in pj:
        for c in p["loot"]:
            for neuf, seuil in SANS_ESSENCE.get(c[3], ()):
                if tirage(c[0], c[1], c[2], "essence") < seuil:
                    ess[c[3], neuf] += 1
                    echanger(c, neuf)
                    break
    arm = Counter()
    for id_, combien in ARMURERIES.items():
        for _, c in sorted(par.get(id_, ()), key=lambda q: (-niveau(q[1][3]), q[0])):
            q = NOM.match(c[3])
            j = VERS_ARMES.get(q[3][1:]) if q and q[1] == "t" else None
            j = j and "t%s_%s" % (q[2], j)
            if j in tous and _cases(j) == _cases(c[3]) and arm[id_] < combien:
                echanger(c, j)
                arm[id_] += 1
    if SALLES_RELEVEES:
        dire("[niveaux] salles à carte relevées : " + ", ".join(relever_salles(pj, tous, echanger)))
    dire("[niveaux] jerricans sans essence remplacés : %s ; meubles à armes ajoutés : %s" % (dict(Counter({"%s -> %s" % k: v for k, v in ess.items()})), dict(arm)))
    dire("[niveaux] petits postes : %d T5 rendus en T4" % baisse)
    dire("[niveaux] valeur moyenne d'un conteneur relevée : " + ", ".join(releves))
    dire("[niveaux] %d conteneurs montés ; T2 %d -> %d, T3 %d -> %d, T4 %d -> %d ; surprises : %d T3 et %d T4 dans les petits lieux, %d T3 et %d T4 sur les plages"
         % (len(faits), avant.get(2, 0), n[2], avant.get(3, 0), n[3], avant.get(4, 0), n[4], s["petit", 3], s["petit", 4], s["plage", 3], s["plage", 4]))
    return faits


_NEUFS = {}


def poser(A, x0, z0, montee):
    """Change les blocs du morceau A [384, D, L] (coin x0, z0) : seulement là où l'ancien conteneur est bien posé ; son orientation est gardée."""
    D, L = A.shape[1:]
    for x, y, z, vieux, neuf in montee:
        if not (x0 <= x < x0 + L and z0 <= z < z0 + D):
            continue
        i = int(A[y + 64, z - z0, x - x0])
        if i < 2:
            continue
        j = _NEUFS.get((i, neuf))
        if j is None:
            nom, _, etat = B.NOMS[i].partition("[")
            j = _NEUFS[i, neuf] = B.ID("heraliz_loot:" + neuf + ("[" + etat if etat else "")) if nom == "heraliz_loot:" + vieux else i
        if j != i:                                                    # le meuble monté de niveau est parfois plus grand (bibliothèque d'une case -> deux) : ses cases
            from volume import CONT, cellule                        # invisibles en plus sont posées là où la place est libre (29/12 au soir)
            face = B.decouper(B.NOMS[i])[1].get("facing", "south")
            avant = {tuple(k) for k in CONT.get(vieux, {}).get("cellules", [[0, 0, 0]])}
            for d in (cellule(k, face) for k in CONT.get(neuf, {}).get("cellules", [[0, 0, 0]]) if tuple(k) not in avant):
                c = (y + 64 + d[1], z - z0 + d[2], x - x0 + d[0])
                if abs(d[0]) <= 3 and abs(d[2]) <= 3 and 0 <= d[1] <= 3 and 0 <= c[1] < D and 0 <= c[2] < L and c[0] < A.shape[0] and A[c] <= 1:
                    A[c] = B.ID("l:partie[dx=%d,dy=%d,dz=%d]" % (d[0] + 3, d[1], d[2] + 3))
        A[y + 64, z - z0, x - x0] = j
