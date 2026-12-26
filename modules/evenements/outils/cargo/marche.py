"""Un joueur (0,6 × 1,8, monte 0,6, saute 1,25) parcourt le corps solide du navire (coque.bin) : remplissage au quart de bloc, échelles comprises.
  python marche.py <coque.bin>     dit quelles pièces et quelles caisses sont atteintes depuis le pont, avec et sans les échelles"""
import gzip
import struct
import sys
from collections import deque
from pathlib import Path

import numpy as np

LIEUX = {"pont": (-20.5, 6.1, 3.5), "gaillard": (37.5, 9.1, -3.5), "poupe": (-50.5, 6.1, 1.5), "niveau 1": (-39.5, 6.1, 0), "niveau 2": (-39.5, 9.6, 0), "niveau 3": (-39.5, 13.1, 0), "passerelle": (-29.5, 16.6, 0),
         "aileron": (-29, 16.6, 8), "toit": (-30, 20.4, 0), "machines": (-22.5, -4.9, 1.5), "cale avant": (30.5, -4.9, .5), "cale arrière": (1.5, -4.9, .5), "barre": (-49.5, 1.1, 2), "mess": (-26, 6.1, 2),
         "cabine 1": (-39.5, 9.6, 3), "cabine 2": (-35, 9.6, 3), "cabine 3": (-30.8, 9.6, 3), "cabine 4": (-26.3, 9.6, 3), "commandant": (-28, 13.1, 2.6), "radio": (-36, 13.1, 2.6), "infirmerie": (-27.5, 6.1, -3),
         "caisse passerelle": (-33.5, 16.6, -.5), "caisse cale": (31.5, -4.9, -4.5), "caisse machines": (-28.5, -4.9, 4.3), "caisse gaillard": (39.5, 9.1, 3.5)}


class Bord:
    def __init__(self, f):
        b = gzip.decompress(Path(f).read_bytes())
        _, nx, ny, nz, self.ox, self.oy, self.oz, n = struct.unpack(">I6hI", b[:20])
        self.n = nx, ny, nz
        o, P = 20, np.zeros((n + 2, 8, 8, 8), bool)                    # volume au huitième de bloc
        for i in range(n):
            k = b[o]
            q = np.frombuffer(b, np.uint8, k * 6, o + 1).reshape(-1, 6).astype(int)
            o += 1 + k * 6
            for x0, y0, z0, x1, y1, z1 in q:
                P[i + 2, y0 // 2:(y1 + 1) // 2, z0 // 2:(z1 + 1) // 2, x0 // 2:(x1 + 1) // 2] = True
        c = np.frombuffer(b, ">i2", nx * ny * nz, o).reshape(ny, nz, nx).astype(int)
        self.echelles = np.frombuffer(b, np.uint8, nx * ny * nz, o + nx * ny * nz * 2).reshape(ny, nz, nx) & 2
        V = P[c].transpose(0, 3, 1, 4, 2, 5).reshape(ny * 8, nz * 8, nx * 8)
        self.t = V.shape
        S = np.zeros(np.array(V.shape) + 1, np.int32)
        S[1:, 1:, 1:] = V.cumsum(0).cumsum(1).cumsum(2)
        self.S = S

    def plein(self, y0, y1, z0, z1, x0, x1):
        S = self.S
        y0, z0, x0 = max(y0, 0), max(z0, 0), max(x0, 0)
        y1, z1, x1 = min(y1, self.t[0]), min(z1, self.t[1]), min(x1, self.t[2])
        if y1 <= y0 or z1 <= z0 or x1 <= x0:
            return 0
        return S[y1, z1, x1] - S[y0, z1, x1] - S[y1, z0, x1] - S[y1, z1, x0] + S[y0, z0, x1] + S[y0, z1, x0] + S[y1, z0, x0] - S[y0, z0, x0]

    def tient(self, x, y, z):
        return self.plein(y, y + 15, z - 2, z + 3, x - 2, x + 3) == 0

    def sol(self, x, y, z):
        """Descend jusqu'au sol (chute de 3 blocs au plus)."""
        k = 0
        while self.plein(y - 1, y, z - 2, z + 3, x - 2, x + 3) == 0:
            y -= 1
            k += 1
            if k > 24 or y < 1:
                return None
        return y

    def echelle(self, x, y, z):
        j, k, i = y // 8, z // 8, x // 8
        nx, ny, nz = self.n
        return 0 <= j < ny and 0 <= k < nz and 0 <= i < nx and self.echelles[j, k, i] > 0

    def place(self, x, y, z):
        return int((x - self.ox) * 8), int((y - self.oy) * 8), int((z - self.oz) * 8)

    def depuis(self, x, y, z, sans_echelle=False):
        """Toutes les places (huitièmes de bloc) où ses pieds peuvent aller."""
        x, y, z = self.place(x, y, z)
        s = x, self.sol(x, y, z), z
        vu, Q = {s}, deque([s])
        while Q:
            x, y, z = Q.popleft()
            N = []
            for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                for m in range(11):                                   # marche de 0,625, saut de 1,25
                    if self.tient(x + a, y + m, z + b) and (m == 0 or self.tient(x, y + m, z)):
                        h = self.sol(x + a, y + m, z + b)
                        if h is not None:
                            N.append((x + a, h, z + b))
                        elif not sans_echelle and self.echelle(x + a, y + m, z + b):
                            N.append((x + a, y + m, z + b))
                        break
            if not sans_echelle and self.echelle(x, y + 2, z):
                N += [(x, y + m, z) for m in (2, -2) if self.tient(x, y + m, z)]
                if self.echelle(x, y, z):
                    N += [(x + a, y, z + b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)) if self.tient(x + a, y, z + b)]
            for p in N:
                if p not in vu and 0 < p[1] < self.t[0]:
                    vu.add(p)
                    Q.append(p)
        return vu


if __name__ == "__main__":
    B = Bord(sys.argv[1])
    for sans in (False, True):
        v, col = B.depuis(-20.5, 6.1, 3.5, sans), {}
        for x, y, z in v:
            col.setdefault((x // 4, z // 4), []).append(y)
        print("échelles interdites" if sans else "échelles permises", len(v), "places")
        for n, (x, y, z) in LIEUX.items():
            q = B.place(x, y, z)
            ok = any(abs(h - q[1]) <= 4 for i in (-1, 0, 1) for k in (-1, 0, 1) for h in col.get((q[0] // 4 + i, q[2] // 4 + k), []))
            print("   %-18s %s" % (n, "atteint" if ok else "PAS ATTEINT"))
