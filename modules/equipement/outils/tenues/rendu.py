"""Rendu à la façon du jeu : lumière des entités de Minecraft (deux soleils fixes), images sans lissage, verre posé en dernier."""
import math, os, sys
os.environ.setdefault("LP_NUM_THREADS", "2")
import moderngl
import numpy as np
from PIL import Image, ImageFont
import lire
POLICE = str(lire.EQ.parents[6] / "noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf")
pol = lambda t: ImageFont.truetype(POLICE, t)
VS = """#version 330
uniform mat4 uM; in vec3 aPos; in vec3 aNrm; in vec2 aUv; out vec2 vUv; out float vL;
void main(){ gl_Position = uM*vec4(aPos,1.0); vec3 n=normalize(aNrm);
 float l=max(0.0,dot(normalize(vec3(0.2,1.0,-0.7)),n))+max(0.0,dot(normalize(vec3(-0.2,1.0,0.7)),n)); vL=min(1.0,l*0.6+0.4); vUv=aUv; }"""
FS = """#version 330
uniform sampler2D uT; uniform float uPasse; in vec2 vUv; in float vL; out vec4 o;
void main(){ vec4 c=texture(uT,vUv); if(c.a<0.1) discard; if(uPasse<0.5&&c.a<0.98) discard; if(uPasse>0.5&&c.a>=0.98) discard; o=vec4(c.rgb*vL,uPasse<0.5?1.0:c.a); }"""
_ctx = moderngl.create_standalone_context(backend="egl", require=330)
_pr = _ctx.program(vertex_shader=VS, fragment_shader=FS)


def tex(a):
    a = np.asarray(a.convert("RGBA")) if isinstance(a, Image.Image) else np.asarray(a)
    t = _ctx.texture((a.shape[1], a.shape[0]), 4, np.ascontiguousarray(a).tobytes())
    t.filter = (moderngl.NEAREST, moderngl.NEAREST)
    return t


def tourner(Q, yaw):
    """Le personnage tourne, la lumière ne bouge pas."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return [(np.asarray(q[0]) @ R.T, np.asarray(q[1]) @ R.T, q[2]) for q in Q]


def image(couches, l, h, centre, haut, yaw=0, pitch=8, fov=30, ss=3, fond=(143, 164, 190), alpha=False):
    """couches : [(quads, image)] ; centre : point regardé ; haut : hauteur vue (unités)."""
    fbo = _ctx.framebuffer([_ctx.texture((l * ss, h * ss), 4)], _ctx.depth_texture((l * ss, h * ss)))
    fbo.use(); _ctx.viewport = (0, 0, l * ss, h * ss)
    _ctx.clear(0, 0, 0, 0) if alpha else _ctx.clear(fond[0] / 255, fond[1] / 255, fond[2] / 255, 1.0)
    _ctx.enable(moderngl.DEPTH_TEST); _ctx.disable(moderngl.CULL_FACE)
    d = haut / 2 / math.tan(math.radians(fov / 2))
    a = math.radians(pitch)
    # caméra devant (z négatif), regarde vers +z ; droite du personnage à gauche de l'image
    f = np.array([0, -math.sin(a), math.cos(a)]); r = np.array([-1.0, 0, 0]); u = np.cross(r, f)
    oeil = np.array(centre, float) - f * d
    V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, -f; V[:3, 3] = -V[:3, :3] @ oeil
    n, fr = 1.0, d + 400; t = 1 / math.tan(math.radians(fov / 2))
    Pm = np.array([[t * h / l, 0, 0, 0], [0, t, 0, 0], [0, 0, (fr + n) / (n - fr), 2 * fr * n / (n - fr)], [0, 0, -1, 0.0]])
    _pr["uM"].write((Pm @ V).T.astype(np.float32).tobytes())
    C = [(tourner(Q, yaw), tex(im)) for Q, im in couches]
    for passe in (0, 1):
        _pr["uPasse"].value = passe
        if passe:
            _ctx.enable(moderngl.BLEND); _ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; fbo.depth_mask = False
        for Q, tx in C:
            if passe:
                Q = sorted(Q, key=lambda q: -float((q[0].mean(0) - oeil) @ f))
            v = np.zeros((len(Q) * 6, 8), np.float32); k = 0
            for q in Q:
                for i in (0, 1, 2, 0, 2, 3):
                    v[k, :3], v[k, 3:6], v[k, 6:] = q[0][i], q[1] if q[1].ndim == 1 else q[1][i], q[2][i]; k += 1
            b = _ctx.buffer(v.tobytes()); vao = _ctx.vertex_array(_pr, [(b, "3f 3f 2f", "aPos", "aNrm", "aUv")])
            tx.use(0); vao.render(moderngl.TRIANGLES); vao.release(); b.release()
    fbo.depth_mask = True; _ctx.disable(moderngl.BLEND)
    p = np.frombuffer(fbo.color_attachments[0].read(), np.uint8).reshape(h * ss, l * ss, 4)[::-1].astype(np.float32)
    if alpha:                                                                   # couleurs et couverture, points vides non mêlés
        for _, tx in C: tx.release()
        fbo.release()
        a = p[..., 3:] / 255
        A = a.reshape(h, ss, l, ss, 1).mean((1, 3))
        c = (p[..., :3] * a).reshape(h, ss, l, ss, 3).mean((1, 3)) / np.maximum(A, 1e-6)
        return np.concatenate([c, A * 255], 2)
    p = p[..., :3]
    p = p.reshape(h, ss, l, ss, 3).mean((1, 3))
    for _, tx in C: tx.release()
    fbo.release()
    return Image.fromarray(np.clip(p + 0.5, 0, 255).astype(np.uint8))


def piece_jeu(tenue, piece, parties=None, racine=None):
    """Pièce telle qu'elle est dans les ressources du mod : (quads, image)."""
    racine = racine or lire.EQ
    P, img = lire.piece_n(racine / f"armor/{tenue}/{piece}.json", racine)
    return [(q, n.mean(0) / max(np.linalg.norm(n.mean(0)), 1e-9), u) for k, l in P.items() if not parties or k in parties for q, u, n in l], Image.open(img).convert("RGBA")
