"""Fonds marins de l'île : pour chaque colonne de la carte, la hauteur du fond, et si la colonne est de la mer libre (de l'eau de la surface au fond, rien au-dessus).
LECTURE SEULE de la carte livrée (carte_ile.zip de la Release « carte-ile »).
  python modules/evenements/outils/cargo/fonds_marins.py carte_ile.zip sortie.npz [fils]
sortie.npz : fond (int16, Y du premier bloc sous l'eau ; -999 : pas de mer), haut (int16, Y du plus haut bloc qui n'est ni air ni eau), x0, z0"""
import gzip
import multiprocessing as mp
import re
import sys
import zipfile
import zlib
from pathlib import Path

import numpy as np

DEPOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(DEPOT / "outils"), str(DEPOT / "outils/ile")]
import carte_monde as CM  # noqa: E402
from comparer_cartes import sections  # noqa: E402

MER, AIR, EAU, PLEIN, HERBE = 62, 0, 1, 2, 3
PLANTES = re.compile(r"minecraft:(seagrass|tall_seagrass|kelp|kelp_plant|bubble_column)")


def classe(p):
    if p == "minecraft:air":
        return AIR
    n = p.split("[")[0]
    if n == "minecraft:water":
        return EAU
    return HERBE if PLANTES.match(n) else PLEIN


def region(a):
    f, nom, rx, rz = a
    b = zipfile.ZipFile(f).read(nom)
    fond, haut = np.full((512, 512), -999, np.int16), np.full((512, 512), -999, np.int16)
    for i in range(1024):
        o = int.from_bytes(b[4 * i:4 * i + 3], "big") * 4096
        if not o:
            continue
        n, c = int.from_bytes(b[o:o + 4], "big"), b[o + 4]
        d = b[o + 5:o + 4 + n]
        q = sections(zlib.decompress(d) if c == 2 else gzip.decompress(d) if c == 1 else d)
        cx, cz = q["x"] % 32, q["z"] % 32
        W = np.zeros((320, 16, 16), np.uint8)
        for s in q["s"]:
            if s["p"] and 0 <= s["Y"] < 20:
                t = np.array([classe(p) for p in s["p"]], np.uint8)
                y = s["Y"] * 16
                W[y:y + 16] = t[CM.indices(s["d"], len(t), 4096, 4)].reshape(16, 16, 16) if s["d"] is not None and len(t) > 1 else t[0]
        plein = W >= PLEIN
        h = np.where(plein.any(0), 319 - np.argmax(plein[::-1], 0), -999)
        sol = W[:MER + 1] == PLEIN
        g = np.where(sol.any(0), MER - np.argmax(sol[::-1], 0), 0)
        mer = (W[MER] == EAU) & (h <= MER)
        S = slice(cz * 16, cz * 16 + 16), slice(cx * 16, cx * 16 + 16)
        fond[S], haut[S] = np.where(mer, g, -999), h
    return rx, rz, fond, haut


def main():
    f, sortie = sys.argv[1:3]
    r = re.compile(r"(?:^|/)region/r\.(-?\d+)\.(-?\d+)\.mca$")
    L = [(f, n, *map(int, r.search(n).groups())) for n in zipfile.ZipFile(f).namelist() if r.search(n) and "DIM" not in n]
    x0, z0 = min(a[2] for a in L) * 512, min(a[3] for a in L) * 512
    lx, lz = (max(a[2] for a in L) + 1) * 512 - x0, (max(a[3] for a in L) + 1) * 512 - z0
    F, H = np.full((lz, lx), -999, np.int16), np.full((lz, lx), -999, np.int16)
    with mp.Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as pool:
        for rx, rz, fo, ha in pool.imap_unordered(region, L):
            i, j = rz * 512 - z0, rx * 512 - x0
            F[i:i + 512, j:j + 512], H[i:i + 512, j:j + 512] = fo, ha
            print("région", rx, rz, flush=True)
    np.savez_compressed(sortie, fond=F, haut=H, x0=x0, z0=z0)


if __name__ == "__main__":
    main()
