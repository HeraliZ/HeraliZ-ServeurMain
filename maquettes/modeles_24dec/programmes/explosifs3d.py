"""
C4 et charge explosive (24/12). Mêmes os, mêmes pivots, même boîte tenue qu'avant (C4Display, ExplosiveChargeFuse, tenue_explosifs.py).
C4 : deux pains sous film kaki, sangles tissées, minuteur durci (écran rouge, interrupteur sous capot rouge, voyant, antenne), détonateurs.
Charge : sac de jute noué, trois boîtes de conserve rouillées tenues au scotch, mèche tressée. Aucun texte.
Collé au mur, +y du modèle sort du mur et +z est en haut : la droite du joueur est -x.
"""
import math

from aides import alea, boulons, cadre, noir, sur
from base import Objet, mat

SEG = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg", 10: "g"}
# chiffres du minuteur (x0, x1, z0, z1) : dizaines à gauche pour celui qui regarde (x grand)
CHIFFRES = {"tens": (-0.72, 0.80, 0.28, 2.28), "ones": (-2.48, -0.96, 0.28, 2.28)}


def c4():
    o = Objet("c4", cote=512, densite=19.0)
    P = o.P

    def film(A, k=0):
        return mat(A, f"film{k}", "film_plastique", ((0.085, 0.102, 0.030), (0.074, 0.090, 0.027))[k])

    def polymere(A):
        return mat(A, "polymere", "polymere", (0.030, 0.032, 0.035), (0.150, 0.152, 0.160), usure=0.8, crasse=0.7, rayures=0.35, poussiere=0.15)

    def gomme(A):
        return mat(A, "gomme", "gomme", (0.016, 0.016, 0.017), (0.075, 0.075, 0.075), 0.6, 0.15)

    def net(A):
        return mat(A, "net", "acier", val=1.15, sat=0.10, rouille=0.04, usure=1.0, usure_c=(0.85, 0.85, 0.83), metal=0.5, rug=0.30, grain=0.30, relief=0.25, crasse=0.7)

    def vis(A):
        return mat(A, "vis", "acier", val=0.9, sat=0.1, rouille=0.05, usure=1.0, crasse=0.6, grain=0.3)

    def nylon(A):
        return mat(A, "nylon", "toile", (0.022, 0.022, 0.021), 0.20, usure=0.7, crasse=0.7, trame=0.45, tache=0.12)

    # ------------------------------------------------------------------------------------------- pains d'explosif
    def pain(k):
        def faire(A, c):
            r = alea("pain", k)
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            m = film(A, k)
            A.boite(c.a, c.b, m, 0.30, 4, "z", bosse=[(1.5, 0.05), (0.5, 0.02)])
            jaune = mat(A, "jaune", "uni", (0.55, 0.36, 0.030), 0.45, crasse=0.6, usure=0.5, usure_c=(0.30, 0.27, 0.12), grain=0.12)
            A.boite((x0 - 0.012, y0 + 0.2, z0 + 0.36), (x1 + 0.012, y1 + 0.012, z0 + 0.78), jaune, 0.10, 3)          # bague jaune : explosif
            for s, z in ((-1, z0), (1, z1)):                                                   # bouts : film plié et scellé
                A.boite((x0 + 0.30, y0 + 0.98, z - 0.07), (x1 - 0.30, y0 + 1.46, z + 0.07), m, 0.07, 4)
                for i in range(5):
                    x = x0 + 0.9 + i * (x1 - x0 - 1.8) / 4 + r.uniform(-0.3, 0.3)
                    for dy in (-0.62, 0.55):
                        q = A.boite((x - 0.09, y0 + 1.2 + dy - 0.36, z - 0.035), (x + 0.09, y0 + 1.2 + dy + 0.36, z + 0.035), m, 0.035, 4)
                        q.rotation_euler = (0, 0, r.uniform(-0.8, 0.8))
            for i in range(9):                                                                 # plis du film sur le dessus
                x, z = r.uniform(x0 + 0.6, x1 - 0.6), r.choice((r.uniform(z0 + 0.5, z0 + 1.6), r.uniform(z1 - 0.8, z1 - 0.4)))
                q = A.boite((x - 0.45, y1 - 0.05, z - 0.03), (x + 0.45, y1 + 0.035, z + 0.03), m, 0.03, 2)
                q.rotation_euler = (0, r.uniform(0, 3.14), 0)
        return faire
    P("pain_0", (-5.4, 0, -3.9), (-0.1, 2.4, 3.9), pain(0), os="bundle", sans=("sangle_0", "sangle_1"))
    P("pain_1", (0.1, 0, -3.9), (5.4, 2.4, 3.9), pain(1), os="bundle", sans=("sangle_0", "sangle_1"))

    def sangle(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        m = nylon(A)
        A.boite((x0, y0, z0), (x1, y1, z1), m, 0.07, 3, "x")
        for z in (z0 + 0.12, z1 - 0.12):                                                       # surpiqûres
            for i in range(26):
                x = x0 + 0.3 + i * (x1 - x0 - 0.6) / 25
                A.boite((x - 0.11, y1 - 0.02, z - 0.025), (x + 0.11, y1 + 0.015, z + 0.025), mat(A, "fil", "uni", (0.085, 0.082, 0.065), 0.8, crasse=0.4), 0.01, 1)
    for k, z0 in enumerate((-2.85, 1.9)):
        P(f"sangle_{k}", (-5.52, -0.10, z0), (5.52, 2.50, z0 + 0.95), sangle, os="bundle", densite={"north": 0.2, "south": 0.2}, faces="north south east west up")

    def boucle(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        m = net(A)
        cadre(A, "up", y1, x0, z0, x1, z1, 0.26, -0.30, 0.0, m, 0.09)
        A.boite((x0 + 0.72, y0, z0 + 0.1), (x0 + 0.98, y1 + 0.02, z1 - 0.1), m, 0.08, 3)
        A.boite((x0 + 0.1, y0, z0 + 0.28), (x1 - 0.1, y1 - 0.14, z1 - 0.28), nylon(A), 0.05, 2)
        A.boite((x1 - 0.62, y0, z0 + 0.22), (x1 + 0.0, y1 + 0.05, z1 - 0.22), m, 0.10, 3)
    P("boucle", (0.6, 2.5, -3.02), (2.5, 2.82, -1.78), boucle, "north south east west up", os="bundle")

    # ------------------------------------------------------------------------------------------- minuteur
    TX, TZ0, TZ1 = 3.3, -1.75, 3.15

    def boitier(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, polymere(A), 0.16, 3)
        for x in (-2.0, -1.0, 0.0, 1.0, 2.0):                                                  # nervures de l'avant et de l'arrière
            for z in (z0, z1):
                A.boite((x - 0.16, y0 + 0.25, z - 0.06), (x + 0.16, y1 - 0.25, z + 0.06), polymere(A), 0.06, 3)
        for x in (x0, x1):
            A.boite((x - 0.05, y0 + 0.35, 0.1), (x + 0.05, y1 - 0.35, 1.4), noir(A), 0.05, 2)
            for z in (-1.1, 2.4):
                A.tete((x, y0 + 0.75, z), "west" if x < 0 else "east", 0.17, vis(A), 0.08, "croix")
    P("boitier", (-TX, 2.4, TZ0), (TX, 3.85, TZ1), boitier, "north south east west", os="timer")

    EX0, EX1, EZ0, EZ1 = -2.80, 1.12, 0.0, 2.56

    def couvercle(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, mat(A, "plaque", "tole_peinte", (0.046, 0.050, 0.044), ecaille=0.45, usure=1.0, rouille=0.0, bosses=0.03, coulures=0.0, crasse=0.7, rayures=0.6), 0.13, 3)
        # écran : creux, verre sombre, segments éteints
        cadre(A, "up", y1, EX0 - 0.26, EZ0 - 0.26, EX1 + 0.26, EZ1 + 0.26, 0.24, -0.2, 0.09, polymere(A), 0.07)
        A.boite((EX0, y1 - 0.2, EZ0), (EX1, y1 + 0.005, EZ1), mat(A, "verre", "ecran_c4", EX0, EX1, EZ0, EZ1, tuple(CHIFFRES.values())), 0.0)
        for x in (x0 + 0.24, x1 - 0.24):
            for z in (z0 + 0.24, z1 - 0.24):
                A.tete((x, y1, z), "up", 0.15, vis(A), 0.07, "croix")
        A.cylindre((2.12, y1 - 0.1, 2.02), (2.12, y1 + 0.10, 2.02), 0.52, net(A), 32, 0.05)              # bague du voyant
        A.boite((1.62, y1 - 0.1, -0.02), (2.62, y1 + 0.05, 1.22), net(A), 0.06, 3)                       # embase de l'interrupteur
        for z in (0.10, 1.10):
            A.tete((2.12, y1 + 0.05, z), "up", 0.08, vis(A), 0.04)
    P("couvercle", (-3.05, 3.85, -1.5), (3.05, 4.15, 2.9), couvercle, "north south east west up", os="timer",
      sans=("capot", "touche_0", "touche_1", "touche_2", "touche_3", "led"))

    def butoir(A, c):
        A.boite(c.a, c.b, gomme(A), 0.20, 4, "y")
        f = "north" if c.a[2] < 0 else "south"
        x = (c.a[0] + c.b[0]) / 2
        for y in (2.9, 3.3, 3.7):
            A.boite((c.a[0] + 0.1, y - 0.05, (c.a[2] if f == "north" else c.b[2]) - 0.02), (c.b[0] - 0.1, y + 0.05, (c.a[2] if f == "north" else c.b[2]) + 0.02), noir(A), 0.02, 1)
        del x
    for k, (x, z) in enumerate(((-3.55, -2.0), (2.75, -2.0), (-3.55, 2.6), (2.75, 2.6))):
        P(f"butoir_{k}", (x, 2.4, z), (x + 0.8, 4.05, z + 0.8), butoir, "north south east west up", os="timer")

    def touche(k):
        def faire(A, c):
            coul = ((0.050, 0.052, 0.055), (0.050, 0.052, 0.055), (0.050, 0.052, 0.055), (0.38, 0.020, 0.012))[k]
            A.boite(c.a, c.b, mat(A, f"touche{k}", "gomme", coul, tuple(min(1, v * 2.6 + 0.03) for v in coul), 0.7, 0.10), 0.13, 4)
            x, z = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
            A.boite((x - 0.20, c.b[1] - 0.02, z - 0.035), (x + 0.20, c.b[1] + 0.012, z + 0.035), mat(A, "trait", "uni", (0.50, 0.50, 0.46), 0.6, crasse=0.4), 0.01, 1)
        return faire
    for k in range(4):
        x = 1.95 - k * 1.30
        P(f"touche_{k}", (x - 0.45, 4.15, -1.12), (x + 0.45, 4.38, -0.55), touche(k), "north south east west up", os="timer")

    def capot(A, c):
        """Capot de sécurité rouge relevé sur l'interrupteur à levier."""
        m = mat(A, "capot", "uni", (0.44, 0.018, 0.010), 0.30, crasse=0.6, usure=0.7, usure_c=(0.72, 0.20, 0.14), grain=0.1, brillant=0.6)
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, m, 0.12, 4)
        A.boite((x0 + 0.16, y1 - 0.03, z0 + 0.15), (x1 - 0.16, y1 + 0.03, z1 - 0.35), m, 0.05, 3)
    P("capot", (1.78, 4.2, 0.08), (2.46, 4.72, 1.12), capot, "north south east west up", os="timer", rot=(-14, 0, 0), pivot=(2.12, 4.2, 1.12))

    def antenne_pied(A, c):
        x, z = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
        A.cylindre((x, c.a[1], z), (x, c.b[1], z), 0.33, net(A), 6, 0.04)
    AX, AZ = -2.62, 3.42
    P("antenne_pied", (AX - 0.33, 3.0, AZ - 0.33), (AX + 0.33, 3.45, AZ + 0.33), antenne_pied, "north south east west up", os="timer")

    def antenne(A, c):
        x, z = AX, AZ
        A.cylindre((x, c.a[1], z), (x, c.b[1], z), 0.19, gomme(A), 24, 0.05)
        for y in (3.75, 4.05, 4.35):
            A.cylindre((x, y, z), (x, y + 0.1, z), 0.205, gomme(A), 24, 0.03)
        A.cylindre((x, c.b[1] - 0.28, z), (x, c.b[1], z), 0.20, mat(A, "bout", "uni", (0.50, 0.020, 0.012), 0.35, crasse=0.5, usure=0.5, usure_c=(0.75, 0.2, 0.14)), 24, 0.06)
    P("antenne", (AX - 0.19, 3.45, AZ - 0.19), (AX + 0.19, 5.75, AZ + 0.19), antenne, "north south east west up", os="timer")

    def led(A, c):
        m = mat(A, "led", "voyant_dessus", 2.12, 2.02, 0.40)
        A.boite(c.a, c.b, m, 0.12, 4)
    P("led", (1.75, 4.2, 1.65), (2.49, 4.52, 2.39), led, "north south east west up", os="led", lumineux=True)

    # chiffres : peints au montage (image_chiffre), une plaque par chiffre, juste au-dessus du verre
    for n, (x0, x1, z0, z1) in CHIFFRES.items():
        for k in range(11):
            P(f"{n}_{k}", (x0, 4.19, z0), (x1, 4.19, z1), None, "up", os=f"{n}_{k}", lumineux=True, ajour=True, pareil=None if n == "tens" else f"tens_{k}")

    # ------------------------------------------------------------------------------------------- détonateurs et fils
    FILS = {"rouge": (0.42, 0.020, 0.012), "bleu": (0.018, 0.075, 0.36), "jaune": (0.60, 0.34, 0.020)}

    def fil(A, coul):
        return mat(A, "fil_" + coul, "uni", FILS[coul], 0.35, crasse=0.6, distance=0.4, usure=0.2, usure_c=tuple(min(1, v * 1.6 + 0.1) for v in FILS[coul]), brillant=0.5)

    def deto(s):
        def faire(A):
            x, y = s * 4.35, 2.72
            alu = mat(A, "alu", "acier", val=1.5, sat=0.05, rouille=0.0, usure=0.8, usure_c=(0.9, 0.9, 0.9), metal=0.5, rug=0.28, grain=0.25, relief=0.2, crasse=0.75)
            A.cylindre((x, y, -1.55), (x, y, 1.55), 0.30, alu, 28, 0.05)
            for z in (-1.1, -0.95, 1.15, 1.3):
                A.cylindre((x, y, z - 0.03), (x, y, z + 0.03), 0.285, noir(A), 28)
                A.cylindre((x, y, z + 0.03), (x, y, z + 0.09), 0.315, alu, 28, 0.02)
            A.cylindre((x, y, 1.5), (x, y, 1.72), 0.20, gomme(A), 18)
        return faire
    for s, n in ((-1, "o"), (1, "e")):
        o.D(f"deto_{n}", deto(s))
        o.octogone(f"det_{n}", "z", (s * 4.35, 2.72), 0.30, -1.55, 1.70, f"deto_{n}", "north south", os="wiring")

    def cable(coul):
        def faire(A, c):
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            t = [q - p for p, q in zip(c.a, c.b)]
            k = t.index(max(t))
            m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
            p, q = list(m), list(m)
            p[k], q[k] = c.a[k] - 0.05, c.b[k] + 0.05
            A.cylindre(p, q, min(v for i, v in enumerate(t) if i != k) / 2, fil(A, coul), 16)
        return faire
    e = 0.24
    for s, coul in ((-1, "rouge"), (1, "bleu")):
        xa, xb = sorted((s * 3.3, s * 4.35 + s * e / 2))
        P(f"fil_{coul}_0", (s * 4.35 - e / 2, 2.6, 1.70), (s * 4.35 + e / 2, 2.6 + e, 2.45), cable(coul), "north south east west up", os="wiring", densite={"north": 1, "south": 1})
        P(f"fil_{coul}_1", (xa, 2.6, 2.45 - e / 2), (xb, 2.6 + e, 2.45 + e / 2), cable(coul), "north south up", os="wiring")
    P("fil_jaune_0", (-1.72, 2.5, -2.30), (-1.72 + e, 2.5 + e, -1.70), cable("jaune"), "east west up", os="wiring")
    P("fil_jaune_1", (-4.35, 2.5, -2.30 - e / 2), (-1.72 + e, 2.5 + e, -2.30 + e / 2), cable("jaune"), "north south up", os="wiring")
    P("fil_jaune_2", (-4.35 - e / 2, 2.5, -2.30 - e / 2), (-4.35 + e / 2, 2.5 + e, -1.50), cable("jaune"), "east west up north", os="wiring")
    o.reglage = {"accent": 0.45}
    o.peindre_face = lambda c, f, w, h: image_chiffre(int(c.nom.split("_")[1]), w, h) if c.nom.startswith("tens_") else None
    o.os_geo = [("c4", None, (0, 0, 0), None), ("bundle", "c4", (0, 0, 0), None), ("timer", "c4", (0, 0, 0), None), ("led", "timer", (2.12, 4.35, 2.02), None),
                ("display", "timer", (0, 0, 0), None), ("wiring", "c4", (0, 0, 0), None)] + [(f"{n}_{k}", "display", (0, 0, 0), None) for k in range(11) for n in ("tens", "ones")]
    return o


def image_chiffre(k, w, h):
    """Chiffre à sept segments, lissé : (rvb, opacité). Vu du dessus, le haut du chiffre est vers +z (bas de la photo « up ») : tourné d'un demi-tour."""
    import numpy as np
    from PIL import Image, ImageDraw
    E = 12
    W, H = w * E, h * E
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    e, m, i = W * 0.185, W * 0.07, W * 0.018
    pen = 0.10 * H                                                        # léger italique
    x0, x1, y0, y1, ym = m, W - m - pen * 0.6, H * 0.055, H * 0.945, H / 2

    def pt(x, y):
        return x + pen * 0.6 * (1 - y / H), y

    def hz(y):
        return [pt(x0 + e * 0.34 + i, y), pt(x0 + e * 0.80 + i, y - e / 2), pt(x1 - e * 0.80 - i, y - e / 2), pt(x1 - e * 0.34 - i, y), pt(x1 - e * 0.80 - i, y + e / 2), pt(x0 + e * 0.80 + i, y + e / 2)]

    def vt(x, a, b):
        return [pt(x, a + e * 0.34 + i), pt(x + e / 2, a + e * 0.80 + i), pt(x + e / 2, b - e * 0.80 - i), pt(x, b - e * 0.34 - i), pt(x - e / 2, b - e * 0.80 - i), pt(x - e / 2, a + e * 0.80 + i)]
    F = {"a": hz(y0 + e / 2), "g": hz(ym), "d": hz(y1 - e / 2), "f": vt(x0 + e / 2, y0 + e / 2, ym), "b": vt(x1 - e / 2, y0 + e / 2, ym), "e": vt(x0 + e / 2, ym, y1 - e / 2),
         "c": vt(x1 - e / 2, ym, y1 - e / 2)}
    for s in SEG[k]:
        d.polygon(F[s], fill=255)
    v = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    from PIL import ImageFilter
    v = np.clip(v, 0, 1)
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(W * 0.07)).resize((w, h), Image.LANCZOS), float) / 255 * 0.42
    halo = np.clip(halo, 0, 1) * (1 - v)
    coul = np.array([1.0, 0.24, 0.13]) * v[..., None] + np.array([0.0, 0.30, 0.20]) * np.clip(v - 0.7, 0, 1)[..., None] * 1.6 + np.array([0.62, 0.04, 0.02]) * halo[..., None]
    return coul[::-1, ::-1], (np.maximum(v, halo) > 0.05).astype(float)[::-1, ::-1]


# =============================================================================================== charge explosive
def charge():
    o = Objet("explosive_charge", cote=512, densite=20.0)
    P = o.P

    def jute(A, k=0):
        c = ((0.200, 0.137, 0.076), (0.178, 0.121, 0.066))[k]
        return mat(A, f"jute{k}", "jute_fin", c, plis=0.72, usure=0.95, use_c=1.9, huile=((-2.7, 4.0, -0.4, 1.35), (3.3, 1.2, 1.4, 1.5), (1.2, 2.2, -4.3, 1.45), (-4.6, 1.5, -2.6, 1.3), (4.6, 2.6, -1.2, 1.1)) if k == 0 else ())

    def corde(A):
        return mat(A, "corde", "corde", (0.310, 0.215, 0.115))

    def fil_c(A):
        return mat(A, "fil_c", "uni", (0.115, 0.083, 0.050), 0.95, crasse=0.35, usure=0.4, usure_c=(0.30, 0.23, 0.15))

    def scotch(A):
        return mat(A, "scotch", "scotch")

    def rouille(A, k=0):
        return mat(A, f"conserve{k}", "tole_brute", photo=("Metal041B", "Metal022", "Metal041C")[k], val=(0.95, 0.95, 1.05)[k], sat=(0.85, 0.60, 0.8)[k], echelle=10.0, crasse=0.85, distance=0.9, usure=0.8,
                   relief=0.8, metal=0.35)

    X, Z0, Z1, Y1 = 4.6, -4.35, 1.55, 3.15
    BX, BZ0, BZ1, YH = 3.55, -3.35, 0.65, 4.15                        # dessus du sac

    def sac(A):
        """Sac bien rempli : flancs bombés, couture du fond, pièce rapportée, plis vers le col."""
        r = alea("sac")
        # corps en un seul volume gonflé
        n, m = 200, 46
        pts, fs = [], []
        ph = [r.uniform(0, 6.28) for _ in range(5)]

        def froncis(x):
            """Plis inégaux tirés par la corde du col."""
            x = x + 0.22 * math.sin(1.7 * x + ph[0]) + 0.12 * math.sin(4.1 * x + ph[1])
            return 0.55 * math.sin(6.6 * x + ph[2]) + 0.30 * math.sin(10.3 * x + ph[3]) + 0.25 * math.sin(3.1 * x + ph[4])

        def forme(u, v):
            """u : tour (0..1), v : hauteur (0..1) -> point du sac, en coussin."""
            t = 2 * math.pi * u
            cx, sz = math.cos(t), math.sin(t)
            e = 0.42
            sx = math.copysign(abs(cx) ** e, cx)
            ss = math.copysign(abs(sz) ** e, sz)
            g = (1 - max(0, (v - 0.62) / 0.38) ** 2.2 * 0.30) * (0.955 + 0.045 * math.sin(math.pi * min(1, v / 0.7)))
            y = YH * (v if v < 0.62 else 0.62 + 0.38 * math.sin((v - 0.62) / 0.38 * math.pi / 2))
            x, z = sx * X * g, (Z0 + Z1) / 2 + ss * (Z1 - Z0) / 2 * g
            if sz > 0:                                                                         # côté du col : plis qui montent vers la corde
                w = min(1.0, sz / 0.35) * max(0.0, min(1.0, (v - 0.42) / 0.20)) * max(0.0, min(1.0, (1.0 - v) / 0.10)) * max(0.0, 1 - (abs(x) / (X * 0.97)) ** 6)
                f_ = 0.115 * w * froncis(x)
                y, z = y + 0.75 * f_, z + 0.75 * f_
            return x, y, z
        for j in range(m + 1):
            for i in range(n):
                pts.append(forme(i / n, j / m))
        for j in range(m):
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                fs.append((a, b, b + n, a + n))
        q = A.forme(pts, fs, jute(A), "x", lisse=True)
        # dessus : une pièce cousue sur le corps (grille régulière : pas d'étoile au milieu)
        A.boite((-BX - 0.05, 3.1, BZ0 - 0.10), (BX + 0.05, YH - 0.01, BZ1 + 0.02), jute(A), 0.62, 7, bosse=[(2.4, 0.16), (0.9, 0.07)])
        sub = q.modifiers.new("lisse", "SUBSURF")
        sub.levels = sub.render_levels = 1
        A.bosses(q, [(2.6, 0.34), (0.9, 0.12)], niveaux=0)
        # plis rayonnants vers le col
        # couture des côtés et ourlet du dessus : bourrelet et points espacés à la main
        cz = (Z0 + Z1) / 2
        for s in (-1, 1):
            A.tube([(s * (X - 0.10), 0.1, cz), (s * (X + 0.02), 1.4, cz + 0.05), (s * (X - 0.03), 2.5, cz - 0.04), (s * (X - 0.10), 3.0, cz)], 0.13, jute(A, 1), 12)
            y = 0.35
            while y < 2.85:
                q = A.boite((s * (X + 0.06) - 0.07, y - 0.05, cz - 0.26), (s * (X + 0.06) + 0.07, y + 0.05, cz + 0.26), fil_c(A), 0.045, 3)
                q.rotation_euler = (r.uniform(-0.25, 0.25), 0, 0)
                y += r.uniform(0.34, 0.62)
        # pièce cousue au fil sombre
        px, pz = 2.05, -2.0
        A.boite((px - 1.05, YH - 0.30, pz - 0.95), (px + 1.05, YH + 0.07, pz + 0.95), mat(A, "piece", "jute_fin", (0.092, 0.092, 0.050), plis=0.25, usure=0.9), 0.09, 4)
        for x0_, z0_, x1_, z1_ in ((-0.92, -0.84, 0.92, -0.84), (-0.92, 0.84, 0.92, 0.84), (-0.94, -0.84, -0.94, 0.84), (0.94, -0.84, 0.94, 0.84)):     # gros points inégaux
            t_ = 0.04
            while t_ < 0.97:
                x_, z_ = px + x0_ + (x1_ - x0_) * t_, pz + z0_ + (z1_ - z0_) * t_
                lx, lz = (0.05, 0.15) if z0_ == z1_ else (0.15, 0.05)
                q = A.boite((x_ - lx, YH + 0.03, z_ - lz), (x_ + lx, YH + 0.12, z_ + lz), fil_c(A), 0.04, 3)
                q.rotation_euler = (0, r.uniform(-0.35, 0.35), 0)
                t_ += r.uniform(0.14, 0.24)
        # couture du bas
        A.tube([(-X + 0.3, 0.62, Z0 + 0.02), (-1.5, 0.55, Z0 - 0.04), (1.6, 0.66, Z0 - 0.04), (X - 0.3, 0.58, Z0 + 0.02)], 0.10, jute(A, 1), 12)
        x = -X + 0.5
        while x < X - 0.4:
            q = A.boite((x - 0.05, 0.38, Z0 - 0.10), (x + 0.05, 0.86, Z0 + 0.10), fil_c(A), 0.045, 3)
            q.rotation_euler = (0, 0, r.uniform(0.25, 0.75))
            x += r.uniform(0.36, 0.66)
    o.D("sac", sac)
    k = dict(os="sack", avec=("sac",), devant=1.2)
    cache = ("anse_h", "anse_g", "anse_d", "corde_col", "noeud", "corde_b0", "corde_b1")
    P("sac_corps", (-X, 0, Z0), (X, Y1, Z1), None, "north south east west", **k)
    P("sac_haut", (-BX, YH - 0.02, BZ0), (BX, YH, BZ1), None, "up", sans=cache, **k)
    # quatre pans inclinés (découpés en trapèze) entre les flancs et le dessus
    dy = YH - Y1
    gx, gn, gs = (X - BX) / (2 * X), (BZ0 - Z0) / (Z1 - Z0), (Z1 - BZ1) / (Z1 - Z0)
    DX = ((0, 1), (gx, 1 - gx))
    for n, l_, axe in (("n", BZ0 - Z0, "x"), ("s", Z1 - BZ1, "x"), ("o", X - BX, "z"), ("e", X - BX, "z")):
        L, ang = math.hypot(dy, l_), math.degrees(math.atan2(l_, dy))
        if n == "n":
            P("pan_n", (-X, Y1, Z0), (X, Y1 + L, Z0 + 0.02), None, "north", rot=(ang, 0, 0), pivot=(0, Y1, Z0), ajour=True, sans=cache, decoupe=DX, **k)
        elif n == "s":
            P("pan_s", (-X, Y1, Z1 - 0.02), (X, Y1 + L, Z1), None, "south", rot=(-ang, 0, 0), pivot=(0, Y1, Z1), ajour=True, sans=cache, decoupe=DX, **k)
        elif n == "o":
            P("pan_o", (-X, Y1, Z0), (-X + 0.02, Y1 + L, Z1), None, "west", rot=(0, 0, -ang), pivot=(-X, Y1, 0), ajour=True, sans=cache, decoupe=((0, 1), (gn, 1 - gs)), **k)
        else:
            P("pan_e", (X - 0.02, Y1, Z0), (X, Y1 + L, Z1), None, "east", rot=(0, 0, ang), pivot=(X, Y1, 0), ajour=True, sans=cache, decoupe=((0, 1), (gs, 1 - gn)), **k)
        del axe

    # col du sac, serré par la corde
    CANS = ("conserve_0", "conserve_1", "conserve_2", "tape_0")
    def col(A, c):
        """Toile froncée : une seule nappe à plis inégaux et doux, qui suit le tour du pavé."""
        r = alea("col" + c.nom)
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        ondes = [(k_, r.uniform(0, 6.28), a_) for k_, a_ in ((9, 0.055), (13, 0.045), (22, 0.028), (31, 0.016))]
        n, m = 220, 8
        pts, fs = [], []
        for j in range(m + 1):
            z = z0 - 0.15 + (z1 - z0 + 0.15) * j / m
            for i in range(n):
                t_ = 2 * math.pi * i / n
                co, si = math.cos(t_), math.sin(t_)
                x_, y_ = math.copysign(abs(co) ** 0.22, co) * (rx - 0.04), math.copysign(abs(si) ** 0.22, si) * (ry - 0.04)
                s_ = math.atan2(y_ * rx / ry, x_)                                                 # réparti le long du tour
                q = 1 + sum(a_ * math.sin(k_ * s_ + ph + 0.35 * j / m) for k_, ph, a_ in ondes) - 0.05
                pts.append((cx + x_ * (1 + (q - 1) * 0.6), cy + y_ * q, z))
        for j in range(m):
            for i in range(n):
                a_, b_ = j * n + i, j * n + (i + 1) % n
                fs.append((a_, b_, b_ + n, a_ + n))
        fs.append(tuple(range(m * n, m * n + n)))
        A.forme(pts, fs, jute(A, 1), "z", lisse=True)
    P("col", (-3.5, 0.2, Z1), (3.5, 3.05, 2.55), col, "south east west up", os="sack", sans=("corde_col", "noeud", "corde_b0", "corde_b1") + CANS)
    P("ourlet", (-3.15, 0.35, 2.55), (3.15, 2.85, 3.0), col, "south east west up", os="sack", sans=CANS)

    def tour_corde(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        for z in (z0 + 0.17, z1 - 0.17):
            q = 0.17
            A.tube([(x0 + q, y0 + q, z), (x1 - q, y0 + q, z), (x1 - q, y1 - q, z), (x0 + q, y1 - q, z)], q, corde(A), 12, ferme=True)
        A.boite((x0 + 0.1, y0 + 0.1, z0 + 0.1), (x1 - 0.1, y1 - 0.1, z1 - 0.1), corde(A), 0.02, 1)
    P("corde_col", (-3.66, 0.05, 1.75), (3.66, 3.2, 2.35), tour_corde, "south north east west up", os="sack", densite={"south": 0.4, "north": 0.4})

    def noeud(A, c):
        m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
        for a in (0.0, 1.05, 2.1):
            pts = [(m[0] + 0.36 * math.cos(t) * math.cos(a), m[1] + 0.30 * math.sin(t), m[2] + 0.36 * math.cos(t) * math.sin(a)) for t in [2 * math.pi * i / 14 for i in range(14)]]
            A.tube(pts, 0.16, corde(A), 10, ferme=True)
        A.boite([v + 0.15 for v in c.a], [v - 0.15 for v in c.b], corde(A), 0.2, 4)
    P("noeud", (1.75, 3.05, 1.62), (2.65, 3.75, 2.48), noeud, os="sack", faces="north south east west up")

    def bout(A, c):
        t = [q - p for p, q in zip(c.a, c.b)]
        kx = t.index(max(t))
        m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
        p, q = list(m), list(m)
        p[kx], q[kx] = c.a[kx], c.b[kx]
        A.cylindre(p, q, 0.15, corde(A), 12)
    P("corde_b0", (1.85, 3.2, -0.05), (2.15, 3.5, 1.75), bout, "east west up north", os="sack", rot=(0, 16, 0), pivot=(2.0, 3.3, 1.75), densite={"up": 1})
    P("corde_b1", (2.25, 3.2, 0.35), (2.55, 3.5, 1.75), bout, "east west up north", os="sack", rot=(0, -20, 0), pivot=(2.4, 3.3, 1.75))

    def anse(A, c):
        t = [q - p for p, q in zip(c.a, c.b)]
        kx = t.index(max(t))
        m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
        p, q = list(m), list(m)
        p[kx], q[kx] = c.a[kx], c.b[kx]
        A.cylindre(p, q, 0.20, corde(A), 14)
    P("anse_h", (-2.7, 4.62, -1.7), (1.1, 5.02, -1.3), anse, "north south up down east west", os="strap")
    P("anse_g", (-2.7, 3.7, -1.7), (-2.3, 4.62, -1.3), anse, "north south east west", os="strap")
    P("anse_d", (0.7, 3.7, -1.7), (1.1, 4.62, -1.3), anse, "north south east west", os="strap")

    # ------------------------------------------------------------------------------------------- boîtes de conserve
    BOITES = (((-0.55, 1.75), 1.12, 6.55, 0), ((1.62, 1.58), 0.98, 5.95, 1), ((-2.58, 1.45), 0.90, 5.45, 2))

    def conserve(i):
        (cx, cy), R, z1, k_ = BOITES[i]

        def faire(A):
            m = rouille(A, k_)
            A.cylindre((cx, cy, 2.6), (cx, cy, z1 - 0.06), R * 0.965, m, 48)
            n = 7
            for j in range(n):                                                                 # cannelures
                z = 3.35 + j * (z1 - 0.65 - 3.35) / (n - 1)
                A.cylindre((cx, cy, z - 0.07), (cx, cy, z + 0.07), R * 0.995, m, 48, 0.05)
            pts = lambda r, q=48: [(cx + r * math.cos(2 * math.pi * t / q), cy + r * math.sin(2 * math.pi * t / q)) for t in range(q)]
            A.profil(pts(R), "z", z1 - 0.18, 0.18, m, trous=[pts(R - 0.13)], biseau=0.05)      # bord roulé
            A.cylindre((cx, cy, z1 - 0.2), (cx, cy, z1 - 0.09), R - 0.1, m, 48)
            A.profil(pts(R * 0.62), "z", z1 - 0.10, 0.05, m, trous=[pts(R * 0.54)], biseau=0.02)
            if i:
                A.tete((cx + 0.1, cy, z1 - 0.09), "south", 0.14, mat(A, "soud", "acier", val=1.3, rouille=0.0, usure=1.0), 0.06)
        return faire
    for i, ((cx, cy), R, z1, k_) in enumerate(BOITES):
        o.D(f"conserve_{i}", conserve(i))
        o.octogone(f"boite_{i}", "z", (cx, cy), R, 3.0, z1, f"conserve_{i}", "south", os="cans", sans=("bouchon", "meche", "braise", "tape_0"))

    def tape(A, c):
        """Scotch gris armé, enroulé de travers, bords qui rebiquent."""
        r = alea(c.nom)
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        m = scotch(A)
        A.boite(c.a, c.b, m, 0.28, 4, "x")
        for j in range(4):
            q = A.boite((x0 - 0.01, y0 - 0.01, z0 + 0.08 + j * (z1 - z0 - 0.3) / 3), (x1 + 0.01, y1 + 0.012 * (j + 1), z0 + 0.20 + j * (z1 - z0 - 0.3) / 3), m, 0.28, 3, "x")
            q.rotation_euler = (0, r.uniform(-0.02, 0.02), 0)
    P("tape_0", (-3.62, 0.42, 4.0), (2.72, 2.98, 4.75), tape, "north south east west up", os="cans", densite={"north": 0.5, "south": 0.7})

    # ------------------------------------------------------------------------------------------- mèche (os et places imposés par ExplosiveChargeFuse)
    def bouchon(A, c):
        m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
        A.cylindre((m[0], m[1], c.a[2]), (m[0], m[1], c.b[2]), 0.40, mat(A, "liege", "uni", (0.055, 0.036, 0.020), 0.8, crasse=0.6, usure=0.6, usure_c=(0.16, 0.11, 0.06), grain=0.3), 20, 0.08)
        A.boite(c.a, c.b, mat(A, "liege", "uni", (0.055, 0.036, 0.020)), 0.15, 3)

    def meche(A, c):
        A.boite(c.a, c.b, mat(A, "meche", "tresse", (0.285, 0.205, 0.108), (0.082, 0.058, 0.036)), 0.12, 3, "z")

    def braise(A, c):
        m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
        A.boite(c.a, c.b, mat(A, "braise", "braise", *m), 0.18, 4)
    P("bouchon", (-0.97, 1.33, 6.5), (-0.13, 2.17, 7.0), bouchon, "north south east west up down", os="fuse_root")
    P("meche", (-0.81, 1.49, 6.55), (-0.29, 2.01, 9.95), meche, "east west up down south", os="fuse")
    P("braise", (-0.91, 1.39, 9.5), (-0.19, 2.11, 10.15), braise, os="ember", lumineux=True)
    o.reglage = {"accent": 0.45}
    o.os_geo = [("charge", None, (0, 0, 0), None), ("sack", "charge", (0, 0, 0), None), ("strap", "charge", (0, 0, 0), None), ("cans", "charge", (0, 0, 0), None),
                ("fuse_root", "charge", (-0.55, 1.75, 6.55), (-28, -14, 0)), ("fuse", "fuse_root", (-0.55, 1.75, 6.55), None), ("ember", "fuse_root", (-0.55, 1.75, 9.95), None)]
    return o
