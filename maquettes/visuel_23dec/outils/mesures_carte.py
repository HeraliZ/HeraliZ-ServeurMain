#!/usr/bin/env python3
"""
Mesures sur la vraie carte (copie publique du 17/11), hors du jeu. Rien n'est écrit dans le dépôt ni dans le monde.

    python maquettes/visuel_23dec/outils/mesures_carte.py faces  --regions DOSSIER/region      blocs et textures les plus vus
    python maquettes/visuel_23dec/outils/mesures_carte.py arbres --regions DOSSIER/region      blocs de tronc et de branche : arbres ou non
    python maquettes/visuel_23dec/outils/mesures_carte.py ecran  --regions DOSSIER/region -n 60 part de l'écran de chaque texture, vue par un
        joueur debout à des endroits tirés au hasard ; avec --lots A,B..., clarté de l'image avant et après ces lots

--minecraft : jar de Minecraft 1.20.1 (défaut : celui du lanceur) ou dossier qui contient assets/minecraft. --coeurs N : processus.
Besoin : numpy, numba, scipy, Pillow.
"""
import argparse
import random
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numba
import numpy as np
from numba import njit

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from ecorces import BARRIERES, BOIS, MURS, TRAPPES  # noqa: E402
from fabriquer import choisir  # noqa: E402
from rendu import anvil, scene as S  # noqa: E402
from rendu.modeles import DIRS, cuire, est_cube  # noqa: E402
from rendu.moteur import lumiere_ciel  # noqa: E402
from rendu.ressources import Pile, proprietes, variantes  # noqa: E402

AJOURES = ("glass", "ice", "slime", "honey", "leaves", "spawner", "barrier", "light", "shulker", "scaffolding", "beacon", "mangrove_roots",
           "powder_snow", "pane", "bars", "grate", "grillage")
ARBRES = [*BOIS, *MURS, *TRAPPES, *(b + f for b in BARRIERES for f in ("_fence", "_fence_gate")), "acacia_wood", "oak_wood"]


def region_entiere(f):
    """(blocs [y, z, x] d'une région, {état : identifiant})."""
    b, table = np.zeros((384, 512, 512), np.uint16), {"minecraft:air": 0}
    for cx, cz, brut in anvil.troncons(f):
        for s in anvil.troncon(brut)["sections"]:
            y = (s["Y"] + 4) * 16
            a = anvil.blocs_section(s, table) if 0 <= y < 384 else None
            if a is not None:
                b[y:y + 16, cz * 16:cz * 16 + 16, cx * 16:cx * 16 + 16] = a.reshape(16, 16, 16)
    return b, table


# ------------------------------------------------------------------------------------------------ faces
@njit(cache=True)
def _compter(b, ciel, plein, eau, nb):
    """Faces vues par bloc et par côté : à l'air libre (lumière du ciel d'au moins 8), abritées, sous l'eau."""
    c, (H, N, M) = np.zeros((nb, 6, 3), np.int64), b.shape
    dy, dz, dx = (-1, 1, 0, 0, 0, 0), (0, 0, -1, 1, 0, 0), (0, 0, 0, 0, -1, 1)
    for y in range(1, H - 1):
        for z in range(1, N - 1):
            for x in range(1, M - 1):
                i = b[y, z, x]
                for k in range(6 if i else 0):
                    j = b[y + dy[k], z + dz[k], x + dx[k]]
                    if not (plein[j] or (eau[i] and eau[j])):
                        c[i, k, 2 if eau[j] else 0 if ciel[y + dy[k], z + dz[k], x + dx[k]] >= 8 else 1] += 1
    return c


_ETATS = {}


def _etat(cle):
    """(plein, eau, opacité, [(texture, côté, surface)]) d'un état de bloc."""
    if cle not in _ETATS:
        n, pr = proprietes(cle)
        q = [x for part in variantes(PILE, cle) for x in cuire(PILE, part[0][1]["model"], part[0][1].get("x", 0), part[0][1].get("y", 0))]
        plein = est_cube(q) and not any(m in n for m in AJOURES)
        eau = n == "minecraft:water"
        op = 1 if eau or "leaves" in n or pr.get("waterlogged") == "true" else 15 if plein else 0
        _ETATS[cle] = plein, eau, op, [(x.tex, DIRS.index(x.cull or x.face), x.aire) for x in q]
    return _ETATS[cle]


def _faces(f):
    b, table = region_entiere(f)
    e = [_etat(k) for k in sorted(table, key=table.get)]
    c = _compter(b, lumiere_ciel(b, np.array([x[2] for x in e], np.uint8)), np.array([x[0] for x in e]), np.array([x[1] for x in e]), len(e))
    blocs, tex = defaultdict(lambda: np.zeros((6, 3), np.int64)), Counter()
    for k, i in table.items():
        blocs[k.split("[")[0]] += c[i]
        for t, d, a in e[i][3]:
            tex[t] += float(c[i, d, 0] * a)
    return dict(blocs), tex


def faces(o, regions):
    blocs, tex = defaultdict(lambda: np.zeros((6, 3), np.int64)), Counter()
    with Pool(o.coeurs, _demarrer, (o.minecraft,)) as p:
        for d, t in p.imap_unordered(_faces, regions):
            tex.update(t)
            for k, v in d.items():
                blocs[k] += v
    tot = sum(v[:, 0].sum() for v in blocs.values())
    print("Faces vues à l'air libre : %.1f M ; abritées : %.1f M ; sous l'eau : %.1f M" % tuple(sum(v[:, j].sum() for v in blocs.values()) / 1e6 for j in range(3)))
    for k, v in sorted(blocs.items(), key=lambda x: -x[1][:, 0].sum())[:60]:
        print("%-46s %5.2f %%  dessus %9d  côtés %9d  dessous %9d" % (k, 100 * v[:, 0].sum() / tot, v[1, 0], v[2:, 0].sum(), v[0, 0]))
    pile, stot = Pile(o.minecraft), sum(tex.values())
    print("Textures (surface vue à l'air libre) :")
    for k, v in tex.most_common(80):
        t = pile.texture(k)
        print("%-52s %5.2f %%  %s" % (k, 100 * v / stot, "absente" if t is None else "%4d x %-4d %s" % (t[0].shape[1], t[0].shape[0], t[1])))


# ------------------------------------------------------------------------------------------------ arbres
@njit(cache=True)
def _suivre(b, arbre, feuille):
    """0 : autre bloc ; 1 : bloc d'arbre relié à une feuille de proche en proche (26 voisins) ; 2 : bloc d'arbre seul."""
    H, N, M = b.shape
    e, pile, n = np.zeros((H, N, M), np.uint8), np.empty(30_000_000, np.int64), 0
    for y in range(H):
        for z in range(N):
            for x in range(M):
                if arbre[b[y, z, x]]:
                    e[y, z, x] = 2
                elif feuille[b[y, z, x]]:
                    pile[n] = (y * N + z) * M + x
                    n += 1
    while n:
        n -= 1
        c = pile[n]
        x, z, y = c % M, (c // M) % N, c // (M * N)
        for yy in range(max(y - 1, 0), min(y + 2, H)):
            for zz in range(max(z - 1, 0), min(z + 2, N)):
                for xx in range(max(x - 1, 0), min(x + 2, M)):
                    if e[yy, zz, xx] == 2:
                        e[yy, zz, xx] = 1
                        pile[n] = (yy * N + zz) * M + xx
                        n += 1
    return e


def _arbres(f):
    b, table = region_entiere(f)
    noms = [k.split("[")[0].split(":")[1] for k in sorted(table, key=table.get)]
    e = _suivre(b, np.array([n in ARBRES for n in noms]), np.array([n.endswith("_leaves") for n in noms]))
    seul, tot = (np.bincount(b[m], minlength=len(noms)) for m in (e == 2, e > 0))
    out = Counter()
    for n, s, t in zip(noms, seul, tot):
        out[n, "seul"] += int(s)
        out[n, "tout"] += int(t)
    return out


def arbres(o, regions):
    c = Counter()
    with Pool(o.coeurs) as p:
        for d in p.imap_unordered(_arbres, regions):
            c.update(d)
    print("Blocs de tronc et de branche : nombre sur la carte, part qui n'est reliée à aucun arbre à feuilles")
    for n in sorted(ARBRES, key=lambda n: -c[n, "tout"]):
        if c[n, "tout"]:
            print("%-26s %7d   %5.2f %%" % (n, c[n, "tout"], 100 * c[n, "seul"] / c[n, "tout"]))


# ------------------------------------------------------------------------------------------------ écran
def _demarrer(minecraft, regions=None, lots=()):
    global PILE, APRES, REGIONS
    numba.set_num_threads(1)
    REGIONS = regions
    PILE = Pile(minecraft)
    APRES = Pile(minecraft, [ICI.parent / "textures_proposees" / n / "assets" for n in lots]) if lots else None


def _ecran(zone):
    """Autour d'un point : jusqu'à 4 positions sur la terre ferme, 4 directions, à midi en profil Performance."""
    rng, L, H = random.Random(zone), 320, 180
    part, couleur, clarte = Counter(), {}, []
    f = rng.choice(sorted(Path(REGIONS).glob("*.mca")))
    rx, rz = (int(v) * 512 + rng.randrange(512) for v in f.stem.split(".")[1:3])
    carre = S.charger_blocs(REGIONS, rx, rz, 112)
    if not carre[0].any():
        return part, couleur, clarte
    avant = S.Scene(PILE, REGIONS, rx, rz, carre=carre)
    apres = S.Scene(APRES, REGIONS, rx, rz, carre=carre) if APRES else None
    noms, fait = {i: k for k, i in avant.noms_tex.items()}, 0
    for _ in range(40):
        x, z = rx + rng.randint(-14, 14) + 0.5, rz + rng.randint(-14, 14) + 0.5
        y = avant.sol(x, z)
        col = carre[0][:, int(z - 0.5) - avant.org[2], int(x - 0.5) - avant.org[0]]
        if fait >= 4 or y > 110 or avant.s_eau[col[y + 63]] or avant.s_op[col[min(y + 65, 383)]]:
            continue
        fait += 1
        for d in range(4):
            vue = ((x, y + 1.62, z), d * 90 + rng.random() * 90, rng.uniform(-5, 15), L, H)
            im = S.image(avant, *vue)
            for t in np.unique(avant.vus[0]):
                m, nom = avant.vus[0] == t, noms.get(int(t), "ciel")
                part[nom] += int(m.sum())
                couleur[nom] = couleur.get(nom, 0) + im[m].sum(0)
            if apres:
                clarte.append((float(im.mean()), float(S.image(apres, *vue).mean()), x, z, *vue[1:3]))
    return part, couleur, clarte


def ecran(o, regions):
    lots = choisir(o.lots) if o.lots else []
    part, couleur, clarte = Counter(), {}, []
    with Pool(o.coeurs, _demarrer, (o.minecraft, o.regions, lots)) as p:
        for a, b, c in p.imap_unordered(_ecran, range(o.graine, o.graine + o.n)):
            part.update(a)
            clarte += c
            for k, v in b.items():
                couleur[k] = couleur.get(k, 0) + v
    tot = sum(part.values())
    print("Part de l'écran (%d vues, profil Performance, midi, ciel clair) :" % (tot // (320 * 180)))
    for k, v in part.most_common(45):
        print("%5.2f %%  %-52s couleur moyenne %s" % (100 * v / tot, k, tuple(int(q * 255) for q in couleur[k] / v)))
    if clarte:
        a = np.array(clarte)
        d = a[:, 1] / a[:, 0] - 1
        print("Clarté avec %s : moyenne %.4f -> %.4f (%+.1f %%) ; %d vues plus claires, %d égales (moins de 0,1 %%), %d plus sombres ; pire cas %+.1f %%, "
              "meilleur %+.1f %%" % (", ".join(lots), *a[:, :2].mean(0), 100 * (a[:, 1].mean() / a[:, 0].mean() - 1), (d > 0.001).sum(),
                                    (np.abs(d) <= 0.001).sum(), (d < -0.001).sum(), 100 * d.min(), 100 * d.max()))
        print("Vues plus sombres (x,z,lacet,tangage) :", " ".join("%+.1f%%:%.1f,%.1f,%.0f,%.0f" % (100 * d[i], *a[i, 2:]) for i in np.argsort(d)[:12] if d[i] < -0.001))


def main():
    ap = argparse.ArgumentParser(description="Mesures sur la vraie carte, hors du jeu")
    ap.add_argument("mesure", choices=("faces", "arbres", "ecran"))
    ap.add_argument("--regions", type=Path, required=True, help="dossier region de la copie de la carte")
    ap.add_argument("--minecraft", type=Path)
    ap.add_argument("--coeurs", type=int, default=2)
    ap.add_argument("--lots", default="")
    ap.add_argument("-n", type=int, default=60, help="nombre d'endroits tirés au hasard (ecran)")
    ap.add_argument("--graine", type=int, default=1)
    o = ap.parse_args()
    {"faces": faces, "arbres": arbres, "ecran": ecran}[o.mesure](o, sorted(o.regions.glob("*.mca")))


if __name__ == "__main__":
    main()
