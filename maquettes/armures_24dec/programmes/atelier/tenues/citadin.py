"""Citadin (palier 1, donnée à chaque nouveau joueur) : le type de la ville. Veste en jean à col de mouton, sac en bandoulière, bonnet orange."""
from patrons import *
from monter import Tenue
def faire():
    t = Tenue("citadin", (512, 512), communes(
        jean=M(mt.denim("#456fa3", "#9dbbd8"), usure=.55, uc="#c5d6e6", ulum=1.4, grain=.03), jean2=M(mt.denim("#355a8a", "#6f93ba"), usure=.6, uc="#b7cbe0"),
        mouton=M(mt.poils("#cdb68c", "#e9dab8", "#f8eed4"), hauteur=mt.h_poils(.20, 1.3, 1.1), relief=.5, usure=0, crasse=.45, cc="#7d6242", grain=.03), gris=M(mt.melange("#93887a", "#b3a896"), usure=.1, grain=.05, tache=.05),
        chino=M(mt.melange("#8c6a43", "#ab8558"), usure=.4, uc="#cfae80", boue=.35), toile=M(mt.melange("#b08a52", "#c9a468"), usure=.5, uc="#e6cb98", grain=.04, tache=.07), laine=M(mt.melange("#b9562a", "#cf7440"), hauteur=mt.h_cotes(.62, .13), usure=.12, grain=.05),
        echarpe=M(mt.rayures(["#22365e", "#e9dfc6", "#22365e", "#b8402c"], 3.4, 1, parts=[5, 1.1, 1.2, 1.1]), hauteur=mt.h_cotes(.5, .07), usure=.1, grain=.05), rouge=M(mt.melange("#a9352a", "#c24a38"), usure=.45, uc="#dd8b78", boue=.3), blanc=M(mt.melange("#ded8ca", "#f1ece0"), usure=.2, boue=.45, crasse=.5), carreaux=M(mt.ecossais("#b23a2c", "#3a1512", "#e9c98f", 1.1), usure=.2)))
    # ---- bonnet : large revers à côtes, pointe molle vers l'arrière
    p = t.piece("head", cache_cheveux=True).sur("head"); dy = lambda x, z: .16 * z
    p.fourreau("revers", [tete(-7.75, 4.95, dy=dy), tete(-5.3, 5.05, dy=dy)], "laine", dev=.3)
    p.fourreau("calotte", [rect(-11.1, 2.3, 2.4, 1.5, cz=1.6), rect(-10.3, 4.15, 4.2, 1.6, cz=.6), rect(-7.5, 4.88, 4.93, 1.3, dy=dy)], "laine", haut=True, pli=("drape", .10), dev=.3)
    p.boite((0, -6.35, -5.1), (.95, .62, .08), .06, "cuir")
    # ---- tour de cou tricoté remonté sur le nez, pan court devant
    p = t.piece("face", cache_cheveux=False).sur("head")
    p.fourreau("tour", [tete(-3.45, 4.5, dy=lambda x, z: -.13 * z), tete(-1.4, 4.75, 4.95), rect(1.25, 4.15, 4.3, 1.4, dy=lambda x, z: -.12 * z)], "echarpe", pli=("tour", .22), dev=.4)
    p.F("pan", [(1.2, .2, -5.0), (3.2, .2, -4.9), (3.45, 4.3, -4.35), (1.55, 4.5, -4.45)], "echarpe", pli=("drape", .12), detail=True)
    # ---- veste en jean
    p = t.piece("chest"); A = torse(p, "jean", 12.0, 4.78, 3.05, taille=.12, pli=.13)
    p.boite((0, 5.5, -3.02), (.95, 6.2, .16), .1, "gris"); p.couture([(0, -.5, -3.2), (0, 12, -3.2)], .09, "#6d6a66", .5); 
    for s in (-1, 1):
        p.boite((s * 1.18, 5.8, -3.1), (.26, 6.3, .22), .18, "mouton"); p.boite((s * 1.75, 5.8, -3.08), (.38, 6.3, .14), .08, "jean"); p.couture([(s * 2.0, 0, -3.18), (s * 2.0, 12, -3.18)], .05, "#d9913c", .4)
        p.poche("av", s * 3.2, 3.6, 2.1, 2.4, .12, "jean", rabat=("jean2", .95), bouton="laiton"); p.couture(p.sur_ligne("av", [(s * 2.3, 5.2), (s * 2.9, 11.4)], .02), .06, "#d9913c", .4); p.couture(p.sur_ligne("av", [(s * 4.2, 5.2), (s * 3.9, 11.4)], .02), .06, "#d9913c", .4)
        for y in (1.2, 4.0, 6.8, 9.6): p.cyl((s * 1.78 if s > 0 else -1.78, y, -3.22), .17, .1, "laiton", R=rot(90))
        p.couture(p.sur_ligne("ar", [(s * 2.2, 1.8), (s * 1.5, 11.6)], .02), .06, "#d9913c", .4)
    p.couture(p.sur_ligne("ar", [(-4, 1.8), (4, 1.8)], .02), .07, "#d9913c", .4); p.ceinture(rect(11.45, 4.78, 3.05, .85), 1.25, .12, "jean2", sauf=(0,)); p.boite((3.3, 11.45, -3.08), (1.5, .62, .12), .08, "jean2"); p.boite((-3.3, 11.45, -3.08), (1.5, .62, .12), .08, "jean2")
    # col de mouton et capuche du sweat dans le dos
    p.sur("body"); p.fourreau("col", [rect(-1.45, 4.35, 3.55, 1.5, cz=.25, dy=lambda x, z: -.12 * z), rect(.55, 4.6, 3.45, 1.4, cz=.1, dy=lambda x, z: .25 if z < 0 else 0)], "mouton", sauf=(0,), dev=.3)
    p.F("rever_g", [(1.0, -.2, -3.5), (3.1, -1.15, -3.45), (4.0, 1.4, -3.42), (1.5, 3.1, -3.42)], "mouton", dev=.2, detail=False); p.F("rever_d", [(-3.1, -1.15, -3.45), (-1.0, -.2, -3.5), (-1.5, 3.1, -3.42), (-4.0, 1.4, -3.42)], "mouton", dev=.2)
    p.fourreau("capuche", [np.array([(-3.0, -1.6, 3.2), (3.0, -1.6, 3.2), (3.7, -.6, 5.2), (-3.7, -.6, 5.2)]), np.array([(-3.3, 1.8, 3.0), (3.3, 1.8, 3.0), (3.1, 2.6, 5.7), (-3.1, 2.6, 5.7)]), np.array([(-2.4, 4.4, 2.9), (2.4, 4.4, 2.9), (1.8, 4.5, 4.0), (-1.8, 4.5, 4.0)])], "gris", sauf=(0,), pli=("drape", .22), haut=True, bas=True, dev=.4); p.ceinture(np.array([(-3.05, -1.5, 3.3), (3.05, -1.5, 3.3), (3.6, -.75, 5.0), (-3.6, -.75, 5.0)]), .7, .16, "gris", sauf=(0,)); p.couture([(0, -.5, 5.3), (0, 2.6, 5.75), (0, 4.6, 4.1)], .10, "#776c5e", .5)
    # manches, poignets, coude rapiécé
    manche(p, "jean", 8.5, 2.62, 2.5, pli=.2); p.couture([(-1 - 2.6, -2, 0), (-1 - 2.55, 8.6, 0)], .06, "#d9913c", .4); poignet(p, "jean2", 8.3, 9.65, 2.62); p.cyl((-3.62, 8.95, -1.2), .17, .1, "laiton", R=rot(0, 0, 90))
    c, R = p.pose("ar", -1.0, 4.3, .03); p.boite(c, (1.25, 1.55, .08), .06, "cuir", R=R); q = [c + R @ np.array(v) for v in ((-1.0, -1.3, -.1), (1.0, -1.3, -.1), (1.0, 1.3, -.1), (-1.0, 1.3, -.1), (-1.0, -1.3, -.1))]; p.couture(q, 0, "#e9d2a4", .42)
    # sac en bandoulière
    p.sur("body"); a = p.sur_ligne("av", [(-4.0, .2), (-1.6, 4.4), (1.6, 8.6), (4.5, 10.6)], .42); p.bande(a, .95, .1, "toile", points="#7a5a30"); b = p.sur_ligne("ar", [(-4.0, .2), (-1.2, 4.6), (1.8, 8.6), (4.5, 10.6)], .1); p.bande(b, .95, .1, "toile", points="#7a5a30"); p.boucle(*p.pose("av", -2.4, 3.2, .5, 32), 1.0, .8, "laiton")
    p.sur("body", False); R = rot(0, 0, -7) @ rot(0, -84, 0); c = np.array((5.15, 13.6, 1.0)); p.pave("sac", c, (2.35, 1.95, .85), "toile", r=.4, R=R, faces="av ar g d h b", detail=False, dev=.3)
    p.boite(c + R @ np.array((0, -.6, -.82)), (2.4, 1.3, .14), .1, "toile", R=R); p.couture([c + R @ np.array(v) for v in ((-2.2, .58, -.96), (2.2, .58, -.96))], .05, "#7a5a30", .4)
    for x in (-1.2, 1.2): p.boite(c + R @ np.array((x, .35, -.95)), (.22, .95, .07), .05, "cuir", R=R); p.boite(c + R @ np.array((x, .75, -1.02)), (.32, .28, .06), .05, "laiton", R=R)
    # ---- pantalon
    p = t.piece("legs"); A, B = pantalon(p, "chino", 11.35, 2.52, 2.42, pli=.17); p.sur("right_leg"); p.couture([(-2.62, 0, 0), (-2.52, 11.3, 0)], .07, "#6b4c2a", .45)
    p.poche("d", -.2, 2.6, 2.3, 2.6, .13, "chino", rabat=.9, bouton="corne"); c, R = p.pose("av", -.2, 5.5, .02); p.boite(c, (1.15, 1.25, .07), .05, "carreaux", R=R); p.couture([c + R @ np.array(v) for v in ((-.95, -1.05, -.09), (.95, -1.05, -.09), (.95, 1.05, -.09), (-.95, 1.05, -.09), (-.95, -1.05, -.09))], 0, "#f0dfb8", .42)
    p.sur("body"); p.ceinture(rect(11.6, 4.87, 3.38, .7), .85, .1, "cuir"); p.boucle((0, 11.6, -3.5), np.eye(3), 1.3, 1.1, "laiton", .12)
    # ---- baskets montantes
    p = t.piece("feet"); chaussure(p, "rouge", "blanc", 9.0, 2.62, bout=3.6, ep_sem=.8, cou=10.1, pli=.08); p.ell((-.12, 11.55, -3.05), (2.1, .8, .85), "blanc", k=.0); lacets(p, 9.35, 10.9, -2.7, 4, 1.1, "blanc", "acier"); p.cyl((-2.86, 10.1, .4), .62, .07, "blanc", R=rot(0, 0, 90)); p.boite((-.12, 10.1, 2.75), (.35, 1.0, .1), .08, "blanc")
    return t
