"""Les vrais programmes d'affichage du mod (assets/airstrike/shaders/core), exécutés hors du jeu par le pilote logiciel de la machine (EGL, sans écran) :
mêmes sommets, même format, même mélange que dans le jeu. Un aperçu qui refait le calcul de son côté ne voit pas les fautes d'un programme (26/12 : fumée
toute blanche en jeu, bonne dans l'aperçu)."""
import ctypes as C
import json
import os
import re
from pathlib import Path

import numpy as np

SHADERS = Path(__file__).resolve().parents[2] / "src/client/resources/assets/airstrike/shaders/core"
CLIENT = Path(__file__).resolve().parents[2] / "src/client/java/fr/heraliz/airstrike/client/ClientSetup.java"
FORMATS = {"BLOCK": ["Position", "Color", "UV0", "UV2", "Normal"], "NEW_ENTITY": ["Position", "Color", "UV0", "UV1", "UV2", "Normal"],
           "POSITION_TEX_COLOR_NORMAL": ["Position", "UV0", "Color", "Normal"], "POSITION": ["Position"]}
# format NEW_ENTITY de Minecraft : 36 octets par sommet
SOMMET = np.dtype([("p", "<f4", 3), ("c", "u1", 4), ("uv", "<f4", 2), ("uv1", "<i2", 2), ("uv2", "<i2", 2), ("n", "i1", 3), ("vide", "i1")])
ATTRIBUTS = [(3, 0x1406, False, 0), (4, 0x1401, True, 12), (2, 0x1406, False, 16), (2, 0x1402, None, 24), (2, 0x1402, None, 28), (3, 0x1400, True, 32)]


class Contexte:
    def __init__(self, L, H):
        os.environ.setdefault("EGL_PLATFORM", "surfaceless")
        os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
        E = self.E = C.CDLL("libEGL.so.1")
        for f in ("eglGetDisplay", "eglCreateContext", "eglGetProcAddress"):
            getattr(E, f).restype = C.c_void_p
        E.eglGetProcAddress.argtypes = [C.c_char_p]
        d = C.c_void_p(E.eglGetDisplay(None))
        assert E.eglInitialize(d, None, None), "EGL indisponible"
        assert E.eglBindAPI(0x30A2)
        cfg, n = C.c_void_p(), C.c_int()
        assert E.eglChooseConfig(d, (C.c_int * 5)(0x3040, 0x0008, 0x3033, 0, 0x3038), C.byref(cfg), 1, C.byref(n)) and n.value
        ctx = C.c_void_p(E.eglCreateContext(d, cfg, None, (C.c_int * 7)(0x3098, 3, 0x30FB, 2, 0x30FD, 1, 0x3038)))
        assert E.eglMakeCurrent(d, None, None, ctx), "pas de contexte OpenGL 3.2"
        self.L, self.H = L, H
        g = self.g
        self.pilote = C.CFUNCTYPE(C.c_char_p, C.c_uint)(E.eglGetProcAddress(b"glGetString"))(0x1F01).decode()
        fb, tx = C.c_uint(), (C.c_uint * 2)()
        g("glGenFramebuffers")(1, C.byref(fb))
        self.cadre = fb.value
        g("glBindFramebuffer")(0x8D40, fb.value)
        g("glGenTextures")(2, tx)
        for t, i, f, ty, at in ((tx[0], 0x8058, 0x1908, 0x1401, 0x8CE0), (tx[1], 0x81A6, 0x1902, 0x1405, 0x8D00)):
            g("glBindTexture")(0x0DE1, t)
            g("glTexImage2D")(0x0DE1, 0, i, L, H, 0, f, ty, None)
            g("glFramebufferTexture2D")(0x8D40, at, 0x0DE1, t, 0)
        assert g("glCheckFramebufferStatus")(0x8D40) == 0x8CD5
        g("glViewport")(0, 0, L, H)
        vao = C.c_uint()
        g("glGenVertexArrays")(1, C.byref(vao))
        g("glBindVertexArray")(vao.value)

    def g(self, nom):
        """Fonction OpenGL : flottants en float C, entiers et pointeurs tels quels."""
        p = self.E.eglGetProcAddress(nom.encode())

        def appel(*a):
            t, v = [], []
            for x in a:
                if isinstance(x, float):
                    t.append(C.c_float)
                elif isinstance(x, (int, np.integer)):
                    t.append(C.c_ssize_t)
                    x = int(x)
                else:
                    t.append(C.c_void_p)
                    x = None if x is None else C.cast(x, C.c_void_p)
                v.append(x)
            return C.CFUNCTYPE(C.c_int, *t)(p)(*v)
        return appel

    def programme(self, nom):
        """Compile et lie comme ShaderInstance : la place de chaque attribut vient du format déclaré à l'enregistrement (ClientSetup), PAS du fichier json.
        Un format déclaré qui n'est pas celui des sommets envoyés décale tout, sans aucune erreur au journal (fumée blanche du 26/12)."""
        g, j = self.g, json.loads((SHADERS / (nom + ".json")).read_text())
        p = g("glCreateProgram")()
        for fichier, ext, ty in ((j["vertex"], ".vsh", 0x8B31), (j["fragment"], ".fsh", 0x8B30)):
            s, b = g("glCreateShader")(ty), C.create_string_buffer((SHADERS / (fichier.split(":")[1] + ext)).read_bytes())
            g("glShaderSource")(s, 1, C.byref(C.c_char_p(C.addressof(b))), None)
            g("glCompileShader")(s)
            self.verifier("glGetShaderiv", "glGetShaderInfoLog", s, 0x8B81, nom + ext)
            g("glAttachShader")(p, s)
        declare = re.search(r'"%s"\), DefaultVertexFormat\.(\w+)' % nom, CLIENT.read_text(encoding="utf-8"))[1]
        if sorted(j["attributes"]) != sorted(FORMATS[declare]):
            print(f"ATTENTION {nom} : format déclaré {declare} {FORMATS[declare]}, attributs du programme {j['attributes']}")
        for i, a in enumerate(FORMATS[declare]):
            g("glBindAttribLocation")(p, i, C.create_string_buffer(a.encode()))
        g("glLinkProgram")(p)
        self.verifier("glGetProgramiv", "glGetProgramInfoLog", p, 0x8B82, nom)
        g("glUseProgram")(p)
        for i, s in enumerate(j["samplers"]):
            g("glUniform1i")(self.place(p, s["name"]), i)
        for u in j["uniforms"]:
            self.uniforme(p, u["name"], u["values"])
        return p

    def verifier(self, iv, log, o, quoi, nom):
        v = C.c_int()
        self.g(iv)(o, quoi, C.byref(v))
        if not v.value:
            b = C.create_string_buffer(4000)
            self.g(log)(o, 4000, None, b)
            raise SystemExit(f"{nom} : {b.value.decode()}")

    def place(self, p, nom):
        return self.g("glGetUniformLocation")(p, C.create_string_buffer(nom.encode()))

    def uniforme(self, p, nom, v):
        i, a = self.place(p, nom), np.asarray(v, "<f4").ravel()
        if i < 0:
            return
        t = a.ctypes.data_as(C.c_void_p)
        if a.size == 16:
            self.g("glUniformMatrix4fv")(i, 1, 0, t)          # par colonnes, comme JOML
        else:
            self.g(f"glUniform{a.size}fv")(i, 1, t)

    def texture(self, unite, im, niveaux=3):
        g, t = self.g, C.c_uint()
        im = np.ascontiguousarray(im)
        g("glActiveTexture")(0x84C0 + unite)
        g("glGenTextures")(1, C.byref(t))
        g("glBindTexture")(0x0DE1, t.value)
        g("glTexImage2D")(0x0DE1, 0, 0x8058, im.shape[1], im.shape[0], 0, 0x1908, 0x1401, im.ctypes.data_as(C.c_void_p))
        g("glTexParameteri")(0x0DE1, 0x813D, niveaux)
        if niveaux:
            g("glGenerateMipmap")(0x0DE1)
        g("glTexParameteri")(0x0DE1, 0x2801, 0x2701 if niveaux else 0x2601)
        g("glTexParameteri")(0x0DE1, 0x2800, 0x2601)
        for w in (0x2802, 0x2803):
            g("glTexParameteri")(0x0DE1, w, 0x812F)

    def fond(self, img, prof):
        """Image déjà là (RVB 0..1, ligne du haut d'abord) et sa profondeur (0..1)."""
        g = self.g
        a = np.ascontiguousarray(np.dstack([np.clip(img, 0, 1) * 255, np.full(img.shape[:2], 255.0)])[::-1].astype(np.uint8))
        z = np.ascontiguousarray(np.asarray(prof)[::-1].astype("<f4"))
        g("glActiveTexture")(0x84C0 + 5)
        g("glBindFramebuffer")(0x8D40, self.cadre)
        t = (C.c_uint * 2)()
        g("glGenTextures")(2, t)
        for k, (i, f, ty, d, at) in enumerate(((0x8058, 0x1908, 0x1401, a, 0x8CE0), (0x81A6, 0x1902, 0x1406, z, 0x8D00))):
            g("glBindTexture")(0x0DE1, t[k])
            g("glTexImage2D")(0x0DE1, 0, i, self.L, self.H, 0, f, ty, d.ctypes.data_as(C.c_void_p))
            g("glFramebufferTexture2D")(0x8D40, at, 0x0DE1, t[k], 0)
        assert g("glCheckFramebufferStatus")(0x8D40) == 0x8CD5

    def dessiner(self, s, profond=False):
        """Quadrilatères (4 sommets chacun), mélange de la nuée : ONE, 1 - alpha ; profondeur lue, écrite seulement si ``profond`` (plaques)."""
        g, n = self.g, len(s) // 4
        vb = (C.c_uint * 2)()
        g("glGenBuffers")(2, vb)
        g("glBindBuffer")(0x8892, vb[0])
        g("glBufferData")(0x8892, s.nbytes, s.ctypes.data_as(C.c_void_p), 0x88E4)
        for i, (k, ty, norme, o) in enumerate(ATTRIBUTS):
            g("glEnableVertexAttribArray")(i)
            if norme is None:
                g("glVertexAttribIPointer")(i, k, ty, 36, C.c_void_p(o))
            else:
                g("glVertexAttribPointer")(i, k, ty, int(norme), 36, C.c_void_p(o))
        q = np.arange(n, dtype="<u4")[:, None] * 4
        ix = np.ascontiguousarray((q + np.array([0, 1, 2, 2, 3, 0], "<u4")).astype("<u4"))
        g("glBindBuffer")(0x8893, vb[1])
        g("glBufferData")(0x8893, ix.nbytes, ix.ctypes.data_as(C.c_void_p), 0x88E4)
        g("glEnable")(0x0BE2)
        g("glBlendFunc")(1, 0x0303)
        g("glEnable")(0x0B71)
        g("glDepthFunc")(0x0203)
        g("glDepthMask")(int(profond))
        g("glDrawElements")(4, ix.size, 0x1405, None)
        e = g("glGetError")()
        assert e == 0, f"erreur OpenGL {e:#x}"

    def demi(self, plaques, s, proche=0.05, loin=384.0):
        """Fumée en demi-taille, comme DemiEcran : profondeur relue en petit, dessin, puis reposée d'après la profondeur."""
        g, L, H = self.g, (self.L + 1) // 2, (self.H + 1) // 2
        if not hasattr(self, "petit"):
            fb, tx = (C.c_uint * 2)(), (C.c_uint * 3)()
            g("glGenFramebuffers")(2, fb)
            g("glGenTextures")(3, tx)
            g("glActiveTexture")(0x84C0 + 6)
            for t, i, f, ty, li in ((tx[0], 0x8058, 0x1908, 0x1401, 0x2601), (tx[1], 0x8230, 0x8227, 0x1406, 0x2601), (tx[2], 0x81A6, 0x1902, 0x1405, 0x2600)):
                g("glBindTexture")(0x0DE1, t)
                g("glTexImage2D")(0x0DE1, 0, i, L, H, 0, f, ty, None)
                for w, v in ((0x2801, li), (0x2800, li), (0x2802, 0x812F), (0x2803, 0x812F)):
                    g("glTexParameteri")(0x0DE1, w, v)
            g("glBindFramebuffer")(0x8D40, fb[0])
            for at, t in ((0x8CE0, tx[0]), (0x8CE1, tx[1]), (0x8D00, tx[2])):
                g("glFramebufferTexture2D")(0x8D40, at, 0x0DE1, t, 0)
            assert g("glCheckFramebufferStatus")(0x8D40) == 0x8CD5
            self.petit = (fb[0], fb[1], tx[0], tx[1], self.programme("demi_profondeur"), self.programme("demi_pose"))
        petit, plein, fumee, profs, pp, pq = self.petit
        lire = C.c_int()
        for at, nom in ((0x8CE0, "coul"), (0x8D00, "prof")):          # images de l'écran en cours
            g("glBindFramebuffer")(0x8D40, self.cadre)
            g("glGetFramebufferAttachmentParameteriv")(0x8D40, at, 0x8CD1, C.byref(lire))
            setattr(self, nom, lire.value)
        g("glActiveTexture")(0x84C0 + 6)
        g("glBindTexture")(0x0DE1, self.prof)
        for w, v in ((0x2801, 0x2600), (0x2800, 0x2600)):
            g("glTexParameteri")(0x0DE1, w, v)

        def carre(p, textures):
            g("glUseProgram")(p)
            for i, (n, t) in enumerate(textures):
                g("glActiveTexture")(0x84C0 + 6 + i)
                g("glBindTexture")(0x0DE1, t)
                g("glUniform1i")(self.place(p, n), 6 + i)
            self.uniforme(p, "Taille", [self.L, self.H])
            self.uniforme(p, "Petite", [L, H])
            self.uniforme(p, "Vue", [proche, loin])
            v = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, -1, 0], [1, 1, 0], [-1, 1, 0]], "<f4")
            b = C.c_uint()
            g("glGenBuffers")(1, C.byref(b))
            g("glBindBuffer")(0x8892, b.value)
            g("glBufferData")(0x8892, v.nbytes, v.ctypes.data_as(C.c_void_p), 0x88E4)
            for i in range(1, 6):
                g("glDisableVertexAttribArray")(i)
            g("glEnableVertexAttribArray")(0)
            g("glVertexAttribPointer")(0, 3, 0x1406, 0, 12, C.c_void_p(0))
            g("glDrawArrays")(4, 0, 6)
        g("glBindFramebuffer")(0x8D40, petit)
        g("glViewport")(0, 0, L, H)
        g("glDrawBuffer")(0x8CE0)
        g("glClearColor")(0.0, 0.0, 0.0, 0.0)
        g("glClear")(0x4000)
        g("glDrawBuffer")(0x8CE1)
        g("glEnable")(0x0B71)
        g("glDepthFunc")(0x0207)
        g("glDepthMask")(1)
        g("glDisable")(0x0BE2)
        carre(pp, [("Profondeur", self.prof)])
        g("glDrawBuffer")(0x8CE0)
        g("glUseProgram")(self.p)
        if len(plaques):
            self.dessiner(plaques, True)
        self.dessiner(s)
        g("glBindFramebuffer")(0x8D40, plein)
        g("glFramebufferTexture2D")(0x8D40, 0x8CE0, 0x0DE1, self.coul, 0)
        g("glViewport")(0, 0, self.L, self.H)
        g("glDisable")(0x0B71)
        g("glEnable")(0x0BE2)
        g("glBlendFunc")(1, 0x0303)
        carre(pq, [("Fumee", fumee), ("Loin", profs), ("Profondeur", self.prof)])
        g("glBindFramebuffer")(0x8D40, self.cadre)
        g("glEnable")(0x0B71)
        g("glUseProgram")(self.p)
        e = g("glGetError")()
        assert e == 0, f"erreur OpenGL {e:#x}"

    def lire(self):
        a = np.zeros((self.H, self.L, 4), np.uint8)
        self.g("glReadPixels")(0, 0, self.L, self.H, 0x1908, 0x1401, a.ctypes.data_as(C.c_void_p))
        return a[::-1, :, :3]
