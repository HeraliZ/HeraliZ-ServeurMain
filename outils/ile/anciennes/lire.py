"""Lecture de l'ancienne carte (« Île 4 », Release carte-loot : carte_nouvelle.zip), en LECTURE SEULE.

Le propriétaire (28/12) : « tous nos anciens bâtiments étaient bons » ; on reprend les villes de l'ancienne carte et on les pose sur le nouveau terrain.
  python anciennes/lire.py resume      cache/ancienne/resume.npz : pour chaque colonne de l'ancienne carte, le dessus du sol naturel, l'eau, ce qui est construit
L'archive est cherchée dans HZ_ANCIENNE, sinon cache/ancienne/carte_nouvelle.zip (téléchargée de la Release par `gh` si elle manque).
"""
import multiprocessing as mp
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

ILE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ILE), str(ILE.parent)]
import comparer_cartes as CC  # noqa: E402

CACHE = ILE / "cache" / "ancienne"
X0 = Z0 = -2560                                                       # coin de l'ancienne carte (régions -5 à 4)
COTE = 5120
M = "minecraft:"
# sol naturel de l'ancienne carte : remplacé par le sol de la nouvelle île (tout le reste est repris bloc pour bloc)
SOL = {M + n for n in ("stone", "bedrock", "dirt", "grass_block", "sand", "snow_block", "podzol")}
EAU = {M + "water"}
FEUILLES = re.compile(r"minecraft:\w+_leaves$")
TRONCS = re.compile(r"minecraft:(stripped_)?\w+_(log|wood)$")
HERBES = {M + n for n in ("grass", "tall_grass", "fern", "large_fern", "dead_bush", "snow", "dandelion", "poppy", "azure_bluet", "oxeye_daisy", "cornflower", "vine", "lily_pad", "sugar_cane",
                          "brown_mushroom", "red_mushroom", "allium", "blue_orchid", "sweet_berry_bush", "seagrass", "tall_seagrass", "kelp", "kelp_plant")}
PERDUS = re.compile(r"heralisz_utils:voie|cfm:(dark_)?sysblock")       # ancienne voie ferrée, blocs disparus : jamais repris
ROUTE = {M + n for n in ("black_wool", "green_wool", "gray_wool", "smooth_stone", "light_gray_concrete", "yellow_wool", "white_wool")}
AIR, C_SOL, C_EAU, C_FEUILLE, C_TRONC, C_HERBE, C_PERDU, C_BATI = range(8)


def archive():
    f = Path(os.environ.get("HZ_ANCIENNE") or CACHE / "carte_nouvelle.zip")
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["gh", "release", "download", "carte-loot", "-p", "carte_nouvelle.zip", "-D", str(f.parent)], check=True)
    return f


def classe(nom):
    b = nom.split("[")[0]
    return AIR if b == "minecraft:air" else C_SOL if b in SOL else C_EAU if b in EAU else C_FEUILLE if FEUILLES.match(b) else C_TRONC if TRONCS.match(b) else \
        C_HERBE if b in HERBES else C_PERDU if PERDUS.match(b) else C_BATI


def region(rx, rz, idx):
    """Blocs [384, 512, 512] (y + 64) d'une région, ou None."""
    try:
        return CC.region(archive(), "carte_nouvelle/region/r.%d.%d.mca" % (rx, rz), idx)[0]
    except KeyError:
        return None


def boite(x0, z0, x1, z1):
    """Blocs [384, z1 - z0, x1 - x0] et noms des états."""
    idx = {"minecraft:air": 0}
    W = np.zeros((384, z1 - z0, x1 - x0), np.uint16)
    for rx in range(x0 >> 9, ((x1 - 1) >> 9) + 1):
        for rz in range(z0 >> 9, ((z1 - 1) >> 9) + 1):
            R = region(rx, rz, idx)
            if R is None:
                continue
            ax, az, bx, bz = max(x0, rx * 512), max(z0, rz * 512), min(x1, rx * 512 + 512), min(z1, rz * 512 + 512)
            W[:, az - z0:bz - z0, ax - x0:bx - x0] = R[:, az - rz * 512:bz - rz * 512, ax - rx * 512:bx - rx * 512]
    return W, list(idx)


def conteneurs(zone):
    """[(x, y, z, nom)] des meubles à fouiller d'une zone de l'ancienne carte (son lot de données de loot)."""
    import json
    z = zipfile.ZipFile(archive())
    p = "carte_nouvelle/datapacks/heraliz_carte/data/heraliz_loot/zones/%s/" % zone
    return [tuple(c) for n in z.namelist() if n.startswith(p) and n.endswith(".json") for c in json.loads(z.read(n))["conteneurs"]]


def colonnes(W, noms):
    """Résumé des colonnes : base (y du dessus du sol naturel continu), eau (y du dessus de l'eau, -99 sans), haut (y du plus haut bloc construit, -99 sans),
    bati (quelque chose de construit, au-dessus ou dans le sol), route (le bloc posé sur le sol est une chaussée ou un trottoir), arbre (feuilles)."""
    c = np.array([classe(n) for n in noms], np.uint8)
    r = np.array([n.split("[")[0] in ROUTE for n in noms])
    K = c[W]
    pas_sol = K != C_SOL
    i = np.argmax(pas_sol, axis=0)                                     # premier bloc qui n'est plus du sol
    base = i.astype(np.int16) - 65
    zz, xx = np.indices(i.shape)
    dessus = W[np.minimum(i, 383), zz, xx]
    def haut(m):
        return np.where(m.any(axis=0), 383 - np.argmax(m[::-1], axis=0) - 64, -99).astype(np.int16)
    b = K == C_BATI
    return {"base": base, "eau": haut(K == C_EAU), "haut": haut(b), "bati": b.any(axis=0), "route": r[dessus], "arbre": (K == C_FEUILLE).any(axis=0), "voie": (K == C_PERDU).any(axis=0)}


def _une(a):
    rx, rz = a
    idx = {"minecraft:air": 0}
    W = region(rx, rz, idx)
    return a, (colonnes(W, list(idx)) if W is not None else None)


def resume(refaire=False):
    """Le résumé de toute l'ancienne carte [COTE, COTE], gardé dans cache/ancienne/resume.npz."""
    f = CACHE / "resume.npz"
    if f.exists() and not refaire:
        return dict(np.load(f))
    archive()
    o = {"base": np.full((COTE, COTE), 0, np.int16), "eau": np.full((COTE, COTE), -99, np.int16), "haut": np.full((COTE, COTE), -99, np.int16),
         "bati": np.zeros((COTE, COTE), bool), "route": np.zeros((COTE, COTE), bool), "arbre": np.zeros((COTE, COTE), bool), "voie": np.zeros((COTE, COTE), bool)}
    with mp.Pool(min(4, os.cpu_count() or 1)) as p:
        for (rx, rz), q in p.imap_unordered(_une, [(x, z) for x in range(-5, 5) for z in range(-5, 5)]):
            if q:
                for k, v in q.items():
                    o[k][(rz + 5) * 512:(rz + 6) * 512, (rx + 5) * 512:(rx + 6) * 512] = v
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, **o)
    return o


if __name__ == "__main__":
    if sys.argv[1:2] == ["resume"]:
        r = resume(True)
        print("ancienne carte : %d colonnes construites, %d de route, sol de %d à %d" % (r["bati"].sum(), r["route"].sum(), r["base"][r["bati"]].min(), r["base"][r["bati"]].max()))
