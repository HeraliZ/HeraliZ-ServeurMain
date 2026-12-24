"""Avion de ligne écrasé au bord de la mer de l'ouest (zone epave_avion) : nez, cabine centrale éventrée, queue, ailes arrachées, réacteur tombé.
Fuselage rond de 7 de large sur deux ponts : la cabine (rangées de sièges, on y marche) et la soute dessous (2 de haut). Axe nord-sud, NEZ AU SUD ; villes/avion_ecrase.py les tourne vers l'est.
Hauteurs d'une tranche, depuis le ventre y0 : soute y0+1 et y0+2, plancher y0+3 (demi-dalle haute), cabine y0+4 à y0+6, hublots y0+5, plafond y0+7."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, coin, semer, AIR  # noqa: F401
from _militaire_avions import Sym, da, st
import math

import numpy as np

G, H, HU, HB = "d:carlingue_grise", "d:panneau_carlingue", "d:panneau_carlingue_use", "d:panneau_carlingue_brule"
BA, BU, PG = "d:panneau_carlingue_bande", "d:panneau_carlingue_bande_use", "d:panneau_polaire_gris"
W = "polished_diorite"                                               # le dos peint en blanc (blanc cassé, lisse) ; le ventre reste en tôle grise
COQUE = [(d, y) for d in (-3, 3) for y in range(2, 7)] + [(d, y) for d in (-2, 2) for y in (1, 7)] + [(d, y) for d in (-1, 0, 1) for y in (0, 7, 8)]      # cases de la peau, (travers, hauteur)
VUES = {"avion_ecrase_cabine": [("Allée vers l'avant", 15.5, 3.62, 7.5, 0, 2), ("La déchirure", 1.5, 2.62, 17.5, 270, 0), ("Soute arrière", 15.5, 0.62, 2.0, 0, 2), ("Vers l'arrière", 15.8, 3.62, 26.5, 180, 4)],
        "avion_ecrase_nez": [("Poste de pilotage", 12.5, 5.62, 12.4, 0, 6), ("Cabine avant", 12.6, 5.62, 4.6, 0, 4), ("De côté", 2.0, 2.62, 17.0, 285, -6)],
        "avion_ecrase_queue": [("Dedans", 10.5, 4.62, 22.0, 180, 2)]}


def wst(face, haut=False):
    return "%s_stairs[facing=%s,half=%s]" % (W, face, "top" if haut else "bottom")


def wda(t="bottom"):
    return "%s_slab[type=%s]" % (W, t)


def _hublot(face, use=False):
    return "d:hublot_carlingue%s[facing=%s]" % ("_use" if use else "", face)


def _tranche(v, cx, z, y0, hublot=True):
    """Une tranche de fuselage d'un bloc, creuse."""
    s = Sym(v, cx)
    s.b(0, y0 + 1, z, 1, y0 + 1, z, AIR)
    s.b(0, y0 + 2, z, 2, y0 + 2, z, AIR)
    s.b(0, y0 + 4, z, 2, y0 + 6, z, AIR)
    s.b(0, y0, z, 1, y0, z, da(G, "top"))
    s.p(2, y0 + 1, z, st(G, "west", True))
    s.p(3, y0 + 2, z, st(G, "west", True))
    s.p(3, y0 + 3, z, H)
    s.b(0, y0 + 3, z, 2, y0 + 3, z, da(G, "top"))
    s.p(3, y0 + 4, z, BA)
    v.pose(cx + 3, y0 + 5, z, _hublot("east") if hublot else H)
    v.pose(cx - 3, y0 + 5, z, _hublot("west") if hublot else H)
    s.p(3, y0 + 6, z, wst("west"))
    s.p(2, y0 + 7, z, wst("west"))
    s.b(0, y0 + 7, z, 1, y0 + 7, z, W)
    s.b(0, y0 + 8, z, 1, y0 + 8, z, wda())


def _dechirer(v, cx, y0, z0, sens, prof=4.0):
    """Bout arraché : la peau s'arrête en dents irrégulières, tôle brûlée au bord ; le plancher dépasse un peu. z0 : première tranche ; sens : +1 vers le nez."""
    al = v.alea
    a = al.uniform(0, 1, 9)
    ang = lambda d, y: (math.atan2(y - 4, d) / (2 * math.pi) % 1) * 9  # noqa: E731
    t = lambda q: (a[int(q) % 9] * (1 - q % 1) + a[(int(q) + 1) % 9] * (q % 1)) * prof  # noqa: E731
    for k in range(int(prof) + 2):
        z = z0 + sens * k
        for d, y in COQUE:
            l = t(ang(d, y))
            if k < l - 0.4:
                v.pose(cx + d, y0 + y, z, AIR)
            elif k < l + 1.0 and y in (2, 3, 4, 5, 7):
                v.pose(cx + d, y0 + y, z, HB if y != 5 or al.random() < 0.5 else "iron_bars")
        for d in (-2, -1, 0, 1, 2):
            if k < min(t(d + 4), 1.6) - 0.4:
                v.pose(cx + d, y0 + 3, z, AIR)


def _nacelle(v, cx, y, z0, z1, creux=(), brule=0.18):
    """Réacteur couché le long de z, 5 de diamètre, vraiment rond : 3, 5, 5, 5, 3 et des biais aux coins ; lèvres grises, tôle brûlée par plaques."""
    al = v.alea
    for z in range(z0, z1 + 1):
        levre = z in (z0, z1)
        for d in range(-2, 3):
            for h in range(-2, 3):
                if abs(d) == 2 and abs(h) == 2:
                    continue
                if z in creux and abs(d) < 2 and abs(h) < 2:
                    e = AIR
                elif abs(d) == 2 and abs(h) == 1:
                    e = st(G, "west" if d > 0 else "east", h < 0)
                elif abs(d) == 1 and h == 2:
                    e = st(G, "west" if d > 0 else "east")
                else:
                    e = G if levre else HB if al.random() < brule else H
                v.pose(cx + d, y + h, z, e)


def _user(v, cx, y0, z0, z1, part=0.16):
    """Tôles rouillées et éraflées par nappes ; sur le dos, la peinture est partie par plaques."""
    import scipy.ndimage as nd
    dos = [(-3, 6), (-2, 7), (-1, 8), (0, 8), (1, 8), (2, 7), (3, 6)]
    m = nd.gaussian_filter(v.alea.normal(size=(abs(z1 - z0) + 1, 7)), (1.7, 1.1))
    seuil = np.quantile(m, 0.93)
    for z in range(z0, z1 + 1):
        for i, (d, y) in enumerate(dos):
            e = v.nom_de(cx + d, y0 + y, z) or ""
            if m[z - z0, i] > seuil and W in e:
                q = dict(w.split("=") for w in e[e.index("[") + 1:-1].split(",")) if "[" in e else {}
                v.pose(cx + d, y0 + y, z, st(G, q["facing"], q.get("half") == "top") if "stairs" in e else da(G, q.get("type", "bottom")) if "slab" in e else G)
    n = nd.gaussian_filter(v.alea.normal(size=(12, abs(z1 - z0) + 1, 2)), (1.2, 1.6, 0))
    s = np.quantile(n, 1 - part)
    for z in range(z0, z1 + 1):
        for i, d in enumerate((-3, 3)):
            for y in range(3, 6):
                if n[y, z - z0, i] > s:
                    e = v.nom_de(cx + d, y0 + y, z) or ""
                    if e.endswith("panneau_carlingue"):
                        v.pose(cx + d, y0 + y, z, HU)
                    elif e.endswith("carlingue_bande"):
                        v.pose(cx + d, y0 + y, z, BU)
                    elif "hublot_carlingue[" in e:
                        v.pose(cx + d, y0 + y, z, _hublot("east" if d > 0 else "west", True))


def _rangees(v, cx, y0, zs, manque=0.14):
    """Rangées de sièges face au nez : trois à l'ouest, deux à l'est, allée de deux ; coffres à bagages et masques au-dessus. Rien là où le plancher ou le plafond manque."""
    al = v.alea
    plein = lambda x, y, z: any(k in (v.nom_de(x, y, z) or "") for k in ("carlingue_grise", W))  # noqa: E731
    for z in zs:
        for d, n in ((-2, "siege_avion_double"), (-1, "siege_avion"), (2, "siege_avion_double")):
            if plein(cx + d, y0 + 3, z) and v.libre(cx + d, y0 + 4, z) and al.random() > manque:
                coin(v, cx + d, y0 + 4, z, n, "south")
    for z in range(min(zs) - 1, max(zs) + 2):
        for d in (0, 1):
            if plein(cx + d, y0 + 3, z):
                v.pose(cx + d, y0 + 3, z, PG + "_dalle[type=top]")
        for d in (-2, 2):
            if plein(cx + d, y0 + 7, z) and al.random() < 0.8:
                v.pose(cx + d, y0 + 6, z, PG + "_dalle[type=top]")
        for d in (-1, 1):
            if plein(cx + d, y0 + 7, z) and v.libre(cx + d, y0 + 6, z) and al.random() < 0.45:
                coin(v, cx + d, y0 + 6, z, "masques_oxygene", ("north", "east", "south", "west")[int(al.integers(4))])


def _plancher(v, cx, y0, z0, z1):
    """Le plancher de la cabine est entier de z0 à z1 (après les déchirures)."""
    for z in range(min(z0, z1), max(z0, z1) + 1):
        for d in range(-2, 3):
            if v.lire(cx + d, y0 + 3, z) < 2:
                v.pose(cx + d, y0 + 3, z, da(G, "top"))


def _marches(v, x, y, z, n, face="south", l=2):
    """Morceau de plancher tombé en pente : n marches de `l` de large qui montent vers `face` (north ou south) ; (x, y, z) : première marche."""
    dz = 1 if face == "south" else -1
    for i in range(n):
        for k in range(l):
            v.pose(x + k, y + i, z + dz * i, st(G, face))
            for j in range(y, y + i):
                v.pose(x + k, j, z + dz * i, HB if j == y + i - 1 else G)


def _terre(v, cx, zs, y=1, part=0.8):
    """Terre repoussée contre la carlingue : couches fines qui descendent en s'éloignant."""
    al = v.alea
    b = np.cumsum(al.normal(size=(len(zs), 2)), axis=0)
    b = 3.4 + 2.2 * np.tanh(b / 2.5)
    for i, z in enumerate(zs):
        for k, c in enumerate((-1, 1)):
            for r, q in ((4, 1.0), (5, 0.55), (6, 0.25)):
                n = int(round((b[i, k] + al.normal() * 0.6) * q * 1.6))
                if n > 0 and al.random() < part + (r == 4) * 0.2 and v.dedans(cx + c * r, y, z) and v.lire(cx + c * r, y, z) == 0:
                    v.pose(cx + c * r, y, z, "d:couche_terre[niveau=%d]" % min(8, n))


@batiment("avion_ecrase_cabine", "petit", (36, 12, 36), niveau=3, zones=("epave_avion",), cave=6, unique=True, garnir=False,
          note="avion de ligne écrasé, tronçon central : flanc arraché, rangées de sièges, sortie au-dessus de l'aile, soute de plain-pied avec la tranchée à l'arrière et à l'avant")
def avion_ecrase_cabine(v, alea, o):
    v.notes["sol"] = "enterre"
    cx, y0, za, zb = 15, -2, 4, 30
    al = v.alea
    for z in range(za, zb + 1):
        _tranche(v, cx, z, y0, z % 2 == 1)
    s = Sym(v, cx)
    # caisson de l'aile entre les deux soutes, moignons d'aile au ras du sol
    s.b(0, y0 + 1, 14, 1, y0 + 1, 21, G)
    s.b(0, y0 + 2, 14, 2, y0 + 2, 21, G)
    for z in (14, 21):
        s.b(0, y0 + 2, z, 2, y0 + 2, z, PG)
    for sens, long_ in ((1, 11), (-1, 5)):
        dent = al.uniform(-2.2, 0.6, 12)
        for i in range(long_ + 1):
            x = cx + sens * (4 + i)
            for z in range(14 + i // 5, 23 - i // 3):
                if i > long_ + dent[z % 12]:
                    continue
                bout = i > long_ + dent[z % 12] - 1.2
                v.pose(x, 0, z, HB if bout else G)
                v.pose(x, 1, z, st(G, "north") if z == 22 - i // 3 else da(G))
    # flanc ouest arraché sur douze tranches, toit ouvert au milieu
    for z in range(11, 25):
        e = abs(z - 17.5) + al.uniform(-0.9, 0.9)
        if e < 6.2:
            for y in (4, 5):
                v.pose(cx - 3, y0 + y, z, AIR)
            if z in (14, 18, 22):
                v.boite(cx - 3, y0 + 4, z, cx - 3, y0 + 5, z, "iron_bars")
        if e < 5.2:
            v.pose(cx - 3, y0 + 6, z, AIR)
        if e < 4.0:
            v.pose(cx - 2, y0 + 7, z, AIR)
        if e < 2.8:
            for d in (-1, 0):
                v.boite(cx + d, y0 + 7, z, cx + d, y0 + 8, z, AIR)
        if 6.2 <= e < 7.6:
            v.pose(cx - 3, y0 + 4, z, HB)
            v.pose(cx - 3, y0 + 5, z, HB)
    _dechirer(v, cx, y0, za, 1, 4.0)
    _dechirer(v, cx, y0, zb, -1, 3.4)
    _user(v, cx, y0, za + 2, zb - 2)
    # sortie de secours au-dessus de l'aile, plancher crevé vers la soute
    v.boite(cx + 3, y0 + 4, 17, cx + 3, y0 + 5, 18, AIR)
    for x, z in ((cx, 10), (cx + 1, 10), (cx + 1, 11), (cx, 26), (cx - 1, 26)):
        v.pose(x, y0 + 3, z, AIR)
    # accès à la cabine par l'arrière : plancher tombé en pente contre la tranchée
    for z in (za, za + 1):
        v.boite(cx - 3, y0 + 1, z, cx - 2, y0 + 8, z, AIR)
    _marches(v, cx - 3, y0 + 1, za - 1, 3)
    _rangees(v, cx, y0, range(za + 4, zb - 2, 2))
    # bagages : cabine T2 et T3, soutes T4
    semer(v, y0 + 4, [(cx + 1, 9, "t2_valise", "south"), (cx + 1, 13, "t2_sac_sport", "east"), (cx, 15, "t1_valise_ouverte", "south"), (cx + 1, 19, "t3_trousse_soins", "west"), (cx - 1, 21, "t2_trousse_secours", "south"),
                      (cx + 2, 25, "t2_valises_anciennes", "west"), (cx + 1, 28, "t3_valise_scientifique", "west"), (cx + 2, 11, "t2_sacoche", "west"), (cx - 2, 17, "t2_sac_randonnee", "east"), (cx + 2, 23, "t3_sac_secours", "west"),
                      (cx, 13, "papiers_au_sol", "south"), (cx, 22, "jonchee", "south"), (cx + 1, 16, "chariot_repas", "south"), (cx, 19, "papiers_au_sol", "east")])
    coin(v, cx - 1, y0 + 1, 12, "t4_caisse_filet", "north")
    semer(v, y0 + 1, [(cx + 1, 11, "t4_cantine", "west"), (cx + 1, 8, "t2_valise", "west"), (cx - 1, 9, "t4_sac_marin", "east"), (cx + 1, 6, "t1_valise_ouverte", "south"), (cx, 7, "jonchee", "south"),
                      (cx, 22, "t4_caisse_bois_longue", "south"), (cx - 1, 24, "t4_caisse_medicale", "east"), (cx + 1, 25, "t2_malle", "west"), (cx + 1, 27, "t1_valise_ouverte", "north")])
    v.pose(cx, y0 + 1, 13, "lantern[hanging=false]")
    _terre(v, cx, [z for z in range(za + 5, zb - 3) if not 13 <= z <= 23])      # rien au bord des tranchées
    v.entree(cx - 3, 1, "north")
    v.entree(cx + 3, 17, "east", principale=False)


@batiment("avion_ecrase_nez", "petit", (24, 11, 26), niveau=4, zones=("epave_avion",), cave=4, unique=True, garnir=False,
          note="avion de ligne écrasé, le nez : première cabine, galley, porte avec son toboggan gonflé, poste de pilotage")
def avion_ecrase_nez(v, alea, o):
    v.notes["sol"] = "enterre"
    cx, y0, za, zc = 12, 0, 3, 14
    s = Sym(v, cx)
    for z in range(za, zc + 1):
        _tranche(v, cx, z, y0, z % 2 == 0 and z < 10)
    # coiffe : le toit s'arrête au pare-brise (deux rangs de vitres noires), le dessous remonte, les flancs clairs se referment sur une pointe grise
    N = "black_stained_glass"
    _tranche(v, cx, 15, y0, False)
    s.b(0, y0 + 8, 15, 1, y0 + 8, 15, AIR)
    s.b(0, y0 + 7, 15, 2, y0 + 7, 15, wst("north"))
    s.b(0, y0 + 6, 15, 2, y0 + 6, 15, N)
    s.p(3, y0 + 5, 15, N)
    s.b(0, y0 + 2, 16, 3, y0 + 4, 16, H)
    s.p(3, y0 + 4, 16, BA)
    s.b(0, y0 + 5, 16, 2, y0 + 5, 16, N)
    s.p(3, y0 + 5, 16, wst("north"))
    s.p(3, y0 + 2, 16, st(G, "west", True))
    s.b(0, y0 + 1, 16, 2, y0 + 1, 16, st(G, "north", True))
    s.b(0, y0 + 2, 17, 2, y0 + 3, 17, H)
    s.b(0, y0 + 4, 17, 2, y0 + 4, 17, wst("north"))
    s.p(3, y0 + 3, 17, wst("north"))
    s.p(3, y0 + 2, 17, st(G, "north", True))
    s.b(0, y0 + 2, 18, 1, y0 + 2, 18, st(G, "north", True))
    s.b(0, y0 + 3, 18, 1, y0 + 3, 18, st(G, "north"))
    s.p(2, y0 + 2, 18, da(G, "top"))
    v.pose(cx, y0 + 2, 19, da(G, "top"))
    _dechirer(v, cx, y0, za, 1, 3.6)
    _user(v, cx, y0, za + 2, zc, 0.12)
    # porte avant : toboggan gonflé à l'ouest, porte de service fermée à l'est
    v.boite(cx - 3, y0 + 4, 11, cx - 3, y0 + 5, 12, AIR)
    coin(v, cx - 8, 1, 11, "toboggan_evacuation", "west")
    # cloison du poste, porte ouverte
    s.b(1, y0 + 4, 13, 2, y0 + 6, 13, PG)
    v.boite(cx, y0 + 6, 13, cx, y0 + 6, 13, PG)
    for d, f in ((-1, "south"), (1, "south")):
        coin(v, cx + d, y0 + 4, 14, "siege_avion", f)
        coin(v, cx + d, y0 + 4, 15, "console_navigation", "north")
    coin(v, cx, y0 + 4, 15, "console_sonar", "north")
    coin(v, cx + 2, y0 + 4, 14, "t5_sac_radio", "west")
    v.pose(cx - 2, y0 + 4, 14, "d:papiers_au_sol[facing=east]")
    # galley et première cabine
    for z in (9, 10):
        coin(v, cx + 2, y0 + 4, z, "galley_avion", "west")
    coin(v, cx - 2, y0 + 4, 10, "galley_avion", "east")
    _rangees(v, cx, y0, (6, 8), 0.0)
    for z in (za, za + 1):
        v.boite(cx - 3, y0 + 1, z, cx - 2, y0 + 8, z, AIR)
    _marches(v, cx - 3, 1, za - 1, 3)
    _plancher(v, cx, y0, za + 2, 12)
    semer(v, y0 + 4, [(cx, 9, "chariot_repas", "south"), (cx + 1, 7, "t2_valise", "west"), (cx + 1, 11, "t3_trousse_soins", "west"), (cx + 2, 5, "t1_valise_ouverte", "south"), (cx + 2, 12, "t2_sacoche", "west"), (cx, 12, "papiers_au_sol", "south")])
    semer(v, y0 + 1, [(cx, 9, "t4_caisse_radio", "north"), (cx + 1, 6, "t2_valises_anciennes", "west"), (cx - 1, 7, "cables_au_sol", "south")])
    _terre(v, cx, range(za + 4, 15), 1, 0.7)
    for x, z in ((cx - 4, 11), (cx - 4, 12), (cx - 5, 11), (cx - 5, 12)):
        if "couche_terre" in (v.nom_de(x, 1, z) or ""):
            v.pose(x, 1, z, AIR)
    v.entree(cx - 3, 0, "north")
    v.entree(cx - 9, 11, "west", principale=False)


@batiment("avion_ecrase_queue", "petit", (21, 19, 26), niveau=3, zones=("epave_avion",), cave=5, unique=True, garnir=False,
          note="avion de ligne écrasé, la queue : dernières rangées, galley arrière, dérive encore debout, un plan horizontal cassé")
def avion_ecrase_queue(v, alea, o):
    v.notes["sol"] = "enterre"
    cx, y0, zb = 10, -1, 23
    s, al = Sym(v, cx), v.alea
    for z in range(13, zb + 1):
        _tranche(v, cx, z, y0, z % 2 == 0 and z > 15)
    # cône : le ventre remonte, les flancs se resserrent, le dessus reste droit
    for j in range(12):
        z, w, bas = 12 - j, (3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 0)[j], (0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6)[j]
        s.b(0, y0 + bas, z, max(w - 1, 0), y0 + bas, z, st(G, "south", True) if j and bas != (0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6)[j - 1] else da(G, "top"))
        for y in range(bas + 1, 7 if w == 3 else 8 if w else 7):
            s.p(w, y0 + y, z, st(G, "west", True) if y == bas + 1 and w > 1 else BA if y == 4 and w == 3 else H)
        if w == 3:
            s.p(3, y0 + 6, z, wst("west"))
            s.p(2, y0 + 7, z, wst("west"))
        elif w:
            s.p(w, y0 + 7, z, wst("west"))
        s.b(0, y0 + 7, z, 1 if w > 1 else 0, y0 + 7, z, W)
        s.b(0, y0 + 8, z, 1 if w > 1 else 0, y0 + 8, z, wda())
        if w > 1:
            s.b(0, y0 + bas + 1, z, w - 1, y0 + 6, z, AIR)
            if bas <= 2:
                s.b(0, y0 + 3, z, w - 1, y0 + 3, z, da(G, "top"))
    # dérive : bord d'attaque en flèche, deux bandes bleues, sommet arraché
    for y in range(8, 17):
        z1 = 10 - int((y - 8) * 0.85)
        for z in range(0, z1 + 1):
            if y == 16 and z % 3 == 1 or y == 15 and z == 3:
                continue
            v.pose(cx, y0 + y, z, st(G, "north") if z == z1 else BA if y in (12, 13) else HU if al.random() < 0.08 else H)
    # plans horizontaux : entier à l'est, cassé à l'ouest
    for d in range(1, 9):
        for z in range(1 + d // 4, 7 - d // 2 + 1):
            v.pose(cx + d, y0 + 6, z, da(G, "top"))
            if d < 4:
                v.pose(cx - d, y0 + 6, z, da(G, "top") if d < 3 or z % 2 else HB)
    for i, (x, z) in enumerate(((2, 4), (3, 4), (4, 4), (2, 5), (3, 5), (4, 5), (5, 5), (3, 6), (4, 6))):      # le bout cassé, au sol
        v.pose(x, 1, z, da(G))
    s.p(0, y0 + 7, 0, G)
    _dechirer(v, cx, y0, zb, -1, 4.0)
    _user(v, cx, y0, 12, zb - 2, 0.2)
    # dedans : deux rangées, galley arrière, cloison étanche au fond
    s.b(0, y0 + 4, 11, 2, y0 + 6, 11, PG)
    v.boite(cx, y0 + 4, 11, cx, y0 + 5, 11, AIR)
    _rangees(v, cx, y0, (17, 19), 0.1)
    for d, f in ((-2, "east"), (2, "west")):
        coin(v, cx + d, y0 + 4, 13, "galley_avion", f)
    for z in (zb, zb - 1):
        v.boite(cx - 3, y0 + 1, z, cx - 2, y0 + 8, z, AIR)
    _marches(v, cx - 3, 1, zb, 2, "north")
    _plancher(v, cx, y0, zb - 2, 12)
    semer(v, y0 + 4, [(cx, 14, "chariot_repas", "south"), (cx + 1, 16, "t2_sac_sport", "west"), (cx + 1, 19, "t2_valise", "south"), (cx, 12, "t3_loot_police_1", "south"), (cx, 18, "t1_valise_ouverte", "south"), (cx, 9, "t3_malle_balisage", "south"), (cx - 1, 15, "jonchee", "south")])
    semer(v, y0 + 1, [(cx, 15, "t4_sac_marin", "south"), (cx + 1, 19, "t1_valise_ouverte", "west"), (cx - 1, 20, "t2_valise", "east")])
    _terre(v, cx, range(9, zb - 1), 1, 0.75)
    v.entree(cx - 3, 25, "south")


@batiment("avion_ecrase_aile", "petit", (32, 9, 24), niveau=3, zones=("epave_avion",), cave=4, unique=True, garnir=False, note="aile gauche arrachée, couchée au sol avec son réacteur brûlé ; le bout se relève un peu")
def avion_ecrase_aile(v, alea, o):
    v.notes["sol"] = "enterre"
    al = v.alea
    dent = al.uniform(0, 2.4, 14)
    for i in range(29):
        av, ar = 15 - int(i * 0.30), 5 - int(i * 0.05)               # bord d'attaque en flèche, bord de fuite presque droit
        h = 1.0 + max(0, i - 11) * 0.11
        for z in range(ar, av + 1):
            if i < dent[z % 14]:
                continue
            x, y, demi = 2 + i, int(h), h % 1 >= 0.5
            e = HB if i < dent[z % 14] + 1.1 or 7 <= i <= 11 and z > av - 4 and al.random() < 0.6 else G
            if i <= 11:
                v.pose(x, 0, z, G)
                v.pose(x, 1, z, st(G, "north") if z == av else st(G, "south") if z == ar else e)
                if ar + 2 <= z <= av - 3 and i < 9:
                    v.pose(x, 2, z, da(G))
            else:
                v.pose(x, y, z, da(G, "top" if demi else "bottom"))
                if z in (ar + 1, av - 1) and i < 22 and y > 1 and not demi:
                    v.pose(x, y - 1, z, da(G, "top"))
    # réacteur sous l'aile, à demi enterré, entrée d'air vers le nez
    _nacelle(v, 11, 1, 13, 19, (19,))
    for x in (10, 11, 12):
        for y in (0, 1, 2):
            v.pose(x, y, 18, "polished_blackstone")
        v.pose(x, 0, 19, "coarse_dirt")
    semer(v, 1, [(5, 18, "t3_loot_crash_2", "south"), (17, 13, "gravats", "south"), (20, 3, "d:pneu", "south"), (7, 2, "cables_au_sol", "south")])
    for z in range(6, 13, 2):                                        # longerons à nu à l'emplanture
        v.pose(2 + int(dent[z % 14]), 1, z, "iron_bars")
    v.entree(11, 21, "south")


@batiment("avion_ecrase_bout_aile", "petit", (20, 9, 11), niveau=1, zones=("epave_avion",), cave=3, unique=True, garnir=False, note="bout de l'aile droite, planté de biais dans la terre")
def avion_ecrase_bout_aile(v, alea, o):
    v.notes["sol"] = "enterre"
    dent = v.alea.uniform(0, 2.2, 11)
    for i in range(17):
        av, ar, h = 8 - int(i * 0.18), 2 + int(i * 0.10), 0.0 + i * 0.13
        for z in range(ar, av + 1):
            if i < dent[z]:
                continue
            v.pose(1 + i, int(h), z, HB if i < dent[z] + 1 else da(G, "top" if h % 1 >= 0.5 else "bottom") if h >= 1 else G)
    for z in range(4, 7):                                            # ailette du bout
        for y in range(2, 6):
            if z - 4 >= y - 4:
                v.pose(17, y, z, BA if y == 4 else H)
    v.entree(8, 10, "south")


@batiment("avion_ecrase_reacteur", "petit", (13, 8, 18), niveau=2, zones=("epave_avion",), cave=4, unique=True, garnir=False, note="réacteur droit, tombé le premier : à demi enterré dans son sillon")
def avion_ecrase_reacteur(v, alea, o):
    v.notes["sol"] = "enterre"
    _nacelle(v, 6, 2, 6, 13, (12, 13), 0.3)
    for x in (5, 6, 7):
        for y in (1, 2, 3):
            v.pose(x, y, 11, "polished_blackstone")
    v.pose(6, 2, 12, da(G, "top"))
    for z, r in ((5, 1), (4, 1), (3, 0)):                            # tuyère
        for x in range(6 - r, 7 + r):
            for y in range(2 - r, 3 + r):
                if r and abs(x - 6) == 1 and abs(y - 2) == 1:
                    v.pose(x, y, z, st(G, "west" if x > 6 else "east", y < 2))
                else:
                    v.pose(x, y, z, HB if z == 5 else G)
    for x, y, z in ((6, 4, 10), (7, 4, 10), (7, 4, 9)):              # capot arraché
        v.pose(x, y, z, "iron_bars" if x == 6 else AIR)
    semer(v, 1, [(10, 6, "t2_loot_crash_7", "south"), (2, 9, "gravats", "south"), (10, 12, "cables_au_sol", "west")])
    v.entree(6, 15, "south")
