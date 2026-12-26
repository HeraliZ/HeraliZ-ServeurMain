from alleger2 import *
R_BAN = [(r"bandana_(pan|ourlet)_tr", 0), (r"bandana_ourlet", 0), (r"bandana_(noeud|bout)", 3)]
d = json.loads((AVANT / "armor/citadin/face.json").read_text()); e = alleger(d, R_BAN); m, c, im = ecart(d, e, "citadin", "face"); print(compter_(d), compter_(e), compter_(e, True), round(m, 2), round(c, 2)); Image.fromarray(np.vstack([np.hstack(im[:4]), np.hstack(im[4:])]).astype(np.uint8)).save(ICI.parent / "sortie5/all_citadin.png")
T = {}
for n in ("citadin", "ranger", "gardien", "cobra", "siberie", "vipere", "belier", "blizzard", "ours", "mastodonte", "meute"):
    a = b = a2 = b2 = 0; det = []
    for f in sorted((AVANT / f"armor/{n}").glob("*.json")):
        d = json.loads(f.read_text()); e = alleger(d); a += compter_(d); b += compter_(e); a2 += compter_(d, True); b2 += compter_(e, True); det.append(f"{f.stem} {compter_(d)}>{compter_(e)}")
    print(f"{n:11s} près {a} -> {b}, loin {a2} -> {b2} | " + ", ".join(det), flush=True)
