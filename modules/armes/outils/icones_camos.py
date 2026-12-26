#!/usr/bin/env python3
"""Icônes des objets « camo » et « skin X » (inventaire, cartes des caisses, casino, atelier, hôtel des ventes, pastille des sacs), depuis les vrais dessins.

    python modules/armes/outils/icones_camos.py [--sortie DOSSIER] [id ...]        (sans id : tous)

Une plaque peinte par le vrai programme du skin (apercu_camos/rendre.py), à l'endroit fort du dessin (soleil, trou noir, oeil, méduse...) : un losange
biseauté pour un camo, un carré dans un cadre rouge et or pour un skin X (Mythique). 64 x 64. À refaire après tout changement d'un dessin
(outils/camo_gabarit.fsh, planche dessins.png)."""
import argparse
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ICI = Path(__file__).resolve().parent
ARMES = ICI.parent
sys.path.insert(0, str(ICI / "apercu_camos"))
import rendre  # noqa: E402

SORTIE = ARMES / "src/client/resources/assets/heralisz_camo/textures/item"
JAVA = ARMES / "src/commun/java/fr/heralisz/camo/Camo.java"
N, GRAND = 64, 512
# point du dessin au milieu du losange, demi-largeur (longueurs d'arme) ; ceux qui ont leur point fort ailleurs que sur la carcasse
CENTRE, DEMI = (-0.085, 0.080), 0.135
AILLEURS = {"arctic": ((0.020, 0.072), 0.125), "obsidian": ((-0.240, 0.060), 0.140), "rust": ((0.130, 0.060), 0.150), "genesis": ((0.150, 0.030), 0.145),
            "orion": ((-0.375, 0.070), 0.140), "diamond": ((-0.200, 0.115), 0.055), "rubis": ((-0.300, 0.110), 0.055), "amethyst": ((-0.020, 0.050), 0.150),
            "forge": ((-0.150, 0.045), 0.105), "seraphin": ((0.040, 0.010), 0.130), "chaines_enfer": ((-0.030, 0.040), 0.100), "phenix": ((-0.115, 0.080), 0.105),
            "abysses": ((-0.035, 0.055), 0.110), "prisme": ((0.020, 0.000), 0.130), "damascus": ((0.100, 0.110), 0.120), "bioluminescence": ((-0.150, -0.020), 0.150)}


def losange(b):
    """Plaques des icônes, dans le repère de l'arme (côté gauche, bouche à gauche) : un losange aux bords biseautés, un carré."""
    e, z = 0.86, 0.10                                   # losange du dessus, épaisseur du biseau
    haut = [(0, e, z), (-e, 0, z), (0, -e, z), (e, 0, z)]
    bas = [(0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0)]
    q = [haut] + [[haut[k], bas[k], bas[(k + 1) % 4], haut[(k + 1) % 4]] for k in range(4)]
    pos = np.array(q, np.float32).reshape(-1, 3)
    nrm = []
    for x in np.array(q, float):
        n = np.cross(x[2] - x[0], x[3] - x[1])
        nrm += [n / np.linalg.norm(n)] * 4
    blanc = b.ctx.texture((4, 4), 4, bytes([128, 128, 128, 255]) * 16)
    p = np.array([[-1, 1, 0], [-1, -1, 0], [1, -1, 0], [1, 1, 0]], np.float32)
    b.armes["carre"] = dict(pos=p, nrm=np.tile([[0, 0, 1.0]], (4, 1)).astype(np.float32), uv=np.array([[0, 0], [0, 1], [1, 1], [1, 0]], np.float32),
                            repos=None, tex=blanc, centre=[0, 0, 0], taille=2.0, canon=[-1, 0, 0])
    b.armes["losange"] = dict(pos=pos, nrm=np.array(nrm, np.float32), uv=np.tile(np.array([[0, 0], [0, 1], [1, 1], [1, 0]], np.float32), (5, 1)),
                              repos=None, tex=blanc, centre=[0, 0, 0], taille=2.0, canon=[-1, 0, 0])


def camo(b, ident, n):
    (cx, cy), d = AILLEURS.get(ident, (CENTRE, DEMI))
    a = b.armes["losange"]
    p = a["pos"]
    a["repos"] = np.c_[cx - p[:, 0] * d, cy + p[:, 1] * d, 0.03 + p[:, 2] * d - 0.1 * d, np.ones(len(p))].astype(np.float32)
    o = dict(vue="orbite", yaw=0, pitch=6, zoom=1.0, fov=44, w=GRAND, h=GRAND, temps=2.0, etat=(1, 1))
    im = b.rendre("losange", n, o)
    bb = im.getbbox()
    c = max(bb[2] - bb[0], bb[3] - bb[1]) * 1.075
    mx, my = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    im = im.transform((GRAND, GRAND), Image.EXTENT, (mx - c / 2, my - c / 2, mx + c / 2, my + c / 2), Image.BICUBIC)
    # liseré sombre autour, comme les autres objets
    al = im.split()[3]
    bord = al.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MaxFilter(9))
    f = Image.merge("RGBA", [Image.new("L", im.size, v) for v in (14, 12, 18)] + [bord])
    f.alpha_composite(im)
    return f.resize((N, N), Image.LANCZOS)


def mythique(b, ident, n):
    """Plaque carrée dans un cadre rouge et or : le point fort du dessin, en grand."""
    (cx, cy), d = AILLEURS.get(ident, (CENTRE, DEMI))
    a = b.armes["carre"]
    p = a["pos"]
    a["repos"] = np.c_[cx - p[:, 0] * d, cy + p[:, 1] * d, np.full(len(p), 0.03), np.ones(len(p))].astype(np.float32)
    im = b.rendre("carre", n, dict(vue="orbite", yaw=0, pitch=5, zoom=1.0, fov=44, w=GRAND, h=GRAND, temps=2.0))
    im = im.crop(im.getbbox()).resize((GRAND, GRAND), Image.LANCZOS)
    r = GRAND / 64
    f = Image.new("RGBA", (GRAND, GRAND))
    g = ImageDraw.Draw(f)
    g.rounded_rectangle((r, r, GRAND - r, GRAND - r), 9 * r, fill=(255, 176, 64, 255))
    g.rounded_rectangle((2.2 * r, 2.2 * r, GRAND - 2.2 * r, GRAND - 2.2 * r), 8 * r, fill=(196, 30, 40, 255))
    dedans = Image.new("L", f.size)
    ImageDraw.Draw(dedans).rounded_rectangle((4 * r, 4 * r, GRAND - 4 * r, GRAND - 4 * r), 6.5 * r, fill=255)
    # bord intérieur un peu ombré : la plaque est en retrait du cadre
    ombre = np.asarray(dedans.filter(ImageFilter.GaussianBlur(4 * r)), np.float32)[..., None] / 255
    v = np.asarray(im.convert("RGB"), np.float32) * np.clip(ombre * 1.7 - 0.55, 0.25, 1)
    f.paste(Image.fromarray(v.astype(np.uint8)), (0, 0), dedans)
    return f.resize((N, N), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", default=str(SORTIE))
    ap.add_argument("ids", nargs="*")
    a = ap.parse_args()
    skins = re.findall(r'^\s+[A-Z_]+\("([a-z_0-9]+)", (\d+), Tier\.(\w+)', JAVA.read_text(encoding="utf-8"), re.M)
    with tempfile.TemporaryDirectory() as d:
        b = rendre.Apercu(d)
        losange(b)
        k = 0
        for ident, n, rang in skins:
            if a.ids and ident not in a.ids:
                continue
            x = rang == "MYTHIC"
            (mythique if x else camo)(b, ident, int(n)).save(Path(a.sortie) / (("skinx_" if x else "camo_") + ident + ".png"), optimize=True)
            k += 1
    print("[icônes] %d icônes de skins écrites" % k)


if __name__ == "__main__":
    main()
