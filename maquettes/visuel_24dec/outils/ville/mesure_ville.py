#!/usr/bin/env python3
"""
Ce que voit un joueur debout DANS une ville, un village, une base, une maison : part de l'écran de chaque texture et usage
réel de chaque bloc (sol, mur, plafond, toit), sur la vraie carte, profil Performance, midi.

    python maquettes/visuel_24dec/outils/ville/mesure_ville.py --carte DOSSIER_DU_MONDE --minecraft DOSSIER_OU_JAR
        [--rue 72] [--dedans 48] [--essais DOSSIER/assets ...] [--cache DOSSIER] [--sortie fichier.txt]

Points tirés autour des conteneurs de loot (là où les joueurs vont), 4 directions chacun. --essais : dossiers de textures
proposées ; donne alors aussi la clarté et la saturation moyennes de l'image avant et après.
"""
import argparse
import math
import random
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numba
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vues as V  # noqa: E402

# zone de loot -> genre de lieu, part des points de rue
GENRES = {"tcherno": "ville", "belcourt": "ville", "port": "ville", "valmont": "ville", "clairval": "ville", "marbois": "ville", "mirage": "désert",
          "parc": "industrie", "gaz": "industrie", "petrole": "industrie", "radio": "militaire", "aerodrome": "militaire", "base_sentinelle": "militaire",
          "prison": "militaire", "silo": "militaire", "faille": "industrie", "arctique": "arctique", "campagne": "campagne"}
PARTS = {"ville": 0.44, "village": 0.12, "campagne": 0.08, "militaire": 0.18, "industrie": 0.10, "désert": 0.06, "arctique": 0.02}
L, H = 320, 180


def genre(z):
    return "village" if z.startswith("v_") else GENRES.get(z, "autre")


def tirer(carte, n, graine):
    """n conteneurs tirés au hasard, par genre de lieu, puis par zone (une zone énorme ne prend pas tout)."""
    rng, par = random.Random(graine), defaultdict(lambda: defaultdict(list))
    for c in V.conteneurs(carte):
        par[genre(c[0])][c[0]].append(c)
    out = []
    for g, p in PARTS.items():
        zones = sorted(par[g])
        for _ in range(max(1, round(n * p))):
            z = rng.choices(zones, [len(par[g][q]) ** 0.5 for q in zones])[0]
            out.append((g, rng.choice(par[g][z])))
    return out


def _demarrer(minecraft, essais, carte, cache):
    global AVANT, APRES, REG, CACHE
    numba.set_num_threads(1)
    AVANT = V.Pile(minecraft)
    APRES = V.Pile(minecraft, essais) if essais else None
    REG, CACHE = Path(carte) / "region", cache


def _sat(im):
    mx, mn = im.max(-1), im.min(-1)
    return float(np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0).mean())


def _un(t):
    i, dedans, g, c = t
    rng = random.Random(1000 * i + dedans)
    lieu = V.Lieu(AVANT, REG, c[2], c[4], 112, CACHE)
    pts = (V.points_dedans if dedans else V.points_rue)(lieu, rng, c[2], c[3], c[4])
    if not pts:
        return None
    part, usage, coul, lum = Counter(), Counter(), {}, []
    apres = V.S.Scene(APRES, REG, c[2], c[4], carre=(lieu.sc.b, lieu.sc.noms, lieu.sc.org, lieu.sc.biome)) if APRES else None
    x, y, z = pts[0]
    lac0 = rng.random() * 90
    for d in range(4):
        cam, lacet, tang = (x, y + 1.62, z), lac0 + 90 * d, rng.uniform(-6, 14)
        im, D, qt, qb = V.brute(lieu.sc, cam, lacet, tang, L, H)
        noms = {i: k for k, i in lieu.sc.noms_tex.items()}
        for tex in np.unique(qt):
            m, nom = qt == tex, noms.get(int(tex), "ciel")
            part[nom] += int(m.sum())
            coul[nom] = coul.get(nom, 0) + im[m].sum(0)
            for b in np.unique(qb[m]):
                n = int((m & (qb == b)).sum())
                usage[nom, lieu.sc.noms[b].split("[")[0] if tex >= 0 else "ciel", _role(D[m & (qb == b)])] += n
        a = V.S.image(apres, cam, lacet, tang, L, H) if apres else im
        lum.append((float(im.mean()), float(a.mean()), _sat(im), _sat(a)))
    return g, c[0], (x, y, z), part, usage, coul, lum


def _role(D):
    """Où sur l'écran : bas (sol), haut (plafond ou toit), milieu (mur)."""
    y = float(D[:, 1].mean())
    return "bas" if y < -0.28 else "haut" if y > 0.28 else "milieu"


def main():
    ap = argparse.ArgumentParser(description="Part de l'écran de chaque texture en ville et dans les maisons")
    ap.add_argument("--carte", type=Path, required=True)
    ap.add_argument("--minecraft", type=Path)
    ap.add_argument("--rue", type=int, default=72)
    ap.add_argument("--dedans", type=int, default=48)
    ap.add_argument("--essais", type=Path, nargs="*", default=[])
    ap.add_argument("--cache", type=Path)
    ap.add_argument("--coeurs", type=int, default=2)
    ap.add_argument("--graine", type=int, default=24)
    o = ap.parse_args()
    for dedans, n in ((0, o.rue), (1, o.dedans)):
        lot = [(i, dedans, g, c) for i, (g, c) in enumerate(tirer(o.carte, n, o.graine + dedans))]
        part, usage, coul, lum, nb, ou = Counter(), Counter(), {}, [], Counter(), []
        with Pool(o.coeurs, _demarrer, (o.minecraft, o.essais, o.carte, o.cache), maxtasksperchild=12) as p:
            for r in p.imap_unordered(_un, lot):
                if r is None:
                    continue
                nb[r[0]] += 1
                ou.append((r[1], r[2]))
                part.update(r[3])
                usage.update(r[4])
                for k, v in r[5].items():
                    coul[k] = coul.get(k, 0) + v
                lum += r[6]
        tot = sum(part.values())
        print("\n=== %s : %d points, %d vues (%s)" % ("DANS UNE MAISON" if dedans else "DANS LA RUE", sum(nb.values()), 4 * sum(nb.values()),
                                                 ", ".join("%s %d" % q for q in nb.items())))
        pile = V.Pile(o.minecraft)
        for k, v in part.most_common(110):
            t = pile.texture(k) if k != "ciel" else None
            us = sorted(((n, b, q) for (a, b, q), n in usage.items() if a == k), reverse=True)[:4]
            print("%5.2f %%  %-46s %-9s %-13s %s" % (100 * v / tot, k, "%dx%d" % (t[0].shape[1], t[0].shape[0]) if t else "",
                                                 "%d,%d,%d" % tuple(int(q * 255) for q in coul[k] / v),
                                                 "; ".join("%s %s %.0f%%" % (b.split(":")[-1], q, 100 * n / v) for n, b, q in us)))
        a = np.array(lum)
        print("Clarté %.4f -> %.4f (%+.1f %%) ; saturation %.4f -> %.4f (%+.1f %%)" % (*a[:, :2].mean(0), 100 * (a[:, 1].mean() / a[:, 0].mean() - 1),
                                                                                      *a[:, 2:].mean(0), 100 * (a[:, 3].mean() / a[:, 2].mean() - 1)))
        print("Points :", " ".join("%s:%.1f,%d,%.1f" % (z, *q) for z, q in sorted(ou)))


if __name__ == "__main__":
    main()
