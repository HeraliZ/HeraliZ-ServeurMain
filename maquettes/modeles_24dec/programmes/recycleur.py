"""
Recycleurs (24/12) : la machine du spawn (verte et jaune, en service) et celle de la carte (la même, en version de terrain : sable et orange).
Deux blocs de large, un de profond. Même encombrement, mêmes commandes et même place qu'avant : trémie à droite, moteur et pot à gauche,
pupitre au gros bouton rouge à droite, sortie à volets et bac à gauche (vue de face).
"""
import math

from aides import alea, boulons, cadre, noir, ouies, pt, sur
from base import Objet, mat

VERT, VERT_F = (0.036, 0.112, 0.056), (0.021, 0.062, 0.034)
JAUNE = (0.60, 0.315, 0.012)
SABLE, SABLE_F = (0.340, 0.262, 0.150), (0.205, 0.158, 0.092)
ORANGE = (0.56, 0.135, 0.010)


def recycleur(version):
    carte = version == "carte"
    o = Objet("recycleur_carte" if carte else "recycleur", cote=384)
    P, D = o.P, o.D
    use = 0.72 if carte else 0.40                       # peinture plus abîmée sur la carte

    # ------------------------------------------------------------------------------------------------- matières
    def peint(A, k=0):
        f = (1.0, 0.90, 1.10)[k]
        return mat(A, f"peint{k}", "tole_peinte", tuple(v * f for v in (SABLE if carte else VERT)), ecaille=use, usure=1.0, rouille=0.45 if carte else 0.20,
                   rouille_bas=(1.6, 4.6) if carte else None, sol=(1.5, 5.0), coulures=0.35, bosses=0.16, variation=0.04, crasse=0.8)

    def fonce(A):
        return mat(A, "fonce", "tole_peinte", SABLE_F if carte else VERT_F, ecaille=use, usure=1.0, rouille=0.40 if carte else 0.18, coulures=0.3, bosses=0.12, crasse=0.8)

    def vif(A):
        return mat(A, "vif", "tole_peinte", ORANGE if carte else JAUNE, ecaille=use + 0.15, usure=1.0, rouille=0.35 if carte else 0.15, coulures=0.2, bosses=0.10, crasse=0.75)

    def sombre(A):
        return mat(A, "sombre", "acier", val=0.26, sat=0.25, rouille=0.35 if carte else 0.18, usure=0.9, usure_c=(0.33, 0.33, 0.33), grain=0.5, sol=(0.0, 1.8), metal=0.35)

    def acier(A):
        return mat(A, "acier", "acier", val=0.66 if carte else 0.72, sat=0.2, rouille=0.34 if carte else 0.05, usure=0.9, usure_c=(0.62, 0.62, 0.61), grain=0.45, relief=0.35, metal=0.45, rug=0.42,
                   crasse=0.7)

    def net(A):
        return mat(A, "net", "acier", val=1.05, sat=0.12, rouille=0.08, usure=1.0, usure_c=(0.82, 0.82, 0.80), metal=0.5, rug=0.32, grain=0.35, relief=0.3, crasse=0.7)

    def vis(A):
        return mat(A, "vis", "acier", val=0.95, sat=0.15, rouille=0.25 if carte else 0.10, usure=1.0, crasse=0.6, grain=0.4)

    def gomme(A):
        return mat(A, "gomme", "gomme", (0.013, 0.013, 0.014), (0.060, 0.060, 0.060), 0.5, 0.14)

    def bande(A):
        if carte:
            return mat(A, "bande", "raies", (0.42, 0.022, 0.014), (0.60, 0.575, 0.52), 2.6, 0.75)
        return mat(A, "bande", "raies", (0.64, 0.345, 0.012), (0.018, 0.017, 0.016), 2.6, 0.55)

    def rouge(A):
        return mat(A, "rouge", "uni", (0.46, 0.016, 0.010), 0.32, crasse=0.6, usure=0.6, usure_c=(0.75, 0.22, 0.16), grain=0.12, brillant=0.6)

    # ------------------------------------------------------------------------------------------------- châssis
    def longeron(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        m = sombre(A)
        A.boite((x0, y0, z0), (x1, y0 + 0.38, z1), m, 0.10, 2)
        A.boite((x0, y1 - 0.38, z0), (x1, y1, z1), m, 0.10, 2)
        A.boite((x0 + 0.05, y0 + 0.2, z0 + 0.42), (x1 - 0.05, y1 - 0.2, z1 - 0.42), m, 0.03, 1)
        for x in (x0 + 0.2, 5.4, 10.8, 16.0, 21.2, 26.6, x1 - 0.2):                              # goussets
            A.boite((x - 0.18, y0 + 0.2, z0 + 0.05), (x + 0.18, y1 - 0.2, z1 - 0.05), m, 0.05, 2)
        f, z = ("north", z0) if z0 < 8 else ("south", z1)
        boulons(A, f, z, (3.0, 8.1, 13.4, 18.6, 23.9, 29.0), (0.75,), 0.34, vis(A), 0.22, e=-0.42)
    P("longeron_av", (0.5, 0, 2.0), (31.5, 1.5, 4.5), longeron, "north west east up")
    P("longeron_ar", (0.5, 0, 11.75), (31.5, 1.5, 14.25), longeron, "south west east up")

    # ------------------------------------------------------------------------------------------------- caisse
    Zf, Zd, Xo, Xe = 2.75, 13.5, 1.5, 30.5
    MO, ME, MB, MH, MZ = 16.75, 28.75, 3.0, 8.0, 6.75       # bouche de sortie : ouest, est, bas, haut, fond

    def facade(A):
        r = alea(o.nom, "facade")
        # tôles : porte de visite (à droite pour le joueur), panneau au-dessus de la bouche
        A.boite((Xo, 1.5, Zf), (MO - 0.06, 14.5, Zf + 0.5), peint(A), 0.10, 2, "y")
        A.boite((MO + 0.06, MH, Zf), (Xe, 14.5, Zf + 0.5), peint(A, 1), 0.10, 2, "y")
        A.boite((MO + 0.06, 1.5, Zf), (Xe, MB, Zf + 0.5), peint(A, 1), 0.10, 2, "y")
        A.boite((ME, MB, Zf), (Xe, MH, Zf + 0.5), peint(A, 1), 0.10, 2, "y")
        A.boite(*sur("north", Zf, 3.0, 2.35, 15.6, 11.35, -0.1, 0.28), peint(A, 2), 0.20, 4, "y")    # porte en relief
        for y in (3.4, 9.3):                                                                       # gonds, côté extérieur
            A.cylindre(pt("north", Zf, 2.92, y, 0.22), pt("north", Zf, 2.92, y + 1.3, 0.22), 0.26, acier(A), 16, 0.03)
        boulons(A, "north", Zf, (3.55, 15.05), (2.9, 10.8), 0.27, vis(A), 0.16, e=0.28)
        # bande d'avertissement vissée en haut
        A.boite(*sur("north", Zf, 3.1, 12.0, 28.9, 13.75, -0.1, 0.24), bande(A), 0.08, 2)
        boulons(A, "north", Zf, (3.65, 12.0, 20.0, 28.35), (12.88,), 0.27, vis(A), 0.16, e=0.24)
        # cadre d'acier de la bouche
        cadre(A, "north", Zf, MO - 0.15, MB - 0.45, ME + 0.55, MH + 0.55, 0.62, -0.1, 0.34, acier(A), 0.14)
        boulons(A, "north", Zf, (MO + 0.16, 20.3, 25.2, ME + 0.24), (MH + 0.24,), 0.22, vis(A), 0.14, e=0.34)
        boulons(A, "north", Zf, (MO + 0.16, ME + 0.24), (5.4,), 0.22, vis(A), 0.14, e=0.34)
        # flèches de recyclage au pochoir
        cx, cy, R = 23.1, 10.15, 1.62
        blanc = mat(A, "pochoir", "tole_peinte", (0.050, 0.040, 0.026) if carte else (0.52, 0.53, 0.47), ecaille=0.75, usure=0.3, rouille=0.0, coulures=0.1, bosses=0.0, crasse=0.4)
        for k in range(3):
            def p(a, q):
                t = math.radians(90 + 120 * k + a)
                return cx + q * math.cos(t), cy - 0.12 + q * math.sin(t)
            (ax, ay), (bx, by) = p(0, R), p(-120, R)
            ux, uy = bx - ax, by - ay
            L = math.hypot(ux, uy)
            ux, uy = ux / L, uy / L
            vx, vy = -uy, ux
            q = lambda t, s: (ax + ux * t * L + vx * s, ay + uy * t * L + vy * s)
            A.profil([q(0.20, -0.33), q(0.66, -0.33), q(0.66, -0.72), q(0.98, 0.0), q(0.66, 0.72), q(0.66, 0.33), q(0.20, 0.33)], "z", Zf - 0.025, 0.03, blanc, biseau=0.005)
        # soudures et coutures
        A.cordon((MO, 1.7, Zf), (MO, MB - 0.5, Zf), 0.13, acier(A))
        A.cordon((MO, MH + 0.6, Zf), (MO, 11.9, Zf), 0.13, acier(A))
        for x in (Xo + 1.6, Xe - 1.6):
            A.cordon((x, 1.6, Zf), (x, 2.4, Zf), 0.10, acier(A))
        del r
    D("facade", facade)

    def arriere(A):
        A.boite((Xo, 1.5, Zd - 0.5), (15.9, 14.5, Zd), peint(A, 1), 0.10, 2, "y")
        A.boite((16.1, 1.5, Zd - 0.5), (Xe, 14.5, Zd), peint(A), 0.10, 2, "y")
        for x0, x1 in ((3.2, 14.8), (17.2, 28.8)):
            A.boite(*sur("south", Zd, x0, 2.6, x1, 13.4, -0.1, 0.24), peint(A, 2), 0.18, 4, "y")
            boulons(A, "south", Zd, (x0 + 0.55, x1 - 0.55), (3.15, 8.0, 12.85), 0.27, vis(A), 0.16, e=0.24)
            ouies(A, "south", Zd + 0.24, x0 + 1.6, x1 - 1.6, [8.6 + 0.95 * k for k in range(4)], fonce(A), noir(A))
        for x, c in ((8.6, (0.022, 0.022, 0.024)), (9.7, (0.33, 0.028, 0.014)), (10.6, (0.022, 0.022, 0.024))):         # tuyaux hydrauliques
            A.tube([(x, 7.6, Zd + 0.1), (x, 7.0, Zd + 0.5), (x + 0.6, 5.2, Zd + 0.52), (x + 1.6, 3.9, Zd + 0.5), (x + 1.8, 2.9, Zd + 0.2)], 0.34,
                   mat(A, f"tuyau{c[0]}", "uni", c, 0.45, crasse=0.6, usure=0.3, usure_c=(0.12, 0.12, 0.12)), 14)
            A.cylindre((x, 7.75, Zd + 0.0), (x, 7.4, Zd + 0.35), 0.46, net(A), 8)
        A.boite(*sur("south", Zd, 19.4, 4.0, 26.6, 6.6, 0.1, 0.45), sombre(A), 0.12, 3)
        boulons(A, "south", Zd, (20.0, 26.0), (4.5, 6.1), 0.24, vis(A), 0.14, e=0.45)
    D("arriere", arriere)

    def flanc(ouest):
        def faire(A):
            f, x = ("west", Xo) if ouest else ("east", Xe)
            s = 1 if ouest else -1
            A.boite((min(x, x + s * 0.5), 1.5, Zf), (max(x, x + s * 0.5), 14.5, Zd), peint(A, 0 if ouest else 2), 0.10, 2, "y")
            A.boite(*sur(f, x, 4.4, 2.6, 12.0, 13.4, -0.1, 0.22), peint(A, 1), 0.18, 4, "y")
            boulons(A, f, x, (4.95, 11.45), (3.15, 12.85), 0.25, vis(A), 0.15, e=0.22)
        return faire
    D("flanc_o", flanc(True))
    D("flanc_e", flanc(False))
    P("caisson", (Xo, 1.5, Zf), (MO, 14.5, Zd), None, "north south west", avec=("facade", "arriere", "flanc_o"))
    P("sortie_haut", (MO, MH, Zf), (Xe, 14.5, Zd), None, "north south east", avec=("facade", "arriere", "flanc_e"))
    P("sortie_bas", (MO, 1.5, Zf), (Xe, MB, Zd), None, "north south east", avec=("facade", "arriere", "flanc_e"))
    P("sortie_col", (ME, MB, Zf), (Xe, MH, MZ), None, "north east", avec=("facade", "flanc_e"))
    P("sortie_fond", (MO, MB, MZ), (Xe, MH, Zd), None, "south east", avec=("arriere", "flanc_e"))

    def bouche(A):
        """Dedans de la bouche : tôle usée par la ferraille, rouleau d'entraînement au fond."""
        m = mat(A, "dedans", "tole_brute", photo="Metal022", val=0.42, sat=0.7, crasse=0.85, distance=2.4, coulures=0.4, echelle=20.0)
        A.boite((MO - 0.3, MH, Zf + 0.5), (ME + 0.3, MH + 0.3, MZ + 0.3), m, 0)
        A.boite((MO - 0.3, MB - 0.3, Zf + 0.3), (ME + 0.3, MB, MZ + 0.3), m, 0)
        A.boite((MO - 0.3, MB, Zf + 0.5), (MO, MH, MZ + 0.3), m, 0)
        A.boite((ME, MB, Zf + 0.5), (ME + 0.3, MH, MZ + 0.3), m, 0)
        A.boite((MO, MB, MZ), (ME, MH, MZ + 0.3), m, 0)
        A.cylindre((MO, 4.3, MZ - 0.2), (ME, 4.3, MZ - 0.2), 1.0, gomme(A), 32)
        for k in range(9):
            x = MO + 0.7 + k * 1.33
            A.boite((x - 0.12, 3.3, MZ - 1.35), (x + 0.12, 5.35, MZ), acier(A), 0.08, 2)
        for k in range(7):
            A.boite((MO + 0.8 + k * 1.75, 5.9, MZ - 0.35), (MO + 1.7 + k * 1.75, 7.9, MZ + 0.1), sombre(A), 0.12, 2)
    D("bouche", bouche)
    P("b_fond", (MO, MB, MZ - 0.02), (ME, MH, MZ), None, "north", avec=("bouche",), devant=1.5, sans=("volets",), ciel={"north": 1.5})
    P("b_haut", (MO, MH, Zf), (ME, MH, MZ), None, "down", avec=("bouche",), sans=("volets",), ciel={"down": 1.4})
    P("b_bas", (MO, MB, Zf), (ME, MB, MZ), None, "up", avec=("bouche",), sans=("volets",), ciel={"up": 1.4})
    P("b_o", (MO, MB, Zf), (MO, MH, MZ), None, "east", avec=("bouche",), sans=("volets",), ciel={"east": 1.4})
    P("b_e", (ME, MB, Zf), (ME, MH, MZ), None, "west", avec=("bouche",), sans=("volets",), ciel={"west": 1.4})

    def volets(A, c):
        """Lanières de caoutchouc, un peu de travers, usées au bout."""
        r = alea(o.nom, "volets")
        n = 8
        L = (c.b[0] - c.a[0]) / n
        for k in range(n):
            x0 = c.a[0] + k * L
            b = r.uniform(0.0, 0.45)
            q = A.boite((x0 + 0.06, c.a[1] + b, c.a[2] + r.uniform(0, 0.06)), (x0 + L - 0.06, c.b[1] + 0.1, c.b[2]), gomme(A), 0.10, 3, "y")
            q.rotation_euler = (0, r.uniform(-0.05, 0.05), r.uniform(-0.022, 0.022))
        A.boite((c.a[0], c.b[1] - 0.55, c.a[2] - 0.06), (c.b[0], c.b[1], c.b[2]), acier(A), 0.08, 2)
        for k in range(n):
            A.tete((c.a[0] + (k + 0.5) * L, c.b[1] - 0.27, c.a[2] - 0.06), "north", 0.17, vis(A), 0.1)
    P("volets", (MO, 3.9, 3.5), (ME, MH, 3.75), volets, "north", ajour=True, ciel={"north": 1.3})

    # ------------------------------------------------------------------------------------------------- montants d'angle, pont
    def montant(A, c):
        ou, no = c.a[0] < 16, c.a[2] < 8
        A.boite(c.a, c.b, acier(A), 0.14, 3, "y")
        xe, ze = (c.a[0] if ou else c.b[0]), (c.a[2] if no else c.b[2])
        for y in (2.6, 6.2, 9.8, 13.4):
            A.tete(((c.a[0] + c.b[0]) / 2, y, ze), "north" if no else "south", 0.36, vis(A), 0.22, "six")
            A.tete((xe, y, (c.a[2] + c.b[2]) / 2), "west" if ou else "east", 0.36, vis(A), 0.22, "six")
    for k, (x0, z0) in enumerate(((1.0, 2.25), (29.25, 2.25), (1.0, 12.25), (29.25, 12.25))):
        P(f"montant_{k}", (x0, 1.5, z0), (x0 + 1.75, 14.5, z0 + 1.75), montant, "north south west east", sans=("volets",))

    def pont(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, (x1, y1 - 0.05, z1), fonce(A), 0.16, 3)
        larmee = mat(A, "larmee", "tole_brute", photo="DiamondPlate008C", val=0.55, sat=0.35, echelle=11.0, crasse=0.75, distance=1.6, coulures=0.0, relief=1.2, usure=0.4,
                     teinte=(1.0, 0.98, 0.94))
        A.boite((x0 + 0.8, y1 - 0.2, z0 + 0.8), (x1 - 0.8, y1, z1 - 0.8), larmee, 0.05, 2)
        boulons(A, "up", y1, (x0 + 0.42, 8.2, 16.0, 23.8, x1 - 0.42), (z0 + 0.42, z1 - 0.42), 0.26, vis(A), 0.16, e=-0.05)
        boulons(A, "north", z0, (3.6, 11.8, 20.2, 28.4), ((y0 + y1) / 2,), 0.24, vis(A), 0.14)
        boulons(A, "south", z1, (3.6, 11.8, 20.2, 28.4), ((y0 + y1) / 2,), 0.24, vis(A), 0.14)
    P("pont", (0.75, 14.5, 2.0), (31.25, 15.5, 14.25), pont, "north south west east up")

    # ------------------------------------------------------------------------------------------------- pupitre
    BX, BY = 6.4, 7.6

    def pupitre(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, y0, z0 + 0.12), (x1, y1, z1), sombre(A), 0.22, 4)
        A.boite((x0 + 0.42, y0 + 0.42, z0), (x1 - 0.42, y1 - 0.42, z0 + 0.4), mat(A, "facade_p", "tole_peinte", (0.050, 0.053, 0.057), ecaille=0.45, usure=1.0, rouille=0.1,
                bosses=0.05, coulures=0.15, crasse=0.7), 0.10, 3)
        boulons(A, "north", z0, (x0 + 0.86, x1 - 0.86), (y0 + 0.86, y1 - 0.86), 0.22, vis(A), 0.12, "croix")
        for x in (9.1, 10.95):                                                                     # collerettes des voyants
            A.cylindre((x, 9.45, z0 - 0.16), (x, 9.45, z0 + 0.2), 0.86, net(A), 28, 0.07)
        A.cylindre((BX, BY, z0 - 0.06), (BX, BY, z0 + 0.2), 2.0, mat(A, "tour", "tole_peinte", (0.60, 0.33, 0.012), ecaille=0.7, rouille=0.0, bosses=0.0), 40, 0.05)
        A.boite((9.55, 5.0, z0 - 0.14), (11.25, 7.9, z0 + 0.2), net(A), 0.10, 3, "y")                 # guide du levier
        A.boite((10.18, 5.4, z0 - 0.16), (10.62, 7.6, z0 + 0.1), noir(A), 0.03, 1)
        for y in (5.25, 7.68):
            A.tete((9.85, y, z0 - 0.14), "north", 0.12, vis(A), 0.06)
            A.tete((10.95, y, z0 - 0.14), "north", 0.12, vis(A), 0.06)
    P("pupitre", (3.75, 4.5, 1.25), (12.25, 11.0, 2.5), pupitre, "north west east up down", sans=("levier_bras", "levier_boule"))

    def bouton(A):
        A.cylindre((BX, BY, 0.5), (BX, BY, 1.3), 1.5, net(A), 40, 0.14)
        for k in range(20):                                                                         # bague moletée
            t = math.radians(18 * k)
            A.boite((BX + 1.42 * math.cos(t) - 0.09, BY + 1.42 * math.sin(t) - 0.09, 0.62), (BX + 1.42 * math.cos(t) + 0.09, BY + 1.42 * math.sin(t) + 0.09, 1.2), sombre(A), 0.03, 1)
        A.cylindre((BX, BY, -0.05), (BX, BY, 0.6), 1.12, rouge(A), 40, 0.10)
        b = A.tete((BX, BY, -0.05), "north", 1.10, rouge(A), 0.32)
        del b
    D("bouton", bouton)
    o.octogone("collerette", "z", (BX, BY), 1.5, 0.5, 1.25, "bouton", "north")
    o.octogone("bouton_r", "z", (BX, BY), 1.12, -0.25, 0.5, "bouton", "north")

    def bras(A, c):
        A.boite(c.a, c.b, net(A), 0.12, 3, "y")

    def boule(A, c):
        m = [(p + q) / 2 for p, q in zip(c.a, c.b)]
        A.boite(c.a, c.b, rouge(A), 0.34, 5)
        del m
    P("levier_bras", (10.15, 5.6, 0.5), (10.65, 7.6, 1.0), bras, "north south west east", rot=(-45, 0, 0), pivot=(10.4, 5.6, 0.75))
    P("levier_boule", (9.85, 7.4, 0.2), (10.95, 8.5, 1.3), boule, "north south west east up down", rot=(-45, 0, 0), pivot=(10.4, 5.6, 0.75))

    VERTE, AMBRE = (0.10, 0.90, 0.16), (1.0, 0.42, 0.02)

    def lampe(coul, eteint, allume):
        def faire(A, c):
            cx, cy = (c.a[0] + c.b[0]) / 2, (c.a[1] + c.b[1]) / 2
            m = mat(A, c.nom, "verre_lampe", coul, eteint, allume, cx, cy, 0.62, "z", 3.0)
            A.boite(c.a, c.b, m, 0.15, 3)
        return faire
    for n, x, c, e in (("verte", 9.1, VERTE, (0.012, 0.075, 0.020)), ("ambre", 10.95, AMBRE, (0.12, 0.045, 0.006))):
        a, b = (x - 0.56, 8.89, 0.7), (x + 0.56, 10.01, 1.2)
        if carte:
            P(f"voyant_{n}_0", a, b, lampe(c, e, False), "north west east up down", etat="arret")
        P(f"voyant_{n}", a, b, lampe(c, e, True), "north west east up down", lumineux=True, etat="marche" if carte else None)

    def poignee(A, c):
        xm = (c.a[0] + c.b[0]) / 2
        A.tube([(xm, c.a[1] + 0.3, c.b[2] + 0.1), (xm, c.a[1] + 0.3, c.a[2] + 0.3), (xm, c.b[1] - 0.3, c.a[2] + 0.3), (xm, c.b[1] - 0.3, c.b[2] + 0.1)], 0.30, net(A), 16)
        A.boite((c.a[0] + 0.05, c.a[1] + 0.02, c.a[2] + 0.02), (c.b[0] - 0.05, c.b[1] - 0.02, c.a[2] + 0.5), net(A), 0.24, 4, "y")
    P("poignee", (13.55, 5.0, 1.75), (14.3, 8.75, 2.5), poignee, "north west east up down")

    # ------------------------------------------------------------------------------------------------- bac de sortie
    def bac_fond(A, c):
        r = alea(o.nom, "ferraille")
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        t = mat(A, "bac", "tole_brute", photo="Metal022", val=0.72, sat=0.5, crasse=0.8, distance=1.6, echelle=22.0, usure=0.6)
        A.boite(c.a, (x1, y1 - 0.02, z1), t, 0.10, 2)
        # ferraille tombée : écrous, rondelles, chutes de tôle, engrenage
        ms = [net(A), acier(A), sombre(A), mat(A, "rouillee", "tole_brute", photo="Metal041B", val=0.85, sat=0.9, echelle=14.0), mat(A, "cuivre", "uni", (0.50, 0.17, 0.06), 0.35, 0.6, usure=0.7,
              usure_c=(0.85, 0.42, 0.22))]
        for k in range(26):
            x, z = r.uniform(x0 + 1.2, x1 - 1.2), z0 + 0.9 + (z1 - z0 - 1.4) * r.random() ** 0.8
            m = ms[r.randrange(len(ms))]
            g = r.random()
            if g < 0.35:
                q = A.cylindre((x, y1 - 0.05, z), (x, y1 + 0.14, z), r.uniform(0.16, 0.30), m, 6, 0.03)
            elif g < 0.75:
                q = A.boite((x - r.uniform(0.3, 1.0), y1 - 0.02, z - r.uniform(0.12, 0.42)), (x + r.uniform(0.3, 1.0), y1 + r.uniform(0.08, 0.22), z + r.uniform(0.12, 0.42)), m, 0.05, 2)
            else:
                q = A.cylindre((x - 0.5, y1 + 0.12, z), (x + 0.5, y1 + 0.12, z), 0.13, m, 12, 0.03)
            q.rotation_euler[1 if g >= 0.35 and g < 0.75 else 2] += r.uniform(0, 3.1)
        for (gx, gz, R) in ((21.2, 0.9, 0.95), (26.3, 0.2, 0.7)):
            m = net(A)
            A.cylindre((gx, y1 - 0.05, gz), (gx, y1 + 0.25, gz), R * 0.80, m, 28, 0.04)
            A.cylindre((gx, y1 + 0.2, gz), (gx, y1 + 0.27, gz), R * 0.28, noir(A), 18)
            for k in range(12):
                t_ = 2 * math.pi * k / 12
                q = A.boite((gx + R * 0.88 * math.cos(t_) - 0.13, y1 - 0.03, gz + R * 0.88 * math.sin(t_) - 0.10), (gx + R * 0.88 * math.cos(t_) + 0.13, y1 + 0.23, gz + R * 0.88 * math.sin(t_) + 0.10), m, 0.03, 1)
                q.rotation_euler = (0, -t_, 0)
    P("bac_fond", (17.0, 1.0, -1.5), (28.5, 1.75, 2.75), bac_fond, "up", sans=("bac_avant",), ciel={"up": 1.25}, densite={"up": 1.0})

    def rebord(A, c):
        A.boite(c.a, c.b, vif(A), 0.16, 3, "x" if c.b[0] - c.a[0] > 3 else "z")
        if c.b[0] - c.a[0] > 3:
            boulons(A, "north", c.a[2], (c.a[0] + 0.7, (c.a[0] + c.b[0]) / 2, c.b[0] - 0.7), (2.1,), 0.24, vis(A), 0.14)
        else:
            f = "west" if c.a[0] < 20 else "east"
            boulons(A, f, c.a[0] if f == "west" else c.b[0], (0.2, 1.9), (2.1,), 0.22, vis(A), 0.12)
    P("bac_avant", (16.75, 1.0, -1.75), (28.75, 3.25, -1.0), rebord, "north south west east up")
    P("bac_o", (16.75, 1.0, -1.0), (17.5, 3.25, 2.75), rebord, "west east up")
    P("bac_e", (28.0, 1.0, -1.0), (28.75, 3.25, 2.75), rebord, "west east up")

    # ------------------------------------------------------------------------------------------------- trémie
    Y0, NX0, NX1, NZ0, NZ1, L = 16.0, 5.0, 13.0, 5.25, 11.25, 4.6
    dx = L * math.sin(math.radians(22.5))
    HX0, HX1, HZ0, HZ1 = NX0 - dx, NX1 + dx, NZ0 - dx, NZ1 + dx

    def bride(A, c):
        """Bride boulonnée au pied de la trémie et, au milieu, le broyeur : deux arbres à disques dentés."""
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        cadre(A, "up", y1, x0, z0, x1, z1, 1.45, -0.5, 0.0, acier(A), 0.10)
        boulons(A, "up", y1, (x0 + 0.6, x0 + 3.7, x1 - 3.7, x1 - 0.6), (z0 + 0.6, z1 - 0.6), 0.28, vis(A), 0.18)
        A.boite((x0 + 1.3, y0 - 2.6, z0 + 1.3), (x1 - 1.3, y0 - 2.5, z1 - 1.3), noir(A), 0)
        for zc, sens in ((6.55, 1), (9.95, -1)):
            A.cylindre((NX0 - 0.2, 14.9, zc), (NX1 + 0.2, 14.9, zc), 0.72, sombre(A), 20)
            for k in range(8):
                x = NX0 + 0.35 + k * 1.02 + (0.5 if sens < 0 else 0)
                if x > NX1 - 0.2:
                    continue
                A.cylindre((x - 0.2, 14.9, zc), (x + 0.2, 14.9, zc), 1.28, net(A), 24, 0.05)
                for j in range(5):
                    t = 2 * math.pi * (j + 0.31 * k) / 5
                    q = A.boite((x - 0.2, 14.9 + 1.42 * math.sin(t) - 0.24, zc + 1.42 * math.cos(t) - 0.24), (x + 0.2, 14.9 + 1.42 * math.sin(t) + 0.24, zc + 1.42 * math.cos(t) + 0.24), net(A), 0.07, 2)
                    q.rotation_euler = (0.6 - t, 0, 0)
    P("bride", (3.5, 15.5, 3.75), (14.5, Y0, 12.75), bride, "north south west east up", sans=("tremie_n", "tremie_s", "tremie_o", "tremie_e", "col_n", "col_s", "col_o", "col_e", "levre_n",
      "levre_s", "levre_o", "levre_e"), ciel={"up": 1.15}, gain={"up": 0.9})

    def tole_t(f):
        """Tôle en trapèze de la trémie : peinte dehors, acier rayé dedans, deux raidisseurs, soudures aux arêtes."""
        def faire(A, c):
            ns = f in ("north", "south")
            k = 0 if ns else 2
            u0, u1 = c.a[k], c.b[k]
            i0, i1 = (NX0, NX1) if ns else (NZ0, NZ1)
            q0, q1 = (c.a[2], c.b[2]) if ns else (c.a[0], c.b[0])
            y0, y1 = c.a[1], c.b[1]
            dehors = f in ("north", "west")
            pts = [(i0, y0), (i1, y0), (u1, y1), (u0, y1)]
            plan = "z" if ns else "x"
            ep = (q1 - q0) / 2
            m_in = mat(A, "usee", "tole_brute", photo="Metal022", val=0.80, sat=0.45, crasse=0.75, distance=2.2, echelle=18.0, usure=0.6, coulures=0.3)
            A.profil(pts, plan, q0 if dehors else q0 + ep, ep, peint(A, 2), biseau=0.02)
            A.profil(pts, plan, q0 + ep if dehors else q0, ep, m_in, biseau=0.02)
            ext = q0 if dehors else q1
            for t in (0.30, 0.70):                                                                # raidisseurs
                ub, uh = i0 + (i1 - i0) * t, u0 + (u1 - u0) * t
                w = 0.26
                A.profil([(ub - w, y0 + 0.1), (ub + w, y0 + 0.1), (uh + w, y1 - 0.1), (uh - w, y1 - 0.1)], plan, ext - 0.34 if dehors else ext - 0.05, 0.39, peint(A), biseau=0.09)
            for (ua, va), (ub, vb) in (((i0 + 0.05, y0), (u0 + 0.05, y1)), ((i1 - 0.05, y0), (u1 - 0.05, y1))):
                pa, pb = ((ua, va, ext), (ub, vb, ext)) if ns else ((ext, va, ua), (ext, vb, ub))
                A.cordon(pa, pb, 0.10, peint(A, 2))
        return faire
    k = {"ajour": True}
    P("tremie_n", (HX0, Y0, NZ0), (HX1, Y0 + L, NZ0 + 0.25), tole_t("north"), "north south", rot=(-22.5, 0, 0), pivot=(9.0, Y0, NZ0), ciel={"south": 1.35}, **k)
    P("tremie_s", (HX0, Y0, NZ1 - 0.25), (HX1, Y0 + L, NZ1), tole_t("south"), "south north", rot=(22.5, 0, 0), pivot=(9.0, Y0, NZ1), ciel={"north": 1.35}, **k)
    P("tremie_o", (NX0, Y0, HZ0), (NX0 + 0.25, Y0 + L, HZ1), tole_t("west"), "west east", rot=(0, 0, 22.5), pivot=(NX0, Y0, 8.25), ciel={"east": 1.35}, **k)
    P("tremie_e", (NX1 - 0.25, Y0, HZ0), (NX1, Y0 + L, HZ1), tole_t("east"), "east west", rot=(0, 0, -22.5), pivot=(NX1, Y0, 8.25), ciel={"west": 1.35}, **k)

    def col(A, c):
        ns = c.b[0] - c.a[0] > 3
        A.boite(c.a, c.b, peint(A), 0.06, 2)
        if c.nom == "col_n":
            A.boite((c.a[0] + 0.5, c.a[1] + 0.14, c.a[2] - 0.06), (c.b[0] - 0.5, c.b[1] - 0.12, c.a[2] + 0.1), bande(A), 0.04, 2)
        f = {"n": "north", "s": "south", "o": "west", "e": "east"}[c.nom[-1]]
        plan = {"north": c.a[2], "south": c.b[2], "west": c.a[0], "east": c.b[0]}[f]
        us = (c.a[0] + 0.28, c.b[0] - 0.28) if ns else (c.a[2] + 0.6, c.b[2] - 0.6)
        boulons(A, f, plan, us, ((c.a[1] + c.b[1]) / 2,), 0.20, vis(A), 0.12)
    CX0, CX1, CZ0, CZ1, CY0, CY1 = 3.0, 15.0, 3.25, 13.25, 19.75, 21.5
    P("col_n", (CX0, CY0, CZ0), (CX1, CY1, CZ0 + 0.5), col, "north south west east down")
    P("col_s", (CX0, CY0, CZ1 - 0.5), (CX1, CY1, CZ1), col, "north south west east down")
    P("col_o", (CX0, CY0, CZ0 + 0.5), (CX0 + 0.5, CY1, CZ1 - 0.5), col, "west east down")
    P("col_e", (CX1 - 0.5, CY0, CZ0 + 0.5), (CX1, CY1, CZ1 - 0.5), col, "west east down")

    def levre(A, c):
        A.boite(c.a, c.b, vif(A), 0.18, 4, "x" if c.b[0] - c.a[0] > 3 else "z")
        if c.b[0] - c.a[0] > 3:
            boulons(A, "up", c.b[1], (c.a[0] + 0.75, (c.a[0] + c.b[0]) / 2, c.b[0] - 0.75), ((c.a[2] + c.b[2]) / 2,), 0.27, vis(A), 0.16)
        else:
            boulons(A, "up", c.b[1], ((c.a[0] + c.b[0]) / 2,), (6.4, 10.1), 0.27, vis(A), 0.16)
    P("levre_n", (2.25, 21.5, 2.5), (15.75, 22.25, 4.0), levre)
    P("levre_s", (2.25, 21.5, 12.5), (15.75, 22.25, 14.0), levre)
    P("levre_o", (2.25, 21.5, 4.0), (3.75, 22.25, 12.5), levre, "west east up down")
    P("levre_e", (14.25, 21.5, 4.0), (15.75, 22.25, 12.5), levre, "west east up down")

    # ------------------------------------------------------------------------------------------------- moteur
    MX0, MX1, MZ0, MZ1, MY0, MY1 = 17.5, 29.5, 4.25, 12.5, 15.5, 20.25

    def moteur(A, c):
        A.boite(c.a, c.b, peint(A, 1), 0.10, 2, "y")
        ouies(A, "north", MZ0, 18.4, 24.9, [16.5 + 0.92 * k for k in range(4)], fonce(A), noir(A), 0.8, 0.34)
        ouies(A, "south", MZ1, 19.0, 28.0, [16.5 + 0.92 * k for k in range(4)], fonce(A), noir(A), 0.8, 0.34)
        # manomètre
        gx, gy, R = 27.25, 18.0, 1.18
        A.cylindre((gx, gy, MZ0 - 0.38), (gx, gy, MZ0 + 0.1), R, net(A), 40, 0.12)
        A.cylindre((gx, gy, MZ0 - 0.40), (gx, gy, MZ0), R * 0.80, mat(A, "jauge", "jauge", gx, gy, R * 0.80), 40)
        for x in (17.95, 25.4, 29.05):
            for y in (15.95, 19.8):
                A.tete((x, y, MZ0), "north", 0.22, vis(A), 0.14, "six")
        # grille ronde du ventilateur (flanc est)
        zc, yc, R = 8.4, 17.9, 1.95
        A.cylindre((MX1 - 0.4, yc, zc), (MX1 + 0.12, yc, zc), R + 0.22, acier(A), 40, 0.08)
        A.cylindre((MX1 - 0.3, yc, zc), (MX1 + 0.14, yc, zc), R - 0.05, noir(A), 40)
        for r in (0.5, 1.0, 1.5):
            pts = [(MX1 + 0.2, yc + r * math.sin(2 * math.pi * k / 28), zc + r * math.cos(2 * math.pi * k / 28)) for k in range(28)]
            A.tube(pts, 0.09, net(A), 8, ferme=True)
        for k in range(4):
            t = math.pi * k / 4
            A.tube([(MX1 + 0.24, yc - R * math.sin(t), zc - R * math.cos(t)), (MX1 + 0.24, yc + R * math.sin(t), zc + R * math.cos(t))], 0.09, net(A), 8)
        A.boite((MX0 - 0.1, 17.2, 7.3), (MX0 + 0.3, 19.3, 9.3), acier(A), 0.10, 3)                   # platine du tuyau (flanc ouest)
        boulons(A, "west", MX0 - 0.1, (7.6, 9.0), (17.5, 19.0), 0.17, vis(A), 0.1)
    P("moteur", (MX0, MY0, MZ0), (MX1, MY1, MZ1), moteur, "north south west east")

    def capot(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, sombre(A), 0.18, 4)
        A.boite((x0 + 0.7, y1 - 0.1, z0 + 0.7), (x1 - 0.7, y1 + 0.1, z1 - 0.7), sombre(A), 0.12, 3)
        for k in range(6):                                                                         # nervures du capot
            A.boite((x0 + 1.4, y1 + 0.02, z0 + 1.3 + k * 1.15), (x0 + 7.6, y1 + 0.22, z0 + 1.75 + k * 1.15), sombre(A), 0.12, 3)
        boulons(A, "up", y1, (x0 + 0.4, 23.5, x1 - 0.4), (z0 + 0.4, z1 - 0.4), 0.24, vis(A), 0.14)
    P("capot", (17.25, MY1, 4.0), (29.75, 21.0, 12.75), capot, "north south west east up")

    def tuyau(A):
        m = mat(A, "gaine_t", "uni", (0.024, 0.024, 0.026), 0.5, crasse=0.6, usure=0.5, usure_c=(0.12, 0.12, 0.12))
        x, z = 16.35, 8.3
        A.tube([(x, 15.3, z), (x, 17.4, z), (x + 0.12, 17.9, z), (x + 0.45, 18.2, z), (18.0, 18.25, z)], 0.46, m, 18)
        A.cylindre((x, 15.4, z), (x, 16.1, z), 0.60, net(A), 6, 0.05)
        A.cylindre((17.05, 18.25, z), (17.5, 18.25, z), 0.60, net(A), 6, 0.05)
    D("tuyau", tuyau)
    P("tuyau_v", (15.85, 15.5, 7.8), (16.85, 18.75, 8.8), None, "north south west east up", avec=("tuyau",))
    P("tuyau_h", (16.85, 17.75, 7.8), (17.5, 18.75, 8.8), None, "north south up down", avec=("tuyau",))

    EX, EZ = 27.1, 10.4

    def pot(A):
        m = mat(A, "tube_pot", "acier", val=0.85, sat=0.5, rouille=0.45, usure=0.8, grain=0.7, metal=0.45, rug=0.4, teinte=(1.0, 0.93, 0.84))
        A.cylindre((EX, 21.0, EZ), (EX, 25.0, EZ), 0.85, m, 32)
        A.cylindre((EX, 24.7, EZ), (EX, 25.02, EZ), 0.68, noir(A), 28)
        for y in (21.75, 24.35):
            A.cylindre((EX, y, EZ), (EX, y + 0.3, EZ), 0.98, net(A), 32, 0.06)
    D("pot", pot)
    o.octogone("pot_t", "y", (EX, EZ), 0.85, 21.0, 25.0, "pot", "up", sans=("clapet",))

    def pare(A):
        """Pare-chaleur percé autour du pot."""
        m = mat(A, "pare", "panneau_perce_rond", EX, EZ)
        A.cylindre((EX, 22.1, EZ), (EX, 24.1, EZ), 1.25, m, 40)
        for y in (22.0, 23.9):
            A.cylindre((EX, y, EZ), (EX, y + 0.24, EZ), 1.31, net(A), 40, 0.05)
    D("pare", pare)
    o.octogone("pare_t", "y", (EX, EZ), 1.25, 22.0, 24.15, "pare", "up", sans=("clapet",))
    P("pot_bride", (25.7, 21.0, 9.0), (28.5, 21.5, 11.8), lambda A, c: (A.boite(c.a, c.b, acier(A), 0.14, 3), boulons(A, "up", c.b[1], (26.1, 28.1), (9.4, 11.4), 0.25, vis(A), 0.16)),
      "north south west east up")
    P("clapet_gond", (EX - 1.25, 24.25, EZ - 0.4), (EX - 0.7, 25.45, EZ + 0.4), lambda A, c: A.boite(c.a, c.b, net(A), 0.10, 3), "north south west east up")
    P("clapet", (EX - 1.1, 25.05, EZ - 1.05), (EX + 1.2, 25.3, EZ + 1.05), lambda A, c: (A.boite(c.a, c.b, acier(A), 0.10, 3), A.cylindre((c.a[0] + 0.12, 25.1, c.a[2] - 0.05), (c.a[0] + 0.12, 25.1,
      c.b[2] + 0.05), 0.2, net(A), 14)), rot=(0, 0, 22.5), pivot=(EX - 1.1, 25.05, EZ), sol=False)

    # ------------------------------------------------------------------------------------------------- volant et courroie (flanc est)
    VY, VZ, VR = 9.25, 8.25, 3.5

    def volant(A):
        m, x1 = sombre(A), 31.75
        A.cylindre((30.6, VY, VZ), (x1 - 0.35, VY, VZ), VR - 0.05, m, 56)
        pts = lambda r, n=56: [(VZ + r * math.cos(2 * math.pi * k / n), VY + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        A.profil(pts(VR), "x", x1 - 0.55, 0.55, vif(A), trous=[pts(VR - 0.62)], biseau=0.10)
        for k in range(5):                                                                         # rayons
            t = 2 * math.pi * k / 5 + 0.3
            q = A.boite((x1 - 0.42, VY - 0.28, VZ + 0.6), (x1 - 0.05, VY + 0.28, VZ + VR - 0.45), vif(A), 0.10, 3, "z")
            import mathutils
            q.matrix_world = mathutils.Matrix.Translation((0, VY, VZ)) @ mathutils.Matrix.Rotation(t, 4, "X") @ mathutils.Matrix.Translation((0, -VY, -VZ)) @ mathutils.Matrix.Translation(q.location)
        A.cylindre((x1 - 0.5, VY, VZ), (x1 + 0.02, VY, VZ), 1.05, vif(A), 36, 0.10)
        A.cylindre((x1 - 0.1, VY, VZ), (x1 + 0.16, VY, VZ), 0.62, net(A), 6, 0.06)
        A.tete((x1 + 0.14, VY, VZ), "east", 0.30, vis(A), 0.16)
        for k in range(5):
            t = 2 * math.pi * k / 5
            A.tete((x1, VY + 0.82 * math.sin(t), VZ + 0.82 * math.cos(t)), "east", 0.14, vis(A), 0.1, "six")
    D("volant", volant)
    o.octogone("volant_r", "x", (VY, VZ), VR, 30.75, 31.75, "volant", "east")

    def carter(A, c):
        A.boite(c.a, c.b, fonce(A), 0.20, 4, "y")
        for y in (3.4, 4.2, 5.0):
            A.boite((c.b[0] - 0.1, y - 0.16, c.a[2] + 0.9), (c.b[0] + 0.02, y + 0.16, c.b[2] - 0.9), noir(A), 0.08, 3)
        for z in (c.a[2] + 0.5, c.b[2] - 0.5):
            A.tete((c.b[0], 2.95, z), "east", 0.24, vis(A), 0.14, "six")
    P("carter", (30.5, 2.25, 5.75), (31.25, 8.0, 10.75), carter, "north south east up")

    # ------------------------------------------------------------------------------------------------- coffret électrique (flanc ouest)
    def coffret(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        g = mat(A, "gris", "tole_peinte", (0.165, 0.175, 0.180), ecaille=use, usure=1.0, rouille=0.35 if carte else 0.15, coulures=0.35, bosses=0.06)
        A.boite((x0 + 0.2, y0, z0), c.b, g, 0.16, 3, "y")
        A.boite((x0, y0 + 0.35, z0 + 0.35), (x0 + 0.5, y1 - 0.35, z1 - 0.35), g, 0.16, 4, "y")
        for y in (y0 + 1.1, y1 - 1.9):
            A.cylindre((x0 + 0.1, y, z0 + 0.42), (x0 + 0.1, y + 0.8, z0 + 0.42), 0.17, net(A), 14, 0.03)
        A.cylindre((x0 - 0.12, 7.6, z1 - 1.1), (x0 + 0.1, 7.6, z1 - 1.1), 0.36, net(A), 24, 0.05)
        A.boite((x0 - 0.16, 7.3, z1 - 1.16), (x0 - 0.05, 7.9, z1 - 1.04), noir(A), 0.02, 1)
        # triangle jaune, éclair noir (danger électrique, sans texte)
        zc, yc, R = (z0 + z1) / 2 - 0.35, 9.15, 1.15
        tri = [(zc + R * math.cos(math.radians(a)), yc - 0.15 + R * math.sin(math.radians(a))) for a in (90, 210, 330)]
        A.profil(tri, "x", x0 - 0.03, 0.04, mat(A, "autocol", "uni", (0.62, 0.36, 0.015), 0.5, crasse=0.5, usure=0.4, usure_c=(0.75, 0.6, 0.35), grain=0.15), biseau=0.008)
        ecl = [(-0.10, 0.52), (0.20, 0.52), (0.06, 0.16), (0.26, 0.16), (-0.10, -0.42), (0.02, -0.02), (-0.20, -0.02)]
        A.profil([(zc + u, yc - 0.12 + v) for u, v in ecl], "x", x0 - 0.045, 0.04, noir(A), biseau=0.004)
        ouies(A, "west", x0, z0 + 1.3, z1 - 1.6, (5.3, 6.1), g, noir(A), 0.7, 0.22)
    P("coffret", (0.25, 4.0, 5.25), (1.5, 11.25, 11.25), coffret, "west north south up")

    def gaine(A, c):
        z = (c.a[2] + c.b[2]) / 2
        A.cylindre((0.9, c.a[1] - 0.1, z), (0.9, c.b[1], z), 0.36, net(A), 20)
        for y in (c.a[1], 12.9):
            A.cylindre((0.9, y, z), (0.9, y + 0.5, z), 0.50, net(A), 6, 0.04)
    P("gaine", (0.5, 11.25, 7.75), (1.5, 14.5, 8.75), gaine, "west north south", ajour=True)

    # ------------------------------------------------------------------------------------------------- ce qui distingue les deux machines
    if not carte:
        FX, FZ = 20.4, 8.4

        def filtre(A):
            """Filtre à air rond à papillon."""
            A.cylindre((FX, 21.0, FZ), (FX, 22.3, FZ), 1.75, sombre(A), 44)
            for k in range(30):
                t = 2 * math.pi * k / 30
                q = A.boite((FX + 1.76 * math.cos(t) - 0.05, 21.15, FZ + 1.76 * math.sin(t) - 0.08), (FX + 1.76 * math.cos(t) + 0.05, 22.1, FZ + 1.76 * math.sin(t) + 0.08), acier(A), 0.02, 1)
                q.rotation_euler = (0, -t, 0)
            A.cylindre((FX, 22.2, FZ), (FX, 22.75, FZ), 1.95, vif(A), 44, 0.14)
            A.cylindre((FX, 22.7, FZ), (FX, 22.95, FZ), 0.42, net(A), 20, 0.05)
            for s in (-1, 1):
                A.boite((FX + s * 0.55 - 0.42, 22.76, FZ - 0.16), (FX + s * 0.55 + 0.42, 22.98, FZ + 0.16), net(A), 0.08, 3)
        D("filtre", filtre)
        o.octogone("filtre_b", "y", (FX, FZ), 1.75, 21.0, 22.25, "filtre")
        o.octogone("filtre_h", "y", (FX, FZ), 1.95, 22.25, 22.75, "filtre", "up")
    else:
        FX, FZ = 20.4, 7.4

        def gyro_pied(A):
            A.cylindre((FX, 21.0, FZ), (FX, 21.75, FZ), 1.5, sombre(A), 40, 0.12)
            for k in range(6):
                t = 2 * math.pi * k / 6 + 0.26
                A.tete((FX + 1.24 * math.cos(t), 21.75, FZ + 1.24 * math.sin(t)), "up", 0.15, vis(A), 0.1)
        D("gyro_pied", gyro_pied)
        o.octogone("gyro_p", "y", (FX, FZ), 1.5, 21.0, 21.75, "gyro_pied", "up")

        def dome(allume):
            def faire(A):
                m = mat(A, f"dome{allume}", "dome_gyro", FX, 22.65, FZ, allume)
                A.cylindre((FX, 21.7, FZ), (FX, 23.55, FZ), 1.12, m, 40, 0.16)
            return faire
        for etat, al in (("arret", False), ("marche", True)):
            D(f"dome_{etat}", dome(al), sans_ombre=True)
            o.octogone(f"gyro_{etat}", "y", (FX, FZ), 1.12, 21.75, 23.55, f"dome_{etat}", "up", etat=etat, lumineux=al)

        def cage(A, c):
            """Cage de fil d'acier autour du dôme (deux plaques croisées, découpées)."""
            ns = c.b[0] - c.a[0] > 1
            u0, u1 = (c.a[0], c.b[0]) if ns else (c.a[2], c.b[2])
            q = lambda u, y: (u, y, (c.a[2] + c.b[2]) / 2) if ns else ((c.a[0] + c.b[0]) / 2, y, u)
            A.tube([q(u0 + 0.14, 21.7), q(u0 + 0.14, 23.5), q(u0 + 0.45, 23.85), q(u1 - 0.45, 23.85), q(u1 - 0.14, 23.5), q(u1 - 0.14, 21.7)], 0.13, net(A), 10)
        for n, a, b, fs in (("cage_x", (FX - 1.5, 21.75, FZ - 0.1), (FX + 1.5, 24.0, FZ + 0.1), "north south"), ("cage_z", (FX - 0.1, 21.75, FZ - 1.5), (FX + 0.1, 24.0, FZ + 1.5), "west east")):
            P(n, a, b, cage, fs, ajour=True)

        def antenne(A):
            A.boite((17.7, 21.0, 11.3), (18.9, 21.6, 12.5), sombre(A), 0.12, 3)
            for k in range(6):
                A.cylindre((18.3, 21.6 + k * 0.2, 11.9), (18.3, 21.72 + k * 0.2, 11.9), 0.34, net(A), 18, 0.03)
            A.cylindre((18.3, 21.6, 11.9), (18.3, 22.9, 11.9), 0.24, gomme(A), 16)
            A.cylindre((18.3, 22.8, 11.9), (18.3, 29.0, 11.9), 0.12, sombre(A), 12)
            A.tete((18.3, 29.1, 11.9), "up", 0.24, gomme(A), 0.24)
        D("antenne", antenne)
        P("ant_pied", (17.7, 21.0, 11.3), (18.9, 21.6, 12.5), None, "north south west east up", avec=("antenne",))
        P("ant_ressort", (17.95, 21.6, 11.55), (18.65, 22.85, 12.25), None, "north south west east up", avec=("antenne",))
        P("ant_brin", (18.18, 22.85, 11.78), (18.42, 29.25, 12.02), None, "north south west east", avec=("antenne",))

        def anneau(A, c):
            x = (c.a[0] + c.b[0]) / 2
            z = (c.a[2] + c.b[2]) / 2
            A.boite((x - 0.55, 15.5, z - 0.12), (x + 0.55, 15.95, z + 0.12), acier(A), 0.05, 2)
            A.tube([(x + 0.5 * math.cos(2 * math.pi * k / 20), 16.35 + 0.5 * math.sin(2 * math.pi * k / 20), z) for k in range(20)], 0.17, net(A), 10, ferme=True)
        for k, (x, z) in enumerate(((2.0, 2.9), (30.0, 2.9), (2.0, 13.4), (30.0, 13.4))):
            P(f"anneau_{k}", (x - 0.7, 15.5, z - 0.15), (x + 0.7, 17.05, z + 0.15), anneau, "north south", ajour=True)

        JX0, JX1, JZ0, JZ1, JH = 3.5, 10.25, 14.0, 16.0, 11.0

        def jerrican(A):
            x0, x1, z0, z1 = JX0, JX1, JZ0, JZ1
            m = mat(A, "kaki", "tole_peinte", (0.070, 0.078, 0.030), ecaille=0.6, usure=1.0, rouille=0.35, coulures=0.3, bosses=0.12, crasse=0.75)
            A.boite((x0, 1.5, z0), (x1, JH, z1), m, 0.42, 5, "y")
            xm, ym = (x0 + x1) / 2, (1.5 + JH) / 2
            for s in (-1, 1):                                                                      # croix emboutie
                q = A.boite((xm - 4.2, ym - 0.34, z1 - 0.2), (xm + 4.2, ym + 0.34, z1 + 0.10), m, 0.14, 4)
                q.rotation_euler = (0, 0, s * 0.92)
            for x in (x0 + 1.5, x0 + 2.6, x0 + 3.7):                                               # trois poignées
                A.boite((x - 0.22, JH - 0.2, z0 + 0.35), (x + 0.22, JH + 0.9, z0 + 0.75), m, 0.10, 3)
                A.boite((x - 0.22, JH - 0.2, z1 - 0.75), (x + 0.22, JH + 0.9, z1 - 0.35), m, 0.10, 3)
                A.boite((x - 0.22, JH + 0.6, z0 + 0.35), (x + 0.22, JH + 1.0, z1 - 0.35), m, 0.14, 4)
            s = mat(A, "sangle", "toile", (0.045, 0.045, 0.032), 0.34, usure=0.6, tache=0.2)
            for y in (3.6, 8.3):
                A.boite((x0 - 0.12, y, z0), (x1 + 0.12, y + 0.85, z1 + 0.14), s, 0.10, 2)
                A.boite((xm - 0.55, y - 0.12, z1 + 0.05), (xm + 0.55, y + 0.97, z1 + 0.22), net(A), 0.08, 3)
        D("jerrican_d", jerrican)
        P("jerrican", (JX0, 1.5, JZ0), (JX1, JH, JZ1), None, "south west east up", avec=("jerrican_d",), devant=0.3)
        P("jerrican_anse", (JX0 + 1.2, JH, JZ0 + 0.3), (JX0 + 4.0, JH + 1.0, JZ1 - 0.3), None, "south north west east up", avec=("jerrican_d",), ajour=True, devant=0.15)
        P("jerrican_bouchon", (JX1 - 2.0, JH, JZ0 + 0.45), (JX1 - 0.9, JH + 0.7, JZ1 - 0.45), lambda A, c: (A.cylindre(((c.a[0] + c.b[0]) / 2, c.a[1] - 0.1, 15.0), ((c.a[0] + c.b[0]) / 2, c.b[1], 15.0),
          0.55, net(A), 8, 0.08)), "south west east up")
    o.reglage = {"degrade": (0.94, 1.05), "accent": 0.5}
    return o
