"""
Tenues (24/12) : volumes francs à arêtes biseautées, cuits en une passe (Blender, « du détaillé vers le simple »), puis posés sur un personnage.
Une tenue = quatre parties (tete, torse, bras droit, jambe droite), décrites en points de personnage (32 de haut, devant = -z, droite du personnage = +x).
Le côté gauche reprend la même image en miroir. Une pièce = une pile d'anneaux à coins coupés (« anneaux ») : le même tracé sert au volume du jeu et au modèle détaillé.
"""
import math
import sys

import numpy as np

from facettes import Facette, _ranger

OFF = {"tete": 0.0, "torse": 40.0, "bras": 80.0, "jambe": 120.0, "bras_g": 160.0, "jambe_g": 200.0, "bras_d": 240.0, "jambe_d": 280.0}          # _g : pièces du seul côté gauche, cuites à part


class Tenue:
    def __init__(self, nom, cote=512):
        self.nom, self.cote = nom, cote
        self.faces = []                      # (partie, côté, points (n, 3), clé d'image, lumineux)
        self.uniques = {}                    # clé -> Facette (points décalés dans la scène de cuisson)
        self.details = []                    # (partie, fonction(A, dx))
        self.densites = {}
        self.images = {}                     # clé -> image collée (visage)

    # ------------------------------------------------------------------------------------------------- pièces
    def anneaux(self, nom, partie, rs, mat, axe="y", bouts="01", cote="2", biseau=0.10, detail=None, densite=1.0, sans=(), lum=False, seg=2, bosse=None, plis=None, visible=True):
        """rs : [(place sur l'axe, u0, u1, v0, v1, coin)...] ; (u, v) = (x, z) pour l'axe y, (x, y) pour z, (z, y) pour x. bouts : « 0 » fermé au début, « 1 » à la fin.
        cote : « 2 » (tête, torse : une fois ; bras, jambe : deux côtés), « m » : pièce du torse ou de la tête posée aussi en miroir, « d » ou « g » : un seul côté."""
        def P(a, u, v):
            return {"y": (u, a, v), "z": (u, v, a), "x": (a, v, u)}[axe]
        R = []
        for a, u0, u1, v0, v1, c in rs:
            c = min(c, (u1 - u0) / 2 - 1e-3, (v1 - v0) / 2 - 1e-3)
            if c <= 0:
                c = 0.0005
            R.append([P(a, *q) for q in ((u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0 + c, v1), (u0, v1 - c), (u0, v0 + c))])
        centre = np.mean([p for r in R for p in r], 0)
        F, n = {}, 8
        plats = [r[5] <= 0.001 for r in rs]
        for k in range(len(R) - 1):
            for i in range(n):
                j = (i + 1) % n
                if i % 2 == 1 and plats[k] and plats[k + 1]:
                    continue                                                       # pas de coin coupé : la petite facette n'existe pas
                F[f"{k}_{i}"] = [R[k + 1][i], R[k][i], R[k][j], R[k + 1][j]]          # haut gauche, bas gauche, bas droite, haut droite
        for b, r, pl in (("0", R[0], plats[0]), ("1", R[-1], plats[-1])):
            if b in bouts:
                if pl:
                    F[f"b{b}_0"] = [r[5], r[0], r[1], r[4]]
                else:
                    F[f"b{b}_0"], F[f"b{b}_1"], F[f"b{b}_2"] = [r[7], r[0], r[1], r[2]], [r[6], r[7], r[2], r[3]], [r[5], r[6], r[3], r[4]]
        for k, q in F.items():
            if any(k.startswith(s) or k == s for s in sans):
                continue
            q = np.array(q, float)
            m = np.cross(q[1] - q[0], q[2] - q[1])
            if np.linalg.norm(m) < 1e-9:
                m = np.cross(q[2] - q[1], q[3] - q[2])
            if m @ (q.mean(0) - centre) < 0:
                q = q[::-1]
            self.face(f"{nom}_{k}", partie, q, cote, densite, lum)
        if visible:
            pts = [p for r in R for p in r]
            fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(R) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]

            def souple(A, dx):
                from plis import grille, plisser
                P_, F_ = grille([[(x + dx, y, z) for x, y, z in r] for r in R], biseau)
                q = A.forme(P_, F_, mat(A), "x", lisse=True)
                plisser(q, **dict(plis, niveaux=0))

            def solide(A, dx, pts=pts, fs=fs):
                if plis:
                    return souple(A, dx)
                q = A.forme([(x + dx, y, z) for x, y, z in pts], fs, mat(A), "x", biseau=biseau)
                for md in q.modifiers:
                    if md.type == "BEVEL":
                        md.segments = seg
                if bosse:
                    A.bosses(q, bosse, niveaux=4)

            self.details.append((self._cuisson(partie, cote), solide))
        if detail:
            self.details.append((self._cuisson(partie, cote), detail))

    def nappe(self, nom, partie, R, bouts="", cote="2", densite=1.0, sans=()):
        """Volume du jeu à partir d'anneaux de n points (n pair), sans détail."""
        n = len(R[0])
        R = [[np.array(p, float) for p in r] for r in R]
        centre = np.mean([p for r in R for p in r], 0)
        F = {}
        for k in range(len(R) - 1):
            for i in range(n):
                j = (i + 1) % n
                F[f"{k}_{i}"] = [R[k + 1][i], R[k][i], R[k][j], R[k + 1][j]]
        for b, r in (("0", R[0]), ("1", R[-1])):
            if b in bouts:
                for j in range((n - 2) // 2):
                    F[f"b{b}_{j}"] = [r[n - 1 - j], r[j], r[j + 1], r[n - 2 - j]]
        for k, q in F.items():
            if k in sans:
                continue
            q = np.array(q, float)
            m = np.cross(q[2] - q[0], q[3] - q[1])
            if m @ (q.mean(0) - centre) < 0:
                q = q[::-1]
            self.face(f"{nom}_{k}", partie, q, cote, densite)

    def coque(self, nom, partie, f, ts, n, mat, plis=None, bouts="1", cote="2", densite=1.0, fin=(44, 132)):
        """Coque arrondie : f(t, a) -> point (t 0 en bas, 1 au sommet ; a 0 devant, 90 à droite du personnage). Volume du jeu à n pans, modèle détaillé lisse."""
        self.nappe(nom, partie, [[f(t, 2 * math.pi * i / n) for i in range(n)] for t in ts], bouts=bouts, cote=cote, densite=densite)
        nt, na = fin

        def solide(A, dx):
            P = [f(k / (nt - 1), 2 * math.pi * i / na) for k in range(nt) for i in range(na)]
            Q = [(k * na + i, k * na + (i + 1) % na, (k + 1) * na + (i + 1) % na, (k + 1) * na + i) for k in range(nt - 1) for i in range(na)]
            q = A.forme([(x + dx, y, z) for x, y, z in P], Q, mat(A), "x", lisse=True)
            if plis:
                from plis import plisser
                plisser(q, **dict(plis, niveaux=0))
        self.details.append((self._cuisson(partie, cote), solide))

    def bloc(self, nom, partie, a, b, mat, **k):
        """Pavé simple (arêtes adoucies seulement dans l'image)."""
        self.anneaux(nom, partie, [(a[1], a[0], b[0], a[2], b[2], 0), (b[1], a[0], b[0], a[2], b[2], 0)], mat, **k)

    def plaque(self, nom, partie, axe, a, b, u0, u1, v0, v1, coin, rebord, mat, **k):
        """Plaque biseautée : du plan a (contre le corps) au plan b (dehors), rebord coupé à 45 degrés."""
        s = 1 if b > a else -1
        self.anneaux(nom, partie, [(a, u0, u1, v0, v1, coin), (b - s * rebord, u0, u1, v0, v1, coin), (b, u0 + rebord, u1 - rebord, v0 + rebord, v1 - rebord, max(0.05, coin - 0.3 * rebord) if coin else 0)], mat, axe=axe, bouts="1", **k)

    def face(self, cle, partie, pts, cote="2", densite=1.0, lum=False):
        q = np.array(pts, float)
        if self._triangle(q):
            q = self._range_tri(q)
        self.uniques[cle] = Facette(cle, q + (OFF[self._cuisson(partie, cote)], 0, 0), tolere=0.6, densite=densite)
        self.densites[cle] = densite
        self.faces.append((partie, cote, q, cle, lum))

    @staticmethod
    def _cuisson(partie, cote):
        return f"{partie}_{cote}" if cote in ("g", "d") and partie in ("bras", "jambe") else partie

    @staticmethod
    def _triangle(q):
        return min(np.linalg.norm(q[i] - q[(i + 1) % 4]) for i in range(4)) < 1e-6

    @staticmethod
    def _range_tri(q):
        while np.linalg.norm(q[2] - q[3]) > 1e-6:
            q = np.roll(q, 1, 0)
        return q

    def D(self, partie, f):
        self.details.append((partie, f))

    # ------------------------------------------------------------------------------------------------- image
    def ranger(self):
        ks = list(self.uniques)
        D = 26.0
        W = self.cote
        t = lambda k: (max(2, int(round(self.uniques[k].l_ * D * self.densites[k]))), max(2, int(round(self.uniques[k].h_ * D * self.densites[k]))))
        while _ranger([t(k) for k in ks], W, W, 2) is None:
            D -= 0.25
        self.dens = D
        T = [t(k) for k in ks]
        pl = _ranger(T, W, W, 2)
        self.uv = {k: np.array([p]) + self.uniques[k].coins * s for k, p, s in zip(ks, pl, T)}
        self.rect = {k: (*p, *s) for k, p, s in zip(ks, pl, T)}
        return D

    def cotes(self, partie, cote):
        """[(miroir, côté du personnage)] où la face est posée."""
        if partie in ("bras", "jambe"):
            return {"2": [(False, "d"), (True, "g")], "d": [(False, "d")], "g": [(True, "g")]}[cote]
        return {"2": [(False, "")], "m": [(False, ""), (True, "")], "d": [(False, "")], "g": [(True, "")]}[cote]

    def maillage(self):
        """[(partie, côté, points, uv, lumineux)] de toute la tenue."""
        out = []
        for partie, cote, q, cle, lum in self.faces:
            for mi, c in self.cotes(partie, cote):
                p, u = q.copy(), self.uv[cle].copy()
                if mi:
                    p[:, 0] = -p[:, 0]
                    p, u = p[::-1], u[::-1]
                out.append((partie, c, p, u, lum))
        return out


def boucher(rgb, ok, rects):
    """Dans chaque facette, étend de proche en proche les points bien cuits aux points manqués."""
    rgb, ok = rgb.copy(), ok.copy()
    for x, y, w, h in rects:
        s = (slice(max(0, y - 1), y + h + 1), slice(max(0, x - 1), x + w + 1))
        c, m = rgb[s].copy(), ok[s].copy()
        if not m.any():
            continue
        for _ in range(max(w, h) + 2):
            if m.all():
                break
            som, nb = np.zeros_like(c), np.zeros(m.shape)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                q = np.zeros_like(m)
                v = np.zeros_like(c)
                ys, yd = slice(max(0, -dy), m.shape[0] - max(0, dy)), slice(max(0, dy), m.shape[0] - max(0, -dy))
                xs, xd = slice(max(0, -dx), m.shape[1] - max(0, dx)), slice(max(0, dx), m.shape[1] - max(0, -dx))
                q[yd, xd] = m[ys, xs]
                v[yd, xd] = c[ys, xs]
                som += v * q[..., None]
                nb += q
            n = ~m & (nb > 0)
            c[n] = som[n] / nb[n][:, None]
            m |= n
        rgb[s] = c
    return rgb


def cuire(t, ech=24, sur=2):
    """Cuit toute la tenue dans une image cote x cote (faite sur fois plus grande puis réduite)."""
    import time

    import atelier3d
    import bpy
    from PIL import Image
    t0 = time.time()
    D = t.ranger()
    A = atelier3d.Scene(echantillons=ech)
    s = A.s
    A.sol.hide_render = True
    for k, (partie, f) in enumerate(t.details):
        A.piece(f"d{k}", partie)
        f(A, OFF[partie])
    hauts = [o for l in A.pieces.values() for o in l]
    # tout le détail en une seule maille : la cuisson lance un rayon par objet, pas par maille
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        o.select_set(False)
    for o in hauts:
        o.hide_render = False
        o.visible_camera = True
        o.select_set(True)
    bpy.context.view_layer.objects.active = hauts[0]
    n_obj = len(hauts)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    hauts = [bpy.context.view_layer.objects.active]
    print(f"[tenue] {t.nom} : {n_obj} objets réunis, {len(hauts[0].data.polygons)} faces, {time.time() - t0:.0f} s", flush=True)
    # volume simple avec sa place dans l'image
    vs, fs, us = [], [], []
    W = t.cote
    for k, f in t.uniques.items():
        n = len(vs)
        q, u = f.p, t.uv[k] / W
        if np.linalg.norm(q[2] - q[3]) < 1e-6:
            q, u = q[:3], u[:3]
        vs += [tuple(p) for p in q]
        fs.append(tuple(range(n, n + len(q))))
        us += [(a, 1 - b) for a, b in u]
    me = bpy.data.meshes.new("simple")
    me.from_pydata(vs, [], fs)
    l = me.uv_layers.new(name="uv")
    for i, u in enumerate(us):
        l.data[i].uv = u
    bas = bpy.data.objects.new("simple", me)
    s.collection.objects.link(bas)
    im = bpy.data.images.new("cuit", W * sur, W * sur, alpha=True, float_buffer=True)
    mt = bpy.data.materials.new("cible")
    mt.use_nodes = True
    nd = mt.node_tree.nodes.new("ShaderNodeTexImage")
    nd.image = im
    mt.node_tree.nodes.active = nd
    me.materials.append(mt)
    # lumière sans côté préféré (les images servent en miroir) : du haut et de devant, un peu de derrière
    from mathutils import Vector
    A.soleil.rotation_euler = (-Vector((0.0, 0.72, -0.62))).to_track_quat("-Z", "Y").to_euler()
    dos = A.soleil.copy()
    dos.data = A.soleil.data.copy()
    dos.data.energy *= 0.75
    dos.rotation_euler = (-Vector((0.0, 0.66, 0.70))).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(dos)
    A.soleil.data.energy *= getattr(t, "soleil", 1.0)
    dos.data.energy *= getattr(t, "soleil", 1.0)
    A.haut.inputs[1].default_value = (0, 1, 0)
    A.fond.inputs[1].default_value = A.ciel * 1.05 * getattr(t, "ciel", 1.0)
    for o in bpy.data.objects:
        o.select_set(False)
    for o in hauts:
        o.hide_render = False
        o.visible_camera = True
        o.select_set(True)
    bas.select_set(True)
    bpy.context.view_layer.objects.active = bas
    s.cycles.samples = ech
    b = s.render.bake
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin = True, 0.62, 1.6, 4
    b.use_clear = True
    print(f"[tenue] {t.nom} : {len(t.uniques)} facettes à cuire, {len(t.maillage())} faces en tout, densité {D}, {n_obj} objets, scène {time.time() - t0:.0f} s", flush=True)
    bpy.ops.object.bake(type="COMBINED")
    a = np.array(im.pixels[:], np.float32).reshape(W * sur, W * sur, 4)[::-1]
    # points manqués (rayon passé à côté d'une arête ronde, ou parti de l'intérieur d'une autre pièce) : bouchés par le tissu voisin, facette par facette
    bon = (a[..., 3] > 0.5) & (a[..., :3].max(-1) > 3e-4)
    b4 = bon.reshape(W, sur, W, sur).astype(np.float32)
    n4 = b4.sum((1, 3))
    rgb = (a[..., :3].reshape(W, sur, W, sur, 3) * b4[..., None]).sum((1, 3)) / np.maximum(n4, 1e-6)[..., None]
    ok = n4 >= 0.5 * sur * sur
    rgb = boucher(rgb, ok, [t.rect[k] for k in t.uniques])
    rgb = np.clip(rgb, 0, None)
    rgb = np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * np.clip(rgb, 1e-6, None) ** (1 / 2.4) - 0.055)
    f = CUIT / f"{t.nom}.png"
    Image.fromarray((np.clip(rgb, 0, 1) * 255).round().astype(np.uint8)).save(f)
    print(f"[tenue] {t.nom} : cuit en {time.time() - t0:.0f} s -> {f}", flush=True)


from pathlib import Path  # noqa: E402
CUIT = Path("TRAVAIL/modeles/armures/cuit")

if __name__ == "__main__":
    import tenues
    for n in sys.argv[1].split(","):
        cuire(tenues.faire(n), int(sys.argv[2]) if len(sys.argv) > 2 else 24, int(sys.argv[3]) if len(sys.argv) > 3 else 2)
