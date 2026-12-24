#!/usr/bin/env python3
"""Rendus des skins sans lancer le jeu : python3 rendre.py travaux.json (format : README.md).

Depuis le 24/12 (remplace rendre.js et apercu.html) : les VRAIS programmes du jeu (camo.vsh ou camo_12<n>.vsh, camo_<n>.fsh, en
#version 150), avec la position au repos donnée par chaque sommet (CamoRepos = 1, comme les armes en main), les textures
partagées calculées par le code du jeu (CalculTextures.java, compilé et lancé une fois) et l'éclairage des entités. Pilote :
OpenGL de la machine, ou Mesa llvmpipe sans écran (EGL). Besoin : moderngl, numpy, Pillow, et un JDK (celui de la fabrication).
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import moderngl
import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
ARMES = ICI.parents[1]
CORE = ARMES / "dessins" / "heralisz_camo" / "shaders" / "core"
CALCUL = ARMES / "src" / "client" / "java" / "fr" / "heralisz" / "camo" / "client" / "CalculTextures.java"
# planche de dessins des skins (Sampler7) : l'image livrée avec le mod
PLANCHE = ARMES / "src" / "client" / "resources" / "assets" / "heralisz_camo" / "textures" / "decor" / "dessins.png"
sys.path.insert(0, str(ICI))
from verif_glsl import pretraiter, sommets_de  # noqa: E402


# ---------------------------------------------------------------------------------------------- matrices (lignes x colonnes)
def rx(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.0]])


def ry(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.0]])


def rz(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def tr(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z)
    return m


def persp(fov, aspect, n, f):
    t = 1 / math.tan(math.radians(fov) / 2)
    return np.array([[t / aspect, 0, 0, 0], [0, t, 0, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])


def vue(arme, o):
    """(modèle -> vue, projection, vue -> monde pour les reflets) : mêmes vues et mêmes réglages que l'ancien aperçu."""
    c, s, k = arme["centre"], arme["taille"], arme["canon"]
    w, h = o.get("w", 640), o.get("h", 360)
    yaw = (90 if k[0] > 0 else -90) if k[0] else (180 if k[2] > 0 else 0)
    centre = tr(-c[0], -c[1], -c[2])
    if o.get("vue") == "icone":
        # icône d'inventaire : profil penché, sans perspective, cadré sur l'arme
        r = rz(o.get("roule", -34)) @ rx(o.get("incline", 0)) @ ry(o.get("tourne", 0)) @ ry(-90) @ ry(-yaw) @ centre
        q = (r @ np.c_[arme["pos"], np.ones(len(arme["pos"]))].T).T
        x0, x1, y0, y1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
        demi = max(x1 - x0, (y1 - y0) * w / h) / 2 * (1 + o.get("marge", 0))
        loin = s * 30
        v = tr(-(x0 + x1) / 2, -(y0 + y1) / 2, -loin) @ r
        n, f = loin - s * 2, loin + s * 2
        p = np.array([[1 / demi, 0, 0, 0], [0, w / h / demi, 0, 0], [0, 0, -2 / (f - n), -(f + n) / (f - n)], [0, 0, 0, 1]])
        return v, p, (ry(o.get("envYaw", 35)) @ rx(o.get("envPitch", 2)))[:3, :3]
    if o.get("vue") == "fps":
        v = tr(s * o.get("dx", 0.2), -s * o.get("dy", 0.13), -s * o.get("dz", 0.55)) @ ry(o.get("tourne", 5)) \
            @ rz(o.get("roule", 0)) @ rx(o.get("incline", 2)) @ ry(-yaw) @ centre
        return v, persp(o.get("fov", 70), w / h, s * 0.02, s * 20), (ry(-o.get("envYaw", 0)) @ rx(-o.get("envPitch", 0)))[:3, :3]
    r = rz(o.get("roule", 0)) @ rx(o.get("pitch", 0)) @ ry(o.get("yaw", 0))
    v = tr(s * o.get("dx", 0), s * o.get("dy", 0), -s * 1.25 / o.get("zoom", 1)) @ r @ centre
    return v, persp(o.get("fov", 44), w / h, s * 0.05, s * 10), np.linalg.inv(r)[:3, :3]


# ------------------------------------------------------------------------------------------------------------------- banc
class Apercu:
    def __init__(self, donnees):
        try:
            self.ctx = moderngl.create_standalone_context(require=330)
        except Exception:
            self.ctx = moderngl.create_standalone_context(backend="egl", require=330)
        self.donnees = Path(donnees)
        self.armes, self.programmes, self.cible = {}, {}, None
        c = self.ctx
        blanc = np.full((16, 16, 4), 255, np.uint8).tobytes()
        self.lumieres = c.texture((16, 16), 4, blanc)      # plein jour
        self.vide = c.texture((1, 1), 4, bytes(4))
        self.partagees = self.textures()

    def textures(self):
        """Textures partagées des skins, écrites par le code du jeu (gardées à côté des armes préparées)."""
        d = self.donnees / "textures_partagees"
        if not (d / "decor_5.f32").exists() or (d / "decor_5.f32").stat().st_mtime < CALCUL.stat().st_mtime:
            with tempfile.TemporaryDirectory() as t:
                subprocess.run(["javac", "-encoding", "UTF-8", "-d", t, str(CALCUL), str(ICI / "Ecrire.java")], check=True)
                subprocess.run(["java", "-cp", t, "Ecrire", str(d)], check=True)
        c, out = self.ctx, {}
        for unite, nom in ((4, "nuages"), (5, "cellules")):
            a = np.fromfile(d / (nom + ".f32"), np.float32).reshape(-1, 3)
            n = int(round(math.sqrt(len(a))))
            b = np.c_[a, np.ones(len(a), np.float32)]
            x = c.texture((n, n), 4, (np.clip(b, 0, 1) * 65535 + 0.5).astype(np.uint16).tobytes(), dtype="nu2", internal_format=0x8059)
            x.build_mipmaps()
            x.repeat_x = x.repeat_y = True
            out[unite] = x
        a = np.fromfile(d / "decor_0.f32", np.float32)
        n = int(round(math.sqrt(len(a) / 3)))
        x = c.texture((n, n), 3, a.tobytes(), dtype="f4", internal_format=0x8C3A)
        x.build_mipmaps(0, 5)
        for l in range(1, 6):
            x.write(np.fromfile(d / ("decor_%d.f32" % l), np.float32).tobytes(), level=l)
        x.repeat_x = x.repeat_y = False
        out[6] = x
        # planche de dessins : comme TexturesPartagees.Planche (réductions jusqu'à 8 texels par case, bords tenus) ; absente : rien de dessiné
        if PLANCHE.exists():
            im = Image.open(PLANCHE).convert("RGBA")
            # sur 16 bits : llvmpipe lisse une image de 8 bits au 1/256 près, une vraie carte graphique bien plus finement
            x = c.texture(im.size, 4, (np.asarray(im).astype(np.uint16) * 257).tobytes(), dtype="nu2")
            x.build_mipmaps(0, 5)
        else:
            print("[apercu] pas de planche de dessins (%s) : les skins qui la lisent sont rendus sans leurs dessins" % PLANCHE.name)
            x = c.texture((4, 4), 4, bytes(64))
        x.repeat_x = x.repeat_y = False
        out[7] = x
        for x in out.values():
            x.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        return out

    def arme(self, nom):
        """Arme préparée par prep.py : deux triangles par face, remis en quads comme dans le jeu."""
        if nom not in self.armes:
            d = json.loads((self.donnees / (nom + ".json")).read_text(encoding="utf-8"))
            def quads(v, n):
                return np.array(v, np.float32).reshape(-1, 6, n)[:, [0, 1, 2, 5]].reshape(-1, n)
            pos, repos = quads(d["pos"], 3), np.c_[quads(d["cam"], 3), quads(d["part"], 1)]
            im = Image.open(self.donnees / d["texture"]).convert("RGBA")
            t = self.ctx.texture(im.size, 4, im.tobytes())
            t.filter = (moderngl.NEAREST, moderngl.NEAREST)
            # direction du canon dans le repère du rendu : l'axe qui suit la longueur de l'arme
            cor = [np.corrcoef(pos[:, k], repos[:, 0])[0, 1] if np.ptp(pos[:, k]) > 1e-6 else 0 for k in range(3)]
            k = int(np.argmax(np.abs(cor))); canon = [0, 0, 0]; canon[k] = int(np.sign(cor[k]))
            self.armes[nom] = dict(pos=pos, nrm=quads(d["nrm"], 3), uv=quads(d["uv"], 2), repos=repos, tex=t, centre=d["center"], taille=d["size"], canon=canon)
        return self.armes[nom]

    def programme(self, nom, defines, remplacer):
        cle = (nom, tuple(defines), json.dumps(remplacer))
        if cle not in self.programmes:
            vs = pretraiter(sommets_de(nom).read_text(encoding="utf-8"))
            for vieux, neuf in remplacer:
                if vs.count(vieux) != 1:
                    raise SystemExit("[apercu] texte à remplacer introuvable dans %s : %s" % (sommets_de(nom).name, vieux[:80]))
                vs = vs.replace(vieux, neuf)
            if defines:                                    # branche du gabarit absente du programme livré (APERCU_GIVRE)
                sys.path.insert(0, str(ICI.parent))
                import generer_camos as g
                fs = g.programme(g.GABARIT.read_text(encoding="utf-8"), dict({"CAMO_ID": int(nom[5:])}, **{x: 1 for x in defines}), "")
            else:
                fs = (CORE / (nom + ".fsh")).read_text(encoding="utf-8")
            self.programmes[cle] = self.ctx.program(vertex_shader=vs, fragment_shader=pretraiter(fs))
        return self.programmes[cle]

    def rendre(self, nom, camo, o, defines=(), remplacer=()):
        """Image RGBA de l'arme avec ce skin (camo : son numéro ; o : réglages de la vue, README.md)."""
        p, a = self.programme("camo_%d" % o.get("programme", camo), defines, remplacer), self.arme(nom)
        v, proj, iv = vue(a, o)
        w, h, n = o.get("w", 640), o.get("h", 360), len(a["pos"])
        b = np.zeros(n, dtype=[("Position", "3f4"), ("Color", "4f4"), ("UV0", "2f4"), ("UV1", "2i4"), ("UV2", "2i4"), ("Normal", "3f4")])
        b["Position"] = (v @ np.c_[a["pos"], np.ones(n)].T).T[:, :3]
        b["Normal"] = a["nrm"] @ v[:3, :3].T
        b["UV0"], b["UV2"] = a["uv"], (240, 240)
        # position au repos : 16 bits par axe dans la couleur et UV1 (camo.vsh, CamoRepos)
        x = np.floor((np.clip(a["repos"][:, :3], -1, 1) + 1) * 32767.5 + 0.5).astype(np.int64)
        b["Color"] = np.stack([x[:, 0] & 255, x[:, 0] >> 8, x[:, 1] & 255, x[:, 1] >> 8], 1) / 255.0
        b["UV1"] = np.stack([np.where(x[:, 2] > 32767, x[:, 2] - 65536, x[:, 2]), np.floor(a["repos"][:, 3] * 255 + 0.5)], 1)
        q = np.arange(0, n, 4)
        tri = np.stack([q, q + 1, q + 2, q + 2, q + 3, q], 1).astype(np.int32)
        c = self.ctx
        if self.cible is None or self.cible.size != (w, h):
            self.cible = c.framebuffer([c.texture((w, h), 4)], c.depth_texture((w, h)))
        fmt, noms = [], []
        for k in b.dtype.names:
            t = b.dtype[k]
            f = "%d%s" % (t.shape[0], "i4" if t.base == np.int32 else "f4")
            fmt.append(f if k in p else "%dx" % t.itemsize)
            noms += [k] if k in p else []
        tampon, faces = c.buffer(b.tobytes()), c.buffer(tri.tobytes())
        vao = c.vertex_array(p, [(tampon, " ".join(fmt), *noms)], faces)
        l0, l1 = iv.T @ np.array([0.2, 1.0, -0.7]), iv.T @ np.array([-0.2, 1.0, 0.7])
        val = {"ModelViewMat": np.eye(4), "ProjMat": proj, "IViewRotMat": iv, "ColorModulator": (1, 1, 1, 1), "FogStart": 1e6, "FogEnd": 2e6,
               "FogColor": (0, 0, 0, 0), "FogShape": 0, "Light0_Direction": tuple(l0), "Light1_Direction": tuple(l1), "CamoId": camo,
               "CamoTime": float(o.get("temps", 0)), "CamoUvRect": tuple(o.get("uv_rect", (0, 0, 1, 1))), "CamoEtat": tuple(o.get("etat", (0, 1))), "CamoRepos": 1}
        for k, z in val.items():
            if k in p:
                if isinstance(z, np.ndarray):
                    p[k].write(z.T.astype(np.float32).tobytes())
                else:
                    p[k].value = z
        for u, t in {0: a["tex"], 2: self.lumieres, 3: self.vide, **self.partagees}.items():
            t.use(u)
            if "Sampler%d" % u in p:
                p["Sampler%d" % u].value = u
        self.cible.use()
        c.clear(0, 0, 0, 0)
        c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
        c.disable(moderngl.BLEND)
        vao.render()
        im = np.frombuffer(self.cible.read(components=4), np.uint8).reshape(h, w, 4)[::-1]
        for x in (vao, tampon, faces):
            x.release()
        return Image.fromarray(im.copy())


def main():
    t = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    b, n = Apercu(t["donnees"]), 0
    for passe in t["passes"]:
        for r in passe["rendus"]:
            im = b.rendre(r["arme"], r["camo"], r, passe.get("defines", []), passe.get("sommets", []))
            s = Path(r["sortie"])
            s.parent.mkdir(parents=True, exist_ok=True)
            im.save(s)
            n += 1
    print("[apercu] %d rendus" % n)


if __name__ == "__main__":
    main()
