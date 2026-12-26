"""Pose des moules (boites.py) dans les modèles : translation, tour par pas de 22,5° autour de y, étage. Rend des éléments de modèle de bloc."""
import math


def _quart(a, b, faces):
    """Quart de tour (+90° autour de y) d'un pavé centré sur l'axe : (x, z) -> (z, -x) ; faces et images suivent."""
    na = [a[2], a[1], -b[0]]
    nb = [b[2], b[1], -a[0]]
    vers = {"north": "west", "west": "south", "south": "east", "east": "north", "up": "up", "down": "down"}
    out = {}
    for f, d in faces.items():
        d = dict(d)
        if f in ("up", "down"):
            d["rotation"] = (d.get("rotation", 0) + (270 if f == "up" else 90)) % 360
            if not d["rotation"]:
                d.pop("rotation")
        out[vers[f]] = d
    return na, nb, out


def poser(mm, liste):
    """liste : [(moule, x, z, tour[, étage[, pièces laissées de côté]])]."""
    ob = mm.ob
    par = {}
    for c, f in mm.vues:
        par.setdefault(c.nom, []).append(f)
    els = []
    for m in liste:
        nom, x, z, tour = m[:4]
        dy = m[4] if len(m) > 4 else 0.0
        sans = m[5] if len(m) > 5 else ()
        ox = ob.moules[nom]
        for c in ob.paves:
            if c.nom not in par or c.nom in sans or abs((c.a[0] + c.b[0]) / 2 - ox) > 15:
                continue
            a = [c.a[0] - ox, c.a[1] + dy, c.a[2]]
            b = [c.b[0] - ox, c.b[1] + dy, c.b[2]]
            faces = {f: {"uv": [round(v * 16, 5) for v in mm.uv[(c.pareil or c.nom, c.face_de.get(f, f))]], "texture": "#0"} for f in par[c.nom]}
            ang, axe, pivot = tour, "y", (x, 0.0, z)
            if c.rot:
                k = [i for i, v in enumerate(c.rot) if v][0]
                if k == 1:
                    ang += c.rot[1]
                elif tour:
                    raise SystemExit(f"{c.nom} : deux rotations")
                else:
                    ang, axe = c.rot[k], "xyz"[k]
                    pivot = (c.pivot[0] - ox + x, c.pivot[1] + dy, c.pivot[2] + z)
            if axe == "y":
                while ang > 45.0:
                    a, b, faces = _quart(a, b, faces)
                    ang -= 90
                while ang < -45.0:
                    for _ in range(3):
                        a, b, faces = _quart(a, b, faces)
                    ang += 90
            e = {"from": [round(a[0] + x, 4), round(a[1], 4), round(a[2] + z, 4)], "to": [round(b[0] + x, 4), round(b[1], 4), round(b[2] + z, 4)]}
            if ang:
                if ang % 22.5 or abs(ang) > 45:
                    raise SystemExit(f"{c.nom} : angle {ang}")
                e["rotation"] = {"origin": [round(v, 4) for v in pivot], "axis": axe, "angle": ang}
            e["faces"] = faces
            els.append(e)
    return els
