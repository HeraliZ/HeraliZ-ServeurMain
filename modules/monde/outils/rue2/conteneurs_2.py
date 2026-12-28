"""Conteneurs de butin refaits, suite : cuisine, cave, jardin et garage (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs", _Path(__file__).resolve().parent / "conteneurs.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs"]).items() if not k.startswith("_")})


def anneau(cx, y, cz, rx, rz, n, g, jeu=0.12, dep=0.5):
    """Contour ovale un peu irrégulier (sacs)."""
    a = np.random.default_rng(g); return [(cx + (p[0] - cx) * a.uniform(1 - jeu, 1 + jeu), y, cz + (p[2] - cz) * a.uniform(1 - jeu, 1 + jeu)) for p in ovale(cx, y, cz, rx, rz, n, dep)]


# ------------------------------------------------------------------------------------------------ caisse à outils
@ouvrable("t2_caisse_outils", (1, 1, 1), matiere="metal")
def t2_caisse_outils(o):
    """Caisse à outils en tôle verte, couvercle en toit, fermoirs ; une clé et un tournevis à côté."""
    V = "#3f6b45"; v = avec(peinture, V, 2801, 0.9, 0.2); x0, x1, z0, z1 = 3.4, 12.0, 0.6, 5.2
    def av(T): v(T); T.texte("OUTILS", T.w / 2, 1.55, 1.0, "#d9d6c6", force=0.85); T.mettre(np.abs(T.t - T.h_ + 0.35) - 0.10, "#23402a", 0.8, haut=-0.08, rond=0.05); T.usure("#a9ada9", 0.7, 0.10, 2803, 1.6)
    def cote(T): v(T); d = T.rect(0.7, 0.6, T.w - 0.7, T.h_ - 0.7, 0.2); T.h += 0.14 * lisse(0.12, -0.12, d); T.mettre(np.abs(d) - 0.05, "#23402a", 0.6)
    c = (cote, {"D": 4.5}); o.boite((x0, 0, z0), (x1, 2.9, z1), None, "", a=(av, {"D": 6}), g=c, d=c, r=(v, {"D": 2}))
    e, ym, yh = 0.22, 3.0, 4.2; a0, a1, b0, b1 = x0 - e, x1 + e, z0 - e, z1 + e; h0, h1 = 1.6, 4.2
    def toit(T): v(T); T.mettre(T.h_ - T.t - 0.35, None, haut=0.10, rond=0.1); T.mettre(np.abs(T.t - T.h_ + 0.40) - 0.05, "#23402a", 0.7)
    n = avec(plastique, "#1f2123", 2806, 0.3, 0.4); m = avec(acier, "#b0b3b2", 2807, "t", 0.5); sombre = lambda T: (v(T), setattr(T, "c", T.c * 0.5))
    with o.si_ouvert(): caisse_vide(o, x0, x1, z0, z1, 0.5, 2.9, v, 0.22, 4, fond_fouille("#262a27", 2812, 3, "#9da2a5"))                      # fouillée : il reste deux bricoles au fond
    with o.place(0, 0, o.ouv(0, 1.1), rx=o.ouv(0, -66), pivot=(0, 2.75, b0)):                                           # le couvercle tourne sur sa charnière arrière
        o.plan([(a0, yh, h1), (a1, yh, h1), (a1, 2.75, b1), (a0, 2.75, b1)], toit, D=5); o.plan([(a1, yh, h0), (a0, yh, h0), (a0, 2.75, b0), (a1, 2.75, b0)], v, D=2); o.plan([(a0, yh, h0), (a1, yh, h0), (a1, yh, h1), (a0, yh, h1)], lambda T: (v(T), poussiere(T, 0.2, 2805)), D=4.5)
        o.plan([(a0, yh, h0), (a0, yh, h1), (a0, 2.75, b1), (a0, 2.75, b0)], v, "pignon", D=4); o.plan([(a1, yh, h1), (a1, yh, h0), (a1, 2.75, b0), (a1, 2.75, b1)], v, "pignond", D=4)
        for x in (5.4, 10.0): o.boite((x - 0.25, yh, 2.65), (x + 0.25, 4.85, 3.15), m, "agd", D=4, cle="patte")
        o.boite((5.0, 4.75, 2.5), (10.4, 5.25, 3.3), n, "agdhr", D=5)
        with o.si_ouvert(): o.plan([(a0, 2.75, b1), (a1, 2.75, b1), (a1, 2.75, b0), (a0, 2.75, b0)], sombre, D=3, ao=0.5)
    for x in (4.9, 10.5):
        def fermoir(T): m(T); T.mettre(T.rect(0.18, T.h_ * 0.55, T.w - 0.18, T.h_ - 0.2, 0.05), "#6d7170", 1, haut=-0.08, rond=0.05); T.vis(T.w / 2, 0.35, 0.14)
        o.boite((x - 0.55, 1.75, z1), (x + 0.55, 3.35, z1 + 0.4), m, "gdh", a=(fermoir, {"D": 7}), D=4, cle="fermoir")
    def cle_(T):
        vide(T); y = T.h_ / 2; d = np.minimum(T.trait(1.2, y, T.w - 1.2, y, 0.62), np.minimum(T.disque(1.15, y, 1.0), T.disque(T.w - 1.0, y, 0.85))); d = np.maximum(d, -T.poly([(1.0, y - 0.45), (1.0, y + 0.45), (-0.3, y + 0.55), (-0.3, y - 0.55)])); d = np.maximum(d, -T.disque(T.w - 1.0, y, 0.42)); k = T.m(d, 0.2); T.c = mel(T.c, hexa("#9da2a5") * (0.8 + 0.35 * bruit3(T.P, 1.6, 2809, 3))[..., None], k); T.a = np.maximum(T.a, k); T.h += 0.25 * lisse(0, 0.2, -d)
    with o.place(9.6, 0.22, 6.9, ry=14): o.plan([(-2.9, 0, -1.1), (2.9, 0, -1.1), (2.9, 0, 1.1), (-2.9, 0, 1.1)], cle_, D=6)
    with o.place(4.0, 0.42, 6.8, ry=-24): tube(o, (-0.6, 0, 0), (1.3, 0, 0), 0.42, avec(plastique, "#b8492c", 2811, 0.35), 6, 5, "ab"); tube(o, (1.3, -0.1, 0), (3.6, -0.25, 0), 0.14, m, 4, 4, "b")


# ------------------------------------------------------------------------------------------------ outils de jardin
@meuble("t2_outils_jardin", (1, 2, 1), matiere="bois")
def t2_outils_jardin(o):
    """Bêche, fourche et râteau contre le mur, arrosoir de zinc, pots de terre, sac de terreau entamé."""
    man = fil_bois("#a5804f", "#745231", 2831, 0.8); fer = avec(fonte, "#6d6a63", 2832, 0.7); zinc = avec(fonte, "#9aa09f", 2833, 0.12)
    def manche(a, b, r=0.38): tube(o, a, b, r, man, 5, 3.4, "b", cle="manche")
    def lame(T):
        vide(T); d = T.poly([(0.1, 0.25), (T.w - 0.1, 0.25), (T.w - 0.25, T.h_ * 0.72), (T.w * 0.5, T.h_ - 0.05), (0.25, T.h_ * 0.72)]); L = Copie(T); fer(L); T.c = mel(T.c, L.c, T.m(d)); T.a = np.maximum(T.a, T.m(d, 0.2)); T.mettre(np.maximum(d, T.h_ * 0.62 - T.t + 0.5 * np.sin(T.s * 1.7)), "#5a4632", 0.75); T.mettre(np.maximum(d, np.abs(T.s - T.w / 2) - 0.32 - 0.5 * np.clip(1 - T.t / T.h_ * 2.5, 0, 1)), None, haut=0.35, rond=0.3)
    # bêche, fer en bas
    with o.place(3.0, 0.2, 5.6, rx=-13, rz=3):
        manche((0, 5.4, 0), (0, 17.6, 0)); o.plan([(-2.0, 6.2, 0.25), (2.0, 6.2, 0.25), (2.0, 0, 0.35), (-2.0, 0, 0.35)], lame, D=5, double=True)
        def poignee_d(T): vide(T); L = Copie(T); man(L); d = np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.5)) - 0.32; k = T.m(d, 0.2); T.c = mel(T.c, L.c, k); T.a = np.maximum(T.a, k); T.h += 0.2 * lisse(0, 0.2, -d)
        ajouree(o.plan([(-1.5, 20.0, 0), (1.5, 20.0, 0), (1.5, 17.4, 0), (-1.5, 17.4, 0)], poignee_d, D=5, double=True))
    # râteau, dents en l'air
    with o.place(6.6, 0, 5.2, rx=-12, rz=-3):
        manche((0, 0, 0), (0, 20.6, 0)); o.boite((-3.6, 20.4, -0.35), (3.6, 21.2, 0.35), fer, "agdhr", D=4)
        def dents(T): vide(T); k = (np.abs((T.s / 0.72) % 1 - 0.5) * 0.72 < 0.17); L = Copie(T); fer(L); T.c = np.where(k[..., None], L.c, T.c); T.a = np.where(k, 1.0, 0.0)
        ajouree(o.plan([(-3.6, 21.2, 0.3), (3.6, 21.2, 0.3), (3.6, 21.1, 2.3), (-3.6, 21.1, 2.3)], dents, D=5, double=True))
    # fourche
    with o.place(10.4, 0.2, 5.4, rx=-13, rz=-5):
        manche((0, 6.0, 0), (0, 19.4, 0))
        def fourche(T):
            vide(T); L = Copie(T); fer(L); d = np.minimum(np.abs(T.rect(0.4, 0.9, T.w - 0.4, T.h_ + 3, 1.0)) - 0.24, T.trait(T.w / 2, 0, T.w / 2, 1.0, 0.7)); [T.__setattr__("_d", 0) for _ in ()]
            for x in (T.w * 0.36, T.w * 0.64): d = np.minimum(d, T.trait(x, 1.0, x, T.h_, 0.42))
            k = T.m(d, 0.2); T.c = mel(T.c, L.c, k); T.a = np.maximum(T.a, k); T.h += 0.25 * lisse(0, 0.2, -d)
        ajouree(o.plan([(-1.8, 6.6, 0.1), (1.8, 6.6, 0.1), (1.8, 0, 0.3), (-1.8, 0, 0.3)], fourche, D=5, double=True))
    # arrosoir
    with o.place(13.0, 0, 6.2, ry=-32):
        def corps(T): zinc(T); [T.mettre(np.abs(T.t - y) - 0.14, None, haut=0.16, rond=0.12) for y in (0.5, T.h_ * 0.55, T.h_ - 0.3)]; T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.2, "#7d8382", 0.4)
        def fond_a(T): zinc(T); T.mettre(T.disque(T.w / 2, T.h_ * 0.62, T.w * 0.36), "#15181a", 1, haut=-0.2, rond=0.2)
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.95, 4.6), (2.15, 0)], 8, corps, haut=fond_a, D=4, plein=False); tube(o, (0.6, 0.9, 1.9), (0.9, 5.4, 5.6), 0.5, zinc, 5, 4, r1=0.32)
        def pomme(T): zinc(T); [T.mettre(T.disque(T.w / 2 + a, T.h_ / 2 + b, 0.13), "#15181a", 1) for a in (-0.6, -0.2, 0.2, 0.6) for b in (-0.6, -0.2, 0.2, 0.6) if a * a + b * b < 0.7]
        o.cylindre((0.88, 5.2, 5.4), (0.05, 0.62, 0.78), [(1.05, 0.9), (0.35, 0)], 6, zinc, haut=pomme, D=5, plein=False)
        def anse(T): vide(T); d = np.minimum(ligne_souple(T, [(0.4, T.h_ - 0.3), (0.6, 1.2), (T.w * 0.45, 0.35), (T.w - 0.6, 1.6)]) - 0.24, 9); k = T.m(d, 0.2); L = Copie(T); zinc(L); T.c = mel(T.c, L.c, k); T.a = np.maximum(T.a, k)
        ajouree(o.plan([(0, 7.6, -2.6), (0, 7.6, 1.8), (0, 3.6, 1.8), (0, 3.6, -2.6)], anse, D=5, double=True))
    # pots de terre emboîtés, l'un cassé
    def terre(T): T.fond("#a65f3d"); voile(T, 0.16, 2841, 0.4); T.c = mel(T.c, hexa("#cdb49a"), 0.35 * lisse(0.55, 0.8, bruit3(T.P, 0.9, 2842, 3))); T.grain(0.05, 5, 2843); T.mettre(np.abs(T.t - 0.95) - 0.05, "#5f3018", 0.7) if T.h_ > 2 else None
    def terreau(T): T.fond("#33271c"); T.grain(0.3, 2.5, 2844, 3); T.mettre(np.abs(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - T.w * 0.47) - 0.14, "#a65f3d", 1)
    with o.place(6.9, 0, 9.6): o.cylindre((0, 0, 0), (0, 1, 0), [(1.75, 3.2), (1.7, 2.2), (1.15, 0)], 7, terre, haut=terreau, D=4, plein=False)
    with o.place(10.2, 1.4, 12.6, rx=84, ry=28): o.cylindre((0, 0, 0), (0, 1, 0), [(1.55, 2.8), (1.0, 0)], 7, terre, haut=terreau, bas=terre, D=4, plein=False)
    # sac de terreau
    def sac(T): plastique(T, "#5f7a3f", 2851, 0.35); q = bruit3(T.P, (0.7, 0.35, 0.7), 2852, 3); T.h += 0.5 * q; T.c *= (0.84 + 0.32 * q)[..., None]
    def face_sac(T): sac(T); T.mettre(T.rect(0.3, T.h_ * 0.16, T.w - 0.3, T.h_ * 0.36, 0.1), "#e4e0cf", 0.92); lignes(T, 0.6, T.h_ * 0.19, T.w - 0.6, T.h_ * 0.34, 0.36, "#33501f", 0.85, 3, 0.16, 0); T.mettre(T.poly([(T.w * 0.5, T.h_ * 0.45), (T.w * 0.68, T.h_ * 0.62), (T.w * 0.5, T.h_ * 0.80), (T.w * 0.32, T.h_ * 0.62)]), "#c9d79a", 0.9); T.mettre(np.abs(T.s - T.w * 0.5) - 0.06, "#5f7a3f", 0.8)
    with o.place(2.9, 0, 10.2, ry=16): o.coussin((-1.9, 0, -1.3), (1.9, 4.6, 1.3), sac, 0.7, "agdr", D=4, a=face_sac, h=lambda T: (T.fond("#33271c"), T.grain(0.3, 2.5, 2853, 3), T.mettre(-T.rect(0.25, 0.2, T.w - 0.25, T.h_ - 0.2, 0.2), "#5f7a3f", 1)))
    ajouree(o.plan([(8.4, 0.1, 12.4), (14.6, 0.1, 12.4), (14.6, 0.1, 15.6), (8.4, 0.1, 15.6)], lambda T: flaque(T, "#3a2c1f", 2855, 0.12, 0.6), D=3.5))


# ------------------------------------------------------------------------------------------------ boîte aux lettres
@ouvrable("t2_boite_aux_lettres", (1, 2, 1), matiere="metal")
def t2_boite_aux_lettres(o):
    """Boîte aux lettres de campagne sur son poteau, porte pendante, courrier jamais relevé."""
    b = fil_bois("#7f6a50", "#54412d", 2871, 0.7, 0.7, 0.3); v = avec(peinture, "#4b7350", 2872, 1.0, 0.2); x0, x1, y0, ym, z0, z1 = 5.3, 10.1, 12.6, 15.8, 3.6, 12.0; cx = (x0 + x1) / 2; r = (x1 - x0) / 2
    o.boite((cx - 0.95, 0, 6.6), (cx + 0.95, y0, 8.5), b, "agdr", D=3.6); o.barre((cx, 8.6, 7.6), (cx, 12.4, 10.8), 1.0, 1.0, b, "ahrb", haut=(0, 0.6, -0.8), D=3.4); o.boite((x0 + 0.5, y0 - 0.45, 4.2), (x1 - 0.5, y0, 11.6), b, "agdb", D=3)
    arc = [(x0, y0), (x0, ym)] + [(cx - r * math.cos(math.pi * k / 5), ym + r * 0.98 * math.sin(math.pi * k / 5)) for k in range(1, 5)] + [(x1, ym), (x1, y0)]
    def tole_(T): v(T); T.mettre(np.minimum(np.abs(T.s - 0.5), np.abs(T.s - T.w + 0.5)) - 0.10, None, haut=0.10, rond=0.1)
    def flanc(T): tole_(T); T.texte("27", T.w * 0.5, T.h_ * 0.55, 1.5, "#ddd8c6", force=0.9)
    for i, ((xa, ya), (xb, yb)) in enumerate(zip(arc[:-1], arc[1:])): o.plan([(xb, yb, z0), (xb, yb, z1), (xa, ya, z1), (xa, ya, z0)] if i < 3 else [(xa, ya, z1), (xa, ya, z0), (xb, yb, z0), (xb, yb, z1)] if i > 3 else [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], flanc if i in (0, 6) else tole_, D=4.2)
    o.bouchon([(x, y, z0) for x, y in arc[::-1]], v, D=2)
    # dedans : fond noir, courrier
    S_ = lambda T: (T.fond("#1d221d"), T.grain(0.1, 3, 5)); 
    with o.si_ferme(): o.bouchon([(x, y, z1 - 0.05) for x, y in arc], lambda T: (S_(T), liasse(T)), D=5, ao=0.4)
    with o.si_ouvert(): o.bouchon([(x, y, z1 - 0.05) for x, y in arc], lambda T: (S_(T), T.ombre_bord(0.3, 0.8)), D=5, ao=0.4)
    def enveloppe(T, g=1): papier(T, ("#e2dcca", "#d6c29a", "#dfe3e0")[g % 3], 2873 + g, 0.15); T.mettre(np.minimum(T.trait(0, 0, T.w / 2, T.h_ * 0.55), T.trait(T.w, 0, T.w / 2, T.h_ * 0.55)) - 0.05, "#8a8472", 0.6); T.mettre(T.rect(T.w - 0.9, 0.2, T.w - 0.2, 0.9), ("#8d3a30", "#3b5f7a", "#4b7350")[g % 3], 0.9); lignes(T, T.w * 0.3, T.h_ * 0.6, T.w * 0.75, T.h_ * 0.9, 0.3, "#4a4e55", 0.8, g, 0.1, 0)
    for i, (x, y, rz, l) in enumerate(((7.0, 13.0, 3, 1.6), (8.2, 13.5, -7, 1.1), (7.6, 14.1, 5, 1.9))):
        with o.si_ferme(), o.place(x, y, z1 - 0.6, rz=rz): o.boite((-1.5, 0, -1), (1.5, 0.16, l), None, "", h=((lambda T, i=i: enveloppe(T, i)), {"D": 6}), a=(avec(uni("#b9b29c")), {"D": 4}), b=(avec(uni("#a8a18c")), {"D": 2}))
    def battant_(T): vide(T); d = np.minimum(T.poly([(0, 0), (T.w, 0), (T.w, T.h_ * 0.52), (0, T.h_ * 0.52)]), np.maximum(np.hypot(T.s - T.w / 2, T.t - T.h_ * 0.52) - T.w / 2, 0 * T.s - 9)); k = T.m(d, 0.2); L = Copie(T); v(L); T.c = mel(T.c, L.c, k); T.a = np.maximum(T.a, k); T.mettre(np.abs(d + 0.45) - 0.08, "#2c4a32", 0.7, haut=-0.1, rond=0.05); T.mettre(T.rect(T.w / 2 - 0.5, T.h_ - 1.5, T.w / 2 + 0.5, T.h_ - 1.0, 0.15), "#a9ada9", 1, haut=0.2, rond=0.1)
    with o.place(cx, y0 + 0.1, z1, rx=o.ouv(68, 86)): o.plan([(-r, 0, 0), (r, 0, 0), (r, -5.4, 0), (-r, -5.4, 0)], battant_, D=4.6, double=True)
    rg = avec(peinture, "#a5382b", 2876, 0.6, 0.15); o.boite((x1 + 0.02, 14.0, 6.4), (x1 + 0.3, 18.3, 6.9), rg, "adgh", D=4); o.boite((x1 + 0.02, 16.8, 6.9), (x1 + 0.3, 18.3, 9.0), rg, "adhb", D=4)
    with o.place(8.6, 0.06, 11.6, ry=24): o.plan([(-1.5, 0, -1), (1.5, 0, -1), (1.5, 0, 1), (-1.5, 0, 1)], lambda T: enveloppe(T, 1), D=6)
    with o.place(6.6, 0.12, 12.8, ry=-38): o.plan([(-1.5, 0, -1), (1.5, 0, -1), (1.5, 0, 1), (-1.5, 0, 1)], lambda T: enveloppe(T, 0), D=6)
    for a, z in ((0, 8.8), (90, 7.5)):
        with o.place(cx, 0, z, ry=a): ajouree(o.plan([(-3.2, 3.4, 0), (3.2, 3.4, 0), (3.2, 0, 0), (-3.2, 0, 0)], lambda T: feuillage(T, 2877, 22, sec=0.4, haut=0.95, large=0.16), "herbe", 5, double=True, ao=0.3))


def liasse(T):
    """Courrier entassé, vu par la tranche."""
    r = np.random.default_rng(12); y = T.h_ - 0.2
    while y > T.h_ * 0.42:
        e = r.uniform(0.16, 0.34); x = r.uniform(0.3, 0.8); T.mettre(T.rect(x, y - e, T.w - r.uniform(0.3, 0.9), y - 0.04), ("#dcd6c4", "#c9b98f", "#b9c2c6", "#e4dfd0", "#a8503f")[int(r.integers(5))], 1, haut=0.1, rond=0.05); y -= e


# ------------------------------------------------------------------------------------------------ vieux frigo vert
def rond_devant(x0, x1, zb, zf, b, e, y): return [(x0, y, zb), (x0, y, zf - e), (x0 + b, y, zf), (x1 - b, y, zf), (x1, y, zf - e), (x1, y, zb)]


def bloc_arrondi(o, x0, x1, y0, y1, zb, zf, b, e, h, pf, pc, D=3.6, dos=None, dessous=None, dessus=None, cotes=(0, 1, 2, 3, 4), cle=None):
    """Meuble aux arêtes de devant et du dessus cassées ; pf : devant, pc : le reste."""
    B_, M_, H_ = rond_devant(x0, x1, zb, zf, b, e, y0), rond_devant(x0, x1, zb, zf, b, e, y1 - h), rond_devant(x0 + h, x1 - h, zb, zf - h, b, e, y1); c = lambda q: None if cle is None else (cle, q)
    for i in range(5):
        if i in cotes: o.plan([M_[i], M_[i + 1], B_[i + 1], B_[i]], pf if i == 2 else pc, c(i), D=D if i != 2 else D + 1)
        o.plan([H_[i], H_[i + 1], M_[i + 1], M_[i]], pc, c(("h", i)), D=D)
    o.plan([H_[0], H_[5], H_[4], H_[1]], dessus or pc, c("t"), D=D); o.plan([H_[1], H_[4], H_[3], H_[2]], dessus or pc, c("t2"), D=D)
    if dos: o.plan([H_[5], H_[0], B_[0], B_[5]], dos, c("dos"), D=1.4)


@ouvrable("t2_frigo", (1, 2, 1), matiere="metal")
def t2_frigo(o):
    """Réfrigérateur vert pâle des années cinquante, arrondi, porte entrebâillée ; un poste de radio et une bouteille dessus."""
    def em(T): tole(T, "#9db59a", 2901, 0.45, "#7a5a3c", 0.12, 0.25); T.c = mel(T.c, hexa("#7a5a3c"), 0.75 * lisse(4.5, 0.4, T.P[..., 1]) * lisse(0.50, 0.66, bruit3(T.P, 0.9, 2902, 4))); T.c = mel(T.c, hexa("#c9d2bb"), 0.25 * lisse(0.55, 0.8, bruit3(T.P, 0.2, 2903, 2)))
    x0, x1 = 3.0, 13.0; ch = avec(acier, "#bfc3c2", 2904, "t", 0.6)
    bloc_arrondi(o, x0, x1, 1.0, 29.6, 0.6, 7.6, 1.0, 0.8, 1.2, em, em, 3.2, dos=em, cotes=(0, 1, 3, 4)); o.boite((x0 + 0.4, 0, 1.2), (x1 - 0.4, 1.0, 7.4), avec(uni("#191a1a")), "agd", D=1.5)
    # dedans, vu par l'entrebâillement
    ded = lambda T: (T.fond("#cfd3c8"), voile(T, 0.10, 2905), T.crasse(0.35, 2906, 0.6, 0.6, (0.32, 0.27, 0.16)), T.ombre_bord(0.35, 1.2))
    cavite(o, x0 + 0.9, 2.2, 1.6, x1 - 0.9, 28.2, 7.55, ded, "rgdb", 2.4, 0.7)
    def grille(T): vide(T); d = np.minimum(np.abs((T.s / 0.9) % 1 - 0.5) * 0.9 - 0.10, np.minimum(T.t, T.h_ - T.t) - 0.18); k = d < 0; T.c = np.where(k[..., None], hexa("#aeb3b0"), T.c); T.a = np.where(k, 1.0, 0.0)
    for y in (9.6, 17.2): ajouree(o.plan([(x0 + 0.9, y, 1.7), (x1 - 0.9, y, 1.7), (x1 - 0.9, y, 7.3), (x0 + 0.9, y, 7.3)], grille, "grille", 4, double=True, ao=0.3))
    with o.si_ferme():
        with o.place(4.4, 9.7, 6.9): boite_seule(o, "", 1)
        with o.place(4.3, 17.3, 7.0): silhouettes(o, "lait", 4.4, 5.4, lait, ((-0.7, 0), (-2.4, 1)), 6)
    # porte
    def face(T):
        em(T); m = T.w / 2; T.mettre(np.abs(T.t - 9.3) - 0.10, "#5f7560", 0.8, haut=-0.12, rond=0.06); [T.mettre(np.abs(T.s - m - a) - 0.16, "#c3c7c5", 0.95, haut=0.14, rond=0.12) for a in (-1.3, 0, 1.3)] if False else None; T.mettre(T.rect(m - 2.2, 2.0, m + 2.2, 3.1, 0.3), "#c3c7c5", 1, haut=0.12, rond=0.15, brillant=0.5); lignes(T, m - 1.8, 2.25, m + 1.8, 2.9, 0.6, "#5a6a5a", 0.7, 4, 0.24, 0)
        T.mettre(T.rect(1.0, 11.6, 4.4, 15.9, 0.03), "#e8e3d2", 1); T.mettre(T.disque(2.7, 11.9, 0.32), "#a5382b", 1, haut=0.12, rond=0.2); T.mettre(np.minimum(T.trait(1.6, 15.0, 3.8, 15.0) - 0.08, np.minimum(np.abs(T.disque(2.1, 13.3, 0.5)) - 0.07, T.poly([(2.7, 14.9), (3.3, 13.6), (3.9, 14.9)]))), "#3f6f9a", 0.85); T.mettre(T.trait(1.9, 14.9, 1.9, 14.0) - 0.07, "#4f7a3f", 0.85); T.mettre(T.disque(6.6, 12.6, 0.36), "#c79f2b", 1, haut=0.12, rond=0.2); T.mettre(T.rect(5.6, 12.9, 7.7, 14.6, 0.02), "#d9d2b2", 1); lignes(T, 5.8, 13.2, 7.5, 14.4, 0.34, "#5a5a60", 0.85, 6, 0.12, 0)
    with o.place(0, 0, 0):
        with o.place(x1, 0, 7.7, ry=o.ouv(17, 74)):
            w = x1 - x0; bloc_arrondi(o, -w, 0, 1.3, 29.3, 0, 1.5, 1.0, 0.8, 1.1, face, em, 3.4)
            def joint(T): T.fond("#c9cabd"); T.crasse(0.3, 2911, 0.6, 0.6, (0.3, 0.26, 0.16)); T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.5)) - 0.22, "#5a5f58", 0.8, haut=0.1, rond=0.1); [T.mettre(np.abs(T.t - y) - 0.35, "#e2e4da", 0.9, haut=0.2, rond=0.1) for y in (8, 15, 22)]
            o.plan([(0, 28.2, 0), (-w, 28.2, 0), (-w, 1.3, 0), (0, 1.3, 0)], joint, D=2.4); o.boite((-w + 0.7, 15.4, 1.5), (-w + 1.5, 20.0, 2.4), ch, "agdhb", D=4.5)
    # dessus : poste de radio, bouteille
    def poste(T):
        bois(T, "#6d452a", "#3f2616", g=2915, contraste=0.5, use=0.4); T.mettre(T.rect(0.4, 0.4, T.w * 0.62, T.h_ - 0.45, 0.2), "#b8a67c", 1, haut=-0.05); T.mettre(np.maximum(T.rect(0.5, 0.5, T.w * 0.60, T.h_ - 0.55, 0.2), np.abs((T.t * 1.8) % 1 - 0.5) - 0.2), "#8a7850", 0.7); T.mettre(T.rect(T.w * 0.67, 0.5, T.w - 0.35, 1.5, 0.05), "#d9cf9f", 1); T.mettre(np.abs(T.s - T.w * 0.80) - 0.04, "#a5382b", 1) if False else None; [T.mettre(T.disque(T.w * q, 2.4, 0.36), "#2b1a10", 1, haut=0.2, rond=0.2) for q in (0.74, 0.90)]
    bo = avec(bois, "#6d452a", "#3f2616", g=2915, contraste=0.5, use=0.4)
    with o.place(5.4, 29.6, 3.6, ry=8): o.boite((-2.4, 0, -1.4), (2.4, 3.2, 1.4), bo, "agdhr", a=(poste, {"D": 6}), D=4)
    with o.place(10.2, 30.25, 3.4, ry=24): bouteille(o, "#3f5a34", couchee=True)


def lait(T, k):
    """Brique et bouteille de lait."""
    b = T.h_; d = T.rect(0.2 + 0.2 * k, b - 4.6, 1.9 + 0.2 * k, b, 0.04); q = T.m(d, 0.2); T.c = mel(T.c, hexa("#dfe2dc"), q); T.a = np.maximum(T.a, q); T.mettre(np.maximum(d, np.abs(T.t - b + 1.6) - 0.9), "#3f7fae", 1); T.mettre(np.maximum(d, T.t - b + 3.8), "#b9bdb8", 0.7); peindre_corps(T, T.rect(2.5, b - 3.6, 4.1, b, 0.2), "#d6d8cf", 3.3, 1.6); peindre_corps(T, T.rect(2.95, b - 4.8, 3.65, b - 3.4, 0.1), "#c9ccc6", 3.3, 0.7); peindre_corps(T, T.rect(2.85, b - 5.2, 3.75, b - 4.6, 0.1), "#a5382b", 3.3, 0.9)


def bouteille(o, coul="#3f5a34", couchee=False, eti="#d9cfb0", h=5.2, r=0.72, n=6):
    """Bouteille de vin ou de bière."""
    def p(T): plastique(T, coul, 2921, 0.5); T.mettre(np.abs(T.t - T.h_ * 0.55) - T.h_ * 0.26, eti, 0.95) if T.h_ > 2 else None; T.mettre(np.abs(T.t - T.h_ * 0.45) - 0.10, "#7a3a2c", 0.8) if T.h_ > 2 else None
    with o.piece("bout%s%s%d%d" % (coul, eti, round(h * 10), n)):
        with o.place(0, 0, 0, rz=90 if couchee else 0): o.cylindre((0, 0, 0), (0, 1, 0), [(r * 0.38, h), (r * 0.42, h * 0.74), (r, h * 0.56), (r, 0)], n, p, haut=avec(uni("#2a2018")), bas=p if couchee else None, D=4.5, plein=False)


# ------------------------------------------------------------------------------------------------ sacs de grain
def sac_couche(o, w, h, p, face, cle, g=1):
    """Sac plein, couché : ventre bombé, bouts pincés."""
    a = np.random.default_rng(g); R = lambda y, kx, kz, c, j=0.0: [(q[0] * a.uniform(0.98, 1.02), y * a.uniform(1 - j, 1 + j), q[2]) for q in ovale(0, y, 0, w / 2 * kx, p / 2 * kz, 8, 0.5, c)]
    A_, B_, C_ = R(h, 0.88, 0.70, 0.60), R(h * 0.52, 1.0, 1.0, 0.72, 0.06), R(0.05, 0.93, 0.88, 0.64)
    with o.piece("sac" + cle): o.bouchon(A_[::-1], face, D=3.6); o.gaine([A_, B_, C_], face, D=3.6, sauf=(5,))


@meuble("t2_sacs_grain", (1, 1, 1), matiere="tissu")
def t2_sacs_grain(o):
    """Sacs de jute empilés ; celui du dessus est ouvert et le blé a coulé."""
    def jute(T):
        toile_jute(T, "#a88f62", 2941); T.crasse(0.22, 2942, 0.6, 0.6, (0.28, 0.21, 0.12)); X = np.abs(T.P[..., 0] - 8)
        if np.abs(T.n[0]) < 0.75: T.mettre(np.abs(X - 5.3) - 0.24, "#4f6478", 0.75); T.mettre(np.abs(X - 4.6) - 0.08, "#4f6478", 0.7)
    def marque(txt):
        def f(T):
            jute(T)
            if T.n[2] > 0.5 and T.n[1] > 0.02 and abs(T.n[0]) < 0.2 and T.w > 4: T.texte(txt, T.w / 2, T.h_ * 0.52, 1.5, "#33291e", force=0.85, etire=0.92)
        return f
    for x, y, z, ry, txt, g in ((7.8, 0, 5.4, -2, "BLÉ", 1), (8.2, 3.3, 5.2, 3, "ORGE", 2)):
        with o.place(x, y, z, ry=ry): sac_couche(o, 15.4, 3.8, 9.8, marque(txt), "g%d" % g, g)
    # sac ouvert, dessus : la gueule à droite, le blé coule
    def grain(T): T.fond("#b98d45"); q = bruit3(T.P, 3.4, 2945, 2); T.c *= (0.76 + 0.44 * q)[..., None]; T.h += 0.3 * q
    with o.place(6.4, 6.7, 5.2, ry=-6): sac_couche(o, 11.8, 3.2, 8.6, jute, "haut", 5)
    with o.place(11.2, 7.9, 5.7, rz=-64, ry=-30): o.gaine([ovale(0, 2.5, 0, 1.45, 1.45, 8), ovale(0, 1.2, 0, 1.15, 1.15, 8), ovale(0, -0.8, 0, 1.7, 2.2, 8)], jute, D=3.6); o.bouchon(ovale(0, 2.3, 0, 1.4, 1.4, 8)[::-1], grain, D=4)
    bande(o, [(13.4, 7.8, 7.4), (13.5, 6.6, 8.6), (13.5, 4.0, 10.3), (13.4, 1.4, 10.6)], 1.9, grain, 4); o.gaine([ovale(13.2, 2.2, 9.9, 0.5, 0.4, 6), ovale(13.0, 0.9, 10.0, 1.7, 1.2, 6), ovale(12.8, 0.02, 10.2, 3.1, 1.9, 6)], grain, D=4, sauf=(4,))


# ------------------------------------------------------------------------------------------------ glacière
@ouvrable("t2_glaciere", (1, 1, 1), matiere="metal")
def t2_glaciere(o):
    """Glacière de pique-nique verte, couvercle blanc posé de travers sur des bouteilles."""
    ve = lambda T: (plastique(T, "#3f7a55", 2961, 0.3, 0.5), T.crasse(0.22, 2962, 0.6, 0.8, (0.25, 0.21, 0.13)), T.usure("#7fae8c", 0.5, 0.10, 2963, 1.6)); bl = lambda T: (plastique(T, "#d9d7ca", 2964, 0.3, 0.2), T.crasse(0.22, 2965, 0.5, 0.3, (0.40, 0.34, 0.22)))
    def coins(cx, y, cz, rx, rz, b): return [(cx - rx, y, cz + rz - b), (cx - rx + b, y, cz + rz), (cx + rx - b, y, cz + rz), (cx + rx, y, cz + rz - b), (cx + rx, y, cz - rz + b), (cx + rx - b, y, cz - rz), (cx - rx + b, y, cz - rz), (cx - rx, y, cz - rz + b)]
    R = lambda y, rx, rz, b=1.0: coins(7.8, y, 4.1, rx, rz, b)
    def corps(T):
        ve(T); d = np.abs(T.t - T.h_ * 0.30) - 0.10; T.mettre(d, "#2a5239", 0.7, haut=-0.1, rond=0.06)
        if T.n[2] > 0.95 and T.w > 5: T.mettre(T.rect(T.w / 2 - 1.5, T.h_ * 0.44, T.w / 2 + 1.5, T.h_ * 0.82, 0.3), "#d9d7ca", 0.95, haut=0.05, rond=0.08); [T.mettre(T.trait(T.w / 2 + 0.55 * math.cos(a) * -1, T.h_ * 0.63 + 0.55 * math.sin(a) * -1, T.w / 2 + 0.55 * math.cos(a), T.h_ * 0.63 + 0.55 * math.sin(a), 0.12), "#3f7a9a", 0.95) for a in (0, math.pi / 3, 2 * math.pi / 3)]
    o.gaine([R(4.5, 5.2, 3.7), R(0.05, 4.7, 3.3)], corps, D=4.2, sauf=(5,)); o.gaine([R(4.9, 5.35, 3.85), R(4.3, 5.35, 3.85)], bl, D=4, sauf=(5,))
    def dedans(T):
        T.fond("#b9c1bd"); T.ombre_bord(0.3, 0.6); T.mettre(-T.rect(0.55, 0.55, T.w - 0.55, T.h_ - 0.55, 0.8), "#d9d7ca", 1)
        for x, y, c in ((2.0, 2.2, "#3f5a34"), (2.2, 4.6, "#a8322a"), (3.9, 3.3, "#7a4a22"), (4.2, 5.4, "#3f5a34"), (5.7, 2.0, "#c9ccce")): T.mettre(T.disque(x, y, 0.82), c, 1, haut=0.35, rond=0.6); T.mettre(T.disque(x, y, 0.34), "#d0a02c", 1, haut=0.2, rond=0.2)
    with o.si_ferme():
        o.bouchon(R(4.88, 5.33, 3.83)[::-1], dedans, D=4.4, ao=0.5)
        with o.place(3.9, 4.8, 5.2, rz=10): bouteille(o, "#3f5a34", h=1.6, r=0.5)
    with o.si_ouvert():                                                                                     # fouillée : cuve vide, un fond d'eau
        cuve_vide(o, R(4.88, 5.0, 3.5), R(1.0, 4.5, 3.1), bl, lambda T: (T.fond("#8f9a97"), T.grain(0.06, 3, 2971), T.mettre(bruit3(T.P, 0.5, 2972, 3) - 0.52, "#5f7078", 0.7), T.ombre_bord(0.4, 0.9)))
    with o.place(*o.ouv((9.0, 4.85, 3.9), (7.8, 4.95, 4.25)), **o.ouv(dict(ry=-13, rz=-3, rx=2), dict(rx=-76, pivot=(0, 0, -3.75)))):
        L = lambda y, k: coins(0, y, 0, 4.5 * k, 3.75 * k, 1.0 * k)
        with o.si_ouvert(): o.bouchon(L(0.0, 1.0), lambda T: (bl(T), setattr(T, "c", T.c * 0.62), T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.6)) - 0.12, "#8d8f84", 0.7)), D=3)
        o.gaine([L(1.25, 0.90), L(0.85, 1.0), L(0.0, 1.0)], bl, D=3.8); o.bouchon(L(1.25, 0.90)[::-1], lambda T: (bl(T), T.mettre(np.abs(T.rect(1.0, 0.9, T.w - 1.0, T.h_ - 0.9, 0.6)) - 0.14, None, haut=-0.12, rond=0.1), poussiere(T, 0.15, 2969)), D=3.8)
    gr = avec(plastique, "#c9c7ba", 2970, 0.3, 0.3)
    for x in (2.42, 13.18): o.barre((x, 3.5, 4.1), (x, 1.9, 7.75), 0.45, 0.3, gr, "arh", haut=(1 if x > 8 else -1, 0, 0), D=4, cle="bras")
    o.barre((2.3, 1.85, 7.85), (13.3, 1.85, 7.85), 0.3, 0.5, gr, "ahbgd", D=4)


# ------------------------------------------------------------------------------------------------ coffre de jardin
@ouvrable("t2_coffre_jardin", (2, 1, 1), matiere="bois")
def t2_coffre_jardin(o):
    """Coffre à coussins en lames vertes, couvercle entrouvert ; un tuyau d'arrosage en sort."""
    v = lambda T: (peinture(T, "#5d7f5f", 2981, 0.5, 0.2)); x0, x1, z0, z1, y1 = 4.2, 27.6, 0.5, 9.8, 7.4
    def lames(T):
        L = Copie(T); bois(T, "#6f9070", "#54745a", g=2982, planches=T.h_ / 4, contraste=0.35, use=0.5); T.usure("#a08a66", 0.75, 0.16, 2983, 1.2); T.crasse(0.3, 2984, 0.8, 1.0, (0.24, 0.21, 0.13)); T.c = mel(T.c, hexa("#54633a"), 0.5 * lisse(2.4, 0.0, T.P[..., 1]) * lisse(0.4, 0.7, bruit3(T.P, 0.7, 2985, 3)))
        for x in ((0.5, T.w / 2, T.w - 0.5) if T.w > 12 else (0.5, T.w - 0.5)): T.mettre(np.abs(T.s - x) - 0.45, "#5d7f5f", 0.85, haut=0.16, rond=0.1); [T.vis(x, y, 0.15) for y in (T.h_ * 0.125, T.h_ * 0.375, T.h_ * 0.625, T.h_ * 0.875)]
    c = (lames, {"D": 3.4}); o.boite((x0, 0.4, z0), (x1, y1, z1), None, "", a=(lames, {"D": 4}), g=c, d=c, r=(lames, {"D": 1.2}))
    def dedans(T): T.fond("#1f2520"); linge_vrac(T, 2986, ("#a8a08a", "#7f9a86", "#a8a08a", "#c9b98f")); T.ombre_bord(0.45, 1.2)
    with o.si_ferme(): o.plan([(x0 + 0.3, y1 - 0.3, z0 + 0.3), (x1 - 0.3, y1 - 0.3, z0 + 0.3), (x1 - 0.3, y1 - 0.3, z1 - 0.1), (x0 + 0.3, y1 - 0.3, z1 - 0.1)], dedans, D=2.4)
    with o.si_ouvert(): caisse_vide(o, x0, x1, z0, z1, 1.2, y1, lames, 0.4, 2.2, fond_fouille("#232822", 2992, 3, "#a8a08a"))
    with o.place((x0 + x1) / 2, y1, z0 + o.ouv(0, 0.6), rx=o.ouv(-7.5, -54)):
        w = (x1 - x0) / 2 + 0.4; o.coussin((-w, 0, -0.2), (w, 1.4, 10.0), v, 0.6, "agdr", D=3.4, h=lambda T: (lames(T), poussiere(T, 0.3, 2988))); o.boite((-w + 0.1, 0, 0), (w - 0.1, 0.05, 9.8), avec(uni("#39503c")), "b", D=1); o.boite((-1.6, -0.7, 10.0), (1.6, 0.6, 10.4), avec(acier, "#8d9290", 2989, "s", 0.4), "agdhb", D=5)
    for x in (x0 + 0.4, x1 - 1.9): o.boite((x, 0, z1 - 2.0), (x + 1.5, 0.45, z1 - 0.3), avec(uni("#33382f")), "agd", D=2, cle="pied")
    tu = lambda T: (T.fond("#7a9a3f"), T.mettre(np.abs(T.t % 1.4 - 0.7) - 0.12, "#a9c25a", 0.7), T.c.__imul__((0.85 + 0.3 * bruit3(T.P, 1.2, 2990, 2))[..., None]))
    fil(o, [(20.6, 7.3, 8.6), (21.0, 8.1, 9.9), (21.4, 6.4, 10.5), (21.2, 2.4, 10.5), (19.6, 0.5, 10.6), (16.2, 0.45, 10.5)], 0.42, tu, 5, 3.5); tube(o, (16.4, 0.45, 10.5), (14.6, 0.45, 10.4), 0.55, avec(plastique, "#c79f2b", 2991, 0.3), 6, 4, "b", cle="embout")


# ------------------------------------------------------------------------------------------------ mini-frigo
@ouvrable("t1_mini_frigo", (1, 1, 1), matiere="metal")
def t1_mini_frigo(o):
    """Petit réfrigérateur de chambre grand ouvert : canettes, brique de lait, reste de repas oublié."""
    em = lambda T: (tole(T, "#d6d3c6", 3001, 0.4, "#8a7a5c", 0.20, 0.25), setattr(T, "c", mel(T.c, hexa("#7a5a3c"), 0.65 * lisse(2.6, 0.2, T.P[..., 1]) * lisse(0.45, 0.62, bruit3(T.P, 1.0, 3002, 4))))); x0, x1, y0, y1, z0, z1 = 4.0, 12.2, 0.6, 9.0, 0.6, 7.8
    ded = lambda T: (T.fond("#c6cac2"), voile(T, 0.10, 3003), T.crasse(0.30, 3004, 0.8, 0.6, (0.36, 0.30, 0.17)), T.ombre_bord(0.30, 1.0))
    e = (em, {"D": 4}); o.boite((x0, y0, z0), (x1, y1, z1), None, "", g=e, d=e, h=(lambda T: (em(T), poussiere(T, 0.2, 3005)), {"D": 4}), r=(em, {"D": 1.4}))
    def cadre(T): em(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.75, 0.75, T.w - 0.75, T.h_ - 0.9), 0.1)); T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.6, 0.2)) - 0.10, "#8d9088", 0.7)
    ajouree(o.plan([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], cadre, D=4.6)); cavite(o, x0 + 0.6, y0 + 0.8, 1.4, x1 - 0.6, y1 - 0.6, z1 - 0.02, ded, "rgdbh", 3, 0.6)
    o.boite((x0 + 0.7, 6.9, 1.5), (x1 - 0.7, 8.3, 6.6), avec(plastique, "#b9c6c8", 3006, 0.4, apres=lambda T: T.ombre_bord(0.1, 0.4)), "ab", D=4)          # freezer
    def clayette(T): vide(T); d = np.minimum(np.abs((T.s / 0.8) % 1 - 0.5) * 0.8 - 0.09, np.minimum(T.t, T.h_ - T.t) - 0.16); k = d < 0; T.c = np.where(k[..., None], hexa("#aeb3b0"), T.c); T.a = np.where(k, 1.0, 0.0)
    ajouree(o.plan([(x0 + 0.6, 4.4, 1.5), (x1 - 0.6, 4.4, 1.5), (x1 - 0.6, 4.4, 7.5), (x0 + 0.6, 4.4, 7.5)], clayette, D=5, ao=0.3))
    def canettes(T, k):
        for i, c in enumerate(("#a8322a", "#2f5a8f", "#a8322a")): peindre_corps(T, T.rect(0.1 + 1.25 * i + 0.3 * k, T.h_ - 2.0, 1.25 + 1.25 * i + 0.3 * k, T.h_, 0.15), c, 0.68 + 1.25 * i + 0.3 * k, 1.2, 0.25); T.mettre(T.rect(0.2 + 1.25 * i + 0.3 * k, T.h_ - 1.4, 1.15 + 1.25 * i + 0.3 * k, T.h_ - 1.0), "#e2ddcd", 0.9); T.mettre(T.rect(0.2 + 1.25 * i + 0.3 * k, T.h_ - 2.05, 1.15 + 1.25 * i + 0.3 * k, T.h_ - 1.85), "#c3c7c9", 1); T.a = np.maximum(T.a, T.m(T.rect(0.2 + 1.25 * i + 0.3 * k, T.h_ - 2.05, 1.15 + 1.25 * i + 0.3 * k, T.h_ - 1.85), 0.15))
    with o.si_ferme(), o.place(4.8, y0 + 0.8, 7.0): silhouettes(o, "canettes", 4.4, 2.2, canettes, ((-0.5, 0), (-1.9, 1)), 7)
    def plat(T): plastique(T, "#c9ccc6", 3008, 0.3); T.mettre(T.t - 0.35, "#3f7a9a", 0.9)
    with o.si_ferme(): o.boite((8.9, y0 + 0.8, 3.0), (11.4, y0 + 1.9, 6.6), plat, "agh", D=5, h=(lambda T: (T.fond("#7a7a4a"), T.grain(0.25, 2.4, 3009, 3), T.c.__iadd__(0.06 * (bruit3(T.P, 2.2, 3010, 2)[..., None] - 0.5)), T.mettre(-T.rect(0.25, 0.25, T.w - 0.25, T.h_ - 0.25, 0.2), "#c9ccc6", 1)), {"D": 5}))
    with o.si_ferme(), o.place(5.0, 4.45, 6.8): silhouettes(o, "lait_m", 4.4, 2.4, lambda T, k: (T.mettre(T.rect(0.2, 0.3, 1.7, T.h_, 0.04), "#dfe2dc", 1), T.__setattr__("a", np.maximum(T.a, T.m(T.rect(0.2, 0.3, 1.7, T.h_, 0.04), 0.15))), T.mettre(T.rect(0.25, 1.1, 1.65, 1.8), "#3f7fae", 1), peindre_corps(T, T.rect(2.3, 1.2, 4.1, T.h_, 0.25), "#c9a24a", 3.2, 1.8), peindre_corps(T, T.rect(2.4, 0.8, 4.0, 1.3, 0.1), "#a5382b", 3.2, 1.6)), ((-0.8, 0),), 7)
    for x in (x0 + 0.3, x1 - 1.3): o.boite((x, 0, z1 - 1.4), (x + 1.0, y0, z1 - 0.4), avec(uni("#1d1e1e")), "agd", D=3, cle="pied")
    # porte grande ouverte
    with o.place(x1, 0, z1 + 0.1, ry=116):
        w = x1 - x0 - 0.5; o.boite((-w, y0 + 0.1, 0), (0, y1 - 0.05, 1.0), em, "agdh", D=3.6)
        def contre(T): ded(T); T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.3)) - 0.16, "#7d8078", 0.8, haut=0.1, rond=0.1)
        o.plan([(0, y1 - 0.05, 0), (-w, y1 - 0.05, 0), (-w, y0 + 0.1, 0), (0, y0 + 0.1, 0)], contre, D=4)
        for y, h in ((1.5, 1.3), (5.0, 1.1)): o.boite((-w + 0.7, y, -1.3), (-0.7, y + h, -0.05), avec(plastique, "#b9c6c8", 3012, 0.35), "rgdh", D=4, h=(lambda T: (T.fond("#5f6866"), T.ombre_bord(0.2, 0.3)), {"D": 3}))
        with o.si_ferme():
            with o.place(-4.6, 2.8, -0.65): bouteille(o, "#3f5a34", h=3.6, r=0.55)
            with o.place(-2.6, 2.8, -0.65): bouteille(o, "#c9a24a", h=3.0, r=0.55, eti="#a5382b")
    with o.si_ouvert(), o.place(8.6, y0 + 0.8, 5.2, ry=30, rz=90): bouteille(o, "#3f5a34", h=3.0, r=0.5)                   # fouillé : une bouteille vide couchée
    with o.place(7.4, y1, 4.0, ry=-14): livre(o, 3, 3.4, 4.6, 0.25)
    page(o, 7.4, 0.12, 10.4, 24, 0, w=2.8, h=3.6, D=5)


# ------------------------------------------------------------------------------------------------ petite bibliothèque
@meuble("t1_bibliotheque", (1, 1, 1), matiere="bois")
def t1_bibliotheque(o):
    """Petite bibliothèque cérusée, à moitié vidée : une rangée effondrée, des livres jetés devant."""
    p = fil_bois("#c2b08c", "#a08c68", 3031, 0.7, 0.45, 0.22); s = lambda T: (bois(T, "#8d7a5a", "#6d5c42", g=3032, sens="t" if T.h_ > T.w else "s", contraste=0.4, use=0), T.ombre_bord(0.30, 0.9)); x0, x1, H, P_ = 1.4, 14.8, 14.6, 5.6; e = 0.8
    c = (p, {"D": 3.4}); o.boite((x0, 0, 0.4), (x1, H, P_), None, "", g=c, d=c, r=(p, {"D": 1.3})); o.boite((x0 - 0.2, H, 0.3), (x1 + 0.2, H + 0.7, P_ + 0.3), p, "agd", D=3.8, h=(lambda T: (p(T), poussiere(T, 0.25, 3034)), {"D": 3.4}))
    def cadre(T):
        p(T); k = np.zeros(T.s.shape)
        for a, b in ((0.7, 4.7), (5.4, 9.2), (9.9, 13.5)): k = np.maximum(k, T.m(T.rect(e, a, T.w - e, b), 0.1))
        T.a = np.minimum(T.a, 1 - k)
    ajouree(o.plan([(x0, H, P_), (x1, H, P_), (x1, 0, P_), (x0, 0, P_)], cadre, D=4)); ys = (1.1, 5.4, 9.9); X0, X1 = x0 + e, x1 - e
    o.plan([(X0 - 0.05, H - 0.1, 0.8), (X1 + 0.05, H - 0.1, 0.8), (X1 + 0.05, 1.0, 0.8), (X0 - 0.05, 1.0, 0.8)], s, D=2.6); o.plan([(X0, H - 0.1, P_ - 0.02), (X0, H - 0.1, 0.8), (X0, 1.0, 0.8), (X0, 1.0, P_ - 0.02)], s, "joue", D=2.4); o.plan([(X1, H - 0.1, 0.8), (X1, H - 0.1, P_ - 0.02), (X1, 1.0, P_ - 0.02), (X1, 1.0, 0.8)], s, "joue2", D=2.4)
    for y in ys: o.plan([(X0, y, 0.8), (X1, y, 0.8), (X1, y, P_ - 0.02), (X0, y, P_ - 0.02)], s, "tab", 2.4, ao=0.5)
    def rangee(x, y, w, h, g, d=True): o.boite((x, y, 1.4), (x + w, y + h, 4.7 - 0.3 * (g % 2)), None, "", a=(dos_livres(3040 + g), {"D": 6}), h=(tranches, {"D": 3}), d=(avec(plastique, LIVRES[g], 4), {"D": 3}) if d else None, g=(avec(plastique, LIVRES[g + 3], 4), {"D": 3}) if x > X0 + 0.4 else None)
    rangee(X0 + 0.1, ys[0], 6.4, 3.5, 1); rangee(X0 + 0.1, ys[1], 5.2, 3.3, 2)
    for i, (x, a) in enumerate(((8.9, -18), (10.0, -31), (11.6, -52))):
        with o.place(x, ys[1], 3.0, rz=a): o.boite((0, 0, -1.5), (0.75, 3.4, 1.4), avec(plastique, LIVRES[(i * 4 + 1) % 12], 4), "agdh", a=(dos_livres(3050 + i, 1), {"D": 6}), D=3)
    with o.place(10.9, ys[0], 2.9, ry=6): livre(o, 0, 3.4, 4.0, 0.8)
    with o.place(11.0, ys[0] + 0.8, 2.9, ry=-9): livre(o, 2, 3.2, 3.8, 0.7)
    with o.place(4.4, ys[2], 2.9, ry=4): livre(o, 1, 4.0, 3.4, 0.9)
    with o.place(4.5, ys[2] + 0.9, 2.9, ry=-7): livre(o, 3, 3.6, 3.4, 0.7)
    def photo(T): bois(T, "#4b3120", "#2b1b10", g=3055, contraste=0.4, use=0.3); T.mettre(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35), "#d8d2c0", 1); T.mettre(T.rect(0.65, 0.65, T.w - 0.65, T.h_ - 0.65), "#8fa0a5", 1); T.mettre(np.maximum(T.rect(0.65, T.h_ * 0.58, T.w - 0.65, T.h_ - 0.65), 0 * T.s - 9), "#6d7a55", 1); [T.mettre(T.trait(T.w * x, T.h_ * 0.80, T.w * x, T.h_ * 0.55, 0.42), c, 1) for x, c in ((0.42, "#5a3a36"), (0.60, "#2f4258"))]; [T.mettre(T.disque(T.w * x, T.h_ * 0.46, 0.2), "#caa58c", 1) for x in (0.42, 0.60)]
    with o.place(10.6, ys[2], 3.2, ry=-16, rx=-10): o.boite((-1.4, 0, -0.15), (1.4, 3.2, 0.15), avec(uni("#3a2618")), "gdh", a=(photo, {"D": 7}), D=4)
    with o.place(8.6, H + 0.7, 2.9, ry=-10): livre(o, 5, 4.2, 3.4, 0.7)
    for i, (x, z, a) in enumerate(((3.6, 8.2, 62), (6.6, 9.8, -28))):
        with o.place(x, 0, z, ry=a): livre(o, i + 2, 3.0, 4.2, 0.9)
    def ouvert(T): papier(T, "#ddd6c3", 5, 0.2); T.c *= (1 - 0.35 * np.exp(-np.abs(T.s - T.w / 2) / 0.3))[..., None]; lignes(T, 0.4, 0.5, T.w / 2 - 0.4, T.h_ - 0.5, 0.36, ep=0.12, g=2); lignes(T, T.w / 2 + 0.4, 0.5, T.w - 0.4, T.h_ - 0.5, 0.36, ep=0.12, g=5)
    with o.place(4.2, 0.9, 8.3, ry=20): o.boite((-2.4, 0, -1.8), (2.4, 0.35, 1.8), avec(papier, "#c5bda6"), "agd", h=(ouvert, {"D": 6}), D=4)


# ------------------------------------------------------------------------------------------------ cuisinière
@ouvrable("t1_cuisiniere", (1, 1, 1), matiere="metal")
def t1_cuisiniere(o):
    """Cuisinière émaillée crème, porte du four à moitié ouverte sur une grille brûlée, casserole sur le feu."""
    em = lambda T: (tole(T, "#d3cbb4", 3071, 0.5, "#7d6a4e", 0.24, 0.3), setattr(T, "c", mel(T.c, hexa("#6d4a2e"), 0.55 * lisse(3.4, 0.2, T.P[..., 1]) * lisse(0.45, 0.65, bruit3(T.P, 0.9, 3072, 4))))); x0, x1, z0, z1 = 1.8, 12.7, 0.5, 11.4
    fl = (em, {"D": 3.4}); o.boite((x0, 0.9, z0), (x1, 13.6, z1), None, "", g=fl, d=fl, r=(em, {"D": 1.3})); o.boite((x0 + 0.5, 0, 1.2), (x1 - 0.5, 0.9, z1 - 0.7), avec(uni("#1b1a18")), "agd", D=2)
    def devant(T):
        em(T); T.mettre(T.rect(0.25, 0.2, T.w - 0.25, 2.5, 0.15), "#b9bab4", 1, haut=0.05, rond=0.1, brillant=0.4); T.a = np.minimum(T.a, 1 - T.m(T.rect(1.0, 3.5, T.w - 1.0, 9.2, 0.2), 0.1)); T.mettre(np.abs(T.rect(1.0, 3.5, T.w - 1.0, 9.2, 0.2)) - 0.14, "#4a4640", 0.8)
        for i in range(5): x = 1.3 + (T.w - 2.6) * i / 4; T.mettre(np.maximum(np.abs(T.disque(x, 1.42, 0.72)) - 0.05, T.t - 1.6), "#5a5a56", 0.7)
        rainure(T, T.rect(0.5, 9.9, T.w - 0.5, T.h_ - 0.4, 0.15), 0.14); T.mettre(T.rect(T.w / 2 - 1.6, 10.4, T.w / 2 + 1.6, 10.8, 0.1), "#8f908a", 1, haut=0.15, rond=0.1)
    ajouree(o.plan([(x0, 13.6, z1), (x1, 13.6, z1), (x1, 0.9, z1), (x0, 0.9, z1)], devant, D=5)); noir = avec(plastique, "#232425", 3075, 0.3)
    for i in range(5): x = x0 + 1.3 + (x1 - x0 - 2.6) * i / 4; o.boite((x - 0.5, 11.7, z1), (x + 0.5, 12.65, z1 + 0.7), noir, "gdh", a=(lambda T: (noir(T), T.mettre(np.abs(T.s - T.w / 2) - 0.08, "#d9d7cf", 0.95)), {"D": 6}), D=4, cle="bouton")
    # four
    fo = lambda T: (T.fond("#2a2724"), T.grain(0.10, 3, 3076, 3), setattr(T, "c", mel(T.c, hexa("#5a3b22"), 0.5 * lisse(0.45, 0.75, bruit3(T.P, 0.8, 3077, 3)))), T.ombre_bord(0.2, 0.8)); cavite(o, x0 + 0.9, 5.2, 2.6, x1 - 0.9, 11.2, z1 - 0.02, fo, "rgdbh", 2.6, 0.5)
    def grille(T): vide(T); d = np.minimum(np.abs((T.s / 0.85) % 1 - 0.5) * 0.85 - 0.10, np.minimum(np.minimum(T.t, T.h_ - T.t), np.minimum(T.s, T.w - T.s)) - 0.2); k = d < 0; T.c = np.where(k[..., None], hexa("#83827c"), T.c); T.a = np.where(k, 1.0, 0.0)
    ajouree(o.plan([(x0 + 1.0, 7.4, 2.8), (x1 - 1.0, 7.4, 2.8), (x1 - 1.0, 7.4, 11.0), (x0 + 1.0, 7.4, 11.0)], grille, D=5, double=True, ao=0.3))
    def lechefrite(T): fonte(T, "#3a3633", 3079, 0.6); T.ombre_bord(0.4, 0.8)
    with o.si_ferme(): o.boite((x0 + 1.8, 7.45, 4.4), (x1 - 2.6, 8.5, 9.6), avec(fonte, "#45403c", 3080, 0.4), "agd", h=(lechefrite, {"D": 4}), D=4)
    # porte du four, à moitié ouverte
    with o.place((x0 + x1) / 2, 4.4, z1, rx=o.ouv(52, 84)):
        w = (x1 - x0) / 2 - 0.4
        def ext(T): em(T); T.mettre(T.rect(1.5, 1.7, T.w - 1.5, T.h_ - 0.9, 0.3), "#141516", 1, haut=-0.06, rond=0.1, brillant=0.6); q = (T.s * 0.8 + T.t) / T.h_; T.c = mel(T.c, hexa("#5e6468"), 0.35 * T.m(T.rect(1.5, 1.7, T.w - 1.5, T.h_ - 0.9, 0.3)) * lisse(0.55, 0.58, q) * lisse(0.85, 0.82, q))
        def inte(T): fo(T); T.c *= 1.2; T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.2)) - 0.12, "#8f908a", 0.6); T.mettre(T.rect(1.6, 1.4, T.w - 1.6, T.h_ - 1.4, 0.3), "#17181a", 1, haut=-0.05, brillant=0.5)
        o.boite((-w, 0, 0), (w, 5.7, 0.8), em, "gdh", a=(ext, {"D": 4.4}), r=(inte, {"D": 4.4}), D=4); o.boite((-w + 1.2, 4.7, 0.8), (w - 1.2, 5.2, 1.5), avec(acier, "#b5b8b6", 3082, "s", 0.6), "ahb", D=4)
    # dessus : grilles, dosseret, casserole
    def feux(T):
        T.fond("#2c2d2e"); T.grain(0.06, 5, 3083); T.b += 0.3; T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.4, "#cfc7b0", 1, haut=0.06, rond=0.1)
        for x, y in ((2.9, 2.9), (8.0, 2.9), (2.9, 7.6), (8.0, 7.6)):
            T.mettre(T.disque(x, y, 1.0), "#4a4b4c", 1, haut=0.1, rond=0.3); T.mettre(T.disque(x, y, 0.62), "#1a1b1c", 1, haut=0.08, rond=0.1)
        T.c = mel(T.c, hexa("#5b3d22"), 0.5 * lisse(0.52, 0.8, bruit3(T.P, 0.7, 3085, 3)))
    o.plan([(x0, 13.6, z0), (x1, 13.6, z0), (x1, 13.6, z1), (x0, 13.6, z1)], feux, D=4.6)
    def gr(T):
        vide(T); d = np.full(T.s.shape, 9.0)
        for cx in (T.w * 0.26, T.w * 0.74):
            for cy in (T.h_ * 0.27, T.h_ * 0.73): x, y = np.abs(T.s - cx), np.abs(T.t - cy); d = np.minimum(d, np.maximum(np.minimum(x, y) - 0.17, np.maximum(x, y) - 2.1)); d = np.minimum(d, np.maximum(np.abs(np.maximum(x, y) - 2.1) - 0.17, 0 * x - 9))
        k = d < 0; T.c = np.where(k[..., None], hexa("#1d1e1f") * (0.8 + 0.5 * bruit3(T.P, 2, 5, 2))[..., None], T.c); T.a = np.where(k, 1.0, 0.0)
    ajouree(o.plan([(x0 + 0.5, 14.15, z0 + 0.6), (x1 - 0.5, 14.15, z0 + 0.6), (x1 - 0.5, 14.15, z1 - 0.4), (x0 + 0.5, 14.15, z1 - 0.4)], gr, D=5, ao=0.2)); o.boite((x0, 13.6, z0), (x1, 15.4, z0 + 0.6), em, "agdhr", D=3.6)
    al = lambda T: (tole(T, "#a3382c", 3087, 0.6, "#2a2624", 0.2, 0.35)); inox = avec(acier, "#8f9396", 3088, "s", 0.4)
    def ded(T): inox(T); T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.42), "#4b2f1b", 0.95); T.grain(0.12, 2, 4)
    with o.place(4.7, 14.2, 7.9): o.cylindre((0, 0, 0), (0, 1, 0), [(1.9, 1.8), (1.8, 0)], 8, al, haut=ded, D=4.6); o.barre((-1.8, 1.45, 0.3), (-4.6, 1.75, 1.1), 0.6, 0.35, noir, "ahrg", D=4)
    page(o, 7.4, 0.12, 13.4, 28, 2, w=2.8, h=3.4, D=5)


# ------------------------------------------------------------------------------------------------ meuble à chaussures
def soulier(o, coul, genre=0, g=1, semelle="#d8d3c4"):
    """Chaussure seule, bout vers +z : 0 basse, 1 montante, 2 escarpin."""
    def cu(T): plastique(T, coul, 3100 + g, 0.25, 0.5) if genre != 0 else (tissu(T, coul, 3100 + g, 0.03, 0.05, 0.2)); T.mettre(T.h_ - 0.40 - T.t, semelle, 1, haut=0.06, rond=0.05); T.mettre(np.abs(T.h_ - 0.42 - T.t) - 0.05, "#15120f", 0.6)
    def lac(T): cu_ = hexa(coul); T.fond(coul); T.grain(0.05, 4, 3); T.c *= (0.88 + 0.2 * bruit3(T.P, 1.2, 3, 2))[..., None]; [T.mettre(np.maximum(np.abs(T.t - 0.30 - 0.36 * i) - 0.08, np.abs(T.s - T.w / 2) - 0.36), "#e0dccb", 0.95) for i in range(int(T.h_ / 0.40))]; T.mettre(T.t - T.h_ + 0.5 if genre == 0 else 9 + 0 * T.t, "#e0dccb", 0.0)
    h = (1.7, 2.6, 1.6)[genre]
    with o.piece("soulier%s%d" % (coul, genre)):
        o.plan([(-0.75, 1.55, -0.2), (0.75, 1.55, -0.2), (0.80, 0.85, 1.9), (-0.80, 0.85, 1.9)], lac, D=5.5); o.plan([(-0.80, 0.85, 1.9), (0.80, 0.85, 1.9), (0.72, 0, 2.1), (-0.72, 0, 2.1)], cu, D=5)
        o.plan([(-0.75, 1.55, -0.2), (-0.80, 0.85, 1.9), (-0.72, 0, 2.1), (-0.72, 0, -0.2)], cu, "fl", D=5); o.plan([(0.80, 0.85, 1.9), (0.75, 1.55, -0.2), (0.72, 0, -0.2), (0.72, 0, 2.1)], cu, "fl2", D=5)
        o.boite((-0.75, 0, -1.9), (0.75, h, -0.2), cu, "agdr", h=(avec(uni("#1b1613")), {"D": 4}), D=5)


@meuble("t1_range_chaussures", (1, 1, 1), matiere="bois")
def t1_range_chaussures(o):
    """Meuble à chaussures à deux étages, la moitié des paires parties ; bottes et baskets éparpillées devant."""
    p = fil_bois("#9a744c", "#6d4e31", 3121, 0.7); x0, x1, P_ = 1.5, 14.5, 5.6
    for x in (x0, x1 - 0.8): o.boite((x, 0, 0.6), (x + 0.8, 6.9, P_), p, "agdr" if x == x0 else "agdr", D=3.6, cle="cote")
    o.boite((x0 - 0.3, 6.9, 0.4), (x1 + 0.3, 7.65, P_ + 0.3), p, "agdr", h=(lambda T: (p(T), poussiere(T, 0.3, 3122)), {"D": 3.6}), D=4, b=(p, {"D": 1.4}))
    def lattes(T): p(T); k = (T.t / T.h_ * 4) % 1; T.a = np.where(k < 0.74, 1.0, 0.0); T.h -= np.where(k < 0.74, 0.12 * np.exp(-np.minimum(k, 0.74 - k) * T.h_ / 4 / 0.12), 0)
    for y in (0.9, 3.9): ajouree(o.plan([(x0 + 0.8, y, 0.7), (x1 - 0.8, y, 0.7), (x1 - 0.8, y, P_ - 0.1), (x0 + 0.8, y, P_ - 0.1)], lattes, "etage", 4)); o.boite((x0 + 0.8, y - 0.55, P_ - 0.35), (x1 - 0.8, y, P_ - 0.1), p, "a", D=4, cle="devant")
    for x, y, a, c, g, n in ((3.3, 0.95, 4, "#5b3b28", 1, 1), (5.2, 0.95, -5, "#5b3b28", 1, 1), (10.0, 0.95, 8, "#e0dccf", 0, 3), (11.8, 0.95, -2, "#e0dccf", 0, 3), (6.2, 3.95, 3, "#34506e", 0, 5), (8.1, 3.95, -4, "#34506e", 0, 5), (12.3, 3.95, 12, "#26262a", 2, 7)):
        with o.place(x, y, 2.9, ry=a): soulier(o, c, g, n, "#d8d3c4" if g == 0 else "#1d1812")
    # une paire de montantes laissées là, une basket seule
    with o.place(5.0, 0, 9.6, ry=34): soulier(o, "#6b4a2f", 1, 11, "#1d1812")
    with o.place(8.0, 0, 13.2, ry=-68): soulier(o, "#6b4a2f", 1, 11, "#1d1812")
    with o.place(12.4, 0, 9.0, ry=132): soulier(o, "#a03a2c", 0, 9)


# ------------------------------------------------------------------------------------------------ sacs poubelle
def sac_poubelle(o, x, z, r, h, g, coul="#1d1f21", ry=0, penche=(0, 0), y=0.0):
    """Sac plein, noué en haut : trois anneaux irréguliers et deux oreilles."""
    def p(T):
        sac_noir(T, 3150 + g, coul); X, Y, Z = (T.P[..., i] for i in range(3)); a = np.arctan2(X, Z); k = lisse(h * 0.45, h * 0.95, Y); T.c *= (1 + 0.45 * k * np.sin(a * 13 + 2 * bruit3(T.P, 0.6, g, 2)))[..., None]; T.crasse(0.25, 3160 + g, 0.8, 0.8, (0.30, 0.26, 0.19))
    def oreilles(T): vide(T); d = np.minimum(T.poly([(T.w * 0.5, T.h_), (T.w * 0.05, T.h_ * 0.30), (T.w * 0.24, 0.05), (T.w * 0.46, T.h_ * 0.45)]), T.poly([(T.w * 0.5, T.h_), (T.w * 0.95, T.h_ * 0.42), (T.w * 0.80, 0.02), (T.w * 0.56, T.h_ * 0.5)])); L = Copie(T); p(L); k = d < 0; T.c = np.where(k[..., None], L.c * 1.25, T.c); T.a = np.where(k, 1.0, 0.0)
    with o.place(x, y, z, ry=ry, rx=penche[0], rz=penche[1]):
        with o.piece("sacp%d" % g):
            A_ = [anneau(0, h * 0.94, 0, r * 0.16, r * 0.16, 7, g, 0.05), anneau(0, h * 0.74, 0, r * 0.66, r * 0.66, 7, g + 1), anneau(0, h * 0.34, 0, r * 1.02, r * 1.0, 7, g + 2, 0.08), anneau(0, 0.02, 0, r * 0.80, r * 0.80, 7, g + 3, 0.08)]; o.gaine(A_, p, D=3.8, sauf=(4,) if abs(ry) < 90 else ())
            for a in (20, 110): c, s_ = math.cos(math.radians(a)) * r * 0.55, math.sin(math.radians(a)) * r * 0.55; o.plan([(-c, h * 1.12, -s_), (c, h * 1.12, s_), (c, h * 0.90, s_), (-c, h * 0.90, -s_)], oreilles, "oreilles", 5, double=True, ao=0.2)


@meuble("t1_sacs_poubelle", (1, 1, 1), matiere="tissu")
def t1_sacs_poubelle(o):
    """Tas de sacs poubelle, un éventré dont le contenu s'est répandu."""
    sac_poubelle(o, 4.4, 4.4, 3.9, 10.2, 1, ry=10); sac_poubelle(o, 11.2, 4.4, 3.8, 9.6, 2, "#33383b", ry=60); sac_poubelle(o, 4.6, 10.6, 3.6, 6.2, 3, ry=200)
    def dechets(T):
        T.fond("#2a2620"); r = np.random.default_rng(31)
        for k in range(26): a, cx, cy, u, w = r.uniform(0, 3.1), r.uniform(0, T.w), r.uniform(0, T.h_), r.uniform(0.4, 1.1), r.uniform(0.3, 0.8); x, y = (T.s - cx) * math.cos(a) + (T.t - cy) * math.sin(a), -(T.s - cx) * math.sin(a) + (T.t - cy) * math.cos(a); d = np.maximum(np.abs(x) - u, np.abs(y) - w); T.c *= (1 - 0.35 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, ("#c9c3b2", "#a8322a", "#a98357", "#3f6f9a", "#8f9a4a", "#d9b45f", "#b9bcbe")[int(r.integers(7))], 1, haut=0.2, rond=0.2)
    with o.place(11.4, 0, 10.9, ry=-14):
        A_ = [anneau(0, 4.8, 0, 2.6, 2.2, 7, 41, 0.16), anneau(0.2, 2.6, 0, 3.6, 3.2, 7, 42, 0.08), anneau(0.2, 0.02, 0, 3.2, 2.9, 7, 43, 0.08)]; o.gaine(A_, lambda T: (sac_noir(T, 3171), T.mettre(T.t - 0.18, "#5d6366", 0.6)), D=3.8, sauf=(4,)); o.bouchon([(p[0] * 0.96, 4.1, p[2] * 0.96) for p in A_[0]][::-1], dechets, D=4.2)
    with o.place(9.2, 0, 14.0, ry=30): boite_couchee(o, 0)
    with o.place(13.4, 0, 14.6, ry=8): bouteille_plastique(o)
    with o.place(6.6, 0, 14.4, ry=40): gobelet(o)
    ajouree(o.plan([(6.0, 0.1, 12.4), (15.6, 0.1, 12.4), (15.6, 0.1, 15.9), (6.0, 0.1, 15.9)], lambda T: eparpille(T), D=4))


def eparpille(T):
    """Papiers et pelures au sol."""
    vide(T); r = np.random.default_rng(33)
    for k in range(13): a, cx, cy, u, w = r.uniform(0, 3.1), r.uniform(0.6, T.w - 0.6), r.uniform(0.5, T.h_ - 0.5), r.uniform(0.3, 0.75), r.uniform(0.2, 0.5); x, y = (T.s - cx) * math.cos(a) + (T.t - cy) * math.sin(a), -(T.s - cx) * math.sin(a) + (T.t - cy) * math.cos(a); d = np.maximum(np.abs(x) - u, np.abs(y) - w - 0.1 * np.sin(x * 6)); q = d < 0; T.c = np.where(q[..., None], hexa(("#d6d0c0", "#c9b98f", "#8f9a4a", "#b9772c", "#a8a294")[k % 5]) * r.uniform(0.8, 1.1), T.c); T.a = np.where(q, 1.0, T.a)
