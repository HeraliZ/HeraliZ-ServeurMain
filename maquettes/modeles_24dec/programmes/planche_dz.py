"""Planche des tenues façon DayZ : de face, puis de dos en plus petit. Fond gris foncé uni, nom dessous.   python3 planche_dz.py [sortie]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from voir import police
from tenues_dz import DZ, NOMS

VUES = Path("TRAVAIL/modeles/armures/vues")
FOND = (66, 69, 74)


def vue(nom, v, larg):
    f = VUES / f"{nom}_{v}.png"
    if not f.exists():
        return None
    im = Image.open(f).convert("RGBA")
    k = larg / im.size[0]
    return im.resize((larg, int(im.size[1] * k)), Image.LANCZOS)


def ombre(im, cx, y, rx, ry, force=0.55):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((cx - rx, y - ry, cx + rx, y + ry), fill=int(255 * force))
    im.paste((26, 27, 30), (0, 0), m.filter(ImageFilter.GaussianBlur(ry * 0.8)))


def planche(sortie, ordre=tuple(DZ)):
    W = 1920
    n = len(ordre)
    C = W // n
    L1 = 432
    H1, H2 = 640, 400
    M = 44                                                                  # marge : le Titan est large
    im = Image.new("RGB", (W + 2 * M, 14 + H1 + 84 + H2 + 24), FOND)
    for i, q in enumerate(ordre):
        cx = M + C * i + C // 2
        ombre(im, cx, 14 + H1 - 22, 96, 15)
        v = vue(q, "face", L1)
        if v:
            im.paste(v, (cx - v.size[0] // 2, 14 + H1 - 20 - int(v.size[1] * 0.945)), v)
        d = ImageDraw.Draw(im)
        nom, rar, c = NOMS[q]
        f = police(32, True)
        d.text((cx - d.textlength(nom, font=f) / 2, 14 + H1 + 2), nom, font=f, fill=(238, 238, 236))
        f = police(19, True)
        d.text((cx - d.textlength(rar, font=f) / 2, 14 + H1 + 42), rar, font=f, fill=tuple(int(0.8 * a + 40) for a in c))
        y = 14 + H1 + 84
        ombre(im, cx, y + H2 - 18, 60, 10)
        v = vue(q, "dos", 262)
        if v:
            im.paste(v, (cx - v.size[0] // 2, y + H2 - 16 - int(v.size[1] * 0.945)), v)
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    im.save(sortie, quality=92)
    print("[planche]", sortie, im.size)


if __name__ == "__main__":
    planche(sys.argv[1] if len(sys.argv) > 1 else "TRAVAIL/modeles/armures/tenues_dayz_b.jpg")
