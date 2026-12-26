"""Les 23 tenues portées, en grand, numérotées, pour que le propriétaire choisisse : 4 images de 6 au plus."""
import sys
import detacher as D_
from planche_dix import *
from dix import T
EXTRA = SORT.parents[1] / "extra/heraliz_armory"; EXTRA.mkdir(parents=True, exist_ok=True)
if not (EXTRA / "armor/rescape/knees.json").exists(): D_.detacher("woodland", "vest", "rescape", EXTRA, T("#4a3423")); D_.detacher("nomade", "knees", "rescape", EXTRA, T("#3a3230"))
C = dict(c=("Commun", "#b9bcc2"), p=("Peu commun", "#66d052"), r=("Rare", "#4f97ff"), e=("Épique", "#b566ff"), l=("Légendaire", "#f7bd3c"), u=("Unique", "#ff4a4a"))
T23 = [("citadin", "Citadin", "c", None), ("rescape", "Rescapé", "c", 9), ("ranger", "Ranger", "c", 2), ("woodland", "Lisière", "c", 4), ("nomade", "Nomade", "p", 7), ("gardien", "Gardien", "p", 3), ("cobra", "Cobra", "p", 4), ("sentinelle", "Sentinelle", "p", 2), ("rempart", "Rempart", "r", 9), ("vipere", "Vipère", "r", None), ("siberie", "Sibérie", "r", 9), ("scorpion", "Scorpion", "r", 7), ("contrat", "Contrat", "e", 3), ("belier", "Bélier", "e", 2), ("fennec", "Fennec", "e", 4), ("blizzard", "Blizzard", "e", None), ("barricade", "Barricade", "l", 9), ("beton", "Béton", "l", 3), ("meute", "Meute", "l", 7), ("corbeau", "Corbeau", "l", 2), ("ours", "Ours", "l", 4), ("mastodonte", "Mastodonte", "u", 9), ("titan", "Titan", "u", None)]
MAINS = EXTRA.parents[1] / "extra_mains/heraliz_armory"
def ou(n, p):
    if p == "hands" and (MAINS / f"armor/{n}/hands.json").exists(): return MAINS
    for r in ((SORT,) if (n, p) in neuf else ()) + (AVANT, EXTRA):
        if (r / f"armor/{n}/{p}.json").exists(): return r
def cellule(i, W, H, ss=2):
    n, nom, r, q = T23[i - 1]; rar, co = C[r]; ps = pose("debout"); ps["head"] = (ps["head"][0], (3, 12, 0)); ps["right_arm"] = (ps["right_arm"][0], (-8, 0, 7)); ps["left_arm"] = (ps["left_arm"][0], (8, 0, -7)); sc = Scene(); corps(sc, ps, image(NEUVE if q is None else S5 / f"peaux/p_{q}.png")); k = []
    for p in PIECES:
        if p in PC and ou(n, p): piece(sc, ps, ou(n, p), n, p); k.append(p)
    L = 150; im = Image.new("RGB", (W, H + L), (22, 24, 28)); im.paste(jour(sc, W, H, 28, 17.6, 39.2, 6, ss), (0, 0)); d = ImageDraw.Draw(im); f = police(112); t = str(i); w = d.textlength(t, font=f); d.rounded_rectangle((14, 14, 14 + max(118, w + 44), 14 + 124), 22, fill=(16, 17, 20), outline=co, width=6); d.text((14 + max(118, w + 44) / 2, 14 + 62), t, font=f, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, H + 8), nom, font=police(66), fill=(250, 250, 248), anchor="ma"); d.text((W / 2, H + 88), rar, font=police(44), fill=co, anchor="ma"); d.rectangle((0, H + L - 8, W, H + L), fill=co); return im, k
def planche(k, sortie, W=620, H=830, G=12):
    num = list(range(6 * k - 5, min(6 * k, 23) + 1)); NC = 3; NL = -(-len(num) // NC); c = [cellule(i, W, H) for i in num]; h = c[0][0].height; im = Image.new("RGB", (NC * W + (NC + 1) * G, NL * h + (NL + 1) * G), (10, 11, 13))
    for j, (x, _) in enumerate(c):
        reste = len(num) - (j // NC) * NC; dec = (NC - min(NC, reste)) * (W + G) // 2; im.paste(x, (G + dec + (j % NC) * (W + G), G + (j // NC) * (h + G)))
    im.save(sortie, quality=88, optimize=True, progressive=True); print(sortie, im.size, os.path.getsize(sortie) // 1024, "Ko", {T23[i - 1][0]: len(x[1]) for i, x in zip(num, c)}, flush=True)
if __name__ == "__main__":
    for k in map(int, sys.argv[2].split(",")): planche(k, f"{sys.argv[1]}/toutes_{k}.jpg")
