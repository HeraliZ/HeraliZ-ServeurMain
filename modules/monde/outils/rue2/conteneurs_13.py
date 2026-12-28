"""Conteneurs de butin refaits, T5 : mission de secours, commandement, artillerie, déminage (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_12" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_12", _Path(__file__).resolve().parent / "conteneurs_12.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_12"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_12"]).items() if not k.startswith("_")})
BOIS_N, BLEU_C = ("#a5875c", "#75583a"), "#4f86b0"


def pan(o, pts, z0, z1, p, tr, D=4, Dt=3, faces="ar", nom=None):
    """Plaque découpée selon un contour (x, y) donné dans le sens des aiguilles d'une montre vu de devant : face avant, dos, tranche."""
    V = [(x, y) for x, y in pts]; n = len(V)
    if "a" in faces: o.bouchon([(x, y, z1) for x, y in V], p, None if nom is None else (nom, "a"), D=D)
    if "r" in faces: o.bouchon([(x, y, z0) for x, y in V][::-1], p, None if nom is None else (nom, "r"), D=D)
    for i in range(n): (xa, ya), (xb, yb) = V[i], V[(i + 1) % n]; o.plan([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], tr, None if nom is None else (nom, "t", round(math.hypot(xb - xa, yb - ya), 1)), Dt)


# ------------------------------------------------------------------------------------------------ fusées éclairantes
def fusee_main(o, brulee=False):
    """Fusée à main couchée le long de x : tube rouge, étiquette, bouchon ; ou bout brûlé."""
    def p(T): peinture(T, "#a5281e", 8301, 0.15, 0.12); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.95, "#ddd8c6", 1); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.12, ENCRE, 0.9); T.mettre(T.h_ - T.t - 0.6, "#26292b", 1, haut=0.2, rond=0.1); T.mettre(T.t - 0.9, "#1b1613" if brulee else "#26292b", 1)
    with o.piece("fuseem%d" % brulee): o.cylindre((-2.6, 0.62, 0), (1, 0, 0), [(0.62, 5.2), (0.62, 0)], 6, p, haut=avec(uni("#7a4a26" if brulee else "#33373a")), bas=avec(uni("#26292b")), D=4.6)


@ouvrable("t5_caisse_fusees", (1, 1, 1), matiere="bois")
def t5_caisse_fusees(o):
    """Caisse de fusées éclairantes debout, trois tombées devant dont une brûlée."""
    def ded(T):
        T.fond("#14110d"); n, m = 9, 5
        for i in range(n):
            for j in range(m):
                if (i * 3 + j * 5) % 13 == 0: continue
                x, y = (i + 0.5) * T.w / n, (j + 0.5) * T.h_ / m; T.mettre(T.disque(x, y, 0.70), "#a5281e", 1, haut=0.3, rond=0.15); T.mettre(T.disque(x, y, 0.56), "#2b2e30", 1, haut=0.45, rond=0.2); T.mettre(np.maximum(T.disque(x, y, 0.56), np.abs(T.s - x) - 0.10), "#d6cfb0", 0.8)
        T.ombre_bord(0.35, 0.7)
    P_ = bois_m("", "", ("#a5382b", 0.50, 1.15), (0.10, 0.90), 51)
    with o.place(8.0, 0, 7.2): caisse_ouverte(o, 15.0, 5.0, 9.0, (P_[0], lambda T: (P_[1](T), T.texte("FUSÉES", T.w / 2, T.h_ * 0.50, 1.65, "#e0dccb", force=0.97)), P_[2]), ded, 0.8)
    for x, z, a, b in ((4.2, 13.2, 10, False), (9.6, 14.2, -14, False), (12.6, 13.0, 34, True)):
        with o.place(x, 0, z, ry=a): fusee_main(o, b)


# ------------------------------------------------------------------------------------------------ caisse médicale bleue
@ouvrable("t5_caisse_medicale_onu", (1, 1, 1), matiere="metal")
def t5_caisse_medicale_onu(o):
    """Cantine médicale blanche et bleue ouverte : poches de perfusion, flacons, gants ; bandes et boîte de compresses au sol."""
    b = lambda T: (peinture(T, BLANC_O, 8311, 0.35, 0.2), T.ombre_bord(0.10, 0.35))
    def coins(T): [T.mettre(np.maximum(np.maximum(np.abs(T.s - x) - 1.0, np.abs(T.t - y) - 1.0), np.abs(T.s - x) + np.abs(T.t - y) - 1.6), BLEU_O, 1, haut=0.2, rond=0.1) for x in (0, T.w) for y in (0, T.h_)]
    def cote(T): b(T); coins(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.3, 1.6, T.w / 2 + 1.3, 2.8, 0.4)) - 0.2, "#23272b", 1, haut=0.35, rond=0.12)
    def dv(T): b(T); T.mettre(np.abs(T.t - T.h_ * 0.82) - 0.5, BLEU_O, 1); T.mettre(T.rect(T.w / 2 - 1.8, 0.8, T.w / 2 + 1.8, 4.4, 0.2), "#2c6a48", 1, haut=0.06); T.mettre(T.croix(T.w / 2, 2.6, 1.3, 0.75), "#e6e8e0", 1); coins(T); [T.mettre(T.rect(x - 0.5, 0.0, x + 0.5, 1.5, 0.1), "#8d9294", 1, haut=0.3, rond=0.1) for x in (2.2, T.w - 2.2)]
    def ded(T):
        T.fond("#1d2226")
        for i in range(3): x = 0.5 + 2.1 * i; T.mettre(T.rect(x, 0.5, x + 1.9, 3.4, 0.4), "#c9d6d9", 1, haut=0.4, rond=0.4); T.mettre(T.rect(x + 0.3, 0.9, x + 1.6, 2.0), "#e6e8e0", 1); T.mettre(T.rect(x + 0.3, 0.9, x + 1.6, 1.2), ("#3f6f9f", "#a5382b", "#3f6f9f")[i], 1)
        [T.mettre(T.rect(7.0 + 0.85 * i, 0.6, 7.7 + 0.85 * i, 2.4, 0.2), ("#8a5a2a", "#d9d6c9", "#3f7f9f", "#8a5a2a", "#d9d6c9")[i], 1, haut=0.45, rond=0.3) for i in range(5)]; [rouleaux_bande(T, x, 3.4, 0.7) for x in (7.7, 9.3, 10.8)]; T.mettre(T.rect(0.6, 3.9, 6.4, T.h_ - 0.5, 0.2), "#2c6a48", 1, haut=0.3, rond=0.15); T.mettre(T.rect(1.0, 4.2, 6.0, T.h_ - 0.8, 0.1), "#dcd8cb", 0.95); lignes(T, 1.3, 4.4, 5.7, T.h_ - 0.9, 0.4, ENCRE, 0.8, 3, 0.14, 0); T.ombre_bord(0.3, 0.6)
    def cv(T): b(T); T.c *= 0.85; T.mettre(T.rect(1.2, 1.0, 5.6, 5.8, 0.05), "#e0dccb", 1); T.mettre(T.rect(1.2, 1.0, 5.6, 1.9), BLEU_O, 1); lignes(T, 1.6, 2.4, 5.2, 5.5, 0.55, ENCRE, 0.85, 6, 0.17, 0); T.mettre(np.abs(T.t - 3.6) - 0.3 + 9 * (T.s < 6.4), "#23272b", 1, haut=0.15); [T.mettre(T.rect(6.9 + 1.5 * i, 2.0, 8.0 + 1.5 * i, 5.0, 0.2), ("#8fb0c6", "#c9d6d9", "#8fb0c6")[i], 1, haut=0.3, rond=0.3) for i in range(3)]
    with o.place(8.0, 0, 5.2): coffre(o, 12.4, 5.4, 7.0, cote, ded, 0.9, 1.0, 97, dv, cv, lambda T: bleu_o(T, 3), 0.45, 4, 5)
    with o.place(11.0, 0, 11.6, ry=-16): MI.boite_med(o, 1, "agdh")
    with o.place(5.4, 0, 11.8, ry=20): bande_roulee(o)
    bande(o, [(5.6, 0.14, 12.4), (6.4, 0.12, 14.4)], 1.5, lambda T: (papier(T, "#ddd9cb", 8315, 0.1), T.trame(0.05)), 4.4)


# ------------------------------------------------------------------------------------------------ parachute
def voile_tas(o, cx, cz, rx, rz, h, g):
    """Voile de parachute en tas : bords irréguliers, grands plis doux et coutures."""
    def v(T):
        q = bruit3(T.P, 0.30, 8320 + g, 2); a = (np.arctan2(T.P[..., 0] - cx, T.P[..., 2] - cz) / (2 * math.pi) * 9 + 0.9 * (q - 0.5)) % 2; k = np.minimum(np.abs(a - 1), np.minimum(a, 2 - a)); T.fond("#d8d4c6"); T.mettre((a - 1) * 0.6, "#b5622f", 1); T.h += 0.9 * q; T.c *= (0.82 + 0.32 * q)[..., None]; T.mettre(k - 0.05, "#6d5a44", 0.45); T.crasse(0.10, 8325 + g, 0.4, 0.6, (0.32, 0.28, 0.2))
    A_ = [anneau(cx, h, cz, rx * 0.42, rz * 0.42, 9, 141 + g, 0.12), anneau(cx, h * 0.62, cz, rx * 0.80, rz * 0.80, 9, 142 + g, 0.12), anneau(cx, 0.03, cz, rx, rz, 9, 143 + g, 0.16)]; o.gaine(A_, v, D=3.8, ao=0.4); o.bouchon(A_[0][::-1], v, D=3.8, ao=0.4)


@meuble("t5_sac_parachute", (1, 1, 1), matiere="tissu")
def t5_sac_parachute(o):
    """Sac de parachute vert, sangles et poignée rouge, voile blanche qui s'en échappe avec ses suspentes, casque bleu."""
    t = toile_m("#5a6140", 41)
    def dess(T): t(T); [T.mettre(np.abs(T.s - T.w * q) - 0.42, "#2f3422", 1, haut=0.25, rond=0.1) for q in (0.24, 0.76)]; T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.42, "#2f3422", 1, haut=0.25, rond=0.1); [boucle_(T, T.w * q, T.h_ * 0.5, 0.65, 0.5, "#8d9294") for q in (0.24, 0.76)]; T.mettre(np.abs(T.rect(T.w * 0.42, 0.6, T.w * 0.58, 1.7, 0.3)) - 0.24, "#a5281e", 1, haut=0.4, rond=0.15)
    with o.place(6.0, 0, 4.2, ry=6): o.coussin((-5.2, 0, -3.6), (5.2, 4.6, 3.6), t, 1.1, "agd", D=4, h=dess, a=lambda T: (t(T), [T.mettre(np.abs(T.s - T.w * q) - 0.42, "#2f3422", 1, haut=0.2) for q in (0.27, 0.73)], T.texte("0712", T.w / 2, T.h_ * 0.55, 1.5, BLANC_M, force=0.95) if T.h_ > 2 else None))
    voile_tas(o, 5.4, 10.0, 5.4, 3.4, 2.2, 1); voile_tas(o, 9.6, 12.0, 2.6, 1.9, 1.0, 2)
    with o.place(12.6, 0, 9.6, ry=-20): casque_lourd(o, BLEU_C)


# ------------------------------------------------------------------------------------------------ poste de commandement
def portable(o, coul="#4a5036"):
    """Ordinateur portable durci ouvert, écran éteint."""
    c = lambda T: (plastique(T, coul, 8331, 0.3, 0.5), T.crasse(0.15, 8332))
    def cla(T): c(T); T.mettre(T.rect(0.4, 0.3, T.w - 0.4, T.h_ * 0.62, 0.1), "#17191a", 1); T.mettre(np.maximum(T.rect(0.5, 0.4, T.w - 0.5, T.h_ * 0.6), np.minimum(np.abs((T.s / 0.42) % 1 - 0.5), np.abs((T.t / 0.42) % 1 - 0.5)) - 0.40), "#4d5254", 0.9); T.mettre(np.abs(T.rect(T.w / 2 - 0.8, T.h_ * 0.68, T.w / 2 + 0.8, T.h_ - 0.25, 0.1)) - 0.06, "#17191a", 0.9)
    def ecr(T): c(T); T.mettre(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.5, 0.1), "#0f1a16", 1, haut=-0.1); T.c = mel(T.c, hexa("#5a7a6a"), 0.35 * T.m(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.5)) * lisse(0.3, 0.1, np.abs((T.s * 0.7 + T.t * 0.5) / T.h_ - 0.7)))
    with o.piece("durci" + coul):
        o.boite((-2.6, 0, -1.8), (2.6, 0.55, 1.8), c, "agd", D=4.4, h=(cla, {"D": 6.4}))
        with o.place(0, 0.55, -1.8, rx=-14): o.boite((-2.6, 0, -0.35), (2.6, 3.6, 0), c, "gdh", D=4.4, a=(ecr, {"D": 5}), r=(c, {"D": 3}))


@meuble("t5_poste_commandement", (2, 1, 1), matiere="metal")
def t5_poste_commandement(o):
    """Table de campagne : carte annotée, portable durci, poste radio ; caisse d'archives dessous, chaise pliante renversée."""
    v = lambda T: (peinture(T, "#5d6444", 8341, 0.45, 0.2), T.ombre_bord(0.08, 0.3)); al = avec(peinture, "#33383a", 8342, 0.45, 0.15); x0, x1, z0, z1, H = 6.0, 25.8, 1.2, 11.2, 11.2
    o.boite((x0, H, z0), (x1, H + 0.7, z1), v, "agdr", D=3.2, h=(v, {"D": 3}), b=(assombri(v, 0.5), {"D": 1}))
    for x in (x0 + 0.9, x1 - 0.9): o.barre((x, 0, z0 + 0.4), (x, H, z0 + 1.0), 0.6, 0.6, al, "ahr", D=2.8, cle="pied"); o.barre((x, 0, z1 - 0.4), (x, H, z1 - 1.0), 0.6, 0.6, al, "ahr", D=2.8, cle="pied"); o.barre((x, 3.0, z0 + 0.6), (x, 3.0, z1 - 0.6), 0.45, 0.45, al, "ahr", D=2.8, cle="entre")
    with o.place(12.4, H + 0.72, 6.6, ry=3): MI.carte(o, 11.6, 7.6, 5.4)
    with o.place(20.6, H + 0.7, 5.0, ry=-12): portable(o)
    m = lambda T: (MI.tole_mil(T, 8343, 0.6), T.ombre_bord(0.1, 0.3))
    with o.place(8.6, H + 0.7, 3.2, ry=8): o.boite((-1.9, 0, -1.3), (1.9, 2.6, 1.3), m, "gdhr", D=4, a=(lambda T: (m(T), T.mettre(T.rect(0.4, 0.4, 2.2, 1.2, 0.05), "#101c14", 1), T.texte("47", 1.3, 0.8, 0.62, "#8fd08a", force=1), [T.mettre(T.disque(0.7 + 0.8 * k, 1.9, 0.28), "#121415", 1, haut=0.4, rond=0.15) for k in range(4)], cadran(T, 3.0, 0.85, 0.45, 0.6, "#d6cfb0")), {"D": 6.4}))
    no = avec(plastique, "#1b1d1c", 8344, 0.3); fil(o, [(7.0, H + 0.9, 4.2), (6.4, H + 0.8, 8.0), (6.0, 9.6, 11.4)], 0.13, no, 3, 2.4)
    with o.place(6.4, 7.6, 11.5): o.boite((-0.4, -1.4, -0.4), (0.4, 1.4, 0.2), no, "agdr", D=4.4); [o.boite((-0.55, y, -0.5), (0.55, y + 1.0, 0.6), no, "agdhb", D=4.4, cle="ecout") for y in (-2.0, 1.2)]
    P_ = bois_m("ARCHIVES", "", None, (), 53, ENCRE, 1.3, 1.8, BOIS_N, y=0.5)
    with o.place(12.0, 0, 6.8, ry=-4): caisse_fermee(o, 8.0, 5.2, 5.6, P_, 3.6, 5)
    # chaise pliante tombée
    def cad(T): vide(T); decoupe(T, al, np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.4)) - 0.32); decoupe(T, toile_m("#5d6443", 42), T.rect(0.6, T.h_ * 0.08, T.w - 0.6, T.h_ * 0.42))
    with o.place(28.4, 0.3, 7.2, ry=16): ajouree(o.plan([(-2.4, 0, -4.2), (2.4, 0, -4.2), (2.4, 0, 4.2), (-2.4, 0, 4.2)], cad, D=4.4, double=True, ao=0.1)); ajouree(o.plan([(-2.4, 2.2, -2.6), (2.4, 2.2, -2.6), (2.4, 0, 3.8), (-2.4, 0, 3.8)], cad, D=4.4, double=True, ao=0.1))


# ------------------------------------------------------------------------------------------------ aide humanitaire
@meuble("t5_aide_humanitaire", (2, 1, 1), matiere="carton")
def t5_aide_humanitaire(o):
    """Palette de cartons d'aide : vivres, eau, soins ; un carton ouvert sur ses conserves, sacs de riz à côté."""
    bo = fil_bois("#8a7450", "#5c4a30", 8351, 0.7); c = avec(carton, "#b39a6c", 8352, 0.16, apres=lambda T: T.ombre_bord(0.14, 0.35))
    [o.boite((6.2, 1.4, z), (26.2, 2.0, z + 2.0), bo, "agdh", D=2.6, cle="lame") for z in (1.0, 4.6, 8.2, 11.8)]; [o.boite((x, 0, 1.2), (x + 2.0, 1.4, 13.6), bo, "agd", D=2.4, cle="de") for x in (6.4, 15.2, 24.0)]
    def av(txt, coul):
        def f(T): c(T); T.mettre(np.abs(T.t - T.h_ * 0.42) - 1.0, coul, 0.95); poch(T, txt, T.w / 2, T.h_ * 0.42, 1.45, "#e6e6de", T.w - 1.0, 1.0); lignes(T, 0.8, T.h_ * 0.70, T.w * 0.62, T.h_ * 0.90, 0.42, ENCRE, 0.75, 4, 0.14, 0); T.mettre(np.minimum(T.poly([(T.w - 2.3, T.h_ * 0.80), (T.w - 1.6, T.h_ * 0.69), (T.w - 0.9, T.h_ * 0.80)]), T.rect(T.w - 1.85, T.h_ * 0.79, T.w - 1.35, T.h_ * 0.91)), ENCRE, 0.85)
        return f
    de = lambda T: (c(T), T.mettre(np.abs(T.t - T.h_ / 2) - 0.6, "#8a7448", 0.7), T.mettre(np.abs(T.t - T.h_ / 2) - 0.05, "#4c3822", 0.5), poussiere(T, 0.2, 8353))
    T_ = {"V": av("VIVRES", BLEU_O), "E": av("EAU", "#3f7a8a"), "S": av("SOINS", "#2c6a48")}
    def bx(k, x, y, z, faces, a=0, ouvert=False):
        with o.place(x, y, z, ry=a), o.piece("aide" + k + faces):
            s = (c, {"D": 3}); o.boite((-3.1, 0, -3.0), (3.1, 4.6, 3.0), None, "", a=(T_[k], {"D": 4.6}), g=s if "g" in faces else None, d=(c, {"D": 3}) if "d" in faces else None, h=None if ouvert or "h" not in faces else (de, {"D": 3}))
    for k, x, y, z, f, a in (("V", 9.6, 2.0, 10.2, "g", 1), ("E", 16.0, 2.0, 10.4, "h", -2), ("S", 22.4, 2.0, 10.2, "dh", 2), ("S", 9.8, 6.6, 10.0, "gdh", -3), ("E", 9.6, 11.2, 4.2, "gh", 2), ("V", 16.0, 6.6, 4.4, "", 0), ("V", 15.9, 11.2, 4.2, "dh", -3)): bx(k, x, y, z, f, a)
    # carton ouvert
    with o.place(22.4, 6.6, 4.2, ry=4):
        s = (c, {"D": 3}); o.boite((-3.1, 0, -3.0), (3.1, 4.2, 3.0), None, "", a=(T_["V"], {"D": 4.6}), d=s)
        def boi(T): T.fond("#2b2014"); [(T.mettre(T.disque(1.1 + 1.95 * i, 1.0 + 1.9 * j, 0.88), "#8d9294", 1, haut=0.35, rond=0.15), T.mettre(np.abs(T.disque(1.1 + 1.95 * i, 1.0 + 1.9 * j, 0.6)) - 0.07, "#5d6163", 0.9)) for i in range(3) for j in range(3) if (i, j) != (2, 0)]; T.ombre_bord(0.4, 0.7)
        dedans_boite(o, -3.0, 3.2, -2.9, 3.0, 4.2, 2.9, assombri(c, 0.7), 2); o.plan([(-3.0, 3.2, -2.9), (3.0, 3.2, -2.9), (3.0, 3.2, 2.9), (-3.0, 3.2, 2.9)], boi, D=4.6, ao=0.5)
        for (dx, dz, ry, a, l) in ((0, 3.0, 0, 140, 6.2), (3.1, 0, 90, 60, 6.0), (-3.1, 0, 270, 40, 6.0)):
            with o.place(dx, 4.2, dz, ry=ry):
                with o.place(0, 0, 0, rx=a): o.plan([(-l / 2, 2.0, 0), (l / 2, 2.0, 0), (l / 2, 0, 0), (-l / 2, 0, 0)], c, ("rabat", l), 3, double=True)
    # sacs de riz
    def ri(T): tissu(T, "#c9c2a8", 8355, 0.05, 0.14, 0.2); T.crasse(0.15, 8356)
    def rh(T): ri(T); T.mettre(np.abs(T.t - T.h_ * 0.5) - 1.1, BLEU_O, 0.9); T.texte("RIZ", T.w / 2, T.h_ * 0.5, 1.6, "#e6e6de", force=1.0)
    for x, y, z, a in ((28.8, 0, 6.6, 82), (28.6, 0, 11.6, 96), (28.7, 2.0, 9.0, 86)):
        with o.place(x, y, z, ry=a), o.piece("riz"): o.coussin((-3.0, 0, -2.3), (3.0, 2.1, 2.3), ri, 0.7, "agdr", D=3.4, h=(rh))


# ------------------------------------------------------------------------------------------------ table d'opérations
@meuble("t5_table_operations", (2, 1, 1), matiere="metal")
def t5_table_operations(o):
    """Grande table d'opérations : carte en relief, pions, jumelles, règle ; pieds croisés et chaise pliante devant."""
    v = lambda T: (peinture(T, "#6f7778", 8361, 0.4, 0.2), T.ombre_bord(0.08, 0.3)); al = avec(peinture, "#4a5254", 8362, 0.4, 0.15); x0, x1, z0, z1, H = 1.6, 30.4, 1.2, 11.6, 11.9
    o.boite((x0, H, z0), (x1, H + 0.7, z1), v, "agdr", D=2.8, h=(v, {"D": 2.4}), b=(assombri(v, 0.5), {"D": 1}))
    for x in (3.6, 28.4): o.barre((x, 0, z0 + 0.6), (x, H, z1 - 0.6), 0.6, 0.6, al, "ahr", D=2.8, cle="croix1"); o.barre((x + 0.7, 0, z1 - 0.6), (x + 0.7, H, z0 + 0.6), 0.6, 0.6, al, "ahr", D=2.8, cle="croix2")
    o.barre((3.9, H / 2, 6.4), (28.8, H / 2, 6.4), 0.5, 0.5, al, "ahr", D=2.4)
    with o.place(14.6, H + 0.72, 6.3, ry=-1.5): MI.carte(o, 21.0, 8.6, 4.6)
    for x, z, c in ((8.4, 4.6, BLEU_O), (12.6, 7.6, BLEU_O), (17.0, 4.4, "#a5382b"), (20.4, 7.4, "#a5382b"), (15.4, 8.6, BLEU_O)): o.cylindre((x, H + 0.75, z), (0, 1, 0), [(0.18, 1.1), (0.45, 0)], 4, avec(uni(c)), D=4, cle="pion" + c)
    with o.place(27.6, H + 0.7, 4.6, ry=-40): jumelles(o)
    with o.place(27.6, H + 0.7, 9.0): o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 1.4), (0.68, 0)], 6, avec(acier, "#8d9396", 8363, "s", 0.45), haut=avec(uni("#24190f")), D=4.4, plein=False)
    with o.place(10.6, H + 0.8, 10.4, ry=5): o.boite((-3.4, 0, -0.35), (3.4, 0.15, 0.35), avec(uni("#c9b26a")), "a", D=3, h=(lambda T: (T.fond("#c9b26a"), T.mettre(np.maximum(np.abs((T.s / 0.4) % 1 - 0.5) * 0.4 - 0.06, T.t - 0.4), ENCRE, 0.9)), {"D": 5}))
    # chaise pliante
    n = avec(peinture, "#4a5254", 8364, 0.4, 0.15); t = toile_m("#5d6443", 43)
    with o.place(12.4, 0, 13.0, ry=14):
        for x in (-2.0, 2.0): o.barre((x, 0, 2.0), (x, 5.2, -2.0), 0.4, 0.4, n, "ahr", D=3, cle="ch1"); o.barre((x * 0.86, 0, -2.0), (x * 0.86, 10.0, 2.2), 0.4, 0.4, n, "ahr", D=3, cle="ch2")
        o.boite((-2.2, 4.6, -2.0), (2.2, 5.1, 1.6), t, "agdh", D=3.6)
        with o.place(0, 7.4, 1.35, rx=-157): o.plan([(-1.8, 2.4, 0), (1.8, 2.4, 0), (1.8, 0, 0), (-1.8, 0, 0)], t, D=3.6, double=True)


# ------------------------------------------------------------------------------------------------ réservoir souple
@meuble("t5_reservoir_souple", (2, 1, 1), matiere="tissu")
def t5_reservoir_souple(o):
    """Réservoir souple de carburant sur sa bâche, vanne et tuyau, petite pompe, extincteur."""
    ba_ = lambda T: (tissu(T, "#4a5240", 8371, 0.02, 0.12, 0.1), T.crasse(0.3, 8372, 0.3, 0.6), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5)) - 0.08, "#2f3a2f", 0.8), [T.mettre(np.abs(T.disque(x, y, 0.32)) - 0.1, "#8d9294", 1) for x in (0.7, T.w - 0.7) for y in (0.7, T.h_ - 0.7)])
    with o.place(15.4, 0, 8.0, ry=-1): o.boite((-13.8, 0, -7.0), (13.8, 0.2, 7.0), avec(uni("#3a4232")), "agd", D=1.6, h=(ba_, {"D": 2.6}))
    def cu(T): caoutchouc(T, "#33382c", 8373); T.crasse(0.25, 8374, 0.4, 0.6, (0.36, 0.32, 0.22)); T.b += 0.12
    def dess(T):
        cu(T); T.h += 0.5 * np.sin(T.s * 0.7 + 3 * bruit3(T.P, 0.2, 8375, 2)) * 0.3; [T.mettre(np.abs(T.s - T.w * q) - 0.22, "#23271d", 1, haut=0.25, rond=0.15) for q in (0.25, 0.5, 0.75)]; x, y = T.w * 0.125, T.h_ / 2; d = np.abs(T.s - x) + np.abs(T.t - y) - 1.25; T.mettre(d, "#a5432c", 1); T.mettre(np.abs(d + 0.18) - 0.07, ENCRE, 0.9); T.mettre(np.minimum(T.disque(x, y + 0.2, 0.4), T.poly([(x - 0.34, y + 0.1), (x, y - 0.72), (x + 0.36, y + 0.1)])), ENCRE, 1); T.texte("DIESEL", T.w * 0.375, T.h_ / 2, 1.5, BLANC_M, force=0.95); T.mettre(np.abs(T.disque(T.w * 0.84, T.h_ / 2, 1.4)) - 0.16, "#8d9294", 0.9, haut=0.3)
    o.coussin((3.2, 0.2, 2.2), (26.6, 4.2, 12.2), cu, 1.9, "agdr", D=3, h=(dess), a=lambda T: (cu(T), [T.mettre(np.abs(T.s - T.w * (0.08 + 0.84 * q)) - 0.22, "#23271d", 1, haut=0.25) for q in (0.25, 0.5, 0.75)]))
    ac = avec(acier, "#8d9294", 8376, "s", 0.45); no = avec(caoutchouc, "#1d1f21", 8377); ro = avec(peinture, "#9a2c22", 8378, 0.35, 0.15)
    o.cylindre((21.6, 4.1, 7.2), (0, 1, 0), [(0.9, 0.8), (1.1, 0)], 7, ac, haut=ac, D=4)
    tube(o, (26.2, 1.5, 7.4), (28.2, 1.5, 7.4), 0.5, ac, 6, 4, "b"); o.cylindre((27.4, 1.9, 7.4), (0, 1, 0), [(0.18, 1.0), (0.18, 0)], 4, ac, D=4); o.boite((26.7, 2.8, 7.2), (28.3, 3.1, 7.6), ro, "agdhb", D=4)
    tuyau(o, [(28.2, 1.5, 7.4), (29.2, 0.6, 9.4), (27.6, 0.45, 13.6), (24.8, 0.6, 15.6)], 0.42, no, 5, 2.8)
    m = lambda T: (peinture(T, "#c49a22", 8379, 0.5, 0.2), T.ombre_bord(0.1, 0.3))
    with o.place(22.6, 0.0, 15.6, ry=6): o.boite((-2.4, 0.6, -1.4), (2.2, 3.4, 1.4), m, "gdh", D=3.8, a=(lambda T: (m(T), persiennes(T, 0.5, 0.6, 2.3, T.h_ - 0.5, 0.5), cadran(T, 3.3, 1.1, 0.6, 0.5)), {"D": 5.4})); o.boite((-2.6, 0, -1.2), (2.4, 0.6, 1.2), avec(uni("#26292b")), "agd", D=3)
    with o.place(6.4, 0, 14.6, ry=-4, rz=-88, sol=0): extincteur(o, 6.0, 1.35, 7)


# ------------------------------------------------------------------------------------------------ coffre de blindé
@ouvrable("t5_coffre_vehicule", (1, 1, 1), matiere="metal")
def t5_coffre_vehicule(o):
    """Coffre extérieur de blindé démonté : tôle blanche boueuse, couvercle entrebâillé, câble de remorquage, sangle jaune."""
    boue = lambda T: T.mettre(T.h_ - T.t - 1.3 * bruit3(P3(T.s * 0.5, 0 * T.s, 3.0), 1, 8382, 3), "#6b5a40", 0.85); b = lambda T: (peinture(T, "#c4c4b6", 8381, 0.6, 0.3), T.ombre_bord(0.1, 0.35))
    def dv(T): b(T); T.mettre(np.abs(T.rect(0.8, 1.2, T.w - 0.8, T.h_ - 0.8, 0.2)) - 0.12, "#8d8d80", 0.8, haut=-0.25); [T.mettre(np.maximum(np.abs(T.s - T.w * q) - 0.35, 1.4 - T.t), "#d0d0c2", 0.9, haut=0.3, rond=0.15) for q in (0.34, 0.66)]; T.mettre(T.rect(T.w * 0.38, 2.6, T.w * 0.62, 4.6), "#c4c4b6", 1); T.texte("14", T.w / 2, 3.6, 2.0, BLEU_O, force=0.95); [T.mettre(T.rect(T.w * q - 0.55, 0.0, T.w * q + 0.55, 1.7, 0.1), "#6b6f70", 1, haut=0.35, rond=0.1) for q in (0.20, 0.80)]; boue(T)
    def cote(T): b(T); T.mettre(np.abs(T.rect(0.8, 1.2, T.w - 0.8, T.h_ - 0.8, 0.2)) - 0.12, "#8d8d80", 0.8, haut=-0.25); T.mettre(np.abs(T.rect(T.w / 2 - 1.4, 2.2, T.w / 2 + 1.4, 3.4, 0.4)) - 0.22, "#33383a", 1, haut=0.35); boue(T)
    x0, x1, z0, z1, h = 0.6, 15.4, 0.6, 8.6, 6.6; f = (cote, {"D": 4}); a_soi(o, o.boite((x0, 0, z0), (x1, h, z1), None, "", a=(dv, {"D": 5}), g=f, d=f)["a"]); bord_ouvert(o, x0, x1, z0, z1, h, b, 0.5, 4)
    def ded(T): objets_eparses(T, ("#8d9294", "#a5382b", "#5d6444", "#c9a22c", "#33383a"), 16, 23, "#121415", (0.8, 2.2), (0.35, 0.7))
    creux(o, x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5, h, 1.0, assombri(b, 0.5), ded, 4.4, 0.5, 3.6, g=8387)
    with o.refait(), o.place(0, h + 0.05, z0 + o.ouv(0, 0.8), rx=o.ouv(-13, -64)): o.boite((x0 - 0.2, 0, 0), (x1 + 0.2, 0.7, z1 - z0 + 0.3), b, "agd", D=4, h=(lambda T: (b(T), [T.mettre(np.abs(T.rect(T.w * a, 1.0, T.w * c, T.h_ - 1.0, 0.2)) - 0.14, "#8d8d80", 0.8, haut=0.25) for a, c in ((0.06, 0.47), (0.53, 0.94))], poussiere(T, 0.3, 8384)), {"D": 3.6}), b=(assombri(b, 0.45), {"D": 1.4}))
    ja = lambda T: (tissu(T, "#b8902c", 8385, 0.03, 0.05, 0.3), T.mettre(np.abs(T.s - T.w / 2) - 0.08, "#7d6420", 0.8))
    with o.si_ferme(): bande(o, [(11.6, h + 1.0, z1 - 1.2), (11.6, h + 0.2, z1 + 0.35), (11.9, 0.3, z1 + 0.5), (12.4, 0.12, z1 + 1.8)], 1.1, ja, 4.4)
    ajouree(o.plan([(1.4, 0.13, 7.0), (9.4, 0.13, 7.0), (9.4, 0.13, 10.6), (1.4, 0.13, 10.6)], lambda T: (vide(T), decoupe(T, lambda L: corde_tex(L, "#6b6f70", 8386, 0.4), ligne_souple(T, [(0.4, 2.0), (2.4, 3.0), (5.0, 2.3), (6.6, 3.0)]) - 0.24), decoupe(T, uni("#4a4d50"), np.abs(T.disque(7.1, 2.8, 0.62)) - 0.26)), D=5, ao=0.2))


# ------------------------------------------------------------------------------------------------ robot démineur
@meuble("t5_robot_demineur", (1, 1, 1), matiere="metal")
def t5_robot_demineur(o):
    """Robot de déminage à chenilles, bras replié et pince, caméra, antenne ; valise de commande ouverte devant."""
    v = lambda T: (peinture(T, "#6b6f4c", 8391, 0.4, 0.2), T.ombre_bord(0.1, 0.35)); gr = avec(peinture, "#6f7678", 8392, 0.35, 0.12); no = avec(caoutchouc, "#1e2022", 8393)
    def ch(T):
        no(T); T.mettre(np.abs((T.s / 0.62) % 1 - 0.5) - 0.12, "#0c0d0e", 0.8); y = T.h_ / 2; T.mettre(np.maximum(np.abs(T.t - y) - T.h_ * 0.30, np.abs(T.s - T.w / 2) - T.w * 0.36), "#33383a", 1, haut=-0.2)
        for i in range(4): x = T.w * (0.17 + 0.22 * i); r = 1.05 if i in (0, 3) else 0.8; T.mettre(T.disque(x, y + (0 if i in (0, 3) else 0.28), r), "#6b6f4c", 1, haut=0.35, rond=0.2); T.mettre(T.disque(x, y + (0 if i in (0, 3) else 0.28), r * 0.4), "#26292b", 1)
    tr = lambda T: (no(T), T.mettre(np.abs(((T.s if T.w > 3 else T.t) / 0.62) % 1 - 0.5) - 0.2, "#0c0d0e", 0.9, haut=-0.3)); K = [(2.4, 3.2), (13.0, 3.2), (14.2, 1.9), (13.2, 0.0), (2.4, 0.0), (1.4, 1.5)]
    pan(o, K, 6.8, 8.8, ch, tr, 4.6, 3.4, "a", "chav"); pan(o, K, 1.2, 3.2, ch, tr, 3.0, 3.0, "a", "char")
    o.boite((3.0, 1.0, 3.2), (12.8, 4.2, 6.8), v, "gd", D=4, h=(lambda T: (v(T), persiennes(T, 0.8, 0.7, 3.4, T.h_ - 0.6, 0.55), T.texte("04", T.w * 0.50, T.h_ / 2, 1.7, BLANC_M, force=0.95), [T.mettre(T.disque(x, y, 0.16), "#a9adae", 1, haut=0.3) for x in (0.4, T.w - 0.4) for y in (0.4, T.h_ - 0.4)]), {"D": 5}))
    o.boite((2.6, 3.2, 3.4), (4.8, 5.0, 6.6), v, "agdh", D=4)
    # bras
    o.cylindre((10.8, 4.2, 5.0), (0, 1, 0), [(1.1, 0.8), (1.3, 0)], 7, gr, haut=gr, D=4); o.barre((10.8, 4.8, 5.0), (6.0, 9.2, 5.0), 1.0, 0.9, gr, "ahrb", D=4); o.barre((6.0, 9.2, 5.8), (11.8, 8.2, 6.4), 0.8, 0.8, gr, "ahrb", D=4); o.cylindre((6.0, 9.2, 4.3), (0, 0, 1), [(0.75, 2.1), (0.75, 0)], 6, avec(uni("#33383a")), haut=avec(uni("#4a5052")), D=4, plein=False, avant=(0, -1, 0))
    for s in (-1, 1): o.barre((11.8, 8.2, 6.4), (13.2, 8.4 + s * 0.8, 6.6), 0.35, 0.3, no, "ahrb", D=4, cle="pince"); o.barre((13.2, 8.4 + s * 0.8, 6.6), (14.2, 8.2 + s * 0.25, 6.7), 0.35, 0.3, no, "ahrb", D=4, cle="pincb")
    o.boite((7.0, 9.6, 4.4), (9.0, 10.6, 5.6), avec(plastique, "#26292b", 8395, 0.4), "grh", D=4.4, a=(lambda T: (T.fond("#26292b"), [T.mettre(T.disque(x, T.h_ / 2, 0.36), "#4f7486", 1, haut=0.2) for x in (0.55, 1.45)]), {"D": 6}), d=avec(plastique, "#26292b", 8395, 0.4))
    tube(o, (3.4, 5.0, 4.0), (3.0, 9.4, 3.6), 0.11, avec(uni("#1b1d1f")), 3, 2)
    # valise de commande
    def ecran(T): noir_p(T); T.mettre(T.rect(0.6, 0.4, T.w * 0.62, T.h_ - 0.4, 0.1), "#0f1a16", 1); T.mettre(T.rect(0.8, 0.6, T.w * 0.62 - 0.2, T.h_ - 0.6), "#3f5a4a", 0.6); T.mettre(np.abs(T.disque(T.w * 0.33, T.h_ / 2, 0.7)) - 0.05, "#8fd08a", 0.9); lignes(T, T.w * 0.67, 0.6, T.w - 0.5, T.h_ - 0.6, 0.45, "#a9adae", 0.8, 3, 0.14, 0)
    def cmd(T): noir_p(T); T.c *= 1.1; [(T.mettre(T.disque(x, T.h_ / 2, 0.62), "#33383a", 1, haut=0.2), T.mettre(T.disque(x, T.h_ / 2, 0.36), "#101213", 1, haut=0.6, rond=0.25)) for x in (1.3, T.w - 1.3)]; [T.mettre(T.disque(T.w / 2 - 0.9 + 0.6 * i, T.h_ * 0.40, 0.19), c, 1, haut=0.3) for i, c in enumerate(("#a5281e", "#c9a22c", "#58d060", "#ddd8c6"))]
    with o.place(7.4, 0, 11.8, ry=-6): coffre(o, 7.4, 1.6, 3.4, noir_p, cmd, 0.35, 0.5, 108, noir_p, ecran, noir_p, 0.35, 4, 5.4)


# ------------------------------------------------------------------------------------------------ lance-roquettes
def roquette(o):
    """Roquette couchée le long de x : ogive verte, corps, ailettes repliées."""
    v = lambda T: (peinture(T, "#5d6541", 8401, 0.3, 0.12), T.mettre(np.abs(T.t - T.h_ * 0.7) - 0.25, "#c9a22c", 1) if T.h_ > 2.2 else None); g = avec(peinture, "#6f7678", 8402, 0.3, 0.12)
    with o.piece("roquette"): o.cylindre((0.6, 0.95, 0), (1, 0, 0), [(0.2, 4.6), (0.95, 2.6), (0.95, 1.0), (0.45, 0)], 7, v, D=4.2); o.cylindre((-4.6, 0.95, 0), (1, 0, 0), [(0.45, 5.2), (0.45, 1.0), (0.7, 0)], 6, g, bas=g, D=3.6, plein=False)


@ouvrable("t5_caisse_lance_roquettes", (2, 1, 1), matiere="metal")
def t5_caisse_lance_roquettes(o):
    """Longue caisse ouverte : lance-roquettes couché dans la mousse, viseur, trois logements ; deux roquettes au sol."""
    v = lambda T: (plastique(T, "#8a8462", 8411, 0.25, 0.5), T.crasse(0.22, 8412), T.ombre_bord(0.08, 0.35))
    def cote(T): v(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.3, 1.6, T.w / 2 + 1.3, 2.8, 0.4)) - 0.2, "#23272b", 1, haut=0.35, rond=0.12)
    def dv(T): v(T); [T.mettre(np.abs(T.s - T.w * q) - 0.45, "#96906d", 1, haut=0.25, rond=0.12) for q in (0.06, 0.30, 0.70, 0.94)]; T.texte("ROQUETTES", T.w / 2, T.h_ * 0.56, 1.7, ENCRE, force=0.92, etire=0.92); [T.mettre(T.rect(T.w * q - 0.6, 0.0, T.w * q + 0.6, 1.5, 0.1), "#33383a", 1, haut=0.35, rond=0.12) for q in (0.18, 0.82)]
    def ded(T):
        mousse(T, "#2b2f31", 1.2); y = 1.9; F = [(T.rect(1.2, y - 0.75, T.w - 1.2, y + 0.75, 0.2), "#4a5036"), (T.rect(T.w - 3.6, y - 1.05, T.w - 1.0, y + 1.05, 0.2), "#33383a"), (T.rect(0.9, y - 1.0, 2.6, y + 1.0, 0.2), "#33383a"), (T.rect(T.w * 0.36, y - 1.0, T.w * 0.52, y + 1.0, 0.2), "#7a5230"), (T.poly([(T.w * 0.56, y + 0.6), (T.w * 0.60, y + 0.6), (T.w * 0.62, y + 2.4), (T.w * 0.58, y + 2.5)]), "#7a5230"), (T.poly([(T.w * 0.44, y + 0.6), (T.w * 0.48, y + 0.6), (T.w * 0.47, y + 2.3), (T.w * 0.435, y + 2.3)]), "#26292b")]; d0 = np.minimum.reduce([d for d, c in F]); creuse(T, d0)
        for d, c in F: T.mettre(d, c, 1, haut=0.55, rond=0.35, brillant=0.3)
        T.mettre(np.maximum(d0 + 0.2, np.abs(T.t - y + 0.35) - 0.10), "#7d8462", 0.6); lunette(T, 1.4, T.h_ - 1.3, 5.2, "#26292b")
        for i in range(2): x = T.w * 0.66 + 4.2 * i; d = T.rect(x, T.h_ - 1.9, x + 3.6, T.h_ - 0.7, 0.4); creuse(T, d)
    with o.place(16.0, 0, 5.0): coffre(o, 26.4, 5.2, 7.0, cote, ded, 0.7, 1.0, 97, dv, lambda T: mousse(T, "#2f3436", 1.4), v, 0.5, 3.2, 4.4)
    with o.place(10.6, 0, 11.8, ry=7): roquette(o)
    with o.place(20.4, 0, 12.6, ry=-9): roquette(o)


# ------------------------------------------------------------------------------------------------ râtelier à obus
@meuble("t5_rack_obus", (2, 1, 1), matiere="metal")
def t5_rack_obus(o):
    """Râtelier de gros obus couchés, ceintures jaunes et fusées de laiton ; caisse de fusées et douille à côté."""
    ac = avec(peinture, "#33383a", 8421, 0.6, 0.18); L = 13.6
    v = lambda T: (peinture(T, "#5d6541", 8422, 0.4, 0.18), T.mettre(np.abs(T.t - 0.9) - 0.32, "#c9a22c", 1) if T.h_ > 6 else None, T.mettre(np.abs(T.t - T.h_ + 1.1) - 0.36, CUIVRE_C, 1, haut=0.15) if T.h_ > 6 else None); la = avec(acier, "#a48c4e", 8423, "s", 0.5)
    def obus_(k=0):
        with o.piece("gros"): o.cylindre((0, 0, 0), (1, 0, 0), [(0.6, L - 1.4), (1.75, L - 6.2), (1.75, 0)], 7, v, bas=lambda T: (v(T), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.1)) - 0.12, "#33391f", 0.9, haut=-0.2)), D=3.6); o.cylindre((L - 1.4, 0, 0), (1, 0, 0), [(0.2, 1.4), (0.6, 0)], 5, la, D=4)
    for x, y, z in ((3.6, 2.7, 3.6), (4.4, 2.7, 8.6), (3.4, 7.4, 3.8)):
        with o.place(x, y, z): obus_()
    for x in (4.2, 15.2):
        for z in (1.4, 10.8): o.barre((x, 0, z), (x, 10.2, z), 0.8, 0.8, ac, "ahrg", haut=(0, 0, 1), D=2.6, cle="mont")
        o.barre((x, 0.5, 1.4), (x, 0.5, 10.8), 0.8, 0.8, ac, "ahr", D=2.6, cle="bas"); o.barre((x, 5.2, 1.4), (x, 5.2, 10.8), 0.7, 0.7, ac, "ahrb", D=2.6, cle="mil")
    with o.place(22.8, 0, 4.4, ry=-4): caisse_ouverte(o, 9.0, 5.0, 6.4, bois_m("FUSÉES", "", (JAUNE_M, 0.88, 0.25), (), 55, JAUNE_M, 1.4, 1.8, y=0.46), lambda T: (T.fond("#17130d"), [(T.mettre(T.disque(0.95 + 1.55 * i, 0.95 + 1.6 * j, 0.66), "#a48c4e", 1, haut=0.4, rond=0.35), T.mettre(T.disque(0.95 + 1.55 * i, 0.95 + 1.6 * j, 0.24), "#e0cf96", 0.9)) for i in range(5) for j in range(3) if (i + j) % 6 != 4], T.ombre_bord(0.35, 0.6)), 0.8)
    with o.place(23.6, 0, 11.4, ry=18): o.cylindre((-3.4, 1.55, 0), (1, 0, 0), [(1.4, 6.6), (1.55, 0)], 7, avec(acier, LAITON_C, 8425, "t", 0.5), haut=avec(uni("#1b140a")), bas=lambda T: (acier(T, LAITON_C, 8425, "s", 0.5), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.2)) - 0.08, "#6d5222", 0.9), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.4), "#8d6a2c", 1)), D=3.8)


# ------------------------------------------------------------------------------------------------ caisse d'armes bleue
@ouvrable("t5_caisse_armes_onu", (2, 1, 1), matiere="metal")
def t5_caisse_armes_onu(o):
    """Coffre d'armes bleu scellé : nervures, sauterelles, chaîne et cadenas, étiquette de contrôle."""
    x0, x1, z0, z1, H = 3.6, 28.4, 0.8, 10.0, 7.6
    def coins(T): [T.mettre(np.maximum(np.abs(T.s - x) - 1.0, np.abs(T.t - y) - 1.0), "#8d9294", 1, haut=0.2, rond=0.12) for x in (0, T.w) for y in (0, T.h_)]
    def cote(T): bleu_o(T, 11); [T.mettre(np.maximum(np.abs(T.s - T.w * q) - 0.5, 2.0 - T.t), "#5a86aa", 1, haut=0.35, rond=0.2) for q in (0.24, 0.76)]; T.mettre(np.abs(T.rect(T.w / 2 - 1.5, 3.0, T.w / 2 + 1.5, 4.4, 0.4)) - 0.22, "#23272b", 1, haut=0.4, rond=0.12); coins(T)
    def dv(T): bleu_o(T, 11); T.mettre(np.abs(T.t - 1.55) - 0.09, "#2b445a", 0.95, haut=-0.25); [T.mettre(np.maximum(np.abs(T.s - T.w * q) - 0.55, 2.1 - T.t), "#5a86aa", 1, haut=0.35, rond=0.2) for q in (0.10, 0.16, 0.22, 0.78, 0.84, 0.90)]; T.texte("ARMES", T.w * 0.42, T.h_ * 0.60, 2.3, "#e0e2dc", force=0.95); T.mettre(T.rect(T.w * 0.62, T.h_ * 0.40, T.w * 0.745, T.h_ * 0.80, 0.05), "#ddd8c6", 1, haut=0.05); T.mettre(T.rect(T.w * 0.62, T.h_ * 0.40, T.w * 0.745, T.h_ * 0.52), "#c9772c", 1); lignes(T, T.w * 0.63, T.h_ * 0.56, T.w * 0.735, T.h_ * 0.77, 0.42, ENCRE, 0.85, 3, 0.15, 0); coins(T); [T.mettre(T.rect(T.w * q - 0.7, 0.5, T.w * q + 0.7, 2.8, 0.1), "#8d9294", 1, haut=0.35, rond=0.12) for q in (0.29, 0.70)]
    f = (cote, {"D": 3.6}); B_ = o.boite((x0, 0, z0), (x1, H, z1), None, "", a=(dv, {"D": 4.4}), g=f, d=f, h=(lambda T: (bleu_o(T, 12), [T.mettre(np.abs(T.s - T.w * q) - 0.5, "#5a86aa", 1, haut=0.35, rond=0.2) for q in (0.10, 0.30, 0.50, 0.70, 0.90)], coins(T), poussiere(T, 0.25, 8433)), {"D": 3}))
    couvercle_leve(o, B_["h"], x0, x1, z0, z1, H, lambda T: bleu_o(T, 11), -60, 3.6, g=8437); a_soi(o, B_["a"])
    def mail(T): vide(T); k = 1.15; u = (T.t / k) % 1 - 0.5; i = np.floor(T.t / k) % 2; x = T.s - T.w / 2; decoupe(T, avec(acier, "#7d8285", 8435, "s", 0.5), np.where(i < 1, np.abs(np.hypot(x / 0.75, u * k / 1.0) - 0.5) * 0.7 - 0.15, np.maximum(np.abs(x) - 0.16, np.abs(u * k) - 0.62)))
    with o.si_ferme():
        for q in ([(6.8, H + 0.14, z0), (8.4, H + 0.14, z0), (8.4, H + 0.14, z1 + 0.14), (6.8, H + 0.14, z1 + 0.14)], [(6.8, H + 0.14, z1 + 0.16), (8.4, H + 0.14, z1 + 0.16), (8.4, 0.1, z1 + 0.16), (6.8, 0.1, z1 + 0.16)]): ajouree(o.plan(q, mail, D=5, ao=0.2))
    with o.si_ferme(), o.place(7.6, 3.4, z1 + 0.2, rz=6): o.boite((-0.95, -1.4, 0), (0.95, 0.5, 0.8), avec(acier, "#a48c4e", 8436, "s", 0.5), "gdhb", D=4.4, a=(lambda T: (acier(T, "#a48c4e", 8436, "s", 0.5), T.mettre(np.minimum(T.disque(T.w / 2, T.h_ * 0.45, 0.24), T.rect(T.w / 2 - 0.1, T.h_ * 0.45, T.w / 2 + 0.1, T.h_ * 0.72)), "#17191a", 1)), {"D": 6})); ajouree(o.plan([(-0.8, 1.7, 0.4), (0.8, 1.7, 0.4), (0.8, 0.3, 0.4), (-0.8, 0.3, 0.4)], lambda T: (vide(T), decoupe(T, uni("#c9cdcd"), np.abs(T.rect(0.25, 0.25, T.w - 0.25, T.h_ + 1, 0.5)) - 0.17)), D=6, double=True, ao=0.1))


# ------------------------------------------------------------------------------------------------ caisse de tentes
@ouvrable("t5_caisse_tentes_onu", (1, 1, 1), matiere="bois")
def t5_caisse_tentes_onu(o):
    """Caisse de bois clair : tente bleue roulée et sanglée, piquets en fagot, bâche bleue qui pend."""
    P_ = bois_m("TENTES", "", None, (0.12, 0.88), 57, BLEU_O, 1.7, 2.0, BOIS_N, y=0.54); bl = lambda T: (tissu(T, "#3f6d96", 8441, 0.03, 0.12, 0.15), T.ombre_bord(0.1, 0.3))
    def ded(T): paille_m(T, 13); T.c *= 0.55
    with o.place(8.0, 0, 7.0): a_soi(o, caisse_ouverte(o, 15.2, 4.6, 8.6, P_, ded, 1.2, coul=BOIS_N)["a"])
    def ro(T): bl(T); [T.mettre(np.abs(T.t - T.h_ * q) - 0.36, "#cfc9ab", 1, haut=0.2) for q in (0.2, 0.8)]; T.h += 0.25 * np.abs(np.sin(T.t * 1.4))
    def spi(T): bl(T); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); u = (q / 0.55 + a / (2 * math.pi)) % 1; T.c *= (1 - 0.5 * lisse(0.24, 0.06, np.abs(u - 0.5)))[..., None]
    with o.si_ferme(): o.cylindre((1.6, 4.5, 5.6), (1, 0, 0), [(1.75, 12.6), (1.75, 0)], 9, ro, haut=spi, bas=spi, D=4)
    with o.si_ferme():
        for i, (y, z) in enumerate(((4.1, 8.4), (4.2, 9.3), (4.9, 8.8))): tube(o, (1.4 + 0.5 * i, y, z), (13.6 + 0.4 * i, y, z), 0.42, avec(acier, "#a9adb0", 8443, "t", 0.45), 5, 3, "ab", cle="mat")
    with o.si_ferme():
        for i, q in enumerate(([(9.2, 4.72, 9.0), (13.6, 4.72, 9.0), (13.6, 4.75, 11.45), (9.2, 4.75, 11.45)], [(9.2, 4.75, 11.45), (13.6, 4.75, 11.45), (13.9, 1.4, 11.7), (9.0, 1.0, 11.7)])): f = o.plan(q, lambda T: (bl(T), T.mettre(np.abs(T.t - T.h_ + 0.5) - 0.08, "#2b4a66", 0.9), [T.mettre(np.abs(T.disque(x, T.h_ - 0.5, 0.24)) - 0.09, "#a9adae", 1) for x in (0.8, T.w - 0.8)]) if T.h_ > 3 else bl(T), ("bache", i), 4.4); f.exact = np.array(q)


# ------------------------------------------------------------------------------------------------ mines antichar
def mine_ac(o):
    """Mine antichar : corps vert, plateau de pression, poignée."""
    v = lambda T: (peinture(T, "#5d6541", 8451, 0.45, 0.18), T.ombre_bord(0.1, 0.3))
    def d(T): v(T); q = T.disque(T.w / 2, T.h_ / 2, 0); [T.mettre(np.abs(q - r) - 0.12, "#33391f", 0.9, haut=-0.2) for r in (2.6, 2.0)]; T.texte("AC-7", T.w / 2, T.h_ / 2 + 2.28, 0.6, JAUNE_M, force=0.9)
    with o.piece("mineac"): o.cylindre((0, 0, 0), (0, 1, 0), [(2.7, 1.6), (3.0, 1.2), (3.0, 0)], 10, v, haut=d, D=4); o.cylindre((0, 1.6, 0), (0, 1, 0), [(1.3, 0.5), (1.5, 0)], 8, v, haut=lambda T: (v(T), T.mettre(np.maximum(T.disque(T.w / 2, T.h_ / 2, 1.0), np.abs(T.s - T.w / 2) - 0.14), "#c9a22c", 0.95), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.34), "#8d9294", 1, haut=0.3)), D=4.6)


@ouvrable("t5_caisse_mines", (1, 1, 1), matiere="bois")
def t5_caisse_mines(o):
    """Caisse à quatre logements de mines antichar, l'une posée devant, l'autre appuyée contre la caisse."""
    P_ = bois_m("", "", None, (0.10, 0.90), 59)
    def av(T): P_[1](T); poch(T, "MINES", T.w * 0.38, T.h_ * 0.52, 1.7, JAUNE_M, 6.0); x, y = T.w * 0.72, T.h_ * 0.50; d = T.poly([(x, y - 1.9), (x + 1.9, y + 1.4), (x - 1.9, y + 1.4)]); T.mettre(d, "#a5281e", 1); T.mettre(d + 0.36, "#dcd6c4", 1); T.mettre(np.minimum(T.disque(x, y + 0.35, 0.55), T.rect(x - 0.3, y + 0.5, x + 0.3, y + 1.05)), ENCRE, 1); [T.mettre(T.disque(x + s * 0.22, y + 0.35, 0.16), "#dcd6c4", 1) for s in (-1, 1)]
    def ded(T):
        T.fond("#1b170f"); T.mettre(np.minimum(np.abs(T.s - T.w * 0.5), np.abs(T.t - T.h_ * 0.5)) - 0.3, "#8a7550", 1, haut=0.5)
        for i, (qx, qy) in enumerate(((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75))):
            x, y, r = T.w * qx, T.h_ * qy, min(T.h_ * 0.24, 2.2)
            if i == 3: continue
            T.mettre(T.disque(x, y, r), "#5d6541", 1, haut=0.35, rond=0.3); T.mettre(np.abs(T.disque(x, y, r * 0.72)) - 0.10, "#33391f", 0.9); T.mettre(T.disque(x, y, r * 0.50), "#6b7350", 1, haut=0.55, rond=0.2); T.mettre(np.maximum(T.disque(x, y, r * 0.42), np.abs(T.s - x) - 0.14), "#c9a22c", 0.95); T.mettre(T.disque(x, y, 0.3), "#8d9294", 1, haut=0.7)
        T.ombre_bord(0.35, 0.7)
    with o.place(8.0, 0, 6.0): caisse_ouverte(o, 15.2, 5.4, 9.4, (P_[0], av, P_[2]), ded, 1.3)
    with o.place(4.2, 0, 13.8, ry=20): mine_ac(o)
    with o.place(12.2, 0, 13.4, rx=66, ry=6, sol=0): mine_ac(o)


# ------------------------------------------------------------------------------------------------ mortier
@ouvrable("t5_caisse_mortier", (2, 1, 1), matiere="bois")
def t5_caisse_mortier(o):
    """Longue caisse de mortier : tube, bipied et viseur dans la paille, couvercle au mur, plaque de base et deux obus devant."""
    P_ = bois_m("MORTIER 81", "", (JAUNE_M, 0.88, 0.25), (0.05, 0.95), 61, JAUNE_M, 1.8, 1.8, y=0.46)
    def ded(T):
        paille_m(T, 15); T.c *= 0.7; y = 2.1; F = [(T.rect(1.4, y - 0.95, T.w * 0.70, y + 0.95, 0.3), "#4a5036"), (T.rect(1.0, y - 1.2, 3.0, y + 1.2, 0.3), "#33383a"), (T.rect(T.w * 0.67, y - 1.1, T.w * 0.71, y + 1.1, 0.1), "#33383a"), (T.trait(2.4, y + 3.0, T.w * 0.58, y + 3.4, 0.6), "#5d6163"), (T.trait(2.4, y + 4.2, T.w * 0.58, y + 3.4, 0.6), "#5d6163"), (T.rect(T.w * 0.56, y + 2.7, T.w * 0.62, y + 4.3, 0.2), "#33383a"), (T.rect(T.w * 0.76, 0.9, T.w * 0.87, 4.4, 0.2), "#59603f"), (T.rect(T.w * 0.89, 1.4, T.w * 0.96, 3.8, 0.2), "#26292b")]
        for d, c in F: T.c *= (1 - 0.5 * np.exp(-np.maximum(d, 0) / 0.25) * (d > 0))[..., None]; T.mettre(d, c, 1, haut=0.7, rond=0.5, brillant=0.35)
        T.mettre(np.maximum(T.rect(1.6, y - 0.9, T.w * 0.69, y + 0.9), np.abs(T.t - y + 0.4) - 0.12), "#7d8462", 0.6); T.mettre(T.disque(T.w * 0.815, 2.6, 0.7), "#4f7486", 1); T.ombre_bord(0.35, 0.8)
    with o.place(15.6, 0, 7.2): caisse_ouverte(o, 30.4, 5.2, 8.8, P_, ded, 0.9, 0.5, 3.2, 4.2)
    cv = P_[2]; o.boite((0.6, 4.6, 0.4), (30.4, 8.3, 1.2), None, "", a=(cv, {"D": 3.2}), h=(cv, {"D": 2.6}), g=(cv, {"D": 2.6}), d=(cv, {"D": 2.6}))
    with o.place(8.0, 0, 13.6, ry=8): obus(o)
    with o.place(17.0, 0, 14.0, ry=-12): obus(o)
    pl = lambda T: fonte(T, "#4a5036", 8463, 0.35)
    def pd(T): pl(T); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.mettre(np.where((q > 0.9) & (q < 2.7), np.abs(((a / (2 * math.pi)) * 6) % 1 - 0.5) * q - 0.18, 9), "#6b7350", 1, haut=0.45, rond=0.2); T.mettre(np.abs(q - 2.65) - 0.2, "#6b7350", 1, haut=0.4, rond=0.15); T.mettre(q - 0.85, "#33383a", 1, haut=0.4, rond=0.2); T.mettre(q - 0.42, "#101213", 1)
    with o.place(27.0, 0, 13.6, rx=62, ry=-8): o.cylindre((0, 0, -3.0), (0, 1, 0), [(3.0, 0.7), (3.0, 0)], 8, pl, haut=pd, D=4)


# ------------------------------------------------------------------------------------------------ casques bleus
@ouvrable("t5_caisse_casques_bleus", (1, 1, 1), matiere="bois")
def t5_caisse_casques_bleus(o):
    """Caisse de casques bleus dans la paille, deux en évidence, un retourné au sol avec sa coiffe."""
    P_ = bois_m("CASQUES", "", None, (0.12, 0.88), 63, BLEU_O, 1.7, 2.0, BOIS_N, y=0.52)
    def ded(T):
        paille_m(T, 17); T.c *= 0.7
        for x, y in ((11.6, 2.2), (2.2, 6.6), (7.6, 1.6)): T.c *= (1 - 0.4 * np.exp(-np.maximum(T.disque(x, y, 2.0), 0) / 0.3) * (T.disque(x, y, 2.0) > 0))[..., None]; T.mettre(T.disque(x, y, 2.0), BLEU_C, 1, haut=1.0, rond=1.2); T.mettre(np.abs(T.disque(x, y, 1.72)) - 0.12, "#23272b", 0.8)
        T.ombre_bord(0.35, 0.7)
    def cv(T): bois(T, *BOIS_N, g=8471, sens="s", planches=2.2, contraste=0.45, use=0.5); T.c *= 0.85; [T.mettre(np.abs(T.s - T.w * q) - 0.6, BOIS_N[1], 0.9, haut=0.3, rond=0.1) for q in (0.12, 0.88)]; T.mettre(T.rect(T.w * 0.26, 1.4, T.w * 0.56, 5.4, 0.05), "#ddd8c6", 1); T.mettre(T.rect(T.w * 0.26, 1.4, T.w * 0.56, 2.2), BLEU_O, 1); lignes(T, T.w * 0.28, 2.6, T.w * 0.54, 5.1, 0.55, ENCRE, 0.85, 6, 0.17, 0)
    with o.place(8.0, 0, 6.0): coffre(o, 14.8, 5.2, 8.2, P_[0], ded, 1.2, 0.7, 95, P_[1], cv, P_[2], 0.5, 4, 5)
    with o.si_ferme(), o.place(4.4, 4.2, 5.2, ry=10, rz=5): casque_lourd(o, BLEU_C)
    with o.si_ferme(), o.place(9.8, 4.1, 6.8, ry=-14, rz=-6): casque_lourd(o, BLEU_C)
    co = lambda T: (peinture(T, BLEU_C, 8472, 0.45, 0.22), T.mettre(T.t - 0.24, "#23261b", 0.8))
    def dd(T): T.fond("#2b2e2c"); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(q - 2.0, "#1b1d1c", 1, haut=-0.3); T.mettre(np.minimum(np.abs(T.s - T.w / 2), np.abs(T.t - T.h_ / 2)) - 0.26 + 9 * (q > 2.1), "#8a8462", 1, haut=0.2); T.mettre(np.abs(q - 1.95) - 0.26, "#6b4a30", 1, haut=0.25, rond=0.12); T.mettre(q - 0.55, "#8a8462", 1, haut=0.3); T.mettre(np.abs(q - 2.4) - 0.16, BLEU_C, 1)
    with o.place(11.8, 0.1, 13.0, rz=9, rx=5): o.cylindre((0, 0, 0), (0, 1, 0), [(2.5, 2.6), (2.15, 0.9), (1.2, 0)], 8, co, haut=dd, D=4.4)
