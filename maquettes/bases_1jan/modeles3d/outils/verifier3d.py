"""Contrôle de l'échantillon, sur les fichiers que lira le jeu : 0 problème attendu.

    MATIERES=... python verifier3d.py"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caravane as C  # noqa: E402
import cases3d as K  # noqa: E402
import cloture as CL  # noqa: E402
import fabriquer3d as FA  # noqa: E402
import formes3d as F  # noqa: E402
from PIL import Image  # noqa: E402

PB = []


def juge(ok, t):
    print(("ok    " if ok else "ÉCHEC ") + t)
    if not ok:
        PB.append(t)


def atteint(boites, depart, zone, pas=.125):
    """Un joueur (0,6 x 0,6 x 1,8, pas de 0,6) marche au huitième de bloc : toutes les positions atteintes."""
    (x0, x1), (z0, z1) = zone
    b = np.array([(c[0] + q[0] / 16, c[1] + q[1] / 16, c[2] + q[2] / 16, c[0] + q[3] / 16, c[1] + q[4] / 16, c[2] + q[5] / 16) for c, l in boites.items() for q in l])

    def libre(x, y, z):
        return not ((b[:, 0] < x + .299) & (b[:, 3] > x - .299) & (b[:, 2] < z + .299) & (b[:, 5] > z - .299) & (b[:, 1] < y + 1.799) & (b[:, 4] > y + .001)).any()

    def sol(x, y, z):
        k = (b[:, 0] < x + .299) & (b[:, 3] > x - .299) & (b[:, 2] < z + .299) & (b[:, 5] > z - .299) & (b[:, 4] <= y + .601)
        return max(0.0, b[k, 4].max() if k.any() else 0.0)
    vu, f = {(round(depart[0] / pas), round(depart[2] / pas)): {depart[1]}}, deque([depart])
    while f:
        x, y, z = f.popleft()
        for dx, dz in ((pas, 0), (-pas, 0), (0, pas), (0, -pas)):
            a, c = x + dx, z + dz
            if not (x0 <= a <= x1 and z0 <= c <= z1):
                continue
            h = sol(a, y, c)
            k = (round(a / pas), round(c / pas))
            if h in vu.get(k, ()) or not libre(a, h, c) or (h > y and not libre(x, h, z)):
                continue
            vu.setdefault(k, set()).add(h)
            f.append((a, h, c))
    return {(a * pas, y, c * pas) for (a, c), l in vu.items() for y in l}


def principal():
    J, JC = json.loads((FA.ICI / "caravane.json").read_text()), json.loads((FA.ICI / "cloture.json").read_text())
    b = (FA.ICI / "bases3d.bin").read_bytes()
    _, P = F.lire(b)
    n = {k: [sum(len(c[i]["p"]) for c in v.values()) for i in range(3)] for k, v in P.items()}
    pres = n["corps"][0] + n["porte_fermee"][0] + sum(max(n[f["id"] + "_store_ferme"][0], n[f["id"] + "_store_ouvert"][0]) + n[f["id"] + "_battant_ouvert"][0] for f in J["fenetres"])
    juge(pres <= 2500 and n["corps"][1] <= 300 and n["corps"][2] <= 60, "caravane : %d faces de près (2500 au plus), %d de loin (300), %d à l'horizon (60)" % (pres, *n["corps"][1:]))
    for v, l in CL.LONG.items():
        k = n["grillage_" + v]
        juge(k[0] <= 60 * l / 4 + 1 and k[1] <= 6, "panneau %s de %d blocs : %d faces de près, %d de loin, %d à l'horizon" % (v, l, *k))
    tour = [q[0] for q in JC["poses"]]
    print("      portail %d faces ; tour complet : %d de près, %d de loin, %d à l'horizon" % (n["portail_ferme"][0], *(sum(n[q][i] for q in tour) for i in range(3))))

    # le fichier redonne le modèle entier
    p, _ = FA.caravane(8)
    p.update(CL.pieces(FA.TAILLES, lambda *a: None, F.decouper))
    ecart, manque = 0, 0
    for nom, v in p.items():
        for i, l in enumerate(v):
            a = np.array([f.p for f in l]).reshape(-1, 12)
            d = np.concatenate([c[i]["p"] for c in P[nom].values()]).reshape(-1, 12) if P[nom] else a[:0]
            if len(a) != len(d):
                manque += 1
                continue
            if len(a):
                t = lambda m: m[np.lexsort(np.round(m, 2).T)]  # noqa: E731
                from scipy.spatial import cKDTree
                ecart = max(ecart, cKDTree(d).query(a)[0].max(), cKDTree(a).query(d)[0].max())
                del t
    juge(manque == 0 and ecart < .002, "la découpe redonne le modèle entier : %d face manquante, écart %.4f bloc" % (manque, ecart))
    res = C.reservees()
    juge(not any(c in res for k, v in P.items() if not k.startswith(("grillage", "portail")) for c in v), "aucune face dans une case prise par un meuble, le boîtier ou une alarme")
    hors = max(float(np.abs(np.clip(d["p"] - (np.array(c) + .5), None, None)).max()) for v in P.values() for c, l in v.items() for d in l[:1] if len(d["p"]))
    juge(hors <= 1.76, "de près, une face ne sort pas de plus de 1,25 bloc de sa case (%.2f du centre)" % hors)

    # aucune fente : dedans, tout regard tombe sur une face tournée vers soi
    faces = [f for nom in ("corps", "porte_fermee", *("%s_%s" % (f["id"], q) for f in J["fenetres"] for q in ("store_ouvert", "battant_ferme"))) for f in p[nom][0]]
    T, ok = [], []
    for f in faces:
        vitrage = f.genre == F.VERRE or f.dedans or (f.p[:, 1].min() > 1 - .1 and any(_ouverture(q) for q in f.p))
        for t in ((0, 1, 2), (0, 2, 3)):
            T.append(f.p[list(t)]), ok.append(vitrage)
    T, ok = np.array(T), np.array(ok)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    g = np.random.default_rng(1)
    perdu, total = 0, 0
    for oeil in ((.6, 2.6, 1.0 + 1.4), (4.5, 2.62, 1.5), (8.4, 2.62, 2.2), (4.5, 1.3, 2.0), (2.5, 3.2, 1.6), (6.5, 3.2, 2.4)):
        D = g.normal(size=(1500, 3))
        D /= np.linalg.norm(D, axis=1)[:, None]
        for d in D:
            devant = N @ d < 0
            A, E1, E2 = T[devant, 0], T[devant, 1] - T[devant, 0], T[devant, 2] - T[devant, 0]
            h = np.cross(d, E2)
            det = (E1 * h).sum(1)
            with np.errstate(all="ignore"):
                s = np.array(oeil) - A
                u = (s * h).sum(1) / det
                q = np.cross(s, E1)
                v, t = q @ d / det, (E2 * q).sum(1) / det
                k = (np.abs(det) > 1e-12) & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-4)
            total += 1
            bon = k.any() and ok[devant][k][np.argmin(t[k])]
            perdu += not bon
            if not bon:
                print("      fuite :", oeil, d.round(3), (np.array(oeil) + d * t[k].min()).round(3) if k.any() else None)
    juge(perdu == 0, "aucune fente : %d regards depuis l'intérieur, %d passent à travers" % (total, perdu))

    # stores fermés : de dehors, aucun regard ne trouve la pièce
    def triangles(l):
        t = np.array([f.p[list(k)] for f in l for k in ((0, 1, 2), (0, 2, 3))])
        return t, np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])

    def premier(t, nn, o, d):
        k = np.flatnonzero(nn @ d < 0)
        A, E1, E2 = t[k, 0], t[k, 1] - t[k, 0], t[k, 2] - t[k, 0]
        h = np.cross(d, E2)
        det = (E1 * h).sum(1)
        with np.errstate(all="ignore"):
            s = o - A
            q = np.cross(s, E1)
            u, v, r = (s * h).sum(1) / det, q @ d / det, (E2 * q).sum(1) / det
            b = (u >= 0) & (v >= 0) & (u + v <= 1) & (r > 1e-4)
        return k[b][np.argmin(r[b])] if b.any() else -1
    vu = 0
    for fe in J["fenetres"]:
        opaque = [(f, 1) for f in p["corps"][0] if f.dedans] + [(f, 0) for f in p["corps"][0] if not f.dedans and f.genre == 0]
        opaque += [(f, 0) for q in J["fenetres"] for f in p[q["id"] + "_store_ferme"][0]] + [(f, 0) for f in p[fe["id"] + "_battant_ferme"][0] if f.genre == 0]
        t, nn = triangles([f for f, _ in opaque])
        piece = np.repeat([i for _, i in opaque], 2)
        x, y, z = fe["pos"]
        dx, dz = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}[fe["face"]]
        for _ in range(1500):
            c = np.array([x + g.uniform(0, 2), y + g.uniform(0, 1), z + (dz > 0)]) if dz else np.array([x + (dx > 0), y + g.uniform(0, 1), z + g.uniform(0, 2)])
            o = c + np.array([dx * g.uniform(.6, 3) + (dx == 0) * g.uniform(-4, 4), g.uniform(-1.5, 1.5), dz * g.uniform(.6, 3) + (dz == 0) * g.uniform(-4, 4)])
            k = premier(t, nn, o, (c - o) / np.linalg.norm(c - o))
            # cadres, appui et rideaux du bord comptent comme le store : seule la pièce derrière trahit
            if k >= 0 and piece[k] and _loin(t[k], fe):
                vu += 1
                print("      vu :", fe["id"], c.round(2), o.round(2), t[k].mean(0).round(2))
    juge(vu == 0, "stores fermés : 6000 regards de dehors, %d voient la pièce" % vu)

    # à pied
    formes = J["collisions"]["formes"]
    ordre = J["collisions"]["ordre"]
    base = {tuple(map(int, k.split(","))): list(formes[ordre[q[0]]]) for k, q in J["collisions"]["cases"].items() if q[0] >= 0}
    juge(not [c for c in base if c in res], "aucune collision du modèle dans une case de meuble")
    for c in res:
        if c != C.PLAN_INT[0] and c[1] < 3:
            base[c] = list(K.BOITES["plein"])
    ouv = {k: [(tuple(c), formes[ordre[f]]) for c, f in l] for k, l in J["collisions"]["ouvrants"].items()}

    def avec(*fermes):
        d = {c: list(l) for c, l in base.items()}
        for k in fermes:
            for c, l in ouv[k]:
                d.setdefault(c, []).extend(l)
        return d
    fen = [f["id"] for f in J["fenetres"]]
    zone = ((-4, 13), (-4, 9))
    a = atteint(avec(*fen), (4.5, 0.0, 8.0), zone)
    FACE = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
    for q in J["places"] + [dict(J["boitier"], id="boîtier"), dict(J["plan"], id="plan"), dict(J["plan_interieur"], id="plan au mur")]:
        x, y, z = q["pos"]
        dx, dz = FACE[q["face"]]
        l = q.get("taille", [1])[0]
        cx, cz = x + l / 2 + dx * .5, z + .5 + dz * .5
        pr = min(np.hypot(i - cx, k - cz) for i, h, k in a if (h >= .9) == (q["id"] not in ("boîtier", "plan")) or q["id"] == "boîtier")
        juge(pr < 1.3, "%s (%s) : on arrive à %.2f bloc" % (q["id"], q.get("type", ""), pr))
    for f in J["fenetres"]:
        x, y, z = f["pos"]
        dx, dz = FACE[f["face"]]
        cx, cz = (x + 1, z + .5) if dz else (x + .5, z + 1)
        pr = min(np.hypot(i - cx - dx * .5, k - cz - dz * .5) for i, h, k in a if h >= .9)
        juge(pr < 2.0, "fenêtre %s : manœuvrée à %.2f bloc" % (f["id"], pr))
    d = atteint(avec("porte", *fen), (4.5, 1.0, 2.0), zone)
    juge(all(-.01 <= x <= 9.01 and -.01 <= z <= 4.01 for x, _, z in d), "porte fermée : personne ne sort ni n'entre")
    d = atteint(avec("porte"), (4.5, 1.0, 2.0), zone)
    juge(all(-.01 <= x <= 9.01 and -.01 <= z <= 4.01 for x, _, z in d), "fenêtres ouvertes : un joueur debout ne passe pas")
    juge(len(ouv["porte"]) == 2 and all(len(ouv[f]) == 2 for f in fen), "porte et fenêtres : chacune a ses collisions, ôtées une fois ouverte")

    # lumière : vitres et porte bouchées, celle des lampes ne sort pas
    import vue3d as V
    m = V.Maillage((-6, -2, -6), (22, 12, 18))
    m.opaque[0:1] = True
    for k, q in J["collisions"]["cases"].items():
        c = tuple(map(int, k.split(",")))
        m.murs[m.i(c)] |= q[1]
        m.lampes[m.i(c)] = q[2]
    nu = m.murs.copy()
    for c, f, _, _, s in C.bords():
        if s != "mur":
            m.murs[m.i(c)] |= {"north": 4, "south": 8, "west": 16, "east": 32}[f]
    m.eclairer()
    dedans = np.zeros(m.opaque.shape, bool)
    for c in C.pieces():
        dedans[m.i(c)] = True
    juge(m.lum[1][~dedans].max() == 0 and m.lum[0][dedans].max() == 0, "lumière : ouvertures bouchées, rien ne traverse les parois dans un sens ni dans l'autre")
    juge(m.lum[1][dedans].min() >= 9, "lumière des lampes : %d au moins dans toute la pièce" % m.lum[1][dedans].min())
    del nu
    mini = min(float(c[0]["vc"].max((1, 2)).min()) for k in ("corps",) for c in P[k].values() if len(c[0]["p"]))
    juge(mini > .12, "aucune face noire : la plus sombre garde %.2f de clarté" % mini)

    # clôture
    def cl(nom_portail):
        o = {}
        for nom, x, z, q in JC["poses"]:
            nom = nom_portail if nom.startswith("portail") else nom
            for k, f in JC["collisions"]["pieces"][nom].items():
                i, y, j = map(int, k.split(","))
                for _ in range(q):
                    i, j = -j, i
                if q % 2 and f.endswith("_x"):
                    f = f[:-1] + "z"
                elif q % 2 and f.endswith("_z"):
                    f = f[:-1] + "x"
                o.setdefault((x + i, y, z + j), []).extend(JC["collisions"]["formes"][f])
        return o
    zone = ((-3, 34), (-3, 34))
    d = atteint(cl("portail_ferme"), (15.5, 0.0, 20.0), zone, .25)
    juge(all(0 <= x <= 31 and 0 <= z <= 30 for x, _, z in d), "clôture, portail fermé : on ne sort pas")
    d = atteint(cl("portail_ouvert"), (15.5, 0.0, 20.0), zone, .25)
    juge(any(z > 32 for _, _, z in d), "clôture, portail ouvert : on passe")
    toutes = set(formes) | set(JC["collisions"]["formes"])
    juge(len(toutes) <= 48, "formes de collision : %d (48 au plus)" % len(toutes))
    im = np.asarray(Image.open(FA.ICI / "bases.png"))
    a = im[..., 3]
    x, y, l, h = FA.X.planche()[1]["verre"]
    q = a.copy()
    q[y - 3:y + h + 3, x - 3:x + l + 3] = 0
    juge(im.shape[:2] == (1024, 1024) and set(np.unique(q)) <= {0, 255}, "planche 1024 x 1024, points pleins ou vides (vitre à part)")
    print("\n%d problème(s)" % len(PB))
    return len(PB)


def _loin(t, fe):
    """Ce triangle est-il ailleurs que contre la fenêtre ?"""
    x, y, z = fe["pos"]
    m = t.mean(0)
    return {"south": 4 - m[2], "north": m[2], "west": m[0], "east": 9 - m[0]}[fe["face"]] > .25


def _ouverture(q):
    """Le point est dans l'épaisseur d'une baie."""
    x, y, z = q
    for _, (a, b, c), f, l in C.FENETRES:
        if f in ("south", "north") and a - .1 <= x <= a + l + .1 and b - .1 <= y <= b + 1.1 and (abs(z - 4) < .2 if f == "south" else abs(z) < .2):
            return True
        if f in ("west", "east") and c - .1 <= z <= c + l + .1 and b - .1 <= y <= b + 1.1 and (abs(x) < .4 if f == "west" else abs(x - 9) < .4):
            return True
    return 3.9 <= x <= 5.1 and .9 <= y <= 3.1 and abs(z - 4) < .2


if __name__ == "__main__":
    sys.exit(1 if principal() else 0)
