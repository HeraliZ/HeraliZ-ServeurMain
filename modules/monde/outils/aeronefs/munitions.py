#!/usr/bin/env python3
"""Ce qui pend sous les ailes et ce qui tombe : bombes, bombe guidée, sous-munitions, bidons, missiles, réservoir, roquette.   python munitions.py [dossier]

Une partie par objet, au nom lu par OrdnanceKind (figé). Chaque objet est accroché par son dessus : y = 0 est la face du mât, son axe est en dessous,
à la hauteur de l'ancien modèle. La roquette de l'hélicoptère (« roquette ») est centrée sur son axe.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import avion_attaque as A                                                        # noqa: E402
import helicoptere as H                                                          # noqa: E402
import matieres as M                                                             # noqa: E402
from cuire import Atlas, bruit, marche                                           # noqa: E402
from ecrire import budget, geo, nombre                                                   # noqa: E402
from maille import Modele, Nappe, rot                                            # noqa: E402

LARGEUR, HAUTEUR = 1024, 512
AXE = {"bomb": -0.275, "gbu": -0.3125, "cluster": -0.306, "bomblet": -0.10, "napalm": -0.281, "smoke_can": -0.244, "gas_can": -0.244, "missile": -0.394, "fuel_tank": -0.3375, "roquette": 0.0}


def ailettes(m, p, y, avant, arriere, r0, r1, mat, ep=0.016, n=4, a0=45, **k):
    """Ailettes en étoile : (bord avant au pied et au bout), (bord arrière au pied et au bout), du rayon r0 au rayon r1 ; une seule image."""
    b = Modele()
    b.aile("b", ((0, r0, avant[0]), (0, r0, arriere[0])), ((0, r1, avant[1]), (0, r1, arriere[1])), mat, ep=(ep, ep * 0.7), ne=6, nc=12, forme=lambda t: np.minimum(1, np.minimum(t, 1 - t) / 0.10 + 0.12))
    for i in range(n):
        R = rot("z", a0 + 360 / n * i)
        for e, q in enumerate(b.nappes):
            c = Nappe(p, q.G @ R.T + [0, y, 0], mat, tol=0.006, occulte=True, image=(p, avant, e), repos=(q.G, q.N), densite=k.get("densite", 0.8), dur=q.dur)
            c.N = q.N @ R.T
            m.nappes.append(c)


def modele():
    m = Modele()
    for p in AXE:
        m.partie(p)

    def corps(p, profil, mat, fin=26, na=9, **k):
        return m.revolution(p, profil, mat, centre=(0, AXE[p], 0), na=na, fin=fin, tol=0.0055, quoi=p, **k)

    def bout(p, z, r, sens, mat, na=7, **k):
        m.disque(p, (0, AXE[p], z), (0, 0, sens), r, mat, na=na, tol=0.012, **k)

    def attaches(p, r, zs):
        for z in zs:
            m.boite(p, (0, AXE[p] + r + 0.016, z), (0.014, 0.030, 0.034), "metal_clair", faces="XxYzZ", densite=0.6, image="attache")
    # ---- bombe lisse : ogive, corps, cône de queue
    corps("bomb", [(-1.16, 0.030), (-1.06, 0.080), (-0.86, 0.146), (-0.56, 0.196), (-0.20, 0.212), (0.30, 0.206), (0.66, 0.160), (0.98, 0.096), (1.22, 0.070)], "bombe")
    corps("bomb", [(-1.27, 0.012), (-1.24, 0.030), (-1.14, 0.040)], "metal_clair", fin=6, na=6, densite=0.7)
    bout("bomb", 1.22, 0.070, 1, "metal_fonce")
    ailettes(m, "bomb", AXE["bomb"], (0.74, 0.98), (1.26, 1.28), 0.075, 0.262, "tole_verte")
    attaches("bomb", 0.205, (-0.22, 0.16))
    # ---- bombe guidée : tête chercheuse, canards, grandes ailes arrière
    corps("gbu", [(-1.24, 0.120), (-1.10, 0.155), (-0.88, 0.205), (-0.60, 0.236), (-0.20, 0.242), (0.40, 0.238), (0.74, 0.200), (1.06, 0.160), (1.42, 0.150)], "guidee")
    corps("gbu", [(-1.50, 0.095), (-1.24, 0.105)], "tete", fin=None, na=8)
    corps("gbu", [(-1.62, 0.001), (-1.605, 0.040), (-1.565, 0.074), (-1.50, 0.092)], "oeil", fin=9, na=8, densite=1.2)
    bout("gbu", 1.42, 0.150, 1, "metal_fonce")
    ailettes(m, "gbu", AXE["gbu"], (-1.40, -1.30), (-1.20, -1.20), 0.095, 0.270, "tole_grise", a0=45)
    ailettes(m, "gbu", AXE["gbu"], (0.72, 1.12), (1.44, 1.47), 0.150, 0.430, "tole_grise", a0=45)
    attaches("gbu", 0.238, (-0.30, 0.24))
    # ---- bombe à sous-munitions : gros tube à deux coquilles
    corps("cluster", [(-1.31, 0.060), (-1.24, 0.130), (-1.06, 0.215), (-0.82, 0.250), (0.86, 0.250), (1.08, 0.215), (1.22, 0.180)], "grappe")
    corps("cluster", [(-1.36, 0.010), (-1.33, 0.034), (-1.28, 0.058)], "metal_clair", fin=6, na=6, densite=0.7)
    bout("cluster", 1.22, 0.180, 1, "metal_fonce")
    ailettes(m, "cluster", AXE["cluster"], (0.92, 1.10), (1.36, 1.38), 0.180, 0.380, "tole_verte", a0=45)
    attaches("cluster", 0.250, (-0.28, 0.26))
    # ---- sous-munition
    corps("bomblet", [(-0.21, 0.020), (-0.17, 0.062), (-0.12, 0.078), (0.10, 0.078), (0.14, 0.060)], "petite", fin=14, na=6)
    bout("bomblet", 0.14, 0.060, 1, "metal_fonce", densite=0.6)
    ailettes(m, "bomblet", AXE["bomblet"], (0.08, 0.13), (0.25, 0.25), 0.030, 0.100, "tole_grise", ep=0.008, a0=45)
    # ---- bidon de napalm : aluminium nu, sans ailettes stables (il culbute)
    corps("napalm", [(-1.00, 0.020), (-0.95, 0.090), (-0.80, 0.176), (-0.56, 0.236), (-0.24, 0.252), (0.30, 0.252), (0.62, 0.226), (0.86, 0.160), (0.99, 0.070), (1.03, 0.015)], "napalm", fin=30)
    m.revolution("napalm", [(-0.02, 0.040), (0.026, 0.036)], "metal_fonce", centre=(0, AXE["napalm"] + 0.250, -0.52), axe=(0, 1, 0), haut=(0, 0, 1), na=6, tol=0.01, densite=0.7)
    m.disque("napalm", (0, AXE["napalm"] + 0.276, -0.52), (0, 1, 0), 0.036, "metal_fonce", na=6, tol=0.01, densite=0.7)
    attaches("napalm", 0.250, (-0.22, 0.22))
    # ---- bidons de fumée et de gaz
    for p in ("smoke_can", "gas_can"):
        corps(p, [(-0.56, 0.120), (-0.52, 0.160), (-0.46, 0.180), (0.42, 0.180), (0.50, 0.160), (0.55, 0.120)], "fumigene" if p == "smoke_can" else "gaz", fin=22, na=8)
        corps(p, [(-0.69, 0.050), (-0.655, 0.066), (-0.56, 0.070)], "laiton", fin=None, na=6, densite=0.8, image="embout")
        bout(p, -0.69, 0.050, -1, "sombre", image="trou_embout", densite=0.6)
        bout(p, -0.56, 0.120, -1, "metal_fonce", r0=0.06, image="fond_bidon", densite=0.6)
        bout(p, 0.55, 0.120, 1, "metal_fonce", image="fond_bidon2", densite=0.6)
        ailettes(m, p, AXE[p], (0.40, 0.52), (0.76, 0.77), 0.110, 0.250, "tole_grise", a0=45, ep=0.012)
        attaches(p, 0.180, (-0.16, 0.16))
    # ---- missile sur son rail
    corps("missile", [(-1.06, 0.118), (-1.04, 0.130), (0.90, 0.130), (0.97, 0.100)], "missile", fin=None, na=8)
    corps("missile", [(-1.24, 0.001), (-1.228, 0.045), (-1.17, 0.095), (-1.06, 0.118)], "oeil", fin=10, na=8, densite=1.1)
    m.disque("missile", (0, AXE["missile"], 0.95), (0, 0, 1), 0.100, "sombre", na=8, tol=0.012, image="tuyere_missile")
    ailettes(m, "missile", AXE["missile"], (-0.30, 0.62), (0.80, 0.84), 0.130, 0.300, "tole_blanche", a0=45)
    m.boite("missile", (0, AXE["missile"] + 0.205, 0.05), (0.045, 0.075, 0.78), "rail", densite=0.7, pointe=(0.7, 1.0))
    m.boite("missile", (0, -0.075, 0.05), (0.060, 0.060, 0.42), "rail", densite=0.6, faces="XxzZ")
    # ---- réservoir de carburant
    corps("fuel_tank", [(-1.50, 0.005), (-1.44, 0.060), (-1.22, 0.150), (-0.86, 0.226), (-0.40, 0.264), (0.35, 0.264), (0.86, 0.206), (1.24, 0.100), (1.42, 0.035)], "reservoir", fin=30, na=10)
    m.aile("fuel_tank", ((0.0, AXE["fuel_tank"] - 0.02, 0.94), (0.0, AXE["fuel_tank"] - 0.02, 1.38)), ((0.0, -0.74, 1.18), (0.0, -0.74, 1.44)), "tole_grise", ep=(0.028, 0.016), ne=5, tol=0.008)
    m.aile("fuel_tank", ((0.03, AXE["fuel_tank"], 1.00), (0.03, AXE["fuel_tank"], 1.36)), ((0.28, AXE["fuel_tank"], 1.20), (0.28, AXE["fuel_tank"], 1.42)), "tole_grise", ep=(0.024, 0.014), ne=5, tol=0.008, miroir=True)
    attaches("fuel_tank", 0.264, (-0.28, 0.28))
    # ---- roquette de l'hélicoptère
    corps("roquette", [(-0.66, 0.004), (-0.60, 0.022), (-0.48, 0.038), (-0.34, 0.044)], "ogive", fin=10, na=6, densite=1.4)
    corps("roquette", [(-0.34, 0.044), (0.60, 0.044)], "tube_roquette", na=6, densite=1.4)
    m.disque("roquette", (0, 0, 0.60), (0, 0, 1), 0.044, "braise_roquette", na=6, tol=0.01)
    ailettes(m, "roquette", 0.0, (0.46, 0.54), (0.62, 0.68), 0.040, 0.135, "tole_grise", ep=0.008, a0=45)
    return m


# -------------------------------------------------------------------- peinture
VERT, SABLE, GRIS, BLANC = M.coul("#5a6532"), M.coul("#8b8a5c"), M.coul("#7f8890"), M.coul("#c9c8bb")
JAUNE, ROUGE, BRUN = M.coul("#cfa02e"), M.coul("#a8352a"), M.coul("#6b4a2c")
ENCRE = (32, 30, 26, 255)


def objet(base, bandes=(), joints=(), textes=(), long_=False, usure=0.8):
    """Corps peint : ``bandes`` (z0, z1, couleur), ``joints`` (z des soudures), ``textes`` (z, hauteur sur le flanc, taille, texte, options)."""
    def f(c):
        y0 = AXE[c.p["quoi"]]
        rgb = H.patine(c, np.broadcast_to(base, c.P.shape))
        n = bruit(c.P, 9, 611, 4, 0.6)
        for z0, z1, col in bandes:
            k = marche(z0 - 0.002, z0 + 0.002, c.z) * marche(z1 + 0.002, z1 - 0.002, c.z)
            rgb = M.mel(rgb, col * (0.90 + 0.22 * bruit(c.P, 5, 613, 3))[..., None], k * marche(0.72, 0.62, n) * 0.95)
        d = np.full(c.x.shape, 9.0)
        for z in joints:
            d = np.minimum(d, np.abs(c.z - z))
        if long_:                                    # couture des deux coquilles
            d = np.minimum(d, np.where(np.abs(c.z) < 1.05, np.abs(c.y - y0) + 9 * (np.abs(c.x) < 0.05), 9))
        an = np.arctan2(c.x, c.y - y0)
        r = np.hypot(c.x, c.y - y0)
        q = ((an * r / 0.042 + 0.5) % 1 - 0.5) * 0.042
        h = -0.0022 * np.exp(-(d / max(0.004, c.point * 0.6)) ** 2) + 0.0016 * M.bosse(np.hypot(q, d - 0.018), max(0.0050, c.point * 0.7))
        br = np.zeros(c.x.shape)
        for z, y, l, texte, opt in textes:
            im = M.user_image(M.pochoir(texte, **{"taille": 40, "couleur": ENCRE, **opt}), len(texte), 0.6)
            hh = l * im.height / im.width
            for s in (1, -1):
                rgb, _ = M.coller(c, rgb, br, im, (0, y0 + y - hh / 2, z + s * l / 2), (0, 0, -s), (0, 1, 0), l, hh, alpha=0.88 * (c.N[..., 0] * s > 0.35))
        return A.finir(c, rgb, h, d, [(z, y0 + 0.05) for z in joints[:3]], "zy", usure)
    return f


def tole(base):
    def f(c):
        rgb = H.patine(c, np.broadcast_to(base, c.P.shape))
        d = np.abs(c.s - 0.02)
        return A.finir(c, rgb, 0 * d, d + 0.02, [], "zy", 0.9)
    return f


def alu(c):
    """Bidon d'aluminium nu : brossé, un peu cabossé, bande rouge, coulures autour du bouchon."""
    y0 = AXE["napalm"]
    rgb = M.coul("#a9aeb0") * M.grain(c, "Metal021", 0.5, 0.35)[..., None] * (0.90 + 0.18 * bruit(c.P, 2.2, 621, 3))[..., None]
    an = np.arctan2(c.x, c.y - y0)
    ciel = np.clip(0.55 + 0.45 * np.cos(an), 0, 1)
    rgb = rgb * (0.70 + 0.42 * ciel)[..., None]                                   # reflet doux du ciel, cuit
    k = marche(-0.350, -0.346, c.z) * marche(-0.176, -0.180, c.z)
    rgb = M.mel(rgb, ROUGE * (0.9 + 0.2 * bruit(c.P, 6, 623, 3))[..., None], k * marche(0.74, 0.64, bruit(c.P, 10, 625, 4, 0.6)))
    d = np.minimum.reduce([np.abs(c.z - z) for z in (-0.62, 0.0, 0.62)])
    h = -0.002 * np.exp(-(d / max(0.004, c.point * 0.6)) ** 2) + 0.010 * (bruit(c.P, 1.6, 627, 2) - 0.5)
    rgb = M.relief(c, rgb, h, 1.4)
    b = np.zeros(c.x.shape)
    im = M.user_image(M.pochoir("INCENDIAIRE\nNE PAS FUMER", taille=40, couleur=(150, 40, 30, 255)), 5, 0.55)
    for s in (1, -1):
        rgb, _ = M.coller(c, rgb, b, im, (0, y0 - 0.03, 0.27 + s * 0.17), (0, 0, -s), (0, 1, 0), 0.34, 0.34 * im.height / im.width, alpha=0.9 * (c.N[..., 0] * s > 0.35))
    rgb = M.mel(rgb, M.coul("#4b3a22"), marche(0.13, 0.03, np.hypot(c.x, c.z + 0.52)) * (c.y > y0) * 0.55 * bruit(c.P, 7, 629, 3))
    return M.ombre(c, rgb), np.full(c.x.shape, 0.62)


def oeil(c):
    """Fenêtre de la tête chercheuse : verre fumé, cerclage."""
    r = np.hypot(c.x, c.y - AXE[c.p["quoi"]])
    R = r.max()
    rgb = M.coul("#1c2a33") + (np.exp(-((c.x * 0.6 + (c.y - AXE[c.p["quoi"]]) - R * 0.45) / (R * 0.16)) ** 2) * 0.55)[..., None] * M.coul("#bcd6de")
    rgb = M.mel(rgb, M.coul("#8d9190"), marche(R * 0.90, R * 0.95, r))
    return rgb, np.full(r.shape, 0.9)


def tete(c):
    rgb = M.coul("#b9bab0") * M.grain(c, "Metal041B", 0.8, 0.4)[..., None]
    k = np.exp(-(np.minimum(np.abs(c.z + 1.44), np.abs(c.z + 1.30)) / 0.006) ** 2)
    return M.ombre(c, rgb * (1 - 0.5 * k)[..., None]), np.full(c.x.shape, 0.45)


def tube_roquette(c):
    rgb = M.coul("#c4c3b4") * M.grain(c, "Metal041B", 0.6, 0.4)[..., None]
    rgb = M.mel(rgb, BRUN, marche(-0.26, -0.255, c.z) * marche(-0.20, -0.205, c.z))
    return M.ombre(c, M.mel(rgb, M.SUIE, marche(0.35, 0.60, c.z) * 0.7)), np.full(c.x.shape, 0.4)


MATIERES = {**H.MATIERES,
            "bombe": objet(VERT, [(-0.90, -0.82, JAUNE)], (-0.60, 0.42, 0.98), [(-0.02, 0.02, 0.44, "BOMBE 250 KG\nEXPLOSIF", dict(couleur=(214, 172, 60, 255)))]),
            "guidee": objet(SABLE, [(-0.98, -0.92, JAUNE), (0.98, 1.04, BRUN)], (-1.10, -0.60, 0.44, 1.08), [(-0.04, 0.02, 0.50, "BOMBE GUIDÉE\n1 000 KG", {})]),
            "grappe": objet(VERT * 0.92, [(-0.98, -0.90, JAUNE), (-0.84, -0.80, JAUNE)], (-0.72, -0.24, 0.24, 0.72, 1.08), [(-0.48, 0.09, 0.40, "SOUS-MUNITIONS\n72 PIÈCES", dict(couleur=(214, 172, 60, 255)))], True),
            "petite": objet(JAUNE * 0.86, [(-0.02, 0.02, M.coul("#33312a"))], (-0.12, 0.10)),
            "fumigene": objet(M.coul("#a9b0a2"), [(-0.38, -0.28, M.coul("#e6e4d6")), (0.24, 0.30, M.coul("#4c5a3a"))], (-0.44, 0.40), [(0.0, 0.0, 0.40, "FUMIGÈNE\nÉCRAN BLANC", {})]),
            "gaz": objet(M.coul("#4a5236"), [(-0.38, -0.31, M.coul("#a7c23c")), (-0.29, -0.26, M.coul("#a7c23c")), (0.26, 0.30, M.coul("#a7c23c"))], (-0.44, 0.40),
                         [(0.0, 0.0, 0.44, "DANGER\nGAZ TOXIQUE", dict(couleur=(206, 214, 120, 255), triangle=True))]),
            "missile": objet(M.coul("#bfc0b4"), [(-0.78, -0.72, JAUNE), (0.30, 0.36, BRUN)], (-0.86, -0.42, 0.24, 0.72), [(-0.58, 0.0, 0.26, "MISSILE\nAIR-SOL", {})]),
            "reservoir": objet(A.BLEU * 0.94, [(-0.06, -0.045, ROUGE)], (-0.86, -0.40, 0.35, 0.86), [(0.12, 0.0, 0.36, "CARBURANT\n1 100 LITRES", {})]),
            "ogive": objet(M.coul("#6d7440"), [(-0.42, -0.38, JAUNE)], ()), "tube_roquette": tube_roquette, "braise_roquette": M.sombre("#2a1710"),
            "napalm": alu, "oeil": oeil, "tete": tete, "laiton": M.metal("#a98a4e", 0.5, 0.2, tache=0.6), "rail": M.metal("#3a3c3e", 0.4, 0.2, tache=0.4),
            "tole_verte": tole(VERT * 0.95), "tole_grise": tole(GRIS), "tole_blanche": tole(BLANC * 0.9)}


def main():
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else H.ASSETS
    m = modele()
    a = Atlas(m, LARGEUR, 2, hauteur=HAUTEUR)
    print(f"densité {a.densite:.0f} points par bloc", flush=True)
    # chaque objet se cuit seul : les autres, au même endroit, lui feraient de l'ombre
    for n in m.nappes:
        n.p.setdefault("groupe", n.partie)
    img = a.cuire(MATIERES, rayons=20 if "--vite" in sys.argv else 72)
    Image.fromarray(img, "RGBA").save(sortie / "textures/entity/ordnance.png", optimize=True)
    print(f"écart x {budget(m, 1100):.2f}")          # l'avion en porte huit à la fois
    t = geo(m, LARGEUR, HAUTEUR, "Munitions (écrit par modules/monde/outils/aeronefs/munitions.py : ne pas retoucher à la main)")
    (sortie / "geo/ordnance.geo").write_text(t, encoding="utf-8", newline="\n")
    print("ordnance", sum(nombre(m).values()), "faces", nombre(m))


if __name__ == "__main__":
    main()
