"""Ce que les contrôles partagent : poses (bâtiments), lieu d'un point, cases où un joueur tient debout, parcours à pied."""
import json
import os
import sys
from collections import deque

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import lecteur as L  # noqa: E402

SORTIE = L.TRAVAIL / "sorties"
SORTIE.mkdir(exist_ok=True)


def liste(v):
    return v if isinstance(v, list) else [v] if v else []


class Carte:
    def __init__(self, garde=6):
        self.M = L.Monde(garde=garde)
        K.charger(L.NOMS)
        f = L.CARTE / "poses.json"                     # dans une carte téléchargée ; à côté du monde (sorties/poses.json) pour une carte faite ici
        self.poses = json.load(open(f if f.exists() else L.CARTE.parent / "poses.json"))
        for i, p in enumerate(self.poses):
            p["i"] = i
            p["ancien"] = p["nom"].startswith("ancien_")
            p["entrees_m"] = [dict(e, m=[a + b for a, b in zip(e["p"], (p["x"], p["y"], p["z"]))]) for e in liste(p["notes"].get("entrees")) if isinstance(e, dict) and "p" in e]
        self.bat = [p for p in self.poses if p["taille"][0] and p["taille"][2]]
        self.grille = {}
        for p in self.bat:
            for gx in range(p["x"] >> 5, ((p["x"] + p["taille"][0]) >> 5) + 1):
                for gz in range(p["z"] >> 5, ((p["z"] + p["taille"][2]) >> 5) + 1):
                    self.grille.setdefault((gx, gz), []).append(p)
        self._cx = np.array([p["x"] + p["taille"][0] / 2 for p in self.bat])
        self._cz = np.array([p["z"] + p["taille"][2] / 2 for p in self.bat])
        # emprise de tous les bâtiments (pour « dehors »)
        self._emp = {}

    def pose(self, x, z, marge=0, y=None):
        """Le bâtiment de poses.json dont l'emprise contient (x, z), le plus petit d'abord ; None dehors."""
        m = None
        for gx in range((x - marge) >> 5, ((x + marge) >> 5) + 1):
            for gz in range((z - marge) >> 5, ((z + marge) >> 5) + 1):
                for p in self.grille.get((gx, gz), ()):
                    if p["x"] - marge <= x < p["x"] + p["taille"][0] + marge and p["z"] - marge <= z < p["z"] + p["taille"][2] + marge:
                        if y is not None and not (p["y"] - p["taille"][3] - 3 <= y <= p["y"] + p["taille"][1] + 3):
                            continue
                        if m is None or p["taille"][0] * p["taille"][2] < m["taille"][0] * m["taille"][2]:
                            m = p
        return m

    def lieu(self, x, z):
        p = self.pose(x, z, 2)
        if p:
            return p["ville"]
        d = np.hypot(self._cx - x, self._cz - z)
        i = int(d.argmin())
        return self.bat[i]["ville"] if d[i] < 140 else "campagne"

    def sorte(self, p):
        return "dehors" if p is None else "ancien" if p["ancien"] else "fabriqué"


# ------------------------------------------------------------------ marche
def masques(N):
    """Pour un bloc de monde N[y, z, x] : (debout, passe, appui). debout[y] : un joueur peut avoir les pieds dans la case."""
    cat = K.CAT[N]
    P = K.PASSE[N]
    trappe = np.array(["trapdoor" in b for b in K.BASES])[N]
    S = np.isin(cat, (K.PLEIN, K.BAS, K.OBJET, K.CLOTURE)) | trappe
    Bs = cat == K.BAS
    E = np.isin(cat, (K.ECHELLE, K.EAU))
    D = np.zeros_like(P)
    D[1:-1] = P[2:] & ((P[1:-1] & (S[:-2] | E[1:-1] | E[:-2])) | Bs[1:-1])
    return D, P, S, E, cat


def parcours(D, P, E, graines):
    """Cases atteintes à pied depuis les graines [(y, z, x)] : pas de côté avec une marche d'un bloc vers le haut, chute de 3 au plus, échelles et eau à la verticale."""
    ny, nz, nx = D.shape
    Dl, Pl, El = D.tolist(), P.tolist(), E.tolist()
    A = np.zeros(D.shape, bool).tolist()
    f = deque()
    for g in graines:
        y, z, x = g
        if 0 < y < ny - 2 and 0 <= z < nz and 0 <= x < nx and Dl[y][z][x] and not A[y][z][x]:
            A[y][z][x] = True
            f.append((y, z, x))
    while f:
        y, z, x = f.popleft()
        haut = Pl[y + 2][z][x]
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            z2, x2 = z + dz, x + dx
            if not (0 <= z2 < nz and 0 <= x2 < nx):
                continue
            for dy in (0, 1, -1, -2, -3):
                y2 = y + dy
                if not (0 < y2 < ny - 2) or A[y2][z2][x2] or not Dl[y2][z2][x2]:
                    continue
                if dy == 1 and not haut:
                    continue
                if dy < 0:
                    ok = True
                    for yy in range(y2 + 2, y + 2):
                        if not Pl[yy][z2][x2]:
                            ok = False
                            break
                    if not ok:
                        continue
                A[y2][z2][x2] = True
                f.append((y2, z2, x2))
        if El[y][z][x] or El[y - 1][z][x] or El[y + 1][z][x]:
            for y2 in (y + 1, y - 1):
                if 0 < y2 < ny - 2 and not A[y2][z][x] and Pl[y2][z][x] and Pl[y2 + 1][z][x] and (El[y2][z][x] or El[y2 - 1][z][x] or Dl[y2][z][x]):
                    A[y2][z][x] = True
                    f.append((y2, z, x))
    return np.array(A, bool)


def autour(M, x, y, z, r=2, dy=(-1, 3)):
    """Petit plan des blocs autour d'un point, pour vérifier un exemple à la main : une ligne par étage."""
    out = []
    for yy in range(y + dy[1], y + dy[0] - 1, -1):
        out.append("y=%d" % yy)
        for zz in range(z - r, z + r + 1):
            out.append("   " + " | ".join("%-22s" % M.bloc(xx, yy, zz).replace("minecraft:", "").replace("heraliz_decors:", "d:").replace("heraliz_loot:", "l:")[:22] for xx in range(x - r, x + r + 1)))
    return "\n".join(out)


class Sol:
    """Cartes de surface de toute la carte (écrites par passe.py), en un seul tableau par champ : S.haut[z - S.z0, x - S.x0]."""

    def __init__(self, champs=("haut", "bloc")):
        rs = L.regions()
        self.x0, self.z0 = min(r[0] for r in rs) * 512, min(r[1] for r in rs) * 512
        self.x1, self.z1 = (max(r[0] for r in rs) + 1) * 512, (max(r[1] for r in rs) + 1) * 512
        for c in champs:
            setattr(self, c, None)
        for rx, rz in rs:
            d = np.load(L.CACHE / ("sol_%d_%d.npz" % (rx, rz)))
            for c in champs:
                a = d[c]
                if getattr(self, c) is None:
                    setattr(self, c, np.full((self.z1 - self.z0, self.x1 - self.x0), -999 if a.dtype == np.int16 else 0, a.dtype))
                getattr(self, c)[rz * 512 - self.z0:rz * 512 - self.z0 + 512, rx * 512 - self.x0:rx * 512 - self.x0 + 512] = a

    def h(self, x, z):
        return int(self.haut[z - self.z0, x - self.x0]) if self.x0 <= x < self.x1 and self.z0 <= z < self.z1 else -999


def objets():
    d = np.load(L.CACHE / "objets.npz")
    return d["x"], d["y"].astype(np.int32), d["z"], d["i"]
