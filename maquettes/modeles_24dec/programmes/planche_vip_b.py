"""Petite planche des retouches de la Vipère : gants de près, visage couvert ou découvert, version de près et version lointaine."""
import sys

from PIL import Image, ImageDraw

from planche_vip import CASE, DOUX, FOND, TXT, V, coller, fond
from planche_dz import police

M, G = 34, 12


def ligne(im, d, y, titre, cases, h, w):
    d.text((M, y), titre, font=police(34, True), fill=TXT)
    y += 54
    for i, (f, n, s) in enumerate(cases):
        x = M + i * (w + G)
        fond(d, x, y, w, h)
        coller(im, V / f, x, y, w, h - (150 if "hands" in f else 0))
        d.text((x + 16, y + 12), n, font=police(24, True), fill=TXT)
        if s:
            d.text((x + 16, y + 42), s, font=police(20, False), fill=DOUX)
    return y + h + 26


def planche(sortie):
    w, h = 470, 667
    W = 2 * M + 3 * w + 2 * G
    im = Image.new("RGB", (W, 2600), FOND)
    d = ImageDraw.Draw(im)
    y = ligne(im, d, 26, "Visage couvert ou découvert", (("var_couvert_face.png", "Avec le chèche", ""), ("var_decouvert_face.png", "Sans le chèche", ""), ("fiche_nouvelle_vipere_hands.png", "Gants", "doigts, coque, revers")), h, w)
    y = ligne(im, d, y, "Vue de loin (au-delà de 24 blocs), agrandie", (("dist_actuelle_loin.png", "Aujourd'hui", "473 faces"), ("dist_nouvelle_loin.png", "Nouvelle", sys.argv[2] if len(sys.argv) > 2 else ""), ("dist_nouvelle_pres.png", "Nouvelle, de près", sys.argv[3] if len(sys.argv) > 3 else "")), h, w)
    im.crop((0, 0, W, y + 8)).save(sortie, quality=93)
    print(sortie, im.size[0], y)


if __name__ == "__main__":
    planche(sys.argv[1])
