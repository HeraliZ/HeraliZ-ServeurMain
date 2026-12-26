"""Lit les pièces d'armure au format du jeu (armor/<tenue>/<piece>.json : cubes + surfaces libres) et une arme (modèle geo), dans le repère de l'atelier
(32 de haut, droite du personnage = +x, devant = -z)."""
import json
import math
import re
from pathlib import Path

import numpy as np

EQ = Path("DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory")
TACZ = Path("DEPOT/serveur/tacz/heraliz_1_base_tacz/assets/tacz")
LOIN = False                                                                   # vrai : version dessinée au-delà de 24 blocs
PIVOTS = {"head": (0, 0, 0), "body": (0, 0, 0), "right_arm": (-5, 2, 0), "left_arm": (5, 2, 0), "right_leg": (-1.9, 12, 0), "left_leg": (1.9, 12, 0)}


def _rz(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def _ry(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def _rx(d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def zyx(r):
    return _rz(r[2]) @ _ry(r[1]) @ _rx(r[0])


def _cube(c):
    """Six faces d'un cube de Minecraft : [(points (4, 3), uv (4, 2) en unités d'image)]."""
    u, v = c["uv"]
    x, y, z = c["from"]
    dx, dy, dz = c["size"]
    X, Y, Z = x + dx, y + dy, z + dz
    p7, p0, p1, p2 = (x, y, z), (X, y, z), (X, Y, z), (x, Y, z)
    p3, p4, p5, p6 = (x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)
    f4, f5, f6, f7, f8, f9 = u, u + dz, u + dz + dx, u + dz + 2 * dx, u + 2 * dz + dx, u + 2 * dz + 2 * dx
    g0, g1, g2 = v, v + dz, v + dz + dy
    F = {"DOWN": ((p4, p3, p7, p0), f5, g0, f6, g1), "UP": ((p1, p2, p6, p5), f6, g1, f7, g0), "WEST": ((p7, p3, p6, p2), f4, g1, f5, g2), "NORTH": ((p0, p7, p2, p1), f5, g1, f6, g2),
         "EAST": ((p4, p0, p1, p5), f6, g1, f8, g2), "SOUTH": ((p3, p4, p5, p6), f8, g1, f9, g2)}
    out = []
    for k in c.get("faces", list(F)):
        q, a0, b0, a1, b1 = F[k]
        out.append((np.array(q, float), np.array([(a1, b0), (a0, b0), (a0, b1), (a1, b1)], float)))
    if "rotation" in c:
        R, o = zyx(c["rotation"]), np.array(c["origin"], float)
        out = [((q - o) @ R.T + o, t) for q, t in out]
    return out


def piece(f, racine=EQ):
    """({partie: [(points, uv 0..1)]}, image) d'une pièce du jeu."""
    d = json.loads(Path(f).read_text())
    tw, th = d["texture_size"]
    out = {}
    for part, l in (d.get("parts") or {}).items():
        for c in l:
            if LOIN and c.get("detail"):
                continue
            out.setdefault(part, []).extend((q, t / (tw, th)) for q, t in _cube(c))
    for part, l in (d.get("faces") or {}).items():
        for c in l:
            if (LOIN and c.get("detail")) or (not LOIN and c.get("loin")):
                continue
            q = np.array(c["v"], float).reshape(4, 3)
            u = np.array(c["uv"], float)
            u = u.reshape(4, 2) if len(u) == 8 else np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])])
            out.setdefault(part, []).append((q, u / (tw, th)))
    res = {}
    for part, l in out.items():
        pv = np.array(PIVOTS[part], float)
        res[part] = [(np.stack([-(q[:, 0] + pv[0]), 24 - (q[:, 1] + pv[1]), q[:, 2] + pv[2]], 1), t) for q, t in l]
    return res, Path(racine) / d["texture"].split(":")[1]


def piece_n(f, racine=EQ):
    """Comme piece, avec les normales que le jeu donne à chaque point : ({partie: [(points, uv, normales)]}, image)."""
    d = json.loads(Path(f).read_text())
    tw, th = d["texture_size"]
    res = {}

    def poser(part, q, u, n):
        pv = np.array(PIVOTS[part], float)
        res.setdefault(part, []).append((np.stack([-(q[:, 0] + pv[0]), 24 - (q[:, 1] + pv[1]), q[:, 2] + pv[2]], 1), u / (tw, th), np.stack([-n[:, 0], -n[:, 1], n[:, 2]], 1)))
    for part, l in (d.get("parts") or {}).items():
        for c in l:
            if LOIN and c.get("detail"):
                continue
            F = _cube(c)
            m = np.array([c["from"][k] + c["size"][k] / 2 for k in range(3)])
            if "rotation" in c:
                o = np.array(c["origin"], float)
                m = zyx(c["rotation"]) @ (m - o) + o
            for q, u in F:
                n = np.cross(q[1] - q[0], q[3] - q[0])
                if np.linalg.norm(n) < 1e-9:
                    continue
                n /= np.linalg.norm(n)
                poser(part, q, u, np.tile(n if n @ (q.mean(0) - m) >= 0 else -n, (4, 1)))
    for part, l in (d.get("faces") or {}).items():
        for c in l:
            if (LOIN and c.get("detail")) or (not LOIN and c.get("loin")):
                continue
            q, u = np.array(c["v"], float).reshape(4, 3), np.array(c["uv"], float)
            u = u.reshape(4, 2) if len(u) == 8 else np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])])
            if "n" in c:
                n = np.array(c["n"], float).reshape(4, 3)
            else:                                                                  # ArmorModels.faceNormal
                n = -(np.cross(q[1] - q[0], q[3] - q[0]) + np.cross(q[3] - q[2], q[1] - q[2]))
                n = np.tile(n / max(np.linalg.norm(n), 1e-9), (4, 1))
            poser(part, q, u, n)
    return res, Path(racine) / d["texture"].split(":")[1]


# ------------------------------------------------------------------------------------------------- arme
CACHE = re.compile(r"flash|shell|constraint|_pos$|refit|view|additional|laser|bullet|extend|^lefthand|^righthand|illuminated|adapter|scope|_tactical|_light|_heavy|oem_|grip_|sight_folded", re.I)


def arme(nom="m4a1", garder=None, cacher=CACHE):
    g = json.loads(re.sub(r"//.*", "", (TACZ / f"geo_models/gun/{nom}_geo.json").read_text(encoding="utf-8-sig")))["minecraft:geometry"][0]
    d = g["description"]
    tw, th = d["texture_width"], d["texture_height"]
    B = {b["name"]: b for b in g["bones"]}

    def chaine(b):
        l = [b]
        while l[-1].get("parent") in B:
            l.append(B[l[-1]["parent"]])
        return l

    def tour(q, pv, r):
        o = np.array([-pv[0], pv[1], pv[2]], float)
        return (q - o) @ zyx((-r[0], -r[1], r[2])).T + o
    out = []
    for b in g["bones"]:
        ch = chaine(b)
        if any(cacher.search(x["name"]) for x in ch):
            continue
        for c in b.get("cubes", []):
            i = c.get("inflate", 0)
            (ox, oy, oz), (sx, sy, sz) = c["origin"], c["size"]
            x0, y0, z0, x1, y1, z1 = -(ox + sx) - i, oy - i, oz - i, -ox + i, oy + sy + i, oz + sz + i
            C = {"north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
                 "east": [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], "west": [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
                 "up": [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], "down": [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]}
            uv = c.get("uv")
            if isinstance(uv, list):
                u, v = uv
                bx, by, bz = math.floor(sx + 1e-6), math.floor(sy + 1e-6), math.floor(sz + 1e-6)
                U = {"east": (u, v + bz, bz, by), "north": (u + bz, v + bz, bx, by), "west": (u + bz + bx, v + bz, bz, by), "south": (u + 2 * bz + bx, v + bz, bx, by), "up": (u + bz + bx, v + bz, -bx, -bz), "down": (u + bz + 2 * bx, v, -bx, bz)}
            else:
                U = {}
                for k, w in uv.items():
                    (u, v), (w_, h_) = w["uv"], w["uv_size"]
                    U[k] = (u, v, w_, h_) if k not in ("up", "down") else (u + w_, v + h_, -w_, -h_)
            for k, (u, v, w_, h_) in U.items():
                q = np.array(C[k], float)
                if "rotation" in c:
                    q = tour(q, c.get("pivot", (0, 0, 0)), c["rotation"])
                for x in ch:
                    if "rotation" in x:
                        q = tour(q, x.get("pivot", (0, 0, 0)), x["rotation"])
                out.append((q, np.array([(u, v), (u + w_, v), (u + w_, v + h_), (u, v + h_)], float) / (tw, th)))
    return out, TACZ / f"textures/gun/uv/{nom}.png", B


# ------------------------------------------------------------------------------------------------- Blender
def maille(nom, faces, image, alpha=True, rug=0.74, spec=0.20):
    import bpy
    vs, fs, us = [], [], []
    for p, u in faces:
        g = [i for i in range(4) if all(np.linalg.norm(np.array(p[i]) - p[j]) > 1e-5 for j in range(i))]
        if len(g) < 3:
            continue
        n = len(vs)
        vs += [tuple(p[i]) for i in g]
        fs.append(tuple(range(n, n + len(g))))
        us += [(u[i][0], 1 - u[i][1]) for i in g]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(vs, [], fs)
    l = me.uv_layers.new(name="uv")
    for i, u in enumerate(us):
        l.data[i].uv = u
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rug, spec
    if isinstance(image, tuple):
        b.inputs["Base Color"].default_value = (*image, 1)
    else:
        tx = m.node_tree.nodes.new("ShaderNodeTexImage")
        tx.image, tx.interpolation = bpy.data.images.load(str(image), check_existing=True), "Closest"
        m.node_tree.links.new(tx.outputs[0], b.inputs["Base Color"])
        if alpha:
            r = m.node_tree.nodes.new("ShaderNodeMath")                    # découpe comme le jeu : plein ou vide
            r.operation = "GREATER_THAN"
            r.inputs[1].default_value = 0.1
            m.node_tree.links.new(tx.outputs[1], r.inputs[0])
            m.node_tree.links.new(r.outputs[0], b.inputs["Alpha"])
    me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o


if __name__ == "__main__":
    f, t, B = arme()
    a = np.concatenate([q for q, _ in f])
    print(len(f), "faces", a.min(0), a.max(0), t.exists())
    for n, b in B.items():
        print(n, b.get("parent"), len(b.get("cubes", [])), b.get("pivot"), "cachée" if CACHE.search(n) else "")
