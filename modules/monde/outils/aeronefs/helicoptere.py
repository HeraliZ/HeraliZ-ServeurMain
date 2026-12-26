#!/usr/bin/env python3
"""Hélicoptère de combat de l'événement : modèle en vol (près et loin) et sa texture.   python helicoptere.py [dossier]

Cotes tenues par le serveur, vérifiées par controle.py : bouches des miniguns, départ des roquettes, sorties des moteurs, moyeux,
centre de la cabine et boîtes de touche de fr.heraliz.airstrike.entity.Helicopter. Repère : voir maille.py (origine au sol sous la cabine).

Parties lues par le rendu : body, glass, rotor, rotor_blur, tail_rotor, tail_blur, gun_l et gun_r (tourelles, au pivot de l'arme, canons
dans barrels), pods, et les lumières emit_nav_l, emit_nav_r, emit_strobe, emit_cockpit.
"""
import copy
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cuire import Atlas, bruit, marche                                          # noqa: E402
from ecrire import geo, nombre                                                  # noqa: E402
from maille import Modele, Nappe, nrm, rot                                                  # noqa: E402
import matieres as M                                                            # noqa: E402

ASSETS = Path(__file__).resolve().parents[2] / "src/client/resources/assets/airstrike"
LARGEUR, HAUTEUR = 2048, 1024                        # 8 Mo dans la carte graphique, 10,7 avec ses réductions

# (z, haut, bas, demi-largeur, hauteur du plus large, exposant haut, exposant bas)
COQUE = [(-4.72, 1.203, 1.197, 0.003, 1.20, 2.0, 2.0), (-4.70, 1.27, 1.13, 0.07, 1.20, 2.0, 2.0), (-4.62, 1.42, 0.98, 0.25, 1.20, 2.0, 2.0), (-4.42, 1.58, 0.83, 0.42, 1.20, 2.1, 2.1),
         (-4.05, 1.72, 0.71, 0.57, 1.20, 2.2, 2.3), (-3.40, 1.86, 0.62, 0.72, 1.22, 2.3, 2.6), (-2.60, 2.08, 0.56, 0.90, 1.28, 2.5, 3.0),
         (-1.85, 2.46, 0.54, 1.03, 1.36, 2.7, 3.3), (-1.10, 2.72, 0.54, 1.08, 1.42, 2.8, 3.4), (0.60, 2.76, 0.56, 1.08, 1.45, 2.8, 3.3),
         (1.40, 2.74, 0.74, 0.99, 1.55, 2.6, 2.9), (2.20, 2.70, 1.16, 0.78, 1.80, 2.4, 2.5), (3.00, 2.66, 1.55, 0.57, 2.08, 2.2, 2.3),
         (4.20, 2.62, 1.83, 0.42, 2.24, 2.1, 2.2), (6.20, 2.60, 2.02, 0.31, 2.33, 2.0, 2.1), (7.90, 2.60, 2.12, 0.22, 2.38, 2.0, 2.0),
         (8.38, 2.56, 2.20, 0.15, 2.38, 2.0, 2.0)]
CAPOT = [(-1.62, 2.72, 2.40, 0.34, 2.55, 2.2, 2.0), (-1.30, 3.12, 2.40, 0.60, 2.70, 2.4, 2.0), (-0.70, 3.36, 2.40, 0.74, 2.75, 2.6, 2.0),
         (0.60, 3.38, 2.40, 0.76, 2.75, 2.6, 2.0), (1.50, 3.24, 2.40, 0.68, 2.70, 2.4, 2.0), (2.40, 2.96, 2.40, 0.46, 2.60, 2.2, 2.0),
         (3.10, 2.70, 2.40, 0.22, 2.55, 2.0, 2.0)]
VERRIERE_AV = [(-4.22, 1.68, 1.45, 0.10, 1.60, 2.0, 2.0), (-4.10, 1.92, 1.45, 0.29, 1.66, 2.1, 2.0), (-3.85, 2.18, 1.45, 0.41, 1.72, 2.2, 2.0),
               (-3.50, 2.35, 1.45, 0.47, 1.78, 2.3, 2.0), (-3.10, 2.41, 1.45, 0.49, 1.84, 2.3, 2.0), (-2.72, 2.40, 1.45, 0.49, 1.90, 2.3, 2.0)]
VERRIERE_AR = [(-2.95, 2.36, 1.80, 0.22, 2.10, 2.1, 2.0), (-2.80, 2.60, 1.80, 0.38, 2.16, 2.2, 2.0), (-2.50, 2.86, 1.80, 0.49, 2.24, 2.4, 2.0),
               (-2.10, 2.98, 1.80, 0.53, 2.30, 2.5, 2.0), (-1.62, 2.98, 1.80, 0.54, 2.34, 2.5, 2.0)]
MOYEU, R_PALE, PALES = (0.0, 4.06, -0.35), 6.45, 5
MOYEU_QUEUE, R_QUEUE = (0.36, 3.72, 8.62), 1.40
CANON, PIVOT_ARME = (1.934, 1.789, -2.349), (1.934, 1.789, -1.70)
LANCE = (1.75, 1.35, -1.9)
MOTEUR = (1.170, 3.269, 1.978)
CENTRE = (0.0, 1.7, -0.8)
FENETRES = [(-1.70, 1.92), (0.92, 2.02), (1.42, 2.04)]


def aile_y(x):
    return 2.05 - (x - 0.95) * 0.20


def modele():
    m = Modele()
    for p, piv in (("body", (0, 0, 0)), ("rotor", MOYEU), ("rotor/pales", MOYEU), ("tail_rotor", MOYEU_QUEUE), ("tail_rotor/pales", MOYEU_QUEUE), ("gun_l", (-PIVOT_ARME[0], *PIVOT_ARME[1:])), ("gun_r", PIVOT_ARME)):
        m.partie(p, piv)
    m.partie("gun_l/barrels", (-PIVOT_ARME[0], *PIVOT_ARME[1:]))
    m.partie("gun_r/barrels", PIVOT_ARME)
    m.partie("glass", passe="glass")
    m.partie("rotor_blur", MOYEU, passe="glass")
    m.partie("tail_blur", MOYEU_QUEUE, passe="glass")
    for p in ("emit_nav_l", "emit_nav_r", "emit_strobe", "emit_cockpit"):
        m.partie(p, passe="emissive")

    # ---------------------------------------------------------------- coque
    # sous les verrières la coque est ouverte : le bord suit la base du verre, dedans il y a un vrai poste
    k = dict(miroir=True, tol=0.008, tol_loin=0.06, tole=1)
    m.fuseau("body", COQUE, "coque", z1=-1.42, nz=90, na=64, a1=seuil, densite=1.5, **k)
    m.fuseau("body", COQUE, "coque", z0=-1.42, nz=120, na=64, a1=seuil, densite=1.1, **k)
    m.fuseau("body", COQUE, "coque", z1=Z_POSTE[0], nz=24, na=20, a0=seuil, densite=1.5, **k)
    m.fuseau("body", COQUE, "coque", z0=Z_POSTE[1], nz=110, na=24, a0=seuil, **k)
    m.fuseau("body", CAPOT, "capot", a0=-12, nz=70, na=40, miroir=True, tole=1, tol=0.013, tol_loin=0.07)
    # numéro et consignes sur les flancs : morceaux de coque reposés par-dessus, même peinture, lisibles des deux côtés (les flancs sont en miroir)
    for nom, (z, y, l, h, *_) in ETIQUETTES.items():
        for cote in (1, -1):
            zs = np.linspace(z + l / 2, z - l / 2, max(4, int(l * 14)))
            ys = np.linspace(y + h / 2, y - h / 2, max(4, int(h * 14)))
            P = np.zeros((len(ys), len(zs), 3))
            for j, q in enumerate(zs):
                A = Modele.coque(COQUE, nz=2, na=300, z0=q, z1=q + 1e-3)[0]
                A = A[(A[:, 1] > ys[-1] - 0.2) & (A[:, 1] < ys[0] + 0.2) & (A[:, 0] > 0.05)]
                P[:, j] = np.stack([np.interp(ys, A[:, 1], A[:, 0]) + 0.004, ys, np.full(len(ys), q)], -1)
            k = dict(occulte=False, tol=0.005, loin=False, densite=1.9 if nom == "numero" else 3.2, quoi=nom, cote=cote, tole=1)
            n = Nappe("body", P, "etiquette", dehors=("vec", np.array([1.0, 0, 0])), **k)
            if cote < 0:                            # même morceau de l'autre côté : peinture du flanc droit, consigne à l'endroit
                g = Nappe("body", (n.G * [-1, 1, 1])[:, ::-1], "etiquette", **k)
                g.p["repos"] = (n.G[:, ::-1], n.N[:, ::-1])
                n = g
            m.nappes.append(n)
    # porte de soute : seulement un morceau qui se détache (debris), jamais dessinée sur l'appareil
    ys = np.linspace(1.70, 0.84, 9)
    P = np.zeros((9, 14, 3))
    for j, z in enumerate(np.linspace(0.02, -1.22, 14)):
        A = Modele.coque(COQUE, nz=2, na=200, z0=z, z1=z + 1e-3)[0]
        A = A[(A[:, 1] > 0.7) & (A[:, 1] < 1.8)]
        P[:, j] = np.stack([np.interp(ys, A[:, 1], A[:, 0]), ys, np.full(9, z)], -1)
    m.poser("body", P, "coque", dehors=("vec", np.array([1, 0, 0.0])), occulte=False, creux=False, tol=0.012, porte=True, densite=0.8)
    # verrières : verre presque clair, montants en relief posés dessus
    for S, av in ((VERRIERE_AV, 1), (VERRIERE_AR, 0)):
        m.fuseau("glass", S, "verriere", a0=-8, nz=60, na=40, miroir=True, tol=0.010, tol_loin=0.05, occulte=False, creux=False, av=av, densite=0.8)
        for z, l in MONTANTS[av]:
            m.fuseau("body", S, "montant", a0=-9, z0=z - l / 2, z1=z + l / 2, nz=4, na=40, gonfle=0.007, miroir=True, double=True, tol=0.010, tol_loin=0.05, occulte=False, dur=(1, 1, 0, 0), densite=0.8,
                     groupe="montant")
        zz = np.linspace(S[1][0] + 0.02, MONTANTS[av][0 if av else 1][0], 14)
        A = [Modele.coque(S, a0=88, z0=z, z1=z + 1e-3, nz=2, na=4)[0][-1] for z in zz]
        P = np.array([[[x, q[1] + 0.010 - abs(x) * 0.1, z] for x in (-0.020, 0.0, 0.020)] for q, z in zip(A, zz)])
        m.poser("body", P, "montant", dehors=("vec", np.array([0, 1.0, 0])), double=True, tol=0.008, loin=False, occulte=False, densite=0.8, groupe="montant")
    poste(m)
    # cadre arrière de la verrière du pilote, raccord vers le capot
    m.fuseau("body", [(-1.66, 3.02, 2.0, 0.56, 2.34, 2.5, 2), (-1.42, 3.02, 2.0, 0.57, 2.36, 2.5, 2), (-0.95, 3.02, 2.0, 0.56, 2.40, 2.5, 2)], "peint", a0=-5, nz=12,
             na=30, miroir=True, dur=(1, 0, 0, 0), tol=0.012, tol_loin=0.08)
    # ---------------------------------------------------------------- moteurs : filtres d'entrée, fuseaux, tuyères
    x0, y0 = 0.45, 3.02
    m.revolution("body", [(0.0, 0.30), (0.5, 0.335), (1.6, 0.335), (2.5, 0.30), (2.95, 0.20)], "nacelle", tole=1, centre=(x0, y0, -1.72), haut=(0, 1, 0), na=14, fin=30,
                 miroir=True, tol=0.014, tol_loin=0.07)
    m.revolution("body", [(0.0, 0.33), (0.10, 0.335)], "metal_fonce", centre=(x0, y0, -1.78), na=12, miroir=True, loin=False, tol=0.012)
    m.disque("body", (x0, y0, -1.78), (0, 0, -1), 0.335, "metal_fonce", r0=0.27, na=12, miroir=True, loin=False, tol=0.012)
    m.disque("body", (x0, y0, -1.70), (0, 0, -1), 0.30, "entree", na=10, miroir=True, loin=False, tol=0.02)
    m.revolution("body", [(0.0, 0.001), (0.03, 0.12), (0.13, 0.215), (0.26, 0.25), (0.33, 0.235)], "filtre", centre=(x0, y0, -2.06), na=12, fin=18, miroir=True,
                 tol=0.014, tol_loin=0.05)
    ax = np.array([MOTEUR[0] - 0.62, MOTEUR[1] - 3.08, MOTEUR[2] - 1.20])
    ax = ax / np.linalg.norm(ax)
    ct = np.array(MOTEUR)
    # tuyère : sort du capot, se courbe vers l'extérieur ; carénage à sa base
    m.tube("body", [(0.42, 2.98, 0.55), (0.60, 3.04, 1.10), (0.90, 3.17, 1.58), ct - ax * 0.12, ct], [*np.linspace(0.29, 0.215, 24)], "tuyere", na=12, tol=0.012, tol_loin=0.05,
           miroir=True)
    m.tube("body", [(0.42, 2.92, 0.30), (0.58, 3.02, 0.95), (0.80, 3.12, 1.40)], [*np.interp(np.linspace(0, 1, 24), [0, 0.35, 0.7, 1], [0.27, 0.352, 0.315, 0.262])], "nacelle", na=12, tol=0.012, tol_loin=0.06, miroir=True, dur=(0, 1, 0, 0))
    m.revolution("body", [(0.0, 0.215), (0.0, 0.18)], "tuyere", centre=ct, axe=ax, na=12, miroir=True, tol=0.02, loin=False)
    m.revolution("body", [(0.0, 0.18), (-0.30, 0.16)], "tuyere_dedans", centre=ct, axe=ax, na=12, miroir=True, tol=0.02, loin=False)
    m.nappes[-1].G, m.nappes[-1].N = m.nappes[-1].G[:, ::-1], -m.nappes[-1].N[:, ::-1]
    m.disque("body", ct - ax * 0.30, ax, 0.17, "tuyere_fond", na=8, miroir=True, tol=0.03)
    # ---------------------------------------------------------------- ailettes armées
    m.aile("body", ((0.85, aile_y(0.85), -1.18), (0.85, aile_y(0.85), 0.42)), ((2.46, aile_y(2.46), -0.86), (2.46, aile_y(2.46), 0.20)), "aile", tole=1, ep=(0.21, 0.13), ne=20,
           miroir=True, tol=0.012, tol_loin=0.05)
    # emplanture : l'ailette sort d'un carénage pris dans le fuselage
    m.aile("body", ((0.72, aile_y(0.72) + 0.01, -1.36), (0.72, aile_y(0.72) + 0.01, 0.64)), ((1.20, aile_y(1.20), -1.16), (1.20, aile_y(1.20), 0.42)), "aile", tole=1, ep=(0.46, 0.225), ne=10,
           miroir=True, tol=0.012, tol_loin=0.05, chapeau=False)
    # carénage fixe de la tourelle, sous le bord d'attaque
    m.revolution("body", [(0.0, 0.05), (0.10, 0.125), (0.35, 0.15), (0.85, 0.14), (1.30, 0.04)], "peint", tole=1, centre=(CANON[0], CANON[1] + 0.02, -1.58), na=10, fin=20,
                 miroir=True, tol=0.012, tol_loin=0.05)
    # panier de roquettes : face avant exactement au départ des roquettes
    xp, yp, zp, rp = LANCE[0] - 0.03, LANCE[1] - 0.01, LANCE[2], 0.225
    m.revolution("body", [(0.0, rp - 0.025), (0.05, rp), (1.55, rp), (1.80, 0.12)], "panier", centre=(xp, yp, zp), na=12, miroir=True, tol=0.012, tol_loin=0.05)
    m.disque("body", (xp, yp, zp + 0.004), (0, 0, -1), rp - 0.022, "alveoles", na=12, miroir=True, tol=0.012, tol_loin=0.05, densite=1.6)
    m.disque("body", (xp, yp, zp + 1.80), (0, 0, 1), 0.12, "sombre", na=6, miroir=True, tol=0.02, loin=False)
    m.boite("body", (xp + 0.03, (aile_y(xp) + yp + rp) / 2 - 0.02, -0.72), (0.035, (aile_y(xp) - yp - rp) / 2 + 0.03, 0.42), "peint", miroir=True, faces="XxzZ", loin=False)
    # rampe de missiles, au bout de l'ailette
    xm, ym = 2.30, 1.40
    m.boite("body", (xm, (aile_y(xm) + ym + 0.2) / 2, -0.32), (0.035, (aile_y(xm) - ym) / 2, 0.34), "peint", miroir=True, faces="XxzZ", loin=False)
    m.boite("body", (xm, ym + 0.105, -0.30), (0.10, 0.03, 0.52), "metal_fonce", miroir=True, loin=False)
    for i, (dx, dy) in enumerate(((-0.105, 0), (0.105, 0), (-0.105, -0.20), (0.105, -0.20))):
        c = (xm + dx, ym + dy, -1.10)
        m.revolution("body", [(0.0, 0.092), (1.62, 0.092)], "tube_missile", centre=c, na=8, miroir=True, tol=0.012, tol_loin=0.03, image="tube")
        m.disque("body", c, (0, 0, -1), 0.092, "bout_missile", na=8, miroir=True, tol=0.012, tol_loin=0.03, image="bout")
        m.disque("body", (c[0], c[1], c[2] + 1.62), (0, 0, 1), 0.092, "sombre", na=6, miroir=True, tol=0.02, loin=False, image="cul")
    # plaque de bout d'aile
    m.aile("body", ((2.47, 1.98, -0.92), (2.47, 1.98, 0.30)), ((2.47, 1.44, -0.70), (2.47, 1.44, 0.18)), "peint", ep=(0.045, 0.04), ne=8, miroir=True, tol=0.012, loin=False)
    # ---------------------------------------------------------------- tourelles : une rotule, l'arme, six canons
    for cote, s in (("l", -1), ("r", 1)):
        P = np.array([PIVOT_ARME[0] * s, PIVOT_ARME[1], PIVOT_ARME[2]])
        g = "gun_" + cote
        k = dict(occulte=True, groupe="arme", image=None)
        m.revolution(g, [(-0.15, 0.001), (-0.12, 0.08), (0.0, 0.135), (0.12, 0.10), (0.15, 0.001)], "arme", centre=P, axe=(0, 1, 0), haut=(0, 0, -1), na=8, fin=12,
                     tol=0.013, tol_loin=0.05, groupe="arme" + cote, image="rotule")
        m.revolution(g, [(-0.02, 0.075), (0.30, 0.075)], "arme", centre=P, axe=(0, 0, -1), na=8, tol=0.010, loin=False, groupe="arme" + cote, image="bloc")
        m.disque(g, P + [0, 0, -0.30], (0, 0, -1), 0.075, "arme", na=8, tol=0.012, loin=False, groupe="arme" + cote, image="face")
        m.boite(g, P + [0, 0.085, -0.10], (0.045, 0.035, 0.14), "arme", faces="XxYzZ", loin=False, groupe="arme" + cote)
        b = g + "/barrels"
        L = PIVOT_ARME[2] - CANON[2]
        for i in range(6):
            a = math.tau * i / 6
            c = P + [0.044 * math.cos(a), 0.044 * math.sin(a), -0.28]
            m.revolution(b, [(0.0, 0.0165), (L - 0.28, 0.0165)], "canon", centre=c, axe=(0, 0, -1), na=3, tol=0.02, tol_loin=0.05, loin=i % 2 == 0, groupe="arme" + cote, image="canon")
        for z, r in ((0.40, 0.066), (L - 0.05, 0.064)):
            m.revolution(b, [(z, r), (z + 0.035, r)], "arme", centre=P, axe=(0, 0, -1), na=8, tol=0.010, loin=False, groupe="arme" + cote, image="bague")
            m.disque(b, P + [0, 0, -z - 0.035], (0, 0, -1), r, "bouche", na=8, tol=0.012, loin=False, groupe="arme" + cote, image="bouche")
    # ---------------------------------------------------------------- nez : boule optique, perches, antennes
    b = np.array([0.0, 0.66, -3.86])
    m.revolution("body", [(0.0, 0.20), (0.18, 0.21)], "metal_fonce", centre=b, axe=(0, 1, 0), haut=(0, 0, -1), na=10, tol=0.012, tol_loin=0.06)
    m.revolution("body", [(-0.24, 0.001), (-0.22, 0.09), (-0.14, 0.185), (0.0, 0.215), (0.06, 0.20)], "optique", centre=b, axe=(0, 1, 0), haut=(0, 0, -1), na=12, fin=20,
                 tol=0.010, tol_loin=0.05, boule=b, densite=1.5)
    for s, y, l in ((0.42, 1.52, 0.80), (0.36, 1.62, 0.55)):
        m.tube("body", [(s, y, -4.10), (s + 0.02, y + 0.02, -4.10 - l)], 0.014, "metal_clair", na=3, lisse=False, tol=0.02, loin=False, miroir=s > 0.4)
        m.boite("body", (s + 0.02, y + 0.02, -4.10 - l + 0.12), (0.045, 0.006, 0.02), "metal_clair", faces="YyzZ", loin=False, miroir=s > 0.4)
    # ---------------------------------------------------------------- train : deux jambes principales, roulette avant double
    for w in (0.12,):
        c = (w, 0.20, -3.02)
        roue(m, c, 0.20, 0.055, True)
    m.tube("body", [(0, 0.70, -2.92), (0, 0.34, -3.00), (0, 0.20, -3.02)], 0.036, "metal_clair", na=4, tol=0.02, lisse=False)
    m.tube("body", [(-0.16, 0.20, -3.02), (0.16, 0.20, -3.02)], 0.026, "metal_fonce", na=3, tol=0.02, lisse=False, loin=False)
    c = (1.40, 0.32, 0.62)
    roue(m, c, 0.32, 0.095, True)
    m.tube("body", [(0.86, 0.98, 0.30), (1.24, 0.52, 0.55), (1.31, 0.33, 0.62)], 0.055, "metal_clair", na=5, tol=0.015, tol_loin=0.05, lisse=False, miroir=True)
    m.tube("body", [(0.72, 0.62, 0.92), (1.24, 0.40, 0.66)], 0.034, "metal_fonce", na=4, tol=0.02, lisse=False, miroir=True, loin=False)
    # ---------------------------------------------------------------- queue
    m.aile("body", ((0, 2.42, 7.18), (0, 2.42, 8.36)), ((0, 4.42, 8.34), (0, 4.42, 8.92)), "derive", tole=1, ep=(0.24, 0.12), ne=24, tol=0.012, tol_loin=0.05, faces="hb")
    m.aile("body", ((0.10, 2.38, 6.72), (0.10, 2.38, 7.56)), ((1.78, 2.42, 7.00), (1.78, 2.42, 7.50)), "stab", tole=1, ep=(0.10, 0.06), miroir=True, tol=0.012, tol_loin=0.05)
    m.revolution("body", [(-0.42, 0.02), (-0.30, 0.13), (0.05, 0.16), (0.26, 0.11)], "peint", tole=1, centre=(0.10, 3.72, 8.62), axe=(1, 0, 0), na=8, fin=14, tol=0.013, tol_loin=0.06)
    m.tube("body", [(0, 2.20, 7.70), (0, 1.86, 8.10), (0, 1.80, 8.42)], 0.028, "metal_fonce", na=4, tol=0.015, loin=False)
    # lance-leurres, antennes, marchepied, poignées
    m.boite("body", (0.36, 2.30, 4.62), (0.06, 0.13, 0.26), "leurres", R=rot("z", -8), faces="XyYzZ", miroir=True, loin=False)
    m.boite("body", (0.36, 2.30, 5.32), (0.06, 0.13, 0.26), "leurres", R=rot("z", -8), faces="XyYzZ", miroir=True, loin=False)
    m.aile("body", ((0, 2.60, 3.70), (0, 2.60, 4.05)), ((0, 2.98, 3.90), (0, 2.98, 4.06)), "metal_fonce", ep=(0.03, 0.02), ne=5, tol=0.012, loin=False)
    m.aile("body", ((0, 0.58, -1.95), (0, 0.58, -1.62)), ((0, 0.30, -1.78), (0, 0.30, -1.62)), "metal_fonce", ep=(0.03, 0.02), ne=5, tol=0.012, loin=False)
    m.tube("body", [(0.05, 2.60, 6.6), (0.05, 2.95, 7.2), (0.03, 3.9, 8.2)], 0.008, "metal_fonce", na=2, tol=0.03, lisse=False, loin=False, densite=0.5)
    m.tube("body", [(0.90, 0.60, -1.25), (1.12, 0.46, -1.20), (1.12, 0.46, -0.35), (0.90, 0.60, -0.30)], 0.020, "metal_fonce", na=3, tol=0.015, lisse=False, miroir=True, loin=False)
    m.boite("body", (0, 3.40, 0.62), (0.16, 0.08, 0.28), "peint", faces="XxYzZ", pointe=(0.7, 0.8), loin=False)
    # ---------------------------------------------------------------- mât et rotor principal
    m.revolution("body", [(3.28, 0.30), (3.46, 0.22), (3.60, 0.13)], "metal_fonce", centre=(0, 0, MOYEU[2]), axe=(0, 1, 0), haut=(0, 0, -1), na=10, tol=0.012, tol_loin=0.06)
    m.revolution("body", [(3.55, 0.105), (4.00, 0.105)], "metal_clair", centre=(0, 0, MOYEU[2]), axe=(0, 1, 0), haut=(0, 0, -1), na=8, tol=0.012, tol_loin=0.06)
    H = np.array(MOYEU)
    kr = dict(groupe="rotor")
    m.revolution("rotor", [(-0.34, 0.19), (-0.27, 0.23), (-0.22, 0.12)], "metal_clair", centre=H, axe=(0, 1, 0), haut=(0, 0, -1), na=10, tol=0.012, loin=False, **kr)
    m.revolution("rotor", [(-0.11, 0.13), (-0.09, 0.30), (0.05, 0.30), (0.10, 0.17), (0.20, 0.13), (0.22, 0.001)], "metal_fonce", centre=H, axe=(0, 1, 0), haut=(0, 0, -1),
                 na=12, tol=0.012, tol_loin=0.06, **kr)
    for i in range(PALES):
        a = math.tau * i / PALES
        d, l = np.array([math.sin(a), 0, -math.cos(a)]), np.array([math.cos(a), 0, math.sin(a)])
        R = np.stack([l, [0, 1, 0], -d], 1)
        m.boite("rotor", H + d * 0.52 + [0, -0.02, 0], (0.075, 0.055, 0.27), "metal_fonce", R=R, image=None if i else None, pointe=(0.8, 1.0), loin=False, **kr)
        m.tube("rotor", [H + d * 0.40 + l * 0.17 + [0, -0.27, 0], H + d * 0.46 + l * 0.17 + [0, 0.0, 0]], 0.016, "metal_clair", na=3, tol=0.03, lisse=False, loin=False, image="biellette", **kr)
        pale(m, "rotor/pales", H, d, l, 0.62, R_PALE, 0.44, 0.060, 2.2, "pale", kr, i)
    # rotor de queue (tourne autour de x)
    Q = np.array(MOYEU_QUEUE)
    kq = dict(groupe="queue")
    m.revolution("tail_rotor", [(-0.06, 0.10), (0.05, 0.10), (0.09, 0.05), (0.10, 0.001)], "metal_fonce", centre=Q, axe=(1, 0, 0), na=8, tol=0.012, tol_loin=0.05, **kq)
    for i in range(3):
        a = math.tau * i / 3
        d, l = np.array([0, math.cos(a), math.sin(a)]), np.array([0, -math.sin(a), math.cos(a)])
        pale(m, "tail_rotor/pales", Q, d, l, 0.08, R_QUEUE, 0.24, 0.035, 0, "pale_queue", kq, i, normale=np.array([1.0, 0, 0]))
    # disques flous
    for nom, C, axe, r, mat in (("rotor_blur", H + [0, 0.14, 0], (0, 1, 0), R_PALE, "flou"), ("tail_blur", Q, (1, 0, 0), R_QUEUE, "flou_queue")):
        m.disque(nom, C, axe, r, mat, r0=0.0, na=16, tol=0.12, tol_loin=0.4, occulte=False, creux=False, double=True, densite=0.22 if mat == "flou" else 0.6, haut=(0, 0, 1))
        for q in m.nappes[-1:]:
            q.p["R"] = r
    # ---------------------------------------------------------------- lumières
    k = dict(occulte=False, creux=False, densite=0.6, loin=True)
    for s, n, c in ((-1, "l", "rouge"), (1, "r", "vert")):
        m.boite("emit_nav_" + n, (2.52 * s, 1.92, -0.62), (0.028, 0.035, 0.07), c, faces="XxYzyZ", image=c, **k)
    for p in ((0, 4.47, 8.70), (0, 0.50, -0.2)):
        m.boite("emit_strobe", p, (0.045, 0.045, 0.06), "blanc", faces="XxYzyZ", image="blanc", **k)
    for z, y, av in PLANCHES:
        m.boite("emit_cockpit", (0, y, z + 0.004), (0.235, 0.135, 0.02), "ecrans", R=rot("x", 14), faces="Z", av=av, **{**k, "loin": False, "densite": 4.5})
    for n, p in (("cabin_center", CENTRE), ("muzzle_l", (-CANON[0], *CANON[1:])), ("muzzle_r", CANON), ("engine_l", (-MOTEUR[0], *MOTEUR[1:])), ("engine_r", MOTEUR),
                 ("rotor_hub", MOYEU), ("tail_hub", MOYEU_QUEUE), ("rocket_l", (-LANCE[0], *LANCE[1:])), ("rocket_r", LANCE)):
        m.point(n, p)
    return m


def demi_verre(z):
    """Demi-largeur de la base des verrières à cette longueur."""
    r = []
    for S in (VERRIERE_AV, VERRIERE_AR):
        S = np.array(S)
        r.append(np.interp(z, S[:, 0], S[:, 3], left=0, right=0))
    return max(r)


Z_POSTE = (-4.13, -1.64)                             # bouts de l'ouverture sous les verrières
MONTANTS = {1: ((-3.62, 0.072), (-2.99, 0.072), (-2.745, 0.06)), 0: ((-2.86, 0.06), (-2.40, 0.078), (-1.70, 0.10))}
PLANCHES = ((-3.74, 1.70, 1), (-2.66, 2.10, 0))      # tableaux de bord : z, y, avant ou arrière


def seuil(z, ang):
    """Angle du bord de l'ouverture : la base du verre au-dessus du poste, prolongée droite devant et derrière."""
    q = min(max(z, Z_POSTE[0]), Z_POSTE[1])
    S = np.array(COQUE)
    w, e = np.interp(q, S[:, 0], S[:, 3]), np.interp(q, S[:, 0], S[:, 5])
    return math.degrees(math.acos(min(1.0, max(0.05, (demi_verre(q) - 0.014) / w)) ** (e / 2)))


def poste(m):
    """L'intérieur, vu à travers les verrières : parois, planchers, sièges, équipage, manches, planches de bord."""
    from scipy.interpolate import PchipInterpolator
    S = np.array(COQUE)
    f = [PchipInterpolator(S[:, 0], S[:, i]) for i in range(1, 7)]
    zs = np.linspace(Z_POSTE[0], Z_POSTE[1], 50)
    bord = []
    for z in zs:
        h, b, w, mi, eh, eb = (float(q(z)) for q in f)
        a = math.radians(seuil(z, None))
        bord.append((w * math.cos(a) ** (2 / eh), mi + (h - mi) * math.sin(a) ** (2 / eh)))
    bord = np.array(bord)
    sol = np.where(zs < -2.80, 1.02, 1.36)
    P = np.zeros((50, 12, 3))
    for i, z in enumerate(zs):
        t = np.linspace(0, 1, 12)
        P[i] = np.stack([bord[i, 0] * (1 - 0.18 * t ** 2), bord[i, 1] + (sol[i] - bord[i, 1]) * t, np.full(12, z)], -1)
    kc = dict(loin=False, tol=0.012)
    # rail de verrière : cornière peinte tout le long de l'ouverture
    P2 = np.stack([np.stack([bord[:, 0] + a, bord[:, 1] + b, zs], -1) for a, b in ((0.030, -0.012), (0.024, 0.022), (-0.004, 0.026), (-0.012, -0.02))], 1)
    m.poser("body", P2, "montant", miroir=True, dehors=("vec", np.array([0.3, 1.0, 0])), dur=(0, 0, 0, 0), densite=0.9, occulte=False, tole=1, loin=False, tol=0.010)
    m.poser("body", P, "paroi", miroir=True, dehors=("vec", np.array([-1.0, 0, 0])), densite=1.3, **kc)
    for z0, z1, y in ((Z_POSTE[0], -2.80, 1.02), (-2.80, Z_POSTE[1], 1.36)):
        m.boite("body", (0, y, (z0 + z1) / 2), (0.54, 0.01, (z1 - z0) / 2), "plancher", faces="Y", densite=0.8, loin=True)
    m.boite("body", (0, 1.60, -2.80), (0.50, 0.42, 0.02), "cloison", faces="zZ", densite=1.0, loin=True)
    m.boite("body", (0, 2.10, -1.66), (0.55, 0.74, 0.02), "cloison", faces="z", densite=1.3, loin=True)
    m.boite("body", (0, 1.32, Z_POSTE[0] + 0.01), (0.30, 0.31, 0.01), "cloison", faces="Z", densite=0.8, loin=True)
    for (zt, yt, av), (zp, yp, _) in zip(((-3.14, 2.11, 1), (-2.02, 2.67, 0)), PLANCHES):
        equipier(m, zt, yt, av)
        # planche de bord et sa casquette, console de chaque côté, manche, palonnier
        R = rot("x", 14)
        m.boite("body", (0, yp, zp), (0.235, 0.135, 0.02), "planche", R=R, faces="Z", av=av, densite=7.0, loin=False)
        m.boite("body", (0, yp - 0.02, zp - 0.05), (0.255, 0.165, 0.05), "noir", R=R, faces="XxYyz", loin=False)
        m.boite("body", (0, yp + 0.150, zp + 0.030), (0.265, 0.012, 0.085), "noir", R=rot("x", 8), loin=False, faces="XxYyzZ")
        for c in (1, -1):
            m.boite("body", (0.335 * c, yt - 0.56, zt - 0.18), (0.075, 0.10, 0.34), "console", faces="Y", cote=c, av=av, densite=4.0, loin=False)
            m.boite("body", (0.335 * c, yt - 0.56, zt - 0.18), (0.075, 0.10, 0.34), "noir", faces="xXzZ", loin=False)
        x = 0.05
        m.tube("body", [(x, yt - 1.02, zt - 0.40), (x, yt - 0.72, zt - 0.36), (x, yt - 0.60, zt - 0.345)], 0.013, "noir", na=4, tol=0.012, loin=False)
        m.boite("body", (x, yt - 0.545, zt - 0.342), (0.019, 0.055, 0.022), "noir", R=rot("x", 12), faces="XxYzZ", loin=False)
        m.boite("body", (x, yt - 0.497, zt - 0.352), (0.008, 0.006, 0.008), "bouton", faces="XxYzZ", loin=False)
    # viseur du tireur, rétroviseurs, essuie-glace
    m.boite("body", (0.0, 1.905, -3.70), (0.055, 0.05, 0.075), "noir", faces="XxYzZ", loin=False, pointe=(0.8, 1.0))
    m.boite("glass", (0.0, 2.005, -3.72), (0.06, 0.05, 0.003), "lentille", R=rot("x", 30), faces="Z", loin=False, occulte=False, creux=False, double=True)
    m.tube("body", [(0.14, 1.69, -4.13), (0.13, 1.98, -3.97), (0.12, 2.12, -3.86)], 0.007, "noir", na=2, tol=0.012, loin=False, occulte=False)


def equipier(m, z, y, av):
    """Un homme assis : casque et visière, buste avec gilet et harnais, bras aux commandes, jambes ; son siège blindé. (z, y) : centre du casque."""
    k = dict(loin=False)
    T = np.array([0, y, z])
    # casque : coque, carter de visière vissé, visière fumée, écouteurs ; masque à oxygène et son tuyau annelé
    m.revolution("body", [(-0.128, 0.098), (-0.10, 0.118), (-0.03, 0.137), (0.045, 0.136), (0.098, 0.108), (0.130, 0.060), (0.140, 0.001)], "casque", centre=T, axe=(0, 1, 0), haut=(0, 0, -1),
                 na=13, fin=26, tol=0.0055, tol_loin=0.05, tete=(0, y, z), densite=2.4)
    m.revolution("body", [(-0.040, 0.139), (-0.005, 0.149), (0.030, 0.148)], "visiere", centre=T, axe=(0, 1, 0), haut=(0, 0, -1), a0=-66, a1=66, na=10, fin=8, tol=0.005, densite=2.0, tete=(0, y, z), **k)
    m.revolution("body", [(0.026, 0.1515), (0.060, 0.146), (0.098, 0.120)], "carter", centre=T, axe=(0, 1, 0), haut=(0, 0, -1), a0=-72, a1=72, na=10, fin=9, tol=0.005, densite=2.0, tete=(0, y, z), dur=(1, 1, 1, 1), **k)
    for c in (1, -1):
        m.revolution("body", [(0.0, 0.050), (0.020, 0.047), (0.026, 0.030), (0.027, 0.001)], "ecouteur", centre=T + [0.121 * c, -0.045, 0.012], axe=(c, 0, 0), na=8, fin=10, tol=0.006, densite=1.6, **k)
    ax = nrm(np.array([0, -0.30, -1.0]))
    m.revolution("body", [(-0.030, 0.064), (0.012, 0.060), (0.038, 0.046), (0.052, 0.030), (0.054, 0.001)], "masque", centre=T + [0, -0.082, -0.098], axe=ax, na=9, fin=14, tol=0.005, densite=2.2,
                 masque=T + [0, -0.082, -0.098] + ax * 0.05, **k)
    m.tube("body", [T + [0, -0.105, -0.142], T + [0.03, -0.19, -0.175], T + [0.10, -0.29, -0.165], T + [0.15, -0.40, -0.115]], 0.0165, "tuyau", na=6, tol=0.008, densite=1.6, **k)
    m.tube("body", [(0, y - 0.20, z + 0.020), (0, y - 0.11, z + 0.01)], 0.056, "peau", na=6, tol=0.010, **k)
    # buste : taille marquée, dos droit, épaules carrées
    hs = np.array([-0.64, -0.52, -0.40, -0.30, -0.235, -0.195, -0.170])
    lx, lz = np.array([0.150, 0.150, 0.178, 0.202, 0.205, 0.160, 0.075]), np.array([0.112, 0.114, 0.128, 0.130, 0.112, 0.085, 0.058])
    th = np.linspace(0, math.tau, 41)
    t = np.linspace(hs[0], hs[-1], 26)
    X, Z = np.interp(t, hs, lx), np.interp(t, hs, lz)
    ca, sa = np.cos(th), np.sin(th)
    e = 2 / 2.7                                         # section presque rectangulaire : poitrine plate
    P = np.stack([X[:, None] * np.sign(sa) * np.abs(sa) ** e, np.repeat((y + t)[:, None], 41, 1), z + 0.02 - 0.03 * (t[:, None] + 0.2) - Z[:, None] * np.sign(ca) * np.abs(ca) ** e], -1)
    D = P - np.array([0, 0, z + 0.02])
    D[..., 1] = 0.05
    m.poser("body", P, "gilet", dehors=("vec", D), boucle=True, tol=0.007, densite=2.1, buste=(0, y, z), **k)
    for c in (1, -1):
        # épaule, bras plié au coude, gant fermé sur la commande
        m.revolution("body", [(-0.062, 0.001), (-0.045, 0.046), (0.0, 0.066), (0.040, 0.052), (0.058, 0.001)], "manche_tenue", centre=(0.196 * c, y - 0.262, z + 0.018), axe=nrm(np.array([0.75 * c, 0.7, 0])), na=8,
                     fin=12, tol=0.008, densite=1.6, **k)
        main = np.array([0.055, y - 0.55, z - 0.335] if c > 0 else [-0.285, y - 0.52, z - 0.30])
        coude = np.array([0.222 * c, y - 0.475, z - 0.005])
        for a, b, r in (((0.205 * c, y - 0.27, z + 0.018), coude, (0.058, 0.066, 0.056, 0.050)), (coude, main + [0, 0, 0.055], (0.053, 0.056, 0.046, 0.036))):
            a, b = np.asarray(a, float), np.asarray(b, float)
            pts = np.stack([a + (b - a) * q for q in np.linspace(0, 1, 16)])
            m.tube("body", pts, np.interp(np.linspace(0, 1, 16), [0, 0.35, 0.8, 1], r), "manche_tenue", na=7, lisse=False, tol=0.007, densite=1.8, coude=coude, **k)
        R = rot("y", -14 * c) @ rot("x", 14)
        m.boite("body", main + R @ np.array([0, 0.004, 0.022]), (0.034, 0.030, 0.032), "gant", R=R, pointe=(1.0, 0.82), densite=1.8, coude=main, **k)
        for i in range(4):                              # doigts repliés
            m.boite("body", main + R @ np.array([-0.030 * c + 0.004 * c, 0.026 - i * 0.0175, -0.020]), (0.020, 0.0078, 0.026), "gant", R=R @ rot("y", 38 * c), faces="XxYyz", densite=1.5, **k)
        m.boite("body", main + R @ np.array([0.022 * c, 0.036, -0.012]), (0.009, 0.010, 0.030), "gant", R=R @ rot("y", 20 * c), faces="XxYz", densite=1.5, **k)
        genou = np.array([0.128 * c, y - 0.560, z - 0.335])
        cuisse = np.array([0.088 * c, y - 0.625, z + 0.02])
        pied = np.array([0.112 * c, y - 0.94, z - 0.50])
        for a, b, r in ((cuisse, genou, (0.088, 0.086, 0.070, 0.066)), (genou, pied, (0.067, 0.066, 0.054, 0.050))):
            pts = np.stack([a + (b - a) * q for q in np.linspace(0, 1, 16)])
            m.tube("body", pts, np.interp(np.linspace(0, 1, 16), [0, 0.35, 0.8, 1], r), "manche_tenue", na=7, lisse=False, tol=0.007, densite=1.7, coude=genou, **k)
        m.boite("body", pied + [0, -0.035, -0.045], (0.045, 0.040, 0.105), "gant", R=rot("x", 12), densite=1.0, **k)
        # porte-carte sur la cuisse gauche
        if c < 0:
            m.boite("body", (cuisse + genou) / 2 + [0, 0.084, -0.02], (0.052, 0.005, 0.080), "carte", R=rot("x", -8), faces="XxYzZ", densite=2.4, **k)
    # siège : dossier, coussins, appui-tête, flancs blindés
    m.boite("body", (0, y - 0.36, z + 0.165), (0.215, 0.40, 0.035), "siege", densite=1.4, **k)
    m.boite("body", (0, y - 0.70, z - 0.06), (0.205, 0.055, 0.22), "siege", densite=1.1, faces="XxYz", **k)
    m.boite("body", (0, y + 0.02, z + 0.175), (0.105, 0.085, 0.030), "siege", densite=1.3, **k)
    for c in (1, -1):
        m.boite("body", (0.283 * c, y - 0.42, z + 0.07), (0.012, 0.24, 0.17), "blindage", densite=1.0, faces="XxYzZ", **k)
        m.boite("body", (0.10 * c, y + 0.10, z + 0.20), (0.012, 0.16, 0.012), "noir", faces="XxYzZ", **k)


def debris(m):
    """Morceaux qui se détachent pendant la chute et l'explosion : pièces de l'appareil, chacune autour de son centre, même texture."""
    d = Modele()

    def piece(nom, choix, double=False):
        ns = [n for n in m.nappes if choix(n)]
        P = np.concatenate([n.G.reshape(-1, 3) for n in ns])
        c = (P.min(0) + P.max(0)) / 2
        d.partie(nom, passe="solid")
        for n in ns:
            q = copy.copy(n)
            q.G, q.partie, q.miroir, q.double, q.tol = n.G - c, nom, False, double, max(n.tol, 0.02)
            d.nappes.append(q)
    droite = lambda n: n.G[..., 0].min() > 0.2
    piece("pale", lambda n: n.partie == "rotor/pales" and n in [q for q in m.nappes if q.partie == "rotor/pales"][:3])
    piece("panneau", lambda n: n.mat == "peint" and n.G[..., 0].min() > 2.42, True)
    piece("porte", lambda n: n.p.get("porte"), True)
    piece("missiles", lambda n: droite(n) and (n.mat in ("tube_missile", "bout_missile") or n.p.get("image") == "cul"))
    piece("roue", lambda n: n.mat in ("pneu", "jante") and n.G[..., 0].min() > 1)
    piece("panier", lambda n: n.mat in ("panier", "alveoles"))
    return d


def roue(m, c, r, l, miroir):
    """Pneu (épaule arrondie) et jante."""
    k = dict(miroir=miroir, tol=0.013, tol_loin=0.05, axe=c, r=r)
    ax = {"axe": (1, 0, 0), "haut": (0, 1, 0)}
    k2 = {q: v for q, v in k.items() if q != "axe"}
    n = m.revolution("body", [(-l, r * 0.62), (-l, r * 0.86), (-l * 0.62, r * 0.985), (l * 0.62, r * 0.985), (l, r * 0.86), (l, r * 0.62)], "pneu", centre=c, na=12, fin=22, **ax, **k2)
    n[0].p["axe"] = c
    for s in (1, -1):
        m.disque("body", (c[0] + s * l * 0.80, c[1], c[2]), (s, 0, 0), r * 0.70, "jante", na=8, miroir=miroir, tol=0.02, tol_loin=0.06, loin=s > 0)


def pale(m, partie, C, d, l, r0, r1, corde, ep, vrille, mat, k, i, normale=np.array([0, 1.0, 0])):
    """Pale droite, bord d'attaque vers -l (sens de rotation), profil fin, bout biseauté."""
    av = -l
    a = C + d * r0
    b = C + d * r1
    cone = normale * (0.10 if mat == "pale" else 0)
    m.aile(partie, (a + av * corde * 0.27, a - av * corde * 0.73), (b + av * corde * 0.27 + cone, b - av * corde * 0.73 + cone), mat, ep=(ep, ep * 0.7), ne=10, nc=20, tol=0.014,
           tol_loin=0.04, image=None, C=C, r=(r0, r1), **k)
    for n, s in zip(m.nappes[-3:], ("h", "b", "c")):
        n.p["image"] = mat + s


# -------------------------------------------------------------------- peinture
KAKI, GRIS, FONCE = M.coul("#6d6935"), M.coul("#87927f"), M.coul("#3a4424")

# consignes : z, y, largeur, hauteur (blocs), texte, options du pochoir, force de l'usure
ETIQUETTES = {
    "numero": (-2.30, 1.40, 0.46, 0.30, "07", dict(taille=150, couleur=(214, 211, 192, 255)), 1.0),
    "helice": (6.62, 2.40, 0.62, 0.13, "DANGER\nHÉLICE", dict(taille=44, couleur=(206, 70, 48, 255), triangle=True), 0.6),
    "secours": (-1.98, 1.90, 0.40, 0.115, "SECOURS\nTIRER ICI", dict(taille=40, couleur=(226, 190, 60, 255), fleche="droite", cadre=True), 0.6),
    "carburant": (0.98, 1.58, 0.36, 0.10, "CARBURANT\n1 200 LITRES", dict(taille=36), 0.7),
    "marche": (-0.60, 0.72, 0.42, 0.075, "NE PAS MARCHER", dict(taille=40, couleur=(206, 70, 48, 255)), 0.8),
    "prise": (-3.05, 0.88, 0.30, 0.09, "PRISE DE PARC\n28 VOLTS", dict(taille=34), 0.7),
}
PORTE = M.cadre(-1.22, 0.82, 0.02, 1.70) + [((-1.22, 1.24), (0.02, 1.24))]
PANNEAUX_COTE = (PORTE + M.cadre(0.40, 0.90, 1.05, 1.42) + M.cadre(-3.30, 0.98, -2.62, 1.52) + M.cadre(1.42, 1.62, 2.02, 2.16) + M.cadre(4.0, 2.06, 4.42, 2.40)
                 + M.cadre(-2.36, 0.80, -1.52, 1.30) + M.cadre(5.9, 2.12, 6.4, 2.46)
                 + [((z, 0.4), (z, 3.2)) for z in (-4.05, -3.42, -2.46, -1.42, 0.16, 1.20, 2.12, 2.92, 3.85, 5.65, 6.62, 7.62)]
                 + [((-3.42, 1.60), (-1.42, 1.72)), ((-1.42, 0.78), (1.20, 0.78)), ((1.20, 1.90), (8.2, 2.36)), ((-1.42, 2.52), (2.9, 2.52))])
PANNEAUX_DESSUS = [((z, 0), (z, 1.4)) for z in (-4.05, -3.42, -1.42, 0.16, 1.20, 2.12, 2.92, 3.85, 5.65, 6.62, 7.62)] + [((-4.6, 0.30), (2.6, 0.55))]
PANNEAUX_CAPOT = [((z, 0), (z, 1.0)) for z in (-1.12, -0.62, 0.02, 0.66, 1.42, 2.06)] + [((-1.4, 0.34), (2.3, 0.30)), ((-1.12, 0.52), (1.42, 0.55))]


def camouflage(c, decale=0.0):
    """Kaki, gris et vert sombre en grandes taches à bord fondu."""
    P = c.P * [1.0, 1.35, 0.75]
    n = bruit(P, 0.62, 41, 3, 0.45)
    q = bruit(P + 30, 0.55, 57, 3, 0.45)
    f = 0.007
    rgb = M.mel(np.broadcast_to(KAKI, c.P.shape), GRIS, marche(0.545 - f, 0.545 + f, n))
    rgb = M.mel(rgb, FONCE, marche(0.60 - f, 0.60 + f, q))
    # dessous : mêmes taches, tons éclaircis (il ne reçoit que la lumière du sol)
    v = marche(-0.30, -0.70, c.N[..., 1])
    return rgb * (1 + 0.32 * v)[..., None]


def patine(c, rgb):
    """Vraie peinture : grain de tôle peinte (photo), dessus blanchi par le soleil, voiles et coulures."""
    n = bruit(c.P, 1.1, 71, 4)
    rgb = rgb * (0.90 + 0.20 * n)[..., None]
    rgb = rgb * M.grain(c, "Metal041B", 1.9, 0.30)[..., None] * M.grain(c, "CorrugatedSteel005", 1.3, 0.35, dec=0.37)[..., None]
    rgb = M.mel(rgb, M.coul("#b9b184"), np.clip(c.N[..., 1], 0, 1) * 0.20 * (0.4 + n))
    v = bruit(c.P, 1.0, 77, 3, etire=(6, 0.45, 6))
    return rgb * (1 - 0.13 * marche(0.52, 0.78, v))[..., None]


def tolerie(c, segs, plan, trappes=(), boulons=()):
    """Relief des tôles (mètres) : joints creusés, rivets en double rang, trappes en relief avec leurs vis quart de tour ; et le numéro de panneau."""
    d, l = M.traits(c, segs, plan)
    e = max(0.0045, c.point * 0.62)
    h = -0.0026 * np.exp(-(d / e) ** 2)
    pas = 0.046
    q = ((l / pas + 0.5) % 1 - 0.5) * pas
    r = max(0.0070, c.point * 0.72)
    for o in (0.024, 0.050):
        h = h + 0.0024 * M.bosse(np.hypot(q, d - o), r) * (1 if o < 0.03 else bruit(c.P, 0.7, 401, 1) > 0.5)
    A = {"z": c.z, "y": c.y, "x": np.abs(c.x)}
    X, Y = A[plan[0]], A[plan[1]]
    vis = []
    for (x0, y0, x1, y1) in trappes:
        b = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
        h = h + 0.0016 * marche(-0.004, 0.004, b) - 0.0024 * np.exp(-(b / e) ** 2)
        for i in range(5):
            for yy in (y0 + 0.022, y1 - 0.022):
                vis.append((x0 + 0.022 + (x1 - x0 - 0.044) * i / 4, yy))
        for i in range(1, 3):
            for xx in (x0 + 0.022, x1 - 0.022):
                vis.append((xx, y0 + 0.022 + (y1 - y0 - 0.044) * i / 3))
    r = max(0.0105, c.point * 0.95)
    for (x, y) in list(vis) + list(boulons):
        k = np.hypot(X - x, Y - y)
        m = k < r * 1.6
        if m.any():
            h = h + np.where(m, 0.0018 * M.bosse(k, r) - 0.0016 * (np.abs((X - x) * 0.7 + (Y - y) * 0.7) < c.point * 0.35) * (k < r * 0.75), 0)
    return h, d, vis


def panneaux(c, rgb, zs, ys, plan="zy"):
    """Chaque tôle a sa nuance (réparée, repeinte, plus ou moins passée)."""
    A = {"z": c.z, "y": c.y, "x": np.abs(c.x)}
    i = np.searchsorted(np.array(sorted(zs)), A[plan[0]])
    j = np.searchsorted(np.array(sorted(ys)), A[plan[1]])
    t = np.sin(i * 12.9898 + j * 78.233) * 43758.5453
    t = t - np.floor(t)
    v = np.sin(i * 39.346 + j * 11.135) * 24634.6345
    v = v - np.floor(v)
    rgb = rgb * (0.93 + 0.14 * t)[..., None]
    return rgb * (1 + (v[..., None] - 0.5) * np.array([0.05, 0.0, -0.07]))


def suie(c, rgb, centre, long, larg, force=0.8):
    """Traînée noire derrière une tuyère."""
    d = c.P - np.asarray(centre)
    d[..., 0] = np.abs(c.x) - centre[0]
    z = d[..., 2]
    r = np.hypot(d[..., 0] * 0.8, d[..., 1])
    k = marche(-0.25, 0.15, z) * np.exp(-np.clip(z, 0, 99) / long) * np.exp(-(r / (larg + 0.12 * np.clip(z, 0, 9))) ** 2)
    k = k * (0.65 + 0.7 * bruit(c.P, 2.5, 83, 4, etire=(1, 2.5, 0.5)))
    return M.mel(rgb, M.SUIE, np.clip(k * force, 0, 0.85))


def finir(c, rgb, brille=0.22, usure=1.0, sale=0.42, eclats=True):
    rgb, e = M.eclats(c, rgb, 0.45) if eclats else (rgb, 0 * c.x)
    rgb, u = M.usure(c, rgb, usure) if usure else (rgb, 0 * c.x)
    rgb = suie(c, rgb, MOTEUR, 1.9, 0.42)
    rgb = M.salete(c, rgb, 1.05, sale)
    rgb = M.ombre(c, rgb)
    return rgb, np.clip(brille * (0.7 + 0.5 * bruit(c.P, 3, 91, 3)) + 0.4 * (u + e * 0.5), 0, 1)


CADRES_Z = (-4.05, -3.42, -2.46, -1.42, 0.16, 1.20, 2.12, 2.92, 3.85, 5.65, 6.62, 7.62)
TRAPPES = ((-1.22, 0.82, 0.02, 1.70), (0.40, 0.90, 1.05, 1.42), (-3.30, 0.98, -2.62, 1.50), (1.46, 1.62, 2.04, 2.14), (4.02, 2.06, 4.42, 2.40), (-2.36, 0.76, -1.52, 1.18), (5.9, 2.12, 6.4, 2.46))
LISSES = [((-3.42, 1.60), (-1.42, 1.72)), ((-1.42, 0.78), (1.20, 0.78)), ((1.20, 1.90), (8.2, 2.36)), ((-1.42, 2.52), (2.9, 2.52)), ((-4.05, 0.92), (-2.46, 0.72))]


def coque(c, nue=False):
    rgb = panneaux(c, patine(c, camouflage(c)), CADRES_Z, (0.78, 1.72, 2.52))
    cote = np.abs(c.N[..., 1]) < 0.80
    h1, d1, vis = tolerie(c, [((z, 0.4), (z, 3.2)) for z in CADRES_Z] + LISSES, "zy", TRAPPES)
    h2, d2, _ = tolerie(c, [((z, 0), (z, 1.4)) for z in CADRES_Z] + [((-4.6, 0.30), (2.6, 0.55))], "zx")
    h, d = np.where(cote, h1, h2), np.where(cote, d1, d2)
    # hublots de la soute : bague boulonnée, joint, verre sombre
    verre = np.zeros(c.x.shape)
    for z, y in FENETRES:
        r = np.hypot(c.z - z, c.y - y)
        an = np.arctan2(c.y - y, c.z - z)
        h = np.where(r < 0.235, 0.0022 * marche(0.222, 0.212, r) - 0.0040 * np.exp(-((r - 0.160) / 0.006) ** 2), h)
        q = np.abs((an / math.tau * 14) % 1 - 0.5) * r * math.tau / 14
        h = h + 0.0022 * M.bosse(np.hypot(q, r - 0.188), max(0.0085, c.point * 0.8))
        k = marche(0.156, 0.148, r)
        v = c.y - y + (c.z - z) * 0.6
        ve = M.coul("#16242b") * (0.8 + 0.5 * marche(-0.12, 0.14, v))[..., None]
        ve = M.mel(ve, M.coul("#9fc3cc"), 0.55 * np.exp(-((v - 0.045) / 0.020) ** 2) + 0.25 * np.exp(-((v - 0.085) / 0.010) ** 2))
        ve = M.mel(ve, M.TERRE, 0.5 * marche(0.09, 0.155, r) * marche(0.02, -0.12, c.y - y))
        rgb = M.mel(rgb, ve, k)
        verre = np.maximum(verre, k)
    # poignées creuses et gonds
    for z, y, dz, dy in ((-0.13, 1.16, 0.075, 0.022), (-0.13, 1.34, 0.075, 0.022), (0.94, 1.18, 0.02, 0.05), (-2.72, 1.24, 0.02, 0.05)):
        a, b = np.abs(c.z - z) - dz, np.abs(c.y - y) - dy
        k = np.maximum(a, b)
        h = h - 0.006 * marche(0.002, -0.006, k)
        rgb = M.mel(rgb, M.NOIR * 1.3, marche(0.002, -0.004, k) * 0.75)
        h = h + 0.006 * (np.abs(c.y - y) < 0.006) * (a < -0.012)
        # peinture polie par les mains autour
        rgb = M.mel(rgb, M.coul("#a39d78"), 0.45 * np.exp(-np.clip(k, 0, 9) / 0.035) * (k > 0) * bruit(c.P, 9, 411, 3))
    gonds = [(z, y) for z in (-1.10, -0.60, -0.10) for y in (0.80, 1.72)] + [(0.52, 1.43), (0.92, 1.43), (-3.16, 1.51), (-2.76, 1.51)]
    for z, y in gonds:
        k = np.maximum(np.abs(c.z - z) - 0.055, np.abs(c.y - y) - 0.013)
        h = h + 0.0035 * marche(0.003, -0.003, k) * (1 - 0.8 * (np.abs(((c.z - z) / 0.022) % 1 - 0.5) < 0.08))
    k = cote & (np.abs(c.z - 7.35) < 0.035) & (c.y > 1.9)
    rgb = np.where(k[..., None], M.mel(rgb, M.coul("#a8352a"), np.full(c.x.shape, 0.8)), rgb)
    # la peinture casse au bord des joints et sur les rivets, l'apprêt puis l'alu dessous
    n = bruit(c.P, 11, 421, 4, 0.62)
    e = np.exp(-(np.abs(d) / 0.022) ** 2)
    zone = marche(0.45, 0.62, bruit(c.P, 0.8, 423, 2))
    u = marche(0.62, 0.70, n * 0.72 + 0.26 * e * (0.35 + 0.65 * zone)) * (verre < 0.5)
    rgb = M.mel(rgb, M.APPRET * 1.05, marche(0.57, 0.62, n * 0.72 + 0.26 * e * (0.35 + 0.65 * zone)) * (verre < 0.5) * 0.7)
    rgb = M.mel(rgb, M.ALU * M.grain(c, "Metal021", 0.7, 0.5)[..., None], u * 0.85)
    rgb = M.relief(c, rgb, h - 0.0005 * u, 1.9)
    rgb = M.coulures(c, rgb, [v for v in vis if v[1] < 1.2] + gonds + [(z, y - 0.22) for z, y in FENETRES], 0.26, 0.008, 0.55, graine=7)
    rgb = M.coulures(c, rgb, [(z, 2.50) for z in np.arange(-1.3, 3, 0.31)] + [(1.98, 3.0), (2.05, 3.0)], 0.7, 0.020, 0.40, M.coul("#1a1512"), graine=9)
    rgb, br = finir(c, rgb, usure=0.0, eclats=False)
    return rgb, np.where(verre > 0.5, 0.95, np.clip(br + 0.35 * u, 0, 1))


def etiquette(c):
    """Le flanc, et la consigne peinte dessus, à l'endroit de chaque côté."""
    rgb, br = coque(c)
    z, y, l, h, texte, opt, force = ETIQUETTES[c.p["quoi"]]
    im = M.user_image(M.pochoir(texte, **opt), len(texte), force)
    w = min(l * 0.96, h * 0.92 * im.width / im.height)
    hh = w * im.height / im.width
    s = c.p["cote"]
    droite = np.array([0, 0, -s])
    # échelle de l'image : elle tient dans l'étiquette, centrée
    o = np.array([0, y - hh / 2, z + s * w / 2])
    return M.coller(c, rgb, br, im, o, droite, (0, 1, 0), w, hh, 0.9)


def tolee(c, segs, plan, trappes=(), boulons=(), h=0.0, d2=None, usure=0.8):
    """Pièce peinte quelconque : camouflage, joints rivetés, trappes, usure aux arêtes et aux joints, relief."""
    rgb = patine(c, camouflage(c))
    h1, d, vis = tolerie(c, segs, plan, trappes, boulons)
    if d2 is not None:                                  # joints donnés par leur distance (pièces tournées)
        e = max(0.0045, c.point * 0.62)
        h1, d = h1 - 0.0026 * np.exp(-(d2 / e) ** 2), np.minimum(d, d2)
    n = bruit(c.P, 11, 421, 4, 0.62)
    e = np.exp(-(np.abs(d) / 0.022) ** 2) + 0.9 * np.clip(1.1 - c.bord / 0.022, 0, 1)
    zone = marche(0.45, 0.62, bruit(c.P, 0.8, 423, 2))
    k = n * 0.72 + 0.26 * np.clip(e, 0, 1.3) * (0.35 + 0.65 * zone) * usure
    u = marche(0.62, 0.70, k)
    rgb = M.mel(rgb, M.APPRET * 1.05, marche(0.57, 0.62, k) * 0.7)
    rgb = M.mel(rgb, M.ALU * M.grain(c, "Metal021", 0.7, 0.5)[..., None], u * 0.85)
    rgb = M.relief(c, rgb, h1 + h - 0.0005 * u, 1.9)
    if vis:
        rgb = M.coulures(c, rgb, vis, 0.20, 0.008, 0.5, plan="xy" if plan[0] == "x" else "zy")
    rgb, br = finir(c, rgb, usure=0.0, eclats=False)
    return rgb, np.clip(br + 0.35 * u, 0, 1)


def capot(c):
    # grilles d'aération : lames inclinées dans un cadre
    h, g = 0 * c.x, 0 * c.x
    for z0, z1, y0, y1 in ((0.10, 0.58, 2.86, 3.10), (0.78, 1.30, 2.84, 3.06)):
        k = np.maximum(np.maximum(z0 - c.z, c.z - z1), np.maximum(y0 - c.y, c.y - y1))
        m = marche(0.004, -0.004, k)
        lame = ((c.y - y0) / 0.042) % 1
        h = h + 0.004 * marche(0.016, 0.006, np.abs(k - 0.008)) + m * 0.016 * (lame - 0.5)
        g = np.maximum(g, m * marche(0.45, 0.05, lame))
    rgb, br = tolee(c, PANNEAUX_CAPOT, "zx", ((-0.58, 0.02, -0.02, 0.28), (0.70, 0.02, 1.36, 0.26)), h=h)
    return rgb * (1 - 0.80 * g)[..., None], br * (1 - g)


def peint(c):
    return tolee(c, [((9, 9), (10, 10))], "zy")


def nacelle(c):
    d = np.minimum.reduce([np.abs(c.z - z) for z in (-1.30, -0.62, 0.10, 0.72, 1.12)])
    l = np.arctan2(c.y - 3.02, c.x - 0.45) * 0.33 + 5
    q = ((l / 0.05) % 1 - 0.5) * 0.05
    h = 0.0024 * M.bosse(np.hypot(q, d - 0.026), max(0.0070, c.point * 0.72))
    # sangles de maintien et leurs boucles
    for z in (-0.96, 0.42):
        k = np.abs(c.z - z)
        h = h + 0.004 * marche(0.022, 0.017, k) + 0.006 * marche(0.030, 0.024, k) * (np.abs(l - 5.12) < 0.03)
    return tolee(c, [((9, 9), (10, 10))], "zy", d2=d, h=h)


def aile(c):
    s = [((x, -1.3), (x, 0.6)) for x in (1.32, 1.72, 2.14)] + [((0.8, 0.02), (2.5, -0.06)), ((0.8, -0.80), (2.5, -0.60))]
    # bande antidérapante sur le dessus
    k = np.maximum(np.maximum(1.06 - c.x, c.x - 1.62), np.abs(c.z + 0.38) - 0.30)
    b = (c.N[..., 1] > 0.5) * marche(0.004, -0.004, k)
    rgb, br = tolee(c, s, "xz", ((1.40, -0.36, 1.66, -0.10), (1.78, -0.40, 2.08, -0.12)), h=0.002 * b * bruit(c.P, 90, 5, 1))
    noir_ = M.coul("#2a2b28") * (0.7 + 0.7 * bruit(c.P, 60, 5, 2))[..., None]
    usee = marche(0.72, 0.60, bruit(c.P, 5, 431, 4, 0.6))
    return M.mel(rgb, noir_, b * usee * 0.9), br * (1 - b)


def derive(c):
    t = (c.y - 2.42) / 2.0
    za = 7.18 + t * 1.16
    d2 = np.abs(c.z - (za + (8.36 + t * 0.56 - za) * 0.70))
    return tolee(c, [((7.3, y), (9.0, y)) for y in (2.82, 3.30, 3.96, 4.24)], "zy", ((7.62, 2.90, 7.86, 3.22),), d2=d2)


def stab(c):
    return tolee(c, [((x, 6.5), (x, 7.8)) for x in (0.52, 0.98, 1.42)] + [((0.1, 7.32), (1.8, 7.38))], "xz")


def panier(c):
    rgb = M.coul("#5c5e4e") * (0.88 + 0.24 * bruit(c.P, 2.5, 13, 4))[..., None]
    for z in (0.10, 0.62, 1.12, 1.54):
        k = np.clip(1.3 - np.abs(c.z - LANCE[2] - z) / 0.022, 0, 1)
        rgb = rgb * (1 - 0.35 * k)[..., None]
    k = np.abs(c.z - LANCE[2] - 0.36) < 0.045
    rgb = np.where(k[..., None], M.mel(rgb, M.coul("#b49a34"), np.full(c.x.shape, 0.8)), rgb)
    k = marche(0.22, 0.0, c.z - LANCE[2]) * (0.4 + bruit(c.P, 7, 15, 3))
    rgb = M.mel(rgb, M.SUIE, np.clip(k, 0, 0.8))
    rgb, u = M.usure(c, rgb, 1.0)
    return M.ombre(c, rgb), np.clip(0.28 + 0.4 * u, 0, 1)


def alveoles(c):
    ce, e1, e2, r = c.p["disque"]
    q = c.P - ce
    a, b = q @ e1, q @ e2
    rgb = np.broadcast_to(M.coul("#6b6c60"), c.P.shape) * (0.8 + 0.4 * bruit(c.P, 9, 3, 3))[..., None]
    trous = [(0.0, 0.0)] + [(0.082 * math.cos(math.tau * i / 6), 0.082 * math.sin(math.tau * i / 6)) for i in range(6)] \
        + [(0.156 * math.cos(math.tau * (i + 0.5) / 12), 0.156 * math.sin(math.tau * (i + 0.5) / 12)) for i in range(12)]
    pt = max(c.point, 0.004)
    for i, (u, v) in enumerate(trous):
        t = np.hypot(a - u, b - v)
        rgb = rgb * (1 + 0.35 * np.clip(1 - np.abs(t - 0.036) / pt, 0, 1))[..., None]
        k = marche(0.032 + pt * 0.5, 0.032 - pt * 0.5, t)
        rgb = M.mel(rgb, M.coul("#0b0b0c"), k)
        if i % 5 != 3:                                   # ogive de la roquette au fond du tube
            rgb = M.mel(rgb, M.coul("#4f5140") * (1.2 - 12 * np.hypot(a - u - 0.006, b - v - 0.006))[..., None], marche(0.021 + pt * .4, 0.021 - pt * .4, t))
    return M.ombre(c, M.mel(rgb, M.SUIE, 0.35 * bruit(c.P, 12, 8, 3)), 0.4, 0.3), np.full(c.x.shape, 0.2)


def tube_missile(c):
    rgb = M.coul("#555945") * (0.86 + 0.26 * bruit(c.P, 3, 17, 4))[..., None]
    for z in (0.05, 0.42, 1.16, 1.57):
        rgb = rgb * (1 - 0.4 * np.clip(1.2 - np.abs(c.z + 1.10 - z) / 0.016, 0, 1))[..., None]
    k = np.abs(c.z + 1.10 - 0.24) < 0.03
    rgb = np.where(k[..., None], M.mel(rgb, M.coul("#b49a34"), np.full(c.x.shape, 0.75)), rgb)
    return M.ombre(c, rgb), np.full(c.x.shape, 0.26)


def bout_missile(c):
    ce, e1, e2, r = c.p["disque"]
    t = np.linalg.norm(c.P - ce, axis=-1) / r
    rgb = M.mel(np.broadcast_to(M.coul("#3b3d31"), c.P.shape), M.coul("#16171a"), marche(0.86, 0.78, t))
    rgb = M.mel(rgb, M.coul("#53636a"), marche(0.42, 0.30, t))
    return rgb, np.where(t < 0.4, 0.8, 0.25)


def arme(c):
    n = bruit(c.P, 12, 19, 3)
    rgb = M.coul("#2b2d30") * (0.8 + 0.5 * n)[..., None]
    k = np.clip(1.2 - c.bord / 0.010, 0, 1)
    rgb = rgb * (1 + 0.8 * k * marche(0.4, 0.7, n))[..., None]
    return M.ombre(c, rgb, 0.7, 0.4), np.clip(0.42 + 0.3 * n, 0, 1)


def canon(c):
    rgb = M.coul("#34363a") * (0.8 + 0.5 * bruit(c.P, 20, 23, 3))[..., None]
    k = marche(-2.18, -2.32, c.z)
    return M.mel(rgb, M.coul("#1a1714"), k * 0.8), np.full(c.x.shape, 0.55)


def bouche(c):
    ce, e1, e2, r = c.p["disque"]
    q = c.P - ce
    a, b = q @ e1, q @ e2
    rgb = np.broadcast_to(M.coul("#3a3c40"), c.P.shape).copy()
    for i in range(6):
        t = np.hypot(a - 0.044 * math.sin(math.tau * i / 6 + math.pi / 2), b - 0.044 * math.cos(math.tau * i / 6 + math.pi / 2))
        rgb = M.mel(rgb, M.coul("#070707"), marche(0.014, 0.008, t))
    return rgb, np.full(c.x.shape, 0.5)


def optique(c):
    """Boule d'observation : peinture sombre, grande lentille devant, petite à côté."""
    n = bruit(c.P, 6, 25, 3)
    rgb = M.coul("#3f423a") * (0.85 + 0.3 * n)[..., None]
    g = np.full(c.x.shape, 0.3)
    b = c.p["boule"]
    d = c.P - b
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    for u, r, col in (((-0.24, -0.12, -1), 0.46, "#1a2a36"), ((0.42, -0.06, -0.9), 0.27, "#2c1f33"), ((0.10, -0.62, -0.8), 0.18, "#1f2c2a")):
        u = np.array(u) / np.linalg.norm(u)
        t = np.arccos(np.clip(d @ u, -1, 1))
        rgb = rgb * (1 - 0.6 * np.clip(1.2 - np.abs(t - r * 1.12) / (r * 0.12), 0, 1))[..., None]
        k = marche(r * 1.02, r * 0.94, t)
        q = M.coul(col) * (0.6 + 1.6 * marche(r, -r * 0.4, t - 0.4 * r * (d[..., 1:2][..., 0] > -0.1)))[..., None]
        rgb = M.mel(rgb, q, k)
        g = np.where(k > 0.5, 0.95, g)
    return M.ombre(c, rgb, 0.6, 0.4), g


def filtre(c):
    """Champignon antipoussière de l'entrée d'air : tôle perforée."""
    rgb = M.coul("#6f7263") * (0.85 + 0.3 * bruit(c.P, 4, 27, 3))[..., None]
    r = np.hypot(c.P[..., 0] - 0.45, c.P[..., 1] - 3.02)
    th = np.arctan2(c.P[..., 1] - 3.02, c.P[..., 0] - 0.45)
    k = (r > 0.05) & (r < 0.225)
    k &= (np.sin(th * 18) > -0.15) & (np.sin(r * 150) > -0.2)
    rgb = np.where(k[..., None], rgb * 0.42, rgb)
    return M.ombre(c, M.salete(c, rgb, 1.0, 0.3)), np.full(c.x.shape, 0.25)


def entree(c):
    return np.broadcast_to(M.coul("#08090a"), c.P.shape), np.full(c.x.shape, 0.05)


def tuyere(c):
    n = bruit(c.P, 5, 29, 4)
    rgb = M.mel(np.broadcast_to(M.coul("#4d4741"), c.P.shape), M.coul("#6d4c36"), marche(0.45, 0.7, n) * 0.6)
    q = (c.P - np.array(MOTEUR))
    k = marche(-0.30, 0.0, np.linalg.norm(q, axis=-1) * -1)
    rgb = M.mel(rgb, M.SUIE, np.clip(k * 0.75 + 0.2 * n, 0, 0.9))
    return M.ombre(c, rgb), np.full(c.x.shape, 0.35)


def verriere(c):
    """Verre presque clair : teinte légère, reflets en biais, poussière dans les coins et le long des montants."""
    av = c.p["av"]
    S = VERRIERE_AV if av else VERRIERE_AR
    zs = [z for z, _ in MONTANTS[av]]
    d = np.minimum.reduce([np.abs(c.z - z) for z in zs])
    bas = c.y - np.interp(c.z, [q[0] for q in S], [q[4] for q in S])
    n = bruit(c.P, 7, 33, 4, 0.6)
    bio = c.y * 0.9 + c.z * 0.75 + np.abs(c.x) * 0.35
    reflet = 0.30 * np.exp(-((((bio * 1.9) % 1) - 0.42) / 0.10) ** 2) + 0.18 * np.exp(-((((bio * 1.9) % 1) - 0.66) / 0.035) ** 2)
    reflet = reflet * marche(0.35, 0.75, bruit(c.P, 0.9, 35, 2))
    poudre = marche(0.09, 0.0, d) * 0.5 + marche(0.14, 0.0, bas) * 0.7
    poudre = np.clip(poudre * (0.35 + 1.0 * n), 0, 0.75)
    rayures = 0.10 * marche(0.80, 0.86, bruit(c.P, 24, 37, 2, etire=(1, 0.15, 1)))
    rgb = np.broadcast_to(M.coul("#4a6f78"), c.P.shape)
    rgb = M.mel(rgb, M.coul("#dfeaec"), np.clip(reflet * 2.2, 0, 1))
    rgb = M.mel(rgb, M.coul("#a99a78"), poudre)
    return rgb, np.clip(0.15 + reflet + 0.55 * poudre + rayures, 0, 0.9)


def montant(c):
    """Cadre de verrière : tube plat peint, vis tous les huit centimètres, joint noir contre le verre."""
    rgb = patine(c, np.broadcast_to(FONCE * 0.95, c.P.shape))
    b = np.minimum(c.s, c.lu - c.s) if c.n.dur[0] else np.full(c.x.shape, 0.02)
    q = ((c.t / 0.085) % 1 - 0.5) * 0.085
    h = 0.0016 * M.bosse(np.hypot(q, c.s - c.lu / 2), max(0.0075, c.point * 0.75)) + 0.002 * marche(0.0, 0.010, b)
    rgb = M.relief(c, rgb, h, 1.2)
    rgb = M.mel(rgb, M.NOIR, marche(0.007, 0.002, b) * 0.85)
    n = bruit(c.P, 13, 43, 4, 0.6)
    u = marche(0.58, 0.68, n * 0.8 + 0.12 * marche(0.016, 0.006, b))
    return M.mel(rgb, M.ALU, u * 0.45), np.clip(0.25 + 0.4 * u, 0, 1)


BLEU_POSTE = M.coul("#5f9c92")


def paroi(c):
    """Intérieur du poste : tôle peinte en bleu-vert, nervures, câbles, boîtiers, vis ; usée là où l'on passe."""
    rgb = BLEU_POSTE * M.grain(c, "Metal041B", 1.1, 0.35)[..., None] * (0.90 + 0.22 * bruit(c.P, 2.3, 501, 4))[..., None]
    z, y = c.z, c.y
    nerv = np.abs(((z + 0.04) / 0.21) % 1 - 0.5) * 0.21
    h = 0.006 * marche(0.018, 0.010, 0.105 - nerv)
    q = ((y / 0.055) % 1 - 0.5) * 0.055
    h = h + 0.0018 * M.bosse(np.hypot(q, 0.105 - nerv), max(0.006, c.point * 0.7))
    for i, y0 in enumerate((1.36, 1.41, 1.46)):                 # faisceau de câbles
        yy = y0 + 0.012 * np.sin(z * 5 + i) + 0.34 * marche(-2.92, -2.70, z)
        k = M.bosse(np.abs(y - yy), 0.013)
        rgb = np.where((k > 0)[..., None], M.coul(("#1d1d1f", "#6b2b22", "#1f2a33")[i]) * (0.6 + 0.9 * k)[..., None], rgb)
        h = h + 0.010 * k
    for z0, y0, l, e in ((-3.62, 1.56, 0.16, 0.09), (-3.30, 1.20, 0.12, 0.12), (-2.46, 1.90, 0.15, 0.10), (-2.12, 1.62, 0.12, 0.13)):
        k = np.maximum(np.abs(z - z0) - l / 2, np.abs(y - y0) - e / 2)
        m = marche(0.003, -0.003, k)
        rgb = M.mel(rgb, M.coul("#2c2f30") * (0.9 + 0.3 * bruit(c.P, 20, 503, 2))[..., None], m)
        h = h + 0.014 * m
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            h = h + 0.002 * M.bosse(np.hypot(z - z0 - a * (l / 2 - 0.012), y - y0 - b * (e / 2 - 0.012)), 0.006)
        w = np.hypot(z - z0, y - y0)
        rgb = M.mel(rgb, M.coul("#c9a13a"), marche(0.016, 0.012, w) * m)
    n = bruit(c.P, 10, 505, 4, 0.62)
    u = marche(0.62, 0.70, n * 0.8 + 0.14 * marche(0.10, 0.0, c.v * c.lv))
    rgb = M.mel(rgb, M.ALU, u * 0.7)
    rgb = M.relief(c, rgb, h, 0.8)
    return M.ombre(c, M.mel(rgb, M.TERRE * 0.7, marche(0.35, 0.0, c.lv - c.t) * 0.5 * n), 0.85, 0.35, 0.0), np.clip(0.2 + 0.4 * u, 0, 1)


def plancher(c):
    a = M.photo(c, "DiamondPlate008C", 0.42)
    rgb = M.coul("#6f7370") * (a.mean(-1, keepdims=True) / 0.42) ** 1.5
    return M.ombre(c, M.mel(rgb, M.TERRE * 0.7, 0.55 * bruit(c.P, 4, 511, 4)), 0.8, 0.4), np.full(c.x.shape, 0.35)


def cloison(c):
    """Matelas isolant piqué en losanges, toile sable."""
    a, b = (c.x + c.y) / 0.13, (c.x - c.y) / 0.13
    d = np.minimum(np.abs(a % 1 - 0.5), np.abs(b % 1 - 0.5))
    p = np.hypot(np.abs(a % 1 - 0.5) - 0.5, np.abs(b % 1 - 0.5) - 0.5)
    h = 0.016 * (0.5 - np.maximum(np.abs(a % 1 - 0.5), np.abs(b % 1 - 0.5))) ** 0.7
    rgb = tissu(c, M.coul("#8d8358"), 0.0022)
    rgb = M.relief(c, rgb, h, 0.8)
    k = np.minimum(np.abs(a % 1), np.abs(b % 1))
    return M.ombre(c, rgb, 0.8, 0.5, 0.0), np.full(c.x.shape, 0.05)


def tissu(c, couleur, pas=0.003, force=0.22):
    """Toile : fils croisés, plis, grain."""
    pas = max(pas, c.point * 2.2)
    f = np.sin(c.s / pas * math.pi) * np.sin(c.t / pas * math.pi)
    n = bruit(c.P, 7, 521, 4, 0.55)
    return couleur * (1 + force * f * 0.5 + 0.55 * (n - 0.5))[..., None]


def gilet(c):
    """Combinaison sable, gilet kaki à poches, sangles du harnais et boucle."""
    x0, y0, z0 = c.p["buste"]
    x, y, z = c.x - x0, c.y - y0, c.z - z0
    dev = z < 0.02
    rgb = tissu(c, M.coul("#857e4b"))
    g = marche(-0.190, -0.205, y) * marche(-0.60, -0.58, y) * marche(0.180, 0.168, np.abs(x))
    rgb = M.mel(rgb, tissu(c, M.coul("#4b5230")), g)
    h = 0.006 * g
    for cx in (-0.10, 0.0, 0.10):                                # poches
        for cy, e in ((-0.50, 0.075), (-0.385, 0.06)):
            k = np.maximum(np.abs(x - cx) - 0.040, np.abs(y - cy) - e / 2 * 0.9)
            m = marche(0.004, -0.004, k) * dev
            h = h + 0.010 * m - 0.004 * np.exp(-((y - cy - e * 0.18) / 0.004) ** 2) * m
            rgb = M.mel(rgb, tissu(c, M.coul("#5d6437")), m)
    for s in (1, -1):                                             # sangles des épaules vers la boucle
        t = np.clip((-0.18 - y) / 0.30, 0, 1)
        k = np.abs(x - s * (0.105 * (1 - t) + 0.012 * t))
        m = marche(0.023, 0.019, k) * (y > -0.49) * dev
        rgb = M.mel(rgb, M.coul("#2f3a5e") * (1 + 0.3 * np.sin(y * 900))[..., None], m)
        h = h + 0.005 * m
    k = np.hypot(x, y + 0.475)
    rgb = M.mel(rgb, M.coul("#b8b4a6"), marche(0.030, 0.026, k) * dev)
    h = h + 0.008 * marche(0.030, 0.024, k) * dev
    p = plis(c)
    rgb = rgb * np.clip(1 + 40 * (p - p.mean()), 0.68, 1.18)[..., None]
    rgb = M.relief(c, rgb, h + p, 0.9)
    return M.ombre(c, rgb, 0.85, 0.45), np.where((k < 0.028) & dev, 0.6, 0.06)


def plis(c):
    """Plis de toile (mètres) : arêtes vives et creux, serrés autour des articulations."""
    P = c.P
    k = np.exp(-np.linalg.norm(P - np.asarray(c.p["coude"]), axis=-1) / 0.10) if "coude" in c.p else 0.4 * np.ones(c.x.shape)
    w = P + 0.05 * (bruit(P, 9, 571, 2)[..., None] - 0.5)
    a = np.abs(2 * bruit(w, 15, 573, 2, 0.5, etire=(1, 1.9, 1.3)) - 1)
    b = np.abs(2 * bruit(w, 34, 575, 2, 0.5, etire=(1, 1.7, 1.2)) - 1)
    return 0.010 * (0.45 + 0.9 * k) * np.clip(a, 0, 0.6) + 0.0035 * (0.4 + k) * np.clip(b, 0, 0.6)


def manche_tenue(c):
    h = plis(c)
    rgb = tissu(c, M.coul("#857e4b"))
    f = h - h.mean()
    rgb = rgb * np.clip(1 + 55 * f, 0.62, 1.22)[..., None]            # plis cuits : fond sombre, crête claire
    rgb = M.relief(c, rgb, h, 1.0)
    return M.ombre(c, M.salete(c, rgb, 0.0, 0.0), 0.85, 0.5), np.full(c.x.shape, 0.05)


def gant(c):
    """Cuir noir usé, coutures claires."""
    n = bruit(c.P, 34, 541, 3)
    rgb = M.coul("#2f2923") * (0.72 + 0.6 * n)[..., None]
    k = np.clip(1.2 - c.bord / 0.006, 0, 1)
    rgb = M.mel(rgb, M.coul("#7c6a55"), k * 0.55 * marche(0.35, 0.65, n))
    return M.ombre(c, rgb, 0.85, 0.3), np.clip(0.22 + 0.25 * n, 0, 1)


def carte(c):
    """Carte pliée sous plastique : terrain, routes, un trait au crayon rouge."""
    from PIL import ImageDraw
    im = Image.new("RGB", (320, 500), (206, 198, 160))
    d = ImageDraw.Draw(im)
    g = np.random.default_rng(5)
    for i in range(9):
        x, y, r = g.uniform(0, 320), g.uniform(0, 500), g.uniform(40, 110)
        d.ellipse((x - r, y - r * .7, x + r, y + r * .7), fill=(158, 176, 118) if i % 3 else (120, 160, 178))
    for i in range(5):
        p = [(g.uniform(0, 320), y) for y in range(0, 560, 80)]
        d.line(p, fill=(150, 92, 60), width=5)
    for q in range(0, 500, 62):
        d.line((0, q, 320, q), fill=(140, 134, 104), width=2)
    for q in range(0, 320, 62):
        d.line((q, 0, q, 500), fill=(140, 134, 104), width=2)
    d.line([(40, 440), (120, 300), (210, 250), (260, 90)], fill=(196, 40, 34), width=9)
    d.ellipse((240, 66, 284, 110), outline=(196, 40, 34), width=8)
    d.line((160, 0, 160, 500), fill=(120, 114, 90), width=4)
    h = c.N[..., 1] > 0.7
    P = c.P
    o = np.array([P[..., 0].min(), 0, P[..., 2].max()])
    rgb, br = M.coller(c, np.full(P.shape, 0.12), np.full(c.x.shape, 0.55), im, o, (1, 0, 0), (0, 0, -1), max(0.02, np.ptp(P[..., 0])), max(0.02, np.ptp(P[..., 2])))
    return np.where(h[..., None], rgb, M.NOIR * 1.5), br


def peau(c):
    return M.ombre(c, M.coul("#a9775a") * (0.9 + 0.2 * bruit(c.P, 20, 543, 2))[..., None], 0.7, 0.3), np.full(c.x.shape, 0.12)


def casque(c):
    """Coque de casque de vol : vert olive mat, bourrelet autour du visage, bande jaune, éraflures ; sous le bord, la doublure et la peau."""
    t = c.P - np.array(c.p["tete"])
    x, y, z = t[..., 0], t[..., 1], t[..., 2]
    rgb = M.coul("#59603a") * (0.90 + 0.2 * bruit(c.P, 9, 35, 4))[..., None] * M.grain(c, "Metal041B", 0.5, 0.35)[..., None]
    # ouverture du visage : du front au menton, bord caoutchouc
    f = np.maximum(np.abs(x) - 0.088 - 0.10 * np.clip(-0.02 - y, 0, 0.06), np.maximum(y - 0.030, z + 0.030))
    ouvert = marche(0.002, -0.003, f)
    h = 0.006 * np.exp(-((f - 0.010) / 0.007) ** 2)
    rgb = M.mel(rgb, M.coul("#1d1e1b"), np.exp(-((f - 0.008) / 0.007) ** 2) * 0.9)
    pe = M.coul("#a9775a") * (0.75 + 0.3 * bruit(c.P, 30, 37, 2))[..., None]
    rgb = M.mel(rgb, pe, ouvert)
    bande = marche(0.0125, 0.0105, np.abs(x - 0.040)) * (y > 0.03) * (1 - ouvert)
    rgb = M.mel(rgb, M.coul("#c79a34"), bande * marche(0.72, 0.62, bruit(c.P, 22, 39, 3)))
    bande = marche(0.0050, 0.0035, np.abs(x - 0.062)) * (y > 0.03) * (1 - ouvert)
    rgb = M.mel(rgb, M.coul("#c79a34"), bande)
    n = bruit(c.P, 26, 43, 4, 0.65)
    u = marche(0.70, 0.76, n) * (1 - ouvert)
    rgb = M.mel(rgb, M.coul("#a8a48c"), u * 0.6)
    rgb = M.relief(c, rgb, h - 0.0008 * u, 1.0)
    return M.ombre(c, rgb, 0.75, 0.3), np.where(ouvert > 0.5, 0.1, 0.34)


def visiere(c):
    """Visière fumée : reflet du ciel en haut, de l'horizon en biais."""
    t = c.P - np.array(c.p["tete"])
    x, y = t[..., 0], t[..., 1]
    v = marche(-0.04, 0.03, y)
    rgb = M.mel(np.broadcast_to(M.coul("#0e141b"), c.P.shape), M.coul("#38566b"), v * 0.8)
    ref = 0.75 * np.exp(-((y - 0.010 + x * 0.22) / 0.006) ** 2) + 0.35 * np.exp(-((y + 0.012 + x * 0.22) / 0.003) ** 2)
    rgb = M.mel(rgb, M.coul("#cfe2ea"), ref * marche(0.10, 0.02, np.abs(x + 0.03)))
    return rgb, np.full(c.x.shape, 0.95)


def carter(c):
    """Carter de visière : coque lisse plus sombre, molettes et vis."""
    t = c.P - np.array(c.p["tete"])
    rgb = M.coul("#474d2f") * (0.9 + 0.2 * bruit(c.P, 12, 581, 3))[..., None]
    an = np.arctan2(t[..., 0], -t[..., 2])
    h = 0 * an
    for a in (-1.05, -0.35, 0.35, 1.05):
        k = np.hypot((an - a) * 0.145, t[..., 1] - 0.040)
        h = h + 0.003 * M.bosse(k, 0.007)
        rgb = M.mel(rgb, M.coul("#9b9a90"), marche(0.007, 0.005, k) * 0.7)
    k = np.hypot(an * 0.145, t[..., 1] - 0.070)
    rgb = M.mel(rgb, M.coul("#1b1c1a"), marche(0.014, 0.012, k))
    rgb, u = M.usure(c, rgb, 1.0, 0.007, M.coul("#a8a48c"))
    return M.ombre(c, M.relief(c, rgb, h, 1.0), 0.7, 0.3), np.full(c.x.shape, 0.36)


def ecouteur(c):
    rgb = M.coul("#2c2e27") * (0.8 + 0.5 * bruit(c.P, 26, 585, 3))[..., None]
    k = np.clip(1 - np.abs(c.u - 0.55) / 0.08, 0, 1)
    return M.ombre(c, rgb * (1 + 0.6 * k)[..., None], 0.6, 0.2), np.full(c.x.shape, 0.3)


def masque(c):
    """Masque à oxygène : caoutchouc gris-vert, soupape devant, armature métallique."""
    b = np.asarray(c.p["masque"])
    d = np.linalg.norm(c.P - b, axis=-1)
    rgb = M.coul("#3d4238") * (0.85 + 0.35 * bruit(c.P, 26, 587, 3))[..., None]
    h = 0.004 * np.exp(-((d - 0.034) / 0.004) ** 2)
    rgb = M.mel(rgb, M.coul("#15161a"), marche(0.024, 0.020, d))
    rgb = M.mel(rgb, M.coul("#8e8f86"), np.exp(-((d - 0.026) / 0.003) ** 2) * 0.8)
    t = np.abs(c.x)
    rgb = M.mel(rgb, M.coul("#23251f"), marche(0.052, 0.057, t) * 0.7)
    return M.ombre(c, M.relief(c, rgb, h, 1.0), 0.8, 0.3), np.full(c.x.shape, 0.3)


def tuyau(c):
    """Tuyau annelé du masque."""
    a = 0.5 + 0.5 * np.sin(c.s / 0.011 * math.tau)
    rgb = M.coul("#4a4e42") * (0.38 + 0.75 * a)[..., None]
    return M.ombre(c, rgb, 0.7, 0.3), np.full(c.x.shape, 0.2)


def siege(c):
    """Cuir fauve cousu, usé au milieu, sur armature noire."""
    n = bruit(c.P, 16, 551, 4, 0.6)
    rgb = M.coul("#8a5427") * (0.80 + 0.45 * n)[..., None]
    b = np.minimum(np.minimum(c.s, c.lu - c.s), np.minimum(c.t, c.lv - c.t))
    k = np.abs((c.s / max(c.lu, 0.05) * max(1, round(c.lu / 0.11))) % 1 - 0.5)
    h = 0.012 * (1 - (2 * k) ** 4) * marche(0.0, 0.03, b)
    h = h - 0.0015 * (np.abs(b - 0.016) < c.point * 0.6) * (np.sin(c.s * 500 + c.t * 500) > 0)
    rgb = M.mel(rgb, M.coul("#b98a55"), 0.35 * marche(0.02, 0.10, b) * marche(0.45, 0.7, n))
    rgb = M.relief(c, rgb, h, 0.8)
    return M.ombre(c, rgb, 0.8, 0.35, 0.0), np.clip(0.30 + 0.25 * n, 0, 1)


def blindage(c):
    rgb = M.coul("#4e5240") * M.grain(c, "Metal021", 0.6, 0.5)[..., None]
    b = c.bord
    q = ((c.s / 0.07) % 1 - 0.5) * 0.07
    rgb = M.relief(c, rgb, 0.003 * M.bosse(np.hypot(q, c.t - 0.022), 0.009), 0.9)
    rgb, u = M.usure(c, rgb, 1.0, 0.012)
    return M.ombre(c, rgb), np.clip(0.3 + 0.4 * u, 0, 1)


def noir(c):
    """Aluminium anodisé noir, arêtes polies."""
    n = bruit(c.P, 22, 561, 3)
    rgb = M.coul("#232527") * (0.75 + 0.5 * n)[..., None]
    k = np.clip(1.2 - c.bord / max(0.006, c.point), 0, 1) * marche(0.35, 0.7, bruit(c.P, 14, 563, 3))
    return M.ombre(c, M.mel(rgb, M.coul("#8c8f90"), k * 0.7), 0.6, 0.3, 0.0), np.clip(0.30 + 0.4 * k, 0, 1)


def _cadran(d, x, y, r, aiguille, tour=270, rouge=None, clair=(232, 236, 224), chiffres=6):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(92, 94, 92))
    d.ellipse((x - r * .9, y - r * .9, x + r * .9, y + r * .9), fill=(14, 15, 16))
    if rouge:
        d.arc((x - r * .78, y - r * .78, x + r * .78, y + r * .78), 135 + rouge[0] * tour, 135 + rouge[1] * tour, fill=(214, 60, 36), width=max(2, int(r * .12)))
        d.arc((x - r * .78, y - r * .78, x + r * .78, y + r * .78), 135, 135 + rouge[0] * tour, fill=(70, 160, 80), width=max(2, int(r * .12)))
    for i in range(chiffres * 2 + 1):
        a = math.radians(135 + tour * i / (chiffres * 2))
        q = .62 if i % 2 == 0 else .72
        d.line((x + math.cos(a) * r * q, y + math.sin(a) * r * q, x + math.cos(a) * r * .84, y + math.sin(a) * r * .84), fill=clair, width=max(2, int(r * (.08 if i % 2 == 0 else .05))))
    a = math.radians(135 + tour * aiguille)
    d.line((x - math.cos(a) * r * .18, y - math.sin(a) * r * .18, x + math.cos(a) * r * .66, y + math.sin(a) * r * .66), fill=(250, 240, 214), width=max(2, int(r * .10)))
    d.ellipse((x - r * .12, y - r * .12, x + r * .12, y + r * .12), fill=(120, 122, 120))


def dessin_planche(av, allume=False):
    """Planche de bord, en grand : cadrans, horizon, écran de visée, voyants, interrupteurs. ``allume`` : seulement ce qui brille."""
    from PIL import ImageDraw, ImageFont
    W, H_ = 940, 540
    im = Image.new("RGB", (W, H_), (0, 0, 0) if allume else (46, 50, 50))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("DejaVuSans-Bold.ttf", 19)
    if not allume:
        for x in range(30, W, 176):
            for y in (24, H_ - 24):
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(120, 122, 118))
                d.line((x - 6, y - 5, x + 6, y + 5), fill=(30, 30, 30), width=3)
    pos = [(120, 140, 78, .55, (.8, 1)), (300, 140, 78, .32, None), (640, 140, 78, .68, (.75, 1)), (820, 140, 78, .44, None), (112, 330, 62, .7, (.7, .95)), (262, 330, 62, .4, None), (690, 330, 62, .25, (.8, 1)),
           (836, 330, 62, .6, None)] if not av else [(110, 130, 66, .6, None), (250, 130, 66, .35, (.8, 1)), (700, 130, 66, .5, None), (836, 130, 66, .7, (.7, 1)), (110, 300, 56, .3, None), (836, 300, 56, .5, None)]
    if allume:
        c2 = Image.new("RGB", (W, H_), (0, 0, 0))
        e = ImageDraw.Draw(c2)
        for (x, y, r, a, ro) in pos:
            _cadran(e, x, y, r, a, 270, None, (120, 190, 110))
        a = np.asarray(c2, np.float32)
        a = a * ((a[..., 1:2] > 100) & (a[..., 0:1] < 200) & (np.ptp(a, axis=-1, keepdims=True) > 30))
        im = Image.fromarray((a * 0.55).astype(np.uint8))
        d = ImageDraw.Draw(im)
    else:
        for (x, y, r, a, ro) in pos:
            _cadran(d, x, y, r, a, 270, ro)
    # au milieu : horizon artificiel (pilote) ou écran de visée (tireur)
    cx, cy = 470, 190 if not av else 230
    if not av:
        d.rounded_rectangle((cx - 82, cy - 118, cx + 82, cy + 118), 16, fill=(20, 21, 22) if not allume else (0, 0, 0))
        if not allume:
            d.pieslice((cx - 70, cy - 70, cx + 70, cy + 70), 172, 352, fill=(86, 140, 176))
            d.pieslice((cx - 70, cy - 70, cx + 70, cy + 70), -8, 172, fill=(122, 82, 44))
            d.line((cx - 69, cy + 10, cx + 69, cy - 10), fill=(240, 240, 230), width=5)
            d.line((cx - 42, cy, cx - 14, cy), fill=(236, 190, 60), width=8)
            d.line((cx + 14, cy, cx + 42, cy), fill=(236, 190, 60), width=8)
    else:
        d.rounded_rectangle((cx - 170, cy - 150, cx + 170, cy + 130), 14, fill=(26, 28, 28) if not allume else (0, 0, 0))
        d.rectangle((cx - 146, cy - 126, cx + 146, cy + 92), fill=(18, 52, 34) if not allume else (10, 46, 24))
        g = np.random.default_rng(3)
        v = (74, 200, 116) if allume else (90, 220, 130)
        y0 = [cy + 20 + 16 * math.sin(x / 34) + g.normal(0, 3) for x in range(-146, 147, 12)]
        d.polygon([(cx - 146, cy + 92)] + [(cx - 146 + 12 * i, y) for i, y in enumerate(y0)] + [(cx + 146, cy + 92)], fill=(22, 84, 50) if allume else (26, 92, 56))
        d.line((cx - 60, cy, cx - 14, cy), fill=v, width=4)
        d.line((cx + 14, cy, cx + 60, cy), fill=v, width=4)
        d.line((cx, cy - 46, cx, cy - 12), fill=v, width=4)
        d.line((cx, cy + 12, cx, cy + 46), fill=v, width=4)
        d.rectangle((cx - 34, cy - 28, cx + 34, cy + 28), outline=v, width=3)
        d.text((cx - 138, cy - 122), "VISEE  AUTO", font=f, fill=v)
        d.text((cx + 40, cy + 64), "1 240 M", font=f, fill=v)
    # voyants et interrupteurs
    y = 455
    cols = [(226, 60, 40), (232, 170, 40), (70, 190, 90), (232, 170, 40), (226, 60, 40), (70, 190, 90)]
    for i in range(12):
        x = 60 + i * 74
        if allume:
            if i % 5 in (1, 3):
                d.rounded_rectangle((x - 20, y - 14, x + 20, y + 14), 5, fill=tuple(int(q * 0.9) for q in cols[i % 6]))
            continue
        d.rounded_rectangle((x - 24, y - 18, x + 24, y + 18), 6, fill=(18, 18, 18))
        d.rounded_rectangle((x - 20, y - 14, x + 20, y + 14), 5, fill=tuple(int(q * (0.95 if i % 5 in (1, 3) else 0.4)) for q in cols[i % 6]))
        d.ellipse((x - 9, y + 34, x + 9, y + 52), fill=(150, 152, 148))
        d.rounded_rectangle((x - 4, y + 22, x + 4, y + 46), 3, fill=(214, 214, 206))
    return im


def _sur_planche(c, av, allume):
    _, yp, zp = PLANCHES[0 if av else 1][1], PLANCHES[0 if av else 1][1], PLANCHES[0 if av else 1][0]
    R = rot("x", 14)
    o = np.array([0, yp, zp]) + R @ np.array([0.235, -0.135, 0.02])
    # vue de l'équipier (il regarde vers -z) : la droite de l'image est à x positif... la planche lui fait face
    z = np.zeros(c.P.shape)
    o = np.array([0, yp, zp]) + R @ np.array([-0.235, -0.135, 0.02])
    return M.coller(c, z, np.zeros(c.x.shape), dessin_planche(av, allume), o, (1, 0, 0), R @ np.array([0, 1.0, 0]), 0.47, 0.27)[0]


def planche(c):
    rgb = _sur_planche(c, c.p["av"], False)
    return rgb * (0.62 + 0.38 * c.creux)[..., None], np.full(c.x.shape, 0.42)


def ecrans(c):
    return _sur_planche(c, c.p["av"], True), np.ones(c.x.shape)


def console(c):
    """Console latérale : rangées d'interrupteurs, boutons, poignée jaune et noire, étiquettes."""
    from PIL import ImageDraw, ImageFont
    im = Image.new("RGB", (220, 1000), (52, 56, 56))
    d = ImageDraw.Draw(im)
    g = np.random.default_rng(11 + c.p["cote"] + 5 * c.p["av"])
    y = 20
    while y < 940:
        h = int(g.integers(110, 220))
        d.rounded_rectangle((12, y, 208, min(y + h - 14, 985)), 8, fill=(30, 32, 33), outline=(92, 96, 94), width=3)
        for a, b in ((24, y + 12), (196, y + 12)):
            d.ellipse((a - 5, b - 5, a + 5, b + 5), fill=(130, 132, 128))
        q = g.integers(0, 4)
        for j in range(y + 40, min(y + h - 30, 960), 44):
            for x in (48, 90, 132, 174):
                if q == 0:
                    d.ellipse((x - 12, j - 12, x + 12, j + 12), fill=(196, 198, 190))
                    d.line((x, j, x + 7, j - 9), fill=(20, 20, 20), width=4)
                elif q == 1:
                    d.rounded_rectangle((x - 14, j - 12, x + 14, j + 12), 3, fill=[(180, 60, 42), (206, 156, 46), (86, 90, 90), (86, 90, 90)][int(g.integers(0, 4))])
                elif q == 2:
                    d.ellipse((x - 9, j - 9, x + 9, j + 9), fill=(110, 112, 110))
                    d.rounded_rectangle((x - 4, j - 18, x + 4, j + 4), 3, fill=(226, 226, 218))
                else:
                    d.rectangle((x - 17, j - 9, x + 17, j + 9), fill=(212, 208, 186))
                    d.line((x - 12, j, x + 10, j), fill=(40, 40, 40), width=3)
        y += h
    P, l, e = c.P, 0.15, 0.68
    o = np.array([P[..., 0].min(), 0, P[..., 2].max()])
    rgb, br = M.coller(c, np.zeros(P.shape), np.full(c.x.shape, 0.35), im, o, (1, 0, 0), (0, 0, -1), P[..., 0].max() - P[..., 0].min(), P[..., 2].max() - P[..., 2].min())
    return rgb * (0.6 + 0.4 * c.creux)[..., None], br


def lentille(c):
    return np.broadcast_to(M.coul("#6fae8a"), c.P.shape), np.full(c.x.shape, 0.28)


def pale_m(c):
    """Pale : gris sombre mat, bord d'attaque en acier usé, bout jaune."""
    C, (r0, r1) = np.asarray(c.p["C"]), c.p["r"]
    r = np.linalg.norm((c.P - C), axis=-1)
    n = bruit(c.P, 3, 37, 4)
    rgb = M.coul("#33353a") * (0.82 + 0.35 * n)[..., None]
    k = marche(r1 - 0.42, r1 - 0.415, r) * (r < r1 - 0.14)
    rgb = M.mel(rgb, M.coul("#a88b2e") * (0.85 + 0.25 * n)[..., None], k)
    b = np.clip(1.1 - c.t / 0.05, 0, 1) if c.n.dur[2] else 0 * r
    rgb = M.mel(rgb, M.coul("#77797a"), np.clip(b, 0, 1) * 0.7)
    return rgb * (0.75 + 0.25 * c.creux)[..., None], np.clip(0.22 + 0.3 * b, 0, 1)


def flou(c, r_bout=0.42, n=PALES, force=1.0):
    """Disque des pales à pleine vitesse : voile gris, stries d'arc, anneau jaune du bout, trou au moyeu."""
    ce, e1, e2, R = c.p["disque"]
    q = c.P - ce
    r = np.linalg.norm(q, axis=-1)
    th = np.arctan2(q @ e2, q @ e1)
    s = 0.0
    for i in range(n):
        d = (th - math.tau * i / n) % math.tau
        s = s + np.exp(-d / 0.5) * marche(0, 0.12, d) + np.exp(-(math.tau - d) / 0.05)
    s = s / s.max()
    al = (0.10 + 0.30 * s) * marche(0.35, 1.1, r) * marche(R, R - 0.05, r) * (0.86 + 0.14 * np.sin(r * 21) ** 2)
    rgb = np.broadcast_to(M.coul("#4b4c49"), c.P.shape)
    k = marche(R - r_bout, R - r_bout + 0.04, r) * marche(R - 0.10, R - 0.13, r)
    return M.mel(rgb, M.coul("#a98e3a"), k * 0.8), al * force


MATIERES = {
    "etiquette": etiquette, "montant": montant, "paroi": paroi, "plancher": plancher, "cloison": cloison, "gilet": gilet, "manche_tenue": manche_tenue, "gant": gant, "peau": peau, "carte": carte, "visiere": visiere, "carter": carter, "ecouteur": ecouteur, "masque": masque, "tuyau": tuyau,
    "siege": siege, "blindage": blindage, "noir": noir, "planche": planche, "console": console, "lentille": lentille, "bouton": M.sombre("#c23020", 0.4), "coque": coque, "capot": capot, "peint": peint, "nacelle": nacelle, "aile": aile, "derive": derive, "stab": stab, "panier": panier, "alveoles": alveoles,
    "tube_missile": tube_missile, "bout_missile": bout_missile, "arme": arme, "canon": canon, "bouche": bouche, "optique": optique, "filtre": filtre, "entree": entree,
    "tuyere": tuyere, "tuyere_dedans": M.sombre("#1c1712"), "tuyere_fond": M.sombre("#090706"), "verriere": verriere,
    "ecrans": ecrans, "casque": casque, "metal_fonce": M.metal("#34363a", 0.42, 0.18, tache=0.4),
    "metal_clair": M.metal("#85877f", 0.55, 0.14, tache=0.5), "sombre": M.sombre(), "leurres": M.metal("#3b3d38", 0.3, 0.2), "pneu": M.pneu,
    "jante": M.metal("#6d6f66", 0.35, 0.2, tache=0.5), "pale": pale_m, "pale_queue": pale_m, "flou": flou, "flou_queue": lambda c: flou(c, 0.24, 3, 1.1),
    "rouge": M.lumiere("#ff3a22"), "vert": M.lumiere("#35ff6a"), "blanc": M.lumiere("#fff2d8"),
}


def main():
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else ASSETS
    (sortie / "geo").mkdir(parents=True, exist_ok=True)
    (sortie / "textures/entity").mkdir(parents=True, exist_ok=True)
    m = modele()
    a = Atlas(m, LARGEUR, 3, hauteur=HAUTEUR)
    img = a.cuire(MATIERES, rayons=20 if "--vite" in sys.argv else 72)
    Image.fromarray(img, "RGBA").save(sortie / "textures/entity/helicopter.png", optimize=True)
    for loin, nom in ((False, "helicopter"), (True, "helicopter_loin")):
        t = geo(m, LARGEUR, HAUTEUR, "Hélicoptère de combat (écrit par modules/monde/outils/aeronefs/helicoptere.py : ne pas retoucher à la main)", loin)
        (sortie / "geo" / (nom + ".geo")).write_text(t, encoding="utf-8", newline="\r\n")
        d = nombre(m, loin)
        print(nom, sum(d.values()), "faces", d)
    d = debris(m)
    (sortie / "geo/helicopter_debris.geo").write_text(geo(d, LARGEUR, HAUTEUR, "Morceaux de l'hélicoptère (écrit par modules/monde/outils/aeronefs/helicoptere.py : ne pas retoucher à la main)"),
                                                      encoding="utf-8", newline="\r\n")
    print("helicopter_debris", nombre(d))
    print(f"densité {a.densite:.0f} points par bloc")


if __name__ == "__main__":
    main()
