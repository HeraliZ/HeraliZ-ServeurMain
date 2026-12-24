"""Vipère (rare), deuxième version : couleurs franches de l'ancienne (treillis sable, olive et brun, gilet olive, cuir brun, coques noires, boucle d'acier), plis et vrais volumes de la nouvelle."""
import math

from base import mat
from corps import Corps, lin
from tenues import uni_


def toile(nom, h, **k):
    return lambda A: mat(A, nom, "drap", lin(h), **dict(dict(trame=0.035, pas=0.24, delave=0.45, crasse=0.45), **k))


CAMO = ("#b9a47c", "#666b45", "#775238", "#c2b38e")
camo = lambda A: mat(A, "vp_camo", "treillis", [lin(c) for c in CAMO])
camo_bas = lambda A: mat(A, "vp_camo_b", "treillis", [lin(c) for c in CAMO], boue=(4.6, 1.2), graine=4.0)
sable = toile("vp_sable", "#ae9870")
olive = toile("vp_olive", "#575c42")
olive2 = toile("vp_olive2", "#686b4d", delave=0.55)
sangle = toile("vp_sangle", "#474b36", delave=0.5)
brun = toile("vp_brun", "#6f512f", trame=0.0, brillant=0.10, delave=0.6)
brun_f = toile("vp_brun_f", "#5a4129", trame=0.0, brillant=0.10)
daim = toile("vp_daim", "#967648", trame=0.0, delave=0.65, boue=(2.6, -0.4))
semelle = toile("vp_semelle", "#3b3028", trame=0.0, boue=(1.6, -1.0))
noir = lambda A: mat(A, "vp_noir", "polymere", lin("#26272a"), lin("#5a5c60"), usure=0.55, crasse=0.35, rug=0.55, rayures=0.3, poussiere=0.15)
ACIER = lambda A: mat(A, "vp_acier", "acier", val=0.70, sat=0.25, rouille=0.05, usure=0.8, crasse=0.4)
CREUX = uni_("vp_creux", (0.012, 0.011, 0.010), rug=0.9, crasse=0.0)
FIL = uni_("vp_fil", lin("#8f7f5c"), rug=0.9, crasse=0.2)
ROUGE = uni_("vp_rouge", lin("#a8412c"), rug=0.8, crasse=0.35)
P = lambda f=0.55, g=3, z=(), **k: dict(dict(force=f, pas=1.9, etire=2.4, biais=0.35, graine=g, zones=z, fond=0.30), **k)


def rabat(o, A, a, b, y1, z, s, m, h=1.35, bouton=None):
    """Rabat cousu en haut d'une poche dont la face est au plan z (s : sens du dehors)."""
    lo, hi = sorted((z - s * 0.5, z + s * 0.20))
    o.b((a - 0.05, y1 - h, lo), (b + 0.05, y1 + 0.03, hi), m(A), 0.16, 3)
    o.couture((a + 0.15, y1 - h + 0.17, z + s * 0.22), (b - 0.15, y1 - h + 0.17, z + s * 0.22), CREUX(A), pas=0.30, r=0.032)
    if bouton:
        o.cyl(((a + b) / 2, y1 - h + 0.36, z), ((a + b) / 2, y1 - h + 0.36, z + s * 0.36), 0.24, bouton(A), 16, 0.05)


def vipere():
    t = Corps("vipere_v2", 768)
    t.soleil, t.ciel = 0.66, 1.22                                               # cuisson douce : le jeu ajoute sa propre lumière

    # ------------------------------------------------------------------------------------------- veste
    t.pour("chest")
    t.anneaux("veste", "torse", [(10.5, -4.60, 4.60, -2.82, 2.82, 0.9), (24.05, -4.55, 4.55, -2.80, 2.80, 1.05)], camo, bouts="", biseau=0.42,
              plis=P(0.50, 5, ((12.6, 2.2, 0.55), (17.0, 2.2, 0.25)), biais=0.55, pas=2.2))
    t.anneaux("col", "torse", [(23.2, -3.7, 3.7, -3.1, 3.15, (1.1, 1.1, 1.1, 1.1)), (25.0, -3.95, 3.95, -3.3, 3.4, 1.2)], sable, bouts="", biseau=0.2, plis=P(0.20, 3, pas=1.2, fond=0.8))

    def d(o, A):
        o.b((-0.62, 10.6, -3.05), (0.62, 23.6, -2.6), sable(A), 0.10, 2)                               # patte de boutonnage
        o.couture((0.42, 10.9, -3.08), (0.42, 23.3, -3.08), CREUX(A), pas=0.32, r=0.032)
        o.b((-0.07, 10.7, -3.10), (0.05, 23.5, -3.0), CREUX(A), 0.02, 1)
        for y in (12.4, 15.2, 18.0, 20.8):
            o.cyl((-0.30, y, -3.0), (-0.30, y, -3.22), 0.20, brun_f(A), 14, 0.05)
        for s in (-1, 1):                                                                             # poches de poitrine et de taille
            a, b = sorted((s * 1.15, s * 3.75))
            o.b((a, 17.3, -3.12), (b, 21.3, -2.5), camo(A), 0.22, 3)
            rabat(o, A, a, b, 21.4, -3.10, -1, sable, 1.2, brun_f)
        o.b((-4.70, 10.4, -2.93), (4.70, 11.2, 2.93), sable(A), 0.16, 3)                               # ourlet
        o.b((-4.5, 21.9, -2.95), (4.5, 22.5, 2.95), sable(A), 0.12, 2)                                 # empiècement d'épaules
        for y in (21.75, 22.6):
            o.couture((-3.8, y, -2.98), (3.8, y, -2.98), CREUX(A), pas=0.32, r=0.032)
            o.couture((-3.8, y, 2.98), (3.8, y, 2.98), CREUX(A), pas=0.32, r=0.032)
    t.d("torse", d)
    K = lambda c: (c, c, 0, 0)
    t.anneaux("manche", "bras", [(13.6, 3.80, 8.30, -2.32, 2.32, K(0.52)), (15.7, 3.55, 8.55, -2.60, 2.55, K(0.85)), (21.6, 3.58, 8.62, -2.65, 2.60, K(0.95)), (24.45, 3.75, 8.32, -2.35, 2.35, K(0.60))], camo, bouts="1", biseau=0.42,
              plis=P(0.58, 3, ((18.4, 2.6, 0.70), (15.0, 1.6, 0.60)), fond=0.32))

    def d(o, A):
        o.b((3.74, 13.5, -2.42), (8.42, 14.7, 2.42), sable(A), 0.14, 3)                                # poignet à patte
        o.b((8.2, 13.75, -1.2), (8.58, 14.45, 1.5), brun(A), 0.10, 2)
        o.b((8.2, 18.6, -1.75), (8.92, 22.0, 1.65), camo(A), 0.20, 3)                                  # poche d'épaule à glissière
        o.b((8.6, 19.0, -1.35), (9.02, 21.2, 1.25), olive(A), 0.06, 2)                                 # velours, sans texte
        o.b((8.7, 21.45, -1.55), (9.02, 21.70, 1.45), CREUX(A), 0.04, 1)
        o.b((8.85, 21.48, 1.0), (9.10, 21.95, 1.22), ACIER(A), 0.05, 2)
        o.b((4.1, 16.6, 2.2), (8.0, 20.0, 2.86), sable(A), 0.32, 4)                                    # renfort de coude
        for a, b in (((4.35, 16.85), (7.75, 16.85)), ((4.35, 19.75), (7.75, 19.75))):
            o.couture((*a, 2.88), (*b, 2.88), CREUX(A), pas=0.32, r=0.032)
    t.d("bras", d)

    # ------------------------------------------------------------------------------------------- porte-plaques
    t.pour("vest")
    z = 4.45
    haut = (0, 1.55, 1.55, 0)
    for nom, s in (("av", -1), ("ar", 1)):
        t.anneaux("pp_" + nom, "torse", [(s * 2.75, -4.12, 4.12, 12.7, 23.0, haut), (s * (z - 0.50), -4.18, 4.18, 12.6, 23.0, haut), (s * z, -3.68, 3.68, 13.1, 22.5, (0, 1.3, 1.3, 0))], olive, axe="z", bouts="1", biseau=0.34, plis=P(0.16, 12, pas=2.2, fond=0.9))
    t.anneaux("bretelle", "torse", [(21.7, 2.05, 4.10, -3.95, 3.95, 0), (24.62, 2.20, 3.85, -2.9, 2.9, 0)], olive2, cote="m", bouts="1", biseau=0.26, plis=P(0.14, 2, pas=1.3, fond=0.9))
    t.anneaux("ventrale", "torse", [(3.9, -2.95, 2.95, 13.2, 18.7, 0), (5.12, -2.95, 2.95, 13.2, 18.7, 0)], olive2, axe="x", cote="m", bouts="1", biseau=0.24, plis=P(0.16, 7, pas=1.6, fond=0.9), sans=("0_0", "0_4"))
    for i, x in enumerate((-2.62, 0.0, 2.62)):                                                        # trois porte-chargeurs ouverts, chargeurs noirs
        t.poche(f"pm{i}", "torse", "z", -z + 0.2, -z - 1.45, x - 1.18, x + 1.18, 12.7, 16.9, 0.36, olive2, biseau=0.20, plis=P(0.10, i + 2, pas=1.4, fond=0.9))
        t.petit = True
        t.anneaux(f"ch{i}", "torse", [(16.6, x - 0.80, x + 0.80, -z - 1.05, -z - 0.05, 0), (18.4, x - 0.80, x + 0.80, -z - 1.05, -z - 0.05, 0)], noir, bouts="1", biseau=0.12, sans=("0_4",))
        t.petit = False
    t.poche("radio", "torse", "z", -z + 0.2, -z - 1.05, 1.55, 3.55, 18.9, 22.2, 0.3, olive2, biseau=0.2)
    t.poche("admin", "torse", "z", -z + 0.2, -z - 0.62, -3.55, -0.35, 19.3, 21.9, 0.2, olive2, plat=True, biseau=0.2)
    t.poche("flanc", "torse", "x", -5.0, -6.35, -1.75, 1.75, 13.0, 17.4, 0.36, olive2, cote="2", biseau=0.22, plis=P(0.12, 8, pas=1.4, fond=0.9))
    t.poche("dos", "torse", "z", z - 0.2, z + 1.5, -3.0, 3.0, 13.2, 17.8, 0.42, olive2, biseau=0.24, plis=P(0.14, 9, pas=1.6, fond=0.9))

    def d(o, A):
        sg, f, m = sangle(A), CREUX(A), olive(A)
        for s in (-1, 1):
            for y in ((18.0,) if s < 0 else (18.6, 19.9, 21.2)):                                        # rangs de sangles cousues
                a, b = sorted((s * z, s * (z + 0.20)))
                o.b((-3.5, y, a), (3.5, y + 0.72, b), sg, 0.06, 2)
                for i in range(7):
                    x = -3.3 + 1.1 * i
                    a, b = sorted((s * (z + 0.1), s * (z + 0.25)))
                    o.b((x - 0.045, y + 0.05, a), (x + 0.045, y + 0.67, b), f, 0.01, 1)
            a, b = sorted((s * (z - 0.1), s * (z + 0.02)))
            for x in (-3.45, 3.45):
                o.couture((x, 13.3, s * (z + 0.01)), (x, 21.6, s * (z + 0.01)), f, pas=0.34, r=0.035)
        for i, x in enumerate((-2.62, 0.0, 2.62)):                                                     # sangle élastique et tirette de chaque chargeur
            o.b((x - 1.22, 15.6, -z - 1.62), (x + 1.22, 16.15, -z + 0.1), sg, 0.08, 2)
            o.b((x - 0.30, 13.2, -z - 1.60), (x + 0.30, 16.5, -z - 1.3), brun(A), 0.08, 2)
            o.cyl((x, 14.0, -z - 1.5), (x, 14.0, -z - 1.70), 0.16, ACIER(A), 12, 0.03)
        rabat(o, A, 1.55, 3.55, 22.2, -z - 1.05, -1, olive2, 0.9)
        o.b((2.1, 19.4, -z - 1.18), (2.35, 21.1, -z - 0.95), sg, 0.05, 1)
        o.cyl((2.95, 21.9, -z - 0.56), (2.95, 22.5, -z - 0.56), 0.30, noir(A), 14, 0.06)
        o.b((1.75, 21.7, -z - 0.95), (2.45, 22.4, -z - 0.3), noir(A), 0.10, 2)                          # boutons de la radio
        o.b((-3.6, 20.95, -z - 0.80), (-0.3, 21.15, -z - 0.5), f, 0.03, 1)                              # glissière de la pochette
        o.b((-0.75, 20.8, -z - 0.92), (-0.52, 21.45, -z - 0.6), ACIER(A), 0.05, 2)
        o.b((-3.2, 19.55, -z - 0.74), (-1.6, 20.6, -z - 0.5), sable(A), 0.06, 2)                        # carte pliée
        for x in (-1, 1):
            o.b((x * 3.1 - 0.95, 21.7, -z - 0.05), (x * 3.1 + 0.95, 22.9, -z + 0.6), sg, 0.10, 2)
            o.b((x * 3.1 - 0.75, 22.0, -z - 0.32), (x * 3.1 + 0.75, 22.75, -z + 0.2), noir(A), 0.14, 3)  # clips d'épaule
            o.b((x * 3.05 - 0.80, 23.0, 2.9), (x * 3.05 + 0.80, 23.6, 4.2), sg, 0.10, 2)
        for y in (14.0, 15.6, 17.2):
            o.b((5.05, y - 0.30, -2.9), (5.30, y + 0.30, 2.9), sg, 0.06, 2)
        o.b((-6.55, 16.05, -1.85), (-4.95, 17.5, 1.85), olive2(A), 0.18, 3)                             # rabat de la poche de flanc, à gauche
        o.b((-6.62, 14.0, -0.32), (-6.3, 17.0, 0.32), sg, 0.08, 2)
        o.b((-6.74, 15.6, -0.48), (-6.4, 16.3, 0.48), noir(A), 0.12, 2)
        rabat(o, A, -3.0, 3.0, 17.85, z + 1.5, 1, olive2, 1.6)
        for x in (-1.7, 1.7):
            o.b((x - 0.32, 13.4, z + 1.42), (x + 0.32, 17.6, z + 1.72), sg, 0.08, 2)
            o.b((x - 0.48, 15.55, z + 1.5), (x + 0.48, 16.25, z + 1.86), noir(A), 0.12, 2)
        o.b((-1.5, 22.6, z - 0.4), (1.5, 23.2, z + 0.35), brun(A), 0.20, 3)                             # poignée d'évacuation
        o.cyl((-3.75, 18.35, -z - 0.45), (-0.9, 18.35, -z - 0.45), 0.36, noir(A), 16, 0.06)             # garrot
        o.b((-2.7, 17.95, -z - 0.86), (-2.1, 18.75, -z - 0.05), ROUGE(A), 0.06, 2)
    t.d("torse", d)

    # ------------------------------------------------------------------------------------------- gants
    t.pour("hands")
    # main fermée, bras pendant : dos de la main dehors (+x), index devant (-z), petit doigt derrière, bouts des doigts repliés vers l'intérieur, pouce devant
    t.anneaux("revers", "bras", [(13.55, 3.62, 8.52, -2.55, 2.55, 0), (15.1, 3.50, 8.66, -2.70, 2.70, 0)], brun_f, bouts="", biseau=0.26, plis=P(0.10, 4, pas=0.9, fond=0.9))
    t.anneaux("paume", "bras", [(12.25, 3.78, 8.48, -2.36, 2.36, 0), (13.75, 3.80, 8.22, -2.20, 2.20, 0)], brun, bouts="", biseau=0.22, plis=P(0.10, 6, pas=1.0, fond=0.9))
    t.anneaux("doigts", "bras", [(10.75, 3.95, 7.30, -2.12, 2.16, 0), (12.35, 3.80, 8.50, -2.34, 2.34, 0)], brun, bouts="0", biseau=0.20, visible=False)
    t.anneaux("pouce", "bras", [(11.45, 4.15, 5.55, -3.20, -2.0, 0), (13.65, 4.35, 6.05, -2.95, -2.0, 0)], brun, bouts="01", biseau=0.28, sans=("0_4", "b1"), visible=False)

    def d(o, A):
        f, c, n = CREUX(A), brun_f(A), noir(A)
        o.b((4.1, 11.15, -1.95), (7.35, 13.4, 1.98), f, 0.10, 2)                                        # fond sombre entre les doigts
        for i, (z0, lg) in enumerate(((-1.68, 0.0), (-0.56, 0.16), (0.57, 0.12), (1.69, -0.06))):      # quatre vrais doigts : phalange dehors, bout replié dessous
            o.tube([(8.02, 12.75, z0), (7.86, 12.2, z0), (7.42, 11.55 - lg * 0.6, z0), (6.80, 11.30 - lg, z0)], 0.55, brun(A), 14)
            o.tube([(6.95, 11.32 - lg, z0), (5.8, 11.27 - lg, z0), (4.55, 11.55, z0)], 0.54, brun(A), 14)
            o.b((7.10, 11.32 - lg, z0 - 0.40), (7.96, 12.02 - lg, z0 + 0.40), c, 0.22, 4, tourne=(0, 0, -0.60))    # empiècement de cuir sur la phalange
            o.b((5.05, 10.66 - lg, z0 - 0.36), (6.35, 10.98 - lg, z0 + 0.36), c, 0.12, 3)                # bout du doigt renforcé
            o.b((7.78, 12.42, z0 - 0.47), (8.74, 13.12, z0 + 0.47), n, 0.28, 5)                         # coque de la phalange
        o.tube([(5.35, 13.75, -2.35), (5.15, 12.9, -2.62), (4.85, 12.05, -2.66)], 0.60, brun(A), 14)    # pouce
        o.tube([(5.15, 12.75, -2.64), (4.80, 11.95, -2.68)], 0.63, c, 14)
        o.couture((4.55, 12.85, -3.24), (5.75, 12.95, -3.20), FIL(A), pas=0.22, r=0.03)
        o.b((8.05, 13.02, -1.95), (8.42, 13.30, 1.95), c, 0.10, 2)
        for z in (-1.5, 1.5):
            o.couture((8.40, 12.2, z), (8.36, 13.4, z), FIL(A), pas=0.24, r=0.03)
        for z in (-1.12, 0.0, 1.13):                                                                    # trois piqûres sur le dos de la main
            o.couture((8.44, 13.15, z), (8.30, 13.75, z), FIL(A), pas=0.22, r=0.03)
        o.b((3.68, 12.3, -1.9), (3.98, 13.5, 1.9), c, 0.10, 2)                                          # paume renforcée
        for k in range(4):                                                                            # revers côtelé
            o.b((3.42, 14.12 + 0.24 * k, -2.78), (8.74, 14.22 + 0.24 * k, 2.78), f, 0.03, 1)
        o.b((8.4, 13.75, -1.75), (8.86, 14.75, 1.15), n, 0.10, 2)                                       # patte de serrage
        o.b((8.5, 13.95, -1.45), (8.92, 14.55, -0.3), sangle(A), 0.06, 2)
        o.couture((3.8, 15.0, -2.74), (8.4, 15.0, -2.74), FIL(A), pas=0.26, r=0.03)
        o.couture((3.8, 15.0, 2.74), (8.4, 15.0, 2.74), FIL(A), pas=0.26, r=0.03)
    t.d("bras", d)

    # ------------------------------------------------------------------------------------------- pantalon, ceinture, étui
    t.pour("legs")
    t.anneaux("pantalon", "jambe", [(3.6, 0.05, 4.30, -2.40, 2.40, K(0.6)), (5.4, 0.0, 4.60, -2.65, 2.58, K(0.9)), (12.2, 0.02, 4.52, -2.52, 2.50, K(0.85))], camo_bas, bouts="", biseau=0.42,
              plis=P(0.58, 8, ((6.4, 2.4, 0.65), (4.2, 1.6, 0.75), (11.0, 1.5, 0.35)), biais=-0.3, pas=2.1))
    t.poche("cargo", "jambe", "x", 4.3, 5.55, -2.0, 1.7, 6.6, 10.2, 0.36, camo_bas, cote="g", biseau=0.24, plis=P(0.16, 6, pas=1.5, fond=0.9))
    t.anneaux("ceinture", "torse", [(10.7, -4.80, 4.80, -3.05, 3.05, 0.9), (12.2, -4.80, 4.80, -3.05, 3.05, 0.9)], brun_f, bouts="", biseau=0.14)
    t.anneaux("etui", "jambe", [(5.2, 4.45, 5.75, -1.5, 1.0, 0), (9.6, 4.45, 6.0, -1.9, 1.35, 0)], brun, cote="d", bouts="01", biseau=0.22, sans=("0_6",))
    t.petit = True
    t.anneaux("crosse", "jambe", [(9.3, 4.75, 5.65, -0.4, 1.0, 0), (11.4, 4.75, 5.65, 0.35, 1.75, 0)], noir, cote="d", bouts="1", biseau=0.16)
    t.petit = False

    def d(o, A):
        o.b((-1.15, 10.62, -3.52), (1.15, 12.28, -2.9), ACIER(A), 0.24, 4)                              # boucle d'acier
        o.b((-0.78, 10.98, -3.60), (0.78, 11.92, -3.3), brun_f(A), 0.12, 2)
        o.b((-0.10, 11.0, -3.66), (0.10, 11.9, -3.4), ACIER(A), 0.05, 1)
        for x in (-3.3, -2.0, 2.0, 3.3):
            o.b((x - 0.24, 10.5, -3.25), (x + 0.24, 12.4, -2.9), camo_bas(A), 0.08, 2)
            o.b((x - 0.24, 10.5, 2.9), (x + 0.24, 12.4, 3.25), camo_bas(A), 0.08, 2)
        for s in (-1, 1):
            o.couture((-3.9, 10.92, s * 3.07), (3.9, 10.92, s * 3.07), FIL(A), pas=0.30, r=0.03)
            o.couture((-3.9, 11.98, s * 3.07), (3.9, 11.98, s * 3.07), FIL(A), pas=0.30, r=0.03)
    t.d("torse", d)

    def d(o, A):
        o.couture((4.70, 4.2, 0.35), (4.70, 11.8, 0.35), CREUX(A), pas=0.32, r=0.032)
        o.b((0.45, 4.9, -2.92), (4.05, 8.8, -2.2), sable(A), 0.30, 4)                                   # renfort de genou
        for y in (5.15, 8.55):
            o.couture((0.7, y, -2.94), (3.8, y, -2.94), CREUX(A), pas=0.32, r=0.032)
        o.couture((0.8, 11.4, -2.72), (3.7, 10.3, -2.80), CREUX(A), pas=0.32, r=0.034)                  # poche italienne
        o.b((0.6, 9.4, 2.4), (3.9, 11.6, 2.86), camo_bas(A), 0.16, 3)
        rabat(o, A, 0.6, 3.9, 11.6, 2.84, 1, sable, 0.9, brun_f)
        o.b((0.05, 3.5, -2.45), (4.30, 4.1, 2.45), sable(A), 0.12, 2)
    t.d("jambe", d)

    def d(o, A):
        o.b((4.5, 9.05, -2.1), (5.82, 10.35, 1.8), camo_bas(A), 0.16, 3)
        o.b((5.4, 7.0, -0.45), (5.80, 10.0, 0.15), sangle(A), 0.08, 2)
        o.b((5.5, 8.6, -0.60), (5.92, 9.3, 0.30), noir(A), 0.12, 2)
    t.d("jambe_g", d)

    def d(o, A):
        o.b((5.6, 8.5, -2.0), (6.22, 9.15, 1.45), brun_f(A), 0.10, 2)
        o.b((5.5, 6.2, -1.72), (6.05, 6.8, 1.2), brun_f(A), 0.10, 2)
        o.cyl((6.1, 8.82, -0.3), (6.36, 8.82, -0.3), 0.22, ACIER(A), 14, 0.05)
        o.couture((5.98, 5.6, -1.35), (6.08, 8.3, -1.6), FIL(A), pas=0.30, r=0.03)
        o.b((4.7, 11.2, 0.2), (5.70, 11.5, 1.9), CREUX(A), 0.06, 2)
    t.d("jambe_d", d)

    # ------------------------------------------------------------------------------------------- genouillères
    t.pour("knees")
    t.anneaux("genou", "jambe", [(-2.75, 0.30, 4.25, 4.7, 8.6, 1.1), (-4.05, 0.85, 3.70, 5.35, 7.95, 0.85)], noir, axe="z", bouts="1", biseau=0.30)
    t.petit = True
    for k, y in enumerate((5.3, 7.5)):
        t.anneaux(f"sangle{k}", "jambe", [(y, -0.01, 4.70, -2.74, 2.68, K(0.85)), (y + 0.52, -0.01, 4.70, -2.74, 2.68, K(0.85))], sangle, bouts="", biseau=0.08, sans=("0_0", "0_6"))
    t.petit = False

    def d(o, A):
        for i in range(3):
            o.b((1.15, 5.70 + 0.72 * i, -4.32), (3.40, 6.12 + 0.72 * i, -3.8), noir(A), 0.14, 3)
        for x in (0.62, 3.93):
            for y in (5.35, 7.95):
                o.vis((x, y, -3.05), "north", 0.17, ACIER(A), 0.12, "rond")
        for y in (5.3, 7.5):
            o.b((4.55, y - 0.08, -0.7), (5.02, y + 0.70, 0.7), noir(A), 0.12, 2)
    t.d("jambe", d)

    # ------------------------------------------------------------------------------------------- bottes
    t.pour("feet")
    t.anneaux("botte", "jambe", [(0.0, -0.02, 4.46, -3.98, 2.78, K(1.1)), (1.15, -0.02, 4.44, -3.92, 2.74, K(1.1)), (2.95, 0.05, 4.32, -2.68, 2.52, K(0.8)), (5.05, 0.02, 4.42, -2.60, 2.58, K(0.8))], daim, bouts="01", biseau=0.26,
              plis=P(0.22, 9, ((2.8, 1.1, 0.9),), pas=1.0, fond=0.25))

    def d(o, A):
        o.b((-0.06, -0.02, -4.06), (4.54, 0.92, 2.86), semelle(A), 0.34, 5)
        for k in range(9):
            o.b((-0.12, -0.05, -3.72 + 0.74 * k), (4.62, 0.36, -3.40 + 0.74 * k), CREUX(A), 0.04, 1)
        o.couture((0.5, 1.12, -4.02), (3.9, 1.12, -4.02), FIL(A), pas=0.28, r=0.035)
        o.b((0.40, 0.85, -4.10), (3.95, 1.95, -3.1), brun(A), 0.42, 5)                                  # bout renforcé
        o.b((0.4, 0.9, 1.9), (4.0, 2.7, 2.92), brun(A), 0.36, 4)                                        # contrefort
        o.b((1.05, 1.7, -3.55), (3.35, 5.15, -2.4), brun(A), 0.16, 3, tourne=None) if False else None
        for k in range(7):
            y = 1.95 + 0.44 * k
            zz = -3.62 + 0.86 * (y - 1.9) if y < 2.95 else -2.80 + 0.05 * (y - 2.95)
            s = 1 if k % 2 else -1
            o.tube([(1.35, y - 0.14 * s, zz), (2.2, y, zz - 0.14), (3.05, y + 0.14 * s, zz)], 0.10, brun_f(A), 6)
            for x in (1.28, 3.12):
                o.vis((x, y, zz + 0.02), "north", 0.12, ACIER(A), 0.08, "rond")
        o.b((-0.05, 4.55, -2.72), (4.50, 5.15, 2.68), brun(A), 0.20, 4)                                 # col matelassé
        o.b((1.7, 4.9, 2.3), (2.7, 5.7, 2.85), brun_f(A), 0.10, 2)
        o.b((0.25, 5.0, -2.35), (4.15, 5.2, 2.3), CREUX(A), 0.05, 1)
    t.d("jambe", d)
    return t


MESURES = {"chest": {"body": {"from": [-4.5, 0.6, -2.7], "size": [9.0, 12.0, 5.4]}, "right_arm": {"from": [-3.4, -1.6, -2.4], "size": [4.6, 11.0, 4.8]}, "left_arm": {"from": [-1.2, -1.6, -2.4], "size": [4.6, 11.0, 4.8]}}}
