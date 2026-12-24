#!/usr/bin/env python3
"""
Objets à facettes libres (.geo des frappes, maillages « parties » des clans et du terminal) : chaque facette est un quadrilatère plan, photographié
bien en face, dans le rectangle qui l'entoure. Même atelier, mêmes matières que les pavés (cuire.py) ; coins : haut gauche, bas gauche, bas
droite, haut droite, vus du dehors.

    FILS=2 python facettes.py <objet> [--brouillon] [--pieces a,b*]
"""
import math
import sys

import numpy as np

from base import CUIT, fichier_photo


class Facette:
    def __init__(self, nom, pts, os_="corps", avec=(), sans=(), sans_os=(), devant=0.6, ciel=1.0, densite=1.0, lumineux=False, ajour=False, sol=True, gain=1.0, pareil=None, normales=None, projete=None,
                 cache=False, tolere=0.05, teinte=None):
        self.nom, self.p, self.teinte = nom, np.array(pts, float), teinte      # teinte : couleur corrigée au montage (sans recuire)
        self.os, self.avec, self.sans, self.sans_os, self.devant, self.ciel = os_, tuple(avec), tuple(sans), tuple(sans_os), devant, ciel
        self.fd, self.lumineux, self.ajour, self.sol, self.gain, self.pareil = densite, lumineux, ajour, sol, gain, pareil
        p = self.p
        n = np.cross(p[1] - p[0], p[2] - p[1])
        if np.linalg.norm(n) < 1e-9:
            n = np.cross(p[2] - p[1], p[3] - p[2])
        if tolere > 0.05:                                       # facette un peu gauche : photo sur son plan moyen
            vt = np.linalg.svd(p - p.mean(0))[2]
            n = vt[2] * np.sign(vt[2] @ n)
        self.n = n / np.linalg.norm(n)
        d = p[2] - p[1]
        if np.linalg.norm(d) < 1e-6:
            d = p[3] - p[0]
        d = d - (d @ self.n) * self.n
        self.d = d / np.linalg.norm(d)
        self.h = np.cross(self.n, self.d)
        c = p.mean(0)
        u, v = (p - c) @ self.d, (p - c) @ self.h
        self.l_, self.h_ = np.ptp(u), np.ptp(v)
        self.centre = c + self.d * (u.max() + u.min()) / 2 + self.h * (v.max() + v.min()) / 2
        self.coins = np.stack([(u - u.min()) / self.l_, (v.max() - v) / self.h_], 1)      # 0..1 dans la photo, origine en haut à gauche
        self.normales = normales
        self.projete, self.cache = projete, cache      # projete : image prise par projection sur cette facette-là ; cache : photo seulement, jamais dans le modèle
        if projete is None and abs(((p - c) @ self.n)).max() > tolere:
            raise SystemExit(f"{nom} : facette gauchie")


class ObjetF:
    def __init__(self, nom, cote, densite=None):
        self.nom, self.cote, self.densite = nom, cote, densite        # cote : (largeur, hauteur) de la texture
        self.facettes, self.groupes = [], {}
        self.reglage, self.scene = {}, {}
        self.os_ombre = {}                                            # groupe -> os (pour sans_os)

    def F(self, nom, pts, **k):
        if any(f.nom == nom for f in self.facettes):
            raise SystemExit(f"{self.nom} : deux facettes {nom}")
        k["os_"] = k.pop("os", "corps")
        f = Facette(nom, pts, **k)
        self.facettes.append(f)
        return f

    def D(self, nom, detail, os="corps", **k):
        self.groupes[nom] = (detail, dict(k, os=os))

    def pave(self, nom, a, b, faces="north south east west up down", par_face=None, **k):
        """Les faces d'un pavé droit."""
        (x0, y0, z0), (x1, y1, z1) = a, b
        P = {"north": [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)], "south": [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)],
             "west": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], "east": [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)],
             "up": [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], "down": [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)]}
        for f in faces.split():
            q = dict(k)
            q.update((par_face or {}).get(f, {}))
            self.F(f"{nom}_{f}", P[f], **q)

    def prisme(self, nom, axe, c, r, e0, e1, n=8, bouts="", tour=0.5, **k):
        """Cylindre à n pans, normales douces."""
        def pt(t, e, q=1.0):
            u, v = c[0] + q * r * math.cos(t), c[1] + q * r * math.sin(t)
            return {"x": (e, u, v), "y": (u, e, v), "z": (u, v, e)}[axe]
        def nv(t):
            u, v = math.cos(t), math.sin(t)
            return {"x": (0, u, v), "y": (u, 0, v), "z": (u, v, 0)}[axe]
        for i in range(n):
            a, b = 2 * math.pi * (i - tour) / n, 2 * math.pi * (i + 1 - tour) / n
            pts = [pt(a, e1), pt(a, e0), pt(b, e0), pt(b, e1)]
            ns = [nv(a), nv(a), nv(b), nv(b)]
            m = np.mean(ns, 0)
            p = np.array(pts)
            if np.cross(p[1] - p[0], p[2] - p[1]) @ m < 0:
                pts, ns = [pts[3], pts[2], pts[1], pts[0]], [ns[3], ns[2], ns[1], ns[0]]
            self.F(f"{nom}_{i}", pts, normales=ns, **k)
        for bout in bouts.split():                                    # bout plein, en quadrilatères
            e = e1 if bout == "haut" else e0
            s = 1 if bout == "haut" else -1
            vs = [pt(2 * math.pi * (i - tour) / n, e) for i in range(n)]
            axn = np.array({"x": (s, 0, 0), "y": (0, s, 0), "z": (0, 0, s)}[axe], float)
            for j in range((n - 2) // 2):
                q = [vs[j], vs[j + 1], vs[n - 2 - j], vs[n - 1 - j]]
                p = np.array(q)
                if np.cross(p[1] - p[0], p[2] - p[1]) @ axn < 0:
                    q = q[::-1]
                self.F(f"{nom}_{bout}{j}", q, **k)


def cuire(ob, brouillon=False, pieces=None, manquants=False):
    import fnmatch
    import time

    import atelier3d
    import bpy
    from mathutils import Matrix, Vector
    t0 = time.time()
    A = atelier3d.Scene(echantillons=5 if brouillon else 12, **ob.scene)
    s = A.s
    cy = s.cycles
    cy.use_denoising, cy.denoiser, cy.denoising_input_passes, cy.denoising_prefilter = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL", "ACCURATE"
    for nom, (detail, k) in ob.groupes.items():
        A.piece(nom, k.get("os", "corps"))
        detail(A)
    (CUIT / ob.nom).mkdir(parents=True, exist_ok=True)
    if getattr(ob, "apres_scene", None):
        ob.apres_scene(A)
    motifs = pieces.split(",") if pieces else ["*"]
    fs = [f for f in ob.facettes if not f.pareil and not f.projete and any(fnmatch.fnmatch(f.nom, m) for m in motifs)]
    if manquants:
        fs = [f for f in fs if not (CUIT / ob.nom / f"{f.nom}.png").exists()]
    D = ob.densite or densite_auto(ob)                              # photo 2,5 fois plus fine que l'image finale
    print(f"[cuire] {ob.nom} : {len(ob.facettes)} facettes, {len(fs)} photos, {sum(len(v) for v in A.pieces.values())} objets, scène {time.time() - t0:.1f} s", flush=True)
    for k, f in enumerate(fs):
        PX = max(12, min(44, 2.5 * D * f.fd))
        d, h, n = Vector(f.d), Vector(f.h), Vector(f.n)
        c = Vector(f.centre)
        cam = A.cam
        cam.matrix_world = Matrix.Translation(c + n * 60) @ Matrix((d, h, n)).transposed().to_4x4()
        cam.data.ortho_scale = max(f.l_, f.h_)
        cam.data.clip_start, cam.data.clip_end = 60 - f.devant, 140
        r = s.render
        r.resolution_x, r.resolution_y = max(4, round(f.l_ * PX)), max(4, round(f.h_ * PX))
        r.resolution_percentage = 100
        v = A.sens
        # lumière d'en haut à gauche de la face ; pour les faces couchées, « en haut » est le haut de la photo
        vers = d * v[0] + h * v[1] + n * v[2]
        A.soleil.rotation_euler = (-vers).to_track_quat("-Z", "Y").to_euler()
        A.haut.inputs[1].default_value = tuple(h * 0.92 + n * 0.39)
        A.fond.inputs[1].default_value = A.ciel * f.ciel
        A.sol.hide_render = not f.sol
        for q, objs in A.pieces.items():
            cache = A.os[q] in f.sans_os or q in f.sans
            vu = q in f.avec
            for o in objs:
                if o.hide_render != cache:
                    o.hide_render = cache
                if o.visible_camera != vu:
                    o.visible_camera = vu
        r.filepath = str(CUIT / ob.nom / f"{f.nom}.png")
        bpy.ops.render.render(write_still=True)
        if k % 25 == 24:
            print(f"[cuire] {k + 1}/{len(fs)} ({time.time() - t0:.0f} s)", flush=True)
    print(f"[cuire] {ob.nom} : {len(fs)} photos en {time.time() - t0:.0f} s", flush=True)


def densite_auto(ob, bord=1):
    """Densité la plus forte qui tient dans la planche (la même que MonteF)."""
    W, H = ob.cote
    fs = [f for f in ob.facettes if not f.pareil and not f.projete]
    D = 24.0
    while _ranger([(max(2, int(round(f.l_ * D * f.fd))), max(2, int(round(f.h_ * D * f.fd)))) for f in fs], W, H, bord) is None:
        D -= 0.125
    return D


class MonteF:
    """Texture et facettes montées."""

    def __init__(self, ob, bord=1):
        from PIL import Image
        import monter as mt
        self.ob = ob
        W, H = ob.cote
        fs = [f for f in ob.facettes if not f.pareil and not f.projete]

        def pts(f, D):
            return max(2, int(round(f.l_ * D * f.fd))), max(2, int(round(f.h_ * D * f.fd)))
        D = ob.densite
        if D is None:
            D = 24.0
            while _ranger([pts(f, D) for f in fs], W, H, bord) is None:
                D -= 0.125
        self.D = D
        t = [pts(f, D) for f in fs]
        places = _ranger(t, W, H, bord)
        if places is None:
            raise SystemExit(f"{ob.nom} : texture trop petite pour la densité {D}")
        tex = np.ones((H, W, 4))
        faces = []
        for f, (w, h) in zip(fs, t):
            fic = CUIT / ob.nom / f"{f.nom}.png"
            peint = getattr(ob, "peindre_facette", None)
            r = peint(f, w, h) if peint else None
            if r is not None:
                faces.append(np.dstack(r))
                continue
            if not fic.exists():
                faces.append(np.dstack([np.full((h, w, 3), (0.8, 0.0, 0.8)), np.ones((h, w))]))
                continue
            rgb, al = mt.reduire(Image.open(fic), w, h)
            rgb = mt.boucher(rgb, al > 0.5)
            if min(w, h) >= 3:
                rgb = mt.accentuer(rgb, ob.reglage.get("accent", 0.5))
            rgb = mt.retoucher(rgb, ob.reglage, f.gain)
            if f.teinte:
                rgb = np.clip(rgb * np.array(f.teinte), 0, 1)
            sol_ = ob.reglage.get("plancher")
            if sol_:                                                  # dessous des fils et des tubes : jamais noirs (part du ton médian)
                lum = rgb @ [0.299, 0.587, 0.114]
                v = al > 0.5
                if v.any():
                    ton = np.median(rgb[v], 0)
                    bas = (ton @ [0.299, 0.587, 0.114]) * sol_
                    rgb = np.clip(rgb + np.maximum(0, bas - lum)[..., None] * ton / max(ton @ [0.299, 0.587, 0.114], 1e-3), 0, 1)
            faces.append(np.dstack([rgb, (al > 0.5).astype(float) if f.ajour else np.ones((h, w))]))
        tex[..., :3] = np.concatenate([a[..., :3].reshape(-1, 3) for a in faces]).mean(0)
        self.uv = {}
        for f, a, (px, py), (w, h) in zip(fs, faces, places, t):
            q = np.pad(a, ((bord, bord), (bord, bord), (0, 0)), mode="edge")
            tex[py - bord:py - bord + q.shape[0], px - bord:px - bord + q.shape[1]] = q
            self.uv[f.nom] = np.array([(px, py)]) + f.coins * (w, h)
        for f in ob.facettes:
            if f.pareil:
                g = next(q for q in fs if q.nom == f.pareil)
                k = fs.index(g)
                self.uv[f.nom] = np.array([places[k]]) + f.coins * t[k]
            if f.projete:
                g = next(q for q in fs if q.nom == f.projete)
                k = fs.index(g)
                r = (f.p - g.centre)
                q = np.stack([(r @ g.d) / g.l_ + 0.5, 0.5 - (r @ g.h) / g.h_], 1)
                self.uv[f.nom] = np.array([places[k]]) + np.clip(q, 0, 1) * t[k]
        self.tex = tex
        self.image = Image.fromarray((np.clip(tex, 0, 1) * 255).round().astype(np.uint8), "RGBA")
        self.remplissage = sum((w + 2 * bord) * (h + 2 * bord) for w, h in t) / W / H


def _ranger(tailles, W, H, bord):
    ordre = sorted(range(len(tailles)), key=lambda i: (-tailles[i][1], -tailles[i][0]))
    x = y = rangee = 0
    places, libres = [None] * len(tailles), []
    for i in ordre:
        w, h = tailles[i][0] + 2 * bord, tailles[i][1] + 2 * bord
        pose = None
        libres.sort(key=lambda r: r[2] * r[3])
        for k, (lx, ly, lw, lh) in enumerate(libres):
            if w <= lw and h <= lh:
                pose = (lx, ly)
                libres.pop(k)
                if (lw - w) * lh > lw * (lh - h):
                    libres += [(lx + w, ly, lw - w, lh), (lx, ly + h, w, lh - h)]
                else:
                    libres += [(lx, ly + h, lw, lh - h), (lx + w, ly, lw - w, h)]
                libres = [r for r in libres if r[2] > 3 and r[3] > 3]
                break
        if pose is None:
            if x + w > W:
                libres.append((x, y, W - x, rangee))
                x, y, rangee = 0, y + rangee, 0
            if y + h > H or w > W:
                return None
            pose = (x, y)
            x += w
            rangee = max(rangee, h)
            if rangee > h:
                libres.append((pose[0], pose[1] + h, w, rangee - h))
        places[i] = (pose[0] + bord, pose[1] + bord)
    return places


if __name__ == "__main__":
    import argparse

    import catalogue
    ap = argparse.ArgumentParser()
    ap.add_argument("objet")
    ap.add_argument("--brouillon", action="store_true")
    ap.add_argument("--pieces")
    ap.add_argument("--manquants", action="store_true")
    a = ap.parse_args()
    cuire(catalogue.faire(a.objet), a.brouillon, a.pieces, a.manquants)
