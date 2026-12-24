#!/usr/bin/env python3
"""Peinture des textures : chaque point de texture connaît sa place en 3D ; matières calculées (acier brossé, laiton, bois
photographié CC0), ombres douces des creux calculées sur le modèle (cartes de profondeur dans 96 directions)."""
import os
from pathlib import Path

os.environ.setdefault("LP_NUM_THREADS", "2")
import moderngl
import numpy as np
from PIL import Image

# photos CC0 d'ambientCG (une matière par sous-dossier, 1K JPG) : seule Wood060 sert ici, pour le bois du Kukri
MATIERES = Path(os.environ.get("HERALIZ_MATIERES", "matieres"))


# ------------------------------------------------------------------ bruits


def _hash(ix, iy, iz, graine):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + graine * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def bruit(p, graine=0):
    """Bruit de valeur lissé, 0..1 ; p : (n, 1 à 3)."""
    p = np.asarray(p, float)
    if p.ndim == 1:
        p = p[:, None]
    q = np.zeros((len(p), 3))
    q[:, :p.shape[1]] = p
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    i = i.astype(np.int64)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, graine)
    return out


def fbm(p, octaves=4, graine=0, gain=0.5):
    p = np.asarray(p, float)
    a, s, t = 1.0, 0.0, 0.0
    for k in range(octaves):
        s = s + a * bruit(p * 2.0 ** k + 17.3 * k, graine + k * 31)
        t += a
        a *= gain
    return s / t


def marche(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def melange(a, b, t):
    t = np.asarray(t)
    return a * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]


class Photo:
    """Photo de matière lue à l'échelle voulue (points de texture par unité), déjà lissée pour ne pas scintiller."""

    def __init__(self, nom, unites, px, suffixe="Color"):
        f = next((MATIERES / nom).glob("*_%s.jpg" % suffixe))
        im = Image.open(f).convert("RGB")
        n = max(8, int(round(unites * px * 1.3)))
        self.a = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32)
        self.n, self.u = n, unites

    def __call__(self, u, v):
        x = (np.asarray(u) / self.u % 1.0) * self.n - 0.5
        y = (np.asarray(v) / self.u % 1.0) * self.n - 0.5
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = (x - x0)[..., None], (y - y0)[..., None]
        g = lambda i, j: self.a[j % self.n, i % self.n]
        return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy


# ------------------------------------------------------------------ acier


def acier(base, a, w, graine=0, force=1.0, freq=13.0):
    """Acier brossé le long de a ; w en travers (unités)."""
    fin = bruit(np.stack([a * 0.75, w * freq], 1), graine) - 0.5
    fin2 = bruit(np.stack([a * 0.22 + 9, w * freq * 0.62], 1), graine + 7) - 0.5
    gros = fbm(np.stack([a * 0.42, w * 0.9], 1), 3, graine + 3) - 0.5
    k = 1 + force * (0.115 * fin + 0.085 * fin2 + 0.16 * gros)
    return np.asarray(base, float)[None] * k[:, None]


def rayures(q, n, graine, long_=(0.4, 1.6), larg=0.022, biais=0.5, zone=None):
    """Fines rayures : +1 / -1 près de quelques segments au hasard."""
    r = np.random.default_rng(graine)
    lo, hi = q.min(0), q.max(0)
    out = np.zeros(len(q))
    for _ in range(n):
        p = q[r.integers(len(q))]
        a = r.normal(-0.45, biais)
        u = np.array([np.cos(a), np.sin(a)])
        l = r.uniform(*long_)
        d = q - p
        t = d @ u
        e = np.abs(d @ np.array([-u[1], u[0]]))
        f = (np.abs(t) < l / 2) * np.clip(1 - e / larg, 0, 1) * (1 - (2 * t / l) ** 2).clip(0)
        out += f * r.choice([-0.7, 1.0]) * r.uniform(0.4, 1)
    return np.clip(out, -1, 1)


# ------------------------------------------------------------------ ombres des creux


class Ombres:
    """Part de ciel vue par chaque point (0 à 1), pondérée par le cosinus ; et éclairement doux d'une direction."""

    def __init__(self, quads, uvs, alpha, n=1024):
        """quads : [(4 points)] du modèle entier dans le repère de la lame ; uvs, alpha : découpe par la transparence."""
        self.ctx = moderngl.create_standalone_context(backend="egl", require=330)
        c = self.ctx
        c.__enter__()
        v, w = [], []
        for q, t in zip(quads, uvs):
            for i in (0, 1, 2, 0, 2, 3):
                v.append(q[i])
                w.append(t[i])
        v, w = np.array(v, np.float32), np.array(w, np.float32)
        self.prog = c.program(vertex_shader="#version 330\nuniform mat4 M; in vec3 p; in vec2 t; out vec2 u; void main(){ u = t; gl_Position = M * vec4(p,1.0); }",
                              fragment_shader="#version 330\nuniform sampler2D A; in vec2 u; out float o; void main(){ if (texture(A, u).r < 0.5) discard; o = gl_FragCoord.z; }")
        self.vao = c.vertex_array(self.prog, [(c.buffer(np.concatenate([v, w], 1).tobytes()), "3f 2f", "p", "t")])
        self.talpha = c.texture((alpha.shape[1], alpha.shape[0]), 1, np.ascontiguousarray(alpha).tobytes())
        self.talpha.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.n = n
        self.tex = c.texture((n, n), 1, dtype="f4")
        self.fbo = c.framebuffer([self.tex], c.depth_texture((n, n)))
        self.centre = (v.min(0) + v.max(0)) / 2
        self.r = float(np.linalg.norm(v - self.centre, axis=1).max()) * 1.01

    def visible(self, d, P, N, biais=0.03):
        """1 où le point voit la direction d."""
        self.ctx.__enter__()
        d = np.asarray(d, float) / np.linalg.norm(d)
        a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
        x = np.cross(a, d)
        x /= np.linalg.norm(x)
        y = np.cross(d, x)
        m = np.eye(4)
        m[0, :3], m[1, :3], m[2, :3] = x / self.r, y / self.r, -d / self.r
        m[:3, 3] = -m[:3, :3] @ self.centre
        self.fbo.use()
        self.ctx.viewport = (0, 0, self.n, self.n)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.CULL_FACE)
        self.fbo.clear(1.0, depth=1.0)
        self.prog["M"].write(m.T.astype(np.float32).tobytes())
        self.talpha.use(0)
        self.vao.render(moderngl.TRIANGLES)
        z = np.frombuffer(self.tex.read(), np.float32).reshape(self.n, self.n)
        q = P + N * biais
        h = (m[:3, :3] @ q.T).T + m[:3, 3]
        ix = np.clip(((h[:, 0] + 1) / 2 * self.n).astype(int), 0, self.n - 1)
        iy = np.clip(((h[:, 1] + 1) / 2 * self.n).astype(int), 0, self.n - 1)
        prof = (h[:, 2] + 1) / 2
        return prof <= z[iy, ix] + 0.004 / self.r

    def ciel(self, P, N, n=96, portee=None):
        s = np.zeros(len(P))
        t = np.zeros(len(P))
        for i in range(n):
            f = (i + 0.5) / n
            ph = i * 2.399963
            z = 1 - 2 * f
            r = np.sqrt(1 - z * z)
            d = np.array([r * np.cos(ph), r * np.sin(ph), z])
            c = np.maximum(0, N @ d)
            v = self.visible(d, P, N)
            s += c * v
            t += c
        return s / np.maximum(t, 1e-6)


# ------------------------------------------------------------------ toile


class Toile:
    """Tous les points de texture d'un modèle, à plat, avec leur zone ; rassemble la couleur puis l'écrit dans l'image."""

    def __init__(self, F):
        self.F = F
        self.L = F.points()
        self.zone, self.bords = [], []
        P, N, Z, A, UV, T1, T2, B0 = [], [], [], [], [], [], [], []
        self.idx = {}
        n = 0
        for k, (u, v, w, h, zone, q, nl, p, nv, cube) in enumerate(self.L):
            m = w * h
            P.append(q.reshape(-1, 3))
            N.append(np.repeat(nl[None], m, 0))
            uu, vv = np.meshgrid(np.arange(w), np.arange(h))
            A.append(np.stack([(uu.ravel() + 0.5) / w, (vv.ravel() + 0.5) / h], 1))
            B0.append(np.repeat(np.array([[w / F.px, h / F.px]]), m, 0))
            self.idx.setdefault(zone, []).append(np.arange(n, n + m))
            n += m
        self.P, self.N, self.A, self.D = np.concatenate(P), np.concatenate(N), np.concatenate(A), np.concatenate(B0)
        self.idx = {z: np.concatenate(v) for z, v in self.idx.items()}
        self.C = np.zeros((n, 3))
        self.alpha = np.ones(n, bool)
        self.eclat = np.zeros(n)        # 0 : mat ; 1 : acier poli (écrit dans la transparence, de 1,0 à 0,5)
        i = 0
        for (u, v, w, h, zone, q, nl, p, nv, cube), (_, f, _, _) in zip(self.L, F.faces):
            m = (cube.get("masque_faces") or {}).get(f) or cube.get("masque")
            if m is not None:
                self.alpha[i:i + w * h] = m(q).ravel()
            i += w * h
        self.n = n

    def zones(self, *noms):
        return np.concatenate([self.idx[z] for z in noms if z in self.idx]) if any(z in self.idx for z in noms) else np.zeros(0, int)

    def ombres(self, n=96, separer=None):
        """Ombres des creux ; separer(cube) : pièces calculées à part (elles ne font pas d'ombre sur le reste)."""
        U = self.F.cote
        alpha = self.image()[..., 3]
        self.ao = np.ones(self.n)
        lots = {}
        i = 0
        for (u, v, w, h, zone, q, nl, p, nv, cube) in self.L:
            lots.setdefault(bool(separer and separer(cube)), []).append((self.F._coins(cube, q), np.array([[u, v], [u + w, v], [u + w, v + h], [u, v + h]], float) / U, np.arange(i, i + w * h)))
            i += w * h
        for lot in lots.values():
            o = Ombres([l[0] for l in lot], [l[1] for l in lot], alpha)
            idx = np.concatenate([l[2] for l in lot])
            self.ao[idx] = o.ciel(self.P[idx], self.N[idx], n)

    def image(self, fond=(150, 154, 160), eclat=True):
        """eclat : écrit le poli du métal dans la transparence (acier d'origine) ; sinon texture pleine (celle des skins)."""
        U = self.F.cote
        im = np.zeros((U, U, 4), np.uint8)
        im[..., :3] = fond
        im[..., 3] = 255
        i = 0
        for (u, v, w, h, zone, q, nl, p, nv, cube) in self.L:
            c = np.clip(self.C[i:i + w * h].reshape(h, w, 3) + 0.5, 0, 255).astype(np.uint8)
            ec = 255 - np.clip(self.eclat[i:i + w * h], 0, 1) * (127 if eclat else 0)
            a = np.where(self.alpha[i:i + w * h], ec, 0).reshape(h, w).astype(np.uint8)
            bloc = np.concatenate([c, a[..., None]], 2)
            b = np.pad(bloc, ((1, 1), (1, 1), (0, 0)), mode="edge")
            im[v - 1:v + h + 1, u - 1:u + w + 1] = b
            i += w * h
        return im
