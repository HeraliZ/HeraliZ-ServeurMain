"""Images de la maison 2, du garage et des clôtures pleines (bois, tôle, béton) : même planche et mêmes règles que textures3d.py, qui les charge.

Palette : ivoire écaillé, volets lie-de-vin et ardoise pour la maison ; bois goudronné, pétrole et tôle grise pour le garage ; jamais de toit orange, bleu ou vert."""
import sys

import numpy as np

from toile import hexa, lisse, mel

X = sys.modules.get("textures3d") or sys.modules["__main__"]
image, ALPHA = X.image, X.ALPHA
VIN, IVOIRE = "#74302b", "#cdc2a2"


# ================================================================================================ maison, dehors
@image("bardage", 2, 2)
def _(T):
    """Clins de bois peints, neuf par image ; la peinture part par plaques, surtout sur les chants, et montre le bois gris."""
    n, p = 8, .25
    T.matiere("Wood049", IVOIRE, 1.0, 1.05, .1, .9, .5).varier(.08, 4, 1.1)
    al = np.random.default_rng(6)
    k = np.floor(T.y / p).astype(int)
    T.c *= al.uniform(.90, 1.08, n)[k][..., None]
    v = T.y % p
    T.ombre *= .46 + .54 * lisse(0, .05, v)                              # ombre de la lame du dessus
    T.r += 5 * v / p
    for i in range(n):                                                   # bouts de lames
        x = al.uniform(.1, 1.9)
        T.joint(np.where(k == i, T.x - x, 9), .008, .8)
        T.rivet(x - .04, i * p + .17, .010, "#6a5540"), T.rivet(x + .04, i * p + .17, .010, "#6a5540")
        T.coulure(x - .04, i * p + .18, .18, .010, "#5b4028", .5, i)
    T.ecailler(p - v, 7, .50, .07, "#6f5f4b", "#a4977b", 5)
    T.ecailler(T.bruit(1.6, 31, 3) * .5, 9, .50, .10, "#73634e", "#a4977b", 6)
    T.voile("#6b5c3e", .42, 8, 1.3, .48)
    T.voile("#50523a", .35, 12, 2.2, .62)


@image("bardeaux", 2, 2)
def _(T):
    """Bardeaux d'ardoise et de bois noirci : huit rangs, teintes inégales, quelques-uns cassés, mousse rase. Brun anthracite."""
    al = np.random.default_rng(12)
    T.matiere("Wood051", "#4f4842", 1.0, 1.35, .15, 1.1, .7, True)
    p = .25
    j = np.floor(T.y / p).astype(int)
    v = T.y % p
    for r in range(8):
        x = -al.uniform(0, .12)
        while x < 2:
            l = al.uniform(.13, .24)
            m = (j == r) & (((T.x - x) % 2) < l)
            c = al.uniform(.70, 1.30)
            T.c = np.where(m[..., None], T.c * c * np.array([1 + .05 * al.uniform(-1, 1), 1, 1 + .05 * al.uniform(-1, 1)]), T.c)
            T.joint(np.where(j == r, (T.x - x + 1) % 2 - 1, 9), .010, .9)
            if al.random() < .16:                                        # bout cassé
                T.poser(T.rect(x + .02, r * p + .19, x + l - .02, r * p + .25), "#211d1a", .9, -2, .01)
            x += l
    T.ombre *= .40 + .60 * lisse(0, .055, v)
    T.r += 6 * v / p
    T.c *= (.86 + .30 * lisse(.15, .25, v))[..., None]
    T.voile("#77705f", .45, 5, 1.1, .52)
    T.voile("#3d4029", .55, 6, 2.0, .60)
    T.voile("#1d1a18", .45, 9, 1.0, .55)


@image("pierre", 2, 1)
def _(T):
    """Moellons du soubassement et de la cheminée : gris chaud, joints creusés."""
    al = np.random.default_rng(7)
    P = np.array([(x + al.uniform(-.06, .06) + (r % 2) * .13, r * .2 + .1 + al.uniform(-.02, .02)) for r in range(5) for x in np.arange(0, 2, .27)])
    d = np.stack([np.hypot((T.x - a + 1) % 2 - 1, (T.y - b) * 1.35) for a, b in P])
    o = np.sort(d, 0)
    i = np.argmin(d, 0)
    T.matiere("Concrete044D", "#8a8273", 1.0, 1.5, .2, 1.2, .8)
    T.c *= al.uniform(.70, 1.22, len(P))[i][..., None] * np.stack([1 + .05 * np.sin(i * 7.), np.ones_like(i) * 1., 1 - .05 * np.sin(i * 7.)], -1)
    b = (o[1] - o[0])
    T.r += 6 * lisse(0, .08, b)
    T.c = mel(T.c, hexa("#4a4339"), lisse(.030, .012, b))
    T.ombre *= .50 + .50 * lisse(0, .05, b)
    T.voile("#4b5033", .40, 5, 2, .58)
    T.sale(.45, 1.0, "#4b3c28", .60, 6, 3)


@image("moulure", 2, .125)
def _(T):
    """Bois peint ivoire : cadres, rives, poteaux, balustrade ; écaillé sur les arêtes."""
    T.matiere("Wood049", "#d6ccb0", 1.0, 1.1, .1, .7, .4)
    e = np.minimum(T.y, .125 - T.y)
    T.ombre *= .66 + .34 * lisse(0, .016, e)
    T.ecailler(e, 3, .55, .03, "#6a5843", "#a89b80")
    T.voile("#5d4c33", .55, 5, 3.5, .50)


@image("volet", .5, 1.125, 96)
def _(T):
    """Volet à lames, lie-de-vin passé."""
    T.matiere("Wood049", VIN, 1.0, 1.15, .1, .8, .5, True).varier(.12, 3, 2)
    d = T.rect(.07, .08, .43, 1.045)
    k = T.dans(d)
    v = (T.y % .075) / .075
    T.ombre *= 1 - k * (1 - (.42 + .62 * v))
    T.r += 4 * k * v
    T.joint(d, .010, .7)
    T.poser(T.rect(.07, .53, .43, .60), VIN, .9, 1, .01)
    e = np.minimum(np.minimum(T.x, .5 - T.x), np.minimum(T.y, 1.125 - T.y))
    T.ecailler(e, 4, .55, .05, "#6a543e", "#a3766a")
    T.ecailler(T.bruit(3, 31, 3) * .4, 9, .40, .06, "#6a543e", "#a3766a")
    T.ombre *= .5 + .5 * lisse(0, .02, e)
    T.voile("#a08a72", .32, 6, 2.2, .52)
    T.sale(.75, 1.125, "#43321f", .5, 6, 4)


@image("porte_maison", 1, 2, 96)
def _(T):
    """Porte pleine renforcée : bois lie-de-vin, deux bandes d'acier, serrure et judas."""
    T.matiere("Wood049", VIN, 1.0, 1.2, .1, .9, .5, True).varier(.10, 4, 1.2)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, 2 - T.y))
    for a, b, c, d in ((.12, .12, .46, .78), (.54, .12, .88, .78), (.12, 1.02, .46, 1.84), (.54, 1.02, .88, 1.84)):
        q = T.rect(a, b, c, d, .01)
        T.poser(q, None, 1, -2.5, .03)
        T.joint(q, .012, .7)
        T.poser(T.rect(a + .07, b + .07, c - .07, d - .07, .01), None, 1, 2.0, .04)
        T.ecailler(q, int(a * 30 + b * 7), .40, .04, "#6a543e", "#a3766a")
    T.ecailler(e, 5, .55, .05, "#5b4633", "#a3766a")
    for y in (.90, 1.44):
        av = T.c
        q = T.rect(.0, y - .055, 1.0, y + .055)
        T.matiere("MetalPlates013", "#757a78", 1.0, 1.35, .45, .8, .5)
        T.c = mel(av, T.c, T.dans(q))
        T.poser(q, None, 1, 2.2, .012, .03)
        T.rivets(.02, y, .98, y, .19, r=.020, coul="#8f9290")
        for x in (.12, .5, .85):
            T.coulure(x, y + .05, .30, .016, "#3d2417", .6, 4)
    T.poser(T.rect(.05, .99, .17, 1.24, .015), "#2f3233", 1, 2, .012, .02)
    T.poser(T.disque(.11, 1.06, .035), "#b0a468", 1, 4, .02, .01)
    T.poser(T.disque(.11, 1.17, .014), "#090908", 1, -2, .006)
    T.poser(T.disque(.50, .52, .030), "#b0a468", 1, 2, .012, .01), T.poser(T.disque(.50, .52, .016), "#10130f", 1, -2, .006)
    T.ombre *= .55 + .45 * lisse(0, .025, e)
    T.sale(1.35, 2.0, "#3f3020", .65, 6, 3)


@image("porche", 2, 1)
def _(T):
    """Plancher de la galerie et marches : planches grises, clous, chants noircis."""
    al = np.random.default_rng(9)
    T.matiere("Wood062", "#7c6f5d", 1.0, 1.45, .2, 1.2, .8).varier(.10, 3, 2)
    for i in range(6):
        y = i / 6
        T.c *= np.where((T.y >= y) & (T.y < y + 1 / 6), al.uniform(.78, 1.16), 1)[..., None]
        T.joint(T.y - y - .006, .013, .95)
        for x in (.06, 1.06):
            T.rivet(x, y + .05, .011, "#3f3a35"), T.rivet(x, y + .12, .011, "#3f3a35")
    T.voile("#a1937a", .45, 5, 1.2, .5)
    T.voile("#2f271c", .55, 6, 2.2, .55)


@image("grenier", 1, 1.25)
def _(T):
    """Lucarne du pignon condamnée : carreaux noirs derrière trois planches clouées de travers."""
    T.c[:] = hexa("#1b2022")
    T.c = mel(T.c, hexa("#5f7174"), .7 * lisse(.20, .0, np.abs(T.x + T.y * .7 - .95)))
    for q in (np.abs(T.x - .5) - .02, np.abs(T.y - .62) - .02):
        T.poser(q, "#b9af94", 1, 1.5, .01, .01)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, 1.25 - T.y))
    T.poser(e - .09, "#cfc5a8", 1, 2, .02, .02)
    T.ecailler(e, 3, .5, .05, "#6a5843", "#a89b80")
    for i, (y0, y1, c) in enumerate(((.30, .22, "#8b7355"), (.60, .71, "#74604a"), (1.02, .93, "#8b7355"))):
        d = T.trait(.03, y0, .97, y1, .17)
        d = np.maximum(d, np.maximum(.03 - T.x, T.x - .97))
        av, r0 = T.c, T.r.copy()
        T.matiere("Wood062", c, 1.0, 1.4, .25, 1.2, .8, dec=(.2 * i, .3 * i))
        T.c = mel(av, T.c, T.dans(d))
        T.r = r0
        T.poser(d, None, 1, 2, .015, .05)
        for x, y in ((.07, y0), (.93, y1)):
            T.rivet(x, y, .016, "#35302a")


# ================================================================================================ maison, dedans
@image("papier_peint", 2, 3)
def _(T):
    """Murs du séjour et de la chambre : papier peint sauge à fines rayures, jauni, décollé par endroits ; lambris brun en bas."""
    T.matiere("Fabric066", "#8c8a68", .5, 1.0, 0, .5, .3)
    for i in range(8):
        T.c = mel(T.c, hexa("#a8a17c"), .8 * lisse(.008, .0, np.abs(T.x - .125 - i * .25) - .055))
        T.c = mel(T.c, hexa("#6d4038"), .75 * lisse(.004, .0, np.abs(T.x - .25 * i - .002) - .008))
    for i in range(4):                                                   # un petit motif, rare
        for j in range(4):
            x, y = .25 + i * .5, .28 + j * .5 + (i % 2) * .25
            T.poser(np.abs(T.x - x) + np.abs(T.y - y) * .7 - .030, "#6d4038", .7)
    T.voile("#5b4a2c", .55, 6, 1.1, .50)
    T.voile("#b49a66", .35, 9, 2.0, .55)
    for x, l in ((.28, .9), (1.06, .6), (1.72, 1.1)):
        T.coulure(x, .05, l, .05, "#4c3a22", .50, 4)
    bas = T.y > 2.02
    av = T.c
    al = np.random.default_rng(4)
    T.matiere("Wood049", "#63492f", 1.0, 1.25, .2, .9, .6, True)
    for i in range(10):
        T.c *= np.where((T.x >= i / 5) & (T.x < (i + 1) / 5), al.uniform(.82, 1.14), 1)[..., None]
    T.c = mel(av, T.c, bas * 1.0)
    for i in range(10):
        T.joint(np.where(bas, T.x - i / 5 - .005, 9), .011, .85)
    T.poser(np.abs(T.y - 2.02) - .045, "#4f3824", 1, 2.6, .025, .025)
    T.poser(2.86 - T.y, "#3e2c1c", 1, 2.2, .02)
    T.poser(T.y - .06, "#4f3824", 1, 2.0, .02, .03)
    T.rayures(10, 6, "#a78f6a", .5, .3)
    T.ombre *= (.64 + .36 * lisse(0, .40, T.y)) * (.60 + .40 * lisse(3.0, 2.4, T.y))
    T.sale(2.30, 3.0, "#33261a", .65, 7, 3)


@image("mur_brut", 2, 3)
def _(T):
    """Atelier et réserve, garage : planches horizontales nues, dépareillées, noircies de suie et d'huile."""
    al = np.random.default_rng(14)
    T.matiere("Wood062", "#9a8668", 1.0, 1.15, .2, .9, .6)
    y, i = 0, 0
    while y < 2.98:
        l = min((.24, .20, .27, .22)[i % 4], 3 - y)
        m = (T.y >= y) & (T.y < y + l)
        T.c = np.where(m[..., None], T.c * al.uniform(.74, 1.18) * np.array([1 + al.uniform(-.05, .05), 1, 1 + al.uniform(-.05, .05)]), T.c)
        T.joint(T.y - y - .006, .012, .75)
        x = al.uniform(.2, 1.8)
        T.joint(np.where(m, T.x - x, 9), .010, .85)
        for dx in (-.05, .05):
            T.rivet(x + dx, y + l / 2, .012, "#3a342d"), T.coulure(x + dx, y + l / 2, .20, .012, "#33241a", .6, i)
        y, i = y + l, i + 1
    T.voile("#3a2e20", .40, 6, 1.1, .52)
    T.voile("#a3937a", .35, 8, 1.8, .55)
    T.ombre *= (.74 + .26 * lisse(0, .40, T.y)) * (.70 + .30 * lisse(3.0, 2.5, T.y))
    T.sale(2.45, 3.0, "#3a2e22", .55, 7, 3)


@image("mur_bain", 2, 3)
def _(T):
    """Salle de bains : carreaux blancs jaunis jusqu'à hauteur d'épaule, quelques-uns tombés ; peinture au-dessus, tachée d'humidité."""
    T.matiere("Concrete034", "#8fa09a", 2.0, 1.4, .1, .6, .4)
    T.voile("#4d4a33", .60, 5, 1.1, .46)
    bas = T.y > 1.25
    av = T.c
    al = np.random.default_rng(3)
    T.matiere("Concrete034", "#cfc9b4", 2.0, 1.1, .1, .3, .2)
    i, j = np.floor(T.x * 5).astype(int) % 10, np.clip(np.floor((T.y - 1.25) * 5).astype(int), 0, 8)
    T.c *= al.uniform(.88, 1.06, (9, 10))[j, i][..., None]
    T.c = mel(av, T.c, bas * 1.0)
    for k in range(10):
        T.joint(np.where(bas, T.x - k / 5 - .004, 9), .008, .65)
    for k in range(9):
        T.joint(np.where(bas, T.y - 1.25 - k / 5, 9), .008, .65)
    for a, b in ((3, 2), (4, 2), (7, 5), (4, 3), (0, 6)):                 # carreaux tombés : la colle
        T.poser(T.rect(a / 5 + .005, 1.25 + b / 5, a / 5 + .2, 1.45 + b / 5), "#6e6454", 1, -3, .01)
    T.poser(np.abs(T.y - 1.25) - .035, "#4d635f", 1, 2, .02, .02)
    for x, l in ((.35, 1.1), (1.28, .8), (1.75, .5)):
        T.coulure(x, 1.3, l, .03, "#7a5a34", .55, 4)
    T.poser(T.y - .06, "#7d7a68", 1, 2, .02, .03)
    T.ombre *= (.66 + .34 * lisse(0, .40, T.y)) * (.64 + .36 * lisse(3.0, 2.5, T.y))
    T.sale(2.45, 3.0, "#4a3d28", .60, 7, 3)


@image("plancher", 2, 2)
def _(T):
    """Vieux plancher : larges lames brun gris, chants noirs, vernis parti au passage, clous."""
    al = np.random.default_rng(21)
    T.matiere("Wood060", "#6e543c", 1.0, 1.35, .2, 1.1, .7)
    p = 2 / 9
    k = np.minimum(np.floor(T.y / p).astype(int), 8)
    for i in range(9):
        m = k == i
        x = al.uniform(.1, 1.9)
        for a, b in ((0, x), (x, 2)):
            T.c = np.where((m & (T.x >= a) & (T.x < b))[..., None], T.c * al.uniform(.76, 1.20), T.c)
        T.joint(np.where(m, T.x - x, 9), .009, .9)
        T.joint(T.y - i * p - .006, .012, .95)
        for dx in (-.045, .045):
            T.rivet(x + dx, i * p + .06, .010, "#2e2822"), T.rivet(x + dx, i * p + .16, .010, "#2e2822")
    T.voile("#a38c6c", .55, 5, 1.0, .50)
    T.voile("#241a11", .55, 6, 1.7, .52)
    T.rayures(14, 6, "#b6a080", .40, .4), T.rayures(10, 9, "#1c140d", .5, .3)


@image("sol_bain", 1, 1)
def _(T):
    """Petits carreaux d'une seule couleur, gris sable, joints salis."""
    al = np.random.default_rng(5)
    T.matiere("Concrete034", "#8e8a78", 2.0, 1.3, .1, .4, .3)
    T.c *= al.uniform(.95, 1.04, (8, 8))[np.floor(T.y * 8).astype(int), np.floor(T.x * 8).astype(int)][..., None]
    for k in range(8):
        T.joint(T.x - k / 8 - .003, .006, .38), T.joint(T.y - k / 8 - .003, .006, .38)
    T.voile("#3f3622", .6, 4, 2.0, .48)


@image("tissu", 2, 1)
def _(T):
    """Velours du canapé : moutarde éteint, côtes, coussins marqués, accroc recousu."""
    T.matiere("Fabric061", "#c39a48", .5, 1.1, 0, .9, .5).varier(.10, 3, 1.4)
    o = .5 + .5 * np.cos(T.x * 2 * np.pi / .0625)
    T.ombre *= .84 + .16 * o
    for x in (0, 1):
        d = T.rect(x + .01, .01, x + .99, .99, .07)
        T.r += 7 * lisse(0, -.12, d)
        T.ombre *= np.where((T.x >= x) & (T.x < x + 1), .50 + .50 * lisse(.01, -.05, d), 1)
    T.voile("#3d2c17", .45, 6, 1.6, .52)
    T.voile("#c9a765", .30, 7, 1.3, .55)
    T.poser(T.rect(1.35, .35, 1.62, .58, .01), "#5d5a45", .95, 1, .01, .015)
    for i in range(7):
        for a, b in (((1.35 + i * .04, .36), (1.37 + i * .04, .36)), ((1.35 + i * .04, .57), (1.37 + i * .04, .57))):
            T.poser(T.trait(*a, *b, .010), "#d8c9a0", .9)


@image("ceramique", 1, .5)
def _(T):
    """Émail blanc jauni : baignoire, lavabo, cuvette ; éclats et rouille sous les robinets."""
    T.matiere("Concrete034", "#d3cdb9", 2.0, 1.05, .1, .3, .2)
    T.c *= (1.10 - .26 * T.y / .5)[..., None]
    e = np.minimum(T.y, .5 - T.y)
    T.poser(.05 - T.y, None, 1, 3, .02)
    T.joint(T.y - .06, .010, .35)
    T.ecailler(e, 3, .38, .04, "#3b2c20", "#8d8674")
    for x in (.22, .7):
        T.coulure(x, .05, .36, .025, "#8a5426", .6, 3)
    T.voile("#7c6c48", .50, 5, 3, .50)


@image("miroir", .5, .75, 96)
def _(T):
    """Miroir piqué et fêlé dans son cadre."""
    T.c[:] = hexa("#7d9293")
    T.c = mel(T.c, hexa("#c3d0cd"), .8 * lisse(.10, .05, np.abs(T.x + T.y * .6 - .46)))
    T.c = mel(T.c, hexa("#c3d0cd"), .6 * lisse(.03, .01, np.abs(T.x + T.y * .6 - .66)))
    for a in ((.30, .42, .06, .10), (.30, .42, .46, .18), (.30, .42, .22, .70), (.30, .42, .46, .60)):
        T.poser(T.trait(*a, .007), "#e6ecea", .9)
    T.voile("#3a3326", .7, 3, 5, .55)
    e = np.minimum(np.minimum(T.x, .5 - T.x), np.minimum(T.y, .75 - T.y))
    T.poser(e - .04, "#5d4029", 1, 3, .02, .02)


@image("rideau_bain", 1, 2)
def _(T):
    """Rideau de douche : toile cirée pétrole passé, plis, moisissures au bas ; découpé."""
    T.matiere("Fabric066", "#5f8580", .5, 1.0, 0, .5, .3)
    o = .5 + .5 * np.cos(T.x * 2 * np.pi / .2)
    T.r += 5 * o
    T.ombre *= .60 + .40 * o
    for y in (.30, .36):
        T.poser(np.abs(T.y - y) - .012, "#d5cfb8", .8)
    T.a = (T.y < 1.93 + .03 * np.cos(T.x * 2 * np.pi / .2)) * 1.0
    T.voile("#c3bd9f", .35, 5, 1.5, .5)
    T.sale(1.2, 2.0, "#3a3624", .7, 6, 4)


ALPHA.add("rideau_bain")


@image("caisse", 1, 1)
def _(T):
    """Caisse de bois : cadre, planches, une marque au pochoir."""
    al = np.random.default_rng(8)
    T.matiere("Wood062", "#8a7250", 1.0, 1.35, .25, 1.1, .7)
    for i in range(5):
        T.c *= np.where((T.y >= i / 5) & (T.y < (i + 1) / 5), al.uniform(.80, 1.12), 1)[..., None]
        T.joint(T.y - i / 5 - .005, .012, .9)
    for d in (T.x - .13, .87 - T.x):
        av, r0 = T.c, T.r.copy()
        T.matiere("Wood062", "#76603f", 1.0, 1.35, .25, 1.1, .7, True)
        T.c = mel(av, T.c, T.dans(d))
        T.r = r0
        T.poser(d, None, 1, 3, .012, .03)
    for x in (.065, .935):
        for y in (.1, .5, .9):
            T.rivet(x, y, .018, "#3f3a35")
    T.texte("24", .5, .64, .26, "#2f261b", .7, .5, 4)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, 1 - T.y))
    T.ombre *= .5 + .5 * lisse(0, .03, e)
    T.voile("#2f2418", .50, 5, 2.4, .5)


@image("sac", 1, .5)
def _(T):
    """Sacs de toile pleins, l'un contre l'autre."""
    T.matiere("Fabric066", "#8b7a54", .5, 1.25, 0, 1.2, .7)
    for x in (.25, .75):
        d = T.rect(x - .245, .01, x + .245, .49, .12)
        T.r += 9 * lisse(0, -.16, d)
        T.ombre *= np.where(np.abs(T.x - x) <= .25, .45 + .55 * lisse(.01, -.06, d), 1)
        T.poser(np.maximum(np.abs(T.x - x) - .1, np.abs(T.y - .25) - .05), "#5c3a2c", .6)
    T.voile("#40311d", .5, 5, 3, .48)


@image("desordre", 2, 1)
def _(T):
    """Ce qui traîne par terre : journaux, boîtes écrasées, cartouches, traces de bottes ; découpé, une moitié par usage."""
    al = np.random.default_rng(17)
    T.a[:] = 0
    for x, y, a, c in ((.30, .32, .3, "#b5ab90"), (.44, .50, -.5, "#a39a80"), (1.52, .62, .8, "#b5ab90")):
        u, v = (T.x - x) * np.cos(a) + (T.y - y) * np.sin(a), -(T.x - x) * np.sin(a) + (T.y - y) * np.cos(a)
        d = np.maximum(np.abs(u) - .17, np.abs(v) - .12)
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.poser(d, c, 1, 1, .01)
        for i in range(6):
            T.poser(np.maximum(np.abs(v + .075 - i * .032) - .005, np.abs(u) - .14 + .05 * (i % 3 == 2)), "#57523f", .8)
        T.poser(np.maximum(np.abs(u - .07) - .05, np.abs(v) - .05), "#4b4b40", .8)
    for x, y, c in ((.80, .22, "#8c2f27"), (.14, .80, "#8f9290"), (1.20, .25, "#8f9290"), (1.82, .30, "#a67a25")):
        a = al.uniform(0, 3)
        u, v = (T.x - x) * np.cos(a) + (T.y - y) * np.sin(a), -(T.x - x) * np.sin(a) + (T.y - y) * np.cos(a)
        d = np.maximum(np.abs(u) - .055, np.abs(v) - .033)
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.poser(d, c, 1, 3, .03)
        T.poser(np.maximum(d, .040 - np.abs(u)), "#c0c0b4", .9)
    for i in range(9):                                                   # douilles
        x, y, a = al.uniform(.55, .95) + (i % 2) * .65, al.uniform(.55, .95), al.uniform(0, 3)
        d = T.trait(x, y, x + .035 * np.cos(a), y + .035 * np.sin(a), .018)
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.poser(d, "#b08a3a", 1, 2, .008)
    T.voile("#4a3b26", .5, 5, 4, .45)


ALPHA.add("desordre")


@image("linge", .75, .75)
def _(T):
    """Linge qui sèche sur son fil : deux torchons et une chemise, découpés."""
    T.a[:] = 0
    for x, l, h, c in ((.02, .20, .34, "#a79c7e"), (.27, .28, .52, "#5f6f74"), (.58, .15, .42, "#83423a")):
        d = T.rect(x, .02, x + l, .02 + h) + .012 * np.sin(T.x * 50)
        T.matiere("Fabric066", c, .5, 1.2, 0, 1, .6, masque=T.dans(d))
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.ombre *= np.where(d < 0, .72 + .28 * np.cos(T.x * 60) * .5 + .14, 1)
    d = np.abs(T.y - .025) - .010
    T.a = np.maximum(T.a, (d < 0) * 1.0)
    T.poser(d, "#3b3326", 1)
    T.voile("#5a4a30", .4, 3, 3, .5)


ALPHA.add("linge")


# ================================================================================================ garage et clôtures
@image("bois_noir", 2, 2)
def _(T):
    """Planches debout goudronnées, couvre-joints, goudron parti par places."""
    al = np.random.default_rng(31)
    T.matiere("Wood062", "#927659", 1.0, 1.3, .25, 1.1, .7, True)
    for i in range(8):
        m = (T.x >= i / 4) & (T.x < (i + 1) / 4)
        T.c = np.where(m[..., None], T.c * al.uniform(.78, 1.18), T.c)
        d = np.abs((T.x - i / 4 + 1) % 2 - 1) - .035
        T.poser(d, None, 1, 4, .015, .03)
        T.joint(d, .010, .6)
        for y in (.12, 1.12):
            T.rivet((i / 4 + .125) % 2, y, .012, "#27221d"), T.coulure((i / 4 + .125) % 2, y, .35, .014, "#241a12", .7, i)
    T.voile("#8b775b", .60, 5, 1.2, .50)
    T.voile("#33281d", .36, 7, 1.0, .54)
    T.voile("#464a30", .30, 9, 2.0, .60)


def _onde(T, pas, haut=3.2):
    o = .5 + .5 * np.cos(T.x * 2 * np.pi / pas)
    T.r += haut * o
    T.ombre *= .66 + .34 * o


@image("tole", 2, 2)
def _(T):
    """Tôle ondulée grise, rouille brune qui descend des vis et des recouvrements : toit du garage."""
    T.matiere("CorrugatedSteel005", "#8f8f86", 2.0, 1.4, .1, .5, .3).varier(.10, 3, 1)
    q = T.bruit(1.1, 6, 4, .6)
    av = T.c
    T.matiere("MetalPlates013", "#6a4c3a", 1.0, 1.4, .5, .6, .4)
    T.c = mel(av, T.c, .85 * lisse(.52, .70, q))
    _onde(T, .125)
    T.joint(T.y - .02, .014, .9)
    T.ecailler(T.y - .02, 4, .55, .12, "#5a3b2a", "#a9a79b")
    T.joint(T.x - .03, .012, .7)
    for y in (.09, 1.09):
        T.rivets(0, y, 2, y, .25, r=.018, coul="#4c4641")
        for x in np.arange(.125, 2, .25):
            T.coulure(x, y, .30, .018, "#5a3524", .6, 4)
    T.voile("#3a3a2c", .40, 9, 1.5, .55)


@image("porte_garage", 2.5, .75)
def _(T):
    """Une section de la porte de garage, moitié gauche (retournée à droite) : pétrole passé, deux caissons."""
    T.matiere("CorrugatedSteel005", "#3c5f5b", 2.0, 1.4, .1, .5, .3).varier(.12, 3, 1.1)
    T.r += 2 * T.bruit(1, 5, 2)
    for a in (.10, 1.30):
        d = T.rect(a, .12, a + 1.10, .63, .03)
        T.poser(d, None, 1, -3, .04)
        T.joint(d, .013, .65)
        T.ecailler(d, int(a * 9), .42, .05, "#67432d", "#93a29b")
    T.joint(T.y - .01, .016, .95)
    T.ecailler(np.minimum(T.y, .75 - T.y), 6, .50, .06, "#67432d", "#93a29b")
    for x in (.05, 1.25, 2.3):
        T.coulure(x, .03, .6, .02, "#573522", .65, 3)
    T.voile("#8f8f78", .35, 6, 1.5, .5)
    T.sale(.35, .75, "#4d3e28", .50, 6, 3)


@image("beton", 2, 2)
def _(T):
    """Béton banché : joints de coffrage, trous de tiges, coulures."""
    T.matiere("Concrete044D", "#99948a", 2.0, 1.35, .2, 1.0, .6).varier(.08, 3, 1)
    for d in (T.x - .01, T.y - 1.0):
        T.joint(d, .014, .7)
    for x in (.35, 1.0, 1.65):
        for y in (.5, 1.5):
            T.poser(T.disque(x, y, .030), "#3a3630", .9, -4, .012)
            T.coulure(x, y + .02, .45, .02, "#4d4031", .5, 4)
    T.ecailler(T.bruit(1.4, 31, 3) * .5, 9, .42, .10, "#7b7265", "#aaa498", 6)
    for x in (.18, .75, 1.55, 1.9):
        T.coulure(x, .02, .9, .05, "#4c463a", .50, 5)
    T.voile("#4a4d36", .35, 7, 1.6, .58)


@image("tole_mur", 2, 2)
def _(T):
    """Grande tôle de récupération, debout : peinture pétrole presque partie, rouille, impacts."""
    T.matiere("CorrugatedSteel005", "#7d8b86", 2.0, 1.5, .1, .5, .3).varier(.12, 3, 1)
    q = T.bruit(1.0, 16, 5)
    av = T.c
    T.matiere("Metal022", "#7c6352", 1.0, 1.4, .8, .8, .6)
    T.c = mel(av, T.c, .92 * lisse(.50, .66, q))
    _onde(T, .25, 4.5)
    e = np.minimum(np.minimum(T.x, 2 - T.x), np.minimum(T.y, 2 - T.y))
    T.ecailler(e, 4, .60, .12, "#5a3826", "#a9b0a8")
    T.ombre *= .45 + .55 * lisse(0, .03, e)
    for y in (.10, 1.0, 1.90):
        T.rivets(.0, y, 2, y, .5, r=.026, coul="#56504a")
        for x in np.arange(.25, 2, .5):
            T.coulure(x, y, .45, .022, "#4f2e1e", .7, 4)
    for x, y in ((.62, .55), (.80, .72), (1.45, 1.42)):
        T.poser(T.disque(x, y, .05) + .02 * (T.bruit(20, 3, 2) - .5), "#b3b4aa", .9), T.poser(T.disque(x, y, .025), "#0d0c0b", 1, -5, .01)
    T.sale(1.3, 2.0, "#4d3c28", .55, 6, 2.5)


@image("palissade", 2, 3)
def _(T):
    """Planches debout de hauteurs inégales, découpées en haut ; brut, grisé, clous qui pleurent, bas pourri."""
    al = np.random.default_rng(41)
    T.matiere("Wood062", "#86735a", 1.0, 1.5, .25, 1.2, .8, True)
    T.a[:] = 1
    x, i = 0, 0
    while x < 1.97:
        l = (.25, .22, .28, .24, .26)[i % 5]
        l = l if x + l < 1.9 else 2 - x
        m = (T.x >= x) & (T.x < x + l)
        h = al.uniform(.03, .24)
        b = al.uniform(-.25, .25)
        T.a = np.where(m & (T.y < h + b * (T.x - x - l / 2)), 0, T.a)
        T.c = np.where(m[..., None], T.c * al.uniform(.70, 1.20) * np.array([1 + al.uniform(-.06, .06), 1, 1 + al.uniform(-.06, .06)]), T.c)
        d = T.x - x - .004
        T.joint(d, .013, .98)
        T.ombre *= np.where(m, .70 + .30 * lisse(0, .03, np.minimum(T.x - x, x + l - T.x)), 1)
        for y in (.67, 2.47):
            for dx in (-.05, .05):
                T.rivet(x + l / 2 + dx, y, .014, "#2f2a25"), T.coulure(x + l / 2 + dx, y, al.uniform(.2, .6), .014, "#2c1e14", .8, i)
        x, i = x + l, i + 1
    T.voile("#b0a083", .45, 5, 1.1, .52)
    T.voile("#40432c", .45, 7, 1.6, .60)
    T.sale(2.1, 3.0, "#33271a", .80, 6, 2.5)


ALPHA.add("palissade")


@image("blindage", 2, 2)
def _(T):
    """Portail blindé : plaques d'acier soudées, peinture kaki éteinte, chevrons usés en bas."""
    T.matiere("CorrugatedSteel005", "#5d6048", 2.0, 1.45, .1, .6, .4).varier(.12, 3, 1)
    T.r += 2 * T.bruit(.9, 5, 2)
    for d in (T.x - 1.0, T.y - .7):
        T.joint(d, .016, .85)
    for y in (.06, .64, .76, 1.94):
        T.rivets(0, y, 2, y, .2, r=.022, coul="#6d6f5c")
    b = np.abs(T.y - 1.62) - .16
    k = ((T.x + T.y) % .32) < .16
    T.c = mel(T.c, mel(np.ones_like(T.c) * hexa("#a98a35"), hexa("#1d1c19"), k * 1.0), T.dans(b) * lisse(.36, .50, T.bruit(4, 8, 4)) * .9)
    for x, y in ((.5, .32), (1.5, .32)):                                 # meurtrière fermée
        T.poser(T.rect(x - .22, y - .06, x + .22, y + .06, .01), "#14130f", 1, -3, .01)
        T.poser(T.rect(x - .26, y - .10, x + .10, y + .02, .01), "#6a6b58", 1, 3, .01, .03)
    q = T.bruit(1.1, 16, 5)
    r = T.c
    T.matiere("MetalPlates013", "#6a4a38", 1.0, 1.4, .5, .6, .4)
    T.c = mel(r, T.c, .85 * lisse(.58, .74, q))
    T.ecailler(np.minimum(np.abs(T.x - 1), np.abs(T.y - .7)), 4, .5, .06, "#5a3826", "#a2a58c")
    for x in (.3, .8, 1.25, 1.7):
        T.coulure(x, .72, .8, .025, "#4b2e1e", .6, 4)
    T.sale(1.5, 2.0, "#4a3b28", .55, 6, 3)


ALPHA.add("dechirure")


@image("dechirure", .75, .75)
def _(T):
    """Papier peint décollé : le plâtre gris dessous, un lambeau qui pend."""
    T.matiere("Concrete034", "#9d9481", 2.0, 1.5, .1, .8, .5)
    d = T.disque(.36, .33, .27) + .34 * (T.bruit(3, 11, 4) - .5)
    d = np.minimum(d, np.maximum(np.abs(T.x - .44 - .06 * np.sin(T.y * 9)) - .11, np.abs(T.y - .45) - .24))
    T.joint(d + .012, .022, .55)
    q = np.maximum(np.abs(T.x - .42 - .05 * np.sin(T.y * 9)) - .085, np.abs(T.y - .60) - .13)
    T.poser(q, "#b3ab87", 1, 2, .012, .03)
    for x in (.38, .45):
        T.c = mel(T.c, hexa("#6d4038"), .6 * (np.abs(T.x - x - .05 * np.sin(T.y * 9)) < .008) * (q < 0))
    T.a = (np.minimum(d, q) < 0) * 1.0


@image("dalle", 2, 1)
def _(T):
    """Dalle de garage : béton coulé lisse, taché d'huile."""
    T.matiere("Concrete044D", "#8b867b", 2.0, 1.25, .15, .8, .5).varier(.08, 3, 1)
    T.joint(np.minimum(np.abs(T.x), np.abs(T.y)) - .004, .012, .6)
    T.voile("#3b352c", .55, 6, 1.0, .56)
    T.voile("#a59d8d", .30, 9, 1.8, .58)
    T.voile("#25211c", .60, 15, .9, .66)


ALPHA.add("eclat")


@image("eclat", .75, .75)
def _(T):
    """Éclat dans le béton : le fer rouillé dessous, l'arête blanchie."""
    T.matiere("Concrete044D", "#6d665a", 2.0, 1.6, .2, 1.0, .6)
    q = T.disque(.37, .36, .27) + .30 * (T.bruit(3.2, 8, 4) - .5)
    T.c = mel(T.c, hexa("#b9b3a5"), .75 * lisse(-.055, -.02, q))
    for x in (.27, .49):
        T.poser(T.trait(x, 0, x + .02, .75, .024), "#6d3f27", 1, 4, .01, .03)
    T.poser(T.trait(0, .42, .75, .40, .020), "#5f3724", 1, 3, .01, .03)
    T.a = (q < 0) * 1.0
