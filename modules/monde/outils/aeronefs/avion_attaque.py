#!/usr/bin/env python3
"""Avion d'attaque des frappes : deux réacteurs sur le dos, ailes droites, canon rotatif dans le nez.   python avion_attaque.py [dossier]

Cotes tenues par le serveur (strike/AircraftData.java, vérifiées par controle.py) : huit points d'emport sous les ailes, bouche du canon. Repère :
x à droite, y en haut, z vers l'arrière, origine au milieu de l'avion.
Parties lues par le rendu : body et ses gouvernes (aileron_r, aileron_l, elevator, rudder_r, rudder_l, fan_r, fan_l), gun (canons), glass, et les
lumières emit_nav_l, emit_nav_r, emit_strobe, emit_beacon, emit_form, emit_exhaust.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilote                                                                    # noqa: E402
import helicoptere as H                                                          # noqa: E402
import matieres as M                                                             # noqa: E402
from cellule import arriere, avant, cuve, etiquettes, jumelle, ouverture         # noqa: E402
from cuire import Atlas, bruit, marche                                           # noqa: E402
from ecrire import budget, geo, nombre                                                   # noqa: E402
from maille import Modele, nrm, rot                                              # noqa: E402

LARGEUR, HAUTEUR = 2048, 1024
COQUE = [(-9.12, -0.285, -0.315, 0.012, -0.30, 2.0, 2.0), (-9.02, -0.13, -0.47, 0.16, -0.30, 2.0, 2.0), (-8.60, 0.10, -0.72, 0.38, -0.30, 2.1, 2.2),
         (-7.80, 0.35, -0.92, 0.58, -0.28, 2.2, 2.5), (-6.70, 0.55, -1.04, 0.74, -0.24, 2.3, 2.8), (-5.40, 0.72, -1.10, 0.84, -0.20, 2.4, 3.0),
         (-4.00, 0.86, -1.12, 0.88, -0.16, 2.6, 3.2), (-2.00, 0.92, -1.10, 0.88, -0.12, 2.8, 3.4), (1.00, 0.92, -1.04, 0.86, -0.10, 2.8, 3.2),
         (3.40, 0.86, -0.84, 0.76, 0.00, 2.6, 2.8), (5.60, 0.74, -0.46, 0.56, 0.16, 2.3, 2.4), (7.40, 0.62, -0.06, 0.34, 0.30, 2.1, 2.1), (8.24, 0.52, 0.20, 0.16, 0.36, 2.0, 2.0)]
VERRIERE = [(-6.78, 0.58, 0.30, 0.08, 0.46, 2.0, 2.0), (-6.58, 0.88, 0.30, 0.27, 0.50, 2.1, 2.0), (-6.12, 1.22, 0.30, 0.43, 0.56, 2.3, 2.0), (-5.30, 1.48, 0.30, 0.51, 0.64, 2.3, 2.0),
            (-4.50, 1.43, 0.30, 0.51, 0.70, 2.2, 2.0), (-3.92, 1.20, 0.30, 0.43, 0.76, 2.1, 2.0), (-3.50, 0.96, 0.30, 0.26, 0.82, 2.0, 2.0)]
MONTANTS = ((-6.05, 0.085), (-4.02, 0.10))
Z_POSTE = (-6.66, -3.86)
CANON = (-0.125, -0.46875, -9.4375)
EMPORTS = [(1.875, -1.0625), (3.375, -1.0625), (86.7622 / 16, -14.3622 / 16), (110.5833 / 16, -11.4374 / 16)]
REACTEUR = (1.625, 1.3125)
seuil = ouverture(COQUE, [VERRIERE], *Z_POSTE)


def y_aile(x):
    return -0.58 if x < 3.42 else -0.58 + (x - 3.42) * 0.42 / 5.2


def modele():
    m = Modele()
    m.partie("body")
    for n, p in (("aileron_r", (7.25, y_aile(7.25), 0.50)), ("aileron_l", (-7.25, y_aile(7.25), 0.50)), ("elevator", (0, 0.56, 7.32)), ("rudder_r", (2.74, 1.4, 7.36)), ("rudder_l", (-2.74, 1.4, 7.36)),
                 ("fan_r", (REACTEUR[0], REACTEUR[1], 2.45)), ("fan_l", (-REACTEUR[0], REACTEUR[1], 2.45))):
        m.partie("body/" + n, p)
    m.partie("gun", CANON[:2] + (-8.7,))
    m.partie("glass", passe="glass")
    for p in ("emit_nav_l", "emit_nav_r", "emit_strobe", "emit_beacon", "emit_form", "emit_exhaust"):
        m.partie(p, passe="emissive")
    k = dict(miroir=True, tol=0.012, tol_loin=0.07, tole=1)
    # ---------------------------------------------------------------- fuselage, ouvert sous la verrière
    m.fuseau("body", COQUE, "coque", z1=-3.4, nz=90, na=60, a1=seuil, densite=1.35, **{**k, "tol": 0.009})
    m.fuseau("body", COQUE, "coque", z0=-3.4, nz=120, na=60, a1=seuil, **k)
    m.fuseau("body", COQUE, "coque", z1=Z_POSTE[0], nz=40, na=24, a0=seuil, densite=1.35, **k)
    m.fuseau("body", COQUE, "coque", z0=Z_POSTE[1], nz=110, na=24, a0=seuil, **k)
    etiquettes(m, COQUE, ETIQUETTES)
    # ---------------------------------------------------------------- verrière et poste
    m.fuseau("glass", VERRIERE, "verriere", a0=-8, nz=70, na=40, miroir=True, tol=0.009, tol_loin=0.05, occulte=False, creux=False, densite=0.8)
    for z, l in MONTANTS:
        m.fuseau("body", VERRIERE, "montant", a0=-9, z0=z - l / 2, z1=z + l / 2, nz=4, na=40, gonfle=0.008, miroir=True, double=True, tol=0.010, tol_loin=0.05, occulte=False, dur=(1, 1, 0, 0),
                 densite=0.8, groupe="montant")
    cuve(m, COQUE, seuil, *Z_POSTE, sol=lambda z: 0.02)
    m.boite("body", (0, 0.02, sum(Z_POSTE) / 2), (0.62, 0.01, (Z_POSTE[1] - Z_POSTE[0]) / 2), "plancher", faces="Y", densite=0.6, loin=True)
    m.boite("body", (0, 0.52, Z_POSTE[1] - 0.02), (0.30, 0.42, 0.02), "cloison", faces="z", densite=1.0, loin=True)
    m.boite("body", (0, 0.24, Z_POSTE[0] + 0.02), (0.30, 0.26, 0.01), "cloison", faces="Z", densite=0.6, loin=False)
    pilote.pilote(m, -5.12, 1.06)
    R = rot("x", 14)
    yp, zp = PLANCHE
    m.boite("body", (0, yp, zp), (0.30, 0.172, 0.02), "planche", R=R, faces="Z", densite=5.0, loin=False)
    m.boite("body", (0, yp - 0.02, zp - 0.05), (0.32, 0.20, 0.05), "noir", R=R, faces="XxYyz", loin=False)
    m.boite("body", (0, yp + 0.185, zp + 0.02), (0.33, 0.014, 0.11), "noir", R=rot("x", 8), loin=False, faces="XxYyzZ")
    m.boite("body", (0, yp + 0.25, zp - 0.02), (0.075, 0.06, 0.09), "noir", faces="XxYzZ", loin=False, pointe=(0.8, 1.0))
    m.boite("glass", (0, yp + 0.37, zp - 0.03), (0.085, 0.075, 0.003), "lentille", R=rot("x", 32), faces="Z", loin=False, occulte=False, creux=False, double=True)
    for c in (1, -1):
        m.boite("body", (0.41 * c, 0.52, -5.32), (0.085, 0.10, 0.46), "console", faces="Y", cote=c, av=0, densite=3.0, loin=False)
        m.boite("body", (0.41 * c, 0.52, -5.32), (0.085, 0.10, 0.46), "noir", faces="xXzZ", loin=False)
    m.tube("body", [(0.05, 0.10, -5.52), (0.05, 0.40, -5.48), (0.05, 0.50, -5.465)], 0.014, "noir", na=4, tol=0.012, loin=False)
    m.boite("body", (0.05, 0.555, -5.462), (0.020, 0.055, 0.024), "noir", R=rot("x", 12), faces="XxYzZ", loin=False)
    m.boite("body", (0.05, 0.604, -5.472), (0.008, 0.006, 0.008), "bouton", faces="XxYzZ", loin=False)
    # ---------------------------------------------------------------- canon : sept tubes, carénage sous le nez
    cx, cy = CANON[:2]
    m.revolution("body", [(-9.02, 0.150), (-8.90, 0.185), (-8.40, 0.215), (-7.60, 0.19), (-6.90, 0.05)], "carter_canon", centre=(cx, cy, 0), na=12, fin=22, tol=0.012, tol_loin=0.06)
    for i in range(7):
        a = math.tau * i / 7
        c = np.array([cx + 0.082 * math.cos(a), cy + 0.082 * math.sin(a), -8.75])
        m.revolution("gun", [(0.0, 0.029), (c[2] - CANON[2], 0.029)], "tube_canon", centre=c, axe=(0, 0, -1), na=4, tol=0.010, tol_loin=0.06, loin=i % 2 == 0, image="tube_canon", groupe="canon")
        m.disque("gun", (c[0], c[1], CANON[2]), (0, 0, -1), 0.029, "bouche_canon", na=4, tol=0.02, loin=False, image="bouche_canon", groupe="canon")
    for z in (-9.36, -9.12):
        m.revolution("gun", [(0.0, 0.122), (0.05, 0.122)], "tube_canon", centre=(cx, cy, z), axe=(0, 0, 1), na=9, tol=0.008, tol_loin=0.05, image="bague_canon", groupe="canon")
        m.disque("gun", (cx, cy, z), (0, 0, -1), 0.122, "tube_canon", na=9, tol=0.01, loin=False, image="face_canon", groupe="canon")
    # ---------------------------------------------------------------- ailes
    ka = dict(miroir=True, tol=0.011, tol_loin=0.06, tole=1)
    m.aile("body", ((0.55, -0.58, -1.62), (0.55, -0.58, 1.50)), ((3.42, -0.58, -1.62), (3.42, -0.58, 1.50)), "aile", ep=(0.50, 0.48), ne=16, bombe=0.05, chapeau=False, **ka)
    a6 = lambda z0, z1, x: (x, y_aile(x), z0 + (x - 3.42) / 5.2 * (z1 - z0))
    m.aile("body", ((3.42, -0.58, -1.62), (3.42, -0.58, 1.50)), (a6(-1.62, -1.10, 6.05), a6(1.50, 0.92, 6.05)), "aile", ep=(0.48, 0.365), ne=16, bombe=0.05, chapeau=True, **ka)
    F = 0.735                                           # au-delà : l'aileron
    p0, p1 = (a6(-1.62, -1.10, 6.05), a6(1.50, 0.92, 6.05)), (a6(-1.62, -1.10, 8.62), a6(1.50, 0.92, 8.62))
    coupe = lambda p, f: np.asarray(p[0]) + (np.asarray(p[1]) - np.asarray(p[0])) * f
    m.aile("body", (p0[0], coupe(p0, F)), (p1[0], coupe(p1, F)), "aile", ep=(0.365, 0.24), ne=16, bombe=0.03, forme=avant(F), chapeau=False, **ka)
    m.aile("body", (p1[0] - np.array([0.012, 0, 0]), p1[1] - np.array([0.012, 0, 0])), ((8.91, -0.1366, -0.86), (8.91, -0.1366, 0.78)), "aile", ep=(0.24, 0.07), ne=8, bombe=0.03, **ka)
    r = float(arriere(F)(np.linspace(0, 1, 40)).max() / avant(F)(np.linspace(0.001, 1, 80)).max())
    for n in m.aile("body/aileron_r", (coupe(p0, F - 0.028), p0[1]), (coupe(p1, F - 0.028) + [0.012, 0, 0], np.array(p1[1]) + [0.012, 0, 0]), "gouverne", ep=(0.365 * r, 0.24 * r), ne=14, nc=30, forme=arriere(F), **{**ka, "miroir": False}):
        jumelle(m, n, "body/aileron_l")
    # carénages du train, roue à demi rentrée
    m.revolution("body", [(-2.40, 0.02), (-2.20, 0.20), (-1.60, 0.35), (0.0, 0.37), (0.90, 0.26), (1.55, 0.03)], "peint", centre=(2.62, -0.84, 0), na=14, fin=26, **k)
    H.roue(m, (2.62, -1.06, -0.62), 0.36, 0.12, True)
    # mâts d'emport : la face du bas est exactement au point d'accrochage
    for i, (x, y) in enumerate(EMPORTS):
        ht = y_aile(x) - 0.06
        P0, P1 = (x, ht, -1.02), (x, ht, 0.78)
        m.aile("body", (P0, P1), ((x, y + 0.03, -0.92), (x, y + 0.03, 0.62)), "dessous", ep=(0.105, 0.105), ne=6, chapeau=False, loin=i % 2 == 0, **{**k, "tol": 0.02})
        m.boite("body", (x, y + 0.035, -0.17), (0.050, 0.035, 0.66), "metal_fonce", miroir=True, faces="XxyzZ", loin=False)
        for z in (-0.44, 0.10):                         # crochets
            m.boite("body", (x, y + 0.006, z), (0.030, 0.022, 0.035), "metal_clair", miroir=True, faces="XxyzZ", loin=False, densite=0.6)
    for x, z in ((4.35, 1.36), (5.50, 1.24)):           # carénages des volets
        m.boite("body", (x, y_aile(x) - 0.14, z - 0.34), (0.045, 0.06, 0.42), "dessous", miroir=True, faces="XxyzZ", loin=False, pointe=(1.0, 0.4))
    # ---------------------------------------------------------------- réacteurs
    rx, ry = REACTEUR
    m.revolution("body", [(1.98, 0.655), (1.99, 0.70), (2.10, 0.755), (2.90, 0.82), (3.90, 0.79), (4.90, 0.64), (5.36, 0.535)], "nacelle", centre=(rx, ry, 0), na=18, fin=34, **k)
    n = m.revolution("body", [(1.98, 0.655), (2.02, 0.615), (2.44, 0.60)], "manche_air", centre=(rx, ry, 0), na=16, fin=8, miroir=True, tol=0.012, tol_loin=0.08)[0]
    n.G, n.N = n.G[:, ::-1], -n.N[:, ::-1]
    f = m.disque("body/fan_r", (rx, ry, 2.45), (0, 0, -1), 0.605, "soufflante", na=14, tol=0.012, tol_loin=0.06, groupe="soufflante", densite=0.9)
    jumelle(m, f, "body/fan_l")
    for q in m.revolution("body/fan_r", [(2.17, 0.001), (2.20, 0.06), (2.30, 0.13), (2.45, 0.17)], "cone", centre=(rx, ry, 0), na=9, fin=10, tol=0.010, loin=False, groupe="soufflante"):
        jumelle(m, q, "body/fan_l")
    m.revolution("body", [(5.30, 0.44), (5.60, 0.42), (5.78, 0.385)], "tuyere", centre=(rx, ry, 0), na=14, fin=8, miroir=True, tol=0.012, tol_loin=0.06)
    m.disque("body", (rx, ry, 5.35), (0, 0, 1), 0.54, "tuyere_fond", r0=0.40, na=14, miroir=True, tol=0.02, loin=False)
    n = m.revolution("body", [(5.78, 0.385), (5.45, 0.36)], "tuyere_dedans", centre=(rx, ry, 0), na=14, miroir=True, tol=0.02, loin=False)[0]
    n.G, n.N = n.G[:, ::-1], -n.N[:, ::-1]
    m.disque("body", (rx, ry, 5.47), (0, 0, 1), 0.37, "tuyere_fond", na=12, miroir=True, tol=0.02)
    m.aile("body", ((0.62, 0.86, 2.30), (0.62, 0.86, 4.90)), ((1.12, 1.06, 2.45), (1.12, 1.06, 4.75)), "peint", ep=(0.34, 0.30), ne=8, chapeau=False, **k)
    # ---------------------------------------------------------------- empennage : profondeur, deux dérives, gouvernes
    h0, h1 = ((0.10, 0.56, 6.28), (0.10, 0.56, 7.94)), ((2.74, 0.56, 6.40), (2.74, 0.56, 7.88))
    G = 0.63
    m.aile("body", (h0[0], coupe(h0, G)), (h1[0], coupe(h1, G)), "empennage", ep=(0.24, 0.20), ne=12, forme=avant(G), chapeau=False, **ka)
    r = float(arriere(G)(np.linspace(0, 1, 40)).max() / avant(G)(np.linspace(0.001, 1, 80)).max())
    m.aile("body/elevator", (coupe(h0, G - 0.035), h0[1]), (coupe(h1, G - 0.035) - [0.03, 0, 0], np.array(h1[1]) - [0.03, 0, 0]), "gouverne", ep=(0.24 * r, 0.20 * r), ne=12, nc=30, forme=arriere(G), **ka)
    v0, v1, v2 = ((2.74, 0.56, 6.12), (2.74, 0.56, 8.00)), ((2.76, 2.91, 6.92), (2.76, 2.91, 7.86)), ((2.74, -0.22, 6.52), (2.74, -0.22, 7.92))
    E = 0.68
    r = float(arriere(E)(np.linspace(0, 1, 40)).max() / avant(E)(np.linspace(0.001, 1, 80)).max())
    m.aile("body", (v0[0], coupe(v0, E)), (v1[0], coupe(v1, E)), "derive", ep=(0.22, 0.12), ne=16, forme=avant(E), **ka)
    m.aile("body", (v0[0], v0[1]), (v2[0], v2[1]), "derive", ep=(0.22, 0.12), ne=8, **ka)
    for n in m.aile("body/rudder_r", (coupe(v0, E - 0.035) + [0, -0.004, 0], np.array(v0[1]) + [0, -0.004, 0]), (coupe(v1, E - 0.035), v1[1]), "gouverne", ep=(0.22 * r, 0.12 * r), ne=14, nc=30, forme=arriere(E), **{**ka, "miroir": False}):
        jumelle(m, n, "body/rudder_l")
    # ---------------------------------------------------------------- petites choses : antennes, sonde, échelle, trappe de ravitaillement
    m.aile("body", ((0, 0.90, -1.2), (0, 0.90, -0.80)), ((0, 1.24, -0.98), (0, 1.24, -0.80)), "metal_fonce", ep=(0.03, 0.02), ne=5, tol=0.012, loin=False)
    m.aile("body", ((0, -1.08, 0.9), (0, -1.08, 1.30)), ((0, -1.40, 1.10), (0, -1.40, 1.30)), "metal_fonce", ep=(0.03, 0.02), ne=5, tol=0.012, loin=False)
    m.aile("body", ((0, 0.90, 1.6), (0, 0.90, 2.0)), ((0, 1.16, 1.78), (0, 1.16, 1.95)), "blanc_mat", ep=(0.03, 0.02), ne=5, tol=0.012, loin=False)
    m.tube("body", [(8.42, -0.20, -1.06), (8.42, -0.20, -1.72)], 0.014, "metal_clair", na=3, tol=0.02, lisse=False, loin=False)
    m.revolution("body", [(-0.10, 0.001), (-0.06, 0.05), (0.06, 0.05), (0.10, 0.001)], "optique", centre=(0.92, -0.72, -7.02), na=6, fin=8, tol=0.01, loin=False, boule=np.array([0.92, -0.72, -7.0]))
    for x in (0.55, 0.75):
        m.boite("body", (x, -0.94 if x < 0.7 else -0.80, 3.0), (0.07, 0.03, 0.22), "leurres", miroir=True, faces="XxyzZ", loin=False)
    # ---------------------------------------------------------------- lumières et points
    k = dict(occulte=False, creux=False, densite=0.5)
    for s, n, c in ((-1, "l", "rouge"), (1, "r", "vert")):
        m.boite("emit_nav_" + n, (8.90 * s, -0.12, -0.55), (0.03, 0.035, 0.09), c, faces="XxYzyZ", image=c, **k)
        m.boite("emit_strobe", (8.90 * s, -0.12, 0.42), (0.03, 0.035, 0.06), "blanc", faces="XxYzyZ", image="blanc", **k)
        m.boite("emit_form", (0.885 * s, 0.12, -2.6), (0.006, 0.030, 0.42), "bande", faces="Xx", image="bande", **k)
        m.boite("emit_form", (2.86 * s, 1.7, 6.95), (0.006, 0.22, 0.030), "bande", faces="Xx", image="bande", **k)
        m.disque("emit_exhaust", (rx * s, ry, 5.50), (0, 0, 1), 0.35, "braise", na=12, tol=0.02, image="braise", **k)
    m.boite("emit_beacon", (0, 0.96, 0.3), (0.05, 0.04, 0.06), "rouge", faces="XxYzZ", image="rouge", **k)
    m.boite("emit_beacon", (0, -1.10, -1.1), (0.05, 0.04, 0.06), "rouge", faces="XxyzZ", image="rouge", **k)
    m.point("gun_muzzle", CANON)
    for i, (x, y) in enumerate(EMPORTS):
        m.point(f"hp_r{i}", (x, y, -0.1875))
        m.point(f"hp_l{i}", (-x, y, -0.1875))
    for n, p in (("exhaust_r", (rx, ry, 5.75)), ("exhaust_l", (-rx, ry, 5.75)), ("fintop_r", (2.75, 2.9375, 7.375)), ("fintop_l", (-2.75, 2.9375, 7.375)), ("cockpit", (0, 1.25, -5.125))):
        m.point(n, p)
    return m


PLANCHE = (0.71, -5.92)                              # y, z du tableau de bord
ETIQUETTES = {
    "numero": (2.30, 0.26, 0.62, 0.36, "31", dict(taille=150, couleur=(206, 204, 184, 255)), 0.8),
    "nez": (-6.30, -0.26, 0.46, 0.27, "31", dict(taille=150, couleur=(196, 194, 176, 255)), 1.0),
    "siege": (-4.55, 0.30, 0.46, 0.13, "DANGER\nSIÈGE ÉJECTABLE", dict(taille=40, couleur=(206, 70, 48, 255), triangle=True), 0.5),
    "secours": (-5.75, 0.16, 0.42, 0.12, "SECOURS\nTIRER ICI", dict(taille=40, couleur=(226, 190, 60, 255), fleche="gauche", cadre=True), 0.6),
    "munitions": (-3.10, -0.36, 0.50, 0.11, "MUNITIONS 30 MM\nMISE À LA TERRE", dict(taille=34), 0.6),
    "carburant": (0.40, 0.42, 0.40, 0.11, "CARBURANT\n4 100 LITRES", dict(taille=36), 0.6),
    "reacteur": (3.60, 0.52, 0.52, 0.12, "DANGER\nSOUFFLE RÉACTEUR", dict(taille=38, couleur=(206, 70, 48, 255), triangle=True), 0.5),
}
CADRES_Z = (-8.55, -7.72, -6.86, -5.90, -4.92, -3.92, -2.96, -2.00, -1.02, -0.04, 0.94, 1.92, 2.90, 3.88, 4.86, 5.84, 6.80, 7.60)
LISSES = [((-8.55, -0.30), (-2.0, -0.20)), ((-6.86, 0.30), (3.0, 0.44)), ((-7.7, -0.74), (3.0, -0.72)), ((3.0, 0.10), (8.0, 0.34))]
TRAPPES = ((-7.60, -0.66, -6.98, -0.16), (-3.80, -0.66, -3.08, -0.10), (-2.86, -0.66, -2.10, -0.12), (-0.90, 0.02, -0.16, 0.38), (4.00, 0.12, 4.74, 0.44), (5.96, 0.16, 6.60, 0.42), (-5.80, -0.62, -5.02, -0.10))
VERT, OLIVE, BRUN, BLEU = M.coul("#3d4a26"), M.coul("#6f6b36"), M.coul("#5b4a30"), M.coul("#93a5ab")


def camouflage(c):
    """Dessus en trois tons à grandes taches, ventre bleu-gris clair : c'est lui qu'on voit d'en bas."""
    P = c.P * [0.75, 1.0, 0.6]
    n, q = bruit(P + 11, 0.50, 241, 3, 0.45), bruit(P + 50, 0.46, 257, 3, 0.45)
    f = 0.007
    rgb = M.mel(np.broadcast_to(VERT, c.P.shape), OLIVE, marche(0.505 - f, 0.505 + f, n))
    rgb = M.mel(rgb, BRUN, marche(0.600 - f, 0.600 + f, q))
    # limite du ventre : ondulée, à mi-flanc ; sous les ailes, tout est clair
    y = c.y + 0.22 * (bruit(c.P, 0.9, 263, 2) - 0.5) + 0.02 * c.z
    plate = c.n.mat in ("aile", "gouverne", "empennage")          # ailes : tout le dessous est clair
    bas = np.where((np.abs(c.x) < 0.95) & (not plate), marche(-0.40, -0.44, y), marche(-0.02, -0.10, c.N[..., 1]))
    return M.mel(rgb, BLEU, bas)


def suies(c, rgb):
    """Traînées noires : canon le long du flanc gauche du nez, réacteurs sur l'empennage, fuites sous le ventre."""
    n = bruit(c.P, 2.4, 271, 4, etire=(1, 2.4, 0.45))
    k = marche(-9.2, -8.6, c.z) * np.exp(-np.clip(c.z + 8.7, 0, 99) / 1.5) * np.exp(-((c.y + 0.42) / 0.26) ** 2) * (np.abs(c.x) < 0.9)
    j = marche(5.6, 6.2, c.z) * np.exp(-((np.abs(c.x) - 1.62) / 0.75) ** 2) * (c.N[..., 1] > 0.2) * (c.y > 0.3)
    v = (c.N[..., 1] < -0.4) * np.exp(-(np.abs(c.x) / 0.30) ** 2) * marche(-2.5, 0.5, c.z) * marche(0.42, 0.72, n)
    return M.mel(rgb, M.SUIE, np.clip(k * (0.5 + 0.8 * n) * 0.8 + j * n * 0.55 + v * 0.45, 0, 0.85))


def finir(c, rgb, h, d, vis, plan, usure=0.8):
    n = bruit(c.P, 11, 421, 4, 0.62)
    e = np.exp(-(np.abs(d) / 0.022) ** 2) + 0.9 * np.clip(1.1 - c.bord / 0.022, 0, 1)
    zone = marche(0.45, 0.62, bruit(c.P, 0.8, 423, 2))
    k = n * 0.72 + 0.26 * np.clip(e, 0, 1.3) * (0.35 + 0.65 * zone) * usure
    u = marche(0.62, 0.70, k)
    rgb = M.mel(rgb, M.APPRET * 1.05, marche(0.57, 0.62, k) * 0.7)
    rgb = M.mel(rgb, M.ALU * M.grain(c, "Metal021", 0.7, 0.5)[..., None], u * 0.85)
    rgb = M.relief(c, rgb, h - 0.0005 * u, 1.9)
    if vis:
        rgb = M.coulures(c, rgb, vis, 0.24, 0.008, 0.5, plan="xy" if plan[0] == "x" else "zy")
    rgb = suies(c, rgb)
    rgb = M.ombre(c, rgb)
    return rgb, np.clip(0.24 * (0.7 + 0.5 * bruit(c.P, 3, 91, 3)) + 0.4 * u, 0, 1)


def tolee(c, segs, plan, trappes=(), boulons=(), h=0.0, d2=None, base=None):
    rgb = H.patine(c, camouflage(c) if base is None else base)
    h1, d, vis = H.tolerie(c, segs, plan, trappes, boulons)
    if d2 is not None:
        e = max(0.0045, c.point * 0.62)
        h1, d = h1 - 0.0026 * np.exp(-(d2 / e) ** 2), np.minimum(d, d2)
    return finir(c, rgb, h1 + h, d, vis, plan)


def coque(c):
    rgb = H.panneaux(c, H.patine(c, camouflage(c)), CADRES_Z, (-0.72, -0.25, 0.36))
    cote = np.abs(c.N[..., 1]) < 0.80
    h1, d1, vis = H.tolerie(c, [((z, -1.4), (z, 1.4)) for z in CADRES_Z] + LISSES, "zy", TRAPPES)
    h2, d2, _ = H.tolerie(c, [((z, 0), (z, 1.0)) for z in CADRES_Z] + [((-8.5, 0.26), (3.0, 0.40)), ((3.0, 0.4), (8.0, 0.10))], "zx", ((-7.6, -0.2, -6.95, 0.2), (0.96, -0.2, 1.8, 0.24)))
    h, d = np.where(cote, h1, h2), np.where(cote, d1, d2)
    # bande noire anti-reflet devant le pare-brise
    noir_ = marche(0.012, -0.012, np.abs(c.x) - 0.26 + 0.02 * (c.z + 6.7)) * (c.z < -6.55) * (c.z > -8.7) * (c.N[..., 1] > 0.35)
    rgb = M.mel(rgb, M.coul("#22241f") * (0.85 + 0.3 * bruit(c.P, 20, 281, 3))[..., None], noir_ * 0.95)
    # poignées, échelle rentrée, prises d'air de refroidissement
    for z, y, dz, dy in ((-7.29, -0.24, 0.05, 0.018), (-3.44, -0.18, 0.06, 0.02), (-2.48, -0.20, 0.06, 0.02), (-0.53, 0.32, 0.06, 0.02), (-5.41, -0.18, 0.06, 0.02), (4.37, 0.36, 0.05, 0.02)):
        k = np.maximum(np.abs(c.z - z) - dz, np.abs(c.y - y) - dy)
        h = h - 0.006 * marche(0.002, -0.006, k)
        rgb = M.mel(rgb, M.NOIR * 1.3, marche(0.002, -0.004, k) * 0.75)
    for z0, z1, y0, y1 in ((-1.92, -1.32, 0.10, 0.30), (1.10, 1.62, 0.06, 0.28)):
        k = np.maximum(np.maximum(z0 - c.z, c.z - z1), np.maximum(y0 - c.y, c.y - y1))
        lame = ((c.z - z0) / 0.055) % 1
        m = marche(0.004, -0.004, k)
        h = h + 0.012 * m * (lame - 0.5)
        rgb = M.mel(rgb, M.NOIR, m * marche(0.5, 0.1, lame) * 0.8)
    k = cote & (np.abs(c.z - 2.92) < 0.045)
    rgb = np.where(k[..., None], M.mel(rgb, M.coul("#a8352a"), np.full(c.x.shape, 0.75)), rgb)     # limite du plan des réacteurs
    return finir(c, rgb, h, d, [v for v in vis if v[1] < 0.2], "zy")


def etiquette(c):
    rgb, br = coque(c)
    z, y, l, h, texte, opt, force = ETIQUETTES[c.p["quoi"]]
    im = M.user_image(M.pochoir(texte, **opt), len(texte), force)
    w = min(l * 0.96, h * 0.92 * im.width / im.height)
    hh = w * im.height / im.width
    s = c.p["cote"]
    return M.coller(c, rgb, br, im, np.array([0, y - hh / 2, z + s * w / 2]), np.array([0, 0, -s]), (0, 1, 0), w, hh, 0.9)


def aile(c):
    X = np.abs(c.x)
    s = [((x, -2.0), (x, 1.8)) for x in (1.25, 2.02, 3.42, 4.28, 5.16, 6.05, 6.90, 7.76, 8.60)] + [((0.5, -0.98), (3.42, -0.98)), ((3.42, -0.98), (8.62, -0.62)), ((0.5, 0.62), (3.42, 0.62)), ((3.42, 0.62), (8.62, 0.40))]
    dessus = c.N[..., 1] > 0
    trappes = ((3.62, -0.62, 4.12, -0.10), (5.34, -0.50, 5.90, -0.06), (7.04, -0.42, 7.56, -0.02)) if dessus.mean() < 0.5 else ((4.48, -0.40, 4.98, 0.02), (1.40, -0.50, 1.90, -0.06))
    rgb, br = tolee(c, s, "xz", trappes, h=0.0)
    # volets : trait franc, bord de fuite un peu plus clair ; bord d'attaque poli par le vent
    ba = np.interp(X, [3.42, 8.62], [-1.62, -1.10])
    u = marche(0.09, 0.02, c.z - ba) * bruit(c.P, 9, 283, 4, 0.6)
    rgb = M.mel(rgb, M.ALU, marche(0.25, 0.5, u) * 0.7)
    k = dessus & (np.abs(c.z - 0.66) < 0.012) & (X < 5.95)
    rgb = np.where(k[..., None], rgb * 0.45, rgb)
    # « ne pas marcher » : limite rouge usée sur le dessus
    k = dessus & (np.abs(c.z - 0.60) < 0.010) & (X > 1.0) & (X < 5.9)
    return M.mel(rgb, M.coul("#a8352a"), k * 0.7 * marche(0.35, 0.5, bruit(c.P, 8, 285, 3))), br


def gouverne(c):
    n = max(2, round(c.lu / 0.45))
    d = np.abs((c.u * n + 0.5) % 1 - 0.5) * c.lu / n
    q = ((c.t / 0.05) % 1 - 0.5) * 0.05
    h = 0.0022 * M.bosse(np.hypot(q, d - 0.024), max(0.0070, c.point * 0.72))
    return tolee(c, [((99, 99), (100, 100))], "zy", d2=d, h=h)


def derive(c):
    d2 = np.abs(c.z - (6.12 + (c.y - 0.56) * 0.34 + 0.62))
    rgb, br = tolee(c, [((6.0, y), (9.0, y)) for y in (0.10, 1.02, 1.52, 2.02, 2.52)], "zy", ((6.76, 1.10, 7.05, 1.44),), d2=d2)
    # bout de dérive : bande de l'escadrille
    k = marche(2.60, 2.62, c.y) * marche(2.82, 2.80, c.y)
    return M.mel(rgb, M.coul("#c79a34") * (0.8 + 0.3 * bruit(c.P, 6, 287, 3))[..., None], k * marche(0.68, 0.58, bruit(c.P, 10, 289, 4, 0.6)) * 0.9), br


def empennage(c):
    return tolee(c, [((x, 6), (x, 8)) for x in (0.62, 1.18, 1.74, 2.30)] + [((0, 6.62), (2.8, 6.72))], "xz")


def peint(c):
    return tolee(c, [((99, 99), (100, 100))], "zy")


def dessous(c):
    return tolee(c, [((99, 99), (100, 100))], "zy", base=np.broadcast_to(BLEU, c.P.shape))


def nacelle(c):
    d = np.minimum.reduce([np.abs(c.z - z) for z in (2.16, 2.78, 3.52, 4.22, 4.88)])
    an = np.arctan2(c.y - REACTEUR[1], c.x - REACTEUR[0])
    l = an * 0.78 + 9
    q = ((l / 0.05) % 1 - 0.5) * 0.05
    h = 0.0024 * M.bosse(np.hypot(q, d - 0.026), max(0.0070, c.point * 0.72))
    # capots : fermetures, écope, joint du bas
    b = np.abs(((an / math.tau * 6) % 1) - 0.5) * math.tau / 6 * 0.78
    f = 0 * d
    for z in (2.95, 3.30, 3.75, 4.05):
        k = np.maximum(np.abs(c.z - z) - 0.05, b - 0.016)
        f = np.maximum(f, marche(0.003, -0.003, k))
    d2 = np.minimum(d, np.where((c.z > 2.8) & (c.z < 4.2), b, 9))
    rgb, br = tolee(c, [((99, 99), (100, 100))], "zy", d2=d2, h=h + 0.004 * f)
    rgb = M.mel(rgb, M.coul("#8c8f88"), f * 0.55)
    # lèvre d'entrée en métal nu, arrière bruni par la chaleur
    le = marche(2.13, 2.09, c.z)
    rgb = M.mel(rgb, M.ALU * M.grain(c, "Metal021", 0.6, 0.6)[..., None] * (0.6 + 0.5 * c.creux)[..., None], le)
    ch = marche(4.6, 5.3, c.z) * (0.4 + 0.8 * bruit(c.P, 4, 291, 4))
    return M.mel(rgb, M.coul("#3a2c22"), np.clip(ch * 0.75, 0, 0.85)), np.where(le > 0.5, 0.75, br)


def manche_air(c):
    rgb = M.coul("#b9bdb8") * (0.85 + 0.2 * bruit(c.P, 5, 293, 3))[..., None]
    return M.ombre(c, rgb * (0.25 + 0.75 * marche(2.44, 2.0, c.z))[..., None], 0.9, 0.7), np.full(c.x.shape, 0.4)


def soufflante(c):
    ce, e1, e2, r = c.p["disque"]
    q = c.P - ce
    a, b = q @ e1, q @ e2
    t = np.hypot(a, b) / r
    an = np.arctan2(b, a) + 0.55 * t
    k = (an / math.tau * 26) % 1
    rgb = M.coul("#8a8e90") * (0.18 + 0.95 * marche(0.95, 0.10, k) * marche(0.0, 0.12, k))[..., None]
    rgb = rgb * (0.45 + 0.6 * t)[..., None]
    rgb = M.mel(rgb, M.coul("#121314"), marche(0.93, 0.99, t))
    return rgb, 0.55 * marche(0.9, 0.2, k)


def cone(c):
    t = np.hypot(c.P[..., 0] - REACTEUR[0], c.P[..., 1] - REACTEUR[1])
    an = np.arctan2(c.P[..., 1] - REACTEUR[1], c.P[..., 0] - REACTEUR[0])
    s = marche(0.35, 0.45, np.abs(((an / math.tau + t * 5) % 1) - 0.5) * 2)
    return M.mel(np.broadcast_to(M.coul("#1a1b1c"), c.P.shape), M.coul("#d8d6c8"), 1 - s), np.full(c.x.shape, 0.4)


def tuyere(c):
    n = bruit(c.P, 5, 29, 4)
    rgb = M.coul("#5f564e") * M.grain(c, "Metal021", 0.6, 0.7)[..., None]
    rgb = M.mel(rgb, M.coul("#7a5a44"), marche(0.4, 0.7, n) * 0.6)
    rgb = M.mel(rgb, M.SUIE, marche(5.55, 5.8, c.z) * 0.7)
    d = np.abs((np.arctan2(c.y - REACTEUR[1], c.x - REACTEUR[0]) / math.tau * 16) % 1 - 0.5)
    return M.ombre(c, rgb * (0.55 + 0.45 * marche(0.03, 0.08, d))[..., None]), np.full(c.x.shape, 0.45)


def carter_canon(c):
    rgb = M.coul("#4b4d49") * M.grain(c, "Metal021", 0.7, 0.8)[..., None]
    d = np.minimum.reduce([np.abs(c.z - z) for z in (-8.80, -8.30, -7.70)])
    h = -0.003 * np.exp(-(d / 0.006) ** 2) + 0.002 * M.bosse(np.hypot(((np.arctan2(c.y + 0.469, c.x + 0.125) * 0.2 / 0.05) % 1 - 0.5) * 0.05, d - 0.03), 0.008)
    rgb = M.relief(c, rgb, h, 1.5)
    rgb = M.mel(rgb, M.SUIE, marche(-8.3, -9.0, c.z) * (0.35 + 0.6 * bruit(c.P, 6, 295, 4)))
    return M.ombre(c, rgb), np.full(c.x.shape, 0.5)


def tube_canon(c):
    rgb = M.coul("#3d3f42") * (0.75 + 0.6 * bruit(c.P, 18, 297, 3))[..., None]
    return M.ombre(c, M.mel(rgb, M.coul("#1a1512"), marche(-9.2, -9.42, c.z) * 0.8), 0.6, 0.2), np.full(c.x.shape, 0.6)


def bouche_canon(c):
    ce, e1, e2, r = c.p["disque"]
    t = np.linalg.norm(c.P - ce, axis=-1) / r
    return M.mel(np.broadcast_to(M.coul("#5a5c5e"), c.P.shape), M.coul("#050505"), marche(0.68, 0.55, t)), np.full(c.x.shape, 0.5)


def verriere(c):
    """Même verre que l'hélicoptère."""
    d = np.minimum.reduce([np.abs(c.z - z) for z, _ in MONTANTS])
    bas = c.y - np.interp(c.z, [q[0] for q in VERRIERE], [q[4] for q in VERRIERE])
    n = bruit(c.P, 7, 33, 4, 0.6)
    bio = c.y * 0.9 + c.z * 0.75 + np.abs(c.x) * 0.35
    ref = (0.30 * np.exp(-((((bio * 1.5) % 1) - 0.42) / 0.10) ** 2) + 0.18 * np.exp(-((((bio * 1.5) % 1) - 0.66) / 0.035) ** 2)) * marche(0.35, 0.75, bruit(c.P, 0.9, 35, 2))
    po = np.clip((marche(0.11, 0.0, d) * 0.5 + marche(0.16, 0.0, bas) * 0.7) * (0.35 + 1.0 * n), 0, 0.75)
    rgb = M.mel(np.broadcast_to(M.coul("#4a6f78"), c.P.shape), M.coul("#dfeaec"), np.clip(ref * 2.2, 0, 1))
    return M.mel(rgb, M.coul("#a99a78"), po), np.clip(0.15 + ref + 0.55 * po, 0, 0.9)


def planche(c):
    yp, zp = PLANCHE
    R = rot("x", 14)
    o = np.array([0, yp, zp]) + R @ np.array([-0.30, -0.172, 0.02])
    rgb, _ = M.coller(c, np.zeros(c.P.shape), np.zeros(c.x.shape), H.dessin_planche(0), o, (1, 0, 0), R @ np.array([0, 1.0, 0]), 0.60, 0.344)
    return rgb * (0.62 + 0.38 * c.creux)[..., None], np.full(c.x.shape, 0.42)


def braise(c):
    ce, e1, e2, r = c.p["disque"]
    t = np.linalg.norm(c.P - ce, axis=-1) / r
    rgb = M.mel(np.broadcast_to(M.coul("#3a1408"), c.P.shape), M.coul("#c8541c"), marche(0.95, 0.45, t))
    return rgb * (0.7 + 0.5 * bruit(c.P, 9, 299, 3))[..., None], marche(1.0, 0.85, t)


MATIERES = {**H.MATIERES, "coque": coque, "etiquette": etiquette, "aile": aile, "gouverne": gouverne, "derive": derive, "empennage": empennage, "peint": peint, "dessous": dessous, "nacelle": nacelle,
            "manche_air": manche_air, "soufflante": soufflante, "cone": cone, "tuyere": tuyere, "carter_canon": carter_canon, "tube_canon": tube_canon, "bouche_canon": bouche_canon, "verriere": verriere,
            "planche": planche, "braise": braise, "bande": M.lumiere("#8fae5a"), "blanc_mat": M.metal("#d8d6c8", 0.2)}


def main():
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else H.ASSETS
    m = modele()
    a = Atlas(m, LARGEUR, 3, hauteur=HAUTEUR)
    print(f"densité {a.densite:.0f} points par bloc", flush=True)
    img = a.cuire(MATIERES, rayons=20 if "--vite" in sys.argv else 72)
    Image.fromarray(img, "RGBA").save(sortie / "textures/entity/attack_jet.png", optimize=True)
    for loin, nom in ((False, "attack_jet"), (True, "attack_jet_loin")):
        print(f"écart x {budget(m, H.FACES[loin], loin):.2f}")
        t = geo(m, LARGEUR, HAUTEUR, "Avion d'attaque (écrit par modules/monde/outils/aeronefs/avion_attaque.py : ne pas retoucher à la main)", loin)
        (sortie / "geo" / (nom + ".geo")).write_text(t, encoding="utf-8", newline="\n")
        print(nom, sum(nombre(m, loin).values()), "faces")


if __name__ == "__main__":
    main()
