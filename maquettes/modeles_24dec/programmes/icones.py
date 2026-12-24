"""
Petits objets d'inventaire refaits (24/12) : même objet, mêmes couleurs qu'avant, vrai volume. Chaque icône : une photo de 16 x 16, fond transparent, 64 points.
Kits de réparation (heraliz_usure), bourse et objets de quête (heraliz_quetes). Aucun texte.
"""
import math

import numpy as np

from aides import alea, noir
from base import mat
from facettes import ObjetF

PAS = 24.0
ICONES = ["kit_armurier", "kit_standard", "kit_fortune", "cle_usb", "photo", "echantillon", "colis", "lettre", "cle", "carnet", "registre_marchand", "piece", "document", "plaque", "baguette"]


def icones():
    o = ObjetF("icones", (512, 512), 4.0)

    def incline(A, nom, construire, lacet=-24, tangage=16, roulis=0.0, echelle=1.0, bas=0.0):
        """Construit l'objet autour de (0, 0, 0), le tourne et le pose au milieu de sa case."""
        from mathutils import Euler, Matrix
        avant = set(A.s.collection.objects)
        construire(A)
        x = ICONES.index(nom) * PAS
        M = Matrix.Translation((x, bas, 0)) @ Matrix.Rotation(math.radians(roulis), 4, "Z") @ Matrix.Rotation(math.radians(tangage), 4, "X") @ Matrix.Rotation(math.radians(lacet), 4, "Y") @ Matrix.Scale(echelle, 4)
        for q in set(A.s.collection.objects) - avant:
            q.matrix_world = M @ q.matrix_basis                                   # place propre de la pièce, avant le tour d'ensemble

    # ------------------------------------------------------------------------------------------- mallettes
    def mallette(corps, bord, ferrure, genre):
        def f(A):
            c = mat(A, f"kit_{genre}", "tole_peinte", corps, ecaille=0.45, usure=1.0, rouille=0.2, bosses=0.05, coulures=0.15, crasse=0.7, echelle=16.0)
            b = mat(A, f"kitb_{genre}", "tole_peinte", bord, ecaille=0.35, usure=1.0, rouille=0.1, bosses=0.03, crasse=0.6, echelle=16.0)
            a = mat(A, f"kitf_{genre}", "laiton", usure=0.9, crasse=0.6) if ferrure == "or" else mat(A, f"kitf_{genre}", "acier", val=1.2, sat=0.2, rouille=0.15, usure=1.0)
            A.boite((-6, -4.4, -2.6), (6, 0.9, 2.6), c, 0.45, 5)
            A.boite((-6, 1.15, -2.6), (6, 3.6, 2.6), c, 0.45, 5)
            A.boite((-6.08, 0.75, -2.68), (6.08, 1.3, 2.68), b, 0.12, 3)
            for x in (-3.6, 3.6):
                A.boite((x - 0.62, -4.45, -2.72), (x + 0.62, 3.68, 2.72), {"standard": mat(A, "sangle_j", "toile", (0.62, 0.42, 0.030), 0.55, usure=0.5, trame=0.2), "fortune": mat(A, "scotch_k", "scotch"), "armurier": b}[genre], 0.10, 3, "y")
            if genre == "armurier":
                for x in (-5.4, 5.4):
                    for y in (-3.9, 3.1):
                        A.boite((x - 0.75, y - 0.65, -2.78), (x + 0.75, y + 0.65, 2.78), a, 0.16, 3)
                for k in (-1, 0, 1):                                                           # trois cartouches de laiton, en relief
                    A.cylindre((k * 0.95, -3.4, 2.75), (k * 0.95, -1.7, 2.75), 0.36, a, 18, 0.05)
                    A.cylindre((k * 0.95, -1.75, 2.75), (k * 0.95, -0.8, 2.75), 0.34, mat(A, "cuivre", "uni", (0.52, 0.185, 0.070), 0.30, 0.55, crasse=0.4), 18, r2=0.08)
            A.boite((-0.95, 0.0, 2.55), (0.95, 2.0, 2.98), a, 0.16, 4)
            A.boite((-0.42, 0.35, 2.9), (0.42, 1.1, 3.12), mat(A, "acier_k", "acier", val=1.3, sat=0.1, rouille=0.0), 0.08, 3)
            A.tube([(-2.3, 3.5, 0), (-2.3, 5.2, 0), (-1.8, 5.75, 0), (1.8, 5.75, 0), (2.3, 5.2, 0), (2.3, 3.5, 0)], 0.42, b, 14)
            if genre == "fortune":                                                              # rustine et couture
                A.boite((1.2, -3.6, 2.5), (2.8, -2.2, 2.72), mat(A, "rustine", "tole_peinte", (0.23, 0.20, 0.13), ecaille=0.5, usure=1.0), 0.05, 2, tourne=(0, 0, 0.15))
        return f
    o.D("i_kits", lambda A: [incline(A, n, mallette(*a), echelle=1.02, bas=-0.2) for n, a in (("kit_armurier", ((0.075, 0.095, 0.120), (0.030, 0.036, 0.046), "or", "armurier")), ("kit_standard", ((0.110, 0.190, 0.040), (0.036, 0.060, 0.016), "acier", "standard")),
                                                                                              ("kit_fortune", ((0.260, 0.125, 0.052), (0.080, 0.042, 0.020), "acier", "fortune")))])

    # ------------------------------------------------------------------------------------------- bourse
    def bourse(A):
        cu = mat(A, "cuir", "cuir_vieux", (0.235, 0.098, 0.036))
        co = mat(A, "corde_o", "corde", (0.58, 0.36, 0.085), 0.3)
        from tours import tourne
        n = 90
        prof = [(0.01, -6.3), (2.6, -6.25), (4.6, -5.4), (5.6, -3.8), (5.7, -2.0), (4.9, -0.2), (3.3, 1.6), (1.9, 2.7), (1.75, 3.3), (2.2, 4.0), (3.0, 5.0), (3.3, 5.6)]
        p, f = [], []
        for k, (r, y) in enumerate(prof):
            pli = 0.03 + 0.20 * max(0, min(1, (y - 0.5) / 2.0))
            for i in range(n):
                t = 2 * math.pi * i / n
                q = r * (1 + pli * math.cos(9 * t + 0.4 * math.sin(3 * t)) * (0.6 if r > 2.5 and y < 3 else 1))
                p.append((q * math.cos(t), y + (0.35 * math.cos(9 * t) if y > 4.5 else 0), 0.92 * q * math.sin(t)))
        for k in range(len(prof) - 1):
            f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
        q = A.forme(p, f, cu, "y", lisse=True)
        s = q.modifiers.new("l", "SUBSURF")
        s.levels = s.render_levels = 2
        A.bosses(q, [(2.6, 0.22)], niveaux=0)
        for y in (2.85, 3.25):
            A.tube([(1.98 * math.cos(t), y + 0.08 * math.sin(2 * t), 1.84 * math.sin(t)) for t in [2 * math.pi * i / 40 for i in range(40)]], 0.26, co, 12, ferme=True)
        for s in (1, -1):
            A.tube([(0.6, 3.0, 1.9), (1.2 + 0.7 * s, 2.0, 2.9), (1.5 + 1.3 * s, 0.4, 3.9 - 0.4 * s), (1.4 + 1.6 * s, -0.8, 4.4 - 0.5 * s)], 0.22, co, 12)
        la = mat(A, "or", "laiton", usure=0.9, crasse=0.45, val=1.3)                                # pièce d'or sans dessin, cousue à la place de la lettre
        A.cylindre((-0.9, -2.7, 5.05), (-0.9, -2.75, 5.45), 1.5, la, 40, 0.10)
        q = A.tube([(-0.9 + 1.12 * math.cos(t), -2.73 + 1.12 * math.sin(t), 5.47) for t in [2 * math.pi * i / 40 for i in range(40)]], 0.10, la, 8, ferme=True)
        A.boite((-1.25, -3.1, 5.3), (-0.55, -2.4, 5.56), la, 0.10, 3, tourne=(0, 0, 0.785))
    del bourse                                                       # l'icône d'aujourd'hui (64 points, avec le signe des hérals) est déjà belle : gardée

    def cle_usb(A):
        b = mat(A, "bleu_u", "polymere", (0.040, 0.165, 0.520), (0.25, 0.42, 0.75))
        ac = mat(A, "acier_u", "acier", val=1.5, sat=0.1, rouille=0.0, usure=1.0)
        A.boite((-2.6, -6.0, -0.9), (2.6, 2.4, 0.9), b, 0.55, 6)
        A.boite((-2.0, 2.3, -0.62), (2.0, 6.0, 0.62), ac, 0.10, 3)
        for x in (-0.9, 0.9):
            A.boite((x - 0.45, 4.3, 0.55), (x + 0.45, 5.1, 0.66), noir(A), 0.04, 2)
        A.boite((-1.5, -3.6, 0.85), (1.5, -0.4, 0.98), mat(A, "etiq_u", "uni", (0.66, 0.68, 0.70), 0.5, crasse=0.5), 0.10, 3)
        A.cylindre((0, -5.1, -1.0), (0, -5.1, 1.0), 0.45, noir(A), 20)
        A.cylindre((0, 1.4, 0.85), (0, 1.4, 0.98), 0.3, mat(A, "led_u", "uni", (0.1, 0.9, 0.4), 0.3, crasse=0.0), 16)
    o.D("i_usb", lambda A: incline(A, "cle_usb", cle_usb, -26, 14, -14, 1.0))

    def photo(A):
        A.boite((-5.8, -6.2, -0.12), (5.8, 6.2, 0.12), mat(A, "papier_p", "uni", (0.70, 0.665, 0.575), 0.6, crasse=0.6, usure=0.4, grain=0.06), 0.06, 2)
        A.boite((-4.9, -3.3, 0.1), (4.9, 5.3, 0.15), mat(A, "ciel_p", "uni", (0.200, 0.380, 0.500), 0.35, crasse=0.4), 0.01, 1)
        v = mat(A, "foret_p", "uni", (0.040, 0.175, 0.060), 0.4, crasse=0.4)
        A.profil([(-4.9, -3.3), (4.9, -3.3), (4.9, 0.4), (3.6, 1.6), (2.6, 0.5), (1.3, 2.3), (0.1, 0.7), (-1.4, 2.8), (-2.8, 0.9), (-3.8, 1.9), (-4.9, 0.7)], "z", 0.13, 0.06, v, biseau=0.01)
        A.profil([(-4.9, -3.3), (4.9, -3.3), (4.9, -1.4), (1.5, -0.6), (-2.0, -1.2), (-4.9, -0.5)], "z", 0.17, 0.05, mat(A, "pre_p", "uni", (0.110, 0.260, 0.055), 0.4, crasse=0.3), biseau=0.01)
        A.cylindre((2.7, 3.7, 0.12), (2.7, 3.7, 0.19), 0.95, mat(A, "soleil_p", "uni", (0.90, 0.60, 0.18), 0.4, crasse=0.0), 28)
        A.boite((-5.8, 4.6, 0.12), (-4.2, 6.2, 0.2), mat(A, "scotch_p", "uni", (0.55, 0.50, 0.33), 0.3, crasse=0.3), 0.02, 1, tourne=(0, 0, 0.78))
    o.D("i_photo", lambda A: incline(A, "photo", photo, -18, 12, 5, 1.05))

    def echantillon(A):
        from tours import tourne
        gr = mat(A, "bouchon_e", "polymere", (0.14, 0.155, 0.175), (0.4, 0.42, 0.45))
        A.cylindre((0, 3.6, 0), (0, 6.3, 0), 2.1, gr, 28, 0.25)
        for i in range(14):
            t = 2 * math.pi * i / 14
            A.cylindre((2.08 * math.cos(t), 3.9, 2.08 * math.sin(t)), (2.08 * math.cos(t), 6.0, 2.08 * math.sin(t)), 0.20, gr, 8)
        A.cylindre((0, -0.3, 0), (0, 3.7, 0), 1.75, mat(A, "verre_e", "uni", (0.42, 0.62, 0.68), 0.08, crasse=0.35, brillant=0.9), 40)
        tourne(A, [(1.75, -0.3), (1.75, -4.8), (1.3, -5.9), (0.01, -6.3)], mat(A, "liq_e", "toxique"), 40, (0, 0))
        A.boite((-0.95, -4.2, 1.35), (-0.55, 3.0, 1.62), mat(A, "reflet_e", "uni", (0.80, 0.90, 0.90), 0.2, crasse=0.0), 0.10, 3)
        A.cylindre((0, 1.1, 0), (0, 2.5, 0), 1.80, mat(A, "etiq_e", "uni", (0.66, 0.65, 0.60), 0.6, crasse=0.4), 40)
    o.D("i_ech", lambda A: incline(A, "echantillon", echantillon, 0, 10, -16, 1.0))

    def colis(A):
        c = mat(A, "carton_c", "carton", (0.330, 0.190, 0.085), usure=0.6, taches=0.15)
        A.boite((-5.4, -4.6, -4.2), (5.4, 4.2, 4.2), c, 0.12, 3)
        ru = mat(A, "ruban_c", "scotch", (0.55, 0.46, 0.27))
        A.boite((-1.0, -4.65, -4.26), (1.0, 4.26, 4.26), ru, 0.03, 2)
        A.boite((-5.46, -0.75, -4.26), (5.46, 0.75, 4.26), mat(A, "ficelle", "corde", (0.52, 0.42, 0.24), 0.45), 0.03, 2)
        A.boite((-4.7, -3.9, 4.2), (-1.7, -1.5, 4.3), mat(A, "etiq_c", "uni", (0.70, 0.68, 0.61), 0.6, crasse=0.5), 0.04, 2)
        for k in range(3):
            A.boite((-4.4, -2.1 - k * 0.55, 4.28), (-2.6 + 0.3 * (k % 2), -1.9 - k * 0.55, 4.33), mat(A, "encre", "uni", (0.05, 0.05, 0.055), 0.7, crasse=0.0), 0.01, 1)
    o.D("i_colis", lambda A: incline(A, "colis", colis, -30, 24, 0, 0.98))

    def lettre(A):
        p = mat(A, "papier_l", "uni", (0.70, 0.655, 0.545), 0.65, crasse=0.6, usure=0.5, usure_c=(0.80, 0.77, 0.68), grain=0.07)
        A.boite((-6.6, -4.4, -0.16), (6.6, 4.4, 0.10), p, 0.07, 2)
        A.profil([(-6.5, -4.3), (0, 0.6), (6.5, -4.3)], "z", 0.09, 0.09, p, biseau=0.03)
        A.profil([(-6.5, 4.3), (6.5, 4.3), (0.35, -0.9), (-0.35, -0.9)], "z", 0.16, 0.11, p, biseau=0.04)
        ci = mat(A, "cire", "uni", (0.360, 0.016, 0.014), 0.25, crasse=0.35, usure=0.4, usure_c=(0.6, 0.10, 0.08), brillant=0.6)
        A.forme([((1.35 + 0.16 * math.sin(3 * t + 1) + 0.10 * math.sin(5 * t)) * math.cos(t), -0.6 + (1.35 + 0.16 * math.sin(3 * t + 1)) * math.sin(t), z) for z in (0.2, 0.62) for t in [2 * math.pi * i / 40 for i in range(40)]],
                [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)] + [tuple(range(40, 80))], ci, "x", biseau=0.12)
        A.tube([(0.85 * math.cos(t), -0.6 + 0.85 * math.sin(t), 0.64) for t in [2 * math.pi * i / 30 for i in range(30)]], 0.10, ci, 8, ferme=True)
    o.D("i_lettre", lambda A: incline(A, "lettre", lettre, -20, 14, 6, 1.02))

    def cle(A):
        la = mat(A, "laiton_c", "laiton", usure=0.9, crasse=0.75, val=1.2)
        A.tube([(-3.6 + 2.0 * math.cos(t), 3.6 + 2.0 * math.sin(t), 0) for t in [2 * math.pi * i / 40 for i in range(40)]], 0.62, la, 14, ferme=True)
        d = (0.7071, -0.7071)
        P = lambda s: (-3.6 + d[0] * s, 3.6 + d[1] * s, 0)
        A.cylindre(P(2.3), P(12.6), 0.62, la, 20, 0.08)
        for s, r in ((2.9, 1.0), (3.9, 0.85)):
            A.cylindre(P(s - 0.22), P(s + 0.22), r, la, 24, 0.10)
        for s, L in ((9.6, 2.3), (11.3, 2.9), (12.3, 1.7)):
            a = P(s)
            q = A.boite((a[0] - 0.42, a[1] - 0.02, -0.30), (a[0] + 0.42, a[1] + L, 0.30), la, 0.10, 3)
            q.rotation_euler = (0, 0, -0.7854)
            q.location = (a[0] + 0.7071 * L / 2, a[1] + 0.7071 * L / 2, 0)
    o.D("i_cle", lambda A: incline(A, "cle", cle, -14, 12, 0, 0.98))

    def carnet(A):
        cu = mat(A, "cuir_n", "cuir_vieux", (0.200, 0.080, 0.030))
        pa = mat(A, "pages", "uni", (0.62, 0.57, 0.44), 0.8, crasse=0.5, grain=0.12, grain_t=0.2)
        A.boite((-4.4, -5.9, -1.2), (4.3, 5.9, 1.0), pa, 0.10, 2)
        for z in (-1.5, 1.0):
            A.boite((-4.8, -6.2, z), (4.7, 6.2, z + 0.42), cu, 0.18, 4)
        A.boite((-5.1, -6.2, -1.5), (-4.4, 6.2, 1.42), cu, 0.32, 5)
        A.boite((-1.0, -6.25, -1.55), (-0.2, 6.25, 1.50), mat(A, "cuir_s", "cuir_vieux", (0.110, 0.045, 0.020)), 0.08, 3)
        A.boite((3.2, -0.9, 1.35), (5.3, 0.6, 1.7), cu, 0.16, 4)
        A.cylindre((3.9, -0.15, 1.65), (3.9, -0.15, 1.92), 0.48, mat(A, "or", "laiton", usure=0.9, crasse=0.45, val=1.3), 22, 0.08)
        A.boite((1.6, -7.4, -0.2), (2.3, -5.8, 0.0), mat(A, "marque", "uni", (0.42, 0.03, 0.025), 0.6, crasse=0.4), 0.04, 2)
    o.D("i_carnet", lambda A: incline(A, "carnet", carnet, 24, 14, -4, 1.0))

    def registre(A):
        cu = mat(A, "cuir_r", "cuir_vieux", (0.175, 0.070, 0.028))
        la = mat(A, "or", "laiton", usure=0.9, crasse=0.45, val=1.3)
        pa = mat(A, "pages", "uni", (0.62, 0.57, 0.44), 0.8, crasse=0.5, grain=0.12, grain_t=0.2)
        A.boite((-4.8, -5.8, -1.6), (4.8, 5.8, 1.4), pa, 0.10, 2)
        for z in (-2.0, 1.4):
            A.boite((-5.2, -6.2, z), (5.2, 6.2, z + 0.5), cu, 0.20, 4)
        A.boite((-5.6, -6.2, -2.0), (-4.8, 6.2, 1.9), cu, 0.36, 5)
        for x, y in ((4.4, 5.4), (4.4, -5.4), (-4.2, 5.4), (-4.2, -5.4)):
            A.boite((x - 0.9, y - 0.9, 1.35), (x + 0.9, y + 0.9, 2.02), la, 0.14, 3)
        for y in (3.0, 1.6):
            A.boite((-2.9, y - 0.22, 1.86), (2.9, y + 0.22, 1.98), la, 0.05, 2)
        A.cylindre((2.4, -2.6, 1.8), (2.4, -2.6, 2.5), 2.0, la, 44, 0.14)
        A.tube([(2.4 + 1.5 * math.cos(t), -2.6 + 1.5 * math.sin(t), 2.52) for t in [2 * math.pi * i / 40 for i in range(40)]], 0.12, la, 8, ferme=True)
        A.boite((1.9, -3.1, 2.4), (2.9, -2.1, 2.62), la, 0.12, 3, tourne=(0, 0, 0.785))
    o.D("i_registre", lambda A: incline(A, "registre_marchand", registre, 24, 14, -4, 1.0))

    def piece(A):
        ac = mat(A, "acier_p", "acier", val=1.1, sat=0.25, rouille=0.12, usure=1.0, crasse=0.7)
        n = 8
        pts = []
        for i in range(n):
            t = 2 * math.pi * i / n
            for d, r in ((-0.27, 4.7), (-0.16, 6.3), (0.16, 6.3), (0.27, 4.7)):
                pts.append((r * math.cos(t + d), r * math.sin(t + d)))
        ce = lambda r, k=40: [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)) for i in range(k)]
        A.profil(pts, "z", -1.0, 2.0, ac, trous=[ce(1.5)], biseau=0.16)
        A.profil(ce(3.5), "z", 0.9, 0.7, ac, trous=[ce(1.5)], biseau=0.14)
        for i in range(4):
            t = math.pi / 4 + math.pi * i / 2
            A.tete((2.55 * math.cos(t), 2.55 * math.sin(t), 1.6), "south", 0.50, ac, 0.3, "six")
    o.D("i_piece", lambda A: incline(A, "piece", piece, -26, 16, 8, 1.0))

    def document(A):
        p = mat(A, "papier_d", "uni", (0.70, 0.665, 0.575), 0.65, crasse=0.55, usure=0.5, usure_c=(0.80, 0.77, 0.68), grain=0.07)
        A.boite((-4.6, -6.3, -0.5), (5.4, 5.9, -0.36), p, 0.04, 2, tourne=(0, 0, -0.07))
        A.boite((-5.0, -6.2, -0.10), (5.0, 6.2, 0.08), p, 0.05, 2)
        en = mat(A, "encre", "uni", (0.05, 0.05, 0.055), 0.7, crasse=0.0)
        for k, L in enumerate((7.4, 6.2, 7.0, 5.4, 6.6, 3.0)):
            A.boite((-3.8, 4.5 - k * 1.45, 0.07), (-3.8 + L, 4.95 - k * 1.45, 0.11), en, 0.01, 1)
        ci = mat(A, "cire", "uni", (0.360, 0.016, 0.014), 0.25, crasse=0.35, usure=0.4, usure_c=(0.6, 0.10, 0.08), brillant=0.6)
        A.cylindre((2.7, -4.2, 0.05), (2.7, -4.2, 0.42), 1.35, ci, 36, 0.12)
        A.cylindre((2.7, -4.2, 0.35), (2.7, -4.2, 0.50), 0.85, ci, 36, 0.06)
        A.boite((-4.6, 5.3, 0.05), (-3.9, 7.0, 0.30), mat(A, "trombone", "acier", val=1.3, rouille=0.1), 0.10, 3)
    o.D("i_document", lambda A: incline(A, "document", document, -18, 14, 3, 1.0))

    def plaque_i(A):
        ac = mat(A, "acier_d", "acier", val=1.35, sat=0.15, rouille=0.06, usure=1.0, crasse=0.7)
        c = 1.1
        coin = [(3.6 - c + c * math.cos(t), 3.0 - c + c * math.sin(t)) for t in [math.pi / 2 * i / 6 for i in range(7)]]
        bord = coin + [(-x, y) for x, y in coin[::-1]] + [(-x, -y - 3.2) for x, y in coin] + [(x, -y - 3.2) for x, y in coin[::-1]]
        A.profil(bord, "z", -0.25, 0.5, ac, trous=[[(0.5 * math.cos(2 * math.pi * i / 20), 2.0 + 0.5 * math.sin(2 * math.pi * i / 20)) for i in range(20)]], biseau=0.12)
        A.tube([(0.92 * x, 0.94 * (y + 1.6) - 1.6, 0.26) for x, y in bord], 0.14, ac, 8, ferme=True)
        for k, L in enumerate((4.6, 3.6, 4.2, 2.4)):
            A.boite((-2.5, 0.4 - k * 1.25, 0.2), (-2.5 + L, 0.85 - k * 1.25, 0.36), ac, 0.08, 3)
        for s in (-1, 1):
            for k in range(9):
                t = k / 8
                A.cylindre((s * (0.25 + 4.6 * t ** 1.1), 2.2 + 4.6 * t, 0.1), (s * (0.25 + 4.6 * t ** 1.1) + 0.01, 2.2 + 4.6 * t + 0.01, 0.12), 0.01, ac, 6)
                q = A.tube([(s * (0.25 + 4.6 * t ** 1.1) + 0.32 * math.cos(u), 2.2 + 4.6 * t + 0.32 * math.sin(u), 0.0) for u in [2 * math.pi * i / 16 for i in range(16)]], 0.13, ac, 8, ferme=True)
                del q
    o.D("i_plaque", lambda A: incline(A, "plaque", plaque_i, -20, 12, 0, 1.02, -0.4))

    def baguette(A):
        bo = mat(A, "bois_b", "bois_brut", val=0.95, sat=1.0, teinte=(1.0, 0.74, 0.46), photo="Wood049", echelle=9.0, usure=0.8)
        d = (0.7071, 0.7071)
        P = lambda s: (-5.6 + d[0] * s, -5.6 + d[1] * s, 0)
        A.cylindre(P(0), P(11.6), 0.55, bo, 18, 0.08, r2=0.42)
        la = mat(A, "or", "laiton", usure=0.9, crasse=0.45, val=1.3)
        for s in (0.5, 4.2, 10.8):
            A.cylindre(P(s - 0.25), P(s + 0.25), 0.72, la, 20, 0.08)
        for s in (-1, 1):
            a = P(11.0)
            A.tube([a, (a[0] + 0.2 * s * 3 + 0.8, a[1] - 0.2 * s * 3 + 0.8, 0), (P(14.6)[0] + 0.55 * s, P(14.6)[1] - 0.55 * s, 0)], 0.24, la, 10)
        c = P(13.6)
        r = 1.75
        pts = [(c[0], c[1] + r * 1.35, 0), (c[0], c[1] - r * 1.35, 0)] + [(c[0] + r * math.cos(t), c[1], r * math.sin(t)) for t in [2 * math.pi * i / 6 + 0.3 for i in range(6)]]
        A.forme(pts, [(0, 2 + i, 2 + (i + 1) % 6) for i in range(6)] + [(1, 2 + (i + 1) % 6, 2 + i) for i in range(6)], mat(A, "cristal_v", "uni", (0.42, 0.12, 0.80), 0.10, crasse=0.0, brillant=0.9, usure=0.9, usure_c=(0.85, 0.65, 1.0), lueur=0.35), "x", biseau=0.05)
    o.D("i_baguette", lambda A: incline(A, "baguette", baguette, 0, 0, 0, 0.98))
    G = {"kit_armurier": "i_kits", "kit_standard": "i_kits", "kit_fortune": "i_kits", "cle_usb": "i_usb", "photo": "i_photo", "echantillon": "i_ech", "colis": "i_colis", "lettre": "i_lettre", "cle": "i_cle", "carnet": "i_carnet",
         "registre_marchand": "i_registre", "piece": "i_piece", "document": "i_document", "plaque": "i_plaque", "baguette": "i_baguette"}
    for i, n in enumerate(ICONES):
        x = i * PAS
        o.F(n, [(x - 8, 8, 8), (x - 8, -8, 8), (x + 8, -8, 8), (x + 8, 8, 8)], avec=(G[n],), devant=4.0, ajour=True, sol=False, ciel=1.2)
    o.reglage = {"accent": 0.6, "plancher": 0.18}
    return o
