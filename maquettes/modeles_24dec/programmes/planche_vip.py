"""Planche de la Vipère : pièces séparées (aujourd'hui / nouvelle), puis portée dans la même pose et la même lumière."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from planche_dz import police

V = Path("TRAVAIL/modeles/armures/vues")
PIECES = (("head", "Casque"), ("chest", "Veste"), ("vest", "Gilet"), ("hands", "Gants"), ("legs", "Pantalon"), ("knees", "Genouillères"), ("feet", "Bottes"))
FOND, CASE, TXT, DOUX = (30, 32, 36), (42, 44, 49), (238, 238, 236), (165, 168, 174)
M, G, C = 34, 10, 296


def coller(im, f, x, y, w, h):
    if not Path(f).exists():
        return
    a = Image.open(f).convert("RGBA")
    k = min(w / a.size[0], h / a.size[1])
    a = a.resize((round(a.size[0] * k), round(a.size[1] * k)), Image.LANCZOS)
    im.paste(a, (x + (w - a.size[0]) // 2, y + h - a.size[1]), a)


def fond(d, x, y, w, h):
    d.rounded_rectangle((x, y, x + w, y + h), 10, CASE)


def planche(sortie, tenue="vipere"):
    W = 2 * M + 7 * C + 6 * G
    w2 = (W - 2 * M - 3 * G) // 4
    h2 = int(w2 * 1.42)
    im = Image.new("RGB", (W, 3000), FOND)
    d = ImageDraw.Draw(im)
    d.text((M, 24), "Vipère : les pièces une par une", font=police(38, True), fill=TXT)
    for i, (k, n) in enumerate(PIECES):
        d.text((M + i * (C + G) + C // 2, 88), n, font=police(24, False), fill=DOUX, anchor="ma")
    y = 126
    for v, n in (("actuelle", "Aujourd'hui"), ("nouvelle", "Nouvelle")):
        for i, (k, _) in enumerate(PIECES):
            x = M + i * (C + G)
            fond(d, x, y, C, C)
            coller(im, V / f"fiche_{v}_{tenue}_{k}.png", x, y, C, C)
        d.text((M + 14, y + 10), n, font=police(24, True), fill=TXT)
        y += C + 14
    y += 20
    d.text((M, y), "Portée, arme en main", font=police(38, True), fill=TXT)
    y += 64
    for i, (v, vue, n) in enumerate((("actuelle", "face", "Aujourd'hui"), ("actuelle", "dos", ""), ("nouvelle", "face", "Nouvelle"), ("nouvelle", "dos", ""))):
        x = M + i * (w2 + G)
        fond(d, x, y, w2, h2)
        coller(im, V / f"portee_{v}_{tenue}_{vue}.png", x, y, w2, h2)
        if n:
            d.text((x + 16, y + 12), n, font=police(28, True), fill=TXT)
    im = im.crop((0, 0, W, y + h2 + M))
    im.save(sortie, quality=93)
    print(sortie, im.size)


if __name__ == "__main__":
    planche(sys.argv[1])
