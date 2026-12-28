"""Vie et nourriture, deuxième essai (28/12) : le propriétaire refuse le cœur et la canette en pixels et la police trop grosse ; il veut « smooth » et « clean ».
Quatre styles dessinés par-dessus une vraie capture (seules les jauges sont dessinées), à leur taille réelle en 1920 x 1080, échelle 4.

    python maquettes/hud_28dec/planche_jauges.py CAPTURE_JOUR CAPTURE_NEIGE"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = Path(__file__).resolve().parents[2]
F = R / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
U, S = 4, 4                                                                      # points d'écran par unité d'interface ; finesse du dessin
VIE, FAIM, BAS = (206, 72, 66), (222, 164, 78), {True: (240, 70, 62), False: (236, 124, 52)}
k = math.tan(math.radians(12))


def police(t, gras=True): return ImageFont.truetype(str(F / ("dmsans_bold.ttf" if gras else "dmsans_regular.ttf")), int(t * U * S))


def fond(src, dessin):
    """La capture sans ses jauges, puis le nouveau dessin, avec une ombre douce dessous."""
    im = Image.open(src).convert("RGB"); W, H = im.size; im.paste(im.crop((0, 820, W, 903)), (0, H - 168)); z = (460, H - 160, 1460, H)
    cal = Image.new("RGBA", ((z[2] - z[0]) * S, (z[3] - z[1]) * S)); d = ImageDraw.Draw(cal); X = lambda x: (W / 2 + x * U - z[0]) * S; Y = lambda y: (H - y * U - z[1]) * S  # noqa: E731
    dessin(cal, d, X, Y); cal = cal.resize((z[2] - z[0], z[3] - z[1]), Image.LANCZOS); o = im.crop(z).convert("RGBA"); a = cal.getchannel("A").filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .45)); om = Image.new("RGBA", o.size, (0, 0, 0, 0)); om.putalpha(a); o.alpha_composite(om); o.alpha_composite(cal); return o.convert("RGB")


def pilule(d, x0, y0, x1, y1, c): d.rounded_rectangle((x0, y0, x1, y1), (y1 - y0) / 2, fill=c)
def ecrire(d, x, y, t, taille, ancre, c=(255, 255, 255, 235), gras=True): d.text((x, y), t, font=police(taille, gras), anchor=ancre, fill=c)


def croix(d, X, Y, r, c):
    e = r * .36; d.rounded_rectangle((X - e, Y - r, X + e, Y + r), e * .5, fill=c); d.rounded_rectangle((X - r, Y - e, X + r, Y + e), e * .5, fill=c)


def couverts(d, X, Y, r, c):
    for s in (-1, 0, 1): d.rounded_rectangle((X - r * .55 + s * r * .28 - r * .08, Y - r, X - r * .55 + s * r * .28 + r * .08, Y - r * .25), r * .08, fill=c)
    d.rounded_rectangle((X - r * .55 - r * .36, Y - r * .42, X - r * .55 + r * .36, Y - r * .12), r * .14, fill=c); d.rounded_rectangle((X - r * .66, Y - r * .3, X - r * .44, Y + r), r * .1, fill=c)
    d.pieslice((X + r * .1, Y - r * 1.05, X + r * .95, Y + r * .55), 90, 270, fill=c); d.rounded_rectangle((X + r * .40, Y - r * .3, X + r * .62, Y + r), r * .1, fill=c)


def fil(v, f):
    """1 : deux fils arrondis, le nombre tout petit au bout."""
    def q(cal, d, X, Y):
        h = 1.5
        for a, b, p, c, g in ((-98, -5, v, VIE, True), (5, 98, f, FAIM, False)):
            y = 27.5; col = BAS[g] if p < .25 else c; pilule(d, X(a), Y(y + h), X(b), Y(y), (12, 13, 15, 150)); l = max(h, (b - a) * p); x = (a, a + l) if g else (b - l, b); pilule(d, X(x[0]), Y(y + h), X(x[1]), Y(y), col + (255,)); ecrire(d, X(a if g else b), Y(y + h + 2.2), "%d" % round(p * 100), 5.2, "ls" if g else "rs", (col if p < .25 else (240, 240, 240)) + (235,))
    return q


def capsule(v, f):
    """2 : capsules de verre, symbole blanc très simple, nombre fin à l'intérieur."""
    def q(cal, d, X, Y):
        for a, b, p, c, g in ((-98, -3, v, VIE, True), (3, 98, f, FAIM, False)):
            y0, y1 = 26, 32.5; col = BAS[g] if p < .25 else c; pilule(d, X(a), Y(y1), X(b), Y(y0), (14, 15, 18, 175)); m = Image.new("L", cal.size); dm = ImageDraw.Draw(m); pilule(dm, X(a + .7), Y(y1 - .7), X(b - .7), Y(y0 + .7), 255); t = Image.new("L", cal.size); dt = ImageDraw.Draw(t); l = max(5.1, (b - a - 1.4) * p)
            pilule(dt, *((X(a + .7), Y(y1 - .7), X(a + .7 + l), Y(y0 + .7)) if g else (X(b - .7 - l), Y(y1 - .7), X(b - .7), Y(y0 + .7))), 240); g2 = Image.new("RGBA", cal.size, col + (0,)); from PIL import ImageChops; g2.putalpha(ImageChops.multiply(m, t)); cal.alpha_composite(g2)
            ym = (Y(y0) + Y(y1)) / 2; (croix if g else couverts)(d, X(a + 5 if g else b - 5), ym, 1.75 * U * S, (255, 255, 255, 235)); ecrire(d, X(a + 9 if g else b - 9), ym, "%d" % round(p * 100), 4.6, "lm" if g else "rm")
    return q


def integre(v, f):
    """3 : un liseré qui suit la barre d'objets, penché comme elle ; le nombre n'apparaît que quand il compte."""
    def q(cal, d, X, Y):
        for a, b, p, c, g in ((-98, -1, v, VIE, True), (1, 98, f, FAIM, False)):
            y0, y1 = 23.6, 25.4; col = BAS[g] if p < .25 else c; po = lambda x0, x1, cc: d.polygon([(X(x0 + k * (y1 - 12)), Y(y1)), (X(x1 + k * (y1 - 12)), Y(y1)), (X(x1 + k * (y0 - 12)), Y(y0)), (X(x0 + k * (y0 - 12)), Y(y0))], fill=cc)  # noqa: E731
            po(a, b, (12, 13, 15, 160)); l = (b - a) * p; po(*((a, a + l) if g else (b - l, b)), col + (255,))
            if p < .5: ecrire(d, X((a + l if g else b - l) + 2.4), Y(27.4), "%d" % round(p * 100), 5.0, "ms", (col if p < .25 else (240, 240, 240)) + (240,))
    return q


def cercles(v, f):
    """4 : un anneau de chaque côté de la barre, rien au-dessus : la vue reste dégagée."""
    def q(cal, d, X, Y):
        for x, p, c, g in ((-113, v, VIE, True), (113, f, FAIM, False)):
            r, e, y = 8.2, 1.5, 12; col = BAS[g] if p < .25 else c; cx, cy = X(x), Y(y); r *= U * S; e *= U * S; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(14, 15, 18, 140)); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 40), width=int(e)); fin = -90 + 360 * p; d.arc((cx - r, cy - r, cx + r, cy + r), -90, fin, fill=col + (255,), width=int(e))
            for t in (-90, fin): q_ = math.radians(t); px, py = cx + (r - e / 2) * math.cos(q_), cy + (r - e / 2) * math.sin(q_); d.ellipse((px - e / 2, py - e / 2, px + e / 2, py + e / 2), fill=col + (255,))
            ecrire(d, cx, cy, "%d" % round(p * 100), 5.4, "mm", (col if p < .25 else (245, 245, 245)) + (245,))
    return q


def main():
    jour, neige = sys.argv[1:3]; f = lambda s: ImageFont.truetype(str(F / "dmsans_bold.ttf"), s)  # noqa: E731
    L = [("1  Deux fils", "très fin, nombre discret au bout", fil), ("2  Capsules", "verre arrondi, symbole blanc tout simple", capsule), ("3  Dans la barre", "un liseré collé aux cases ; le nombre seulement sous 50", integre), ("4  Anneaux", "de chaque côté, rien au-dessus des cases", cercles)]
    E = [(jour, 1, 1, "En forme"), (jour, .64, .42, "Entamé"), (neige, .16, .22, "Très bas, sur la neige")]; W, H = 1000, 160
    o = Image.new("RGB", (40 + 3 * (W + 14), 110 + 4 * (H + 58)), (17, 19, 23)); D = ImageDraw.Draw(o); D.text((20, 14), "Vie et nourriture : quatre styles fins et lisses", font=f(36), fill=(240, 240, 240)); D.text((20, 62), "Dessinés sur de vraies captures, à la taille exacte de l'écran (1920 x 1080). Ni cœur, ni canette ; petite police nette.", font=f(20), fill=(170, 175, 185))
    for i, (n, s, g) in enumerate(L):
        y = 104 + i * (H + 58); D.text((20, y), n, font=f(26), fill=(245, 200, 90)); D.text((290, y + 6), s, font=f(19), fill=(190, 195, 204))
        for j, (src, v, fa, t) in enumerate(E):
            x = 20 + j * (W + 14); o.paste(fond(src, g(v, fa)), (x, y + 38))
            if i == 0 and j: D.text((x + W, y + 8), t, font=f(19), fill=(130, 136, 146), anchor="ra")
    o.save(R / "maquettes/hud_28dec/jauges_propositions.png")


main()
