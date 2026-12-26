"""Cuisson des modèles de blocs (éléments JSON, forge:composite, forge:obj, framework:open_model) en quadrilatères : même
calcul que FaceBakery de Minecraft 1.20.1."""
import math

import numpy as np

DIRS = ["down", "up", "north", "south", "west", "east"]
VEC = {"down": (0, -1, 0), "up": (0, 1, 0), "north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}
AXE = {"west": 0, "east": 0, "down": 1, "up": 1, "north": 2, "south": 2}


def _coins(f, a, b):
    """Coins d'une face dans l'ordre des uv (u0v0, u0v1, u1v1, u1v0), comme FaceInfo."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {"down": [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)],
            "up": [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)],
            "north": [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)],
            "south": [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)],
            "west": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            "east": [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)]}[f]


def _uv_defaut(f, a, b):
    return {"down": [a[0], 16 - b[2], b[0], 16 - a[2]], "up": [a[0], a[2], b[0], b[2]],
            "north": [16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]], "south": [a[0], 16 - b[1], b[0], 16 - a[1]],
            "west": [a[2], 16 - b[1], b[2], 16 - a[1]], "east": [16 - b[2], 16 - b[1], 16 - a[2], 16 - a[1]]}[f]


def _tourner(p, r):
    """Rotation d'un élément (« rotation » du modèle)."""
    if not r:
        return p
    t = math.radians(float(r["angle"]))
    c, s, o = math.cos(t), math.sin(t), r["origin"]
    k = 1 / math.cos(abs(t)) if r.get("rescale") and abs(t) < 1.5 else 1.0
    x, y, z = p[0] - o[0], p[1] - o[1], p[2] - o[2]
    if r["axis"] == "x":
        y, z = (y * c - z * s) * k, (y * s + z * c) * k
    elif r["axis"] == "y":
        x, z = (x * c + z * s) * k, (-x * s + z * c) * k
    else:
        x, y = (x * c - y * s) * k, (x * s + y * c) * k
    return x + o[0], y + o[1], z + o[2]


def _tourner_bloc(p, rx, ry):
    """Rotation x puis y de l'état de bloc, autour du centre (sens de Minecraft)."""
    x, y, z = p[0] - 8, p[1] - 8, p[2] - 8
    if rx:
        c, s = round(math.cos(math.radians(-rx))), round(math.sin(math.radians(-rx)))
        y, z = y * c - z * s, y * s + z * c
    if ry:
        c, s = round(math.cos(math.radians(-ry))), round(math.sin(math.radians(-ry)))
        x, z = x * c + z * s, -x * s + z * c
    return x + 8, y + 8, z + 8


def _dir(v):
    i = max(range(3), key=lambda k: abs(v[k]))
    return (("west", "east"), ("down", "up"), ("north", "south"))[i][int(v[i] > 0)]


def _resoudre(pile, loc):
    """(éléments, textures, occlusion ambiante, render_type, modèle à chargeur ou None), parents remontés."""
    tex, ao, rt, elements, loader, m, n = {}, None, None, None, None, pile.modele(loc), 0
    while m is not None and n < 30:
        for k, v in m.get("textures", {}).items():
            tex.setdefault(k, v.get("sprite", "") if isinstance(v, dict) else v)
        ao = m.get("ambientocclusion") if ao is None else ao
        rt = m.get("render_type") if rt is None else rt
        elements = m.get("elements") if elements is None else elements
        loader = m if loader is None and "loader" in m else loader
        p = m.get("parent")
        if not p or "builtin" in p:
            break
        m, n = pile.modele(p), n + 1
    return elements, tex, True if ao is None else ao, rt, loader


def _tex(t, tex):
    n = 0
    while isinstance(t, str) and t.startswith("#") and n < 20:
        t, n = tex.get(t[1:], ""), n + 1
    if isinstance(t, dict):
        t = t.get("sprite", "")
    return t if ":" in (t or "x:y") else "minecraft:" + t


class Quad:
    __slots__ = ("p", "uv", "tex", "teinte", "cull", "face", "shade", "ao", "n", "aire", "rt", "em")

    def __init__(self, p, uv, tex, teinte=-1, cull=None, shade=True, ao=True, rt=None, em=0):
        self.p, self.uv = np.array(p, float), np.array(uv, float)
        self.tex, self.teinte, self.cull, self.shade, self.ao, self.rt, self.em = tex, teinte, cull, shade, ao, rt, em
        a = np.cross(self.p[1] - self.p[0], self.p[2] - self.p[0])
        b = np.cross(self.p[2] - self.p[0], self.p[3] - self.p[0])
        n = a if np.linalg.norm(a) > 1e-9 else b
        l = np.linalg.norm(n)
        self.n = n / l if l > 1e-9 else np.array([0, 1.0, 0])
        self.face = _dir(self.n)
        self.aire = float(0.5 * (np.linalg.norm(a) + np.linalg.norm(b)))


def _objet(pile, loader, tex, rx, ry, ao, rt):
    """Modèle forge:obj (triangles gardés en quadrilatères à deux points confondus)."""
    ns, p = pile.loc(loader["model"])
    b = pile.lire("%s/%s" % (ns, p))
    out, vs, vts, mats, courant, brillant, em = [], [], [], {}, None, set(), 0      # brillant : matières qui luisent (Ka 1 1 1)
    for l in (b or b"").decode("utf8", "replace").splitlines():
        t = l.split()
        if not t:
            continue
        if t[0] == "v":
            vs.append(tuple(float(x) * 16 for x in t[1:4]))
        elif t[0] == "vt":
            vts.append((float(t[1]), 1 - float(t[2]) if loader.get("flip_v") else float(t[2])))
        elif t[0] == "mtllib":
            nom = None
            mb = pile.lire(t[1].replace(":", "/", 1) if ":" in t[1] else "%s/%s/%s" % (ns, p.rsplit("/", 1)[0], t[1]))
            for ml in (mb or b"").decode("utf8", "replace").splitlines():
                mt = ml.split()
                if mt and mt[0] == "newmtl":
                    nom = mt[1]
                elif mt and mt[0] == "map_Kd" and nom:
                    mats[nom] = mt[1]
                elif mt and mt[0] == "Ka" and nom and mt[1:4] == ["1", "1", "1"]:
                    brillant.add(nom)
        elif t[0] == "usemtl":
            courant = mats.get(t[1])
            em = 15 if t[1] in brillant else 0
        elif t[0] == "f" and courant:
            idx = [x.split("/") for x in t[1:]]
            pts = [vs[int(i[0]) - 1] for i in idx]
            uv = [vts[int(i[1]) - 1] if len(i) > 1 and i[1] else (0, 0) for i in idx]
            if len(pts) == 3:
                pts, uv = pts + pts[2:], uv + uv[2:]
            if len(pts) == 4:
                out.append(Quad([[c / 16 for c in _tourner_bloc(q, rx, ry)] for q in pts], uv, _tex(courant, tex), ao=ao, rt=rt, em=em))
    return out


def cuire(pile, loc, rx=0, ry=0, uvlock=False, prof=0):
    """Quadrilatères d'un modèle, dans le repère du bloc (0..1)."""
    elements, tex, ao, rt, loader = _resoudre(pile, loc)
    if elements is None and loader is not None and prof < 4:
        nl = loader["loader"]
        if nl == "forge:composite":
            out = []
            for e in loader.get("children", {}).values():
                if isinstance(e, dict) and "parent" in e and "elements" not in e:
                    q = cuire(pile, e["parent"], rx, ry, uvlock, prof + 1)
                    for x in q:
                        x.rt = e.get("render_type", x.rt)
                    out += q
            return out
        if nl == "forge:obj":
            return _objet(pile, loader, tex, rx, ry, ao, rt)
        if nl == "framework:open_model" and isinstance(loader.get("model"), dict):
            m, n, tex = loader["model"], 0, dict(tex)
            while m is not None and n < 20:
                for k, v in m.get("textures", {}).items():
                    tex.setdefault(k, v)
                elements = m.get("elements") if elements is None else elements
                ao = m.get("ambientocclusion", ao)
                m, n = pile.modele(m["parent"]) if m.get("parent") else None, n + 1
    out = []
    for e in elements or []:
        a, b, r = e["from"], e["to"], e.get("rotation")
        for f, d in e.get("faces", {}).items():
            if f not in VEC:
                continue
            u0, v0, u1, v1 = [x / 16.0 for x in d.get("uv") or _uv_defaut(f, a, b)]
            uvs, k = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], int(d.get("rotation", 0)) // 90 % 4
            p = np.array([_tourner_bloc(_tourner(q, r), rx, ry) for q in _coins(f, a, b)], float) / 16.0
            uvs = np.array([uvs[(i + k) % 4] for i in range(4)], float)
            if uvlock and (rx or ry) and not r:                          # texture qui ne tourne pas avec le bloc
                x, y, z = p.T
                uvs = np.stack({"up": (x, z), "down": (x, 1 - z), "north": (1 - x, 1 - y), "south": (x, 1 - y), "west": (z, 1 - y),
                                "east": (1 - z, 1 - y)}[_dir(np.cross(p[1] - p[0], p[2] - p[0]))], 1)
            c = d.get("cullface")
            if c in VEC:
                c = _dir([t - 8 for t in _tourner_bloc([8 + 8 * v for v in VEC[c]], rx, ry)])
            else:
                c = None
            fd = d.get("forge_data") or e.get("forge_data") or {}
            out.append(Quad(p, uvs, _tex(d.get("texture", ""), tex), d.get("tintindex", -1), c, e.get("shade", True), ao, rt,
                            int(fd.get("block_light", 0)) if isinstance(fd, dict) else 0))
    return out


def est_cube(quads):
    """Vrai pour un cube plein : six faces entières posées sur le bord du bloc."""
    faces = {q.cull for q in quads if q.cull and abs(q.aire - 1) < 1e-3
             and np.allclose(q.p[:, AXE[q.cull]], 0.0 if q.cull in ("west", "down", "north") else 1.0, atol=1e-3)}
    return len(faces) == 6
