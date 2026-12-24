#!/usr/bin/env python3
"""Modèles Bedrock et animations relus comme TaCZ les joue ; sert aux animations de soins et aux objets tenus en main.

Repères (les mêmes que modules/armes/outils/couteaux_coups.py) : tout se calcule dans le repère « vu », celui de
l'écran (x à droite, y en haut, z vers les yeux, 16 = 1 bloc). Un fichier Bedrock a l'axe x inversé : position
(-x, y, z), rotation (-tangage, -lacet, roulis), ordre Z * Y * X. TaCZ interpole les angles un par un.
"""
import bisect
import json
import math
import re
from pathlib import Path

import numpy as np

DEPOT = Path(__file__).resolve().parents[4]
MELEE = DEPOT / "modules/armes/src/client/resources/assets/heralisz_melee"
FACES = ("north", "south", "east", "west", "up", "down")


# ---------------------------------------------------------------------------------------------------------------------
# rotations


def rot_xyz(deg):
    """Matrice Rz * Ry * Rx (degrés, repère vu)."""
    x, y, z = [math.radians(v) for v in deg]
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


def rot_axe(axe, deg):
    a = np.asarray(axe, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * k + (1 - math.cos(t)) * (k @ k)


def vu(v):
    return np.array([-v[0], v[1], v[2]], float)


def rot_bedrock(r):
    return rot_xyz([-r[0], -r[1], r[2]])


def mat4(r=None, t=None):
    m = np.eye(4)
    if r is not None:
        m[:3, :3] = r
    if t is not None:
        m[:3, 3] = t
    return m


# ---------------------------------------------------------------------------------------------------------------------
# animations (relues comme TaCZ : CustomInterpolator, composante par composante, ligne droite ou catmullrom)


def _nombre(x):
    """Nombre d'une clé ; les rares textes (« 0- », expressions) comptent pour leur premier nombre, sinon 0."""
    if isinstance(x, str):
        m = re.match(r"\s*-?\d+(\.\d+)?", x)
        return float(m.group(0)) if m else 0.0
    return float(x)


def _vec(v):
    if isinstance(v, (int, float, str)):
        return [_nombre(v)] * 3
    return [_nombre(x) for x in v]


class Canal:
    """Un canal d'un os (rotation, position ou échelle)."""

    def __init__(self, brut):
        if not isinstance(brut, dict):
            brut = {"0.0": brut}
        cles = []
        for t, v in brut.items():
            mode = None
            pre = post = None
            if isinstance(v, dict):
                mode = v.get("lerp_mode")
                pre, post = v.get("pre"), v.get("post")
                if pre is None:
                    pre = post
                if post is None:
                    post = pre
            else:
                pre = post = v
            cles.append((float(t), np.array(_vec(pre)), np.array(_vec(post)), mode == "catmullrom"))
        cles.sort(key=lambda k: k[0])
        self.t = [c[0] for c in cles]
        self.pre = [c[1] for c in cles]
        self.post = [c[2] for c in cles]
        self.cat = [c[3] for c in cles]

    def en(self, t):
        n = len(self.t)
        if n == 1 or t <= self.t[0]:
            return self.post[0] if n == 1 else self.pre[0]
        if t >= self.t[-1]:
            return self.post[-1]
        i = bisect.bisect_right(self.t, t) - 1
        t0, t1 = self.t[i], self.t[i + 1]
        f = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
        a, b = self.post[i], self.pre[i + 1]
        if self.cat[i] or self.cat[i + 1]:
            a = self.pre[i]
            vm = self.post[i - 1] if i > 0 else self.post[0]
            vp = self.pre[i + 2] if i + 2 < n else self.pre[-1]
            f2, f3 = f * f, f * f * f
            return 0.5 * (2 * a + (-vm + b) * f + (2 * vm - 5 * a + 4 * b - vp) * f2 + (-vm + 3 * a - 3 * b + vp) * f3)
        return a * (1 - f) + b * f


class Clip:
    def __init__(self, nom, brut):
        self.nom = nom
        self.brut = brut
        self.os = {o: {c: Canal(v) for c, v in canaux.items() if c in ("rotation", "position", "scale")}
                   for o, canaux in (brut.get("bones") or {}).items()}
        fin = 0.0
        for canaux in self.os.values():
            for c in canaux.values():
                fin = max(fin, c.t[-1])
        # comme TaCZ : la durée jouée est la dernière clé (canaux ou sons), pas « animation_length »
        sons = [float(t) for t in (brut.get("sound_effects") or {})]
        self.duree = max([fin] + sons)
        self.annoncee = brut.get("animation_length")

    def pose(self, t):
        return {o: {c: k.en(t) for c, k in canaux.items()} for o, canaux in self.os.items()}

    def sons(self):
        out = []
        for t, s in (self.brut.get("sound_effects") or {}).items():
            out.append((float(t), s["effect"] if isinstance(s, dict) else s))
        return sorted(out)


def lire_animations(chemin):
    d = json.loads(Path(chemin).read_text(encoding="utf-8"))
    return {n: Clip(n, a) for n, a in d["animations"].items()}


# ---------------------------------------------------------------------------------------------------------------------
# modèle


class Modele:
    """Modèle Bedrock : os, transformations (comme TaCZ), quads de chaque os dans le repère vu."""

    def __init__(self, geo):
        if isinstance(geo, (str, Path)):
            geo = json.loads(Path(geo).read_text(encoding="utf-8"))
        self.brut = geo
        g = geo["minecraft:geometry"][0]
        self.desc = g["description"]
        self.tw, self.th = float(self.desc["texture_width"]), float(self.desc["texture_height"])
        self.ordre = [b["name"] for b in g["bones"]]
        self.os = {b["name"]: b for b in g["bones"]}
        self.enfants = {}
        for b in g["bones"]:
            self.enfants.setdefault(b.get("parent"), []).append(b["name"])
        self._pv = {n: vu(b.get("pivot", [0, 0, 0])) for n, b in self.os.items()}
        self._rg = {n: rot_bedrock(b.get("rotation") or [0, 0, 0]) for n, b in self.os.items()}

    def parent(self, nom):
        p = self.os[nom].get("parent")
        return p if p in self.os else None

    def descendants(self, nom):
        out = [nom]
        for e in self.enfants.get(nom, []):
            out += self.descendants(e)
        return out

    def locale(self, nom, pose):
        """Transformation locale 4x4 de l'os (repère vu) : décalage animé, pivot, rotation du modèle, rotation animée, échelle."""
        pv = self._pv[nom]
        a = pose.get(nom) if pose else None
        r = self._rg[nom]
        off = 0.0
        if a:
            if "rotation" in a:
                r = r @ rot_bedrock(a["rotation"])
            if "scale" in a:
                r = r @ np.diag(np.asarray(a["scale"], float))
            if "position" in a:
                off = vu(a["position"])
        m = np.eye(4)
        m[:3, :3] = r
        m[:3, 3] = pv - r @ pv + off
        return m

    def mondes(self, pose):
        """{os: matrice 4x4 vers le repère du modèle} pour toute la hiérarchie."""
        out = {}

        def suit(n, pm):
            m = pm @ self.locale(n, pose)
            out[n] = m
            for e in self.enfants.get(n, []):
                suit(e, m)
        for n in self.ordre:
            if self.parent(n) is None:
                suit(n, np.eye(4))
        return out

    def camera(self):
        """Matrice modèle -> yeux (os « idle_view », comme getPositioningNodeInverse)."""
        chemin = []
        n = "idle_view" if "idle_view" in self.os else None
        while n:
            chemin.append(n)
            n = self.parent(n)
        m = np.eye(4)
        for n in reversed(chemin):
            m = m @ self.locale(n, {})
        if chemin:
            m = m @ mat4(t=self._pv[chemin[0]])
        return np.linalg.inv(m)

    def quads(self, nom):
        """Faces dessinées de l'os (repère de l'os, vu) : [(4 points, normale, 4 uv, face, indice du cube)]."""
        out = []
        for ic, c in enumerate(self.os[nom].get("cubes", []) or []):
            o, s = np.array(c["origin"], float), np.array(c["size"], float)
            d = float(c.get("inflate", 0) or 0)
            lo = np.array([-(o[0] + s[0]) - d, o[1] - d, o[2] - d])
            hi = np.array([-o[0] + d, o[1] + s[1] + d, o[2] + s[2] + d])
            mc = np.eye(4)
            if c.get("rotation"):
                cp = vu(c.get("pivot", [0, 0, 0]))
                r = rot_bedrock(c["rotation"])
                mc[:3, :3] = r
                mc[:3, 3] = cp - r @ cp
            uv = c.get("uv", [0, 0])
            if not isinstance(uv, dict):
                uv = boite_uv(uv, s, bool(c.get("mirror", self.os[nom].get("mirror", False))))
            for f in FACES:
                if f not in uv:
                    continue
                coins, n = coins_face(f, lo, hi)
                q = (mc[:3, :3] @ coins.T).T + mc[:3, 3]
                u0, v0 = uv[f]["uv"]
                su, sv = uv[f].get("uv_size", [0, 0])
                t = np.array([[u0, v0], [u0 + su, v0], [u0 + su, v0 + sv], [u0, v0 + sv]], float) / (self.tw, self.th)
                out.append((q, mc[:3, :3] @ n, t, f, ic))
        return out


def coins_face(f, lo, hi):
    """Coins (haut gauche, haut droite, bas droite, bas gauche de la texture) et normale d'une face, repère vu (x = -x du fichier).
    Exactement TaCZ : BedrockCubePerFace pose les sommets, BedrockPolygon leur donne (u2, v1), (u1, v1), (u1, v2), (u2, v2), et
    FaceUVsItem.getFace échange les noms, dans le repère retourné du jeu : « west » du fichier est du côté des x les plus
    grands du fichier, « east » des plus petits (contrôlé sur les vraies classes du jeu, 24/12)."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    if f == "north":
        return np.array([[x1, y1, z0], [x0, y1, z0], [x0, y0, z0], [x1, y0, z0]]), np.array([0, 0, -1.0])
    if f == "south":
        return np.array([[x0, y1, z1], [x1, y1, z1], [x1, y0, z1], [x0, y0, z1]]), np.array([0, 0, 1.0])
    if f == "east":   # x le plus petit du fichier : +x vu
        return np.array([[x1, y1, z1], [x1, y1, z0], [x1, y0, z0], [x1, y0, z1]]), np.array([1.0, 0, 0])
    if f == "west":
        return np.array([[x0, y1, z0], [x0, y1, z1], [x0, y0, z1], [x0, y0, z0]]), np.array([-1.0, 0, 0])
    if f == "up":
        return np.array([[x1, y1, z1], [x0, y1, z1], [x0, y1, z0], [x1, y1, z0]]), np.array([0, 1.0, 0])
    return np.array([[x1, y0, z0], [x0, y0, z0], [x0, y0, z1], [x1, y0, z1]]), np.array([0, -1.0, 0])


def boite_uv(uv, s, miroir):
    """Dépliage « boîte » (coordonnées d'un seul coin) en coordonnées par face."""
    u, v = float(uv[0]), float(uv[1])
    w, h, d = math.floor(s[0]), math.floor(s[1]), math.floor(s[2])
    f = {"up": (u + d, v, w, d), "down": (u + d + w, v + d, w, -d), "east": (u, v + d, d, h), "north": (u + d, v + d, w, h),
         "west": (u + d + w, v + d, d, h), "south": (u + d + w + d, v + d, w, h)}
    if miroir:
        f["east"], f["west"] = f["west"], f["east"]
        f = {k: (a + c, b, -c, e) for k, (a, b, c, e) in f.items()}
    return {k: {"uv": [a, b], "uv_size": [c, e]} for k, (a, b, c, e) in f.items()}
