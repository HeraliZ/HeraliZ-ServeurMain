"""
Caisse de largage (24/12) : conteneur militaire kaki sur palette d'aluminium, montants d'acier, flancs nervurés, sangles orange à cliquet.
Mêmes pièces mobiles qu'avant (SupplyCrateRenderer : loquets, couvercle, trois panneaux qui tombent, sangles, balise, six objets), mêmes
charnières, même taille. Aucun texte : parachute et flèches au pochoir.
Repère : le monde (y en haut). Le fichier .geo a x et y opposés (le jeu dessine avec scale(-1, -1, 1)) : voir ecrire_frappe.py.
"""
import math

from aides import alea, noir
from base import mat
from facettes import ObjetF

OS = [("body", (0, 0, 0)), ("body/panel_f", (0, 4, -23)), ("body/panel_f/latch_l", (-9, 28.5, -24.3)), ("body/panel_f/latch_r", (9, 28.5, -24.3)), ("body/panel_l", (-23, 4, 0)),
      ("body/panel_r", (23, 4, 0)), ("body/lid", (0, 33, 23.3)), ("emit_strobe", (0, 0, 0)), ("straps", (0, 0, 0)), ("gear", (0, 0, 0))] + [(f"gear/gear_{i}", (0, 0, 0)) for i in range(6)]
PASSES = {"body": "solid", "emit_strobe": "emissive", "straps": "solid", "gear": "solid"}
KAKI, KAKI_F, ORANGE = (0.082, 0.112, 0.033), (0.044, 0.060, 0.020), (0.66, 0.375, 0.012)
PANNEAUX = {"north": "body/panel_f", "west": "body/panel_l", "east": "body/panel_r", "south": "body"}
NOMS = {"north": "avant", "west": "ouest", "east": "est", "south": "dos"}


def vers(f, u, v, e):
    """(u à droite vu du dehors, v en haut, e vers le dehors) -> monde."""
    return {"north": (-u, v, -e), "south": (u, v, e), "west": (-e, v, u), "east": (e, v, -u)}[f]


def supply_crate():
    o = ObjetF("supply_crate", (1024, 512))
    F, D = o.F, o.D

    def kaki(A, k=0):
        f = (1.0, 0.90, 1.10)[k]
        return mat(A, f"kaki{k}", "tole_peinte", tuple(v * f for v in KAKI), ecaille=0.50, usure=1.0, rouille=0.16, coulures=0.30, bosses=0.12, crasse=0.75, echelle=34.0, variation=0.03)

    def fonce(A):
        return mat(A, "fonce", "peint_rouille", (0.036, 0.041, 0.041), 0.12, crasse=0.75, taille=2.6, usure=0.45, coulures=0.35)

    def alu(A):
        return mat(A, "alu", "acier", val=1.05, sat=0.08, rouille=0.0, usure=1.0, usure_c=(0.80, 0.80, 0.79), metal=0.45, rug=0.36, grain=0.5, relief=0.35, crasse=0.75, echelle=40.0, coulures=0.25)

    def net(A):
        return mat(A, "net", "acier", val=0.95, sat=0.12, rouille=0.06, usure=1.0, usure_c=(0.80, 0.80, 0.78), metal=0.5, rug=0.32, grain=0.35, relief=0.3, crasse=0.7)

    def vis(A):
        return mat(A, "vis", "acier", val=0.9, sat=0.12, rouille=0.10, usure=1.0, crasse=0.6, grain=0.35)

    def sangle_m(A):
        return mat(A, "sangle", "toile", ORANGE, 0.62, usure=0.5, crasse=0.75, trame=0.28, tache=0.15)

    def blanc(A):
        return mat(A, "pochoir", "tole_peinte", (0.58, 0.58, 0.52), ecaille=0.75, usure=0.2, rouille=0.0, bosses=0.0, coulures=0.15, crasse=0.45, metal_c=KAKI)

    def mousse(A):
        return mat(A, "mousse", "mousse", (0.050, 0.052, 0.050))

    # ------------------------------------------------------------------------------------------------- pochoirs
    def parachute(A, plan, cx, cy, s, prof, ep):
        """Parachute et sa caisse, dans un carré de côté s."""
        m = blanc(A)
        q = lambda pts: A.profil([(cx + s * u, cy + s * v) for u, v in pts], plan, prof, ep, m, biseau=0.004)
        for k in range(3):                                                                     # voilure en trois fuseaux
            a0, a1 = math.pi - k * math.pi / 3, math.pi - (k + 1) * math.pi / 3
            arc = [(0.48 * math.cos(a0 + (a1 - a0) * t / 8), 0.08 + 0.40 * math.sin(a0 + (a1 - a0) * t / 8)) for t in range(9)]
            x0, x1 = 0.48 * math.cos(a0) if k == 0 else (-0.16 if k == 1 else 0.16), (-0.16, 0.16, 0.48)[k]
            bas = [(x1 - (x1 - x0) * t / 6, 0.08 + 0.055 * math.sin(math.pi * t / 6)) for t in range(7)]
            j = 0.012
            arc = [(min(max(u, x0 + j), x1 - j), v) for u, v in arc]
            q(arc + [(min(max(u, x0 + j), x1 - j), v) for u, v in bas])
        for x0, x1 in ((-0.46, -0.13), (-0.17, -0.06), (0.17, 0.06), (0.46, 0.13)):               # suspentes
            q([(x0 - 0.016, 0.06), (x0 + 0.016, 0.06), (x1 + 0.016, -0.20), (x1 - 0.016, -0.20)])
        q([(-0.17, -0.21), (0.17, -0.21), (0.17, -0.49), (-0.17, -0.49)])

    def fleches(A, plan, cx, cy, s, prof, ep):
        m = blanc(A)
        for x in (-0.27, 0.27):
            A.profil([(cx + s * (x + u), cy + s * v) for u, v in ((-0.075, -0.34), (0.075, -0.34), (0.075, 0.10), (0.20, 0.10), (0.0, 0.42), (-0.20, 0.10), (-0.075, 0.10))], plan, prof, ep, m, biseau=0.004)
        A.profil([(cx + s * u, cy + s * v) for u, v in ((-0.50, -0.50), (0.50, -0.50), (0.50, -0.41), (-0.50, -0.41))], plan, prof, ep, m, biseau=0.004)

    # ------------------------------------------------------------------------------------------------- palette
    def palette(A):
        m = alu(A)
        A.boite((-24.5, 1.6, -24.5), (24.5, 3.9, 24.5), m, 0.22, 3)
        for s in (-1, 1):                                                                      # rail creux et anneaux sur les quatre bords
            for z0, z1 in (((-24.55, -24.0), (24.0, 24.55)),):
                A.boite((-24.3, 2.25, s * 24.5 - 0.06), (24.3, 3.25, s * 24.5 + 0.06), fonce(A), 0.10, 2)
                A.boite((s * 24.5 - 0.06, 2.25, -24.3), (s * 24.5 + 0.06, 3.25, 24.3), fonce(A), 0.10, 2)
            for u in (-20.5, -12.3, -4.1, 4.1, 12.3, 20.5):
                for ax in "xz":
                    c = (u, 2.75, s * 24.55) if ax == "x" else (s * 24.55, 2.75, u)
                    d = (1.35, 0.62, 0.22) if ax == "x" else (0.22, 0.62, 1.35)
                    A.boite([p - q for p, q in zip(c, d)], [p + q for p, q in zip(c, d)], net(A), 0.15, 3)
                    pts = [((u + 0.62 * math.cos(2 * math.pi * k / 16), 2.55 + 0.50 * math.sin(2 * math.pi * k / 16), s * 24.85) if ax == "x" else
                            (s * 24.85, 2.55 + 0.50 * math.sin(2 * math.pi * k / 16), u + 0.62 * math.cos(2 * math.pi * k / 16))) for k in range(16)]
                    A.tube(pts, 0.17, net(A), 8, ferme=True)
        A.boite((-23.9, 3.85, -23.9), (23.9, 4.0, 23.9), alu(A), 0.05, 2)
        for x0 in (-23.0, -1.75, 19.5):
            A.boite((x0, 0.0, -24.5), (x0 + 3.5, 1.7, 24.5), fonce(A), 0.25, 3, "z")
            for z in (-24.5, 24.5):
                A.boite((x0 + 0.8, 0.35, z - 0.05), (x0 + 2.7, 1.25, z + 0.05), noir(A), 0.1, 2)
    D("palette_d", palette, "body")
    a = dict(os="body", avec=("palette_d",))
    o.pave("palette", (-24.5, 1.6, -24.5), (24.5, 4.0, 24.5), par_face={"up": {"densite": 0.30, "sans_os": ("montants", "paroi", "straps", "lid", "fond", "gear")}, "down": {"densite": 0.35, "sol": False}}, **a)
    for k, x0 in enumerate((-23.0, -1.75, 19.5)):
        o.pave(f"patin_{k}", (x0, 0, -24.5), (x0 + 3.5, 1.6, 24.5), "north south down" + (" west" if k == 0 else " east" if k == 2 else ""), par_face={"down": {"densite": 0.35, "sol": False}}, **a)

    # ------------------------------------------------------------------------------------------------- montants d'acier
    M0, M1, CH = 24.0, 20.8, 0.9

    def montants(A):
        for sx in (-1, 1):
            for sz in (-1, 1):
                m = fonce(A)
                pts = [(sx * M1, sz * M0), (sx * (M0 - CH), sz * M0), (sx * M0, sz * (M0 - CH)), (sx * M0, sz * M1), (sx * M1, sz * M1)]
                A.profil(pts, "y", 4.0, 29.0, m, biseau=0.12)
                for y0, y1 in ((4.0, 7.4), (29.6, 33.0)):                                       # pièces de coin
                    q = 0.22
                    p2 = [(sx * (M1 - 0.0), sz * (M0 + q)), (sx * (M0 - CH), sz * (M0 + q)), (sx * (M0 + q), sz * (M0 - CH)), (sx * (M0 + q), sz * (M1 - 0.0)), (sx * (M1 + 0.4), sz * (M1 + 0.4))]
                    A.profil(p2, "y", y0, y1 - y0, m, biseau=0.12)
                    ym = (y0 + y1) / 2
                    A.cylindre((sx * 22.0, ym, sz * (M0 + q - 0.1)), (sx * 22.0, ym, sz * (M0 + q + 0.03)), 0.72, noir(A), 22)
                    A.cylindre((sx * (M0 + q - 0.1), ym, sz * 22.0), (sx * (M0 + q + 0.03), ym, sz * 22.0), 0.72, noir(A), 22)
                for y in (10.0, 14.6, 19.2, 23.8, 28.0):
                    A.tete((sx * 22.0, y, sz * M0), "south" if sz > 0 else "north", 0.42, vis(A), 0.26, "six")
                    A.tete((sx * M0, y, sz * 22.0), "east" if sx > 0 else "west", 0.42, vis(A), 0.26, "six")
    D("montants_d", montants, "montants")
    a = dict(os="body", avec=("montants_d",), sans_os=("straps",))
    for sx in (-1, 1):
        for sz in (-1, 1):
            n = ("o" if sx < 0 else "e") + ("n" if sz < 0 else "s")
            P = {"front": ((sx * M1, sz * M0), (sx * (M0 - CH), sz * M0)), "chanf": ((sx * (M0 - CH), sz * M0), (sx * M0, sz * (M0 - CH))), "cote": ((sx * M0, sz * (M0 - CH)), (sx * M0, sz * M1)),
                 "in_x": ((sx * M0, sz * M1), (sx * M1, sz * M1)), "in_z": ((sx * M1, sz * M1), (sx * M1, sz * M0))}
            for q, ((xa, za), (xb, zb)) in P.items():
                if sx * sz < 0:                                                                 # sens de parcours : dehors à gauche
                    pass
                pts = [(xa, 33, za), (xa, 4, za), (xb, 4, zb), (xb, 33, zb)]
                nx, nz = {"front": (0, sz), "chanf": (sx, sz), "cote": (sx, 0), "in_x": (0, -sz), "in_z": (-sx, 0)}[q]
                import numpy as np
                p = np.array(pts, float)
                if np.cross(p[1] - p[0], p[2] - p[1]) @ np.array((nx, 0, nz), float) < 0:
                    pts = [pts[3], pts[2], pts[1], pts[0]]
                k = dict(a)
                if q.startswith("in"):
                    k.update(sans_os=("straps", "panel_f", "panel_l", "panel_r", "lid", "gear"), densite=0.6, ciel=1.3)
                    k["sans_os"] += ("paroi",) if False else ()
                F(f"montant_{n}_{q}", pts, **k)

    # ------------------------------------------------------------------------------------------------- parois nervurées
    U, V0, V1, E0, E1, EI = 20.7, 4.25, 32.9, 22.9, 23.9, 21.5
    NERV = [(-14.7, -10.5), (-9.7, -5.5), (5.5, 9.7), (10.5, 14.7)]
    NV0, NV1, PENTE = 6.6, 30.6, 0.8

    def paroi(f):
        """Tôle emboutie : quatre nervures en relief, panneau central au pochoir, charnières en bas, poignées en creux."""
        ax = "z" if f in ("north", "south") else "x"
        face = f

        def B(A, u0, v0, e0, u1, v1, e1, m, bi=0.12, seg=3, fil="y"):
            p, q = vers(f, u0, v0, e0), vers(f, u1, v1, e1)
            return A.boite([min(a_, b_) for a_, b_ in zip(p, q)], [max(a_, b_) for a_, b_ in zip(p, q)], m, bi, seg, fil)

        def tete(A, u, v, e, r, forme="rond", h=None):
            A.tete(vers(f, u, v, e), face, r, vis(A), h, forme)

        def pf(A, fonction, u, v, s, e):
            """Pochoir : profil posé à la profondeur e (dessins symétriques : le sens de u n'importe pas)."""
            c = vers(f, u, v, e)
            fonction(A, ax, c[0] if ax == "z" else c[2], v, s, (c[2] if ax == "z" else c[0]) - 0.02, 0.04)

        def faire(A):
            m = kaki(A, {"north": 0, "south": 0, "west": 1, "east": 2}[f])
            B(A, -U, V0, E0 - 0.6, U, V1, E0, m, 0.14)
            for u0, u1 in NERV:                                                                # nervure : tronc de pyramide
                P = [(u0, NV0, E0 - 0.1), (u1, NV0, E0 - 0.1), (u1, NV1, E0 - 0.1), (u0, NV1, E0 - 0.1), (u0 + PENTE, NV0 + PENTE, E1), (u1 - PENTE, NV0 + PENTE, E1), (u1 - PENTE, NV1 - PENTE, E1),
                     (u0 + PENTE, NV1 - PENTE, E1)]
                A.forme([vers(f, *p) for p in P], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m, "y", biseau=0.22)
            for v in (V0 + 0.75, V1 - 0.85):                                                   # rebords haut et bas
                B(A, -U, v - 0.65, E0 - 0.1, U, v + 0.65, E0 + 0.22, fonce(A) if False else m, 0.14)
                for u in (-18.9, -12.6, -7.6, -2.6, 2.6, 7.6, 12.6, 18.9):
                    tete(A, u, v, E0 + 0.22, 0.32, "rond", 0.2)
            for u0, u1 in ((-19.0, -15.2), (15.2, 19.0)):                                      # charnières renforcées
                B(A, u0, V0, E0, u1, V0 + 2.6, E0 + 0.34, fonce(A), 0.14)
                for u in (u0 + 0.8, u1 - 0.8):
                    tete(A, u, V0 + 1.9, E0 + 0.34, 0.34, "six", 0.22)
            for u in (-17.0, 17.0):                                                            # poignées en creux
                B(A, u - 2.0, 15.2, E0 - 0.05, u + 2.0, 19.8, E0 + 0.20, fonce(A), 0.18)
                B(A, u - 1.45, 15.8, E0 + 0.1, u + 1.45, 19.2, E0 + 0.24, noir(A), 0.12)
                p, q = vers(f, u - 1.45, 17.9, E0 + 0.32), vers(f, u + 1.45, 17.9, E0 + 0.32)
                A.cylindre(p, q, 0.34, net(A), 16)
            if f != "south":
                pf(A, parachute, 0.0, 22.6, 9.2, E0)
                pf(A, fleches, 0.0, 11.2, 6.2, E0)
            else:                                                                              # dos : grille d'aération, plaque de la balise
                B(A, -4.4, 8.0, E0 - 0.1, 4.4, 15.6, E0 + 0.25, fonce(A), 0.16)
                for i in range(6):
                    B(A, -3.6, 8.9 + i * 1.08, E0 + 0.2, 3.6, 9.45 + i * 1.08, E0 + 0.28, noir(A), 0.05, 2)
                pf(A, fleches, 0.0, 20.2, 5.6, E0)
        return faire

    def dedans(f):
        """Face intérieure : doublure de contreplaqué clair dans un cadre d'aluminium, vis, deux sangles noires à anneaux (repérable de loin, comme avant)."""
        def faire(A):
            def B(u0, v0, e0, u1, v1, e1, m, bi=0.12, seg=3, fil="y"):
                p, q = vers(f, u0, v0, e0), vers(f, u1, v1, e1)
                return A.boite([min(a_, b_) for a_, b_ in zip(p, q)], [max(a_, b_) for a_, b_ in zip(p, q)], m, bi, seg, fil)
            B(-U, V0, EI, U, V1, EI + 0.5, alu(A), 0.10)
            for k, (u0, u1) in enumerate(((-19.9, -6.75), (-6.55, 6.55), (6.75, 19.9))):
                cp = mat(A, f"contreplaque{k}", "bois_brut", val=(2.35, 2.15, 2.45)[k], sat=0.86, teinte=(1.0, 0.89, 0.67), photo="Wood098", echelle=34.0, usure=0.5, crasse=0.55, variation=0.05)
                B(u0, 7.0, EI - 0.35, u1, 31.0, EI + 0.1, cp, 0.12, 3, "y")
                for u in (u0 + 1.1, u1 - 1.1):
                    for v in (8.1, 15.8, 22.4, 29.9):
                        p = vers(f, u, v, EI - 0.35)
                        A.tete(p, {"north": "south", "south": "north", "east": "west", "west": "east"}[f], 0.42, net(A), 0.18, "croix")
            for v in (12.6, 23.8):
                B(-20.2, v - 0.62, EI - 0.62, 20.2, v + 0.62, EI - 0.4, mat(A, "sangle_n", "toile", (0.030, 0.030, 0.028), 0.4, usure=0.6, tache=0.1), 0.06, 2)
                for u in (-18.6, -6.65, 6.65, 18.6):
                    B(u - 0.85, v - 0.85, EI - 0.80, u + 0.85, v + 0.85, EI - 0.5, net(A), 0.12, 3)
        return faire
    TOUT = ("montants", "straps", "panel_f", "panel_l", "panel_r", "lid", "gear", "paroi", "body", "fond", "latch", "flash") + tuple(f"gear_{i}" for i in range(6))
    for f, os_ in PANNEAUX.items():
        n = NOMS[f]
        lot = os_.split("/")[-1] if "/" in os_ else "paroi"
        D(f"{n}_d", paroi(f), lot)
        D(f"{n}_i", dedans(f), lot)
        a = dict(os=os_, avec=(f"{n}_d",), sans_os=("straps",) + (("latch",) if f == "north" else ()))
        v = lambda *p: vers(f, *p)
        F(f"{n}_plan", [v(-U, V1, E0), v(-U, V0, E0), v(U, V0, E0), v(U, V1, E0)], **a)
        for i, (u0, u1) in enumerate(NERV):
            A0, B0, C0, D0 = v(u0, NV1, E0), v(u0, NV0, E0), v(u1, NV0, E0), v(u1, NV1, E0)
            A1, B1, C1, D1 = v(u0 + PENTE, NV1 - PENTE, E1), v(u0 + PENTE, NV0 + PENTE, E1), v(u1 - PENTE, NV0 + PENTE, E1), v(u1 - PENTE, NV1 - PENTE, E1)
            q = dict(a, devant=0.35)
            F(f"{n}_n{i}", [A1, B1, C1, D1], **q)
            F(f"{n}_n{i}g", [A0, B0, B1, A1], **q)
            F(f"{n}_n{i}d", [D1, C1, C0, D0], **q)
            F(f"{n}_n{i}h", [A0, A1, D1, D0], **q)
            F(f"{n}_n{i}b", [B1, B0, C0, C1], **q)
        q = dict(os=os_, avec=(f"{n}_i",), sans_os=tuple(t for t in TOUT if t != lot), sol=False, ciel=1.25, densite=0.7, devant=0.9)
        F(f"{n}_dedans", [v(U, V1, EI), v(U, V0, EI), v(-U, V0, EI), v(-U, V1, EI)], teinte=(0.93, 1.0, 0.80), **q)
        b = dict(os=os_, avec=(f"{n}_d", f"{n}_i"), sans_os=q["sans_os"], densite=0.5)
        F(f"{n}_tranche_h", [v(-U, V1, EI), v(-U, V1, E0), v(U, V1, E0), v(U, V1, EI)], **b)
        if f != "south":
            F(f"{n}_tranche_g", [v(-U, V1, EI), v(-U, V0, EI), v(-U, V0, E0), v(-U, V1, E0)], **b)
            F(f"{n}_tranche_d", [v(U, V1, E0), v(U, V0, E0), v(U, V0, EI), v(U, V1, EI)], **b)

    # ------------------------------------------------------------------------------------------------- plancher
    def fond(A):
        t = mat(A, "larmee", "tole_brute", photo="DiamondPlate008C", val=0.50, sat=0.3, echelle=15.0, crasse=0.75, distance=2.6, coulures=0.0, relief=1.2, usure=0.4)
        A.boite((-21.4, 4.0, -21.4), (21.4, 6.5, 21.4), fonce(A), 0.15, 2)
        A.boite((-20.6, 6.2, -20.6), (20.6, 6.8, 20.6), t, 0.10, 2)
        for x in (-10.4, 0.0, 10.4):
            A.boite((x - 0.45, 6.7, -20.2), (x + 0.45, 6.95, 20.2), alu(A), 0.12, 3, "z")
    D("fond_d", fond, "fond")
    a = dict(os="body", avec=("fond_d",), sans_os=("straps", "panel_f", "panel_l", "panel_r", "lid", "gear"))
    o.pave("fond", (-21.4, 4.0, -21.4), (21.4, 6.8, 21.4), "north west east up", densite=0.7, **a)

    # ------------------------------------------------------------------------------------------------- couvercle
    L0, L1, YA, YB, YC, YD, G = 24.4, 22.4, 33.0, 35.3, 36.9, 37.9, 13.6

    def couvercle(A):
        m = kaki(A, 2)
        A.boite((-L0, YA, -L0), (L0, YB, L0), m, 0.25, 4)
        P = [(-L0, YB - 0.2, -L0), (L0, YB - 0.2, -L0), (L0, YB - 0.2, L0), (-L0, YB - 0.2, L0), (-L1, YC, -L1), (L1, YC, -L1), (L1, YC, L1), (-L1, YC, L1)]
        A.forme(P, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m, "x", biseau=0.25)
        q = 0.9
        P = [(-G - q, YC - 0.1, -G - q), (G + q, YC - 0.1, -G - q), (G + q, YC - 0.1, G + q), (-G - q, YC - 0.1, G + q), (-G, YD, -G), (G, YD, -G), (G, YD, G), (-G, YD, G)]
        A.forme(P, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m, "x", biseau=0.25)
        parachute(A, "y", 0.0, 0.0, 19.0, YD - 0.02, 0.04)
        bande = mat(A, "bande", "raies", (0.64, 0.345, 0.012), (0.018, 0.017, 0.016), 3.4, 0.6)
        for s in (-1, 1):                                                                      # liseré jaune et noir sur le bord, boulons, anneaux de levage
            A.boite((-L0 + 0.7, YA + 0.55, s * L0 - 0.05), (L0 - 0.7, YB - 0.55, s * L0 + 0.05), bande, 0.04, 2)
            A.boite((s * L0 - 0.05, YA + 0.55, -L0 + 0.7), (s * L0 + 0.05, YB - 0.55, L0 - 0.7), bande, 0.04, 2)
            for t in (-1, 1):
                x, z = s * 19.6, t * 19.6
                A.boite((x - 1.7, YC - 0.05, z - 1.7), (x + 1.7, YC + 0.25, z + 1.7), fonce(A), 0.16, 3)
                A.tube([(x + 1.0 * math.cos(2 * math.pi * k / 20), YC + 0.42, z + 1.0 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 0.30, net(A), 10, ferme=True)
                for dx in (-1.25, 1.25):
                    for dz in (-1.25, 1.25):
                        A.tete((x + dx, YC + 0.25, z + dz), "up", 0.24, vis(A), 0.14)
            for u in (-11, -4, 4, 11):
                A.tete((u, YC, s * 20.6), "up", 0.34, vis(A), 0.2)
                A.tete((s * 20.6, YC, u), "up", 0.34, vis(A), 0.2)
    D("couvercle_d", couvercle, "lid")

    def sous_couvercle(A):
        A.boite((-L0 + 0.1, YA - 0.02, -L0 + 0.1), (L0 - 0.1, YA + 0.4, L0 - 0.1), mat(A, "gris", "tole_peinte", (0.105, 0.112, 0.105), ecaille=0.35, usure=0.8), 0.10, 2)
        j = mat(A, "joint", "gomme", (0.016, 0.016, 0.017), (0.07, 0.07, 0.07), 0.5, 0.1)
        for a_, b_ in (((-23.4, -23.4), (23.4, -21.8)), ((-23.4, 21.8), (23.4, 23.4)), ((-23.4, -21.8), (-21.8, 21.8)), ((21.8, -21.8), (23.4, 21.8))):
            A.boite((a_[0], YA - 0.4, a_[1]), (b_[0], YA + 0.1, b_[1]), j, 0.2, 3)
        for i in range(12):
            for k in range(12):
                x, z = -19.2 + i * 3.5, -19.2 + k * 3.5
                A.boite((x - 1.5, YA - 0.55, z - 1.5), (x + 1.5, YA + 0.1, z + 1.5), mousse(A), 0.55, 4)
    D("sous_d", sous_couvercle, "lid")
    a = dict(os="body/lid", avec=("couvercle_d",), sans_os=("straps",))
    o.pave("couv_bord", (-L0, YA, -L0), (L0, YB, L0), "north south west east", **a)

    def pyramide(nom, r0, y0, r1, y1, **k):
        for f in ("north", "south", "west", "east"):
            v = lambda u, y, e: vers(f, u, y, e)
            F(f"{nom}_{f}", [v(-r1, y1, r1), v(-r0, y0, r0), v(r0, y0, r0), v(r1, y1, r1)], **k)
        F(f"{nom}_up", [(-r1, y1, -r1), (-r1, y1, r1), (r1, y1, r1), (r1, y1, -r1)], **k)
    pyramide("couv_pan", L0, YB, L1, YC, **a)
    pyramide("couv_centre", G + 0.9, YC, G, YD, **dict(a, devant=0.5))
    F("couv_dessous", [(-L0, YA, L0), (-L0, YA, -L0), (L0, YA, -L0), (L0, YA, L0)], os="body/lid", avec=("sous_d",), sans_os=tuple(t for t in TOUT if t != "lid"), sol=False, ciel=1.25, densite=0.6, devant=0.8)

    # ------------------------------------------------------------------------------------------------- loquets
    def loquet(cx):
        def faire(A):
            m = net(A)
            A.boite((cx - 1.35, 21.6, -25.1), (cx + 1.35, 28.4, -24.4), m, 0.22, 4)
            A.boite((cx - 0.85, 22.6, -25.22), (cx + 0.85, 26.6, -25.0), fonce(A), 0.14, 3)
            A.boite((cx - 1.35, 21.6, -26.0), (cx + 1.35, 22.4, -24.6), m, 0.25, 4)
            A.cylindre((cx - 1.5, 28.2, -24.7), (cx + 1.5, 28.2, -24.7), 0.42, vis(A), 18, 0.05)
        return faire
    for n, cx in (("l", -9.0), ("r", 9.0)):
        D(f"loquet_{n}", loquet(cx), "latch")
        a = dict(os=f"body/panel_f/latch_{n}", avec=(f"loquet_{n}",), devant=1.3)
        o.pave(f"loquet_{n}", (cx - 1.35, 21.6, -25.1), (cx + 1.35, 28.6, -24.3), "north west east up down", **a)
        o.pave(f"loquet_{n}_b", (cx - 1.35, 21.6, -26.0), (cx + 1.35, 22.4, -25.1), "north west east up down", **a)

    # ------------------------------------------------------------------------------------------------- sangles à cliquet
    EP, LS = 0.32, 1.5
    TRAJET = [(-24.95, 4.4), (-24.95, 35.3), (-22.75, 37.25), (22.75, 37.25), (24.95, 35.3), (24.95, 4.4)]      # (le long, hauteur)

    TRAJETS = {"z": TRAJET, "x": [(a, b if b < 35 else b + 0.16) for a, b in TRAJET]}                                  # les unes passent par-dessus les autres
    AUTRES = {"z": ("sangle_xm", "sangle_xp"), "x": ("sangle_zm", "sangle_zp")}

    def sangle(axe, c):
        TRAJET = TRAJETS[axe]

        def pos(t, y, w):
            return (c + w, y, t) if axe == "z" else (t, y, c + w)

        def faire(A):
            m = sangle_m(A)
            for (t0, y0), (t1, y1) in zip(TRAJET, TRAJET[1:]):
                L = math.hypot(t1 - t0, y1 - y0)
                nt, ny = -(y1 - y0) / L, (t1 - t0) / L
                if nt * (t0 + t1) + ny * (y0 + y1 - 40) < 0:
                    nt, ny = -nt, -ny
                P = [pos(t0, y0, -LS), pos(t0, y0, LS), pos(t1, y1, LS), pos(t1, y1, -LS), pos(t0 - nt * EP, y0 - ny * EP, -LS), pos(t0 - nt * EP, y0 - ny * EP, LS), pos(t1 - nt * EP, y1 - ny * EP, LS),
                     pos(t1 - nt * EP, y1 - ny * EP, -LS)]
                A.forme(P, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, "y" if abs(y1 - y0) > abs(t1 - t0) else ("z" if axe == "z" else "x"), biseau=0.05)
            fil = mat(A, "couture", "uni", (0.20, 0.060, 0.005), 0.9, crasse=0.3)
            for s in (-1, 1):                                                                  # liserés cousus
                for w in (-LS + 0.32, LS - 0.32):
                    p, q = pos(s * 24.97, 4.6, w), pos(s * 24.97, 35.0, w)
                    A.cylindre(p, q, 0.06, fil, 8)
                p, q = [pos(s * 24.9, 12.4, -2.0), pos(s * 26.0, 15.6, 2.0)]                       # cliquet
                a_, b_ = [min(u, v) for u, v in zip(p, q)], [max(u, v) for u, v in zip(p, q)]
                A.boite(a_, b_, net(A), 0.25, 4)
                p, q = [pos(s * 25.9, 12.9, -1.35), pos(s * 26.12, 15.1, 1.35)]
                A.boite([min(u, v) for u, v in zip(p, q)], [max(u, v) for u, v in zip(p, q)], fonce(A), 0.12, 3)
                A.cylindre(pos(s * 25.7, 14.0, -2.15), pos(s * 25.7, 14.0, 2.15), 0.62, vis(A), 6, 0.05)
        return faire
    for axe, c in (("z", -17.0), ("z", 17.0), ("x", -17.0), ("x", 17.0)):
        n = f"sangle_{axe}{'m' if c < 0 else 'p'}"
        D(n, sangle(axe, c), "straps")
        pos = (lambda t, y, w: (c + w, y, t)) if axe == "z" else (lambda t, y, w: (t, y, c + w))
        a = dict(os="straps", avec=(n,), devant=0.25, sans=AUTRES[axe])
        import numpy as np
        for i, ((t0, y0), (t1, y1)) in enumerate(zip(TRAJETS[axe], TRAJETS[axe][1:])):
            m = np.array(pos((t0 + t1) / 2, (y0 + y1) / 2 - 20, 0), float)
            m[0 if axe == "z" else 2] = 0
            def orienter(pts, vers_):
                p = np.array(pts, float)
                return pts if np.cross(p[1] - p[0], p[2] - p[1]) @ np.array(vers_, float) > 0 else [pts[3], pts[2], pts[1], pts[0]]
            q = [pos(t1, y1, -LS), pos(t0, y0, -LS), pos(t0, y0, LS), pos(t1, y1, LS)]
            F(f"{n}_{i}", orienter(q, m), **dict(a, densite=0.8))
            L = math.hypot(t1 - t0, y1 - y0)
            nt, ny = -(y1 - y0) / L, (t1 - t0) / L
            if nt * (t0 + t1) + ny * (y0 + y1 - 40) < 0:
                nt, ny = -nt, -ny
            for s in (-1, 1):                                                                  # tranches de la sangle
                q = [pos(t1, y1, s * LS), pos(t0, y0, s * LS), pos(t0 - nt * EP, y0 - ny * EP, s * LS), pos(t1 - nt * EP, y1 - ny * EP, s * LS)]
                F(f"{n}_{i}t{'m' if s < 0 else 'p'}", orienter(q, pos(0, 0, 0) and ((s, 0, 0) if axe == "z" else (0, 0, s))), **dict(a, densite=0.35))
        for s in (-1, 1):
            p, q = pos(s * 24.95, 12.4, -2.0), pos(s * 26.0, 15.6, 2.0)
            p, q = [min(u, v) for u, v in zip(p, q)], [max(u, v) for u, v in zip(p, q)]
            dehors = {("z", -1): "north", ("z", 1): "south", ("x", -1): "west", ("x", 1): "east"}[(axe, s)]
            cotes = "west east" if axe == "z" else "north south"
            o.pave(f"{n}_c{'m' if s < 0 else 'p'}", p, q, f"{dehors} up down {cotes}", **dict(a, devant=0.4))

    # ------------------------------------------------------------------------------------------------- balise
    def balise(A):
        A.boite((-1.9, 25.2, 22.8), (1.9, 29.0, 24.6), fonce(A), 0.25, 4)
        for x in (-1.5, 1.5):
            for y in (25.6, 28.6):
                A.tete((x, y, 24.6), "south", 0.2, vis(A), 0.12)
        A.cylindre((0, 27.1, 24.5), (0, 27.1, 24.75), 1.45, net(A), 28, 0.06)
    D("balise_d", balise, "paroi")
    o.pave("balise", (-1.9, 25.2, 22.9), (1.9, 29.0, 24.6), "south west east up down", os="body", avec=("balise_d",), sans_os=("straps",))
    D("flash_d", lambda A: A.boite((-1.2, 25.9, 24.6), (1.2, 28.3, 25.4), mat(A, "flash", "verre_lampe", (1.0, 0.10, 0.03), (0.2, 0.02, 0.01), True, 0.0, 27.1, 1.3, "z", 3.0), 0.3, 4), "flash", sans_ombre=True)
    o.pave("flash", (-1.2, 25.9, 24.6), (1.2, 28.3, 25.4), "south west east up down", os="emit_strobe", avec=("flash_d",), lumineux=True)

    # ------------------------------------------------------------------------------------------------- contenu : six objets
    SEUL = tuple(t for t in TOUT if t != "gear")

    def objet(i, nom, a_, b_, detail, faces="north south west east up", **k):
        D(f"{nom}_d", detail, f"gear_{i}")
        o.pave(nom, a_, b_, faces, os=f"gear/gear_{i}", avec=(f"{nom}_d",), sans_os=SEUL + tuple(f"gear_{j}" for j in range(6) if j != i), ciel=1.05, **k)

    def malle_arme(A):
        p = mat(A, "polymere", "polymere", (0.034, 0.036, 0.038), (0.15, 0.152, 0.16))
        A.boite((-19, 6.8, 8), (19, 9.9, 19), p, 0.45, 5)
        A.boite((-19, 10.05, 8), (19, 12.8, 19), p, 0.55, 5)
        A.boite((-18.6, 9.7, 8.3), (18.6, 10.2, 18.7), noir(A), 0.1, 2)
        for x in (-13, -4.5, 4.5, 13):
            A.boite((x - 1.0, 8.6, 7.75), (x + 1.0, 11.6, 8.3), mat(A, "orange_c", "uni", (0.55, 0.16, 0.012), 0.4, crasse=0.6, usure=0.7, usure_c=(0.8, 0.45, 0.2)), 0.16, 4)
        A.boite((-2.6, 8.9, 7.55), (2.6, 9.7, 8.2), p, 0.25, 4)
        for x in range(-16, 17, 4):
            A.boite((x - 0.7, 12.6, 8.8), (x + 0.7, 12.98, 18.2), p, 0.2, 4, "z")
    objet(0, "malle", (-19, 6.8, 8), (19, 12.8, 19), malle_arme)

    def caisse_m(x0):
        def faire(A):
            m = kaki(A, 1)
            A.boite((x0, 6.8, -19), (x0 + 6, 13.3, -7), m, 0.3, 4)
            A.boite((x0 - 0.15, 13.2, -19.15), (x0 + 6.15, 14.6, -6.85), m, 0.3, 4)
            j = mat(A, "jaune_c", "tole_peinte", (0.60, 0.40, 0.045), ecaille=0.6, usure=0.6, rouille=0.0, bosses=0.0, crasse=0.6)
            for s, x in ((-1, x0), (1, x0 + 6)):
                A.boite((x - 0.02, 8.6, -17.4), (x + 0.02, 9.5, -8.6), j, 0)
            A.boite((x0 + 0.02, 9.6, -19.03), (x0 + 5.98, 10.6, -18.9), j, 0.0)
            A.boite((x0 + 2.0, 8.6, -19.5), (x0 + 4.0, 13.6, -18.9), net(A), 0.2, 4)
            A.tube([(x0 + 1.2, 14.5, -13), (x0 + 1.2, 15.2, -13), (x0 + 4.8, 15.2, -13), (x0 + 4.8, 14.5, -13)], 0.28, net(A), 12)
            A.boite((x0 + 0.9, 14.45, -17.6), (x0 + 5.1, 14.75, -8.4), m, 0.12, 3)
        return faire
    objet(1, "mun_a", (-20, 6.8, -19), (-14, 14.7, -7), caisse_m(-20))
    objet(1, "mun_b", (-13, 6.8, -19), (-7, 14.7, -7), caisse_m(-13))

    def caisse_bois(A):
        r = alea("bois_l")
        ms = [mat(A, f"bois{i}", "bois_brut", val=v, sat=0.8, teinte=(1.0, 0.86, 0.62), photo=p, echelle=22.0) for i, (v, p) in enumerate(((1.1, "Wood060"), (1.35, "Wood062"), (0.95, "Wood060")))]
        for i in range(4):
            y = 6.8 + i * 2.5
            for a_, b_, fil in (((7, y + 0.06, -20), (20, y + 2.44, -19.2), "x"), ((7, y + 0.06, -8.8), (20, y + 2.44, -8), "x"), ((7, y + 0.06, -19.4), (7.8, y + 2.44, -8.6), "z"),
                                ((19.2, y + 0.06, -19.4), (20, y + 2.44, -8.6), "z")):
                A.boite(a_, b_, ms[r.randrange(3)], 0.16, 3, fil)
        for i in range(5):
            A.boite((7, 16.2, -20 + i * 2.4 + 0.05), (20, 16.8, -20 + (i + 1) * 2.4 - 0.05), ms[i % 3], 0.16, 3, "x")
        A.boite((7.4, 7, -19.6), (19.6, 16.3, -8.4), noir(A), 0)
        for x in (8.4, 18.6):
            for z in (-20.0, -8.0):
                A.boite((x - 0.7, 6.8, z - 0.18), (x + 0.7, 16.8, z + 0.18), ms[1], 0.14, 3, "y")
                for y in (8.0, 10.5, 13.0, 15.6):
                    A.tete((x, y, z + (0.18 if z > -10 else -0.18)), "south" if z > -10 else "north", 0.22, vis(A), 0.1)
        A.boite((12.7, 6.7, -20.2), (14.3, 16.95, -7.8), fonce(A), 0.05, 2)
    objet(2, "bois_l", (7, 6.8, -20.1), (20, 16.9, -7.9), caisse_bois)

    def caisse_grise(A):
        g = mat(A, "gris_v", "tole_peinte", (0.115, 0.125, 0.13), ecaille=0.45, usure=1.0, rouille=0.1, crasse=0.7)
        A.boite((-5, 6.8, -18), (5, 13.8, -6), g, 0.35, 4)
        A.boite((-5.06, 11.2, -18.06), (5.06, 11.55, -5.94), noir(A), 0.1, 2)
        for x in (-3.0, 3.0):
            A.boite((x - 0.8, 10.2, -18.35), (x + 0.8, 12.8, -17.9), net(A), 0.16, 4)
        A.boite((-5.03, 8.0, -17), (5.03, 9.0, -7), mat(A, "bande", "raies", (0.64, 0.345, 0.012), (0.018, 0.017, 0.016), 3.4, 0.6), 0.02, 1)
    objet(3, "grise", (-5, 6.8, -18), (5, 13.8, -6), caisse_grise)

    def trousse(A):
        r = mat(A, "rouge_t", "toile", (0.40, 0.013, 0.012), 0.34, usure=0.6, crasse=0.75, trame=0.12, tache=0.12)
        b = mat(A, "blanc_t", "uni", (0.66, 0.655, 0.62), 0.6, crasse=0.6, grain=0.06)
        A.boite((-4.5, 13.8, -17.5), (4.5, 19.8, -6.5), r, 0.8, 6)
        A.boite((-4.55, 16.7, -17.0), (4.55, 17.05, -7.0), noir(A), 0.1, 2)
        from boites import croix
        croix(A, 0.0, -12.0, 19.8, 2.6, b, 0.09)
        croix(A, 0.0, 15.35, -17.5, 1.3, b, -0.08, plan="z")
        A.boite((-2.0, 17.6, -17.75), (2.0, 18.4, -17.3), mat(A, "sangle_n", "toile", (0.030, 0.030, 0.028), 0.4), 0.15, 3)
    objet(3, "trousse_l", (-4.5, 13.8, -17.5), (4.5, 19.8, -6.5), trousse)

    def jerrican(A):
        m = kaki(A, 0)
        A.boite((12, 6.8, -4), (19, 18.6, 6), m, 0.6, 5, "y")
        for x in (12.0, 19.0):
            for s in (-1, 1):
                q = A.boite((x - 0.14, 12.3, -5.0), (x + 0.14, 13.3, 7.0), m, 0.14, 4)
                q.rotation_euler = (s * 0.86, 0, 0)
        for z in (-2.2, 0.2, 2.6):
            A.boite((13.4, 18.4, z - 0.4), (13.9, 19.8, z + 0.4), m, 0.14, 3)
            A.boite((17.1, 18.4, z - 0.4), (17.6, 19.8, z + 0.4), m, 0.14, 3)
            A.boite((13.4, 19.1, z - 0.42), (17.6, 19.8, z + 0.42), m, 0.2, 4)
        A.cylindre((15.5, 18.4, 4.6), (15.5, 20.0, 4.6), 0.95, net(A), 22, 0.1)
    objet(4, "jerrican_l", (12, 6.8, -4), (19, 18.6, 6), jerrican)
    o.pave("jerrican_a", (13.4, 18.6, -2.7), (17.6, 19.8, 3.1), "west east up north south", os="gear/gear_4", avec=("jerrican_l_d",), sans_os=SEUL, ajour=True, devant=0.2)
    o.pave("jerrican_b", (14.6, 18.6, 3.7), (16.4, 20.0, 5.5), "west east up north south", os="gear/gear_4", avec=("jerrican_l_d",), sans_os=SEUL)

    def radio(A):
        m = kaki(A, 2)
        A.boite((-15, 12.8, 9.5), (-3, 19.3, 17.5), m, 0.35, 4)
        A.boite((-14.4, 13.4, 9.3), (-3.6, 18.7, 9.8), fonce(A), 0.2, 4)
        A.boite((-13.6, 15.9, 9.15), (-8.8, 18.0, 9.4), mat(A, "cadran_r", "uni", (0.30, 0.42, 0.12), 0.3, crasse=0.4, brillant=0.6), 0.08, 3)
        for x, y, r in ((-7.4, 17.0, 0.85), (-5.0, 17.0, 0.85), (-12.6, 14.5, 0.55), (-10.6, 14.5, 0.55), (-8.6, 14.5, 0.55)):
            A.cylindre((x, y, 8.95), (x, y, 9.5), r, net(A) if r > 0.6 else noir(A), 22, 0.08)
            A.boite((x - 0.08, y, 8.88), (x + 0.08, y + r * 0.9, 9.0), mat(A, "blanc_t", "uni", (0.66, 0.655, 0.62), 0.6), 0.02, 1)
        for k in range(5):
            A.boite((-6.4, 13.8 + k * 0.42, 9.1), (-4.2, 13.98 + k * 0.42, 9.4), noir(A), 0.03, 1)
        A.boite((-12.0, 19.2, 12.9), (-6.0, 19.9, 14.1), fonce(A), 0.25, 4)
    objet(5, "radio", (-15, 12.8, 9.3), (-3, 19.4, 17.5), radio)
    D("antenne_l", lambda A: (A.cylindre((-13, 19.2, 11.5), (-13, 20.6, 11.5), 0.55, noir(A), 16), A.cylindre((-13, 20.4, 11.5), (-13, 28.3, 11.5), 0.26, fonce(A), 14)), "gear_5")
    o.pave("antenne_l", (-13.4, 19.4, 11.1), (-12.6, 28.3, 11.9), "north south west east up", os="gear/gear_5", avec=("antenne_l",), sans_os=SEUL, densite=0.7)
    o.reglage = {"accent": 0.5}
    o.os_geo, o.passes = OS, PASSES
    return o
