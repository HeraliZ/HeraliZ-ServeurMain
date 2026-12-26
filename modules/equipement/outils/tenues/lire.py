"""Relit une pièce écrite au format du jeu (armor/<tenue>/<pièce>.json : cubes et surfaces libres), dans le repère de l'atelier
(32 de haut, droite du personnage = +x, devant = -z), avec les normales que le jeu donne à chaque point."""
import json
import math
from pathlib import Path

import numpy as np

EQ = Path(__file__).resolve().parents[2] / "src/client/resources/assets/heraliz_armory"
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
