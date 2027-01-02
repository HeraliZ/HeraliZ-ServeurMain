"""Maillages : faces à quatre points, nappes découpées, boîtes, tubes ; lumière cuite dans la couleur des sommets ; découpe case par case ; fichier lu par le jeu.

Repère : 1 = un bloc ; x est, y haut, z sud. Coins d'une face : haut gauche, bas gauche, bas droite, haut droite, vus de devant."""
import math
import struct

import numpy as np
from numba import njit, prange

PLEIN, DECOUPE, VERRE, FIL = 0, 1, 2, 3          # opaque ; image découpée ; transparent ; découpé sans images réduites (grillage)


class Face:
    __slots__ = ("p", "uv", "tex", "dedans", "genre", "lumiere", "vc", "lum", "recul", "case", "nue")

    def __init__(self, p, uv, tex, dedans=False, genre=PLEIN, lumiere=False, nue=False):
        self.p, self.uv, self.tex = np.array(p, float), np.array(uv, float), tex
        self.dedans, self.genre, self.lumiere, self.nue = dedans, genre, lumiere, nue      # dedans : se voit d'une pièce ; nue : ne fait d'ombre à personne
        self.vc, self.lum, self.case = np.ones((4, 3)), np.zeros((4, 2)), None
        self.recul = .05                                                 # la lumière se mesure un peu en retrait des coins

    def normale(self):
        n = np.cross(self.p[2] - self.p[0], self.p[3] - self.p[1])
        return n / max(np.linalg.norm(n), 1e-12)

    def aire(self):
        return np.linalg.norm(np.cross(self.p[2] - self.p[0], self.p[3] - self.p[1])) / 2


class Modele:
    def __init__(self, tailles, maxi=2.9):
        """tailles : {image: (largeur, hauteur) en blocs} ; maxi : plus grande longueur d'une face"""
        self.maxi = maxi
        self.f, self.t, self.dedans, self.genre, self.lumiere, self.nue = [], tailles, False, PLEIN, False, False

    def face(self, p, uv, tex):
        self.f.append(Face(p, uv, tex, self.dedans, self.genre, self.lumiere, self.nue))
        return self.f[-1]

    def nappe(self, hg, bg, bd, hd, tex, u=0.0, v=0.0, lu=None, lv=None, nx=1, ny=1, trous=(), dos=False, miroir=False, cx=(), cy=()):
        """Surface à quatre coins, coupée en morceaux qui tiennent chacun dans l'image. u, v : départ dans l'image (blocs) ; lu, lv : longueur couverte (par défaut la vraie) ;
        nx, ny : morceaux au moins ; trous : (s0, t0, s1, t1) en blocs depuis le coin haut gauche ; cx, cy : coupes de plus ; dos : aussi vue de derrière."""
        hg, bg, bd, hd = (np.array(q, float) for q in (hg, bg, bd, hd))
        L, H = np.linalg.norm(bd - bg), np.linalg.norm(bg - hg)
        lu, lv = L if lu is None else lu, H if lv is None else lv
        TL, TH = self.t[tex]
        nx, ny = max(nx, math.ceil(L / self.maxi)), max(ny, math.ceil(H / self.maxi))

        def coupes(n, long, dep, lon_img, tuile, plus, trop):
            c = {round(long * i / n, 6) for i in range(n + 1)} | {round(q, 6) for q in plus if 0 < q < long} | {round(q, 6) for q in trop if 0 < q < long}
            if lon_img > 1e-9:
                k = math.ceil(dep / tuile + 1e-6)
                while k * tuile - dep < lon_img - 1e-6:
                    c.add(round((k * tuile - dep) * long / lon_img, 6))
                    k += 1
            c = sorted(c)
            return [q for i, q in enumerate(c) if i == 0 or q - c[i - 1] > 1e-4]
        xs = coupes(nx, L, u, lu, TL, cx, [q for t in trous for q in (t[0], t[2])])
        ys = coupes(ny, H, v, lv, TH, cy, [q for t in trous for q in (t[1], t[3])])

        def pt(s, t):
            a, b = s / L if L else 0, t / H if H else 0
            return (hg * (1 - a) + hd * a) * (1 - b) + (bg * (1 - a) + bd * a) * b
        out = []
        for x0, x1 in zip(xs[:-1], xs[1:]):
            for y0, y1 in zip(ys[:-1], ys[1:]):
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                if any(a < mx < c and b < my < d for a, b, c, d in trous):
                    continue
                ku, kv = lu / L if L else 0, lv / H if H else 0
                bu, bv = math.floor((u + mx * ku) / TL) * TL, math.floor((v + my * kv) / TH) * TH
                u0, u1, v0, v1 = u + x0 * ku - bu, u + x1 * ku - bu, v + y0 * kv - bv, v + y1 * kv - bv
                if miroir:
                    u0, u1 = TL - u0, TL - u1
                p, q = [pt(x0, y0), pt(x0, y1), pt(x1, y1), pt(x1, y0)], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
                out.append(self.face(p, q, tex))
                if dos:
                    out.append(self.face([p[3], p[2], p[1], p[0]], [q[3], q[2], q[1], q[0]], tex))
        return out

    def boite(self, lo, hi, tex, faces="onsehb", u=0.0, v=0.0, sur=None, **k):
        """Boîte droite. faces : o(uest) n s e h(aut) b(as). sur : {face: (image, u, v, lu, lv)} pour une face qui a son propre dessin."""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        C = {"s": ((x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)), "n": ((x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)),
             "e": ((x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)), "o": ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)),
             "h": ((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)), "b": ((x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1))}
        for f in faces:
            if sur and f in sur:
                t, a, b, c, d = sur[f]
                self.nappe(*C[f], t, a, b, c, d, **{q: w for q, w in k.items() if q not in ("lu", "lv")})
            else:
                self.nappe(*C[f], tex, u, v, **k)

    def barre(self, a, b, l, h, tex, faces="gdhb", haut=(0, 1, 0), u=0.0, v=0.0, lv=None, bouts=False, lu=None):
        """Barre de section l x h entre deux points ; faces : g(auche) d(roite) h(aut) b(as)."""
        a, b, up = np.array(a, float), np.array(b, float), np.array(haut, float)
        d = (b - a) / np.linalg.norm(b - a)
        r = np.cross(d, up)
        r /= np.linalg.norm(r)
        w = np.cross(r, d)
        c = lambda p, i, j: p + r * l / 2 * i + w * h / 2 * j  # noqa: E731
        Q = {"d": ((a, 1, 1), (a, 1, -1), (b, 1, -1), (b, 1, 1)), "g": ((b, -1, 1), (b, -1, -1), (a, -1, -1), (a, -1, 1)),
             "h": ((a, -1, 1), (a, 1, 1), (b, 1, 1), (b, -1, 1)), "b": ((a, 1, -1), (a, -1, -1), (b, -1, -1), (b, 1, -1))}
        for f in faces:
            self.nappe(*(c(*q) for q in Q[f]), tex, u, v, lu, lv)
        if bouts:
            self.nappe(c(b, 1, 1), c(b, 1, -1), c(b, -1, -1), c(b, -1, 1), tex, u, v, lv=lv)
            self.nappe(c(a, -1, 1), c(a, -1, -1), c(a, 1, -1), c(a, 1, 1), tex, u, v, lv=lv)

    def tube(self, a, b, r, n, tex, r2=None, lu=None, u=0.0, v=0.0, lv=None, dessus=None, dessous=None, tour=0.0, long=False):
        """Tube à n côtés de a (bas) vers b (haut) ; lu, lv : morceau d'image déroulé autour ; dessus : (image, u, v, taille) ; long : l'image court le long du tube (un nombre : la part d'image qu'elle couvre)."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(d, x)
        r2 = r if r2 is None else r2
        cer = lambda c, q: [c + (x * math.cos(2 * math.pi * i / n + tour) + y * math.sin(2 * math.pi * i / n + tour)) * q for i in range(n + 1)]  # noqa: E731
        A, Bb = cer(a, r), cer(b, r2)
        lu = self.t[tex][0] if lu is None else lu
        for i in range(n):
            if long:
                h = self.t[tex][1] / n
                self.nappe(A[i], A[i + 1], Bb[i + 1], Bb[i], tex, u, i * h, lu=long if long is not True else None, lv=h)
            else:
                self.nappe(Bb[i], A[i], A[i + 1], Bb[i + 1], tex, u + lu * i / n, v, lu / n, lv)
        for bout, P, s in ((dessus, Bb, 1), (dessous, A, -1)):
            if bout:
                t, cu, cv, k = bout
                uv = lambda i: (cu + k / 2 + k / 2 * math.cos(2 * math.pi * i / n), cv + k / 2 - k / 2 * math.sin(2 * math.pi * i / n))  # noqa: E731
                for i in range(0, n - 2, 2):
                    j = [0, i + 1, i + 2, min(i + 3, n - 1) if i + 3 < n else i + 2]
                    j = j if s > 0 else j[::-1]
                    self.face([P[q] for q in j], [uv(q) for q in j], t)

    def bouger(self, debut, R=None, d=(0, 0, 0), pivot=(0, 0, 0)):
        R, pivot = np.eye(3) if R is None else np.asarray(R), np.array(pivot, float)
        for f in self.f[debut:]:
            f.p = (f.p - pivot) @ R.T + pivot + np.array(d, float)


def rot(axe, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe])


# ------------------------------------------------------------------------------------------------ lumière cuite
@njit(cache=True, parallel=True)
def _rayons(P, N, A, E1, E2, D, R):
    """Pour chaque point : part de jour autour (creux sombres, portée R) et part de rayons qui sortent sans rien toucher."""
    n, k = len(P), len(D)
    jour, ciel = np.zeros(n), np.zeros(n)
    for i in prange(n):
        nx, ny, nz = N[i]
        # repère de la face
        if abs(nx) > .7:
            tx, ty, tz = -nz, 0.0, nx
        else:
            tx, ty, tz = 0.0, nz, -ny
        l = math.sqrt(tx * tx + ty * ty + tz * tz)
        tx, ty, tz = tx / l, ty / l, tz / l
        bx, by, bz = ny * tz - nz * ty, nz * tx - nx * tz, nx * ty - ny * tx
        s = c = 0.0
        for j in range(k):
            dx = tx * D[j, 0] + bx * D[j, 1] + nx * D[j, 2]
            dy = ty * D[j, 0] + by * D[j, 1] + ny * D[j, 2]
            dz = tz * D[j, 0] + bz * D[j, 1] + nz * D[j, 2]
            m = 1e9
            for q in range(len(A)):
                px, py, pz = dy * E2[q, 2] - dz * E2[q, 1], dz * E2[q, 0] - dx * E2[q, 2], dx * E2[q, 1] - dy * E2[q, 0]
                det = E1[q, 0] * px + E1[q, 1] * py + E1[q, 2] * pz
                if abs(det) < 1e-10:
                    continue
                sx, sy, sz = P[i, 0] - A[q, 0], P[i, 1] - A[q, 1], P[i, 2] - A[q, 2]
                u = (sx * px + sy * py + sz * pz) / det
                if u < 0 or u > 1:
                    continue
                qx, qy, qz = sy * E1[q, 2] - sz * E1[q, 1], sz * E1[q, 0] - sx * E1[q, 2], sx * E1[q, 1] - sy * E1[q, 0]
                v = (dx * qx + dy * qy + dz * qz) / det
                if v < 0 or u + v > 1:
                    continue
                t = (E2[q, 0] * qx + E2[q, 1] * qy + E2[q, 2] * qz) / det
                if 1e-4 < t < m:
                    m = t
            s += min(m / R, 1.0) ** .6
            if m > 1e8:
                c += 1
        jour[i], ciel[i] = s / k, c / k
    return jour, ciel


@njit(cache=True, parallel=True)
def _voit(P, Q, A, E1, E2):
    """Le point P[i] voit-il la lampe Q[j] ?"""
    out = np.ones((len(P), len(Q)))
    for i in prange(len(P)):
        for j in range(len(Q)):
            dx, dy, dz = Q[j, 0] - P[i, 0], Q[j, 1] - P[i, 1], Q[j, 2] - P[i, 2]
            for q in range(len(A)):
                px, py, pz = dy * E2[q, 2] - dz * E2[q, 1], dz * E2[q, 0] - dx * E2[q, 2], dx * E2[q, 1] - dy * E2[q, 0]
                det = E1[q, 0] * px + E1[q, 1] * py + E1[q, 2] * pz
                if abs(det) < 1e-10:
                    continue
                sx, sy, sz = P[i, 0] - A[q, 0], P[i, 1] - A[q, 1], P[i, 2] - A[q, 2]
                u = (sx * px + sy * py + sz * pz) / det
                if u < 0 or u > 1:
                    continue
                qx, qy, qz = sy * E1[q, 2] - sz * E1[q, 1], sz * E1[q, 0] - sx * E1[q, 2], sx * E1[q, 1] - sy * E1[q, 0]
                v = (dx * qx + dy * qy + dz * qz) / det
                if v < 0 or u + v > 1:
                    continue
                t = (E2[q, 0] * qx + E2[q, 1] * qy + E2[q, 2] * qz) / det
                if .001 < t < .97:
                    out[i, j] = 0
                    break
    return out


def triangles(faces):
    F = [f for f in faces if f.genre not in (VERRE, FIL) and not f.nue]
    p = np.array([f.p for f in F]) if F else np.zeros((0, 4, 3))
    t = np.concatenate([p[:, (0, 1, 2)], p[:, (0, 2, 3)]])
    t = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9]
    return t[:, 0].copy(), (t[:, 1] - t[:, 0]).copy(), (t[:, 2] - t[:, 0]).copy()


def directions(n=96):
    i = np.arange(n) + .5
    r, a = np.sqrt(i / n), i * math.pi * (3 - math.sqrt(5))
    return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(np.maximum(0, 1 - i / n))], 1)


def ombre_face(n):
    """Ombre des côtés d'un bloc dans le jeu, adoucie pour les faces de biais."""
    x, y, z = n
    return x * x * .6 + y * y * ((3 + y) / 4) + z * z * .8


def eclairer(faces, occulteurs, lampes=(), sol=True, chaud=(1.0, .93, .80), rayons=96):
    """Cuit la lumière dans les sommets. Dehors : creux sombres et côtés plus ou moins clairs, comme un bloc ; le jour vient du moteur. Dedans : flaques sous les lampes,
    coins sombres ; les lampes et le jour des fenêtres sont écrits dans le sommet (niveaux 0 à 15, pris au maximum avec ceux du moteur)."""
    F = [f for f in faces if not f.lumiere]
    for f in faces:
        if f.lumiere:
            f.vc[:], f.lum[:] = 1, 15
    if not F:
        return
    P, N = [], []
    for f in F:
        n, c = f.normale(), f.p.mean(0)
        for q in f.p:
            d = c - q
            P.append(q + d * min(.5, f.recul / max(np.linalg.norm(d), 1e-6)) + n * .004)
            N.append(n)
    P, N = np.array(P), np.array(N)
    A, E1, E2 = triangles(occulteurs)
    if sol:                                                              # le terrain, à y = 0
        g = np.array([[(-30, 0, -30), (-30, 0, 30), (30, 0, 30)], [(-30, 0, -30), (30, 0, 30), (30, 0, -30)]], float)
        A, E1, E2 = np.concatenate([A, g[:, 0]]), np.concatenate([E1, g[:, 1] - g[:, 0]]), np.concatenate([E2, g[:, 2] - g[:, 0]])
    jour, ciel = _rayons(P, N, A, E1, E2, directions(rayons), 1.6)
    Q = np.array([l[:3] for l in lampes], float).reshape(-1, 3)
    vu = _voit(P, Q, A, E1, E2) if len(Q) else np.zeros((len(P), 0))
    for i, f in enumerate(F):
        for j in range(4):
            k = i * 4 + j
            if f.dedans:
                d = Q - P[k]
                r = np.linalg.norm(d, axis=1)
                direct = float((vu[k] * np.maximum((d / r[:, None]) @ N[k], 0) / (1 + .22 * r * r)).sum())
                base = .30 + .42 * jour[k]
                f.vc[j] = np.clip(base + .62 * min(direct, 1.1), 0, 1.0) * (np.array(chaud) * .6 + .4)
                f.lum[j] = (min(13.0, 20 * math.sqrt(max(0, ciel[k]))), max(10.5, 14.6 - .55 * float(r.min())))
            else:
                f.vc[j] = ombre_face(N[k]) * (.34 + .66 * jour[k] ** .9)


# ------------------------------------------------------------------------------------------------ découpe et fichier
def decouper(faces, interdites, pieces, marge=1):
    """Chaque face va à la case d'air qu'elle regarde. interdites : cases qui portent déjà un autre bloc (meuble, boîtier) ou que la lumière n'atteint pas ; pieces : cases de
    l'intérieur. Une face ne s'écarte jamais de plus de marge blocs de sa case (un et quart de près), et ne change jamais de côté d'une paroi. Rend {case: [faces]}."""
    out = {}
    for f in faces:
        lo, hi, n = f.p.min(0), f.p.max(0), f.normale()
        c = f.p.mean(0) + n * .25
        a, b = np.ceil(hi - 1 - marge - 1e-6).astype(int), np.floor(lo + marge + 1e-6).astype(int)
        q = [(x, y, z) for x in range(a[0], b[0] + 1) for y in range(a[1], b[1] + 1) for z in range(a[2], b[2] + 1) if (x, y, z) not in interdites and ((x, y, z) in pieces) == f.dedans]
        if not q:
            raise SystemExit("aucune case pour la face %s %s (dedans %s)" % (lo.round(2), hi.round(2), f.dedans))
        f.case = min(q, key=lambda k: (round(sum((k[i] + .5 - c[i]) ** 2 for i in range(3)) + (0 if (np.array(k) + .5 - f.p.mean(0)) @ n > -.5 else 4), 4), k))
        out.setdefault(f.case, []).append(f)
    return out


MAGIE = 0x42415331                               # « BAS1 »


def ecrire(pieces, cote, lieux, tex="crac:block/bases"):
    """pieces : {nom: [faces de près, de loin, d'horizon]}, déjà découpées. Entiers gros-boutistes :
    magie, nom de la planche, nombre de pièces ; par pièce : nom, nombre de cases, puis par case x, y, z (octets signés) et le nombre de faces des trois versions ;
    nombre total de faces ; par face (64 octets) : genre (0 à 3 ; + 64 plein éclairage), normale (3 octets), puis par sommet x, y, z (1/2048 de bloc, repère de la case),
    u, v (1/65535 de la planche), rouge, vert, bleu (ombre comprise), puis la lumière écrite du sommet : ciel et lampes, un octet chacun, au 1/16 de niveau."""
    texte = lambda s: struct.pack(">H", len(s.encode())) + s.encode()  # noqa: E731
    tete, corps, total = [struct.pack(">I", MAGIE), texte(tex), struct.pack(">H", len(pieces))], [], 0
    for nom, v in pieces.items():
        cases = sorted({f.case for l in v for f in l}, key=lambda c: (c[1], c[2], c[0]))
        tete.append(texte(nom) + struct.pack(">H", len(cases)))
        for c in cases:
            l3 = [[f for f in l if f.case == c] for l in v]
            tete.append(struct.pack(">3b3H", *c, *(len(l) for l in l3)))
            for l in l3:
                for f in l:
                    n = np.trunc(f.normale() * 127).astype(int)
                    o = [struct.pack(">B3b", f.genre + (64 if f.lumiere else 0), *n)]
                    x0, y0, tl, th, d = lieux[f.tex]
                    for i in range(4):
                        p = np.round((f.p[i] - c) * 2048).astype(int)
                        u, w = (x0 + f.uv[i][0] * d) / cote, (y0 + f.uv[i][1] * d) / cote
                        o.append(struct.pack(">3h2H3B2B", *p, int(round(u * 65535)), int(round(w * 65535)), *(np.clip(f.vc[i], 0, 1) * 255 + .5).astype(int), *(np.clip(f.lum[i], 0, 15) * 16 + .5).astype(int)))
                    corps.append(b"".join(o))
                    total += 1
    return b"".join(tete) + struct.pack(">I", total) + b"".join(corps)


def lire(b):
    """{nom: {case: [tableaux des trois versions]}} ; chaque tableau : dict p, uv, vc, lum, genre, normale."""
    o = 0

    def pr(f):
        nonlocal o
        r = struct.unpack_from(">" + f, b, o)
        o += struct.calcsize(">" + f)
        return r

    def texte():
        nonlocal o
        n = pr("H")[0]
        o += n
        return b[o - n:o].decode()
    assert pr("I")[0] == MAGIE
    tex, out, n = texte(), {}, 0
    for _ in range(pr("H")[0]):
        nom, l = texte(), []
        for _ in range(pr("H")[0]):
            r = pr("3b3H")
            l.append((r[:3], r[3:]))
        out[nom] = l
    total = pr("I")[0]
    t = np.dtype([("genre", "u1"), ("n", "i1", 3), ("s", [("p", ">i2", 3), ("uv", ">u2", 2), ("vc", "u1", 3), ("lum", "u1", 2)], 4)])
    d = np.frombuffer(b, t, total, o)
    assert o + total * t.itemsize == len(b), "fichier incomplet"
    for nom, l in out.items():
        m = {}
        for c, k in l:
            v = []
            for q in k:
                s = d[n:n + q]
                v.append(dict(p=s["s"]["p"].astype(float) / 2048 + np.array(c), uv=s["s"]["uv"].astype(float) / 65535, vc=s["s"]["vc"].astype(float) / 255, lum=s["s"]["lum"].astype(float) / 16,
                              genre=s["genre"] & 63, lumiere=(s["genre"] & 64) > 0, n=s["n"].astype(float) / 127))
                n += q
            m[c] = v
        out[nom] = m
    return tex, out
