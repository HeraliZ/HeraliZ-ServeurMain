"""Trouver les pièces d'un volume, vite : où l'on marche à couvert, coupé aux portes et aux passages étroits ; ce qui y est déjà ; ce que l'on atteint à pied.

    from _pieces import pieces, vu
    for q in pieces(v): print(q.y, q.boite, q.n, q.meubles, q.ferme, q.haut, q.noms)"""
from collections import Counter

import numpy as np
from numba import njit

import _degats as D
import blocs as B
import _scenes as SC

BATI = {"plein", "demi", "marche", "vitre", "mince"}
_T = {"n": 0}


def tables():
    """Par état : corps (comme Volume.controler), bâti ?, meuble (qui prend de la place) ?"""
    n = len(B.NOMS)
    if _T["n"] < n:
        a = _T["n"]
        c = np.array([SC._corps(i) for i in range(a, n)], np.int8)
        g = [D.genre(i) for i in range(a, n)]
        b = np.array([x in BATI for x in g], bool)
        m = np.array([x == "objet" and k == 1 for x, k in zip(g, c)], bool)
        for k, x in (("corps", c), ("bati", b), ("meuble", m)):
            _T[k] = np.concatenate([_T[k], x]) if a else x
        _T["n"] = n
    return _T["corps"], _T["bati"], _T["meuble"]


@njit(cache=True)
def _vu(D, dep):
    """Les mêmes règles que Volume.controler : cases où l'on arrive à pied depuis les entrées."""
    H, P, L = D.shape
    vu = np.zeros((H, P, L), np.bool_)
    f = np.zeros((H * P * L + 8, 3), np.int32)
    a = b = 0
    for i in range(dep.shape[0]):
        y, z, x = dep[i]
        if 0 <= y < H and 0 <= z < P and 0 <= x < L and not vu[y, z, x]:
            vu[y, z, x] = True
            f[b] = dep[i]
            b += 1
    while a < b:
        y, z, x = f[a]
        a += 1
        ech = D[y, z, x] == 3
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            z2, x2 = z + dz, x + dx
            if not (0 <= z2 < P and 0 <= x2 < L):
                continue
            for dy in (0, 1, -1, -2, -3):
                y2 = y + dy
                if not (0 <= y2 < H) or vu[y2, z2, x2] or D[y2, z2, x2] == 1 or (y2 + 1 < H and (D[y2 + 1, z2, x2] == 1 or D[y2 + 1, z2, x2] == 2)):
                    continue
                if dy == 1 and y + 2 < H and (D[y + 2, z, x] == 1 or D[y + 2, z, x] == 2):
                    continue
                if dy < 0:
                    non = False
                    for k in range(dy + 1, 2):
                        if 0 <= y + k < H and (D[y + k, z2, x2] == 1 or D[y + k, z2, x2] == 2):
                            non = True
                    if non:
                        continue
                if not (y2 == 0 or D[y2 - 1, z2, x2] in (1, 2, 4) or D[y2, z2, x2] in (2, 3)):
                    continue
                vu[y2, z2, x2] = True
                f[b, 0], f[b, 1], f[b, 2] = y2, z2, x2
                b += 1
        if ech or (y + 1 < H and D[y + 1, z, x] == 3) or (y > 0 and D[y - 1, z, x] == 3):
            for dy in (1, -1):
                y2 = y + dy
                if 0 <= y2 < H and not vu[y2, z, x] and (D[y2, z, x] == 3 or D[y2, z, x] == 0):
                    vu[y2, z, x] = True
                    f[b, 0], f[b, 1], f[b, 2] = y2, z, x
                    b += 1
    return vu


def vu(v):
    """Tableau [y + cave, z, x] : vrai là où l'on arrive à pied."""
    corps, _, _ = tables()
    d = corps[v.a].copy()
    d[:v.cave + 1][v.a[:v.cave + 1] == 0] = 1
    e = [(q["p"][1] + v.cave, q["p"][2], q["p"][0]) for q in v.notes.get("entrees", [])]
    return _vu(d, np.array(e, np.int32).reshape(-1, 3))


@njit(cache=True)
def _morceaux(M):
    """Numérote les morceaux d'un masque [z, x] (4 voisins)."""
    P, L = M.shape
    r, n = np.zeros((P, L), np.int32), 0
    f = np.zeros((P * L + 4, 2), np.int32)
    for z0 in range(P):
        for x0 in range(L):
            if M[z0, x0] and r[z0, x0] == 0:
                n += 1
                r[z0, x0] = n
                f[0, 0], f[0, 1] = z0, x0
                a, b = 0, 1
                while a < b:
                    z, x = f[a]
                    a += 1
                    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        u, w = z + dz, x + dx
                        if 0 <= u < P and 0 <= w < L and M[u, w] and r[u, w] == 0:
                            r[u, w] = n
                            f[b, 0], f[b, 1] = u, w
                            b += 1
    return r, n


class Piece:
    """y : où l'on marche ; boite : (x0, z0, x1, z1) ; masque [z - z0, x - x0] ; n : cases au sol ; meubles : cases prises ; ferme : part du tour qui est bâtie ;
    haut : hauteur libre ; noms : Counter des meubles et conteneurs ; atteint : part des cases libres où l'on arrive ; sol : bloc du plancher ;
    creve : ouvertures sur le dehors (vitres tombées, mur ouvert), comptées tout autour ;
    vue : cases (x, z) à laisser libres pour qu'une porte à carte se voie depuis chaque entrée de la pièce ;
    marches : cases d'escalier au bord de la pièce (un palier n'est pas une chambre)."""
    __slots__ = ("y", "boite", "masque", "n", "meubles", "ferme", "haut", "noms", "atteint", "sol", "loot", "creve", "vue", "marches")

    @property
    def libre(s):
        return s.n - s.meubles

    @property
    def cotes(s):
        x0, z0, x1, z1 = s.boite
        return x1 - x0 + 1, z1 - z0 + 1


def _vue(entrees, grandes):
    """Cases à garder libres : devant la grande porte (6 de profondeur, une de plus de chaque côté), et tout le long du regard depuis chaque entrée."""
    r = set()
    for x, z, dx, dz in grandes:
        for n in range(0, 7):
            for c in (-1, 0, 1):
                r.add((x - dx * n + dz * c, z - dz * n + dx * c))
    pas = max(1, len(entrees) // 12)                                     # une grande ouverture compte pour quelques regards, pas pour cent
    for ex, ez in entrees[::pas]:
        for x, z, _, _ in grandes:
            n = max(abs(x - ex), abs(z - ez), 1)
            for i in range(n + 1):
                r.add((round(ex + (x - ex) * i / n), round(ez + (z - ez) * i / n)))
    return frozenset((int(x), int(z)) for x, z in r)


def _etend(M):
    r = M.copy()
    r[1:] |= M[:-1]
    r[:-1] |= M[1:]
    q = r.copy()
    q[:, 1:] |= r[:, :-1]
    q[:, :-1] |= r[:, 1:]
    return q


def _retrait(M):
    r = np.zeros_like(M)
    r[1:-1, 1:-1] = M[1:-1, 1:-1]
    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        r[1:-1, 1:-1] &= M[1 + a:M.shape[0] - 1 + a, 1 + b:M.shape[1] - 1 + b]
    return r


def pieces(v, mini=9, vus=None, hmax=16):
    """Pièces couvertes d'au moins `mini` cases, à partir de 3 cases de large (les couloirs plus étroits n'en sont pas)."""
    corps, bati, meuble = tables()
    A = v.a
    H = A.shape[0]
    C, F, Me = corps[A], bati[A], meuble[A]
    plafond = np.full(A.shape, 99, np.int16)                             # hauteur du premier bloc bâti au-dessus
    for y in range(H - 2, -1, -1):
        plafond[y] = np.where(F[y + 1], 1, np.minimum(plafond[y + 1] + 1, 99))
    r = []
    for y in range(1, H - 1):
        sol = F[y - 1] & (C[y - 1] == 1)
        if y <= v.cave + 1:
            sol = sol | (A[y - 1] == 0)
        I = sol & (A[y] > 0) & (A[y + 1] > 0) & ~F[y] & ~F[y + 1] & (C[y] != 4) & (C[y] != 3) & (C[y + 1] != 4) & (plafond[y] <= hmax)
        if I.sum() < mini:
            continue
        O = _etend(_retrait(I))
        lab, n = _morceaux(O)
        if not n:
            continue
        tailles = np.bincount(lab.ravel())
        for k in range(1, n + 1):
            if tailles[k] < mini:
                continue
            zs, xs = np.nonzero(lab == k)
            z0, z1, x0, x1 = zs.min(), zs.max(), xs.min(), xs.max()
            m = lab[z0:z1 + 1, x0:x1 + 1] == k
            q = Piece()
            q.y, q.boite, q.masque, q.n = int(y) - v.cave, (int(x0), int(z0), int(x1), int(z1)), m, int(tailles[k])
            q.meubles = int((Me[y, z0:z1 + 1, x0:x1 + 1] & m).sum())
            # tour : cases voisines hors de la pièce ; bâties, portes ou ouvertes
            M = np.zeros((m.shape[0] + 2, m.shape[1] + 2), bool)
            M[1:-1, 1:-1] = m
            clos = ouvert = creve = marches = 0
            entrees, grandes = [], []
            for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                c = np.argwhere(M & ~np.roll(np.roll(M, -dz, 0), -dx, 1))
                for a, b in c:
                    z, x = z0 + a - 1 + dz, x0 + b - 1 + dx
                    if 0 <= z < A.shape[1] and 0 <= x < A.shape[2]:
                        marches += bool(C[y, z, x] == 2 or C[y, z, x] == 0 and C[y - 1, z, x] == 2)
                        if any(SC._grande_porte(int(A[y + h, z, x])) for h in (0, 1) if y + h < H):
                            grandes.append((x - dx, z - dz, dx, dz))
                        elif C[y, z, x] in (0, 2, 3, 4) and not F[y, z, x] and C[y + 1, z, x] in (0, 3, 4) and not F[y + 1, z, x] and A[y, z, x] > 0:
                            entrees.append((x - dx, z - dz))
                    if not (0 <= z < A.shape[1] and 0 <= x < A.shape[2]) or A[y, z, x] == 0:
                        ouvert += 1
                        creve += 1
                    elif F[y, z, x] or F[y + 1, z, x] or C[y, z, x] == 4:
                        clos += 1
                        creve += bool(F[y, z, x] and A[y + 1, z, x] < 2)       # allège en place, plus de vitre
                    else:
                        ouvert += 1
            q.ferme, q.creve, q.marches = clos / max(1, clos + ouvert), int(creve), int(marches)
            q.vue = _vue(entrees, grandes) if grandes else frozenset()
            q.haut = int(np.median(plafond[y, z0:z1 + 1, x0:x1 + 1][m]))
            ids = np.concatenate([A[y, z0:z1 + 1, x0:x1 + 1][m], A[y + 1, z0:z1 + 1, x0:x1 + 1][m]])
            q.noms = Counter()
            for i, c in zip(*np.unique(ids[ids > 1], return_counts=True)):
                nom = B.base(int(i))
                if nom != "heraliz_loot:partie" and ("case=" not in B.NOMS[i] or "case=0" in B.NOMS[i].replace("case=0,", "case=0]").replace("case=0]", "case=0")):
                    if "case=" not in B.NOMS[i] or B.decouper(B.NOMS[i])[1]["case"] == "0":
                        q.noms[nom.split(":")[1]] += int(c)
            q.loot = [l for l in v.loot if l[1] == q.y and x0 <= l[0] <= x1 and z0 <= l[2] <= z1 and m[l[2] - z0, l[0] - x0]]
            lib = m & ~Me[y, z0:z1 + 1, x0:x1 + 1]
            q.atteint = float((vus[y, z0:z1 + 1, x0:x1 + 1] & lib).sum() / max(1, lib.sum())) if vus is not None else 1.0
            s = A[y - 1, z0:z1 + 1, x0:x1 + 1][m]
            q.sol = B.base(int(np.bincount(s).argmax())) if s.max() > 1 else ""
            r.append(q)
    return r
