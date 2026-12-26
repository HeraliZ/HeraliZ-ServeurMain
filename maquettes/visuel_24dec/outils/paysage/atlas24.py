#!/usr/bin/env python3
"""Grande texture des blocs avec les lots du paysage posés (rien n'est écrit dans le pack) : elle ne doit pas grandir. Même calcul
que outils/atlas_blocs.py, avec les fichiers à retirer de chaque lot (retirer.txt)."""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
D = ICI.parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(D / "outils"))
spec = importlib.util.spec_from_file_location("atlas_blocs", D / "outils/atlas_blocs.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def main(lots):
    for mip in (2, 4):
        cs, res = A.couches(), []
        for etape in (0, 1):
            if etape:
                retirer = {l.strip() for n in lots for f in [ICI.parents[1] / n / "retirer.txt"] if f.exists() for l in f.read_text(encoding="utf8").splitlines() if l.strip()}
                for c in cs:
                    if "terrain" in c.nom:
                        for k in [k for k in c.images if "%s/textures/%s.png" % k in retirer]:
                            del c.images[k]
                for n in lots:
                    c = A.Couche("lot " + n)
                    A.lire_dossier(c, ICI.parents[1] / n, "lot " + n)
                    cs.append(c)
            sp = A.sprites(cs)
            r = [(A.arrondi(l, mip), A.arrondi(h, mip)) for l, h, _ in sp.values()]
            res.append((sp, sum(w * h for w, h in r), A.taille_modernfix(r)))
        (s0, p0, t0), (s1, p1, t1) = res
        print("[atlas] mipmaps %d : %d -> %d images, %.3f %% -> %.3f %% (%+d points), taille %s -> %s" % (mip, len(s0), len(s1), 100 * p0 / 8192 ** 2, 100 * p1 / 8192 ** 2, p1 - p0, t0[:2], t1[:2]))
        if mip == 4:
            for k in sorted(set(s0) | set(s1)):
                a, b = s0.get(k, ("absente",))[:2], s1.get(k, ("absente",))[:2]
                if a != b:
                    print("    ", k, a, "->", b)
            manque = sorted(k for k in A.cites(cs) if str(k[0]) in ("heralisz_utils", "minecraft") and str(k[1]).startswith("block/") and k not in s1) if False else []
            print("     tailles pas en puissance de 2 :", [k for k, v in s1.items() if "lot " in str(v[2]) and (v[0] & (v[0] - 1) or v[1] & (v[1] - 1))], manque)


if __name__ == "__main__":
    main(sys.argv[1].split(","))
