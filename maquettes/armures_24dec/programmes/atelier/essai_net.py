"""Réglage du style (pas une proposition) : arêtes franches, points visibles comme sur les coffres, un gilet d'essai."""
import sys
from casques import *
from patrons import *
import monter as mo
from pathlib import Path
def gilet_essai(dens, net):
    t = mo.Tenue("essai_net", (256, 256) if net else (512, 512), communes(tissu=M(mt.uni("#4a4f45"), usure=.55, ulum=1.55, seuil=.03, grain=.03, tache=.01, aretes=.9, crasse=.5, cc="#0f110e"), plaque=M(mt.uni("#33373c"), usure=.75, ulum=1.8, seuil=.03, aretes=1.0, grain=.02, tache=.01, crasse=.55, cc="#0a0b0c", brillant=.12), accent=M(mt.uni("#7b3fb0"), usure=.5, ulum=1.5, aretes=.9, seuil=.03, grain=.02, crasse=.4), clair=M(mt.uni("#8b9096"), usure=.6, ulum=1.4, metal=.3, aretes=1.0, grain=.02, crasse=.5), noirc=M(mt.uni("#1a1c1f"), usure=.5, ulum=2.0, aretes=.8, grain=.02))); t.net = net
    p = t.piece("vest"); p.sur("body"); A = gilet(p, "tissu", .2, 10.4, 5.2, 3.6, c=.9)
    c = np.array((0, 4.6, -4.35)); p.pave("plaque_av", c, (3.6, 3.6, .75), "plaque", r=.12, faces="av g d h b", haut=.8, detail=False, dev=.6); [p.boite((x, y, -5.12), (.34, .34, .18), .06, "clair") for x in (-2.7, 2.7) for y in (1.9, 7.3)]; p.boite((0, 2.2, -5.15), (1.9, .42, .14), .05, "accent"); p.boite((0, 6.9, -5.15), (2.2, .22, .14), .04, "noirc")
    for x in (-3.1, 0, 3.1): p.pave(f"charg{x}", (x, 8.6, -4.75), (1.25, 1.75, .95), "tissu", r=.10, faces="av g d h b", detail=False, dev=.5); p.boite((x, 7.7, -5.72), (1.3, .55, .10), .04, "tissu"); p.boite((x, 8.3, -5.80), (.38, .28, .10), .04, "clair")
    for s in (-1, 1): p.pave(f"bret{s}", (s * 3.1, .1, 0), (1.05, .55, 3.7), "plaque", r=.10, faces="av ar g d h", detail=False, dev=.4); p.boite((s * 3.1, -.5, -1.2), (1.1, .12, .3), .04, "accent")
    mo.monter(t, Path(__file__).parent.parent / "sortie4", 4, densite=dens); return t
if __name__ == "__main__":
    from voir import *; S4 = ICI.parent / "sortie4"; W, H = 560, 560; im = Image.new("RGB", (W * 4, H)); i = 0
    for d, n in ((5.0, True), (12.0, False)):
        gilet_essai(d, n); import voir; voir._ims.clear(); sc = tenue(AVANT, "vipere", sauf=("vest", "head"), plus=[(S4, "essai_net", "vest")])
        for a in (28, 205): im.paste(carte(sc, W, H, a, dist=48, fov=27, cible=(0, 18.5, 0)), (i * W, 0)); i += 1
    im.save(S4 / "essai.png")
