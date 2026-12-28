"""Conteneurs de butin refaits, T6 : haute sécurité, armes, banque et transmissions (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_14" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_14", _Path(__file__).resolve().parent / "conteneurs_14.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_14"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_14"]).items() if not k.startswith("_")})


def grille(coul="#7b8184", pas=1.05, fil_=0.13, cadre=0.45, g=1):
    """Grillage soudé dans son cadre, découpé."""
    m_ = avec(acier, coul, 9200 + g, "s", 0.35)
    def f(T): m_(T); m = np.minimum(np.abs((T.s / pas) % 1 - 0.5), np.abs((T.t / pas) % 1 - 0.5)) * pas - fil_; b = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.c *= (0.85 + 0.3 * bruit3(T.P, 0.8, 9201 + g, 2))[..., None]; T.a = np.where((m > 0) & (b > cadre), 0.0, 1.0); T.h += 0.3 * (b < cadre)
    return f


def sac_fonds(o, texte="FONDS", h=6.4, r=2.7, g=0, scelle=True):
    """Sac de banque en toile, col noué et scellé rouge ; centre au sol."""
    N = 7; t = lambda T: (toile_jute(T, "#8a8462", 9211 + g), T.c.__imul__((0.86 + 0.26 * bruit3(T.P, 0.5, 9212 + g, 3))[..., None]), T.crasse(0.16, 9213 + g))
    with o.piece("sacf%d" % g):
        A_ = [ovale(0, y, 0, a, a * 0.92, N, 0.5, 0.15) for y, a in ((h, r * 0.42), (h - 0.9, r * 0.28), (h * 0.44, r * 1.03), (0.03, r * 0.94))]; o.gaine(A_, t, D=4); o.bouchon(A_[0][::-1], lambda T: (t(T), T.c.__imul__(0.6)), D=4)
        def pan_(T): vide(T); decoupe(T, avec(tissu, "#a8a182", 9218, 0.04, 0.08, 0.1), T.rect(0.05, 0.05, T.w - 0.05, T.h_ - 0.05, 0.15)); T.couture([(0.2, 0.2), (T.w - 0.2, 0.2), (T.w - 0.2, T.h_ - 0.2), (0.2, T.h_ - 0.2)], "#5d583f", ferme=True); poch(T, texte, T.w / 2, T.h_ / 2, 1.2, "#2b2d22", T.w - 0.7, 1.0)
        c = r * 0.95; ajouree(o.plan([(-r * 0.58, h * 0.43, c + 0.08), (r * 0.58, h * 0.43, c + 0.08), (r * 0.58, h * 0.14, c * 0.97 + 0.08), (-r * 0.58, h * 0.14, c * 0.97 + 0.08)], pan_, D=5.6, ao=0.2)) if texte else None
        if scelle: o.boite((-0.35, h - 1.5, r * 0.26), (0.35, h - 0.7, r * 0.26 + 0.35), avec(uni("#a5281e")), "agdh", D=5)


# ------------------------------------------------------------------------------------------------ conteneur sécurisé
@meuble("t6_conteneur_securise", (1, 1, 1), matiere="metal")
def t6_conteneur_securise(o):
    """Petit conteneur blindé : portes rouges à barres de verrouillage, tôle ondulée, coins d'acier, bandes de danger, clavier."""
    n = lambda T: blinde(T, "#2c3033", 11, 0.5); r = lambda T: blinde(T, "#8a2a22", 12, 0.6); x0, x1, z0, z1, H = 0.8, 15.2, 0.6, 14.4, 13.0
    def cote(T): r(T); k = T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9); q = np.abs((T.s / 1.5) % 1 - 0.5); T.h += np.where(k < 0, 0.7 * lisse(0.18, 0.32, q), 0); T.c *= np.where(k < 0, 0.72 + 0.42 * lisse(0.16, 0.34, q), 1.0)[..., None]; T.mettre(-k, "#2c3033", 1, haut=0.4); coins_acier(T, 1.2, "#5d6365")
    c = (cote, {"D": 3.4}); o.boite((x0, 0, z0), (x1, H, z1), None, "", g=c, d=c, h=(lambda T: (n(T), [T.mettre(np.abs(T.t - T.h_ * q) - 0.5, "#3a3f43", 1, haut=0.35, rond=0.2) for q in (0.2, 0.4, 0.6, 0.8)], coins_acier(T, 1.2, "#5d6365"), poussiere(T, 0.22, 9221)), {"D": 3.4}))
    def av(T):
        n(T); [(T.mettre(T.rect(a, 1.0, b, T.h_ - 1.9), "#8a2a22", 1, haut=0.3, rond=0.12), T.mettre(np.abs(T.rect(a + 0.4, 1.4, b - 0.4, T.h_ - 2.3)) - 0.07, "#4a1512", 0.8)) for a, b in ((0.9, T.w / 2 - 0.12), (T.w / 2 + 0.12, T.w - 0.9))]; T.crasse(0.16, 9222); bandes_dgr(T, 0.9, T.h_ - 1.7, T.w - 0.9, T.h_ - 0.6); coins_acier(T, 1.2, "#5d6365"); T.mettre(T.rect(1.6, 2.4, 3.0, 3.8, 0.05), "#ddd8c6", 1); lignes(T, 1.75, 2.6, 2.9, 3.7, 0.36, ENCRE, 0.85, 3, 0.13, 0); T.texte("14", T.w * 0.63, 3.1, 1.6, "#d6d0c0", force=0.9)
    o.plan([(x0, H, z1), (x1, H, z1), (x1, 0, z1), (x0, 0, z1)], av, D=5)
    ac = avec(acier, "#9da2a4", 9223, "t", 0.45); fo = avec(peinture, "#4d5254", 9224, 0.3, 0.12)
    for x in (4.4, 6.9, 9.3, 11.7): o.boite((x - 0.22, 1.3, z1 + 0.25), (x + 0.22, H - 0.6, z1 + 0.7), ac, "agd", D=4, cle="barre"); [o.boite((x - 0.5, y, z1), (x + 0.5, y + 0.6, z1 + 0.8), fo, "agdhb", D=4, cle="bride") for y in (1.9, H - 1.8)]
    for x, s in ((6.9, -1), (9.3, 1)): o.boite((min(x, x + s * 2.0), 5.6, z1 + 0.7), (max(x, x + s * 2.0), 6.2, z1 + 1.1), ac, "agdhb", D=4, cle="poignee")
    with o.place(13.3, 5.6, z1): o.boite((-0.8, 0, 0), (0.8, 3.0, 0.6), fo, "gdhb", D=4, a=(lambda T: (T.fond("#17191a"), digicode(T, T.w / 2, T.h_ / 2, 1.5, 2.8, "", "#c9402c"), T.mettre(T.rect(0.3, 0.3, T.w - 0.3, 0.8), "#c9402c", 1)), {"D": 7}))


# ------------------------------------------------------------------------------------------------ drone
@ouvrable("t6_valise_drone", (2, 1, 1), matiere="metal")
def t6_valise_drone(o):
    """Longue valise ouverte : drone de reconnaissance à quatre rotors, télécommande, hélices et batteries dans la mousse."""
    n = lambda T: (noir_p(T), T.ombre_bord(0.1, 0.35)); g_ = avec(plastique, "#6d7364", 9231, 0.3, 0.4); no = avec(plastique, "#1d2022", 9232, 0.4)
    def cote(T): n(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.5, 1.4, T.w / 2 + 1.5, 2.7, 0.4)) - 0.22, "#4d5254", 1, haut=0.4, rond=0.12)
    def dv(T): n(T); [T.mettre(np.abs(T.s - T.w * q) - 0.4, "#2f3438", 1, haut=0.3, rond=0.15) for q in (0.05, 0.35, 0.65, 0.95)]; [T.mettre(T.rect(T.w * q - 0.7, 0.0, T.w * q + 0.7, 1.7, 0.1), "#8d9294", 1, haut=0.35, rond=0.12) for q in (0.2, 0.8)]; T.texte("CONFIDENTIEL", T.w / 2, T.h_ * 0.62, 1.45, "#b0382e", force=0.95, etire=0.95)
    def ded(T):
        mousse(T, "#24282a", 1.2); m = T.h_ / 2
        for a, b in ((9.4, 2.0), (17.4, 2.0), (9.4, T.h_ - 2.0), (17.4, T.h_ - 2.0)): creuse(T, T.disque(a, b, 1.7))
        creuse(T, T.rect(10.6, m - 1.3, 16.2, m + 1.3, 0.5)); d = T.rect(20.6, 1.0, 26.6, 4.4, 0.4); creuse(T, d); T.mettre(d, "#3b4043", 1, haut=0.5, rond=0.4); T.mettre(T.rect(22.2, 1.4, 25.0, 3.0, 0.1), "#1a2b26", 1, haut=0.45); [(T.mettre(T.disque(x, 3.4, 0.5), "#17191a", 1, haut=0.7, rond=0.2)) for x in (21.4, 25.8)]
        for i in range(3): d = T.rect(20.8 + 2.0 * i, 5.2, 22.4 + 2.0 * i, 7.4, 0.15); creuse(T, d); T.mettre(d, "#5d6444", 1, haut=0.4, rond=0.2); T.mettre(T.rect(21.0 + 2.0 * i, 5.4, 22.2 + 2.0 * i, 6.0), "#c9a22c", 1)
        for i in range(3): d = T.trait(1.0, 1.6 + 2.2 * i, 6.4, 1.2 + 2.6 * i, 0.55); creuse(T, d); T.mettre(d, "#8d9294", 1, haut=0.4, rond=0.2)
    with o.place(15.6, 0, 6.6): coffre(o, 29.4, 5.4, 9.2, cote, ded, 1.0, 1.0, 97, dv, lambda T: mousse(T, "#2b2f32", 1.5), n, 0.5, 3.2, 4.4)
    # drone posé dans la mousse
    with o.si_ferme(), o.place(14.6, 4.7, 6.6):
        o.coussin((-2.6, 0, -1.2), (2.6, 1.8, 1.2), g_, 0.5, "agdr", D=4.4, a=lambda T: (g_(T), T.mettre(T.disque(T.w / 2, T.h_ * 0.55, 0.45), "#17191a", 1, haut=0.3), T.mettre(T.disque(T.w / 2, T.h_ * 0.55, 0.26), "#4f7486", 1)))
        for sx in (-1, 1):
            for sz in (-1, 1): x, z = sx * 4.4, sz * 2.7; o.barre((sx * 1.8, 1.0, sz * 0.8), (x, 1.2, z), 0.5, 0.4, g_, "ahrb", D=4, cle="bras%d" % (sx * sz)); o.boite((x - 0.45, 0.9, z - 0.45), (x + 0.45, 1.9, z + 0.45), no, "agdh", D=4, cle="moteur"); ajouree(o.plan([(x - 2.4, 2.05, z - 0.6), (x + 2.4, 2.05, z - 0.6), (x + 2.4, 2.05, z + 0.6), (x - 2.4, 2.05, z + 0.6)], lambda T: (vide(T), decoupe(T, avec(plastique, "#b9bcbe", 9236, 0.4), np.abs(T.t - T.h_ / 2 - 0.16 * np.sin((T.s - T.w / 2) * 1.4)) - 0.34 + 0.05 * np.abs(T.s - T.w / 2)), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.3), "#33383a", 1)), "helice", 5, double=True, ao=0.2))
    with o.place(5.4, 0, 13.6, ry=-18): o.boite((-1.5, 0, -1.0), (1.5, 1.6, 1.0), avec(peinture, "#5d6444", 9235, 0.3, 0.15), "agd", D=4.4, h=(lambda T: (peinture(T, "#5d6444", 9235, 0.3, 0.15), T.mettre(T.rect(0.4, 0.4, T.w - 0.4, 1.0), "#c9a22c", 1), voyant(T, T.w - 0.7, 1.5, 0.18, "#58d060")), {"D": 6}))


# ------------------------------------------------------------------------------------------------ pupitre de lancement
@meuble("t6_pupitre_lancement", (2, 2, 1), matiere="metal")
def t6_pupitre_lancement(o):
    """Pupitre de lancement : écrans et cadrans, rangées de boutons, cache rouge levé sur l'interrupteur, clé, téléphone."""
    v = lambda T: blinde(T, "#4d5a50", 13, 0.45); x0, x1, z0, H, B = 1.0, 31.0, 0.6, 21.2, 11.0
    # flancs : profil du pupitre
    for x, s in ((x0, -1), (x1, 1)):
        for i, P_ in enumerate(([(z0, H), (4.2, H), (4.8, 14.6), (z0, 14.6)], [(z0, 14.6), (4.8, 14.6), (4.8, 0), (z0, 0)], [(4.8, 14.6), (11.4, B), (11.4, 0), (4.8, 0)])): V = [(x, y_, z) for z, y_ in P_]; q = np.array(V if s < 0 else [V[1], V[0], V[3], V[2]], float); f = o.plan(q, v, ("flanc", s, i), 2.8); f.exact = q
    L = x1 - x0
    def ecrans(T):
        v(T); T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.4, 0.1)) - 0.08, "#23302a", 0.9)
        for i, x in enumerate((1.2, 10.8, 20.4)):
            d = T.rect(x, 0.9, x + 8.4, T.h_ - 0.9, 0.3); T.mettre(d, "#1a1d1f", 1, haut=0.2, rond=0.15); e = d + 0.45; T.mettre(e, "#0f1a14", 1, haut=-0.1); y = T.h_ / 2
            if i == 0: [T.mettre(np.maximum(e + 0.1, np.abs(T.disque(x + 4.2, y, q)) - 0.05), "#4f9a5a", 0.9) for q in (0.8, 1.6, 2.3)]; T.mettre(np.maximum(e + 0.1, T.trait(x + 4.2, y, x + 6.2, y - 1.3) - 0.07), "#8fd08a", 1); [T.mettre(T.disque(x + a, y + b, 0.18), "#c9402c", 1) for a, b in ((5.6, 0.7), (2.7, -0.5))]
            if i == 1: T.texte("PRÊT", x + 4.2, y - 0.5, 1.6, "#8fd08a", force=1.0); T.texte("00:00", x + 4.2, y + 1.3, 1.1, "#c9a22c", force=1.0)
            if i == 2: q = bruit3(P3((T.s - x) * 0.4, T.t * 0.4, 2.2), 1, 9241, 3); T.mettre(np.maximum(e + 0.1, np.abs(q - 0.5) - 0.012), "#4f9a5a", 0.95); T.mettre(np.maximum(e + 0.1, np.abs(q - 0.6) - 0.010), "#3a6d44", 0.95); T.mettre(np.maximum(e + 0.1, np.abs(np.hypot(T.s - x - 5.4, T.t - y + 0.2) - 0.55) - 0.08), "#c9402c", 1); T.mettre(np.maximum(e + 0.1, ligne_souple(T, [(x + 1.0, y + 1.5), (x + 3.0, y - 0.6), (x + 5.4, y - 0.2)]) - 0.06), "#8fd08a", 1)
    o.plan([(x0, H, 4.2), (x1, H, 4.2), (x1, 14.6, 4.8), (x0, 14.6, 4.8)], ecrans, D=4.4); o.plan([(x0, H, z0), (x1, H, z0), (x1, H, 4.2), (x0, H, 4.2)], lambda T: (v(T), poussiere(T, 0.22, 9242)), D=2.4)
    def pup(T):
        v(T); T.mettre(T.rect(0.6, 0.5, T.w - 0.6, T.h_ - 0.5, 0.1), "#8d918a", 1, haut=0.1); T.crasse(0.14, 9243)
        for i in range(9):
            for j in range(3): c_ = ("#a5281e", "#c9a22c", "#ddd8c6", "#3f8a5a", "#2f4d78")[(i * 2 + j * 3) % 5]; x, y = 1.6 + 1.05 * i, 1.4 + 1.25 * j; T.mettre(T.rect(x - 0.38, y - 0.38, x + 0.38, y + 0.38, 0.08), c_, 1, haut=0.5, rond=0.2)
        lignes(T, 1.2, 5.2, 10.4, T.h_ - 0.8, 0.5, ENCRE, 0.8, 7, 0.15, 0); [cadran(T, 12.4 + 1.9 * i, 1.7, 0.78, 0.3 + 0.2 * i) for i in range(3)]; [T.mettre(T.rect(12.0 + 1.0 * i, 3.4, 12.5 + 1.0 * i, 5.6, 0.1), "#17191a", 1, haut=-0.2) for i in range(5)]; [T.mettre(T.rect(11.85 + 1.0 * i, 3.7 + 0.28 * ((i * 3) % 5), 12.65 + 1.0 * i, 4.15 + 0.28 * ((i * 3) % 5), 0.05), "#c9402c" if i == 2 else "#33383a", 1, haut=0.6, rond=0.1) for i in range(5)]
        bandes_dgr(T, 18.6, 0.8, 23.2, T.h_ - 0.8); T.mettre(T.rect(19.0, 1.2, 22.8, T.h_ - 1.2), "#33383a", 1, haut=0.1); T.texte("FEU", 20.9, T.h_ - 1.9, 0.95, "#ddd8c6", force=1.0); T.mettre(T.disque(25.9, 1.9, 0.8), "#a48c4e", 1, haut=0.4, rond=0.15); T.mettre(T.rect(25.75, 1.2, 26.05, 2.6), "#17191a", 1); T.texte("CLÉ", 25.9, 3.6, 1.05, ENCRE, force=1.0)
    q = [(x0, 14.6, 4.8), (x1, 14.6, 4.8), (x1, B, 11.4), (x0, B, 11.4)]; o.plan(q, pup, D=5)
    def bas(T): v(T); [(T.mettre(np.abs(T.rect(a, 1.0, a + 8.8, T.h_ - 1.4, 0.2)) - 0.12, "#23302a", 0.9, haut=-0.25), T.mettre(T.rect(a + 7.4, T.h_ * 0.42, a + 8.0, T.h_ * 0.58, 0.1), "#8d9294", 1, haut=0.4)) for a in (0.9, 10.6, 20.3)]; T.texte("SILO 3", 14.1, T.h_ * 0.46, 1.6, "#c9a53c", force=0.95); persiennes(T, 21.8, 2.0, 27.2, T.h_ - 2.6, 0.75); T.mettre(T.h_ - T.t - 0.8, "#17191a", 0.95)
    o.plan([(x0, B, 11.4), (x1, B, 11.4), (x1, 0, 11.4), (x0, 0, 11.4)], bas, D=3.6)
    # cache rouge levé, interrupteur, combiné
    R = np.arctan2(14.6 - B, 11.4 - 4.8)
    with o.place(21.9, 13.05, 7.65, rx=math.degrees(R)):
        o.boite((-0.35, 0, -0.35), (0.35, 0.9, 0.35), avec(acier, "#a9adae", 9245, "t", 0.5), "agdhr", D=5)
        with o.place(0, 0.1, -0.9, rx=-105): o.boite((-1.1, 0, 0), (1.1, 0.9, 1.9), avec(peinture, "#a5281e", 9246, 0.2, 0.1), "agdhb", D=4.6)
    with o.place(28.0, 12.6, 8.5, ry=6, rx=math.degrees(R)): MI.combine(o)
    fil(o, [(29.8, 12.5, 9.4), (30.2, 10.6, 11.9), (29.6, 8.6, 11.8), (30.0, 7.4, 11.5)], 0.13, avec(uni("#17191a")), 3, 2.4)


# ------------------------------------------------------------------------------------------------ râtelier mural
@meuble("t6_ratelier_mural", (2, 2, 1), matiere="metal")
def t6_ratelier_mural(o):
    """Râtelier mural d'acier : fusils debout, un emplacement vide, barre de verrouillage forcée qui pend, étagère de chargeurs."""
    n = lambda T: blinde(T, "#33383c", 14, 0.45); r = avec(peinture, "#8a2a22", 9251, 0.55, 0.15); x0, x1, y0, y1 = 1.0, 31.0, 1.6, 24.0
    def fo(T):
        n(T); T.mettre(np.maximum(np.hypot((T.s / 1.6) % 1 - 0.5, (T.t / 1.6) % 1 - 0.5) * 1.6 - 0.16, 1.6 - T.t), "#17191a", 0.8, haut=-0.2); e = T.w / 5; [T.mettre(T.rect(e * i + e / 2 - 0.9, T.h_ - 2.0, e * i + e / 2 + 0.9, T.h_ - 0.9, 0.05), "#ddd8c6", 1) for i in range(5)]; [T.texte("%02d" % (i + 1), e * i + e / 2, T.h_ - 1.42, 0.85, ENCRE, force=1.0) for i in range(5)]
        T.c *= (1 - 0.25 * lisse(0.6, 0.0, np.abs((T.s / e) % 1 - 0.5) * e - 0.6))[..., None]
    o.plan([(x0, y1, 0.2), (x1, y1, 0.2), (x1, y0, 0.2), (x0, y0, 0.2)], fo, D=3.6)
    for x in (x0, x1 - 0.9): o.boite((x, y0, 0), (x + 0.9, y1, 1.0), r, "agdh", D=2.6, cle="mont")
    o.boite((11.0, 19.8, 0.2), (21.0, 22.4, 0.6), avec(uni("#8d6d1c")), "gdhb", D=3, a=(lambda T: (T.fond("#c9a22c"), T.crasse(0.15, 9253), T.mettre(np.abs(T.rect(0.2, 0.2, T.w - 0.2, T.h_ - 0.2)) - 0.08, ENCRE, 0.9), T.texte("FUSILS", T.w / 2, T.h_ / 2, 1.5, ENCRE, force=1.0)), {"D": 5.6}))
    o.boite((x0 + 0.9, y1 - 0.8, 0), (x1 - 0.9, y1, 1.0), r, "ab", D=2.6, h=(r, {"D": 2.6}))
    o.boite((x0 + 0.4, y0, 0.2), (x1 - 0.4, y0 + 1.0, 4.4), n, "agdb", D=3, h=(lambda T: (n(T), [T.mettre(T.rect(T.w * (0.1 + 0.2 * i) - 1.1, 0.6, T.w * (0.1 + 0.2 * i) + 1.1, 3.0, 0.3), "#101213", 1, haut=-0.3) for i in range(5)]), {"D": 3.6})); o.boite((x0 + 0.9, 14.6, 0.2), (x1 - 0.9, 15.4, 1.5), n, "ahb", D=3)
    for x in (4.0, 9.9, 21.7):
        with o.place(x, y0 + 0.9, 1.7, rx=-5): fusil_militaire(o)
    # barre de verrouillage qui pend
    ac = avec(acier, "#a9adae", 9252, "s", 0.45)
    with o.place(29.0, 15.0, 2.0, rz=-62): o.boite((-13.4, -0.4, 0), (0.6, 0.4, 0.6), ac, "aghb", D=3.4); o.boite((-0.5, -0.8, -0.3), (0.9, 0.8, 0.8), r, "agdhb", D=4)
    with o.place(15.9, y0 + 1.0, 2.2, ry=8): boite_mun(o, "5.56")
    with o.place(27.0, y0 + 1.0, 2.6, ry=74): MI.chargeur(o)


# ------------------------------------------------------------------------------------------------ valise diplomatique
@meuble("t6_valise_diplomatique", (1, 1, 1), matiere="tissu")
def t6_valise_diplomatique(o):
    """Sacoche de courrier scellée, sangles de cuir et plombs, posée sur une mallette noire ; étiquette et cachet de cire."""
    n = lambda T: blinde(T, "#26292c", 15, 0.4); t = lambda T: (toile_jute(T, "#6f7156", 9261), T.crasse(0.18, 9262), T.ombre_bord(0.12, 0.35)); cu = "#4a2c1b"
    def dv(T): n(T); T.mettre(np.abs(T.t - T.h_ * 0.36) - 0.09, "#0c0d0e", 0.95, haut=-0.2); [T.mettre(T.rect(x - 0.7, T.h_ * 0.16, x + 0.7, T.h_ * 0.58, 0.1), "#b99a4e", 1, haut=0.4, rond=0.12) for x in (2.2, T.w - 2.2)]; T.mettre(np.abs(T.rect(T.w / 2 - 1.6, T.h_ * 0.42, T.w / 2 + 1.6, T.h_ * 0.86, 0.3)) - 0.22, "#101213", 1, haut=0.5, rond=0.12)
    with o.place(7.8, 0, 6.0, ry=2): c = (n, {"D": 3.6}); o.boite((-5.6, 0, -3.8), (5.6, 2.6, 3.8), None, "", a=(dv, {"D": 5}), g=c, d=c, h=(n, {"D": 3.2}))
    def corps(T): t(T); [sangle_(T, np.abs(T.s - T.w * q) - 0.5, cu) for q in (0.22, 0.78)] if T.w > 6 else None
    def av(T):
        corps(T)
        if T.h_ < 2.5: return
        [boucle_(T, T.w * q, T.h_ * 0.36, 0.75, 0.6) for q in (0.22, 0.78)]
    with o.place(7.8, 2.6, 5.8, ry=-3): o.coussin((-4.8, 0, -2.9), (4.8, 5.2, 2.9), corps, 1.1, "agdr", D=4, a=av)
    def eti(T): vide(T); decoupe(T, uni("#ddd8c6"), T.rect(0.05, 0.05, T.w - 0.05, T.h_ - 0.05, 0.1)); T.mettre(T.rect(0.05, 0.05, T.w - 0.05, 1.35, 0.1), "#2f4a5e", 1); poch(T, "COURRIER", T.w / 2, 0.76, 0.95, "#e6e6de", T.w - 0.5, 1.0); lignes(T, 0.4, 1.65, T.w * 0.56, T.h_ - 0.3, 0.42, ENCRE, 0.85, 3, 0.14, 0); T.mettre(T.disque(T.w * 0.80, T.h_ * 0.70, 0.55), "#8a1f1a", 1, haut=0.4, rond=0.35); T.mettre(np.abs(T.disque(T.w * 0.80, T.h_ * 0.70, 0.3)) - 0.07, "#5a120f", 0.9)
    with o.place(7.8, 2.6, 5.8, ry=-3): ajouree(o.plan([(-2.7, 3.9, 2.97), (2.7, 3.9, 2.97), (2.7, 0.9, 2.97), (-2.7, 0.9, 2.97)], eti, D=6.4, ao=0.2))
    o.boite((6.6, 7.7, 5.0), (9.0, 8.7, 6.4), avec(cuir, cu, 9263), "agdhr", D=4)
    ac = avec(acier, "#8d9294", 9264, "s", 0.45)
    for x in (4.9, 10.5): fil(o, [(x, 6.6, 8.75), (x + 0.3, 5.3, 9.05)], 0.09, avec(uni("#b9bcbe")), 3, 3); o.cylindre((x + 0.3, 4.8, 8.85), (0, 0, 1), [(0.55, 0.35), (0.55, 0)], 6, ac, haut=ac, D=5, plein=False, avant=(0, -1, 0), cle="plomb")


# ------------------------------------------------------------------------------------------------ coffre à munitions blindé
@ouvrable("t6_coffre_munitions_blinde", (2, 1, 1), matiere="metal")
def t6_coffre_munitions_blinde(o):
    """Grand coffre blindé rouge sombre ouvert : bandes de 12,7, chargeurs, grenades rangées ; boîte posée sur le bord."""
    r = lambda T: blinde(T, "#7d2620", 16, 0.6)
    def cote(T): r(T); coins_acier(T, 1.2, "#5d6365"); T.mettre(np.abs(T.rect(T.w / 2 - 1.7, 2.4, T.w / 2 + 1.7, 3.8, 0.4)) - 0.24, "#17191a", 1, haut=0.45, rond=0.12)
    def dv(T): r(T); [T.mettre(np.abs(T.s - T.w * q) - 0.6, "#8f3a32", 1, haut=0.35, rond=0.2) for q in (0.27, 0.50, 0.73)]; [T.mettre(T.rect(T.w * q - 0.8, 0.0, T.w * q + 0.8, 2.4, 0.1), "#8d9294", 1, haut=0.4, rond=0.12) for q in (0.15, 0.85)]; T.mettre(T.rect(T.w * 0.33, T.h_ * 0.30, T.w * 0.67, T.h_ * 0.76, 0.05), "#c9a22c", 1, haut=0.1); poch(T, "MUNITIONS", T.w / 2, T.h_ * 0.53, 1.8, ENCRE, T.w * 0.34 - 0.9, 1.0); coins_acier(T, 1.2, "#5d6365")
    def ded(T):
        T.fond("#14110d"); n = 11
        for i in range(n):
            x = 0.7 + 0.82 * i; T.mettre(T.rect(x - 0.31, 0.6, x + 0.31, 4.9, 0.05), LAITON_C, 1, haut=0.45, rond=0.3, brillant=0.5); T.mettre(T.poly([(x - 0.25, 4.9), (x - 0.06, 6.8), (x + 0.06, 6.8), (x + 0.25, 4.9)]), CUIVRE_C, 1, haut=0.4, rond=0.2); T.mettre(T.rect(x - 0.38, 2.4, x + 0.38, 3.0), "#2c2f2c", 1, haut=0.55)
        for i in range(5): x = 10.4 + 1.5 * i; T.mettre(T.rect(x, 0.6, x + 1.25, 7.0, 0.12), "#33383a", 1, haut=0.5, rond=0.2, brillant=0.4); [T.mettre(T.rect(x + 0.18, 1.4 + 0.9 * k, x + 1.07, 1.55 + 0.9 * k), "#17191a", 0.8) for k in range(6)]; T.mettre(T.rect(x + 0.2, 0.65, x + 1.05, 1.15), LAITON_C, 1, haut=0.55)
        T.mettre(T.rect(18.3, 0.5, 23.6, 7.1), "#7d6a48", 1)
        for i in range(3):
            for j in range(4): x, y = 19.2 + 1.75 * i, 1.35 + 1.65 * j; T.mettre(T.disque(x, y, 0.80), "#17150f", 1, haut=-0.2); (T.mettre(T.disque(x, y, 0.68), "#59603f", 1, haut=0.5, rond=0.45), T.mettre(T.disque(x, y, 0.27), "#8d9294", 1, haut=0.7), T.mettre(T.trait(x, y, x + 0.7, y + 0.25, 0.24), "#a5a98d", 1, haut=0.75)) if (i, j) != (1, 2) else None
        for j in range(3): T.mettre(T.rect(24.4, 0.6 + 2.2 * j, 27.8, 2.6 + 2.2 * j, 0.05), "#a08a5c", 1, haut=0.4, rond=0.1); T.mettre(T.rect(24.4, 1.2 + 2.2 * j, 27.8, 1.9 + 2.2 * j), "#4a5a3c", 0.95)
        T.ombre_bord(0.3, 0.7)
    def cv(T): r(T); T.c *= 0.8; T.mettre(np.abs(T.rect(1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.2)) - 0.14, "#3f1210", 0.9, haut=-0.25); T.mettre(T.rect(3.0, 2.0, 9.0, T.h_ - 2.0, 0.05), "#ddd8c6", 1); T.mettre(T.rect(3.0, 2.0, 9.0, 3.0), "#a5281e", 1); lignes(T, 3.5, 3.5, 8.5, T.h_ - 2.4, 0.6, ENCRE, 0.85, 6, 0.18, 0); [T.mettre(np.abs(T.s - T.w * q) - 0.6, "#8f3a32", 1, haut=0.35, rond=0.2) for q in (0.45, 0.72, 0.94)]
    with o.place(16.0, 0, 6.6): coffre(o, 29.6, 6.8, 8.8, cote, ded, 0.9, 1.0, 95, dv, cv, r, 0.6, 3.2, 4.4)
    with o.si_ferme(), o.place(25.4, 6.4, 6.6, ry=-12): boite_mun(o, "7.62")
    with o.place(9.4, 0, 12.6, ry=8): MI.bande(o, 9.4)


# ------------------------------------------------------------------------------------------------ chariot d'urgence
@meuble("t6_chariot_urgence", (1, 2, 1), matiere="metal")
def t6_chariot_urgence(o):
    """Chariot d'urgence rouge : défibrillateur et palettes, tiroir ouvert sur les ampoules, bouteille d'oxygène au flanc."""
    r = lambda T: (peinture(T, "#9a2f26", 9281, 0.4, 0.18), T.ombre_bord(0.10, 0.35)); b = lambda T: (peinture(T, "#cfd0c6", 9282, 0.3, 0.2), T.ombre_bord(0.1, 0.35)); x0, x1, z0, z1, H = 2.4, 13.4, 1.4, 10.6, 14.8
    def av(T):
        r(T); h = T.h_ / 5
        for i in range(5):
            if i == 3: T.mettre(T.rect(0.3, h * i + 0.15, T.w - 0.3, h * (i + 1) - 0.1), "#17100e", 1, haut=-0.6); continue
            T.mettre(np.abs(T.rect(0.35, h * i + 0.2, T.w - 0.35, h * (i + 1) - 0.12, 0.1)) - 0.09, "#4a1512", 0.9, haut=-0.2); T.mettre(T.rect(T.w / 2 - 1.7, h * i + 1.35, T.w / 2 + 1.7, h * i + 1.9, 0.1), "#c9cdcd", 1, haut=0.4, rond=0.12); T.mettre(T.rect(0.8, h * i + 0.7, 2.6, h * i + 1.5), "#e0ddd0", 0.95)
        T.mettre(T.rect(T.w - 3.0, 0.35, T.w - 0.7, 2.5, 0.1), "#2c6a48", 1, haut=0.3); T.mettre(T.croix(T.w - 1.85, 1.42, 0.78, 0.46), "#e6e8e0", 1, haut=0.35)
    c = (r, {"D": 3.6}); o.boite((x0, 1.6, z0), (x1, H, z1), None, "", a=(av, {"D": 5}), g=c, d=c); o.boite((x0 - 0.4, H, z0 - 0.4), (x1 + 0.4, H + 0.7, z1 + 0.5), b, "agd", D=3.6, h=(lambda T: (b(T), poussiere(T, 0.15, 9283)), {"D": 3.6}))
    for x in (x0 + 0.9, x1 - 0.9):
        for z in (z0 + 1.0, z1 - 1.0):
            with o.place(x, 0.85, z): o.cylindre((-0.35, 0, 0), (1, 0, 0), [(0.85, 0.7), (0.85, 0)], 6, avec(caoutchouc, "#1d1f21", 9284), haut=avec(uni("#8d9294")), bas=avec(uni("#8d9294")), D=3, plein=False, cle="roul")
    h = (H - 1.6) / 5
    with o.place((x0 + x1) / 2, H - h * 4 + 0.15, z1): o.boite((-5.1, 0, 0), (5.1, 2.0, 3.6), r, "gd", D=3.4, a=(lambda T: (r(T), T.mettre(T.rect(T.w / 2 - 1.7, 0.75, T.w / 2 + 1.7, 1.3, 0.1), "#c9cdcd", 1, haut=0.4, rond=0.12)), {"D": 4.6})); bord_ouvert(o, -5.1, 5.1, 0, 3.6, 2.0, r, 0.3, 3.6); o.plan([(-4.8, 1.3, 0.1), (4.8, 1.3, 0.1), (4.8, 1.3, 3.3), (-4.8, 1.3, 3.3)], lambda T: (T.fond("#d6d6cb"), [T.mettre(np.abs(T.s - T.w * q) - 0.1, "#8d9294", 1, haut=0.5) for q in (0.33, 0.66)], [T.mettre(T.rect(0.3 + 0.5 * i, 0.4, 0.62 + 0.5 * i, 2.6, 0.1), ("#8a5a2a", "#3f7f9f", "#e6e6de")[i % 3], 1, haut=0.4, rond=0.2) for i in range(5)], [rouleaux_bande(T, 4.1 + 1.2 * (i % 2), 0.9 + 1.3 * (i // 2), 0.55) for i in range(4)], T.mettre(T.rect(6.7, 0.5, 9.2, 2.7, 0.1), "#3f6f9f", 1, haut=0.4), T.mettre(T.rect(6.9, 0.8, 9.0, 1.4), "#e6e6de", 1), T.ombre_bord(0.3, 0.4)), D=5.4, ao=0.5)
    j = lambda T: (plastique(T, "#c49a22", 9285, 0.3, 0.4), T.ombre_bord(0.12, 0.35)); n = avec(plastique, "#1d2022", 9286, 0.35)
    with o.place(5.8, H + 0.7, 5.6, ry=6): o.boite((-2.6, 0, -2.2), (2.6, 3.2, 2.2), j, "gdr", D=4, h=(j, {"D": 4}), a=(lambda T: (j(T), T.mettre(T.rect(0.5, 0.5, 3.4, 2.7, 0.1), "#0f1a16", 1), T.mettre(np.maximum(T.rect(0.6, 0.6, 3.3, 2.6), ligne_souple(T, [(0.6, 1.6), (1.3, 1.6), (1.6, 0.8), (1.9, 2.4), (2.2, 1.6), (3.3, 1.6)], 3) - 0.08), "#8fd08a", 1), [T.mettre(T.disque(4.3, 0.8 + 0.8 * i, 0.3), c_, 1, haut=0.4) for i, c_ in enumerate(("#58d060", "#c9a22c", "#a5281e"))]), {"D": 6})); o.boite((-1.6, 3.2, -0.3), (1.6, 3.9, 0.3), n, "agdhr", D=4)
    for x, z, a in ((10.4, 4.6, 10), (11.2, 7.6, -30)):
        with o.place(x, H + 0.7, z, ry=a), o.piece("palette"): o.boite((-0.9, 0, -0.7), (0.9, 0.5, 0.7), n, "agdh", D=4.4); o.boite((-0.7, 0.5, -0.3), (0.7, 1.2, 0.3), avec(plastique, "#a5382b", 9287, 0.3), "agdh", D=4.4)
    fil(o, [(8.2, H + 1.6, 6.4), (9.4, H + 0.9, 8.4), (10.6, H + 0.9, 7.8)], 0.13, n, 3, 2.4); fil(o, [(8.2, H + 2.0, 5.2), (9.0, H + 0.9, 3.4), (10.0, H + 0.9, 4.2)], 0.13, n, 3, 2.4)
    ox = lambda T: (peinture(T, "#3f7f5a", 9288, 0.3, 0.12), T.mettre(np.abs(T.t - T.h_ * 0.4) - 1.0, "#ddd8c6", 1) if T.h_ > 4 else None); o.cylindre((14.6, 2.4, 5.2), (0, 1, 0), [(0.5, 9.2), (1.2, 8.2), (1.2, 0)], 7, ox, D=3.6); o.cylindre((14.6, 11.6, 5.2), (0, 1, 0), [(0.4, 1.4), (0.4, 0)], 5, avec(acier, "#a48c4e", 9289, "t", 0.5), haut=LAITON, D=4, plein=False); [o.boite((13.4, y, 3.9), (15.9, y + 0.5, 6.5), avec(uni("#4d5254")), "agdh", D=2.6, cle="collier") for y in (3.6, 8.6)]


# ------------------------------------------------------------------------------------------------ armoire à clés
@meuble("t6_armoire_cles", (1, 2, 1), matiere="metal")
def t6_armoire_cles(o):
    """Armoire à clés murale ouverte : rangées de clés à étiquettes de couleur, quelques crochets vides, registre."""
    n = lambda T: blinde(T, "#33383c", 17, 0.4); x0, x1, y0, y1, p = 2.4, 13.2, 8.2, 21.8, 2.6; c = (n, {"D": 3.6}); o.boite((x0, y0, 0), (x1, y1, p), None, "", g=c, d=(n, {"D": 3.6}), h=(n, {"D": 3.6}), b=(n, {"D": 3}))
    m, k = (x0 + x1) / 2, (y0 + y1) / 2
    with o.place(m, k, p, rx=90): bord_ouvert(o, x0 - m, x1 - m, y0 - k, y1 - k, 0, n, 0.5, 4)
    cavite(o, x0 + 0.5, y0 + 0.5, 0.9, x1 - 0.5, y1 - 0.5, p, assombri(n, 0.6), "gdhb", 2.6, 0.5)
    def cles(T):
        T.fond("#8d918a"); T.crasse(0.15, 9291); T.ombre_bord(0.25, 0.5); r = np.random.default_rng(6); C = ("#a5281e", "#2f5a8f", "#c9a22c", "#3f8a5a", "#ddd8c6"); T.mettre(T.rect(T.w / 2 - 2.6, 0.3, T.w / 2 + 2.6, 1.5, 0.05), "#ddd8c6", 1); T.texte("CLÉS", T.w / 2, 0.92, 0.9, ENCRE, force=1.0)
        for j in range(4):
            y = 2.3 + 2.55 * j; T.mettre(np.abs(T.t - y) - 0.16, "#5d6365", 1, haut=0.3)
            for i in range(7):
                x = 0.9 + (T.w - 1.8) / 6 * i; T.mettre(T.disque(x, y, 0.16), "#33383a", 1, haut=0.5)
                if r.uniform() < 0.22: continue
                T.c *= (1 - 0.3 * np.exp(-np.maximum(T.rect(x - 0.3, y + 0.2, x + 0.5, y + 1.9), 0) / 0.2) * (T.rect(x - 0.3, y + 0.2, x + 0.5, y + 1.9) > 0))[..., None]; T.mettre(np.abs(T.disque(x, y + 0.42, 0.34)) - 0.11, "#c9b77a" if r.uniform() < 0.5 else "#c3c7c9", 1, haut=0.5, rond=0.1); T.mettre(T.rect(x - 0.11, y + 0.7, x + 0.11, y + 1.9), "#c3c7c9" if i % 2 else "#b99a4e", 1, haut=0.5); T.mettre(T.rect(x + 0.1, y + 1.4, x + 0.34, y + 1.55), "#b99a4e", 1, haut=0.5); T.mettre(T.rect(x + 0.06, y + 0.55, x + 0.66, y + 1.3, 0.05), C[int(r.integers(5))], 1, haut=0.6, rond=0.1)
    o.plan([(x0 + 0.5, y1 - 0.5, 0.9), (x1 - 0.5, y1 - 0.5, 0.9), (x1 - 0.5, y0 + 0.5, 0.9), (x0 + 0.5, y0 + 0.5, 0.9)], cles, D=6.6, ao=0.6)
    W_ = x1 - x0
    def po(T): n(T); T.mettre(np.abs(T.rect(0.7, 0.7, T.w - 0.7, T.h_ - 0.7, 0.2)) - 0.10, "#17191a", 0.9, haut=-0.2); T.mettre(T.rect(T.w - 2.2, T.h_ * 0.42, T.w - 1.0, T.h_ * 0.58, 0.1), "#8d9294", 1, haut=0.4, rond=0.1); T.mettre(T.disque(T.w - 1.6, T.h_ * 0.5, 0.3), "#17191a", 1)
    def pi(T): n(T); T.c *= 1.1; T.mettre(T.rect(1.2, 1.4, T.w - 1.6, T.h_ - 2.0, 0.05), "#ddd8c6", 1); T.mettre(T.rect(1.2, 1.4, T.w - 1.6, 2.4), "#2f5a8f", 1); lignes(T, 1.7, 3.0, T.w - 2.0, T.h_ - 2.6, 0.72, ENCRE, 0.85, 8, 0.2, 0.2)
    with o.place(x1, y0, p + 0.05, ry=102): o.boite((-W_, 0, -0.7), (0, y1 - y0, 0), None, "", a=(pi, {"D": 4.4}), r=(po, {"D": 4}), g=c, h=c, b=c)


# ------------------------------------------------------------------------------------------------ coffre mural
@ouvrable("t6_coffre_mural", (1, 1, 1), matiere="metal")
def t6_coffre_mural(o):
    """Coffre scellé dans son bloc de béton, porte épaisse forcée : dossiers, liasses et lingots ; gravats et pied-de-biche."""
    be = lambda T: (fonte(T, "#8f8b82", 9301, 0), T.grain(0.10, 4, 9302, 3), T.crasse(0.25, 9303, 0.4, 0.6)); n = lambda T: blinde(T, "#2c3034", 18, 0.5); x0, x1, H, p = 0.8, 15.2, 15.6, 3.8; a, d, y0, y1 = 3.0, 13.0, 3.0, 12.6
    c = (be, {"D": 3.6}); o.boite((x0, 0, 0), (x1, H, p), None, "", g=c, d=c, h=(be, {"D": 3.6}))
    def fr(T): be(T); k = T.rect(a - x0, H - y1, d - x0, H - y0); fissure(T, a - x0 - 0.4, H - y1 + 1.0, 9304, 6, 3.4, "#3a3833", 0); T.mettre(k - 0.9, "#8d9294", 1, haut=0.3, rond=0.12); T.mettre(np.abs(k - 0.45) - 0.12, "#3f4447", 0.9); T.a = np.where(k < 0, 0.0, 1.0)
    ajouree(o.plan([(x0, H, p), (x1, H, p), (x1, 0, p), (x0, 0, p)], fr, D=4.4)); it = lambda T: (peinture(T, "#5d6a62", 9305, 0.1, 0.2), T.ombre_bord(0.3, 0.6)); cavite(o, a, y0, 0.6, d, y1, p, it, "gdhb", 2.6, 0.6)
    def fo(T):
        it(T); m = T.h_ / 2; T.mettre(np.abs(T.t - m) - 0.22, "#8d9294", 1, haut=0.6); [(T.mettre(T.rect(0.5 + 0.85 * i, m - 3.3 + 0.25 * (i % 3), 1.25 + 0.85 * i, m - 0.22), ("#8a3a2c", "#b58a4c", "#3f5a4a", "#ddd8c6")[i % 4], 1, haut=0.5, rond=0.15)) for i in range(5)]; T.mettre(T.rect(5.6, m - 1.9, 9.2, m - 0.22, 0.15), "#4a2c19", 1, haut=0.5, rond=0.2); T.mettre(T.rect(7.0, m - 1.3, 7.8, m - 0.8), "#b99a4e", 1, haut=0.6)
        [(T.mettre(T.rect(0.6 + 2.3 * k, T.h_ - 0.95 * (r + 1), 2.7 + 2.3 * k, T.h_ - 0.95 * r - 0.08), "#8f9d78", 1, haut=0.4, rond=0.1), T.mettre(T.rect(1.45 + 2.3 * k, T.h_ - 0.95 * (r + 1), 1.85 + 2.3 * k, T.h_ - 0.95 * r - 0.08), "#d9cfa8", 1, haut=0.45)) for k in range(2) for r in range((3, 2)[k])]; [T.mettre(T.poly([(5.7 + 1.9 * k + 0.9 * (r % 2), T.h_ - 1.0 * (r + 1) + 0.1), (7.1 + 1.9 * k + 0.9 * (r % 2), T.h_ - 1.0 * (r + 1) + 0.1), (7.35 + 1.9 * k + 0.9 * (r % 2), T.h_ - 1.0 * r), (5.45 + 1.9 * k + 0.9 * (r % 2), T.h_ - 1.0 * r)]), "#c39a37", 1, haut=0.5, rond=0.2, brillant=0.7) for r in range(2) for k in range(2 - r)]
    with o.si_ferme(): o.plan([(a, y1, 0.6), (d, y1, 0.6), (d, y0, 0.6), (a, y0, 0.6)], fo, D=6, ao=0.7)
    with o.si_ouvert(): o.plan([(a, y1, 0.6), (d, y1, 0.6), (d, y0, 0.6), (a, y0, 0.6)], lambda T: (it(T), T.c.__imul__(0.8), T.mettre(np.abs(T.t - T.h_ / 2) - 0.22, "#8d9294", 1, haut=0.6)), D=3, ao=0.7)
    def po(T): n(T); T.mettre(np.abs(T.rect(0.7, 0.7, T.w - 0.7, T.h_ - 0.7, 0.2)) - 0.12, "#101213", 0.9, haut=-0.2); cadran(T, T.w * 0.5, T.h_ * 0.36, 1.25, 0.3, "#ddd8c6"); q = T.disque(T.w * 0.5, T.h_ * 0.70, 0); T.mettre(np.minimum(q - 0.6, T.trait(T.w * 0.5, T.h_ * 0.70, T.w * 0.5 + 2.2, T.h_ * 0.70, 0.55)), "#a9adae", 1, haut=0.5, rond=0.15)
    def tr(T): acier(T, "#8d9294", 9306, "s", 0.45); [T.mettre(T.disque(T.w / 2, T.h_ * q, 0.42), "#4d5254", 1, haut=0.6, rond=0.2) for q in (0.2, 0.5, 0.8)]
    with o.place(a - 0.1, y0 + 0.1, p + 0.1, ry=-82): o.boite((0, 0, 0), (d - a, y1 - y0 - 0.2, 1.4), None, "", a=(po, {"D": 4.6}), r=(assombri(n, 1.1), {"D": 3}), d=(tr, {"D": 4.4}), h=(n, {"D": 3.4}), b=(n, {"D": 2.4}))
    ro = avec(peinture, "#9a2c22", 9307, 0.5, 0.2)
    with o.place(11.6, 0.3, 8.6, ry=24): tube(o, (-3.2, 0, 0), (2.4, 0, 0), 0.3, ro, 5, 3.6, "a"); tube(o, (2.4, 0, 0), (3.4, 0.8, 0), 0.3, ro, 5, 3.6, "b")
    for x, z, s, k in ((6.6, 5.6, 0.9, 20), (8.4, 6.6, 0.6, 50), (7.4, 8.4, 0.5, 5), (10.0, 5.4, 0.7, 70)):
        with o.place(x, 0, z, ry=k): o.boite((-s, 0, -s * 0.7), (s, s * 0.9, s * 0.7), be, "agdh", D=4)


# ------------------------------------------------------------------------------------------------ terminal biométrique
@meuble("t6_terminal_biometrique", (1, 2, 1), matiere="metal")
def t6_terminal_biometrique(o):
    """Borne de contrôle : écran fendu, lecteur de main, lecteur de carte ; trappe ouverte sur les fils arrachés."""
    n = lambda T: blinde(T, "#33383c", 19, 0.4); g_ = lambda T: (acier(T, "#8d9294", 9311, "t", 0.35), T.crasse(0.18, 9312), T.ombre_bord(0.12, 0.35)); cx = 8.4
    o.boite((cx - 3.6, 0, 2.6), (cx + 3.6, 0.8, 9.6), n, "agdh", D=3.4)
    def fut(T): g_(T); T.mettre(T.rect(0.8, T.h_ * 0.52, T.w - 0.8, T.h_ - 0.8, 0.05), "#101213", 1, haut=-0.6); [T.mettre(ligne_souple(T, L_) - 0.13, c_, 1, haut=0.2) for c_, L_ in (("#a5281e", [(1.4, T.h_ * 0.56), (2.4, T.h_ * 0.70), (1.6, T.h_ * 0.86)]), ("#2f5a8f", [(2.2, T.h_ * 0.55), (1.6, T.h_ * 0.72), (3.0, T.h_ * 0.88)]), ("#c9a22c", [(3.0, T.h_ * 0.56), (3.2, T.h_ * 0.74), (2.4, T.h_ * 0.84)]))]; T.mettre(T.rect(1.0, T.h_ * 0.88, T.w - 1.0, T.h_ * 0.95), "#2c6a48", 1, haut=0.1); T.mettre(T.rect(1.0, 1.0, T.w - 1.0, 3.0, 0.05), "#c9a22c", 1); T.texte("ID", T.w / 2, 2.0, 1.4, ENCRE, force=1.0)
    c = (g_, {"D": 3.4}); o.boite((cx - 2.3, 0.8, 4.0), (cx + 2.3, 14.4, 8.0), None, "", a=(fut, {"D": 5}), g=c, d=c, r=(g_, {"D": 1.6}))
    # tête inclinée
    P_ = [(3.2, 21.4), (5.6, 21.4), (9.8, 16.4), (9.8, 14.4), (3.2, 14.4)]
    for x, s in ((cx - 3.5, -1), (cx + 3.5, 1)): V = [(x, y, z) for z, y in P_]; o.bouchon(V if s < 0 else V[::-1], n, ("joue", s), D=3.4)
    def ecr(T): n(T); T.mettre(T.rect(0.5, 0.45, T.w - 0.5, 3.5, 0.1), "#0f1a22", 1, haut=-0.1); T.mettre(np.maximum(T.rect(0.6, 0.55, T.w - 0.6, 3.4), np.abs(T.disque(1.9, 1.95, 0.8)) - 0.09), "#6fb0d0", 1); T.mettre(np.maximum(T.rect(0.6, 0.55, T.w - 0.6, 3.4), np.minimum(np.abs(T.disque(1.9, 1.75, 0.3)) - 0.08, np.abs(T.t - 2.3 + 0.3 * np.cos((T.s - 1.9) * 2.4)) - 0.07 + 9 * (np.abs(T.s - 1.9) > 0.5))), "#6fb0d0", 1); lignes(T, 3.2, 0.9, T.w - 0.9, 3.2, 0.55, "#6fb0d0", 0.9, 5, 0.17, 0); fissure(T, T.w * 0.72, 1.4, 9313, 7, 2.6, "#c9d6da", 1)
    def pup(T): ecr(T); y = T.h_ - 1.5; T.mettre(T.rect(0.7, 3.9, 4.0, T.h_ - 0.35, 0.2), "#17191a", 1, haut=0.15); x0_ = 2.35; [T.mettre(T.trait(x0_ - 0.75 + 0.42 * i, y - 0.1, x0_ - 0.95 + 0.52 * i, y - 1.0 - 0.18 * (1.5 - abs(i - 1.5)), 0.27), "#c9402c", 1, haut=0.2) for i in range(4)]; T.mettre(T.disque(x0_ - 0.1, y + 0.25, 0.68), "#c9402c", 1, haut=0.2); T.mettre(T.trait(x0_ + 0.4, y + 0.3, x0_ + 1.1, y - 0.25, 0.27), "#c9402c", 1, haut=0.2); T.mettre(T.rect(4.5, T.h_ - 1.9, T.w - 0.6, T.h_ - 1.3, 0.05), "#17191a", 1, haut=0.3); voyant(T, T.w - 1.1, T.h_ - 0.7, 0.2, "#c9402c")
    o.plan([(cx - 3.5, 21.4, 5.6), (cx + 3.5, 21.4, 5.6), (cx + 3.5, 16.4, 9.8), (cx - 3.5, 16.4, 9.8)], pup, D=6); o.plan([(cx - 3.5, 16.4, 9.8), (cx + 3.5, 16.4, 9.8), (cx + 3.5, 14.4, 9.8), (cx - 3.5, 14.4, 9.8)], n, D=4); o.plan([(cx - 3.5, 21.4, 3.2), (cx + 3.5, 21.4, 3.2), (cx + 3.5, 21.4, 5.6), (cx - 3.5, 21.4, 5.6)], n, D=3.4); o.plan([(cx - 3.5, 14.4, 9.8), (cx + 3.5, 14.4, 9.8), (cx + 3.5, 14.4, 3.2), (cx - 3.5, 14.4, 3.2)], assombri(n, 0.6), D=1.6)
    with o.place(cx - 1.6, 1.4, 8.1, ry=-68): o.boite((0, 0, 0), (3.2, 6.0, 0.2), g_, "ardh", D=3.6)
    for c_, P in (("#a5281e", [(8.0, 4.4, 8.0), (8.6, 1.6, 9.6), (8.0, 0.2, 11.6)]), ("#2f5a8f", [(8.8, 4.8, 8.0), (9.8, 2.0, 9.4), (10.6, 0.2, 11.0)]), ("#c9a22c", [(9.2, 4.2, 8.0), (10.4, 1.4, 9.0), (11.6, 0.2, 10.2)])): fil(o, P, 0.13, avec(uni(c_)), 3, 2.4)


# ------------------------------------------------------------------------------------------------ vitrine d'arme
@meuble("t6_vitrine_arme", (2, 2, 1), matiere="metal")
def t6_vitrine_arme(o):
    """Vitrine d'exposition fendue : fusil de précision sur son présentoir de velours, plaque de laiton, cartouches alignées."""
    b = lambda T: (bois(T, "#6d3a26", "#46231a", g=9321, sens="s", contraste=0.45, use=0.5), T.crasse(0.12, 9322)); n = avec(peinture, "#26292b", 9323, 0.3, 0.12); x0, x1, z0, z1, B, H = 2.2, 29.8, 0.8, 8.6, 7.4, 21.8
    def dv(T): b(T); [moulure(T, a, 0.9, a + 8.0, T.h_ - 1.2, "#2b120c", 0.8) for a in (0.9, 9.8, 18.7)]; T.mettre(T.h_ - T.t - 0.6, "#2b120c", 0.9); [T.mettre(T.disque(x, T.h_ * 0.45, 0.35), "#b99a4e", 1, haut=0.5, rond=0.3) for x in (9.2, 18.4)]
    c = (lambda T: (b(T), moulure(T, 0.9, 0.9, T.w - 0.9, T.h_ - 1.2, "#2b120c", 0.8)), {"D": 3.6}); o.boite((x0, 0, z0), (x1, B, z1), None, "", a=(dv, {"D": 4}), g=c, d=c)
    def vel(T): tissu(T, "#5a1f24", 9324, 0.02, 0.10, 0.05); T.ombre_bord(0.25, 0.8)
    o.plan([(x0, B, z0), (x1, B, z0), (x1, B, z1), (x0, B, z1)], vel, D=3); o.plan([(x0 + 0.3, H - 0.6, z0 + 0.2), (x1 - 0.3, H - 0.6, z0 + 0.2), (x1 - 0.3, B, z0 + 0.2), (x0 + 0.3, B, z0 + 0.2)], lambda T: (vel(T), T.mettre(T.rect(T.w / 2 - 3.4, 1.2, T.w / 2 + 3.4, 2.8, 0.05), "#b99a4e", 1, haut=0.2, rond=0.1), T.texte("MODÈLE 12", T.w / 2, 2.0, 0.95, "#3a2a10", force=1.0, etire=0.95)), D=4.2)
    for x in (x0, x1 - 0.6):
        for z in (z0, z1 - 0.6): o.boite((x, B, z), (x + 0.6, H - 0.6, z + 0.6), n, "agdr", D=2.6, cle="mont")
    o.boite((x0 - 0.2, H - 0.6, z0 - 0.2), (x1 + 0.2, H, z1 + 0.2), n, "agdhb", D=2.6); o.boite((15.7, B, z1 - 0.6), (16.3, H - 0.6, z1), n, "agd", D=2.6)
    def ver(casse, g):
        def f(T):
            vide(T); r = np.random.default_rng(g); q = ((T.s - T.t * 0.5) / 7.5 + 0.1 * g) % 1; d = np.minimum(np.abs(q - 0.35) - 0.035, np.abs(q - 0.47) - 0.010) * 7.5; T.c[:] = hexa("#c9d6d9"); T.a = np.where(d < 0, 1.0, 0.0)
            if casse:
                cx, cy = T.w * 0.42, T.h_ * 0.46
                for i in range(11): a = i * 0.571 + r.uniform(-0.15, 0.15); l = r.uniform(3.0, 7.5); e = T.trait(cx + 1.6 * math.cos(a), cy + 1.6 * math.sin(a), cx + l * math.cos(a + 0.12), cy + l * math.sin(a + 0.12)) - 0.085; T.a = np.where(e < 0, 1.0, T.a)
                t_ = T.disque(cx, cy, 2.0) + 1.1 * np.abs(((np.arctan2(T.t - cy, T.s - cx) / (2 * math.pi)) * 9) % 1 - 0.5); T.a = np.where(np.abs(t_) < 0.10, 1.0, np.where(t_ < 0, 0.0, T.a))
        return f
    ajouree(o.plan([(x0 + 0.6, H - 0.6, z1 - 0.2), (15.7, H - 0.6, z1 - 0.2), (15.7, B, z1 - 0.2), (x0 + 0.6, B, z1 - 0.2)], ver(True, 2), D=4, double=True, ao=0.0)); ajouree(o.plan([(16.3, H - 0.6, z1 - 0.2), (x1 - 0.6, H - 0.6, z1 - 0.2), (x1 - 0.6, B, z1 - 0.2), (16.3, B, z1 - 0.2)], ver(False, 5), D=4, double=True, ao=0.0))
    for x in (x0 + 0.2, x1 - 0.2): ajouree(o.plan([(x, H - 0.6, z0 + 0.6), (x, H - 0.6, z1 - 0.6), (x, B, z1 - 0.6), (x, B, z0 + 0.6)], ver(False, 7), "cote", 3.4, double=True, ao=0.0))
    # fusil de précision couché sur ses fourches
    bo = lambda T: (bois(T, "#7a4a2c", "#54301c", g=9325, sens="s", contraste=0.5, use=0.4)); a = avec(tole, "#2b2e30", 9326, 0.4, nu="#6f7478", brille=0.35); y = 12.4; z = 4.4
    o.plan([(5.2, y + 0.9, z + 0.5), (10.4, y + 0.6, z + 0.5), (10.4, y - 0.7, z + 0.5), (5.0, y - 1.7, z + 0.5)], bo, D=5); o.plan([(5.2, y + 0.9, z - 0.4), (10.4, y + 0.6, z - 0.4), (10.4, y + 0.6, z + 0.5), (5.2, y + 0.9, z + 0.5)], bo, D=4); o.plan([(5.0, y - 1.7, z + 0.5), (5.2, y + 0.9, z + 0.5), (5.2, y + 0.9, z - 0.4), (5.0, y - 1.7, z - 0.4)][::-1], bo, D=3)
    o.boite((10.4, y - 0.6, z - 0.4), (14.6, y + 0.9, z + 0.6), a, "agdhb", D=5); o.boite((14.6, y - 0.5, z - 0.3), (20.2, y + 0.5, z + 0.5), bo, "adhb", D=4.4); o.boite((14.6, y + 0.4, z - 0.15), (27.0, y + 0.85, z + 0.3), a, "adhb", D=4); o.cylindre((10.2, y + 1.9, z + 0.1), (1, 0, 0), [(0.65, 5.2), (0.65, 4.0), (0.38, 3.6), (0.5, 0)], 6, a, haut=lambda T: (T.fond("#1b1d1f"), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.45), "#4f7486", 1)), bas=a, D=4.4, plein=False); o.boite((11.4, y - 1.9, z - 0.25), (12.9, y - 0.6, z + 0.45), a, "agdb", D=5)
    for x in (8.6, 18.4): o.boite((x - 0.3, B, z - 0.4), (x + 0.3, y - 0.6, z + 0.4), LAITON, "agd", D=4, cle="fourche")
    def cart(T):
        vide(T)
        for i in range(6): x = 0.6 + 1.15 * i; decoupe(T, avec(acier, LAITON_C, 9327, "t", 0.6), T.rect(x - 0.32, 1.1, x + 0.32, T.h_)); decoupe(T, avec(acier, CUIVRE_C, 9329, "t", 0.6), T.poly([(x - 0.06, 0.1), (x + 0.06, 0.1), (x + 0.27, 1.1), (x - 0.27, 1.1)]))
    ajouree(o.plan([(21.0, B + 2.7, 6.6), (28.0, B + 2.7, 6.6), (28.0, B, 6.6), (21.0, B, 6.6)], cart, D=6, double=True, ao=0.3))
    ajouree(o.plan([(5.0, B + 0.1, 5.4), (13.4, B + 0.1, 5.4), (13.4, B + 0.1, 8.2), (5.0, B + 0.1, 8.2)], lambda T: (vide(T), eclats_verre(T, 9328, 9)), D=5, ao=0.1))


# ------------------------------------------------------------------------------------------------ lingots
@ouvrable("t6_caisse_lingots", (1, 1, 1), matiere="metal")
def t6_caisse_lingots(o):
    """Petit coffre noir cerclé ouvert sur ses lingots, un tombé devant."""
    n = lambda T: blinde(T, "#26292c", 21, 0.45); la = "#a48c4e"
    def cote(T): n(T); coins_acier(T, 0.8, la); T.mettre(np.abs(T.rect(T.w / 2 - 1.1, 1.0, T.w / 2 + 1.1, 2.1, 0.3)) - 0.18, "#8d9294", 1, haut=0.4, rond=0.1)
    def dv(T): n(T); [T.mettre(np.abs(T.s - T.w * q) - 0.42, "#5d6365", 1, haut=0.25, rond=0.1) for q in (0.22, 0.78)]; T.mettre(T.rect(T.w / 2 - 0.9, 0.0, T.w / 2 + 0.9, 2.0, 0.1), la, 1, haut=0.4, rond=0.12); T.mettre(T.disque(T.w / 2, 1.1, 0.26), "#17191a", 1); coins_acier(T, 0.8, la)
    def ded(T): T.fond("#3f1a1e"); T.ombre_bord(0.3, 0.5); lingots_haut(T, 0.35, 0.3, 3, 3, 2.35, 1.15)
    with o.place(7.4, 0, 4.4, ry=2): coffre(o, 8.6, 3.6, 5.0, cote, ded, 0.6, 0.7, 98, dv, lambda T: (tissu(T, "#6d2a30", 9331, 0.02, 0.08, 0.05), T.ombre_bord(0.25, 0.5), T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3)) - 0.24, "#26292c", 1)), n, 0.45, 4.4, 6)
    l = lambda T: (acier(T, "#c39a37", 441, "s", 0.55), T.ombre_bord(0.18, 0.25)); lh = lambda T: (l(T), T.mettre(T.rect(T.w * 0.26, T.h_ * 0.28, T.w * 0.74, T.h_ * 0.72, 0.05), "#8d6b22", 0.6, haut=-0.1, rond=0.05), poch(T, "999.9", T.w / 2, T.h_ / 2, 0.62, "#4a3510", T.w * 0.44, 1.0))
    def ling(x, y, z, a):
        with o.place(x, y, z, ry=a), o.piece("lingot"):
            A_, B_ = [(-1.6, 1.2, -0.55), (-1.6, 1.2, 0.55), (1.6, 1.2, 0.55), (1.6, 1.2, -0.55)], [(-1.95, 0, -0.9), (-1.95, 0, 0.9), (1.95, 0, 0.9), (1.95, 0, -0.9)]; o.gaine([A_, B_], l, D=5); o.plan([A_[0], A_[3], A_[2], A_[1]], lh, D=7)
    with o.si_ferme(): ling(6.0, 3.0, 4.6, 6); ling(9.0, 3.0, 4.0, -14)
    ling(10.4, 0, 9.4, 28)


# ------------------------------------------------------------------------------------------------ baie de serveurs
@meuble("t6_baie_serveurs", (1, 2, 1), matiere="metal")
def t6_baie_serveurs(o):
    """Baie de serveurs : façades à voyants, tiroirs manquants, nappes de câbles, porte grillagée ouverte, un serveur arraché au sol."""
    n = lambda T: blinde(T, "#26292c", 22, 0.35); x0, x1, z0, z1, H = 2.4, 13.2, 0.6, 12.2, 31.6; c = (lambda T: (n(T), T.mettre(np.maximum(np.hypot((T.s / 1.1) % 1 - 0.5, (T.t / 1.1) % 1 - 0.5) * 1.1 - 0.24, T.rect(2.0, 3.0, T.w - 2.0, T.h_ - 3.0)), "#0c0d0e", 0.8, haut=-0.2)), {"D": 2.4}); m = (x0 + x1) / 2
    o.boite((x0, 0.8, z0), (x1, H, z1), None, "", g=c, d=c, h=(n, {"D": 2.4})); [o.boite((x, 0, z), (x + 1.2, 0.8, z + 1.2), avec(uni("#17191a")), "agd", D=2.4, cle="pied") for x in (x0 + 0.2, x1 - 1.4) for z in (z0 + 0.2, z1 - 1.4)]
    with o.place(m, 0.8, z1, rx=90): bord_ouvert(o, x0 - m, x1 - m, -(H - 0.8), 0, 0, n, 0.6, 3)
    a, d, y0, y1, zf = x0 + 0.6, x1 - 0.6, 1.4, H - 0.6, z1 - 1.6; cavite(o, a, y0, zf, d, y1, z1, assombri(n, 0.5), "gdhb", 2, 0.5)
    def fa(T):
        T.fond("#0a0b0c"); y = 0.4; r = np.random.default_rng(12); E = (2, 1, 1, 0, 3, 1, 2, 0, 1, 3, 1, 2, 1, 0, 1, 2)
        for i, k in enumerate(E):
            h = (1.2, 1.5, 2.3, 1.9)[k]
            if y + h > T.h_ - 0.3: break
            if k == 0: y += h; continue
            T.mettre(T.rect(0.15, y, T.w - 0.15, y + h - 0.12, 0.04), ("#3a3f43", "#33383c", "#4a4f52")[i % 3], 1, haut=0.35, rond=0.1); [T.mettre(T.disque(x, y + h / 2, 0.13), "#8d9294", 1, haut=0.4) for x in (0.38, T.w - 0.38)]
            if k == 1: [T.mettre(T.rect(1.0 + 0.62 * j, y + 0.35, 1.45 + 0.62 * j, y + h - 0.45), "#0f1112", 1, haut=0.2) for j in range(9)]; [T.mettre(T.disque(T.w - 1.0 - 0.45 * j, y + 0.45, 0.11), ("#58d060", "#58d060", "#c9a22c", "#c9402c")[int(r.integers(4))], 1) for j in range(3)]
            if k == 2: [T.mettre(T.rect(0.8 + 1.45 * j, y + 0.25, 2.1 + 1.45 * j, y + h - 0.4, 0.05), "#23272a", 1, haut=0.45, rond=0.1) for j in range(5)]; [T.mettre(T.rect(0.95 + 1.45 * j, y + h - 0.85, 1.95 + 1.45 * j, y + h - 0.6), "#8d9294", 0.9, haut=0.5) for j in range(5)]; [T.mettre(T.disque(1.05 + 1.45 * j, y + 0.5, 0.11), "#58d060" if (j + i) % 3 else "#c9402c", 1) for j in range(5)]
            if k == 3: [(T.mettre(T.rect(0.75 + 0.68 * j, y + 0.35, 1.25 + 0.68 * j, y + 0.8), "#101213", 1), T.mettre(T.rect(0.75 + 0.68 * j, y + 1.0, 1.25 + 0.68 * j, y + 1.45), "#101213", 1)) for j in range(11)]
            y += h
    o.plan([(a, y1, zf), (d, y1, zf), (d, y0, zf), (a, y0, zf)], fa, D=6, ao=0.75)
    def cab(T): vide(T); [decoupe(T, uni(c_), ligne_souple(T, L_) - 0.17) for c_, L_ in (("#c9a22c", [(1.2, 0.3), (0.7, 6.0), (1.5, 13.0), (0.9, T.h_ - 0.3)]), ("#2f5a8f", [(2.8, 1.8), (1.4, 7.0), (2.4, 14.0), (2.0, T.h_ - 0.4)]), ("#2f5a8f", [(5.2, 4.2), (4.0, 9.0), (4.8, 15.0), (3.4, T.h_ - 0.2)]), ("#a5281e", [(6.6, 2.4), (7.2, 8.4), (6.2, 14.0), (6.8, T.h_ - 0.5)]), ("#8d9294", [(7.8, 5.6), (6.4, 11.0), (7.6, 16.0), (5.6, T.h_ - 0.2)]))]
    ajouree(o.plan([(a + 0.4, 22.6, z1 - 0.9), (d - 0.4, 22.6, z1 - 0.9), (d - 0.4, 1.6, z1 + 0.35), (a + 0.4, 1.6, z1 + 0.35)], cab, D=4, double=True, ao=0.2))
    def pg(T): n(T); k = T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9); q = np.hypot((T.s / 0.95) % 1 - 0.5, (T.t / 0.95 + 0.5 * (np.floor(T.s / 0.95) % 2)) % 1 - 0.5) * 0.95 - 0.30; T.a = np.where((k < 0) & (q < 0), 0.0, 1.0); T.mettre(T.rect(0.2, T.h_ * 0.45, 0.8, T.h_ * 0.55, 0.1), "#8d9294", 1, haut=0.4)
    with o.place(x1, 0.9, z1 + 0.05, ry=112): ajouree(o.plan([(-(x1 - x0) * 0.36, H - 1.0, 0), (0, H - 1.0, 0), (0, 0, 0), (-(x1 - x0) * 0.36, 0, 0)], pg, D=3.4, double=True, ao=0.2))
    with o.place(6.6, 0, 14.4, ry=-12): sv = avec(tole, "#3a3f43", 9341, 0.5); o.boite((-3.6, 0, -1.4), (3.6, 1.5, 1.4), sv, "gd", D=4, a=(lambda T: (sv(T), [T.mettre(T.rect(0.6 + 1.25 * j, 0.25, 1.7 + 1.25 * j, T.h_ - 0.3, 0.05), "#23272a", 1, haut=0.4, rond=0.1) for j in range(5)]), {"D": 6}), h=(lambda T: (sv(T), persiennes(T, 0.8, 0.5, 3.4, T.h_ - 0.5, 0.45), T.mettre(T.rect(4.2, 0.6, 6.6, 2.0, 0.05), "#ddd8c6", 1), lignes(T, 4.4, 0.8, 6.4, 1.9, 0.36, ENCRE, 0.85, 3, 0.13, 0)), {"D": 5}))


# ------------------------------------------------------------------------------------------------ distributeur de billets
@meuble("t6_distributeur_billets", (1, 2, 1), matiere="metal")
def t6_distributeur_billets(o):
    """Distributeur de billets éventré : écran fendu, clavier arraché, coffre du bas ouvert sur ses cassettes, billets au sol."""
    n = lambda T: blinde(T, "#33383c", 23, 0.45); x0, x1, z0, z1, H = 1.8, 13.2, 0.6, 10.0, 22.8
    def cote(T): n(T); T.mettre(np.abs(T.t - T.h_ * 0.42) - 0.12, "#17191a", 0.9, haut=-0.2); T.mettre(np.abs(T.t - 2.6) - 0.4, "#2f5a8f", 0.95)
    c = (cote, {"D": 3.2}); o.boite((x0, 0, z0), (x1, H, z1), None, "", g=c, d=c, h=(lambda T: (n(T), poussiere(T, 0.25, 9351)), {"D": 3}))
    def ht(T):
        n(T); T.mettre(T.rect(0.0, 0.0, T.w, 2.6), "#2f5a8f", 1, haut=0.2); poch(T, "RETRAIT 24H", T.w / 2, 1.35, 1.35, "#e6e8e2", T.w - 1.2, 1.0); T.mettre(T.rect(0.9, 3.3, 8.0, 8.4, 0.2), "#17191a", 1, haut=0.3, rond=0.12); T.mettre(T.rect(1.4, 3.8, 7.5, 7.9, 0.05), "#101a24", 1); fissure(T, 5.0, 5.4, 9352, 10, 4.0, "#b9c9d0", 2)
        T.mettre(T.rect(8.7, 3.6, 10.7, 4.5, 0.05), "#17191a", 1, haut=-0.2); T.mettre(np.abs(T.rect(8.5, 3.4, 10.9, 4.7, 0.1)) - 0.1, "#58a060", 1, haut=0.3); T.mettre(T.rect(8.6, 5.6, 10.8, 6.4, 0.05), "#101213", 1, haut=-0.2); T.mettre(T.rect(8.9, 5.8, 10.5, 7.4), "#ddd8c6", 1, haut=0.2)
        digicode(T, 3.4, 10.7, 3.4, 3.6, "", "#8fd08a"); T.mettre(T.rect(5.9, 9.4, 10.6, 11.0, 0.1), "#101213", 1, haut=-0.4); T.mettre(np.abs(T.rect(5.7, 9.2, 10.8, 11.2, 0.1)) - 0.12, "#8d9294", 1, haut=0.3); [T.mettre(T.rect(6.6 + 0.9 * i, 10.2, 8.6 + 0.9 * i, 11.9 + 0.2 * i), "#93a07d", 1, haut=0.2) for i in range(2)]; [T.mettre(np.abs(T.rect(6.8 + 0.9 * i, 10.4, 8.4 + 0.9 * i, 11.7 + 0.2 * i)) - 0.05, "#5b6a4a", 0.8) for i in range(2)]
    o.plan([(x0, H, z1), (x1, H, z1), (x1, 9.6, z1), (x0, 9.6, z1)], ht, D=5.4); m = (x0 + x1) / 2
    with o.place(m, 0, z1, rx=90): bord_ouvert(o, x0 - m, x1 - m, -9.6, 0, 0, n, 0.9, 4)
    a, d, y0, y1, zf = x0 + 0.9, x1 - 0.9, 0.9, 8.7, 4.6; it = avec(peinture, "#4d5254", 9353, 0.2, 0.25); cavite(o, a, y0, zf, d, y1, z1, assombri(it, 0.7), "gdhb", 2.4, 0.6)
    def cas(T):
        T.fond("#101213")
        for i in range(3):
            y = 0.3 + 2.5 * i
            if i == 1: T.mettre(T.rect(0.4, y + 0.2, T.w - 0.4, y + 2.2), "#050606", 1, haut=-0.3); continue
            T.mettre(T.rect(0.3, y, T.w - 0.3, y + 2.3, 0.1), "#6d7274", 1, haut=0.4, rond=0.12); T.mettre(T.rect(1.0, y + 0.5, 4.6, y + 1.7), "#ddd8c6", 1, haut=0.45); poch(T, ("50", "", "20")[i], 2.8, y + 1.12, 0.95, ENCRE, 3.0, 1.0); T.mettre(T.rect(5.6, y + 0.8, 8.6, y + 1.5, 0.2), "#17191a", 1, haut=0.6)
    o.plan([(a, y1, zf), (d, y1, zf), (d, y0, zf), (a, y0, zf)], cas, D=5.4, ao=0.65)
    def po(T): n(T); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)) - 0.12, "#101213", 0.9, haut=-0.2); x, y = T.w * 0.30, T.h_ * 0.45; k = T.disque(x, y, 1.0) + 0.6 * (bruit3(T.P, 1.4, 9354, 2) - 0.5); T.mettre(k - 0.5, "#17120e", 0.8); T.mettre(k, "#050506", 1, haut=-0.5); T.mettre(T.rect(T.w - 2.4, T.h_ * 0.38, T.w - 1.0, T.h_ * 0.62, 0.1), "#8d9294", 1, haut=0.4)
    with o.place(x1 - 0.2, 0.4, z1 + 0.1, ry=62): o.boite((-6.2, 0, 0), (0, 8.8, 0.9), None, "", a=(po, {"D": 4.6}), r=(assombri(n, 0.9), {"D": 3}), g=(n, {"D": 3.4}), h=(n, {"D": 3.4}))
    bi = lambda T: (vide(T), [decoupe(T, lambda L: (L.fond("#93a07d"), L.mettre(np.abs(L.disque(x, y, 0.45)) - 0.1, "#5b6a4a", 0.8)), np.maximum(np.abs((T.s - x) * math.cos(a_) + (T.t - y) * math.sin(a_)) - 0.95, np.abs(-(T.s - x) * math.sin(a_) + (T.t - y) * math.cos(a_)) - 0.48)) for x, y, a_ in ((1.3, 1.0, 0.3), (3.6, 1.7, -0.7), (5.8, 0.9, 0.2), (2.2, 3.0, 1.2), (4.9, 3.1, -0.2))])
    ajouree(o.plan([(2.0, 0.12, 10.6), (9.0, 0.12, 10.6), (9.0, 0.12, 14.6), (2.0, 0.12, 14.6)], bi, D=5, ao=0.2)); br = avec(fonte, "#8f8b82", 9355, 0)
    for x, z, k in ((3.4, 13.6, 24), (9.8, 14.4, -14)):
        with o.place(x, 0, z, ry=k): o.boite((-1.6, 0, -0.8), (1.6, 1.4, 0.8), br, "agdh", D=4, cle="brique")


# ------------------------------------------------------------------------------------------------ transport de fonds
def mallette_alu(o, w=7.4, h=2.0, p=5.0):
    """Mallette d'aluminium fermée posée à plat, poignée devant."""
    al = lambda T: (acier(T, "#a5a9aa", 9361, "s", 0.45), T.crasse(0.16, 9362), T.ombre_bord(0.12, 0.35))
    def dv(T): al(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.08, "#33383a", 0.95, haut=-0.2); [T.mettre(T.rect(x - 0.5, 0.3, x + 0.5, T.h_ - 0.4, 0.1), "#4d5254", 1, haut=0.4, rond=0.1) for x in (1.3, T.w - 1.3)]; T.mettre(np.abs(T.rect(T.w / 2 - 1.2, 0.4, T.w / 2 + 1.2, T.h_ - 0.4, 0.3)) - 0.2, "#17191a", 1, haut=0.5, rond=0.12)
    def dh(T): al(T); coins_acier(T, 0.7, "#5d6365"); T.mettre(np.abs(T.rect(1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.2)) - 0.08, "#6d7274", 0.8, haut=-0.2)
    c = (al, {"D": 4}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(dv, {"D": 5.6}), g=c, d=c, h=(dh, {"D": 4.4}))


@meuble("t6_valise_fonds", (1, 1, 1), matiere="metal")
def t6_valise_fonds(o):
    """Sac de fonds scellé derrière une mallette menottée, liasses de billets renversées."""
    with o.place(11.0, 0, 3.8, ry=-8): sac_fonds(o, "FONDS", 8.4, 3.5, 1)
    with o.place(6.0, 0, 9.4, ry=14): mallette_alu(o, 8.0, 2.2, 5.4)
    def ch(T): vide(T); ac = avec(acier, "#b9bcbe", 9363, "s", 0.5); decoupe(T, ac, np.abs(T.disque(T.w - 1.1, T.h_ / 2, 0.75)) - 0.2); q = ligne_souple(T, [(0.4, T.h_ * 0.35), (1.8, T.h_ * 0.7), (T.w - 2.0, T.h_ * 0.45)]); decoupe(T, ac, np.where(((T.s / 0.42) % 1) < 0.72, q - 0.17, 9))
    ajouree(o.plan([(7.2, 0.13, 11.6), (13.2, 0.13, 11.6), (13.2, 0.13, 14.2), (7.2, 0.13, 14.2)], ch, D=6, ao=0.2))
    for x, y, z, a in ((13.0, 0, 8.6, 20), (13.6, 1.0, 8.2, -14), (12.6, 0, 10.6, -30)):
        with o.place(x, y, z, ry=a): SE.liasses(o, 1)
    with o.place(3.2, 2.2, 9.6, ry=40): SE.liasses(o, 1)


@meuble("t6_chariot_fonds", (1, 1, 1), matiere="metal")
def t6_chariot_fonds(o):
    """Chariot grillagé de transport de fonds : trois sacs scellés, cadenas, étiquette, liasses tombées."""
    x0, x1, z0, z1, B, H = 1.8, 14.8, 0.8, 13.0, 1.6, 14.8; f = avec(peinture, "#8d9294", 9371, 0.35, 0.15); g_ = grille("#9da2a4", 1.35, 0.14, 0.5, 5)
    o.boite((x0, B - 0.5, z0), (x1, B, z1), f, "agd", D=3, h=(avec(tole, "#5d6163", 9372, 0.5), {"D": 3}))
    for x in (x0 + 0.9, x1 - 0.9): [o.boite((x - 0.4, 0, z - 0.7), (x + 0.4, B - 0.3, z + 0.7), avec(caoutchouc, "#17191a", 9373), "agdr", D=3, cle="roue") for z in (z0 + 1.2, z1 - 1.2)]
    ajouree(o.plan([(x0, H, z0), (x0, H, z1), (x0, B, z1), (x0, B, z0)], g_, "gc", 3.8, double=True, ao=0.2)); ajouree(o.plan([(x1, H, z1), (x1, H, z0), (x1, B, z0), (x1, B, z1)], g_, "gc", 3.8, double=True, ao=0.2)); ajouree(o.plan([(x0, H, z0), (x1, H, z0), (x1, B, z0), (x0, B, z0)], g_, "gf", 3.8, double=True, ao=0.2))
    def pv(T): g_(T); d = T.rect(T.w * 0.24, T.h_ * 0.16, T.w * 0.76, T.h_ * 0.38, 0.05); T.mettre(d, "#c9a22c", 1, haut=0.2); T.a = np.where(d < 0, 1.0, T.a); poch(T, "FONDS", T.w / 2, T.h_ * 0.27, 1.5, ENCRE, T.w * 0.46, 1.0); b = np.maximum(np.abs(T.s - T.w * 0.5) - 0.24, T.h_ * 0.38 - T.t); T.mettre(b, "#8d9294", 1, haut=0.3); T.a = np.where(b < 0, 1.0, T.a)
    with o.place(x0, B, z1, ry=0): ajouree(o.plan([(0, H - B, 0), (x1 - x0, H - B, 0), (x1 - x0, 0, 0), (0, 0, 0)], pv, D=4.2, double=True, ao=0.2))
    for x, z, a, k in ((5.2, 4.2, 10, 2), (11.2, 4.6, -14, 3), (8.0, 9.2, 4, 4)):
        with o.place(x, B, z, ry=a): sac_fonds(o, "" if k < 4 else "FONDS", (7.2, 6.4, 6.0)[k - 2], (2.9, 2.7, 2.7)[k - 2], k)
    with o.place(8.2, 7.4, z1 + 0.1): o.boite((-0.8, -1.2, 0), (0.8, 0.4, 0.6), avec(acier, "#a48c4e", 9374, "s", 0.5), "agdhb", D=5)
    with o.place(11.8, 0, 14.6, ry=16): SE.liasses(o, 1)
    with o.place(5.2, 0, 14.4, ry=-24): SE.liasses(o, 1)


# ------------------------------------------------------------------------------------------------ malle à bijoux
@ouvrable("t6_malle_bijoux", (1, 1, 1), matiere="bois")
def t6_malle_bijoux(o):
    """Malle à bijoux de la banque : cuir, clous de laiton, velours rouge ; colliers, bagues et perles, plateau posé devant."""
    cu = lambda T: (cuir(T, "#5a3622", 9381), T.ombre_bord(0.12, 0.35)); la = "#b99a4e"
    def cl(T): [T.mettre(np.maximum(np.hypot(((T.s if k else T.t) / 0.95) % 1 - 0.5, 0) * 0.95 - 0.16, np.abs((T.t if k else T.s) - q) - 0.16), la, 1, haut=0.4, rond=0.2) for k, L in ((1, (0.4, T.h_ - 0.4)), (0, (0.4, T.w - 0.4))) for q in L]
    def cote(T): cu(T); cl(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.4, 1.8, T.w / 2 + 1.4, 3.0, 0.4)) - 0.22, "#2b170e", 1, haut=0.4, rond=0.12)
    def dv(T): cu(T); cl(T); [sangle_(T, np.abs(T.s - T.w * q) - 0.5, "#3f2617") for q in (0.2, 0.8)]; T.mettre(T.rect(T.w / 2 - 1.1, 0.0, T.w / 2 + 1.1, 2.6, 0.2), la, 1, haut=0.4, rond=0.15); T.mettre(np.minimum(T.disque(T.w / 2, 1.2, 0.28), T.rect(T.w / 2 - 0.1, 1.2, T.w / 2 + 0.1, 1.9)), "#17120a", 1)
    vl = lambda T: (tissu(T, "#7d2630", 9382, 0.02, 0.10, 0.05), T.ombre_bord(0.25, 0.6))
    def bijoux(T, g=1):
        r = np.random.default_rng(g); L_ = [(0.8, T.h_ * 0.3), (T.w * 0.2, T.h_ * 0.72), (T.w * 0.36, T.h_ * 0.78), (T.w * 0.48, T.h_ * 0.34)]; q = ligne_souple(T, L_); T.mettre(np.where(((T.s * 1.1 + T.t * 1.7) % 0.62) < 0.44, q - 0.24, 9), "#e6e2d6", 1, haut=0.4, rond=0.2, brillant=0.6); q = ligne_souple(T, [(T.w * 0.54, T.h_ * 0.25), (T.w * 0.66, T.h_ * 0.70), (T.w * 0.80, T.h_ * 0.66), (T.w * 0.93, T.h_ * 0.22)]); T.mettre(np.abs(q) - 0.17, "#d6b25a", 1, haut=0.4, rond=0.15, brillant=0.8); x, y = T.w * 0.73, T.h_ * 0.74; T.mettre(np.abs(T.s - x) + np.abs(T.t - y) - 0.72, "#d6b25a", 1, haut=0.5); T.mettre(np.abs(T.s - x) + np.abs(T.t - y) - 0.46, "#a5182a", 1, haut=0.6, brillant=0.9)
        for _ in range(int(T.w * T.h_ / 7)): x, y = r.uniform(0.7, T.w - 0.7), r.uniform(0.7, T.h_ - 0.7); k = int(r.integers(4)); (T.mettre(np.abs(T.disque(x, y, 0.36)) - 0.12, "#d6b25a", 1, haut=0.4, rond=0.1, brillant=0.8), T.mettre(T.disque(x, y - 0.42, 0.17), ("#3f8a5a", "#c9dde2", "#2f5a9f")[k % 3], 1, haut=0.6)) if k < 3 else T.mettre(T.disque(x, y, 0.36), "#d6b25a", 1, haut=0.4, rond=0.15, brillant=0.8)
    with o.place(8.0, 0, 7.0, ry=-1): coffre(o, 11.6, 5.6, 7.2, cote, lambda T: (vl(T), bijoux(T, 3)), 0.8, 0.9, 98, dv, lambda T: (vl(T), T.mettre(np.abs(((T.s + T.t) / 2.2) % 1 - 0.5) * 2.2 - 0.05, "#4a141c", 0.8, haut=-0.2), T.mettre(np.abs(((T.s - T.t) / 2.2) % 1 - 0.5) * 2.2 - 0.05, "#4a141c", 0.8, haut=-0.2)), cu, 0.5, 4, 5.6)
    with o.place(8.6, 0, 13.6, ry=9): o.boite((-3.6, 0, -1.6), (3.6, 0.6, 1.6), cu, "agd", D=3.6, h=(lambda T: (vl(T), bijoux(T, 5), T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.25, "#5a3622", 1, haut=0.4)), {"D": 6}))


# ------------------------------------------------------------------------------------------------ brouilleur
@meuble("t6_brouilleur", (1, 2, 1), matiere="metal")
def t6_brouilleur(o):
    """Brouilleur d'ondes sur trépied : cinq antennes, façade à curseurs et voyants, batterie reliée par un gros câble."""
    v = lambda T: (peinture(T, "#5d6444", 9391, 0.5, 0.2), T.ombre_bord(0.1, 0.35)); n = avec(peinture, "#33383a", 9392, 0.4, 0.12); cx, cz, y = 7.6, 5.8, 9.2; C = (cx, y, cz)
    for q in ((3.6, 0, 3.2), (12.0, 0, 3.0), (7.8, 0, 10.4)): o.barre(q, C, 0.6, 0.6, n, "ahr", D=3.4, cle="pied")
    o.cylindre((cx, y - 1.0, cz), (0, 1, 0), [(0.9, 1.2), (1.1, 0)], 6, n, D=3.4)
    def fa(T): v(T); T.mettre(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.1), "#2b2f2c", 1, haut=0.1); T.mettre(T.rect(0.8, 0.8, 4.4, 2.2, 0.05), "#101c14", 1); T.texte("ACTIF", 2.6, 1.5, 0.78, "#c9402c", force=1.0); [cadran(T, 5.8 + 1.8 * i, 1.55, 0.72, 0.7 + 0.1 * i, "#d6cfb0") for i in range(2)]; [T.mettre(T.rect(1.0 + 0.95 * i, 2.7, 1.3 + 0.95 * i, 4.6, 0.1), "#0c0d0e", 1, haut=-0.2) for i in range(6)]; [T.mettre(T.rect(0.8 + 0.95 * i, 2.9 + 0.3 * ((i * 2) % 5), 1.5 + 0.95 * i, 3.3 + 0.3 * ((i * 2) % 5), 0.05), "#c9b77a", 1, haut=0.5, rond=0.1) for i in range(6)]; [voyant(T, 7.4 + 0.85 * i, 3.6, 0.2, ("#c9402c", "#c9a22c")[i]) for i in range(2)]
    c = (lambda T: (v(T), persiennes(T, 1.0, 1.2, T.w - 1.0, T.h_ - 1.2, 0.7)), {"D": 4}); o.boite((cx - 4.8, y, cz - 2.6), (cx + 4.8, y + 5.2, cz + 2.6), None, "", a=(fa, {"D": 6}), g=c, d=c, h=(v, {"D": 3.6}), r=(v, {"D": 2.4}), b=(v, {"D": 1.6}))
    no = avec(uni("#1b1d1f"))
    for i, (x, z, h) in enumerate(((-3.8, -1.2, 9.4), (-2.0, 0.8, 10.6), (0.2, -0.8, 12.6), (2.2, 0.9, 10.0), (3.9, -1.0, 11.4))): o.cylindre((cx + x, y + 5.2, cz + z), (0, 1, 0), [(0.32, 1.2), (0.42, 0)], 5, avec(acier, "#a48c4e", 9393, "t", 0.5), D=4, cle="embase"); tube(o, (cx + x, y + 6.4, cz + z), (cx + x * 1.04, y + 5.2 + h, cz + z), 0.13, no, 3, 2, cle="ant%d" % i)
    o.barre((cx + 4.8, y + 3.6, cz), (cx + 8.6, y + 6.6, cz + 0.6), 0.3, 0.3, no, "ahrb", D=2.6)
    b = lambda T: (peinture(T, "#3b4043", 9394, 0.4, 0.15), T.ombre_bord(0.12, 0.3))
    with o.place(3.4, 0, 12.8, ry=12): o.boite((-2.2, 0, -1.7), (2.2, 3.0, 1.7), b, "gdr", D=4, h=(lambda T: (b(T), [T.mettre(T.disque(x, T.h_ / 2, 0.42), c_, 1, haut=0.6, rond=0.2) for x, c_ in ((1.0, "#a5281e"), (T.w - 1.0, "#17191a"))]), {"D": 4.6}), a=(lambda T: (b(T), T.mettre(T.rect(0.5, 0.7, T.w - 0.5, 2.3, 0.05), "#c9a22c", 1), T.texte("28V", T.w / 2, 1.5, 1.2, ENCRE, force=1.0)), {"D": 5.6}))
    tuyau(o, [(2.6, 3.0, 12.4), (2.4, 4.6, 11.0), (3.4, 5.2, 8.6), (4.6, y + 0.4, cz + 2.4)], 0.24, avec(caoutchouc, "#17191a", 9395), 4, 2.8)


# ------------------------------------------------------------------------------------------------ coffre de sol
@ouvrable("t6_coffre_sol", (1, 1, 1), matiere="metal")
def t6_coffre_sol(o):
    """Coffre de sol dégagé : dalle de béton cassée, trappe blindée levée, liasses et lingots au fond, masse et burin."""
    be = lambda T: (fonte(T, "#8f8b82", 9401, 0), T.grain(0.10, 4, 9402, 3), T.crasse(0.25, 9403, 0.4, 0.6)); n = lambda T: blinde(T, "#2c3034", 24, 0.5); x0, x1, z0, z1, H = 1.2, 15.2, 0.8, 12.6, 5.4; a, d, b0, b1 = 5.4, 13.8, 2.4, 10.6
    c = (be, {"D": 3.8}); o.boite((x0, 0, z0), (x1, H, z1), None, "", a=(lambda T: (be(T), fissure(T, T.w * 0.24, 0.4, 9404, 5, 4.4, "#3a3833", 0)), {"D": 4}), g=c, d=c)
    def des(T): be(T); k = T.rect(a - x0, b0 - z0, d - x0, b1 - z0); T.mettre(T.rect(0.5, 0.6, 3.6, T.h_ - 0.8, 0.4) + 0.5 * bruit3(T.P, 0.9, 9405, 2), "#5a6b45", 0.75); fissure(T, a - x0 - 0.5, 5.4, 9406, 5, 3.0, "#3a3833", 0); T.mettre(k - 0.75, "#8d9294", 1, haut=0.3, rond=0.12); T.mettre(np.abs(k - 0.38) - 0.10, "#3f4447", 0.9); T.a = np.where(k < 0, 0.0, 1.0)
    ajouree(o.plan([(x0, H, z0), (x1, H, z0), (x1, H, z1), (x0, H, z1)], des, D=4.4)); dedans_boite(o, a, 3.9, b0, d, H, b1, n, 3)
    def fo(T): T.fond("#17191b"); billets_haut(T, 0.4, 0.4, 2, 3, 2.3, 1.15); lingots_haut(T, 5.4, 0.5, 1, 3, 2.5, 1.2); T.mettre(T.rect(0.5, 4.6, 4.2, 7.6, 0.1), "#b58a4c", 1, haut=0.3); T.mettre(T.rect(1.0, 5.1, 3.7, 6.0), "#ddd8c6", 1, haut=0.35); T.mettre(T.rect(5.0, 4.8, 7.8, 7.4, 0.3), "#4a2c19", 1, haut=0.5, rond=0.3); T.mettre(T.rect(6.0, 4.9, 6.8, 5.5), "#b99a4e", 1, haut=0.6); T.ombre_bord(0.35, 0.9)
    with o.si_ferme(): o.plan([(a, 3.9, b0), (d, 3.9, b0), (d, 3.9, b1), (a, 3.9, b1)], fo, D=5.4, ao=0.4)
    with o.si_ouvert(): o.plan([(a, 3.9, b0), (d, 3.9, b0), (d, 3.9, b1), (a, 3.9, b1)], fond_fouille("#17191b", 9410, 2, "#8f9d78"), D=3.2, ao=0.5)
    def po(T): n(T); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)) - 0.12, "#101213", 0.9, haut=-0.2); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.abs(q - 1.4) - 0.22, "#a9adae", 1, haut=0.5, rond=0.15); [T.mettre(T.trait(T.w / 2, T.h_ / 2, T.w / 2 + 1.3 * math.cos(k), T.h_ / 2 + 1.3 * math.sin(k), 0.28), "#a9adae", 1, haut=0.5) for k in (0.5, 2.6, 4.7)]
    def pi(T): n(T); T.c *= 1.15; T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.1)) - 0.14, "#8d9294", 0.95, haut=0.3); [T.mettre(np.maximum(np.abs(T.t - T.h_ * q) - 0.26, 1.0 - T.s), "#8d9294", 1, haut=0.5, rond=0.12) for q in (0.3, 0.7)]; T.mettre(T.rect(T.w * 0.3, T.h_ * 0.40, T.w * 0.7, T.h_ * 0.60, 0.05), "#ddd8c6", 1); lignes(T, T.w * 0.33, T.h_ * 0.43, T.w * 0.67, T.h_ * 0.58, 0.45, ENCRE, 0.85, 3, 0.15, 0)
    with o.place((a + d) / 2, H, b0 - 0.1, rx=-94): L = (d - a) / 2 - 0.15; o.boite((-L, 0, 0), (L, 1.1, b1 - b0 - 0.2), n, "agd", D=3.6, b=(pi, {"D": 4.6}), h=(po, {"D": 2.4}))
    m = fil_bois("#8a6238", "#5a3d20", 9408, 0.6); fe = avec(fonte, "#4a4f52", 9409, 0.4)
    with o.place(10.6, 0, 14.4, ry=6): o.barre((-3.4, 0.7, 0), (2.4, 0.7, 0), 0.6, 0.6, m, "agdh", D=3.6); o.boite((2.0, 0, -1.4), (3.8, 1.6, 1.4), fe, "agdh", D=4)
    with o.place(5.0, 0.3, 14.2, ry=-20): tube(o, (-1.8, 0, 0), (1.8, 0, 0), 0.3, fe, 5, 4, "ab")
    for x, z, s, k in ((2.6, 13.8, 0.8, 20), (14.2, 13.4, 0.6, 50)):
        with o.place(x, 0, z, ry=k): o.boite((-s, 0, -s * 0.7), (s, s * 0.9, s * 0.7), be, "agdh", D=4)
