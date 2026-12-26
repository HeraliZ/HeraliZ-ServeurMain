import sys
from alleger2 import *
from dix import SORT
L = Path('TRAVAIL/armures/dix/livraison/assets/heraliz_armory'); W = H = 420; R = []
def vue(l, po, la, ha, cible, fov=11):
    sc = Scene(); ps = pose(po); corps(sc, ps, image(ICI / "peau_neuve.png")); [piece(sc, ps, r, n, p) for r, n, p in l]
    return np.asarray(dessiner(sc, W, H, la, ha, 80, fov=fov, cible=cible, fond=Image.new("RGB", (W, H), (150, 155, 160)), ss=2))
C = ("tire", -30, 8, (-3, 19, 6)); D = ("debout", 28, -25, (-6, 12, 0))
R = [np.hstack([vue(l, *c) for c in (C, D) for l in ([(AVANT, "rescape", "hands")], [(SORT, "citadin", "hands")], [(L, "citadin", "hands")])])]
Image.fromarray(np.vstack(R)).save("../sortie5/mc2.png")
for r, n in ((AVANT, "rescape"), (SORT, "citadin"), (L, "citadin")):
    d = json.loads((r / f"armor/{n}/hands.json").read_text()); im = Image.open(r / d["texture"].split(":")[1]).convert("RGBA"); k = im.width // d["texture_size"][0]
    for part, cs in d["parts"].items():
        for c in cs:
            x, y, z = c["size"]; u, v = c["uv"]; a = np.asarray(im)[int(v * k):int(math.ceil((v + y + z) * k)), int(u * k):int(math.ceil((u + 2 * (x + z)) * k)), 3]; print(n, r.parts[-3], part, c["uv"], c["size"], c["faces"], "alpha", {int(q): int((a == q).sum()) for q in np.unique(a)}); im.crop((int(u * k), int(v * k), int(math.ceil((u + 2 * (x + z)) * k)), int(math.ceil((v + y + z) * k)))).resize((688, 248), 0).save(f"../sortie5/gant_{n}_{r.parts[-3]}_{part}.png")
