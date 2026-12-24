#!/usr/bin/env python3
"""
Contrôle des modèles OBJ proposés : faces confondues (même plan, même sens, qui se recouvrent = scintillement dans le jeu), faces plates ou retournées,
coordonnées hors du bloc voisin (-16..32), images hors de 0..1, matières sans image.
"""
import sys
from pathlib import Path

import numpy as np

N = Path("DEPOT/maquettes/modeles_24dec/assets")


def lire(f):
    v, vt, F, m = [], [], [], None
    for l in f.read_text().splitlines():
        t = l.split()
        if not t:
            continue
        if t[0] == "v":
            v.append([float(x) * 16 for x in t[1:4]])
        elif t[0] == "vt":
            vt.append([float(x) for x in t[1:3]])
        elif t[0] == "usemtl":
            m = t[1]
        elif t[0] == "f":
            i = [tuple(int(x) for x in k.split("/")[:2]) for k in t[1:]]
            F.append((m, np.array([v[a - 1] for a, _ in i]), np.array([vt[b - 1] for _, b in i])))
    return F


def lire_json(f):
    """Faces d'un modèle à pavés (rotation d'un axe comprise), ordre vu du dehors."""
    import json
    import math
    d = json.loads(f.read_text(encoding="utf-8-sig"))
    F = []
    for e in d.get("elements", []):
        a, b = e["from"], e["to"]
        x, X, y, Y, z, Z = a[0], b[0], a[1], b[1], a[2], b[2]
        q = {"north": [(X, Y, z), (X, y, z), (x, y, z), (x, Y, z)], "south": [(x, Y, Z), (x, y, Z), (X, y, Z), (X, Y, Z)], "west": [(x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z)],
             "east": [(X, Y, Z), (X, y, Z), (X, y, z), (X, Y, z)], "up": [(x, Y, z), (x, Y, Z), (X, Y, Z), (X, Y, z)], "down": [(x, y, Z), (x, y, z), (X, y, z), (X, y, Z)]}
        r = e.get("rotation")
        for n, v in e["faces"].items():
            p = np.array(q[n], float)
            if r and r.get("angle"):
                t = math.radians(r["angle"])
                i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[r["axis"]]
                o = np.array(r["origin"], float)
                w = p - o
                k = w.copy()
                k[:, i] = w[:, i] * math.cos(t) - w[:, j] * math.sin(t)
                k[:, j] = w[:, i] * math.sin(t) + w[:, j] * math.cos(t)
                if r.get("rescale"):
                    s = 1 / math.cos(t)
                    k[:, i] *= s
                    k[:, j] *= s
                p = k + o
            u = v.get("uv", [0, 0, 16, 16])
            F.append((n, p, np.array([[u[0], u[1]], [u[2], u[3]]], float) / 16))
    return F


def normale(p):
    n = np.zeros(3)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n += np.cross(a, b)
    return n / 2


def couper(poly, a, b):
    """Coupe un polygone (2d) par le demi-plan à gauche de a -> b."""
    s = []
    d = b - a
    f = lambda p: d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = f(p), f(q)
        if fp >= 0:
            s.append(p)
        if (fp > 0 > fq) or (fp < 0 < fq):
            s.append(p + (q - p) * fp / (fp - fq))
    return s


def aire(p):
    p = np.array(p)
    return 0.0 if len(p) < 3 else 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


def recouvre(p, q, n):
    k = int(np.argmax(np.abs(n)))
    ax = [i for i in range(3) if i != k]
    a, b = p[:, ax], q[:, ax]
    if aire(a) < 0:
        a = a[::-1]
    if aire(b) < 0:
        b = b[::-1]
    s = list(a)
    for i in range(len(b)):
        s = couper(s, b[i], b[(i + 1) % len(b)])
        if len(s) < 3:
            return 0.0
    return aire(s) / max(1e-9, abs(n[k]))


def controler(f):
    F = lire(f) if f.suffix == ".obj" else lire_json(f)
    P = []
    for m, p, u in F:
        n = normale(p)
        L = np.linalg.norm(n)
        if L < 1e-4:
            P.append(None)
            continue
        n = n / L
        P.append((m, p, n, float(n @ p.mean(0)), L))
    vides = sum(x is None for x in P)
    pb = []
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            if P[i] is None or P[j] is None:
                continue
            a, b = P[i], P[j]
            if a[2] @ b[2] < 0.9995:
                continue
            e = max(abs(float(a[2] @ (q - a[1][0]))) for q in b[1])
            if e > 0.012:
                continue
            s = recouvre(a[1], b[1], a[2])
            if s > 0.02:
                pb.append((round(s, 2), a[0], b[0], a[1].mean(0).round(2).tolist(), b[1].mean(0).round(2).tolist()))
    allp = np.concatenate([p for _, p, _ in F])
    allu = np.concatenate([u for _, _, u in F])
    if f.suffix == ".json":
        return len(F), vides, pb, allp.min(0).round(2).tolist(), allp.max(0).round(2).tolist(), (float(allu.min()), float(allu.max())), []
    mtl = f.parent / f.read_text().split("mtllib", 1)[1].split()[0]
    t = mtl.read_text() if mtl.exists() else ""
    sans = [m for m in {m for m, _, _ in F} if f"newmtl {m}\n" not in t]
    return len(F), vides, pb, allp.min(0).round(2).tolist(), allp.max(0).round(2).tolist(), (float(allu.min()), float(allu.max())), sans


if __name__ == "__main__":
    q = sys.argv[1:]
    tot = 0
    for f in sorted(N.rglob("*.obj")) + [g for g in sorted(N.rglob("models/**/*.json")) if '"elements"' in g.read_text(encoding="utf-8")]:
        if q and not any(k in f.name for k in q):
            continue
        n, vides, pb, a, b, u, sans = controler(f)
        tot += len(pb)
        s = f"{f.stem:34s} {n:3d} faces"
        if vides:
            s += f" | {vides} vide(s)"
        if min(a) < -16 or max(b) > 32:
            s += f" | hors limites {a} {b}"
        if u[0] < -1e-4 or u[1] > 1.0001:
            s += f" | image hors 0..1 {u}"
        if sans:
            s += f" | matière sans image {sans}"
        if pb:
            s += f" | {len(pb)} recouvrement(s)"
        if " | " in s or q or f.suffix == ".obj":
            print(s)
        for p in sorted(pb, reverse=True)[:6]:
            print("      ", p)
    print("total recouvrements :", tot)
