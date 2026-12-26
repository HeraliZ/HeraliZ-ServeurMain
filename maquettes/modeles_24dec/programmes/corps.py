"""Corps d'une tenue, rangé par pièce du jeu (chest, vest, hands, legs, knees, feet) : chaque pièce est cuite seule, puis écrite au format du jeu. Peu de faces, un seul dessin par tenue."""
import json
import sys
from pathlib import Path

import numpy as np

import tenue
from facettes import Facette
from tenue import Tenue
from tenues import Aide

JEU = Path("TRAVAIL/modeles/armures/jeu")
PARTIES = {("tete", ""): "head", ("torse", ""): "body", ("bras", "d"): "right_arm", ("bras", "g"): "left_arm", ("jambe", "d"): "right_leg", ("jambe", "g"): "left_leg"}
PIVOTS = {"head": (0, 0, 0), "body": (0, 0, 0), "right_arm": (-5, 2, 0), "left_arm": (5, 2, 0), "right_leg": (-2, 12, 0), "left_leg": (2, 12, 0)}


class Corps(Tenue):
    def __init__(self, nom, cote=768):
        super().__init__(nom, cote)
        self.item, self.items, self.loin = "chest", [], []
        self.petit = False                                                    # vrai : la pièce disparaît au-delà de 24 blocs

    def pour(self, item):
        self.item = item

    def _cuisson(self, partie, cote):
        k = f"{self.nom}:{self.item}:{partie}{'_' + cote if cote in ('g', 'd') and partie in ('bras', 'jambe') else ''}"
        if k not in tenue.OFF:
            tenue.OFF[k] = 40.0 * len(tenue.OFF)
        return k

    def D(self, partie, f):
        p, _, c = partie.partition("_")
        self.details.append((self._cuisson(p, c or "2"), f))

    def d(self, partie, f):
        self.D(partie, lambda A, dx: f(Aide(A, dx), A))

    def face(self, cle, partie, pts, cote="2", densite=1.0, lum=False):
        q = np.array(pts, float)
        if self._triangle(q):
            q = self._range_tri(q)
        cle = f"{self.item}.{cle}"
        self.uniques[cle] = Facette(cle, q + (tenue.OFF[self._cuisson(partie, cote)], 0, 0), tolere=0.6, densite=densite)
        self.densites[cle] = densite
        self.faces.append((partie, cote, q, cle, lum))
        self.items.append(self.item)
        self.loin.append(self.petit)

    def anneaux(self, nom, partie, rs, mat, axe="y", bouts="01", cote="2", biseau=0.10, plis=None, sans=(), densite=1.0, seg=2, visible=True, **k):
        """Comme Tenue.anneaux, mais coin = un nombre ou quatre (avant-dehors, arrière-dehors, arrière-dedans, avant-dedans) : un coin à 0 ne coûte aucune face."""
        def P(a, u, v):
            return {"y": (u, a, v), "z": (u, v, a), "x": (a, v, u)}[axe]
        R, C = [], []
        for a, u0, u1, v0, v1, c in rs:
            c = [max(0.0005, min(x, (u1 - u0) / 2 - 1e-3, (v1 - v0) / 2 - 1e-3)) for x in (c if isinstance(c, (tuple, list)) else (c,) * 4)]
            A_, B_, C_, D_ = c
            R.append([P(a, *q) for q in ((u0 + D_, v0), (u1 - A_, v0), (u1, v0 + A_), (u1, v1 - B_), (u1 - B_, v1), (u0 + C_, v1), (u0, v1 - C_), (u0, v0 + D_))])
            C.append(c)
        centre = np.mean([p for r in R for p in r], 0)
        F = {}
        for b in range(len(R) - 1):
            for i in range(8):
                j = (i + 1) % 8
                if i % 2 == 1 and C[b][i // 2] < 0.001 and C[b + 1][i // 2] < 0.001:
                    continue
                F[f"{b}_{i}"] = [R[b + 1][i], R[b][i], R[b][j], R[b + 1][j]]
        for b, r in (("0", R[0]), ("1", R[-1])):
            if b in bouts:
                q = [r[(i + 7) % 8] for i in range(8)]
                q = [v for i, v in enumerate(q) if np.linalg.norm(np.array(v) - q[i - 1]) > 0.01]
                lo, hi, n = 0, len(q) - 1, 0
                while hi - lo >= 3:
                    F[f"b{b}_{n}"] = [q[hi], q[lo], q[lo + 1], q[hi - 1]]
                    lo, hi, n = lo + 1, hi - 1, n + 1
                if hi - lo == 2:
                    F[f"b{b}_{n}"] = [q[hi], q[lo], q[lo + 1], q[lo + 1]]
        for c, q in F.items():
            if any(c.startswith(s) for s in sans):
                continue
            q = np.array(q, float)
            m = np.cross(q[2] - q[0], q[3] - q[1])
            if m @ (q.mean(0) - centre) < 0:
                q = q[::-1]
            self.face(f"{nom}_{c}", partie, q, cote, densite)
        if not visible:
            return
        pts = [p for r in R for p in r]
        fs = [(b * 8 + i, b * 8 + (i + 1) % 8, (b + 1) * 8 + (i + 1) % 8, (b + 1) * 8 + i) for b in range(len(R) - 1) for i in range(8)] + [tuple(range(8)), tuple(range((len(R) - 1) * 8, len(R) * 8))]

        def solide(A, dx):
            if plis:
                from plis import grille, plisser
                P_, F_ = grille([[(x + dx, y, z) for x, y, z in r] for r in R], biseau)
                plisser(A.forme(P_, F_, mat(A), "x", lisse=True), **dict(plis, niveaux=0))
                return
            q = A.forme([(x + dx, y, z) for x, y, z in pts], fs, mat(A), "x", biseau=biseau)
            for md in q.modifiers:
                if md.type == "BEVEL":
                    md.segments = seg
        self.details.append((self._cuisson(partie, cote), solide))

    def poche(self, nom, partie, axe, a, b, u0, u1, v0, v1, rebord, mat, plat=False, **k):
        """Volume posé contre le corps : du plan a (caché) au plan b (dehors). plat : cinq faces, sinon arête coupée (neuf)."""
        s = 1 if b > a else -1
        rs = [(a, u0, u1, v0, v1, 0), (b, u0, u1, v0, v1, 0)] if plat else [(a, u0, u1, v0, v1, 0), (b - s * rebord, u0, u1, v0, v1, 0), (b, u0 + rebord, u1 - rebord, v0 + rebord, v1 - rebord, 0)]
        self.anneaux(nom, partie, rs, mat, axe=axe, bouts="1", **k)


def lin(h):
    """Couleur #rrggbb -> valeurs linéaires."""
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4))


def nettete(f, rayon=1.1, force=0.75, clair=1.0, contraste=1.0, sature=0.92):
    """Image cuite -> image du jeu : détail plus net, clarté réglée."""
    from PIL import Image, ImageFilter
    im = Image.open(f).convert("RGB")
    a, b = np.asarray(im).astype(float), np.asarray(im.filter(ImageFilter.GaussianBlur(rayon))).astype(float)
    a = a + (a - b) * force
    a = ((a / 255 - 0.42) * contraste + 0.42) * clair
    a = np.where(a > 0.62, 0.62 + 0.26 * np.tanh((a - 0.62) / 0.26), a)                # les blancs ne brûlent pas
    g = a @ np.array([0.30, 0.59, 0.11])
    a = (g[..., None] + (a - g[..., None]) * sature) * 255
    return Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8))


def lisser(t, seuil=52):
    """Normales douces : dans un même tracé, deux facettes voisines à moins de seuil degrés partagent leur normale ; les arêtes vives restent vives."""
    G, out = {}, {}
    for partie, cote, q, cle, lum in t.faces:
        n = np.cross(q[2] - q[0], q[3] - q[1])
        G.setdefault((cle.rsplit("_", 2)[0], partie, cote), []).append((q, n))
    c = np.cos(np.radians(seuil))
    for l in G.values():
        U = [n / max(np.linalg.norm(n), 1e-9) for _, n in l]
        for (q, n), u in zip(l, U):
            N = np.zeros((4, 3))
            for (q2, n2), u2 in zip(l, U):
                if u @ u2 >= c:
                    for k in range(4):
                        if (np.abs(q2 - q[k]).max(1) < 0.02).any():
                            N[k] += n2
            N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
            m = N[::-1].copy()
            m[:, 0] = -m[:, 0]
            out[(id(q), False)], out[(id(q), True)] = N, m
    return out


def exporter(t, tenue_jeu, clair=1.0, contraste=1.0, mesures=None):
    """Écrit armor/<tenue>/<pièce>.json et l'image de la tenue."""
    img = JEU / f"textures/models/armor/{tenue_jeu}.png"
    img.parent.mkdir(parents=True, exist_ok=True)
    nettete(tenue.CUIT / f"{t.nom}.png", clair=clair, contraste=contraste).save(img, optimize=True)
    par, compte = {}, {}
    normales = lisser(t)
    for (partie, cote, q, cle, lum), item, loin in zip(t.faces, t.items, t.loin):
        for mi, c in t.cotes(partie, cote):
            p, u = q.copy(), t.uv[cle].copy()
            if mi:
                p[:, 0] = -p[:, 0]
                p, u = p[::-1], u[::-1]
            k = PARTIES[(partie, c)]
            v = PIVOTS[k]
            g = np.stack([-p[:, 0] - v[0], 24 - p[:, 1] - v[1], p[:, 2] - v[2]], 1)
            f = {"v": [round(float(x), 3) for x in g.ravel()], "uv": [round(float(x), 2) for x in u.ravel()]}
            f["nom"] = cle.split(".", 1)[1].rsplit("_", 2)[0]
            n = normales.get((id(q), mi))
            if n is not None:
                f["n"] = [round(float(x), 3) for x in np.stack([-n[:, 0], -n[:, 1], n[:, 2]], 1).ravel()]
            if loin:
                f["detail"] = True
            par.setdefault(item, {}).setdefault(k, []).append(f)
            compte[item] = compte.get(item, 0) + 1
    for item, faces in par.items():
        f = JEU / f"armor/{tenue_jeu}/{item}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        parts = {k: [dict(b, uv=[0, 0], faces=[])] for k, b in (mesures or {}).get(item, {}).items()}
        f.write_text(json.dumps({"texture": f"heraliz_armory:textures/models/armor/{tenue_jeu}.png", "texture_size": [t.cote, t.cote], "parts": parts, "faces": faces}))
    return compte


if __name__ == "__main__":
    import importlib
    mod, nom = sys.argv[1].split(":")
    t = getattr(importlib.import_module(mod), nom)()
    if sys.argv[2] == "compte":
        print(t.nom, "densité", t.ranger(), len(t.maillage()), "faces")
        c = {}
        for f, i in zip(t.faces, t.items):
            c[i] = c.get(i, 0) + len(t.cotes(f[0], f[1]))
        print(c)
    elif sys.argv[2] == "ecrire":                                              # sans recuire
        t.ranger()
        print(exporter(t, sys.argv[3], mesures=getattr(importlib.import_module(mod), "MESURES", None)))
    else:
        tenue.cuire(t, int(sys.argv[2]), int(sys.argv[3]))
        print(exporter(t, sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 1.0, mesures=getattr(importlib.import_module(mod), "MESURES", None)), flush=True)
