"""Planche « la montée en niveau » : quatre tenues de face, de dos, et leurs silhouettes.   python3 montee.py [sortie]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from voir import police
from tenues import RARETES

VUES = Path("TRAVAIL/modeles/armures/vues")
ORDRE = ("citadin", "vipere", "belier", "titan")
FACES = {}


def degrade(w, h, haut, bas):
    y = np.linspace(0, 1, h)[:, None, None]
    return Image.fromarray((np.array(haut) * (1 - y) + np.array(bas) * y + np.zeros((h, w, 1))).astype(np.uint8))


def halo(im, cx, cy, rx, ry, coul, force):
    w, h = im.size
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    k = np.clip(1 - d, 0, 1)[..., None] ** 1.6 * force
    a = np.asarray(im).astype(float)
    return Image.fromarray(np.clip(a * (1 - k) + np.array(coul) * k, 0, 255).astype(np.uint8))


def vue(nom, v, larg):
    im = Image.open(VUES / f"{nom}_{v}.png").convert("RGBA")
    k = larg / im.size[0]
    a = np.asarray(im).astype(float)
    a[..., :3] = 255 * np.clip(a[..., :3] / 255, 0, 1) ** 0.94                       # un rien plus clair
    if nom == "titan" and v == "face":                                             # la fente ambre éclaire un peu autour d'elle
        m = ((a[..., 0] > 205) & (a[..., 0] - a[..., 2] > 95) & (a[..., 3] > 200)).astype(np.uint8) * 255
        lum = Image.fromarray(np.dstack([(a[..., i] * (m > 0)).astype(np.uint8) for i in range(3)]))
        g = np.asarray(lum.filter(ImageFilter.GaussianBlur(im.size[0] / 42))).astype(float)
        a[..., :3] = np.clip(a[..., :3] + 0.75 * g, 0, 255)
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    return im.resize((larg, int(im.size[1] * k)), Image.LANCZOS)


def ombre(im, cx, y, rx, ry, force=0.62):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((cx - rx, y - ry, cx + rx, y + ry), fill=int(255 * force))
    m = m.filter(ImageFilter.GaussianBlur(ry * 0.7))
    im.paste((6, 7, 9), (0, 0), m)


def planche(sortie, faces=None):
    W = 1600
    C = W // 4
    H1, H2, H3 = 712, 404, 300
    im = degrade(W, 92 + H1 + 96 + H2 + H3 + 60, (30, 33, 40), (16, 17, 21))
    d = ImageDraw.Draw(im)
    d.text((28, 22), "Armures : la montée en niveau", font=police(38, True), fill=(240, 240, 238))
    y = 92
    for i, n in enumerate(ORDRE):
        c = RARETES[n][2]
        im = halo(im, C * i + C // 2, y + 330, 250, 380, tuple(int(0.42 * v + 34) for v in c), 0.55)
    d = ImageDraw.Draw(im)
    for i, n in enumerate(ORDRE):
        cx = C * i + C // 2
        ombre(im, cx, y + H1 - 40, 118 + 14 * i, 20)
        v = vue(n, "face", 470)
        im.paste(v, (cx - v.size[0] // 2, y + H1 - 36 - int(v.size[1] * 0.945)), v)
        nom, rar, c = RARETES[n]
        d = ImageDraw.Draw(im)
        f = police(34, True)
        w = d.textlength(nom, font=f)
        yy = y + H1 + 6
        d.text((cx - w / 2, yy), nom, font=f, fill=(244, 244, 242))
        g = police(20, True)
        w = d.textlength(rar, font=g)
        d.rounded_rectangle((cx - w / 2 - 14, yy + 44, cx + w / 2 + 14, yy + 72), 8, fill=tuple(int(0.24 * v + 14) for v in c), outline=c, width=2)
        d.text((cx - w / 2, yy + 45), rar, font=g, fill=tuple(min(255, int(0.55 * v + 115)) for v in c))
    y += H1 + 96
    d.line((28, y, W - 28, y), fill=(52, 56, 66), width=2)
    d.text((28, y + 8), "De dos", font=police(20, True), fill=(150, 156, 168))
    for i, n in enumerate(ORDRE):
        cx = C * i + C // 2
        ombre(im, cx, y + H2 - 26, 70 + 8 * i, 12)
        v = vue(n, "dos", 268)
        im.paste(v, (cx - v.size[0] // 2, y + H2 - 24 - int(v.size[1] * 0.945)), v)
    y += H2
    bande = Image.new("RGB", (W - 56, H3), (206, 210, 216))
    im.paste(bande, (28, y + 10))
    d = ImageDraw.Draw(im)
    d.text((44, y + 18), "En silhouette : plus de pièces et plus de volume à chaque niveau", font=police(20, True), fill=(60, 64, 72))
    for i, n in enumerate(ORDRE):
        cx = C * i + C // 2
        v = vue(n, "face", 196)
        s = Image.new("RGBA", v.size, (14, 15, 18, 255))
        im.paste(s, (cx - v.size[0] // 2, y + H3 - 6 - int(v.size[1] * 0.945)), v.split()[3].point(lambda a: 255 if a > 90 else int(a * 2)))
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    im.save(sortie, quality=92)
    print("[planche]", sortie, im.size)


if __name__ == "__main__":
    planche(sys.argv[1] if len(sys.argv) > 1 else "TRAVAIL/modeles/armures/montee_b.jpg")
