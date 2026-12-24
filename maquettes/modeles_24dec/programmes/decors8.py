"""
Décors de la carte, objets à pavés (24/12) : barrage routier, banc de parc, sièges de gare, lit de camp, table et chaise de métal, comptoir de caisse, générateur, rayonnage de boutique, pompe à essence.
Mêmes places et mêmes couleurs qu'avant, faces cachées retirées, aucun texte. Devant = nord (-z), comme les modèles d'aujourd'hui.
"""
import math

from aides import alea, boulons, cadre, noir, ouies, pt, sur
from base import Objet, mat

COTES = "north south east west"


# ------------------------------------------------------------------------------------------------- matières communes
def sombre(A):
    """Acier peint en noir bleuté, arêtes au métal."""
    return mat(A, "sombre_d", "peint_rouille", (0.036, 0.039, 0.044), 0.16, crasse=0.55, taille=1.3, usure=0.8, rouille=(0.240, 0.092, 0.030), coeur=(0.110, 0.044, 0.020), coulures=0.4)


def vis(A):
    return mat(A, "vis_d", "acier", val=0.95, sat=0.3, rouille=0.20, usure=1.0, crasse=0.6, grain=0.4)


def plein(m, biseau=0.12, seg=3, fil="x"):
    """Détail d'une pièce simple : le pavé lui-même, arêtes adoucies, dans la matière m(A)."""
    return lambda A, c: A.boite(c.a, c.b, m(A), biseau, seg, fil)


# =============================================================================================== barrage routier
def barrage_routier():
    o = Objet("barrage_routier", cote=96)
    P = o.P

    def raies(A):
        return mat(A, "raies_b", "raies", (0.330, 0.018, 0.012), (0.640, 0.620, 0.560), 4.0, 0.62)

    def planche(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0 - 0.4, y0, z0), (x1 + 0.4, y1, z1), raies(A), 0.16, 3, "x")
        for x in (2.2, 13.7):
            for y in ((y0 + 0.9, y1 - 0.9) if y1 - y0 > 3 else ((y0 + y1) / 2,)):
                A.tete((x, y, z0), "north", 0.38, vis(A), 0.22, "six")
                A.tete((x, y, z1), "south", 0.38, vis(A), 0.22, "six")
    P("haute", (0, 9, 7.0), (16, 12.5, 8.4), planche)
    P("basse", (0, 4, 7.2), (16, 6, 8.2), planche)

    def pied(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite((x0, y0 - 0.5, z0), (x1, y1, z1), sombre(A), 0.20, 4, "y")
        A.boite((x0 - 0.1, y0 - 0.5, z0 - 0.1), (x1 + 0.1, y0 + 0.9, z1 + 0.1), mat(A, "gomme", "gomme"), 0.18, 3)
        for y in (3.4, 9.6):
            A.tete(((x0 + x1) / 2, y, z0), "north", 0.30, vis(A), 0.2, "six")
            A.tete(((x0 + x1) / 2, y, z1), "south", 0.30, vis(A), 0.2, "six")
    P("pied_a", (1.5, 0, 4.0), (2.9, 13, 5.2), pied, COTES, rot=(22.5, 0, 0), pivot=(1.5, 13, 7.7))
    P("pied_b", (1.5, 0, 10.2), (2.9, 13, 11.4), pied, COTES, rot=(-22.5, 0, 0), pivot=(1.5, 13, 7.7), pareil="pied_a", face_de={"north": "south", "south": "north"})
    P("pied_c", (13.0, 0, 4.0), (14.4, 13, 5.2), pied, COTES, rot=(22.5, 0, 0), pivot=(13, 13, 7.7), pareil="pied_a")
    P("pied_d", (13.0, 0, 10.2), (14.4, 13, 11.4), pied, COTES, rot=(-22.5, 0, 0), pivot=(13, 13, 7.7), pareil="pied_a", face_de={"north": "south", "south": "north"})

    def lampe(A, c):
        A.boite((1.5, 12.45, 7.1), (3.5, 13.0, 8.5), sombre(A), 0.12, 3)
        A.boite((1.45, 12.9, 7.05), (3.55, 14.5, 8.55), mat(A, "ambre", "uni", (0.720, 0.330, 0.028), 0.18, crasse=0.45, brillant=0.7, lueur=0.10), 0.34, 5)
        for x in (1.85, 2.3, 2.75, 3.2):                                                         # stries du cabochon
            A.cylindre((x, 13.1, 7.02), (x, 14.2, 7.02), 0.09, mat(A, "ambre", "uni"), 8)
            A.cylindre((x, 13.1, 8.58), (x, 14.2, 8.58), 0.09, mat(A, "ambre", "uni"), 8)
    P("lampe", (1.4, 12.5, 7.0), (3.6, 14.5, 8.6), lampe, "north south east west up")
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== banc de parc
def banc_parc():
    o = Objet("banc_parc", cote=128)
    P = o.P

    def fonte(A):
        return mat(A, "fonte", "peint_rouille", (0.024, 0.030, 0.028), 0.12, crasse=0.5, taille=1.1, usure=0.9, rouille=(0.240, 0.092, 0.030), coeur=(0.110, 0.044, 0.020), coulures=0.3)

    def latte(A, k=0):
        return mat(A, f"latte{k}", "bois_peint", (0.040, 0.105, 0.045), 0.42, echelle=15.0)
    for cote, x in (("g", 1.0), ("d", 13.6)):
        p = {} if cote == "g" else None
        q = lambda n, p=p: {} if p is not None else {"pareil": n + "g"}
        m = {"east": "west", "west": "east"} if cote == "d" else {}

        def jambe(A, c):
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            f = fonte(A)
            A.boite((x0 + 0.1, y0, z0 + 0.1), (x1 - 0.1, y1, z1 - 0.1), f, 0.28, 5, "y")
            A.boite((x0 - 0.05, y0, z0 - 0.05), (x1 + 0.05, y0 + 0.9, z1 + 0.05), f, 0.20, 4)         # sabot
            A.boite((x0 - 0.02, y1 - 1.0, z0 - 0.02), (x1 + 0.02, y1 - 0.3, z1 + 0.02), f, 0.18, 4)   # bague
            for z in (z0 + 0.7,):
                A.tete((x0 - 0.0, y0 + 0.45, z), "west", 0.2, vis(A), 0.12)
        P("av_" + cote, (x, 0, 3.0), (x + 1.4, 7.0, 4.4), jambe, COTES, face_de=m, **q("av_"))
        P("ar_" + cote, (x, 0, 11.0), (x + 1.4, 7.0, 12.4), jambe, COTES, face_de=m, **q("ar_"))
        P("sup_" + cote, (x + 0.05, 5.7, 4.4), (x + 1.35, 7.0, 11.0), plein(fonte, 0.24, 4, "z"), "east west down", face_de=m, **q("sup_"))
        P("mont_" + cote, (x + 0.08, 7.0, 11.4), (x + 1.32, 16.0, 12.8), plein(fonte, 0.30, 5, "y"), "north south east west up", rot=(22.5, 0, 0), pivot=(x, 7, 12), face_de=m, **q("mont_"))
        P("app_" + cote, (x + 0.05, 7.0, 4.0), (x + 1.35, 10.0, 5.0), plein(fonte, 0.26, 4, "y"), COTES, face_de=m, **q("app_"))
        P("bras_" + cote, (x - 0.2, 10.0, 3.6), (x + 1.6, 10.8, 12.0), plein(fonte, 0.30, 5, "z"), "north east west up down", face_de=m, **q("bras_"))

    def planche(k):
        def f(A, c):
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            A.boite(c.a, c.b, latte(A, k), 0.16, 3, "x")
            for x in (1.7, 14.3):
                A.tete((x, y1, (z0 + z1) / 2), "up", 0.26, vis(A), 0.12)
                A.tete((x, (y0 + y1) / 2, z0), "north", 0.26, vis(A), 0.12)
        return f
    for i, z in enumerate((3.4, 6.2, 9.0)):
        P(f"as{i}", (0.5, 7.0, z), (15.5, 7.9, z + 2.4), planche(i), "north south east west up" + (" down" if i == 1 else ""), **({"face_de": {"south": "north"}}))
    for i, y in enumerate((8.5, 11.0, 13.5)):
        P(f"do{i}", (0.5, y, 12.2), (15.5, y + 1.8, 13.1), planche(i), "north south east west up", rot=(22.5, 0, 0), pivot=(8, 7, 12), face_de={"south": "north"})
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== sièges de gare
def siege_gare():
    o = Objet("siege_gare", cote=112)
    P = o.P

    def perfore(A):
        return mat(A, "siege", "peint_rouille", (0.225, 0.262, 0.292), 0.10, crasse=0.55, taille=1.2, usure=0.7, rouille=(0.250, 0.105, 0.040), coeur=(0.120, 0.050, 0.022), coulures=0.3)

    def assise(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, perfore(A), 0.22, 4, "x")
        n = noir(A)
        for i in range(4):
            for j in range(4):
                x, z = x0 + 0.85 + i * 1.03, z0 + 1.05 + j * 1.25
                A.cylindre((x, y1 - 0.05, z), (x, y1 + 0.012, z), 0.24, n, 16)
        A.boite((x0 + 0.05, y0, z0 - 0.06), (x1 - 0.05, y1 + 0.05, z0 + 0.35), perfore(A), 0.18, 4)      # bord roulé

    def dossier(A, c):
        (x0, y0, z0), (x1, y1, z1) = c.a, c.b
        A.boite(c.a, c.b, perfore(A), 0.22, 4, "y")
        n = noir(A)
        for i in range(4):
            for j in range(5):
                x, y = x0 + 0.85 + i * 1.03, y0 + 1.1 + j * 1.25
                A.cylindre((x, y, z0 + 0.05), (x, y, z0 - 0.012), 0.24, n, 16)
                A.cylindre((x, y, z1 - 0.05), (x, y, z1 + 0.012), 0.24, n, 16)
        A.boite((x0 + 0.05, y1 - 0.35, z0 - 0.05), (x1 - 0.05, y1, z1 + 0.05), perfore(A), 0.18, 4)
    for i, x in enumerate((0.3, 5.6, 10.9)):
        k = {} if i == 0 else {"pareil": "assise0"}
        P(f"assise{i}", (x, 7.0, 4.5), (x + 4.8, 7.8, 10.5), assise, "north east west up down", **k)
        k = {} if i == 0 else {"pareil": "dossier0"}
        P(f"dossier{i}", (x, 7.8, 10.5), (x + 4.8, 15.0, 11.3), dossier, "north south east west up", rot=(22.5, 0, 0), pivot=(8, 7.8, 10.9), **k)
    for i, x in enumerate((1.0, 13.0)):
        def pied(A, c):
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            A.boite(c.a, c.b, sombre(A), 0.30, 5, "y")

        def patin(A, c):
            (x0, y0, z0), (x1, y1, z1) = c.a, c.b
            A.boite(c.a, c.b, sombre(A), 0.16, 3)
            boulons(A, "up", y1, (x0 + 0.6, x1 - 0.6), (z0 + 0.6, z1 - 0.6), 0.30, vis(A), 0.2)
        P(f"pied{i}", (x, 0.6, 9.0), (x + 2, 6.0, 11.0), pied, COTES, **({} if i == 0 else {"pareil": "pied0"}))
        P(f"patin{i}", (x - 1, 0.0, 7.0), (x + 3, 0.6, 13.0), patin, "north south east west up", **({} if i == 0 else {"pareil": "patin0"}))
    P("poutre", (0.0, 6.0, 9.4), (16.0, 7.0, 10.6), plein(sombre, 0.16, 3), "north south east west down")
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== lit de camp
def lit_camp():
    o = Objet("lit_camp_militaire", cote=128)
    P = o.P

    def kaki(A):
        return mat(A, "toile_k", "toile", (0.092, 0.108, 0.046), 0.40, usure=0.5, tache=0.35, crasse=0.7, distance=1.8)

    def tube(A):
        return mat(A, "alu_l", "acier", val=0.62, sat=0.35, rouille=0.12, usure=0.9, crasse=0.6)

    def toile(A, c):
        import math as m
        n, k = 30, 60
        p, f = [], []
        for i in range(n + 1):
            for j in range(k + 1):
                u, v = i / n, j / k
                y = 6.95 - 0.34 * m.sin(m.pi * u) * (0.8 + 0.2 * m.cos(6 * m.pi * v)) + 0.05 * m.sin(9 * u + 14 * v)
                p.append((2.0 + 12 * u, y, -6 + 32 * v))
        for i in range(n):
            for j in range(k):
                a = i * (k + 1) + j
                f.append((a, a + 1, a + k + 2, a + k + 1))
        A.forme(p, f, kaki(A), "z", lisse=True)
        A.boite((2.0, 6.0, -6), (14, 6.5, 26), kaki(A), 0.1, 2, "z")
        for z in (-5.6, 25.6):                                                                   # ourlets cousus
            A.boite((2.0, 6.35, z - 0.4), (14.0, 7.0, z + 0.4), kaki(A), 0.2, 4)
        for z in range(-4, 26, 3):                                                               # laçage sur les tubes
            for x in (2.35, 13.65):
                A.tube([(x - 0.5, 7.15, z), (x, 7.05, z + 0.4), (x + 0.5, 6.85, z + 0.8)], 0.10, mat(A, "corde_l", "corde", (0.40, 0.36, 0.24), 0.3), 6)
    P("toile", (2.0, 6.0, -6.0), (14.0, 7.0, 26.0), toile, "north south up down", densite={"down": 0.5, "up": 0.95})

    def rail(A, c):
        x = (c.a[0] + c.b[0]) / 2
        A.cylindre((x, 6.72, -6.12), (x, 6.72, 26.12), 0.36, tube(A), 20)
        for z in (-5.7, 10.0, 25.7):
            A.boite((x - 0.38, 6.3, z - 0.5), (x + 0.38, 7.12, z + 0.5), sombre(A), 0.16, 3)
    P("rail_g", (1.5, 6.0, -6.12), (2.2, 7.4, 26.12), rail, "north south west up east", avec=("toile",), densite={"east": 0.5})
    P("rail_d", (13.8, 6.0, -6.12), (14.5, 7.4, 26.12), rail, "north south west up east", pareil="rail_g", face_de={"east": "west", "west": "east"})
    for i, z in enumerate((-4.5, 9.5, 23.5)):
        for j, x in enumerate((1.6, 13.6)):
            def pied(A, c):
                x_, z_ = (c.a[0] + c.b[0]) / 2, (c.a[2] + c.b[2]) / 2
                A.boite((c.a[0], 0, c.a[2]), (c.b[0], 6.4, c.b[2]), tube(A), 0.24, 4, "y")
                A.boite((c.a[0] - 0.05, 0, c.a[2] - 0.05), (c.b[0] + 0.05, 0.8, c.b[2] + 0.05), mat(A, "gomme", "gomme"), 0.2, 3)
            P(f"p{i}{j}", (x, 0, z), (x + 0.8, 6.0, z + 1.0), pied, COTES, **({} if (i, j) == (0, 0) else {"pareil": "p00"}))

    def oreiller(A, c):
        q = A.boite((3.1, 6.9, -4.9), (12.9, 8.6, -1.1), mat(A, "toile_o", "toile", (0.340, 0.270, 0.150), 0.36, usure=0.5, tache=0.35, crasse=0.7), 0.8, 7, "x", bosse=[(2.2, 0.35), (0.8, 0.10)])
        del q
    P("oreiller", (3.0, 7.0, -5.0), (13.0, 8.6, -1.0), oreiller, "north south east west up", face_de={"west": "east"})

    def couverture(A, c):
        for k in range(3):
            A.boite((2.6, 6.95 + 0.42 * k, 16.1), (13.4, 7.42 + 0.42 * k, 23.9), mat(A, "laine_l", "laine", (0.085, 0.100, 0.052)), 0.20, 5, "x", bosse=[(2.6, 0.14)])
        A.boite((2.55, 7.0, 21.6), (13.45, 8.26, 22.5), mat(A, "bande_lc", "laine", (0.330, 0.320, 0.260)), 0.12, 3)
        A.boite((2.6, 7.6, 15.95), (13.4, 8.2, 16.6), mat(A, "laine_l", "laine"), 0.28, 5)
    P("couverture", (2.5, 7.0, 16.0), (13.5, 8.2, 24.0), couverture, "north south east west up", face_de={"west": "east"})
    o.reglage = {"accent": 0.4}
    return o


# =============================================================================================== table et chaise de métal
def table_metal():
    o = Objet("table_metal", cote=96)
    P = o.P

    def tole(A):
        return mat(A, "tole_t", "peint_rouille", (0.235, 0.255, 0.272), 0.16, crasse=0.6, taille=1.7, usure=0.8, rouille=(0.260, 0.105, 0.038), coeur=(0.125, 0.050, 0.022), coulures=0.3)

    def plateau(A, c):
        t = tole(A)
        A.boite((0.5, 13.6, 1.5), (15.5, 15.6, 14.5), t, 0.30, 5)
        A.boite((1.3, 15.45, 2.3), (14.7, 15.62, 13.7), t, 0.10, 3)                              # dessus embouti
        r = alea("table")
        for _ in range(7):                                                                       # rayures
            x, z, a = r.uniform(3, 13), r.uniform(4, 12), r.uniform(0, 3)
            L = r.uniform(0.6, 1.8)
            A.cylindre((x - L * math.cos(a), 15.62, z - L * math.sin(a)), (x + L * math.cos(a), 15.62, z + L * math.sin(a)), 0.035, vis(A), 6)
        for x in (1.1, 14.9):
            for z in (2.1, 13.9):
                A.tete((x, 15.6, z), "up", 0.28, vis(A), 0.12)
        for x in (4.0, 8.0, 12.0):
            A.tete((x, 14.5, 1.5), "north", 0.2, vis(A), 0.1)
            A.tete((x, 14.5, 14.5), "south", 0.2, vis(A), 0.1)
    P("plateau", (0.5, 13.6, 1.5), (15.5, 15.6, 14.5), plateau, face_de={"south": "north", "west": "east"}, densite={"down": 0.5})
    P("etagere", (1.5, 4.0, 2.5), (14.5, 4.6, 13.5), plein(tole, 0.12, 3), "north south east west up down", face_de={"south": "north", "west": "east"}, densite={"up": 0.8, "down": 0.45})
    for i, (x, z) in enumerate(((1.2, 2.2), (13.3, 2.2), (1.2, 12.3), (13.3, 12.3))):
        def pied(A, c):
            (x0, _, z0), (x1, _, z1) = c.a, c.b
            A.boite((x0, 0, z0), (x1, 13.7, z1), sombre(A), 0.22, 4, "y")
            A.boite((x0 - 0.08, 0, z0 - 0.08), (x1 + 0.08, 0.7, z1 + 0.08), mat(A, "gomme", "gomme"), 0.16, 3)
            A.tete((x0 + 0.75, 12.6, z0), "north", 0.28, vis(A), 0.18, "six")
            A.tete((x0, 12.6, z0 + 0.75), "west", 0.28, vis(A), 0.18, "six")
        P(f"pied{i}", (x, 0, z), (x + 1.5, 13.6, z + 1.5), pied, COTES, face_de={"south": "north", "east": "west"}, **({} if i == 0 else {"pareil": "pied0"}))
    o.reglage = {"accent": 0.45}
    return o


def chaise_metal():
    o = Objet("chaise_metal", cote=96)
    P = o.P

    def vert(A):
        return mat(A, "vert_eau", "peint_rouille", (0.115, 0.285, 0.235), 0.22, crasse=0.6, taille=1.5, usure=0.9, rouille=(0.270, 0.105, 0.036), coeur=(0.125, 0.048, 0.020), coulures=0.4)

    def assise(A, c):
        v = vert(A)
        A.boite((2.5, 7.2, 2.5), (13.5, 9.0, 13.5), v, 0.42, 6)
        q = A.boite((3.5, 8.9, 3.5), (12.5, 9.05, 12.5), v, 0.12, 4)                             # cuvette emboutie
        del q
        for i in range(3):
            A.cylindre((5.6 + 2.4 * i, 8.95, 8.0), (5.6 + 2.4 * i, 9.07, 8.0), 0.42, noir(A), 24)     # trous d'écoulement
        for x in (3.1, 12.9):
            for z in (3.1, 12.9):
                A.tete((x, 9.0, z), "up", 0.24, vis(A), 0.1)
    P("assise", (2.5, 7.2, 2.5), (13.5, 9.0, 13.5), assise, face_de={"south": "north", "west": "east"}, densite={"down": 0.45})
    for i, (x, z) in enumerate(((2.7, 2.7), (12.1, 2.7), (2.7, 12.1), (12.1, 12.1))):
        def pied(A, c):
            (x0, _, z0), (x1, _, z1) = c.a, c.b
            A.boite((x0 + 0.05, 0, z0 + 0.05), (x1 - 0.05, 7.4, z1 - 0.05), vert(A), 0.34, 5, "y")
            A.boite((x0 - 0.02, 0, z0 - 0.02), (x1 + 0.02, 0.6, z1 + 0.02), mat(A, "gomme", "gomme"), 0.2, 3)
        P(f"pied{i}", (x, 0, z), (x + 1.2, 7.2, z + 1.2), pied, COTES, face_de={"south": "north", "east": "west"}, **({} if i == 0 else {"pareil": "pied0"}))

    def dossier(A, c):
        v = vert(A)
        A.boite(c.a, c.b, v, 0.30, 5)
        for y in (12.2, 13.75, 15.3):                                                            # nervures embouties
            A.boite((4.6, y - 0.32, c.a[2] - 0.10), (11.4, y + 0.32, c.a[2] + 0.2), v, 0.14, 4)
            A.boite((4.6, y - 0.32, c.b[2] - 0.2), (11.4, y + 0.32, c.b[2] + 0.10), v, 0.14, 4)
        for x in (3.95, 12.05):
            for y in (11.4, 14.4):
                A.tete((x, y, c.a[2]), "north", 0.24, vis(A), 0.12)
    P("dossier", (3.5, 10.5, 12.6), (12.5, 17.0, 13.3), dossier, rot=(22.5, 0, 0), pivot=(8, 10.5, 13), face_de={"south": "north", "west": "east"}, densite={"down": 0.5})
    for i, x in enumerate((3.2, 11.8)):
        P(f"mont{i}", (x, 8.5, 12.72), (x + 1.0, 15.0, 13.42), plein(vert, 0.2, 4, "y"), COTES, rot=(22.5, 0, 0), pivot=(8, 8.5, 13), face_de={"south": "north", "east": "west"}, densite={"north": 0.8, "west": 0.8}, **({} if i == 0 else {"pareil": "mont0"}))
    for i, x in enumerate((2.95, 12.45)):
        P(f"trav{i}", (x, 3.0, 3.9), (x + 0.6, 3.6, 12.1), plein(vert, 0.16, 3, "z"), "east west up down", face_de={"west": "east", "down": "up"}, **({} if i == 0 else {"pareil": "trav0"}))
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== comptoir de caisse
def comptoir_caisse():
    o = Objet("comptoir_caisse", cote=160)
    P = o.P

    def bois(A, k=0):
        return mat(A, f"strat{k}", "bois_brut", val=(1.75, 1.60)[k], sat=0.80, teinte=(1.0, 0.90, 0.70), photo="Wood098", echelle=17.0, usure=0.7, crasse=0.7, variation=0.05)

    def corps(A, c):
        for k, (x0, x1) in enumerate(((0.0, 7.85), (8.15, 16.0))):                                # deux panneaux de façade, plinthe noire
            A.boite((x0, 2.2, 4.0), (x1, 13.5, 4.6), bois(A, k), 0.12, 3, "y")
        A.boite((0.05, 2.0, 4.25), (15.95, 13.5, 16.0), bois(A), 0.10, 2, "y")
        A.boite((0.0, 0, 4.2), (16, 2.1, 16), sombre(A), 0.12, 3)
        A.boite((7.8, 2.2, 4.1), (8.2, 13.5, 4.5), noir(A), 0.02, 1)
        A.boite((3.4, 11.2, 3.9), (5.4, 11.8, 4.3), vis(A), 0.14, 3) if False else None
        for x in (0.7, 7.2, 8.8, 15.3):
            for y in (3.2, 12.6):
                A.tete((x, y, 4.0), "north", 0.22, vis(A), 0.10)
    P("corps", (0, 0, 4), (16, 13.5, 16), corps, "north south east west", face_de={"west": "east"}, densite={"south": 0.7, "east": 0.85})

    def plan(A, c):
        m = mat(A, "plan", "uni", (0.050, 0.052, 0.058), 0.35, crasse=0.6, usure=0.8, usure_c=(0.24, 0.235, 0.23), grain=0.35, grain_t=0.3, brillant=0.5)
        A.boite(c.a, c.b, m, 0.30, 5)
        A.boite((0, 13.55, 2.93), (16, 13.75, 3.2), mat(A, "alu_c", "acier", val=1.2, sat=0.3), 0.06, 2)
    P("plan", (0, 13.5, 3), (16, 14.5, 16), plan, "north south east west up down", face_de={"west": "east"}, densite={"down": 0.4, "up": 0.85})

    def plast(A):
        return mat(A, "plast_c", "polymere", (0.034, 0.036, 0.041), (0.15, 0.152, 0.16))

    def caisse(A, c):
        p = plast(A)
        A.boite((2.0, 14.5, 9.0), (9.0, 17.0, 15.2), p, 0.34, 5)
        A.boite((2.4, 14.7, 8.93), (8.6, 15.7, 9.2), p, 0.12, 3)                                 # tiroir
        A.cylindre((5.5, 15.2, 8.95), (5.5, 15.2, 8.80), 0.30, vis(A), 20, 0.04)
        for i in range(6):                                                                       # clavier
            for j in range(3):
                k = (0.42, 0.43, 0.42) if (i, j) != (5, 2) else (0.05, 0.30, 0.09)
                A.boite((2.6 + i * 0.95, 16.95, 9.4 + j * 0.62), (3.35 + i * 0.95, 17.14, 9.86 + j * 0.62), mat(A, "touche_v" if (i, j) == (5, 2) else "touche_c", "uni", k, 0.5, crasse=0.5), 0.08, 2)
        for i in range(5):
            A.boite((9.0 - 0.05, 15.2 + 0.3 * i, 10.5), (9.03, 15.35 + 0.3 * i, 14.2), noir(A), 0.02, 1)
    P("caisse", (2.0, 14.5, 9.0), (9.0, 17.0, 15.2), caisse, "north south east west up", face_de={"west": "east"}, densite={"south": 0.6})

    def ecran(A, c):
        p = plast(A)
        A.boite(c.a, c.b, p, 0.22, 4)
        cadre(A, "north", c.a[2], 3.1, 17.1, 7.9, 20.9, 0.42, -0.1, 0.10, p, 0.10)
        A.boite((3.5, 17.5, c.a[2] - 0.02), (7.5, 20.5, c.a[2] + 0.1), mat(A, "vitre_c", "uni", (0.018, 0.040, 0.080), 0.10, crasse=0.55, brillant=0.9), 0.02, 1)
        for k, L in enumerate((3.0, 2.2, 2.7, 1.6)):                                             # reste de lumière d'un écran fendu
            A.boite((3.8, 19.9 - 0.55 * k, c.a[2] - 0.04), (3.8 + L, 20.08 - 0.55 * k, c.a[2]), mat(A, "ligne_c", "uni", (0.10, 0.28, 0.52), 0.4, crasse=0.4, lueur=0.25), 0.01, 1)
        A.tube([(6.9, 20.5, c.a[2] - 0.03), (6.2, 19.4, c.a[2] - 0.03), (6.6, 18.7, c.a[2] - 0.03), (5.7, 17.5, c.a[2] - 0.03)], 0.035, mat(A, "fente", "uni", (0.5, 0.55, 0.6), 0.3, crasse=0.0), 6)
    P("ecran", (3.0, 17.0, 10.6), (8.0, 21.0, 11.4), ecran, "north south east west up", rot=(22.5, 0, 0), pivot=(5.5, 17, 11), face_de={"west": "east"}, densite={"south": 0.7})

    def terminal(A, c):
        p = plast(A)
        A.boite(c.a, c.b, p, 0.22, 4)
        A.boite((11.25, 15.35, 6.0), (12.75, 15.44, 6.9), mat(A, "vitre_c", "uni"), 0.02, 1)
        for i in range(3):
            for j in range(2):
                A.boite((11.35 + 0.48 * i, 15.35, 5.2 + 0.36 * j), (11.7 + 0.48 * i, 15.47, 5.45 + 0.36 * j), mat(A, "touche_c", "uni", (0.42, 0.43, 0.42), 0.5, crasse=0.5), 0.05, 2)
    P("terminal", (11.0, 14.5, 5.0), (13.0, 15.4, 8.0), terminal, "north south east west up", face_de={"west": "east", "south": "north"})

    def bonbons(A, c):
        """Présentoir de confiseries : sachets de couleurs dans une boîte de carton."""
        r = alea("bonbons")
        ca = mat(A, "carton_b", "carton", (0.45, 0.30, 0.14))
        for a, b in (((10.0, 14.5, 10.5), (15.0, 16.0, 10.7)), ((10.0, 14.5, 14.3), (15.0, 17.5, 14.5)), ((10.0, 14.5, 10.5), (10.2, 16.8, 14.5)), ((14.8, 14.5, 10.5), (15.0, 16.8, 14.5))):
            A.boite(a, b, ca, 0.05, 2)
        C = {"b_r": (0.46, 0.020, 0.018), "b_j": (0.68, 0.42, 0.030), "b_b": (0.030, 0.110, 0.420), "b_v": (0.050, 0.290, 0.070), "b_m": (0.330, 0.040, 0.280)}
        for i in range(5):
            for j in range(5):
                n = r.choice(list(C))
                x, z = 10.75 + i * 0.9, 11.1 + j * 0.72
                A.boite((x - 0.40, 14.6, z - 0.26), (x + 0.40, 16.6 + 0.16 * j + r.uniform(-0.15, 0.25), z + 0.26), mat(A, n, "uni", C[n], 0.25, crasse=0.4, brillant=0.7, usure=0.4, usure_c=(0.8, 0.8, 0.8)), 0.16, 3,
                        tourne=(r.uniform(-0.12, 0.12), r.uniform(-0.2, 0.2), r.uniform(-0.08, 0.08)))
    P("bonbons", (10.0, 14.5, 10.5), (15.0, 17.5, 14.5), bonbons, "north south east west up", face_de={"west": "east"}, devant=0.4)
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== générateur (heralisz_utils)
def generateur():
    """Gros groupe électrogène vert écaillé : portes à ouïes, bande danger, échappement ; 40 x 24 x 28 points."""
    o = Objet("generateur", cote=160)
    P = o.P
    X0, X1, Z0, Z1 = -12.0, 28.0, -6.0, 22.0

    def vert(A, k=0):
        return mat(A, f"vert_g{k}", "peint_rouille", ((0.105, 0.175, 0.088), (0.094, 0.158, 0.080))[k], 0.30, crasse=0.65, taille=2.6, usure=0.9, rouille=(0.290, 0.100, 0.028), coeur=(0.130, 0.046, 0.018), coulures=0.7)

    def corps(A, c):
        A.boite((X0 + 0.2, 0, Z0 + 0.2), (X1 - 0.2, 24, Z1 - 0.2), vert(A), 0.4, 4)
        for f, z in (("north", Z0 + 0.2), ("south", Z1 - 0.2)):
            for k, (u0, u1) in enumerate(((X0 + 0.9, 7.7), (8.3, X1 - 0.9))):                       # deux portes
                A.boite(*sur(f, z, u0, 4.2, u1, 23.0, -0.2, 0.42), vert(A, k), 0.24, 4)
                ouies(A, f, z, u0 + 2.2, u1 - 2.2, (15.6, 17.0, 18.4, 19.8), vert(A, k), noir(A), 0.95, 0.75)
                boulons(A, f, z, (u0 + 0.7, u1 - 0.7), (5.0, 22.2), 0.30, vis(A), 0.2, e=0.42)
                x = u1 - 1.5 if k == 0 else u0 + 1.5                                             # poignées
                A.boite(*sur(f, z, x - 0.45, 10.4, x + 0.45, 13.4, 0.3, 0.75), sombre(A), 0.2, 3)
                x = u0 + 0.25 if k == 0 else u1 - 0.25                                           # gonds
                for v in (7.0, 19.5):
                    A.cylindre(pt(f, z, x, v, 0.4), pt(f, z, x, v + 2.0, 0.4), 0.36, sombre(A), 16, 0.05)
        for f, x in (("west", X0 + 0.2), ("east", X1 - 0.2)):                                       # radiateurs latéraux
            A.boite(*sur(f, x, Z0 + 2.0, 3.6, Z1 - 2.0, 22.4, -0.2, 0.36), vert(A, 1), 0.24, 4)
            for v in range(9):
                y = 4.8 + 1.9 * v
                A.boite(*sur(f, x, Z0 + 3.0, y - 0.1, Z1 - 3.0, y + 0.9, 0.2, 0.42), noir(A), 0.03, 1)
                A.boite(*sur(f, x, Z0 + 2.8, y + 0.55, Z1 - 2.8, y + 1.25, 0.1, 0.85), sombre(A), 0.22, 4)
        A.boite((X0, 0, Z0), (X1, 3.0, Z1), mat(A, "danger_g", "danger", 3.6), 0.2, 3)            # bande danger au pied
        for x in (X0 + 1.4, X1 - 1.4):
            for z in (Z0 + 1.4, Z1 - 1.4):
                A.tube([(x - 0.8, 24.0, z), (x - 0.8, 24.9, z), (x + 0.8, 24.9, z), (x + 0.8, 24.0, z)], 0.24, sombre(A), 12)     # anneaux de levage
        A.boite((X0 + 2.0, 23.9, Z0 + 2.0), (X1 - 2.0, 24.25, Z1 - 2.0), vert(A, 1), 0.2, 3)
        boulons(A, "up", 24.25, (X0 + 3, 8, X1 - 3), (Z0 + 3, Z1 - 3), 0.34, vis(A), 0.2)
    P("corps", (X0, 0, Z0), (X1, 24, Z1), corps, "north south east west up", face_de={"south": "north", "west": "east"}, devant=1.0, densite={"up": 0.75, "east": 0.95})

    def tourelle(A, c):
        s = sombre(A)
        A.boite((2.2, 24.0, 2.2), (13.8, 29.6, 13.8), s, 0.4, 4)
        A.boite((2.0, 28.6, 2.0), (14.0, 30.0, 14.0), s, 0.4, 4)
        for f, p in (("north", 2.2), ("south", 13.8), ("west", 2.2), ("east", 13.8)):
            for v in range(3):
                A.boite(*sur(f, p, 3.4, 24.9 + 1.2 * v, 12.6, 25.4 + 1.2 * v, -0.1, 0.03), noir(A), 0.03, 1)
        A.cylindre((8, 29.9, 8), (8, 30.03, 8), 3.6, noir(A), 48)                                    # sortie d'air grillagée
        for i in range(-3, 4):
            L = math.sqrt(max(0, 3.6 ** 2 - (i * 1.0) ** 2))
            A.cylindre((8 - L, 30.02, 8 + i * 1.0), (8 + L, 30.02, 8 + i * 1.0), 0.13, vis(A), 8)
        A.tube([(8 + 3.7 * math.cos(t), 30.0, 8 + 3.7 * math.sin(t)) for t in [2 * math.pi * i / 40 for i in range(40)]], 0.24, s, 10, ferme=True)
        boulons(A, "up", 30.0, (2.8, 13.2), (2.8, 13.2), 0.34, vis(A), 0.2)
    P("tourelle", (2.0, 24.0, 2.0), (14.0, 30.0, 14.0), tourelle, "north south east west up", face_de={"south": "north", "west": "north", "east": "north"})
    o.reglage = {"accent": 0.5}
    return o
