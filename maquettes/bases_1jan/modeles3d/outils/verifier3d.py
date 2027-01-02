"""Contrôle des modèles, sur les fichiers que lira le jeu : 0 problème attendu.

    MATIERES=... python verifier3d.py"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batiment as B  # noqa: E402
import cases3d as K  # noqa: E402
import cloture as CL  # noqa: E402
import fabriquer3d as FA  # noqa: E402
import formes3d as F  # noqa: E402
import vue3d as V  # noqa: E402
from PIL import Image  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

PB = []
# faces permises : de près (dedans, porte et fenêtres compris), de loin, à l'horizon
PLAFOND = {"maison_1": (2500, 300, 60), "maison_2": (3200, 350, 60), "garage": (1200, 120, 30)}
PANNEAU = {"grillage": (35, 4, 2), "bois": (30, 4, 2), "tole": (30, 4, 2), "beton": (30, 4, 2)}
VERS = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}


def juge(ok, t):
    print(("ok    " if ok else "ÉCHEC ") + t)
    if not ok:
        PB.append(t)


def atteint(boites, depart, zone, pas=.125):
    """Un joueur (0,6 x 0,6 x 1,8, pas de 0,6) marche au huitième de bloc : toutes les positions atteintes."""
    (x0, x1), (z0, z1) = zone
    b = np.array([(c[0] + q[0] / 16, c[1] + q[1] / 16, c[2] + q[2] / 16, c[0] + q[3] / 16, c[1] + q[4] / 16, c[2] + q[5] / 16) for c, l in boites.items() for q in l])

    def autour(x, z):
        return b[(b[:, 0] < x + .299) & (b[:, 3] > x - .299) & (b[:, 2] < z + .299) & (b[:, 5] > z - .299)]
    vu, f, coin = {(round(depart[0] / pas), round(depart[2] / pas)): {depart[1]}}, deque([depart]), {}

    def la(x, z):
        k = (round(x / pas), round(z / pas))
        if k not in coin:
            coin[k] = autour(x, z)
        return coin[k]

    def libre(q, y):
        return not ((q[:, 1] < y + 1.799) & (q[:, 4] > y + .001)).any()
    while f:
        x, y, z = f.popleft()
        for dx, dz in ((pas, 0), (-pas, 0), (0, pas), (0, -pas)):
            a, c = x + dx, z + dz
            if not (x0 <= a <= x1 and z0 <= c <= z1):
                continue
            q = la(a, c)
            s = q[q[:, 4] <= y + .601, 4]
            h = max(0.0, s.max() if len(s) else 0.0)
            k = (round(a / pas), round(c / pas))
            if h in vu.get(k, ()) or not libre(q, h) or (h > y and not libre(la(x, z), h)):
                continue
            vu.setdefault(k, set()).add(h)
            f.append((a, h, c))
    return {(a * pas, y, c * pas) for (a, c), l in vu.items() for y in l}


def triangles(l):
    t = np.array([f.p[list(k)] for f in l for k in ((0, 1, 2), (0, 2, 3))])
    return t, np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])


def premier(t, n, o, d):
    """Rang du premier triangle touché, distance ; -1 : aucun."""
    k = np.flatnonzero(n @ d < 0)
    A, E1, E2 = t[k, 0], t[k, 1] - t[k, 0], t[k, 2] - t[k, 0]
    h = np.cross(d, E2)
    det = (E1 * h).sum(1)
    with np.errstate(all="ignore"):
        s = np.array(o) - A
        q = np.cross(s, E1)
        u, v, r = (s * h).sum(1) / det, q @ d / det, (E2 * q).sum(1) / det
        b = (np.abs(det) > 1e-12) & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (r > 1e-4)
    if not b.any():
        return -1, None
    i = np.argmin(r[b])
    return k[b][i], r[b][i]


def baies(C):
    """(x0, x1, y0, y1, z0, z1) de chaque porte et fenêtre, avec l'épaisseur de la paroi."""
    o = []
    for (x, y, z), f, l, h in [(p, f, l, 1) for _, p, f, l in C.FENETRES] + [(p, f, l, h) for _, p, f, l, h in C.PORTES]:
        e = .45 if f in C.EPAIS else .2
        if f in ("south", "north"):
            k = C.P if f == "south" else 0
            o.append((x - .1, x + l + .1, y - .1, y + h + .1, k - e, k + e))
        else:
            k = C.L if f == "east" else 0
            o.append((k - e, k + e, y - .1, y + h + .1, z - .1, z + l + .1))
    return o


def batiment(C, P, p, n):
    J, g, pre = json.loads((FA.ICI / C.FICHE).read_text()), np.random.default_rng(1), C.PREFIXE
    print("\n--- " + C.NOM)
    M = PLAFOND[C.NOM]
    pres = n[pre + "corps"][0] + sum(n[q["pieces"][0]][0] for q in J["portes"]) + sum(max(n[f["pieces"]["store_" + s]][0] for s in ("ferme", "ouvert")) + n[f["pieces"]["battant_ouvert"]][0] for f in J["fenetres"])
    a = n[pre + "corps"]
    dedans_f = sum(f.dedans for f in p[pre + "corps"][0])
    juge(pres <= M[0] and a[1] <= M[1] and a[2] <= M[2], "%d faces de près (%d au plus), %d de loin (%d), %d à l'horizon (%d)" % (pres, M[0], a[1], M[1], a[2], M[2]))
    res = B.reservees(C)
    siennes = [k for k in P if k.startswith(pre) and k in p and (pre or not k.startswith(("maison", "garage", "bois", "tole", "beton", "grillage", "portail")))]
    juge(not any(c in res for k in siennes for c in P[k]), "aucune face dans une case prise par un meuble, le boîtier ou une alarme")

    # intérieur : ses faces sont toutes dans la boîte annoncée, et rien d'autre
    x0, y0, z0, x1, y1, z1 = J["interieur"]
    boite = lambda c: x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1  # noqa: E731
    k = [(c, v[0]) for c, v in P[pre + "corps"].items() if len(v[0]["p"])]
    nb = sum(len(d["p"]) for c, d in k if boite(c))
    juge(nb == dedans_f, "l'intérieur (%d faces) tient dans la boîte « interieur », sans une face de dehors" % nb)

    # aucune fente : dedans, tout regard tombe sur une face tournée vers soi
    faces = [f for nom in [pre + "corps"] + [q["pieces"][0] for q in J["portes"]] + [f["pieces"][q] for f in J["fenetres"] for q in ("store_ouvert", "battant_ferme")] for f in p[nom][0]]
    bb = baies(C)
    dans = lambda q: any(a <= q[0] <= b and c <= q[1] <= d and e <= q[2] <= f for a, b, c, d, e, f in bb)  # noqa: E731
    ok = np.repeat([f.genre == F.VERRE or f.dedans or any(dans(q) for q in f.p) for f in faces], 2)
    T, N = triangles(faces)
    perdu, total = 0, 0
    for c in sorted(c for c in B.pieces(C) if c not in res and (c[0] + 2 * c[2] + c[1]) % max(1, len(B.pieces(C)) // 24) == 0):
        o = np.array(c) + (.5, .4, .5)
        D = g.normal(size=(260, 3))
        for d in D / np.linalg.norm(D, axis=1)[:, None]:
            i, r = premier(T, N, o, d)
            total += 1
            bon = i >= 0 and ok[i]
            if not bon and i >= 0 and dans(o + d * r * .999):
                bon = True
            perdu += not bon
            if not bon and perdu < 6:
                print("      fuite :", o, d.round(3), (o + d * r).round(3) if i >= 0 else None)
    juge(perdu == 0, "aucune fente : %d regards depuis l'intérieur, %d passent à travers" % (total, perdu))

    # tout fermé : de dehors, aucun regard ne trouve la pièce
    l = [(f, f.dedans) for f in p[pre + "corps"][0] if f.dedans or f.genre == F.PLEIN]
    l += [(f, 0) for q in J["fenetres"] for f in p[q["pieces"]["store_ferme"]][0]] + [(f, 0) for q in J["fenetres"] for f in p[q["pieces"]["battant_ferme"]][0] if f.genre == F.PLEIN]
    l += [(f, 0) for q in J["portes"] for f in p[q["pieces"][0]][0] if f.genre == F.PLEIN]
    T, N = triangles([f for f, _ in l])
    piece = np.repeat([i for _, i in l], 2)
    vu, total = 0, 0
    for q in J["fenetres"] + J["portes"]:
        x, y, z = q["pos"]
        dx, dz = VERS[q["face"]]
        lar, hau = q["taille"]
        for _ in range(700):
            c = np.array([x + g.uniform(0, lar), y + g.uniform(0, hau), z + (dz > 0)]) if dz else np.array([x + (dx > 0), y + g.uniform(0, hau), z + g.uniform(0, lar)])
            o = c + np.array([dx * g.uniform(.6, 3) + (dx == 0) * g.uniform(-4, 4), g.uniform(-1.5, 1.5), dz * g.uniform(.6, 3) + (dz == 0) * g.uniform(-4, 4)])
            o[1] = max(o[1], .4 if C.SOL == 0 or C.NOM == "maison_1" or dx or dz < 0 else 1.4)        # jamais sous la terre ni sous la galerie
            i, r = premier(T, N, o, (c - o) / np.linalg.norm(c - o))
            total += 1
            # cadres, appui et rideaux du bord comptent comme le store : seule la pièce derrière trahit
            if i >= 0 and piece[i]:
                m = T[i].mean(0)
                if {"south": C.P - m[2], "north": m[2], "west": m[0], "east": C.L - m[0]}[q["face"]] > .45:
                    vu += 1
                    if vu < 6:
                        print("      vu :", q["id"], c.round(2), o.round(2), m.round(2))
    juge(vu == 0, "stores et portes fermés : %d regards de dehors, %d voient la pièce" % (total, vu))

    # à pied
    formes, ordre = J["collisions"]["formes"], J["collisions"]["ordre"]
    base = {tuple(map(int, k.split(","))): list(formes[ordre[q[0]]]) for k, q in J["collisions"]["cases"].items() if q[0] >= 0}
    juge(not [c for c in base if c in res and base[c]], "aucune collision du modèle dans une case de meuble")
    murales = {tuple(J[k]["pos"]) for k in ("plan_interieur",) if J[k]} | {tuple(a["pos"]) for a in J["alarmes"]}
    voiture = {c for q in J["places"] if q["type"] == "vehicule" for c in B.prises(q["type"], q["pos"], q["face"], *q["taille"])}
    for c in res:
        if c not in murales and c not in voiture:
            base[c] = list(K.BOITES["plein"])
    ouv = {k: [(tuple(c), formes[ordre[f]]) for c, f in l] for k, l in J["collisions"]["ouvrants"].items()}

    def avec(*fermes):
        d = {c: list(l) for c, l in base.items()}
        for k in fermes:
            for c, l in ouv[k]:
                d.setdefault(c, []).extend(l)
        return d
    fen, por = [f["id"] for f in J["fenetres"]], [q["id"] for q in J["portes"]]
    zone = ((-4, C.L + 4), (-4, C.P + 5))
    depart = (C.L / 2, 0.0, C.P + 4.5)
    tout = atteint(avec(*fen), depart, zone)
    for q in J["places"] + [dict(J[k], id=i) for k, i in (("boitier", "boîtier"), ("plan", "plan"), ("plan_interieur", "plan au mur")) if J[k]]:
        if q.get("type") == "vehicule":
            continue
        x, y, z = q["pos"]
        dx, dz = VERS[q["face"]]
        l = q.get("taille", [1])[0]
        cx, cz = (x + l / 2, z + .5 + dz * .5) if dz else (x + .5 + dx * .5, z + l / 2)
        # on vient du côté où il s'ouvre, à sa hauteur
        pr = min([np.hypot(i - cx, k - cz) for i, h, k in tout if (i - cx) * dx + (k - cz) * dz > -.01 and -1.2 <= y - h <= 2] or [99])
        juge(pr < 1.0, "%s (%s) : on arrive à %.2f bloc de sa façade" % (q["id"], q.get("type", ""), pr))
    for f in J["fenetres"]:
        x, y, z = f["pos"]
        dx, dz = VERS[f["face"]]
        l = f["taille"][0]
        cx, cz = (x + l / 2, z + .5) if dz else (x + .5, z + l / 2)
        pr = min([np.hypot(i - cx - dx * .5, k - cz - dz * .5) for i, h, k in tout if abs(h - C.SOL) < .2 and 0 < i < C.L and 0 < k < C.P] or [99])
        juge(pr < 2.1, "fenêtre %s : manœuvrée à %.2f bloc" % (f["id"], pr))
    dedans = next(c for c in sorted(tout) if 1 < c[0] < C.L - 1 and 1 < c[2] < C.P - 1 and abs(c[1] - C.SOL) < .01)
    dehors = lambda d: [c for c in d if not (-.01 <= c[0] <= C.L + .01 and -.01 <= c[2] <= C.P + .01)]  # noqa: E731
    juge(not dehors(atteint(avec(*por, *fen), dedans, zone)), "portes fermées : personne ne sort ni n'entre")
    juge(not dehors(atteint(avec(*por), dedans, zone)), "fenêtres ouvertes : un joueur debout ne passe pas")
    for q in por:
        juge(bool(dehors(atteint(avec(*[r for r in por if r != q], *fen), dedans, zone))), "%s ouverte : on passe" % q)
    juge(all(len(ouv[q["id"]]) == q["taille"][0] * q["taille"][1] for q in J["portes"] + J["fenetres"]), "portes et fenêtres : chacune a ses collisions, ôtées une fois ouverte")
    for q in J["portes"]:                                                # rien devant une porte
        x, y, z = q["pos"]
        dx, dz = VERS[q["face"]]
        devant = [(x + (i if dz else s * dx), y + h, z + (i if dx else s * dz)) for i in range(q["taille"][0]) for s in (-1, 1) for h in (0, 1)]
        juge(not [c for c in devant if c in res or any(b[4] - b[1] > 2 and b[3] - b[0] > 4 and b[5] - b[2] > 4 for b in base.get(c, []))], "%s : rien devant ni derrière" % q["id"])

    # lumière : ouvertures bouchées, celle des lampes ne sort pas
    m = V.Maillage((-6, -2, -6), (C.L + 14, 14, C.P + 14))
    m.opaque[0:2] = True                                                  # la terre
    for k, q in J["collisions"]["cases"].items():
        c = tuple(map(int, k.split(",")))
        m.murs[m.i(c)] |= q[1]
        m.lampes[m.i(c)] = q[2]
    for c, f, _, _, s in B.bords(C):
        if s not in ("mur", "cloison"):
            m.murs[m.i(c)] |= {"north": 4, "south": 8, "west": 16, "east": 32}[f]
    m.eclairer()
    d = np.zeros(m.opaque.shape, bool)
    for c in B.pieces(C):
        d[m.i(c)] = True
    juge(m.lum[1][~d].max() == 0 and m.lum[0][d].max() == 0, "lumière : ouvertures bouchées, rien ne traverse les parois dans un sens ni dans l'autre")
    juge(m.lum[1][d].min() >= 7, "lumière des lampes : %d au moins dans toutes les pièces" % m.lum[1][d].min())
    mini = min(float(c[0]["vc"].max((1, 2)).min()) for c in P[pre + "corps"].values() if len(c[0]["p"]))
    juge(mini > .12, "aucune face noire : la plus sombre garde %.2f de clarté" % mini)
    return set(formes)


def cloture(s, P, n):
    J = json.loads((FA.ICI / CL.SORTES[s]["fiche"]).read_text())
    print("\n--- clôture, " + s)
    pan, coin, ferme, ouvert = CL.noms(s)
    M = PANNEAU[s]
    for v, l in CL.LONG.items():
        k = n[pan + v]
        juge(k[0] <= M[0] and k[1] <= M[1] and k[2] <= M[2], "panneau %s de %d blocs : %d faces de près (%d au plus), %d de loin, %d à l'horizon" % (v, l, k[0], M[0], k[1], k[2]))
    tour = [q[0] for q in J["poses"]]
    print("      angle %d, portail %d faces ; tour complet : %d de près, %d de loin, %d à l'horizon" % (n[coin][0], n[ferme][0], *(sum(n[q][i] for q in tour) for i in range(3))))

    def cl(nom_portail):
        o = {}
        for nom, x, z, q in J["poses"]:
            nom = nom_portail if nom == ferme else nom
            for k, f in J["collisions"]["pieces"][nom].items():
                i, y, j = map(int, k.split(","))
                for _ in range(q):
                    i, j = -j, i
                if q % 2 and f[-2:] in ("_x", "_z"):
                    f = f[:-1] + "xz"[f.endswith("x")]
                o.setdefault((x + i, y, z + j), []).extend(J["collisions"]["formes"][f])
        return o
    zone = ((-3, 34), (-3, 34))
    d = atteint(cl(ferme), (15.5, 0.0, 20.0), zone, .25)
    juge(all(0 <= x <= 31 and 0 <= z <= 30 for x, _, z in d), "portail fermé : on ne sort pas")
    c = cl(ouvert)
    d = atteint(c, (15.5, 0.0, 20.0), zone, .25)
    juge(any(z > 32 for _, _, z in d), "portail ouvert : on passe")
    juge(not any((x, y, 29) in c for x in (14, 15, 16) for y in range(4)), "passage libre de 4 blocs entre les poteaux, 3 cases vides et deux demies")
    return set(J["collisions"]["formes"])


def principal():
    _, P = F.lire((FA.ICI / "bases3d.bin").read_bytes())
    n = {k: [sum(len(c[i]["p"]) for c in v.values()) for i in range(3)] for k, v in P.items()}
    p = {}
    for C in FA.BATIMENTS:
        p.update(FA.batiment(C, 4)[0])
    p.update(CL.pieces(FA.TAILLES, lambda *a: None, F.decouper))
    ecart, manque = 0, 0
    juge(set(p) == set(P), "%d pièces dans le fichier, toutes attendues" % len(P))
    for nom, v in p.items():
        for i, l in enumerate(v):
            a = np.array([f.p for f in l]).reshape(-1, 12)
            d = np.concatenate([c[i]["p"] for c in P[nom].values()]).reshape(-1, 12) if P[nom] else a[:0]
            if len(a) != len(d):
                manque += 1
            elif len(a):
                ecart = max(ecart, cKDTree(d).query(a)[0].max(), cKDTree(a).query(d)[0].max())
    juge(manque == 0 and ecart < .004, "la découpe redonne le modèle entier : %d pièce incomplète, écart %.4f bloc" % (manque, ecart))
    hors = max(float(np.abs(d["p"] - (np.array(c) + .5)).max()) for v in P.values() for c, l in v.items() for d in l[:1] if len(d["p"]))
    juge(hors <= 1.76, "de près, une face ne sort pas de plus de 1,25 bloc de sa case (%.2f du centre)" % hors)
    im = np.asarray(Image.open(FA.ICI / "bases.png"))
    x, y, l, h = FA.X.planche()[1]["verre"]
    q = im[..., 3].copy()
    q[y - 3:y + h + 3, x - 3:x + l + 3] = 0
    juge(im.shape[:2] == (1024, 1024) and set(np.unique(q)) <= {0, 255}, "planche 1024 x 1024, points pleins ou vides (vitre à part)")
    formes = set()
    for C in FA.BATIMENTS:
        formes |= batiment(C, P, p, n)
    for s in CL.SORTES:
        formes |= cloture(s, P, n)
    print()
    juge(len(formes) <= 48, "formes de collision : %d (48 au plus)" % len(formes))
    print("\n%d problème(s)" % len(PB))
    return len(PB)


if __name__ == "__main__":
    sys.exit(1 if principal() else 0)
