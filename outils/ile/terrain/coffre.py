"""Terrain calculé, rangé serré pour le dépôt (terrain.xz) : un autre processeur arrondit autrement et l'érosion amplifie le moindre écart, le terrain n'est donc calculé qu'une fois.
  python terrain/coffre.py ranger    terrain.npz -> terrain.xz
  python terrain/coffre.py sortir    terrain.xz -> terrain.npz (GitHub, avant assembler.py)"""
import io
import json
import lzma
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent


def ranger():
    z = np.load(ICI / "terrain.npz")
    tete, corps = [], io.BytesIO()
    for k in z.files:
        a = z[k]
        tete.append([k, a.dtype.str, list(a.shape)])
        if a.ndim == 2 and a.dtype.kind in "iu":
            u = a.astype(a.dtype.str.replace("i", "u"))                    # différences avec la case de gauche puis du haut, sans débordement perdu
            d = u.copy()
            d[:, 1:] -= u[:, :-1]
            e = d.copy()
            e[1:] -= d[:-1]
            b = (e if e.astype(np.int64).std() < d.astype(np.int64).std() else d)
            tete[-1].append("lh" if b is e else "l")
            b = b.tobytes()
            t = u.dtype.itemsize
            corps.write(b"".join(b[i::t] for i in range(t)))
        else:
            tete[-1].append("")
            corps.write(a.tobytes())
    t = json.dumps(tete).encode()
    o = lzma.compress(len(t).to_bytes(4, "little") + t + corps.getvalue(), preset=4)
    (ICI / "terrain.xz").write_bytes(o)
    print("terrain.xz :", len(o) // 1024, "Ko")


def lire(chemin):
    b = lzma.decompress(Path(chemin).read_bytes())
    n = int.from_bytes(b[:4], "little")
    i, out = 4 + n, {}
    for k, ty, forme, m in json.loads(b[4:4 + n]):
        dt = np.dtype(ty)
        nb = int(np.prod(forme)) * dt.itemsize
        c = b[i:i + nb]
        i += nb
        if m:
            t, q = dt.itemsize, nb // dt.itemsize
            r = np.empty(nb, np.uint8)
            for j in range(t):
                r[j::t] = np.frombuffer(c[j * q:(j + 1) * q], np.uint8)
            u = r.tobytes()
            u = np.frombuffer(u, np.dtype(ty.replace("i", "u"))).reshape(forme).copy()
            if m == "lh":
                u = np.cumsum(u, axis=0, dtype=u.dtype)
            u = np.cumsum(u, axis=1, dtype=u.dtype)
            out[k] = u.astype(dt)
        else:
            out[k] = np.frombuffer(c, dt).reshape(forme)
    return out


def sortir():
    np.savez(ICI / "terrain.npz", **lire(ICI / "terrain.xz"))
    print("terrain.npz prêt")


if __name__ == "__main__":
    {"ranger": ranger, "sortir": sortir}[sys.argv[1]]()
