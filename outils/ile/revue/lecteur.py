"""Lecteur du monde fabriqué pour la revue « logique ».

  python3 -I lecteur.py cache        lit toutes les régions une fois et les garde (cache/r.X.Z.npz + cache/palette.json)

Ensuite, les autres scripts font :  import lecteur as L ; M = L.Monde() ; M.boite(x0, z0, x1, z1) -> tableau [384, dz, dx] d'indices,
L.NOMS[i] = nom complet du bloc (avec ses états), L.BASE[i] = nom sans états.
Indice y = Y + 64.  Le dossier de la carte se donne par la variable HZ_CARTE (sinon : outils/ile/sorties/monde, écrit par `assembler.py regions`).
"""
import gzip
import json
import os
import sys
import zlib
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
DEPOT = Path(os.environ.get("HZ_DEPOT", Path(__file__).resolve().parents[3]))
CARTE = Path(os.environ.get("HZ_CARTE", ICI.parent / "sorties" / "monde"))        # le monde que `assembler.py regions` vient d'écrire
TRAVAIL = Path(os.environ.get("HZ_REVUE", ICI))                    # où vont cache/, sorties/ et le rapport (une carte = un dossier de travail)
CACHE = TRAVAIL / "cache"
sys.path[:0] = [str(DEPOT / "outils" / "ile"), str(DEPOT / "outils")]
import carte_monde as CM  # noqa: E402
import comparer_cartes as CC  # noqa: E402


def _region(f, idx):
    b = f.read_bytes()
    W = np.zeros((384, 512, 512), np.uint16)
    vu = np.zeros((32, 32), bool)
    for i in range(1024):
        o = int.from_bytes(b[4 * i:4 * i + 3], "big") * 4096
        if not o:
            continue
        n, c = int.from_bytes(b[o:o + 4], "big"), b[o + 4]
        d = b[o + 5:o + 4 + n]
        q = CC.sections(zlib.decompress(d) if c == 2 else gzip.decompress(d) if c == 1 else d)
        cx, cz = q["x"] % 32, q["z"] % 32
        vu[cz, cx] = True
        for s in q["s"]:
            if s["p"] and -4 <= s["Y"] < 20:
                t = np.array([idx.setdefault(p, len(idx)) for p in s["p"]], np.uint16)
                y = (s["Y"] + 4) * 16
                W[y:y + 16, cz * 16:cz * 16 + 16, cx * 16:cx * 16 + 16] = t[CM.indices(s["d"], len(t), 4096, 4)].reshape(16, 16, 16) if s["d"] is not None and len(t) > 1 else t[0]
    return W, vu


def cache():
    CACHE.mkdir(exist_ok=True)
    fp = CACHE / "palette.json"
    idx = {n: i for i, n in enumerate(json.loads(fp.read_text()))} if fp.exists() else {"minecraft:air": 0}
    import time
    for f in sorted((CARTE / "region").glob("r.*.mca")):
        g = CACHE / (f.stem + ".npz")
        if g.exists():
            continue
        t = time.time()
        W, vu = _region(f, idx)
        assert len(idx) < 65536
        np.savez_compressed(g, W=W, vu=vu)
        fp.write_text(json.dumps(list(idx)))
        print(f.name, "%.0f s" % (time.time() - t), len(idx), "blocs", flush=True)


class Monde:
    def __init__(self, garde=6):
        self.r = {}
        self.ordre = []
        self.garde = garde
        global NOMS, BASE
        NOMS = json.loads((CACHE / "palette.json").read_text())
        BASE = [n.split("[")[0] for n in NOMS]
        self.noms, self.base = NOMS, BASE

    def region(self, rx, rz):
        k = (rx, rz)
        if k not in self.r:
            f = CACHE / ("r.%d.%d.npz" % k)
            self.r[k] = np.load(f)["W"] if f.exists() else None
            self.ordre.append(k)
            while len(self.ordre) > self.garde:
                self.r.pop(self.ordre.pop(0), None)
        return self.r[k]

    def boite(self, x0, z0, x1, z1):
        """Blocs [384, z1-z0, x1-x0] (bornes hautes exclues) ; 0 = air hors des régions écrites."""
        N = np.zeros((384, z1 - z0, x1 - x0), np.uint16)
        for rx in range(x0 >> 9, ((x1 - 1) >> 9) + 1):
            for rz in range(z0 >> 9, ((z1 - 1) >> 9) + 1):
                R = self.region(rx, rz)
                if R is None:
                    continue
                ax, az, bx, bz = max(x0, rx * 512), max(z0, rz * 512), min(x1, rx * 512 + 512), min(z1, rz * 512 + 512)
                N[:, az - z0:bz - z0, ax - x0:bx - x0] = R[:, az - rz * 512:bz - rz * 512, ax - rx * 512:bx - rx * 512]
        return N

    def bloc(self, x, y, z):
        R = self.region(x >> 9, z >> 9)
        return NOMS[R[y + 64, z & 511, x & 511]] if R is not None and -64 <= y < 320 else "minecraft:air"


def regions():
    return sorted(tuple(int(v) for v in f.stem.split(".")[1:]) for f in CACHE.glob("r.*.npz"))


if __name__ == "__main__":
    if sys.argv[1:] == ["cache"]:
        cache()
