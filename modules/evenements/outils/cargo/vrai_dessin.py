"""Dessine le navire livré avec le vrai programme du jeu (cargo.vsh, cargo.fsh), les vrais fichiers du mod (navire.bin, images compressées) et les règles de CargoRendu : ce que verra un joueur,
et le nombre de faces dessinées. Demande moderngl et un OpenGL 3.3 (Mesa suffit).
  python vrai_dessin.py <dossier assets/heraliz_evenements> <sortie> vue[,vue…]        python vrai_dessin.py <assets> <sortie> faces   (faces dessinées partout à bord)"""
import ctypes
import gzip
import math
import struct
import sys
from pathlib import Path

import numpy as np

VUES = {"large": ((78, 14, 62), (0, 4, 0), 46), "arriere": ((-86, 12, -40), (-46, 6, 0), 52), "loin": ((150, 18, 120), (0, 6, 0), 30), "quai": ((60, 1.6, 26), (30, 6, 0), 70),
        "pont": ((8.6, 8.2, -5.2), (34, 8.5, -4.6), 74), "pont2": ((-19.5, 7.7, 3.8), (-40, 11, -2), 72), "gaillard": ((36.6, 10.7, 4), (50, 9.8, -1), 74),
        "cabine": ((-37.8, 11.2, 1.7), (-40.6, 10.4, 5.6), 78), "couloir": ((-41.2, 11.2, .35), (-25, 10.7, -.2), 70), "passerelle": ((-35.8, 18.2, 5.4), (-26.5, 17.6, -1.8), 80),
        "cale1": ((34, -3.3, -4.4), (18, -4, 1), 76), "cale2": ((6.5, -3.3, -6), (-12, -4, 2), 76), "machines": ((-23, -3.3, 2), (-36, -3.6, -1.5), 78), "mess": ((-25.4, 7.7, 1.6), (-33, 6.8, 5.6), 76)}
NAVIRE = np.array((-55, -7, -9.)), np.array((55, 24, 9.))


def lire_navire(f):
    b = gzip.decompress(f.read_bytes())
    q, n = struct.unpack_from("<II", b)
    assert q == 0x314E5A48
    p, R = 8, []
    for _ in range(n):
        k = b[p]
        nom, genre = b[p + 1:p + 1 + k].decode(), b[p + 1 + k]
        p += 2 + k
        v = struct.unpack_from("<8fI", b, p)
        p += 36
        R.append(dict(nom=nom, genre=genre, de=v[0], a=v[1], boite=(np.array(v[2:5]), np.array(v[5:8])), n=v[8], octets=b[p:p + v[8] * 32]))
        p += v[8] * 32
    assert p == len(b), "octets en trop"
    return R


def ecart(o, b):
    return float(np.linalg.norm(np.maximum(0, np.maximum(b[0] - o, o - b[1]))))


def choisir(R, o, plans=None):
    """Mêmes règles que CargoRendu.passe : la version simple ou tout le reste, les distances, et (plans) le champ."""
    loin = [q for q in R if q["nom"] == "loin"]
    if ecart(o, NAVIRE) >= loin[0]["de"]:
        return loin
    L = [q for q in R if q["nom"] != "loin" and q["de"] <= ecart(o, q["boite"]) < q["a"]]
    if plans is None:
        return L
    return [q for q in L if all(max(np.dot(p[:3], c) for c in np.stack(np.meshgrid(*zip(*q["boite"])), -1).reshape(-1, 3) - o) + p[3] >= 0 for p in plans)]


def matrices(o, v, champ, l, h):
    f = np.array(v, float) - o
    f /= np.linalg.norm(f)
    d = np.cross(f, (0, 1, 0))
    d /= np.linalg.norm(d)
    u = np.cross(d, f)
    M = np.eye(4)
    M[:3, :3] = d, u, -f
    n, z, t = .05, 1000., 1 / math.tan(math.radians(champ) / 2)
    P = np.array([[t * h / l, 0, 0, 0], [0, t, 0, 0], [0, 0, (z + n) / (n - z), 2 * z * n / (n - z)], [0, 0, -1, 0]])
    A = P @ M
    return M, P, [A[3] + s * A[k] for k in range(3) for s in (1, -1)]


def main(assets, sortie, quoi):
    R = lire_navire(assets / "cargo/navire.bin")
    if quoi == "faces":
        pire = (0, None)
        for x in np.arange(-56, 56, 1.5):
            for y in (-3.3, 2.2, 7.7, 11.2, 14.7, 18.2, 22):
                for z in np.arange(-8, 8.1, 2):
                    o = np.array((x, y, z))
                    n = sum(q["n"] for q in choisir(R, o)) // 4
                    pire = max(pire, (n, (x, y, z)), key=lambda q: q[0])
        print("au plus %d faces à la fois, sans compter ce que le champ enlève (oeil en %s)" % pire)
        return
    import moderngl
    from PIL import Image
    from carte_lumiere import minecraft
    g = moderngl.create_standalone_context(backend="egl")
    gl = ctypes.CDLL("libGL.so.1")
    code = [(assets / "shaders/core" / ("cargo." + e)).read_text() for e in ("vsh", "fsh")]
    prog = g.program(vertex_shader=code[0], fragment_shader=code[1])

    def pose(n, v):
        if n in prog:
            prog[n].value = v
    tailles = {}
    for k, nom in ((0, "couleur"), (1, "matiere"), (3, "eclairage"), (4, "voile")):
        b = gzip.decompress((assets / ("cargo/%s.bin" % nom)).read_bytes())
        q, sorte, l, h, n = struct.unpack_from("<5I", b)
        assert q == 0x31495A48
        tailles[nom] = l, h
        t = ctypes.c_uint()
        gl.glGenTextures(1, ctypes.byref(t))
        gl.glActiveTexture(0x84C0 + k)
        gl.glBindTexture(0x0DE1, t)
        gl.glPixelStorei(0x0CF5, 1)
        p, w, e = 20, l, h
        for m in range(n):
            o = w * e * 4 if sorte == 0 else (w + 3) // 4 * ((e + 3) // 4) * (8 if sorte == 1 else 16)
            if sorte:
                gl.glCompressedTexImage2D(0x0DE1, m, 0x83F1 if sorte == 1 else 0x83F3, w, e, 0, o, b[p:p + o])
            else:
                gl.glTexImage2D(0x0DE1, m, 0x8058, w, e, 0, 0x1908, 0x1401, b[p:p + o])
            p, w, e = p + o, max(1, w // 2), max(1, e // 2)
        assert p == len(b), "octets en trop dans " + nom
        for a, v in ((0x813D, n - 1), (0x2801, 0x2703 if n > 1 else 0x2601), (0x2800, 0x2601), (0x2802, 0x812F), (0x2803, 0x812F), (0x84FE, 4 if n > 1 else 1)):
            gl.glTexParameteri(0x0DE1, a, v)
        assert gl.glGetError() == 0, nom
    for q in R:
        vb = g.buffer(q["octets"])
        ix = np.arange(q["n"] // 4, dtype="u4")[:, None] * 4 + np.array((0, 1, 2, 2, 3, 0), "u4")
        q["vao"] = g.vertex_array(prog, [(vb, "3f4 4f1 2f4 2i2 4x1", "Position", "Color", "UV0", "UV2")], g.buffer(ix.astype("u4").tobytes()))
        # normale : trois octets signés ramenés à -1..1, comme le format des blocs
        lieu = prog["Normal"].location
        gl.glBindVertexArray(q["vao"].glo)
        gl.glBindBuffer(0x8892, vb.glo)
        gl.glEnableVertexAttribArray(lieu)
        gl.glVertexAttribPointer(lieu, 3, 0x1400, 1, 32, ctypes.c_void_p(28))
    L, H, ech = 1600, 900, 4
    ms = g.framebuffer([g.renderbuffer((L, H), 4, samples=ech)], g.depth_renderbuffer((L, H), samples=ech))
    net = g.framebuffer([g.renderbuffer((L, H), 4)])
    for nom in quoi.split(","):
        nuit = nom.endswith("_nuit")
        o, v, champ = VUES[nom.replace("_nuit", "")]
        o, jour = np.array(o, float), .12 if nuit else 1.0
        M, P, plans = matrices(o, v, champ, L, H)
        lm = g.texture((16, 16), 3, (minecraft(jour) * 255 + .5).astype("u1").tobytes(), alignment=1)
        lm.filter = moderngl.LINEAR, moderngl.LINEAR
        lm.repeat_x = lm.repeat_y = False
        lm.use(2)
        ms.use()
        ciel = np.array((.62, .75, .88)) * (.05 + .95 * jour)
        ms.clear(*ciel, 1.0)
        pose("ModelViewMat", tuple(M.T.ravel()))
        pose("ProjMat", tuple(P.T.ravel()))
        pose("ColorModulator", (1, 1, 1, 1))
        pose("FogColor", (*ciel, 1))
        pose("Place", (*(-o), 1.0))
        pose("Cap", (1.0, 0.0))
        pose("Eclairage", tuple(map(float, tailles["eclairage"])))
        pose("Brume", (70.0, 420.0, .97))
        for k in range(4):
            pose("Sampler%d" % k, k)
        voulus = choisir(R, o, plans)
        g.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
        g.disable(moderngl.BLEND)
        g.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        for genre in (0, 3, 1, 2):
            pose("Genre", (float(genre), 0.0))
            pose("Sampler0", 4 if genre in (1, 2) else 0)
            if genre in (1, 2):
                g.enable(moderngl.BLEND)
                ms.depth_mask = False
            if genre == 1:
                gl.glEnable(0x8037)
                gl.glPolygonOffset(ctypes.c_float(-1), ctypes.c_float(-8))
            else:
                gl.glDisable(0x8037)
            if genre == 2:
                g.disable(moderngl.CULL_FACE)
            for q in voulus:
                if q["genre"] == genre:
                    q["vao"].render(moderngl.TRIANGLES)
        ms.depth_mask = True
        assert gl.glGetError() == 0
        g.copy_framebuffer(net, ms)
        Image.frombytes("RGB", (L, H), net.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(sortie / ("v_%s.jpg" % nom), quality=92)
        print("%s : %d faces dans le champ, %d morceaux" % (nom, sum(q["n"] for q in voulus) // 4, len(voulus)), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
