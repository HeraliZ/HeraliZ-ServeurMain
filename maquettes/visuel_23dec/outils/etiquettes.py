"""Mise en page des images de l'étude : titres, étiquettes AVANT / APRÈS, collage. Police DM Sans du lanceur (la nôtre)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

POLICES = Path(__file__).resolve().parents[3] / "launcher/app/assets/fonts"
FOND, TEXTE, GRIS = (24, 26, 30), (240, 242, 245), (160, 166, 176)


def police(taille, gras=True):
    f = POLICES / ("DMSans-Bold.ttf" if gras else "DMSans-Regular.ttf")
    return ImageFont.truetype(str(f if f.is_file() else POLICES / "DMSans-Bold.ttf"), taille)


def etiquette(im, texte, taille=26):
    """Petit cartouche en haut à gauche de l'image."""
    d = ImageDraw.Draw(im, "RGBA")
    p = police(taille)
    l = d.textlength(texte, font=p)
    d.rectangle((14, 14, 14 + l + 24, 14 + taille * 1.5), fill=(*FOND, 215))
    d.text((26, 14 + taille * 0.75), texte, font=p, fill=TEXTE, anchor="lm")
    return im


def titre(largeur, texte, sous="", hauteur=84):
    im = Image.new("RGB", (largeur, hauteur), FOND)
    d = ImageDraw.Draw(im)
    k = hauteur / 84 if sous else 1
    d.text((22, 32 * k if sous else hauteur / 2), texte, font=police(round(30 * k)), fill=TEXTE, anchor="lm")
    if sous:
        d.text((22, 63 * k), sous, font=police(round(19 * k), False), fill=GRIS, anchor="lm")
    return im


def coller(lignes, ecart=8):
    """lignes : [[image, ...], ...] ; collées avec un filet sombre entre elles."""
    L = max(sum(i.width for i in l) + ecart * (len(l) - 1) for l in lignes)
    H = sum(max(i.height for i in l) for l in lignes) + ecart * (len(lignes) - 1)
    im, y = Image.new("RGB", (L, H), FOND), 0
    for l in lignes:
        x = 0
        for i in l:
            im.paste(i, (x, y))
            x += i.width + ecart
        y += max(i.height for i in l) + ecart
    return im


def agrandir(a, k):
    return Image.fromarray(np.repeat(np.repeat(a, k, 0), k, 1))
