"""Dessine le navire livré avec les vrais programmes du jeu (cargo, cargo_voile), les vrais fichiers du mod (navire.bin, vues.bin, images compressées) et les règles de ModeleCargo : ce que verra
un joueur, le nombre de faces dessinées, combien de fois l'écran est peint, et ce que ça coûte ici. Demande moderngl et un OpenGL 3.3 (Mesa suffit).
  python vrai_dessin.py <dossier assets/heraliz_evenements> <sortie> vue[,vue…]
  python vrai_dessin.py <assets> - vue[,vue…]     mesure seulement (1920 × 1080, sans lissage)
  python vrai_dessin.py <assets> - faces          faces dessinées au plus, partout à bord"""
import ctypes
import gzip
import math
import struct
import sys
import time
from pathlib import Path

import numpy as np

OPAQUE, DECALQUE, VERRE, TROUE = 0, 1, 2, 4
VUES = {"m_large": ((-10, 6, 210), (0, 6, 0), 70), "m_quai": ((12, 3.2, 27), (-8, 8, 0), 70), "m_pont": ((-20.5, 7.7, 3.4), (20, 9, -1), 70), "m_cabine": ((-34.2, 11.2, 1.8), (-35.6, 10.6, 5.6), 70),
        "m_machines": ((-22.6, -3.3, 1.6), (-36, -3.4, -1), 70), "large": ((78, 14, 62), (0, 4, 0), 46), "arriere": ((-86, 12, -40), (-46, 6, 0), 52), "loin": ((150, 18, 120), (0, 6, 0), 30), "quai": ((60, 1.6, 26), (30, 6, 0), 70),
        "pont": ((8.6, 8.2, -5.2), (34, 8.5, -4.6), 74), "pont2": ((-19.5, 7.7, 3.8), (-40, 11, -2), 72), "gaillard": ((36.6, 10.7, 4), (50, 9.8, -1), 74),
        "cabine": ((-37.8, 11.2, 1.7), (-40.6, 10.4, 5.6), 78), "couloir": ((-41.2, 11.2, .35), (-25, 10.7, -.2), 70), "passerelle": ((-35.8, 18.2, 5.4), (-26.5, 17.6, -1.8), 80),
        "cale1": ((34, -3.3, -4.4), (18, -4, 1), 76), "cale2": ((6.5, -3.3, -6), (-12, -4, 2), 76), "machines": ((-23, -3.3, 2), (-36, -3.6, -1.5), 78), "mess": ((-25.4, 7.7, 1.6), (-33, 6.8, 5.6), 76)}
NAVIRE = np.array((-55, -7, -9.)), np.array((55, 24, 9.))
SOMMET = np.dtype([("p", "<f4", 3), ("c", "u1", 4), ("uv", "<f4", 2), ("l", "<i2", 2), ("n", "i1", 3), ("_", "u1")])


def lire_navire(f):
    """Le fichier écrit par fabriquer.ecrire_navire."""
    b = gzip.decompress(f.read_bytes())
    q, np_, nb, nf = struct.unpack_from("<4I", b)
    assert q == 0x324E5A48
    o, P, B = 16, [], []
    for _ in range(np_):
        k = b[o]
        v = struct.unpack_from("<8f", b, o + 1 + k)
        P.append(dict(nom=b[o + 1:o + 1 + k].decode(), de=v[0], a=v[1], boite=(np.array(v[2:5]), np.array(v[5:8]))))
        o += 33 + k
    for _ in range(nb):
        v = struct.unpack_from("<BBHI6f", b, o)
        B.append(dict(partie=v[0], genre=v[1], nombre=v[2], premier=v[3], boite=(np.array(v[4:7]), np.array(v[7:10]))))
        o += 32
    assert o + nf * 128 == len(b), "octets en trop"
    return dict(parties=P, blocs=B, sommets=np.frombuffer(b, SOMMET, nf * 4, o))


def lire_vues(f, nb):
    """La table écrite par vues.py : une fonction oeil -> paquets vus, ou None là où il n'y en a pas."""
    if not f.exists():
        return lambda o: None
    b = gzip.decompress(f.read_bytes())
    q, x, y, z, t, nx, ny, nz, n, ns = struct.unpack_from("<I4f5i", b)
    assert q == 0x31565A48 and n == nb, "table des vues d'un autre navire"
    k = (nb + 7) // 8
    E = np.frombuffer(b, "u1", ns * k, 40).reshape(ns, k)
    C = np.frombuffer(b, "<i2", nx * ny * nz, 40 + ns * k).reshape(nz, ny, nx)

    def vus(o):
        i, j, l = [int(math.floor((a - m) / t)) for a, m in zip(o, (x, y, z))]
        if not (0 <= i < nx and 0 <= j < ny and 0 <= l < nz) or C[l, j, i] < 0:
            return None
        return np.unpackbits(E[C[l, j, i]], count=nb, bitorder="little") > 0
    return vus


def ecart(o, b):
    return float(np.linalg.norm(np.maximum(0, np.maximum(b[0] - o, o - b[1]))))


class Choix:
    """Mêmes règles que ModeleCargo.choisir : la version simple de loin ; à bord, les paquets que la table donne ; ailleurs, les distances. Puis les faces tournées vers l'oeil, du proche au loin."""

    def __init__(self, N, vues):
        self.N, self.vues = N, vues
        P = N["sommets"]["p"].reshape(-1, 4, 3).astype(float)
        self.milieu = P.mean(1)
        n = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
        self.normale = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
        self.d = (self.normale * P[:, 0]).sum(1)
        self.bloc = np.concatenate([np.full(b["nombre"], i) for i, b in enumerate(N["blocs"])])
        self.genre = np.array([b["genre"] for b in N["blocs"]])
        self.partie = np.array([b["partie"] for b in N["blocs"]])
        self.lointain = next(p["de"] for p in N["parties"] if p["nom"] == "loin")

    def faces(self, o, table=True):
        N, noms = self.N, [p["nom"] for p in self.N["parties"]]
        if ecart(o, NAVIRE) >= self.lointain:
            q = self.partie == noms.index("loin")
        else:
            q = self.vues(o) if table else None
            if q is None:
                p = np.array([a["nom"] != "loin" and a["de"] <= ecart(o, a["boite"]) < a["a"] for a in N["parties"]])[self.partie]
                k = noms.index("details")
                q = p & ((self.partie != k) | (np.array([ecart(o, b["boite"]) for b in N["blocs"]]) < N["parties"][k]["a"]))
        k = np.where(q[self.bloc])[0]
        g = self.genre[self.bloc[k]]
        k = k[((self.normale[k] @ o - self.d[k]) > -.6) | (g == VERRE)]
        g, e = self.genre[self.bloc[k]], np.linalg.norm(self.milieu[k] - o, axis=1)
        return {a: k[g == a][np.argsort(e[g == a] * (-1 if a == VERRE else 1), kind="stable")] for a in (OPAQUE, TROUE, DECALQUE, VERRE)}


def matrices(o, v, champ, l, h):
    f = np.array(v, float) - o
    f /= np.linalg.norm(f)
    d = np.cross(f, (0, 1, 0))
    d /= np.linalg.norm(d)
    u = np.cross(d, f)
    M = np.eye(4)
    M[:3, :3] = d, u, -f
    n, z, t = .05, 1000., 1 / math.tan(math.radians(champ) / 2)
    return M, np.array([[t * h / l, 0, 0, 0], [0, t, 0, 0], [0, 0, (z + n) / (n - z), 2 * z * n / (n - z)], [0, 0, -1, 0]])


def main(assets, sortie, quoi):
    N = lire_navire(assets / "cargo/navire.bin")
    choix = Choix(N, lire_vues(assets / "cargo/vues.bin", len(N["blocs"])))
    if quoi == "faces":
        pire = (0, None)
        for x in np.arange(-56, 56, 1.5):
            for y in (-3.3, 2.2, 7.7, 11.2, 14.7, 18.2, 22):
                for z in np.arange(-8, 8.1, 2):
                    o = np.array((x, y, z))
                    pire = max(pire, (sum(len(q) for q in choix.faces(o).values()), tuple(float(a) for a in o)), key=lambda q: q[0])
        print("au plus %d faces envoyées à la fois, sans compter ce que le champ enlève (oeil en %s)" % pire)
        return
    import moderngl
    from PIL import Image
    from carte_lumiere import minecraft
    g = moderngl.create_standalone_context(backend="egl")
    gl = ctypes.CDLL("libGL.so.1")
    code = {n: g.program(**{k: (assets / "shaders/core" / (n + e)).read_text() for k, e in (("vertex_shader", ".vsh"), ("fragment_shader", ".fsh"))}) for n in ("cargo", "cargo_voile")}

    def pose(n, v):
        for p in code.values():
            if n in p:
                p[n].value = v
    for k, nom in ((0, "couleur"), (3, "eclairage"), (4, "voile")):
        b = gzip.decompress((assets / ("cargo/%s.bin" % nom)).read_bytes())
        q, sorte, l, h, n = struct.unpack_from("<5I", b)
        assert q == 0x31495A48
        if nom == "eclairage":
            pose("Eclairage", (.5 / l, .5 / h))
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
        for a, v in ((0x813D, n - 1), (0x2801, 0x2701 if n > 1 else 0x2601), (0x2800, 0x2601), (0x2802, 0x812F), (0x2803, 0x812F)):
            gl.glTexParameteri(0x0DE1, a, v)
        assert gl.glGetError() == 0, nom
    vb, vn = g.buffer(N["sommets"].tobytes()), g.buffer((N["sommets"]["n"] / 127).astype("f4").tobytes())
    mesure = str(sortie) == "-"
    L, H, ech = (1920, 1080, 0) if mesure else (1600, 900, 4)
    ms = g.framebuffer([g.renderbuffer((L, H), 4, samples=ech)], g.depth_renderbuffer((L, H), samples=ech))
    net = ms if mesure else g.framebuffer([g.renderbuffer((L, H), 4)])
    compte = g.query(samples=True)
    for nom in quoi.split(","):
        nuit = nom.endswith("_nuit")
        o, v, champ = VUES[nom.replace("_nuit", "")]
        o, jour = np.array(o, float), .12 if nuit else 1.0
        M, P = matrices(o, v, champ, L, H)
        lm = g.texture((16, 16), 3, (minecraft(jour) * 255 + .5).astype("u1").tobytes(), alignment=1)
        lm.filter = moderngl.LINEAR, moderngl.LINEAR
        lm.repeat_x = lm.repeat_y = False
        lm.use(2)
        ciel = np.array((.62, .75, .88)) * (.05 + .95 * jour)
        for a, b in (("ModelViewMat", tuple(M.T.ravel())), ("ProjMat", tuple(P.T.ravel())), ("ColorModulator", (1, 1, 1, 1)), ("FogColor", (*ciel, 1)), ("Place", (*(-o), 1.0)), ("Cap", (1.0, 0.0)),
                     ("Brume", (70.0, 1 / 350, .97)), ("Sampler2", 2), ("Sampler3", 3)):
            pose(a, b)
        choisies = choix.faces(o)
        L_ = []
        for genre, k in choisies.items():
            if len(k):
                p = code["cargo" if genre == OPAQUE else "cargo_voile"]
                ib = g.buffer((k[:, None] * 4 + np.array((0, 1, 2, 2, 3, 0))).astype("u4").tobytes())
                L_.append((genre, g.vertex_array(p, [(vb, "3f4 4f1 2f4 2i2 4x1", "Position", "Color", "UV0", "UV2")] + [(vn, "3f4", "Normal")] * (genre != OPAQUE), ib)))

        def image(points=None):
            ms.use()
            ms.depth_mask = True
            ms.clear(*ciel, 1.0)
            for genre, va in L_:
                g.enable_only(moderngl.DEPTH_TEST | (0 if genre == VERRE else moderngl.CULL_FACE) | (moderngl.BLEND if genre in (DECALQUE, VERRE) else 0))
                g.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
                g.polygon_offset = (-1, -8) if genre == DECALQUE else (0, 0)
                ms.depth_mask = genre in (OPAQUE, TROUE)
                pose("Genre", (float(genre), 0.0))
                pose("Sampler0", 4 if genre in (DECALQUE, VERRE) else 0)
                if points is None:
                    va.render()
                else:
                    with compte:
                        va.render()
                    points.append(compte.samples / L / H)
            ms.depth_mask = True
        image()
        assert gl.glGetError() == 0
        texte = "%s : %s faces envoyées" % (nom, " + ".join(str(len(k)) for k in choisies.values()))
        if mesure:
            points, T = [], []
            image(points)
            for _ in range(9):
                t = time.perf_counter()
                image()
                gl.glFinish()
                T.append(time.perf_counter() - t)
            texte += ", %.2f écran peint, %.0f ms (au mieux %.0f)" % (sum(points), sorted(T)[4] * 1e3, min(T) * 1e3)
        else:
            g.copy_framebuffer(net, ms)
            Image.frombytes("RGB", (L, H), net.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(sortie / ("v_%s.jpg" % nom), quality=92)
        print(texte, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
