"""Conteneurs de butin refaits, T5 : optiques, transmissions, mission de secours, munitions lourdes (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_11" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_11", _Path(__file__).resolve().parent / "conteneurs_11.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_11"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_11"]).items() if not k.startswith("_")})
BLEU_O, BLANC_O, ENCRE = "#4b7599", "#cfd0c6", "#23272b"


def bleu_o(T, g=0, coul=BLEU_O): peinture(T, coul, 8001 + g, 0.45, 0.18); T.ombre_bord(0.10, 0.35)


def mousse(T, coul="#2b2f31", pas=1.1):
    """Mousse à picots d'une valise."""
    T.fond(coul); q = np.sin(T.s * 2 * math.pi / pas) * np.sin(T.t * 2 * math.pi / pas); T.h += 0.35 * q; T.c *= (0.88 + 0.30 * q)[..., None]; T.ombre_bord(0.25, 0.6)


def creuse(T, d, prof=0.3): T.h = np.where(d < 0.16, 0.0, T.h); T.c *= (1 - 0.55 * np.exp(-np.maximum(d, 0) / 0.18) * (d > 0))[..., None]; T.mettre(d - 0.16, "#101213", 1, haut=-prof)


def lunette(T, x, y, l, coul="#1b1d1f"):
    """Lunette de tir couchée dans la mousse, vue de dessus."""
    F = (T.rect(x, y - 0.62, x + l * 0.28, y + 0.62, 0.15), T.rect(x + l * 0.24, y - 0.34, x + l * 0.80, y + 0.34), T.rect(x + l * 0.76, y - 0.50, x + l, y + 0.50, 0.15), T.rect(x + l * 0.44, y - 0.66, x + l * 0.58, y + 0.66, 0.1)); d = np.minimum.reduce(F); creuse(T, d); T.mettre(d, coul, 1, haut=0.45, rond=0.3, brillant=0.4); T.mettre(np.maximum(d + 0.1, np.abs(T.t - y + 0.18) - 0.07), "#7b8285", 0.7); T.mettre(T.rect(x, y - 0.5, x + 0.28, y + 0.5), "#5a8094", 1)


def rack(o, w, h, p, coque, face, e=0.7, creux=0.9, D=4.0, DA=5.6, nom=None):
    """Coffret ouvert devant : coque, cadre et façade en retrait ; dos en z = 0, centre en x, posé au sol."""
    x = w / 2; c = (coque, {"D": D}); o.boite((-x, 0, 0), (x, h, p), None, "", cle=nom, g=c, d=c, h=(coque, {"D": D}))
    with o.place(0, h / 2, p, rx=90): bord_ouvert(o, -x, x, -h / 2, h / 2, 0, coque, e, D)
    cavite(o, -x + e, e, p - creux, x - e, h - e, p, assombri(coque, 0.5), "gdhb", 2.4); z = p - creux; o.plan([(-x + e, h - e, z), (x - e, h - e, z), (x - e, e, z), (-x + e, e, z)], face, D=DA, ao=0.5)


def masque_gaz(o):
    """Masque à gaz posé sur la nuque : verres ronds, cartouche filtrante, brides."""
    n = lambda T: (caoutchouc(T, "#26292a", 8021), T.ombre_bord(0.15, 0.3)); f = lambda T: (peinture(T, "#59603f", 8022, 0.3, 0.12), T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.12, "#2f3422", 0.9))
    def face(T): n(T); [(T.mettre(T.disque(T.w / 2 + s * 0.78, T.h_ * 0.40, 0.62), "#6b7073", 1, haut=0.2), T.mettre(T.disque(T.w / 2 + s * 0.78, T.h_ * 0.40, 0.47), "#4a6a76", 1), T.mettre(T.trait(T.w / 2 + s * 0.78 - 0.25, T.h_ * 0.40 + 0.15, T.w / 2 + s * 0.78 + 0.1, T.h_ * 0.40 - 0.25, 0.12), "#b9ccd2", 0.8)) for s in (-1, 1)]; T.mettre(T.disque(T.w / 2, T.h_ * 0.80, 0.55), "#1a1c1d", 1, haut=0.3)
    with o.piece("masqueg"): o.cylindre((0, 0, 0), (0, 1, 0), [(1.5, 1.5), (2.0, 0.6), (1.9, 0)], 6, n, haut=face, D=4.6, avant=(0, 0, 1)); o.cylindre((0, 1.1, 1.35), (0, 0.6, 1), [(0.85, 1.4), (0.85, 0)], 6, f, haut=lambda T: (f(T), T.mettre(np.minimum(np.abs((T.s / 0.4) % 1 - 0.5), np.abs((T.t / 0.4) % 1 - 0.5)) * 0.4 - 0.05, "#2f3422", 0.8)), D=4.6)


def cartouche_filtre(o, couche=False):
    """Cartouche filtrante de masque."""
    f = lambda T: (peinture(T, "#59603f", 8022, 0.3, 0.12), T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.12, "#2f3422", 0.9)); h = lambda T: (peinture(T, "#6b7350", 8023, 0.3, 0.12), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.55)) - 0.12, "#23261b", 1), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.3), "#17190f", 1))
    with o.piece("filtre"): o.cylindre((0, 0, 0), (0, 1, 0), [(0.95, 1.5), (0.95, 0)], 7, f, haut=h, D=4.6)


# ------------------------------------------------------------------------------------------------ optiques
@ouvrable("t5_caisse_optiques", (1, 1, 1), matiere="metal")
def t5_caisse_optiques(o):
    """Valise d'optiques ouverte sur sa caisse verte : lunettes couchées dans la mousse, jumelles et lunette au sol."""
    v = lambda T: (plastique(T, "#5d6444", 8031, 0.25, 0.5), T.crasse(0.2, 8032), [T.mettre(np.abs(T.s - T.w * q) - 0.45, "#68704d", 1, haut=0.25, rond=0.12) for q in (0.12, 0.88)] if T.w > 6 else None, T.ombre_bord(0.1, 0.35))
    def av(T): v(T); T.texte("OPTIQUE", T.w / 2, T.h_ * 0.62, 1.6, BLANC_M, force=0.95); [T.mettre(T.rect(T.w * q - 0.6, 0.0, T.w * q + 0.6, 1.3, 0.1), "#2a2d2b", 1, haut=0.35, rond=0.12) for q in (0.28, 0.72)]
    c = (lambda T: (v(T), T.mettre(np.abs(T.rect(T.w / 2 - 1.4, 1.4, T.w / 2 + 1.4, 2.7, 0.3)) - 0.2, "#17190f", 1, haut=0.35, rond=0.12)), {"D": 4})
    with o.place(7.8, 0, 4.7): o.boite((-6.0, 0, -4.1), (6.0, 5.4, 4.1), None, "", a=(av, {"D": 5}), g=c, d=c, h=(v, {"D": 3.6}))
    def ded(T): mousse(T); lunette(T, 0.7, 1.3, T.w - 1.4); lunette(T, 0.7, 3.0, T.w * 0.62, "#3b3f38"); d = T.rect(T.w * 0.74, 2.3, T.w - 0.6, 4.6, 0.3); creuse(T, d); T.mettre(d, "#59603f", 1, haut=0.4, rond=0.3); T.mettre(T.disque(T.w * 0.74 + 0.95, 3.45, 0.6), "#1b1d1f", 1, haut=0.5); d = T.rect(0.8, 4.1, T.w * 0.6, 4.7, 0.2); creuse(T, d); T.mettre(d, "#8d9294", 1, haut=0.35, rond=0.2)
    with o.place(7.8, 5.4, 4.9, ry=2): coffre(o, 10.6, 2.4, 6.4, noir_p, ded, 0.7, 0.9, 95, lambda T: (noir_p(T), [T.mettre(T.rect(T.w * q - 0.55, 0.0, T.w * q + 0.55, 1.2, 0.1), "#8d9294", 1, haut=0.3, rond=0.1) for q in (0.24, 0.76)], T.mettre(np.abs(T.rect(T.w / 2 - 1.3, 0.5, T.w / 2 + 1.3, 1.5, 0.3)) - 0.2, "#101213", 1, haut=0.4)), lambda T: mousse(T, "#2f3436", 1.3), noir_p, 0.5, 4, 5.4)
    with o.place(10.6, 0, 12.0, ry=-18): jumelles(o)
    n = avec(caoutchouc, "#232527", 8035); vr = lambda T: (n(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.38), "#4f7486", 1), T.mettre(T.disque(T.w * 0.4, T.h_ * 0.4, T.w * 0.12), "#b9ccd2", 0.9))
    with o.place(5.0, 0.75, 12.6, ry=24): o.cylindre((-2.6, 0, 0), (1, 0, 0), [(0.75, 5.0), (0.75, 3.6), (0.42, 3.0), (0.5, 0)], 6, n, haut=vr, bas=vr, D=4.4, plein=False)


# ------------------------------------------------------------------------------------------------ poste d'observation
@meuble("t5_poste_observation", (1, 1, 1), matiere="metal")
def t5_poste_observation(o):
    """Jumelles d'observation sur trépied, derrière une rangée de sacs de sable ; carnet, thermos et valise."""
    n = avec(peinture, "#3b4038", 8041, 0.4, 0.15); g_ = avec(caoutchouc, "#222426", 8042); vr = lambda T: (g_(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.38), "#4f7486", 1), T.mettre(T.disque(T.w * 0.4, T.h_ * 0.4, T.w * 0.12), "#b9ccd2", 0.9)); C = np.array((7.8, 8.2, 5.6))
    for x, z in ((4.0, 2.8), (11.4, 2.6), (7.9, 9.6)): o.barre((x, 0, z), tuple(C), 0.55, 0.55, n, "ahr", D=3.4, cle="pied")
    o.cylindre((7.8, 7.6, 5.6), (0, 1, 0), [(0.6, 1.6), (0.9, 0.9), (0.9, 0)], 6, n, D=4)
    with o.place(7.8, 9.0, 5.6, ry=34, rx=4):
        o.boite((-1.5, 0, -0.9), (1.5, 0.5, 0.9), n, "agdh", D=4)
        for s in (-1, 1): o.cylindre((s * 0.95, 1.15, -2.4), (0, 0, 1), [(0.92, 5.0), (0.92, 2.8), (0.6, 2.0), (0.6, 0)], 6, g_, haut=vr, bas=g_, D=4.4, plein=False, avant=(0, -1, 0), cle="tubeo")
        o.boite((-0.7, 0.6, -1.2), (0.7, 1.7, 0.8), g_, "agdh", D=4)
    C_ = ("#a08c62", "#8f7d58", "#aa986e")
    def sac(k):
        def to(T): toile_jute(T, C_[k], 8043 + k); T.h += 0.3 * bruit3(T.P, 0.6, 8044 + k, 3); T.c *= (0.86 + 0.26 * bruit3(T.P, 0.6, 8045 + k, 3))[..., None]
        with o.piece("sacob%d" % k): o.coussin((-1.95, 0, -1.4), (1.95, 2.0, 1.4), to, 0.7, "agd", D=3.6, h=lambda T: (to(T), T.mettre(np.abs(T.s - 0.4) - 0.1, "#5a4c30", 0.8)))
    for i, x in enumerate((2.6, 6.2, 9.8, 13.2)):
        with o.place(x, 0, 12.6 + 0.2 * (i % 2), ry=(4, -5, 3, -7)[i]): sac(i % 3)
    with o.place(3.0, 0, 5.2, ry=12): o.boite((-1.9, 0, -2.4), (1.9, 2.0, 2.4), noir_p, "agd", D=4, h=(lambda T: (noir_p(T), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.2)) - 0.12, "#101213", 0.8, haut=-0.2), T.mettre(T.rect(0.9, 1.2, T.w - 0.9, 2.6), "#cfc9ab", 0.9), lignes(T, 1.1, 1.4, T.w - 1.1, 2.4, 0.4, ENCRE, 0.85, 3, 0.14, 0)), {"D": 5}))
    def carnet(T): papier(T, "#d8d1b4", 8047, 0.25); T.mettre(np.abs(T.t - 0.25) - 0.12, "#8a3a2c", 0.9); lignes(T, 0.4, 0.8, T.w - 0.4, T.h_ * 0.5, 0.36, "#3a3d42", 0.8, 3, 0.12, 0); T.mettre(ligne_souple(T, [(0.4, T.h_ * 0.8), (T.w * 0.4, T.h_ * 0.62), (T.w - 0.4, T.h_ * 0.78)]) - 0.08, "#3a3d42", 0.9)
    with o.place(12.6, 0, 6.6, ry=-24): o.boite((-1.4, 0, -1.7), (1.4, 0.4, 1.7), avec(papier, "#b9b08c"), "agd", D=4, h=(carnet, {"D": 6}))
    with o.place(13.4, 0, 3.0): o.cylindre((0, 0, 0), (0, 1, 0), [(0.7, 3.6), (0.85, 2.7), (0.85, 0)], 6, lambda T: (peinture(T, "#3f5a44" if T.h_ > 2 else "#a9adb0", 8048, 0.3, 0.1)), haut=avec(uni("#a9adb0")), D=4.4, plein=False)


# ------------------------------------------------------------------------------------------------ transmissions
@meuble("t5_caisse_transmissions", (1, 1, 1), matiere="metal")
def t5_caisse_transmissions(o):
    """Baie de transmissions : trois postes à cadrans dans leur caisse, couvercle posé à côté, câble lové et combiné."""
    v = lambda T: (plastique(T, "#5d6444", 8051, 0.25, 0.5), T.crasse(0.2, 8052), T.ombre_bord(0.1, 0.35), [T.mettre(np.abs(T.s - T.w * q) - 0.4, "#68704d", 1, haut=0.2, rond=0.12) for q in (0.2, 0.8)] if T.h_ > 3 else None)
    def face(T):
        T.fond("#17191a"); h = T.h_ / 3
        for i in range(3):
            y = h * i; T.mettre(T.rect(0.12, y + 0.1, T.w - 0.12, y + h - 0.1, 0.05), ("#3b4038", "#4a5036", "#33373a")[i], 1, haut=0.15, rond=0.08); [T.mettre(T.rect(x, y + 0.4, x + 0.3, y + h - 0.4, 0.1), "#8d9294", 1, haut=0.4, rond=0.1) for x in (0.35, T.w - 0.65)]; m = y + h / 2
            if i == 0: T.mettre(T.rect(1.2, m - 0.55, 4.0, m + 0.5, 0.05), "#101c14", 1); T.texte("47.25", 2.6, m, 0.66, "#8fd08a", force=1); [T.mettre(T.disque(4.9 + 1.25 * k, m, 0.46), "#121415", 1, haut=0.4, rond=0.2) for k in range(3)]; voyant(T, 8.6, m, 0.24, "#c9402c")
            if i == 1: [cadran(T, 1.9 + 1.7 * k, m, 0.62, 0.3 + 0.3 * k, "#d6cfb0") for k in range(2)]; persiennes(T, 5.0, y + 0.45, 7.6, y + h - 0.35, 0.42); voyant(T, 8.6, m, 0.24, "#58d060")
            if i == 2: [T.mettre(T.disque(1.7 + 1.0 * k, m - 0.3, 0.32), "#a48c4e", 1, haut=0.3) for k in range(5)]; [T.mettre(T.disque(1.7 + 1.0 * k, m - 0.3, 0.14), "#17150f", 1) for k in range(5)]; T.mettre(T.rect(6.6, m - 0.5, 8.9, m + 0.45, 0.05), "#cfc9ab", 0.9); lignes(T, 6.8, m - 0.35, 8.7, m + 0.35, 0.34, ENCRE, 0.85, 3, 0.12, 0)
    with o.place(6.8, 0, 0.8): rack(o, 11.2, 8.0, 8.8, v, face, 0.65, 0.9, 4, 6)
    with o.place(13.2, 0, 5.6, ry=-84, rx=-12): o.boite((-4.2, 0, -0.35), (4.2, 7.4, 0.35), None, "", a=(lambda T: (v(T), T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)) - 0.1, "#3f452c", 0.8)), {"D": 3.4}), r=(assombri(v, 0.8), {"D": 3}), h=(v, {"D": 3}), g=(v, {"D": 3}), d=(v, {"D": 3}))
    ajouree(o.plan([(8.0, 0.12, 9.8), (12.6, 0.12, 9.8), (12.6, 0.12, 14.0), (8.0, 0.12, 14.0)], corde_lovee("#26292a", 2.0), D=5.4, ao=0.3))
    with o.place(4.4, 0, 12.0, ry=20): MI.combine(o)


# ------------------------------------------------------------------------------------------------ batteries
@meuble("t5_bloc_batteries", (1, 1, 1), matiere="metal")
def t5_bloc_batteries(o):
    """Bac de batteries reliées par des barres de cuivre, deux posées dessus, chargeur et pinces rouge et noire."""
    def ded(T):
        T.fond("#121412"); n, m = 5, 2
        for i in range(n):
            for j in range(m):
                x0, y0, x1, y1 = T.w * i / n + 0.12, T.h_ * j / m + 0.12, T.w * (i + 1) / n - 0.12, T.h_ * (j + 1) / m - 0.12; T.mettre(T.rect(x0, y0, x1, y1, 0.1), "#4c533a", 1, haut=0.3, rond=0.15); [T.mettre(T.disque(x0 + 0.55 + 0.62 * k, (y0 + y1) / 2, 0.22), "#c9b77a", 1, haut=0.35) for k in range(3)]; [T.mettre(T.disque(x, y0 + 0.6, 0.34), c, 1, haut=0.45, rond=0.2) for x, c in ((x0 + 0.5, "#a5281e"), (x1 - 0.5, "#1b1d1f"))]
                if i < n - 1: T.mettre(T.rect(x1 - 0.5, y0 + 0.46, x1 + 0.74, y0 + 0.74), CUIVRE_C, 1, haut=0.55, rond=0.1)
        T.ombre_bord(0.3, 0.6)
    P_ = bois_m("BATTERIES", "", None, (0.10, 0.90), 41, JAUNE_M, 1.5, 1.7, y=0.52)
    with o.place(8.0, 0, 7.4): caisse_ouverte(o, 15.4, 4.0, 9.8, P_, ded, 0.7)
    b = lambda T: (plastique(T, "#4c533a", 8061, 0.3, 0.4), T.ombre_bord(0.12, 0.3))
    def bd(T): b(T); T.mettre(T.rect(0.3, T.h_ * 0.20, T.w - 0.3, T.h_ * 0.92, 0.05), "#c9b77a", 1); T.texte("24V", T.w / 2, T.h_ * 0.56, 1.35, ENCRE, force=1.0)
    def dh(T): b(T); [T.mettre(T.disque(0.8 + 0.75 * k, T.h_ / 2, 0.24), "#c9b77a", 1, haut=0.3) for k in range(4)]
    for x, z, a in ((6.2, 6.2, 8), (11.0, 7.0, -12)):
        with o.place(x, 3.3, z, ry=a), o.piece("batt24"): o.boite((-1.9, 0, -1.4), (1.9, 2.4, 1.4), b, "gd", D=4.4, a=(bd, {"D": 5.6}), r=(b, {"D": 2}), h=(dh, {"D": 5})); [o.boite((x_ - 0.25, 2.4, -1.0), (x_ + 0.25, 2.9, -0.5), avec(uni(c)), "agdh", D=4, cle="borne%d" % (x_ > 0)) for x_, c in ((-1.4, "#a5281e"), (1.4, "#1b1d1f"))]
    m = lambda T: (peinture(T, "#3b4038", 8063, 0.4, 0.15), T.ombre_bord(0.12, 0.3))
    with o.place(5.2, 0, 14.0, ry=-9): o.boite((-2.6, 0, -1.4), (2.6, 2.6, 1.4), m, "gd", D=4, h=(lambda T: (m(T), T.mettre(np.abs(T.rect(1.0, 0.8, T.w - 1.0, T.h_ - 0.8, 0.3)) - 0.2, "#17190f", 1, haut=0.35)), {"D": 4}), a=(lambda T: (m(T), cadran(T, 1.5, 1.3, 0.85, 0.7), voyant(T, 3.1, 0.8, 0.22, "#58d060"), voyant(T, 3.1, 1.7, 0.22, "#c9402c"), T.mettre(T.disque(4.2, 1.3, 0.5), "#121415", 1, haut=0.4, rond=0.2)), {"D": 6}))
    for c, P in (("#a5281e", [(7.6, 1.2, 14.0), (9.6, 0.25, 14.4), (12.2, 0.25, 13.8)]), ("#1b1d1f", [(7.6, 0.8, 13.4), (10.0, 0.25, 13.2), (12.6, 0.25, 12.9)])): fil(o, P, 0.17, avec(caoutchouc, c, 8065), 3, 2.6); q = P[-1]; o.boite((q[0] - 0.2, 0, q[2] - 0.3), (q[0] + 1.3, 0.6, q[2] + 0.3), avec(uni(c)), "agdh", D=4, cle="pince" + c)


# ------------------------------------------------------------------------------------------------ groupe électrogène
@meuble("t5_groupe_electrogene", (2, 1, 1), matiere="metal")
def t5_groupe_electrogene(o):
    """Groupe électrogène de campagne : châssis tubulaire, moteur à ailettes, alternateur, réservoir et tableau à voltmètre."""
    n = avec(peinture, "#2f3334", 8071, 0.6, 0.15); v = lambda T: (peinture(T, "#5d6444", 8072, 0.5, 0.2), T.ombre_bord(0.1, 0.35)); x0, x1, z0, z1, H = 3.0, 27.6, 1.8, 11.6, 9.6
    for z in (z0, z1): o.barre((x0, 0.9, z), (x1, 0.9, z), 0.7, 0.7, n, "ahgdr", D=2.6, cle="long"); o.barre((x0, H, z), (x1, H, z), 0.7, 0.7, n, "ahgdrb", D=2.6, cle="longh"); [o.barre((x, 0.9, z), (x, H, z), 0.7, 0.7, n, "ahr" + ("b" if z < 5 else ""), haut=(0, 0, 1), D=2.6, cle="mont") for x in (x0 + 0.35, x1 - 0.35)]
    for x in (x0 + 0.35, x1 - 0.35): o.barre((x, H, z0), (x, H, z1), 0.7, 0.7, n, "ahr", D=2.6, cle="trav")
    o.boite((x0 + 0.6, 0.6, z0 + 0.4), (x1 - 0.6, 1.3, z1 - 0.4), assombri(n, 0.8), "h", D=2.4)
    # moteur et réservoir
    fe = avec(fonte, "#5b5f5e", 8073, 0.3)
    def ail(T): fe(T); T.mettre(np.abs((T.t / 0.62) % 1 - 0.5) - 0.17, "#17191a", 0.9, haut=-0.3)
    def lanceur(T): ail(T); q = T.disque(T.w / 2, T.h_ * 0.52, 0); T.mettre(q - 1.75, "#9a2c22", 1, haut=0.3, rond=0.15); a = np.arctan2(T.t - T.h_ * 0.52, T.s - T.w / 2); T.mettre(np.where((q > 0.6) & (q < 1.5), np.abs(((a / (2 * math.pi)) * 8) % 1 - 0.5) - 0.24, 9), "#17191a", 1); T.mettre(q - 0.4, "#c9c4b0", 1, haut=0.4)
    c = (ail, {"D": 3.4}); o.boite((4.8, 1.3, 3.0), (11.8, 6.0, 10.4), None, "", a=(lanceur, {"D": 4.4}), g=c, d=(assombri(ail, 0.8), {"D": 2.4}))
    o.coussin((4.4, 6.0, 2.6), (15.4, 9.0, 10.8), v, 0.8, "agd", D=3.6, a=lambda T: (v(T), (danger(T, 1.6, T.h_ / 2, 1.5), T.texte("DIESEL", T.w * 0.58, T.h_ / 2, 1.3, BLANC_M, force=0.95)) if T.h_ > 1.6 else None), h=lambda T: (v(T), poussiere(T, 0.2, 8074)))
    o.cylindre((7.2, 8.9, 6.6), (0, 1, 0), [(0.9, 0.7), (0.9, 0)], 6, avec(uni("#1d1f21")), haut=avec(uni("#26292b")), D=4, plein=False)
    # alternateur
    o.cylindre((11.8, 4.0, 6.7), (1, 0, 0), [(2.5, 8.4), (2.9, 7.6), (2.9, 0)], 9, lambda T: (v(T), persiennes(T, 0.3, T.h_ * 0.62, T.w - 0.3, T.h_ * 0.86, 0.5) if T.h_ > 3 else None), haut=lambda T: (fe(T), T.mettre(np.maximum(np.abs((T.disque(T.w / 2, T.h_ / 2, 0) / 0.6) % 1 - 0.5) - 0.2, 0.7 - T.disque(T.w / 2, T.h_ / 2, 0)), "#17191a", 0.9, haut=-0.2)), D=3.4)
    # tableau
    def tab(T): T.fond("#8d8f86"); T.crasse(0.2, 8076); T.ombre_bord(0.15, 0.3); [cadran(T, 1.2 + 1.7 * k, 1.3, 0.68, 0.55 + 0.1 * k) for k in range(2)]; T.mettre(T.rect(T.w - 1.5, 0.5, T.w - 0.5, 2.0, 0.1), "#17191a", 1); T.mettre(T.rect(T.w - 1.25, 0.7, T.w - 0.75, 1.25), "#a5281e", 1, haut=0.3); [(T.mettre(T.disque(1.1 + 1.45 * k, 3.4, 0.58), "#2f4d78", 1, haut=0.3, rond=0.15), T.mettre(T.disque(1.1 + 1.45 * k, 3.4, 0.36), "#17191a", 1)) for k in range(3)]
    with o.place(23.4, 1.3, 8.4): o.boite((-2.6, 0, -4.4), (2.6, 5.4, 2.4), v, "gdh", D=3.4, a=(tab, {"D": 5.4}))
    no = avec(caoutchouc, "#1d1f21", 8077); tuyau(o, [(24.0, 2.6, 10.8), (24.6, 0.4, 12.8), (20.4, 0.3, 13.4), (15.6, 0.3, 12.9)], 0.3, no, 4, 2.6)
    o.cylindre((17.6, 6.6, 3.8), (0, 1, 0), [(0.5, 2.4), (0.95, 2.0), (0.95, 0)], 6, avec(fonte, "#6a4a34", 8078, 0.8), haut=avec(uni("#17150f")), D=3.4, plein=False)
    for z in (1.9, 12.4): o.cylindre((28.0, 1.7, z - 0.5), (0, 0, 1), [(1.7, 1.0), (1.7, 0)], 8, no, haut=lambda T: (no(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.85), "#8d9294", 1, haut=0.25), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.3), "#26292b", 1)), D=4, avant=(0, -1, 0), cle="roue")


# ------------------------------------------------------------------------------------------------ mitrailleuse
@meuble("t5_mitrailleuse_trepied", (2, 1, 1), matiere="metal")
def t5_mitrailleuse_trepied(o):
    """Mitrailleuse lourde sur trépied, bande engagée qui descend dans sa caisse, douilles au sol."""
    a = avec(tole, "#2f3234", 8081, 0.6, nu="#6f7478", brille=0.3); b = avec(peinture, "#4a5036", 8082, 0.5, 0.2); C = (8.6, 7.4, 6.0)
    for q in ((3.2, 0, 2.2), (13.4, 0, 2.4), (8.8, 0, 11.6)): o.barre(q, C, 0.8, 0.7, b, "ahrg", D=3, cle="pied"); o.boite((q[0] - 0.8, 0, q[2] - 0.7), (q[0] + 0.8, 0.5, q[2] + 0.7), b, "agdh", D=3, cle="patin")
    o.cylindre((8.6, 6.4, 6.0), (0, 1, 0), [(0.9, 1.6), (1.2, 0)], 6, b, D=3.4)
    with o.place(8.6, 8.0, 6.0, rz=2, ry=3):
        def cul(T): a(T); T.ombre_bord(0.12, 0.35); T.mettre(np.abs(T.t - T.h_ * 0.36) - 0.07, "#121415", 0.9, haut=-0.15); T.mettre(T.rect(T.w * 0.46, T.h_ * 0.42, T.w * 0.70, T.h_ * 0.72, 0.05), "#17191a", 1, haut=-0.2); [T.mettre(T.disque(x, T.h_ * 0.80, 0.18), "#7d8285", 1, haut=0.2) for x in (0.6, T.w * 0.3, T.w - 0.5)]
        o.boite((-4.4, 0, -0.9), (3.0, 2.1, 0.9), a, "gdhb", D=3.6, a=(cul, {"D": 5}), r=(a, {"D": 2}))
        with o.place(-0.4, 2.1, 0, rz=0): o.boite((-1.8, 0, -1.0), (2.6, 0.5, 1.0), b, "agdh", D=4)
        man = lambda T: (caoutchouc(T, "#6b6f73", 8083), T.mettre(np.maximum(np.hypot((T.s / 0.9) % 1 - 0.5, (T.t / 0.9 + 0.5 * (np.floor(T.s / 0.9) % 2)) % 1 - 0.5) * 0.9 - 0.24, 0.2 - T.t), "#101213", 1, haut=-0.3)); o.cylindre((3.0, 1.0, 0), (1, 0, 0), [(0.78, 4.2), (0.78, 0)], 7, man, D=5, haut=a, plein=False); o.cylindre((7.2, 1.0, 0), (1, 0, 0), [(0.55, 6.8), (0.55, 5.8), (0.36, 5.8), (0.36, 0)], 6, a, haut=lambda T: (a(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.24), "#0a0b0c", 1)), D=3.6, plein=False)
        for z in (-0.65, 0.65): o.boite((-5.7, -0.5, z - 0.22), (-5.2, 1.7, z + 0.22), avec(plastique, "#1b1d1f", 8084), "agdhr", D=4, cle="poign")
        o.boite((-5.4, 1.3, -0.9), (-4.4, 1.8, 0.9), a, "agdhb", D=3.4); o.boite((2.2, 2.1, -0.15), (2.6, 2.9, 0.15), a, "agdhr", D=4)
    def bd(T):
        vide(T); p = 0.62
        for i in range(int(T.h_ / p)): y = (i + 0.5) * p; decoupe(T, avec(acier, LAITON_C, 8085, "s", 0.5), T.rect(0.75, y - 0.21, T.w - 0.15, y + 0.21, 0.05)); decoupe(T, uni(CUIVRE_C), T.poly([(0.78, y - 0.19), (0.15, y - 0.05), (0.15, y + 0.05), (0.78, y + 0.19)])); decoupe(T, uni("#2c2f2c"), T.rect(1.3, y - 0.29, 1.75, y + 0.29))
    P = [(8.2, 9.2, 7.0), (8.2, 8.2, 7.8), (6.4, 5.0, 9.8), (4.9, 3.3, 11.6)]
    for i, (q, s) in enumerate(zip(P[:-1], P[1:])): ajouree(o.plan([(q[0] - 1.35, q[1], q[2]), (q[0] + 1.35, q[1], q[2]), (s[0] + 1.35, s[1], s[2]), (s[0] - 1.35, s[1], s[2])], bd, D=5.4, double=True, ao=0.2)).exact = np.array([(q[0] - 1.35, q[1], q[2]), (q[0] + 1.35, q[1], q[2]), (s[0] + 1.35, s[1], s[2]), (s[0] - 1.35, s[1], s[2])])
    with o.place(4.8, 0, 12.4, ry=4): boite_mun(o, "12.7", True)
    with o.place(12.4, 0, 11.4, ry=30): MI.douilles(o)


# ------------------------------------------------------------------------------------------------ décontamination
@meuble("t5_kit_decontamination", (1, 1, 1), matiere="metal")
def t5_kit_decontamination(o):
    """Kit de décontamination sur sa bâche : pulvérisateur jaune et sa lance, bidons, seau, brosse, masque à gaz."""
    ba_ = lambda T: (tissu(T, "#4a5a4a", 8101, 0.02, 0.10, 0.1), T.crasse(0.2, 8102, 0.5, 0.6), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5)) - 0.08, "#2f3a2f", 0.8), [T.mettre(np.abs(T.disque(x, y, 0.3)) - 0.1, "#8d9294", 1) for x in (0.6, T.w - 0.6) for y in (0.6, T.h_ - 0.6)])
    with o.place(8.2, 0, 7.8, ry=3): o.boite((-6.9, 0, -6.3), (6.9, 0.22, 6.3), avec(uni("#3f4d3f")), "agd", D=2, h=(ba_, {"D": 3.4}))
    j = lambda T: (plastique(T, "#c49a22", 8103, 0.3, 0.4), T.crasse(0.2, 8104), T.ombre_bord(0.08, 0.3)); n = avec(plastique, "#1d1f21", 8105, 0.3)
    A_ = [ovale(5.0, y, 3.8, a, b, 8, 0.5, 0.45) for y, a, b in ((7.6, 1.6, 1.3), (6.6, 2.7, 2.1), (0.25, 2.8, 2.2))]
    def corps(T): j(T); (T.mettre(T.rect(0.05, T.h_ * 0.30, T.w - 0.05, T.h_ * 0.80, 0.05), "#e0dccb", 1), T.mettre(T.poly([(T.w / 2, T.h_ * 0.34), (T.w / 2 + 0.95, T.h_ * 0.62), (T.w / 2 - 0.95, T.h_ * 0.62)]), "#17191a", 1), T.mettre(T.poly([(T.w / 2, T.h_ * 0.42), (T.w / 2 + 0.55, T.h_ * 0.58), (T.w / 2 - 0.55, T.h_ * 0.58)]), "#d9a520", 1), lignes(T, 0.4, T.h_ * 0.66, T.w - 0.4, T.h_ * 0.78, 0.34, ENCRE, 0.85, 3, 0.12, 0)) if T.h_ > 5 and T.n[2] > 0.92 else None
    o.gaine(A_, corps, D=4.4); o.bouchon(A_[0][::-1], j, D=4); o.cylindre((5.0, 7.6, 3.8), (0, 1, 0), [(0.8, 0.9), (0.8, 0)], 6, n, haut=n, D=4, plein=False); o.boite((4.7, 8.5, 3.5), (5.3, 9.3, 4.1), n, "agdr", D=4); o.boite((3.7, 9.0, 3.4), (6.3, 9.5, 4.2), n, "agdhb", D=4)
    tuyau(o, [(7.2, 1.4, 4.4), (9.4, 0.5, 6.6), (11.0, 0.45, 8.4)], 0.26, n, 4, 3); tube(o, (11.0, 0.45, 8.4), (14.2, 0.5, 11.8), 0.2, avec(acier, "#b9bcbe", 8106, "s", 0.5), 4, 3); o.boite((10.4, 0.2, 7.8), (11.4, 1.0, 8.8), n, "agdh", D=4)
    for x, c in ((10.2, "#3f6f9f"), (13.0, "#a5382b")):
        def fl(T, c=c): plastique(T, "#d3d2c6", 8109, 0.3); T.crasse(0.15, 8110); T.mettre(T.rect(0.2, T.h_ * 0.32, T.w - 0.2, T.h_ * 0.84), "#e6e3d8", 1); T.mettre(T.rect(0.2, T.h_ * 0.32, T.w - 0.2, T.h_ * 0.50), c, 1); lignes(T, 0.4, T.h_ * 0.55, T.w - 0.4, T.h_ * 0.80, 0.34, ENCRE, 0.8, 3, 0.12, 0)
        with o.place(x, 0.2, 3.2, ry=-6): o.boite((-1.2, 0, -1.0), (1.2, 4.0, 1.0), fl, "agdh", D=4.4, cle="fl" + c, h=avec(plastique, "#d3d2c6", 8109, 0.3)); o.cylindre((0, 4.0, 0), (0, 1, 0), [(0.5, 1.0), (0.5, 0)], 5, avec(uni(c)), haut=avec(uni(c)), D=4, plein=False, cle="bou" + c)
    ga = avec(fonte, "#8f9698", 8107, 0.15)
    with o.place(4.4, 0.2, 10.4): A2 = [ovale(0, y, 0, a, a, 8, 0.5) for y, a in ((3.6, 1.95), (0.02, 1.45))]; o.gaine(A2, lambda T: (ga(T), T.mettre(np.abs(T.t - 0.3) - 0.15, "#b9bfc0", 0.9, haut=0.2)), D=4); o.bouchon([(q[0] * 0.92, 2.9, q[2] * 0.92) for q in A2[0]][::-1], lambda T: (T.fond("#7c9a9a"), T.b.__iadd__(0.7), [T.mettre(T.disque(T.w * a_, T.h_ * b_, r_), "#d9e6e6", 0.8) for a_, b_, r_ in ((0.3, 0.4, 0.45), (0.55, 0.6, 0.6), (0.65, 0.3, 0.3))], T.ombre_bord(0.3, 0.6)), D=4)
    with o.place(9.2, 0.2, 12.0, ry=16): masque_gaz(o)
    with o.place(12.8, 0.2, 7.0, ry=-34): o.boite((-1.5, 0.5, -0.6), (1.5, 1.1, 0.6), fil_bois("#a5834f", "#75572f", 8108, 0.6), "agdh", D=4); o.boite((-1.4, 0, -0.5), (1.4, 0.5, 0.5), lambda T: (T.fond("#d6c89a"), T.mettre(np.abs((T.s / 0.3) % 1 - 0.5) - 0.2, "#7a6a42", 0.8)), "agd", D=5)


# ------------------------------------------------------------------------------------------------ cantine bleue
@ouvrable("t5_cantine_onu", (1, 1, 1), matiere="metal")
def t5_cantine_onu(o):
    """Cantine de la mission de secours : tôle bleue à nervures, coins d'acier, cadenas orange, étiquettes ; béret posé dessus."""
    ac = "#a9adae"
    def coins(T): [T.mettre(np.maximum(np.maximum(np.abs(T.s - x) - 1.0, np.abs(T.t - y) - 1.0), np.abs(T.s - x) + np.abs(T.t - y) - 1.6), ac, 1, haut=0.2, rond=0.1) for x in (0, T.w) for y in (0, T.h_)]; [T.mettre(T.disque(abs(x - 0.45), abs(y - 0.45), 0.13), "#5d6163", 1) for x in (0, T.w) for y in (0, T.h_)]
    def cote(T): bleu_o(T, 1); coins(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.3, 1.8, T.w / 2 + 1.3, 3.0, 0.4)) - 0.2, "#23272b", 1, haut=0.35, rond=0.12)
    def dv(T):
        bleu_o(T, 1); T.mettre(np.abs(T.t - 1.25) - 0.08, "#2b445a", 0.9, haut=-0.2); [T.mettre(np.abs(T.t - T.h_ * q) - 0.2, "#5a86aa", 0.8, haut=0.25, rond=0.15) for q in (0.46, 0.86)]; T.texte("0427", T.w * 0.27, T.h_ * 0.665, 1.45, "#e0e2dc", force=0.95); coins(T)
        for x in (3.0, T.w - 3.0): T.mettre(T.rect(x - 0.6, 0.3, x + 0.6, 2.4, 0.1), ac, 1, haut=0.3, rond=0.12); T.mettre(T.rect(x - 0.3, 1.3, x + 0.3, 2.1), "#5d6163", 0.9)
        T.mettre(T.rect(T.w - 6.0, T.h_ * 0.50, T.w - 2.4, T.h_ * 0.86, 0.05), "#ddd8c6", 1, haut=0.05); T.mettre(T.rect(T.w - 6.0, T.h_ * 0.50, T.w - 2.4, T.h_ * 0.60), "#c9772c", 1); lignes(T, T.w - 5.7, T.h_ * 0.65, T.w - 2.7, T.h_ * 0.82, 0.42, ENCRE, 0.85, 3, 0.15, 0)
    f = (cote, {"D": 4}); B_ = o.boite((1.0, 0.5, 0.8), (15.0, 6.0, 8.6), None, "", a=(dv, {"D": 5.4}), g=f, d=f, h=(lambda T: (bleu_o(T, 2), [T.mettre(np.abs(T.s - T.w * q) - 0.3, "#5a86aa", 0.8, haut=0.25, rond=0.15) for q in (0.2, 0.5, 0.8)], coins(T), poussiere(T, 0.22, 8111)), {"D": 4})); bo = fil_bois("#8a7450", "#5c4a30", 8112, 0.6)
    couvercle_leve(o, B_["h"], 1.0, 15.0, 0.8, 8.6, 6.0, lambda T: bleu_o(T, 1), -64, 3.4, g=8116); a_soi(o, B_["a"])
    for x in (3.0, 11.8): o.boite((x, 0, 0.9), (x + 1.4, 0.5, 8.7), bo, "agd", D=3, cle="cale")
    with o.si_ferme(), o.place(8.0, 3.0, 8.75, rz=-5): o.boite((-0.75, -0.6, 0), (0.75, 0.9, 0.55), avec(peinture, "#c9672c", 8113, 0.2, 0.1), "agdhb", D=5, a=(lambda T: (peinture(T, "#c9672c", 8113, 0.2, 0.1), T.mettre(T.disque(T.w / 2, T.h_ * 0.55, 0.26), "#17191a", 1)), {"D": 6})); ajouree(o.plan([(-0.6, 2.0, 0.25), (0.6, 2.0, 0.25), (0.6, 0.8, 0.25), (-0.6, 0.8, 0.25)], lambda T: (vide(T), decoupe(T, uni("#c9cdcd"), np.abs(T.rect(0.2, 0.2, T.w - 0.2, T.h_ + 1, 0.4)) - 0.14)), D=6, double=True, ao=0.1))
    def bon(T): bois(T, "#8a6a44", "#6a4d2e", g=8114, contraste=0.3); T.mettre(T.rect(0.25, 0.55, T.w - 0.25, T.h_ - 0.25, 0.05), "#ddd8c6", 1, haut=0.1); T.mettre(T.rect(0.25, 1.0, T.w - 0.25, 1.35), BLEU_O, 0.9); lignes(T, 0.55, 1.7, T.w - 0.5, T.h_ - 0.6, 0.45, ENCRE, 0.85, 5, 0.15, 0); T.mettre(T.rect(T.w / 2 - 0.7, 0.1, T.w / 2 + 0.7, 0.75, 0.1), "#8d9294", 1, haut=0.4, rond=0.1)
    with o.si_ferme(), o.place(10.6, 6.0, 4.8, ry=-16): o.boite((-1.6, 0, -2.2), (1.6, 0.3, 2.2), avec(uni("#6a4d2e")), "agd", D=4, h=(bon, {"D": 6}))


# ------------------------------------------------------------------------------------------------ tenues NRBC
@ouvrable("t5_caisse_nrbc", (1, 1, 1), matiere="bois")
def t5_caisse_nrbc(o):
    """Caisse de tenues de protection : masques à gaz et combinaisons pliées, couvercle poussé, cartouches filtrantes au sol."""
    P_ = bois_m("", "", (JAUNE_M, 0.50, 1.05), (0.10, 0.90), 43)
    def av(T): P_[1](T); T.texte("NRBC", T.w * 0.40, T.h_ * 0.50, 1.6, ENCRE, force=0.97); x, y = T.w * 0.70, T.h_ * 0.50; a = np.arctan2(T.t - y, T.s - x); q = T.disque(x, y, 0); T.mettre(np.where((q > 0.34) & (q < 1.02), np.abs(((a / (2 * math.pi)) * 3 + 0.25) % 1 - 0.5) - 0.25, 9), ENCRE, 1); T.mettre(q - 0.22, ENCRE, 1)
    def ded(T):
        T.fond("#14160f")
        for i in range(2): x0 = 0.5 + 4.2 * i; T.mettre(T.rect(x0, 0.5, x0 + 3.9, T.h_ - 0.5, 0.4), ("#5d6444", "#6f6a48")[i], 1, haut=0.4, rond=0.4); [T.mettre(np.maximum(np.abs(T.t - T.h_ * q) - 0.07, T.rect(x0, 0.5, x0 + 3.9, T.h_ - 0.5)), "#2f3422", 0.9) for q in (0.34, 0.66)]; T.mettre(T.rect(x0 + 1.3, 1.0, x0 + 2.6, 2.0), "#cfc9ab", 0.9)
        for x, y in ((10.4, 1.9), (12.8, 4.3)): T.mettre(np.hypot((T.s - x) / 1.45, (T.t - y) / 1.7) - 1, "#202324", 1, haut=0.7, rond=0.6); [(T.mettre(T.disque(x + s * 0.62, y - 0.35, 0.48), "#6b7073", 1, haut=0.8), T.mettre(T.disque(x + s * 0.62, y - 0.35, 0.34), "#4a6a76", 1), T.mettre(T.disque(x + s * 0.62 - 0.1, y - 0.45, 0.12), "#c9dde2", 1)) for s in (-1, 1)]; T.mettre(T.disque(x, y + 0.95, 0.55), "#59603f", 1, haut=0.9, rond=0.2); T.mettre(T.disque(x, y + 0.95, 0.26), "#23261b", 1)
        T.ombre_bord(0.3, 0.6)
    with o.place(8.0, 0, 7.0): caisse_ouverte(o, 15.2, 5.2, 8.6, (P_[0], av, P_[2]), ded, 0.9)
    with o.place(16.3, 3.2, 8.0, rz=-62, ry=2): o.boite((-3.6, 0, -4.0), (3.6, 0.7, 4.0), P_[0], "agdh", D=3, h=(P_[2], {"D": 3}), b=(assombri(P_[2], 0.8), {"D": 2.4}))
    with o.place(5.2, 0, 13.4, ry=52): masque_gaz(o)
    with o.place(10.2, 0, 12.8): cartouche_filtre(o)
    with o.place(12.6, 0.95, 13.4, ry=30, rz=90, sol=0): cartouche_filtre(o)


# ------------------------------------------------------------------------------------------------ glacière de vaccins
@ouvrable("t5_glaciere_vaccins", (1, 1, 1), matiere="metal")
def t5_glaciere_vaccins(o):
    """Glacière de vaccins ouverte : flacons à capsules de couleur, pains de glace, thermomètre au couvercle bleu."""
    b = lambda T: (plastique(T, BLANC_O, 8131, 0.25, 0.4), T.crasse(0.18, 8132, 0.6, 0.6, (0.32, 0.28, 0.2)), T.ombre_bord(0.1, 0.35))
    def dv(T): b(T); T.mettre(np.abs(T.t - T.h_ * 0.72) - 0.95, BLEU_O, 1); T.texte("VACCINS", T.w / 2, T.h_ * 0.72, 1.35, "#e6e8e2", force=0.97); x, y = T.w * 0.24, T.h_ * 0.30; [T.mettre(T.trait(x - 1.1 * math.cos(a), y - 1.1 * math.sin(a), x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), 0.22), BLEU_O, 1) for a in (0, 1.047, 2.094)]; T.texte("2-8 °C", T.w * 0.64, y, 1.25, BLEU_O, force=0.97)
    def cote(T): b(T); T.mettre(np.abs(T.t - T.h_ * 0.72) - 0.95, BLEU_O, 1); T.mettre(np.abs(T.rect(T.w / 2 - 1.4, 1.2, T.w / 2 + 1.4, 2.6, 0.4)) - 0.22, "#8d9294", 1, haut=0.4, rond=0.12)
    def ded(T):
        T.fond("#dfe4e2"); T.ombre_bord(0.4, 0.8)
        for i in range(3): T.mettre(T.rect(0.5, 0.5 + 2.5 * i, 3.6, 2.6 + 2.5 * i, 0.4), "#4f8fb5", 1, haut=0.35, rond=0.35); T.mettre(T.rect(0.9, 0.9 + 2.5 * i, 2.2, 1.2 + 2.5 * i), "#a9d0e2", 0.8)
        for i in range(5):
            for j in range(6): x, y = 4.6 + 1.1 * i, 1.0 + 1.15 * j; (i * 3 + j) % 7 == 0 or (T.mettre(T.disque(x, y, 0.46), "#b9c9cc", 1, haut=0.3, rond=0.2), T.mettre(T.disque(x, y, 0.34), ("#a5382b", "#3f7f9f", "#c9992c", "#3f8a5a")[(i + j * 2) % 4], 1, haut=0.45, rond=0.15))
    def cv(T): plastique(T, "#8fb0c6", 8133, 0.25, 0.3); T.ombre_bord(0.2, 0.7); T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.4)) - 0.14, "#4b7599", 0.9, haut=-0.2); T.mettre(T.rect(1.6, 1.8, 4.0, 6.4, 0.2), "#e6e6de", 1, haut=0.15); T.mettre(T.trait(2.4, 2.4, 2.4, 5.4, 0.16), "#a5382b", 1); T.mettre(T.disque(2.4, 5.6, 0.34), "#a5382b", 1); [T.mettre(T.rect(2.8, 2.4 + 0.5 * k, 3.5, 2.52 + 0.5 * k), ENCRE, 0.8) for k in range(7)]; T.mettre(T.rect(5.4, 2.0, T.w - 1.4, 5.8, 0.05), "#ddd8c6", 1); T.mettre(T.rect(5.4, 2.0, T.w - 1.4, 2.8), BLEU_O, 1); lignes(T, 5.8, 3.2, T.w - 1.8, 5.4, 0.55, ENCRE, 0.85, 5, 0.17, 0)
    dos = lambda T: bleu_o(T, 5, "#3f6d96")
    with o.place(8.2, 0, 6.6, ry=2): coffre(o, 11.0, 5.8, 8.2, b, ded, 1.0, 1.1, 97, dv, cv, dos, 0.8, 4, 5)
    with o.place(4.0, 0, 11.6): o.cylindre((0, 0, 0), (0, 1, 0), [(0.35, 1.5), (0.5, 1.1), (0.5, 0)], 5, avec(verre, "#c3d2d4"), haut=avec(uni("#3f7f9f")), D=5, plein=False)


# ------------------------------------------------------------------------------------------------ sac radio
@meuble("t5_sac_radio", (1, 2, 1), matiere="tissu")
def t5_sac_radio(o):
    """Poste de patrouille dans son sac à dos : façade à cadrans au sommet, combiné accroché, poches, antenne fouet."""
    t = toile_m("#5a6140", 31); no = avec(plastique, "#1b1d1c", 8141, 0.3); m = lambda T: (MI.tole_mil(T, 8142, 0.6), T.ombre_bord(0.1, 0.3))
    def corps(T): t(T); sangles_v(T, (T.w * 0.22, T.w * 0.78)) if T.w > 5 else None
    def poche(T): t(T); T.mettre(T.rect(0.15, 0.1, T.w - 0.15, T.h_ * 0.40, 0.2), "#68704a", 1, haut=0.25, rond=0.15); T.mettre(np.abs(T.t - T.h_ * 0.40) - 0.08, "#2f3422", 0.9); [T.mettre(T.rect(x - 0.3, T.h_ * 0.30, x + 0.3, T.h_ * 0.58, 0.1), "#3c4230", 1, haut=0.35) for x in (T.w * 0.28, T.w * 0.72)]
    def face(T):
        m(T); T.mettre(T.rect(0.5, 0.5, 3.6, 1.7, 0.05), "#101c14", 1, haut=-0.1); T.texte("47.25", 2.05, 1.1, 0.78, "#8fd08a", force=1)
        for i in range(2): cadran(T, 4.8 + 1.7 * i, 1.2, 0.68, 0.35 + 0.4 * i, "#d6cfb0")
        [T.mettre(T.disque(1.0 + 1.3 * k, 2.7, 0.42), "#121415", 1, haut=0.45, rond=0.2) for k in range(4)]; voyant(T, 6.2, 2.7, 0.22, "#c9402c")
    with o.place(8.4, 0, 4.4, ry=4, rx=-3):
        o.coussin((-3.8, 0, -2.4), (3.8, 7.6, 2.4), corps, 0.6, "agdr", D=4); o.boite((-3.5, 7.4, -2.1), (3.5, 10.8, 2.1), m, "gdhr", D=4, a=(face, {"D": 6.4})); o.coussin((-3.2, 0.4, 2.4), (3.2, 5.0, 3.9), t, 0.35, "agd", D=5, a=poche)
        with o.place(-4.3, 4.6, 0.4, rz=6): o.boite((-0.4, -2.0, -0.4), (0.4, 2.0, 0.3), no, "agdr", D=4.4); [o.boite((-0.55, y, -0.6), (0.55, y + 1.0, 0.7), no, "agdhb", D=4.4, cle="ecout") for y in (-2.6, 1.6)]
        fil(o, [(-4.3, 1.9, 0.6), (-4.7, 0.9, 1.6), (-3.8, 5.6, 2.5), (-2.8, 7.7, 2.2)], 0.14, no, 3, 2.4)
        o.cylindre((2.7, 10.8, -1.2), (0, 1, 0), [(0.35, 1.4), (0.42, 0)], 5, no, D=4); P = [(2.7, 12.2, -1.2), (2.85, 17.6, -1.3), (3.4, 22.4, -1.5), (4.4, 26.2, -1.8)]; [tube(o, a, b, 0.13, avec(uni("#2b2e2a")), 3, 2, cle="fouet") for a, b in zip(P[:-1], P[1:])]
        o.boite((-1.6, 10.8, -0.3), (1.0, 11.4, 0.3), no, "agdh", D=4)


# ------------------------------------------------------------------------------------------------ palette de largage
@meuble("t5_palette_largage", (2, 1, 1), matiere="bois")
def t5_palette_largage(o):
    """Palette larguée : cartons et ballot sous un filet à sangles, sac de parachute dégrafé à côté."""
    bo = fil_bois("#a08a62", "#6d5a3a", 8151, 0.6); c = avec(carton, "#a08a5f", 8152, 0.2, apres=lambda T: T.ombre_bord(0.14, 0.35))
    o.boite((1.6, 1.4, 1.2), (30.4, 2.4, 15.2), bo, "agd", D=2.8, h=(lambda T: (bois(T, "#a08a62", "#6d5a3a", g=8153, sens="s", planches=2.4, contraste=0.6, use=0.5), T.crasse(0.25, 8154, 0.4, 0.6)), {"D": 2.6})); [o.boite((x, 0, 1.4), (x + 2.4, 1.4, 15.0), bo, "agd", D=2.4, cle="patin") for x in (3.0, 14.8, 26.6)]
    def crt(txt):
        def av(T): c(T); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.02, "#5a4a30", 0.6); poch(T, txt, T.w / 2, T.h_ * 0.30, 1.7, "#2f4a5e", T.w - 2.4, 0.95); lignes(T, 1.4, T.h_ * 0.64, T.w * 0.55, T.h_ * 0.86, 0.6, "#2b2d22", 0.8, 5, 0.2, 0)
        return av
    s_ = (c, {"D": 2.8}); o.boite((3.0, 2.4, 2.2), (14.2, 9.8, 14.0), None, "", a=(crt("VIVRES"), {"D": 4}), g=s_, h=(c, {"D": 2.8}))
    t = toile_m("#5d6443", 33); o.coussin((13.9, 2.4, 2.4), (23.8, 10.8, 13.8), t, 1.3, "agdr", D=3.2)
    # filet de sangles : grandes mailles, tendu par-dessus
    def fi(T): vide(T); d = np.minimum(np.abs((T.P[..., 0] / 2.7) % 1 - 0.5) * 2.7, np.abs(((T.P[..., 2] if abs(T.n[1]) > 0.6 else T.P[..., 1]) / 2.7) % 1 - 0.5) * 2.7); decoupe(T, uni("#8a7a48"), d - 0.26); T.c *= (0.9 + 0.2 * bruit3(T.P, 0.8, 8155, 2))[..., None]
    P = [(2.7, 23.9, 14.2, 2.6), (2.7, 23.9, 14.2, 10.1), (3.0, 23.2, 12.6, 11.15), (3.0, 23.2, 3.4, 11.15)]
    for (a0, a1, az, ay), (b0, b1, bz, by) in zip(P[:-1], P[1:]): q = [(b0, by, bz), (b1, by, bz), (a1, ay, az), (a0, ay, az)]; ajouree(o.plan(q, fi, D=3.4, ao=0.1)).exact = np.array(q)
    def fg(T): vide(T); d = np.minimum(np.abs((T.P[..., 2] / 2.7) % 1 - 0.5) * 2.7, np.abs((T.P[..., 1] / 2.7) % 1 - 0.5) * 2.7); decoupe(T, uni("#8a7a48"), d - 0.26)
    ajouree(o.plan([(2.75, 10.1, 2.4), (2.75, 10.1, 14.2), (2.75, 2.6, 14.2), (2.75, 2.6, 2.4)], fg, D=3.4, ao=0.1))
    # sac de parachute
    p = toile_m("#6b6f4c", 34)
    with o.place(27.3, 2.4, 8.2, ry=-6): o.coussin((-2.8, 0, -4.4), (2.6, 4.6, 4.4), p, 1.0, "agdr", D=3.4, h=lambda T: (p(T), [T.mettre(np.abs(T.s - T.w * q) - 0.36, "#3c4230", 1, haut=0.2) for q in (0.25, 0.75)]))


# ------------------------------------------------------------------------------------------------ bidons d'eau
@meuble("t5_bidons_eau_onu", (1, 1, 1), matiere="metal")
def t5_bidons_eau_onu(o):
    """Bidons d'eau bleus empilés sur une palette, l'un renversé devant."""
    bo = fil_bois("#8a7450", "#5c4a30", 8171, 0.7)
    [o.boite((0.9, 1.9, z), (15.0, 2.6, z + 2.1), bo, "agdh", D=3, cle="lame") for z in (0.8, 3.6, 6.4, 9.2)]; [o.boite((x, 0, 0.9), (x + 1.8, 1.9, 11.2), bo, "agd", D=2.6, cle="de") for x in (1.0, 7.0, 13.0)]
    c = lambda T: (plastique(T, "#3f6d96", 8172, 0.3, 0.4), T.crasse(0.18, 8173, 0.6, 0.6), T.c.__imul__((0.90 + 0.2 * bruit3(T.P, 0.4, 8174, 3))[..., None])); bl = avec(plastique, "#ddd9cc", 8175, 0.3)
    def av(T):
        c(T); T.ombre_bord(0.1, 0.3); d = T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.4); T.h -= 0.2 * lisse(0.12, -0.12, d); T.mettre(np.abs(d) - 0.06, "#1f3a54", 0.5); x, y = T.w / 2, T.h_ * 0.36; T.mettre(np.minimum(T.disque(x, y + 0.3, 0.85), T.poly([(x - 0.77, y), (x, y - 1.35), (x + 0.77, y)])), "#dfe4e2", 1); T.texte("EAU", x, T.h_ * 0.735, 1.2, "#dfe4e2", force=0.97)
    def bid(faces="gd"):
        with o.piece("eau5" + faces):
            f = (c, {"D": 3.4}); o.boite((-2.1, 0, -1.9), (2.1, 6.0, 1.9), None, "", a=(av, {"D": 5}), g=f if "g" in faces else None, d=f if "d" in faces else None, h=(c, {"D": 3.6})); o.boite((-1.6, 6.0, -0.4), (0.7, 7.0, 0.4), c, "agdh", D=4); o.cylindre((1.4, 6.0, 0), (0, 1, 0), [(0.62, 0.8), (0.62, 0)], 5, bl, haut=bl, D=4.4, plein=False)
    for x, y, z, a, f in ((3.2, 2.6, 7.6, 2, "gd"), (7.8, 2.6, 7.8, -3, "gd"), (12.4, 2.6, 7.4, 3, "gd"), (3.4, 2.6, 3.0, -2, "g"), (8.0, 2.6, 3.1, 2, ""), (12.4, 2.6, 3.0, 0, "d"), (6.2, 8.6, 5.0, 7, "gd")):
        with o.place(x, y, z, ry=a): bid(f)
    with o.place(11.4, 1.9, 13.0, ry=-76, rx=-90):
        f = (c, {"D": 3.4}); o.boite((-2.1, -3.0, -1.9), (2.1, 3.0, 1.9), None, "", a=(av, {"D": 5}), g=f, d=f, b=(c, {"D": 3.4}), h=(c, {"D": 3.4}))


# ------------------------------------------------------------------------------------------------ pièces de blindé
@meuble("t5_caisse_pieces_blinde", (2, 1, 1), matiere="metal")
def t5_caisse_pieces_blinde(o):
    """Berceau de galets de roulement, l'un posé contre le mur, patins de chenille alignés et boîte de graisse."""
    ac = avec(peinture, "#33383a", 8191, 0.7, 0.2); x0, x1, z0, z1 = 1.6, 20.0, 2.6, 10.6
    for z in (z0, z1): o.barre((x0, 1.0, z), (x1, 1.0, z), 0.8, 0.8, ac, "ahrgd", D=2.6, cle="bas"); o.barre((x0, 5.4, z), (x1, 5.4, z), 0.6, 0.6, ac, "ahrgdb", D=2.6, cle="haut")
    for x in (x0 + 0.4, x1 - 0.4): [o.boite((x - 0.4, 0, z - 0.4), (x + 0.4, 7.6, z + 0.4), ac, "agdh", D=2.6, cle="mont") for z in (z0, z1)]
    def flanc(T):
        fonte(T, "#5d6545", 8192, 0.5); q = T.disque(T.w / 2, T.h_ / 2, 0); R = T.w / 2; T.mettre(np.abs(q - R * 0.90) - R * 0.12, "#1f2123", 1, haut=0.3, rond=0.15); T.mettre(np.abs(q - R * 0.62) - R * 0.04, "#33391f", 0.8, haut=-0.2); [T.mettre(T.disque(T.w / 2 + R * 0.45 * math.cos(k * math.pi / 4), T.h_ / 2 + R * 0.45 * math.sin(k * math.pi / 4), R * 0.06), "#8d9294", 1, haut=0.3) for k in range(8)]; T.mettre(q - R * 0.26, "#6f7850", 1, haut=0.35, rond=0.2); T.mettre(q - R * 0.12, "#33391f", 1)
    band = lambda T: (caoutchouc(T, "#222527", 8193), T.crasse(0.25, 8194, 0.6, 0.6, (0.4, 0.34, 0.24)))
    for x in (5.0, 10.6, 16.2): o.cylindre((x - 1.3, 3.9, 6.6), (1, 0, 0), [(3.3, 2.6), (3.3, 0)], 8, band, haut=flanc, bas=flanc, D=3.6, cle="galet")
    with o.place(24.6, 0, 4.9, rx=-14, ry=-5): o.cylindre((0, 4.2, -0.9), (0, 0, 1), [(4.2, 1.8), (4.2, 0)], 10, band, haut=flanc, D=4, avant=(0, -1, 0), cle="grandgalet")
    def pa(T): fonte(T, "#6d5a4a", 8195, 0.7); T.ombre_bord(0.2, 0.3); T.mettre(T.rect(0.5, 0.4, T.w - 0.5, T.h_ - 0.4, 0.2), "#26292a", 1, haut=0.35, rond=0.2); T.mettre(np.abs(T.s - T.w / 2) - 0.12, "#101213", 0.8)
    for i in range(5):
        with o.place(3.4 + 2.7 * i, 0, 13.6 + 0.2 * (i % 2), ry=(2, -3, 1, 4, -2, 6)[i]), o.piece("patin"): o.boite((-1.1, 0, -1.7), (1.1, 1.2, 1.7), avec(fonte, "#5d4c3e", 8196, 0.7), "agd", D=3.4, h=(pa, {"D": 5}))
    g = lambda T: (peinture(T, "#5d6444", 8197, 0.5, 0.2), T.mettre(np.abs(T.t - T.h_ * 0.52) - 1.0, JAUNE_M, 0.95), [T.mettre(np.abs(T.t - T.h_ * q) - 0.12, "#6d7650", 0.8, haut=0.3) for q in (0.2, 0.84)])
    o.cylindre((23.6, 0, 12.0), (0, 1, 0), [(2.0, 5.2), (2.0, 0)], 9, g, haut=lambda T: (peinture(T, "#5d6444", 8197, 0.4, 0.2), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.6)) - 0.14, "#8d9294", 0.9, haut=0.3)), D=4.4)


# ------------------------------------------------------------------------------------------------ munitions lourdes
@ouvrable("t5_caisse_munitions_lourdes", (1, 1, 1), matiere="bois")
def t5_caisse_munitions_lourdes(o):
    """Grande caisse de 12,7 ouverte sur ses rangées de cartouches, couvercle relevé au mur, boîte et bande au sol."""
    P_ = bois_m("12.7", "", (JAUNE_M, 0.88, 0.25), (0.14, 0.86), 45, ENCRE, 1.9, 1.7, ("#a5875c", "#75583a"), y=0.46)
    def ded(T):
        T.fond("#17130d"); n = int(T.w / 0.86)
        for i in range(n):
            x = (i + 0.5) * T.w / n
            for y0, s in ((0.3, 1), (T.h_ - 0.3, -1)): L = T.h_ / 2 - 0.5; a, b, c = y0, y0 + s * L * 0.62, y0 + s * L; T.mettre(T.rect(x - 0.32, min(a, b), x + 0.32, max(a, b), 0.05), LAITON_C, 1, haut=0.4, rond=0.3, brillant=0.5); T.mettre(T.poly([(x - 0.26, b), (x - 0.06, c), (x + 0.06, c), (x + 0.26, b)]), CUIVRE_C, 1, haut=0.35, rond=0.2); T.mettre(T.rect(x - 0.38, (a + b) / 2 - 0.28, x + 0.38, (a + b) / 2 + 0.28), "#2c2f2c", 1, haut=0.5)
        T.ombre_bord(0.3, 0.6)
    with o.place(7.2, 0, 5.4): caisse_ouverte(o, 13.6, 6.0, 9.0, P_, ded, 0.9, coul=("#a5875c", "#75583a"))
    cv = lambda T: (bois(T, "#a5875c", "#75583a", g=8211, sens="s", planches=2.2, contraste=0.45, use=0.7), T.mettre(T.rect(T.w * 0.10, 0.5, T.w * 0.34, 1.9, 0.05), "#ddd8c6", 0.95), lignes(T, T.w * 0.12, 0.8, T.w * 0.32, 1.7, 0.36, ENCRE, 0.85, 3, 0.13, 0)); o.boite((0.5, 5.6, 0.1), (13.9, 7.7, 0.8), cv, "agdh", D=4)
    with o.place(12.4, 0, 12.2, ry=-10): boite_mun(o, "12.7", True)
    with o.place(6.2, 0, 13.2, ry=14): MI.bande(o, 8.6)


# ------------------------------------------------------------------------------------------------ projecteur
@meuble("t5_projecteur_campagne", (1, 2, 1), matiere="metal")
def t5_projecteur_campagne(o):
    """Mât d'éclairage de campagne : quatre projecteurs, mât télescopique, groupe jaune sur béquilles."""
    j = lambda T: (peinture(T, "#c49a22", 8221, 0.55, 0.22), T.ombre_bord(0.1, 0.35)); ac = avec(acier, "#8d9294", 8222, "t", 0.4); n = avec(peinture, "#26292b", 8223, 0.4, 0.12)
    def av(T): j(T); persiennes(T, 0.8, 0.8, T.w * 0.52, T.h_ - 0.7, 0.62); T.mettre(T.rect(T.w * 0.58, 0.6, T.w - 0.6, T.h_ - 0.6, 0.1), "#33383a", 1, haut=0.1); cadran(T, T.w * 0.68, T.h_ * 0.36, 0.7, 0.6); [voyant(T, T.w * 0.80 + 0.9 * k, T.h_ * 0.30, 0.22, ("#58d060", "#c9402c")[k]) for k in range(2)]; T.mettre(T.disque(T.w * 0.70, T.h_ * 0.70, 0.45), "#17191a", 1, haut=0.3); danger(T, T.w * 0.86, T.h_ * 0.68, 1.1)
    c = (lambda T: (j(T), persiennes(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.7)), {"D": 4}); o.boite((2.4, 1.4, 2.4), (13.8, 5.6, 11.4), None, "", a=(av, {"D": 5.4}), g=c, d=c, h=(lambda T: (j(T), poussiere(T, 0.2, 8224)), {"D": 3.6})); [o.boite((x, 0, z), (x + 0.9, 1.4, z + 0.9), n, "agdr", D=3, cle="beq") for x in (2.8, 12.6) for z in (2.8, 10.2)]
    o.boite((6.9, 5.6, 5.4), (9.3, 6.6, 7.8), n, "agdhr", D=4); o.boite((7.3, 6.6, 5.8), (8.9, 13.4, 7.4), ac, "agdr", D=3); o.boite((7.5, 13.4, 6.0), (8.7, 19.0, 7.2), ac, "agdr", D=3); o.boite((7.2, 12.8, 5.7), (9.0, 13.6, 7.5), n, "agdhb", D=4)
    o.boite((2.4, 18.6, 6.2), (13.8, 19.3, 7.0), n, "agdhrb", D=3.4)
    def pr(T): n(T); T.mettre(T.rect(0.25, 0.25, T.w - 0.25, T.h_ - 0.25, 0.15), "#cfd6d2", 1, haut=-0.15); q = np.abs((T.t / 0.42) % 1 - 0.5); T.mettre(np.maximum(T.rect(0.25, 0.25, T.w - 0.25, T.h_ - 0.25), q - 0.10), "#8d9a9c", 0.7); T.mettre(T.rect(T.w * 0.3, T.h_ * 0.42, T.w * 0.7, T.h_ * 0.58, 0.1), "#f0ecd2", 1)
    for i, x in enumerate((3.6, 6.6, 9.6, 12.6)):
        with o.place(x, 20.6, 6.8, rx=24 + 6 * (i % 2), ry=(i - 1.5) * 9), o.piece("spot"): o.boite((-1.3, -1.2, -0.9), (1.3, 1.2, 0.9), n, "gdhbr", D=3.6, a=(pr, {"D": 6}))
    tuyau(o, [(13.6, 2.4, 10.4), (14.6, 0.35, 11.4), (12.0, 0.3, 13.2), (7.6, 0.3, 13.0)], 0.28, avec(caoutchouc, "#1d1f21", 8225), 4, 2.8)


# ------------------------------------------------------------------------------------------------ armoire à armes
def rang_fusils(T, n, y0, y1, g=1):
    """Fusils debout côte à côte, vus de face, calés dans leur râtelier."""
    e = T.w / n
    for i in range(n):
        x = (i + 0.5) * e; H = y1 - y0; q = lambda v: y0 + H * v; bo, ac = ("#7a5230", "#2b2e30") if (i + g) % 2 == 0 else ("#26292b", "#33373a"); P = [(T.trait(x, q(0.0), x, q(0.36), 0.34), ac), (T.rect(x - 0.42, q(0.24), x + 0.42, q(0.44), 0.1), bo), (T.rect(x - 0.52, q(0.44), x + 0.52, q(0.66), 0.1), ac), (T.poly([(x + 0.4, q(0.50)), (x + 1.25, q(0.60)), (x + 1.0, q(0.66)), (x + 0.4, q(0.60))]), ac), (T.poly([(x - 0.42, q(0.66)), (x + 0.42, q(0.66)), (x + 0.85, q(1.0)), (x - 0.75, q(1.0))]), bo)]
        for d, c in P: T.c *= (1 - 0.45 * np.exp(-np.maximum(d, 0) / 0.25) * (d > 0))[..., None]
        for d, c in P: T.mettre(d, c, 1, haut=0.6, rond=0.3, brillant=0.3)
    for v in (0.20, 0.74): T.mettre(np.abs(T.t - (y0 + (y1 - y0) * v)) - 0.36, "#5d6163", 1, haut=0.75, rond=0.12)


@ouvrable("t5_armoire_armes", (1, 2, 1), matiere="metal")
def t5_armoire_armes(o):
    """Armoire forte entrouverte sur un râtelier de fusils, boîtes de munitions en bas ; porte à volant et consigne."""
    m = lambda T: (peinture(T, "#5b6e78", 8231, 0.5, 0.18), T.ombre_bord(0.10, 0.35)); x0, x1, z0, z1, H = 1.8, 13.6, 0.5, 8.2, 28.4; s = assombri(m, 0.55)
    c = (lambda T: (m(T), [T.mettre(np.abs(T.rect(1.0, T.h_ * a, T.w - 1.0, T.h_ * b, 0.2)) - 0.10, "#3f4f58", 0.8, haut=-0.2) for a, b in ((0.05, 0.47), (0.53, 0.95))]), {"D": 3}); o.boite((x0, 0.8, z0), (x1, H, z1), None, "", g=c, d=c, h=(m, {"D": 2.6}))
    with o.place((x0 + x1) / 2, 0.8, z1, rx=90): bord_ouvert(o, x0 - (x0 + x1) / 2, x1 - (x0 + x1) / 2, -(H - 0.8), 0, 0, m, 0.7, 3)
    a, b, y0, y1 = x0 + 0.7, x1 - 0.7, 1.5, H - 0.7; cavite(o, a, y0, z0 + 2.4, b, y1, z1, s, "gdhb", 2, 0.5)
    def fond_(T): s(T); T.ombre_bord(0.3, 0.8); rang_fusils(T, 4, 4.2, T.h_ - 5.0); T.mettre(np.abs(T.t - 3.4) - 0.3, "#5d6163", 1, haut=0.7); [T.mettre(T.rect(0.8 + 2.5 * i, 1.6, 2.9 + 2.5 * i, 3.1, 0.05), ("#59603f", "#8a7550")[i % 2], 1, haut=0.6, rond=0.1) for i in range(4)]
    with o.si_ferme(): o.plan([(a, y1, z0 + 2.4), (b, y1, z0 + 2.4), (b, y0, z0 + 2.4), (a, y0, z0 + 2.4)], fond_, D=5, ao=0.6)
    with o.si_ouvert(): o.plan([(a, y1, z0 + 2.4), (b, y1, z0 + 2.4), (b, y0, z0 + 2.4), (a, y0, z0 + 2.4)], lambda T: (s(T), T.ombre_bord(0.3, 0.8), [T.mettre(np.abs(T.t - q) - 0.3, "#5d6163", 1, haut=0.7) for q in (3.4, T.h_ - 5.0)]), D=3, ao=0.6)
    for x, k in ((5.2, "7.62"), (10.4, "5.56")):
        with o.si_ferme(), o.place(x, y0, z0 + 5.4, ry=(4 if x < 8 else -5)): boite_mun(o, k)
    # battant gauche fermé, battant droit grand ouvert
    L = (x1 - x0) / 2
    def po(T): m(T); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)) - 0.10, "#3f4f58", 0.8, haut=-0.2); persiennes(T, 1.2, 1.6, T.w - 1.2, 4.2, 0.7); poch(T, "ARMES", T.w / 2, T.h_ * 0.27, 1.35, "#d9dcd6", T.w - 1.6, 0.97); x, y = T.w * 0.62, T.h_ * 0.50; q = T.disque(x, y, 0); T.mettre(np.abs(q - 1.05) - 0.18, "#a9adae", 1, haut=0.4, rond=0.12); [T.mettre(T.trait(x, y, x + 1.0 * math.cos(a_), y + 1.0 * math.sin(a_), 0.24), "#a9adae", 1, haut=0.4) for a_ in (0.5, 2.6, 4.7)]; T.mettre(T.rect(1.1, T.h_ * 0.64, T.w - 1.1, T.h_ * 0.78, 0.05), "#ddd8c6", 1); T.mettre(T.rect(1.1, T.h_ * 0.64, T.w - 1.1, T.h_ * 0.67), "#a5281e", 1); lignes(T, 1.4, T.h_ * 0.685, T.w - 1.4, T.h_ * 0.77, 0.5, ENCRE, 0.85, 3, 0.16, 0)
    def pi(T): s(T); T.c *= 1.35; T.mettre(np.abs(T.rect(0.7, 0.7, T.w - 0.7, T.h_ - 0.7, 0.2)) - 0.12, "#26323a", 0.8, haut=0.2); [T.mettre(T.rect(T.w - 1.0, T.h_ * q - 0.9, T.w, T.h_ * q + 0.9, 0.1), "#8d9294", 1, haut=0.4, rond=0.1) for q in (0.2, 0.5, 0.8)]; T.mettre(T.rect(1.3, T.h_ * 0.16, T.w - 1.4, T.h_ * 0.36, 0.05), "#d6cfb0", 1); lignes(T, 1.6, T.h_ * 0.18, T.w - 1.7, T.h_ * 0.35, 0.6, ENCRE, 0.8, 5, 0.18, 0)
    e = (m, {"D": 2.4})
    with o.pivote((x0, 0, z1), ry=-96):
        o.boite((x0, 0.8, z1), (x0 + L, H, z1 + 0.7), None, "", a=(po, {"D": 5}), g=e, d=e, h=e)
        with o.si_ouvert(): o.plan([(x0 + L, H, z1), (x0, H, z1), (x0, 0.8, z1), (x0 + L, 0.8, z1)], lambda T: (s(T), T.c.__imul__(1.35), T.mettre(np.abs(T.rect(0.7, 0.7, T.w - 0.7, T.h_ - 0.7, 0.2)) - 0.12, "#26323a", 0.8, haut=0.2)), D=3)
    with o.place(x1, 0.8, z1 + 0.1, ry=104): o.boite((-L, 0, -0.7), (0, H - 0.8, 0), None, "", a=(pi, {"D": 4}), r=(lambda T: (m(T), T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)) - 0.10, "#3f4f58", 0.8, haut=-0.2)), {"D": 3}), g=e, h=e)
    [o.boite((x, 0, z), (x + 1.2, 0.8, z + 1.2), avec(uni("#26292b")), "agd", D=2.4, cle="pied") for x in (x0 + 0.2, x1 - 1.4) for z in (z0 + 0.2, z1 - 1.4)]
