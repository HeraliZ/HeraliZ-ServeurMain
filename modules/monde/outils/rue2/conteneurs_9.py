"""Conteneurs de butin refaits, T3 : pompiers, chasseurs, commissariat, bord de route (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_8" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_8", _Path(__file__).resolve().parent / "conteneurs_8.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_8"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_8"]).items() if not k.startswith("_")})


def cone_route(o, r=1.9, h=5.6, couche=False):
    """Cône de chantier, bandes blanches, socle noir."""
    c = lambda T: (plastique(T, "#b8521f", 6801, 0.3, 0.5), T.mettre(np.abs(T.t - T.h_ * 0.32) - T.h_ * 0.09, "#dcd8cb", 1), T.mettre(np.abs(T.t - T.h_ * 0.66) - T.h_ * 0.08, "#dcd8cb", 1), T.crasse(0.25, 6802, 0.6, 0.6))
    no = avec(caoutchouc, "#1f2123", 6803)
    with o.piece("cone%d" % couche): o.cylindre((0, 0.5, 0), (0, 1, 0), [(0.35, h), (r, 0)], 7, c, haut=c, D=4.4, plein=False); o.boite((-r - 0.7, 0, -r - 0.7), (r + 0.7, 0.55, r + 0.7), no, "agdhr", D=3.6, b=(no, {"D": 2}) if couche else None)


# ------------------------------------------------------------------------------------------------ tenue de feu
@meuble("t3_tenue_feu", (1, 2, 1), matiere="metal")
def t3_tenue_feu(o):
    """Tenue de feu pendue à sa patère, casque sur la tablette, banc de bois et bottes enfilées dans le pantalon."""
    p = fil_bois("#8f6f45", "#5f482b", 6811, 0.6); no = avec(caoutchouc, "#1f2022", 6812)
    o.boite((1.4, 18.6, 0.2), (14.8, 20.2, 0.9), p, "agdh", D=3.6); o.boite((1.2, 20.2, 0.2), (15.0, 20.8, 5.0), p, "agdh", D=3.6, b=(assombri(p, 0.6), {"D": 1.6}))
    for x in (3.4, 8.1, 12.8): o.boite((x - 0.2, 19.0, 0.9), (x + 0.2, 19.5, 2.3), avec(acier, "#8d9294", 6813, "s", 0.4), "agdh", D=4, cle="patere")
    with o.place(8.1, 19.3, 2.3, ry=4): SE.veste_feu(o)
    with o.place(11.8, 20.8, 3.6, ry=-22, sol=20.8): SE.casque_feu(o, "#8a2f26", 1)
    o.boite((1.4, 4.6, 1.6), (14.6, 5.5, 6.6), p, "agdr", D=3.6, h=(lambda T: (p(T), poussiere(T, 0.2, 6814), T.mettre(np.abs(T.t - T.h_ / 2) - 0.08, "#24160b", 0.8)), {"D": 3.6}), b=(assombri(p, 0.5), {"D": 1.2}))
    for x in (2.2, 12.8): o.boite((x, 0, 2.2), (x + 1.0, 4.6, 6.0), avec(peinture, "#4a5054", 6815, 0.5), "agd", D=3, cle="piedb")
    pa = avec(tissu, "#27313d", 6816, 0.05, 0.16, 0.12)
    def jambe(T): pa(T); T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.55, "#bfa136", 1); T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.2, "#ccd1d1", 1)
    for x, a in ((3.9, 7), (6.2, -6)):
        with o.place(x, 0, 5.2, ry=a): o.coussin((-0.95, 0, -1.2), (0.95, 2.4, 2.6), no, 0.6, "agd", D=4.2, cle="bottef"); o.cylindre((0, 2.0, -0.1), (0, 1, 0), [(1.35, 1.9), (1.05, 0)], 7, jambe, haut=avec(uni("#12161b")), D=4.2, plein=False)
    with o.place(10.6, 5.5, 4.8, ry=30): [o.coussin((x, 0, -1.3), (x + 1.3, 0.9, 1.3), avec(cuir, "#a5844a", 71), 0.35, "agd", D=4.4, cle="gantf") for x in (-1.5, 0.1)]


# ------------------------------------------------------------------------------------------------ râtelier de chasse
@meuble("t3_ratelier_chasse", (1, 2, 1), matiere="bois")
def t3_ratelier_chasse(o):
    """Râtelier de chêne : deux fusils, une place vide, cartouchière pendue, boîtes de cartouches au pied."""
    p = fil_bois("#7a4e2c", "#462a15", 6821, 0.6); x0, x1 = 1.6, 13.6
    for x in (x0, x1 - 1.0): o.boite((x, 0, 0.4), (x + 1.0, 21.0, 1.8), p, "agdh", D=3.2, cle="montant")
    o.boite((x0 - 0.3, 19.6, 0.3), (x1 + 0.3, 21.2, 2.2), p, "agdhr", D=3.6); o.boite((x0 - 0.3, 0, 0.3), (x1 + 0.3, 1.4, 5.8), p, "agdr", D=3.6, h=(lambda T: (p(T), [T.mettre(T.rect(1.6 + 3.5 * i, 0.8, 3.4 + 3.5 * i, 3.4, 0.4), "#1f1109", 1, haut=-0.2) for i in range(3)]), {"D": 4}))
    def fond_(T): p(T); [T.mettre(np.abs(T.s - T.w * q) - 0.06, "#24130a", 0.8) for q in (0.25, 0.5, 0.75)]; T.ombre_bord(0.2, 0.6)
    o.boite((x0 + 1.0, 1.4, 0.5), (x1 - 1.0, 7.0, 0.8), None, "", a=(fond_, {"D": 3.4}), h=(p, {"D": 3})); o.boite((x0 + 1.0, 14.2, 0.5), (x1 - 1.0, 15.6, 3.0), p, "ah", D=3.8, h=(lambda T: (p(T), [T.mettre(T.rect(1.4 + 3.5 * i, 1.0, 2.3 + 3.5 * i, 9, 0.4), "#1f1109", 1) for i in range(3)]), {"D": 4}))
    for x, a in ((4.2, 0.6), (11.0, -0.8)):
        with o.place(x, 1.4, 1.7, rz=a, rx=-1): fusil_chasse(o, 16.8)
    def cartouchiere(T):
        vide(T); L = ligne_souple(T, [(0.8, 0.2), (0.6, T.h_ * 0.6), (T.w / 2, T.h_ - 0.7), (T.w - 0.6, T.h_ * 0.6), (T.w - 0.8, 0.2)]); decoupe(T, avec(cuir, "#5a3520", 72), L - 0.42)
        for k in range(9): a = math.pi * (0.08 + 0.105 * k); x, y = T.w / 2 - (T.w / 2 - 0.7) * math.cos(a), T.h_ * 0.52 + (T.h_ * 0.42) * math.sin(a); decoupe(T, uni("#9a3226"), T.trait(x, y - 0.55, x, y + 0.45, 0.42)); decoupe(T, uni("#b99a4e"), T.trait(x, y - 0.75, x, y - 0.5, 0.42))
    ajouree(o.plan([(5.8, 14.6, 3.12), (9.4, 14.6, 3.12), (9.4, 7.0, 3.12), (5.8, 7.0, 3.12)], cartouchiere, D=5.4, double=True, ao=0.2))
    with o.place(7.6, 1.4, 3.8, ry=9): MI.boite_cart(o, 2, "agdh")
    with o.place(7.4, 2.75, 3.8, ry=-12): MI.boite_cart(o, 0, "agdh")


# ------------------------------------------------------------------------------------------------ sac de saisie
def sac_long(o, w, h, p, corps, bouts, dess, nom):
    """Sac de voyage couché : flancs arrondis, bouts à pans ; centre au sol."""
    prof = [(-p * 0.36, 0.05), (-p * 0.5, h * 0.24), (-p * 0.5, h * 0.66), (-p * 0.26, h), (p * 0.26, h), (p * 0.5, h * 0.66), (p * 0.5, h * 0.24), (p * 0.36, 0.05)]; x = w / 2
    with o.piece("saclong" + nom):
        for i, ((za, ya), (zb, yb)) in enumerate(zip(prof[:-1], prof[1:])):
            if i in (0,): continue
            if ya == yb: o.plan([(-x, ya, za), (x, ya, za), (x, yb, zb), (-x, yb, zb)], dess, D=5)
            elif i < 3: o.plan([(x, yb, zb), (-x, yb, zb), (-x, ya, za), (x, ya, za)], corps, D=2 if i == 1 else 4)
            else: o.plan([(-x, ya, za), (x, ya, za), (x, yb, zb), (-x, yb, zb)], corps, D=4.8)
        o.bouchon([(x, y, z) for z, y in prof[::-1]], bouts, "boutd", D=4.4); o.bouchon([(-x, y, z) for z, y in prof], bouts, "boutg", D=4.4)


def anses_sac(o, w, y, zs, p, haut=2.4):
    def anse(T): vide(T); decoupe(T, p, ligne_souple(T, [(0.4, T.h_), (0.7, T.h_ * 0.4), (T.w / 2, 0.4), (T.w - 0.7, T.h_ * 0.4), (T.w - 0.4, T.h_)]) - 0.32)
    for a, z in zs:
        with o.place(0, y, z, rx=a): ajouree(o.plan([(-w / 2, haut, 0), (w / 2, haut, 0), (w / 2, 0, 0), (-w / 2, 0, 0)], anse, "anse", 5, double=True, ao=0.2))


@meuble("t3_sac_saisie", (1, 1, 1), matiere="tissu")
def t3_sac_saisie(o):
    """Sac noir saisi, ouvert sur des liasses, étiquette rouge ; posé sur une caisse grise scellée."""
    g = lambda T: (plastique(T, "#757c7f", 6831, 0.3, 0.5), T.mettre(np.abs(T.t - 0.7) - 0.09, "#33383a", 0.9, haut=-0.12), T.crasse(0.2, 6832)); no = avec(tissu, "#1f2225", 6833, 0.04, 0.12, 0.3)
    def av(T): g(T); T.mettre(np.abs(T.t - T.h_ * 0.60) - 0.85, SE.SANG, 0.95); T.texte("SAISIE", T.w * 0.42, T.h_ * 0.60, 1.25, BLANC_P, force=0.95); T.mettre(T.rect(T.w - 3.4, 1.2, T.w - 0.8, T.h_ - 0.5, 0.05), "#ded8c4", 1); lignes(T, T.w - 3.1, 1.5, T.w - 1.1, T.h_ - 0.7, 0.45, "#3a3d42", 0.85, 5, 0.15, 0)
    f = (g, {"D": 4}); o.boite((2.2, 0, 3.4), (13.8, 4.0, 11.6), None, "", a=(av, {"D": 5}), g=f, d=f, r=(g, {"D": 1.4}), h=(lambda T: (g(T), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.2)) - 0.1, None, haut=0.2), poussiere(T, 0.2, 6834)), {"D": 3.4}))
    def corps(T): no(T); T.mettre(np.minimum(T.s, T.w - T.s) - 1.0, "#141618", 1); [T.mettre(np.abs(T.s - T.w * q) - 0.42, "#101214", 1, haut=0.12) for q in (0.3, 0.7)]
    def dess(T):
        corps(T); d = np.hypot((T.s - T.w * 0.5) / (T.w * 0.34), (T.t - T.h_ / 2) / (T.h_ * 0.40)) - 1; T.mettre(d, "#0d0e0f", 1, haut=-0.2); T.mettre(np.abs(d) - 0.05, "#8d8a80", 0.8)
        for i in range(4): x = T.w * (0.27 + 0.155 * i); q = np.maximum(T.rect(x - 0.62, 0.3, x + 0.62, T.h_ - 0.3, 0.05), d * 2 + 0.2); T.mettre(q, "#93a07d", 1, haut=0.25, rond=0.12); T.mettre(np.maximum(q, np.abs(T.t - T.h_ / 2) - 0.25), "#d9cfa8", 0.95)
    with o.place(8.0, 4.0, 7.2, ry=5): sac_long(o, 9.6, 4.0, 5.4, corps, lambda T: (no(T), T.mettre(np.abs(T.rect(0.9, 0.8, T.w - 0.9, T.h_ - 0.8, 0.3)) - 0.08, "#0f1113", 0.9)), dess, "saisie"); anses_sac(o, 4.4, 3.5, ((62, 1.9), (-58, -1.9)), avec(uni("#101214")), 1.7)
    def eti(T): T.fond("#a5382b"); T.mettre(T.rect(0.2, 0.8, T.w - 0.2, T.h_ - 0.2), "#e0dccb", 1); lignes(T, 0.35, 1.0, T.w - 0.35, T.h_ - 0.4, 0.4, "#3a3d42", 0.85, 4, 0.14, 0)
    with o.place(5.4, 6.6, 10.25, rz=-10, rx=-4): o.plan([(-0.8, 0, 0), (0.8, 0, 0), (0.8, -2.4, 0), (-0.8, -2.4, 0)], eti, D=6, double=True)
    with o.place(11.4, 0, 12.9, ry=24): SE.liasses(o, 1)


# ------------------------------------------------------------------------------------------------ sac de patrouille
@meuble("t3_sac_police", (1, 1, 1), matiere="tissu")
def t3_sac_police(o):
    """Sac de patrouille bleu nuit à bandeau POLICE, poches, gants et bloc de procès-verbaux."""
    b = avec(tissu, "#22324a", 6841, 0.035, 0.10, 0.3); no = avec(tissu, "#17191c", 6842, 0.03, 0.05, 0.2)
    def corps(T):
        b(T); T.crasse(0.15, 6843); T.mettre(np.minimum(T.s, T.w - T.s) - 0.8, "#17191c", 1)
        if T.n[2] > 0.9: T.mettre(np.abs(T.t - T.h_ / 2) - 1.0, "#17243a", 1); T.texte("POLICE", T.w / 2, T.h_ / 2, 1.35, BLANC_P, force=0.95); T.mettre(np.abs(np.abs(T.t - T.h_ / 2) - 1.05) - 0.07, "#c9ccbd", 0.9)
        else: [T.mettre(np.abs(T.s - T.w * q) - 0.42, "#17191c", 1, haut=0.12) for q in (0.26, 0.74)]
    def dess(T): b(T); glissiere(T, 0.9, T.w - 0.9, T.h_ / 2); [T.mettre(np.abs(T.s - T.w * q) - 0.42, "#17191c", 1, haut=0.12) for q in (0.26, 0.74)]
    with o.place(8.0, 0, 3.4, ry=2): sac_long(o, 11.0, 5.4, 6.0, corps, lambda T: (b(T), T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.3)) - 0.09, "#101317", 0.9), glissiere(T, 1.1, T.w - 1.1, 1.6)), dess, "patrouille"); anses_sac(o, 4.8, 4.9, ((38, 2.0), (-24, -1.8)), no, 2.2)
    with o.place(5.0, 0, 7.4, ry=20): o.boite((-1.3, 0, -0.9), (1.3, 0.45, 0.9), avec(papier, "#d6cfb4", 6845), "agd", D=5, h=(lambda T: (papier(T, "#d6cfb4", 6845), T.mettre(T.t - 0.35, BLEU_P, 1), lignes(T, 0.2, 0.6, T.w - 0.2, T.h_ - 0.15, 0.36, "#4a4e58", 0.85, 2, 0.13, 0)), {"D": 6}))
    with o.place(10.8, 0, 7.2, ry=-28): [o.coussin((x, 0, -1.1), (x + 1.1, 0.6, 1.1), avec(caoutchouc, "#232322", 73), 0.25, "agd", D=4.4, cle="gantp") for x in (-1.2, 0.1)]


# ------------------------------------------------------------------------------------------------ malle de pompier
@ouvrable("t3_malle_pompier", (1, 1, 1), matiere="metal")
def t3_malle_pompier(o):
    """Malle rouge des pompiers ouverte : tuyau roulé, casque, raccords et hachette."""
    r = lambda T: (peinture(T, "#8f2820", 6851, 0.4, 0.2), T.ombre_bord(0.12, 0.35))
    def coins(T): [T.mettre(np.maximum(np.abs(T.s - x) - 0.9, np.abs(T.t - y) - 0.9), "#9da2a4", 1, haut=0.2, rond=0.12) for x in (0, T.w) for y in (0, T.h_)]
    def cote(T): r(T); coins(T); T.mettre(T.rect(T.w / 2 - 1.4, 1.6, T.w / 2 + 1.4, 2.3, 0.3), "#1d1f21", 1, haut=0.3, rond=0.12) if T.w < 9 else None
    def dv(T): r(T); coins(T); T.texte("POMPIERS", T.w / 2, T.h_ * 0.56, 1.75, "#e0d9b4", force=0.95, etire=0.95); [T.mettre(T.rect(x - 0.55, 0.05, x + 0.55, 1.4, 0.1), "#a5aaac", 1, haut=0.3, rond=0.1) for x in (3.4, T.w - 3.4)]
    def ded(T):
        T.fond("#241210"); q = T.disque(3.6, 3.2, 0); a = np.arctan2(T.t - 3.2, T.s - 3.6); T.mettre(q - 2.7, "#b9b09a", 1, haut=0.35, rond=0.2); T.mettre(np.maximum(np.abs(((q / 0.5 + a / (2 * math.pi))) % 1 - 0.5) - 0.17, q - 2.7), "#5d5646", 0.8); T.mettre(q - 0.6, "#17100e", 1); T.mettre(T.rect(5.6, 2.6, 7.6, 4.0, 0.2), "#a9a27f", 1, haut=0.4, rond=0.2)
        T.mettre(T.trait(8.2, 5.6, 13.6, 4.8, 0.5), "#a5834f", 1, haut=0.3, rond=0.2); T.mettre(T.poly([(12.4, 3.6), (14.2, 3.4), (14.3, 6.0), (12.8, 5.7)]), "#9f2a20", 1, haut=0.35, rond=0.15); [(T.mettre(T.disque(9.4 + 1.9 * i, 1.5, 0.85), "#b09a4e", 1, haut=0.35, rond=0.15), T.mettre(T.disque(9.4 + 1.9 * i, 1.5, 0.45), "#1c140c", 1)) for i in range(2)]; T.ombre_bord(0.35, 0.8)
    def cv(T): r(T); T.c *= 0.7; T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)) - 0.12, "#3f1410", 0.8); T.mettre(T.rect(1.4, 1.2, 5.6, 5.6, 0.05), "#ddd6c0", 1); T.mettre(T.rect(1.4, 1.2, 5.6, 2.0), "#8f2820", 1); lignes(T, 1.8, 2.4, 5.2, 5.3, 0.6, "#3a3d42", 0.8, 6, 0.18, 0); T.mettre(np.abs(T.t - 3.6) - 0.3 + 9 * (T.s < 7.0), "#1d1f21", 1, haut=0.15); T.mettre(T.trait(8.0, 3.0, 12.4, 4.2, 0.55), "#b9bcbe", 1, haut=0.35, rond=0.2)
    with o.place(8.0, 0, 5.5, ry=0): coffre(o, 15.0, 6.4, 7.4, cote, ded, 1.3, 1.0, 96, dv, cv, cote, 0.45, 3.8, 5)
    with o.si_ferme(), o.place(11.2, 5.3, 5.4, ry=-20): SE.casque_feu(o, "#c9a22c", 2)


# ------------------------------------------------------------------------------------------------ motopompe
@meuble("t3_motopompe", (1, 1, 1), matiere="metal")
def t3_motopompe(o):
    """Motopompe portable dans son arceau rouge : moteur à ailettes, corps de pompe, raccords et tuyau d'aspiration."""
    ro = avec(peinture, "#9a2c22", 6861, 0.4, 0.2); al = avec(acier, "#8d9396", 6862, "s", 0.45); no = avec(plastique, "#232527", 6863, 0.25, 0.4); x0, x1, z0, z1, H = 1.6, 14.0, 2.6, 10.2, 8.6
    for z in (z0, z1): tube(o, (x0, 0.35, z), (x1, 0.35, z), 0.36, ro, 4, 3.2, cle="bas"); tube(o, (x0, H, z), (x1, H, z), 0.36, ro, 4, 3.2, cle="haut"); [tube(o, (x, 0.35, z), (x, H, z), 0.36, ro, 4, 3.2, cle="montant") for x in (x0, x1)]
    for x in (x0, x1): tube(o, (x, H, z0), (x, H, z1), 0.36, ro, 4, 3.2, cle="trav")
    o.boite((2.4, 0.7, 3.4), (13.2, 1.3, 9.4), avec(fonte, "#3a3f43", 6864, 0.4), "agdh", D=3)
    def ail(T): al(T); k = np.abs((T.t / 0.55) % 1 - 0.5); T.c *= (0.55 + 0.9 * k)[..., None]; T.h += 0.2 * k
    o.boite((2.9, 1.3, 3.9), (7.7, 5.6, 8.9), None, "", a=(ail, {"D": 4.6}), g=(ail, {"D": 4.4}), d=(ail, {"D": 4.4}), r=(no, {"D": 1.4})); o.boite((2.7, 5.6, 3.7), (7.9, 7.6, 9.1), ro, "agdr", D=4, h=(lambda T: (ro(T), T.mettre(T.disque(T.w * 0.3, T.h_ * 0.4, 0.75), "#1d1f21", 1, haut=0.3, rond=0.15)), {"D": 4}))
    def lan(T): no(T); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.mettre(np.maximum(np.maximum(0.5 - q, q - 1.35), np.abs(np.sin(a * 5)) - 0.45), "#0c0d0e", 1, haut=-0.1); T.mettre(q - 0.42, "#c9a22c", 1, haut=0.12)
    o.cylindre((5.3, 3.4, 8.9), (0, 0, 1), [(1.7, 0.9), (1.8, 0)], 8, no, haut=lan, D=4.4, plein=False, avant=(0, -1, 0))
    def vol(T): al(T); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.abs(q - 1.9) - 0.14, "#5d6163", 0.9, haut=-0.1); [T.mettre(T.disque(T.w / 2 + 2.1 * math.cos(k * 1.047), T.h_ / 2 + 2.1 * math.sin(k * 1.047), 0.2), "#4a4d50", 1, haut=0.2) for k in range(6)]; T.mettre(q - 1.05, "#1a1c1e", 1, haut=-0.2); T.mettre(np.abs(q - 1.15) - 0.16, "#b0914a", 1, haut=0.25)
    o.cylindre((10.5, 3.9, 4.6), (0, 0, 1), [(1.8, 4.4), (2.5, 3.4), (2.5, 0)], 9, al, haut=vol, D=4.2, plein=False, avant=(0, -1, 0)); o.cylindre((10.5, 6.2, 6.4), (0, 1, 0), [(1.05, 1.7), (1.05, 0.9), (0.8, 0)], 7, avec(acier, "#b0914a", 6866, "s", 0.5), haut=lambda T: (al(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.7), "#17191b", 1)), D=4.2, plein=False)
    def mano(T): cadran(T, T.w / 2, T.h_ / 2, T.w * 0.46, 0.6); T.a = np.minimum(T.a, T.m(T.disque(T.w / 2, T.h_ / 2, T.w * 0.49), 0.1))
    ajouree(o.plan([(8.0, 7.6, 9.2), (9.6, 7.6, 9.2), (9.6, 6.0, 9.2), (8.0, 6.0, 9.2)], mano, D=6, ao=0.2))
    ann = lambda T: (caoutchouc(T, "#26282a", 6867), T.mettre(np.abs((T.t / 0.8) % 1 - 0.5) - 0.18, "#121416", 0.7, haut=0.2)); P_ = [(12.6, 3.0, 9.2), (14.6, 1.6, 11.0), (14.2, 0.85, 13.4), (11.0, 0.85, 14.8), (6.4, 0.85, 14.6)]; tuyau(o, P_, 0.85, ann, 5, 3.6); o.cylindre((6.4, 0.95, 14.6), (-1, 0, 0), [(1.05, 1.0), (1.05, 0)], 7, avec(acier, "#b0914a", 6866, "s", 0.5), haut=lambda T: (T.fond("#141618"), T.mettre(0.8 - T.disque(T.w / 2, T.h_ / 2, 0), "#b0914a", 1)), D=4.2, plein=False)
    def jr(T): ro(T); T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.3)) - 0.09, "#5b1812", 0.7, haut=-0.12); [T.mettre(T.trait(0.7, 0.7 + (T.h_ - 1.4) * k, T.w - 0.7, T.h_ - 0.7 - (T.h_ - 1.4) * k) - 0.14, None, haut=0.25, rond=0.12) for k in (0, 1)] if T.w > 2 else None
    with o.place(3.0, 0, 13.2, ry=16): o.boite((-1.7, 0, -0.75), (1.7, 3.9, 0.75), jr, "agdhr", D=4.4); o.boite((-1.2, 3.9, -0.2), (0.5, 4.5, 0.2), ro, "agdh", D=4)


# ------------------------------------------------------------------------------------------------ housse de fusil
@meuble("t3_housse_fusil", (1, 1, 1), matiere="tissu")
def t3_housse_fusil(o):
    """Housse de fusil camouflée couchée en travers, crosse rembourrée, fermeture entrouverte, bandoulière."""
    ca = lambda T: (MI.camo(T, 21), T.ombre_bord(0.10, 0.3)); no = avec(tissu, "#23261f", 6871, 0.03, 0.05, 0.2)
    L = 19.4; S_ = [(-L / 2, 1.3, 2.4), (-L / 2 + 1.0, 2.0, 3.1), (-1.6, 1.9, 2.8), (1.6, 1.45, 2.0), (L / 2 - 1.0, 1.05, 1.5), (L / 2, 0.8, 1.0)]                                        # (x, demi-largeur, hauteur)
    with o.place(8.4, 0, 7.7, ry=-44):
        for i, ((xa, wa, ha), (xb, wb, hb)) in enumerate(zip(S_[:-1], S_[1:])):
            def dess(T, i=i):
                ca(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.14, "#1b1d18", 1); T.mettre(np.abs(T.t - T.h_ / 2) - 0.04, "#a48c4e", 0.9)
                if i == 1: T.mettre(np.hypot((T.s - T.w * 0.5) / 2.2, (T.t - T.h_ / 2) / 0.55) - 1, "#121310", 1, haut=-0.2); T.mettre(np.maximum(np.hypot((T.s - T.w * 0.5) / 2.2, (T.t - T.h_ / 2) / 0.55) - 1, np.abs(T.t - T.h_ / 2) - 0.32), "#5f3a20", 1, haut=0.15)
            q = [(xa, ha, -wa * 0.7), (xb, hb, -wb * 0.7), (xb, hb, wb * 0.7), (xa, ha, wa * 0.7)]; f = o.plan(q, dess, ("dessus", i), 4.6); f.exact = np.array(q, float)
            for s in (1, -1):
                q = [(xa, ha, wa * 0.7), (xb, hb, wb * 0.7), (xb, 0.05, wb), (xa, 0.05, wa)] if s > 0 else [(xb, hb, -wb * 0.7), (xa, ha, -wa * 0.7), (xa, 0.05, -wa), (xb, 0.05, -wb)]
                f = o.plan(q, ca, ("flanc", i, s), 4.4); f.exact = np.array(q, float)
        for x, w, h, s in ((-L / 2, 1.3, 2.4, -1), (L / 2, 0.8, 1.0, 1)): q = [(x, h, s * w * 0.7), (x, h, -s * w * 0.7), (x, 0.05, -s * w), (x, 0.05, s * w)]; f = o.plan(q, avec(cuir, "#4a2f1c", 74), ("bout", s), 4.4); f.exact = np.array(q, float)
        def poche(T): ca(T); T.mettre(T.t - 0.7, "#4a2f1c", 1, haut=0.15); T.mettre(T.disque(T.w / 2, 0.75, 0.24), "#b99a4e", 1, haut=0.3); T.mettre(np.abs(T.rect(0.15, 0.15, T.w - 0.15, T.h_ - 0.15, 0.2)) - 0.06, "#1b1d18", 0.8)
        o.boite((-6.6, 0.3, 1.6), (-2.6, 2.1, 2.5), poche, "aghd", D=4.8)
        def poi(T): vide(T); decoupe(T, no, ligne_souple(T, [(0.4, T.h_), (0.7, 0.4), (T.w - 0.7, 0.4), (T.w - 0.4, T.h_)]) - 0.3)
        with o.place(0.4, 2.0, 0.2, rx=30): ajouree(o.plan([(-1.7, 1.6, 0), (1.7, 1.6, 0), (1.7, 0, 0), (-1.7, 0, 0)], poi, D=5, double=True, ao=0.2))
        def ban(T): vide(T); decoupe(T, no, ligne_souple(T, [(0.5, 0.4), (2.4, 2.6), (7.0, 3.0), (11.4, 2.2), (13.4, 0.4)]) - 0.34)
        ajouree(o.plan([(-7.0, 0.12, 1.4), (6.8, 0.12, 1.4), (6.8, 0.12, 5.0), (-7.0, 0.12, 5.0)], ban, D=4.6, ao=0.2))


# ------------------------------------------------------------------------------------------------ gilet sur caisse
@meuble("t3_gilet_caisse", (1, 1, 1), matiere="metal")
def t3_gilet_caisse(o):
    """Caisse de police fermée, gilet pare-balles jeté dessus, ses pans devant."""
    c = lambda T: (noir_p(T, 6881), T.mettre(np.abs(T.t - 1.1) - 0.09, "#0d0f10", 0.9, haut=-0.12))
    def av(T): c(T); T.mettre(np.abs(T.t - T.h_ * 0.76) - 0.62, BLEU_P, 1); T.texte("POLICE", T.w * 0.5, T.h_ * 0.765, 0.98, BLANC_P, force=0.95, etire=0.95)
    x0, x1, z0, z1, h = 3.2, 12.8, 0.7, 7.4, 5.0; f = (c, {"D": 4}); o.boite((x0, 0, z0), (x1, h, z1), None, "", a=(av, {"D": 5.4}), g=f, d=f, r=(c, {"D": 1.4}), h=(lambda T: (c(T), poussiere(T, 0.2, 6883)), {"D": 3}))
    gi = avec(tissu, "#2a3a52", 6884, 0.045, 0.08, 0.25)
    def dos(T): gi(T); T.ombre_bord(0.14, 0.35); T.mettre(T.rect(1.0, T.h_ * 0.30, T.w - 1.0, T.h_ * 0.30 + 2.0), "#17243a", 1, haut=0.1); T.texte("POLICE", T.w / 2, T.h_ * 0.30 + 1.0, 1.15, BLANC_P, force=0.95, etire=0.92); T.mettre(np.abs(T.t - T.h_ * 0.86) - 0.22, "#c9ccbd", 0.9)
    def pan_(T): gi(T); T.ombre_bord(0.12, 0.3); [T.mettre(np.abs(T.rect(x, 0.5, x + 2.2, T.h_ - 0.5, 0.2)) - 0.08, "#121a28", 0.9) for x in (0.5, T.w - 2.7)]; T.mettre(T.rect(0.5, 0.5, 2.7, 1.1, 0.1), "#1c2940", 1, haut=0.15)
    with o.place(8.0, h, 4.0, ry=-7): o.coussin((-3.8, 0, -3.0), (3.8, 1.5, 3.2), gi, 0.6, "agdr", D=4.4, h=dos)
    o.plan([(4.4, h + 0.9, 7.2), (11.0, h + 0.7, 7.45), (10.8, 1.6, 7.75), (4.6, 1.9, 7.75)], pan_, D=5)


# ------------------------------------------------------------------------------------------------ malle de balisage
@ouvrable("t3_malle_balisage", (1, 1, 1), matiere="metal")
def t3_malle_balisage(o):
    """Malle orange de balisage ouverte : cônes, lampe à éclats, gilets fluorescents ; deux cônes tombés devant."""
    c = lambda T: (plastique(T, "#b5541f", 6891, 0.3, 0.6), T.crasse(0.22, 6892, 0.6, 0.7), T.ombre_bord(0.1, 0.35))
    def dv(T): c(T); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.85, "#d9d6ca", 1); T.mettre(np.maximum(np.abs(T.t - T.h_ * 0.55) - 0.85, np.abs(((T.s + T.t) / 2.2) % 1 - 0.5) - 0.25), "#9f2a20", 1); [T.mettre(T.rect(x - 0.5, 0.05, x + 0.5, 1.2, 0.1), "#3a3f42", 1, haut=0.3, rond=0.1) for x in (2.4, T.w - 2.4)]
    def ded(T):
        T.fond("#2b1609"); T.mettre(T.rect(0.5, 0.5, 5.4, 3.6, 0.4), "#c9b52a", 1, haut=0.35, rond=0.3); T.mettre(np.maximum(T.rect(0.5, 0.5, 5.4, 3.6, 0.4), np.abs(T.t - 2.0) - 0.4), "#ccd1d1", 1); T.mettre(T.disque(8.0, 4.6, 1.3), "#c9992c", 1, haut=0.4, rond=0.4); T.mettre(np.abs(T.disque(8.0, 4.6, 0.8)) - 0.12, "#8a5a1c", 0.9)
        L = ligne_souple(T, [(0.8, 5.4), (3.2, 4.6), (5.6, 5.6), (9.6, 2.4), (11.4, 3.4)]); T.mettre(L - 0.35, "#dcd8cb", 1, haut=0.3); T.mettre(np.maximum(L - 0.35, np.abs(((T.s + T.t) * 0.7) % 1 - 0.5) - 0.25), "#9f2a20", 1); T.ombre_bord(0.35, 0.8)
    def cv(T): c(T); T.c *= 0.78; T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.3)) - 0.12, "#5b2a14", 0.8); x, y = T.w / 2, T.h_ / 2; tri = T.poly([(x, y - 2.2), (x + 2.4, y + 1.9), (x - 2.4, y + 1.9)]); T.mettre(tri, "#c9a22c", 1); T.mettre(np.abs(tri + 0.32) - 0.12, "#1d1f21", 1); T.mettre(T.rect(x - 0.2, y - 0.9, x + 0.2, y + 0.55), "#1d1f21", 1); T.mettre(T.disque(x, y + 1.05, 0.24), "#1d1f21", 1)
    with o.place(8.0, 0, 7.6): coffre(o, 12.6, 5.4, 6.6, c, ded, 1.3, 0.9, 98, dv, cv, c, 0.45, 3.8, 5)
    with o.si_ferme(), o.place(11.2, 3.6, 7.0, rx=-8, rz=-5): cone_route(o, 1.5, 5.6)
    for x, z, a in ((6.4, 13.6, 164), (9.2, 14.6, -18)):
        with o.place(x, 0, z, ry=a, rz=-73, sol=0): cone_route(o, 1.7, 5.0, True)


# ------------------------------------------------------------------------------------------------ herse
@meuble("t3_herse_cloutee", (1, 1, 1), matiere="metal")
def t3_herse_cloutee(o):
    """Herse cloutée à demi dépliée : ciseaux d'acier hérissés de pointes, corde de traction, étui noir."""
    ac = lambda T: (fonte(T, "#4a4f52", 6901, 0.35), T.mettre(np.abs(T.t - T.h_ / 2) - 0.08, "#8d9294", 0.4))
    def treillis_(T):
        vide(T); n = 4; w = T.w / n
        for i in range(n): decoupe(T, ac, np.minimum(T.trait(i * w + 0.3, 0.4, (i + 1) * w + 0.1, T.h_ - 0.4, 0.52), T.trait(i * w + 0.3, T.h_ - 0.4, (i + 1) * w + 0.1, 0.4, 0.52)))
        for i in range(n + 1): [T.mettre(T.disque(min(max(i * w + 0.2, 0.4), T.w - 0.4), y, 0.24), "#b9bcbe", 1, haut=0.2) for y in (0.4, T.h_ - 0.4)]
    with o.place(9.4, 0, 6.9, ry=-10):
        ajouree(o.plan([(-6.0, 0.55, -2.4), (6.0, 0.55, -2.4), (6.0, 0.55, 2.4), (-6.0, 0.55, 2.4)], treillis_, D=5, ao=0.25))
        def pointes_(T): vide(T); [decoupe(T, avec(acier, "#b3b7b9", 6903, "t", 0.5), T.poly([(x, 0.05), (x + 0.26, T.h_), (x - 0.26, T.h_)])) for x in np.arange(0.8, T.w - 0.3, 1.5)]
        for z in (-2.0, 0.0, 2.0): ajouree(o.plan([(-6.0, 2.3, z), (6.0, 2.3, z), (6.0, 0.55, z), (-6.0, 0.55, z)], pointes_, "pointes", 5.4, double=True, ao=0.1))
        o.boite((-6.3, 0, -2.7), (-5.7, 0.9, 2.7), ac, "agdh", D=3.6, cle="bout"); o.boite((5.7, 0, -2.7), (6.3, 0.9, 2.7), ac, "agdh", D=3.6, cle="bout")
    et = lambda T: (tissu(T, "#1f2225", 6905, 0.04, 0.12, 0.3), T.ombre_bord(0.12, 0.3))
    with o.place(3.8, 0, 3.8, ry=18): o.cylindre((-2.9, 1.4, 0), (1, 0, 0), [(1.4, 5.8), (1.4, 0)], 8, lambda T: (et(T), [T.mettre(np.abs(T.t - T.h_ * q) - 0.3, "#3a3f42", 1, haut=0.12) for q in (0.24, 0.76)]), haut=et, bas=et, D=4, plein=False)
    def corde_(T): vide(T); decoupe(T, lambda L: corde_tex(L, "#b8622a", 6907, 0.5), ligne_souple(T, [(0.4, 0.5), (1.8, 2.4), (4.4, 1.4), (6.6, 2.8), (8.4, 1.2)]) - 0.20); decoupe(T, avec(bois, "#8a6238", "#5a3d20", g=6908), T.trait(8.0, 0.4, 8.8, 2.0, 0.55))
    ajouree(o.plan([(5.0, 0.12, 9.6), (14.4, 0.12, 9.6), (14.4, 0.12, 12.8), (5.0, 0.12, 12.8)], corde_, D=5, ao=0.2))


# ------------------------------------------------------------------------------------------------ coffre de chasseur
@ouvrable("t3_coffre_chasse", (1, 1, 1), matiere="bois")
def t3_coffre_chasse(o):
    """Coffre de chasseur ferré, tête de cerf au pochoir, bois de cerf et cor posés dessus."""
    p = lambda T: (bois(T, "#6d4a2c", "#3f2916", g=6911, planches=2.0, contraste=0.8, use=0.4), T.crasse(0.25, 6912, 0.4, 0.6, (0.18, 0.13, 0.08))); fe = "#3d4143"
    def ferr(T, xs): [(T.mettre(np.abs(T.s - x) - 0.62, fe, 1, haut=0.2, rond=0.1), [T.mettre(T.disque(x, y, 0.16), "#8d9294", 1, haut=0.3) for y in np.arange(0.6, T.h_, 1.7)]) for x in xs]
    def cerf(T, cx, cy, e, c):
        d = np.minimum.reduce([T.poly([(cx - 0.55 * e, cy - 0.2 * e), (cx + 0.55 * e, cy - 0.2 * e), (cx + 0.32 * e, cy + 1.0 * e), (cx - 0.32 * e, cy + 1.0 * e)])] + [T.trait(cx + s * 0.3 * e, cy - 0.2 * e, cx + s * 0.95 * e, cy - 1.15 * e, 0.17 * e) for s in (-1, 1)] + [T.trait(cx + s * 0.62 * e, cy - 0.65 * e, cx + s * 0.55 * e, cy - 1.35 * e, 0.15 * e) for s in (-1, 1)] + [T.trait(cx + s * 0.8 * e, cy - 0.9 * e, cx + s * 1.35 * e, cy - 1.0 * e, 0.15 * e) for s in (-1, 1)] + [T.poly([(cx + s * 0.5 * e, cy - 0.15 * e), (cx + s * 1.0 * e, cy - 0.30 * e), (cx + s * 0.55 * e, cy + 0.15 * e)]) for s in (-1, 1)]); T.mettre(d, c, 0.85)
    x0, x1, z0, z1, h = 0.9, 15.1, 0.8, 9.0, 8.4
    def av(T): p(T); T.mettre(np.abs(T.t - 2.2) - 0.10, "#1d1108", 0.95, haut=-0.15); ferr(T, (2.6, T.w - 2.6)); cerf(T, T.w * 0.5, T.h_ * 0.66, 1.55, "#c98a4a"); T.mettre(T.rect(T.w / 2 - 0.75, 1.2, T.w / 2 + 0.75, 3.2, 0.1), "#b0914a", 1, haut=0.25, rond=0.12); T.mettre(T.disque(T.w / 2, 2.5, 0.2), "#17100a", 1)
    def co(T): p(T); T.mettre(np.abs(T.t - 2.2) - 0.10, "#1d1108", 0.95, haut=-0.15); [T.mettre(np.maximum(np.abs(T.s - x) - 0.7, 0 * T.t - 9), fe, 1, haut=0.2) for x in (0, T.w)]; T.mettre(np.abs(T.rect(T.w / 2 - 1.3, 3.6, T.w / 2 + 1.3, 4.8, 0.4)) - 0.22, fe, 1, haut=0.3, rond=0.12)
    c = (co, {"D": 4}); B_ = o.boite((x0, 0.6, z0), (x1, h, z1), None, "", a=(av, {"D": 5}), g=c, d=c, r=(p, {"D": 1.4}), h=(lambda T: (p(T), ferr(T, (2.6, T.w - 2.6)), poussiere(T, 0.22, 6913)), {"D": 4})); [o.boite((x, 0, z1 - 1.4), (x + 1.4, 0.6, z1 - 0.1), avec(uni("#23180e")), "agd", D=3, cle="pied") for x in (x0 + 0.2, x1 - 1.6)]
    couvercle_leve(o, B_["h"], x0, x1, z0, z1, h, p, -64, 3.6, fond_fouille("#2a1d12", 6917, 3, "#b39c78"))
    os_ = lambda T: (T.fond("#b39c78"), T.grain(0.12, 2.6, 6915, 3), T.crasse(0.35, 6916, 0.8, 0.7, (0.24, 0.17, 0.1)))
    with o.si_ferme(), o.place(8.2, h, 4.4, ry=8):                                                                  # bois de cerf
        o.boite((-0.8, 0, -0.6), (0.8, 0.8, 0.6), os_, "agdh", D=4)
        for s in (-1, 1): P_ = [(s * 0.5, 0.6, 0), (s * 2.6, 1.0, -0.5), (s * 4.8, 2.0, 0.4)]; [o.barre(a, b, w, w, os_, "ahrb", D=3.6, cle="bois%d" % i) for i, (a, b, w) in enumerate(zip(P_[:-1], P_[1:], (0.62, 0.45)))]; o.barre((s * 1.6, 0.8, -0.2), (s * 1.9, 2.4, 1.6), 0.34, 0.34, os_, "ahrb", D=3.6, cle="and"); o.barre((s * 3.2, 1.2, -0.2), (s * 3.4, 2.6, -1.6), 0.34, 0.34, os_, "ahrb", D=3.6, cle="and")
    with o.si_ferme(), o.place(12.6, h, 6.8, ry=-20): couteau_chasse(o)


def couteau_chasse(o):
    """Couteau de chasse au fourreau, à plat."""
    def f(T): vide(T); decoupe(T, avec(cuir, "#5a3520", 75), T.poly([(0.2, 0.35), (3.6, 0.2), (4.6, 0.75), (3.6, 1.3), (0.2, 1.15)])); T.couture([(0.4, 0.5), (3.5, 0.4), (4.2, 0.75), (3.5, 1.1), (0.4, 1.0)], "#c99a66"); decoupe(T, avec(bois, "#7d4f2c", "#4f2f18", g=6921), T.rect(-0.1, 0.4, 0.2, 1.1)); decoupe(T, uni("#b0914a"), T.rect(-0.05, 0.25, 0.25, 1.25))
    with o.piece("couteauc"): ajouree(o.plan([(-2.4, 0.3, -0.75), (2.4, 0.3, -0.75), (2.4, 0.3, 0.75), (-2.4, 0.3, 0.75)], f, D=6, ao=0.3)); o.boite((-4.0, 0, -0.35), (-2.4, 0.6, 0.35), avec(bois, "#7d4f2c", "#4f2f18", g=6921), "agdh", D=4.6)


# ------------------------------------------------------------------------------------------------ dévidoir
@meuble("t3_devidoir_lances", (1, 2, 1), matiere="metal")
def t3_devidoir_lances(o):
    """Armoire d'incendie rouge ouverte, dévidoir et tuyau blanc, lance tombée au sol au bout de la toile."""
    r = lambda T: (peinture(T, "#94291f", 6931, 0.4, 0.2), T.ombre_bord(0.10, 0.4)); x0, x1, y0, y1, z0, z1 = 2.2, 13.6, 5.2, 17.8, 0.3, 5.2; n = lambda T: (T.fond("#5b1d17"), T.grain(0.06, 3, 6932), T.ombre_bord(0.35, 1.0))
    f = (r, {"D": 3.6}); o.boite((x0, y0, z0), (x1, y1, z1), None, "", g=f, d=f, h=(lambda T: (r(T), poussiere(T, 0.3, 6933)), {"D": 3.4}), b=(r, {"D": 2}), r=(r, {"D": 1.2})); bo = lambda T: (r(T), percer(T, T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5)))
    ajouree(o.plan([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], bo, D=3.6)); cavite(o, x0 + 0.45, y0 + 0.45, 0.8, x1 - 0.45, y1 - 0.45, z1 - 0.03, n, "rgdbh", 2.2, 0.5)
    cx, cy = 7.9, 11.7; to = lambda T: (tissu(T, "#c4bca6", 6935, 0.07, 0.05, 0.1), T.mettre(np.abs(T.t - T.h_ / 2) - 0.12, "#8d3a30", 0.9))
    def joue(T):
        r(T); q = T.disque(T.w / 2, T.h_ / 2, 0); R = T.w / 2; T.mettre(np.abs(q - R + 0.4) - 0.35, "#a5aaac", 1, haut=0.2, rond=0.12); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.mettre(np.maximum(np.maximum(1.2 - q, q - R + 0.8), 0.45 - np.abs(np.sin(a * 2)) * q * 0.35), "#c4bca6", 1, haut=-0.2); u = np.abs((q / 0.42) % 1 - 0.5); T.mettre(np.maximum(np.maximum(np.maximum(1.2 - q, q - R + 0.8), 0.45 - np.abs(np.sin(a * 2)) * q * 0.35), u - 0.16), "#6d6656", 0.7); T.mettre(q - 0.9, "#a5aaac", 1, haut=0.3, rond=0.2)
    o.cylindre((cx, cy, 1.4), (0, 0, 1), [(4.9, 3.4), (4.9, 3.0)], 12, r, haut=joue, D=5, avant=(0, -1, 0)); o.cylindre((cx, cy, 1.4), (0, 0, 1), [(4.3, 3.0), (4.3, 0)], 10, to, D=3.4, avant=(0, -1, 0))
    def dehors(T): r(T); T.mettre(T.rect(0.8, 0.9, T.w - 0.8, 3.1, 0.1), "#dcd8cb", 1); T.texte("INCENDIE", T.w / 2, 2.02, 1.35, "#94291f", force=0.95, etire=0.92); T.mettre(T.rect(T.w / 2 - 1.8, 5.0, T.w / 2 + 1.8, 9.2, 0.1), "#dcd8cb", 1); T.mettre(np.minimum(np.abs(T.disque(T.w / 2 - 0.3, 7.2, 1.1)) - 0.18, T.trait(T.w / 2 - 0.3, 8.3, T.w / 2 + 1.3, 8.5, 0.35)), "#94291f", 1); T.mettre(T.rect(T.w - 1.3, 6.0, T.w - 0.6, 8.0, 0.15), "#a5aaac", 1, haut=0.25, rond=0.12)
    with o.place(x1 + 0.1, 0, z1 + 0.05, ry=-88 + 180): o.boite((-(x1 - x0) + 0.2, y0 + 0.1, 0), (0, y1 - 0.1, 0.5), r, "ghb", D=3, a=(dehors, {"D": 4.4}), r=(lambda T: (r(T), T.c.__imul__(0.85), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5)) - 0.1, "#4a1511", 0.8)), {"D": 3}))
    P_ = [(5.2, 8.0, 4.6), (4.4, 4.4, 5.4), (4.4, 1.2, 6.2), (5.4, 0.42, 7.6), (8.2, 0.42, 8.6), (10.6, 0.42, 10.8)]; tuyau(o, P_, 0.42, to, 5, 3.4)
    with o.place(10.6, 0.55, 10.8, ry=-42):
        ac = avec(acier, "#b0914a", 6937, "s", 0.55); o.cylindre((0, 0, 0), (1, 0, 0), [(0.35, 4.2), (0.6, 1.4), (0.75, 1.3), (0.75, 0)], 6, ac, haut=avec(uni("#17191b")), D=4.6, plein=False); o.boite((1.4, 0.4, -0.2), (1.8, 1.4, 0.2), avec(uni("#94291f")), "agdh", D=4)


# ------------------------------------------------------------------------------------------------ sacs d'appâts
def grains_mais(T, d, g=1):
    """Tas de maïs là où d est négatif."""
    k = d < 0; L = Copie(T); L.fond("#b98f36"); L.c *= (0.55 + 0.95 * bruit3(T.P, 5.0, 6941 + g, 2))[..., None]; L.grain(0.2, 2.2, 6942 + g, 2); T.c = np.where(k[..., None], L.c, T.c); T.h = np.where(k, 0.7 * bruit3(T.P, 5.0, 6941 + g, 2), T.h)


@meuble("t3_sacs_appats", (1, 1, 1), matiere="tissu")
def t3_sacs_appats(o):
    """Sacs d'appâts pour le gibier, l'un éventré sur son maïs, seau de tôle et mesure."""
    def toile(T): toile_jute(T, "#a8966c", 6951); T.crasse(0.2, 6952, 0.5, 0.6, (0.28, 0.22, 0.13)); T.h += 0.3 * bruit3(T.P, 0.5, 6953, 3)
    def dess(T): toile(T); T.mettre(np.minimum(T.s, T.w - T.s) - 0.5, "#7d6c48", 0.8, haut=0.1); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.35)) - 0.13, "#4a5f35", 0.85); d = np.minimum.reduce([T.trait(T.w / 2, T.h_ / 2 + 0.8, T.w / 2, T.h_ / 2 - 0.8, 0.22)] + [T.trait(T.w / 2, T.h_ / 2 + 0.5 - 0.45 * i, T.w / 2 + s * 0.6, T.h_ / 2 + 0.1 - 0.45 * i, 0.2) for i in range(3) for s in (-1, 1)]); T.mettre(d, "#4a5f35", 0.85)
    def sac(creve=False):
        def de(T):
            dess(T)
            if creve: d = T.poly([(T.w * 0.66, T.h_ * 0.30), (T.w, T.h_ * 0.22), (T.w, T.h_ * 0.90), (T.w * 0.72, T.h_ * 0.78)]) + 0.5 * (bruit3(T.P, 1.3, 6955, 2) - 0.5); grains_mais(T, d); T.mettre(np.abs(d) - 0.08, "#6d5d3c", 0.7)
        with o.piece("appat%d" % creve): o.coussin((-3.7, 0, -2.5), (3.7, 2.4, 2.5), toile, 0.9, "agd", D=3.8, h=de, sa=toile, bas=0.12)
    with o.place(5.4, 0, 3.4, ry=3): sac()
    with o.place(6.2, 2.4, 3.2, ry=-9): sac()
    with o.place(5.8, 0, 9.0, ry=12): sac(True)
    def tas(T): T.fond("#b98f36"); grains_mais(T, -np.ones(T.s.shape), 3)
    A_ = [anneau(10.6, 1.3, 9.4, 0.8, 0.7, 7, 121, 0.1), anneau(10.4, 0.03, 9.6, 2.6, 2.2, 7, 122, 0.14)]; o.gaine(A_, tas, D=4.4); o.bouchon(A_[0][::-1], tas, D=4.4)
    def eparp(T): vide(T); d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)) + 1.0 * (bruit3(T.P, 3.0, 6957, 2) - 0.5); k = (d < 0.75) & (bruit3(T.P, 4.0, 6958, 2) > 0.52); T.c = np.where(k[..., None], hexa("#b98f36") * (0.6 + 0.8 * bruit3(T.P, 5, 6959, 2))[..., None], T.c); T.a = np.where(k, 1.0, 0.0)
    ajouree(o.plan([(6.8, 0.08, 7.4), (15.0, 0.08, 7.4), (15.0, 0.08, 13.6), (6.8, 0.08, 13.6)], eparp, D=4, ao=0.2))
    zi = avec(peinture, "#4f5f48", 6961, 0.6, 0.2); N = 8; o.cylindre((13.2, 0, 3.4), (0, 1, 0), [(2.3, 4.9), (1.7, 0)], N, zi, D=4, garder=lambda k: k != 4); o._bout_plat((13.2, 4.5, 3.4), (0, 1, 0), 2.2, N, lambda T: (tas(T), T.mettre(2.05 - T.disque(T.w / 2, T.h_ / 2, 0), "#4f5f48", 1, haut=0.3)), "seau", 4.4)


# ------------------------------------------------------------------------------------------------ bureau de police
@meuble("t3_bureau_police", (2, 1, 1), matiere="metal")
def t3_bureau_police(o):
    """Bureau de commissariat fouillé : machine à écrire, dossiers, lampe, tiroirs tirés, chemises au sol."""
    m = avec(peinture, "#6a7565", 6971, 0.45, 0.2); x0, x1, z0, z1, H = 4.4, 27.2, 0.6, 11.8, 11.4; al = avec(acier, "#a5aaac", 6972, "s", 0.45)
    def plateau(T): T.fond("#4f5b4a"); T.grain(0.05, 4, 6973, 2); voile(T, 0.12, 6974); T.usure("#7d8a74", 0.4, 0.2, 6975, 0.7); T.mettre(np.abs(T.disque(T.w * 0.76, T.h_ * 0.7, 0.8)) - 0.08, "#2b3228", 0.5); T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.25, "#a5aaac", 0.9)
    o.boite((x0 - 0.4, H, z0 - 0.2), (x1 + 0.4, H + 0.8, z1 + 0.4), al, "agdr", D=3.4, h=(plateau, {"D": 3.4}), b=(avec(uni("#23271f")), {"D": 0.8}))
    f = (m, {"D": 3}); o.boite((x0, 0, z0), (x0 + 1.0, H, z1), None, "", g=f, d=f, a=(m, {"D": 3})); o.boite((x0 + 1.0, 4.4, z0 + 0.3), (20.4, H, z0 + 0.7), m, "a", D=2.6, r=(m, {"D": 1.2}))
    def cais(T):
        m(T); y = 0.4
        for i, h in enumerate((2.6, 2.6, 5.2)): d = T.rect(0.4, y, T.w - 0.4, y + h, 0.08); T.mettre(d, "#12140f", 1) if i == 0 else rainure(T, d, 0.16, 0.8); (T.mettre(T.rect(T.w / 2 - 1.2, y + h * 0.40, T.w / 2 + 1.2, y + h * 0.40 + 0.6, 0.15), "#a5aaac", 1, haut=0.3, rond=0.12) if i else None); y += h + 0.2
    o.boite((20.4, 0, z0), (x1, H, z1), None, "", a=(cais, {"D": 4.6}), g=f, d=f, r=(m, {"D": 1.2}))
    def chem(T): T.fond("#1f221b"); [T.mettre(T.rect(0.35, 0.2 + 0.5 * i, T.w - 0.35, 0.55 + 0.5 * i), ("#c3ad79", "#a4b19a", "#cfc6ae", "#b97f5e")[i % 4], 1, haut=0.2) for i in range(int(T.h_ / 0.5))]; T.mettre(np.minimum(T.s, T.w - T.s) - 0.2, "#6a7565", 1)
    o.boite((20.9, H - 2.9, z1), (x1 - 0.5, H - 0.9, z1 + 3.6), m, "gdb", D=2.8, h=(chem, {"D": 5})); o.boite((20.8, H - 3.1, z1 + 3.6), (x1 - 0.4, H - 0.4, z1 + 4.0), m, "agdhr", D=4); o.boite((22.8, H - 2.0, z1 + 4.0), (25.0, H - 1.5, z1 + 4.5), al, "ahb", D=4.4)
    y = H + 0.8
    # machine à écrire, lampe, téléphone, dossiers
    no = lambda T: (plastique(T, "#2f3330", 6981, 0.3, 0.4), T.crasse(0.15, 6982))
    def touches(T): no(T); [T.mettre(T.rect(0.35 + 0.62 * i + 0.15 * (j % 2), 0.25 + 0.6 * j, 0.80 + 0.62 * i + 0.15 * (j % 2), 0.68 + 0.6 * j, 0.1), "#d9d4c4", 1, haut=0.25, rond=0.1) for i in range(int((T.w - 0.7) / 0.62)) for j in range(int(T.h_ / 0.6))]
    with o.place(11.0, y, 6.2, ry=6):
        o.boite((-2.9, 0, -2.4), (2.9, 1.7, 0.4), no, "agdhr", D=4); q = [(-2.9, 1.6, 0.4), (2.9, 1.6, 0.4), (2.9, 0.5, 2.8), (-2.9, 0.5, 2.8)]; o.plan(q, touches, D=6); o.boite((-2.9, 0, 0.4), (2.9, 0.5, 2.8), no, "agd", D=4); o.cylindre((-3.4, 2.2, -1.4), (1, 0, 0), [(0.55, 6.8), (0.55, 0)], 6, avec(caoutchouc, "#17191a"), haut=al, bas=al, D=3.6, plein=False)
        with o.place(0, 2.0, -1.4, rx=-14): o.plan([(-1.9, 3.2, 0), (1.9, 3.2, 0), (1.9, 0, 0), (-1.9, 0, 0)], lambda T: feuille(T, 2, 11), D=6, double=True)
    with o.place(6.8, y, 4.0, ry=14): pile_dossiers(o, 1.4, 3, 3.8)
    with o.place(23.8, y, 4.6, ry=-20): lampe_bureau(o)
    with o.place(18.2, y, 7.6, ry=-10): MI.combine(o)
    with o.place(17.4, y, 4.2): page(o, 0, 0.06, 0, 12, 2, w=3.0, h=4.0, D=5.4)
    for x, z, a, c in ((9.6, 13.4, 18, "#c3ad79"), (13.2, 14.0, -24, "#b97f5e")):
        with o.place(x, 0, z, ry=a): o.boite((-2.4, 0, -1.7), (2.4, 0.35, 1.7), avec(papier, "#ddd6c2"), "agd", D=4, h=(lambda T, c=c: (papier(T, c, 6985, 0.2), T.mettre(T.rect(0.6, 0.5, 2.8, 1.2), "#e6e0cf", 0.95), T.texte("PV", T.w * 0.72, T.h_ * 0.62, 1.0, "#8a2f26", angle=-8, force=0.8)), {"D": 5}))


def lampe_bureau(o):
    """Lampe de bureau à abat-jour vert et pied de laiton."""
    la = avec(acier, "#a48c4e", 6991, "s", 0.55); ve = lambda T: (plastique(T, "#2c5a42", 6992, 0.6), T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.12, "#a48c4e", 0.9))
    with o.piece("lampeb"): o.boite((-1.3, 0, -0.9), (1.3, 0.4, 0.9), la, "agdh", D=4.4); o.boite((-0.18, 0.4, -0.18), (0.18, 2.6, 0.18), la, "agd", D=4); o.gaine([[(-1.9, 3.1, -0.4), (-1.9, 3.1, 0.4), (1.9, 3.1, 0.4), (1.9, 3.1, -0.4)], [(-2.2, 1.9, -1.0), (-2.2, 1.9, 1.0), (2.2, 1.9, 1.0), (2.2, 1.9, -1.0)]], ve, D=5); o.plan([(-1.9, 3.1, -0.4), (1.9, 3.1, -0.4), (1.9, 3.1, 0.4), (-1.9, 3.1, 0.4)], ve, D=4)


# ------------------------------------------------------------------------------------------------ armoire à scellés
@meuble("t3_cage_scelles", (1, 2, 1), matiere="metal")
def t3_cage_scelles(o):
    """Armoire grillagée des scellés : cartons, sachets et classeurs, un battant entrouvert, cadenas forcé."""
    m = avec(peinture, "#5f6a63", 7001, 0.5, 0.2); x0, x1, z0, z1, H = 1.5, 14.5, 0.5, 9.4, 28.8
    def mail(T): vide(T); decoupe(T, avec(uni("#7d8782")), np.minimum(np.abs((T.s / 0.95) % 1 - 0.5) * 0.95, np.abs((T.t / 0.95) % 1 - 0.5) * 0.95) - 0.10); decoupe(T, m, -T.rect(0.65, 0.65, T.w - 0.65, T.h_ - 0.65)); decoupe(T, m, np.abs(T.t - T.h_ * 0.52) - 0.36)
    o.boite((x0, 0, z0), (x1, 1.0, z1), m, "agdh", D=3); o.boite((x0 - 0.2, H - 0.7, z0 - 0.1), (x1 + 0.2, H, z1 + 0.2), m, "agdr", D=3, h=(lambda T: (m(T), poussiere(T, 0.35, 7002)), {"D": 2.6})); [o.boite((x, 1.0, z), (x + 0.6, H - 0.7, z + 0.6), m, "agd" if z > 2 else "gd", D=2.4, cle="mont%d" % (z > 2)) for x in (x0, x1 - 0.6) for z in (z0, z1 - 0.6)]
    for x, s in ((x0 + 0.1, 0), (x1 - 0.1, 1)): ajouree(o.plan([(x, H - 0.7, z0), (x, H - 0.7, z1), (x, 1.0, z1), (x, 1.0, z0)], mail, "flanc", 4, double=True, ao=0.2))
    fo = lambda T: (T.fond("#49524c"), voile(T, 0.14, 7003), T.ombre_bord(0.25, 1.4)); o.plan([(x0, H - 0.7, z0 + 0.1), (x1, H - 0.7, z0 + 0.1), (x1, 1.0, z0 + 0.1), (x0, 1.0, z0 + 0.1)], fo, D=2, double=True)
    Y = (1.0, 7.6, 14.2, 20.8)
    for y in Y[1:]: o.boite((x0 + 0.3, y - 0.5, z0 + 0.3), (x1 - 0.3, y, z1 - 0.7), m, "ab", D=3, h=(m, {"D": 2.4}))
    def rangee(g):
        def p(T):
            vide(T); r = np.random.default_rng(g); x = 0.3; b = T.h_
            while x < T.w - 1.6:
                t = r.integers(3); w = (2.9, 1.1, 2.4)[t]; h = (3.6, 4.6, 2.6)[t] * r.uniform(0.85, 1.05)
                if x + w > T.w: break
                if t == 0: d = T.rect(x, b - h, x + w, b, 0.05); decoupe(T, avec(carton, "#a98357", 7005, 0.12), d); T.mettre(T.rect(x + 0.4, b - h * 0.75, x + w - 0.4, b - h * 0.35), "#e0dac8", 1); T.mettre(np.maximum(d, np.abs(T.s - x - w / 2) - 0.22), SE.SANG, 0.85); T.mettre(T.rect(x + 0.6, b - h * 0.62, x + w - 0.6, b - h * 0.55), "#3a3d42", 0.8)
                elif t == 1: c = ("#3b4a5e", "#7a3a32", "#4a5a46")[int(r.integers(3))]; decoupe(T, uni(c), T.rect(x, b - h, x + w - 0.08, b, 0.05)); T.mettre(T.rect(x + 0.2, b - h * 0.8, x + w - 0.28, b - h * 0.45), "#e0dac8", 1); T.mettre(T.disque(x + w / 2, b - h * 0.2, 0.2), "#17191b", 1)
                else: decoupe(T, uni("#b3bec2"), T.rect(x, b - h, x + w, b, 0.2)); T.mettre(T.rect(x, b - h, x + w, b - h + 0.55), SE.SANG, 1); T.mettre(T.rect(x + 0.5, b - h * 0.55, x + w - 0.5, b - h * 0.2, 0.2), ("#2b2d30", "#8a7a5c")[int(r.integers(2))], 0.9)
                x += w + r.uniform(0.1, 0.9)
        return p
    for i, y in enumerate(Y): ajouree(o.plan([(x0 + 0.6, y + 5.0, 6.0), (x1 - 0.6, y + 5.0, 6.0), (x1 - 0.6, y, 6.0), (x0 + 0.6, y, 6.0)], rangee(31 + i), D=5, ao=0.25))
    w = (x1 - x0) / 2; ajouree(o.plan([(x0, H - 0.8, z1 + 0.05), (x0 + w, H - 0.8, z1 + 0.05), (x0 + w, 1.0, z1 + 0.05), (x0, 1.0, z1 + 0.05)], mail, "porte", 4.4, double=True, ao=0.2))
    with o.place(x1, 0, z1 + 0.1, ry=34): ajouree(o.plan([(-w, H - 0.8, 0), (0, H - 0.8, 0), (0, 1.0, 0), (-w, 1.0, 0)], mail, "porte", 4.4, double=True, ao=0.2))
    def cad(T): vide(T); decoupe(T, avec(acier, "#a48c4e", 7007, "s", 0.5), T.rect(0.2, 1.1, T.w - 0.2, T.h_ - 0.1, 0.2)); decoupe(T, avec(acier, "#b9bcbe", 7008, "s", 0.5), np.where(T.t < 1.2, np.abs(T.disque(T.w / 2, 1.0, 0.6)) - 0.15, 9)); T.mettre(T.disque(T.w / 2, 1.7, 0.18), "#17191b", 1)
    ajouree(o.plan([(x0 + w - 1.4, 15.2, z1 + 0.35), (x0 + w + 0.3, 15.2, z1 + 0.35), (x0 + w + 0.3, 12.8, z1 + 0.35), (x0 + w - 1.4, 12.8, z1 + 0.35)], cad, D=6, double=True, ao=0.1))
    def sa(T): vide(T); SE.sachet(T, T.w / 2, T.h_ / 2, 0, 2, T.w - 0.2, T.h_ - 0.2, True)
    with o.place(4.4, 0.12, 11.8, ry=24): ajouree(o.plan([(-2.0, 0, -1.6), (2.0, 0, -1.6), (2.0, 0, 1.6), (-2.0, 0, 1.6)], sa, D=6, ao=0.3))


# ------------------------------------------------------------------------------------------------ coffre de mirador
@meuble("t3_mirador_coffre", (1, 2, 1), matiere="bois")
def t3_mirador_coffre(o):
    """Échelle de mirador contre le mur, coffre vert sous un filet de camouflage, corde et jumelles."""
    b = lambda T: (bois(T, "#7a6a50", "#4a3e2c", g=7021, sens="t" if T.h_ > T.w else "s", contraste=0.9, use=0.3), T.crasse(0.25, 7022, 0.4, 0.6, (0.2, 0.18, 0.11)), T.mettre(bruit3(T.P, 0.6, 7023, 3) - 0.30, "#5f6b46", 0.5))
    A_, B_ = (3.0, 0, 4.4), (4.0, 30.2, 0.7); C_, D_ = (12.6, 0, 4.4), (11.8, 29.4, 0.7)
    o.barre(A_, B_, 1.1, 0.8, b, "ahrg", haut=(0, 0, 1), D=2.6, cle="mont"); o.barre(C_, D_, 1.1, 0.8, b, "ahrg", haut=(0, 0, 1), D=2.6, cle="mont2")
    for i, t in enumerate((0.36, 0.52, 0.68, 0.84)): p = [np.array(a) * (1 - t) + np.array(c) * t for a, c in ((A_, B_), (C_, D_))]; o.barre(tuple(p[0] + (-0.9, 0, 0.55)), tuple(p[1] + (0.9, 0.3 * (-1) ** i, 0.55)), 0.7, 0.8, b, "ahgdb", D=3.4, cle="barreau")
    c = lambda T: (peinture(T, "#4f5a3c", 7025, 0.45, 0.25), T.ombre_bord(0.12, 0.35))
    def av(T): c(T); T.mettre(np.abs(T.t - 1.4) - 0.09, "#1b1f14", 0.95, haut=-0.12); [T.mettre(T.rect(x - 0.55, 0.7, x + 0.55, 2.3, 0.1), "#8d9294", 1, haut=0.3, rond=0.1) for x in (2.4, T.w - 2.4)]; T.mettre(T.rect(T.w / 2 - 1.7, 2.6, T.w / 2 + 1.7, 4.4, 0.05), "#cfc79f", 0.95); lignes(T, T.w / 2 - 1.4, 2.8, T.w / 2 + 1.4, 4.2, 0.5, "#3a3d30", 0.85, 3, 0.16, 0)
    x0, x1, z0, z1, h = 2.6, 13.4, 6.0, 12.8, 5.4; f = (c, {"D": 3.8}); o.boite((x0, 0, z0), (x1, h, z1), None, "", a=(av, {"D": 5}), g=f, d=f, r=(c, {"D": 3}), h=(lambda T: (c(T), poussiere(T, 0.2, 7026)), {"D": 3.4}))
    def filet(T):
        vide(T); r = np.random.default_rng(int(T.w * 7) % 97)
        k = np.minimum(np.abs(((T.s + T.t) / 1.5) % 1 - 0.5), np.abs(((T.s - T.t) / 1.5) % 1 - 0.5)) < 0.09; T.c = np.where(k[..., None], hexa("#4a4a34"), T.c); T.a = np.where(k, 1.0, 0.0)
        for i in range(int(T.w * T.h_ * 0.75)): x, y, a = r.uniform(0, T.w), r.uniform(0, T.h_), r.uniform(0, 3.1); u, v = (T.s - x) * math.cos(a) + (T.t - y) * math.sin(a), -(T.s - x) * math.sin(a) + (T.t - y) * math.cos(a); decoupe(T, uni(("#5f6b3d", "#4b5636", "#7a7148", "#54412c")[i % 4]), np.hypot(u / 0.75, v / 0.36) * 0.4 - 0.4)
    ajouree(o.plan([(x0 - 0.3, h + 0.12, z0), (x0 + 6.4, h + 0.12, z0), (x0 + 7.0, h + 0.12, z1 + 0.15), (x0 - 0.3, h + 0.12, z1 + 0.15)], filet, D=4.4, ao=0.2)); ajouree(o.plan([(x0 - 0.3, h + 0.12, z1 + 0.15), (x0 + 7.0, h + 0.12, z1 + 0.15), (x0 + 6.2, 2.2, z1 + 0.35), (x0 - 0.3, 1.2, z1 + 0.35)], filet, D=4.4, ao=0.2)); ajouree(o.plan([(x0 - 0.3, h + 0.12, z0), (x0 - 0.3, h + 0.12, z1 + 0.15), (x0 - 0.3, 1.2, z1 + 0.35), (x0 - 0.3, 2.2, z0)], filet, D=4.4, ao=0.2))
    j = avec(caoutchouc, "#26282a", 6537); vr = lambda T: (j(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.36), "#3f5f6d", 1), T.mettre(T.disque(T.w * 0.4, T.h_ * 0.4, T.w * 0.12), "#a9c3cb", 0.9))
    with o.place(11.4, h + 0.9, 9.6, ry=24): [o.cylindre((s * 1.0, 0, -1.4), (0, 0, 1), [(0.9, 2.9), (0.9, 2.0), (0.6, 0)], 6, j, haut=vr, bas=j, D=4.6, plein=False, avant=(0, -1, 0), cle="tubej") for s in (-1, 1)]; o.boite((-0.5, -0.2, -0.8), (0.5, 0.5, 0.6), j, "agdh", D=4)


# ------------------------------------------------------------------------------------------------ radar
@meuble("t3_mallette_radar", (1, 1, 1), matiere="metal")
def t3_mallette_radar(o):
    """Radar de vitesse jaune dans sa mallette, posée sur une caisse grise ; trépied replié au sol."""
    g = lambda T: (plastique(T, "#8a9093", 7041, 0.3, 0.5), T.crasse(0.22, 7042), T.mettre(np.abs(T.t - 0.9) - 0.09, "#3a3f41", 0.9, haut=-0.12))
    def av(T): g(T); T.mettre(np.abs(T.t - T.h_ * 0.64) - 0.55, BLEU_P, 1); T.mettre(np.maximum(np.abs(T.t - T.h_ * 0.64) - 0.55, np.abs((T.s / 1.6) % 1 - 0.5) - 0.25), "#d9d6ca", 1)
    f = (g, {"D": 4}); o.boite((2.2, 0, 2.6), (13.8, 4.2, 11.0), None, "", a=(av, {"D": 5}), g=f, d=f, r=(g, {"D": 1.4}), h=(lambda T: (g(T), poussiere(T, 0.2, 7043)), {"D": 3.2}))
    n = lambda T: (noir_p(T, 7044), T.ombre_bord(0.1, 0.3))
    def mousse(T): T.fond("#2b2f32"); T.grain(0.08, 5, 7045, 2); T.mettre(T.rect(0.7, 0.7, 6.4, T.h_ - 0.7, 0.6), "#121416", 1, haut=-0.25); T.mettre(T.rect(7.0, 0.8, 9.2, 2.6, 0.2), "#121416", 1, haut=-0.2); T.mettre(T.rect(7.2, 1.0, 9.0, 2.4, 0.15), "#c9ccbd", 1, haut=0.2); T.mettre(T.rect(7.0, 3.4, 9.2, T.h_ - 0.8, 0.2), "#121416", 1, haut=-0.2); [T.mettre(T.rect(7.3, 3.7 + 0.7 * i, 8.9, 4.2 + 0.7 * i, 0.1), "#26282b", 1, haut=0.25) for i in range(2)]
    def couv(T): T.fond("#33383b"); T.c *= (0.86 + 0.22 * np.abs(np.sin(T.s * 2.2) * np.sin(T.t * 2.2)))[..., None]; T.h += 0.3 * np.abs(np.sin(T.s * 2.2) * np.sin(T.t * 2.2)); T.ombre_bord(0.2, 0.5); T.mettre(T.rect(T.w / 2 - 2.2, 1.4, T.w / 2 + 2.2, 4.4, 0.05), "#e0dccb", 1); T.texte("90", T.w / 2, 2.9, 2.0, "#23262a", force=0.95)
    with o.place(8.0, 4.2, 6.3, ry=-3):
        coffre(o, 10.0, 1.9, 6.0, n, mousse, 0.6, 0.9, 100, n, couv, n, 0.35, 4, 5)
        j = avec(plastique, "#c9a22c", 7047, 0.35, 0.4); nr = avec(plastique, "#1d1f21", 7048, 0.35)
        with o.place(-1.5, 1.3, 0.2, ry=12): o.boite((-2.2, 0.3, -0.95), (1.4, 2.1, 0.95), j, "agdhr", D=4.4); o.cylindre((-3.1, 1.2, 0), (1, 0, 0), [(0.95, 0.9), (1.15, 0)], 7, nr, bas=lambda T: (nr(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.85), "#7d8a8f", 1), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.5)) - 0.08, "#3a4448", 1)), D=4.4, plein=False); o.boite((1.4, 0.5, -0.8), (1.7, 1.9, 0.8), nr, "aghr", D=4, d=(lambda T: (T.fond("#0f1a12"), T.texte("132", T.w / 2, T.h_ / 2, 0.8, "#58c060")), {"D": 7}))
    no = avec(plastique, "#1d1f21", 7049, 0.3); al = avec(acier, "#8d9294", 7050, "s", 0.45)
    with o.place(9.4, 0.4, 12.6, ry=-7): tube(o, (-4.6, 0, 0), (1.4, 0, 0), 0.40, no, 5, 3.6, "a"); tube(o, (1.4, 0, 0), (4.4, 0, 0), 0.26, al, 5, 3.6, "b"); tube(o, (-3.4, 0.1, 0.5), (1.2, 0.0, 0.7), 0.30, no, 5, 3.6, "ab"); o.boite((-5.6, -0.4, -0.6), (-4.6, 0.7, 0.8), no, "agdh", D=4)


# ------------------------------------------------------------------------------------------------ top-case de moto
@ouvrable("t3_topcase_moto", (1, 1, 1), matiere="metal")
def t3_topcase_moto(o):
    """Top-case blanc et bleu d'une moto de police, ouvert : gants, carnets, gyrophare ; platine et boulons au sol."""
    b = lambda T: (plastique(T, "#c9cac4", 7061, 0.4, 0.5), T.crasse(0.22, 7062, 0.6, 0.7), T.ombre_bord(0.08, 0.3))
    def cote(T): b(T); T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.9, BLEU_P, 1); T.mettre(np.abs(np.abs(T.t - T.h_ * 0.62) - 1.15) - 0.10, "#c9ccbd", 1)
    def dv(T): cote(T); T.texte("POLICE", T.w / 2, T.h_ * 0.625, 1.35, BLANC_P, force=0.95); T.mettre(T.rect(T.w / 2 - 0.8, 0.05, T.w / 2 + 0.8, 1.3, 0.15), "#33383b", 1, haut=0.3, rond=0.12); [T.mettre(T.rect(x - 0.9, T.h_ * 0.30, x + 0.9, T.h_ * 0.42, 0.15), "#9f2a20", 1, brillant=0.5) for x in (1.6, T.w - 1.6)]
    def ded(T): objets_eparses(T, ("#d9d4c4", "#26282b", "#2f4a6d", "#c9992c", "#26282b"), 8, 17, "#1a1c1e", (1.0, 1.8), (0.6, 1.0)); T.mettre(T.rect(1.0, 1.0, 4.4, 3.6, 0.05), "#d6cfb4", 1, haut=0.35); T.mettre(T.rect(1.0, 1.0, 4.4, 1.5), BLEU_P, 1); lignes(T, 1.3, 1.8, 4.1, 3.4, 0.45, "#4a4e58", 0.85, 2, 0.14, 0)
    def cv(T): T.fond("#2b2f32"); T.grain(0.06, 4, 7063, 2); T.ombre_bord(0.25, 0.6); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.3, "#17191b", 1, haut=0.15); [T.mettre(T.rect(1.2 + 2.6 * i, T.h_ * 0.38, 3.2 + 2.6 * i, T.h_ * 0.74, 0.2), ("#d9d4c4", "#c9992c", "#d9d4c4")[i], 1, haut=0.3) for i in range(3)]
    o.boite((1.8, 0, 2.2), (14.2, 0.6, 12.2), avec(caoutchouc, "#1f2123", 7065), "agdh", D=3.4)
    with o.place(8.0, 0.6, 7.4, ry=2): coffre(o, 10.6, 5.6, 7.4, cote, ded, 1.5, 1.5, 99, dv, cv, b, 0.45, 4, 5.2)
    def gyr(T): plastique(T, "#2a5aa5", 7067, 0.7); T.mettre(np.abs(T.s - T.w * 0.4) - 0.09, "#a9c3ea", 0.7) if T.h_ > 0.6 else None; T.mettre(0.55 - T.P[..., 1], "#1d1f21", 1)
    with o.place(5.0, 0, 13.6, ry=10): o.cylindre((0, 0, 0), (0, 1, 0), [(1.0, 1.9), (1.25, 1.5), (1.25, 0.5), (1.45, 0.5), (1.45, 0)], 8, gyr, haut=gyr, D=4.4, plein=False)
    with o.place(10.6, 0, 13.4, ry=-24): [o.coussin((x, 0, -1.1), (x + 1.2, 0.7, 1.1), avec(caoutchouc, "#232322", 76), 0.25, "agd", D=4.4, cle="gantm") for x in (-1.3, 0.1)]


# ------------------------------------------------------------------------------------------------ coffre de pick-up
def larmee(T, g=1):
    """Tôle larmée d'aluminium."""
    acier(T, "#9ba0a2", 7081 + g, "s", 0.4); T.crasse(0.25, 7083 + g, 0.6, 0.7, (0.26, 0.22, 0.16)); e = 0.95; i, j = np.floor(T.s / e), np.floor(T.t / e); u, v = (T.s / e) % 1 - 0.5, (T.t / e) % 1 - 0.5; k = np.where((i + j) % 2 == 0, 1.0, -1.0); a, b = (u + k * v) * 0.7071, (u - k * v) * 0.7071; d = np.hypot(a / 0.42, b / 0.13) - 1; T.mettre(d * 0.13, "#bcc1c2", 0.9, haut=0.08, rond=0.08)


@ouvrable("t3_coffre_pickup", (2, 1, 1), matiere="metal")
def t3_coffre_pickup(o):
    """Coffre à outils de pick-up en tôle larmée, couvercle entrouvert, câbles de démarrage et sangle qui dépassent."""
    al = lambda T: larmee(T); li = avec(acier, "#a5aaac", 7089, "s", 0.45); n = avec(uni("#17191b")); xa, xb, X0, X1, z0, z1 = 7.2, 25.8, 4.0, 29.0, 0.8, 9.8
    a_soi(o, o.boite((xa, 0.8, z0), (xb, 4.6, z1), None, "", a=(al, {"D": 4}), g=(al, {"D": 3.4}), d=(al, {"D": 3.4}), r=(li, {"D": 1}))["a"]); o.boite((xa + 0.4, 0, z0 + 0.4), (xb - 0.4, 0.8, z1 - 0.4), n, "agd", D=1.6); o.plan([(X0, 4.6, z1), (xa, 4.6, z1), (xa, 4.6, z0), (X0, 4.6, z0)], li, D=1.6); o.plan([(xb, 4.6, z1), (X1, 4.6, z1), (X1, 4.6, z0), (xb, 4.6, z0)], li, D=1.6)
    def av(T): al(T); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.35, "#b3b7b9", 1, haut=0.15); [(T.mettre(T.rect(x - 1.2, 0.8, x + 1.2, 2.8, 0.2), "#2b2e31", 1, haut=0.1), T.mettre(T.rect(x - 0.8, 1.1, x + 0.8, 1.8, 0.2), "#b3b7b9", 1, haut=0.35, rond=0.12), T.mettre(T.disque(x, 2.3, 0.24), "#b3b7b9", 1)) for x in (5.0, T.w - 5.0)]; T.mettre(T.rect(T.w / 2 - 2.0, 0.9, T.w / 2 + 2.0, 2.7, 0.05), "#ddd6c0", 1); T.mettre(T.rect(T.w / 2 - 2.0, 0.9, T.w / 2 + 2.0, 1.4), "#c9992c", 1); lignes(T, T.w / 2 - 1.7, 1.6, T.w / 2 + 1.7, 2.6, 0.45, "#3a3d42", 0.85, 5, 0.15, 0)
    H = 8.4; a_soi(o, o.boite((X0, 4.6, z0), (X1, H, z1), None, "", a=(av, {"D": 4.6}), g=(al, {"D": 3.6}), d=(al, {"D": 3.6}), r=(li, {"D": 1}))["a"])
    def ded(T): objets_eparses(T, ("#a5382b", "#8d9294", "#26282b", "#c9992c", "#8d9294", "#3f6f4a"), 22, 23, "#15171a", (0.9, 2.4), (0.35, 0.8))
    with o.si_ferme(): o.plan([(X0 + 0.5, H - 0.8, z0 + 0.5), (X1 - 0.5, H - 0.8, z0 + 0.5), (X1 - 0.5, H - 0.8, z1 - 0.5), (X0 + 0.5, H - 0.8, z1 - 0.5)], ded, D=3.4, ao=0.4)
    with o.si_ouvert(): caisse_vide(o, X0, X1, z0, z1, 5.0, H, li, 0.5, 2.2, fond_fouille("#1c1e20", 7095, 3, "#8d9294"), bord=False)
    bord_ouvert(o, X0, X1, z0, z1, H, li, 0.5, 2.6)
    with o.refait(), o.place(0, H + 0.05, z0 + o.ouv(0, 1.0), rx=o.ouv(-11, -62)): o.boite((X0 - 0.2, 0, -0.1), (X1 + 0.2, 0.9, z1 - z0 + 0.4), li, "agd", D=3, h=(lambda T: (al(T), T.mettre(-T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6), "#b3b7b9", 1, haut=0.15), poussiere(T, 0.22, 7091)), {"D": 3.4}), b=(assombri(li, 0.45), {"D": 1}), r=(li, {"D": 1}))
    ro, bl = avec(caoutchouc, "#9f2a20", 7093), avec(caoutchouc, "#1d1f21", 7094)
    with o.si_ferme():
        for x, p in ((15.6, ro), (16.6, bl)): fil(o, [(x, 8.2, 8.2), (x + 0.2, 8.6, z1 + 0.15), (x + 0.5, 4.6, z1 + 0.55), (x + 0.2, 2.4, z1 + 0.9)], 0.24, p, 4, 3); o.boite((x - 0.2, 0.9, z1 + 0.6), (x + 0.6, 2.5, z1 + 1.2), p, "agdb", D=4.4)
