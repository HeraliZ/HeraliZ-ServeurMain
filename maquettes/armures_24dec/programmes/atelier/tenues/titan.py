"""Titan (palier 6) : la forteresse d'acier faite à l'atelier. Tôles bleu nuit rivetées, énormes épaulières à étages, casque fermé à vitre ambrée, bandes de danger."""
from patrons import *
from monter import Tenue
def faire():
    acier = lambda c1, c2, us=.9, **k: M(lambda P, N, U: mt.mix(mt.melange(c1, c2, (1.1, .25, 1.1), 3)(P, N, U), hx("#7a5a3c"), mt.lisse(bruit(P, (1.3, .35, 1.3), 3, .6, 0, 77), .34, .6) * .35), metal=.42, usure=us, uc="#c3cad1", brillant=.32, dur=26, grain=.02, tache=.025, seuil=.03, crasse=.5, cc="#1a1715", aretes=1.0, **k)
    def mailles(P, U):
        x, y = U[:, 0] / .62, U[:, 1] / .5; q = np.floor(y); a = np.mod(x + .5 * np.mod(q, 2), 1) - .5; b = np.mod(y, 1) - .5; d = np.hypot(a, b); return .09 * (1 - mt.lisse(np.abs(d - .32), .06, .24))
    t = Tenue("titan", (512, 640), communes(
        bleu=acier("#2f3d54", "#425371"), bleu2=acier("#242f43", "#33425c"), lame=acier("#2f3d54", "#425371", .28), or_=M(mt.melange("#59626c", "#737d87", 1.2), metal=.6, usure=.7, uc="#d5dbe0", brillant=.35, dur=22, grain=.03), danger=M(lambda P, N, U: mt.mix(mt.plein(len(P), "#e0a820"), hx("#22252b"), mt.lisse(np.abs(np.mod((U[:, 0] + U[:, 1]) / 1.7, 1) - .5), .24, .27)), metal=.15, usure=.8, uc="#b9bfc5", brillant=.25, grain=.03, tache=.05, aretes=1.0, seuil=.03), kevlar=M(mt.melange("#3f4148", "#50535c"), hauteur=mt.h_matelas(0, 1.6, .2), usure=.3, grain=.05), matelas=M(mt.melange("#3a3f4c", "#4c5364"), hauteur=mt.h_matelas(1.5, 1.5, .22, True), usure=.2, grain=.04),
        maille=M(mt.melange("#6b7480", "#858f9b"), hauteur=mailles, metal=.35, usure=.2, brillant=.15, crasse=.7), rouge=M(mt.melange("#7e1f22", "#a22e2c"), usure=.3, uc="#d0605a", grain=.04, tache=.08), ambre=M(mt.uni("#ffb347"), usure=0, crasse=.15, brillant=.6, dur=12), noirm=M(mt.uni("#16181c"), usure=.2, uc="#4a4f57", brillant=.2)), contraste=1.0)
    # ---- heaume : façade en étrave, fente lumineuse, crête, lampe
    p = t.piece("head", cache_cheveux=True).sur("head")
    F_ = lambda y, h, hz, av, c=1.5: np.array([(-1.5, y, -hz - av), (1.5, y, -hz - av), (h, y, -hz + 1.15), (h, y, hz - c), (h - c, y, hz), (-h + c, y, hz), (-h, y, hz - c), (-h, y, -hz + 1.15)])
    p.fourreau("heaume", [F_(-11.0, 2.7, 2.8, .1, 1.2), F_(-9.9, 4.7, 4.75, .5, 1.5), F_(-5.6, 5.35, 5.3, 1.05), F_(-2.6, 5.4, 5.35, 1.15), F_(.75, 4.7, 4.9, .75, 1.2)], "bleu", haut=True, dev=1.0, lisse=True)
    for s in (-1, 1):
        for nx, larg in ((s * .72, .85), (s * 3.35, 2.45)):
            c, R = p.pose("av", nx, -4.75, 0); p.boite(c, (larg, .55, .55), .06, "noirm", R=R, op="-"); p.boite(c + R @ np.array((0, .02, .42)), (larg, .5, .12), .04, "ambre", R=R); p.boite(c + R @ np.array((0, -.82, -.02)), (larg + .02, .2, .24), .12, "or_", R=R); p.boite(c + R @ np.array((0, .80, -.02)), (larg + .02, .16, .2), .1, "or_", R=R)
        for i in range(4): c, R = p.pose("av", s * (1.9 + i * .72), -1.9, 0); p.boite(c, (.15, .85, .35), .1, "noirm", R=R, op="-")
        for y, z in ((-8.6, 0), (-8.6, 3), (-1.2, 0), (-1.2, 3.2)): c, R2 = p.pose("g" if s > 0 else "d", z, y, .02); p.ell(c, (.26, .26, .18), "or_", R=R2)
        c, R2 = p.pose("g" if s > 0 else "d", .6, -4.9, .1); p.cyl(c, 1.25, .28, "bleu2", R=R2 @ rot(90), r=.12); p.cyl(c, .62, .42, "or_", R=R2 @ rot(90), r=.1)
    p.pave("crete", (0, -10.75, .2), (.42, .75, 3.6), "lame", r=.2, faces="g d h"); p.boite((0, -5.0, -6.4), (.3, 5.0, .35), .14, "or_"); p.ceinture(np.array(F_(.35, 4.85, 5.0, .85, 1.25)), .6, .14, "or_")
    c = np.array((-5.75, -8.3, -2.4)); p.tube("lampe", c + (0, 0, 1.2), c + (0, 0, -1.2), .72, "bleu2", n=6, bouts="b", demi=(0, 6)); p.cyl(c + (0, 0, -1.2), .56, .08, "phare", R=rot(90), r=.04)
    # ---- camail (mailles autour du visage et du cou)
    p = t.piece("face", cache_cheveux=True).sur("head"); p.fourreau("camail", [tete(-8.35, 4.3, 4.3), tete(-5.9, 4.42, 4.42), tete(-3.2, 4.45, 4.45), rect(.6, 4.55, 4.6, 1.2), rect(1.9, 5.3, 4.9, 1.6)], "maille", sauf=((1, 0),), haut="maille", dev=.3, dens=.75)
    # ---- gambison matelassé, brassards d'acier
    p = t.piece("chest"); torse(p, "matelas", 12.8, 4.78, 3.05, pli=0, dens=.8); p.boite((0, 6, -3.1), (.35, 6.7, .16), .1, "cuir_noir"); [p.boucle((0, y, -3.3), np.eye(3), 1.5, .7, "or_", .1) for y in (2.0, 5.0, 8.0, 11.0)]
    manche(p, "matelas", 9.2, 2.62, 2.55, pli=0, dens=.8); p.sur("right_arm"); p.fourreau("brassard", [rect(4.9, 2.95, 2.95, .9, -1), rect(9.3, 2.8, 2.8, .8, -1)], "bleu", dev=.4); p.ceinture(rect(5.15, 2.95, 2.95, .9, -1), .42, .1, "or_"); p.ceinture(rect(9.05, 2.8, 2.8, .8, -1), .42, .1, "or_"); p.boite((-3.98, 7.1, 0), (.16, 1.7, .3), .12, "or_"); p.ell((-3.75, 3.6, 0), (.75, 1.3, 1.6), "bleu"); p.cyl((-4.4, 3.6, 0), .42, .16, "or_", R=rot(0, 0, 90))
    # ---- cuirasse : plastron en étrave, tassettes, épaulières à trois étages, dossière
    p = t.piece("vest"); p.sur("body")
    E = lambda y, h, hz, av, hb, c=1.2: np.array([(-1.0, y, -hz - av), (1.0, y, -hz - av), (h, y, -hz + 1.3), (h, y, hb - c), (h - c, y, hb), (-h + c, y, hb), (-h, y, hb - c), (-h, y, -hz + 1.3)])
    p.fourreau("cuirasse", [E(-.35, 4.4, 3.0, 0, 3.0, .8), E(.7, 5.35, 3.85, .55, 4.2), E(5.2, 5.6, 4.1, 1.0, 4.5), E(8.6, 5.1, 3.75, .45, 4.0), E(9.0, 5.45, 3.95, .55, 4.2), E(13.6, 6.0, 4.45, .55, 4.6)], "bleu", dev=1.4, prof=.8)
    p.mesure("body", (4.9, 3, -1.5), (5.4, 9, 1.5)).mesure("body", (-5.4, 3, -1.5), (-4.9, 9, 1.5)).mesure("body", (-2, 3, -4.2), (2, 9, -3.1)).mesure("body", (-2, 3, 3.1), (2, 9, 4.2))
    p.boite((0, 4.4, -4.95), (.28, 4.6, .3), .14, "or_", R=rot(0)); p.ceinture(E(8.8, 5.25, 3.85, .5, 4.1), .75, .2, "cuir_noir"); p.boucle((0, 8.8, -4.55), np.eye(3), 1.6, 1.1, "or_", .14); p.ceinture(E(.65, 5.3, 3.82, .52, 4.15), .4, .14, "or_"); p.ceinture(E(13.35, 5.95, 4.42, .55, 4.55), .45, .14, "or_")
    for y in (10.2, 11.7): p.ceinture(E(y, 5.45 + (y - 9) * .12, 3.95 + (y - 9) * .11, .55, 4.2 + (y - 9) * .09), .16, .05, "bleu2"); p.ceinture(E(y + .3, 5.5 + (y - 9) * .12, 3.98 + (y - 9) * .11, .55, 4.22 + (y - 9) * .09), .36, .12, "lame")
    for s in (-1, 1):
        for y in (2.4, 5.6): c, R = p.pose("av", s * 3.2, y, .0); p.ell(c, (.26, .26, .18), "or_", R=R)
        c, R = p.pose("av", s * 2.7, 4.1, .05); p.boite(c, (1.35, 1.9, .14), .12, "bleu2", R=R); p.boite(c + R @ np.array((0, -1.15, -.1)), (1.1, .34, .06), .05, "danger", R=R)
    p.pave("tablier", (0, 13.0, -5.35), (1.9, 3.5, .3), "kevlar", r=.2, faces="av g d", haut=1.05, bas=.72, detail=False); [p.boite((x, 10.4, -5.7), (.3, .8, .1), .06, "cuir") for x in (-1.2, 1.2)]
    c, R = p.pose("ar", 0, 4.6, .55); p.pave("dossiere", c, (2.7, 3.1, .75), "bleu2", r=.35, R=R, faces="av g d h b", haut=.8, detail=False); [p.boite(c + R @ np.array((0, -1.9 + i * .75, -.75)), (1.6, .2, .3), .1, "noirm", R=R, op="-") for i in range(5)]; p.boite(c + R @ np.array((0, 2.3, -.72)), (1.7, .3, .12), .08, "or_", R=R)
    for k, (y0, y1, e, ev) in enumerate(((-4.9, -.6, 3.75, .75), (-1.2, 1.6, 4.05, .35), (.9, 3.6, 3.75, .25))):
        A = epauliere(p, "bleu", y0, y1, e, ev, 1.3, 1.7 if k == 0 else .5, dehors=.35 if k == 0 else .3, dev=.7); p.ceinture(A[-1] - (0, .25, 0), .5, .16, "or_", sauf=(2,))
        if k == 1: p.ceinture(A[-1] - (0, 1.35, 0) - np.sign(A[-1] - A[-1].mean(0)) * (.12, 0, .12), 1.5, .07, "danger", sauf=(2,))
        if k == 0: [p.ell(p.pose("d", z, -2.6, .0)[0], (.2, .3, .3), "or_") for z in (-2.2, 0, 2.2)]
    # ---- gantelets, cuissards, genouillères, solerets
    p = t.piece("hands"); gant(p, "cuir_noir", 8.6, 10.7, 2.78); p.sur("right_arm"); p.fourreau("crispin", [rect(6.6, 3.45, 3.45, 1.0, -1), rect(9.1, 2.95, 2.95, .8, -1)], "bleu", dev=.4); p.ceinture(rect(6.85, 3.42, 3.42, 1.0, -1), .42, .12, "or_"); [p.boite((-3.75, 9.35 + i * .55, 0), (.25, .24, 1.9), .12, "lame") for i in range(3)]
    p = t.piece("legs"); pantalon(p, "matelas", 11.2, 2.52, 2.5, pli=0, ceinture="cuir_noir", dens=.8); p.sur("right_leg"); p.fourreau("cuissard", [rect(.6, 3.15, 3.2, .8, -.35), rect(4.9, 2.95, 3.0, .8, -.25)], "bleu", seul=(0, 1, 4, 5, 6, 7), dev=.4); p.ceinture(rect(.85, 3.13, 3.18, .8, -.35), .42, .12, "or_", sauf=(2, 3)); p.boite((-.35, 2.8, -3.2), (.2, 2.0, .2), .1, "or_")
    p = t.piece("knees"); genouillere(p, "bleu", 5.6, 4.2, 4.0, 1.25, sangle="cuir_noir"); p.sur("right_leg"); p.ell((-.1, 5.35, -3.75), (.55, .75, .25), "or_"); p.boite((-.1, 5.4, -3.55), (1.9, .16, .4), .08, "or_"); p.fourreau("greve", [rect(7.4, 2.95, 3.25, .9, -.12), rect(11.0, 2.85, 3.0, .8, -.12)], "bleu", seul=(0, 1, 7), dev=.4); p.boite((-.12, 9.2, -3.2), (.2, 1.8, .2), .1, "or_")
    p = t.piece("feet"); chaussure(p, "bleu2", "gomme", 7.8, 2.85, bout=3.95, ep_sem=.75, cou=10.2, pli=0, c=.7); p.sur("right_leg"); [p.boite((-.12, 10.65 + i * .42, -2.95 - i * .42), (2.5, .26, .55), .14, "lame", R=rot(-38 + 12 * i)) for i in range(4)]; p.ceinture(rect(8.1, 2.85, 2.85, .7, -.12), .5, .12, "or_"); p.boite((-.12, 9.2, 2.85), (.3, 1.6, .15), .1, "or_")
    return t
