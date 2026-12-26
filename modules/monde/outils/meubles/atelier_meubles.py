#!/usr/bin/env python3
"""Atelier des meubles et objets de la nouvelle île (heraliz_decors) : chaque objet est monté par programme (caissons, plaques, barres, coussins,
cylindres, morceaux inclinés), chaque face peinte à sa place en 3D (matière, relief, usure), ombre de contact calculée, et tous les objets
d'une même famille rangés dans une seule image. Écrit les maillages OBJ (lus par Forge), les modèles, les états de bloc et les images.
Peinture et ombres : modules/armes/outils/objets_main/atelier.py. Pour tout refaire : fabriquer_meubles.py.

Repère d'un meuble, en points (16 = 1 bloc) : x de gauche à droite et y vers le haut pour celui qui le regarde, z du fond (0, contre le mur)
vers lui (16 x la profondeur). Faces : a avant, r arrière, g gauche, d droite, h dessus, b dessous."""
import contextlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[2] / "armes/outils/objets_main")]
from atelier import Face, Objet, SS, Toile, bruit3, flou, hexa, lisse, mel, vue_commune  # noqa: E402,F401
import moteur as M  # noqa: E402

ASSETS = ICI.parents[1] / "src/client/resources/assets/heraliz_decors"
NOMS = {"a": "sud", "r": "nord", "d": "est", "g": "ouest", "h": "haut", "b": "bas"}
FACES = {}                                   # nom -> fonction qui monte le meuble


def rot(rx=0, ry=0, rz=0):
    """Rotation : penche (x), pivote (y, sens inverse des aiguilles vu d'en haut), roule (z), dans cet ordre rz, rx, ry."""
    return M.rot_axe((0, 1, 0), ry) @ M.rot_axe((1, 0, 0), rx) @ M.rot_axe((0, 0, 1), rz)


def ovale(cx, y, cz, rx, rz, n=8, dep=0.5, carre=0.0):
    """Contour ovale à plat (n points, de gauche à droite vu de devant) ; carre : 0 ovale, 1 presque rectangle."""
    L = []
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * (k + dep) / n; c, s = math.sin(a), math.cos(a); m = max(abs(c), abs(s)); e = 1 + carre * (1 / m - 1); L.append((cx + rx * c * e, y, cz + rz * s * e))
    return L


class Meuble(Objet):
    def __init__(self, nom, cases=(1, 1, 1), D=4.0, matiere="bois", noms=("", "", ""), sol=True, lumiere=0, traversable=False, dur=True):
        self.nom, self.cases, self.D, self.matiere, self.noms, self.sol = nom, cases, D, matiere, noms, sol
        self.lum, self.traversable, self.dur = lumiere, traversable, dur
        self.taille, self.cubes, self.cadres, self.faces, self.vides = (512, 512), {}, {}, [], set()
        self.boites, self._piece, self._n, self._pieces = [], None, 0, 0

    # ---------------------------------------------------------------- placement
    @contextlib.contextmanager
    def place(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, pivot=(0, 0, 0), sol=None):
        """Tout ce qui est monté dans ce bloc est tourné autour de « pivot », puis déplacé de (x, y, z) ; sol : hauteur où pose son point le plus bas."""
        n = len(self.faces); yield
        R, pv, d = rot(rx, ry, rz), np.asarray(pivot, float), np.array([x, y, z], float)
        if sol is not None: d[1] = sol - min(((self.coins(f)[0] - pv) @ R.T + pv)[:, 1].min() for f in self.faces[n:])
        for f in self.faces[n:]:
            f.tl = R @ (f.tl - pv) + pv + d; f.eu, f.ev, f.n = R @ f.eu, R @ f.ev, R @ f.n
            if f.exact is not None: f.exact = (f.exact - pv) @ R.T + pv + d

    @contextlib.contextmanager
    def piece(self, nom):
        """Pièce répétée : même nom = mêmes images, dans tous les meubles de la famille (son ombre ne dépend que d'elle)."""
        av, compte = self._piece, self._n; self._pieces += 1; moi = self._pieces; self._piece, self._n = nom, 0; n = len(self.faces); yield
        self._piece, self._n = av, compte + 1
        for f in self.faces[n:]:
            if f.piece is None: f.piece = moi

    def _cle(self):
        self._n += 1; return (self._piece or self.nom, self._n)

    def _ajoute(self, f, cle, miroir=False, double=False, lum=False):
        f.cle, f.miroir, f.double, f.lumiere, f.piece, f.os, f.pts, f.exact = cle, miroir, double, lum, None, "m", getattr(f, "pts", None), getattr(f, "exact", None)
        self.faces.append(f); return f

    # ---------------------------------------------------------------- formes
    def boite(self, lo_, hi_, p, faces="agdh", cle=None, D=None, rond=0.10, double=False, lum=False, **k):
        """Caisson. p : peintre de toutes les faces ; k : peintre d'une face précise (a=..., h=...), ou (peintre, options). La face droite est l'image
        en miroir de la gauche quand elles ont le même peintre. cle : partage ses images avec les autres caissons de même clé et même taille."""
        (x0, y0, z0), (x1, y1, z1) = np.minimum(lo_, hi_).astype(float), np.maximum(lo_, hi_).astype(float); out = {}
        faces = faces + "".join(q for q in k if q not in faces); base = cle if cle is not None else self._cle()
        for q in faces:
            pe, o = k.get(q, p), {}
            if isinstance(pe, tuple): pe, o = pe[0], dict(pe[1])
            if pe is None: continue
            tl, eu, ev, w, h = {"a": ((x0, y1, z1), (1, 0, 0), (0, -1, 0), x1 - x0, y1 - y0), "r": ((x1, y1, z0), (-1, 0, 0), (0, -1, 0), x1 - x0, y1 - y0),
                                "d": ((x1, y1, z1), (0, 0, -1), (0, -1, 0), z1 - z0, y1 - y0), "g": ((x0, y1, z0), (0, 0, 1), (0, -1, 0), z1 - z0, y1 - y0),
                                "h": ((x0, y1, z0), (1, 0, 0), (0, 0, 1), x1 - x0, z1 - z0), "b": ((x0, y0, z1), (1, 0, 0), (0, 0, -1), x1 - x0, z1 - z0)}[q]
            if w < 1e-6 or h < 1e-6: continue
            meme = q == "d" and "g" in faces and k.get("d", p) is k.get("g", p); c = o.pop("cle", (base, "g" if meme else q))
            f = Face(tl, eu, ev, w, h, pe, rond=o.pop("rond", rond), D=o.pop("D", D), aretes=o.pop("aretes", "hbgd"), relief=o.pop("relief", 0.9), ao=o.pop("ao", 1.0), nettete=o.pop("nettete", 0.35))
            out[q] = self._ajoute(f, c, o.pop("miroir", meme), o.pop("double", double), o.pop("lum", lum))
        return out

    def plan(self, coins, p, cle=None, D=None, double=False, lum=False, **o):
        """Face à quatre coins quelconques (dans un même plan), donnés dans l'ordre haut gauche, haut droit, bas droit, bas gauche vus de dehors."""
        P = np.asarray(coins, float); n = np.cross(P[2] - P[0], P[3] - P[1]) * -1.0; n = np.cross(P[1] - P[0], P[0] - P[3]) if np.linalg.norm(n) < 1e-9 else n
        n = n / np.linalg.norm(n); eu = P[2] + P[1] - P[3] - P[0]; eu = eu - n * (eu @ n); eu /= np.linalg.norm(eu); ev = -np.cross(n, eu)
        s, t = P @ eu, P @ ev; s0, t0 = s.min(), t.min(); w, h = s.max() - s0, t.max() - t0
        tl = P[0] + eu * (s0 - s[0]) + ev * (t0 - t[0])
        f = Face(tl, eu, ev, w, h, p, D=D, rond=o.pop("rond", 0.0), **o); q = np.stack([s - s0, t - t0], 1)
        f.pts = None if np.allclose(q, [(0, 0), (w, 0), (w, h), (0, h)], atol=1e-4) else q
        return self._ajoute(f, cle if cle is not None else self._cle(), False, double, lum)

    def coussin(self, lo_, hi_, p, rayon=1.0, faces="agdh", cle=None, D=None, bas=0.0, ao=1.0, **k):
        """Caisson aux arêtes du dessus cassées à 45 degrés sur « rayon » points : assises, matelas, dossiers."""
        (x0, y0, z0), (x1, y1, z1) = np.minimum(lo_, hi_).astype(float), np.maximum(lo_, hi_).astype(float); base = cle if cle is not None else self._cle(); c = lambda q: (base, q); g = lambda q: k.get(q, p)
        o = dict(D=D, rond=0.0, ao=ao); r = rayon; ra, rr, rg, rd = (r if q in faces else 0.0 for q in "argd"); yh = y1 - r
        self.plan([(x0 + rg, y1, z0 + rr), (x1 - rd, y1, z0 + rr), (x1 - rd, y1, z1 - ra), (x0 + rg, y1, z1 - ra)], g("h"), c("h"), **o)
        for q, L in (("a", ((x0, x1), z1, 1)), ("r", ((x1, x0), z0, -1))):
            if q not in faces: continue
            (u0, u1), z, s = L; i0, i1 = (rg, -rd) if q == "a" else (-rd, rg)
            self.plan([(u0 + i0, y1, z - s * r), (u1 + i1, y1, z - s * r), (u1, yh, z), (u0, yh, z)], g("s" + q) if "s" + q in k else g(q), c("s" + q), **o)
            self.plan([(u0, yh, z), (u1, yh, z), (u1, y0 + bas, z), (u0, y0 + bas, z)], g(q), c(q), **o)
        for q, L in (("g", ((z0, z1), x0, 1)), ("d", ((z1, z0), x1, -1))):
            if q not in faces: continue
            (u0, u1), x, s = L; i0, i1 = (rr, -ra) if q == "g" else (-ra, rr)
            self.plan([(x + s * r, y1, u0 + i0), (x + s * r, y1, u1 + i1), (x, yh, u1), (x, yh, u0)], g("s" + q) if "s" + q in k else g(q), c("s" + q), **o)
            self.plan([(x, yh, u0), (x, yh, u1), (x, y0 + bas, u1), (x, y0 + bas, u0)], g(q), c(q), **o)

    def barre(self, p0, p1, w, h, p, faces="agdh", haut=(0, 1, 0), cle=None, D=None, bouts=None, **o):
        """Barre de section w x h entre deux points. Repère : son dessus (h) regarde vers « haut », « a » et « r » sont ses flancs, g et d ses bouts."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.linalg.norm(p1 - p0); ex = (p1 - p0) / L; ey = np.asarray(haut, float); ey = ey - ex * (ey @ ex)
        if np.linalg.norm(ey) < 1e-6: ey = np.array([0, 0, 1.0]) - ex * ex[2]
        ey /= np.linalg.norm(ey); ez = np.cross(ex, ey); C = (p0 + p1) / 2; n = len(self.faces)
        self.boite((-L / 2, -h / 2, -w / 2), (L / 2, h / 2, w / 2), p, faces, cle, D, **o)
        R = np.stack([ex, ey, ez], 1)
        for f in self.faces[n:]: f.tl = R @ f.tl + C; f.eu, f.ev, f.n = R @ f.eu, R @ f.ev, R @ f.n

    def gaine(self, anneaux, p, cle=None, D=None, ferme=True, sauf=(), **o):
        """Peau tendue entre des contours successifs (listes de points de même longueur, du haut vers le bas, tournant de gauche à droite vus de dehors) :
        cuvettes, coussins, tissus. Les coins restent exacts : pas de jour entre deux facettes. p : un peintre, ou une fonction (rang, côté) -> peintre."""
        base = cle if cle is not None else self._cle(); A_ = [np.asarray(a, float) for a in anneaux]; n = len(A_[0])
        for i, (h, b) in enumerate(zip(A_[:-1], A_[1:])):
            for k in range(n if ferme else n - 1):
                if (i, k) in sauf or k in sauf: continue
                j = (k + 1) % n; q = np.array([h[k], h[j], b[j], b[k]])
                if np.linalg.norm(q[0] - q[1]) < 1e-6 and np.linalg.norm(q[2] - q[3]) < 1e-6: continue
                r = q.copy()
                if np.linalg.norm(q[0] - q[1]) < 1e-6: r[1] = r[0] + (q[2] - q[3]) * 1e-4
                f = self.plan(r, p(i, k) if getattr(p, "par_face", False) else p, (base, i, k), D, **dict(o)); f.exact = q

    def bouchon(self, contour, p, cle=None, D=None, **o):
        """Ferme un contour plat (points donnés dans le sens des aiguilles d'une montre vus de dehors) par des quadrilatères, sur une seule image."""
        V = [np.asarray(q, float) for q in contour]; n = len(V); base = cle if cle is not None else self._cle(); P = np.array(V); N = np.cross(P[1] - P[0], P[2] - P[1]) * -1.0
        for k in range(2, n): N = N if np.linalg.norm(N) > 1e-6 else -np.cross(P[k] - P[0], P[(k + 1) % n] - P[k])
        N /= np.linalg.norm(N); g = np.array([1.0, 0, 0]) if abs(N[0]) < 0.9 else np.array([0, 0, 1.0]); eu = g - N * (g @ N); eu /= np.linalg.norm(eu); ev = -np.cross(N, eu); s, t = P @ eu, P @ ev
        tl = P[0] + eu * (s.min() - s[0]) + ev * (t.min() - t[0]); w, h = np.ptp(s), np.ptp(t)
        for i in range((n - 2) // 2 + n % 2):
            I = [i, i + 1, n - 2 - i, n - 1 - i] if n - 2 - i > i + 1 else [i, i + 1, n - 1 - i, n - 1 - i]; f = Face(tl, eu, ev, w, h, p, D=D, rond=0.0, **dict(o)); f.pts = np.array([(s[k] - s.min(), t[k] - t.min()) for k in I]); f.exact = P[I]; self._ajoute(f, base)

    def cylindre(self, C, axe, profil, N, p, cle=None, D=None, avant=None, dep=0.0, haut=None, bas=None, garder=None, lum=False, plein=True, **o):
        """Objet tourné : profil [(rayon, hauteur)] de haut en bas ; N côtés, tous la même image (peinte une fois). haut, bas : peintres des bouts ; plein :
        bouts découpés en quadrilatères, sinon un seul carré aux coins transparents (moins de faces)."""
        Z = np.asarray(axe, float); Z /= np.linalg.norm(Z); A = np.asarray(avant if avant is not None else ((0, 0, 1) if abs(Z[2]) < 0.9 else (0, 1, 0)), float)
        A = A - Z * (A @ Z); A /= np.linalg.norm(A); B = np.cross(Z, A); C = np.asarray(C, float); cle = cle if cle is not None else self._cle()
        pt = lambda r, z, k: C + Z * z + (A * math.cos(dep + 2 * math.pi * (k - 0.5) / N) + B * math.sin(dep + 2 * math.pi * (k - 0.5) / N)) * r
        for i, ((r0, z0), (r1, z1)) in enumerate(zip(profil[:-1], profil[1:])):
            for k in range(N):
                if garder is not None and not garder(k): continue
                q = [pt(r0, z0, k), pt(r0, z0, k + 1), pt(r1, z1, k + 1), pt(r1, z1, k)]
                if r0 < 1e-6: q[1] = q[0] = pt(0, z0, k)
                self.plan(q if r0 > 1e-6 else [q[0], q[0] + (q[2] - q[3]) * 1e-4, q[2], q[3]], p, (cle, i), D, lum=lum, **o)
        for quoi, pe, (r, z), s in (("h", haut, profil[0], 1), ("b", bas, profil[-1], -1)):
            if pe is None: continue
            V = [pt(r, z, k) for k in range(N)] if s > 0 else [pt(r, z, -k) for k in range(N)]
            if not plein:                                                # un seul carré, coins transparents
                q = [C + Z * z] * 4; f = self._bout(q, V, pe, (cle, quoi), D, Z * s, A, C + Z * z, r, lum); poly = [tuple(((P - f.tl) @ f.eu, (P - f.tl) @ f.ev)) for P in V]; f.pts = None
                f.peindre = lambda T, pe=pe, poly=poly: (pe(T), setattr(T, "a", np.minimum(T.a, T.m(T.poly(poly), 0.1)))); continue
            for i in range((N - 2) // 2 + (N % 2)):                     # polygone coupé en quadrilatères, une seule image
                q = [V[i], V[i + 1], V[N - 2 - i], V[N - 1 - i]] if N - 2 - i > i + 1 else [V[i], V[i + 1], V[N - 1 - i], V[N - 1 - i]]
                self._bout(q, V, pe, (cle, quoi), D, Z * s, A, C + Z * z, r, lum)

    def _bout(self, q, V, p, cle, D, n, A, C, r, lum):
        """Morceau d'un bout rond : toutes les pièces lisent la même image carrée."""
        ev = A; eu = np.cross(-ev, n); f = Face(C - eu * r - ev * r, eu, ev, 2 * r, 2 * r, p, D=D, rond=0.0)
        P = np.asarray([x for x in q]); f.pts = np.stack([(P - f.tl) @ eu, (P - f.tl) @ ev], 1)
        a = f.pts; aire = sum(a[i][0] * a[(i + 1) % 4][1] - a[(i + 1) % 4][0] * a[i][1] for i in range(4))
        if aire < 0: f.pts = f.pts[::-1]
        return self._ajoute(f, cle, False, False, lum)

    def solide(self, *b):
        """Boîtes où l'on bute (points) : (x0, y0, z0, x1, y1, z1)."""
        self.boites += [tuple(float(v) for v in q) for q in b]; return self

    # ---------------------------------------------------------------- sortie
    def coins(self, f):
        """Quatre points (haut gauche, haut droit, bas droit, bas gauche vus de dehors) et leur place dans l'image de la face (0 à 1)."""
        q = f.pts if f.pts is not None else np.array([(0, 0), (f.w, 0), (f.w, f.h), (0, f.h)], float)
        P = f.exact if f.exact is not None else f.tl + q[:, :1] * f.eu + q[:, 1:] * f.ev; uv = q / (f.w, f.h)
        if f.miroir: uv = np.stack([1 - uv[:, 0], uv[:, 1]], 1)
        return P, uv

    def quads(self):
        """[(4 points, normale, 4 uv dans la planche, lumineux)], le dos des faces doubles compris."""
        W, H = self.taille; out = []
        for f in self.faces:
            P, uv = self.coins(f); s = f.source; q = np.stack([(s.x + uv[:, 0] * s.pw) / W, (s.y + uv[:, 1] * s.ph) / H], 1)
            out.append((P, f.n, q, f.lumiere))
            if f.double: out.append((P[[1, 0, 3, 2]], -f.n, q[[1, 0, 3, 2]], f.lumiere))
        return out

    def obj(self, planche):
        """Maillage : un bloc = 1, avant vers le sud (+z), la case 0 (en bas à gauche devant) en (0, 0, 0)-(1, 1, 1)."""
        L = ["# %s, écrit par modules/monde/outils/meubles" % self.nom, "mtllib %s.mtl" % planche, "o " + self.nom]; vs, vt, vn, F = {}, {}, {}, {False: [], True: []}
        e = lambda d, x: d.setdefault(x, len(d) + 1); pz = 1 - self.cases[2]
        for P, n, uv, lum in self.quads():
            k = e(vn, tuple("%.4f" % (v + 0.0) for v in n)); I = [0, 3, 2, 1]
            w = [e(vs, ("%.5f" % (P[i][0] / 16 + 0.0), "%.5f" % (P[i][1] / 16 + 0.0), "%.5f" % (P[i][2] / 16 + pz + 0.0))) for i in I]
            t = [e(vt, tuple("%.6f" % v for v in uv[i])) for i in I]
            q = [(a, b) for j, (a, b) in enumerate(zip(w, t)) if a != w[j - 1]]                       # triangle : point double retiré
            if len(q) >= 3: F[bool(lum)].append("f " + " ".join("%d/%d/%d" % (a, b, k) for a, b in q))
        L += ["v " + " ".join(v) for v in vs] + ["vt " + " ".join(v) for v in vt] + ["vn " + " ".join(v) for v in vn]
        for lum, nom in ((False, "corps"), (True, "lumiere")):
            if F[lum]: L += ["usemtl " + nom] + F[lum]
        return "\n".join(L) + "\n"

    def compte(self):
        return sum(2 if f.double else 1 for f in self.faces)


# ------------------------------------------------------------------------------------------------ planche d'images d'une famille
class Planche:
    def __init__(self, nom, meubles, taille=512, ombre=0.80):
        self.nom, self.meubles, self.taille, self.ombre = nom, meubles, (taille, taille), ombre
        for m in meubles: m.taille = self.taille

    def ranger(self):
        W, H = self.taille; k = 1.0
        while True:
            uniques, vus = [], {}
            for m in self.meubles:
                for f in m.faces:
                    D = (f.D or m.D) * k; f.pw, f.ph = max(1, int(round(f.w * D))), max(1, int(round(f.h * D)))
                    c = (f.cle, f.pw, f.ph) if f.cle is not None else None
                    if c in vus and c is not None: f.source = vus[c]; continue
                    f.source = f; f.meuble = m; uniques.append(f)
                    if c is not None: vus[c] = f
            for f in uniques: f.pw += 1; f.ph += 1                      # un point libre de plus entre deux images
            ok = Objet._etageres(uniques, W, H)
            for f in uniques: f.pw -= 1; f.ph -= 1
            if ok: break
            k *= 0.985
            if k < 0.4: raise SystemExit("planche trop petite : " + self.nom)
        self.k, self.uniques = k, uniques; self.plein = sum(f.pw * f.ph for f in uniques) / (W * H); return self

    def peindre(self):
        self.ranger(); W, H = self.taille; img = np.zeros((H, W, 4), np.float32); pris = np.zeros((H, W), bool); occ = {}
        for m in self.meubles: occ.update(ombres(m))
        for f in self.uniques:
            T = Toile(f, f.pw / f.w); T.m_ = f.meuble; f.peindre(T); r = T.finir(); r[..., 3] = r[..., 3] > 0.45
            o = occ.get(id(f))
            if o is not None: r[..., :3] *= (1 - self.ombre * f.ao * (1 - o))[..., None]
            s = (slice(f.y, f.y + f.ph), slice(f.x, f.x + f.pw)); img[s] = r; pris[s] = True
        op = img[..., 3] > 0.5; c, k = img[..., :3].copy(), op.copy()
        for _ in range(8):                                             # couleurs étalées dans le vide : pas de liseré de loin
            s, n = np.zeros_like(c), np.zeros(k.shape)
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                q, w = np.roll(c, (dy, dx), (0, 1)), np.roll(k, (dy, dx), (0, 1)); s += q * w[..., None]; n += w
            neuf = ~k & (n > 0); c[neuf] = s[neuf] / n[neuf][:, None]; k |= neuf
        c[~k] = c[op].mean(0); a = np.where(pris, img[..., 3], 1.0)
        # le vide entre deux images : plein à côté d'une image pleine, troué à côté d'un bord troué
        trou = pris & ~op; v = trou.copy()
        for _ in range(2): v |= np.roll(v, 1, 0) | np.roll(v, -1, 0) | np.roll(v, 1, 1) | np.roll(v, -1, 1)
        a[~pris & v] = 0.0
        self.img = (np.clip(np.concatenate([c, a[..., None]], 2), 0, 1) * 255 + 0.5).astype(np.uint8); return self


def ombres(m, dirs=64, taille=224):
    """Part de ciel vue par chaque point (0 à 1). Une pièce répétée ne reçoit que sa propre ombre."""
    out = {}; S_ = [f for f in m.faces if f.source is f]
    if not S_: return out
    groupes = {}
    for f in S_: groupes.setdefault(f.piece, []).append(f)
    for p, L in groupes.items():
        out.update(_ombres(m, L, m.faces if p is None else [f for f in m.faces if f.piece == p], dirs, taille))
    return out


def _ombres(m, recoit, porte, dirs, taille):
    import moderngl
    v = vue_commune(); Q = []
    for f in porte: Q.append(m.coins(f)[0])
    P = np.concatenate(Q); lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; ray = np.linalg.norm(hi - lo) / 2 * 1.02 + 1e-3
    if not hasattr(v, "_prof"):
        v._prof = v.ctx.program(vertex_shader="#version 330\nuniform mat4 m; in vec3 p; void main(){ gl_Position = m * vec4(p, 1.0); }", fragment_shader="#version 330\nout vec4 o; void main(){ o = vec4(gl_FragCoord.z); }")
    fbo = v.ctx.framebuffer([v.ctx.texture((taille, taille), 1, dtype="f4")], v.ctx.depth_texture((taille, taille)))
    tri = np.array(Q, np.float32)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3); vb = v.ctx.buffer(tri.tobytes()); va = v.ctx.vertex_array(v._prof, [(vb, "3f", "p")])
    pts, nrm, rep, n0 = [], [], [], 0
    for f in recoit:
        q = 2 if min(f.pw, f.ph) >= 10 else 1; nx, ny = max(1, f.pw // q), max(1, f.ph // q)
        x, y = np.meshgrid((np.arange(nx) + 0.5) / nx * f.w, (np.arange(ny) + 0.5) / ny * f.h)
        if f.miroir: x = f.w - x
        p = (f.tl + x[..., None] * f.eu + y[..., None] * f.ev).reshape(-1, 3); pts.append(p); nrm.append(np.repeat(f.n[None], len(p), 0)); rep.append((f, n0, nx, ny)); n0 += len(p)
    P_, N_ = np.concatenate(pts), np.concatenate(nrm); som, poids = np.zeros(n0), np.zeros(n0); g = math.pi * (3 - math.sqrt(5)); dbl = np.concatenate([np.full(nx * ny, f.double) for f, _, nx, ny in rep])
    for i in range(dirs):
        y = 1 - 2 * (i + 0.5) / dirs; r = math.sqrt(1 - y * y); d = np.array([math.cos(g * i) * r, y, math.sin(g * i) * r]); a = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
        ex = np.cross(a, d); ex /= np.linalg.norm(ex); ey = np.cross(d, ex); R = np.stack([ex, ey, d]); mm = np.eye(4); mm[:3, :3] = R / ray; mm[:3, 3] = -(R @ ctr) / ray; mm[2] *= -1
        fbo.use(); v.ctx.viewport = (0, 0, taille, taille); v.ctx.enable(moderngl.DEPTH_TEST); v.ctx.disable(moderngl.CULL_FACE); fbo.clear(1.0, 1.0, 1.0, 1.0, depth=1.0)
        v._prof["m"].write(mm.T.astype(np.float32).tobytes()); va.render(moderngl.TRIANGLES); z = np.frombuffer(fbo.color_attachments[0].read(), np.float32).reshape(taille, taille)
        cosn = N_ @ d; k = cosn > 0.02; q = (P_[k] + N_[k] * max(0.05, ray * 0.006) - ctr) @ R.T / ray
        ix = np.clip(((q[:, 0] + 1) / 2 * taille).astype(int), 0, taille - 1); iy = np.clip(((q[:, 1] + 1) / 2 * taille).astype(int), 0, taille - 1)
        w = cosn[k] * (1.0 + 0.35 * d[1]); som[k] += w * ((1 - q[:, 2]) / 2 <= z[iy, ix] + 0.006); poids[k] += w
    fbo.release(); vb.release(); va.release(); o = np.where(poids > 0, som / np.maximum(poids, 1e-6), 1.0)
    if m.sol and recoit[0].piece is None:                               # près du sol, moins de lumière
        o = o * (1 - 0.38 * np.exp(-np.maximum(P_[:, 1], 0) / 1.6) * (np.abs(N_[:, 1]) < 0.8))
    o = np.where(dbl, 0.5 + 0.5 * o, o); out = {}
    for f, a0, nx, ny in rep:
        a = np.asarray(Image.fromarray(o[a0:a0 + nx * ny].reshape(ny, nx).astype(np.float32), "F").resize((f.pw, f.ph), Image.BICUBIC)); out[id(f)] = np.clip(a, 0, 1)
    return out


def meuble(nom, cases=(1, 1, 1), **k):
    """Déclare un meuble : la fonction reçoit l'objet vide et le monte."""
    def deco(fn):
        def monter():
            o = Meuble(nom, cases, **k); fn(o); return o
        FACES[nom] = monter; return monter
    return deco
