#!/usr/bin/env python3
"""Fabrique d'une lame en modèle Bedrock : pavés posés dans le repère de la lame, rangement de la texture (chaque face a son
morceau, 3 points au moins de côté : les skins s'y dessinent sans coupure), contrôle des faces confondues, points de texture
avec leur place en 3D pour les peindre.

Repère de la lame : s vers la pointe, h vers le dos, e = épaisseur (x du fichier). Le fichier : x = e, y = y0 - s, z = z0 + h
(comme le Bourreau : pointe vers -y, dos vers +z), pour que la main, le sol et le cadre d'objet gardent les réglages communs.
"""
import json
import math

import numpy as np

import moteur as M

B = np.array([[0, 0, -1.0], [-1.0, 0, 0], [0, 1.0, 0]])   # lame (s, h, e) -> vu (X, Y, Z)


def euler_zyx(r):
    """Angles (degrés) tels que Rz * Ry * Rx = r."""
    b = math.asin(max(-1.0, min(1.0, -r[2, 0])))
    if abs(math.cos(b)) > 1e-6:
        a, c = math.atan2(r[2, 1], r[2, 2]), math.atan2(r[1, 0], r[0, 0])
    else:
        a, c = math.atan2(-r[1, 2], r[1, 1]), 0.0
    return [math.degrees(v) for v in (a, b, c)]


class Fabrique:
    def __init__(self, nom, origine=(0.0, 0.0), px=16, texture=512):
        """origine : (y0, z0) du point s = 0, h = 0 dans le fichier."""
        self.nom, self.px, self.cote = nom, px, texture
        self.y0, self.z0 = origine
        self.os = {}        # nom -> {parent, pivot, rotation, cubes: [...]}
        self.ordre = []
        self.faces = []     # (cube, nom de face, zone, densité)

    def fichier(self, p):
        """Point (s, h, e) -> coordonnées du fichier."""
        return np.array([p[2], self.y0 - p[0], self.z0 + p[1]], float)

    def ajoute_os(self, nom, parent=None, pivot=(0, 0, 0), rotation=None):
        self.os[nom] = {"name": nom, "parent": parent, "pivot": [float(v) for v in pivot], "rotation": rotation, "cubes": []}
        self.ordre.append(nom)

    def boite(self, os_, c, axes, dims, faces, dens=1.0, masque=None):
        """Pavé de centre c (s, h, e), d'axes (e1, e2, e3) unitaires et de côtés dims (l1, l2, l3).
        faces : {(+/-1, +/-2, +/-3): zone} ; seules ces faces sont dessinées. masque : fonction (points (…, 3)) -> vrai là où
        la face est pleine (ailleurs la texture est transparente : le jeu ne dessine rien)."""
        a = np.array(axes, float)
        a = a / np.linalg.norm(a, axis=1, keepdims=True)
        signe = 1.0
        if np.linalg.det(a) < 0:      # repère direct : on retourne e1 (un pavé est symétrique)
            a = a.copy()
            a[0] *= -1
            signe = -1.0
        # e1 -> s, e2 -> h, e3 -> e dans la pose droite
        r = B @ a.T @ B.T
        t = np.array([dims[2], dims[0], dims[1]], float)     # x, y, z du fichier
        cf = self.fichier(c)
        cube = {"origin": cf - t / 2, "size": t, "pivot": cf, "r": r, "uv": {}, "zone": {}, "masque": masque, "os": os_}
        e = euler_zyx(r)
        cube["rotation"] = [-e[0], -e[1], e[2]]
        # face du fichier d'après sa normale au repos : e1 = -y (pointe), e2 = +z, e3 = +x ; le côté des +x s'appelle « west »
        # dans le fichier (le jeu échange est et ouest : FaceUVsItem.getFace)
        noms = {(1, 1): "down", (1, -1): "up", (2, 1): "south", (2, -1): "north", (3, 1): "west", (3, -1): "east"}
        for f, zone in faces.items():
            k, s = abs(f), (1 if f > 0 else -1)
            if k == 1:
                s = int(s * signe)
            n = noms[(k, s)]
            d = dens
            if isinstance(zone, tuple):
                zone, d = zone
            cube["zone"][n] = zone
            self.faces.append((cube, n, zone, d))
        self.os[os_]["cubes"].append(cube)
        return cube

    # --- moins de pavés

    def reunir(self, cachees=None, tol=0.012):
        """Réunit en un seul les pavés d'un même os dont les faces peuvent appartenir au même pavé (les deux côtés de la lame,
        deux pans opposés du manche…) : l'image ne change pas, et TaCZ, qui envoie six faces par pavé même quand une seule est
        dessinée, en envoie d'autant moins.
        cachees : {zone: {axe: allongement permis}} ; axe « s », « h », « e » ou « * » : là où une face peut s'allonger dans la
        matière sans se voir (paroi de gorge ou tour de rivet qui traverse la lame ou le manche) ; « dens » : finesse de sa
        texture une fois allongée (couleur unie : elle n'a pas besoin de points)."""
        cachees = cachees or {}
        axe = {"west": (0, -1), "east": (0, 1), "up": (1, 1), "down": (1, -1), "south": (2, 1), "north": (2, -1)}
        nom = {v: k for k, v in axe.items()}
        lame = {"e": 0, "s": 1, "h": 2}
        infos = {id(c): [] for o in self.os.values() for c in o["cubes"]}
        for cube, f, zone, d in self.faces:
            m = (cube.get("masque_faces") or {}).get(f) or cube.get("masque")
            t = np.asarray(cube["size"], float) / 2
            infos[id(cube)].append((*axe[f], zone, d, m, np.stack([-t, t], 1)))

        def lot(cube):
            t = np.asarray(cube["size"], float) / 2
            return {"r": cube["r"], "c": M.vu(cube["pivot"]), "faces": infos[id(cube)], "b": np.stack([-t, t], 1)}

        def permis(zone, r, j):
            """Allongement permis d'une face de cette zone le long de l'axe j du pavé."""
            for n, v in cachees.get(zone, {}).items():
                if n == "*" or n != "dens" and abs(r[lame[n], j]) > 0.9999:
                    return v
            return 0.0

        def ensemble(g, q):
            """Le pavé g qui porte aussi les faces du pavé q, ou None."""
            m = g["r"].T @ q["r"]
            if np.abs(m).max(0).min() < 1 - 1.5e-5:
                return None
            m = np.round(m)
            dc = g["r"].T @ (q["c"] - g["c"])
            vers = [int(np.nonzero(m[:, k])[0][0]) for k in range(3)]

            def porte(b):
                n = np.empty((3, 2))
                for k in range(3):
                    n[vers[k]] = np.sort(dc[vers[k]] + m[vers[k], k] * b[k])
                return n
            autres = [(vers[k], int(s * m[vers[k], k]), z, d, msk, porte(b)) for k, s, z, d, msk, b in q["faces"]]
            tout = list(g["faces"]) + autres
            # bornes imposées : le plan de chaque face, et ses bords là où elle ne peut pas s'allonger
            n = np.full((3, 2), np.nan)
            for k, s, z, _, _, b in tout:
                i = (s + 1) // 2
                fixes = [(k, i, b[k, i])] + [(j, u, b[j, u]) for j in range(3) if j != k and not permis(z, g["r"], j) for u in (0, 1)]
                for j, u, v in fixes:
                    if np.isnan(n[j, u]):
                        n[j, u] = v
                    elif abs(n[j, u] - v) > tol:
                        return None
            for u, f in ((0, min), (1, max)):
                for j in range(3):
                    if np.isnan(n[j, u]):
                        voulu = [b[j, u] for k, _, z, _, _, b in tout if k != j]
                        n[j, u] = f(voulu) if voulu else f(b[j, u] for *_, b in tout)
            if np.any(n[:, 1] - n[:, 0] < 1e-3):
                return None                                           # faces tournées l'une vers l'autre
            for k, s, z, _, _, b in tout:
                for j in range(3):
                    if j != k:
                        long_ = max(b[j, 0] - n[j, 0], n[j, 1] - b[j, 1])
                        if long_ > max(tol, permis(z, g["r"], j)) or n[j, 0] - b[j, 0] > tol or b[j, 1] - n[j, 1] > tol:
                            return None
            faces = []
            for x in tout:
                pareil = [y for y in faces if y[:2] == x[:2]]
                if not pareil:
                    faces.append(x)
                elif x[2] not in cachees or pareil[0][2] != x[2]:
                    return None                                       # deux faces visibles du même côté
            return {"r": g["r"], "c": g["c"], "faces": faces, "b": n}

        self.faces = []
        for o in self.os.values():
            G = [lot(c) for c in o["cubes"]]
            for proche in (0.6, 99.0):                                # les voisins d'abord
                fini = []
                for q in G:
                    cq = q["c"] + q["r"] @ q["b"].mean(1)
                    essais = sorted((float(np.linalg.norm(g["c"] + g["r"] @ g["b"].mean(1) - cq)), i) for i, g in enumerate(fini))
                    for d, i in essais:
                        e = ensemble(fini[i], q) if d <= proche else None
                        if e is not None:
                            fini[i] = e
                            break
                    else:
                        fini.append(q)
                G = fini
            o["cubes"] = []
            for g in G:
                t = g["b"][:, 1] - g["b"][:, 0]
                cf = M.vu(g["c"] + g["r"] @ g["b"].mean(1))
                e = euler_zyx(g["r"])
                cube = {"origin": cf - t / 2, "size": t, "pivot": cf, "r": g["r"], "uv": {}, "zone": {}, "masque": None, "masque_faces": {}, "os": o["name"],
                        "rotation": [-e[0], -e[1], e[2]]}
                for k, s, zone, d, m, b in g["faces"]:
                    f = nom[(k, s)]
                    if "dens" in cachees.get(zone, {}) and any(np.abs(b[j] - g["b"][j]).max() > 0.1 for j in range(3) if j != k):
                        d = cachees[zone]["dens"]
                    cube["zone"][f] = zone
                    if m is not None:
                        cube["masque_faces"][f] = m
                    self.faces.append((cube, f, zone, d))
                o["cubes"].append(cube)

    # --- rangement de la texture

    @staticmethod
    def dims(face, size):
        x, y, z = size
        return {"north": (x, y), "south": (x, y), "east": (z, y), "west": (z, y), "up": (x, z), "down": (x, z)}[face]

    def ranger(self, marge=1, mini=3, reserve=0):
        """Étagères : chaque face a son morceau (points entiers), au moins « mini » points de côté, « marge » points autour."""
        lots = []
        for cube, f, zone, d in self.faces:
            a, b = self.dims(f, cube["size"])
            w = max(mini, int(round(a * self.px * d)))
            h = max(mini, int(round(b * self.px * d)))
            lots.append((h, w, cube, f))
        lots.sort(key=lambda t: (-t[0], -t[1]))
        x = y = ligne = 0
        U = self.cote
        self.plein = 0
        for h, w, cube, f in lots:
            if x + w + 2 * marge > U:
                y += ligne
                x = ligne = 0
            if y + h + 2 * marge > U - reserve:
                raise SystemExit("texture trop petite (%d faces)" % len(lots))
            cube["uv"][f] = (x + marge, y + marge, w, h)
            x += w + 2 * marge
            ligne = max(ligne, h + 2 * marge)
            self.plein += (w + 2 * marge) * (h + 2 * marge)
        self.bas = y + ligne
        return self.bas

    # --- écriture

    def json_geo(self, identifiant, tete=None, queue=None, bornes=(24, 10, (0, 1, 0))):
        """tete, queue : os du fichier (dictionnaires bruts) mis avant et après ceux de la lame."""
        def net(v, n=5):
            return [round(float(x), n) + 0.0 for x in v]
        os_ = list(tete or [])
        for n in self.ordre:
            b = self.os[n]
            o = {"name": n}
            if b["parent"]:
                o["parent"] = b["parent"]
            o["pivot"] = net(b["pivot"])
            if b["rotation"]:
                o["rotation"] = net(b["rotation"])
            if b["cubes"]:
                o["cubes"] = []
                for c in b["cubes"]:
                    k = {"origin": net(c["origin"]), "size": net(c["size"])}
                    if max(abs(v) for v in c["rotation"]) > 1e-4:
                        k["pivot"] = net(c["pivot"])
                        k["rotation"] = net(c["rotation"], 4)
                    k["uv"] = {f: {"uv": [u, v], "uv_size": [w, h]} for f, (u, v, w, h) in c["uv"].items()}
                    o["cubes"].append(k)
            os_.append(o)
        os_ += list(queue or [])
        return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {
            "identifier": "geometry." + identifiant, "texture_width": self.cote, "texture_height": self.cote,
            "visible_bounds_width": bornes[0], "visible_bounds_height": bornes[1], "visible_bounds_offset": list(bornes[2])},
            "bones": os_}]}

    # --- points de texture en 3D

    def points(self):
        """Pour chaque face : (u, v, w, h, zone, P (h, w, 3) dans le repère de la lame, normale, t1, t2)."""
        out = []
        for cube, f, zone, d in self.faces:
            u, v, w, h = cube["uv"][f]
            s = cube["size"]
            o = cube["origin"]
            lo = np.array([-(o[0] + s[0]), o[1], o[2]])
            hi = np.array([-o[0], o[1] + s[1], o[2] + s[2]])
            coins, n = M.coins_face(f, lo, hi)
            pv = M.vu(cube["pivot"])
            coins = (cube["r"] @ (coins - pv).T).T + pv
            n = cube["r"] @ n
            a = (np.arange(w) + 0.5) / w
            b = (np.arange(h) + 0.5) / h
            haut = coins[0] + (coins[1] - coins[0]) * a[:, None]
            bas = coins[3] + (coins[2] - coins[3]) * a[:, None]
            p = haut[None] * (1 - b[:, None, None]) + bas[None] * b[:, None, None]
            # vu -> lame
            q = np.empty_like(p)
            q[..., 0] = self.y0 - p[..., 1]
            q[..., 1] = p[..., 2] - self.z0
            q[..., 2] = -p[..., 0]
            nl = B.T @ n
            out.append((u, v, w, h, zone, q, nl, p, n, cube))
        return out

    # --- contrôles

    def confondues(self, tol=0.004, aire=0.004):
        """Faces dans le même plan (à tol près), même côté, qui se recouvrent : elles clignoteraient en jeu."""
        L = []
        for u, v, w, h, zone, q, nl, p, n, cube in self.points():
            s = cube["size"]
            coins = self._coins(cube, q)
            L.append((nl, coins, zone))
        mal = []
        N = np.array([l[0] for l in L])
        C = np.array([l[1].mean(0) for l in L])
        R = np.array([np.linalg.norm(l[1] - l[1].mean(0), axis=1).max() for l in L])
        for i in range(len(L)):
            d = np.abs((C - C[i]) @ N[i])
            pres = (N @ N[i] > 0.99995) & (d < tol) & (np.linalg.norm(C - C[i], axis=1) < R + R[i])
            for j in np.nonzero(pres)[0]:
                if j <= i:
                    continue
                a = recouvrement(L[i][1], L[j][1], N[i])
                if a > aire:
                    mal.append((L[i][2], L[j][2], round(float(a), 4), C[i].round(2).tolist()))
        return mal

    @staticmethod
    def _coins(cube, q):
        h, w = q.shape[:2]
        # extrapole les coins depuis les centres des points
        du = (q[0, -1] - q[0, 0]) / max(1, w - 1) if w > 1 else 0
        dv = (q[-1, 0] - q[0, 0]) / max(1, h - 1) if h > 1 else 0
        o = q[0, 0] - 0.5 * du - 0.5 * dv
        return np.array([o, o + du * w, o + du * w + dv * h, o + dv * h])


def recouvrement(a, b, n):
    """Aire commune de deux rectangles coplanaires (découpe de Sutherland-Hodgman)."""
    u = a[1] - a[0]
    u = u / max(np.linalg.norm(u), 1e-9)
    v = np.cross(n, u)
    A = np.stack([(a - a[0]) @ u, (a - a[0]) @ v], 1)
    P = np.stack([(b - a[0]) @ u, (b - a[0]) @ v], 1)
    if aire2(A) < 0:
        A = A[::-1]
    for i in range(4):
        p0, p1 = A[i], A[(i + 1) % 4]
        nn = np.array([-(p1 - p0)[1], (p1 - p0)[0]])
        d = (P - p0) @ nn
        out = []
        for k in range(len(P)):
            k2 = (k + 1) % len(P)
            if d[k] >= 0:
                out.append(P[k])
            if d[k] * d[k2] < 0:
                out.append(P[k] + (P[k2] - P[k]) * d[k] / (d[k] - d[k2]))
        if len(out) < 3:
            return 0.0
        P = np.array(out)
    return abs(aire2(P))


def aire2(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
