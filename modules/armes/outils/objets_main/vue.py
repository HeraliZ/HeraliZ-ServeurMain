#!/usr/bin/env python3
"""Aperçus : objet seul (orbite), vue 1re personne (comme TaCZ), sacs (JSON / OBJ) au dos d'un joueur. Lumière des entités de Minecraft,
textures sans lissage, image rendue 3 fois plus grande puis réduite."""
import json, math, os, sys
from pathlib import Path
os.environ.setdefault("LP_NUM_THREADS", "2")
import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent / "lecteur_tacz")]
import moteur as M

DEPOT = M.DEPOT
ARMES = DEPOT / "modules/armes/src/client/resources/assets"
SACS = DEPOT / "modules/sacs/src/client/resources/assets/backpacked"
POLICE = str(DEPOT / "modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf")
VS = """#version 330
uniform mat4 uMV; uniform mat4 uP; uniform mat3 uN; uniform vec3 uL0; uniform vec3 uL1; uniform float uPlat;
in vec3 aPos; in vec3 aNrm; in vec2 aUv; out vec2 vUv; out float vLum;
void main() { gl_Position = uP * uMV * vec4(aPos, 1.0); vec3 n = normalize(uN * aNrm);
  float l = max(0.0, dot(normalize(uL0), n)) + max(0.0, dot(normalize(uL1), n)); vLum = mix(min(1.0, l * 0.6 + 0.4), 1.0, uPlat); vUv = aUv; }"""
FS = """#version 330
uniform sampler2D uTex; in vec2 vUv; in float vLum; out vec4 o;
void main() { vec4 c = texture(uTex, vUv); if (c.a < 0.1) discard; o = vec4(c.rgb * vLum, 1.0); }"""


def persp(fov, asp, n, f):
    t = 1 / math.tan(math.radians(fov) / 2)
    return np.array([[t / asp, 0, 0, 0], [0, t, 0, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0.0]])


def ortho(h, asp, n=-500, f=500):
    return np.array([[1 / (h * asp), 0, 0, 0], [0, 1 / h, 0, 0], [0, 0, -2 / (f - n), 0], [0, 0, 0, 1.0]])


class Vue:
    def __init__(self, l=640, h=640, ss=3):
        self.ctx = moderngl.create_standalone_context(backend="egl", require=330)
        self.prog = self.ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.taille(l, h, ss)

    def taille(self, l, h, ss=3):
        self.l, self.h, self.ss = l, h, ss
        self.fbo = self.ctx.framebuffer([self.ctx.texture((l * ss, h * ss), 4)], self.ctx.depth_texture((l * ss, h * ss)))

    def tex(self, a):
        if isinstance(a, (str, Path)):
            a = np.asarray(Image.open(a).convert("RGBA"))
        elif isinstance(a, Image.Image):
            a = np.asarray(a.convert("RGBA"))
        t = self.ctx.texture((a.shape[1], a.shape[0]), 4, np.ascontiguousarray(a).tobytes())
        t.filter = (moderngl.NEAREST, moderngl.NEAREST)
        t.repeat_x = t.repeat_y = False
        return t

    def debut(self):
        self.fbo.use()
        self.ctx.viewport = (0, 0, self.l * self.ss, self.h * self.ss)
        self.ctx.clear(0, 0, 0, 0)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.CULL_FACE)
        self.ctx.disable(moderngl.BLEND)

    def quads(self, Q, tex, mv, p, l0, l1, plat=0.0):
        """Q : [(4 points, normale, 4 uv)]"""
        if not Q:
            return
        v = np.zeros((len(Q) * 6, 8), np.float32)
        k = 0
        for q in Q:
            for i in (0, 1, 2, 0, 2, 3):
                v[k, :3], v[k, 3:6], v[k, 6:] = q[0][i], q[1], q[2][i]
                k += 1
        b = self.ctx.buffer(v.tobytes())
        pr = self.prog
        vao = self.ctx.vertex_array(pr, [(b, "3f 3f 2f", "aPos", "aNrm", "aUv")])
        n = np.linalg.inv(mv[:3, :3]).T
        pr["uMV"].write(mv.T.astype(np.float32).tobytes()); pr["uP"].write(p.T.astype(np.float32).tobytes()); pr["uN"].write(n.T.astype(np.float32).tobytes())
        pr["uL0"].value, pr["uL1"].value, pr["uPlat"].value = tuple(l0), tuple(l1), plat
        tex.use(0); pr["uTex"].value = 0
        vao.render(moderngl.TRIANGLES)
        vao.release(); b.release()

    def image(self):
        """RGBA (alpha = couverture), couleurs non mêlées au vide."""
        s = self.ss
        a = np.frombuffer(self.fbo.color_attachments[0].read(), np.uint8).reshape(self.h * s, self.l * s, 4)[::-1].astype(np.float32)
        a = a.reshape(self.h, s, self.l, s, 4)
        al = a[..., 3:4] / 255
        c = (a[..., :3] * al).mean((1, 3)); A = al.mean((1, 3))
        c = np.where(A > 0, c / np.maximum(A, 1e-6), 0)
        return Image.fromarray(np.clip(np.concatenate([c, A * 255], 2) + 0.5, 0, 255).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------------------------------------ objets Bedrock (TaCZ)
CACHES = ("righthand_pos", "lefthand_pos")


def visibles(m):
    out = []
    for n in m.ordre:
        if n in CACHES:
            continue
        q, k = n, True
        while q:
            if q in ("view", "views", "camera", "positioning"):
                k = False
            q = m.parent(q)
        if k and m.os[n].get("cubes"):
            out.append(n)
    return out


def objet(v, geo, tex, yaw=35, pitch=25, os_=None, sauf=(), pose=None, marge=1.12, rot=None, persp_=True, cadre=None):
    """Objet seul ; os_ : os dessinés (et leurs descendants) ; sinon tout sauf « sauf »."""
    m = geo if isinstance(geo, M.Modele) else M.Modele(geo)
    t = v.tex(tex)
    mo = m.mondes(pose or {})
    noms = visibles(m)
    if os_:
        d = set()
        for o in os_:
            d |= set(m.descendants(o))
        noms = [n for n in noms if n in d]
    noirs = set()
    for o in sauf:
        if o in m.os:
            noirs |= set(m.descendants(o))
    noms = [n for n in noms if n not in noirs]
    Q, pts = [], []
    for n in noms:
        w = mo[n]
        if abs(np.linalg.det(w[:3, :3])) < 1e-9:
            continue
        for q, nr, uv, f, ic in m.quads(n):
            p = (w[:3, :3] @ q.T).T + w[:3, 3]
            Q.append((p, w[:3, :3] @ nr, uv)); pts.append(p)
    P = np.concatenate(pts)
    r = M.rot_axe((1, 0, 0), pitch) @ M.rot_axe((0, 1, 0), yaw)
    if rot is not None:
        r = r @ rot
    c = (P.min(0) + P.max(0)) / 2 if cadre is None else np.asarray(cadre[0], float)
    pr = (r @ (P - c).T).T
    if cadre is None:
        dx, dy = (pr[:, 0].min() + pr[:, 0].max()) / 2, (pr[:, 1].min() + pr[:, 1].max()) / 2
        ray = max(np.ptp(pr[:, 0]) / (v.l / v.h), np.ptp(pr[:, 1])) / 2 * marge
    else:
        dx = dy = 0.0; ray = cadre[1]
    mv = np.eye(4); mv[:3, :3] = r; mv[:3, 3] = -(r @ c) - np.array([dx, dy, 0])
    if persp_:
        fov = 24.0
        d = ray / math.tan(math.radians(fov) / 2) + np.ptp(pr[:, 2]) / 2
        mv[2, 3] -= d
        p = persp(fov, v.l / v.h, max(0.05, d - 200), d + 400)
    else:
        p = ortho(ray, v.l / v.h)
    v.debut()
    # deux lumières du monde, tournées avec la vue de l'icône (comme GUI 3D : lumière d'en haut à gauche)
    v.quads(Q, t, mv, p, (0.2, 1.0, 0.7), (-0.45, 1.0, 0.55))
    t.release()
    return v.image()


def bras_joueur(droit):
    k = 4
    im = np.zeros((16 * k, 16 * k, 4), np.uint8); im[..., 3] = 255
    rng = np.random.default_rng(3 if droit else 5)
    veste, peau = np.array([86, 92, 66]), np.array([205, 158, 124])
    for y in range(16 * k):
        c = veste if (y < 4 * k) or (y - 4 * k) / (12 * k) < 0.62 else peau
        im[y, :, :3] = np.clip(c * (0.94 + 0.10 * rng.random((16 * k, 1))), 0, 255)
    im[:4 * k, 8 * k:12 * k, :3] = np.clip(peau * (0.94 + 0.10 * rng.random((4 * k, 4 * k, 1))), 0, 255)
    s = 1 if droit else -1
    if droit:
        x0, x1, piv = -8.0, -4.0, np.array([-5.0, 2.0, 0.0])
    else:
        x0, x1, piv = 4.0, 8.0, np.array([5.0, 2.0, 0.0])
    lo, hi = np.array([x0, 0.0, -2.0]), np.array([x1, 12.0, 2.0])
    r = M.rot_axe((0, 0, 1), math.degrees(0.1) * s)
    quads = []
    cols = {"west": (0, 4), "north": (4, 8), "east": (8, 12), "south": (12, 16)}
    for f in M.FACES:
        coins, n = M.coins_face(f, lo, hi)
        if f in cols:
            u0, u1 = cols[f]; uv = np.array([[u0, 16], [u1, 16], [u1, 4], [u0, 4]], float) / 16
        elif f == "up":
            uv = np.array([[8, 0], [12, 0], [12, 4], [8, 4]], float) / 16
        else:
            uv = np.array([[4, 0], [8, 0], [8, 4], [4, 4]], float) / 16
        quads.append(((r @ (coins - piv).T).T + piv, r @ n, uv))
    return quads, im


BRAS = {"righthand_pos": bras_joueur(True), "lefthand_pos": bras_joueur(False)}


def premiere(v, geo, tex, pose, fov=70.0, decal=(0, 0.5, 0), yaw=30.0, bras=True):
    """Vue des yeux du joueur. decal : « display_offset » de l'affichage (points)."""
    m = geo if isinstance(geo, M.Modele) else M.Modele(geo)
    t = v.tex(tex)
    p = persp(fov, v.l / v.h, 0.05 * 16, 4000.0)
    base = m.camera()
    base = M.mat4(t=np.asarray(decal, float)) @ base
    rv = M.rot_axe((0, 1, 0), yaw)
    l0, l1 = rv @ np.array([0.2, 1.0, -0.7]), rv @ np.array([-0.2, 1.0, 0.7])
    mo = m.mondes(pose)
    v.debut()
    for n in visibles(m):
        w = mo[n]
        if abs(np.linalg.det(w[:3, :3])) < 1e-9:
            continue
        v.quads([(q, nr, uv) for q, nr, uv, f, ic in m.quads(n)], t, base @ w, p, l0, l1)
    if bras:
        for n, (Q, im) in BRAS.items():
            if n in m.os and abs(np.linalg.det(mo[n][:3, :3])) > 1e-9:
                tb = v.tex(im)
                v.quads(Q, tb, base @ mo[n] @ M.mat4(t=m._pv[n]), p, l0, l1)
                tb.release()
    t.release()
    return v.image()


# ------------------------------------------------------------------------------------------------ sacs
def quads_obj(chemin, flip=False):
    vs, vt, q = [], [], []
    for l in Path(chemin).read_text().split("\n"):
        w = l.split()
        if not w:
            continue
        if w[0] == "v":
            vs.append([float(x) for x in w[1:4]])
        elif w[0] == "vt":
            vt.append([float(x) for x in w[1:3]])
        elif w[0] == "f":
            c = [[int(x) if x else 0 for x in y.split("/")] for y in w[1:]]
            c = c + [c[-1]] * (4 - len(c))
            p = np.array([vs[a[0] - 1] for a in c[:4]]) * 16
            uv = np.array([[vt[a[1] - 1][0], (1 - vt[a[1] - 1][1]) if flip else vt[a[1] - 1][1]] for a in c[:4]])
            n = np.cross(p[2] - p[0], p[3] - p[1]); l_ = np.linalg.norm(n)
            q.append((p, n / l_ if l_ > 1e-9 else np.array([0, 1.0, 0]), uv))
    return q


def quads_json(j):
    q = []
    for e in j["elements"]:
        (x0, y0, z0), (x1, y1, z1) = e["from"], e["to"]
        F = {"down": [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)], "up": [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)],
             "north": [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)], "south": [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)],
             "west": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], "east": [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)]}
        N = {"down": (0, -1, 0), "up": (0, 1, 0), "north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}
        R = e.get("rotation")
        for f, d in e["faces"].items():
            if d.get("texture") in (None, "#missing"):
                continue
            u0, v0, u1, v1 = d.get("uv", [0, 0, 16, 16])
            uv = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
            k = d.get("rotation", 0) // 90
            uv = uv[k:] + uv[:k] if k else uv
            P, n = np.array(F[f], float), np.array(N[f], float)
            if R and R["angle"]:
                ax = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[R["axis"]]
                r = M.rot_axe(ax, R["angle"]); o = np.array(R["origin"], float)
                P = (r @ (P - o).T).T + o; n = r @ n
            q.append((P, n, np.array(uv, float) / 16))
    return q


def sac_quads(nom, base=None):
    base = base or SACS
    j = json.loads((base / f"models/backpacked/{nom}.json").read_text())
    if "model" in j:
        return quads_obj(base / j["model"].split(":")[1], j.get("flip_v", False)), j
    if "elements" in j:
        return quads_json(j), j
    return [], j


def scene(v, lots, yaw, pitch, centre, ray, fov=24.0):
    """lots : [(quads, texture)] ; repère du modèle (16 = 1 bloc)."""
    r = M.rot_axe((1, 0, 0), pitch) @ M.rot_axe((0, 1, 0), yaw)
    c = np.asarray(centre, float)
    mv = np.eye(4); mv[:3, :3] = r; mv[:3, 3] = -(r @ c)
    d = ray / math.tan(math.radians(fov) / 2)
    mv[2, 3] -= d
    p = persp(fov, v.l / v.h, max(0.5, d - 200), d + 400)
    v.debut()
    for Q, tx in lots:
        t = v.tex(tx)
        v.quads(Q, t, mv, p, (0.2, 1.0, 0.7), (-0.45, 1.0, 0.55))
        t.release()
    return v.image()


def poser(fond, im):
    f = Image.new("RGBA", im.size, fond if len(fond) == 4 else (*fond, 255))
    f.alpha_composite(im)
    return f.convert("RGB")


def titre(im, texte, taille=18, coul=(235, 235, 235)):
    d = ImageDraw.Draw(im)
    d.text((8, 6), texte, font=ImageFont.truetype(POLICE, taille), fill=coul)
    return im


def grille(ims, col, fond=(24, 26, 30), ecart=6):
    w, h = max(i.size[0] for i in ims), max(i.size[1] for i in ims)
    lig = -(-len(ims) // col)
    o = Image.new("RGB", (col * (w + ecart) + ecart, lig * (h + ecart) + ecart), fond)
    for k, i in enumerate(ims):
        o.paste(i, (ecart + k % col * (w + ecart), ecart + k // col * (h + ecart)))
    return o
