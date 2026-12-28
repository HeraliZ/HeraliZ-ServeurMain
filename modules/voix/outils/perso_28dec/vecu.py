"""Le vécu du survivant (demande du 28/12 : « trop propre, on n'est pas dans un truc de DayZ ») : ce que le jeu pose sur la peinture nette du
personnage pour qu'il ait l'air d'avoir dormi dehors. Peau : pores, cernes, joues creusées, terre, suie, petites écorchures. Cheveux : mèches
folles, gras, poussière. Vêtements : tissu délavé, taches, accrocs recousus, bords élimés, sueur, boue en bas des jambes et sur les chaussures.

Trois niveaux qui s'ajoutent (0 : le plus propre qu'on puisse choisir, déjà marqué ; 1 : poussiéreux ; 2 : sale). Jamais de sang frais : c'est un
survivant fatigué, pas un zombie. Les formes (yeux, nez, coupes) ne sont pas touchées ; le grain de la matière est ajouté par le jeu (Atelier2).
Les couleurs sont fixes (terre, poussière, fil) et posées en transparence : elles vont sur toutes les couleurs de peau et de tissu.
"""
from visage_jeu import *
import moteur2 as m2

TERRE, SUIE, POUSSIERE, DELAVE, FIL, BOUE = "#4a3826", "#262220", "#b5a27c", "#efe8d6", "#d6cbb0", "#4b3a26"
NIVEAUX = (0, 1, 2)
_DOUX = []


def flou_(contenu, k):                                            # noqa: F811
    """Ici, tout ce qui est flou d'un morceau va dans un seul calque, sous les détails nets : un calque flou coûte cher au jeu."""
    _DOUX.append(contenu)
    return ""


def _fin(net, flou):
    doux = "".join(_DOUX)
    _DOUX.clear()
    return (m2.flou_(doux, flou) if doux else "") + net


def _points(rg, n, x0, x1, y0, y1, r0, r1, c, o0, o1):
    return "".join(EL(x, y, r, r * rg.uniform(.6, 1), c, o) for x, y, r, o in zip(rg.uniform(x0, x1, n), rg.uniform(y0, y1, n), rg.uniform(r0, r1, n), rg.uniform(o0, o1, n)))


def _taches(rg, n, x0, x1, y0, y1, r0, r1, c, o, flou):
    return flou_("".join(EL(x, y, r, r * rg.uniform(.45, .9), c, o, a) for x, y, r, a in zip(rg.uniform(x0, x1, n), rg.uniform(y0, y1, n), rg.uniform(r0, r1, n), rg.uniform(-50, 50, n))), flou)


def _griffure(x, y, l, a, e, t, o=.7):
    """Une petite écorchure : trait sombre irrégulier, bord clair."""
    dx, dy = np.cos(a) * l, np.sin(a) * l
    return (L(f"M{x:.2f},{y:.2f} l{dx * .5:.2f},{dy * .5 + e * .5:.2f} l{dx * .5:.2f},{dy * .5 - e * .5:.2f}", t["o3"], e, o)
            + L(f"M{x + e * .5:.2f},{y + e * .6:.2f} l{dx * .5:.2f},{dy * .5 + e * .5:.2f} l{dx * .5:.2f},{dy * .5 - e * .5:.2f}", t["l"], e * .45, o * .7))


def visage_vecu(n):
    """Sur le devant de la tête (128 x 128), sous les yeux et la bouche."""
    t = T
    rg = np.random.default_rng(31)
    o = _points(rg, 300, 6, 122, 16, 124, .30, .62, t["o2"], .16, .34) + _points(rg, 110, 6, 122, 16, 124, .28, .5, t["l"], .14, .26)       # pores, grain de peau
    # joues creusées, tempes, plis de fatigue du nez à la bouche, front
    o += flou_(P("M13,82 C20,92 27,104 36,117 C26,113 16,101 11,89 Z", t["o2"], .42) + P("M115,82 C108,92 101,104 92,117 C102,113 112,101 117,89 Z", t["o2"], .42)
               + EL(10, 52, 6, 12, t["o2"], .28) + EL(118, 52, 6, 12, t["o2"], .28), 1.4)
    o += L("M47,88 C44,94 42,99 42,104", t["o2"], 1.2, .5) + L("M81,88 C84,94 86,99 86,104", t["o2"], 1.2, .5)
    o += L("M40,30 C52,27.6 76,27.6 88,30", t["o2"], .9, .32) + L("M46,23.6 C56,22 72,22 82,23.6", t["o2"], .8, .22)
    # terre : front, mâchoire, aile du nez
    o += flou_(EL(92, 26, 15, 5.5, TERRE, .22, 8) + EL(24, 104, 11, 6, TERRE, .24, -32) + EL(106, 96, 7, 9, TERRE, .16, 10) + EL(60, 121, 16, 4, TERRE, .16), 2.0)
    o += _points(rg, 22, 8, 120, 18, 124, .35, .8, TERRE, .14, .30)
    o += _griffure(100, 70, 9, .5, 1.1, t) + _griffure(30, 36, 5, -.4, .9, t, .5)
    if n >= 1:
        o += flou_(P("M70,14 C84,18 100,22 116,34 C112,26 96,16 78,12 Z", SUIE, .30) + EL(20, 74, 7, 10, SUIE, .20, -20) + EL(64, 12, 30, 4, TERRE, .22), 1.6)
        o += L("M16,92 C22,96 27,104 31,112", SUIE, 2.2, .22) + L("M86,112 C92,116 100,116 106,110", TERRE, 2.6, .26)
        o += _points(rg, 26, 6, 122, 14, 124, .4, .9, TERRE, .16, .32) + _griffure(22, 58, 7, 1.2, 1.0, t)
    if n >= 2:
        o += flou_(EL(64, 126, 46, 10, TERRE, .40) + EL(8, 86, 8, 26, TERRE, .34) + EL(120, 80, 8, 26, TERRE, .34) + EL(44, 20, 18, 6, SUIE, .30, -6) + EL(96, 104, 13, 7, SUIE, .26, 24), 2.4)
        o += L("M34,62 C30,74 30,84 33,96", TERRE, 2.4, .30) + L("M98,44 C104,54 106,62 104,72", SUIE, 2.0, .26)       # traînées (sueur dans la crasse)
        o += _points(rg, 30, 4, 124, 10, 126, .4, .9, SUIE, .14, .30) + _griffure(74, 34, 8, 2.6, 1.1, t)
        o += L("M18,30 C26,26 36,27 44,31", SUIE, 3.2, .16) + L("M84,108 C92,104 100,106 108,100", TERRE, 3.6, .18) + L("M52,116 C60,119 70,119 78,115", SUIE, 2.6, .16)     # traces de doigts
    return _fin(o, 1.9)


def cerne(s):
    """Sous un œil, autour de (0, 0) : la fatigue."""
    c = mel(T["o2"], "#40304a", .30)                               # sans flou : deux voiles l'un dans l'autre (dessiné deux fois par visage, onze visages par joueur)
    return (f'<g transform="scale({s} 1)">' + P("M-13.5,6.4 C-6,11 5,11 14,5 C9,16.4 -7,17.4 -13.5,6.4 Z", c, .22) + P("M-12,7.6 C-6,11.6 5,11.6 12.6,6.4 C8,14 -6,14.8 -12,7.6 Z", c, .30)
            + L("M-10,10.6 C-4,13.4 5,13 11,9", T["o2"], .8, .45) + "</g>")


def peau_vecu(n, w=16, h=12):
    """Sur la peau du corps (bras, jambes : 16 x 12 ; tour de la tête : 32 x 8)."""
    t = T
    rg = np.random.default_rng(37)
    k = w * h / 192
    o = _points(rg, int(240 * k), 0, w, 0, h, .035, .075, t["o2"], .16, .32) + _points(rg, int(90 * k), 0, w, 0, h, .03, .06, t["l"], .12, .24)
    o += _taches(rg, int(7 * k) + 1, 0, w, 1, h, .7, 1.6, TERRE, .16 + .06 * n, .30) + _points(rg, int((22 + 14 * n) * k), 0, w, 0, h, .04, .10, TERRE, .15, .32)
    o += _griffure(w * .33, h * .52, .9, .9, .09, t) + _griffure(w * .82, h * .28, .6, -.5, .08, t, .5)
    if n >= 1:
        o += _taches(rg, int(6 * k) + 1, 0, w, 2, h, .8, 1.9, SUIE, .16, .34) + _griffure(w * .1, h * .7, .8, .3, .09, t) + L(f"M{w * .59:.2f},{h * .17:.2f} c-.2,{h * .2:.2f} .2,{h * .4:.2f} -.1,{h * .6:.2f}", TERRE, .34, .22)
    if n >= 2:
        o += _taches(rg, int(9 * k) + 1, 0, w, 0, h, 1.0, 2.4, TERRE, .30, .36) + flou_(R(0, h * .8, w, h * .22, TERRE, .34), .5) + _points(rg, int(30 * k), 0, w, 0, h, .05, .11, SUIE, .15, .30)
    return _fin(o, .38)


def _reprise(x, y, l, a):
    """Un accroc recousu : la fente sombre, de gros points de fil en travers."""
    dx, dy = np.cos(a) * l, np.sin(a) * l
    nx, ny = -np.sin(a) * .17, np.cos(a) * .17
    o = L(f"M{x:.2f},{y:.2f} l{dx:.2f},{dy:.2f}", "#191512", .09, .75) + L(f"M{x - nx * .5:.2f},{y - ny * .5:.2f} l{dx:.2f},{dy:.2f}", DELAVE, .035, .35)
    for i in range(int(l / .22) + 1):
        k = (i + .5) * .22 / l
        if k < 1:
            o += L(f"M{x + dx * k - nx:.2f},{y + dy * k - ny:.2f} l{2 * nx + dx * .06:.2f},{2 * ny + dy * .06:.2f}", FIL, .05, .85)
    return o


def _piece(x, y, w, h, a):
    """Une pièce cousue : un rectangle d'un autre ton, ses points de fil tout autour."""
    o = f'<g transform="translate({x} {y}) rotate({a})">' + R(0, 0, w, h, "#3a3026", .30) + R(0, 0, w, .12, DELAVE, .16) + L(f"M.08,.08 h{w - .16:.2f} v{h - .16:.2f} h{-(w - .16):.2f} Z", FIL, .045, .8, stroke_dasharray=".16 .13")
    return o + "</g>"


def _elime(rg, y, sens):
    """Un bord élimé : petits fils clairs et manques sombres le long d'un ourlet."""
    o = ""
    for x in np.arange(.1, 16, .21):
        if rg.uniform() < .62:
            h = rg.uniform(.08, .30)
            o += L(f"M{x + rg.uniform(-.05, .05):.2f},{y:.2f} l{rg.uniform(-.06, .06):.2f},{sens * h:.2f}", DELAVE if rg.uniform() < .6 else "#201a14", .04, rg.uniform(.3, .6))
    return o


def tissu_vecu(n, bas=False):
    """Sur un vêtement (16 x 12, étiré à la pièce) ; bas : un pantalon, avec les genoux usés et la boue du bas des jambes."""
    rg = np.random.default_rng(43 if bas else 41)
    o = _taches(rg, 6, 0, 16, 0, 12, 1.2, 2.6, DELAVE, .15, .55) + _taches(rg, 7, 0, 16, 0, 12, 1.0, 2.2, "#2c241c", .15, .5)          # délavé par plaques, creux encrassés
    o += _points(rg, 150, 0, 16, 0, 12, .03, .07, "#1c1612", .14, .30) + _points(rg, 110, 0, 16, 0, 12, .03, .06, DELAVE, .12, .26)   # bouloches, fils tirés
    o += _taches(rg, 3, 1, 15, 2, 10, .5, 1.0, "#3b2c1c", .30, .12) + _points(rg, 14, 0, 16, 1, 11, .08, .2, "#3b2c1c", .25, .45)        # taches anciennes
    o += _elime(rg, .12, 1) + _elime(rg, 11.9, -1)
    if bas:
        o += flou_(EL(6, 5.4, 1.5, 1.1, DELAVE, .30) + EL(14, 5.8, 1.3, 1.0, DELAVE, .18), .35)                                               # genoux râpés
        o += _reprise(5.0, 6.6, 1.0, .25) + _piece(12.6, 7.4, 1.5, 1.3, -6)
        o += flou_(P("M0,10.4 C2,9.6 3,10.6 5,10.1 C7,9.4 8.4,10.5 10.4,10 C12.4,9.5 14,10.6 16,10 V12.2 H0 Z", BOUE, .42), .22) + _points(rg, 34, 0, 16, 8.2, 12, .04, .12, BOUE, .3, .55)
    else:
        o += flou_(EL(6.2, 1.0, 2.6, 1.3, "#241c16", .22) + EL(1.6, 3.2, 1.5, 2.0, "#241c16", .15) + EL(10.6, 3.2, 1.5, 2.0, "#241c16", .15), .5)   # sueur : col, dessous des bras
        o += _reprise(9.6, 7.3, 1.1, -.35) + _reprise(2.2, 8.6, .7, 1.2)
        o += flou_(R(0, 10.6, 16, 1.6, TERRE, .22), .3)
    if n >= 1:
        o += flou_(R(0, 5.5, 16, 7, POUSSIERE, .17) + "".join(EL(x, y, r, r * .5, POUSSIERE, .30, a) for x, y, r, a in zip(rg.uniform(0, 16, 12), rg.uniform(1, 12, 12), rg.uniform(.8, 2.0, 12), rg.uniform(-30, 30, 12))), .4)
        o += _taches(rg, 4, 0, 16, 2, 11, .6, 1.3, TERRE, .32, .16) + _reprise(13.2, 3.1, .9, .7) + (_piece(3.2, 3.6, 1.6, 1.3, 5) if not bas else "")
    if n >= 2:
        o += _taches(rg, 10, 0, 16, 0, 12, 1.0, 2.4, TERRE, .34, .32) + _taches(rg, 5, 0, 16, 0, 12, .8, 1.6, SUIE, .30, .3) + _points(rg, 60, 0, 16, 0, 12, .04, .13, BOUE, .28, .5)
        o += flou_(R(0, 8.8, 16, 3.4, BOUE, .30), .5) + _reprise(6.6, 3.2, 1.3, .15)
    return _fin(o, .38)


def chaussure_vecu(n):
    """Sur la tige d'une chaussure (16 x 12, étirée)."""
    rg = np.random.default_rng(47)
    o = flou_(R(0, 7.4, 16, 4.8, POUSSIERE, .26) + R(0, 10.2, 16, 2, BOUE, .40 + .12 * n), .5) + _points(rg, 40 + 25 * n, 0, 16, 2, 12, .04, .13, BOUE, .3, .55)
    o += "".join(L(f"M{x:.2f},{y:.2f} l{dx:.2f},{dy:.2f}", DELAVE, .06, .4) for x, y, dx, dy in zip(rg.uniform(0, 15, 16), rg.uniform(1, 10, 16), rg.uniform(.3, 1.0, 16), rg.uniform(-.3, .3, 16)))     # éraflures
    o += _taches(rg, 5, 0, 16, 0, 12, .9, 1.8, "#201a14", .22, .4)
    if n >= 1:
        o += _taches(rg, 6, 0, 16, 0, 12, 1.0, 2.2, POUSSIERE, .34, .4)
    if n >= 2:
        o += _taches(rg, 8, 0, 16, 3, 12, 1.0, 2.4, BOUE, .5, .3)
    return _fin(o, .38)


def cheveux_vecu(n):
    """Sur la coque des cheveux (16 x 12, étirée) : mèches folles, racines grasses, poussière."""
    rg = np.random.default_rng(53)
    t = tch(CHEV)
    o = flou_("".join(R(x, 0, w, 12, "#17120e", .24) for x, w in zip(rg.uniform(0, 16, 18), rg.uniform(.15, .55, 18))), .12)                           # mèches grasses, plus sombres
    o += "".join(L(f"M{x:.2f},{y:.2f} c{rg.uniform(-.3, .3):.2f},{l * .5:.2f} {dx:.2f},{l * .7:.2f} {dx * 1.6:.2f},{l:.2f}", t["l"] if rg.uniform() < .3 else t["n"], .05, .5)
                 for x, y, l, dx in zip(rg.uniform(0, 16, 80), rg.uniform(0, 9, 80), rg.uniform(1.2, 3.6, 80), rg.uniform(-.28, .28, 80)))                 # cheveux qui dépassent, en travers
    o += _points(rg, 90 + 70 * n, 0, 16, 0, 12, .03, .09, POUSSIERE, .25, .5) + flou_(R(0, 0, 16, 1.6, "#17120e", .22), .3)
    if n >= 1:
        o += _taches(rg, 6, 0, 16, 0, 12, .8, 1.8, POUSSIERE, .24, .4)
    if n >= 2:
        o += _taches(rg, 6, 0, 16, 0, 12, .8, 1.8, TERRE, .30, .4) + _points(rg, 40, 0, 16, 0, 12, .06, .16, TERRE, .3, .6)
    return _fin(o, .38)


def fragments():
    """(nom, dessin, largeur, hauteur) de tous les morceaux de vécu."""
    out = [("vecu/cerne/d", cerne(-1), 128, 128), ("vecu/cerne/g", cerne(1), 128, 128)]
    for n in NIVEAUX:
        out += [(f"vecu/visage/{n}", visage_vecu(n), 128, 128), (f"vecu/peau/{n}", peau_vecu(n), 16, 12), (f"vecu/tete/{n}", peau_vecu(n, 32, 8), 32, 8), (f"vecu/tissu/{n}", tissu_vecu(n), 16, 12),
                (f"vecu/bas/{n}", tissu_vecu(n, True), 16, 12), (f"vecu/chauss/{n}", chaussure_vecu(n), 16, 12), (f"vecu/cheveux/{n}", cheveux_vecu(n), 16, 12)]
    return out
