#!/usr/bin/env python3
"""Animations du Kukri HeraliZ, vue 1re personne. Tout est décrit dans le repère des yeux (x à droite, y en haut, z vers soi,
en points : 16 = 1 bloc), puis écrit en clés Bedrock par rig.py.

Une clé d'arme : (temps, place de la prise, direction de la lame, direction du tranchant[, élan]) ; une clé de bras : (temps,
direction du coude vers le poing, côté droit du bras[, élan]). élan 0 : la pose est tenue ; 1 : on passe sans s'arrêter."""
import math

import numpy as np

import fabrique
import kukri_modele as K
import rig as RG
from pistes import Piste, PisteRot, repere, repere_bras

PRISE = (-3.75, -0.15, 0.0)
SON = "heralisz_melee:melee/"

# pose de repos
G0 = (10.4, -9.4, -17.5)
D0, F0 = (-0.46, 0.82, -0.34), (-0.80, -0.42, 0.08)
A0, X0 = (-0.14, 0.28, -0.95), (1.0, 0.05, 0.0)
LG0, LA0, LX0 = (-9.6, -9.8, -15.5), (0.35, 0.62, -0.70), (1.0, 0.0, 0.1)
COMMUN = {"righthand_1": {"scale": [1, 1.5, 1]}, "lefthand_1": {"scale": [1, 1.5, 1]}}


def rig(geo):
    F = fabrique.Fabrique("kukri", origine=(1.4, 0.50))
    return RG.Rig(geo, "kukri", F, PRISE)


def suite(R, duree, arme, bras, gauche=(), cam=(), tour=None, ancre=None, main=None, sons=(), roule=None, boucle=False, os=None):
    """Assemble les pistes. Les listes commencent et finissent à la pose de repos si on ne le dit pas.
    tour : degrés autour de l'épaisseur de la lame (la lame tourne dans son plan) ; roule : autour de son axe long ;
    ancre : point de la lame placé par « arme » (prise, anneau...) ; main : décalage du poing par rapport à l'ancre."""
    def bornes(l, repos):
        l = [tuple(k) for k in l]
        if not l or l[0][0] > 1e-6:
            l.insert(0, (0.0,) + repos)
        if l[-1][0] < duree - 1e-6:
            l.append((duree,) + repos)
        return l
    a = bornes(arme, (G0, D0, F0))
    b = bornes(bras, (A0, X0))
    g = bornes(gauche, (LG0, LA0, LX0))
    c = bornes(cam, ((0, 0, 0),))
    el = lambda k, n: (k[n],) if len(k) > n else ()
    pG = Piste([(k[0], k[1]) + el(k, 4) for k in a])
    pR = PisteRot([(k[0], repere(k[2], k[3])) + el(k, 4) for k in a])
    pB = PisteRot([(k[0], repere_bras(k[1], k[2])) + el(k, 3) for k in b])
    pL = Piste([(k[0], k[1]) + el(k, 4) for k in g])
    pLR = PisteRot([(k[0], repere_bras(k[2], k[3])) + el(k, 4) for k in g])
    pC = Piste([(k[0], k[1]) + el(k, 2) for k in c])
    pT = Piste(tour) if tour else None
    pRo = Piste(roule) if roule else None
    pA = Piste(ancre) if ancre else None
    pM = Piste(main) if main else None

    def etat(t):
        r = pR.en(t)
        if pRo:
            r = r @ RG.M.rot_axe((1, 0, 0), pRo.nombre(t))
        if pT:
            r = r @ RG.M.rot_axe((0, 0, 1), pT.nombre(t))
        an = pA.en(t) if pA else np.array(PRISE)
        p = pG.en(t)
        poing = p if pM is None else p + pM.en(t)
        e = {"arme": (p, r, an), "droit": (poing, pB.en(t)), "gauche": (pL.en(t), pLR.en(t)), "camera": tuple(pC.en(t))}
        if os:
            e["os"] = os(t)
        return e
    return RG.Geste(R, duree, etat, sons, boucle)


def melee_1(R):
    """Taillade : du haut à droite vers le bas à gauche. Armé court par-dessus l'épaule, coup franc (le ventre de la lame passe
    au réticule à 0,16 s), la lame s'arrête en bas à gauche avec un petit rebond, puis le bras la ramène par le bas."""
    arme = [
        (0.082, (14.6, 1.0, -13.2), (0.14, 0.94, 0.30), (-0.66, 0.24, -0.71), 0.25),
        (0.122, (11.6, 0.9, -15.4), (-0.04, 0.94, -0.34), (-0.84, -0.28, -0.46)),
        (0.158, (6.0, -3.0, -15.6), (-0.60, 0.56, -0.57), (-0.62, -0.78, -0.10), 1.1),
        (0.190, (0.2, -6.6, -15.4), (-0.92, 0.12, -0.37), (-0.24, -0.96, 0.10)),
        (0.230, (-3.8, -8.2, -15.2), (-0.90, -0.12, -0.42), (0.04, -0.96, 0.28), 0.6),
        (0.305, (-5.2, -8.9, -15.0), (-0.86, -0.22, -0.46), (0.10, -0.94, 0.33), 0.0),
        (0.400, (-4.8, -8.9, -15.1), (-0.87, -0.17, -0.46), (0.06, -0.95, 0.29), 0.4),
        (0.560, (-0.8, -10.8, -15.6), (-0.90, 0.14, -0.41), (-0.18, -0.96, 0.14)),
        (0.730, (6.8, -11.2, -16.8), (-0.72, 0.62, -0.31), (-0.62, -0.78, -0.04)),
        (0.890, (10.9, -9.2, -17.7), (-0.42, 0.84, -0.34), (-0.82, -0.40, 0.10), 0.35),
        (1.080, G0, D0, F0, 0.0),
        (1.250, G0, D0, F0),
    ]
    bras = [
        (0.082, (-0.05, 0.66, -0.75), (1.0, 0.05, 0.0), 0.25),
        (0.122, (-0.14, 0.52, -0.84), (0.98, 0.15, -0.10)),
        (0.158, (-0.20, 0.42, -0.88), (0.96, 0.15, -0.20)),
        (0.190, (-0.34, 0.36, -0.87), (0.93, 0.12, -0.36)),
        (0.230, (-0.46, 0.34, -0.82), (0.88, 0.12, -0.46), 0.6),
        (0.305, (-0.50, 0.34, -0.80), (0.86, 0.12, -0.50), 0.0),
        (0.400, (-0.49, 0.34, -0.80), (0.86, 0.12, -0.49), 0.4),
        (0.560, (-0.38, 0.32, -0.87), (0.92, 0.12, -0.38)),
        (0.730, (-0.24, 0.28, -0.93), (0.96, 0.10, -0.24)),
        (0.890, (-0.13, 0.30, -0.95), (1.0, 0.05, 0.0), 0.35),
        (1.080, A0, X0, 0.0), (1.250, A0, X0),
    ]
    gauche = [
        (0.090, (-8.6, -9.0, -15.2), (0.32, 0.64, -0.70), LX0),
        (0.205, (-13.4, -13.8, -13.6), (0.46, 0.58, -0.67), LX0),
        (0.400, (-14.6, -15.4, -13.0), (0.48, 0.58, -0.66), LX0, 0.2),
        (0.800, (-10.0, -10.2, -15.3), LA0, LX0),
        (1.080, LG0, LA0, LX0, 0.0), (1.250, LG0, LA0, LX0),
    ]
    cam = [
        (0.080, (0.55, -0.45, -0.7)), (0.165, (-0.80, 1.15, 1.35)), (0.235, (-1.00, 1.35, 1.0), 0.0), (0.42, (0.22, -0.25, -0.35)),
        (0.66, (-0.06, 0.08, 0.08)), (0.90, (0.0, 0.0, 0.0), 0.0), (1.250, (0, 0, 0))]
    sons = [(0.02, SON + "executor/executor_swing_a"), (0.42, SON + "executor/executor_rotate_a")]
    return suite(R, 1.25, arme, bras, gauche, cam, sons=sons)


def melee_2(R):
    """Revers : du haut à gauche vers le bas à droite, le tranchant mène le coup ; la lame s'arrête à droite, puis le poignet la
    retourne et la remet en garde."""
    arme = [
        (0.085, (-7.2, 0.6, -13.6), (-0.50, 0.80, 0.33), (0.62, 0.08, -0.78), 0.25),
        (0.124, (-7.4, -1.0, -15.0), (-0.22, 0.92, -0.32), (0.76, -0.04, -0.65)),
        (0.160, (-4.0, -4.4, -16.2), (0.46, 0.56, -0.69), (0.70, -0.71, -0.10), 1.1),
        (0.194, (2.4, -7.6, -15.8), (0.88, 0.14, -0.45), (0.12, -0.98, -0.08)),
        (0.236, (6.4, -8.8, -15.4), (0.88, 0.04, -0.48), (-0.05, -0.99, -0.02), 0.6),
        (0.312, (7.8, -9.4, -15.2), (0.84, 0.00, -0.54), (-0.06, -0.99, 0.08), 0.0),
        (0.410, (7.5, -9.3, -15.3), (0.85, 0.05, -0.53), (-0.03, -1.0, 0.04), 0.4),
        (0.560, (8.8, -10.8, -16.0), (0.64, 0.46, -0.62), (0.42, -0.88, -0.20)),
        (0.700, (9.8, -11.2, -16.8), (0.02, 0.88, -0.47), (-0.30, -0.50, -0.81)),
        (0.860, (10.7, -9.3, -17.7), (-0.42, 0.84, -0.34), (-0.84, -0.36, 0.05), 0.35),
        (1.060, G0, D0, F0, 0.0),
        (1.250, G0, D0, F0),
    ]
    bras = [
        (0.085, (-0.52, 0.66, -0.55), (0.72, 0.15, -0.66), 0.25),
        (0.124, (-0.52, 0.62, -0.59), (0.74, 0.15, -0.65)),
        (0.160, (-0.46, 0.42, -0.78), (0.84, 0.15, -0.50)),
        (0.194, (-0.42, -0.02, -0.91), (0.90, 0.15, -0.42)),
        (0.236, (-0.10, 0.02, -0.99), (0.99, 0.10, -0.10), 0.6),
        (0.312, (0.04, 0.05, -0.998), (1.0, 0.05, 0.04), 0.0),
        (0.410, (0.02, 0.05, -0.998), (1.0, 0.05, 0.02), 0.4),
        (0.560, (0.0, 0.12, -0.99), (1.0, 0.0, 0.0)),
        (0.700, (-0.06, 0.22, -0.97), (1.0, 0.0, 0.0)),
        (0.860, (-0.13, 0.29, -0.95), (1.0, 0.05, 0.0), 0.35),
        (1.060, A0, X0, 0.0), (1.250, A0, X0),
    ]
    gauche = [
        (0.080, (-12.0, -12.6, -14.4), (0.40, 0.60, -0.69), LX0),
        (0.200, (-15.0, -15.6, -13.0), (0.48, 0.58, -0.66), LX0),
        (0.360, (-13.6, -13.8, -13.6), (0.46, 0.58, -0.67), LX0),
        (0.780, (-9.9, -10.1, -15.4), LA0, LX0),
        (1.060, LG0, LA0, LX0, 0.0), (1.250, LG0, LA0, LX0),
    ]
    cam = [
        (0.080, (0.50, 0.55, 0.7)), (0.168, (-0.70, -1.15, -1.35)), (0.240, (-0.90, -1.30, -1.0), 0.0), (0.42, (0.20, 0.25, 0.35)),
        (0.66, (-0.05, -0.08, -0.08)), (0.90, (0.0, 0.0, 0.0), 0.0), (1.250, (0, 0, 0))]
    sons = [(0.07, SON + "executor/executor_swing_b"), (0.42, SON + "executor/executor_rotate_b")]
    return suite(R, 1.25, arme, bras, gauche, cam, sons=sons)


BAGUE = (-7.50, -0.66, 0.0)      # centre de l'anneau
CENTRE = (0.9, -0.2, 0.0)        # point d'équilibre : la lame lancée tourne autour


def inspect(R):
    """Inspection (7,2 s) : la lame présentée à plat sur la main gauche, un reflet la parcourt ; elle se dresse et montre
    l'autre joue ; la main glisse jusqu'à l'anneau et le Kukri fait deux tours autour de l'index ; lancer, un tour en l'air,
    reprise ; retour en garde."""
    P1, D1, F1 = (6.6, -4.4, -13.8), (-0.95, 0.27, -0.16), (-0.24, -0.94, 0.22)
    P2, D2, F2 = (4.6, -6.6, -14.6), (-0.10, 0.97, -0.22), (-0.98, -0.12, -0.06)
    P3, D3, F3 = (7.4, -5.6, -21.0), (-0.36, 0.92, -0.10), (-0.92, -0.37, -0.12)      # l'anneau, tenu par l'index
    P4, D4, F4 = (6.6, -7.4, -17.2), (-0.34, 0.92, -0.18), (-0.91, -0.36, -0.10)
    # en l'air : trajectoire du point d'équilibre
    t0, t1 = 5.34, 5.98
    c0 = np.array(P4) + repere(D4, F4) @ (np.array(CENTRE) - np.array(PRISE))
    haut = 8.6
    vol = [(t0 + (t1 - t0) * u, c0 + np.array([-1.2 * u, 0.4 * u + haut * 4 * u * (1 - u), 0.5 * u]), D4, F4) for u in (0.12, 0.3, 0.5, 0.7, 0.88)]
    c1 = c0 + np.array([-1.2, 0.4, 0.5])
    P5 = tuple(c1 - repere(D4, F4) @ (np.array(CENTRE) - np.array(PRISE)))
    arme = [
        (0.16, (10.7, -10.2, -17.0), (-0.52, 0.78, -0.34), (-0.76, -0.48, 0.06), 0.5),
        (0.42, (8.0, -5.6, -14.6), (-0.84, 0.50, -0.22), (-0.45, -0.88, 0.10)),
        (0.62, (6.5, -4.1, -13.7), (-0.96, 0.22, -0.16), (-0.18, -0.95, 0.24), 0.35),
        (0.95, P1, D1, F1, 0.3),
        (1.75, (6.1, -4.5, -13.6), (-0.955, 0.25, -0.16), (-0.22, -0.95, 0.20), 0.4),
        (1.98, (5.6, -6.2, -14.0), (-0.72, 0.66, -0.20), (-0.68, -0.72, 0.05)),
        (2.28, (4.6, -6.4, -14.6), (-0.06, 0.975, -0.21), (-0.98, -0.08, -0.06), 0.4),
        (2.60, P2, D2, F2, 0.3),
        (3.10, (4.8, -6.8, -14.6), (-0.12, 0.965, -0.22), (-0.98, -0.14, -0.06), 0.5),
        (3.48, (7.0, -5.2, -17.0), (-0.40, 0.90, -0.16), (-0.90, -0.41, -0.10), 0.6),
        (3.62, (7.3, -5.0, -17.8), (-0.40, 0.91, -0.12), (-0.90, -0.41, -0.10), 0.6),
        # la main glisse vers l'anneau : le point placé passe de la prise à l'anneau
        (3.86, (7.5, -5.4, -20.6), D3, F3, 0.6),
        (4.15, P3, D3, F3, 0.6),
        (4.60, (7.3, -5.4, -20.8), D3, F3, 0.6),
        (4.84, (7.6, -6.2, -17.6), D3, F3, 0.5),
        (5.02, (7.2, -7.0, -17.2), D4, F4, 0.6),
        (5.22, (6.7, -8.9, -17.1), (-0.30, 0.93, -0.20), (-0.92, -0.32, -0.10), 0.0),
        # lancer : ici le point placé est la prise jusqu'au lâcher
        (t0, P4, D4, F4, 1.0),
    ]
    ancre = [(0.0, PRISE), (3.62, PRISE, 0.0), (3.86, BAGUE, 0.0), (4.60, BAGUE, 0.0), (4.84, PRISE, 0.0), (7.2, PRISE)]
    tour = [(0.0, 0.0), (3.56, 0.0, 0.0), (3.86, -112.0), (4.60, -690.0), (4.84, -726.0, 0.0), (5.02, -720.0, 0.0), (t0, -720.0, 0.0),
            (t0 + 0.06, -738.0), (t1 - 0.05, -1066.0), (t1 + 0.03, -1086.0, 0.0), (6.26, -1080.0, 0.0), (7.2, -1080.0)]
    roule = [(0.0, 0.0), (0.55, 0.0, 0.0), (0.95, -17.0, 0.3), (1.70, 15.0, 0.4), (1.90, 10.0), (2.30, 176.0, 0.35), (2.62, 166.0, 0.2), (3.06, 196.0, 0.5),
             (3.46, 360.0, 0.0), (7.2, 360.0)]
    a3 = (-0.12, 0.12, -0.985)
    main = [(0.0, (0, 0, 0)), (3.62, (0, 0, 0), 0.0), (3.86, (0.40, -0.40, 3.1), 0.0), (4.60, (0.40, -0.40, 3.1), 0.0), (4.84, (0, 0, 0), 0.0), (7.2, (0, 0, 0))]
    bras = [
        (0.16, (-0.12, 0.30, -0.95), (1.0, 0.05, 0.0), 0.5),
        (0.42, (-0.10, 0.50, -0.86), (1.0, 0.10, 0.05)),
        (0.62, (-0.14, 0.60, -0.79), (0.99, 0.15, 0.0), 0.35),
        (0.95, (-0.14, 0.58, -0.80), (0.99, 0.15, 0.0), 0.3),
        (1.75, (-0.12, 0.56, -0.82), (0.99, 0.15, 0.0), 0.4),
        (2.28, (-0.34, 0.34, -0.88), (0.94, 0.12, -0.32), 0.4),
        (3.10, (-0.32, 0.32, -0.89), (0.94, 0.12, -0.30), 0.5),
        (3.55, (-0.18, 0.20, -0.96), (0.98, 0.05, -0.17), 0.5),
        (3.86, a3, (0.99, 0.0, -0.12), 0.0),
        (4.60, a3, (0.99, 0.0, -0.12), 0.0),
        (4.84, (-0.16, 0.22, -0.96), (0.98, 0.05, -0.15), 0.5),
        (5.22, (-0.14, 0.18, -0.97), (0.98, 0.05, -0.15), 0.0),
        (t0, (-0.14, 0.32, -0.94), (0.98, 0.05, -0.15)),
        (5.64, (-0.10, 0.20, -0.97), (0.99, 0.05, -0.10), 0.2),
        (t1, (-0.16, 0.30, -0.94), (0.98, 0.05, -0.15)),
        (6.12, (-0.14, 0.22, -0.965), (0.98, 0.05, -0.15), 0.0),
        (6.34, (-0.14, 0.26, -0.955), (0.99, 0.05, -0.10), 0.4),
        (6.90, A0, X0, 0.0), (7.2, A0, X0),
    ]
    gauche = [
        (0.45, (-7.4, -9.6, -15.0), (0.32, 0.60, -0.73), LX0),
        (0.80, (-3.4, -8.9, -15.0), (0.24, 0.55, -0.80), (0.97, -0.1, 0.22), 0.2),
        (1.68, (-3.9, -9.0, -14.8), (0.25, 0.55, -0.80), (0.97, -0.1, 0.22), 0.2),
        (2.10, (-8.6, -11.4, -15.2), (0.36, 0.60, -0.71), LX0),
        (2.60, (-10.6, -11.6, -15.4), LA0, LX0, 0.2),
        (3.70, (-10.4, -11.0, -15.4), LA0, LX0, 0.3),
        (5.20, (-10.0, -10.8, -15.4), LA0, LX0, 0.3),
        (5.66, (-9.2, -10.0, -15.6), LA0, LX0, 0.2),
        (6.20, (-10.0, -10.6, -15.4), LA0, LX0, 0.3),
        (6.90, LG0, LA0, LX0, 0.0), (7.2, LG0, LA0, LX0),
    ]
    cam = [
        (0.20, (-0.35, 0.2, 0.2)), (0.62, (0.45, 0.5, 0.35)), (1.20, (0.30, 0.7, 0.25), 0.3), (1.90, (0.1, 0.2, -0.25)), (2.35, (0.75, -0.25, -0.45)),
        (3.05, (0.55, -0.2, -0.3), 0.3), (3.60, (0.10, -0.45, 0.1)), (3.95, (-0.15, -0.6, 0.5)), (4.25, (0.15, -0.5, -0.4)), (4.60, (0.0, -0.4, 0.3)),
        (4.90, (-0.45, -0.3, 0.0)), (5.22, (-0.75, -0.2, 0.1), 0.0), (5.64, (1.65, -0.35, -0.15), 0.1), (6.00, (0.20, -0.3, 0.0)), (6.10, (-0.85, -0.25, 0.25), 0.0),
        (6.40, (0.18, 0.0, -0.05)), (6.90, (0, 0, 0), 0.0), (7.2, (0, 0, 0))]
    sons = [(0.10, SON + "executor/executor_rotate_a"), (1.90, SON + "executor/executor_rotate_b"), (3.72, SON + "polaris/polaris_rotate_3"),
            (5.50, SON + "quenching/quenching_rotate_c")]
    # ---- état : avant le lâcher la prise est tenue ; en l'air, le point d'équilibre suit sa trajectoire
    base = suite(R, 7.2, arme + [(7.2, G0, D0, F0)], bras, gauche, cam, tour=tour, ancre=ancre, main=main, sons=sons, roule=roule)
    # après la reprise
    ap = [(t1, P5, D4, F4, 1.0), (6.12, (P5[0] + 0.1, P5[1] - 1.9, P5[2] + 0.2), (-0.30, 0.93, -0.20), (-0.92, -0.32, -0.10), 0.0),
          (6.34, (P5[0] + 0.6, P5[1] - 1.0, P5[2]), (-0.36, 0.91, -0.22), (-0.90, -0.38, -0.06), 0.5), (6.90, G0, D0, F0, 0.0), (7.2, G0, D0, F0)]
    pG2, pR2 = Piste([(k[0], k[1]) + ((k[4],) if len(k) > 4 else ()) for k in ap]), PisteRot([(k[0], repere(k[2], k[3])) + ((k[4],) if len(k) > 4 else ()) for k in ap])
    pMain = Piste([(t0, P4, 0.7), (t0 + 0.14, (7.6, -7.0, -16.6)), (5.64, (7.4, -9.6, -16.2), 0.2), (t1 - 0.10, (6.3, -7.6, -16.6)), (t1, P5, 0.4)])
    pT = Piste(tour)
    e0 = base.etat

    def etat(t):
        e = e0(t)
        if t > t0:
            r4 = repere(D4, F4)
            tr = RG.M.rot_axe((0, 0, 1), pT.nombre(t))
            if t < t1:
                u = (t - t0) / (t1 - t0)
                c = c0 + np.array([-1.2 * u, 0.4 * u + haut * 4 * u * (1 - u), 0.5 * u])
                e["arme"] = (c, r4 @ tr, np.array(CENTRE))
                e["droit"] = (pMain.en(t), e["droit"][1])
            else:
                g = pG2.en(t)
                e["arme"] = (g, pR2.en(t) @ tr, np.array(PRISE))
                e["droit"] = (g, e["droit"][1])
        return e
    base.etat = etat
    return base


def repos(R):
    return suite(R, 0.0001, [(0.0, G0, D0, F0)], [(0.0, A0, X0)], [(0.0, LG0, LA0, LX0)], [(0.0, (0, 0, 0))])


GESTES = {"static_idle": repos, "melee_1": melee_1, "melee_2": melee_2, "inspect": inspect}


def avec_os(g, f):
    """Ajoute des os animés à part (reflet, fourreau) à un geste."""
    e0 = g.etat

    def etat(t):
        e = e0(t)
        e["os"] = {**e.get("os", {}), **f(t)}
        return e
    g.etat = etat


# moments où la main droite ne serre pas le manche : anneau autour de l'index, lancers
LIBRES = {"inspect": [(3.70, 4.80), (5.34, 5.98)], "draw": [(-1.0, 0.03), (0.335, 0.655)], "put_away": [(0.42, 1.0)], "draw_1": [(0.0, 0.68)], "inspect_1": [(2.02, 2.42)]}


def tout(geo, noms=None):
    import kukri_suite
    R = rig(geo)
    out = {}
    for n, f in {**GESTES, **kukri_suite.AUTRES}.items():
        if noms and n not in noms and n != "static_idle":
            continue
        g = out[n] = f(R)
        if not g.ajoute:
            g.etat = RG.poignets(g.etat, LIBRES.get(n, ()))
    return RG.animations_json(out, COMMUN)
