"""Deux cartes livrées comparées bloc par bloc (carte_ile.zip de la Release) : ce qui change, rangé en nature (arbres, buissons, herbes, sol des bois) et en tout le reste.
  python outils/ile/comparer_cartes.py ancienne.zip nouvelle.zip [fils]     code de sortie 1 si autre chose que de la nature a changé"""
import gzip
import multiprocessing as mp
import re
import sys
import zipfile
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

for _r in (Path(__file__).resolve().parents[1], Path(__file__).resolve().parents[2] / "outils", Path.cwd() / "outils"):
    if (_r / "carte_monde.py").exists():
        sys.path.insert(0, str(_r))
import carte_monde as CM  # noqa: E402

NATURE = re.compile(r"heraliz_decors:(arbre_|couche_(litiere|herbe|mousse|touffe|terre|neige)|litiere|mousse_sol|tronc_couche|touffe)|minecraft:(air|cave_air|void_air|grass|tall_grass|fern|large_fern|"
                    r"dandelion|azure_bluet|oxeye_daisy|cornflower|poppy|brown_mushroom|red_mushroom|dead_bush|moss_block|grass_block|dirt|lily_pad|sugar_cane|snow_block)(\[|$)")
AIR = ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")


def sections(data):
    """[(Y, palette avec les états, données)] d'un tronçon, et sa place."""
    r = CM.Nbt(data)
    r.i = 1
    r.chaine()
    o = {"s": []}

    def liste(t):
        n = int.from_bytes(r.d[r.i + 1:r.i + 5], "big")
        r.i += 5
        for _ in range(n):
            s = {"Y": None, "p": [], "d": None}

            def palette(t3, s=s):
                n3 = int.from_bytes(r.d[r.i + 1:r.i + 5], "big")
                r.i += 5
                for _ in range(n3):
                    c = ["", ""]

                    def etats(t4, c=c):
                        q = []
                        while r.d[r.i]:
                            r.i += 1
                            k = r.chaine()
                            q.append(k + "=" + r.chaine())
                        r.i += 1
                        c[1] = "[" + ",".join(sorted(q)) + "]"
                    r.compose({"Name": lambda t4, c=c: c.__setitem__(0, r.chaine()), "Properties": etats})
                    s["p"].append("minecraft:air" if c[0] in AIR else c[0] + c[1])
            r.compose({"Y": lambda t2, s=s: s.__setitem__("Y", r.entier(t2)),
                       "block_states": lambda t2, s=s, p=palette: r.compose({"palette": p, "data": lambda t3: s.__setitem__("d", r.longs())})})
            o["s"].append(s)
    r.compose({"xPos": lambda t: o.__setitem__("x", r.entier(t)), "zPos": lambda t: o.__setitem__("z", r.entier(t)), "sections": liste})
    return o


def region(f, nom, idx):
    b = zipfile.ZipFile(f).read(nom)
    W, vu = np.zeros((384, 512, 512), np.uint16), np.zeros((32, 32), bool)
    for i in range(1024):
        o = int.from_bytes(b[4 * i:4 * i + 3], "big") * 4096
        if not o:
            continue
        n, c = int.from_bytes(b[o:o + 4], "big"), b[o + 4]
        d = b[o + 5:o + 4 + n]
        q = sections(zlib.decompress(d) if c == 2 else gzip.decompress(d) if c == 1 else d)
        cx, cz = q["x"] % 32, q["z"] % 32
        vu[cz, cx] = True
        for s in q["s"]:
            if s["p"] and -4 <= s["Y"] < 20:
                t = np.array([idx.setdefault(p, len(idx)) for p in s["p"]], np.uint16)
                y = (s["Y"] + 4) * 16
                W[y:y + 16, cz * 16:cz * 16 + 16, cx * 16:cx * 16 + 16] = t[CM.indices(s["d"], len(t), 4096, 4)].reshape(16, 16, 16) if s["d"] is not None and len(t) > 1 else t[0]
    return W, vu


def une(a):
    f, g, nf, ng, rx, rz = a
    idx = {"minecraft:air": 0}
    (A, va), (B, vb) = region(f, nf, idx), region(g, ng, idx)
    noms = list(idx)
    nat, reste, ou = Counter(), Counter(), {}
    for y, z, x in np.argwhere(A != B).tolist():
        k = noms[A[y, z, x]], noms[B[y, z, x]]
        if NATURE.match(k[0]) and NATURE.match(k[1]):
            nat["arbres et buissons" if "arbre_" in k[0] + k[1] else "herbes et sol des bois"] += 1
        else:
            k = tuple(n.split("[")[0] for n in k)
            reste[k] += 1
            ou.setdefault(k, (x + rx * 512, y - 64, z + rz * 512))
    return int(va.sum()), int((va != vb).sum()), nat, reste, ou


def main():
    f, g = sys.argv[1:3]
    r = re.compile(r"(?:^|/)region/r\.(-?\d+)\.(-?\d+)\.mca$")
    N = [{tuple(map(int, r.search(n).groups())): n for n in zipfile.ZipFile(z).namelist() if r.search(n)} for z in (f, g)]
    if set(N[0]) != set(N[1]):
        print("RÉGIONS DIFFÉRENTES :", sorted(set(N[0]) ^ set(N[1])))
    nat, reste, ou, tr, dt = Counter(), Counter(), {}, 0, 0
    with mp.Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3) as pool:
        for a, b, c, d, e in pool.imap_unordered(une, [(f, g, N[0][k], N[1][k], *k) for k in sorted(set(N[0]) & set(N[1]))]):
            tr, dt = tr + a, dt + b
            nat.update(c)
            reste.update(d)
            for k, v in e.items():
                ou.setdefault(k, v)
    print("%d tronçons comparés, %d présents dans une seule carte" % (tr, dt))
    print("nature :", dict(nat))
    print("AUTRE CHOSE QUE DE LA NATURE : %d cases" % sum(reste.values()))
    for (a, b), n in reste.most_common(40):
        print("  %6d  %s -> %s, par exemple en %s" % (n, a, b, ou[a, b]))
    sys.exit(1 if reste or dt else 0)


if __name__ == "__main__":
    main()
