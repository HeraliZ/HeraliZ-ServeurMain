"""How an arena plays, computed: for each lane (VOIES of the generator, way points of the A half; the B lanes are the mirror), a player of
each team sprints to the other spawn; when do they first see each other? Also: who can see the exits of a spawn.
Usage: python contact.py generer_depot [generer_port ...]"""
import collections
import importlib
import math
import sys

import numpy as np

import acces_xl
import analyse as an

VITESSE = 5.6      # blocks per second, sprinting


def chemin(vu, a, b):
    """Shortest walk between two standable cells (4 neighbours, one step up, any drop up to 4)."""
    sx, sy, sz = vu.shape
    avant, file = {a: None}, collections.deque([a])
    while file:
        c = file.popleft()
        if c == b:
            break
        x, y, z = c
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for ny in (y + 1, y, y - 1, y - 2, y - 3, y - 4):
                n = (x + dx, ny, z + dz)
                if 0 <= n[0] < sx and 0 <= ny < sy and 0 <= n[2] < sz and vu[n]:
                    if n not in avant:
                        avant[n] = c
                        file.append(n)
                    break
    if b not in avant:
        return None
    r = [b]
    while avant[r[-1]] is not None:
        r.append(avant[r[-1]])
    return r[::-1]


def position(route, cumul, d):
    i = int(np.searchsorted(cumul, d))
    return route[min(i, len(route) - 1)]


def longueurs(route):
    """Walked length: a staircase of cells is really a diagonal."""
    c, l = [0.0], 0.0
    for i in range(1, len(route)):
        j = max(0, i - 2)
        l += math.dist(route[i][::2], route[j][::2]) / (i - j)
        c.append(l)
    return np.array(c)


def main(nom):
    gen = importlib.import_module(nom)
    ident = gen.meta(0)["id"]
    m, st, vu = acces_xl.accessibles(ident)
    sx, sy, sz = m["size"]
    dep = tuple(int(v) for v in m["meta"]["points"]["spawn_a"][0][:3])
    voies = {}
    # the west side of the map is the west lane of A then the east lane of B turned around
    autre = {"ouest": "est", "est": "ouest"}
    points = {v: [dep] + [p if len(p) == 3 else (p[0], 5, p[1]) for p in pts] for v, pts in gen.VOIES.items()}
    for v in points:
        etapes = points[v] + [(sx - 1 - x, y, sz - 1 - z) for (x, y, z) in points[autre.get(v, v)][::-1]]
        r = [etapes[0]]
        for a, b in zip(etapes, etapes[1:]):
            c = chemin(vu, a, b)
            assert c, (ident, v, a, b, "no way")
            r += c[1:]
        voies[v] = r
    print(f"{ident} {sx} x {sz}")
    for v, r in voies.items():
        print(f"   voie {v:8s} {longueurs(r)[-1]:5.0f} blocs d'un départ à l'autre")
    tous = []
    for va, ra in voies.items():
        for vb, rb0 in voies.items():
            rb = [(sx - 1 - x, y, sz - 1 - z) for (x, y, z) in rb0]
            ca, cb = longueurs(ra), longueurs(rb)
            t = 0.0
            while t < 40:
                a, b = position(ra, ca, t * VITESSE), position(rb, cb, t * VITESSE)
                pa, pb = (a[0] + .5, a[1], a[2] + .5), (b[0] + .5, b[1], b[2] + .5)
                if an.ligne_vue(m, pa, pb):
                    break
                t += 0.1
            if t >= 40:
                print(f"   A {va:8s} contre B {autre.get(vb, vb):8s} (côté de la carte) : ils se croisent sans se voir")
                continue
            tous.append(t)
            print(f"   A {va:8s} contre B {autre.get(vb, vb):8s} (côté de la carte) : première vue à {t:4.1f} s de course, {math.dist(pa[::2], pb[::2]):3.0f} blocs")
    print(f"   première vue : de {min(tous):.1f} à {max(tous):.1f} s, moyenne {sum(tous) / len(tous):.1f} s")
    # exits of spawn A: cells just outside the spawn room; where from can they be seen beyond the middle of the map?
    pire = 0
    for (x, z) in gen.SORTIES:
        loin = [math.dist((x, z), (i, k)) for i, y, k in np.argwhere(vu) if k > sz // 2 + 2 and (i + k) % 3 == 0
                and an.ligne_vue(m, (x + .5, 5, z + .5), (i + .5, y, k + .5))]
        pire = max(pire, len(loin))
        print(f"   sortie ({x}, {z}) vue depuis l'autre moitié : {len(loin)} cases" + (f", la plus proche à {min(loin):.0f} blocs" if loin else ""))
    return pire


if __name__ == "__main__":
    for n in sys.argv[1:]:
        main(n)
