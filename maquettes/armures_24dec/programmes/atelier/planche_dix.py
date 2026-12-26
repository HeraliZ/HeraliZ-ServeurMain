"""Planche des dix tenues gardées : modèles d'aujourd'hui, huit pièces chacune, les nouvelles marquées d'un point doré."""
import sys
from planche_titan import *
import planche_dz; planche_dz.CLARTE = 1.25
from dix import NEUF, SORT
PC = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet"); neuf = {(n, p) for n, p, *_ in NEUF}
DIX = [("citadin", "Citadin", "Commun", "#9a9a9a", None), ("ranger", "Ranger", "Commun", "#9a9a9a", 2), ("gardien", "Gardien", "Peu commun", "#5cbf4a", 3), ("cobra", "Cobra", "Peu commun", "#5cbf4a", 4), ("siberie", "Sibérie", "Rare", "#3f8cff", 9), ("vipere", "Vipère", "Rare", "#3f8cff", None), ("belier", "Bélier", "Épique", "#a64dff", 2), ("blizzard", "Blizzard", "Épique", "#a64dff", 4), ("ours", "Ours", "Légendaire", "#f2b83a", 3), ("mastodonte", "Mastodonte", "Légendaire", "#f2b83a", 9)]
rac = lambda n, p: SORT if (n, p) in neuf else AVANT
def porte(n, ps, peau):
    sc = Scene(); corps(sc, ps, image(peau)); k = 0
    for p in PIECES: 
        if p in PC: k += piece(sc, ps, rac(n, p), n, p)
    sc.faces = k; return sc
def main(sortie, DIX=DIX, titre="Les dix tenues gardées", sous="modèles d'aujourd'hui, huit pièces chacune", NC=5):
    W, H, B, G = 500, 640, 68, 10; TT = 96; LI = H + 78 + B + 26; im = Image.new("RGB", (NC * W + (NC + 1) * G, TT + -(-len(DIX) // NC) * LI), (22, 24, 28)); d = ImageDraw.Draw(im); ft = police(44 if NC > 3 else 32); d.text((30, 22 if NC > 3 else 30), titre, font=ft, fill=(242, 242, 240)); w = d.textlength(titre, font=ft); d.text((30 + w + 26, 42), sous, font=police(24, False), fill=(164, 170, 180)); x = im.width - 330; d.ellipse((x, 46, x + 14, 60), fill=(242, 184, 58)); d.text((x + 24, 40), "pièce nouvelle, à ajouter", font=police(22, False), fill=(200, 204, 210)); r_ = {}
    for i, (n, nom, rar, co, q) in enumerate(DIX):
        X, Y = G + (i % NC) * (W + G), TT + (i // NC) * LI; peau = NEUVE if q is None else S5 / f"peaux/p_{q}.png"; ps = pose("debout"); ps["head"] = (ps["head"][0], (3, 12, 0)); ps["right_arm"] = (ps["right_arm"][0], (-8, 0, 7)); ps["left_arm"] = (ps["left_arm"][0], (8, 0, -7)); sc = porte(n, ps, peau); r_[n] = sc.faces; im.paste(jour(sc, W, H, 28, 16.6, 39.5, 6), (X, Y)); d.text((X + W / 2, Y + H + 8), nom, font=police(31), fill=(245, 245, 243), anchor="ma"); d.text((X + W / 2, Y + H + 46), rar, font=police(20), fill=co, anchor="ma")
        for k, p in enumerate(PC):
            t = (W - 7 * 3) // 8; x, y = X + k * (t + 3), Y + H + 78; ouv = pose("debout"); 
            if p in ("chest", "hands"): ouv["right_arm"] = (ouv["right_arm"][0], (0, 0, 14)); ouv["left_arm"] = (ouv["left_arm"][0], (0, 0, -14))
            if p == "hands": ouv["right_arm"] = (np.array((-2.7, 2, 0.)), (0, 12, 0)); ouv["left_arm"] = (np.array((2.7, 2, 0.)), (0, -12, 0))
            f = fiche(rac(n, p), n, (p,), t * 2, B * 2, 28, 10, ps=ouv, marge=1.14).resize((t, B), Image.LANCZOS); im.paste(f, (x, y))
            if (n, p) in neuf: d.ellipse((x + t - 15, y + 4, x + t - 4, y + 15), fill=(242, 184, 58), outline=(60, 44, 10))
    im.save(sortie, quality=90, optimize=True); print(sortie, im.size, os.path.getsize(sortie) // 1024, "Ko", r_)
if __name__ == "__main__":
    main(sys.argv[1])
