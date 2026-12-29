"""Épaves de voitures à la vraie taille (29/12, revue de logique).

Le propriétaire : « une voiture, faut pas qu'elle fasse qu'un bloc de largeur, au moins 3-4 blocs ». Les cinq épaves d'une case (`heralisz_utils:epave_rouge`,
`epave_bleue`, `epave_brulee`, `epave_retournee`, `voiture_couchee` : 3 × 1,8 × 1, la taille d'un jouet) ne vont plus sur la carte. Règle générale, une fois tout
le plan posé (`assembler.py plan`) : chaque petite épave, d'où qu'elle vienne (rue ou jardin d'une ville, scène d'un lieu, bâtiment), devient l'épave pleine
taille des décors, `heraliz_decors:voiture_accidentee` (4,5 × 2,1 × 1,3 ; huit cases, 2 × 4), dans le même sens, si elle a sa place :

  - ses huit cases libres (air, herbes, couche fine du sol), rien de dur juste au-dessus, un sol sous six cases au moins ;
  - aucune porte contre elle (on ne bouche pas une entrée) ;
  - sinon tournée d'un quart, sinon descendue sur ce qui est dessous (piles de la casse), sinon retirée.

Depuis le 29/12 au soir (« la casse est faite de quatre voitures beiges identiques »), la place est d'abord proposée à un véhicule varié qui existe déjà à la
vraie taille, sans butin (`VARIES` : voitures civiles 1 et 5 en quatre couleurs, pick-up, camionnettes, tracteur rouillé à la campagne et dans les casses), jamais de
la même silhouette qu'un voisin à moins de 14 blocs quand une autre tient, tourné et décalé au hasard de sa place ; la voiture accidentée reste le dernier recours
(elle seule se glisse sur les râteliers de la casse). Dans les casses et les fourrières seulement, une épave sur quatre au plus devient une voiture à fouiller qui
existe déjà (`t1_vehicule_civil_1` à `9`) : le plan les compte comme du butin de rue (`amenagement_epaves_<lieu>` de poses.json, puis `jeu.py`).
Aucun bloc ni modèle nouveau. Les programmes des lieux écrivent toujours « u:epave_… » (un emplacement d'épave) ;
c'est ici qu'elle prend sa taille. `garde(A)` : dernier filet à l'écriture d'une région (il ne doit rien trouver).
"""
import re
import zlib

import numpy as np

import blocs as B
from volume import DROITE, OPP, VEC

PETITES = ("heralisz_utils:epave_rouge", "heralisz_utils:epave_bleue", "heralisz_utils:epave_brulee", "heralisz_utils:epave_retournee", "heralisz_utils:voiture_couchee")
GRANDE = "heraliz_decors:voiture_accidentee"
R = 9                                                                   # demi-fenêtre regardée autour d'une épave
_T = {}


def tables():
    """Par identifiant de bloc : petite épave, remplaçable, appui, porte, dur."""
    n = len(B.NOMS)
    if _T.get("n") != n:
        pe, re_, ap, po, du = (np.zeros(n, bool) for _ in range(5))
        for i in range(2, n):
            b, pr = B.decouper(B.NOMS[i])
            d = B.DEFS.get(b, {})
            dur = d.get("dur", True)
            couche = b.startswith("heraliz_decors:couche_") and "niveau" in pr
            pe[i] = b in PETITES
            du[i] = dur and not couche
            re_[i] = not dur or (couche and int(pr["niveau"]) < 8) or b in ("minecraft:snow",)
            ap[i] = dur and not pe[i] and (not couche or int(pr["niveau"]) >= 4)
            po[i] = b.endswith("_door") or ":porte" in b or b.endswith("_fence_gate") or "portillon" in b
        re_[:2] = True
        _T.update(n=n, t=(pe, re_, ap, po, du))
    return _T["t"]



def _cases(face, a0, c0):
    dx, dz = VEC[DROITE[face]]
    bx, bz = VEC[OPP[face]]
    return [("r%d_%s" % (c, "gd"[a]), dx * (a - a0) + bx * (c - c0), dz * (a - a0) + bz * (c - c0)) for c in range(4) for a in range(2)]


def chercher(volume_a, cave):
    """Cases (x, y, z) locales des petites épaves d'un Volume."""
    pe = tables()[0]
    u = np.unique(volume_a)
    u = u[pe[u]] if len(u) else u
    if not len(u):
        return []
    return [(int(x), int(y) - cave, int(z)) for y, z, x in np.argwhere(np.isin(volume_a, u))]


# ------------------------------------------------------------------------------------------------ variété (29/12 au soir : « quatre voitures beiges identiques »)
# Véhicules pleine taille qui existent déjà, sans butin : (bloc, famille, poids, lieux). Une famille = une silhouette ; ses couleurs sont des variantes.
VARIES = [("l:vehicules_voiture_civile_1_%s" % c, "civile_1", 2, None) for c in ("rouge", "jaune", "orange", "verte")] + \
         [("l:vehicules_voiture_civile_5_%s" % c, "civile_5", 2, None) for c in ("bleue", "jaune", "orange", "rouge")] + \
         [("l:vehicules_pick_up", "pick_up", 3, None)] + [("l:vehicules_camionnette_%s" % c, "camionnette", 1, None) for c in ("jaune", "rouge", "verte")] + \
         [("d:tracteur_rouille", "tracteur", 3, ("campagne", "casse"))]
FOUILLES = ["l:t1_vehicule_civil_%d" % k for k in range(1, 10)]          # voitures à fouiller : casses et fourrières seulement, une épave sur quatre au plus
PART_FOUILLE = 4
VOISIN = 14                                                             # « côte à côte » : à moins de 14 blocs
_G = {}


def gabarit(nom, face):
    """Cases d'un véhicule tourné vers `face`, relevées sur un volume d'essai : [(dx, dy, dz, identifiant)] autour de sa case d'origine."""
    if (nom, face) not in _G:
        from volume import Volume
        v = Volume(17, 8, 17)
        (v.conteneur if nom.startswith("l:") else v.meuble)(8, 1, 8, nom[2:], face, forcer=True)
        _G[(nom, face)] = [(int(x) - 8, int(y) - v.cave - 1, int(z) - 8, int(v.a[y, z, x])) for y, z, x in np.argwhere(v.a > 1)]
    return _G[(nom, face)]


def _hasard(x, z, g):
    v = (int(x) * 374761393 + int(z) * 668265263 + g * 2246822519) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF) / 65536.0


def _tient(A, y, cases, a0, b0):
    """Le véhicule (cases du gabarit) décalé de (a0, b0) tient-il autour de l'épave, au centre de la fenêtre A ? Toutes ses cases libres, un sol sous huit
    cases au sol sur dix, aucune porte contre lui."""
    pe, re_, ap, po, du = tables()
    sol, appuis = 0, 0
    for a, dy, b, _ in cases:
        X, Zc, Y = a - a0 + R, b - b0 + R, y + dy + 64
        if not (1 <= X < 2 * R and 1 <= Zc < 2 * R):
            return False
        c = int(A[Y, Zc, X])
        if not (re_[c] or pe[c]):
            return False
        if dy == 0:
            if po[A[Y - 1:Y + 3, Zc - 1:Zc + 2, X - 1:X + 2]].any():
                return False
            sol += 1
            appuis += bool(ap[A[Y - 1, Zc, X]])
    return appuis >= 0.8 * sol


def _varie(A, x, y, z, face, lieu, poses, fouille):
    """Un véhicule varié à la place de l'épave : (nom, famille, [(X, Y, Z, identifiant)]) ou None. Jamais la famille d'un voisin quand une autre tient."""
    pres = {f for (u, w, f, _) in poses if abs(u - x) <= VOISIN and abs(w - z) <= VOISIN}
    noms_pres = {n for (u, w, _, n) in poses if abs(u - x) <= VOISIN and abs(w - z) <= VOISIN}
    cand = [(n, f) for n, f, poids, ou in VARIES if (ou is None or lieu in ou) for _ in range(poids)] + [(GRANDE, "accidentee")] * 4
    cand.sort(key=lambda q: _hasard(x * 31 + zlib.crc32(q[0].encode()) % 997, z, 7))
    ordre, vus = [], set()
    if fouille:
        k = int(_hasard(x, z, 11) * len(FOUILLES))
        ordre += [(FOUILLES[(k + i) % len(FOUILLES)], "fouille") for i in range(3)]
    for q in [q for q in cand if q[1] not in pres] + [q for q in cand if q[1] in pres and q[0] not in noms_pres]:
        if q[0] not in vus:
            vus.add(q[0])
            ordre.append(q)
    faces = (face, OPP[face]) if _hasard(x, z, 3) < 0.5 else (OPP[face], face)
    if lieu == "casse":                                                # dans une casse, les voitures sont rangées dans tous les sens
        faces = tuple(sorted((face, DROITE[face], OPP[face], OPP[DROITE[face]]), key=lambda f: _hasard(x, z, 5 + len(f) + ord(f[0]))))
    for nom, fam in ordre:
        if nom == GRANDE:
            return None                                                # son tour : la pose d'origine (plus bas) sait la tourner et la descendre
        for f in faces:
            g = gabarit(nom, f)
            sols = [(a, b) for a, dy, b, _ in g if dy == 0]
            ca, cb = sum(a for a, _ in sols) / len(sols), sum(b for _, b in sols) / len(sols)
            ancres = sorted(sols, key=lambda q: (q[0] - ca) ** 2 + (q[1] - cb) ** 2)[:5]
            ancres.sort(key=lambda q: _hasard(x + q[0], z + q[1], 9))  # écarts variés : l'épave n'est pas toujours au milieu de la voiture
            for a0, b0 in ancres:
                if _tient(A, y, g, a0, b0):
                    return nom, fam, [(x + a - a0, y + dy, z + b - b0, i) for a, dy, b, i in g]
    return None

SUR_VEHICULE = re.compile(r"voiture|vehicule|:partie|tracteur|camion|pick_up|carcasse|bus_")


def remplacer(P, zone, cellules, lieu=None):
    """cellules : [(x, y, z)] du monde où une petite épave a été écrite ; lieu(x, z) -> "casse", "parking", "campagne" ou "ville".
    Renvoie (points [n, 4] à poser en dernier, bilan) ; bilan["fouilles"] : [(x, y, z, conteneur)] des voitures à fouiller ajoutées."""
    pts, neuf, poses = [], {}, []
    bilan = {"petites": 0, "remplacees": 0, "tournees": 0, "descendues": 0, "retirees": [], "recouvertes": 0, "familles": {}, "fouilles": []}
    vues = {}                                                          # par lieu à fouille : épaves vues, voitures à fouiller posées
    for x, y, z in sorted(set(cellules), key=lambda q: (q[1], q[2], q[0])):
        A, _ = zone(P, x - R, z - R, 2 * R + 1, 2 * R + 1)
        for (u, v, w), i in neuf.items():
            if abs(u - x) <= R and abs(w - z) <= R:
                A[v + 64, w - z + R, u - x + R] = i
        pe, re_, ap, po, du = tables()
        i0 = int(A[y + 64, R, R])
        if not pe[i0]:
            bilan["recouvertes"] += int((x, y, z) in neuf)
            continue
        bilan["petites"] += 1
        face = B.decouper(B.NOMS[i0])[1].get("facing", "south")
        ou = lieu(x, z) if lieu else "ville"
        n_vu = vues.setdefault(ou, [0, 0])
        n_vu[0] += 1
        fouille = ou in ("casse", "parking") and (n_vu[1] + 1) * PART_FOUILLE <= n_vu[0] + 1
        pile = bool(pe[A[y + 65:y + 68, R - 3:R + 4, R - 3:R + 4]].any())                   # une autre épave posée dessus, ou un véhicule dessous : le tas garde
        pile = pile or bool(pe[A[y + 61:y + 64, R, R]].any()) or bool(SUR_VEHICULE.search(B.NOMS[int(A[y + 63, R, R])]))   # la voiture accidentée
        v = None if ou == "ratelier" or pile else _varie(A, x, y, z, face, ou, poses, fouille)   # sur un râtelier aussi : elle seule sait s'y glisser
        if v is not None:
            nom, fam, cases = v
            pts.append((x, y, z, 1))
            neuf[(x, y, z)] = 1
            for X, Y, Z, i in cases:
                pts.append((X, Y, Z, i))
                neuf[(X, Y, Z)] = i
            poses.append((x, z, fam, nom))
            bilan["remplacees"] += 1
            bilan["familles"][fam] = bilan["familles"].get(fam, 0) + 1
            if fam == "fouille":
                n_vu[1] += 1
                o = next(q for q in cases if not B.NOMS[q[3]].startswith("heraliz_loot:partie"))
                bilan["fouilles"].append((o[0], o[1], o[2], nom[2:]))
            continue
        mieux = None
        for tour, f in enumerate((face, DROITE[face], OPP[face], OPP[DROITE[face]])):
            for dy in (0, -1, -2):
                for c0 in (1, 2, 0, 3):
                    for a0 in (0, 1):
                        ok, appuis = True, 0
                        for _, a, b in _cases(f, a0, c0):
                            Y, Zc, Xc = y + dy + 64, b + R, a + R
                            c = int(A[Y, Zc, Xc])
                            if not (re_[c] or pe[c]) or du[A[Y + 1, Zc, Xc]] and not pe[A[Y + 1, Zc, Xc]] or po[A[Y - 1:Y + 3, Zc - 1:Zc + 2, Xc - 1:Xc + 2]].any():
                                ok = False
                                break
                            appuis += bool(ap[A[Y - 1, Zc, Xc]])
                        if ok and appuis >= (6 if dy == 0 else 8):
                            mieux = (f, dy, a0, c0)
                            break
                    if mieux:
                        break
                if mieux:
                    break
            if mieux:
                bilan["tournees"] += tour % 2
                break
        if mieux is None:
            pts.append((x, y, z, 1))
            neuf[(x, y, z)] = 1
            bilan["retirees"].append((x, y, z))
            continue
        f, dy, a0, c0 = mieux
        bilan["remplacees"] += 1
        bilan["descendues"] += dy != 0
        bilan["familles"]["accidentee"] = bilan["familles"].get("accidentee", 0) + 1
        poses.append((x, z, "accidentee", GRANDE))
        if dy:
            pts.append((x, y, z, 1))
            neuf[(x, y, z)] = 1
        for p, a, b in _cases(f, a0, c0):
            i = B.ID("%s[facing=%s,partie=%s]" % (GRANDE, f, p))
            pts.append((x + a, y + dy, z + b, i))
            neuf[(x + a, y + dy, z + b)] = i
    return np.asarray(pts, np.int64).reshape(-1, 4), bilan


def garde(A):
    """Dernier filet, à l'écriture d'une région : une petite épave restée là est retirée. Renvoie leur nombre (0 attendu)."""
    pe = tables()[0]
    n = 0
    for y in range(A.shape[0]):
        m = pe[A[y]]
        if m.any():
            n += int(m.sum())
            A[y][m] = 1
    return n
