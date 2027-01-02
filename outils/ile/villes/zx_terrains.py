"""Terrains de clan (02/01, nouveau système de bases : places fixes de 31 × 31 blocs, `ARCHITECTURE.md`, « Terrains de clan »).

Chaque terrain de `donnees/terrains.json` est aplani ici : un carré de 37 × 37 (31 de terrain et 3 blocs de bord libres) d'un seul niveau et d'une seule matière
(herbe, terre, neige ou sable tassé selon le lieu), raccordé autour en pente douce comme les replats (`zy_replats.py`), sans arbre, rocher, fourré ni herbe :
le carré est noté « bâti » (`occupe` = 9), la végétation s'en écarte toute seule, et les replats ou petites scènes qui tombaient dessus sont sautés.
Quatre piquets aux coins (2 blocs) et deux à l'entrée (3 blocs), hors du carré : des poteaux de clôture en sapin, aucun bloc neuf ; un chemin de terre (une piste
de sable tassé dans le désert) rejoint la voie la plus proche si elle passe à moins de 60 blocs.
Passe après les villes et les scènes de bord de route, avant `zy_replats.py` et `zz_decouvertes.py` (ordre des noms).

    python outils/ile/villes/zx_terrains.py placer [72] [--refaire]   choisit les places (une fois, avant la mise en ligne) : écrit donnees/terrains.json et le fichier du serveur
    python outils/ile/villes/zx_terrains.py ecrire     réécrit serveur/config/crac/terrains.json d'après la liste

`placer` lit le sol tel qu'il est au moment où ce programme passe : `HZ_TERRAINS=photo python outils/ile/assembler.py plan` l'enregistre dans
`cache/terrains_sol.npz` et s'arrête là (5 minutes) ; il lit aussi le masque des bases et les points du jeu du dernier `jeu.py` (`sorties/jeu`).
Une place prise depuis par autre chose est sautée et dite ; le contrôle `revue/c8_terrains.py` la signale (liste et fichier du serveur ne correspondent plus)."""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

VOIES, POSES = [], []
O = 2048
ICI = Path(__file__).resolve().parent.parent
PLACES = ICI / "donnees/terrains.json"
SERVEUR = ICI.parents[1] / "serveur/config/crac/terrains.json"
PHOTO = ICI / "cache/terrains_sol.npz"
COTE, BORD = 31, 3                                                  # le terrain, et son bord libre
R = COTE // 2 + BORD                                                # 18 : le carré plat va de -18 à +18
PIQUET = R + 1                                                      # piquets à 19 du milieu : hors du carré et de son bord
PENTE = 0.42                                                        # montée par bloc du raccord, comme les replats
LARGE = 24                                                          # largeur regardée autour du carré pour le raccord
TERRASSEMENT = 3.0                                                  # au-delà, on choisit une autre place
VOISIN, INTERDIT, CHEMIN = 90, 60, 60                               # entre deux terrains ; d'un lieu à éviter ; longueur du chemin de terre
HERBE, HERBE_SECHE, TERRE, GRAVIER, ROCHE, SABLE, NEIGE, GRES, LITIERE, BOUE, SABLE_TASSE, HERBE_MORTE, GALETS, GLACE, FALAISE, MOUSSE = range(16)   # terrain/matieres.py
FAMILLE = {HERBE: HERBE, HERBE_SECHE: HERBE_SECHE, HERBE_MORTE: HERBE_MORTE, LITIERE: HERBE, MOUSSE: HERBE, BOUE: HERBE, TERRE: TERRE, GRAVIER: TERRE, GALETS: TERRE,
           NEIGE: NEIGE, GLACE: NEIGE, SABLE: SABLE_TASSE, SABLE_TASSE: SABLE_TASSE, GRES: SABLE_TASSE}
VEC = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
GENRES = ("ville", "campagne", "recule")


def lire():
    """[{id, x, y, z, sens, genre, chemin}] ; y : le bloc de sol (le dessus du sol est à y + 1)."""
    if not PLACES.exists():
        return []
    return json.loads(PLACES.read_text(encoding="utf-8"))["terrains"]


def dehors(w):
    """Distance au carré plat (0 dedans), coins arrondis, sur une fenêtre de demi-côté w."""
    zz, xx = np.mgrid[-w:w + 1, -w:w + 1].astype(np.float32)
    return np.hypot(np.maximum(np.abs(xx) - R, 0), np.maximum(np.abs(zz) - R, 0))


def raccord(s, d, cible):
    """Hauteurs neuves : plat dans le carré, puis pente douce vers le relief d'avant, d'autant plus longue que le sol est loin."""
    large = np.clip(np.abs(s - cible) / PENTE * 1.5, 5, LARGE - 2)
    t = np.clip(d / large, 0, 1)
    t = t * t * (3 - 2 * t)
    return np.where(d <= 0, cible, cible + (s - cible) * t).astype(np.float32)


def matiere(mat, bio):
    """Une seule matière pour tout le carré : celle du lieu (herbe, terre, neige, sable tassé)."""
    f = np.array([FAMILLE.get(int(m), HERBE) for m in range(64)])[np.minimum(mat, 63)]
    v, n = np.unique(f, return_counts=True)
    m = int(v[n.argmax()])
    if m == TERRE and (n.max() < 0.6 * f.size):                       # un peu de gravier dans un pré : de l'herbe
        m = HERBE
    return m


def trace(x, z, sens, but):
    """Cases (x, z) d'un chemin de deux blocs de large, de l'entrée (au bord du carré) jusqu'à la case de voie `but`."""
    dx, dz = VEC[sens]
    a = (x + dx * (R + 1), z + dz * (R + 1))
    n = max(abs(but[0] - a[0]), abs(but[1] - a[1])) * 2 + 1
    cote = (0, 1) if abs(but[0] - a[0]) >= abs(but[1] - a[1]) else (1, 0)      # la seconde case, en travers du sens de marche
    out = {}
    for t in np.linspace(0, 1, n):
        px, pz = int(round(a[0] + (but[0] - a[0]) * t)), int(round(a[1] + (but[1] - a[1]) * t))
        out[(px, pz)] = out[(px + cote[0], pz + cote[1])] = 1
    return list(out)


def amenager(T, poses):
    if os.environ.get("HZ_TERRAINS") == "photo":                      # le sol tel que ce programme le trouve, pour « placer » ; on s'arrête là
        PHOTO.parent.mkdir(exist_ok=True)
        np.savez_compressed(PHOTO, **{k: np.asarray(T[k]) for k in ("h", "n", "occupe", "eau", "bio", "foret", "mat")})
        print("[terrains] sol enregistré dans %s ; arrêt voulu" % PHOTO.name, flush=True)
        os._exit(0)
    pts, faits, sautes = [], 0, []
    w = R + LARGE
    d = dehors(w)
    import blocs as B
    piquet = B.ID("minecraft:spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]")
    for t in lire():
        x, z, y = t["x"], t["z"], t["y"]
        c = (slice(z + O - w, z + O + w + 1), slice(x + O - w, x + O + w + 1))
        s = T["h"][c].astype(np.float32) + 1 + T["n"][c].astype(np.float32) / 8
        neuf = raccord(s, d, y + 1.0)
        change = np.abs(neuf - s) > .06
        occ = T["occupe"][c]
        libre = (occ == 0) & (T["eau"][c] < -90)
        if (change & ~libre).any() or (~libre & (d <= 0)).any() or np.abs(s - (y + 1.0))[d <= 0].max() > TERRASSEMENT + .5:
            sautes.append(t["id"])
            continue
        e = np.round(neuf * 8).astype(np.int32)
        T["h"][c][change] = (e // 8 - 1)[change]
        T["n"][c][change] = (e % 8)[change]
        carre = d <= 0
        T["h"][c][carre] = y
        T["n"][c][carre] = 0
        T["mat"][c][carre] = matiere(T["mat"][c][carre], T["bio"][c][carre])
        T["foret"][c][d < 4] = 0                                      # une clairière : aucun tronc au bord non plus
        lis = (d >= 4) & (d < 9)
        T["foret"][c][lis] = (T["foret"][c][lis] * .5).astype(T["foret"].dtype)
        occ[carre] = 9                                                # « bâti » : ni arbre, ni fourré, ni herbe, ni replat, ni petite scène dessus
        if t.get("chemin"):                                           # chemin jusqu'à la voie, sans arbre, sur le sol tel qu'il est : de la terre, une piste de sable tassé dans le désert
            for a, b in trace(x, z, t["sens"], t["chemin"]):
                if -O <= a < O and -O <= b < O and T["occupe"][b + O, a + O] == 0 and T["eau"][b + O, a + O] < -90:
                    T["mat"][b + O, a + O] = SABLE_TASSE if FAMILLE.get(int(T["mat"][b + O, a + O])) == SABLE_TASSE else TERRE
                    T["occupe"][b + O, a + O] = 3
                    T["foret"][b + O, a + O] = 0
        for a, b in ((-PIQUET, -PIQUET), (PIQUET, -PIQUET), (-PIQUET, PIQUET), (PIQUET, PIQUET)):
            pts += _piquet(T, x + a, z + b, 2, piquet)
        dx, dz = VEC[t["sens"]]
        for k in (-2, 3):                                             # l'entrée : deux piquets plus hauts, de part et d'autre du chemin
            pts += _piquet(T, x + dx * PIQUET + abs(dz) * k, z + dz * PIQUET + abs(dx) * k, 3, piquet)
        faits += 1
    print("[terrains] %d terrains de clan aplanis%s" % (faits, (", %d sautés (place prise) : %s" % (len(sautes), ", ".join(sautes))) if sautes else ""), flush=True)
    return np.asarray(pts, np.int64).reshape(-1, 4), []


def _piquet(T, x, z, haut, bloc):
    """Un piquet posé sur le sol, si la case est libre, sèche et à plat (jamais dans une voie ni dans l'eau)."""
    if not (-O <= x < O and -O <= z < O) or T["occupe"][z + O, x + O] not in (0, 3) or T["eau"][z + O, x + O] > -90:
        return []
    T["occupe"][z + O, x + O] = 3                                     # pas d'arbre sur le piquet
    T["n"][z + O, x + O] = 0
    y = int(T["h"][z + O, x + O])
    return [(x, y + 1 + k, z, bloc) for k in range(haut)]


def ecrire(dire=print):
    """serveur/config/crac/terrains.json d'après la liste (id figé, bloc de sol du milieu, sens de l'entrée)."""
    L = lire()
    aide = ("Terrains de clan de la carte, écrits par la fabrication de l'île (outils/ile/villes/zx_terrains.py, liste outils/ile/donnees/terrains.json). id : nom unique "
            "(figé) ; x, y, z : bloc de sol du milieu du terrain de 31 × 31 ; sens : côté de l'entrée (north, south, east, west). Relu par /recharger terrains.")
    lignes = ",\n".join('    {"id": %s, "x": %d, "y": %d, "z": %d, "sens": "%s"}' % (json.dumps(t["id"]), t["x"], t["y"], t["z"], t["sens"]) for t in L)
    SERVEUR.write_text('{\n  "_aide": %s,\n  "terrains": [\n%s\n  ]\n}\n' % (json.dumps(aide, ensure_ascii=False), lignes), encoding="utf-8")
    dire("%s : %d terrains" % (SERVEUR.name, len(L)))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if sys.argv[1:2] == ["ecrire"]:
        ecrire()
    elif sys.argv[1:2] == ["placer"]:
        if PLACES.exists() and "--refaire" not in sys.argv:
            sys.exit("%s existe déjà : « placer » referait toute la liste et renuméroterait les terrains (identifiants figés une fois la carte en ligne).\n"
                     "Avant la mise en ligne seulement : ajouter --refaire. Après : retoucher la liste à la main, puis « ecrire »." % PLACES.name)
        import _terrains_placer
        nombres = [a for a in sys.argv[2:] if a.isdigit()]
        _terrains_placer.placer(int(nombres[0]) if nombres else 72)
        ecrire()
    else:
        print(__doc__)
