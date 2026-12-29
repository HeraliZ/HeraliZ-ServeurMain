"""Épaves de voitures à la vraie taille (29/12, revue de logique).

Le propriétaire : « une voiture, faut pas qu'elle fasse qu'un bloc de largeur, au moins 3-4 blocs ». Les cinq épaves d'une case (`heralisz_utils:epave_rouge`,
`epave_bleue`, `epave_brulee`, `epave_retournee`, `voiture_couchee` : 3 × 1,8 × 1, la taille d'un jouet) ne vont plus sur la carte. Règle générale, une fois tout
le plan posé (`assembler.py plan`) : chaque petite épave, d'où qu'elle vienne (rue ou jardin d'une ville, scène d'un lieu, bâtiment), devient l'épave pleine
taille des décors, `heraliz_decors:voiture_accidentee` (4,5 × 2,1 × 1,3 ; huit cases, 2 × 4), dans le même sens, si elle a sa place :

  - ses huit cases libres (air, herbes, couche fine du sol), rien de dur juste au-dessus, un sol sous six cases au moins ;
  - aucune porte contre elle (on ne bouche pas une entrée) ;
  - sinon tournée d'un quart, sinon descendue sur ce qui est dessous (piles de la casse), sinon retirée.

Aucun bloc ni modèle nouveau, aucun conteneur en plus : le butin ne bouge pas. Les programmes des lieux écrivent toujours « u:epave_… » (un emplacement d'épave) ;
c'est ici qu'elle prend sa taille. `garde(A)` : dernier filet à l'écriture d'une région (il ne doit rien trouver).
"""
import numpy as np

import blocs as B
from volume import DROITE, OPP, VEC

PETITES = ("heralisz_utils:epave_rouge", "heralisz_utils:epave_bleue", "heralisz_utils:epave_brulee", "heralisz_utils:epave_retournee", "heralisz_utils:voiture_couchee")
GRANDE = "heraliz_decors:voiture_accidentee"
R = 7                                                                   # demi-fenêtre regardée autour d'une épave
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


def remplacer(P, zone, cellules):
    """cellules : [(x, y, z)] du monde où une petite épave a été écrite. Renvoie (points [n, 4] à poser en dernier, bilan)."""
    pts, neuf = [], {}
    bilan = {"petites": 0, "remplacees": 0, "tournees": 0, "descendues": 0, "retirees": [], "recouvertes": 0}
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
