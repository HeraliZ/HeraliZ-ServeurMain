from alleger2 import *
R_SIB = [(r"ghillie_laniere", 1), (r"ghillie_touffe", 2), (r"^bande", 2), (r"harnais", 1), (r"coque_tr_b", 0)]
R_BAN = [(r"bandana_(pan|ourlet)_tr", 0), (r"bandana_(noeud|bout)", 3)]
for n, p, R in (("siberie", "head", R_SIB), ("citadin", "face", R_BAN), ("scorpion", "face", [(r"cheche_.*_tr", 0), (r"noeud", 4)])):
    d = json.loads((AVANT / f"armor/{n}/{p}.json").read_text()); e = alleger(d, R); m, c, im = ecart(d, e, n, p); print(f"{n} {p} : {compter_(d)} -> {compter_(e)} (loin {compter_(d, True)} -> {compter_(e, True)}), écart moyen {m:.2f}/255, points changés au pire {c:.2f} %"); Image.fromarray(np.vstack([np.hstack(im[:4]), np.hstack(im[4:])]).astype(np.uint8)).save(ICI.parent / f"sortie5/all_{n}.png")
