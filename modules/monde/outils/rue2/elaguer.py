"""Faces jamais vues : un objet ne garde que ce qu'un joueur peut voir (contre le sol, contre un mur, cachées par une autre pièce). Mesuré en regardant l'objet de partout."""
import math

import moderngl
import numpy as np
from outils_rue2 import *  # noqa: F401,F403
import atelier_meubles as A


def visibilite(m, sol=None, mur=False, dirs=160, taille=512):
    """Pour chaque face, la plus grande part vue depuis une direction (0 : jamais vue). sol : posé par terre (rien vu d'en dessous) ; mur : dos contre un mur."""
    sol = m.sol if sol is None else sol; v = A.vue_commune(); c = v.ctx
    if not hasattr(v, "_num"): v._num = c.program(vertex_shader="#version 330\nuniform mat4 m; in vec3 p; in float n; flat out float k; void main(){ gl_Position = m * vec4(p, 1.0); k = n; }", fragment_shader="#version 330\nflat in float k; out vec4 o; void main(){ o = vec4(k); }")
    Q = [m.coins(f)[0] for f in m.faces]; N = np.array([f.n for f in m.faces]); P = np.concatenate(Q); lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; ray = np.linalg.norm(hi - lo) / 2 * 1.02 + 1e-3; tri = []; num = []
    # une image percée ne cache rien : elle est mesurée à part
    perc = [bool(getattr(f, "ajouree", False) or getattr(f, "verre", False)) for f in m.faces]
    for i, q in enumerate(Q):
        if perc[i]: continue
        for t in (0, 1, 2, 0, 2, 3): tri.append(q[t]); num.append(i + 1)
        if m.faces[i].double:
            for t in (0, 2, 1, 0, 3, 2): tri.append(q[t]); num.append(i + 1)
    vb, nb = c.buffer(np.array(tri, np.float32).tobytes()), c.buffer(np.array(num, np.float32).tobytes()); va = c.vertex_array(v._num, [(vb, "3f", "p"), (nb, "1f", "n")]); fbo = c.framebuffer([c.texture((taille, taille), 1, dtype="f4")], c.depth_texture((taille, taille))); best = np.zeros(len(Q)); g = math.pi * (3 - math.sqrt(5)); aire = np.array([np.linalg.norm(np.cross(q[2] - q[0], q[3] - q[1])) / 2 for q in Q])
    for i in range(dirs):
        y = 1 - 2 * (i + 0.5) / dirs
        if sol and y < 0.02: continue
        r = math.sqrt(1 - y * y); d = np.array([math.cos(g * i) * r, y, math.sin(g * i) * r])
        if mur and d[2] < 0.03: continue
        a = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0]); ex = np.cross(a, d); ex /= np.linalg.norm(ex); ey = np.cross(d, ex); R = np.stack([ex, ey, d]); mm = np.eye(4); mm[:3, :3] = R / ray; mm[:3, 3] = -(R @ ctr) / ray; mm[2] *= -1
        fbo.use(); c.viewport = (0, 0, taille, taille); c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.front_face = "cw"; fbo.clear(0, 0, 0, 0, depth=1.0); v._num["m"].write(mm.T.astype(np.float32).tobytes()); va.render(moderngl.TRIANGLES); z = np.frombuffer(fbo.color_attachments[0].read(), np.float32).astype(int); k = np.bincount(z, minlength=len(Q) + 1)[1:]; best = np.maximum(best, k * (2 * ray / taille) ** 2)
    c.front_face = "ccw"; c.disable(moderngl.CULL_FACE); fbo.release(); vb.release(); nb.release(); va.release(); return best, aire, perc


def elaguer(m, seuil=0.03, **k):
    """Retire les faces dont on ne voit jamais plus de « seuil » point carré. Rend leur nombre."""
    b, a, perc = visibilite(m, **k); n = len(m.faces); m.faces[:] = [f for f, x, p in zip(m.faces, b, perc) if x > seuil or p]; return n - len(m.faces)
