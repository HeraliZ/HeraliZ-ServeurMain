"""Atelier de couture HeraliZ (24/12) : coupe des tenues. Facettes du jeu + formes détaillées moulées dessus (cuire.c), une texture par tenue.
Repère du modèle Minecraft : unités = points de peau, y vers le bas, avant vers -z, bras droit du porteur vers -x."""
import ctypes, math, os, subprocess, sys
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
if not (ICI / "cuire.so").exists() or (ICI / "cuire.so").stat().st_mtime < (ICI / "cuire.c").stat().st_mtime:
    subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", str(ICI / "cuire.so"), str(ICI / "cuire.c"), "-lm"], check=True)
L = ctypes.CDLL(str(ICI / "cuire.so"))
F = np.float32
def _p(a): return a.ctypes.data_as(ctypes.c_void_p)

PARTIES = ("head", "body", "right_arm", "left_arm", "right_leg", "left_leg")
PIVOT = {"head": (0, 0, 0), "body": (0, 0, 0), "right_arm": (-5, 2, 0), "left_arm": (5, 2, 0), "right_leg": (-1.9, 12, 0), "left_leg": (1.9, 12, 0)}

def bruit(P, f=1.0, oct=1, rug=0.5, genre=0, graine=0):
    P = np.ascontiguousarray(P, F); s = np.empty(len(P), F); fx, fy, fz = (f, f, f) if np.isscalar(f) else f
    L.bruit(len(P), _p(P), ctypes.c_float(fx), ctypes.c_float(fy), ctypes.c_float(fz), oct, ctypes.c_float(rug), genre, ctypes.c_uint(graine), _p(s)); return s

def rot(rx=0, ry=0, rz=0):
    x, y, z = (math.radians(a) for a in (rx, ry, rz)); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])

def repere(n, haut=(0, -1, 0)):
    """Matrice dont la 3e colonne est -n (l'avant du détail regarde vers n), la 2e vers le bas le long de la surface."""
    n = np.array(n, float); n /= np.linalg.norm(n); h = np.array(haut, float); h = h - n * (h @ n)
    if np.linalg.norm(h) < 1e-3: h = np.array((0, 0, 1.0)) - n * n[2]
    h /= np.linalg.norm(h); y = -h; z = -n; x = np.cross(y, z); return np.stack([x, y, z], 1)

def norm(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

class Facette:
    __slots__ = ("nom", "part", "p", "uc", "mat", "n", "vn", "lisse", "detail", "dev", "prof", "base", "dens", "ajour", "pli", "miroir", "groupe", "lueur", "sans", "soi", "uv", "grille", "peint", "gain", "nu", "bords")
    def __init__(s, nom, part, p, mat, uc=None, lisse=None, detail=False, dev=1.4, prof=0.6, base=0.0, dens=1.0, ajour=None, pli=None, miroir=False, groupe=None, lueur=False, sans=(), peint=None, gain=1.0, nu=False):
        s.nu, s.bords = nu, None; s.nom, s.part, s.p, s.mat, s.lisse, s.detail, s.dev, s.prof, s.base, s.dens = nom, part, np.array(p, float), mat, lisse, detail, dev, prof, base, dens
        s.ajour, s.pli, s.miroir, s.groupe, s.lueur, s.sans, s.vn, s.uv, s.peint, s.gain = ajour, pli, miroir, groupe, lueur, sans, None, None, peint, gain
        q = s.p; a = -np.cross(q[1] - q[0], q[3] - q[0]) - np.cross(q[3] - q[2], q[1] - q[2]); l = np.linalg.norm(a)
        if l < 1e-9: raise SystemExit(f"{nom} : facette vide")
        s.n = a / l
        if uc is None:
            d = norm(q[1] - q[0] + q[2] - q[3]); h = -np.cross(s.n, d) if False else norm(q[3] - q[0] + q[2] - q[1]); c = q[0]
            uc = [((k - c) @ d + c @ d, (k - c) @ h + c @ h) for k in q]
        s.uc = np.array(uc, float)
    def aire(s): q = s.p; return 0.5 * (np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) + np.linalg.norm(np.cross(q[2] - q[0], q[3] - q[0])))
    def taille(s): q = s.p; return max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])), max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1]))

class Piece:
    """Une pièce portée (head, chest...). Les membres droits sont copiés à gauche (miroir) sauf côté = une partie précise."""
    def __init__(s, tenue, nom, cache_cheveux=False):
        s.t, s.nom, s.cache, s.f, s.prims, s.cout, s.dec, s.mes = tenue, nom, cache_cheveux, [], [], [], [], {}
        s.part, s.groupes, s.grp, s.k = "body", {}, None, 0
    # ------------------------------------------------ facettes
    def F(s, nom, p, mat, **k):
        k.setdefault("miroir", s.part in ("right_arm", "right_leg") and s.sym); k.setdefault("groupe", s.grp)
        f = Facette(nom, s.part, p, mat, **k); s.f.append(f); return f
    sym = True
    def sur(s, part, sym=True): s.part, s.sym = part, sym; return s
    def fourreau(s, nom, anneaux, mat, sauf=(), seul=None, haut=None, bas=None, u0=0.0, v0=None, detail=(), lisse=True, mats=None, **k):
        """Anneaux de même nombre de points : (points 3D n x 3), du haut vers le bas. Une facette par côté et par étage."""
        A = [np.array(a, float) for a in anneaux]; n = len(A[0]); out = []
        ref = max(A, key=lambda a: np.linalg.norm(np.roll(a, -1, 0) - a, axis=1).sum()); per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(ref, -1, 0) - ref, axis=1))]) + u0
        v = [0.0]
        for a, b in zip(A, A[1:]): v.append(v[-1] + np.linalg.norm(b - a, axis=1).mean())
        v = np.array(v) + (A[0][:, 1].mean() if v0 is None else v0)
        for i, (a, b) in enumerate(zip(A, A[1:])):
            for j in range(n):
                if j in sauf or (i, j) in sauf or (seul is not None and j not in seul and (i, j) not in seul): continue
                q = (j + 1) % n; p = [a[j], a[q], b[q], b[j]]
                m = (mats or {}).get((i, j), (mats or {}).get(j, mat))
                if np.linalg.norm(np.cross(p[1] - p[0], p[3] - p[0])) + np.linalg.norm(np.cross(p[3] - p[2], p[1] - p[2])) < 1e-6: continue
                out.append(s.F(f"{nom}_{i}_{j}", p, m, uc=[(per[j], v[i]), (per[j + 1], v[i]), (per[j + 1], v[i + 1]), (per[j], v[i + 1])], lisse=("=" + nom if lisse == "=" else nom if lisse else None), detail=(j in detail or (i, j) in detail) if not isinstance(detail, bool) else detail, **k))
        for bout, a, sens in ((haut, A[0], 1), (bas, A[-1], -1)):
            if bout: s.couvercle(f"{nom}_{'haut' if sens > 0 else 'bas'}", a, bout if isinstance(bout, str) else mat, sens, lisse="=" + nom if lisse == "=" else nom if lisse else None, **k)
        return out
    def couvercle(s, nom, a, mat, sens=1, **k):
        """Bouche un anneau (sens 1 : vu du dessus) en quadrilatères."""
        a = np.array(a, float); n = len(a); k.pop("uc", None)
        for i in range((n - 1) // 2):
            q = [a[i], a[i + 1], a[n - 2 - i], a[n - 1 - i]] if n - 2 - i != i + 1 else [a[i], a[i + 1], a[i + 1], a[n - 1 - i]]
            if sens > 0: q = [q[3], q[2], q[1], q[0]]
            try: s.F(f"{nom}_{i}", q, mat, **k)
            except SystemExit: pass
    def pave(s, nom, c, h, mat, r=0.25, R=None, faces="av ar g d h b", prim=True, detail=True, dev=0.3, k=0.0, haut=1.0, prof_=1.0, bas=1.0, lisse=None, **kw):
        """Boîte du jeu (centre c, demi-tailles h) et sa forme arrondie. haut/bas : largeur du haut/bas par rapport au milieu ; prof_ : profondeur en haut."""
        c = np.array(c, float); hx, hy, hz = h; R = np.eye(3) if R is None else np.array(R)
        def P(sx, sy, sz):
            kx = haut if sy < 0 else bas; z = sz * hz
            if sy < 0 and sz < 0: z = hz - 2 * hz * prof_
            return c + R @ np.array((sx * hx * kx, sy * hy, z))
        Q = {"av": [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)], "ar": [(1, -1, 1), (-1, -1, 1), (-1, 1, 1), (1, 1, 1)], "g": [(1, -1, -1), (1, -1, 1), (1, 1, 1), (1, 1, -1)],
             "d": [(-1, -1, 1), (-1, -1, -1), (-1, 1, -1), (-1, 1, 1)], "h": [(-1, -1, 1), (1, -1, 1), (1, -1, -1), (-1, -1, -1)], "b": [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)]}
        if prim:
            if haut != 1.0 or bas != 1.0: s.trap(c, (hx * haut, hx * bas, hy, hz), min(r, min(h) * 0.98), mat, R=R)
            else: s.boite(c, h, min(r, min(h) * 0.98), mat, R=R, k=k)
        m = min(r, min(h) * 0.9)
        for f in faces.split(): s.F(f"{nom}_{f}", [P(*q) for q in Q[f]], mat, detail=detail, dev=dev, base=-m, prof=m + 0.5, lisse=lisse, **kw)
        return s
    def tube(s, nom, a, b, r, mat, n=6, r2=None, bouts="", prim=True, detail=True, dev=0.25, tour=0.5, demi=None, arrondi=0.12, **k):
        """Cylindre à n pans entre deux points ; demi : (premier pan, nombre) pour n'en garder qu'une partie."""
        a, b = np.array(a, float), np.array(b, float); d = norm(b - a); r2 = r if r2 is None else r2
        x = np.cross(d, (0, 0, 1.0)); x = np.cross(d, (1.0, 0, 0)) if np.linalg.norm(x) < 0.1 else x; x = norm(x); z = np.cross(x, d); l = np.linalg.norm(b - a) / 2
        def an(c, rr): return np.array([c + rr * (x * math.cos(t) + z * math.sin(t)) for t in (2 * math.pi * (i - tour) / n for i in range(n))])
        A, B = an(a, r), an(b, r2); g = f"{nom}_t"; R = np.stack([x, d, z], 1)
        if prim: s.cone((a + b) / 2, r * 0.985, r2 * 0.985, l, arrondi, mat, R=R) if r != r2 else s.cyl((a + b) / 2, r * 0.985, l, mat, R=R, r=arrondi)
        for i in range(n):
            if demi and not (i - demi[0]) % n < demi[1]: continue
            j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]
            if -np.cross(q[1] - q[0], q[3] - q[0]) @ (q[0] + q[1] - 2 * a) < 0: q = [q[1], q[0], q[3], q[2]]
            s.F(f"{nom}_{i}", q, mat, lisse=g, detail=detail, dev=dev, base=-0.15 * r, prof=0.6 * r, **k)
        for bout, an_, c, sg in (("a", A, a, -1), ("b", B, b, 1)):
            if bout in bouts:
                q = an_ if np.cross(an_[1] - an_[0], an_[2] - an_[0]) @ (d * sg) < 0 else an_[::-1]
                m = len(q)
                for i in range((m - 1) // 2):
                    w = [q[i], q[i + 1], q[m - 2 - i], q[m - 1 - i]]
                    if m - 2 - i == i + 1: w = [q[i], q[i + 1], q[i + 1], q[m - 1 - i]]
                    try: s.F(f"{nom}_{bout}{i}", w, mat, detail=detail, dev=dev, base=-0.15, prof=0.4, **k)
                    except SystemExit: pass
        return s
    # ------------------------------------------------ formes détaillées (moulage)
    def _prim(s, typ, c, p, mat, R, op, k, rb):
        M = (np.eye(3) if R is None else np.array(R)).T; v = np.zeros(24, F); v[0], v[1], v[2], v[4:7], v[7:16], v[22], v[23] = typ, (2 if op == "-" else 1 if k > 0 else 0), s.t.m(mat) if mat else -1, c, M.ravel(), k, rb
        v[16:16 + len(p)] = p; s.prims.append((s.part, s.k, v)); return s
    def boite(s, c, h, r, mat, R=None, op="+", k=0.0): return s._prim(0, c, (*h, r), mat, R, op, k, float(np.linalg.norm(h)))
    def cyl(s, c, rad, h, mat, R=None, r=0.08, op="+", k=0.0): return s._prim(1, c, (rad, h, min(r, rad * .95, h * .95)), mat, R, op, k, math.hypot(rad, h))
    def ell(s, c, h, mat, R=None, op="+", k=0.0): return s._prim(2, c, h, mat, R, op, k, float(max(h)))
    def tore(s, c, R1, r, mat, R=None, plat=1.0, op="+", k=0.0): return s._prim(3, c, (R1, r, plat), mat, R, op, k, R1 + r * max(1, plat))
    def cone(s, c, r1, r2, h, r, mat, R=None, op="+", k=0.0): return s._prim(4, c, (r1, r2, h, min(r, r1 * .95, r2 * .95)), mat, R, op, k, math.hypot(max(r1, r2), h))
    def cintre(s, c, h, r, rayon, mat, R=None, op="+", k=0.0): return s._prim(5, c, (*h, r, rayon), mat, R, op, k, float(np.linalg.norm(h)) + 0.3 * h[0])
    def trap(s, c, h, r, mat, R=None, op="+", k=0.0): return s._prim(6, c, (*h, r), mat, R, op, k, math.sqrt(max(h[0], h[1]) ** 2 + h[2] ** 2 + h[3] ** 2))
    def axe(s, n): return repere(n)
    # ------------------------------------------------ placement sur l'étoffe
    def surface(s, cote, u, v, part=None):
        """Point et normale de la surface du jeu vue de « av ar g d h b » aux coordonnées (u, v) : (x, y) devant/derrière, (z, y) côtés, (x, z) dessus/dessous."""
        ax, sg = {"av": (2, -1), "ar": (2, 1), "g": (0, 1), "d": (0, -1), "h": (1, -1), "b": (1, 1)}[cote]
        o = np.zeros(3); o[ax] = sg * 60; o[[k for k in range(3) if k != ax]] = (u, v) if ax != 0 else (v, u)
        d = np.zeros(3); d[ax] = -sg; best = None
        for f in s.f:
            if f.part != (part or s.part) or f.detail: continue
            for a, b, c in ((0, 1, 2), (2, 3, 0)):
                e1, e2 = f.p[b] - f.p[a], f.p[c] - f.p[a]; h = np.cross(d, e2); det = e1 @ h
                if abs(det) < 1e-9: continue
                t = o - f.p[a]; uu = t @ h / det; q = np.cross(t, e1); vv = d @ q / det
                if uu < -1e-4 or vv < -1e-4 or uu + vv > 1 + 1e-4: continue
                l = e2 @ q / det
                if best is None or l < best[0]: best = (l, f.n)
        if best is None: raise SystemExit(f"{s.t.nom}/{s.nom} : rien sous {cote} {u} {v}")
        return o + d * best[0], best[1]
    def pose(s, cote, u, v, sort=0.0, tourne=0.0):
        """(centre, R) pour un détail posé sur la surface, avancé de « sort », tourné dans son plan."""
        c, n = s.surface(cote, u, v); R = repere(n, (0, -1, 0) if cote not in ("h", "b") else (0, 0, 1)); return c + n * sort, R @ rot(0, 0, tourne)
    def poche(s, cote, u, v, l, h, e, mat, rabat=None, r=0.22, bouton=None, tourne=0.0):
        """Poche plaquée (l x h, épaisseur e), rabat éventuel (hauteur), bouton."""
        c, R = s.pose(cote, u, v, 0, tourne); s.boite(c + R @ (0, 0, 0.0), (l / 2, h / 2, e), r, mat, R=R)
        if rabat:
            m, hr = (rabat if isinstance(rabat, tuple) else (mat, rabat)); q = c + R @ np.array((0, -h / 2 + hr / 2 - 0.12, -e * 0.55)); s.boite(q, (l / 2 + 0.1, hr / 2, e * 0.75), min(r, e * 0.7), m, R=R)
            if bouton: s.cyl(q + R @ np.array((0, hr * 0.18, -e * 0.75)), 0.2, 0.12, bouton, R=R @ rot(90), r=0.06)
        return s
    def bande(s, pts, larg, ep, mat, cote=None, n=None, r=0.06, points=None):
        """Sangle le long d'une ligne brisée 3D (posée sur la surface) ; n : normale imposée ; points : couleur du fil cousu sur les bords."""
        P = np.array(pts, float)
        for a, b in zip(P, P[1:]):
            d = b - a; l = np.linalg.norm(d)
            if l < 1e-6: continue
            d = d / l; m = np.array(n if n is not None else s.normale((a + b) / 2), float); m = norm(m - d * (m @ d)); x = np.cross(d, m); R = np.stack([x, d, -m] if np.linalg.det(np.stack([x, d, -m], 1)) > 0 else [-x, d, -m], 1)
            s.boite((a + b) / 2, (larg / 2, l / 2 + ep * 0.6, ep), min(r, ep * 0.9), mat, R=R)
            if points:
                for sg in (-1, 1): e = x * sg * (larg / 2 - 0.16) + m * ep; s.couture([a + e, b + e], 0.0, points, pas=0.42)
        return s
    def normale(s, p):
        best = min((f for f in s.f if f.part == s.part and not f.detail), key=lambda f: _dist(f, p)); return best.n
    def ceinture(s, anneau, larg, ep, mat, r=0.06, sauf=(), sort=0.0):
        """Sangle qui fait le tour d'un anneau (points 3D)."""
        A = np.array(anneau, float); n = len(A)
        for j in range(n):
            if j in sauf: continue
            a, b = A[j], A[(j + 1) % n]; d = norm(b - a); m = -np.cross(d, (0, 1.0, 0)); R = np.stack([d, (0, 1, 0), -m], 1); l = np.linalg.norm(b - a)
            s.boite((a + b) / 2 + m * sort, (l / 2 + ep * 0.45, larg / 2, ep), min(r, ep * 0.9), mat, R=R)
        return s
    def boucle(s, c, R, l, h, mat="plastique", e=0.16):
        """Boucle à clip (deux moitiés)."""
        s.boite(c, (l / 2, h / 2, e), 0.09, mat, R=R); s.boite(np.array(c) + R @ (0, 0, -e), (l * 0.16, h * 0.2, 0.06), 0.03, "noir", R=R, op="-"); s.boite(np.array(c) + R @ (l * 0.02, 0, -e), (0.035, h * 0.5, 0.06), 0.02, "noir", R=R, op="-"); return s
    def bouton(s, cote, u, v, r=0.22, mat="corne", sort=0.05):
        c, R = s.pose(cote, u, v, sort); s.cyl(c, r, 0.13, mat, R=R @ rot(90), r=0.06); return s
    def couture(s, pts, larg=0.07, fil=None, pas=0.45, ecart=0.0):
        """Sillon cousu ; fil : couleur du point (None : sillon seul) ; ecart : distance du fil au sillon."""
        P = np.array(pts, float); c = s.t.fil(fil)
        for a, b in zip(P, P[1:]):
            if np.linalg.norm(b - a) > 1e-6: s.cout.append((s.part, (*a, *b, larg, pas if fil else 0.0, ecart, c)))
        return s
    def sur_ligne(s, cote, pts, sort=0.0):
        """Ligne brisée (u, v) projetée sur la surface."""
        return [s.surface(cote, *p)[0] + s.surface(cote, *p)[1] * sort for p in pts]
    def decal(s, c, R, l, h, fn, prof=0.8):
        """Dessin projeté (écusson, bande, marquage) : fn(u, v) -> (couleur n x 3, opacité n), u et v de -1 à 1."""
        s.dec.append((s.part, np.array(c, float), np.array(R, float), l / 2, h / 2, fn, prof)); return s
    def mesure(s, part, a, b):
        """Pavé invisible (0 face) pour les mesures du jeu : débord du haut, intérieur du gilet, centre de la manche."""
        s.mes.setdefault(part, []).append((np.array(a, float), np.array(b, float))); return s

def _dist(f, p):
    d = abs((p - f.p[0]) @ f.n); q = p - ((p - f.p[0]) @ f.n) * f.n; lo, hi = f.p.min(0) - 0.05, f.p.max(0) + 0.05
    return d + np.linalg.norm(np.maximum(0, np.maximum(lo - q, q - hi)))

def rect(y, hx, hz, c=0.8, cx=0.0, cz=0.0, dy=None, hz2=None):
    """Anneau rectangulaire à coins coupés (8 points, 4 si c = 0) : face avant, coin avant gauche, flanc gauche, ..., coin avant droit. hz2 : profondeur du dos. dy(x, z) : hauteur variable."""
    zb = hz if hz2 is None else hz2
    if c <= 0: P = [(-hx, -hz), (hx, -hz), (hx, zb), (-hx, zb)]
    else:
        e, f = c if isinstance(c, tuple) else (c, c)
        P = [(-hx + e, -hz), (hx - e, -hz), (hx, -hz + f), (hx, zb - f), (hx - e, zb), (-hx + e, zb), (-hx, zb - f), (-hx, -hz + f)]
    return np.array([(x + cx, y + (dy(x, z) if dy else 0.0), z + cz) for x, z in P])
def rond(y, rx, rz, n=8, cx=0.0, cz=0.0, dy=None, carre=2.6):
    """Anneau arrondi (superellipse), côté 0 devant."""
    P = []
    for i in range(n):
        t = -math.pi / 2 + (i - 0.5) * 2 * math.pi / n; c, s = math.cos(t), math.sin(t); k = (abs(c) ** carre + abs(s) ** carre) ** (-1 / carre); P.append((c * k * rx, s * k * rz))
    return np.array([(x + cx, y + (dy(x, z) if dy else 0.0), z + cz) for x, z in P])
def tete(y, h=4.7, hz=None, c=None, cz=0.0, cx=0.0, dy=None, hz2=None):
    """Anneau autour de la tête (cube de 8) : coins coupés au plus juste, la peau ne dépasse jamais."""
    hz = h + .05 if hz is None else hz; m = 2 * min(h, hz, hz2 or hz) - 8.12; c = max(.15, m) if c is None else min(c, max(.15, m)) if y > -8.05 else c
    return rect(y, h, hz, c, cx, cz, dy, hz2)
