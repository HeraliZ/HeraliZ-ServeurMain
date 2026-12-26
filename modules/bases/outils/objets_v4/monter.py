#!/usr/bin/env python3
"""
Monte les objets : réduit les photos (cuire.py) à la densité du jeu, les range dans la texture et fabrique les modèles de bloc
(fermé, ouvert, annexe, pièces mobiles, variantes collées au mur, objet en main), comme coffres_modeles.installer.

    python monter.py malle_chantier [...]      écrit la texture montée dans le dossier de travail et contrôle les faces confondues
                                               (installer.py écrit les modèles)
"""
import argparse

import numpy as np
from PIL import Image

from base import DENSITE, TRAVAIL, cm, fichier_photo
import objets

BORD = 2                 # points de marge autour de chaque face (couleur du bord prolongée)


# =============================================================================================== photos -> faces
def lineaire(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srvb(a):
    a = np.clip(a, 0, None)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def boucher(rgb, alpha):
    """Points vides : couleur des voisins pleins les plus proches (de proche en proche)."""
    rgb, plein = rgb.copy(), alpha > 0.5
    if not plein.any():
        rgb[:] = 0.02
        return rgb
    while not plein.all():
        som = np.zeros_like(rgb)
        nb = np.zeros(plein.shape)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not (dx or dy):
                    continue
                p = np.zeros_like(plein)
                r = np.zeros_like(rgb)
                H, W = plein.shape
                ys, xs = slice(max(0, dy), H + min(0, dy)), slice(max(0, dx), W + min(0, dx))
                yo, xo = slice(max(0, -dy), H + min(0, -dy)), slice(max(0, -dx), W + min(0, -dx))
                p[ys, xs] = plein[yo, xo]
                r[ys, xs] = rgb[yo, xo] * plein[yo, xo][..., None]
                som += r
                nb += p
        nouv = ~plein & (nb > 0)
        rgb[nouv] = som[nouv] / nb[nouv][:, None]
        plein = plein | nouv
    return rgb


def reduire(im, w, h):
    """Photo -> face de w × h points : Lanczos, couleur pondérée par l'opacité, léger accentuage."""
    a = np.asarray(im.convert("RGBA"), float) / 255
    al = a[..., 3]
    lin = lineaire(a[..., :3]) * al[..., None]
    can = [np.asarray(Image.fromarray(c.astype(np.float32)).resize((w, h), Image.LANCZOS)) for c in (*np.moveaxis(lin, -1, 0), al)]
    al2 = np.clip(can[3], 0, 1)
    rgb = np.stack(can[:3], -1) / np.maximum(al2, 1e-3)[..., None]
    return np.clip(srvb(rgb), 0, 1), al2


def accentuer(rgb, force=0.55, rayon=0.8):
    """Léger accentuage de la clarté seule (sur les couleurs, il cernerait le laiton de bleu)."""
    lum = rgb @ [0.299, 0.587, 0.114]
    h, w = lum.shape
    p = np.pad(lum, 2, mode="edge").astype(np.float32)
    k = np.exp(-(np.arange(-2, 3) ** 2) / (2 * rayon ** 2))
    k /= k.sum()
    flou = sum(k[i] * p[i:i + h, 2:2 + w] for i in range(5))                  # les colonnes, puis les lignes
    q = np.pad(flou, ((0, 0), (2, 2)), mode="edge")
    flou = sum(k[i] * q[:, i:i + w] for i in range(5))
    neuf = np.clip(lum + (lum - flou) * force, 0, 1)
    r = np.clip(neuf / np.maximum(lum, 0.02), 0.45, 1.8)
    return np.clip(rgb * r[..., None], 0, 1)


def retoucher(rgb, r, gain=1.0):
    """Retouche commune à toutes les faces d'un objet : clarté (gamma), contraste, saturation, teinte."""
    g = r.get("gamma", 1.0)
    rgb = np.clip(rgb, 0, 1) ** g
    k = r.get("contraste", 1.0)
    p = r.get("pivot", 0.35)
    rgb = np.clip(p + (rgb - p) * k, 0, 1)
    lum = (rgb @ [0.299, 0.587, 0.114])[..., None]
    rgb = lum + (rgb - lum) * r.get("saturation", 1.0)
    rgb = rgb * np.array(r.get("teinte", (1, 1, 1))) * r.get("clarte", 1.0) * gain
    return np.clip(rgb, 0, 1)


def face_finie(ob, c, f):
    w, h = (int(round(v * DENSITE)) for v in c.taille_face(f))
    w, h = max(1, w), max(1, h)
    fic = fichier_photo(ob, c, f)
    if not fic.exists():
        return np.dstack([np.full((h, w, 3), (0.6, 0.0, 0.6)), np.ones((h, w))])
    rgb, al = reduire(Image.open(fic), w, h)
    ajour = c.k.get("ajour")
    rgb = boucher(rgb, al)
    if min(w, h) >= 3:
        rgb = accentuer(rgb, ob.reglage.get("accent", 0.55))
    rgb = retoucher(rgb, ob.reglage, c.gain.get(f, 1.0))
    bas, haut = ob.reglage.get("degrade", (1.0, 1.0))
    if f in ("north", "south", "east", "west") and bas != haut and not c.lumineux:      # un peu plus clair en haut, plus sombre au pied
        H = max(float(q.b[1]) for q in ob.m.cubes)
        y = np.linspace(float(c.b[1]), float(c.a[1]), h)[:, None, None] / H
        rgb = np.clip(rgb * (bas + (haut - bas) * y), 0, 1)
    return np.dstack([rgb, (al > 0.5).astype(float) if ajour else np.ones((h, w))])


# =============================================================================================== texture
def ranger(faces, tailles=(256, 512, 1024)):
    """Range les faces par étagères dans la plus petite texture carrée qui les contient."""
    ordre = sorted(range(len(faces)), key=lambda i: (-faces[i].shape[0], -faces[i].shape[1]))
    for T in tailles:
        x = y = rangee = 0
        places = [None] * len(faces)
        ok = True
        libres = []                              # restes au bout des étagères : (x, y, w, h)
        for i in ordre:
            h, w = faces[i].shape[0] + 2 * BORD, faces[i].shape[1] + 2 * BORD
            pose = None
            for k, (lx, ly, lw, lh) in enumerate(libres):
                if w <= lw and h <= lh:
                    pose = (lx, ly)
                    libres.pop(k)
                    if lw - w > 4:
                        libres.append((lx + w, ly, lw - w, h))
                    if lh - h > 4:
                        libres.append((lx, ly + h, lw, lh - h))
                    break
            if pose is None:
                if x + w > T:
                    if T - x > 4:
                        libres.append((x, y, T - x, rangee))
                    x, y, rangee = 0, y + rangee, 0
                if y + h > T or w > T:
                    ok = False
                    break
                pose = (x, y)
                x += w
                rangee = max(rangee, h)
                if rangee - h > 4:
                    libres.append((pose[0], pose[1] + h, w, rangee - h))
            places[i] = (pose[0] + BORD, pose[1] + BORD)
        if ok:
            # place libre : couleur moyenne, pleine (vide, elle percerait les bords vus de loin et les éclats du bloc cassé)
            tex = np.ones((T, T, 4))
            tex[..., :3] = np.concatenate([f[..., :3].reshape(-1, 3) for f in faces]).mean(0)
            for i, (px, py) in enumerate(places):
                a = np.pad(faces[i], ((BORD, BORD), (BORD, BORD), (0, 0)), mode="edge")
                tex[py - BORD:py - BORD + a.shape[0], px - BORD:px - BORD + a.shape[1]] = a
            return tex, places, T
    raise SystemExit("texture trop petite")


class ObjetMonte(cm.Coffre):
    """Même interface que coffres_modeles.Coffre (planches, contrôles, installation), texture faite des photos."""

    def __init__(self, ob):
        self.ob, self.m = ob, ob.m
        vues = ob.faces_vues()
        faces = [face_finie(ob, c, f) for c, f in vues]
        tex, places, T = ranger(faces)
        self.tex = tex
        self.atlas = Image.fromarray((np.clip(tex, 0, 1) * 255).round().astype(np.uint8), "RGBA")
        self.groupes = {o: [] for o in self.m.os}
        par = {}
        for (c, f), (px, py), a in zip(vues, places, faces):
            par.setdefault(id(c), {})[f] = [round(v * 16 / T, 4) for v in (px, py, px + a.shape[1], py + a.shape[0])]
        for c in self.m.cubes:
            uv = par.get(id(c))
            if not uv:
                continue
            el = {"from": [round(float(x), 4) for x in c.a], "to": [round(float(x), 4) for x in c.b],
                  "faces": {f: {"uv": uv[f], "texture": "#0"} for f in c.faces if f in uv}}
            if c.lumineux:
                el["forge_data"] = {"block_light": 15, "sky_light": 15}
                el["shade"] = False
            if c.rot:
                k = [i for i, v in enumerate(c.rot) if v]
                if len(k) != 1 or abs(c.rot[k[0]]) % 22.5 or abs(c.rot[k[0]]) > 45:
                    raise SystemExit(f"rotation impossible dans un modèle de bloc : {c.rot}")
                el["rotation"] = {"origin": [round(float(x), 4) for x in c.pivot], "axis": "xyz"[k[0]], "angle": c.rot[k[0]]}
            self.groupes[c.os].append(el)


def monter(nom):
    return ObjetMonte(objets.faire(nom))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("objets", nargs="+")
    args = ap.parse_args()
    for nom in args.objets:
        o = monter(nom)
        TRAVAIL.mkdir(parents=True, exist_ok=True)
        o.atlas.save(TRAVAIL / f"texture_{nom}.png")
        cm.controler([o], arreter=False)
        print(nom, o.nb_elements(), o.atlas.size)


if __name__ == "__main__":
    main()
