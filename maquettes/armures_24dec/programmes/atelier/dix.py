from detacher import *
SORT = Path("TRAVAIL/armures/dix/assets/heraliz_armory")
clairs = lambda r: (r.max(2) > .62) & (np.ptp(r, axis=2) < .12)
T = lambda c, **k: (lambda im: teindre(im, c, **k))
NEUF = [("citadin", "vest", "sentinelle", T("#323b49")), ("citadin", "hands", "rescape", T("#4a3a2c")), ("citadin", "knees", "nomade", T("#2f3d52")),
        ("ranger", "hands", "woodland", T("#4c3422")), ("ranger", "knees", "nomade", T("#3f2d1e")), ("gardien", "face", "titan", T("#1c212b")), ("siberie", "face", "woodland", None),
        ("vipere", "face", "scorpion", T("#75684f", contraste=.85)), ("belier", "knees", "contrat", None), ("blizzard", "knees", "contrat", T("#b9bec2", contraste=.75)), ("mastodonte", "face", "titan", T("#3d4530"))]
if __name__ == "__main__":
    for n, p, s, f in NEUF: detacher(s, p, n, SORT, f)
