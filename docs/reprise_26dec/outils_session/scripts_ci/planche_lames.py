"""Kukri et Katana dans le vrai jeu : au repos, à l'inspection, avec un skin."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path("@ATELIER@/jeu44/img_lames"); R = Path("/home/user/HeraliZ-ServeurMain")
F = str(R / "modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf"); P = lambda t: ImageFont.truetype(F, t)
G = [("Kukri", [("kukri_02_repos", "En main"), ("kukri_06_inspection_2", "Inspection"), ("kukri_08_skin", "Skin Fade")]), ("Katana", [("katana_02_repos", "En main"), ("katana_06_inspection_1", "Inspection"), ("katana_08_skin", "Skin Damascus")])]
C = {"kukri_02_repos": (520, 268, 480), "kukri_06_inspection_2": (505, 190, 480), "kukri_08_skin": (520, 268, 480), "katana_02_repos": (505, 120, 480), "katana_06_inspection_1": (400, 40, 640), "katana_08_skin": (505, 120, 480)}
L, H, e = 800, 600, 10
o = Image.new("RGB", (3 * L + 4 * e, 90 + 2 * (H + 58 + e)), (20, 22, 26)); d = ImageDraw.Draw(o); d.text((16, 22), "Kukri et Katana : vraies photos du jeu", font=P(40), fill=(240, 240, 235))
for r, (nom, v) in enumerate(G):
    for c, (f, t) in enumerate(v):
        im = Image.open(D / (f + ".jpg")).convert("RGB"); x, y, l = C[f]; h = l * 3 // 4
        X, Y = e + c * (L + e), 90 + r * (H + 58 + e); o.paste(im.crop((x, y, x + l, y + h)).resize((L, H), Image.LANCZOS), (X, Y)); d.text((X + 6, Y + H + 10), "%s · %s" % (nom, t), font=P(28), fill=(225, 225, 220))
out = R / "maquettes/kukri/lames_vrai_jeu.jpg"; o.save(out, quality=88, optimize=True, progressive=True); print(out, o.size, Image.open(D / "kukri_02_repos.jpg").size)
