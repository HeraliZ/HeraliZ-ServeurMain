#!/usr/bin/env python3
"""Fait les fichiers du jeu à partir des photos (<dossier de travail>/cuit/<outil>.npz) : texture à sa taille, modèle cuit (format d'A_FAIRE,
paragraphe 4), icône de l'inventaire, projet Blockbench (maillage). Mode d'emploi : refaire.py.

    python poser.py [hache pioche hache_pioche] [--vers DOSSIER_ASSETS]     (par défaut : directement dans le module)"""
import argparse
import base64
import io
import json
import uuid
from pathlib import Path

import numpy as np
from PIL import Image

import icones
import lumiere
import trois_outils as T
from lumiere import vers_srgb

from matieres import TRAVAIL

ICI = Path(__file__).resolve().parent
MODULE = ICI.parents[1]
ASSETS = MODULE / "src/client/resources/assets/heraliz_recolte"
CUIT = TRAVAIL / "cuit"
REGLAGES = {"hache": dict(clarte=1.0, contraste=1.06, saturation=1.10), "pioche": dict(clarte=1.0, contraste=1.06, saturation=1.10),
            "hache_pioche": dict(clarte=1.0, contraste=1.06, saturation=1.10)}
# cartes dont les grandes faces reçoivent un léger dégradé de haut en bas
DEGRADE = {"lame": 0.16, "pointe_cote": 0.12, "plat_cote": 0.12, "pic_cote": 0.12, "nuque": 0.10}


def flou(im, r):
    """Flou carré léger, bords répétés."""
    k = np.array([r, 1.0, r]) / (1 + 2 * r)
    for ax in (0, 1):
        p = np.concatenate([im.take([0], ax), im, im.take([-1], ax)], ax)
        n = im.shape[ax]
        im = k[0] * p.take(range(0, n), ax) + k[1] * p.take(range(1, n + 1), ax) + k[2] * p.take(range(2, n + 2), ax)
    return im


def etaler(im, a, pas=6):
    """Étale les bords des cartes dans le vide (aucun liseré noir dans le jeu)."""
    im, plein = im.copy(), a > 0.35
    im[~plein] = 0
    for _ in range(pas):
        s, n = np.zeros_like(im), np.zeros(plein.shape)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            q, p = np.roll(im, (dy, dx), (0, 1)), np.roll(plein, (dy, dx), (0, 1))
            s += q * p[..., None]
            n += p
        neuf = ~plein & (n > 0)
        im[neuf] = s[neuf] / n[neuf][:, None]
        plein |= neuf
    return im, plein


def plan_de(o, e):
    """Hauteur relative (-1 à 1) de chaque point dans sa carte, et force du dégradé."""
    p, f = np.zeros((o.H * e, o.L * e), np.float32), np.zeros((o.H * e, o.L * e), np.float32)
    for c, k in DEGRADE.items():
        if c in o.rects:
            x0, y0, x1, y1 = [int(round(v * e)) for v in o.rects[c][:4]]
            p[y0:y1, x0:x1] = np.linspace(1, -1, y1 - y0)[:, None]
            f[y0:y1, x0:x1] = k
    return p * f


def texture(o, nettete=0.55, **r):
    """Texture finale (H, L, 4) en 0..1 : lumière posée sur les photos, moyenne des points fins, tons posés doucement, bords étalés."""
    z = np.load(CUIT / (o.nom + ".npz"))
    e = int(z["echelle"])
    coul, nor, ao, masq = (z[k].astype(np.float32) for k in ("coul", "nor", "ao", "masq"))
    a = coul[..., 3:4]
    g = {**REGLAGES[o.nom], **r}
    lum = lumiere.eclairer(coul[..., :3], nor * 2 - 1, ao, masq, plan_de(o, e), g["clarte"], degrade=1.0, reflets=g.get("reflets", 1.0))
    red = lambda x: x.reshape(o.H, e, o.L, e, -1).mean((1, 3))
    A = red(a)
    c = vers_srgb(red(lum * a) / np.maximum(A, 1e-6))
    # hautes lumières comprimées en douceur
    c = np.where(c > 0.84, 0.84 + 0.16 * (1 - np.exp(-(c - 0.84) / 0.16)), c)
    c = 0.40 + (c - 0.40) * g["contraste"]
    l = c @ np.array([0.30, 0.59, 0.11])
    c = l[..., None] + (c - l[..., None]) * g["saturation"]
    im, ok = etaler(c, A[..., 0], 8)
    im = im + nettete * (im - flou(im, 0.9)) * ok[..., None]
    out = np.ones((o.H, o.L, 4), np.float32)
    out[..., :3] = np.clip(im, 0, 1)
    out[~ok, :3] = np.clip(im[ok].mean(0), 0, 1)
    return out


def modele(o):
    """Modèle cuit : [x y z u v nx ny nz] x 4 par face, rangées par groupe (format de A_FAIRE, paragraphe 4)."""
    gr = {}
    for f in o.faces:
        q = []
        for p, n, uv in zip(f.p, f.n, f.uv):
            q += [round(float(v), 5) + 0.0 for v in p] + [round(float(uv[0] / o.L), 6), round(float(uv[1] / o.H), 6)] + [round(float(v), 4) + 0.0 for v in n]
        gr.setdefault(f.groupe, []).append(q)
    return {"texture": "heraliz_recolte:textures/entity/%s.png" % o.nom, "taille_texture": [o.L, o.H], "unite": "metre", "pivots": {}, "groupes": dict(sorted(gr.items()))}


def enregistrer(im, chemin):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    im.save(chemin, optimize=True)
    return im


def blockbench(o, chemin, im):
    """Projet Blockbench (« Generic Model », texture intégrée) : un maillage par groupe, pour regarder ou retoucher le modèle à la main."""
    def uid(s):
        return str(uuid.uuid5(uuid.NAMESPACE_URL, "heraliz_recolte/" + o.nom + "/" + s))
    tampon = io.BytesIO()
    im.save(tampon, "PNG")
    elements, groupes = [], []
    for g in sorted({f.groupe for f in o.faces}):
        points, faces = {}, {}
        for k, f in enumerate(q for q in o.faces if q.groupe == g):
            ids, uv = [], {}
            for p, u in zip(f.p, f.uv):
                n = "v" + "_".join("%d" % round(v * 1e5) for v in p)
                points[n] = [round(float(v) * 16, 4) for v in p]
                if n not in ids:
                    ids.append(n)
                uv[n] = [round(float(u[0]), 3), round(float(u[1]), 3)]
            faces["f%d" % k] = {"uv": uv, "vertices": ids, "texture": 0}
        elements.append({"name": g, "color": 0, "origin": [0, 0, 0], "rotation": [0, 0, 0], "export": True, "visibility": True, "locked": False, "render_order": "default",
                         "allow_mirror_modeling": True, "vertices": points, "faces": faces, "type": "mesh", "uuid": uid(g)})
        groupes.append({"name": g, "origin": [0, 0, 0], "color": 0, "uuid": uid("groupe " + g), "export": True, "isOpen": False, "locked": False, "visibility": True,
                        "autouv": 0, "children": [uid(g)]})
    projet = {"meta": {"format_version": "5.0", "model_format": "free", "box_uv": False}, "name": o.nom, "model_identifier": o.nom, "visible_box": [4, 4, 0],
              "resolution": {"width": o.L, "height": o.H}, "elements": elements, "outliner": groupes,
              "textures": [{"path": "", "name": o.nom + ".png", "folder": "", "namespace": "heraliz_recolte", "id": "0", "width": o.L, "height": o.H, "uv_width": o.L, "uv_height": o.H,
                            "particle": False, "render_mode": "default", "render_sides": "auto", "visible": True, "internal": True, "saved": True, "uuid": uid("texture"),
                            "source": "data:image/png;base64," + base64.b64encode(tampon.getvalue()).decode()}]}
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(projet, ensure_ascii=False), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outils", nargs="*", default=list(T.OUTILS))
    ap.add_argument("--vers", type=Path, default=ASSETS)
    ap.add_argument("--blockbench", type=Path, default=MODULE / "blockbench", help="dossier des projets Blockbench")
    a = ap.parse_args()
    for n in a.outils or list(T.OUTILS):
        if not (CUIT / (n + ".npz")).exists():
            raise SystemExit(f"{n} : pas encore photographié (cuisson.py {n})")
        o = T.OUTILS[n]()
        im = enregistrer(texture(o), a.vers / "textures/item/modele" / (n + ".png"))
        p = a.vers / "modeles" / (n + ".json")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(modele(o), separators=(",", ":")), encoding="utf-8")
        icones.icone(o, np.asarray(im)).save(a.vers / "textures/item" / (n + ".png"), optimize=True)
        blockbench(o, a.blockbench / (n + ".bbmodel"), im)
        print(n, ":", len(o.faces), "faces (modèle en cubes :", str(T.AVANT[n]) + "), texture", o.L, "x", o.H)


if __name__ == "__main__":
    main()
