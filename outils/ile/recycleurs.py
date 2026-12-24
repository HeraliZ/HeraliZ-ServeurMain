"""Recycleurs de terrain (24/12) : huit machines partagées (bloc heraliz_quetes:recycleur_carte, deux cases de large) dans huit bâtiments de l'île. Sur l'ancienne carte,
le staff les posait en jeu ; ici elles sont dans le bâtiment lui-même : vues, données du jeu et régions les voient toutes pareil.
La place est cherchée toute seule : contre un mur plein, de l'air au-dessus, devant une aire libre où l'on arrive à pied, jamais près d'une porte ni sur un objet, et sans
couper un passage (la circulation du bâtiment est recalculée). Un bâtiment qui change garde sa machine, déplacée s'il le faut ; aucune place : la fabrication le dit.

Branchement dans assembler.py (deux lignes) :
    lire_villes(), avant « return out » :              recycleurs.choisir(out)
    volume(), après « v = R.construire(...) » :        if (opts or {}).get("recycleur"): recycleurs.poser(v)
Le repère de la carte M se pose tout seul (« carte recycleurs chercher », dans le lot de commandes)."""
import re

import numpy as np

import blocs as B
import plan as PLAN

# (nom du bâtiment, id de la zone où il est) ; le premier trouvé dans l'ordre des villes
LIEUX = [("casse_bureau", "casse"), ("gare_fret", "port"), ("scierie", "marbois"), ("ville_garage", "tcherno"), ("atelier_naval", "port"), ("gaz_atelier", "gaz"),
         ("desert_station", "mirage"), ("aero_hangar_entretien", "aerodrome")]
DEVANT = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
HORAIRE = {"north": "east", "east": "south", "south": "west", "west": "north"}                        # la case de droite de la machine, vue de face : Recycleur.partie()
SANS_CORPS = re.compile(r"_carpet|jonchee|papiers|tache_|tapis_|cables_au_sol|toile_")


def choisir(villes):
    """villes : [(fichier, VOIES, POSES)]. Ajoute l'option « recycleur » aux bâtiments voulus (leurs options sont recopiées, jamais partagées)."""
    for nom, zone in LIEUX:
        q0 = PLAN.ZONE[zone]
        faits = [(((q[2] - q0["x"]) ** 2 + (q[3] - q0["z"]) ** 2), i, j) for i, (_, _, l) in enumerate(villes) for j, q in enumerate(l) if q[0] == nom]
        if not faits:
            print("[recycleurs] pas de %s près de %s : machine pas posée" % (nom, q0["nom"]))
            continue
        _, i, j = min(faits)
        q = list(villes[i][2][j])
        q[5:] = [dict(q[5] if len(q) > 5 and q[5] else {}, recycleur=True)]
        villes[i][2][j] = q
    return villes


def places(v):
    """[(note, x, y, z, face)] des places possibles, les meilleures d'abord. v : volume pas encore tourné."""
    v.controler(False)
    A, vu = v.a, v.vu
    H, P, L = A.shape
    noms = [B.NOMS[i] if i < len(B.NOMS) else "" for i in range(int(A.max()) + 1)]
    plein = np.array([i > 1 and B.DEFS[B.base(i)]["plein"] for i in range(len(noms))])[A]
    libre = (A == 1) | np.array([bool(i > 1 and SANS_CORPS.search(noms[i])) for i in range(len(noms))])[A]
    air = A == 1
    porte = np.array([i > 1 and ("hinge" in B.DEFS[B.base(i)]["p"] or "part_role" in B.DEFS[B.base(i)]["p"] or noms[i].startswith("heralisz_bunker:")) for i in range(len(noms))])[A]
    entrees = np.array([(e["p"][0], e["p"][1] + v.cave, e["p"][2]) for e in v.notes.get("entrees", [])] or [(L // 2, v.cave + 1, P // 2)], float)
    out = []
    for y, z, x in np.argwhere(vu & air):
        if not (v.cave < y < H - 4):
            continue
        for face, (dx, dz) in DEVANT.items():
            sx, sz = DEVANT[HORAIRE[face]]
            c = [(z, x), (z + sz, x + sx)]
            if not all(2 <= a < P - 2 and 2 <= b < L - 2 for a, b in c):
                continue
            ok = all(air[y:y + 3, a, b].all() and plein[y - 1, a, b] and plein[y, a - dz, b - dx] and plein[y + 1, a - dz, b - dx] for a, b in c)
            # devant : deux cases de profondeur où l'on tient debout
            ok = ok and all(vu[y, a + dz * k, b + dx * k] and libre[y, a + dz * k, b + dx * k] and air[y + 1, a + dz * k, b + dx * k] for a, b in c for k in (1, 2))
            if not ok:
                continue
            a0, a1, b0, b1 = min(z, z + sz) - 2, max(z, z + sz) + 3, min(x, x + sx) - 2, max(x, x + sx) + 3
            if porte[y:y + 2, max(0, a0):a1, max(0, b0):b1].any():
                continue
            m = [(z + dz * k + sz * s, x + dx * k + sx * s) for k in range(1, 5) for s in range(-2, 4)]
            place = sum(0 <= a < P and 0 <= b < L and bool(libre[y, a, b]) and bool(vu[y, a, b]) for a, b in m)              # aire libre devant, 24 cases au plus
            loin = np.abs(entrees - (x, y, z)).dot((1, 3, 1)).min()                                                    # près d'une entrée, au même étage
            out.append((place - 0.35 * loin, int(x), int(y) - v.cave, int(z), face))
    return sorted(out, reverse=True)


def poser(v):
    """Pose la machine dans le volume (pas encore tourné). Vrai si elle y est."""
    l = places(v)
    avant = int(v.vu.sum())
    garde = v.a.copy()
    for _, x, y, z, face in l[:12]:
        sx, sz = DEVANT[HORAIRE[face]]
        v.a[y + v.cave, z, x] = B.ID("heraliz_quetes:recycleur_carte[facing=%s,marche=false]" % face)
        v.a[y + v.cave, z + sz, x + sx] = B.ID("heraliz_quetes:recycleur_carte_partie[facing=%s]" % face)
        v.controler(False)
        if int(v.vu.sum()) >= avant - 6:                              # les deux cases prises (et le dessus) : aucun passage coupé
            v.notes["recycleur"] = {"p": [x, y, z], "face": face}
            return True
        v.a[...] = garde
    print("[recycleurs] aucune place dans ce bâtiment (%d essayées)" % len(l))
    return False
