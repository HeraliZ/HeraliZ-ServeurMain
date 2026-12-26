"""Contrôle des repères du jeu (cargo.json) sur le corps du navire (coque.bin) : chaque caisse posée sur un sol plein, sa face avant dégagée, chaque garde debout ; propose la case libre la plus
proche sinon.   python reperes.py <coque.bin> <cargo.json>"""
import gzip
import json
import struct
import sys

import numpy as np


class Grille:
    def __init__(self, f):
        b = gzip.decompress(open(f, "rb").read())
        _, self.nx, self.ny, self.nz, self.ox, self.oy, self.oz, n = struct.unpack(">I6hI", b[:20])
        o, B = 20, []
        for _ in range(n):
            k = b[o]
            B.append(np.frombuffer(b, np.uint8, k * 6, o + 1).reshape(-1, 6).astype(int))
            o += 1 + k * 6
        c = np.frombuffer(b, ">i2", self.nx * self.ny * self.nz, o).reshape(self.ny, self.nz, self.nx).astype(int)
        # volume au quart de bloc (y, z, x)
        P = np.zeros((len(B) + 2, 4, 4, 4), bool)
        for i, q in enumerate(B):
            v = np.zeros((16, 16, 16), bool)
            for x0, y0, z0, x1, y1, z1 in q:
                v[y0:y1, z0:z1, x0:x1] = True
            P[i + 2] = v.reshape(4, 4, 4, 4, 4, 4).mean((1, 3, 5)) > .3
        self.v = P[c].transpose(0, 3, 1, 4, 2, 5).reshape(self.ny * 4, self.nz * 4, self.nx * 4)

    def plein(self, x0, y0, z0, x1, y1, z1):
        q = [round(a * 4) for a in (y0 - self.oy, y1 - self.oy, z0 - self.oz, z1 - self.oz, x0 - self.ox, x1 - self.ox)]
        return self.v[q[0]:q[1], q[2]:q[3], q[4]:q[5]]

    def case(self, x, y, z):
        """Case libre (deux de haut) sur un sol plein."""
        return not self.plein(x, y, z, x + 1, y + 2, z + 1).any() and self.plein(x, y - .25, z, x + 1, y, z + 1).all()

    def debout(self, x, y, z):
        """Un homme tient ici : hauteur de ses pieds, ou None."""
        for h in np.arange(y + 1, y - 1.3, -.25):
            if self.plein(x - .25, h - .25, z - .25, x + .25, h, z + .25).any() and not self.plein(x - .25, h, z - .25, x + .25, h + 1.75, z + .25).any():
                return float(h)
        return None


FACES = {"+x": (1, 0), "-x": (-1, 0), "+z": (0, 1), "-z": (0, -1)}


def proche(G, x, y, z):
    """Case libre la plus proche au même étage et sa meilleure face."""
    L = []
    for a in range(x - 7, x + 8):
        for b in range(z - 7, z + 8):
            if not G.case(a, y, b):
                continue
            for f, (i, j) in FACES.items():
                t = [G.debout(a + .5 + i * k, y, b + .5 + j * k) for k in (1, 2)]
                dos = 0 if G.plein(a - max(i, 0) * .25 + (1 if i < 0 else 0), y, b - max(j, 0) * .25 + (1 if j < 0 else 0), a - max(i, 0) * .25 + (1 if i < 0 else 0) + (.25 if i else 1), y + 1, b - max(j, 0) * .25 + (1 if j < 0 else 0) + (.25 if j else 1)).any() else 1
                if all(q is not None for q in t):
                    L.append((abs(a - x) + abs(b - z) + dos * .5, a, b, f))
    return min(L) if L else None


def main():
    G, d, faux = Grille(sys.argv[1]), json.load(open(sys.argv[2], encoding="utf-8")), 0
    for c in d["caisses"] + d.get("conteneurs", []):
        x, y, z = c["case"]
        i, j = FACES[c["face"]]
        ok = G.case(x, y, z) and all(G.debout(x + .5 + i * k, y, z + .5 + j * k) is not None for k in (1, 2))
        print("%-10s %-28s %s %s %s" % (c.get("nom", ""), c["conteneur"], c["case"], c["face"], "ok" if ok else "MAUVAISE PLACE, essayer %s" % (proche(G, x, y, z),)))
        faux += not ok
    for g in d["gardes"]["groupes"]:
        for p in g["postes"]:
            for q in p.get("ronde") or [p["place"]]:
                h, zone = G.debout(*q), g["zone"]
                bon = h is not None and zone[0] <= q[0] <= zone[3] and zone[1] <= h <= zone[4] and zone[2] <= q[2] <= zone[5]
                if not bon:
                    r = [(abs(a) + abs(b), q[0] + a, G.debout(q[0] + a, q[1], q[2] + b), q[2] + b) for a in np.arange(-4, 4.1, .5) for b in np.arange(-4, 4.1, .5) if G.debout(q[0] + a, q[1], q[2] + b) is not None]
                    print(g["nom"], q, "MAUVAIS POSTE (sol %s), essayer" % h, min(r)[1:] if r else None)
                    faux += 1
    print("%d repère(s) mauvais" % faux)
    return 1 if faux else 0


if __name__ == "__main__":
    sys.exit(main())
