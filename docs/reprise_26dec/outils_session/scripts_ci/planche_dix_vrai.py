"""Planche des dix tenues dans le vrai jeu : de face, de dos, arme en main ; nom et rareté dessous."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(sys.argv[1]); OUT = Path(sys.argv[2]); R = Path("/home/user/HeraliZ-ServeurMain")
F = R / "modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf"
P = lambda t: ImageFont.truetype(str(F), t)
T = [("Citadin", "Commun"), ("Ranger", "Commun"), ("Gardien", "Peu commun"), ("Cobra", "Peu commun"), ("Sibérie", "Rare"), ("Vipère", "Rare"), ("Bélier", "Épique"), ("Blizzard", "Épique"), ("Ours", "Légendaire"), ("Mastodonte", "Légendaire")]
C = {"Commun": (170, 170, 170), "Peu commun": (90, 190, 80), "Rare": (70, 140, 240), "Épique": (170, 90, 240), "Légendaire": (240, 170, 60)}
X = {4: (455, 792, 1130, 1470), 2: (792, 1132)}                     # milieu de chaque personnage dans la photo
L, H, ec, haut = 300, 540, 8, 92
W = 10 * L + 11 * ec; o = Image.new("RGB", (W, haut + 3 * (H + ec) + 84), (20, 22, 26)); d = ImageDraw.Draw(o)
d.text((16, 24), "Les 10 armures complètes : vraies photos du jeu", font=P(42), fill=(240, 240, 235))
k = 0
for g, n in ((0, 4), (1, 4), (2, 2)):
    v = [Image.open(D / ("t%d_%s.jpg" % (g, q))).convert("RGB") for q in ("face", "dos", "arme")]
    for x in X[n]:
        for r, im in enumerate(v):
            y0 = 330; y1 = 920; l = round((y1 - y0) * L / H)
            c = im.crop((x - l // 2, y0, x - l // 2 + l, y1)).resize((L, H), Image.LANCZOS); o.paste(c, (ec + k * (L + ec), haut + r * (H + ec)))
        cx = ec + k * (L + ec) + L // 2; y = haut + 3 * (H + ec) + 4
        for t, f, col, dy in ((T[k][0], P(30), (240, 240, 235), 0), (T[k][1], P(22), C[T[k][1]], 40)):
            b = d.textbbox((0, 0), t, font=f); d.text((cx - (b[2] - b[0]) // 2, y + dy), t, font=f, fill=col)
        k += 1
o.save(OUT, quality=88, optimize=True, progressive=True); print(OUT, o.size, F.name)
