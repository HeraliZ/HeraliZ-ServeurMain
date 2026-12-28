"""Conteneurs de butin refaits, T3 : police, secours, chasse (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_7" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_7", _Path(__file__).resolve().parent / "conteneurs_7.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_7"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_7"]).items() if not k.startswith("_")})
import militaire as MI  # noqa: E402
import secours as SE  # noqa: E402

BLEU_P, BLANC_P = "#24416b", "#dcdcd2"


def noir_p(T, g=6500, coul="#23262a"): plastique(T, coul, g, 0.28, 0.5); T.grain(0.03, 5, g + 1); T.crasse(0.16, g + 2, 0.6, 0.6, (0.34, 0.31, 0.24))


def coffre(o, w, h, p, coque, dedans, creux=1.6, ch=1.0, angle=100, devant=None, dedans_couv=None, dos=None, bord=0.45, D=4.0, DD=5.0, dessous=False, vide=None):
    """Boîte au couvercle ouvert, charnière derrière, centre au sol ; dedans : ce qu'elle contient vu de dessus ; dedans_couv : doublure du couvercle ; dos : dessus du couvercle fermé.
    Conteneur fouillé (o.ouvert, voir « ouvrable ») : la même boîte, vidée ; on voit ses parois plus bas et son fond (peintre « vide », sinon un fond sombre et deux restes)."""
    x, z = w / 2, p / 2; c = (coque, {"D": D}); o.boite((-x, 0, -z), (x, h, z), None, "", a=(devant or coque, {"D": DD}), g=c, d=c, r=(coque, {"D": 1.4})); i = x - bord, z - bord; cr = o.ouv(creux, max(creux, min(h - 0.5, creux + 2.4)))
    dedans_boite(o, -i[0], h - cr, -i[1], i[0], h, i[1], assombri(coque, 0.7), 2.2)
    with o.si_ferme(): o.plan([(-i[0], h - creux, -i[1]), (i[0], h - creux, -i[1]), (i[0], h - creux, i[1]), (-i[0], h - creux, i[1])], dedans, D=DD, ao=0.45)
    with o.si_ouvert(): o.plan([(-i[0], h - cr, -i[1]), (i[0], h - cr, -i[1]), (i[0], h - cr, i[1]), (-i[0], h - cr, i[1])], vide or fond_fouille("#1d1f20", int(w * 10 + p), 3), D=DD * 0.7, ao=0.45)
    bord_ouvert(o, -x, x, -z, z, h, coque, bord, D)
    with o.place(0, h, -z, rx=-angle): o.boite((-x, 0, 0), (x, ch, p), coque, "agd", D=D, b=(dedans_couv or assombri(coque, 0.75), {"D": DD}), h=(dos or coque, {"D": 1.6}))


def objets_eparses(T, C, n=16, g=1, fond_="#1c1e1f", l=(0.5, 1.6), e=(0.4, 0.9), marge=0.6):
    """Petits objets serrés dans une caisse, vus de dessus."""
    T.fond(fond_); r = np.random.default_rng(g)
    for k in range(n): a, x, y, u, w = r.uniform(-0.8, 0.8), r.uniform(marge, T.w - marge), r.uniform(marge, T.h_ - marge), r.uniform(*l), r.uniform(*e); s, t = (T.s - x) * math.cos(a) + (T.t - y) * math.sin(a), -(T.s - x) * math.sin(a) + (T.t - y) * math.cos(a); d = np.maximum(np.abs(s) - u, np.abs(t) - w); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, C[k % len(C)], 1, haut=0.25, rond=0.2); T.mettre(np.maximum(d + 0.12, np.abs(s) - u * 0.3), "#e6e2d6", 0.5 if k % 2 else 0.0)
    T.ombre_bord(0.3, 0.7)


def tuyau(o, pts, r, p, N=5, D=3.4, cle=None, e=0.45):
    """Tuyau souple : chaque tronçon déborde un peu sur le suivant, pas de jour aux coudes."""
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a) * r * e; tube(o, tuple(a - u * (i > 0)), tuple(b + u * (i < len(pts) - 2)), r, p, N, D, cle=None if cle is None else (cle, i))


def corde_lovee(coul="#b89a5c", r=1.9, bout=True):
    """Corde roulée à plat, découpée ; peintre."""
    def f(T):
        vide(T); co = lambda L: corde_tex(L, coul, 6733, 0.5); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); decoupe(T, co, np.where((q < r) & (q > 0.5), np.abs(((q - a / (2 * math.pi) * 0.45) / 0.45) % 1 - 0.5) * 0.45 - 0.17, 9))
        if bout: decoupe(T, co, ligne_souple(T, [(T.w / 2 + r - 0.1, T.h_ / 2), (T.w - 0.4, T.h_ * 0.75), (T.w * 0.7, T.h_ - 0.3)]) - 0.17)
    return f


def rouleaux_bande(T, x, y, r=0.8): T.mettre(T.disque(x, y, r), "#dcd8cb", 1, haut=0.3, rond=0.3); q = T.disque(x, y, 0); T.mettre(np.maximum(np.abs((q * 3.2) % 1 - 0.5) - 0.2, q - r), "#a9a598", 0.6); T.mettre(q - r * 0.25, "#5d5a52", 1)


# ------------------------------------------------------------------------------------------------ sac de secours
@ouvrable("t3_sac_secours", (1, 1, 1), matiere="tissu")
def t3_sac_secours(o):
    """Grand sac de secours rouge ouvert : pochettes de couleur, bandes, ampoules au rabat, sangle au sol."""
    r = avec(tissu, "#9a2f26", 6511, 0.035, 0.08, 0.35); no = avec(tissu, "#1f2225", 6512, 0.03, 0.05, 0.2)
    def toile(T): r(T); T.ombre_bord(0.14, 0.35); T.crasse(0.18, 6513, 0.6, 0.6)
    def devant(T):
        toile(T); T.mettre(np.abs(T.t - T.h_ * 0.80) - 0.34, "#c9ccbd", 1, brillant=0.3); T.mettre(np.abs(T.rect(1.8, 0.7, T.w - 1.8, T.h_ * 0.66, 0.3)) - 0.10, "#4a1814", 0.8); glissiere(T, 2.0, T.w - 2.0, 1.15); T.mettre(T.rect(T.w / 2 - 1.15, 1.6, T.w / 2 + 1.15, 3.5, 0.15), "#2c6a48", 1, haut=0.08); T.mettre(T.croix(T.w / 2, 2.55, 0.72, 0.42), "#e6e8e0", 1)
        [T.mettre(np.abs(T.s - x) - 0.38, "#1f2225", 1, haut=0.12, rond=0.1) for x in (1.0, T.w - 1.0)]
    def dedans(T): objets_eparses(T, ("#2f6f8f", "#c9992c", "#e0ddd0", "#3f8a5a", "#e0ddd0", "#a5382b"), 14, 3, "#4a1814", (0.8, 1.7), (0.6, 1.1)); [rouleaux_bande(T, x, y) for x, y in ((2.0, 1.4), (3.7, 1.6), (9.0, 3.6))]
    def rabat(T):
        toile(T); T.c *= 0.8; [T.mettre(np.abs(T.t - y) - 0.30, "#1f2225", 1, haut=0.12, rond=0.1) for y in (1.7, 3.9)]
        for i in range(8): x = 0.95 + 1.35 * i; T.mettre(T.rect(x - 0.24, 0.7, x + 0.24, 2.7, 0.15), ("#d9d6c9", "#8a5a2a", "#d9d6c9", "#3f7f9f")[i % 4], 1, haut=0.25, rond=0.2); T.mettre(T.rect(x - 0.24, 1.0, x + 0.24, 1.3), "#a5382b", 0.8)
        T.mettre(T.trait(2.0, 3.0, 4.4, 4.7) - 0.2, "#b9bcbe", 1, haut=0.2); T.mettre(T.trait(2.0, 4.7, 4.4, 3.0) - 0.2, "#b9bcbe", 1, haut=0.2); [T.mettre(np.abs(T.disque(1.7, y, 0.36)) - 0.12, "#26282b", 1) for y in (2.9, 4.8)]; T.mettre(T.rect(6.0, 3.1, 9.6, 4.8, 0.1), "#dcd9cc", 1, haut=0.2); T.mettre(T.rect(6.3, 3.5, 9.3, 3.9), "#3f7f9f", 0.9)
    with o.place(7.6, 0, 5.4, ry=2): coffre(o, 11.4, 4.8, 5.6, toile, dedans, 1.2, 0.9, 101, devant, rabat, toile, 0.35, 4, 5.4)
    for x, s in ((1.9, -1), (13.3, 1)): o.coussin((x - 0.75, 0.3, 3.4), (x + 0.75, 3.8, 7.4), toile, 0.4, "agd", D=4, cle="poche%d" % s)
    def sangle(T): vide(T); decoupe(T, no, ligne_souple(T, [(0.6, 0.6), (2.6, 2.4), (5.4, 1.2), (8.4, 2.8), (10.0, 1.0)]) - 0.40)
    ajouree(o.plan([(2.2, 0.12, 7.6), (13.0, 0.12, 7.6), (13.0, 0.12, 11.0), (2.2, 0.12, 11.0)], sangle, D=4.6, ao=0.2))
    with o.place(10.6, 0, 9.4, ry=-26): MI.boite_med(o, 0, "agdh")


# ------------------------------------------------------------------------------------------------ police scientifique
@ouvrable("t3_valise_scientifique", (1, 1, 1), matiere="metal")
def t3_valise_scientifique(o):
    """Mallette d'aluminium de la police scientifique : pinceaux, poudres, loupe, lampe ; repères numérotés au sol."""
    al = avec(acier, "#9ba1a3", 6521, "s", 0.35)
    def coq(T): al(T); T.c *= (0.92 + 0.12 * (np.abs((T.t / 0.7) % 1 - 0.5) < 0.25))[..., None]; T.mettre(-T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35), "#b9bfc1", 1, haut=0.2, rond=0.12); [T.mettre(np.maximum(np.abs(T.s - x) - 0.8, np.abs(T.t - y) - 0.8), "#6d7376", 1, haut=0.25, rond=0.12) for x in (0, T.w) for y in (0, T.h_)]; T.crasse(0.15, 6522)
    def devant(T): coq(T); [T.mettre(T.rect(x - 0.6, 0.1, x + 0.6, 1.5, 0.1), "#7d8386", 1, haut=0.25, rond=0.1) for x in (2.6, T.w - 2.6)]; T.mettre(np.abs(T.rect(T.w / 2 - 1.5, 0.9, T.w / 2 + 1.5, 2.1, 0.3)) - 0.24, "#23262a", 1, haut=0.3, rond=0.15)
    def mousse(T):
        T.fond("#33383b"); T.grain(0.08, 5, 6523, 2); cr = lambda d, c, **k: (T.mettre(d - 0.10, "#17191b", 1, haut=-0.2), T.mettre(d, c, 1, **k))
        for i, c in enumerate(("#1d1f21", "#d9d6cc", "#8a8d8f", "#a5382b")): cr(T.disque(1.3 + 1.7 * i, 1.4, 0.68), "#3a3f42", haut=0.3, rond=0.1); T.mettre(T.disque(1.3 + 1.7 * i, 1.4, 0.46), c, 1)
        cr(T.trait(1.0, 3.4, 5.4, 3.1, 0.30), "#7a4f2c", haut=0.2, rond=0.1); cr(T.poly([(5.3, 2.6), (7.0, 2.3), (7.0, 3.8), (5.3, 3.6)]), "#d8cfb4", haut=0.3, rond=0.2); cr(T.trait(1.0, 4.6, 6.6, 4.8, 0.26), "#b9bcbe", haut=0.2); cr(np.abs(T.disque(8.9, 1.9, 1.05)) - 0.20, "#26282b", haut=0.25); T.mettre(T.disque(8.9, 1.9, 0.85), "#7f949c", 1); cr(T.trait(9.5, 2.9, 10.4, 4.6, 0.42), "#26282b", haut=0.25); cr(T.rect(7.4, 4.4, 9.2, 5.6, 0.1), "#c79f2c", haut=0.25)
    def couv(T): T.fond("#3a3f42"); T.grain(0.06, 5, 6524, 2); T.ombre_bord(0.2, 0.5); [SE.sachet(T, x, 2.6, a, ob, 3.2, 2.8) for x, a, ob in ((2.2, 0.05, 1), (5.7, -0.06, 2), (9.0, 0.04, 3))]; T.mettre(np.abs(T.t - 4.9) - 0.28, "#1d2022", 1, haut=0.15); [T.mettre(T.rect(1.0 + 1.6 * i, 4.2, 1.5 + 1.6 * i, 6.0, 0.1), ("#d9d6cc", "#3f6f9a")[i % 2], 1, haut=0.2) for i in range(6)]
    with o.place(8.1, 0, 5.2, ry=-1): coffre(o, 11.8, 3.5, 6.8, coq, mousse, 0.7, 1.1, 96, devant, couv, coq, 0.4, 4, 5.4)
    for x, z, a, n in ((4.2, 10.4, 20, 1), (8.2, 12.6, -14, 2)):
        with o.place(x, 0, z, ry=a): SE.chevalet(o, n)
    def fiche(T): papier(T, "#e2ded0", 6526, 0.15); T.mettre(T.t - 0.5, "#2b3f5a", 0.9); [T.mettre(np.maximum(T.disque(0.75 + 1.05 * (i % 4), 1.4 + 1.3 * (i // 4), 0.42), np.abs((np.hypot(T.s - 0.75 - 1.05 * (i % 4), T.t - 1.4 - 1.3 * (i // 4)) * 5) % 1 - 0.5) - 0.28), "#3a3d42", 0.85) for i in range(8)]
    with o.place(11.8, 0.1, 11.0, ry=-22): o.plan([(-2.2, 0, -1.7), (2.2, 0, -1.7), (2.2, 0, 1.7), (-2.2, 0, 1.7)], fiche, D=6, ao=0.3)


# ------------------------------------------------------------------------------------------------ sac de carabine
@meuble("t3_sac_carabine", (1, 1, 1), matiere="tissu")
def t3_sac_carabine(o):
    """Fourreau de carabine appuyé au mur, siège d'affût à trois pieds, thermos et jumelles."""
    v = avec(tissu, "#5d5a3a", 6531, 0.035, 0.10, 0.3); cu = avec(cuir, "#5a3520", 41)
    def flanc(i):
        def p(T):
            v(T); T.ombre_bord(0.06, 0.3)
            if i == 2: T.mettre(T.h_ - T.t - 1.5, "#5a3520", 1, haut=0.1); T.couture([(0.3, T.h_ - 1.3), (T.w - 0.3, T.h_ - 1.3)], "#c99a66")
            if i == 0: T.mettre(T.t - 1.4, "#5a3520", 1, haut=0.1); T.couture([(0.2, 1.2), (T.w - 0.2, 1.2)], "#c99a66")
            if i == 1 and T.w > 2.2: T.mettre(T.rect(T.w * 0.20, T.h_ * 0.34, T.w * 0.80, T.h_ * 0.96, 0.3), "#4f4c30", 1, haut=0.25, rond=0.2); T.mettre(T.rect(T.w * 0.20, T.h_ * 0.34, T.w * 0.80, T.h_ * 0.52, 0.2), "#5a3520", 1, haut=0.35, rond=0.1); T.mettre(T.disque(T.w * 0.5, T.h_ * 0.50, 0.22), "#b99a4e", 1, haut=0.4)
        return p
    peau = lambda i, k: flanc(i); peau.par_face = True
    a = lambda y, l, e: [(-l, y, -e), (l, y, -e), (l, y, e), (-l, y, e)]
    with o.place(4.2, 0, 6.2, rx=-17, rz=-16, sol=0):
        R_ = [a(15.6, 0.7, 0.45), a(9.0, 1.25, 0.8), a(3.6, 1.75, 0.95), a(0, 1.5, 0.85)]; o.gaine([[q[3], q[2], q[1], q[0]] for q in R_], peau, D=4.4); o.plan([R_[0][0], R_[0][1], R_[0][2], R_[0][3]], cu, D=4)
        def bret(T): vide(T); decoupe(T, cu, ligne_souple(T, [(T.w, 0.4), (0.5, T.h_ * 0.35), (0.7, T.h_ * 0.7), (T.w, T.h_ - 0.4)]) - 0.26)
        ajouree(o.plan([(3.4, 12.4, 0), (1.0, 12.4, 0), (1.0, 4.0, 0), (3.4, 4.0, 0)], bret, D=4.4, double=True, ao=0.2))
    b = fil_bois("#8a6238", "#5a3d20", 6533, 0.6)                                                       # siège à trois pieds
    with o.place(9.4, 0, 8.0, ry=14):
        for k in range(3): t = math.radians(120 * k + 30); o.barre((-1.9 * math.sin(t), 0, -1.9 * math.cos(t)), (1.9 * math.sin(t), 6.6, 1.9 * math.cos(t)), 0.5, 0.5, b, "ahrg", D=3.6, cle="patte")
        S_ = [(2.7 * math.sin(math.radians(120 * k + 30)), 6.7, 2.7 * math.cos(math.radians(120 * k + 30))) for k in range(3)]; m = [np.mean(np.array(S_), 0) - (0, 0.9, 0)]
        for k in range(3): p, q = S_[k], S_[(k + 1) % 3]; f = o.plan([q, p, tuple(m[0]), tuple(m[0] + (np.array(q) - np.array(p)) * 1e-3)], lambda T: (cuir(T, "#6d3d22", 42), T.ombre_bord(0.1, 0.3)), ("assise",), 4.4, double=True, ao=0.3)
    th = lambda T: (peinture(T, "#4a5a42", 6535, 0.35, 0.15), T.mettre(np.abs(T.t - T.h_ * 0.16) - 0.1, "#b9bcbe", 0.9))
    with o.place(13.6, 0, 8.4): o.cylindre((0, 0, 0), (0, 1, 0), [(1.0, 4.4), (1.0, 0)], 7, th, D=4.4); o.cylindre((0, 4.4, 0), (0, 1, 0), [(0.85, 1.2), (0.95, 0)], 7, avec(acier, "#a9adb0", 6536, "s", 0.5), haut=avec(acier, "#a9adb0", 6536, "s", 0.5), D=4.4, plein=False)
    j = avec(caoutchouc, "#26282a", 6537); vr = lambda T: (j(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.36), "#3f5f6d", 1), T.mettre(T.disque(T.w * 0.4, T.h_ * 0.4, T.w * 0.12), "#a9c3cb", 0.9))
    with o.place(4.6, 0.9, 11.6, ry=24): [o.cylindre((s * 1.0, 0, -1.4), (0, 0, 1), [(0.9, 2.9), (0.9, 2.0), (0.6, 0)], 6, j, haut=vr, bas=j, D=4.6, plein=False, avant=(0, -1, 0), cle="tubej") for s in (-1, 1)]; o.boite((-0.5, -0.2, -0.8), (0.5, 0.5, 0.6), j, "agdh", D=4)


# ------------------------------------------------------------------------------------------------ caisse de police
@ouvrable("t3_caisse_police", (1, 1, 1), matiere="metal")
def t3_caisse_police(o):
    """Malle de police noire à bandeau bleu, sauterelles d'acier ; menottes et lampe posées à côté."""
    def cote(T): noir_p(T); T.mettre(np.abs(T.t - T.h_ * 0.60) - 0.95, BLEU_P, 1, haut=0.05); T.mettre(np.abs(T.t - 1.35) - 0.08, "#0e1012", 0.9, haut=-0.12); [T.mettre(np.abs(T.s - x) - 0.35, "#1b1e21", 1, haut=0.25, rond=0.15) for x in (0.5, T.w - 0.5)]; T.mettre(T.rect(T.w / 2 - 1.3, 1.7, T.w / 2 + 1.3, 2.3, 0.25), "#0e1012", 1, haut=0.3, rond=0.15) if T.w < 9 else None
    def devant(T): cote(T); T.texte("POLICE", T.w / 2, T.h_ * 0.605, 1.45, BLANC_P, force=0.95, etire=1.0); [T.mettre(T.rect(x - 0.55, 0.7, x + 0.55, 2.1, 0.1), "#a5aaac", 1, haut=0.25, rond=0.1) for x in (2.6, T.w - 2.6)]
    def dessus(T): noir_p(T); [T.mettre(np.abs(T.t - T.h_ * q) - 0.22, None, haut=0.3, rond=0.15) for q in (0.2, 0.4, 0.6, 0.8)]; T.mettre(T.rect(T.w / 2 - 2.2, T.h_ / 2 - 0.9, T.w / 2 + 2.2, T.h_ / 2 + 0.9, 0.4), "#15181a", 1, haut=-0.2); T.mettre(np.abs(T.rect(T.w / 2 - 1.7, T.h_ / 2 - 0.4, T.w / 2 + 1.7, T.h_ / 2 + 0.4, 0.3)) - 0.18, "#8d9294", 1, haut=0.2, rond=0.12); poussiere(T, 0.22, 6541)
    with o.place(7.8, 0, 4.4, ry=2): c = (cote, {"D": 4}); B_ = o.boite((-5.3, 0, -3.7), (5.3, 6.0, 3.7), None, "", a=(devant, {"D": 5.4}), g=c, d=c, r=(cote, {"D": 1.4}), h=(dessus, {"D": 4.4})); couvercle_leve(o, B_["h"], -5.3, 5.3, -3.7, 3.7, 6.0, noir_p, -64, 3.4, g=6546)
    with o.si_ferme(), o.place(10.6, 6.0, 5.4, ry=-34): lampe_torche(o)
    ac = avec(acier, "#b3b7b9", 6543, "s", 0.5)
    def men(T): vide(T); decoupe(T, ac, np.minimum(np.abs(T.disque(1.3, 1.4, 1.0)), np.abs(T.disque(5.0, 1.7, 1.0))) - 0.20); decoupe(T, ac, np.minimum(T.rect(2.0, 1.0, 2.9, 1.9, 0.15), T.rect(3.5, 1.3, 4.3, 2.2, 0.15))); decoupe(T, ac, T.trait(2.9, 1.5, 3.6, 1.7, 0.22)); T.mettre(np.minimum(T.disque(2.45, 1.45, 0.14), T.disque(3.9, 1.75, 0.14)), "#26282b", 1)
    with o.place(7.4, 0.14, 9.8, ry=14): ajouree(o.plan([(-3.1, 0, -1.6), (3.1, 0, -1.6), (3.1, 0, 1.6), (-3.1, 0, 1.6)], men, D=6, ao=0.2))


def lampe_torche(o, coul="#26282b"):
    """Lampe torche noire couchée le long de x."""
    n = lambda T: (plastique(T, coul, 6551, 0.4), T.mettre(np.maximum(np.abs((T.t / 0.35) % 1 - 0.5) - 0.2, np.abs(T.t - T.h_ * 0.6) - T.h_ * 0.2), "#101214", 0.7))
    with o.piece("torche"): o.cylindre((-2.2, 0.42, 0), (1, 0, 0), [(0.62, 4.2), (0.62, 3.4), (0.40, 2.9), (0.40, 0)], 6, n, haut=lambda T: (T.fond("#c9cdc0"), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.18), "#f0ead0", 1), T.mettre(0.48 - T.disque(T.w / 2, T.h_ / 2, 0), "#26282b", 1)), D=5, plein=False)


# ------------------------------------------------------------------------------------------------ sac de chasse
@meuble("t3_sac_chasse", (1, 1, 1), matiere="tissu")
def t3_sac_chasse(o):
    """Sac de chasse camouflé à sangles de cuir, couverture roulée, cartouches dans la poche."""
    ca = lambda T: (MI.camo(T, 12), T.ombre_bord(0.12, 0.35)); cu = "#5a3520"
    def rabat(T): ca(T); T.couture([(0.3, 0), (0.3, T.h_ - 0.3), (T.w - 0.3, T.h_ - 0.3), (T.w - 0.3, 0)], "#b9a878"); [(sangle_(T, np.abs(T.s - x) - 0.36, cu), boucle_(T, x, T.h_ - 0.8, 0.56, 0.42)) for x in (T.w * 0.26, T.w * 0.74)]
    def poche(T):
        ca(T); T.mettre(T.t - 1.0, cu, 1, haut=0.12)
        for i in range(5): x = 0.7 + (T.w - 1.4) * i / 4; T.mettre(T.rect(x - 0.32, 0.15, x + 0.32, 1.9, 0.15), "#8f3026", 1, haut=0.3, rond=0.25); T.mettre(T.rect(x - 0.32, 0.15, x + 0.32, 0.62, 0.1), "#b99a4e", 1, haut=0.3, rond=0.2)
        T.mettre(np.abs(T.t - 1.45) - 0.22, cu, 1, haut=0.35)
    with o.place(10.7, 0, 3.1, ry=-5, rx=-6):
        o.coussin((-3.0, 0, -1.7), (3.0, 7.0, 1.7), ca, 0.6, "agdr", D=4); o.plan([(-3.05, 7.05, 0.9), (3.05, 7.05, 0.9), (3.0, 4.2, 1.86), (-3.0, 4.2, 1.86)], rabat, D=5); o.coussin((-2.4, 0.3, 1.7), (2.4, 3.6, 2.9), ca, 0.35, "agd", D=4.6, a=poche)
        for s in (-1, 1): o.coussin((s * 3.0, 0.5, -1.0), (s * 4.0, 3.8, 1.2), ca, 0.35, "agd", D=4, cle="pochec%d" % s)
        cv = lambda T: (tissu(T, "#6d4a34", 6561, 0.03, 0.10, 0.2), [T.mettre(np.abs(T.t - T.h_ * q) - 0.32, cu, 1, haut=0.15) for q in (0.24, 0.76)] if T.h_ > 3 else None); o.cylindre((-3.4, 8.0, -0.1), (1, 0, 0), [(1.05, 6.8), (1.05, 0)], 7, cv, haut=lambda T: (cv(T), T.mettre(np.abs((T.disque(T.w / 2, T.h_ / 2, 0) * 2.6) % 1 - 0.5) - 0.14, "#3a2418", 0.7)), bas=cv, D=4, plein=False)
    def plume(T): vide(T); decoupe(T, uni("#7a5a34"), T.poly([(0.6, T.h_), (0.1, 1.2), (0.6, 0.1), (1.1, 1.2)])); T.mettre(np.maximum(np.abs((T.t * 1.6) % 1 - 0.5) - 0.2, 0.2 - np.abs(T.s - 0.6)), "#d9cfae", 0.8)
    with o.place(8.6, 5.4, 5.05, rz=18): ajouree(o.plan([(-0.6, 3.0, 0), (0.6, 3.0, 0), (0.6, 0, 0), (-0.6, 0, 0)], plume, D=6, double=True, ao=0.1))
    with o.place(11.4, 0, 6.9, ry=20): MI.boite_cart(o, 0)


# ------------------------------------------------------------------------------------------------ sac tactique
def molle(T, y0, y1, x0=0.5, x1=None, coul="#1b1e20"):
    """Rangs de sangles cousues."""
    x1 = x1 if x1 is not None else T.w - 0.5; k = np.maximum(np.maximum(x0 - T.s, T.s - x1), np.maximum(y0 - T.t, T.t - y1)); d = np.abs(((T.t - y0) / 0.95) % 1 - 0.5) * 0.95 - 0.26; T.mettre(np.maximum(d, k), coul, 1, haut=0.14, rond=0.08); T.mettre(np.maximum(np.maximum(d, k), np.abs(((T.s - x0) / 1.05) % 1 - 0.5) * 1.05 - 0.07), "#4a4f50", 0.8)


@meuble("t3_sac_tactique", (1, 1, 1), matiere="tissu")
def t3_sac_tactique(o):
    """Sac à dos tactique : rangs de sangles, écusson, tuyau d'hydratation, pochette latérale, gants au sol."""
    C = "#3f4440"; t = avec(tissu, C, 6571, 0.045, 0.09, 0.25); so = avec(tissu, "#1b1e20", 6572, 0.03, 0.05, 0.2)
    def corps(T): t(T); T.ombre_bord(0.14, 0.35); T.crasse(0.14, 6573)
    def poche(T): corps(T); glissiere(T, 0.4, T.w - 0.4, 0.55); molle(T, 1.2, T.h_ - 0.2)
    def haute(T): corps(T); glissiere(T, 0.4, T.w - 0.4, 0.45); T.mettre(T.rect(T.w / 2 - 1.1, 0.9, T.w / 2 + 1.1, 2.1, 0.1), "#6d6446", 1, haut=0.12); T.mettre(T.poly([(T.w / 2 - 0.6, 1.8), (T.w / 2, 1.1), (T.w / 2 + 0.6, 1.8)]), "#23262a", 0.95)
    def flanc(T): corps(T); molle(T, T.h_ * 0.45, T.h_ - 0.5); [T.mettre(np.abs(T.t - y) - 0.24, "#1b1e20", 1, haut=0.15) for y in (T.h_ * 0.2,)]
    with o.place(8.0, 0, 2.9, ry=6, rx=-7):
        o.coussin((-3.2, 0, -1.8), (3.2, 8.4, 1.6), corps, 0.7, "agdr", D=4.2, g=flanc, d=flanc); o.coussin((-2.8, 0.3, 1.6), (2.8, 4.2, 3.0), corps, 0.4, "agd", D=5, a=poche); o.coussin((-2.5, 4.4, 1.6), (2.5, 7.2, 2.5), corps, 0.35, "agd", D=5, a=haute)
        o.coussin((3.2, 0.6, -0.9), (4.4, 4.4, 1.2), corps, 0.35, "agd", D=4.4, d=lambda T: (corps(T), T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ * 0.45, 0.2)) - 0.08, "#1b1e20", 0.9)))
        def anse(T): vide(T); decoupe(T, so, ligne_souple(T, [(0.35, T.h_), (0.6, 0.4), (T.w - 0.6, 0.4), (T.w - 0.35, T.h_)]) - 0.30)
        ajouree(o.plan([(-1.1, 9.6, -0.8), (1.1, 9.6, -0.8), (1.1, 8.3, -0.8), (-1.1, 8.3, -0.8)], anse, D=5, double=True, ao=0.2)); fil(o, [(-2.4, 8.2, -0.4), (-3.4, 7.4, 1.4), (-3.5, 4.6, 2.2), (-2.9, 3.4, 2.9)], 0.18, avec(uni("#5a6b52")), 4, 3)
    def sangle(T): vide(T); decoupe(T, so, ligne_souple(T, [(0.5, 0.5), (1.6, 2.4), (4.0, 1.4), (6.4, 2.6)]) - 0.36); decoupe(T, uni("#26282b"), T.rect(5.9, 2.1, 7.0, 3.1, 0.1))
    ajouree(o.plan([(4.0, 0.12, 5.2), (11.2, 0.12, 5.2), (11.2, 0.12, 8.4), (4.0, 0.12, 8.4)], sangle, D=4.6, ao=0.2))


# ------------------------------------------------------------------------------------------------ extincteurs
def extincteur(o, h=7.2, r=1.65, n=8):
    """Extincteur rouge, étiquette, poignée, tuyau et cornet ; centre au sol."""
    R = "#9f2a20"
    def corps(T): peinture(T, R, 6581, 0.35, 0.2); T.b += 0.15; T.mettre(np.abs(T.t - T.h_ + 0.35) - 0.35, "#1d1f21", 1) if T.h_ > 3 else None
    def etiq(T): corps(T); T.mettre(T.rect(0.05, 1.0, T.w - 0.05, T.h_ - 1.6), "#e0dccb", 1); T.mettre(T.rect(0.05, 1.0, T.w - 0.05, 1.7), "#2b2d30", 0.9); T.mettre(T.poly([(T.w * 0.3, 3.3), (T.w * 0.5, 2.0), (T.w * 0.7, 3.3)]), "#b5622b", 0.95); lignes(T, 0.2, 3.7, T.w - 0.2, T.h_ - 1.8, 0.5, "#4a4e52", 0.8, 3, 0.16, 0)
    with o.piece("extinct"):
        P_ = [(r * 0.45, h + 0.9), (r, h - 0.1), (r, 0)]; o.cylindre((0, 0, 0), (0, 1, 0), P_, n, corps, D=4.4, garder=lambda k: k != 0);
        for i, ((r0, y0), (r1, y1)) in enumerate(zip(P_[:-1], P_[1:])): a = [2 * math.pi * (k - 0.5) / n for k in (0, 1)]; o.plan([(r0 * math.sin(a[0]), y0, r0 * math.cos(a[0])), (r0 * math.sin(a[1]), y0, r0 * math.cos(a[1])), (r1 * math.sin(a[1]), y1, r1 * math.cos(a[1])), (r1 * math.sin(a[0]), y1, r1 * math.cos(a[0]))], etiq if i else corps, D=6)
        no = avec(plastique, "#1d1f21", 6583, 0.3); o.boite((-0.5, h + 0.8, -0.5), (0.5, h + 1.7, 0.5), avec(acier, "#a48c4e", 6584, "s", 0.5), "agdr", D=4.4); o.boite((-0.35, h + 1.7, -0.6), (0.35, h + 2.1, 2.0), no, "agdhb", D=4.4); o.boite((-0.3, h + 2.4, -0.5), (0.3, h + 2.75, 1.7), avec(peinture, R, 6585, 0.2), "agdhb", D=4.4)
        fil(o, [(-0.5, h + 1.2, 0), (-r - 0.5, h - 0.4, 0.3), (-r - 0.35, h * 0.45, 0.5)], 0.24, no, 4, 3); o.cylindre((-r - 0.35, h * 0.45, 0.5), (0, -1, 0), [(0.62, 1.9), (0.3, 0)], 5, no, haut=no, D=4, plein=False)


@meuble("t3_extincteurs", (1, 1, 1), matiere="metal")
def t3_extincteurs(o):
    """Deux extincteurs, l'un couché et vidé, un seau de sable rouge."""
    with o.place(4.0, 0, 3.0, ry=12): extincteur(o)
    with o.place(3.6, 0, 8.0, ry=-24, rz=-88, sol=0): extincteur(o)
    ro = avec(peinture, "#9f2a20", 6587, 0.5, 0.2); N = 9
    def seau(T): ro(T); T.mettre(np.abs(T.t - T.h_ * 0.42) - 0.75, "#e0dccb", 0.9); T.mettre(np.abs(T.t - 0.25) - 0.2, "#7d2019", 1, haut=0.2, rond=0.1)
    o.cylindre((12.2, 0, 3.6), (0, 1, 0), [(2.6, 5.6), (1.9, 0)], N, seau, D=4.2, garder=lambda k: k not in (4, 5))
    def sable(T): T.fond("#b39c6c"); T.grain(0.2, 4, 6589, 3); T.h += 0.7 * bruit3(T.P, 0.8, 6590, 3); T.mettre(2.35 - T.disque(T.w / 2, T.h_ / 2, 0), "#9f2a20", 1, haut=0.3); T.mettre(T.trait(T.w * 0.4, T.h_ * 0.4, T.w * 0.44, T.h_ * 0.62, 0.3), "#d8d3c4", 1, haut=0.2)
    o._bout_plat((12.2, 5.3, 3.6), (0, 1, 0), 2.55, N, sable, "sable", 4.4)
    def anse(T): vide(T); decoupe(T, FERRAILLE, ligne_souple(T, [(0.3, 0.3), (0.8, T.h_ * 0.7), (T.w / 2, T.h_ - 0.3), (T.w - 0.8, T.h_ * 0.7), (T.w - 0.3, 0.3)]) - 0.17)
    ajouree(o.plan([(9.6, 5.4, 5.3), (14.8, 5.4, 5.3), (14.6, 2.0, 6.0), (9.8, 2.0, 6.0)], anse, D=5, double=True, ao=0.2))
    ajouree(o.plan([(8.4, 0.08, 6.8), (14.8, 0.08, 6.8), (14.8, 0.08, 11.6), (8.4, 0.08, 11.6)], lambda T: flaque(T, "#cfcbbb", 6591, 0.10, 0.62), D=3.2))


# ------------------------------------------------------------------------------------------------ casier de commissariat
@ouvrable("t3_casier_police", (1, 2, 1), matiere="metal")
def t3_casier_police(o):
    """Casier de commissariat grand ouvert : gilet, képi, ceinturon, rangers ; carton d'archives posé dessus."""
    m = avec(peinture, "#566572", 6601, 0.45, 0.2); x0, x1, z0, z1, y0, H = 1.9, 13.3, 0.5, 9.0, 1.0, 28.0; n = lambda T: (T.fond("#4a565f"), voile(T, 0.12, 6602), T.ombre_bord(0.35, 1.1))
    f = (m, {"D": 2.6}); o.boite((x0, y0, z0), (x1, H, z1), None, "", g=f, d=f, r=(m, {"D": 1}), h=(lambda T: (m(T), poussiere(T, 0.35, 6603)), {"D": 2.6})); o.boite((x0 + 0.3, 0, 1.0), (x1 - 0.3, y0, z1 - 0.5), avec(uni("#1d2226")), "agd", D=2)
    def face(T): m(T); percer(T, T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6)); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6)) - 0.10, "#2b353d", 0.8)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, y0, z1), (x0, y0, z1)], face, D=3)); cavite(o, x0 + 0.5, y0 + 0.5, 1.0, x1 - 0.5, H - 0.5, z1 - 0.03, n, "rgdbh", 2, 0.5)
    for y in (22.0, 6.4): o.boite((x0 + 0.5, y, 1.1), (x1 - 0.5, y + 0.4, z1 - 0.3), m, "ab", h=(m, {"D": 2.6}), D=3)
    def gilet(T): tissu(T, "#26364c", 6605, 0.04, 0.10, 0.2); T.mettre(T.rect(0.9, T.h_ * 0.24, T.w - 0.9, T.h_ * 0.24 + 1.9), "#1a2636", 1, haut=0.1); T.texte("POLICE", T.w / 2, T.h_ * 0.24 + 0.98, 1.25, BLANC_P, force=0.95, etire=0.95); [T.mettre(np.abs(T.rect(x, T.h_ * 0.56, x + 2.6, T.h_ * 0.80, 0.2)) - 0.08, "#141c28", 0.9) for x in (0.8, T.w - 3.4)]; T.mettre(T.poly([(T.w * 0.32, 0), (T.w / 2, 2.4), (T.w * 0.68, 0)]), "#10161f", 1); T.mettre(np.abs(T.s - T.w / 2) - 0.08, "#10161f", 0.9); T.mettre(np.abs(T.t - T.h_ * 0.90) - 0.3, "#c9ccbd", 0.9)
    with o.si_ferme(): vs = avec(tissu, "#26364c", 6605, 0.04, 0.10, 0.2); o.coussin((4.0, 9.4, 3.0), (11.2, 20.8, 5.8), vs, 0.9, "agd", D=4.2, a=gilet, sa=vs, ao=0.45); o.boite((7.3, 20.4, 4.0), (7.8, 22.0, 4.5), avec(uni("#b9bcbe")), "agd", D=4)
    with o.si_ferme(), o.place(5.4, 22.4, 5.0, ry=12):                                                              # képi
        b = avec(tissu, "#1f2c3f", 6607, 0.03, 0.06, 0.1); o.cylindre((0, 0, 0), (0, 1, 0), [(1.9, 2.0), (1.7, 0)], 8, lambda T: (b(T), T.mettre(T.h_ - T.t - 0.5, "#8f8a78", 1)), haut=b, D=4.2, plein=False); o.boite((-1.5, 0.05, 1.4), (1.5, 0.3, 3.0), avec(plastique, "#101214", 6608, 0.6), "ah", D=4.4)
    with o.si_ferme(), o.place(10.2, 22.4, 5.4, ry=-16): o.boite((-1.7, 0, -1.6), (1.7, 2.4, 1.6), avec(carton, KRAFT, 6609, 0.1), "agdh", D=4.4)
    for x, a in ((4.6, 5), (7.0, -6)):
        with o.si_ferme(), o.place(x, y0 + 0.55, 5.4, ry=a): soulier(o, "#1f1d1b", 1, 17, "#141210")
    with o.si_ferme(), o.place(10.6, y0 + 0.55, 5.4, ry=30): matraque(o)
    def dehors(T): m(T); T.mettre(np.abs(T.rect(0.12, 0.12, T.w - 0.12, T.h_ - 0.12)) - 0.07, "#2b353d", 0.6); [T.mettre(T.rect(2.4, y + 0.7 * i, T.w - 2.4, y + 0.7 * i + 0.3, 0.1), "#1c2429", 1, haut=-0.1) for y in (1.4, T.h_ - 4.0) for i in range(4)]; T.mettre(T.rect(T.w / 2 - 2.0, 5.6, T.w / 2 + 2.0, 7.4, 0.05), "#d9d4c4", 1); lignes(T, T.w / 2 - 1.7, 5.9, T.w / 2 + 1.7, 7.2, 0.55, "#2b2d30", 0.85, 4, 0.18, 0)
    def dedans(T): m(T); T.c *= 0.85; T.mettre(T.rect(1.6, 3.0, T.w - 1.6, 9.4), "#d9d4c4", 1); T.mettre(T.rect(1.6, 3.0, T.w - 1.6, 4.1), BLEU_P, 1); [(T.mettre(T.rect(2.1 + 2.9 * (i % 2), 4.6 + 2.4 * (i // 2), 4.4 + 2.9 * (i % 2), 6.6 + 2.4 * (i // 2)), "#8d8a80", 1), T.mettre(T.disque(3.25 + 2.9 * (i % 2), 5.4 + 2.4 * (i // 2), 0.6), "#c9a585", 1), T.mettre(T.rect(2.5 + 2.9 * (i % 2), 6.0 + 2.4 * (i // 2), 4.0 + 2.9 * (i % 2), 6.6 + 2.4 * (i // 2)), "#3a4a5e", 1)) for i in range(4)]; T.mettre(T.rect(2.0, 11.4, 5.6, 15.6), "#cfc79f", 1); lignes(T, 2.3, 11.9, 5.3, 15.2, 0.6, "#3a3d42", 0.8, 9, 0.18, 0); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6)) - 0.12, "#36434d", 0.8)
    with o.place(x1 - 0.1, 0, z1 + 0.05, ry=112): w = x1 - x0 - 5.6; o.boite((-w, y0 + 0.3, 0), (0, H - 0.3, 0.5), m, "gh", D=2.6, a=(dehors, {"D": 3.6}), r=(dedans, {"D": 4.4}))
    with o.place(3.0, H, 7.6, ry=-6): petit_carton(o, 6.4, 3.2, 5.0, "archives_p", "", "#b9a47c", 6612, "agdhr")


def matraque(o):
    """Bâton de défense debout contre la paroi."""
    n = avec(caoutchouc, "#1c1e20", 6611)
    with o.piece("matraque"): o.cylindre((0, 0, 0), (0, 1, 0), [(0.42, 4.8), (0.42, 0)], 5, n, haut=n, D=4); o.boite((0.2, 3.4, -0.35), (1.7, 4.1, 0.35), n, "ahdb", D=4)


# ------------------------------------------------------------------------------------------------ sécurité civile
@ouvrable("t3_caisse_securite_civile", (1, 1, 1), matiere="metal")
def t3_caisse_securite_civile(o):
    """Caisse orange de la sécurité civile ouverte : couverture de survie, casque blanc, corde et lampes."""
    O_ = "#b5562a"; c = lambda T: (plastique(T, O_, 6621, 0.3, 0.6), T.mettre(np.abs((T.s / 2.4) % 1 - 0.5) * 2.4 - 0.22, None, haut=0.25, rond=0.15), T.crasse(0.2, 6622, 0.6, 0.6, (0.28, 0.2, 0.13)), T.ombre_bord(0.1, 0.4))
    def devant(T): c(T); T.mettre(np.abs(T.t - T.h_ * 0.52) - 1.05, BLEU_P, 1, haut=0.05); T.texte("SECOURS", T.w * 0.36, T.h_ * 0.52, 1.35, BLANC_P, force=0.95, etire=0.86); [T.mettre(T.rect(x - 0.6, 0.1, x + 0.6, 1.5, 0.1), "#3a3f42", 1, haut=0.3, rond=0.1) for x in (2.0, T.w - 2.0)]
    def dedans(T):
        objets_eparses(T, ("#2f4a6d", "#c9992c", "#3a3f42", "#8a3a2c"), 9, 5, "#2b1c14", (0.8, 1.8), (0.5, 1.0)); L = Copie(T); q = or_froisse(L); d = T.rect(6.6, 0.6, T.w - 0.6, T.h_ - 0.5, 0.8) + 0.8 * (q - 0.5); k = T.m(d); T.c = mel(T.c, L.c, k); T.h = np.where(d < 0, L.h, T.h); T.b += 0.4 * k
        for r in (1.6, 1.15, 0.7): T.mettre(np.abs(T.disque(4.6, 3.6, r)) - 0.18, "#c9b98a", 1, haut=0.25, rond=0.15)
    def couv(T): c(T); T.c *= 0.75; T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.3)) - 0.12, "#5b2a14", 0.8); T.mettre(T.rect(1.6, 1.4, 6.4, 5.4, 0.05), "#dcd7c6", 1); lignes(T, 2.0, 2.4, 6.0, 5.1, 0.6, "#3a3d42", 0.8, 5, 0.18, 0); T.mettre(T.rect(1.6, 1.4, 6.4, 2.1), BLEU_P, 1); T.mettre(np.abs(T.t - 3.4) - 0.3 + 9 * (T.s < 7.4), "#23262a", 1, haut=0.15); [T.mettre(T.rect(8.0 + 1.5 * i, 2.0, 8.8 + 1.5 * i, 5.0, 0.2), ("#c9992c", "#9f2a20", "#c9992c")[i], 1, haut=0.35, rond=0.3) for i in range(3)]
    with o.place(8.0, 0, 5.2, ry=1): coffre(o, 14.2, 6.0, 7.0, c, dedans, 1.4, 1.2, 97, devant, couv, c, 0.5, 3.8, 5)
    with o.si_ferme(), o.place(4.2, 4.9, 4.8, ry=20): casque_chantier(o, "#dcd8cb")
    # couverture de survie qui déborde
    def surv(T): q = or_froisse(T); T.a = np.where(T.t > T.h_ - 0.9 * bruit3(P3(T.s * 0.9, 0 * T.s, 3.0), 1, 6626, 2), 0.0, 1.0) if T.h_ > 3 else T.a
    for i, q in enumerate((((7.8, 6.1, 7.6), (12.6, 6.1, 7.6), (12.6, 6.25, 9.0), (7.8, 6.25, 9.0)), ((7.8, 6.25, 9.0), (12.6, 6.25, 9.0), (12.9, 0.5, 9.9), (7.3, 0.6, 9.9)), ((7.3, 0.6, 9.9), (12.9, 0.5, 9.9), (12.4, 0.12, 13.0), (8.0, 0.12, 13.0)))):
      with o.si_ferme(): f = o.plan(q, surv, ("surv", i), 4); ajouree(f) if i == 2 else None


def or_froisse(T):
    """Film doré de survie : facettes froissées, larges reflets."""
    a, b = bruit3(T.P, 0.55, 6625, 2), bruit3(T.P, 0.9, 6627, 2); q = np.abs(((a * 3.4 + b * 1.6) % 1) * 2 - 1); T.c[:] = mel(np.broadcast_to(hexa("#8a6420"), T.c.shape), hexa("#d0a648"), lisse(0.05, 0.95, q)); T.c = mel(T.c, hexa("#f0dca0"), 0.8 * lisse(0.88, 0.98, q)); T.h += 0.5 * q; T.b += 0.4; return a


def casque_chantier(o, coul):
    """Casque de protection : coque nervurée, visière."""
    def p(T): plastique(T, coul, 6631, 0.35, 0.4); T.crasse(0.2, 6632, 0.7, 0.6); T.mettre(np.abs(T.s - T.w / 2) - 0.12, None, haut=0.25, rond=0.1) if T.h_ < 2 else None
    with o.piece("casquec" + coul): o.cylindre((0, 0, 0), (0, 1, 0), [(0.9, 2.5), (1.9, 1.7), (2.2, 0)], 8, p, haut=p, D=4.2); o.boite((-1.7, 0, 1.6), (1.7, 0.3, 3.0), p, "agdh", D=4.2)


# ------------------------------------------------------------------------------------------------ pièces à conviction
@ouvrable("t3_caisse_preuves", (1, 1, 1), matiere="metal")
def t3_caisse_preuves(o):
    """Bacs à scellés empilés, ruban jaune, celui du dessus ouvert sur les sachets."""
    g = lambda T: (plastique(T, "#7d8588", 6641, 0.3, 0.5), T.mettre(np.abs(T.t - 0.45) - 0.45, None, haut=0.25, rond=0.1), T.crasse(0.2, 6642))
    def av(T): g(T); T.mettre(T.rect(0.9, 1.1, 5.2, T.h_ - 0.4, 0.05), "#e0dccb", 1); T.mettre(T.rect(0.9, 1.1, 5.2, 1.6), SE.SANG, 1); lignes(T, 1.2, 1.9, 4.9, T.h_ - 0.6, 0.45, "#3a3d42", 0.85, int(T.P[..., 1].mean()), 0.15, 0); T.mettre(np.abs(T.s - T.w * 0.78) - 0.55, "#c9a22c", 1, haut=0.03); T.mettre(np.maximum(np.abs(T.s - T.w * 0.78) - 0.55, np.abs(((T.s + T.t) / 0.9) % 1 - 0.5) - 0.22), "#1d1f21", 0.9)
    def fl(T): g(T); T.mettre(T.rect(T.w / 2 - 1.3, 1.2, T.w / 2 + 1.3, 1.9, 0.3), "#1b1d1f", 1, haut=-0.2)
    def couvercle(T): plastique(T, "#5d6568", 6643, 0.3, 0.5); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.3)) - 0.12, None, haut=0.2, rond=0.12); poussiere(T, 0.2, 6644); T.mettre(np.abs(T.s - T.w * 0.78) - 0.55, "#c9a22c", 1)
    def bac_(y, ry, ouvert=False):
        with o.place(8.1, y, 4.1, ry=ry):
            f = (fl, {"D": 4}); o.boite((-5.2, 0, -3.7), (5.2, 3.3, 3.7), None, "", a=(av, {"D": 5}), g=f, d=f, r=(g, {"D": 1.4}), h=None if ouvert else (couvercle, {"D": 3}))
            if ouvert:
                def sachets(T): T.fond("#1d2022"); [SE.sachet(T, x, y_, a, ob, 3.6, 3.0) for x, y_, a, ob in ((2.0, 1.9, 0.2, 2), (8.0, 1.8, -0.25, 3), (5.0, 2.6, 0.1, 0), (3.0, 5.0, -0.2, 1), (7.6, 5.2, 0.2, 0))]; T.ombre_bord(0.35, 0.7)
                creux(o, -4.9, 4.9, -3.4, 3.4, 3.3, 0.9, assombri(g, 0.7), sachets, 5.4, 0.35, 1.9, g=6646); bord_ouvert(o, -5.2, 5.2, -3.7, 3.7, 3.3, g, 0.3, 4)
    bac_(0, 1); bac_(3.35, -4); bac_(6.7, 3, True)
    def sa(ob):
        def p(T): vide(T); SE.sachet(T, T.w / 2, T.h_ / 2, 0, ob, T.w - 0.2, T.h_ - 0.2, True)
        return p
    with o.si_ferme(), o.place(11.4, 8.8, 7.9, rx=-12, rz=-8): ajouree(o.plan([(-1.7, 1.4, 0), (1.7, 1.4, 0), (1.7, -1.8, 0), (-1.7, -1.8, 0)], sa(1), D=6, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ extincteur sur roues
@meuble("t3_extincteur_chariot", (1, 2, 1), matiere="metal")
def t3_extincteur_chariot(o):
    """Grand extincteur sur roues, tuyau enroulé et cornet noir, étiquette d'emploi."""
    R = "#9f2a20"; r = lambda T: (peinture(T, R, 6651, 0.4, 0.2), T.b.__iadd__(0.12)); no = avec(caoutchouc, "#1f2123", 6652); N = 9; cx, cz = 8.4, 5.4; f = avec(acier, "#8d9294", 6653, "t", 0.4)
    o.cylindre((cx, 1.2, cz), (0, 1, 0), [(1.1, 13.2), (2.6, 11.4), (2.75, 10.6), (2.75, 0)], N, r, D=4, garder=lambda k: k not in (0,))
    def et(T): r(T); T.mettre(T.rect(0.05, 2.4, T.w - 0.05, 8.4), "#e0dccb", 1); T.mettre(T.rect(0.05, 2.4, T.w - 0.05, 3.5), "#2b2d30", 1); [T.mettre(np.abs(T.rect(0.3, 3.9 + 1.5 * i, T.w - 0.3, 5.1 + 1.5 * i)) - 0.06, "#3a3d42", 0.9) for i in range(3)]; T.mettre(T.poly([(0.6, 4.9), (T.w / 2, 4.1), (T.w - 0.6, 4.9)]), "#b5622b", 1); T.mettre(T.trait(0.6, 6.4, T.w - 0.6, 5.7, 0.2), "#3f6f9a", 1); T.mettre(T.trait(0.6, 7.3, T.w - 0.6, 7.7, 0.2), "#4a7a3f", 1)
    a = [2 * math.pi * (k - 0.5) / N for k in (0, 1)]; q = lambda t, R_, y: (cx + R_ * math.sin(t), y, cz + R_ * math.cos(t)); o.plan([q(a[0], 2.75, 11.8), q(a[1], 2.75, 11.8), q(a[1], 2.75, 1.2), q(a[0], 2.75, 1.2)], et, D=5.4)
    for (r0, y0), (r1, y1) in (((1.1, 14.4), (2.6, 12.6)), ((2.6, 12.6), (2.75, 11.8))): o.plan([q(a[0], r0, y0), q(a[1], r0, y0), q(a[1], r1, y1), q(a[0], r1, y1)], r, D=4)
    lt = avec(acier, "#a48c4e", 6654, "s", 0.5); o.boite((cx - 0.7, 14.2, cz - 0.7), (cx + 0.7, 15.6, cz + 0.7), lt, "agdh", D=4.4); o.boite((cx - 1.6, 15.6, cz - 0.35), (cx + 1.6, 16.1, cz + 0.35), no, "agdhb", D=4)
    def mano(T): lt(T); cadran(T, T.w / 2, T.h_ / 2, T.w * 0.42, 0.5)
    o.boite((cx - 0.55, 14.5, cz + 0.7), (cx + 0.55, 15.5, cz + 1.0), lt, "gdhb", a=(mano, {"D": 7}))
    for x in (cx - 3.0, cx + 3.0): tube(o, (x, 1.7, cz - 2.2), (x, 12.6, cz - 2.6), 0.32, f, 4, 3.4, cle="cadre")
    tube(o, (cx - 3.0, 12.6, cz - 2.6), (cx + 3.0, 12.6, cz - 2.6), 0.32, f, 4, 3.4)
    for x in (cx - 3.5, cx + 3.5):
        with o.place(x, 1.7, cz - 2.0): SE.roulette(o, 1.7, 0.9, "#b9bcbe")
    # tuyau en boucles et cornet
    P_ = [(cx + 0.7, 14.9, cz), (cx + 3.6, 13.4, cz + 0.9), (cx + 3.5, 8.0, cz + 2.4), (cx + 2.4, 2.4, cz + 4.6), (cx - 0.2, 0.4, cz + 6.0), (cx - 2.4, 0.5, cz + 6.0)]; tuyau(o, P_, 0.34, no, 5, 3.4)
    with o.place(P_[-1][0], 0.72, P_[-1][2], ry=74): o.cylindre((-0.4, 0, 0), (1, 0, 0), [(0.75, 3.0), (0.38, 0.9), (0.38, 0)], 6, no, haut=lambda T: (no(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.55), "#0d0e0f", 1)), D=4, plein=False)


# ------------------------------------------------------------------------------------------------ brancard
@meuble("t3_brancard", (2, 1, 1), matiere="tissu")
def t3_brancard(o):
    """Brancard de toile orange, sangles et couverture, trousse ouverte posée dessus."""
    al = avec(acier, "#a9afb1", 6661, "s", 0.45); no = avec(caoutchouc, "#1f2123", 6662); x0, x1, z0, z1, y = 4.0, 28.0, 1.8, 8.4, 2.1
    for z in (z0, z1): tube(o, (1.8, y, z), (30.2, y, z), 0.42, al, 6, 3, cle="longeron"); [tube(o, (a, y, z), (b, y, z), 0.52, no, 6, 3.4, "ab" if b in (31.4, 0.6) else "a", cle="poignee%d" % (a > 9)) for a, b in ((0.6, 3.0), (31.4, 29.0))]
    def toile(T):
        tissu(T, "#b5562a", 6663, 0.03, 0.10, 0.25); T.crasse(0.25, 6664, 0.4, 0.5); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.5, "#7a3a1c", 0.8, haut=0.1); T.c *= (1 - 0.20 * np.exp(-((T.t - T.h_ / 2) / 1.6) ** 2))[..., None]
        for x in (5.4, 16.6): T.mettre(np.abs(T.s - x) - 0.6, "#23262a", 1, haut=0.14, rond=0.1); T.mettre(T.rect(x - 0.9, T.h_ / 2 - 0.7, x + 0.9, T.h_ / 2 + 0.7, 0.1), "#a9afb1", 1, haut=0.25, rond=0.1); T.mettre(T.rect(x - 0.4, T.h_ / 2 - 0.3, x + 0.4, T.h_ / 2 + 0.3), "#8a2f26", 1)
    m = (z0 + z1) / 2
    for (za, ya), (zb, yb) in (((z0, y + 0.3), (m, y - 0.6)), ((m, y - 0.6), (z1, y + 0.3))): o.plan([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], (lambda T, h=za == z0: demi(T, toile, h)), ("toile", za == z0), 3.4)
    for x in (6.0, 26.0): [o.boite((x - 0.45, 0, z - 0.35), (x + 0.45, y, z + 0.35), al, "agd", D=3.2, cle="patin") for z in (z0, z1)]
    cv = lambda T: (tissu(T, "#8f8a78", 6665, 0.03, 0.08, 0), [T.mettre(np.abs(T.t - T.h_ * q) - 0.3, "#8a3a2c", 0.8) for q in (0.2, 0.8)]); o.cylindre((5.6, 3.0, z0 + 0.6), (0, 0, 1), [(1.25, 5.4), (1.25, 0)], 7, cv, haut=lambda T: (cv(T), T.mettre(np.abs((T.disque(T.w / 2, T.h_ / 2, 0) * 2.2) % 1 - 0.5) - 0.14, "#4a463a", 0.7)), D=4, plein=False, avant=(0, -1, 0))
    ro = avec(tissu, "#9a2f26", 6667, 0.035, 0.08, 0.3)
    def dv(T): ro(T); glissiere(T, 0.5, T.w - 0.5, 0.6); T.mettre(np.abs(T.t - T.h_ * 0.86) - 0.2, "#c9ccbd", 0.95); T.mettre(T.rect(T.w / 2 - 0.95, 1.0, T.w / 2 + 0.95, 2.6, 0.12), "#2c6a48", 1, haut=0.08); T.mettre(T.croix(T.w / 2, 1.8, 0.6, 0.36), "#e6e8e0", 1)
    with o.place(22.8, 1.8, 5.2, ry=-9): o.coussin((-3.3, 0, -2.0), (3.3, 3.3, 2.0), ro, 0.6, "agdr", D=4.2, a=dv); o.boite((-1.2, 3.3, -0.4), (1.2, 3.9, 0.4), avec(tissu, "#1f2225", 6668), "agdh", D=4)
    with o.place(13.0, 1.65, 5.2, ry=24): MI.compresses(o, 6.0, 4.0, 3)


def demi(T, p, haut):
    """Moitié d'une toile peinte d'un seul tenant, creusée au milieu."""
    h = T.h_; t = T.t.copy(); T.t = t if haut else t + h; T.h_ = 2 * h; p(T); T.t, T.h_ = t, h


# ------------------------------------------------------------------------------------------------ armoire à fusils
@ouvrable("t3_armoire_fusils", (1, 2, 1), matiere="bois")
def t3_armoire_fusils(o):
    """Armoire à fusils de chasseur en noyer, vitre brisée, deux fusils restés au râtelier, tiroir à cartouches."""
    p = fil_bois("#6f4326", "#3f2412", 6671, 0.6); x0, x1, z0, z1, H = 2.9, 13.1, 0.5, 7.2, 26.0; n = lambda T: (T.fond("#3d4a34"), T.grain(0.08, 4, 6672, 2), T.ombre_bord(0.35, 1.0))
    f = (p, {"D": 3}); o.boite((x0, 1.2, z0), (x1, H, z1), None, "", g=f, d=f, r=(p, {"D": 1})); o.boite((x0 - 0.3, 0, z0 - 0.1), (x1 + 0.3, 1.2, z1 + 0.3), p, "agdh", D=3.4); o.boite((x0 - 0.5, H, z0 - 0.1), (x1 + 0.5, 27.2, z1 + 0.6), p, "agdr", D=3.4, h=(lambda T: (p(T), poussiere(T, 0.35, 6673)), {"D": 2.6}))
    def face(T):
        p(T); percer(T, T.rect(1.1, 1.2, T.w - 1.1, T.h_ - 6.0, 0.1)); T.mettre(np.abs(T.rect(1.1, 1.2, T.w - 1.1, T.h_ - 6.0, 0.1)) - 0.12, "#24130a", 0.8); T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 5.3, 0.1)) - 0.06, "#24130a", 0.8)
        moulure(T, 0.6, T.h_ - 4.6, T.w - 0.6, T.h_ - 0.6, bombe=0.6); T.mettre(T.disque(T.w / 2, T.h_ - 2.6, 0.45), "#b99a4e", 1, haut=0.35, rond=0.25); T.mettre(T.rect(T.w - 0.95, 9.4, T.w - 0.35, 11.4, 0.1), "#b99a4e", 1, haut=0.12); T.mettre(T.rect(T.w - 0.72, 10.0, T.w - 0.56, 10.8), "#17100a", 1)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 1.2, z1), (x0, 1.2, z1)], face, D=4.4)); cavite(o, x0 + 0.8, 6.8, 1.4, x1 - 0.8, H - 1.0, z1 - 0.03, n, "rgdb", 2.2, 0.5)
    o.boite((x0 + 0.8, 19.0, 1.5), (x1 - 0.8, 19.9, 3.6), p, "ah", D=4, h=(lambda T: (p(T), [T.mettre(T.rect(1.0 + 2.2 * i, 0.6, 2.0 + 2.2 * i, 9, 0.4), "#1d120a", 1) for i in range(4)]), {"D": 4}))
    for x, a in ((5.6, 0), (9.9, 1)):
        with o.si_ferme(), o.place(x, 7.0, 1.7, rz=(0.6, -1.0)[a]): fusil_chasse(o)
    def porte(T): vitre(T, 2, 21, 0.3); k = T.rect(0.45, 0.45, T.w - 0.45, T.h_ - 0.45); L = Copie(T); p(L); T.c = np.where((k > 0)[..., None], L.c, T.c); T.a = np.where(k > 0, 1.0, T.a)
    with o.pivote((x1 - 0.7, 0, z1 + 0.04), ry=82): ajouree(o.plan([(x0 + 1.0, H - 1.1, z1 + 0.04), (x1 - 1.0, H - 1.1, z1 + 0.04), (x1 - 1.0, 7.1, z1 + 0.04), (x0 + 1.0, 7.1, z1 + 0.04)], o.ouv(lambda T: vitre(T, 2, 21, 0.3), porte), D=4, ao=0.0, double=o.ouv(False, True)))
    with o.si_ferme(), o.place(8.0, 6.85, 5.4, ry=8): MI.boite_cart(o, 0, "agdh")


def fusil_chasse(o, h=17.0):
    """Fusil de chasse debout, crosse en bas, plaqué contre z = 0."""
    bo = avec(bois, "#7d4f2c", "#4f2f18", 6681, "t", 0, 0.7, 0.5); ac = avec(tole, "#2f3437", 6682, 0.5, nu="#7d8387", brille=0.35)
    with o.piece("fchasse"):
        o.plan([(-0.45, 5.0, 0.8), (0.75, 5.0, 0.8), (1.5, 0, 0.8), (-0.8, 0, 0.8)], bo, D=5); o.plan([(0.75, 5.0, 0.8), (0.75, 5.0, 0), (1.5, 0, 0), (1.5, 0, 0.8)], bo, D=4); o.plan([(-0.45, 5.0, 0), (-0.45, 5.0, 0.8), (-0.8, 0, 0.8), (-0.8, 0, 0)], bo, D=4)
        o.boite((-0.55, 5.0, 0), (0.65, 7.2, 0.9), ac, "agd", D=5); o.boite((-0.5, 7.2, 0.1), (0.5, 10.8, 0.95), bo, "agdh", D=4.6); o.boite((-0.42, 10.8, 0.15), (0.42, h, 0.7), lambda T: (ac(T), T.mettre(np.abs(T.s - T.w / 2) - 0.07, "#14171a", 0.9)), "agdh", D=5)


# ------------------------------------------------------------------------------------------------ caisse de pièges
@meuble("t3_caisse_pieges", (1, 1, 1), matiere="bois")
def t3_caisse_pieges(o):
    """Caisse de trappeur pleine de pièges et de chaînes ; un piège à mâchoires armé devant."""
    fe = lambda T: fonte(T, "#6d6358", 6691, 0.7)
    def pieges(T):
        T.fond("#1c1510")
        for x, y, r in ((2.4, 2.4, 1.5), (6.2, 3.4, 1.7), (4.4, 1.6, 1.3)):
            for dr in (0, 0.42): T.mettre(np.abs(T.disque(x, y, r - dr)) - 0.17, ("#7a6a58", "#5a4c3e")[dr > 0], 1, haut=0.3, rond=0.12)
            a = np.arctan2(T.t - y, T.s - x); q = T.disque(x, y, 0); T.mettre(np.maximum(np.abs(q - r + 0.2) - 0.35, np.abs(np.sin(a * 7)) * -1 + 0.78), "#8d7d6a", 1, haut=0.3); T.mettre(T.rect(x - 0.5, y - 0.35, x + 0.5, y + 0.35), "#8a7a66", 1, haut=0.2)
        L = ligne_souple(T, [(0.5, 4.8), (2.6, 4.2), (4.6, 5.2), (7.6, 1.2)]); T.mettre(np.maximum(L - 0.24, np.abs(((T.s + T.t) * 1.3) % 1 - 0.5) - 0.32), "#9a9184", 1, haut=0.35); T.ombre_bord(0.35, 0.7)
    with o.place(6.4, 0, 4.2, ry=3): cageot(o, 9.0, 4.8, 6.2, "pieges", pieges, "", 3, 0.6)
    # piège armé : socle, deux mâchoires, chaîne et anneau
    def socle(T): vide(T); decoupe(T, fe, np.minimum(np.minimum(T.trait(0.3, T.h_ / 2, T.w - 0.3, T.h_ / 2, 0.5), T.trait(T.w / 2, 0.4, T.w / 2, T.h_ - 0.4, 0.5)), T.disque(T.w / 2, T.h_ / 2, 0.75))); decoupe(T, fe, np.abs(T.disque(T.w / 2, T.h_ / 2, 2.05)) - 0.22)
    def dents_m(T): vide(T); x, y = T.w / 2, T.h_; q = np.hypot(T.s - x, T.t - y); a = np.arctan2(T.t - y, T.s - x); decoupe(T, fe, np.abs(q - 1.95) - 0.17); decoupe(T, fe, np.maximum(np.abs(q - 2.2) - 0.32, 0.55 - np.abs(np.sin(a * 6.5)) - 0.25))
    with o.place(10.4, 0, 11.2, ry=-18):
        ajouree(o.plan([(-3.0, 0.2, -2.6), (3.0, 0.2, -2.6), (3.0, 0.2, 2.6), (-3.0, 0.2, 2.6)], socle, D=5, ao=0.2))
        for s in (-1, 1):
            with o.place(0, 0.25, 0, rx=s * 40): ajouree(o.plan([(-2.6, 2.6, 0), (2.6, 2.6, 0), (2.6, 0, 0), (-2.6, 0, 0)], dents_m, ("machoire",), 5.4, double=True, ao=0.2))
    def chaine(T): vide(T); L = ligne_souple(T, [(0.4, 0.8), (1.8, 2.2), (3.6, 1.0), (5.0, 2.4)]); decoupe(T, fe, L - 0.27); T.mettre(np.maximum(L - 0.10, 0.22 - np.abs((T.s * 1.1) % 1 - 0.5)), "#1d1712", 1); decoupe(T, fe, np.abs(T.disque(5.4, 2.6, 0.55)) - 0.16)
    with o.place(4.4, 0.12, 11.2, ry=8): ajouree(o.plan([(-3.2, 0, -1.7), (3.2, 0, -1.7), (3.2, 0, 1.7), (-3.2, 0, 1.7)], chaine, D=5, ao=0.2))
    ajouree(o.plan([(11.4, 0.16, 2.6), (15.6, 0.16, 2.6), (15.6, 0.16, 6.8), (11.4, 0.16, 6.8)], corde_lovee(), D=5.4, ao=0.3))


# ------------------------------------------------------------------------------------------------ trousse de soins
@meuble("t3_trousse_soins", (1, 1, 1), matiere="tissu")
def t3_trousse_soins(o):
    """Sacoche de médecin en cuir grande ouverte, stéthoscope, flacons, tensiomètre et plaquettes."""
    C = "#5f3a24"; c = lambda T: (cuir(T, C, 51), T.ombre_bord(0.12, 0.35))
    def av(T): c(T); T.couture([(0.4, 0.5), (T.w - 0.4, 0.5), (T.w - 0.4, T.h_ - 0.4), (0.4, T.h_ - 0.4)], "#c99a66", ferme=True); T.mettre(T.rect(T.w / 2 - 1.1, 0.9, T.w / 2 + 1.1, 3.0, 0.15), "#dcd8cb", 1, haut=0.08); T.mettre(T.rect(T.w / 2 - 0.95, 1.05, T.w / 2 + 0.95, 2.85, 0.1), "#2c6a48", 1); T.mettre(T.croix(T.w / 2, 1.95, 0.66, 0.38), "#e6e8e0", 1)
    x, z, y = 7.8, 4.6, 5.6; o.boite((x - 4.6, 0, z - 2.7), (x + 4.6, y, z + 2.7), None, "", a=(av, {"D": 5.4}), r=(c, {"D": 1.6})); [o.plan(q, c, "bout%d" % i, 4) for i, q in enumerate(([(x - 4.6, y, z - 2.7), (x - 4.6, y, z + 2.7), (x - 4.6, 0, z + 2.7), (x - 4.6, 0, z - 2.7)], [(x + 4.6, y, z + 2.7), (x + 4.6, y, z - 2.7), (x + 4.6, 0, z - 2.7), (x + 4.6, 0, z + 2.7)]))]
    def dedans(T): objets_eparses(T, ("#dcd8cb", "#3d6f96", "#c9a585", "#dcd8cb", "#3f8a5a"), 12, 9, "#1d120b", (0.6, 1.5), (0.5, 0.9)); [rouleaux_bande(T, a, b, 0.75) for a, b in ((1.6, 1.5), (7.0, 3.4))]
    dedans_boite(o, x - 4.3, y - 1.4, z - 2.4, x + 4.3, y, z + 2.4, assombri(c, 0.6), 2.4); o.plan([(x - 4.3, y - 1.4, z - 2.4), (x + 4.3, y - 1.4, z - 2.4), (x + 4.3, y - 1.4, z + 2.4), (x - 4.3, y - 1.4, z + 2.4)], dedans, D=5.4, ao=0.4); bord_ouvert(o, x - 4.6, x + 4.6, z - 2.7, z + 2.7, y, lambda T: (cuir(T, "#4a2c19", 52), T.mettre(np.abs(np.minimum(T.t, T.h_ - T.t) - 0.15) - 0.1, "#b99a4e", 0.9)), 0.3, 4.4)
    for s, a in ((-1, -52), (1, 34)):                                                                    # les deux rabats rigides
        with o.place(x, y, z + s * 2.7, rx=a): o.plan([(-4.6, 2.2, 0), (4.6, 2.2, 0), (4.6, 0, 0), (-4.6, 0, 0)], lambda T: (c(T), T.mettre(T.t - 0.3, "#b99a4e", 0.9)), ("rab", s), 4.4, double=True)
    with o.place(5.4, y - 1.4, 5.6, ry=8): MI.flacon(o, 0)
    with o.place(9.8, y - 1.4, 5.4): MI.flacon(o, 1)
    def steth(T): vide(T); n = avec(caoutchouc, "#1f2326", 6701); decoupe(T, n, ligne_souple(T, [(0.8, 0.8), (2.4, 2.8), (4.6, 2.2), (6.0, 3.4), (8.0, 2.0)]) - 0.27); decoupe(T, n, ligne_souple(T, [(0.8, 0.8), (1.0, 2.6), (2.4, 2.8)]) - 0.24); decoupe(T, avec(acier, "#b9bcbe", 6702, "s", 0.5), T.disque(8.2, 1.7, 0.95)); T.mettre(T.disque(8.2, 1.7, 0.55), "#e6e6de", 1); T.mettre(np.minimum(T.disque(0.8, 0.8, 0.4), T.disque(1.4, 0.5, 0.4)), "#dcdcd4", 1)
    with o.place(5.4, 0.14, 10.8, ry=-6): ajouree(o.plan([(-4.6, 0, -2.0), (4.6, 0, -2.0), (4.6, 0, 2.0), (-4.6, 0, 2.0)], steth, D=5, ao=0.2))
    with o.place(12.4, 0, 9.0, ry=-24): MI.boite_med(o, 1, "agdh")
    with o.place(13.8, 0, 6.0, ry=30): o.cylindre((0, 1.15, -0.75), (0, 0, 1), [(1.15, 0.6), (1.15, 0)], 8, avec(plastique, "#26282b", 6703, 0.3), haut=lambda T: (T.fond("#26282b"), cadran(T, T.w / 2, T.h_ / 2, 0.92, 0.7)), D=6, plein=False, avant=(0, -1, 0))


# ------------------------------------------------------------------------------------------------ caisse saisie en douane
@ouvrable("t3_caisse_douane", (1, 1, 1), matiere="bois")
def t3_caisse_douane(o):
    """Caisse de contrebande forcée : bouteilles dans la paille, cartouches de cigarettes, scellé rouge et pied-de-biche."""
    b = lambda T: (bois(T, "#8d6f49", "#5f4729", g=6711, planches=2.4, contraste=0.8, use=0.4), T.crasse(0.25, 6712, 0.5, 0.7, (0.2, 0.15, 0.09)))
    def cote(T): b(T); [(T.mettre(np.abs(T.s - x) - 0.75, "#7a5f3c", 1, haut=0.25, rond=0.08), [T.mettre(T.disque(x, y, 0.13), "#2b2621", 1) for y in (0.7, T.h_ / 2, T.h_ - 0.7)]) for x in (0.75, T.w - 0.75)]; T.ombre_bord(0.12, 0.4)
    def devant(T): cote(T); MI.pochoir(T, "DOUANE", T.w / 2, T.h_ * 0.33, 1.7, "#22180e"); T.mettre(np.abs(T.t - T.h_ * 0.70) - 0.95, "#8f2c26", 0.94); T.texte("SAISIE", T.w * 0.46, T.h_ * 0.70, 1.4, BLANC_P, force=0.97); T.mettre(T.disque(T.w * 0.80, T.h_ * 0.70, 0.9), "#7a1f1a", 1, haut=0.2, rond=0.2)
    def dedans(T):
        T.fond("#a08a52"); T.c *= (0.5 + 0.8 * bruit3(P3(T.s * 0.7 + T.t * 0.5, T.t * 3.2 - T.s * 1.7, 1.0), 1, 6713, 3))[..., None]
        for i in range(3): x = 1.6 + 1.9 * i; T.mettre(T.rect(x - 0.62, 0.8, x + 0.62, 5.2, 0.3), ("#2f4a2c", "#5a3216", "#2f4a2c")[i], 1, haut=0.4, rond=0.5); T.mettre(T.rect(x - 0.28, 5.0, x + 0.28, 7.2, 0.1), ("#2f4a2c", "#5a3216", "#2f4a2c")[i], 1, haut=0.3, rond=0.2); T.mettre(T.rect(x - 0.6, 2.0, x + 0.6, 4.2), "#d9cfb0", 0.95)
        for i, (x, y) in enumerate(((7.4, 0.6), (7.4, 3.0), (7.4, 5.4))): T.mettre(T.rect(x, y, x + 4.4, y + 2.1, 0.05), ("#a5382b", "#d9d4c4", "#2f4a6d")[i], 1, haut=0.35, rond=0.1); T.mettre(T.rect(x + 0.5, y + 0.5, x + 2.4, y + 1.6), ("#d9d4c4", "#a5382b", "#d9d4c4")[i], 0.95); T.mettre(np.abs(T.s - x - 3.4) - 0.1, "#c9a24a", 0.9 if i != 1 else 0.0)
        T.ombre_bord(0.35, 0.9)
    with o.place(8.0, 0, 6.0, ry=2):
        w, h, p = 6.4, 8.4, 5.0; c = (cote, {"D": 3.6}); o.boite((-w, 0, -p), (w, h, p), None, "", a=(devant, {"D": 5}), g=c, d=c, r=(b, {"D": 1.4})); creux(o, -w + 0.5, w - 0.5, -p + 0.5, p - 0.5, h, 1.8, assombri(b, 0.6), dedans, 4.6, 0.4, 3.2, fond_fouille("#3a2c1a", 6716, 3, "#a08a52")); bord_ouvert(o, -w, w, -p, p, h, b, 0.5, 3.6)
        with o.place(-1.6, h + 0.05, -2.6, ry=-9, rz=0): o.boite((-5.2, 0, -2.3), (5.6, 0.7, 2.3), b, "agdr", D=3.6, h=(lambda T: (b(T), T.mettre(np.abs(T.s - 1.2) - 0.7, "#7a5f3c", 1, haut=0.2), T.mettre(np.abs(T.s - T.w + 1.2) - 0.7, "#7a5f3c", 1, haut=0.2), poussiere(T, 0.2, 6714)), {"D": 3.6}), b=(assombri(b, 0.5), {"D": 1.2}))
    with o.place(4.4, 0, 13.4, ry=12): o.boite((-3.4, 0, -0.75), (3.4, 0.6, 0.75), b, "agdh", D=3.6)
    fe = avec(fonte, "#3a4046", 6715, 0.4)
    with o.place(11.0, 0.35, 12.8, ry=-20): tube(o, (-3.2, 0, 0), (2.6, 0, 0), 0.30, fe, 5, 3.6, "a"); tube(o, (2.6, 0, 0), (3.6, 0.8, 0), 0.30, fe, 5, 3.6, "b")


# ------------------------------------------------------------------------------------------------ bouée et gilet
@meuble("t3_bouee_sauvetage", (1, 1, 1), matiere="metal")
def t3_bouee_sauvetage(o):
    """Bouée orange et blanche appuyée au mur sur un coffre gris, gilet de sauvetage, corde et fusée de détresse."""
    g = lambda T: (plastique(T, "#7f8789", 6721, 0.3, 0.5), T.crasse(0.22, 6722)); x0, x1, z0, z1, h = 2.2, 13.8, 2.6, 9.6, 5.4
    def av(T): g(T); T.mettre(np.abs(T.t - 1.3) - 0.08, "#3a3f41", 0.9, haut=-0.12); T.mettre(np.abs(T.t - 3.3) - 0.95, "#b5562a", 1); T.texte("SAUVETAGE", T.w / 2, 3.32, 1.2, BLANC_P, force=0.95, etire=0.92); [T.mettre(T.rect(x - 0.5, 0.7, x + 0.5, 1.9, 0.1), "#3a3f42", 1, haut=0.25, rond=0.1) for x in (1.6, T.w - 1.6)]
    f = (lambda T: (g(T), T.mettre(np.abs(T.t - 1.3) - 0.08, "#3a3f41", 0.9, haut=-0.12), T.mettre(T.rect(T.w / 2 - 1.4, 2.2, T.w / 2 + 1.4, 3.0, 0.3), "#1d2022", 1, haut=-0.2)), {"D": 4}); o.boite((x0, 0, z0), (x1, h, z1), None, "", a=(av, {"D": 5}), g=f, d=f, r=(g, {"D": 1.4}), h=(lambda T: (g(T), T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.3)) - 0.14, None, haut=0.2, rond=0.12), poussiere(T, 0.2, 6723)), {"D": 3.6}))
    R, r_, N = 3.2, 1.75, 12
    def quart(a, T): k = np.abs(((a / (2 * math.pi) * 4) % 1) - 0.5) < 0.16; return k
    def anneau_(T):
        x, y = T.w / 2, T.h_ / 2; q = np.hypot(T.s - x, T.t - y); a = np.arctan2(T.t - y, T.s - x) + math.pi / 4; plastique(T, "#b5562a", 6725, 0.3, 0.3); L = Copie(T); plastique(L, "#dcd8cb", 6726, 0.3, 0.3); T.c = np.where(quart(a, T)[..., None], L.c, T.c); m = (R + r_) / 2; T.c *= (1.08 - 0.35 * np.abs((q - m) / (R - r_) * 2) ** 2)[..., None]; T.crasse(0.2, 6727); T.a = np.where((q < R) & (q > r_), 1.0, 0.0)
    def tour(T): plastique(T, "#b5562a", 6725, 0.3, 0.3); T.c *= 0.85; T.crasse(0.2, 6728)
    with o.place(8.0, h + R - 0.1, 2.7, rx=-13, rz=9):
        for s in (1,): ajouree(o.plan([(-R, R, 0.75), (R, R, 0.75), (R, -R, 0.75), (-R, -R, 0.75)], anneau_, "bouee", 5))
        o.cylindre((0, 0, -0.75), (0, 0, 1), [(R, 1.5), (R, 0)], N, tour, D=4, avant=(0, -1, 0)); V = lambda z: [(r_ * math.cos(2 * math.pi * (k + 0.5) / 8), r_ * math.sin(2 * math.pi * (k + 0.5) / 8), z) for k in range(8)]; o.gaine([V(0.75)[::-1], V(-0.75)[::-1]], assombri(tour, 0.7), D=3)
    # gilet posé devant, corde lovée
    gi = lambda T: (tissu(T, "#c2602c", 6731, 0.03, 0.10, 0.2), T.ombre_bord(0.14, 0.35))
    def gil(T): gi(T); [T.mettre(np.abs(T.t - y) - 0.30, "#c9ccbd", 0.95) for y in (T.h_ * 0.3, T.h_ * 0.72)]; T.mettre(np.abs(T.s - T.w / 2) - 0.12, "#5b2a14", 0.9); T.mettre(T.rect(T.w / 2 - 0.55, T.h_ * 0.46, T.w / 2 + 0.55, T.h_ * 0.58, 0.1), "#23262a", 1, haut=0.2)
    with o.place(10.6, 0, 12.0, ry=-14): [o.coussin((x, 0, -2.4), (x + 2.6, 1.7, 2.4), gi, 0.5, "agd", D=4, cle="pan%d" % (x > 0), h=gil) for x in (-2.7, 0.1)]
    ajouree(o.plan([(3.0, 0.16, 10.0), (7.6, 0.16, 10.0), (7.6, 0.16, 14.4), (3.0, 0.16, 14.4)], corde_lovee(), D=5.4, ao=0.3))


# ------------------------------------------------------------------------------------------------ équipement anti-émeute
def bouclier(o, h=13.4):
    """Bouclier de polycarbonate cintré : cadre noir, plaque POLICE, reflets (vide entre les reflets)."""
    no = avec(plastique, "#1b1e21", 6741, 0.35, 0.4); X, Z = (-3.0, -1.3, 1.3, 3.0), (0, 0.6, 0.6, 0)
    def pan(i):
        u0, g_, d_ = (0, 1.7, 4.3)[i], i == 0, i == 2
        def p(T):
            vide(T); q = ((T.s + u0) * 0.8 + T.t) / 5.4
            for a, w in ((0.20, 0.05), (0.32, 0.02), (0.78, 0.03)): decoupe(T, uni("#c9d6da"), np.where(np.abs(q % 1 - a) < w, -0.2, 0.4))
            decoupe(T, no, np.minimum(np.minimum(T.t, T.h_ - T.t) - 0.42, np.minimum(T.s - 0.42 if g_ else 9 + 0 * T.s, T.w - T.s - 0.42 if d_ else 9 + 0 * T.s)))
        return p
    for i in range(3): ajouree(o.plan([(X[i], h, Z[i]), (X[i + 1], h, Z[i + 1]), (X[i + 1], 0, Z[i + 1]), (X[i], 0, Z[i])], pan(i), ("bouclier", i), 4.6, double=True, ao=0.0))
    def plq(T): T.fond(BLEU_P); T.crasse(0.15, 6743); T.texte("POLICE", T.w / 2, T.h_ / 2, 1.25, BLANC_P, force=0.97, etire=0.82)
    o.plan([(-2.75, h * 0.72, 0.64), (2.75, h * 0.72, 0.64), (2.75, h * 0.55, 0.64), (-2.75, h * 0.55, 0.64)], plq, "plaque", 5.4, double=True, ao=0.0); o.boite((-1.1, h * 0.40, 0.0), (1.1, h * 0.40 + 0.7, 0.6), no, "hbgdr", D=3, cle="poigneeb")


@meuble("t3_boucliers", (1, 1, 1), matiere="metal")
def t3_boucliers(o):
    """Matériel de maintien de l'ordre : deux boucliers contre le mur, casque à visière, matraque et porte-voix."""
    with o.place(4.0, 0, 3.0, rx=-10, ry=4): bouclier(o)
    with o.place(11.6, 0, 3.4, rx=-13, ry=-7, rz=-2): bouclier(o)
    n = lambda T: (plastique(T, "#22314a", 6751, 0.4, 0.4), T.crasse(0.15, 6752))
    with o.place(11.0, 0, 9.8, ry=-20):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.0, 4.9), (2.2, 3.8), (2.5, 2.0), (2.1, 0)], 8, n, haut=n, D=4.2)
        def vis(T): T.fond("#6d8088"); T.c = mel(T.c, hexa("#a9bcc2"), 0.7 * lisse(0.0, 1.0, 1 - T.t / T.h_)); T.mettre(np.abs(((T.P[..., 0] + T.P[..., 1] * 0.8) / 2.6) % 1 - 0.5) - 0.07, "#dfe8ea", 0.8); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.26, "#16191d", 1, haut=0.15); T.b += 0.4
        for a0, a1 in ((-58, -20), (-20, 20), (20, 58)): p, q = [(math.sin(math.radians(a)), math.cos(math.radians(a))) for a in (a0, a1)]; f = np.array([(p[0] * 2.55, 3.9, p[1] * 2.55), (q[0] * 2.55, 3.9, q[1] * 2.55), (q[0] * 2.95, 1.1, q[1] * 2.95), (p[0] * 2.95, 1.1, p[1] * 2.95)]); o.plan(f, vis, "visiere", 5, double=True).exact = f
    ca = avec(caoutchouc, "#1c1e20", 6753)
    with o.place(5.4, 0.42, 11.4, ry=-8): tube(o, (-4.0, 0, 0), (3.6, 0, 0), 0.40, ca, 6, 3.6, "ab"); tube(o, (-1.8, 0, 0), (-1.8, 0, 1.6), 0.38, ca, 5, 3.6, "b")
    bl = lambda T: (plastique(T, "#cfcdc2", 6755, 0.35, 0.4), T.crasse(0.18, 6756)); ro = avec(plastique, "#9f2a20", 6757, 0.35, 0.4)
    with o.place(3.0, 0, 7.4, ry=-34, sol=0):                                                        # porte-voix couché
        o.cylindre((-1.0, 1.6, 0), (1, 0, 0), [(1.6, 4.0), (0.7, 1.2), (0.7, 0)], 8, bl, haut=lambda T: (ro(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.2), "#23262a", 1, haut=-0.2), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.5), "#cfcdc2", 1)), D=4.2, plein=False); o.boite((-2.0, 0.9, -0.65), (-1.0, 2.3, 0.65), ro, "agdhb", D=4); o.boite((-0.3, 0.0, -0.3), (0.4, 1.1, 0.3), avec(uni("#23262a")), "agdb", D=4)


# ------------------------------------------------------------------------------------------------ valise d'arme
@ouvrable("t3_valise_arme", (1, 2, 1), matiere="metal")
def t3_valise_arme(o):
    """Longue valise d'arme rigide debout contre le mur, sauterelles, cadenas et étiquette de transport, boîte de cartouches."""
    n = lambda T: (noir_p(T, 6761, "#2b3230"), [T.mettre(np.abs(T.s - T.w * q) - 0.30, None, haut=0.35, rond=0.15) for q in ((0.24, 0.76) if T.w > 4 else ())])
    def av(T):
        n(T); d = T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.6); T.mettre(np.abs(d) - 0.10, "#131716", 0.8, haut=-0.12); [T.mettre(np.abs(T.t - T.h_ * q) - 0.35, None, haut=0.3, rond=0.15) for q in (0.12, 0.5, 0.88)]; T.mettre(T.rect(T.w * 0.32, T.h_ * 0.20, T.w * 0.68, T.h_ * 0.34, 0.05), "#ddd6c0", 1); T.mettre(T.rect(T.w * 0.32, T.h_ * 0.20, T.w * 0.68, T.h_ * 0.235), "#8f2c26", 1); lignes(T, T.w * 0.35, T.h_ * 0.25, T.w * 0.65, T.h_ * 0.33, 0.55, "#3a3d42", 0.85, 5, 0.17, 0); T.mettre(T.poly([(T.w * 0.5, T.h_ * 0.61), (T.w * 0.5 + 1.0, T.h_ * 0.70), (T.w * 0.5 - 1.0, T.h_ * 0.70)]), "#c9a22c", 0.95); T.mettre(T.rect(T.w * 0.5 - 0.12, T.h_ * 0.637, T.w * 0.5 + 0.12, T.h_ * 0.672), "#1d1f21", 1); T.mettre(T.disque(T.w * 0.5, T.h_ * 0.687, 0.14), "#1d1f21", 1)
    def tr(T): n(T); T.mettre(np.abs(T.s - T.w / 2) - 0.10, "#0e1110", 1, haut=-0.15); [T.mettre(T.rect(T.w / 2 - 0.65, y - 0.6, T.w / 2 + 0.65, y + 0.6, 0.1), "#8d9294", 1, haut=0.3, rond=0.12) for y in (T.h_ * 0.16, T.h_ * 0.40, T.h_ * 0.84)]
    with o.place(8.3, 0, 3.7, rx=-6, ry=-3):
        f = (tr, {"D": 4.4}); mo = lambda T: (T.fond("#2a2d2f"), T.grain(0.10, 3, 6766, 2), T.mettre(T.rect(T.w / 2 - 0.9, 1.6, T.w / 2 + 0.9, T.h_ - 1.8, 0.5), "#131516", 1, haut=-0.5), T.ombre_bord(0.3, 0.8)); nn = (n, {"D": 4.4})
        with o.si_ferme(): o.boite((-3.4, 0.4, -1.5), (3.4, 18.8, 1.5), None, "", a=(av, {"D": 5}), g=f, d=f, r=(n, {"D": 1.2}), h=(n, {"D": 4}))
        with o.si_ouvert():
            o.boite((-3.4, 0.4, -1.5), (3.4, 18.8, 0), None, "", a=(mo, {"D": 3.4}), g=nn, d=nn, r=(n, {"D": 1.2}), h=(n, {"D": 4}), cle="corps_o")
            with o.pivote((-3.4, 0, 0), ry=-84): o.boite((-3.4, 0.4, 0), (3.4, 18.8, 1.5), None, "", a=(av, {"D": 5}), d=nn, h=(n, {"D": 4}), r=(mo, {"D": 3.4}), cle="couv_o")
        [o.boite((x - 0.6, 0, -1.3), (x + 0.6, 1.2, -0.2), avec(caoutchouc, "#1b1d1f"), "agd", D=4, cle="rouev") for x in (-2.4, 2.4)]
        o.boite((3.4, 9.6, -0.45), (4.3, 13.0, 0.45), avec(plastique, "#17191b", 6763, 0.3), "agdhb", D=4)
        def cad(T): vide(T); decoupe(T, avec(acier, "#a48c4e", 6764, "s", 0.5), T.rect(0.2, 1.1, T.w - 0.2, T.h_ - 0.1, 0.2)); decoupe(T, avec(acier, "#b9bcbe", 6765, "s", 0.5), np.where(T.t < 1.2, np.abs(T.disque(T.w / 2, 1.0, 0.6)) - 0.15, 9)); T.mettre(T.disque(T.w / 2, 1.7, 0.18), "#17191b", 1)
        with o.si_ferme(), o.place(3.95, 9.2, 0.6): ajouree(o.plan([(-0.85, 0, 0), (0.85, 0, 0), (0.85, -2.4, 0), (-0.85, -2.4, 0)], cad, D=6, double=True, ao=0.2))
