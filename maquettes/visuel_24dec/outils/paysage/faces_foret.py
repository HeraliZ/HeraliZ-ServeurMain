#!/usr/bin/env python3
"""Nombre de faces à dessiner autour d'un joueur (disque de N tronçons), avant et après les lots du paysage, par famille de blocs :
modèles cuits comme dans le jeu, faces entre deux blocs pleins retirées, feuilles du profil Performance (faces cachées entre feuilles).

    python maquettes/visuel_24dec/outils/paysage/faces_foret.py [x z tronçons]"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[2] / "visuel_23dec/outils")]
import apercu24  # noqa: E402
import vues24 as V  # noqa: E402
from rendu import scene as S  # noqa: E402
from rendu.modeles import cuire, est_cube  # noqa: E402
from rendu.ressources import variantes  # noqa: E402

LOTS = ["paysage_teintes", "paysage_feuillages", "paysage_herbes", "paysage_sols", "paysage_troncs", "paysage_branches"]


def famille(k):
    n = k.split("[")[0].split(":")[1]
    if n.endswith("_leaves"):
        return "feuilles"
    if k.endswith("[m=tronc]"):
        return "sol et blocs pleins"
    if "apercu_branche" in n or n.endswith("_fence_gate") or n == "spruce_trapdoor" or n.endswith("_fence"):
        return "branches (portillons, barrières, trappes)"
    if n in ("grass", "tall_grass", "fern"):
        return "touffes d'herbe"
    if n.endswith("_wall"):
        return "troncs en muret"
    return "sol et blocs pleins" if k.startswith("minecraft:") else "décors et loot"


def compter(b, noms, pile, disque):
    c, faces, plein, feuille = Counter(), [], [], []
    for k in noms:
        if k.split("[")[0].split(":")[1] in ("air", "cave_air", "void_air", "water", "barrier", "light"):
            faces.append([]), plein.append(False), feuille.append(False)
            continue
        vs = variantes(pile, k)
        w = [(sum(p for p, _ in part), [(p, cuire(pile, v["model"], v.get("x", 0), v.get("y", 0))) for p, v in part]) for part in vs]
        f, q0 = np.zeros(7), []                                          # faces par côté caché possible (0..5), 6 : jamais cachée
        for tot, l in w:
            for p, q in l:
                for x in q:
                    f[S.IDF[x.cull] if x.cull else 6] += p / tot
            q0 += l[0][1]
        fe = k.split("[")[0].endswith("_leaves")
        faces.append(f), plein.append(est_cube(q0) and not fe and "glass" not in k), feuille.append(fe)
    F = np.array([f if len(f) else np.zeros(7) for f in faces])
    plein, feuille = np.array(plein), np.array(feuille)
    P, L = plein[b], feuille[b]
    fam = [famille(k) for k in noms]
    idx = {n: i for i, n in enumerate(sorted(set(fam)))}
    num = np.array([idx[f] for f in fam])[b]
    tot = np.zeros(len(idx))
    m = disque[None] & (b > 0)
    tot += np.bincount(num[m], weights=F[b[m], 6], minlength=len(idx))
    for d, (ax, s) in enumerate(((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1))):   # bas, haut, nord, sud, ouest, est : le voisin de ce côté
        vp, vl = np.roll(P, s, ax), np.roll(L, s, ax)
        v = m & ~vp & ~(L & vl)
        tot += np.bincount(num[v], weights=F[b[v], d], minlength=len(idx))
    return {n: tot[i] for n, i in idx.items()}


def main():
    x, z, t = (float(v) for v in sys.argv[1:4]) if len(sys.argv) > 3 else (-216, -72, 6)
    R, MC, cache = V.chemins()
    r = int(t * 16) + 8
    p0, p1 = V.pile(MC), V.pile(MC, LOTS)
    s0 = V.SceneRapide(p0, R, int(x), int(z), r=r, cache=cache)
    zz, xx = np.mgrid[0:s0.b.shape[1], 0:s0.b.shape[2]]
    d = np.hypot((xx + s0.org[0]) // 16 - x // 16, (zz + s0.org[2]) // 16 - z // 16) <= t + 0.5
    b0, n0 = s0.b.copy(), list(s0.noms)
    b0[:40] = np.where(b0[:40] > 0, b0[:40], b0[:40])
    a = compter(b0, n0, p0, d)
    s1 = V.SceneRapide(p1, R, int(x), int(z), r=r, cache=cache, branches=True)
    c = compter(s1.b, s1.noms, p1, d)
    print("Autour de (%d, %d), %d tronçons, profil Performance :" % (x, z, t))
    for k in sorted(set(a) | set(c), key=lambda k: -a.get(k, 0)):
        print("  %-44s %8.0f -> %8.0f  (%+.0f %%)" % (k, a.get(k, 0), c.get(k, 0), 100 * (c.get(k, 0) / max(1, a.get(k, 0)) - 1)))
    ta, tc = sum(a.values()), sum(c.values())
    print("  %-44s %8.0f -> %8.0f  (%+.1f %%)   branches posées : %d" % ("TOTAL", ta, tc, 100 * (tc / ta - 1), s1.nb_branches))


if __name__ == "__main__":
    main()
