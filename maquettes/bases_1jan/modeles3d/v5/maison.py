"""La petite maison : 24 sur 13, garage attenant, entrée sous pergola. Nord au fond (z = 0), façade au sud."""
import meubles as M
from batir import (BLANC, MIEL, NOIR, applique, climatiseur, descente, encadrement, facade, fenetre, fronton, porte, poteau, tableau, toit)
from forme import LAMPE, VERRE

CLINS, SOL, PLAF, EAVE, P = "#ecd69a", .5, 4.5, 4.9, .62
VOLET, CREME, LAMBRIS = "#f6f3ec", "#f5e6c4", "#fbf8f1"
SAUGE = "#a9c4a6"


def murs(m):
    f = dict(t=CLINS)
    # ------------------------------------------------------------------------------------ corps principal, x 7,5 à 24, z 0 à 11
    with m.en((7.5, 0, 11)):                                             # façade d'entrée
        fa = [(1.0, 1.35, 2.3, 3.15), (4.45, SOL, 5.85, 3.05), (7.05, 1.25, 8.35, 3.25)]
        facade(m, 9.3, SOL, EAVE, fa, dedans=[(3.3, 9.3, "mur_creme", CREME, LAMBRIS)], **f)
        fenetre(m, *fa[0], volets=(VOLET, .48), montants=1, store=.35, dedans=False)
        porte(m, *fa[1])
        fenetre(m, *fa[2], volets=(VOLET, .42), montants=1, rideau="#d8a23e")
        applique(m, 6.33, 2.55)
        applique(m, 3.95, 2.55)
        m.boite((6.18, 1.55, 0), (6.50, 2.0, .14), "peint", NOIR, .02)     # boîte aux lettres
        m.boite((6.22, 1.86, .14), (6.46, 1.89, .15), "peint", "#8b9095", 0, "s")
        m.boite((4.2, SOL - .5, -.05), (6.1, SOL + .035, .30), "dalle", "#ffffff", .02, "seoh")  # seuil
    with m.en((24, 0, 0), y=180):                                        # arrière
        fa = [(3.05, 1.72, 5.15, 3.25), (11.4, 1.5, 13.0, 3.2)]
        facade(m, 16.5, SOL, EAVE, fa, dedans=[(.3, 8.3, "mur_creme", CREME)], **f)
        fenetre(m, *fa[0], montants=1, traverse=None, rideau=None)
        fenetre(m, *fa[1], volets=(VOLET, .5), montants=1, store=.5, dedans=False)
    with m.en((24, 0, 13), y=90):                                        # est : pignon et flanc de l'avancée
        fa = [(3.55, 1.72, 5.45, 3.45), (9.6, 1.72, 11.0, 3.25)]
        facade(m, 13, SOL, EAVE, fa, dedans=[(.3, 12.7, "mur_creme", CREME, LAMBRIS)], **f)
        fenetre(m, *fa[0], volets=(VOLET, .5), montants=1, rideau="#d8a23e")
        fenetre(m, *fa[1], volets=(VOLET, .4), montants=1)
        with m.en((7.5, 0, 0)):
            fronton(m, 5.5, EAVE, P, 0, t=CLINS, v0=SOL)
        climatiseur(m, 7.3, 2.75)
    with m.en((7.5, 0, 0), y=-90):                                       # ouest, au-dessus du garage
        facade(m, 11, 3.0, EAVE, socle=False, **f)
        with m.en((5.5, 0, 0)):
            fronton(m, 5.5, EAVE, P, 0, t=CLINS, v0=3.0)
    # ------------------------------------------------------------------------------------ avancée du séjour, x 16,8 à 24, z 11 à 13
    with m.en((16.8, 0, 13)):
        fa = [(1.9, 1.05, 5.3, 3.35)]
        facade(m, 7.2, SOL, EAVE, fa, dedans=[(.3, 6.9, "mur_creme", CREME, LAMBRIS)], **f)
        fenetre(m, *fa[0], volets=(VOLET, .72), montants=2, traverse=None, rideau="#d8a23e")
        with m.en((3.6, 0, 0)):
            fronton(m, 3.6, EAVE, P, 0, t=CLINS, v0=SOL)
    with m.en((16.8, 0, 11), y=-90):
        facade(m, 2, SOL, EAVE, dedans=[(0, 1.7, "mur_creme", CREME, LAMBRIS)], **f)
    # ------------------------------------------------------------------------------------ garage, x 0 à 7,5, z 2,5 à 13
    with m.en((0, 0, 13)):
        fa = [(1.5, .08, 6.0, 3.08)]
        facade(m, 7.5, SOL, 4.3, [(1.5, .08, 6.0, 3.08)], socle=False, **f)
        for a, b in ((-.05, 1.28), (6.22, 7.55)):
            m.boite((a, -.05, -.1), (b, SOL, .06), "soubassement", "#c9ced2", .02, "seh" if a < 0 else "soeh")
        tableau(m, *fa[0], .3)
        encadrement(m, *fa[0], .22, .10, appui=False)
        for j in range(4):                                               # quatre sections, hublots en haut
            y = .08 + .75 * j
            if j < 3:
                for i in range(4):
                    m.nappe((1.5 + 1.125 * i, y + .75, -.16), (1.5 + 1.125 * i, y, -.16), (2.625 + 1.125 * i, y, -.16), (2.625 + 1.125 * i, y + .75, -.16), "porte_garage", 0, 0)
            else:
                m.mur((1.5, y, -.16), (1, 0, 0), 4.5, .75, "peint", [(.18 + 1.125 * i, .16, .945 + 1.125 * i, .60) for i in range(4)], t="#f7f5ef")
                m.nappe((1.5, y + .75, -.20), (1.5, y, -.20), (6, y, -.20), (6, y + .75, -.20), "peint", t="#39434c")
                with m.avec(genre=VERRE, dens=1):
                    for i in range(4):
                        m.nappe((1.68 + 1.125 * i, y + .6, -.17), (1.68 + 1.125 * i, y + .16, -.17), (2.445 + 1.125 * i, y + .16, -.17), (2.445 + 1.125 * i, y + .6, -.17), "vitre", lu=1, lv=.6)
        m.boite((3.55, .62, -.16), (3.95, .67, -.09), "peint", NOIR, .012)
        with m.en((3.75, 0, 0)):
            fronton(m, 3.75, 4.3, P, 0, t=CLINS, v0=SOL)
        applique(m, .78, 2.45)
        applique(m, 6.75, 2.45)
    with m.en((0, 0, 2.5), y=-90):
        facade(m, 10.5, SOL, 4.3, [(4.2, 1.5, 6.2, 3.0)], **f)
        fenetre(m, 4.2, 1.5, 6.2, 3.0, montants=1, store=1, dedans=False)
    with m.en((7.5, 0, 13), y=90):
        facade(m, 2, SOL, 4.3, **f)
    with m.en((7.5, 0, 2.5), y=180):
        facade(m, 7.5, SOL, 4.3, **f)
        with m.en((3.75, 0, 0)):
            fronton(m, 3.75, 4.3, P, 0, t=CLINS, v0=SOL)
    # ------------------------------------------------------------------------------------ cornières
    for x, z, y1 in ((0, 13, 4.25), (24, 13, 4.8)):
        e = .06
        m.boite((x - e if x == 0 else x - .24, SOL - .02, z - .24), (x + .24 if x == 0 else x + e, y1, z + e), "peint", BLANC, .022, "seo")
    m.boite((16.74, SOL, 12.76), (17.04, 4.8, 13.06), "peint", BLANC, .022, "so")
    m.boite((7.28, SOL, 12.76), (7.56, 4.25, 13.06), "peint", BLANC, .022, "se")
    m.boite((23.76, SOL - .02, -.06), (24.06, 4.8, .24), "peint", BLANC, .022, "ne")
    for x in (7.5, 16.56):                                               # tasseaux des angles rentrants
        m.boite((x, SOL, 11), (x + .14 if x < 8 else x + .24, 4.7, 11.06), "peint", BLANC, .01, "s")


def toits(m):
    with m.en((0, 0, 5.5), y=90):                                        # corps principal : faîtage est-ouest, x local vers le nord
        toit(m, 5.5, EAVE, 7.5, 24, P, gauche=((None, 16.75, .7), (16.75, None, 0.0)), droite=((None, None, .7),), av=.75, ar=.6, gouttiere=(True, True))
    with m.en((20.4, 0, 0)):
        toit(m, 3.6, EAVE, 7.6, 13, P, gauche=((None, 11.0, .0), (11.0, None, .6)), droite=((None, 11.0, 0.0), (11.0, None, .75)), av=.75, ar=0, fond=False)
    with m.en((3.75, 0, 0)):
        toit(m, 3.75, 4.3, 2.5, 13, P, gauche=((None, None, .65),), droite=((None, 11.0, 0.0), (11.0, None, .55)), av=.75, ar=.5)
    descente(m, 7.68, 11.20, .5, 4.35, (0, .62))
    descente(m, 24.16, 12.72, 0, 4.35, (.70, 0))
    with m.en((4.9, 5.7, 7.6)):                                          # conduit et chapeau
        m.tour([(.26, -.5), (.26, .12), (.15, .16), (.15, .75)], 10, "peint", NOIR)
        m.tour([(.24, .80), (.24, .88), (0, 1.0)], 10, "peint", NOIR, (True, False))
    for x, z in ((11.2, 8.4), (13.0, 8.4)):                              # deux châssis de toit
        y = 4.9 + (11 - z) * P + .2
        with m.en((x, y, z), x=31.8):
            m.boite((-.55, .0, -.65), (.55, .12, .65), "peint", "#4b4a4c", .03, "nseoh", sur={"h": ("peint", "#7fa9c6")})


def entree(m):
    """Perron de dalles, pergola blanche, fronton au-dessus de la porte."""
    for i in range(5):
        for j in range(2):
            x0, x1 = 7.56 + i * 1.84, 7.56 + (i + 1) * 1.84
            m.boite((x0, -.05, 11.06 + j * 1.9), (x1, .42, 11.06 + (j + 1) * 1.9), "dalle", "#ffffff", .0, "nseoh", u=0, v=0, sur={"h": ("dalle", "#ffffff", 2, 2)})
    m.boite((11.2, -.05, 14.86), (14.4, .21, 15.3), "dalle", "#ffffff", .03, "seoh")
    y = 3.62
    X = (8.25, 10.55, 14.45, 16.35)
    for x in X:
        poteau(m, x, 14.35, .42, y)
    for a, b in ((7.9, 10.9), (14.1, 16.75)):                            # de part et d'autre : poutre et chevrons apparents
        m.boite((a, y, 14.21), (b, y + .30, 14.49), "peint", BLANC, .025)
        m.boite((a, y, 11.02), (b, y + .30, 11.20), "peint", BLANC, .02, "sbh")
        n = round((b - a) / .48)
        for i in range(n + 1):
            x = a + .10 + (b - a - .20) * i / n
            m.boite((x - .055, y + .30, 11.05), (x + .055, y + .52, 15.05), "peint", BLANC, .012, "nseohb")
        for k in range(5):
            z = 11.55 + k * .78
            m.boite((a - .02, y + .52, z - .035), (b + .02, y + .59, z + .035), "peint", BLANC, 0, "nseohb")
    y = 3.62                                                             # fronton de l'entrée
    m.boite((10.38, y, 14.2), (14.62, y + .34, 14.5), "peint", BLANC, .025)
    for x in (10.55, 14.45):
        m.boite((x - .15, y, 11.02), (x + .15, y + .34, 14.2), "peint", BLANC, .025, "eohb")
    m.nappe((10.55, y + .33, 14.3), (10.55, y + .33, 11.0), (14.45, y + .33, 11.0), (14.45, y + .33, 14.3), "lambris", t=BLANC, tourne=True)
    with m.en((12.5, 0, 0)):
        toit(m, 2.1, y + .34, 11.02, 14.42, .60, gauche=((None, None, .40),), droite=((None, None, .40),), av=.45, ar=0, ep=.17, fond=False, gouttiere=(False, False))
        toit(m, .5, y + 1.30, 10.3, 11.05, .60, gauche=((None, None, 0),), droite=((None, None, 0),), av=0, ar=0, ep=.17, fond=False, rive=False, faitage=False, gouttiere=(False, False))
        with m.en((0, 0, 14.42)):
            fronton(m, 2.1, y + .34, .60, 0, t=CLINS, v0=SOL, grille=False)
            m.nappe((-.24, y + 1.18, .03), (-.24, y + .56, .03), (.24, y + .56, .03), (.24, y + 1.18, .03), "grille", 0, 0)
            encadrement(m, -.24, y + .56, .24, y + 1.18, .09, .08, chapeau=False)
    with m.en((12.5, y + .33, 12.7)):
        with m.avec(genre=LAMPE):
            m.tour([(0, -.14), (.14, -.10), (.20, -.02)], 10, "peint", "#ffedc4")
        m.tour([(.23, -.03), (.23, 0)], 10, "peint", NOIR, (True, False))
    with m.en((9.15, .42, 11.35)):
        M.banc(m)
    M.pot(m, 15.6, .42, 11.75, .30, .62, "#f2efe8")
    M.plante(m, 15.6, .95, 11.75, .95, "#8fbf6a", 3, 9)


def interieur(m):
    """Séjour de 13 sur 8 avec son avancée, ouvert sur la cuisine."""
    with m.avec(groupe="dedans"):
        m.nappe((10.8, SOL, .3), (10.8, SOL, 11.0), (23.7, SOL, 11.0), (23.7, SOL, .3), "parquet")
        m.nappe((17.1, SOL, 11.0), (17.1, SOL, 12.7), (23.7, SOL, 12.7), (23.7, SOL, 11.0), "parquet", v=10.7 % 4)
        m.gain = 1.35                                                    # plafond un peu relevé : il ne reçoit que des rebonds
        m.nappe((10.8, PLAF, 11.0), (10.8, PLAF, .3), (23.7, PLAF, .3), (23.7, PLAF, 11.0), "peint", t="#fffaf0")
        m.nappe((17.1, PLAF, 12.7), (17.1, PLAF, 11.0), (23.7, PLAF, 11.0), (23.7, PLAF, 12.7), "peint", t="#fffaf0")
        m.gain = 1.0
        # cloisons : ouest (x = 10,8) et bloc des chambres (z = 4,5 jusqu'à x = 15,7)
        with m.en((10.8, 0, 10.7), y=90):                                # cloison ouest vue du séjour
            cloison(m, 6.2, [(2.2, SOL, 3.45, 2.875)], LAMBRIS)
            porte(m, 2.2, SOL, 3.45, 2.875, .2, "porte_blanche", z=-.06, l=.16)
        with m.en((10.8, 0, 4.5)):                                       # bloc des chambres vu du séjour
            cloison(m, 4.9, [(.75, SOL, 2.0, 2.875)], LAMBRIS)
            porte(m, .75, SOL, 2.0, 2.875, .2, "porte_blanche", z=-.06, l=.16)
        with m.en((15.7, 0, 4.5), y=90):                                 # son flanc, côté cuisine
            cloison(m, 4.2, [], None)
        m.boite((15.62, SOL, 4.42), (15.78, PLAF, 4.58), "peint", BLANC, .02, "se")
        # le mur de façade au-dessus du passage vers l'avancée, poutres de bois
        m.boite((16.72, 4.05, 10.68), (23.7, PLAF, 11.06), "bois", MIEL, .03, "nsob")
        m.boite((16.72, SOL, 10.68), (17.12, 4.06, 11.06), "bois", MIEL, .03, "nseo")
        for x in (13.3, 16.0, 18.7, 21.4):
            m.boite((x - .13, 4.20, .3), (x + .13, PLAF, 10.72), "bois", MIEL, .025, "eob")
        cuisine(m)
        sejour(m)


def cloison(m, L, trous, lambris):
    h = 1.15 if lambris else 0
    T = [(a, b - SOL, c, d - SOL) for a, b, c, d in trous]
    if lambris:
        m.mur((0, SOL, 0), (1, 0, 0), L, h, "lambris", T, t=lambris)
    m.mur((0, SOL + h, 0), (1, 0, 0), L, PLAF - SOL - h, "mur_creme", [(a, b - h, c, d - h) for a, b, c, d in T], t=CREME)
    x = 0
    for a, c in [(t[0], t[2]) for t in trous] + [(L, L)]:
        if a - x > .05:
            m.boite((x, SOL, 0), (a, SOL + .17, .045), "peint", BLANC, .018, "sh")
            if lambris:
                m.boite((x, SOL + h, 0), (a, SOL + h + .07, .05), "peint", BLANC, .018, "shb")
        x = c
    m.boite((0, PLAF - .14, 0), (L, PLAF, .07), "peint", BLANC, .018, "sb")


def cuisine(m):
    """Mur du nord : meubles sauge, plan de bois, crédence de carreaux, évier sous la fenêtre ; îlot et tabourets."""
    with m.en((19.9, SOL, .3)):
        # crédence, percée par la fenêtre (x de 18,85 à 20,95)
        m.mur((-3.10, .92, .012), (1, 0, 0), 6.88, .94, "carreaux", [(1.85 - .0, .17, 4.35, 2)])
        with m.en((-2.15, 0, 0)):
            M.meuble_bas(m, 1.9, 2, SAUGE, cotes="o")
        with m.en((-.72, 0, 0)):
            M.cuisiniere(m)
        with m.en((1.72, 0, 0)):
            M.meuble_bas(m, 3.9, 4, SAUGE, tiroirs=(0,), cotes="")
    with m.en((19.9, SOL, .3)):
        with m.en((.9, 0, 0)):
            M.evier(m)
        with m.en((-2.40, 0, 0)):
            M.meuble_haut(m, 1.55, 2, SAUGE)
        with m.en((2.72, 0, 0)):
            M.meuble_haut(m, 1.9, 2, SAUGE)
    with m.en((16.27, SOL, .3)):
        M.frigo(m)
    with m.en((19.1, SOL, 3.15)):                                        # îlot
        m.boite((-1.6, 0, -.45), (1.6, .11, .30), "peint", "#4a443e", 0, "nseo")
        m.boite((-1.65, .11, -.50), (1.65, .90, .35), "peint", SAUGE, 0, "n")
        for i in range(4):
            m.nappe((-1.65 + .825 * i, .90, .35), (-1.65 + .825 * i, .11, .35), (-.825 + .825 * i, .11, .35), (-.825 + .825 * i, .90, .35), "facade_meuble", 0, 0, 1, 1, SAUGE)
        for s in (-1, 1):
            q = ((-1.65, .90, -.50), (-1.65, .11, -.50), (-1.65, .11, .35), (-1.65, .90, .35)) if s < 0 else ((1.65, .90, .35), (1.65, .11, .35), (1.65, .11, -.50), (1.65, .90, -.50))
            m.nappe(*q, "facade_meuble", 0, 0, 1, 1, SAUGE)
        m.boite((-1.80, .90, -.56), (1.80, 1.01, .72), "bois", MIEL, .025)
        with m.en((-.75, 1.01, .1)):                                     # planche, bol de fruits
            m.boite((-.30, 0, -.18), (.30, .035, .18), "bois", "#8f5f3b", .012)
        with m.en((.55, 1.01, .05)):
            m.tour([(.10, 0), (.12, .02), (.25, .14), (.23, .14), (.11, .04)], 12, "peint", "#f0ece2")
            m.disque(.2, .09, 8, "peint", "#c9bfae")
            for x, z, c in ((-.08, .02, "#d5503c"), (.07, .07, "#e8b23a"), (.03, -.09, "#7fae4a")):
                with m.en((x, .09, z)):
                    m.tour([(0, 0), (.07, .03), (.08, .08), (.05, .14), (0, .15)], 8, "peint", c)
        for x in (-1.05, 0, 1.05):
            with m.en((x, 0, 1.05)):
                M.tabouret(m)
    for x in (18.2, 20.0):
        with m.en((x, 0, 3.2)):
            M.suspension(m, PLAF, 2.85, "#2f5d6b")


def sejour(m):
    with m.en((20.1, SOL, 8.9)):
        M.tapis(m, 5.0, 3.9, "#9e4438", "#e9d3a8")
    with m.en((23.66, SOL, 8.75), y=-90):                                # canapé sous la fenêtre de l'est, face à la pièce
        M.canape(m, 3.1)
        M.coussin(m, -.98, .58, .62, "#e0ab46", 18)
        M.coussin(m, .95, .58, .62, "#f1e6cf", -14)
    with m.en((20.9, SOL + .035, 8.75), y=90):
        M.table_basse(m, 1.7, .85)
        m.boite((-.45, .48, -.16), (-.05, .52, .14), "peint", "#3e6a86", .008)
        m.boite((-.42, .52, -.13), (-.10, .555, .13), "peint", "#d9c9a5", .008)
        with m.en((.42, .48, 0)):
            m.tour([(.055, 0), (.06, .12), (.05, .12), (.045, .03)], 8, "peint", "#d5503c")
    with m.en((19.0, SOL + .035, 10.9), y=152):
        M.canape(m, 1.45, "#d9a446", 1.05)
    with m.en((20.4, SOL, 12.68), y=180):                                # banquette sous la grande fenêtre
        m.boite((-3.25, 0, 0), (3.25, .11, .58), "peint", "#4a443e", 0, "s")
        for i in range(5):
            m.boite((-3.25 + 1.3 * i, .11, 0), (-1.95 + 1.3 * i, .46, .62), "peint", LAMBRIS, .0, "s", sur={"s": ("facade_meuble", LAMBRIS, 1, 1)})
        m.boite((-3.3, .46, 0), (3.3, .53, .68), "bois", MIEL, .02, "sh")
        m.boite((-1.68, .53, .03), (1.68, .66, .65), "tissu", "#3f7ea6", .05, "seoh")
    with m.en((22.95, SOL, 11.45)):
        M.pot(m, 0, 0, 0, .34, .62, "#f4f1ea")
        M.plante(m, 0, .55, 0, 1.45, "#8cc06a", 5, 11, .30)
    with m.en((23.1, SOL, 6.3)):
        M.lampadaire(m)
    # mur des chambres : étagère et caisse, puis une place vide à l'angle
    with m.en((14.25, SOL, 4.56)):
        Y = M.etagere(m)
        for x, l, h, t in ((-.52, .68, .36, "#4f86a8"), (.38, .78, .36, "#d8a23e")):
            M.boite_rangee(m, x, Y[0], l, h, .44, t)
        for x, l, h, t in ((-.38, .84, .40, "#8aa864"), (.52, .58, .34, "#c0563f")):
            M.boite_rangee(m, x, Y[1], l, h, .44, t)
        m.boite((-.74, Y[2], .12), (.10, Y[2] + .36, .40), "bois", MIEL, 0, "seoh", sur={"s": ("livres", "#ffffff", 1, .375)})
        M.boite_rangee(m, .48, Y[2], .58, .34, .42, "#e9e2d2")
        M.boite_rangee(m, -.30, Y[3], .95, .32, .44, "#4f86a8")
    with m.en((10.86, SOL, 9.45), y=90):
        M.caisse(m)
    with m.en((10.82, 0, 9.5), y=90):
        M.tableau_mural(m, 0, 2.05, 1.35, 1.05)
    with m.en((10.8, 0, 6.05), y=90):
        M.boitier(m, .0, 1.95)
    M.place_vide(m, 14.0, 8.7, 15.8, 10.4, SOL + .012)
    with m.en((13.1, 0, 7.6)):
        M.plafonnier(m, PLAF, .34)
    with m.en((20.3, 0, 8.3)):
        M.plafonnier(m, PLAF, .34)


# (x, y, z, rouge, vert, bleu, rayon, dedans) : un peu sous le verre, pour ne pas brûler le plafond
LAMPES = [(18.2, 2.9, 3.2, 2.0, 1.75, 1.35, .12, 1), (20.0, 2.9, 3.2, 2.0, 1.75, 1.35, .12, 1), (13.1, 3.25, 7.6, 4.0, 3.6, 2.9, .22, 1), (20.3, 3.25, 8.3, 4.0, 3.6, 2.9, .22, 1), (23.1, 2.2, 6.3, 1.3, 1.05, .7, .15, 1)]


def tout(m):
    murs(m), toits(m), entree(m), interieur(m)
