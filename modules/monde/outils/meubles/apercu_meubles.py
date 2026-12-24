#!/usr/bin/env python3
"""Aperçu rapide des meubles : lumière du jeu (dessus 1, avant et arrière 0,8, côtés 0,6), faces de dos cachées, sol quadrillé au bloc."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atelier_meubles import vue_commune  # noqa: E402
import vue as V  # noqa: E402
import moteur as M  # noqa: E402

VS = "#version 330\nuniform mat4 m; in vec3 p; in vec2 u; in float l; out vec2 vu; out float vl; void main(){ gl_Position = m * vec4(p, 1.0); vu = u; vl = l; }"
FS = "#version 330\nuniform sampler2D t; in vec2 vu; in float vl; out vec4 o; void main(){ vec4 c = texture(t, vu); if (c.a < 0.1) discard; o = vec4(c.rgb * vl, 1.0); }"


def clarte(n):
    a = np.abs(n); i = int(np.argmax(a + np.array([0, 1e-3, 0]))); return (0.6, 1.0 if n[1] > 0 else 0.5, 0.8)[i]


def image(lots, yaw=30, pitch=22, L=360, H=300, centre=None, ray=None, sol=None, fond=(118, 124, 132), ss=3, fov=26.0, cacher=True):
    """lots : [(quads de Meuble.quads(), image RGBA)]"""
    import moderngl
    v = vue_commune(); v.taille(L, H, ss)
    if not hasattr(v, "_mc"): v._mc = v.ctx.program(vertex_shader=VS, fragment_shader=FS)
    P = np.concatenate([q[0] for Q, _ in lots for q in Q]); lo, hi = P.min(0), P.max(0)
    centre = (lo + hi) / 2 if centre is None else np.asarray(centre, float); ray = np.linalg.norm(hi - lo) / 2 if ray is None else ray
    r = M.rot_axe((1, 0, 0), pitch) @ M.rot_axe((0, 1, 0), yaw); mv = np.eye(4); mv[:3, :3] = r; mv[:3, 3] = -r @ centre; dist = ray / math.sin(math.radians(fov) / 2) * 1.02; mv[2, 3] -= dist
    m = V.persp(fov, L / H, 0.5, 4000) @ mv; v.debut()
    if cacher: v.ctx.enable(moderngl.CULL_FACE); v.ctx.front_face = "cw"; v.ctx.cull_face = "back"
    if sol is not None:
        x0, z0, x1, z1 = sol; g = np.full((64, 64, 4), 255, np.uint8); g[..., :3] = (150, 147, 140); g[:1] = g[:, :1] = (120, 117, 110, 255); g = np.tile(g, (1, 1, 1))
        Q = [(np.array([(x, 0, z), (x + 16, 0, z), (x + 16, 0, z + 16), (x, 0, z + 16)], float), np.array([0, 1.0, 0]), np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float), False) for x in range(x0, x1, 16) for z in range(z0, z1, 16)]; lots = [(Q, g)] + list(lots)
    for Q, tx in lots:
        a = np.zeros((len(Q) * 6, 6), np.float32); k = 0
        for q in Q:
            l = 1.0 if len(q) > 3 and q[3] else clarte(q[1])
            for i in (0, 1, 2, 0, 2, 3): a[k, :3], a[k, 3:5], a[k, 5] = q[0][i], q[2][i], l; k += 1
        b = v.ctx.buffer(a.tobytes()); vao = v.ctx.vertex_array(v._mc, [(b, "3f 2f 1f", "p", "u", "l")]); v._mc["m"].write(m.T.astype(np.float32).tobytes()); t = v.tex(tx); t.use(0); v._mc["t"].value = 0; vao.render(moderngl.TRIANGLES); vao.release(); b.release(); t.release()
    v.ctx.disable(moderngl.CULL_FACE); return V.poser(fond, v.image())


def police(t): return ImageFont.truetype(V.POLICE, t)


def grille(P, col=5, L=360, H=300, noms=None, angles=((30, 22),), sol=True, tout=False, marge=1.0):
    """Une case par meuble (et par angle)."""
    ims = []
    for m in P.meubles:
        if noms and m.nom not in noms: continue
        l, h, p = m.cases
        for ya, pi in angles:
            Q = m.quads(); c = (8 * l, 8 * h * (0.95 if h > 1 else 0.8), 8 * p); r = 8 * math.sqrt(l * l + h * h * 0.8 + p * p) * 1.02 * marge
            im = image([(Q, P.img)], ya, pi, L, H, c, r, (-16, -16, 16 * l + 16, 16 * p + 32) if sol else None); d = ImageDraw.Draw(im)
            d.text((8, 5), "%s  (%d faces)" % (m.nom, m.compte()), font=police(14), fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 32, 36)); ims.append(im)
    lig = (len(ims) + col - 1) // col; g = Image.new("RGB", (col * (L + 4) + 4, lig * (H + 4) + 4), (24, 26, 30))
    for i, im in enumerate(ims): g.paste(im, (4 + (i % col) * (L + 4), 4 + (i // col) * (H + 4)))
    return g
