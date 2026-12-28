"""Le visage de la maquette (visage2.visage), coupé en morceaux que le jeu assemble selon les choix du joueur.

Repère de tous les morceaux du visage : 128 x 128 (le devant de la tête). Les yeux et les sourcils sont dessinés autour de (0, 0) : le jeu les pose
(écart, hauteur et taille viennent des curseurs du créateur). Les couleurs sont symboliques (symboles.py).
"""
from mains import *

PEAU_ = V("peau")
IRIS = V("iris")
CHEV = V("ch_c")
LEVRES = V("levres")
SOURCILS_ = V("sourcils")
T = tons(PEAU_)

# formes d'œil du créateur (identifiants de Catalog.EYE_SHAPES) : (forme de la maquette, rotation du coin extérieur en degrés)
YEUX["rond"] = ("M-12.4,3.6 C-10,-8.6 3,-12.6 13,-3 C10.6,7 -1,9.6 -12.4,3.6 Z", "M-14,5 C-11.6,-10 3.4,-15.2 14.8,-4.4 C15,-3 14.2,-2.2 12.8,-2.6 C4,-10.8 -8.4,-6.8 -12.2,4.2 Z", "M-10,-8.6 C-4,-16 7,-16.4 15,-10", 8.0, -1.7)
YEUX["tombant"] = ("M-13,2.6 C-10,-5.4 2,-8.6 13.5,-2.2 C10.5,5.4 -1,7.6 -13,2.6 Z", "M-14.6,4.0 C-11.4,-8.4 2.4,-13 15.6,-3.4 C15.8,-.8 15,.2 13.6,-.2 C3.4,-6.4 -8.4,-3 -12.6,3.0 Z", "M-11,-8.4 C-4,-15.4 6,-15.6 15,-9.4", 7.6, -1.2)
FORMES_OEIL = {"round": ("rond", 0), "almond": ("homme", 0), "narrow": ("plisse", 0), "hooded": ("tombant", 0), "upturned": ("homme", -8), "downturned": ("homme", 8)}
TAILLES_IRIS = (.86, .93, 1.0, 1.07, 1.14)

SOURCILS["plat"] = "M-14,1.6 C-13.8,-1.4 -12.4,-2.6 -9,-2.9 C0,-3.6 9,-3.6 17.5,-2.4 C9,-.2 1,.6 -8,1.9 C-11,2.6 -13.6,3.2 -14,1.6 Z"
FORMES_SOURCIL = {"natural": "droit", "thick": "epais", "thin": "fin", "arched": "arque", "straight": "plat", "angled": "fronce"}


def un_oeil(forme, iris, s, etat=2):
    """etat : 2 ouvert, 1 à demi fermé, 0 fermé (clignement)."""
    nom, angle = FORMES_OEIL[forme]
    f, c, p, ri, iy = YEUX[nom]
    YEUX["_jeu"] = (f, c, p, ri * TAILLES_IRIS[iris], iy)
    paupiere = mel(T["c"], T["o1"], .45)
    enc = mel(som(CHEV, .55), "#1b1214", .55)
    if etat == 0:
        o = (P("M-16,3 C-14,-12 4,-19 18,-8 C15,4 4,11 -4,10 C-11,9 -15,7 -16,3 Z", T["o1"], .55) + P(f, paupiere) + L(p, T["o2"], 1.7, .9) + L("M-12.6,3.6 C-6,8.2 5,7.8 13.2,1.0", enc, 2.1)
             + L("M-9,6.4 l-1.6,2.2 M-2,8 l-.6,2.4 M5.4,7 l1,2.2", enc, 1.1))
        o = f'<g transform="scale({s} 1)">{o}</g>'
    else:
        o = oeil(s, 0, 0, T, IRIS, CHEV, dict(oeil="_jeu"))
        if etat == 1:
            o += f'<g transform="scale({s} 1)">' + coupe(f, P(f"M-22,-22 H22 V{iy + .6} C8,{iy - 2.6} -6,{iy - 1.6} -22,{iy + 3.2} Z", paupiere)) + L(f"M-13.2,{iy + 2.4} C-6,{iy - 1.4} 6,{iy - 2.6} 13.6,{iy + .4}", enc, 2.0) + "</g>"
    return f'<g transform="rotate({angle * s})">{o}</g>' if angle else o


def un_sourcil(style, s):
    return sourcil(s, 0, 0, SOURCILS_, dict(sourcils=FORMES_SOURCIL[style]))


def fond():
    """La peau du visage : grands plans, joues, ombre des cheveux, ombres du nez."""
    t = T
    o = R(0, 0, 128, 128, t["c"])
    o += flou_(P("M-6,60 L4,64 C7,88 14,108 32,124 L30,134 L-6,134 Z", t["o1"], .75) + P("M134,52 L123,60 C121,88 113,108 96,124 L98,134 L134,134 Z", t["o1"], .95), .9)
    o += flou_(P("M20,80 C28,76 40,80 44,86 C38,96 26,96 20,80 Z", t["l"], .55) + P("M108,80 C100,76 88,80 84,86 C90,96 102,96 108,80 Z", t["l"], .38) + EL(64, 119, 14, 6, t["l"], .5), 1.6)
    o += flou_(EL(24, 91, 11, 5.5, t["r"], .24) + EL(104, 91, 11, 5.5, t["r"], .24), 2.6)
    o += flou_(P("M-6,-6 L134,-6 L134,13 C100,19 30,19 -6,13 Z", t["o1"], .8), .9)
    o += flou_(P("M75,62 C74,72 76,80 80,86 C76,94 58,95 50,89 L54,84 L72,84 Z", t["o1"], 1), .7)
    return o


Y_BOUCHE = 105
BOUCHES = {"neutral": (.5, False, 1.0), "full": (.8, True, 1.0), "thin": (.2, False, .62), "smile": (3.0, False, 1.0), "frown": (-1.8, False, 1.0)}


def bouche(style):
    """La bouche fermée, autour de (64, 105) ; le jeu l'élargit ou la resserre (curseur)."""
    t, y, lev = T, Y_BOUCHE, LEVRES
    d, pleine, k = BOUCHES[style]
    w = 17 if pleine else 18
    x0, x1 = 64 - w, 64 + w
    if pleine:
        o = P(f"M{x0},{y - d} C54,{y - 3.4} 59,{y - 5.4} 61.4,{y - 4.8} C63,{y - 3.8} 65,{y - 3.8} 66.6,{y - 4.8} C69,{y - 5.4} 74,{y - 3.4} {x1},{y - d} C74,{y + 2} 54,{y + 2} {x0},{y - d} Z", som(lev, .16))
        o += P(f"M{x0 + 2},{y - d + .8} C55,{y + 2} 73,{y + 2} {x1 - 2},{y - d + .8} C76,{y + 8.4} 52,{y + 8.4} {x0 + 2},{y - d + .8} Z", lev) + P(f"M57,{y + 4} C60,{y + 5.6} 65,{y + 5.6} 68,{y + 4} C65,{y + 3.2} 60,{y + 3.2} 57,{y + 4} Z", cla(lev, .5), .85)
    else:
        o = P(f"M{x0 + 3},{y - d + .4} C56,{y - 3 * k} 72,{y - 3 * k} {x1 - 3},{y - d + .4} C74,{y + 2} 54,{y + 2} {x0 + 3},{y - d + .4} Z", mel(t["o1"], lev, .4))
        o += P(f"M{x0 + 5},{y + .6} C57,{y + 2} 71,{y + 2} {x1 - 5},{y + .6} C74,{y + 2 + 4.6 * k} 54,{y + 2 + 4.6 * k} {x0 + 5},{y + .6} Z", lev, .95)
    sourit = 1 if style == "smile" else 0
    o += L(f"M{x0 - .4},{y - d} C54,{y + 1.6 + sourit} 74,{y + 1.6 + sourit} {x1 + .4},{y - d}", mel(t["o3"], som(lev, .6), .5), 2.0)
    o += P(f"M54,{y + 10} C60,{y + 12.4} 68,{y + 12.4} 74,{y + 10} C68,{y + 11} 60,{y + 11} 54,{y + 10} Z", t["o2"], .7)
    return o


MASQUES_BARBE = {
    "courte": "M-4,66 L5,68 C7,82 10,90 18,95 C28,99 38,97 46,95.5 C52,92 58,91.4 64,93 C70,91.4 76,92 82,95.5 C90,97 100,99 110,95 C118,90 121,82 123,68 L132,66 L132,134 L-4,134 Z",
    "bouc": "M44,97 C52,92 58,91.4 64,93 C70,91.4 76,92 84,97 C88,106 87,118 80,124 L48,124 C41,118 40,106 44,97 Z",
    "moustache": "M42,101 C48,93 58,91 64,93.4 C70,91 80,93 86,101 C80,100.4 72,101 64,100.4 C56,101 48,100.4 42,101 Z",
    "collier": "M-4,66 L5,68 C8,90 22,108 44,116 C54,119 74,119 84,116 C106,108 120,90 123,68 L132,66 L132,134 L-4,134 Z"}
# barbes du créateur (Catalog.FACIAL_HAIR) : (forme, opacité, nombre de poils) ; la barbe fournie garde la courte dessous (sous un casque, le volume est caché)
BARBES = {"stubble": ("courte", .46, 520), "mustache": ("moustache", .86, 420), "goatee": ("bouc", .84, 420), "chinstrap": ("collier", .80, 420), "short_beard": ("courte", .80, 420),
          "full_beard": ("courte", .80, 420)}


def barbe(style):
    t, y, ch = T, Y_BOUCHE, CHEV
    forme, opacite, nb = BARBES[style]
    m = MASQUES_BARBE[forme]
    x0, x1 = 64 - 18, 64 + 18
    trou = f"M{x0 - 1.4},{y - .6} C54,{y - 5} 74,{y - 5} {x1 + 1.4},{y - .6} C78,{y + 8.6} 50,{y + 8.6} {x0 - 1.4},{y - .6} Z"
    i = uid("m")
    cb = mel(som(ch, .06), t["o2"], .42)
    rg = np.random.default_rng(5)
    poils = "".join(L(f"M{x:.1f},{q:.1f} l{(x - 64) * .03:.2f},{3.4:.1f}", som(ch, .30), .75, .45) for x, q in zip(rg.uniform(0, 128, nb), rg.uniform(68, 126, nb)))
    return (f'<mask id="{i}"><path d="{m}" fill="#fff"/>' + ("" if forme == "moustache" else f'<path d="{trou}" fill="#000"/>' + (P("M58,113 C61,118 67,118 70,113 C67,114.5 61,114.5 58,113 Z", "#000", .8) if forme != "collier" else ""))
            + f'</mask><g mask="url(#{i})" opacity="{opacite}">' + R(-4, 60, 136, 74, cb) + poils + "</g>")


def barbe_cote(style):
    """La barbe sur les côtés de la tête (tour de 32 x 8)."""
    forme, opacite, _ = BARBES[style]
    if forme not in ("courte", "collier"):
        return ""
    cb = mel(mel(som(CHEV, .06), T["o2"], .42), T["c"], 1 - opacite)
    if forme == "collier":
        return P("M8.1,4.4 L7,4.2 L6.2,4.1 C6.3,5.8 6.8,7 7.6,8.2 L8.1,8.2 Z M15.9,4.4 L17,4.2 L17.8,4.1 C17.7,5.8 17.2,7 16.4,8.2 L15.9,8.2 Z", cb)
    return P("M8.1,4.1 L7,3.9 L5.6,3.6 L5.2,2.4 L4.4,2.4 C4.4,5 4.8,6.4 6.2,8.2 L8.1,8.2 Z M15.9,4.1 L17,3.9 L18.4,3.6 L18.8,2.4 L19.6,2.4 C19.6,5 19.2,6.4 17.8,8.2 L15.9,8.2 Z", cb)


SANG, SANG2 = "#3f1512", "#5f2019"                    # sang sombre, presque brun (goût du propriétaire)


def marque(nom):
    t = T
    if nom == "freckles":
        return "".join(EL(x, q, r * 1.15, r, t["o2"], .75) for x, q, r in ((38, 83, 1.1), (43, 88, .9), (33, 88, 1.2), (28, 84, .9), (24, 89, 1.0), (48, 83, .9), (36, 93, .8), (90, 83, 1.1), (85, 88, .9), (95, 88, 1.2),
                                                                             (100, 84, .9), (104, 89, 1.0), (80, 83, .9), (92, 93, .8)))
    if nom == "scar_brow":
        return L("M97,34 L87,56", t["o2"], 3.6) + L("M97.4,34.6 L87.6,55.4", t["l"], 1.5) + L("M84,76 L81,86", t["o2"], 3.0) + L("M84.3,76.6 L81.4,85.4", t["l"], 1.2)
    if nom == "scar_left":
        return L("M15,80 L31,99", t["o2"], 3.2) + L("M15.6,80.6 L30.6,98.4", t["l"], 1.3)
    if nom == "scar_right":
        return f'<g transform="translate(128 0) scale(-1 1)">{marque("scar_left")}</g>'
    if nom == "mole":
        return EL(88, 98, 1.5, 1.5, t["o3"])
    rg = np.random.default_rng(11)
    if nom == "dirt":
        c = "#4d3a28"
        o = flou_("".join(EL(x, y, rx, ry, c, .34, a) for x, y, rx, ry, a in ((22, 74, 12, 6, -20), (100, 100, 13, 6, 15), (72, 22, 16, 5, 4), (52, 118, 12, 4, -6), (112, 60, 6, 9, 0))), 2.2)
        return o + "".join(EL(x, y, r, r * .7, c, .5) for x, y, r in zip(rg.uniform(8, 120, 26), rg.uniform(14, 124, 26), rg.uniform(.5, 1.3, 26)))
    if nom == "blood":
        o = P("M96,20 C101,21 104,26 102,32 C103,40 100,46 101,54 C101,58 97,58 97,54 C97,46 95,40 95,33 C92,28 92,22 96,20 Z", SANG) + P("M104,30 C106,36 105,44 106,50 C106,53 103,53 103,50 C103,44 102,36 104,30 Z", SANG)
        o += P("M97,24 C99,25 100,28 99,31 C98,29 97,27 97,24 Z", SANG2, .9) + EL(99, 55.5, 1.6, 2.2, SANG) + EL(104.5, 52, 1.2, 1.8, SANG)
        return o + "".join(EL(x, y, r, r, SANG, .9) for x, y, r in ((88, 30, 1.2), (110, 40, .9), (92, 62, .8), (30, 104, 1.1), (36, 110, .7), (26, 112, .8)))
    raise KeyError(nom)


def tour_tete():
    """Les côtés et le dos de la tête (32 x 8) : la peau, une ombre vers le cou."""
    return R(0, 0, 32, 8, T["c"]) + flou_(P("M0,6.7 C3,7.2 6,6.6 8,5.6 L8,8.2 L0,8.2 Z M16,5.6 C18,6.6 21,7.2 24,6.7 L24,8.2 L16,8.2 Z M24,7 L32,7 L32,8.2 L24,8.2 Z", T["o1"], .9), .06)


def usure(nom):
    """Vêtements usés : taches posées sur un morceau de 16 x 12 (le jeu les étire sur le torse, les manches et les jambes)."""
    rg = np.random.default_rng({"dusty": 21, "dirty": 22, "bloody": 23}[nom])
    if nom == "dusty":
        return flou_("".join(EL(x, y, rx, rx * .6, "#cbbf9f", .30, a) for x, y, rx, a in zip(rg.uniform(0, 16, 22), rg.uniform(5, 12.5, 22), rg.uniform(.8, 2.2, 22), rg.uniform(-30, 30, 22))), .35)
    if nom == "dirty":
        o = flou_("".join(EL(x, y, rx, rx * .55, "#4a3826", .42, a) for x, y, rx, a in zip(rg.uniform(0, 16, 26), rg.uniform(1, 12.5, 26), rg.uniform(.7, 2.0, 26), rg.uniform(-40, 40, 26))), .28)
        return o + "".join(EL(x, y, r, r * .7, "#3a2b1d", .55) for x, y, r in zip(rg.uniform(0, 16, 40), rg.uniform(.5, 12, 40), rg.uniform(.06, .2, 40)))
    o = ""
    for x, y, r in zip(rg.uniform(.5, 15.5, 9), rg.uniform(1, 9, 9), rg.uniform(.5, 1.25, 9)):
        l = rg.uniform(.8, 2.6)
        o += P(f"M{x - r:.2f},{y:.2f} C{x - r:.2f},{y - r * .8:.2f} {x + r:.2f},{y - r * .8:.2f} {x + r:.2f},{y:.2f} C{x + r:.2f},{y + r * .7:.2f} {x + r * .3:.2f},{y + r * .6:.2f} {x + r * .22:.2f},{y + l:.2f} "
               f"C{x + r * .2:.2f},{y + l + .3:.2f} {x - r * .2:.2f},{y + l + .3:.2f} {x - r * .2:.2f},{y + l:.2f} C{x - r * .3:.2f},{y + r * .6:.2f} {x - r:.2f},{y + r * .7:.2f} {x - r:.2f},{y:.2f} Z", SANG, .92)
        o += EL(x - r * .3, y - r * .2, r * .3, r * .2, SANG2, .8)
    return o + "".join(EL(x, y, r, r, SANG, .9) for x, y, r in zip(rg.uniform(0, 16, 30), rg.uniform(.5, 12, 30), rg.uniform(.05, .16, 30)))


OUVERTURE = (0, 1.25, 2.5, 3.75, 1.5, 2.7, 1.5, 1.0)        # mêmes huit formes que FaceState : repos, petit, A, A fort, E/I, O, OU, S/F/CH
LARGEUR = (1, .98, .95, .9, 1.12, .72, .56, 1.04)
DENTS = (0, 0, 1, 1, 1, 0, 0, 2)


def parle(n):
    """La bouche qui parle (forme n de FaceState), autour de (64, 105)."""
    t, y, lev = T, Y_BOUCHE, LEVRES
    w, h = 17 * LARGEUR[n], OUVERTURE[n] * 2.5
    x0, x1 = 64 - w, 64 + w
    yh, yb = y - h * .38, y + h * .92
    cav = f"M{x0 + 1},{y} C{64 - w * .55},{yh - h * .25} {64 + w * .55},{yh - h * .25} {x1 - 1},{y} C{64 + w * .55},{yb + h * .3} {64 - w * .55},{yb + h * .3} {x0 + 1},{y} Z"
    o = P(f"M{x0},{y} C{64 - w * .5},{yh - h * .25 - 3.6} {64 + w * .5},{yh - h * .25 - 3.6} {x1},{y} C{64 + w * .5},{yh - h * .2} {64 - w * .5},{yh - h * .2} {x0},{y} Z", mel(t["o1"], lev, .45))
    o += P(f"M{x0 + 1},{y} C{64 - w * .5},{yb + h * .25} {64 + w * .5},{yb + h * .25} {x1 - 1},{y} C{64 + w * .5},{yb + h * .3 + 5.2} {64 - w * .5},{yb + h * .3 + 5.2} {x0 + 1},{y} Z", lev, .95)
    dedans = R(x0 - 2, yh - 6, 2 * w + 4, h * 3 + 12, "#2a1213")
    if DENTS[n] == 1:
        dedans += R(x0, yh - 6, 2 * w, 6 + h * .42, "#efe6da") + EL(64, yb + h * .2, w * .62, h * .55, "#8a4a46")
    elif DENTS[n] == 2:
        dedans += R(x0, yh - 6, 2 * w, h * 3 + 12, "#efe6da") + L(f"M{x0},{y + h * .2} H{x1}", "#b9aea2", .7)
    elif h > 5:
        dedans += EL(64, yb + h * .25, w * .6, h * .5, "#8a4a46")
    o += coupe(cav, dedans) + L(cav, mel(t["o3"], som(lev, .6), .5), 1.2)
    o += P(f"M54,{yb + 9} C60,{yb + 11.4} 68,{yb + 11.4} 74,{yb + 9} C68,{yb + 10} 60,{yb + 10} 54,{yb + 9} Z", t["o2"], .7)
    return o
