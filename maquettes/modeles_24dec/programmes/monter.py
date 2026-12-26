#!/usr/bin/env python3
"""
Montage : réduit les photos (cuire.py) à la densité voulue, les range dans une texture carrée de la taille d'aujourd'hui, et rend les éléments
de modèle de bloc. Contrôles : faces confondues, limites de Minecraft, nombre de faces.
"""
import json
import math
import sys

import numpy as np
from PIL import Image

from base import CUIT, TRAVAIL, fichier_photo
import catalogue

BORD = 1                  # points de marge autour de chaque face (couleur du bord prolongée)


def lineaire(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srvb(a):
    a = np.clip(a, 0, None)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def boucher(rgb, plein):
    """Points vides : couleur des voisins pleins, de proche en proche."""
    rgb, plein = rgb.copy(), plein.copy()
    if not plein.any():
        rgb[:] = 0.05
        return rgb
    while not plein.all():
        p = np.pad(plein, 1)
        r = np.pad(rgb * plein[..., None], ((1, 1), (1, 1), (0, 0)))
        som = sum(r[1 + dy:r.shape[0] - 1 + dy, 1 + dx:r.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)
        nb = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)
        n = ~plein & (nb > 0)
        rgb[n] = som[n] / nb[n][:, None]
        plein |= n
    return rgb


def reduire(im, w, h):
    a = np.asarray(im.convert("RGBA"), float) / 255
    al = a[..., 3]
    lin = lineaire(a[..., :3]) * al[..., None]
    can = [np.asarray(Image.fromarray(c.astype(np.float32)).resize((w, h), Image.LANCZOS)) for c in (*np.moveaxis(lin, -1, 0), al)]
    al2 = np.clip(can[3], 0, 1)
    return np.clip(srvb(np.stack(can[:3], -1) / np.maximum(al2, 1e-3)[..., None]), 0, 1), al2


def accentuer(rgb, force=0.55, rayon=0.8):
    lum = rgb @ [0.299, 0.587, 0.114]
    h, w = lum.shape
    k = np.exp(-(np.arange(-2, 3) ** 2) / (2 * rayon ** 2))
    k /= k.sum()
    p = np.pad(lum, 2, mode="edge")
    flou = sum(k[i] * p[i:i + h, 2:2 + w] for i in range(5))
    q = np.pad(flou, ((0, 0), (2, 2)), mode="edge")
    flou = sum(k[i] * q[:, i:i + w] for i in range(5))
    r = np.clip(np.clip(lum + (lum - flou) * force, 0, 1) / np.maximum(lum, 0.02), 0.45, 1.8)
    return np.clip(rgb * r[..., None], 0, 1)


def retoucher(rgb, r, gain=1.0):
    rgb = np.clip(rgb, 0, 1) ** r.get("gamma", 1.0)
    p = r.get("pivot", 0.35)
    rgb = np.clip(p + (rgb - p) * r.get("contraste", 1.0), 0, 1)
    lum = (rgb @ [0.299, 0.587, 0.114])[..., None]
    rgb = lum + (rgb - lum) * r.get("saturation", 1.0)
    return np.clip(rgb * np.array(r.get("teinte", (1, 1, 1))) * r.get("clarte", 1.0) * gain, 0, 1)


def points(ob, c, f, D):
    w, h = c.taille(f)
    d = D * c.densite.get(f, 1.0)
    if c.uni:
        return 2, 2
    return max(2, int(round(w * d))), max(2, int(round(h * d)))


def face_finie(ob, c, f, D):
    w, h = points(ob, c, f, D)
    src = c
    if c.pareil:
        src = next(q for q in ob.paves if q.nom == c.pareil)
    if getattr(ob, "peindre_face", None):                        # face dessinée par l'objet lui-même (chiffres du minuteur)
        r = ob.peindre_face(src, f, w, h)
        if r is not None:
            return np.dstack(r)
    fic = fichier_photo(ob, src, f)
    if not fic.exists():
        return np.dstack([np.full((h, w, 3), (0.8, 0.0, 0.8)), np.ones((h, w))])
    rgb, al = reduire(Image.open(fic), w, h)
    rgb = boucher(rgb, al > 0.5)
    if min(w, h) >= 3:
        rgb = accentuer(rgb, ob.reglage.get("accent", 0.55))
    rgb = retoucher(rgb, ob.reglage, c.gain.get(f, 1.0))
    bas, haut = ob.reglage.get("degrade", (1.0, 1.0))
    if f in ("north", "south", "east", "west") and bas != haut and not c.lumineux:
        H = max(q.b[1] for q in ob.paves)
        y = np.linspace(c.b[1], c.a[1], h)[:, None, None] / H
        rgb = np.clip(rgb * (bas + (haut - bas) * y), 0, 1)
    masque = (al > 0.5).astype(float) if c.ajour else np.ones((h, w))
    if c.decoupe == "octogone":                                 # bout de cylindre à huit pans : pas de jour entre le rond photographié et les pans
        u, v = np.abs((np.arange(w) + 0.5) / w * 2 - 1)[None], np.abs((np.arange(h) + 0.5) / h * 2 - 1)[:, None]
        masque = (u + v <= math.sqrt(2) + 0.5 / min(w, h)).astype(float)
        lum = (rgb @ [0.299, 0.587, 0.114])                      # quelques points trop brillants sur le bord roulé : ramenés au ton du bord
        haut_ = np.percentile(lum[masque > 0], 86) * 1.04
        rgb = rgb * np.minimum(1.0, haut_ / np.maximum(lum, 1e-3))[..., None]
    elif c.decoupe:
        (g0, d0), (g1, d1) = c.decoupe
        v = 1 - (np.arange(h) + 0.5) / h                       # 0 en bas, 1 en haut
        u = (np.arange(w) + 0.5) / w
        masque = ((u[None] >= (g0 + (g1 - g0) * v)[:, None] - 1e-9) & (u[None] <= (d0 + (d1 - d0) * v)[:, None] + 1e-9)).astype(float)
    return np.dstack([rgb, masque])


def ranger(tailles, T, bord=BORD):
    """Places (x, y) de rectangles dans un carré T, par étagères et restes ; None si ça ne tient pas."""
    ordre = sorted(range(len(tailles)), key=lambda i: (-tailles[i][1], -tailles[i][0]))
    x = y = rangee = 0
    places, libres = [None] * len(tailles), []
    for i in ordre:
        w, h = tailles[i][0] + 2 * bord, tailles[i][1] + 2 * bord
        pose = None
        libres.sort(key=lambda r: r[2] * r[3])
        for k, (lx, ly, lw, lh) in enumerate(libres):
            if w <= lw and h <= lh:
                pose = (lx, ly)
                libres.pop(k)
                if (lw - w) * lh > lw * (lh - h):
                    libres += [(lx + w, ly, lw - w, lh), (lx, ly + h, w, lh - h)]
                else:
                    libres += [(lx, ly + h, lw, lh - h), (lx + w, ly, lw - w, h)]
                libres = [r for r in libres if r[2] > 3 and r[3] > 3]
                break
        if pose is None:
            if x + w > T:
                libres.append((x, y, T - x, rangee))
                x, y, rangee = 0, y + rangee, 0
            if y + h > T or w > T:
                return None
            pose = (x, y)
            x += w
            rangee = max(rangee, h)
            if rangee > h:
                libres.append((pose[0], pose[1] + h, w, rangee - h))
        places[i] = (pose[0] + bord, pose[1] + bord)
    return places


class Monte:
    """Objet monté : texture (image), éléments par état ou par os."""

    def __init__(self, ob, densite=None, bord=BORD):
        self.ob = ob
        vues = ob.vues()
        D = densite or ob.densite
        if D is None:                                            # la plus grande densité qui tient dans la texture d'aujourd'hui
            D = 12.0
            vus = list({(c.pareil or c.nom, c.face_de.get(f, f)): (c, c.face_de.get(f, f)) for c, f in vues}.values())
            while ranger([points(ob, c, f, D) for c, f in vus], ob.cote, bord) is None:
                D -= 0.125
                if D < 1:
                    raise SystemExit("texture trop petite")
        self.D = D
        # deux faces de même pièce source, même face : une seule place
        cles, uniques = [], {}
        for c, f in vues:
            cle = (c.pareil or c.nom, c.face_de.get(f, f))
            cles.append(cle)
            uniques.setdefault(cle, (c, cle[1]))
        ks = list(uniques)
        tailles = [points(ob, *uniques[k], D) for k in ks]
        places = ranger(tailles, ob.cote, bord)
        if places is None:
            raise SystemExit(f"{ob.nom} : la texture {ob.cote} est trop petite pour la densité {D}")
        T = ob.cote
        faces = [face_finie(ob, *uniques[k], D) for k in ks]
        tex = np.ones((T, T, 4))
        tex[..., :3] = np.concatenate([a[..., :3].reshape(-1, 3) for a in faces]).mean(0)
        for a, (px, py) in zip(faces, places):
            p = np.pad(a, ((bord, bord), (bord, bord), (0, 0)), mode="edge")
            tex[py - bord:py - bord + p.shape[0], px - bord:px - bord + p.shape[1]] = p
        self.tex = tex
        self.image = Image.fromarray((np.clip(tex, 0, 1) * 255).round().astype(np.uint8), "RGBA")
        self.uv = {}
        for k, (px, py), (w, h) in zip(ks, places, tailles):
            self.uv[k] = (px / T, py / T, (px + w) / T, (py + h) / T)
        self.remplissage = sum((w + 2 * bord) * (h + 2 * bord) for w, h in tailles) / T / T
        self.vues = vues

    def elements(self, etat=None, os_=None, ref="#0"):
        par = {}
        for c, f in self.vues:
            if (c.etat is None or c.etat == etat) and (os_ is None or c.os == os_):
                par.setdefault(c.nom, []).append(f)
        out = []
        for c in self.ob.paves:
            if c.nom not in par:
                continue
            fs = {}
            for f in par[c.nom]:
                u = self.uv[(c.pareil or c.nom, c.face_de.get(f, f))]
                fs[f] = {"uv": [round(v * 16, 5) for v in u], "texture": ref}
            el = {"from": [round(v, 4) for v in c.a], "to": [round(v, 4) for v in c.b]}
            if c.rot:
                k = [i for i, v in enumerate(c.rot) if v]
                if len(k) != 1 or abs(c.rot[k[0]]) % 22.5 or abs(c.rot[k[0]]) > 45:
                    raise SystemExit(f"rotation impossible dans un modèle de bloc : {c.nom} {c.rot}")
                el["rotation"] = {"origin": [round(v, 4) for v in c.pivot], "axis": "xyz"[k[0]], "angle": c.rot[k[0]]}
            if c.lumineux:
                el["forge_data"] = {"block_light": 15, "sky_light": 15}
                el["shade"] = False
            el["faces"] = fs
            out.append(el)
        return out


def a_trous(ob):
    return any(c.ajour or c.decoupe for c in ob.paves)


def controler(els, nom=""):
    import faces_confondues as fc
    for e in els:
        if min(e["from"] + e["to"]) < -16 or max(e["from"] + e["to"]) > 32:
            raise SystemExit(f"{nom} : pièce hors des limites {e['from']} {e['to']}")
    r = fc.recouvrements(els)
    if r:
        print(fc.texte(nom, els, r))
    return len(r), sum(len(e["faces"]) for e in els)


def ecrire_json(chemin, donnees):
    """Modèle lisible et court : une clé par ligne, un élément par ligne."""
    def j(v):
        return json.dumps(v, ensure_ascii=False, separators=(", ", ": "))
    lignes = []
    for k, v in donnees.items():
        if k == "elements" and v:
            lignes.append(f"  {j(k)}: [\n" + ",\n".join("    " + j(e) for e in v) + "\n  ]")
        else:
            lignes.append(f"  {j(k)}: {j(v)}")
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("{\n" + ",\n".join(lignes) + "\n}\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        ob = catalogue.faire(n)
        m = Monte(ob)
        (TRAVAIL / "montes").mkdir(exist_ok=True)
        m.image.save(TRAVAIL / "montes" / f"{n}.png")
        print(n, "densité", m.D, f"remplissage {m.remplissage:.0%}", "faces", len(m.vues), "confondues", controler(m.elements(), n))
