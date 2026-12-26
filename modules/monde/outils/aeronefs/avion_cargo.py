#!/usr/bin/env python3
"""Avion cargo du largage : quatre hélices, aile haute, rampe arrière qui s'ouvre sur la soute.   python avion_cargo.py [dossier]

Écrit à la moitié de sa taille (le jeu le dessine deux fois plus grand : StrikeRenderer.CARGO_SCALE), comme l'ancien : une unité = 2 blocs. Points
gardés : soute (d'où sort la caisse), quatre échappements ; les hélices et la charnière de la rampe sont à leur ancienne place.
Parties lues par le rendu : body et body/ramp, prop_0 à prop_3, blur_0 à blur_3, glass, emit_nav_l, emit_nav_r, emit_strobe, emit_beacon, emit_bay.
"""
import copy
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import avion_attaque as A                                                        # noqa: E402
import helicoptere as H                                                          # noqa: E402
import matieres as M                                                             # noqa: E402
from cellule import etiquettes                                                   # noqa: E402
from cuire import Atlas, bruit, marche                                           # noqa: E402
from ecrire import geo, nombre                                                   # noqa: E402
from maille import Modele, Nappe, rot                                            # noqa: E402

LARGEUR, HAUTEUR = 2048, 1024
COQUE = [(-7.62, -0.30, -0.36, 0.02, -0.33, 2.0, 2.0), (-7.50, -0.10, -0.56, 0.22, -0.33, 2.0, 2.0), (-7.15, 0.18, -0.80, 0.50, -0.30, 2.1, 2.2), (-6.70, 0.46, -0.96, 0.75, -0.22, 2.2, 2.4),
         (-6.08, 1.00, -1.07, 0.95, -0.10, 2.3, 2.6), (-5.40, 1.17, -1.12, 1.05, -0.02, 2.4, 2.8), (-4.00, 1.20, -1.145, 1.09, 0.0, 2.4, 2.9), (2.40, 1.20, -1.145, 1.09, 0.0, 2.4, 2.9),
         (3.70, 1.18, -0.74, 1.03, 0.12, 2.4, 2.8), (5.12, 1.09, -0.17, 0.82, 0.36, 2.2, 2.5), (6.40, 0.98, 0.32, 0.48, 0.60, 2.1, 2.2), (7.30, 0.88, 0.62, 0.18, 0.74, 2.0, 2.0),
         (7.62, 0.80, 0.72, 0.03, 0.76, 2.0, 2.0)]
RAMPE = (2.50, 5.12)
DEMI_RAMPE = 0.70
VITRES = (-6.68, -6.08, -5.58)                       # bas du pare-brise, haut du pare-brise, fin des vitres de côté
MOTEURS = (2.75, 5.375)
Y_MOTEUR, Z_HELICE = 0.905, -2.345
_C = np.array(COQUE)
_F = [PchipInterpolator(_C[:, 0], _C[:, i]) for i in range(1, 7)]


def bas_vitre(z, ang=None):
    """Angle du bas des vitres."""
    return float(np.interp(z, [VITRES[0], VITRES[1], VITRES[2]], [44, 24, 21]))


def coupe_rampe(z, ang=None):
    w, eb = float(_F[2](z)), float(_F[5](z))
    return -math.degrees(math.acos(min(1.0, DEMI_RAMPE / w) ** (eb / 2)))


def modele():
    m = Modele()
    m.partie("body")
    m.partie("body/ramp", (0, -1.0375, RAMPE[0]))
    m.partie("glass", passe="glass")
    X = (-MOTEURS[1], -MOTEURS[0], MOTEURS[0], MOTEURS[1])
    for i, x in enumerate(X):
        m.partie(f"prop_{i}", (x, Y_MOTEUR, Z_HELICE))
    for i, x in enumerate(X):
        m.partie(f"blur_{i}", (x, Y_MOTEUR, Z_HELICE), passe="glass")
    for p in ("emit_nav_l", "emit_nav_r", "emit_strobe", "emit_beacon", "emit_bay"):
        m.partie(p, passe="emissive")
    k = dict(miroir=True, tol=0.012, tol_loin=0.07, tole=1)
    # ---------------------------------------------------------------- fuselage : nez, bande des vitres, soute, rampe, queue
    m.fuseau("body", COQUE, "coque", z1=VITRES[0], nz=50, na=60, **k)
    m.fuseau("body", COQUE, "coque", z0=VITRES[0], z1=VITRES[2], nz=40, na=50, a1=bas_vitre, **k)
    m.fuseau("body", COQUE, "coque", z0=VITRES[1], z1=VITRES[2], nz=20, na=16, a0=62, **k)
    m.fuseau("body", COQUE, "coque", z0=VITRES[2], z1=-1.6, nz=60, na=60, **k)
    m.fuseau("body", COQUE, "coque", z0=-1.6, z1=RAMPE[0], nz=60, na=60, **k)
    m.fuseau("body", COQUE, "coque", z0=RAMPE[0], z1=RAMPE[1], nz=60, na=50, a0=coupe_rampe, **k)
    m.fuseau("body", COQUE, "coque", z0=RAMPE[1], nz=60, na=60, **k)
    m.fuseau("body/ramp", COQUE, "coque", z0=RAMPE[0], z1=RAMPE[1], nz=60, na=30, a1=coupe_rampe, **k)
    etiquettes(m, COQUE, ETIQUETTES)
    # ---------------------------------------------------------------- soute : parois, sol à rouleaux, cloison du fond
    ki = dict(loin=False, occulte=False, tol=0.03, densite=0.42)
    G = Modele.coque(COQUE, a0=coupe_rampe, a1=90, z0=-0.6, z1=RAMPE[1], nz=60, na=40, gonfle=-0.05)
    m.poser("body", G, "soute", dehors=("vec", -Modele.dehors_coque(G)), miroir=True, **ki)
    m.boite("body", (0, -1.02, (RAMPE[0] - 0.6) / 2), (DEMI_RAMPE + 0.03, 0.012, (RAMPE[0] + 0.6) / 2), "sol_soute", faces="Y", **{**ki, "densite": 0.6})
    m.boite("body", (0, 0.05, -0.6), (1.07, 1.10, 0.01), "cloison", faces="Z", **ki)
    z = np.linspace(RAMPE[0] + 0.02, RAMPE[1] - 0.04, 30)
    P = np.stack([np.stack([np.full(9, 0) + np.linspace(-0.66, 0.66, 9), np.full(9, float(_F[1](q)) + 0.10), np.full(9, q)], -1) for q in z])
    m.poser("body/ramp", P, "sol_soute", dehors=("vec", np.array([0, 1.0, 0])), **{**ki, "densite": 0.6})
    # ---------------------------------------------------------------- poste de pilotage
    kv = dict(miroir=True, tol=0.012, tol_loin=0.06, occulte=False, creux=False, densite=0.8)
    m.fuseau("glass", COQUE, "verriere", z0=VITRES[0], z1=VITRES[1], a0=lambda z, a: bas_vitre(z), a1=90, nz=24, na=30, gonfle=-0.012, **kv)
    m.fuseau("glass", COQUE, "verriere", z0=VITRES[1], z1=VITRES[2], a0=lambda z, a: bas_vitre(z), a1=62, nz=20, na=24, gonfle=-0.012, **kv)
    km = dict(miroir=True, double=True, tol=0.012, tol_loin=0.06, occulte=False, densite=0.9, groupe="montant", dur=(1, 1, 1, 1))
    for z, l, a1 in ((VITRES[0] + 0.012, 0.035, 90), (VITRES[1], 0.05, 90), ((VITRES[1] + VITRES[2]) / 2, 0.035, 62), (VITRES[2] - 0.012, 0.035, 62)):
        m.fuseau("body", COQUE, "montant", z0=z - l / 2, z1=z + l / 2, nz=4, na=36, a0=lambda z, a: bas_vitre(z) - 1, a1=a1, gonfle=0.006, **km)
    for a in (43, 61):
        m.fuseau("body", COQUE, "montant", z0=VITRES[1] if a == 61 else VITRES[0], z1=VITRES[2], nz=26, na=4, a0=lambda z, q, a=a: max(a, bas_vitre(z)), a1=lambda z, q, a=a: max(a, bas_vitre(z)) + 3.5, gonfle=0.006, **km)
    zc = np.linspace(VITRES[0], VITRES[1], 12)
    P = np.stack([np.stack([np.array([-0.022, 0.022]), np.full(2, float(_F[0](q)) + 0.007), np.full(2, q)], -1) for q in zc])
    P = np.stack([P[:, 0] * (1 - t) + P[:, 1] * t for t in np.linspace(0, 1, 4)], 1)
    m.poser("body", P, "montant", dehors=("vec", np.array([0, 1.0, -1.0])), **{**km, "miroir": False})
    m.boite("body", (0, -0.10, -6.08), (0.80, 0.01, 0.55), "plancher", faces="Y", **ki)
    S = Modele.coque(COQUE, a0=-20, a1=90, z0=VITRES[2] + 0.02, z1=VITRES[2] + 0.03, nz=2, na=24, gonfle=-0.02)[0]
    m.poser("body", np.stack([S * [t, 1, 1] for t in np.linspace(1, 0, 8)]), "cloison", dehors=("vec", np.array([0, 0, -1.0])), miroir=True, **{**ki, "densite": 0.7})
    m.boite("body", (0, 0.20, -6.50), (0.56, 0.055, 0.10), "noir", faces="XxYzZ", **ki)
    m.boite("body", (0, 0.02, -6.10), (0.09, 0.12, 0.26), "noir", faces="XxYzZ", **ki)
    q = Modele()                                     # deux pilotes, à la demi-taille du modèle
    H.equipier(q, 0.0, 0.0, 0)
    for n in q.nappes:
        jum = ("pilote", id(n))
        for s in (-1, 1):
            c = copy.copy(n)
            c.G = n.G * 0.5 + [0.33 * s, 0.52, -6.02]
            c.p = {**n.p, "repos": (n.G, n.N), "image": n.p.get("image", jum)}
            c.densite, c.tol, c.partie, c.loin, c.occulte = n.densite * 0.42, max(n.tol, 0.010), "body", False, False
            m.nappes.append(c)
    m.pilotes = q                                    # garde les pièces d'origine en vie : leurs identités nomment les images
    # ---------------------------------------------------------------- ailes
    ka = dict(miroir=True, tol=0.011, tol_loin=0.06, tole=1)
    m.aile("body", ((0.0, 1.16, -1.50), (0.0, 1.16, 1.15)), ((2.75, 1.17, -1.50), (2.75, 1.17, 1.15)), "aile", ep=(0.42, 0.40), ne=14, bombe=0.05, chapeau=False, **ka)
    m.aile("body", ((2.75, 1.17, -1.50), (2.75, 1.17, 1.15)), ((10.15, 1.25, -0.88), (10.15, 1.25, 0.46)), "aile", ep=(0.40, 0.17), ne=40, bombe=0.05, chapeau=False, **ka)
    m.aile("body", ((10.14, 1.25, -0.88), (10.14, 1.25, 0.46)), ((10.29, 1.26, -0.66), (10.29, 1.26, 0.36)), "aile", ep=(0.17, 0.05), ne=6, bombe=0.05, **ka)
    # raccord aile et fuselage
    m.revolution("body", [(-1.95, 0.02), (-1.55, 0.34), (-0.6, 0.62), (0.6, 0.62), (1.45, 0.36), (1.95, 0.02)], "peint", centre=(0, 0.86, 0), na=18, fin=26, tol=0.014, tol_loin=0.08, tole=1)
    # ---------------------------------------------------------------- moteurs et hélices
    for x in MOTEURS:
        im = dict(miroir=True, tole=1)
        m.revolution("body", [(-2.24, 0.215), (-2.12, 0.262), (-1.60, 0.315), (-0.80, 0.315), (0.0, 0.24), (0.62, 0.10)], "nacelle", centre=(x, Y_MOTEUR + 0.02, 0), na=16, fin=26, tol=0.012, tol_loin=0.07, image="nacelle", **im)
        m.disque("body", (x, Y_MOTEUR + 0.02, -2.235), (0, 0, -1), 0.215, "metal_fonce", na=14, tol=0.02, miroir=True, image="face_moteur", loin=False)
        m.revolution("body", [(-2.16, 0.115), (-2.10, 0.150), (-1.70, 0.170), (-1.0, 0.13), (-0.55, 0.03)], "nacelle", centre=(x, Y_MOTEUR - 0.235, 0), na=12, fin=18, tol=0.012, tol_loin=0.07, image="ecope", **im)
        m.disque("body", (x, Y_MOTEUR - 0.235, -2.150), (0, 0, -1), 0.112, "sombre", na=10, tol=0.02, miroir=True, image="trou")
        m.tube("body", [(x + 0.09, 0.86, -0.35), (x + 0.16, 0.90, 0.20), (x + 0.2125, 0.95, 0.56)], (0.09,) * 24, "tuyere", na=8, tol=0.012, tol_loin=0.06, miroir=True, image="pipe", loin=False)
        m.disque("body", (x + 0.2125, 0.95, 0.555), (0.15, 0.1, 1), 0.085, "sombre", na=8, tol=0.02, miroir=True, image="trou_pipe", loin=False)
    for i, x in enumerate(X):
        C = np.array([x, Y_MOTEUR, Z_HELICE])
        m.revolution(f"prop_{i}", [(-0.30, 0.001), (-0.27, 0.05), (-0.14, 0.115), (0.10, 0.135)], "spinner", centre=C, na=10, fin=14, tol=0.010, tol_loin=0.05, image="spinner", moyeu=C, groupe="helice")
        base = Modele()
        p = lambda r, c, a: np.array([math.cos(math.radians(a)) * c, r, math.sin(math.radians(a)) * c])
        base.aile("b", (p(0.11, -0.055, 52), p(0.11, 0.055, 52)), (p(0.62, -0.090, 34), p(0.62, 0.090, 34)), "helice", ep=(0.055, 0.026), ne=10, nc=14, chapeau=False)
        base.aile("b", (p(0.62, -0.090, 34), p(0.62, 0.090, 34)), (p(1.06, -0.068, 24), p(1.06, 0.068, 24)), "helice", ep=(0.026, 0.014), ne=10, nc=14)
        for j in range(4):
            R = rot("z", 45 + 90 * j)
            for e, n in enumerate(base.nappes):
                c = Nappe(f"prop_{i}", n.G @ R.T + C, n.mat, tol=0.007, tol_loin=0.03, occulte=False, image=("pale", e), repos=(n.G, n.N), creux=False, densite=0.9, loin=n.loin)
                c.N = n.N @ R.T
                m.nappes.append(c)
        m.disque(f"blur_{i}", C, (0, 0, -1), 1.065, "flou", na=16, tol=0.02, occulte=False, creux=False, double=True, image="flou", densite=0.9)
    # ---------------------------------------------------------------- empennage
    m.aile("body", ((0, 1.02, 4.30), (0, 1.02, 7.10)), ((0, 4.22, 6.02), (0, 4.22, 7.20)), "derive", ep=(0.26, 0.12), ne=30, tol=0.012, tol_loin=0.06, tole=1)
    m.aile("body", ((0, 1.02, 2.70), (0, 1.02, 4.95)), ((0, 1.72, 4.70), (0, 1.72, 5.10)), "derive", ep=(0.16, 0.06), ne=10, tol=0.012, tol_loin=0.08, tole=1)
    m.aile("body", ((0.10, 0.90, 5.20), (0.10, 0.90, 7.16)), ((3.70, 0.94, 5.95), (3.70, 0.94, 7.14)), "stab", ep=(0.20, 0.11), ne=22, **ka)
    # ---------------------------------------------------------------- carénages du train, antennes, projecteurs, sonde
    m.revolution("body", [(-1.75, 0.01), (-1.55, 0.16), (-0.95, 0.31), (0.90, 0.32), (1.50, 0.21), (1.90, 0.02)], "peint", centre=(1.03, -0.80, 0), na=14, fin=26, **k)
    for z, h in ((-3.6, 0.26), (-0.4, 0.20)):
        m.aile("body", ((0, 1.17, z), (0, 1.17, z + 0.30)), ((0, 1.17 + h, z + 0.16), (0, 1.17 + h, z + 0.28)), "metal_fonce", ep=(0.025, 0.018), ne=5, tol=0.012, loin=False)
    m.aile("body", ((0, -1.12, -3.2), (0, -1.12, -2.9)), ((0, -1.34, -3.04), (0, -1.34, -2.92)), "metal_fonce", ep=(0.025, 0.018), ne=5, tol=0.012, loin=False)
    m.tube("body", [(0.60, -0.30, -7.05), (0.70, -0.33, -7.12), (0.70, -0.33, -7.36)], 0.011, "metal_clair", na=3, tol=0.02, miroir=True, lisse=False, loin=False)
    # ---------------------------------------------------------------- lumières et points
    kl = dict(occulte=False, creux=False, densite=0.4)
    for s, n, c in ((-1, "l", "rouge"), (1, "r", "vert")):
        m.boite("emit_nav_" + n, (10.28 * s, 1.245, -0.72), (0.035, 0.035, 0.07), c, faces="XxYzyZ", image=c, **kl)
        m.boite("emit_strobe", (10.28 * s, 1.245, 0.30), (0.035, 0.035, 0.05), "blanc", faces="XxYzyZ", image="blanc", **kl)
    m.boite("emit_strobe", (0, 4.27, 7.06), (0.03, 0.04, 0.06), "blanc", faces="XxYzZ", image="blanc", **kl)
    m.boite("emit_beacon", (0, 1.24, -1.9), (0.05, 0.05, 0.06), "rouge", faces="XxYzZ", image="rouge", **kl)
    m.boite("emit_beacon", (0, -1.17, -2.5), (0.05, 0.04, 0.06), "rouge", faces="XxyzZ", image="rouge", **kl)
    for z in (0.2, 1.2, 2.2, 3.1):
        m.boite("emit_bay", (0.34, 0.98, z), (0.05, 0.02, 0.24), "ambre", faces="XxyzZ", miroir=True, image="ambre", **kl)
    m.point("cargo_bay", (0, -1.0125, 1.375))
    for i, x in enumerate((-89.4, -47.4, 47.4, 89.4)):
        m.point(f"exhaust_{i}", (x / 16, 1.125, 0.5))
    return m


ETIQUETTES = {
    "numero": (-4.98, 0.36, 0.44, 0.26, "73", dict(taille=150, couleur=(206, 204, 184, 255)), 0.8),
    "helice": (-2.72, 0.34, 0.50, 0.13, "DANGER\nHÉLICES", dict(taille=40, couleur=(206, 70, 48, 255), triangle=True), 0.5),
    "porte": (-4.42, 0.62, 0.36, 0.10, "OUVERTURE\nDE SECOURS", dict(taille=40, couleur=(226, 190, 60, 255), fleche="gauche"), 0.6),
    "rampe": (2.02, 0.02, 0.46, 0.13, "RAMPE\nTENIR DÉGAGÉ", dict(taille=40, couleur=(226, 190, 60, 255), cadre=True), 0.6),
}
CADRES_Z = tuple(np.round(np.arange(-7.05, 7.4, 0.62), 2))
TRAPPES = ((-4.70, -0.72, -4.24, 0.44), (1.40, -0.70, 1.84, 0.34), (-3.50, -0.60, -2.96, -0.24), (-0.90, 0.30, -0.44, 0.58), (3.10, 0.20, 3.60, 0.50))
HUBLOTS = ((-3.66, 0.40), (-1.74, 0.40), (0.62, 0.40), (1.62, 0.20))


def camouflage(c):
    """Les tons de l'avion d'attaque, ventre clair."""
    P = c.P * [0.6, 0.9, 0.5]
    n, q = bruit(P + 31, 0.50, 341, 3, 0.45), bruit(P + 70, 0.46, 357, 3, 0.45)
    f = 0.006
    rgb = M.mel(np.broadcast_to(A.VERT, c.P.shape), A.OLIVE, marche(0.505 - f, 0.505 + f, n))
    rgb = M.mel(rgb, A.BRUN, marche(0.595 - f, 0.595 + f, q))
    y = c.y + 0.20 * (bruit(c.P, 0.8, 363, 2) - 0.5) - 0.18 * marche(2.4, 5.5, c.z) * 2.6
    plate = c.n.mat in ("aile", "stab", "nacelle")
    bas = np.where((np.abs(c.x) < 1.70) & (not plate), marche(-0.44, -0.47, y), marche(-0.10, -0.18, c.N[..., 1]))
    return M.mel(rgb, A.BLEU, bas)


def tolee(c, segs, plan, trappes=(), h=0.0, d2=None):
    return A.tolee(c, segs, plan, trappes, h=h, d2=d2, base=camouflage(c))


def suies(c, rgb):
    """Fumée des quatre échappements sur le dessous et l'arrière de l'aile, crasse sous la soute."""
    n = bruit(c.P, 2.4, 371, 4, etire=(1, 2.4, 0.45))
    x = np.minimum(np.abs(np.abs(c.x) - MOTEURS[0] - 0.21), np.abs(np.abs(c.x) - MOTEURS[1] - 0.21))
    k = marche(-0.2, 0.7, c.z) * np.exp(-(x / 0.17) ** 2) * (np.abs(c.x) > 1.5) * (0.5 + 0.8 * n)
    return M.mel(rgb, M.SUIE, np.clip(k * 0.75, 0, 0.85))


def coque(c):
    rgb = H.panneaux(c, H.patine(c, camouflage(c)), CADRES_Z, (-0.80, -0.36, 0.10, 0.62))
    cote = np.abs(c.N[..., 1]) < 0.80
    h1, d1, vis = H.tolerie(c, [((z, -1.4), (z, 1.4)) for z in CADRES_Z] + [((-7.0, y), (6.6, y + 0.02)) for y in (-0.78, -0.30, 0.56)], "zy", TRAPPES)
    h2, d2, _ = H.tolerie(c, [((z, 0), (z, 1.2)) for z in CADRES_Z] + [((-7, 0.36), (6.6, 0.36))], "zx")
    h, d = np.where(cote, h1, h2), np.where(cote, d1, d2)
    br_h = 0 * d
    for z, y in HUBLOTS:                             # hublots ronds : joint, vis, verre sombre
        r = np.hypot(c.z - z, c.y - y)
        k = marche(0.085, 0.080, r) * cote
        h = h + 0.004 * marche(0.112, 0.106, r) * marche(0.078, 0.084, r)
        re = np.exp(-(((c.z - z + c.y - y) / 0.030) - 0.4) ** 2)
        rgb = M.mel(rgb, M.coul("#1d2a30") + re[..., None] * 0.30, k)
        br_h = np.maximum(br_h, k)
    for z, y, dz, dy in ((-4.34, -0.10, 0.035, 0.014), (1.74, -0.12, 0.035, 0.014), (-3.23, -0.30, 0.04, 0.014)):
        k = np.maximum(np.abs(c.z - z) - dz, np.abs(c.y - y) - dy)
        h = h - 0.005 * marche(0.002, -0.005, k)
        rgb = M.mel(rgb, M.NOIR * 1.3, marche(0.002, -0.004, k) * 0.75)
    # portes cernées de blanc, plan des hélices en rouge
    for (x0, y0, x1, y1) in TRAPPES[:2]:
        b = np.minimum(np.minimum(c.z - x0, x1 - c.z), np.minimum(c.y - y0, y1 - c.y))
        rgb = M.mel(rgb, M.coul("#c9c3a6"), marche(0.012, 0.006, np.abs(b + 0.028)) * marche(0.66, 0.56, bruit(c.P, 9, 373, 3)) * 0.8 * cote)
    rgb = M.mel(rgb, M.coul("#a8352a"), (np.abs(c.z - Z_HELICE) < 0.030) * 0.78 * marche(0.68, 0.58, bruit(c.P, 9, 375, 3)))
    # nez du radar : noir mat, bord net ; bande noire anti-reflet devant le pare-brise
    nez = marche(-7.10, -7.115, c.z)
    af = marche(0.012, -0.012, np.abs(c.x) - 0.42 - 0.3 * (c.z + 6.7)) * (c.z < -6.6) * (c.N[..., 1] > 0.3)
    rgb = M.mel(rgb, M.coul("#26282a") * (0.85 + 0.35 * bruit(c.P, 7, 377, 4))[..., None], np.maximum(nez * 0.96, af * 0.92))
    rgb, br = A.finir(c, rgb, h, d, [v for v in vis if v[1] < 0.2], "zy")
    return M.mel(rgb, rgb * 1.0, br_h), np.where(br_h > 0.5, 0.8, br * (1 - 0.6 * nez))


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
    xs = (0.95, 1.60, 2.18, 2.75, 3.40, 4.05, 4.70, 5.375, 6.05, 6.75, 7.45, 8.15, 8.85, 9.50)
    s = [((x, -2.0), (x, 1.8)) for x in xs] + [((0.3, -1.00), (2.75, -1.00)), ((2.75, -1.00), (10.15, -0.62)), ((0.3, 0.66), (2.75, 0.66)), ((2.75, 0.66), (10.15, 0.20))]
    dessus = c.N[..., 1].mean() > 0
    rgb, br = tolee(c, s, "xz", ((3.62, -0.62, 4.12, -0.20), (6.24, -0.44, 6.64, -0.06), (8.30, -0.36, 8.70, -0.04)) if not dessus else ((4.20, -0.50, 4.60, -0.12), (1.20, -0.50, 1.64, -0.06)))
    ba = np.interp(X, [2.75, 10.15], [-1.50, -0.88])
    rgb = M.mel(rgb, M.coul("#2b2c2a"), marche(0.085, 0.070, c.z - ba) * marche(0.72, 0.60, bruit(c.P, 9, 383, 4, 0.6)) * 0.85)       # boudins de dégivrage noirs du bord d'attaque
    # volets et ailerons : fente franche
    bf = np.interp(X, [2.75, 10.15], [0.70, 0.235])
    for x in (4.70, 6.75):
        rgb = np.where(((np.abs(X - x) < 0.010) & (c.z > bf))[..., None], rgb * 0.4, rgb)
    rgb = np.where((np.abs(c.z - bf) < 0.010)[..., None], rgb * 0.4, rgb)
    return suies(c, rgb), br


def derive(c):
    d2 = np.minimum(np.abs(c.z - (6.44 + (c.y - 1.02) * 0.14)), np.where(c.z > 6.44 + (c.y - 1.02) * 0.14, np.abs((c.y - 1.5) % 1.05 - 0.5), 9))
    rgb, br = tolee(c, [((4.0, y), (8.0, y)) for y in (1.34, 1.90, 2.46, 3.02, 3.58)], "zy", d2=d2)
    k = marche(3.62, 3.64, c.y) * marche(3.98, 3.96, c.y)
    rgb = M.mel(rgb, M.coul("#c79a34") * (0.8 + 0.3 * bruit(c.P, 6, 387, 3))[..., None], k * marche(0.68, 0.58, bruit(c.P, 10, 389, 4, 0.6)) * 0.9)
    im = M.user_image(M.pochoir("73", taille=150, couleur=(206, 204, 184, 255)), 9, 0.7)
    s = 1.0 if c.N[..., 0].mean() > 0 else -1.0
    return M.coller(c, rgb, br, im, (0, 2.60, 6.12 + 0.24 * s), (0, 0, -s), (0, 1, 0), 0.48, 0.48 * im.height / im.width, 0.85)


def stab(c):
    d2 = np.abs(c.z - (6.56 + (np.abs(c.x) - 0.1) * 0.05))
    return tolee(c, [((x, 5), (x, 7.4)) for x in (0.62, 1.14, 1.66, 2.18, 2.70, 3.22)], "xz", d2=d2)


def peint(c):
    return tolee(c, [((z, -3), (z, 3)) for z in (-1.2, -0.6, 0.0, 0.6, 1.2)], "zy")


def nacelle(c):
    x = MOTEURS[0]
    an = np.arctan2(c.y - Y_MOTEUR, np.abs(c.x) - x)
    d = np.minimum.reduce([np.abs(c.z - z) for z in (-2.06, -1.56, -0.96, -0.36, 0.16)])
    l = an * 0.31 + 9
    q = ((l / 0.05) % 1 - 0.5) * 0.05
    h = 0.0022 * M.bosse(np.hypot(q, d - 0.026), max(0.0070, c.point * 0.72))
    b = np.abs(((an / math.tau * 6) % 1) - 0.5) * math.tau / 6 * 0.31
    f = 0 * d
    for z in (-1.86, -1.70, -1.42, -1.10):
        f = np.maximum(f, marche(0.003, -0.003, np.maximum(np.abs(c.z - z) - 0.040, b - 0.012)))
    rgb, br = tolee(c, [((99, 99), (100, 100))], "zy", d2=np.minimum(d, np.where((c.z > -2.06) & (c.z < -0.96), b, 9)), h=h + 0.004 * f)
    rgb = M.mel(rgb, M.coul("#8c8f88"), f * 0.5)
    le = marche(-2.15, -2.18, c.z)
    rgb = M.mel(rgb, M.coul("#2b2c2a"), le * 0.9)
    return M.mel(rgb, M.SUIE, marche(-0.3, 0.5, c.z) * 0.5 * bruit(c.P, 4, 391, 4)), br


def helice(c):
    """Pale : gris presque noir, bout jaune, bord d'attaque poli."""
    r = c.y
    rgb = M.coul("#2f3134") * (0.80 + 0.45 * bruit(c.P, 12, 393, 4))[..., None]
    rgb = M.mel(rgb, M.coul("#c39a30"), marche(0.945, 0.950, r) * marche(0.72, 0.60, bruit(c.P, 16, 395, 3)))
    return rgb, np.full(r.shape, 0.4)


def spinner(c):
    r = np.hypot(c.x - c.p["moyeu"][0], c.y - c.p["moyeu"][1])
    rgb = M.coul("#5a5d58") * M.grain(c, "Metal021", 0.5, 0.6)[..., None]
    return M.ombre(c, rgb * (0.7 + 0.3 * marche(0.0, 0.004, np.abs(r - 0.085)))[..., None], 0.5, 0.2), np.full(r.shape, 0.55)


def soute(c):
    """Parois de la soute : vert d'apprêt, couples serrés, sangles et câbles."""
    rgb = M.coul("#7d8c6a") * M.grain(c, "Metal041B", 1.1, 0.35)[..., None] * (0.85 + 0.3 * bruit(c.P, 1.8, 397, 3))[..., None]
    nerv = np.abs((c.z / 0.31) % 1 - 0.5) * 0.31
    h = 0.02 * marche(0.030, 0.018, 0.155 - nerv)
    lis = np.abs((c.y / 0.26) % 1 - 0.5) * 0.26
    h = h + 0.010 * marche(0.018, 0.010, 0.13 - lis)
    rgb = M.relief(c, rgb, h, 0.9)
    for y0, col in ((0.62, "#b1412f"), (0.66, "#2a2b2c"), (-0.30, "#a9964c")):
        rgb = M.mel(rgb, M.coul(col), marche(0.014, 0.010, np.abs(c.y - y0 - 0.015 * np.sin(c.z * 9))) * 0.9)
    return rgb * 0.8, np.full(c.x.shape, 0.15)


def sol_soute(c):
    """Sol à rouleaux : quatre rails de galets clairs, tôle striée, bandes jaunes sur les bords."""
    a = M.photo(c, "DiamondPlate008C", 0.42)
    rgb = M.coul("#6f7370") * (a.mean(-1, keepdims=True) / 0.42) ** 1.3
    X = np.abs(c.x)
    for x in (0.16, 0.44):
        k = marche(0.052, 0.046, np.abs(X - x))
        g = 0.5 + 0.5 * np.cos(c.z / 0.055 * math.tau)
        rgb = M.mel(rgb, M.coul("#c3c5c0") * (0.35 + 0.75 * g)[..., None], k)
    rgb = M.mel(rgb, M.coul("#c79a34"), marche(0.60, 0.61, X) * marche(0.66, 0.65, X) * marche(0.7, 0.6, bruit(c.P, 9, 399, 3)))
    return rgb * 0.92, np.full(X.shape, 0.4)


def verriere(c):
    n = bruit(c.P, 7, 33, 4, 0.6)
    bio = c.y * 0.9 + c.z * 0.75 + np.abs(c.x) * 0.45
    ref = 0.34 * np.exp(-((((bio * 1.9) % 1) - 0.42) / 0.12) ** 2) * marche(0.35, 0.7, bruit(c.P, 1.2, 35, 2))
    rgb = M.mel(np.broadcast_to(M.coul("#3f626b"), c.P.shape), M.coul("#dfeaec"), np.clip(ref * 2.2, 0, 1))
    return rgb, np.clip(0.20 + ref + 0.12 * n, 0, 0.85)


MATIERES = {**A.MATIERES, "coque": coque, "etiquette": etiquette, "aile": aile, "derive": derive, "stab": stab, "peint": peint, "nacelle": nacelle, "helice": helice, "spinner": spinner, "soute": soute,
            "sol_soute": sol_soute, "verriere": verriere, "tuyere": M.metal("#6a5a4c", 0.45, 0.25, tache=0.8), "ambre": M.lumiere("#ffc878"), "flou": lambda c: H.flou(c, 0.12, 4, 1.0)}


def main():
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else H.ASSETS
    m = modele()
    a = Atlas(m, LARGEUR, 3, hauteur=HAUTEUR)
    print(f"densité {a.densite / 2:.0f} points par bloc", flush=True)
    img = a.cuire(MATIERES, rayons=20 if "--vite" in sys.argv else 72)
    Image.fromarray(img, "RGBA").save(sortie / "textures/entity/cargo_plane.png", optimize=True)
    for loin, nom in ((False, "cargo_plane"), (True, "cargo_plane_loin")):
        t = geo(m, LARGEUR, HAUTEUR, "Avion cargo, à la moitié de sa taille (écrit par modules/monde/outils/aeronefs/avion_cargo.py : ne pas retoucher à la main)", loin)
        (sortie / "geo" / (nom + ".geo")).write_text(t, encoding="utf-8", newline="\n")
        print(nom, sum(nombre(m, loin).values()), "faces", nombre(m, loin) if not loin else "")


if __name__ == "__main__":
    main()
