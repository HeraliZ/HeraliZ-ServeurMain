"""Planche du propriétaire : vraies photos du jeu seulement, aujourd'hui / proposé."""
from PIL import Image, ImageDraw, ImageFont
W_ = "DEPOT/"
B = W_ + "modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf"
pol = lambda t: ImageFont.truetype(B, t)
T = "TRAVAIL/"
P2, P3 = T + "jeu/plein2/", T + "jeu/plein3/"
FOND, BLANC, GRIS, OR, SOMBRE = (17, 20, 26), (240, 242, 246), (163, 169, 181), (232, 195, 106), (30, 34, 42)
M, G = 36, 10


def etiquette(d, x, y, t, c):
    f = pol(24)
    l = d.textlength(t, font=f)
    d.rounded_rectangle((x, y, x + l + 24, y + 38), 8, fill=(17, 20, 26))
    d.text((x + 12, y + 5), t, font=f, fill=c)


def paire(o, d, x, y, w, h, a, b, titre, bas_=False):
    d.text((x, y), titre, font=pol(24), fill=GRIS)
    y += 38
    for k, (im, t, c) in enumerate(((a, "Aujourd'hui", BLANC), (b, "Proposé", OR))):
        o.paste(im.resize((w, h), Image.LANCZOS), (x + k * (w + 4), y))
        etiquette(d, x + k * (w + 4) + 10, y + (h - 48 if bas_ else 10), t, c)


def corps(p, t, v):
    im = Image.open(P2 + f"{p}_{t}_{v}.jpg").convert("RGB")
    cx = {"arme_sac": 905, "dos_sac": 930}.get(v, 960)
    l = 700 if "sac" in v else 500
    return im.crop((cx - l // 2, 128, cx + l // 2, 128 + 880))


def loin(p, v):
    im = Image.open(P2 + f"{p}_{v}.jpg").convert("RGB")
    return im.crop((960 - 150, 366, 960 + 150, 366 + 200))


def yeux(p, t, v):
    return Image.open(P3 + f"{p}_{t}_yeux_{v}.jpg").convert("RGB").crop((830, 452, 1920, 1080) if v == "arme" else (0, 500, 1920, 1080))


h = 700
wc, ws = round(500 * h / 880), round(700 * h / 880)
L = 2 * M + 4 * wc + 2 * ws + 3 * 4 + 2 * 26
bas = 420
wy = round(1280 * bas / 720)
wl = round(300 * bas / 200)
H = 1400 + 150 + 2 * (64 + 38 + h + 26 + 38 + bas + 44) + 130
o = Image.new("RGB", (L, H), FOND)
d = ImageDraw.Draw(o)
d.text((M, 28), "Armures : essai sur deux tenues", font=pol(48), fill=BLANC)
d.text((M, 92), "Vraies photos du jeu. Mêmes noms, mêmes rôles, mêmes protections : seul l'aspect change.", font=pol(26), fill=GRIS)
y = 150
for t, nom, rar, c in (("citadin", "Citadin", "Commun", (170, 174, 182)), ("ours", "Ours", "Légendaire", (240, 160, 50))):
    d.text((M, y), nom, font=pol(38), fill=BLANC)
    d.text((M + d.textlength(nom, font=pol(38)) + 16, y + 12), rar, font=pol(24), fill=c)
    y += 64
    x = M
    for v, w, ti in (("face", wc, "De face"), ("dos", wc, "De dos"), ("arme_sac", ws, "Avec arme et sac")):
        paire(o, d, x, y, w, h, corps("avant", t, v), corps("apres", t, v), ti, True)
        x += 2 * w + 4 + 26
    y += 38 + h + 26
    ra, rc = 1090 / 628, 1920 / 580
    hy = int((L - 2 * M - 26 - 8) / (2 * ra + 2 * rc))
    wa, wk = round(hy * ra), round(hy * rc)
    paire(o, d, M, y, wa, hy, yeux("avant", t, "arme"), yeux("apres", t, "arme"), "Par ses propres yeux, arme en main")
    paire(o, d, M + 2 * wa + 4 + 26, y, wk, hy, yeux("avant", t, "couteau"), yeux("apres", t, "couteau"), "Par ses propres yeux, couteau en main")
    y += 38 + hy + 44
wl2 = (L - 2 * M - 26 - 8) // 4
hl = round(wl2 * 200 / 300)
d.text((M, y), "À 10 blocs", font=pol(38), fill=BLANC)
y += 58
paire(o, d, M, y, wl2, hl, loin("avant", "dix_blocs"), loin("apres", "dix_blocs"), "De face")
paire(o, d, M + 2 * wl2 + 4 + 26, y, wl2, hl, loin("avant", "dix_blocs_dos"), loin("apres", "dix_blocs_dos"), "De dos")
y += 38 + hl + 34
d.rounded_rectangle((M, y, L - M, y + 92), 12, fill=SOMBRE)
d.text((M + 24, y + 14), "Fluidité, avec 20 joueurs habillés à l'écran", font=pol(24), fill=GRIS)
d.text((M + 24, y + 46), "7 à 9 % de temps en moins par image qu'aujourd'hui, mesuré deux fois sur la même machine.", font=pol(28), fill=BLANC)
y += 92 + 34
o = o.crop((0, 0, L, y))
f = T + "vues/planche_armures_essai.jpg"
o.save(f, quality=90)
print(o.size, f)
