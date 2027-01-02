"""Toutes les images des modèles 3D des bases : une seule planche de 1024 x 1024, 64 points par bloc, partagée par tous les bâtiments et toutes les clôtures (suite : textures_suite.py).

Palette : crème, bleu pétrole et moutarde dehors ; bois miel, rouge et crème dedans ; acier et aluminium pour le reste."""
import numpy as np

from toile import Toile, hexa, lisse, mel

CREME, PETROLE, MOUTARDE, ROUGE, ALU, MIEL = "#dccda6", "#2f6a66", "#d9a032", "#a5392c", "#aab0b1", "#b87f46"
PEINTRES = {}
ALPHA = {"auvent_bord", "rideau", "antenne", "roue", "veste", "grillage", "grillage_trou", "grillage_loin", "barbele", "herbe", "verre"}


def image(nom, l, h, d=64):
    def f(fn):
        PEINTRES[nom] = (l, h, d, fn)
        return fn
    return f


# ================================================================================================ dehors
def _flanc(T, g, portes=()):
    """Flanc de la caravane, du bas de caisse (en bas) à l'arrondi du toit (en haut) : 2,64 de haut, se répète tous les 4 blocs."""
    H = T.h_
    ceint = H - 1.07                                                     # la ceinture moutarde, juste sous les fenêtres
    T.matiere("CorrugatedSteel005", CREME, 2.0, 1.25, .10, .5, .3, dec=(g * .3, g * .17)).varier(.07, g, .6)
    T.c *= (1.07 - .13 * lisse(0, ceint, T.y))[..., None]
    T.r += 2.2 * T.bruit(.7, g + 3, 2)                                   # tôle un peu gondolée
    bas = T.y > ceint
    o = .5 + .5 * np.cos(T.x * 2 * np.pi / .125)                         # bas de caisse nervuré
    T.r += np.where(bas, 3.2 * lisse(.15, .85, o), 0)
    T.ombre *= np.where(bas, .80 + .20 * lisse(.0, .5, o), 1)
    k = bas * 1.0
    av = T.c
    T.matiere("CorrugatedSteel005", PETROLE, 2.0, 1.4, .10, .5, .3, dec=(g * .1, .4)).varier(.14, g + 1, 1.1)
    T.c = mel(av, T.c, k)
    T.c *= np.where(bas, 1.10 - .30 * (T.y - ceint) / (H - ceint), 1)[..., None]
    # ceinture : bande moutarde entre deux baguettes
    T.poser(np.abs(T.y - ceint) - .055, MOUTARDE, 1, 1.2, .012)
    T.c *= np.where(np.abs(T.y - ceint) < .055, .86 + .28 * T.bruit(5, g + 2, 4), 1)[..., None]
    for y in (ceint - .075, ceint + .075):
        T.poser(np.abs(T.y - y) - .014, "#c3c4ba", 1, 1.6, .012)
        T.joint(T.y - y - .02, .012, .5)
    # panneaux : un joint tous les deux blocs, rivets de chaque côté
    for x in (.02, 2.02):
        T.joint(T.x - x, .012, .8)
        for s in (-.045, .045):
            T.rivets((x + s) % T.l, .06, (x + s) % T.l, ceint - .1, .17)
    T.rivets(0, .05, T.l, .05, .16)
    T.poser(.10 - (H - T.y), "#8d9290", 0)
    # usure : arêtes, coulures sous les baguettes et les joints, boue en bas
    T.ecailler(T.y - ceint - .09, g + 4, .36, .05, "#7c5233", "#a9b5ae")
    T.ecailler(H - T.y, g + 5, .52, .16, "#74482b", "#93a29b")
    al = np.random.default_rng(g)
    for x in (.02, 2.02, al.uniform(.6, 1.6), al.uniform(2.4, 3.6), al.uniform(.3, 3.8)):
        T.coulure(x, .04, al.uniform(.5, 1.1), .022, "#7a5a38", .55, g + 7)
    for _ in range(7):
        T.coulure(al.uniform(0, T.l), ceint + .08, al.uniform(.25, .7), .016, "#5f3d25", .6, g + 8)
    T.voile("#8a7c5c", .24, g + 9, 1.3, .55)
    T.sale(H - .62, H, "#6a573a", .78, g + 10, 2.6)
    T.sale(ceint * .45, ceint * 1.02, "#9a8055", .30, g + 11, 2.2)
    T.rayures(5, g, "#8b8673", .5, .25)


@image("flanc_a", 4, 2.6)
def _(T): _flanc(T, 3)


@image("bout", 2, 2.6)
def _(T): _flanc(T, 29)


@image("toit", 2, 2)
def _(T):
    """Toit d'aluminium peint, blanchi et sale : nervures dans le sens de la pente, rustines de goudron."""
    T.matiere("CorrugatedSteel005", "#b9b5a6", 2.0, 1.3, .2, .6, .4).varier(.10, 5, .9)
    for i in range(4):
        d = T.x - .25 - i * .5
        T.poser(np.abs(d) - .03, None, 1, 2.6, .028)
        T.ombre *= 1 - .35 * np.exp(-((d - .045) / .02) ** 2)
    T.joint(T.y - .02, .014, .7)
    T.rivets(0, .07, 2, .07, .25)
    T.voile("#5d553f", .62, 6, 1.6, .42)
    T.voile("#3f4a2c", .45, 7, 2.6, .58)                                 # mousse dans les creux
    T.poser(T.trait(.5, 1.3, 1.35, 1.25, .16) + .03 * (T.bruit(7, 9, 3) - .5), "#26272a", .9, .8, .03)


@image("rive", 4, .5)
def _(T):
    """Arrondi du toit et baguettes d'angle : aluminium."""
    T.matiere("CorrugatedSteel005", "#cfc39f", 2.0, 1.2, .1, .5, .3)
    T.c *= (1.10 - .22 * T.y / T.h_)[..., None]
    T.poser(.07 - (T.h_ - T.y) + 0 * T.x, None)
    for y in (.05, T.h_ - .05):
        T.poser(np.abs(T.y - y) - .03, "#a9adab", 1, 1.5, .02)
    T.rivets(0, .05, 4, .05, .25, coul="#8a8d8a")
    T.rivets(0, T.h_ - .05, 4, T.h_ - .05, .25, coul="#8a8d8a")
    al = np.random.default_rng(4)
    for _ in range(9):
        T.coulure(al.uniform(0, 4), .07, al.uniform(.15, .4), .018, "#6d4c2e", .6, 5)
    T.voile("#70664a", .5, 8, 2, .5)


@image("dessous", 1, 1)
def _(T): T.matiere("MetalPlates013", "#3b3632", 1.0, 1.2, .3).voile("#5a4a36", .5, 3, 2, .45)


@image("porte_dehors", 1, 2, 96)
def _(T):
    """Porte : même crème, cadre d'aluminium, renfort en bas, trou du hublot laissé au maillage (x 0,25 à 0,75 ; y 0,22 à 0,82)."""
    T.matiere("CorrugatedSteel005", "#d3b983", 2.0, 1.25, .1, .5, .3, dec=(.3, .6)).varier(.08, 2, 1.2)
    T.r += 1.5 * T.bruit(1.2, 5, 2)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, 2 - T.y))
    T.poser(e - .05, "#a7adac", 1, 1.6, .015)
    T.joint(e - .055, .012, .7)
    T.poser(T.rect(.16, .13, .84, .89, .05), "#a7adac", 1, 1.6, .02)
    T.poser(T.rect(.22, .19, .78, .83, .03), "#191b1c", 1, -1.2, .02)
    T.poser(T.rect(.10, 1.02, .90, 1.62, .03), None, 1, -1.5, .03)       # panneau embouti
    T.joint(T.rect(.10, 1.02, .90, 1.62, .03), .014, .6)
    T.poser(T.rect(.06, 1.70, .94, 1.94, .01), "#8d9496", 1, 1.0, .01, .02)
    T.rivets(.10, 1.74, .90, 1.74, .16)
    T.rivets(.10, 1.90, .90, 1.90, .16)
    T.poser(T.rect(.06, .97, .20, 1.16, .02), "#3a3d3f", 1, 2, .015, .02)
    T.texte("07", .56, 1.47, .34, "#7c2c22", .88, .42, 3)
    T.ecailler(e - .05, 7, .45, .05, "#7a4f2e")
    T.ecailler(T.rect(.10, 1.02, .90, 1.62, .03), 8, .36, .04, "#7a4f2e")
    T.c = mel(T.c, hexa("#5a4a34"), .45 * np.exp(-(T.disque(.26, 1.1, .05).clip(0) / .09) ** 2) * T.bruit(6, 3, 3))      # traces de mains
    for x in (.12, .37, .9):
        T.coulure(x, .9, .5, .02, "#70482a", .6, 4)
    T.sale(1.25, 2.0, "#63512f", .75, 6, 3)


@image("porte_dedans", 1, 2, 96)
def _(T):
    T.matiere("Wood049", "#a8733d", 1.0, 1.1, .2, .9, .5, True).varier(.08, 4, 1)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, 2 - T.y))
    T.poser(e - .06, "#7b5230", .8, 1.2, .02)
    T.joint(e - .065, .012, .7)
    T.poser(T.rect(.16, .13, .84, .89, .05), "#6a4426", 1, 1.6, .02)
    T.poser(T.rect(.22, .19, .78, .83, .03), "#191b1c", 1, -1.2, .02)
    T.poser(T.rect(.78, .98, .92, 1.16, .02), "#55595b", 1, 2, .015, .02)
    T.poser(T.trait(.12, 1.30, .88, 1.30, .07), "#73797b", 1, 2.5, .03, .03)       # barre pour bloquer la porte
    for x in (.14, .86):
        T.poser(T.rect(x - .05, 1.21, x + .05, 1.39, .01), "#3c4042", 1, 1.5, .012, .02)
        T.rivet(x, 1.24), T.rivet(x, 1.36)
    T.poser(T.rect(.30, 1.02, .58, 1.20), "#e3dbc2", 1, .6, .005, .015)
    for i in range(4):
        T.poser(T.trait(.33, 1.055 + i * .036, (.55, .50, .54, .44)[i], 1.055 + i * .036, .009), "#4b5b7c", .8)
    T.sale(1.5, 2.0, "#4a3620", .5, 3, 3)


@image("alu", 4, .125)
def _(T):
    """Baguette d'aluminium : cadres de fenêtres, montants."""
    T.matiere("CorrugatedSteel005", "#b9bebd", 2.0, 1.3, .1, .4, .3)
    T.c *= (1.16 - .34 * T.y / T.h_)[..., None]
    T.rivets(0, .062, 4, .062, .5, r=.012)
    T.voile("#6b6450", .4, 3, 3, .55)


@image("caoutchouc", 1, .125)
def _(T): T.matiere("Leather026", "#26282a", .5, 1.1, 0, .6, .3).voile("#6b5d45", .35, 3, 4, .5)


@image("pneu", 2, .25)
def _(T):
    T.matiere("Leather026", "#2b2c2d", .5, 1.2, 0, .5, .3)
    for i in range(32):
        T.poser(T.trait(i / 16, .03, i / 16 + .03, .22, .022), "#141414", .8, -2, .006)
    T.voile("#7a684a", .6, 3, 3, .4)


@image("roue", .8, .8, 96)
def _(T):
    """Roue vue de côté, découpée : pneu, jante crème, cinq écrous."""
    r = np.hypot(T.x - .4, T.y - .4)
    T.matiere("Leather026", "#2f3031", .5, 1.1, 0, .5, .3)
    T.a = (r < .395) * 1.0
    T.r += 3 * lisse(.0, .09, .395 - r)
    T.joint(r - .33, .01, .5)
    T.poser(r - .235, "#cbbf9c", 1, 1.5, .03)
    T.joint(r - .235, .014, .8)
    T.poser(r - .17, None, 1, -3, .05)
    T.poser(r - .075, "#8f9492", 1, 4, .03)
    for i in range(5):
        a = i * 2 * np.pi / 5
        T.rivet(.4 + .115 * np.cos(a), .4 + .115 * np.sin(a), .017, "#6b6a64")
    T.ecailler(r - .235, 3, .55, .05, "#6e4126")
    T.voile("#70603f", .65, 5, 4, .42)


@image("parpaing", 1, .5)
def _(T):
    T.matiere("Concrete044D", "#9b958a", 1.0, 1.25, .2, 1.2, .8).varier(.10, 2, 2)
    for y in (.25,):
        T.joint(T.y - y, .016, .9)
    for x, y0, y1 in ((.5, 0, .25), (.02, .25, .5)):
        T.joint(np.where((T.y > y0) & (T.y < y1), T.x - x, 9), .016, .9)
    for x, y in ((.13, .05), (.33, .05), (.63, .05), (.83, .05), (.15, .30), (.35, .30), (.62, .30), (.82, .30)):
        T.poser(T.rect(x - .07, y, x + .07, y + .15, .02), "#37332d", .95, -3, .015)
    T.ecailler(np.minimum(T.y, .5 - T.y), 3, .4, .05, "#6d675c", "#b8b1a2")
    T.voile("#4d5230", .45, 4, 3, .55)


@image("planche", 2, .25)
def _(T):
    """Planche de bois gris, une seule : marches, jupe, piquets, rives."""
    T.matiere("Wood062", "#8a7355", 1.0, 1.35, .25, 1.2, .8, dec=(0, .2)).varier(.12, 3, 2)
    e = np.minimum(T.y, .25 - T.y)
    T.ecailler(e, 4, .45, .03, "#55432e", "#a8977a")
    T.ombre *= .55 + .45 * lisse(0, .02, e)
    for x in (.08, 1.0, 1.92):
        T.rivet(x, .07, .012, "#4a4540"), T.rivet(x, .18, .012, "#4a4540")
        T.coulure(x, .08, .15, .01, "#3c2c1e", .7)


@image("jupe", 2, .75)
def _(T):
    """Jupe de récupération : planches inégales et tôle ondulée, le bas rongé par la boue."""
    al = np.random.default_rng(8)
    T.matiere("Wood062", "#7d6a4e", 1.0, 1.3, .25, 1.2, .8, True)
    x, i = 0, 0
    while x < 2 - .05:
        l = min((.24, .19, .28, .22)[i % 4], 2 - x)
        m = (T.x >= x) & (T.x < x + l)
        T.c *= np.where(m, al.uniform(.75, 1.22), 1)[..., None]
        T.joint(T.x - x - .006, .014, .95)
        T.rivet(x + l / 2, .08, .013, "#4b443b"), T.coulure(x + l / 2, .09, .3, .012, "#3d2b1c", .7)
        x, i = x + l, i + 1
    m = T.rect(.92, .05, 1.52, .8)
    o = .5 + .5 * np.cos(T.x * 2 * np.pi / .1)
    av, r0 = T.c, T.r.copy()
    T.matiere("MetalPlates013", "#8b7f74", 1.0, 1.3, .55, .7, .5)
    T.c = mel(av, T.c, T.dans(m))
    T.r = np.where(m < 0, 3 * o, r0)
    T.ombre = np.where(m < 0, .78 + .22 * o, T.ombre)
    T.ombre *= 1 - .6 * np.exp(-(np.maximum(m, 0) / .03) ** 2) * (m > 0)
    T.rivets(.95, .10, 1.5, .10, .2)
    T.sale(.15, .75, "#5c4a2f", .9, 5, 3)


@image("auvent", 2, 2)
def _(T):
    """Toile d'auvent : larges rayures moutarde et crème, délavées, poussière et taches d'eau."""
    k = ((T.x / .5) % 1) < .5
    T.matiere("Fabric066", "#e2d5b0", .5, 1.1, 0, 1.0, .6)
    a = T.c
    T.matiere("Fabric066", "#c8862a", .5, 1.1, 0, 1.0, .6)
    T.c = mel(a, T.c, k * 1.0)
    T.ombre *= 1 - .25 * np.exp(-(((T.x / .25 + .5) % 1 - .5) / .05) ** 2)
    T.varier(.10, 4, 1.2)
    T.r += 3 * T.bruit(1.3, 5, 3)
    T.voile("#6f6246", .50, 6, 1.4, .45)
    T.poser(T.rect(1.12, .62, 1.52, .98, .01), "#8a7c5b", .95, 1, .01, .015)          # pièce cousue
    for p in ((1.14, .64, 1.50, .64), (1.14, .96, 1.50, .96), (1.14, .64, 1.14, .96), (1.50, .64, 1.50, .96)):
        n = 9
        for i in range(n):
            t = (i + .3) / n
            T.poser(T.trait(p[0] + (p[2] - p[0]) * t, p[1] + (p[3] - p[1]) * t, p[0] + (p[2] - p[0]) * (t + .05), p[1] + (p[3] - p[1]) * (t + .05), .009), "#2e2a22", .9)


@image("auvent_bord", 2, .25)
def _(T):
    """Lambrequin festonné, découpé."""
    k = ((T.x / .5) % 1) < .5
    T.matiere("Fabric066", "#dccda5", .5, 1.1, 0, 1.0, .6)
    a = T.c
    T.matiere("Fabric066", "#bb7a24", .5, 1.1, 0, 1.0, .6)
    T.c = mel(a, T.c, k * 1.0)
    u = (T.x % .25) - .125
    T.a = (T.y < .14 + .09 * np.sqrt(np.clip(1 - (u / .125) ** 2, 0, 1))) * 1.0
    T.ombre *= .70 + .30 * lisse(0, .08, T.y)
    T.voile("#5f5238", .5, 3, 3, .45)


@image("gaz", 1, 1, 96)
def _(T):
    """Bouteille de gaz déroulée : rouge, cerclage, étiquette de danger, coulures."""
    T.matiere("CorrugatedSteel005", "#b23a2a", 2.0, 1.4, .1, .5, .3).varier(.12, 3, 1.5)
    for y in (.20, .82):
        T.poser(np.abs(T.y - y) - .02, None, 1, 2.2, .015)
        T.ombre *= 1 - .4 * np.exp(-((T.y - y - .03) / .02) ** 2)
    T.poser(T.rect(.28, .34, .62, .62, .02), "#e0d6ba", .95)
    T.poser(np.maximum(np.abs(T.x - .45) * 1.8 + (T.y - .56), T.y - .56) - .0, None)
    d = np.maximum(T.y - .575, np.abs(T.x - .45) * 1.75 - (T.y - .375))
    T.poser(d, "#1b1b1a", 1), T.poser(d + .022, MOUTARDE, 1)
    T.poser(T.trait(.45, .455, .45, .51, .02), "#1b1b1a", 1), T.poser(T.disque(.45, .54, .012), "#1b1b1a", 1)
    T.ecailler(np.minimum(np.abs(T.y - .20), np.abs(T.y - .82)), 4, .42, .05, "#6b3d24", "#c98b7a")
    T.ecailler(1 - T.y, 5, .6, .12, "#6b3d24", "#c98b7a")
    for x in (.1, .5, .75):
        T.coulure(x, .22, .4, .018, "#5a2c1b", .6, 3)
    T.sale(.6, 1.0, "#5c4a2f", .6, 6, 4)


@image("baril", 2, .9)
def _(T):
    """Fût d'acier déroulé : bleu-vert passé, cerclages, rouille."""
    T.matiere("CorrugatedSteel005", "#54727a", 2.0, 1.4, .1, .5, .3).varier(.14, 3, 1.5)
    for y in (.03, .31, .60, .87):
        T.poser(np.abs(T.y - y) - .022, None, 1, 2.6, .018)
        T.ombre *= 1 - .4 * np.exp(-((T.y - y - .035) / .018) ** 2)
    T.voile("#7c4526", .9, 4, 1.8, .52)
    for y in (.31, .60):
        T.ecailler(np.abs(T.y - y) - .01, int(y * 10), .5, .05, "#6b3d24", "#9fb0ae")
    for x in (.2, .7, 1.1, 1.6):
        T.coulure(x, .05, .5, .018, "#5a2f1a", .7, 3)
    T.sale(.6, .9, "#5c4a2f", .7, 6, 4)


@image("eau", .625, .625)
def _(T):
    """Dessus du tonneau : rebord rouillé, eau sombre, une feuille."""
    r = np.hypot(T.x - .3125, T.y - .3125)
    T.matiere("Metal022", "#7a5f4c", .5, 1.2, .6)
    d = r - .27
    T.poser(d, "#26383a", 1, -3, .02)
    T.c = mel(T.c, hexa("#7f9a9c"), T.dans(d) * lisse(.02, .28, T.x + .3 * (T.bruit(3, 3, 3) - .5)) * lisse(.34, .12, T.y) * .7)
    T.poser(T.trait(.24, .38, .33, .42, .035), "#a06a2a", 1, 1, .01, .01)


@image("buches", 1, .75)
def _(T):
    """Bois de chauffe empilé, vu par les bouts."""
    al = np.random.default_rng(4)
    T.c[:] = hexa("#17120d")
    rang = 0
    y = .67
    while y > .03:
        x = -.02 + .06 * (rang % 2)
        while x < 1.02:
            q = al.uniform(.050, .074)
            c = hexa(("#c59a63", "#b5834b", "#d0aa78", "#a8763f")[al.integers(4)])
            cy = y + al.uniform(-.012, .012)
            for dx in (-1, 0, 1):
                r = np.hypot(T.x - x - q - dx, T.y - cy)
                T.poser(r - q, "#4b3524", 1, 2, .01)
                T.poser(r - q + .010, c, 1)
                T.c = np.where((r < q - .012)[..., None], T.c * (.84 + .22 * (np.cos(r * 320) > 0))[..., None], T.c)
                T.joint(np.where(r < q * .8, (T.x - x - q - dx) * np.cos(x * 9) + (T.y - cy) * np.sin(x * 9), 9), .006, .6)
            x += 2 * q + .004
        y -= .122
        rang += 1
    T.voile("#3a2c1c", .4, 5, 4, .5)


@image("acier", 2, .25)
def _(T):
    """Acier peint en gris sombre : timon, châssis, poteaux."""
    T.matiere("MetalPlates013", "#5d6466", 1.0, 1.3, .3, .7, .5)
    e = np.minimum(T.y, .25 - T.y)
    T.c *= (1.12 - .3 * T.y / T.h_)[..., None]
    T.ecailler(e, 3, .5, .035, "#7a4628", "#9aa19f")
    T.voile("#6b4327", .55, 5, 4, .52)


@image("galva", 2, .125)
def _(T):
    """Tube galvanisé : poteaux et lisses de la clôture."""
    T.matiere("CorrugatedSteel005", "#a3aaab", 1.0, 1.5, .1, .5, .3)
    T.c *= (1.20 - .55 * np.abs(T.y / T.h_ - .35))[..., None]
    T.voile("#74492c", .55, 5, 3, .55)
    T.voile("#5d5c4c", .35, 6, 5, .5)


@image("rustine", 1, .75, 96)
def _(T):
    """Plaque de tôle rapportée, vissée de travers."""
    T.matiere("Metal022", "#8d7a6a", 1.5, 1.2, .8, .8, .6)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, .75 - T.y))
    T.ombre *= .55 + .45 * lisse(0, .02, e)
    for y in (.06, .69):
        T.rivets(.04, y, .96, y, .18, r=.02, coul="#6f6b64")
    for x in (.14, .50, .86):
        T.coulure(x, .08, .4, .02, "#5b3118", .7, 2)


@image("contreplaque", 1, .75, 96)
def _(T):
    T.matiere("Wood049", "#b08a55", 1.0, 1.2, .25, .9, .5)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, .75 - T.y))
    T.ombre *= .55 + .45 * lisse(0, .025, e)
    for y in (.06, .69):
        T.rivets(.02, y, .98, y, .3, r=.014, coul="#55514a")
    T.texte("SEC", .5, .47, .22, "#3b3124", .75, .45, 5)
    T.voile("#4a3a26", .6, 4, 3, .45)
    T.sale(.35, .75, "#4a3a26", .6, 3, 4)


@image("impacts", .5, .5)
def _(T):
    """Trois impacts de balles, découpés."""
    T.matiere("Metal022", "#6b5a4c", .5, 1.2, .5)
    T.a[:] = 0
    for x, y, r in ((.13, .17, .035), (.33, .11, .028), (.30, .36, .038)):
        d = T.disque(x, y, r * 1.9) + .018 * (T.bruit(18, int(x * 99), 2) - .5)
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.c = mel(T.c, hexa("#b9b3a2"), T.dans(T.disque(x, y, r * 1.5)) * .8)
        T.poser(T.disque(x, y, r), "#0d0c0b", 1, -4, .01)


ALPHA.add("impacts")


@image("antenne", 1, .5)
def _(T):
    """Râteau d'antenne, découpé."""
    T.matiere("CorrugatedSteel005", "#a9aeae", 1, 1.3, .1)
    a = np.abs(T.y - .25) - .012
    for i, x in enumerate(np.linspace(.06, .94, 9)):
        h = .22 - .012 * i
        a = np.minimum(a, np.maximum(np.abs(T.x - x) - .008, np.abs(T.y - .25) - h))
    T.a = (a < 0) * 1.0


@image("lanterneau", .5, .5)
def _(T):
    T.matiere("Plastic010", "#cfc9b4", .5, 1.2, 0)
    e = np.minimum(np.minimum(T.x, .5 - T.x), np.minimum(T.y, .5 - T.y))
    T.poser(.06 - e, None), T.joint(e - .06, .012, .6)
    T.voile("#564e39", .6, 3, 4, .42)


# ================================================================================================ fenêtre
@image("store", 2, 1, 96)
def _(T):
    """Toile du store : lin rouge passé, deux bandes crème, plis et couture du bas."""
    T.matiere("Fabric066", "#b5452f", .5, 1.15, 0, 1.1, .7).varier(.07, 3, 1.5)
    for y in (.70, .80):
        T.poser(np.abs(T.y - y) - (.028 if y == .70 else .012), "#e2d2a8", .92)
    T.r += 1.6 * np.sin(T.y * 31) * T.bruit(.8, 5, 2)
    T.c *= (.84 + .26 * lisse(0, .4, T.y))[..., None]
    T.joint(T.y - .93, .01, .6)
    for i in range(50):
        T.poser(T.trait(i / 25 + .006, .925, i / 25 + .024, .925, .007), "#f0d9b0", .8)
    T.voile("#6b2b1e", .35, 7, 1.6, .5)
    T.voile("#3f2418", .5, 8, 2.2, .68)


@image("store_dos", 2, 1)
def _(T):
    """Le même vu de dehors : doublure claire, passée au soleil."""
    T.matiere("Fabric066", "#c9a98a", .5, 1.1, 0, .9, .6).varier(.08, 4, 1.5)
    for y in (.70, .80):
        T.poser(np.abs(T.y - y) - (.028 if y == .70 else .012), "#dccba6", .7)
    T.voile("#8a5b45", .45, 7, 1.6, .45)


@image("fenetre_loin", 2, 1, 32)
def _(T):
    """Fenêtre vue de loin : verre sombre, store à demi baissé, cadre clair."""
    T.c[:] = hexa("#39474a")
    T.c = mel(T.c, hexa("#9fb6b8"), lisse(.16, .10, np.abs(T.x * .5 + T.y - .8)) * .5)
    T.poser(T.y - .42, "#b79078", 1)
    e = np.minimum(np.minimum(T.x, 2 - T.x), np.minimum(T.y, 1 - T.y))
    T.poser(e - .07, "#b9bebd", 1)


@image("bois_trim", 2, .125)
def _(T):
    """Baguette de bois verni : encadrements, plinthes, tringles."""
    T.matiere("Wood026", "#775236", 1.0, 1.15, .2, .8, .5)
    e = np.minimum(T.y, .125 - T.y)
    T.r += 2 * lisse(0, .03, e)
    T.ombre *= .62 + .38 * lisse(0, .018, e)


@image("rideau", .5, 1.25, 96)
def _(T):
    """Rideau à fleurs simples, plis tombants ; bas découpé."""
    T.matiere("Fabric066", "#e0d2a9", .5, 1.1, 0, .9, .6)
    for i in range(4):
        for j in range(9):
            x, y = (.0625 + i * .125 + (j % 2) * .0625) % .5, .08 + j * .14
            for a in range(5):
                T.poser(T.disque(x + .019 * np.cos(a * 1.257), y + .019 * np.sin(a * 1.257), .012), "#a83c2c", .85)
            T.poser(T.disque(x, y, .010), MOUTARDE, 1)
            T.poser(T.trait(x + .015, y + .02, x + .035, y + .055, .008), "#4c6a3a", .8)
    o = .5 + .5 * np.cos(T.x * 2 * np.pi / .125)
    T.r += 4 * o
    T.ombre *= .66 + .34 * o
    T.a = (T.y < 1.215 + .02 * np.cos(T.x * 2 * np.pi / .125)) * 1.0
    T.voile("#8b7145", .45, 3, 2, .5)


@image("verre", 2, 1)
def _(T):
    """Vitre : teinte légère, reflet en biais, poussière dans les coins. L'opacité est dans l'image."""
    T.c[:] = hexa("#9fb9bb")
    q, t = T.bruit(2, 3, 4), T.x * .5 + T.y
    a = .07 + .03 * q
    for m, l, k in ((.52, .085, .22), (.70, .022, .17), (1.45, .05, .16)):
        r = lisse(l + .012, l - .012, np.abs(t - m))
        T.c = mel(T.c, hexa("#eef5f5"), r)
        a = np.maximum(a, k * r)
    e = np.minimum(np.minimum(T.x, 2 - T.x), np.minimum(T.y, 1 - T.y))
    p = np.clip(lisse(.16, 0, e) * .6 + lisse(.72, 1, T.y) * .35, 0, 1) * (.3 + .9 * q)
    T.c = mel(T.c, hexa("#a5977a"), np.clip(p * 1.4, 0, 1))
    T.a = np.maximum(a, np.clip(.62 * p, 0, .5))


# ================================================================================================ dedans
@image("mur", 2, 2.5)
def _(T):
    """Lambris brun éteint, lames verticales ; cimaise à hauteur de hanche, peinture ivoire dessous. Des années d'usage : auréoles, rayures, traces de mains, bas noirci."""
    T.matiere("Wood049", "#7d5d3e", 1.0, 1.25, .2, .9, .6, True)
    al = np.random.default_rng(5)
    for i in range(16):
        l = (T.x >= i / 8) & (T.x < (i + 1) / 8)
        T.c *= np.where(l, al.uniform(.80, 1.12), 1)[..., None]
        T.joint(T.x - i / 8 - .005, .011, .85)
    l = (T.x >= 11 / 8) & (T.x < 12 / 8)                                 # une lame remplacée par une planche claire
    T.c = np.where(l[..., None], T.c * np.array([1.16, 1.16, 1.18]), T.c)
    bas = T.y > 1.62
    av = T.c
    T.matiere("Wood049", "#b9ab86", 1.0, 1.0, 0, .7, .4, True)
    T.c = mel(av, T.c * np.clip(av.mean(-1, keepdims=True) / .36, .8, 1.15), bas * 1.0)
    T.voile("#33251a", .55, 6, 1.5, .50)                                 # humidité
    T.voile("#a58a63", .30, 16, 2.6, .58)
    for x, y, r in ((.52, .46, .20), (1.62, .95, .15)):                  # auréoles : bord plus sombre
        d = T.disque(x, y, r) + .07 * (T.bruit(4, 21, 3) - .5)
        T.c = mel(T.c, hexa("#4a3320"), .38 * T.dans(d, 2) + .30 * np.exp(-(d / .012) ** 2))
    for x in (.3, .95, 1.7):
        T.coulure(x, .06, al.uniform(.5, 1.1), .035, "#3d2b1b", .55, 8)
    T.ecailler(np.where(bas, np.minimum(np.abs(T.y - 1.67), 2.38 - T.y), 9), 12, .50, .12, "#6b4e33", "#8f7f60")
    T.poser(np.abs(T.y - 1.62) - .045, "#5d4029", 1, 2.6, .025, .02)
    T.poser(2.38 - T.y, "#46311f", 1, 2.2, .02)
    T.poser(T.y - .05, "#5d4029", 1, 2.0, .02, .03)
    T.rayures(9, 6, "#b79c74", .55, .35), T.rayures(8, 7, "#2b1d12", .6, .3)
    T.c = mel(T.c, hexa("#3a2a1b"), .40 * np.exp(-((T.y - 1.45) / .16) ** 2) * lisse(.45, .8, T.bruit(2.2, 9, 3)))      # traces de mains
    T.ombre *= (.66 + .34 * lisse(0, .34, T.y)) * (.62 + .38 * lisse(2.5, 1.95, T.y))
    T.sale(1.80, 2.5, "#3b2c1c", .72, 7, 3)


@image("plafond", 2, 1)
def _(T):
    T.matiere("Wood049", "#e3d8b8", 1.0, .9, 0, .6, .4)
    for i in range(6):
        T.joint(T.y - i / 6 - .006, .010, .5)
    T.voile("#b08d58", .40, 3, 1.3, .50)
    T.rivets(0, .083, 2, .083, 1, r=.01)


@image("lino", 2, 2)
def _(T):
    """Linoléum uni, fatigué : gris vert, usé au passage, déchiré sur la vieille planche ; une soudure tous les deux blocs."""
    T.matiere("Concrete034", "#6f7464", 2.0, 1.35, .1, .5, .3).varier(.10, 3, 1.2)
    T.c *= (1 + .10 * (T.bruit(26, 8, 2) - .5))[..., None]               # moucheté
    T.voile("#99967f", .55, 5, 1.0, .50)                                 # le passage l'a poli
    T.voile("#33301f", .55, 4, 2.0, .50)
    T.voile("#4b3722", .45, 9, 3.4, .60)
    T.joint(T.x - .03, .010, .7)
    for x, y, r in ((1.35, .55, .15), (.42, 1.52, .11)):
        d = T.disque(x, y, r) + .16 * (T.bruit(5, int(r * 99), 4) - .5)
        av = T.c
        T.matiere("Wood062", "#5c4a36", 1.0, 1.3, .25, 1.0, .7)
        T.joint(np.where(d < 0, (T.y * 6 % 1 - .5) / 6, 9), .010, .8)
        T.c = mel(av, T.c, T.dans(d))
        T.joint(d, .016, .7)
    T.rayures(16, 6, "#a8a58c", .45, .5), T.rayures(12, 9, "#24211a", .5, .25)


@image("tapis", 3, 1, 96)
def _(T):
    """Tapis de passage : rouge profond, losanges crème et moutarde, franges."""
    T.matiere("Fabric061", "#8e2f28", .5, 1.15, 0, 1.0, .7)
    e = np.minimum(np.minimum(T.x - .08, 2.92 - T.x), np.minimum(T.y, 1 - T.y))
    T.poser(np.abs(e - .09) - .022, "#e0cc98", .95)
    T.poser(np.abs(e - .15) - .012, MOUTARDE, .95)
    for k in range(5):
        x = .5 + k * .5
        d = np.abs(T.x - x) + np.abs(T.y - .5)
        T.poser(d - .24, "#e0cc98", .95), T.poser(d - .195, "#274f52", .97), T.poser(d - .11, MOUTARDE, .95), T.poser(d - .06, "#8e2f28", 1)
    f = (T.x < .08) | (T.x > 2.92)
    T.c = np.where(f[..., None], hexa("#cbb98e") * (.55 + .5 * (np.cos(T.y * 2 * np.pi / .05) > -.3))[..., None], T.c)
    T.voile("#4a3424", .45, 3, 1.5, .48)


@image("cuisine", 2, .9, 96)
def _(T):
    """Meubles bas de la cuisine : trois portes et un four, vert d'eau usé, poignées d'acier."""
    T.matiere("Wood049", "#5f8f84", 1.0, .8, 0, .7, .4, True).varier(.07, 3, 1.5)
    T.poser(.80 - T.y, "#26231f", 1, -2, .01)
    for x0, x1 in ((.02, .50), (.52, 1.00)):
        T.joint(T.rect(x0, .04, x1, .78, .01), .012, .85)
        T.poser(T.rect(x0 + .07, .11, x1 - .07, .71, .01), None, 1, -1.8, .02)
        T.joint(T.rect(x0 + .07, .11, x1 - .07, .71, .01), .010, .5)
    for x in (.44, .58):
        T.poser(T.trait(x, .14, x, .30, .022), "#c0c3c0", 1, 2.5, .01, .02)
    # four
    d = T.rect(1.03, .03, 1.97, .78, .02)
    T.poser(d, "#d9d2bd", 1, 1.5, .02)
    T.joint(d, .012, .8)
    for i in range(4):
        T.poser(T.disque(1.20 + i * .17, .105, .036), "#2c2c2b", 1, 3, .015, .015)
        T.poser(T.trait(1.20 + i * .17, .105, 1.20 + i * .17, .075, .010), "#dddddd", 1)
    T.poser(T.rect(1.10, .24, 1.90, .68, .03), "#4c4a44", 1, -1, .01)
    T.poser(T.rect(1.15, .29, 1.85, .63, .02), "#17181a", 1, -1, .01)
    T.c = mel(T.c, hexa("#59503a"), .5 * T.dans(T.rect(1.15, .29, 1.85, .63, .02)) * T.bruit(5, 4, 4))
    T.poser(T.trait(1.12, .205, 1.88, .205, .028), "#c0c3c0", 1, 3, .012, .03)
    e = np.minimum.reduce([np.abs(T.rect(.02, .04, .50, .78)), np.abs(T.rect(.52, .04, 1.00, .78))])
    T.ecailler(e, 5, .42, .03, "#8a6a42", "#c9cdb6")
    T.voile("#3a3a2a", .35, 6, 2.2, .5)
    T.sale(.5, .9, "#3f3424", .55, 7, 4)


@image("plan_travail", 2, .68, 96)
def _(T):
    """Plan de travail vu de dessus : évier d'inox à gauche, réchaud à droite, planche à pain."""
    T.matiere("Wood026", "#a9713c", 1.0, 1.15, .2, .8, .5)
    for i in range(5):
        T.joint(T.y - .13 * i - .03, .008, .5)
    d = T.rect(.12, .10, .86, .58, .05)
    T.ombre *= 1 - .5 * np.exp(-(np.maximum(d, 0) / .03) ** 2) * (d > 0)
    av = T.c
    T.matiere("CorrugatedSteel005", "#b4babb", 1.0, 1.3, .1, .4, .3)
    T.c = mel(av, T.c, T.dans(d))
    q = T.rect(.20, .16, .66, .52, .06)
    T.poser(q, "#767d80", 1, -5, .05)
    T.c *= (1 - .35 * T.dans(q) * lisse(.52, .16, T.y))[..., None]
    T.poser(T.disque(.43, .36, .035), "#2b2e30", 1, -2, .01)
    for i in range(4):
        T.joint(np.where(d < -.02, np.where(T.x > .70, T.y - .2 - i * .085, 9), 9), .010, .45)
    T.poser(T.trait(.43, .125, .43, .27, .035), "#d5dadb", 1, 5, .016, .035)
    d = T.rect(1.06, .06, 1.90, .62, .03)
    T.poser(d, "#d9d2bd", 1, 2, .02, .02)
    for x, y in ((1.28, .21), (1.68, .21), (1.28, .47), (1.68, .47)):
        T.poser(T.disque(x, y, .115), "#2b2a28", 1, 1, .02)
        T.joint(T.disque(x, y, .075), .010, .8)
        T.poser(T.disque(x, y, .045), "#74685a", 1, 3, .02)
        for a in range(4):
            c, s = np.cos(a * np.pi / 2), np.sin(a * np.pi / 2)
            T.poser(T.trait(x + .05 * c, y + .05 * s, x + .13 * c, y + .13 * s, .016), "#111111", 1, 4, .006)
    T.voile("#4f3a22", .5, 5, 3, .52)


@image("frigo", .875, 1.75, 96)
def _(T):
    """Réfrigérateur ancien : deux portes crème arrondies, aimants, papier, photo."""
    l, h = T.l, T.h_
    T.matiere("CorrugatedSteel005", "#dcd3b6", 2.0, 1.2, .1, .4, .3)
    for d in (T.rect(.02, .03, l - .02, .50, .05), T.rect(.02, .53, l - .02, h - .10, .05)):
        T.r += 3 * lisse(0, -.05, d)
        T.joint(d, .014, .9)
        T.ecailler(d, 4, .36, .03, "#7b5234")
    T.poser(h - .08 - T.y, "#2a2826", 1)
    for y0, y1 in ((.28, .44), (.60, .88)):
        T.poser(T.trait(.10, y0, .10, y1, .035), "#c3c8c8", 1, 4, .016, .03)
    for x0, y0, x1, y1, c in ((.34, .66, .58, .96, "#e9e2cc"), (.60, .72, .76, .86, "#7f98a0"), (.42, .14, .66, .30, "#e4cf8b")):
        T.poser(T.rect(x0, y0, x1, y1), c, 1, .6, .005, .012)
    T.poser(T.rect(.615, .735, .745, .80), "#b9cdd2", 1), T.poser(T.rect(.615, .80, .745, .845), "#58703f", 1), T.poser(T.rect(.66, .77, .70, .83), "#7c3a2c", 1)
    for i in range(6):
        T.poser(T.trait(.37, .705 + i * .04, .55 - .03 * (i % 3), .705 + i * .04, .009), "#3a465e", .8)
    for i in range(3):
        T.poser(T.trait(.45, .18 + i * .035, .63 - .03 * i, .18 + i * .035, .009), "#6b2c22", .8)
    for x, y, c in ((.46, .675, ROUGE), (.68, .735, PETROLE), (.54, .155, MOUTARDE)):
        T.poser(T.disque(x, y, .018), c, 1, 2, .012, .01)
    T.sale(1.1, h, "#6a5638", .5, 6, 4)
    T.voile("#8b7447", .35, 7, 2, .5)


@image("couverture", 2, 1, 96)
def _(T):
    """Plaid de laine à carreaux, rouge et pétrole ; coin du drap replié à gauche."""
    T.matiere("Fabric061", "#8c342a", .5, 1.1, 0, 1.0, .6)
    a = lisse(.0, .01, .10 - np.abs((T.x % .5) - .25)) * .55
    b = lisse(.0, .01, .10 - np.abs((T.y % .5) - .25)) * .55
    T.c = mel(mel(T.c, hexa("#234a4c"), a), hexa("#234a4c"), b)
    for v in (T.x, T.y):
        T.poser(np.abs((v % .5) - .02) - .008, "#dcc88f", .8)
        T.poser(np.abs((v % .5) - .25) - .006, "#d0a23a", .7)
    T.r += 6 * T.bruit(1.6, 3, 3)
    T.ombre *= .78 + .30 * T.bruit(1.6, 3, 3)
    T.poser(T.x - .55, "#e2d9c0", 1, 3, .03)
    T.joint(T.x - .56, .025, .6)
    T.c = np.where((T.x < .55)[..., None], T.c * (.86 + .22 * T.bruit(3, 6, 3))[..., None], T.c)
    T.voile("#3c2a1e", .30, 8, 2, .5)


@image("oreiller", .75, .5, 96)
def _(T):
    T.matiere("Fabric066", "#e6dfc9", .5, 1.0, 0, .7, .4)
    d = T.rect(0, 0, .75, .5, .1)
    T.r += 7 * lisse(0, -.14, d)
    T.ombre *= (.62 + .38 * lisse(.01, -.07, d)) * (.88 + .18 * T.bruit(3, 3, 3))
    for i in range(6):
        T.poser(np.abs(T.y - .08 - i * .07) - .006, "#7b98a0", .55)


@image("lit_cote", 2, .5, 96)
def _(T):
    """Flanc du lit : matelas en haut, tiroirs de bois dessous."""
    T.matiere("Wood026", "#99683a", 1.0, 1.15, .2, .8, .5)
    T.poser(T.y - .15, "#cfc3a4", 1, 3, .05)
    T.ombre *= 1 - .45 * np.exp(-((T.y - .16) / .02) ** 2)
    for x0, x1 in ((.04, .98), (1.02, 1.96)):
        d = T.rect(x0, .20, x1, .46, .01)
        T.joint(d, .012, .85)
        T.poser(T.trait((x0 + x1) / 2 - .09, .30, (x0 + x1) / 2 + .09, .30, .025), "#b6b09c", 1, 3, .01, .02)
    T.sale(.3, .5, "#3b2a18", .5, 4, 4)


@image("livres", 1, .3, 96)
def _(T):
    """Rangée de livres et de boîtes de conserve, vue de face, découpée en haut."""
    al = np.random.default_rng(11)
    T.c[:] = hexa("#1a1510")
    T.a[:] = 0
    x = .01
    for c in ("#8b2f28", "#d8caa0", "#2f5f5d", "#c8932d", "#5a3a28", "#d8caa0", "#35506a", "#8b2f28", "#6d7a45"):
        l, h = al.uniform(.045, .075), al.uniform(.20, .28)
        d = T.rect(x, .30 - h, x + l, .31, .004)
        T.poser(d, c, 1, 2, .015)
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.joint(d, .007, .7)
        for y in (.30 - h + .03, .27):
            T.poser(np.maximum(d, np.abs(T.y - y) - .006), "#e2cf98", .8)
        x += l
    for c, h in (("#a5392c", .15), ("#d9a032", .15), ("#4f7f4a", .17)):
        d = T.rect(x + .02, .30 - h, x + .115, .31, .01)
        u = (T.x - x - .0675) / .0475
        T.poser(d, "#b9bcb8", 1)
        T.poser(np.maximum(d, np.abs(T.y - .30 + h / 2) - h / 2 + .025), c, 1)
        T.poser(T.disque(x + .0675, .30 - h / 2, .025), "#efe6cc", 1)
        T.ombre *= np.where(d < 0, .55 + .55 * np.sqrt(np.clip(1 - (u + .25) ** 2, 0, 1)), 1)
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        x += .125
    T.voile("#4b3a24", .35, 4, 6, .5)


ALPHA.add("livres")


@image("papiers", 1, .75, 96)
def _(T):
    """Carte de la région punaisée, photo et note : découpés."""
    T.a[:] = 0
    d = T.rect(.03, .05, .66, .60)
    T.poser(d, "#dfd2a6", 1)
    q = T.bruit(2.3, 5, 4)
    T.c = np.where(((d < 0) & (q > .56))[..., None], hexa("#9fb387"), T.c)
    T.c = np.where(((d < 0) & (q < .36))[..., None], hexa("#8fb4bd"), T.c)
    for p in ((.06, .5, .25, .33), (.25, .33, .42, .36), (.42, .36, .62, .12), (.25, .33, .22, .08)):
        T.poser(np.maximum(T.trait(*p, .012), d), "#7b3327", 1)
    T.poser(np.abs(T.disque(.42, .36, .05)) - .007, ROUGE, 1)
    for x in (.24, .45):
        T.joint(np.where(d < 0, T.x - x, 9), .008, .35)
    T.joint(np.where(d < 0, T.y - .32, 9), .008, .35)
    e = T.rect(.71, .08, .95, .32)
    T.poser(e, "#eee6d2", 1), T.poser(T.rect(.73, .10, .93, .26), "#7e99a1", 1), T.poser(T.rect(.73, .19, .93, .26), "#5d6f42", 1)
    T.poser(T.rect(.80, .15, .83, .24), "#3c2f28", 1), T.poser(T.rect(.84, .16, .87, .24), "#8c3a2d", 1)
    f = T.rect(.70, .40, .92, .68)
    T.poser(f, "#e9dfc3", 1)
    for i in range(6):
        T.poser(T.trait(.73, .46 + i * .035, .89 - .04 * (i % 2), .46 + i * .035, .009), "#3a465e", .8)
    T.a = np.maximum.reduce([(d < 0), (e < 0), (f < 0)]) * 1.0
    for x, y in ((.05, .07), (.64, .07), (.83, .09), (.81, .42)):
        T.poser(T.disque(x, y, .016), ROUGE, 1, 2, .01)
    T.voile("#7c6238", .35, 7, 3, .5)


ALPHA.add("papiers")


@image("veste", .75, 1.1, 96)
def _(T):
    """Veste kaki et sac accrochés aux patères, découpés."""
    T.matiere("Fabric066", "#6b6a42", .5, 1.15, 0, 1.0, .6)
    u = np.abs(T.x - .34)
    corps = (T.y > .12) & (u < .20 + .05 * T.y) & (T.y < .98)
    epaule = (T.y > .08 + u * .45) & (u < .30)
    manche = (u > .18) & (u < .30 + .02 * np.sin(T.y * 9)) & (T.y > .2) & (T.y < .86)
    T.a = ((corps & epaule) | (manche & epaule) | ((u < .05) & (T.y > .03) & (T.y < .2))) * 1.0
    T.r += 5 * T.bruit(3.5, 3, 3, 1.4)
    T.ombre *= .70 + .42 * T.bruit(3.5, 3, 3, 1.4)
    T.joint(np.where(T.y > .12, T.x - .34, 9), .012, .8)
    T.joint(np.where(T.y > .22, u - .185, 9), .012, .6)
    for y in (.40, .66):
        for s in (-1, 1):
            T.joint(T.rect(.34 + s * .11 - .06, y, .34 + s * .11 + .06, y + .15, .01), .010, .7)
    for i in range(5):
        T.poser(T.disque(.355, .2 + i * .15, .010), "#2b2a20", 1, 2, .006)
    d = T.rect(.58, .22, .73, .62, .04)
    k = (d < 0) | (np.abs(T.disque(.655, .2, .07)) < .012)
    T.c = np.where(k[..., None], hexa("#7a4a2a") * (.7 + .5 * T.bruit(6, 6, 3))[..., None], T.c)
    T.a = np.maximum(T.a, k * 1.0)
    T.joint(np.where(d < .01, T.y - .36, 9), .012, .8)
    T.poser(T.rect(.635, .34, .675, .40), "#c5a55a", 1)


@image("radio", .5, .25, 96)
def _(T):
    """Poste de radio de table, cadran allumé."""
    T.matiere("Wood026", "#7d4b28", .5, 1.1, .2)
    T.poser(T.rect(.02, .03, .48, .22, .02), "#c9b98f", 1, 1, .01)
    for i in range(9):
        T.poser(T.trait(.05 + i * .02, .05, .05 + i * .02, .20, .008), "#3c3021", .9)
    T.poser(T.rect(.26, .05, .45, .12, .01), "#f0c35a", 1)
    for i in range(7):
        T.poser(T.trait(.28 + i * .025, .065, .28 + i * .025, .09, .006), "#5b2d16", 1)
    T.poser(T.trait(.37, .055, .37, .115, .008), ROUGE, 1)
    for x in (.30, .41):
        T.poser(T.disque(x, .17, .024), "#3a2a1c", 1, 3, .012)


@image("lampe", .5, .5)
def _(T):
    """Plafonnier : verre laiteux allumé, cercle de laiton."""
    r = np.hypot(T.x - .25, T.y - .25)
    T.c = mel(np.ones_like(T.c) * hexa("#fff0c4"), hexa("#f3bd62"), lisse(.05, .25, r))
    T.poser(.215 - r, "#a87d38", 1, 2, .02)


@image("lueur", .125, .125)
def _(T): T.c[:] = hexa("#ffdf9a")


@image("email", .5, .5)
def _(T):
    """Émail bleu : bouilloire, mugs, seau."""
    T.matiere("CorrugatedSteel005", "#3d6f86", 1.0, 1.3, .1, .5, .3)
    T.poser(.03 - T.y, "#1e2f38", 1)
    T.c *= (1.2 - .45 * np.abs(T.x / T.l - .35) * 2)[..., None]
    T.ecailler(np.minimum(T.y, T.h_ - T.y), 3, .5, .03, "#241f1c", "#c8d3d2")


@image("jerrican", .5, .5)
def _(T):
    T.matiere("CorrugatedSteel005", "#5f6a3c", 1.0, 1.3, .1, .5, .3)
    for p in ((.1, .1, .4, .4), (.4, .1, .1, .4)):
        T.poser(T.trait(*p, .045), None, 1, -3, .02)
        T.joint(T.trait(*p, .045), .010, .5)
    e = np.minimum(np.minimum(T.x, .5 - T.x), np.minimum(T.y, .5 - T.y))
    T.ecailler(e, 4, .55, .04, "#6d4127", "#a7aa8c")
    T.sale(.25, .5, "#5c4a2f", .6, 5, 5)


@image("sombre", .25, .25)
def _(T): T.matiere("Concrete044D", "#221e1a", .5, 1.1, .1)


# ================================================================================================ clôture
def _maille(T, g, fil=.011, pas=.125, coul="#949c9a"):
    """Grillage simple torsion : losanges, fils qui passent l'un sur l'autre, rouille vers le bas."""
    T.matiere("CorrugatedSteel005", coul, 1.0, 1.4, .1, .5, .3)
    a, b = (T.x + T.y) / pas, (T.x - T.y) / pas
    da, db = np.abs((a + .5) % 1 - .5) * pas / 1.414, np.abs((b + .5) % 1 - .5) * pas / 1.414
    T.a = ((da < fil) | (db < fil)) * 1.0
    dessus = (np.floor(a) + np.floor(b)) % 2 < 1
    d = np.where(dessus, np.where(da < fil, da, db), np.where(db < fil, db, da))
    T.c = T.c * .35 + hexa(coul) * .65
    T.ombre *= 1.12 - .42 * np.clip(d / fil, 0, 1) ** 2                  # fil rond : clair au milieu, sombre aux bords
    T.ombre *= np.where((da < fil) & (db < fil) & (d > fil * .6), .8, 1)
    return da, db


@image("grillage", 2, 3)
def _(T):
    """Deux blocs de large, trois de haut ; la teinte et la rouille changent d'un endroit à l'autre."""
    _maille(T, 3)
    T.voile("#8a5a3a", .55, 4, 1.4, .54)
    T.sale(2.2, 3.0, "#73593c", .5, 6, 2)
    for y in (.03, 1.5):                                                 # fil de tension
        d = np.abs(T.y - y) - .012
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.poser(d, "#8d9391", 1, 2, .01)
        for i in range(6):
            x = (i + .5) / 3
            m = T.rect(x - .018, y - .03, x + .018, y + .03, .01)
            T.a = np.maximum(T.a, (m < 0) * 1.0)
            T.poser(m, "#6f4b31", 1, 3, .01)


@image("grillage_trou", 2, 1.5)
def _(T):
    """Bas de panneau abîmé, recousu au fil de fer et bouché d'une tôle."""
    _maille(T, 9)
    T.voile("#8a5a3a", .6, 7, 1.4, .46)
    q = T.disque(1.25, .95, .42) + .10 * (T.bruit(4, 8, 3) - .5)
    T.a = np.where(q < 0, 0, T.a)
    m = T.rect(.80, .62, 1.72, 1.34, .01) + .02 * np.sin(T.x * 9)
    av = T.c
    T.matiere("Metal022", "#8a7868", 1.5, 1.2, .8, .8, .6)
    T.c = mel(av, T.c, T.dans(m))
    o = .5 + .5 * np.cos(T.x * 2 * np.pi / .115)
    T.r = np.where(m < 0, 3 * o, T.r)
    T.ombre *= np.where(m < 0, .78 + .25 * o, 1)
    T.a = np.maximum(T.a, (m < 0) * 1.0)
    for x, y in ((.84, .68), (1.66, .68), (.84, 1.28), (1.66, 1.28), (1.25, .68)):
        for s in (-.02, .02):
            d = T.trait(x - .05, y + s - .02, x + .05, y + s + .02, .014)
            T.a = np.maximum(T.a, (d < 0) * 1.0)
            T.poser(d, "#c9ccc8", 1, 3, .006)


@image("grillage_loin", 2, 1.5, 32)
def _(T):
    """Vu de loin : moins de fils, plus gros, même part de jour."""
    _maille(T, 3, .020, .25, "#9b9f9a")
    T.voile("#7d5434", .6, 4, 1.4, .45)
    T.a *= T.y > .2
    for y in (.03, .11, .2):                                             # les deux barbelés, la lisse du haut
        d = np.abs(T.y - y) - (.014 if y < .2 else .026)
        T.a = np.maximum(T.a, (d < 0) * 1.0)
        T.poser(d, "#82796c" if y < .2 else "#aab0ae", 1)


@image("barbele", 2, .125)
def _(T):
    """Un rang de barbelé, serré dans son image."""
    T.matiere("CorrugatedSteel005", "#9a958b", 1.0, 1.3, .1)
    d = np.abs(T.y - .0625 - .008 * np.sin(T.x * 40)) - .010
    for i in range(12):
        x = (i + .5) / 6
        for s in (-1, 1):
            d = np.minimum(d, T.trait(x - .028 * s, .006, x + .028 * s, .119, .013))
    T.a = (d < 0) * 1.0
    T.voile("#7b4527", .85, 3, 3, .42)


@image("panneau_danger", .5, .4, 96)
def _(T):
    """Écriteau : main barrée, sans texte."""
    T.matiere("CorrugatedSteel005", "#d8b23a", 1, 1.2, .1)
    e = np.minimum(np.minimum(T.x, .5 - T.x), np.minimum(T.y, .4 - T.y))
    T.poser(np.abs(e - .025) - .008, "#1d1c1a", 1)
    for i, h in enumerate((.10, .13, .135, .115)):
        T.poser(T.trait(.195 + i * .035, .21, .195 + i * .035, .21 - h * .9, .026), "#1d1c1a", 1)
    T.poser(T.rect(.18, .18, .315, .30, .03), "#1d1c1a", 1)
    T.poser(T.trait(.18, .26, .14, .20, .026), "#1d1c1a", 1)
    T.poser(T.trait(.10, .33, .40, .07, .030), ROUGE, 1)
    T.ecailler(e, 5, .5, .05, "#6d4127")
    for x, y in ((.05, .05), (.45, .05), (.05, .35), (.45, .35)):
        T.rivet(x, y, .012, "#55524a")


@image("terre", 1, .25)
def _(T):
    """Terre et cailloux au pied des poteaux."""
    T.matiere("Ground054", "#6a5336", .5, 1.5, .3, 1.4, 1.0)
    T.varier(.2, 3, 5)


@image("herbe", 1, .5)
def _(T):
    """Touffes d'herbe au pied de la clôture et de la jupe, découpées."""
    al = np.random.default_rng(6)
    T.c[:] = hexa("#5d6f35")
    T.a[:] = 0
    for i in range(80):
        x, h = al.uniform(.02, .98), al.uniform(.12, .44) * (.5 + .5 * abs(np.sin(i * 1.7)))
        x1 = x + al.uniform(-.10, .10)
        c = hexa(("#55682f", "#6d7c3a", "#8b8a4b", "#46592a")[i % 4]) * al.uniform(.85, 1.15)
        t = np.clip((.5 - T.y) / h, 0, 1)
        d = np.abs(T.x - x - (x1 - x) * t ** 1.6) - .013 * (1 - t) - .002
        k = (d < 0) & (T.y > .5 - h)
        T.c = np.where(k[..., None], c * (.55 + .6 * t)[..., None], T.c)
        T.a = np.where(k, 1, T.a)


import textures_suite  # noqa: E402,F401  (maison 2, garage, clôtures pleines)


# ================================================================================================ la planche
MARGE = 3


def planche(cote=1024, dossier=None, seuls=None):
    """(image RVBA 0..1, {nom: (x, y, l, h) en points}, part remplie)."""
    a, lieux = np.zeros((cote, cote, 4)), {}
    toit = np.zeros(cote, int)
    im = {}
    for n, (l, h, d, fn) in PEINTRES.items():
        if seuls and n not in seuls:
            continue
        T = Toile(l, h, d=d)
        fn(T)
        q = T.cuire()
        if n != "verre":
            q[..., 3] = (q[..., 3] >= .5) if n in ALPHA else 1
        im[n] = q
    for n, q in sorted(im.items(), key=lambda k: (-k[1].shape[0], -k[1].shape[1])):
        h, l = q.shape[:2]
        L, H = l + 2 * MARGE, h + 2 * MARGE
        m = np.lib.stride_tricks.sliding_window_view(toit, L).max(1)
        x = int(np.argmin(m))
        y = int(m[x])
        if y + H > cote:
            raise SystemExit("planche pleine : %s (%d x %d)" % (n, l, h))
        toit[x:x + L] = y + H
        if n in ALPHA and n != "verre":                                  # la couleur du plein dans le vide
            k = q[..., 3] > .5
            q[~k, :3] = q[k, :3].mean(0) if k.any() else 0
        a[y:y + H, x:x + L] = np.pad(q, ((MARGE,) * 2, (MARGE,) * 2, (0, 0)), mode="edge")
        lieux[n] = (x + MARGE, y + MARGE, l, h)
    return a, lieux, float((a[..., 3] > 0).mean()), int(toit.max())


if __name__ == "__main__":
    import sys
    from PIL import Image
    a, lieux, plein, haut = planche(1024 if len(sys.argv) < 3 else 1536)
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(sys.argv[1])
    print("images : %d, hauteur prise : %d" % (len(lieux), haut))
