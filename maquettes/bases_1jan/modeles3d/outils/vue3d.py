"""Aperçu des modèles 3D des bases, au plus près du jeu : triangles texturés au point près (images réduites de loin), couleur des sommets, une lumière par case comme le moteur
de Minecraft (ciel et lampes, arrêtés par les parois), lumière propre des sommets prise au maximum, verre dessiné après le reste. Aucune ombre ajoutée à l'image : ce qui
se voit ici est dans les fichiers.

    m = Maillage() ; m.volume(v) ; m.ajouter(...) ; image(m, oeil, lacet, tangage, L, H)"""
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "outils"))
from commun import AP, B, Image, Volume  # noqa: E402,F401
from numba import njit, prange  # noqa: E402
from rendu import scene as Sc, modeles as Mo  # noqa: E402

COTES = ((0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0))               # bas, haut, nord, sud, ouest, est


@njit(cache=True)
def _baigner(l, opaque, murs, absorbe):
    """Étale la lumière de case en case : un niveau de moins par case (plus si elle absorbe), rien à travers une case pleine ni une paroi entière (murs : un bit par côté)."""
    dx, dy, dz = (0, 0, 0, 0, -1, 1), (-1, 1, 0, 0, 0, 0), (0, 0, -1, 1, 0, 0)
    Y, Z, X = l.shape
    q = [(0, 0, 0)]
    q.pop()
    for y in range(Y):
        for z in range(Z):
            for x in range(X):
                if l[y, z, x] > 1:
                    q.append((y, z, x))
    i = 0
    while i < len(q):
        y, z, x = q[i]
        i += 1
        v = l[y, z, x]
        for c in range(6):
            b, e, a = y + dy[c], z + dz[c], x + dx[c]
            if b < 0 or e < 0 or a < 0 or b >= Y or e >= Z or a >= X or opaque[b, e, a]:
                continue
            if murs[y, z, x] >> c & 1 or murs[b, e, a] >> (c ^ 1) & 1:
                continue
            w = v - absorbe[b, e, a]
            if l[b, e, a] < w:
                l[b, e, a] = w
                if w > 1:
                    q.append((b, e, a))
    return l


class Maillage:
    """Coordonnées en blocs. Grille de lumière : org, puis [y, z, x]."""

    def __init__(self, org=(-40, -1, -40), taille=(90, 24, 90)):
        self.org = np.array(org)
        X, Y, Z = taille
        self.opaque = np.zeros((Y, Z, X), bool)
        self.murs = np.zeros((Y, Z, X), np.uint8)
        self.lampes, self.absorbe = np.zeros((Y, Z, X), np.uint8), np.ones((Y, Z, X), np.int64)
        self.tex, self.ids, self.lots = [], {}, []
        self.lum = None

    # -------------------------------------------------------------- images
    def image(self, cle, a=None):
        if cle not in self.ids:
            if a is None:
                t = AP.pile().texture(cle)
                a = t[0] if t else np.full((16, 16, 4), 255, np.uint8)
            self.ids[cle] = len(self.tex)
            self.tex.append(Sc.mips(np.asarray(a), 4, cle))
        return self.ids[cle]

    def i(self, c):
        return tuple((np.asarray(c) - self.org)[[1, 2, 0]])

    def ajouter(self, p, uv, vc, tex, case, couche=0, lum=None, plein=False, normale=None, mip=True):
        """p (n, 4, 3) ; uv (n, 4, 2) en parts d'image ; vc (n, 4, 3) ombre comprise ; case (n, 3) : celle dont la face prend la lumière ; lum (n, 4, 2) : ciel et lampes des sommets."""
        n = len(p)
        if n:
            z = np.zeros((n, 4, 2)) if lum is None else np.asarray(lum, float)
            self.lots.append((np.asarray(p, float), np.asarray(uv, float), np.broadcast_to(vc, (n, 4, 3)).astype(float), np.full(n, tex), np.asarray(case, int).reshape(n, 3), np.full(n, couche), z,
                              np.broadcast_to(plein, n).copy(), np.full(n, mip)))

    # -------------------------------------------------------------- blocs du serveur
    def volume(self, v, dec=(0, 0, 0)):
        """Pose un Volume (blocs et modèles du serveur) ; son sol (y 0) va en y dec[1]."""
        a, plein = v.a, {}
        for i in np.unique(a):
            k = B.NOMS[i]
            if k:
                plein[int(i)] = k
        self.blocs({(int(x) + dec[0], int(y) - v.cave + dec[1], int(z) + dec[2]): plein[int(a[y, z, x])] for y, z, x in np.argwhere(a != 0) if int(a[y, z, x]) in plein})

    def blocs(self, d):
        """{(x, y, z): état} ; teintes de l'herbe et des feuilles comme dans la plaine."""
        P, ombre, cubes, qs = AP.pile(), (0.5, 1.0, 0.8, 0.8, 0.6, 0.6), {}, {}
        sc = Sc.Scene.__new__(Sc.Scene)
        sc.pile, sc.biome = P, "minecraft:plains"
        T = sc.teintes()
        for k in set(d.values()):
            if k in AP.SANS or k.split("[")[0] in AP.SANS:
                continue
            l = AP._variantes(P, k)
            lots = [l[0][j][1] for j in range(len(l[0]))] if len(l) == 1 else None
            lots = [[v] for v in lots] if lots else [[part[0][1] for part in l]]
            qs[k] = [[q for v in vv for q in AP._cuire(P, v["model"], v.get("x", 0), v.get("y", 0), v.get("uvlock", False), brut=True)] for vv in lots]
            court = k.split(":")[1].split("[")[0]
            cubes[k] = bool(qs[k]) and Mo.est_cube(qs[k][0]) and "leaves" not in court and not any(m in court for m in Sc.AJOURES)
        for c, k in d.items():
            if cubes.get(k):
                self.opaque[self.i(c)] = True
        out = {}
        for c, k in d.items():
            court = k.split(":")[1].split("[")[0]
            pr = Sc.proprietes(k.split("#")[0])[1]
            e = Sc.EMISSION.get(court, 0) if k.startswith("minecraft") else 13 if any(m in court for m in Sc.LAMPES) else 0
            self.lampes[self.i(c)] = max(self.lampes[self.i(c)], 0 if pr.get("lit") == "false" else int(pr.get("level", 15)) if court == "light" else e)
            if k not in qs or not qs[k]:
                continue
            l = qs[k]
            for q in l[(c[0] * 7 + c[1] * 13 + c[2] * 31) % len(l)]:
                f = Sc.IDF[q.face]
                vers = np.array(c) + COTES[f]
                if q.cull and self.dedans(vers) and self.opaque[self.i(vers)]:
                    continue
                x, y, z = q.n
                droit = np.abs(q.n).max() > 0.9999
                sh = 1.0 if not q.shade else ombre[f] if droit else min(x * x * .6 + y * y * ((3 + y) / 4) + z * z * .8, 1)
                col = np.array(AP.COUL[q.teinte - 1000]) if q.teinte >= 1000 else T[Sc._teinte(court, q.teinte)]
                couche = 1 if str(q.rt).endswith("translucent") else 0
                au_bord = droit and np.allclose(q.p[:, (1, 1, 2, 2, 0, 0)[f]], float(f in (1, 3, 5)), atol=1e-3)
                out.setdefault((q.tex, couche, bool(q.em)), []).append((q.p + c, q.uv, np.tile(col * sh, (4, 1)), vers if au_bord else c))
        for (t, couche, em), l in out.items():
            p, uv, vc, ca = (np.array([r[j] for r in l]) for j in range(4))
            self.ajouter(p, uv, vc, self.image(t), ca, couche, None, em)

    def dedans(self, c):
        q = np.asarray(c) - self.org
        return (q >= 0).all() and q[0] < self.opaque.shape[2] and q[1] < self.opaque.shape[0] and q[2] < self.opaque.shape[1]

    # -------------------------------------------------------------- lumière
    def eclairer(self):
        Y = self.opaque.shape[0]
        ciel = np.zeros(self.opaque.shape, np.int64)
        ouvert = np.ones(self.opaque.shape[1:], bool)
        for y in range(Y - 1, -1, -1):
            ouvert = ouvert & ~self.opaque[y] & (self.murs[y] >> 1 & 1 == 0)
            ciel[y] = np.where(ouvert, 15, 0)
            ouvert = ouvert & (self.murs[y] & 1 == 0)
        self.lum = (_baigner(ciel, self.opaque, self.murs, self.absorbe), _baigner(self.lampes.astype(np.int64), self.opaque, self.murs, self.absorbe))
        return self


@njit(cache=True)
def _tex(td, off, w, h, u, v):
    i, j = int(math.floor(u * w)), int(math.floor(v * h))
    i, j = min(max(i, 0), w - 1), min(max(j, 0), h - 1)
    return td[off + j * w + i]


@njit(cache=True, parallel=True)
def _peindre(tri, att, tid, mip, td, off, tw, th, tn, carte, img, prof, ordre, verre, ss):
    """tri (n, 3, 3) : x, y écran, 1/w ; att (n, 3, 7) : u, v, r, v, b, ciel, lampes."""
    H, L = prof.shape
    N = 64
    for b in prange(N):
        y0, y1 = H * b // N, H * (b + 1) // N
        for o in range(len(ordre)):
            t = ordre[o]
            ax, ay, aw = tri[t, 0]
            bx, by, bw = tri[t, 1]
            cx, cy, cw = tri[t, 2]
            ymi, yma = max(y0, int(math.floor(min(ay, by, cy)))), min(y1 - 1, int(math.ceil(max(ay, by, cy))))
            if ymi > yma:
                continue
            det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(det) < 1e-9:
                continue
            xmi, xma = max(0, int(math.floor(min(ax, bx, cx)))), min(L - 1, int(math.ceil(max(ax, bx, cx))))
            # pentes à l'écran de 1/w, u/w, v/w
            q = np.empty((3, 9))
            for k, w in enumerate((aw, bw, cw)):
                q[k, 0] = w
                for m in range(7):
                    q[k, 1 + m] = att[t, k, m] * w
                q[k, 8] = 0
            i1, i2 = 1 / det, tid[t]
            gx, gy = np.empty(9), np.empty(9)
            for m in range(9):
                d1, d2 = q[1, m] - q[0, m], q[2, m] - q[0, m]
                gx[m] = (d1 * (cy - ay) - d2 * (by - ay)) * i1
                gy[m] = (d2 * (bx - ax) - d1 * (cx - ax)) * i1
            W, Ht = tw[i2], th[i2]
            for y in range(ymi, yma + 1):
                py = y + 0.5
                for x in range(xmi, xma + 1):
                    px = x + 0.5
                    l1 = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) * i1
                    l2 = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) * i1
                    if l1 < -1e-7 or l2 < -1e-7 or l1 + l2 > 1 + 1e-7:
                        continue
                    w = q[0, 0] + gx[0] * (px - ax) + gy[0] * (py - ay)
                    if w <= prof[y, x] * (1 + 1e-6) + 1e-9:
                        continue
                    z = 1 / w
                    u = (q[0, 1] + gx[1] * (px - ax) + gy[1] * (py - ay)) * z
                    v = (q[0, 2] + gx[2] * (px - ax) + gy[2] * (py - ay)) * z
                    ux, uy = (gx[1] - u * gx[0]) * z * W, (gy[1] - u * gy[0]) * z * W
                    vx, vy = (gx[2] - v * gx[0]) * z * Ht, (gy[2] - v * gy[0]) * z * Ht
                    r = max(math.hypot(ux, vx), math.hypot(uy, vy)) * ss
                    lod = min(max(math.log2(max(r, 1e-9)), 0.0), tn[i2] - 1.0) if mip[t] else 0.0
                    n = int(lod)
                    f = lod - n
                    c = _tex(td, off[i2, n], W >> n, Ht >> n, u, v).astype(np.float64)
                    if f > 0 and n + 1 < tn[i2]:
                        c = c * (1 - f) + _tex(td, off[i2, n + 1], W >> (n + 1), Ht >> (n + 1), u, v) * f
                    if c[3] < (0.01 if verre else 0.1):
                        continue
                    ci = min(max((q[0, 6] + gx[6] * (px - ax) + gy[6] * (py - ay)) * z, 0.0), 15.0)
                    la = min(max((q[0, 7] + gx[7] * (px - ax) + gy[7] * (py - ay)) * z, 0.0), 15.0)
                    i, j = min(int(ci), 14), min(int(la), 14)
                    fi, fj = ci - i, la - j
                    a = c[3] if verre else 1.0
                    for m in range(3):
                        e = (carte[i, j, m] * (1 - fj) + carte[i, j + 1, m] * fj) * (1 - fi) + (carte[i + 1, j, m] * (1 - fj) + carte[i + 1, j + 1, m] * fj) * fi
                        s = min(c[m] * (q[0, 3 + m] + gx[3 + m] * (px - ax) + gy[3 + m] * (py - ay)) * z, 1.0) * e
                        img[y, x, m] = img[y, x, m] * (1 - a) + s * a
                    if not verre:
                        prof[y, x] = w


def image(m, oeil, lacet, tangage, L=1600, H=900, champ=70.0, heure=6000, ss=2, nuages=False, fond=None):
    """Image du jeu depuis oeil ; lacet et tangage de Minecraft. heure 18000 : minuit."""
    if m.lum is None:
        m.eclairer()
    h = Sc.Heure(heure)
    a, b = math.radians(lacet), math.radians(tangage)
    av = np.array([-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)])
    dr = np.array([-math.cos(a), 0.0, -math.sin(a)])
    ht = np.cross(dr, av)
    ty = math.tan(math.radians(champ) / 2)
    l, k = L * ss, H * ss
    f = k / 2 / ty
    p, uv, vc, tex, ca, co, lu, pl, mi = (np.concatenate([q[j] for q in m.lots]) for j in range(9))
    c = np.clip(ca - m.org, 0, np.array(m.opaque.shape)[[2, 0, 1]] - 1)
    li = np.stack([m.lum[0][c[:, 1], c[:, 2], c[:, 0]], m.lum[1][c[:, 1], c[:, 2], c[:, 0]]], 1)[:, None, :].astype(float)
    lu = np.where(pl[:, None, None], 15.0, np.maximum(lu, li))
    q = p - np.array(oeil, float)
    cam = np.stack([q @ dr, q @ ht, q @ av], -1)
    att = np.concatenate([uv, vc, lu], -1)
    T = np.concatenate([np.stack([cam[:, i] for i in t], 1) for t in ((0, 1, 2), (0, 2, 3))])
    A = np.concatenate([np.stack([att[:, i] for i in t], 1) for t in ((0, 1, 2), (0, 2, 3))])
    tid, cou, mi = np.concatenate([tex, tex]), np.concatenate([co, co]), np.concatenate([mi, mi])
    # faces vues de dos retirées, comme dans le jeu ; coupe devant l'oeil
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    face = (n * T[:, 0]).sum(1) > 0                                    # (repère de la caméra : gauche)
    face &= (np.abs(n).sum(1) > 1e-12) & (T[..., 2].max(1) > 0.05)
    T, A, tid, cou, mi = T[face], A[face], tid[face], cou[face], mi[face]
    pres = T[..., 2].min(1) < 0.05
    TT, AA, II = [T[~pres]], [A[~pres]], [np.flatnonzero(~pres)]
    for i in np.flatnonzero(pres):
        s, d = list(T[i]), list(A[i])
        S, D = [], []
        for j in range(3):
            g = (j + 1) % 3
            if s[j][2] >= 0.05:
                S.append(s[j])
                D.append(d[j])
            if (s[j][2] >= 0.05) != (s[g][2] >= 0.05):
                r = (0.05 - s[j][2]) / (s[g][2] - s[j][2])
                S.append(s[j] + (s[g] - s[j]) * r)
                D.append(d[j] + (d[g] - d[j]) * r)
        for j in range(1, len(S) - 1):
            TT.append(np.array([[S[0], S[j], S[j + 1]]]))
            AA.append(np.array([[D[0], D[j], D[j + 1]]]))
            II.append(np.array([i]))
    T, A, I = np.concatenate(TT), np.concatenate(AA), np.concatenate(II)
    tid, cou, mi = tid[I], cou[I], mi[I]
    w = 1 / T[..., 2]
    tri = np.stack([l / 2 + T[..., 0] * f * w, k / 2 - T[..., 1] * f * w, w], -1)
    vu = (tri[..., 0].max(1) > 0) & (tri[..., 0].min(1) < l) & (tri[..., 1].max(1) > 0) & (tri[..., 1].min(1) < k)
    tn = np.array([len(t) for t in m.tex])
    off, lot, o = np.zeros((len(m.tex), 8), np.int64), [], 0
    for i, t in enumerate(m.tex):
        for j, e in enumerate(t):
            off[i, j] = o
            lot.append(e.reshape(-1, 4))
            o += e.shape[0] * e.shape[1]
    td = np.concatenate(lot).astype(np.float32) / 255
    jj, ii = np.mgrid[0:H, 0:L]
    if fond is None:
        D = av + ((2 * (ii + .5) / L - 1) * ty * L / H)[..., None] * dr + ((1 - 2 * (jj + .5) / H) * ty)[..., None] * ht
        D /= np.linalg.norm(D, axis=-1, keepdims=True)
        fog = h.brouillard("minecraft:plains", 9)
        im = np.repeat(np.repeat(Sc.ciel(D, h, "minecraft:plains", 9, fog, oeil, AP.pile(), nuages), ss, 0), ss, 1).astype(np.float64).copy()
    else:
        im = np.ones((k, l, 3)) * np.array(fond, float)
    prof = np.zeros((k, l))
    tw, th = (np.array([t[0].shape[j] for t in m.tex]) for j in (1, 0))
    carte = h.lumiere()
    x = np.flatnonzero(vu & (cou == 0))
    x = x[np.argsort(T[x, :, 2].min(1))]
    _peindre(tri, A, tid, mi, td, off, tw, th, tn, carte, im, prof, x, False, ss)
    x = np.flatnonzero(vu & (cou == 1))
    x = x[np.argsort(-T[x, :, 2].mean(1))]
    if len(x):
        _peindre(tri, A, tid, mi, td, off, tw, th, tn, carte, im, prof, x, True, ss)
    im = im.reshape(H, ss, L, ss, 3).mean((1, 3))
    return Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), "RGB")
