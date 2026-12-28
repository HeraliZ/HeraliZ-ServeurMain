"""Conteneurs de butin refaits, T4 : paquetages, radio, munitions, cantines (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_9" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_9", _Path(__file__).resolve().parent / "conteneurs_9.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_9"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_9"]).items() if not k.startswith("_")})
VERT_B, JAUNE_M, BLANC_M = ("#6a7150", "#4e5539"), "#c9a53c", "#cfc9ab"
LAITON_C, CUIVRE_C = "#b18b40", "#8c5c3c"


def poch(T, txt, cx, cy, h, coul, dispo=99.0, force=0.9):
    """Mot au pochoir, resserré s'il le faut pour tenir dans la place libre."""
    T.texte(txt, cx, cy, h, coul, force=force, etire=max(0.62, min(1.0, dispo / max(0.1, T.larg_texte(txt, h)))))


def bois_m(txt="", txt2="", band=None, sangs=(), g=0, encre=JAUNE_M, ht=None, larg=2.2, coul=VERT_B, y=0.42):
    """Peintres d'une caisse de bois militaire : (côté, avant, dessus). band : (couleur, place, demi-hauteur) ; sangs : feuillards (0 à 1)."""
    def b(T): bois(T, *coul, g=7201 + g, sens="s", planches=larg, contraste=0.45, use=0.8); T.crasse(0.22, 7202 + g, 0.4, 0.6, (0.22, 0.18, 0.11)); T.c = mel(T.c, hexa("#8a7550"), 0.55 * lisse(0.64, 0.72, bruit3(P3(T.s * 0.5, T.t * 1.6, g + 1.0), 1, 7203 + g, 4)))
    def fer(T, x, w=0.45): T.mettre(np.abs(T.s - x) - w, "#454b43", 1, haut=0.16, rond=0.08); [T.mettre(T.disque(x, q, 0.15), "#7b807a", 1, haut=0.25) for q in np.arange(0.7, T.h_, 1.8)]
    def cote(T): b(T); T.ombre_bord(0.12, 0.4); [fer(T, x) for x in (0.45, T.w - 0.45)]; w = T.w / 2; T.mettre(np.maximum(np.abs(T.t - T.h_ * 0.34) - 0.45, np.abs(T.s - w) - 1.9), "#4b5238", 1, haut=0.3, rond=0.1); T.mettre(np.abs(ligne_souple(T, [(w - 1.3, T.h_ * 0.34), (w - 0.8, T.h_ * 0.60), (w + 0.8, T.h_ * 0.60), (w + 1.3, T.h_ * 0.34)])) - 0.26, "#b09a68", 1, haut=0.4, rond=0.2)
    def devant(T):
        b(T); T.ombre_bord(0.12, 0.4)
        if band: T.mettre(np.abs(T.t - T.h_ * band[1]) - band[2], band[0], 0.95)
        [fer(T, x) for x in (0.45, T.w - 0.45)]; [T.mettre(np.abs(T.s - T.w * q) - 0.32, "#50574c", 1, haut=0.2, rond=0.08) for q in sangs]
        q = [q for q in sangs if q < 0.5]; l = (T.w * (1 - 2 * max(q)) - 1.0) if q else T.w - 2.6
        if txt: poch(T, txt, T.w / 2, T.h_ * y, ht or min(1.7, T.h_ * 0.30), encre, l)
        if txt2: poch(T, txt2, T.w / 2, T.h_ * 0.76, 1.15, encre, l)
    def dessus(T): b(T); [T.mettre(np.abs(T.s - T.w * q) - 0.32, "#50574c", 1, haut=0.2, rond=0.08) for q in sangs]; [T.mettre(np.abs(T.s - x) - 0.7, "#5a6144", 1, haut=0.25, rond=0.08) for x in (1.2, T.w - 1.2)]; poussiere(T, 0.22, 7205 + g)
    return cote, devant, dessus


def caisse_fermee(o, w, h, p, P_, D=4.0, DA=5.0, nom=None, cotes="gd", ouvre=False, angle=-66, coul=VERT_B):
    """Caisse close, centre au sol ; P_ : (côté, avant, dessus) ; cotes : ceux qu'on voit. ouvre : conteneur fouillé (voir « ouvrable »), son couvercle se lève et la caisse est vide."""
    c = (P_[0], {"D": D}); B_ = o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", cle=nom, a=(P_[1], {"D": DA}), g=c if "g" in cotes else None, d=c if "d" in cotes else None, h=(P_[2], {"D": D}), r=(P_[0], {"D": 1.4}))
    if ouvre: couvercle_leve(o, B_["h"], -w / 2, w / 2, -p / 2, p / 2, h, lambda T: bois(T, "#7d6a48", "#5a4a30", g=7211, contraste=0.5, use=0.2), angle, min(3.2, h - 0.6), fond_fouille("#2a2217", 7213, 3, "#8a7550"), bord=False)
    with o.si_ouvert() if ouvre else contextlib.nullcontext(): bord_ouvert(o, -w / 2, w / 2, -p / 2, p / 2, h, lambda T: bois(T, *coul, g=7212, contraste=0.4, use=0.9), 0.5, D) if ouvre else None


def caisse_ouverte(o, w, h, p, P_, dedans, creux=1.2, bord=0.5, D=4.0, DA=5.0, coul=VERT_B, vide=True):
    """Caisse sans couvercle, centre au sol ; dedans : peintre du contenu vu de dessus. Conteneur fouillé (voir « ouvrable ») : la même, vidée, parois plus profondes (vide=False : elle reste pleine)."""
    x, z = w / 2, p / 2; c = (P_[0], {"D": D}); B_ = o.boite((-x, 0, -z), (x, h, z), None, "", a=(P_[1], {"D": DA}), g=c, d=c, r=(P_[0], {"D": 1.4})); i, k = x - bord, z - bord; n = lambda T: bois(T, "#7d6a48", "#5a4a30", g=7211, contraste=0.5, use=0.2)
    cr = o.ouv(creux, max(creux, min(h - 0.6, creux + 2.6))) if vide else creux; pl = [(-i, h - cr, -k), (i, h - cr, -k), (i, h - cr, k), (-i, h - cr, k)]; dedans_boite(o, -i, h - cr, -k, i, h, k, assombri(n, 0.75), 2.2)
    with o.si_ferme() if vide else contextlib.nullcontext(): o.plan(pl, dedans, D=DA, ao=0.45)
    if vide:
        with o.si_ouvert(): o.plan(pl, fond_fouille("#2a2217", 7214, 3, "#8a7550"), D=3.2, ao=0.5)
    bord_ouvert(o, -x, x, -z, z, h, lambda T: bois(T, *coul, g=7212, contraste=0.4, use=0.9), bord, D); return B_


def cartouches_haut(T, x0, y0, x1, y1, pas=0.62):
    """Culots de cartouches serrés, vus de dessus, dans un rectangle."""
    T.mettre(T.rect(x0, y0, x1, y1), "#17150f", 1); u, v = (T.s - x0) / pas, (T.t - y0) / pas; k = T.rect(x0, y0, x1, y1); d = np.hypot(u % 1 - 0.5, v % 1 - 0.5) * pas; m = (np.floor(u) < int((x1 - x0) / pas)) & (np.floor(v) < int((y1 - y0) / pas)); T.mettre(np.where(m, np.maximum(d - pas * 0.40, k), 9), LAITON_C, 1, haut=0.2, rond=0.15); T.mettre(np.where(m, np.maximum(d - pas * 0.14, k), 9), "#6d5222", 0.95)


def jumelles(o):
    """Jumelles noires posées à plat, objectifs vers nous."""
    j = avec(caoutchouc, "#26282a", 6537); vr = lambda T: (j(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.36), "#3f5f6d", 1), T.mettre(T.disque(T.w * 0.4, T.h_ * 0.4, T.w * 0.12), "#a9c3cb", 0.9))
    with o.piece("jumelles"): [o.cylindre((s * 1.0, 0.9, -1.4), (0, 0, 1), [(0.9, 2.9), (0.9, 2.0), (0.6, 0)], 6, j, haut=vr, bas=j, D=4.6, plein=False, avant=(0, -1, 0), cle="tubej") for s in (-1, 1)]; o.boite((-0.5, 0.7, -0.8), (0.5, 1.4, 0.6), j, "agdh", D=4)


def bande_roulee(o):
    """Bande de gaze roulée, couchée le long de x."""
    g = lambda T: (papier(T, "#dedace", 7226, 0.1), T.trame(0.06), T.mettre(np.abs(T.s - T.w * 0.5) - 0.06, "#a9a598", 0.5) if T.w < 1 else None)
    def b(T): g(T); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.mettre(np.abs(((q / 0.30 + a / (2 * math.pi)) % 1) - 0.5) - 0.2, "#a9a598", 0.7); T.mettre(q - 0.22, "#4a463c", 1)
    with o.piece("gaze"): o.cylindre((-0.9, 1.0, 0), (1, 0, 0), [(1.0, 1.8), (1.0, 0)], 8, g, haut=b, bas=b, D=5, avant=(0, 0, 1))


def toile_m(coul="#59603f", g=0): return lambda T: (tissu(T, coul, 7221 + g, 0.04, 0.10, 0.3), T.ombre_bord(0.12, 0.35), T.crasse(0.16, 7222 + g, 0.5, 0.6))


def sangles_v(T, xs, l=0.36, coul="#3c4230"): [T.mettre(np.abs(T.s - x) - l, coul, 1, haut=0.14, rond=0.1) for x in xs]


# ------------------------------------------------------------------------------------------------ sac à dos
@meuble("t4_sac_a_dos", (1, 1, 1), matiere="tissu")
def t4_sac_a_dos(o):
    """Sac à dos de campagne : trois poches, gourde, pelle pliante et tapis roulé, matricule au pochoir."""
    t = toile_m("#575e3d", 1)
    def corps(T): t(T); sangles_v(T, (T.w * 0.24, T.w * 0.76)) if T.w > 4 else None
    def rabat(T): t(T); T.couture([(0.3, 0), (0.3, T.h_ - 0.3), (T.w - 0.3, T.h_ - 0.3), (T.w - 0.3, 0)], "#8a8f68"); poch(T, "0712", T.w / 2, T.h_ * 0.40, 1.25, BLANC_M, 2.7, 0.95); [(T.mettre(np.maximum(np.abs(T.s - T.w * q) - 0.36, T.h_ * 0.10 - T.t), "#3c4230", 1, haut=0.15), boucle_(T, T.w * q, T.h_ - 0.55, 0.5, 0.36, "#8d9294")) for q in (0.24, 0.76)]
    def poches(T):
        t(T); e = T.w / 3
        for i in range(3): x = e * i; T.mettre(np.abs(T.rect(x + 0.12, 0.12, x + e - 0.12, T.h_ - 0.1, 0.25)) - 0.08, "#343a26", 0.9, haut=-0.15); T.mettre(T.rect(x + 0.2, 0.2, x + e - 0.2, T.h_ * 0.42, 0.2), "#646b48", 1, haut=0.2, rond=0.15); T.mettre(T.rect(x + e / 2 - 0.3, T.h_ * 0.34, x + e / 2 + 0.3, T.h_ * 0.60, 0.1), "#3c4230", 1, haut=0.3); T.mettre(T.disque(x + e / 2, T.h_ * 0.50, 0.17), "#a5a98d", 1)
    with o.place(7.6, 0.4, 3.0, ry=3, rx=-5):
        o.coussin((-3.4, 0, -1.7), (3.4, 9.4, 1.7), corps, 0.6, "agdr", D=4); o.plan([(-3.5, 9.55, 0.7), (3.5, 9.55, 0.7), (3.5, 8.9, 1.8), (-3.5, 8.9, 1.8)], t, D=4); o.plan([(-3.5, 8.9, 1.8), (3.5, 8.9, 1.8), (3.45, 5.2, 1.95), (-3.45, 5.2, 1.95)], rabat, D=5); o.coussin((-3.2, 0.2, 1.7), (3.2, 4.4, 3.2), t, 0.35, "agd", D=5, a=poches)
        o.coussin((-5.0, 0.6, -1.1), (-3.4, 6.0, 1.2), t, 0.4, "agd", D=4.2, a=lambda T: (t(T), T.mettre(np.abs(T.t - T.h_ * 0.3) - 0.2, "#3c4230", 1, haut=0.15)))
        gm = fil_bois("#8a6238", "#5a3d20", 7231, 0.6); o.barre((-4.2, 5.8, 0), (-4.5, 11.0, -0.2), 0.6, 0.6, gm, "ahrd", D=4); o.cylindre((4.3, 1.2, 0.2), (0, 1, 0), [(0.55, 4.3), (1.25, 3.6), (1.25, 0)], 7, toile_m("#6b6a48", 2), haut=lambda T: (caoutchouc(T, "#23261f")), D=4.2, plein=False)
        o.cylindre((-3.6, 10.1, -0.1), (1, 0, 0), [(1.05, 7.2), (1.05, 0)], 7, lambda T: (tissu(T, "#7a7454", 7233, 0.03, 0.12, 0.2), [T.mettre(np.abs(T.t - T.h_ * q) - 0.3, "#3c4230", 1, haut=0.15) for q in (0.24, 0.76)]), haut=lambda T: (tissu(T, "#7a7454", 7233, 0.03, 0.12, 0.2), T.mettre(np.abs((T.disque(T.w / 2, T.h_ / 2, 0) * 2.6) % 1 - 0.5) - 0.14, "#3f3a26", 0.7)), bas=t, D=4, plein=False)


# ------------------------------------------------------------------------------------------------ caisse du génie
@ouvrable("t4_caisse_genie", (1, 1, 1), matiere="bois")
def t4_caisse_genie(o):
    """Caisse du génie : piquets, masse, rouleaux de ruban, panneaux de mines, jalons rouges et blancs au sol."""
    P_ = bois_m("GÉNIE", "", g=1); fe = avec(fonte, "#4a4f52", 7241, 0.5)
    def ded(T):
        T.fond("#17150f"); [T.mettre(T.trait(0.8, 1.0 + 1.0 * i, T.w - 1.0, 1.3 + 0.9 * i, 0.5), ("#5a5f57", "#6d5a3c")[i % 2], 1, haut=0.3, rond=0.2) for i in range(6)]
        for x, y in ((2.6, 2.2), (5.2, 4.6)): T.mettre(T.disque(x, y, 1.25), "#d6d0be", 1, haut=0.4, rond=0.2); a = np.arctan2(T.t - y, T.s - x); T.mettre(np.maximum(T.disque(x, y, 1.25), np.abs(((a / (2 * math.pi)) * 6) % 1 - 0.5) - 0.25), "#9f2a20", 1); T.mettre(T.disque(x, y, 0.55), "#2b2620", 1)
        T.mettre(T.poly([(9.6, 1.0), (12.6, 1.4), (10.8, 3.6)]), "#c9a22c", 1, haut=0.35); T.mettre(np.abs(T.poly([(9.6, 1.0), (12.6, 1.4), (10.8, 3.6)]) + 0.2) - 0.1, "#9f2a20", 1); T.ombre_bord(0.35, 0.8)
    with o.place(8.0, 0, 7.4, ry=0): caisse_ouverte(o, 15.0, 5.6, 8.0, P_, ded, 1.3)
    with o.si_ferme():
        for i, (x, z, a, b) in enumerate(((3.6, 5.4, -0.4, -0.6), (5.0, 6.2, 0.2, -0.8), (6.2, 5.0, 0.8, -0.4))): tube(o, (x, 4.3, z), (x + a, 11.4 - 0.5 * i, z + b), 0.36, fe, 4, 3.4, "b", cle="piquet")
    with o.si_ferme(), o.place(11.0, 4.3, 7.0, rz=-7, rx=-5): o.barre((0, 0, 0), (0, 6.2, 0), 0.6, 0.6, fil_bois("#a5834f", "#75572f", 7243, 0.7, 0.4), "ahrd", D=3.6); o.boite((-2.0, 5.8, -0.75), (2.0, 7.2, 0.75), fe, "agdhbr", D=4)
    def pan(T):
        T.fond("#a5281e"); d = T.poly([(T.w / 2, 0), (T.w, T.h_), (0, T.h_)]); T.mettre(d + 0.44, "#dcd6c4", 1); x, y = T.w / 2, T.h_ * 0.62
        T.mettre(np.minimum(T.disque(x, y, 0.86), T.rect(x - 0.46, y + 0.3, x + 0.46, y + 1.25, 0.1)), "#17181a", 1); [T.mettre(T.disque(x + s * 0.36, y + 0.02, 0.25), "#dcd6c4", 1) for s in (-1, 1)]; [T.mettre(T.rect(x + q - 0.05, y + 0.86, x + q + 0.05, y + 1.3), "#dcd6c4", 0.9) for q in (-0.18, 0.18)]; T.a = T.m(d, 0.1)
    with o.place(12.4, 0, 12.6, rx=-19, ry=-8): ajouree(o.plan([(-2.6, 4.8, 0), (2.6, 4.8, 0), (2.6, 0, 0), (-2.6, 0, 0)], pan, D=6, double=True, ao=0.1))
    jal = lambda T: (T.fond("#d6d0be"), T.mettre(np.abs(((T.s if T.w > T.h_ else T.t) / 2.2) % 1 - 0.5) - 0.25, "#9f2a20", 1), T.crasse(0.25, 7245))
    for x, z, a in ((4.0, 12.4, 6), (4.8, 13.4, -9)):
        with o.place(x, 0.35, z, ry=a): o.barre((-3.6, 0, 0), (3.6, 0, 0), 0.6, 0.6, jal, "agdh", D=3.6, cle="jalon")


# ------------------------------------------------------------------------------------------------ paquetage
@meuble("t4_paquetage", (1, 1, 1), matiere="tissu")
def t4_paquetage(o):
    """Grand sac de paquetage debout, sanglé, tapis roulé dessus et casque au pied."""
    t = toile_m("#565d3c", 3); N = 8
    def corps(T): t(T); [T.mettre(np.abs(T.t - T.h_ * q) - 0.36, "#343a26", 1, haut=0.2, rond=0.1) for q in ((0.22, 0.68) if T.h_ > 5 else ())]; T.h += 0.25 * np.sin(T.s * 2.1 + 3 * bruit3(T.P, 0.4, 7251, 2))
    A_ = [ovale(6.8, y, 3.5, a, b, N, 0.5, 0.35) for y, a, b in ((12.2, 1.7, 1.4), (10.8, 2.9, 2.5), (4.0, 3.3, 2.9), (0.05, 2.8, 2.4))]; o.gaine(A_, corps, D=4, sauf=(5,)); o.bouchon(A_[0][::-1], t, D=4)
    def pl(T): vide(T); decoupe(T, toile_m("#4a5134", 4), T.rect(0.15, 0.15, T.w - 0.15, T.h_ - 0.15, 0.3)); T.mettre(T.rect(0.4, 0.5, T.w - 0.4, 2.5), "#cfc9ab", 0.95); poch(T, "4712", T.w / 2, 1.5, 1.2, "#2b2d22", T.w - 1.3, 1.0); glissiere(T, 0.5, T.w - 0.5, 3.4)
    ajouree(o.plan([(4.9, 9.4, 6.5), (8.7, 9.4, 6.5), (8.7, 4.4, 6.62), (4.9, 4.4, 6.62)], pl, D=5.2, ao=0.3))
    ro = lambda T: (tissu(T, "#7a7454", 7253, 0.03, 0.12, 0.2), [T.mettre(np.abs(T.t - T.h_ * q) - 0.34, "#343a26", 1, haut=0.15) for q in (0.24, 0.76)] if T.h_ > 3 else None); o.cylindre((2.6, 13.5, 3.4), (1, 0, 0), [(1.45, 8.6), (1.45, 0)], 8, ro, haut=lambda T: (ro(T), T.mettre(np.abs((T.disque(T.w / 2, T.h_ / 2, 0) * 2.2) % 1 - 0.5) - 0.14, "#3f3a26", 0.7)), bas=ro, D=4, plein=False)
    with o.place(12.2, 0, 6.2, ry=-20): casque_lourd(o)


def casque_lourd(o, coul=None):
    """Casque lourd : filet et élastique sur la toile, ou coque peinte de la couleur donnée."""
    def ca(T):
        if coul is None: tissu(T, "#5d6440", 7255, 0.04, 0.10, 0.25); T.mettre(np.minimum(np.abs(((T.s + T.t) / 0.62) % 1 - 0.5), np.abs(((T.s - T.t) / 0.62) % 1 - 0.5)) - 0.10, "#3f452c", 0.75, haut=0.12)
        else: peinture(T, coul, 7255, 0.45, 0.22)
        if 1.5 < T.h_ < 2.2 and T.w < 3: T.mettre(np.abs(T.t - T.h_ + 0.72) - 0.20, "#23261b" if coul is None else "#d6d3c6", 0.9); T.mettre(T.h_ - T.t - 0.24, "#23261b", 0.8)
    with o.piece("clourd" + (coul or "")): o.cylindre((0, 0, 0), (0, 1, 0), [(1.2, 2.8), (2.15, 1.9), (2.5, 0)], 8, ca, haut=ca, D=4.4)


# ------------------------------------------------------------------------------------------------ rations
@meuble("t4_rations", (1, 1, 1), matiere="carton")
def t4_rations(o):
    """Cartons de rations cerclés, celui du dessus ouvert sur les sachets."""
    c = avec(carton, "#9a8258", 7261, 0.18, apres=lambda T: T.ombre_bord(0.14, 0.35))
    def av(T): c(T); T.mettre(T.rect(0.5, 0.6, T.w - 0.5, T.h_ - 0.6, 0.05), "#8d774f", 0.5); poch(T, "RATIONS", T.w / 2, T.h_ * 0.36, 1.25, "#2b2d22", T.w * 0.84 - 0.9, 0.95); lignes(T, 1.2, T.h_ * 0.55, T.w - 1.2, T.h_ * 0.80, 0.5, "#2b2d22", 0.8, 5, 0.17, 0); [T.mettre(np.abs(T.s - T.w * q) - 0.28, "#2f3326", 1, haut=0.12) for q in (0.08, 0.92)]
    def de(T): c(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.55, "#7d6a45", 0.7); T.mettre(np.abs(T.t - T.h_ / 2) - 0.05, "#3f321f", 0.6); [T.mettre(np.abs(T.s - T.w * q) - 0.28, "#2f3326", 1, haut=0.12) for q in (0.08, 0.92)]; poussiere(T, 0.18, 7262)
    f = (c, {"D": 3.4})
    for x, a in ((4.6, 2), (12.1, -3)):
        with o.place(x, 0, 3.6, ry=a), o.piece("ration"): o.boite((-3.6, 0, -3.1), (3.6, 5.6, 3.1), None, "", a=(av, {"D": 5}), g=f, d=f, r=(c, {"D": 1.4}), h=(de, {"D": 3.4}))
    def sachets(T):
        T.fond("#2b2418"); r = np.random.default_rng(7)
        for k in range(9): x, y, a = 0.9 + (k % 3) * (T.w - 1.8) / 2, 0.8 + (k // 3) * (T.h_ - 1.6) / 2, r.uniform(-0.25, 0.25); u, v = (T.s - x) * math.cos(a) + (T.t - y) * math.sin(a), -(T.s - x) * math.sin(a) + (T.t - y) * math.cos(a); d = np.maximum(np.abs(u) - 1.05, np.abs(v) - 0.8); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, ("#7a6a48", "#6b6f4c", "#8a7a55")[k % 3], 1, haut=0.35, rond=0.25); T.mettre(np.maximum(d + 0.2, np.abs(v) - 0.12), "#d6cfb0", 0.8)
        T.ombre_bord(0.35, 0.7)
    with o.place(8.0, 5.6, 3.5, ry=-6):
        w, h, p = 6.8, 3.6, 5.4; o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(av, {"D": 5}), g=f, d=f, r=(c, {"D": 1.4})); dedans_boite(o, -w / 2 + 0.1, h - 0.9, -p / 2 + 0.1, w / 2 - 0.1, h, p / 2 - 0.1, assombri(c, 0.7), 2); o.plan([(-w / 2 + 0.1, h - 0.9, -p / 2 + 0.1), (w / 2 - 0.1, h - 0.9, -p / 2 + 0.1), (w / 2 - 0.1, h - 0.9, p / 2 - 0.1), (-w / 2 + 0.1, h - 0.9, p / 2 - 0.1)], sachets, D=5, ao=0.4)
        for (l, dx, dz, ry, a) in ((w, 0, p / 2, 0, 128), (p, w / 2, 0, 90, 52), (w, 0, -p / 2, 180, 10), (p, -w / 2, 0, 270, 60)):
            with o.place(dx, h, dz, ry=ry):
                with o.place(0, 0, 0, rx=a): o.plan([(-l / 2, 2.2, 0), (l / 2, 2.2, 0), (l / 2, 0, 0), (-l / 2, 0, 0)], c, ("rabat", l == w), 3.4, double=True)
    def sa(T): tissu(T, "#6b6f4c", 7265, 0.02, 0.08, 0); T.h += 0.3 * bruit3(T.P, 0.8, 7266, 3); T.mettre(np.minimum(T.s, T.w - T.s) - 0.3, "#4a4f35", 0.8); T.mettre(T.rect(0.6, 0.5, T.w - 0.6, 1.6), "#d6cfb0", 0.9); lignes(T, 0.8, 0.7, T.w - 0.8, 1.5, 0.36, "#2b2d22", 0.85, 3, 0.13, 0)
    for x, z, a in ((6.6, 8.4, 14), (13.0, 8.2, -30)):
        with o.place(x, 0, z, ry=a), o.piece("mre"): o.boite((-1.7, 0, -1.2), (1.7, 0.7, 1.2), avec(tissu, "#6b6f4c", 7265, 0.02, 0.08, 0), "agd", D=4.4, h=(sa, {"D": 5.4}))


# ------------------------------------------------------------------------------------------------ caisse radio
@ouvrable("t4_caisse_radio", (1, 1, 1), matiere="metal")
def t4_caisse_radio(o):
    """Caisse de transmissions, poste de campagne posé dessus, combiné et antenne déployée."""
    with o.place(8.2, 0, 4.0, ry=2): caisse_fermee(o, 11.0, 5.8, 6.4, bois_m("RADIO", "", ("#3a4a5e", 0.80, 0.5), (0.13, 0.87), g=2), ouvre=True)
    with o.si_ferme(), o.place(7.0, 5.8, 3.6, ry=-5): MI.radio(o)
    with o.si_ferme(), o.place(12.2, 5.8, 5.4, ry=-62): MI.combine(o)


# ------------------------------------------------------------------------------------------------ sac marin
@meuble("t4_sac_marin", (1, 1, 1), matiere="tissu")
def t4_sac_marin(o):
    """Sac marin couché, col serré par une chaîne et un cadenas, pièces recousues, matricule."""
    t = toile_m("#5d6443", 5); N = 8; cy, cz = 2.3, 3.6
    def anneau_x(x, r, k=0.92): return [(x, cy * (r / 2.4) + r * k * math.sin(a) + 0.02, cz - r * math.cos(a)) for a in (math.pi / 2 - 2 * math.pi * (i + 0.5) / N for i in range(N))]
    def corps(T):
        t(T); T.h += 0.3 * np.sin(T.t * 1.7 + 4 * bruit3(T.P, 0.35, 7271, 2)); T.c *= (0.9 + 0.2 * bruit3(T.P, 0.5, 7272, 3))[..., None]; T.mettre(np.abs(((T.P[..., 0] - 1.2) / 5.0) % 1 - 0.5) * 5.0 - 0.10, "#40462c", 0.6)
    A_ = [anneau_x(x, r) for x, r in ((0.8, 1.7), (1.5, 2.3), (7.4, 2.5), (11.8, 2.2), (13.2, 1.1), (14.4, 1.45))]
    for i, (a, b) in enumerate(zip(A_[:-1], A_[1:])):
        for k in range(N):
            j = (k + 1) % N; q = np.array([a[k], b[k], b[j], a[j]]); n = np.cross(q[1] - q[0], q[3] - q[0]); c = q.mean(0) - np.array([q[:, 0].mean(), cy, cz]); q = q if n @ c < 0 else q[[1, 0, 3, 2]]; f = o.plan(q, corps, ("marin", i, k), 4); f.exact = q
    o.bouchon(A_[0], t, D=4); o.bouchon(A_[-1][::-1], lambda T: (t(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.8), "#17190f", 1)), D=4)
    def mat(T): vide(T); decoupe(T, toile_m("#6b7250", 6), T.rect(0.1, 0.1, T.w - 0.1, T.h_ - 0.1, 0.2)); poch(T, "0712", T.w / 2, T.h_ / 2, 1.5, "#d6d0b2", 6, 1.0); T.couture([(0.25, 0.25), (T.w - 0.25, 0.25), (T.w - 0.25, T.h_ - 0.25), (0.25, T.h_ - 0.25)], "#a5a986", ferme=True)
    ajouree(o.plan([(3.6, 3.6, 5.96), (9.2, 3.6, 5.96), (9.2, 1.2, 6.14), (3.6, 1.2, 6.14)], mat, D=5.4, ao=0.2))
    with o.place(13.2, 1.0, 4.9, rx=-10):
        def cad(T): vide(T); decoupe(T, avec(acier, "#a48c4e", 7275, "s", 0.5), T.rect(0.2, 1.0, T.w - 0.2, T.h_ - 0.1, 0.2)); decoupe(T, avec(acier, "#b9bcbe", 7276, "s", 0.5), np.where(T.t < 1.1, np.abs(T.disque(T.w / 2, 0.95, 0.55)) - 0.15, 9))
        ajouree(o.plan([(-0.75, 1.4, 0), (0.75, 1.4, 0), (0.75, -0.8, 0), (-0.75, -0.8, 0)], cad, D=6, double=True, ao=0.2))
    def ban(T): vide(T); decoupe(T, avec(tissu, "#3c4230", 7277, 0.03, 0.05, 0.2), ligne_souple(T, [(0.5, 0.4), (2.6, 1.7), (6.0, 1.4), (9.4, 1.9), (11.0, 0.5)]) - 0.36)
    ajouree(o.plan([(2.2, 0.12, 5.6), (13.6, 0.12, 5.6), (13.6, 0.12, 8.0), (2.2, 0.12, 8.0)], ban, D=4.6, ao=0.2))


# ------------------------------------------------------------------------------------------------ poste radio sur table
@meuble("t4_poste_radio", (1, 1, 1), matiere="metal")
def t4_poste_radio(o):
    """Table pliante, poste à trois cadrans, carnet de codes, quart, combiné pendu à son cordon, batterie au sol."""
    v = avec(peinture, "#59603f", 7281, 0.45, 0.2); al = avec(peinture, "#4a5036", 7282, 0.4, 0.15); H = 11.6
    o.boite((1.2, H, 0.8), (14.2, H + 0.7, 8.8), v, "agdr", D=4, h=(lambda T: (v(T), poussiere(T, 0.2, 7283), T.mettre(np.abs(T.t - T.h_ / 2) - 0.07, "#2b2f1d", 0.8)), {"D": 4}), b=(assombri(v, 0.5), {"D": 1.2}))
    for x in (2.2, 13.2): o.barre((x, 0, 1.2), (x, H, 8.2), 0.45, 0.55, al, "ahr", D=3, cle="pied1"); o.barre((x, 0, 8.2), (x, H, 1.2), 0.45, 0.55, al, "ahr", D=3, cle="pied2")
    o.barre((2.2, 5.8, 4.7), (13.2, 5.8, 4.7), 0.4, 0.4, al, "ahr", D=3)
    m = lambda T: (MI.tole_mil(T, 7285, 0.7), T.ombre_bord(0.1, 0.3))
    def face(T):
        m(T); T.mettre(T.rect(0.5, 0.5, T.w - 0.5, 1.7, 0.1), "#14160f", 1, haut=-0.1); T.mettre(T.rect(0.7, 0.65, T.w * 0.62, 1.55), "#c9b77a", 1); [T.mettre(T.trait(0.9 + 0.4 * i, 0.7, 0.9 + 0.4 * i, 1.0 + 0.2 * (i % 2)) - 0.04, "#2b2718", 0.9) for i in range(9)]; T.mettre(np.abs(T.s - 2.6) - 0.07, "#a5281e", 1); T.mettre(T.disque(T.w - 1.2, 1.1, 0.35), "#b5432c", 1, brillant=0.6)
        for i in range(3): cadran(T, 1.2 + 1.95 * i, 2.75, 0.72, 0.4 + 0.5 * i, "#d6cfb0")
        [T.mettre(T.disque(0.9 + 0.95 * i, 3.95, 0.26), "#17190f", 1, haut=0.3, rond=0.12) for i in range(6)]
    with o.place(4.8, H + 0.7, 3.4, ry=6): o.boite((-3.1, 0, -1.8), (3.1, 4.4, 1.8), m, "gdhr", D=4, a=(face, {"D": 6.4})); o.boite((-1.8, 4.4, -0.3), (1.8, 4.9, 0.3), avec(uni("#1d1f17")), "agdh", D=4); tube(o, (2.6, 4.4, -1.4), (2.9, 5.4, -1.5), 0.14, avec(uni("#2b2e24")), 3, 2)
    def carnet(T): papier(T, "#d8d1b4", 7287, 0.25); T.mettre(np.abs(T.s - T.w / 2) - 0.06, "#8a8062", 0.8); [T.texte(t, T.w * (0.25 + 0.5 * (i % 2)), 0.7 + 0.62 * (i // 2), 0.42, "#2b2d30") for i, t in enumerate(("7F", "K2", "B9", "X4", "3D", "M8"))]
    with o.place(10.4, H + 0.7, 5.4, ry=-12): o.boite((-1.9, 0, -1.4), (1.9, 0.3, 1.4), avec(papier, "#b9b08c"), "agd", D=4, h=(carnet, {"D": 6.4}))
    with o.place(12.6, H + 0.7, 2.6, ry=30): o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 1.5), (0.7, 0)], 6, avec(acier, "#8d9396", 7288, "s", 0.45), haut=avec(uni("#24190f")), D=4.4, plein=False)
    no = avec(plastique, "#1b1d1c", 7289, 0.3); fil(o, [(7.4, H + 0.9, 4.0), (8.0, H + 0.8, 8.95), (8.2, 9.6, 9.2), (8.0, 8.4, 9.3)], 0.13, no, 3, 2.4)
    with o.place(8.0, 6.4, 9.3): o.boite((-0.4, -1.4, -0.4), (0.4, 1.6, 0.2), no, "agdr", D=4.4); o.boite((-0.55, 1.2, -0.5), (0.55, 2.2, 0.6), no, "agdhb", D=4.4); o.boite((-0.55, -2.0, -0.5), (0.55, -1.0, 0.6), no, "agdhb", D=4.4)
    with o.place(7.6, 0, 5.6, ry=12): o.boite((-1.9, 0, -1.2), (1.9, 2.4, 1.2), m, "agdhr", D=4, a=(lambda T: (m(T), T.mettre(T.rect(0.5, 0.6, T.w - 0.5, 1.8), "#c9a22c", 0.9), T.texte("12V", T.w / 2, 1.2, 0.85, "#17190f", force=0.95)), {"D": 6}))


# ------------------------------------------------------------------------------------------------ fûts de carburant
@meuble("t4_futs", (2, 2, 1), matiere="metal")
def t4_futs(o):
    """Fût de carburant debout avec sa pompe à main, un autre couché qui fuit."""
    N = 10; r, H = 3.9, 13.6
    def tole_(T, g=7301): peinture(T, "#566040", g, 0.75, 0.3); T.b += 0.08
    def flanc(T):
        tole_(T); y = T.t; [T.mettre(np.abs(y - T.h_ * q) - 0.30, None, haut=0.5, rond=0.25) for q in (0.33, 0.66)]; [T.mettre(np.abs(y - q) - 0.24, "#6b7352", 0.8, haut=0.35, rond=0.15) for q in (0.24, T.h_ - 0.24)]; T.mettre(np.abs(y - T.h_ * 0.5) - 0.62, "#8f7a2c", 0.75)
    def dessus(T): tole_(T); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.abs(q - r + 0.35) - 0.22, "#6b7352", 1, haut=0.35, rond=0.12); T.mettre(T.disque(T.w * 0.70, T.h_ * 0.62, 0.62), "#8d9294", 1, haut=0.3, rond=0.15); T.mettre(T.disque(T.w * 0.30, T.h_ * 0.36, 0.4), "#8d9294", 1, haut=0.3); poussiere(T, 0.2, 7302)
    def picto(T): flanc(T); x, y = T.w / 2, T.h_ * 0.17; d = np.abs(T.s - x) + np.abs(T.t - y) - 1.05; T.mettre(d, "#a5432c", 1); T.mettre(np.abs(d + 0.16) - 0.06, "#17190f", 0.9); T.mettre(np.minimum(T.disque(x, y + 0.18, 0.34), T.poly([(x - 0.3, y + 0.1), (x + 0.02, y - 0.6), (x + 0.32, y + 0.1)])), "#17190f", 1)
    cx, cz = 4.8, 5.0; o.cylindre((cx, 0, cz), (0, 1, 0), [(r, H), (r, 0)], N, flanc, haut=dessus, D=4, garder=lambda k: k not in (0, 5)); a = [2 * math.pi * (k - 0.5) / N for k in (0, 1)]; q = lambda t, y: (cx + r * math.sin(t), y, cz + r * math.cos(t)); o.plan([q(a[0], H), q(a[1], H), q(a[1], 0), q(a[0], 0)], picto, D=5)
    ro, no = avec(peinture, "#9a2c22", 7303, 0.35, 0.15), avec(caoutchouc, "#1d1f21", 7304)
    with o.place(6.6, H, 6.0): o.cylindre((0, 0, 0), (0, 1, 0), [(0.35, 2.4), (0.35, 0)], 5, avec(acier, "#8d9294", 7305, "t", 0.4), D=3.6); o.cylindre((0, 2.0, -0.7), (0, 0, 1), [(1.15, 1.4), (1.15, 0)], 8, ro, haut=lambda T: (ro(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.4), "#8d9294", 1, haut=0.3)), D=4.4, plein=False, avant=(0, -1, 0)); o.barre((0, 2.0, 0.8), (1.6, 3.6, 0.8), 0.35, 0.35, avec(uni("#8d9294")), "ahr", D=4); tuyau(o, [(1.0, 1.8, 0), (2.6, 1.2, 0.8), (3.0, -4.0, 1.4), (2.6, -10.0, 2.4), (1.4, -13.2, 4.2)], 0.36, no, 5, 3)
    with o.place(11.2, 0, 6.2, ry=5):
        o.cylindre((0, 3.9, 0), (1, 0, 0), [(r, 13.2), (r, 0)], N, flanc, haut=dessus, bas=lambda T: (tole_(T, 7306), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, r - 0.5)) - 0.2, "#6b7352", 1, haut=0.3)), D=4)
    ajouree(o.plan([(8.8, 0.08, 8.6), (19.6, 0.08, 8.6), (19.6, 0.08, 13.4), (8.8, 0.08, 13.4)], lambda T: flaque(T, "#23231f", 7308, 0.10, 0.62), D=3))


# ------------------------------------------------------------------------------------------------ cantine
@ouvrable("t4_cantine", (1, 1, 1), matiere="metal")
def t4_cantine(o):
    """Cantine de tôle verte entrebâillée, coins de laiton, une manche de treillis coincée ; quart et lettres dessus."""
    m = lambda T: (peinture(T, "#566040", 7321, 0.55, 0.25), T.ombre_bord(0.1, 0.35)); x0, x1, z0, z1, h = 1.0, 15.0, 0.8, 7.2, 4.4
    def coins(T): [T.mettre(np.maximum(np.maximum(np.abs(T.s - x) - 1.0, np.abs(T.t - y) - 1.0), np.abs(T.s - x) + np.abs(T.t - y) - 1.5), "#a48c4e", 1, haut=0.2, rond=0.1) for x in (0, T.w) for y in (0, T.h_)]
    def av(T): m(T); [T.mettre(np.abs(T.s - x) - 0.5, "#6b7352", 1, haut=0.15) for x in (3.4, T.w - 3.4)]; T.texte("4712", T.w * 0.57, T.h_ * 0.58, 1.5, BLANC_M, force=0.95); coins(T); [T.mettre(T.rect(x - 0.45, 0.0, x + 0.45, 1.2, 0.1), "#a48c4e", 1, haut=0.3, rond=0.1) for x in (3.4, T.w - 3.4)]
    def co(T): m(T); coins(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.2, 1.4, T.w / 2 + 1.2, 2.6, 0.4)) - 0.2, "#17190f", 1, haut=0.35, rond=0.12)
    f = (co, {"D": 4}); a_soi(o, o.boite((x0, 0, z0), (x1, h, z1), None, "", a=(av, {"D": 5}), g=f, d=f, r=(m, {"D": 1.4}))["a"])
    with o.si_ferme(): o.plan([(x0 + 0.2, h - 0.1, z0 + 0.2), (x1 - 0.2, h - 0.1, z0 + 0.2), (x1 - 0.2, h - 0.1, z1 - 0.2), (x0 + 0.2, h - 0.1, z1 - 0.2)], avec(uni("#15170f")), D=1.2)
    with o.si_ouvert(): caisse_vide(o, x0, x1, z0, z1, 0.5, h, m, 0.3, 2.4, fond_fouille("#1b1d14", 7331, 3, "#cfc7a6"))
    with o.place(0, h, z0 + o.ouv(0, 1.2), rx=o.ouv(-7, -62)):
        L = z1 - z0 + 0.1; o.boite((x0 - 0.1, 0, 0), (x1 + 0.1, 1.2, L), None, "", a=(lambda T: (m(T), T.mettre(T.h_ - T.t - 0.2, "#6b7352", 1, haut=0.2), [T.mettre(T.rect(x - 0.45, 0.5, x + 0.45, 1.3, 0.1), "#a48c4e", 1, haut=0.3) for x in (3.5, T.w - 3.5)]), {"D": 5}), g=(m, {"D": 4}), d=(m, {"D": 4}), h=(lambda T: (m(T), [T.mettre(np.abs(T.s - x) - 0.5, "#6b7352", 1, haut=0.15) for x in (3.5, T.w - 3.5)], coins(T), poussiere(T, 0.22, 7323)), {"D": 4}), b=(assombri(m, 0.4), {"D": 1.2}))
        with o.si_ferme(), o.place(11.0, 1.2, 3.4, ry=14): o.boite((-1.7, 0, -1.2), (1.7, 0.4, 1.2), avec(papier, "#cfc7a6"), "agd", D=4.4, h=(lambda T: (papier(T, "#cfc7a6", 7325, 0.25), lignes(T, 0.4, 0.4, T.w * 0.62, T.h_ - 0.4, 0.42, "#3a3d42", 0.8, 3, 0.13, 0), T.mettre(T.rect(T.w - 1.0, 0.3, T.w - 0.3, 1.1), "#8a3a2c", 0.9)), {"D": 5.4}))
        with o.si_ferme(), o.place(5.4, 1.2, 3.0): o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 1.4), (0.7, 0)], 6, avec(acier, "#8d9396", 7326, "s", 0.45), haut=avec(uni("#1a120b")), D=4.4, plein=False)
    ma = lambda T: (MI.camo(T, 35), T.ombre_bord(0.1, 0.25))
    with o.si_ferme(): bande(o, [(5.7, h + 0.3, z1 - 0.6), (5.7, h + 0.25, z1 + 0.2), (5.5, 1.4, z1 + 0.5)], 1.9, ma, 4.4)


# ------------------------------------------------------------------------------------------------ boîtes à munitions
def boite_mun(o, txt="7.62", ouverte=False, vide=False):
    """Boîte à munitions en tôle, centre au sol ; 4,8 x 3,3 x 2,8. vide : ouverte et vidée (conteneur fouillé)."""
    m = avec(MI.tole_mil, 7341, 0.7)
    def flanc(T): m(T); T.ombre_bord(0.14, 0.3); T.mettre(np.abs(T.t - 0.62) - 0.07, "#2b2f1d", 0.9, haut=-0.12); T.texte(txt, T.w / 2, T.h_ * 0.60, 1.25, JAUNE_M, force=0.95)
    def bout(T): m(T); T.ombre_bord(0.14, 0.3); T.mettre(np.abs(T.t - 0.62) - 0.07, "#2b2f1d", 0.9, haut=-0.12); T.mettre(T.rect(T.w / 2 - 0.5, 0.1, T.w / 2 + 0.5, 1.9, 0.1), "#8a8f80", 1, haut=0.3, rond=0.1)
    def des(T): m(T); T.ombre_bord(0.12, 0.3); T.mettre(np.abs(T.rect(T.w * 0.24, T.h_ * 0.30, T.w * 0.76, T.h_ * 0.70, 0.2)) - 0.16, "#8a8f80", 1, haut=0.3, rond=0.12)
    def ded(T): cartouches_haut(T, 0, 0, T.w, T.h_, 0.55); T.mettre(-T.rect(0.18, 0.18, T.w - 0.18, T.h_ - 0.18), "#5f6848", 1)
    def rien(T): T.fond("#1d2016"); T.grain(0.08, 3, 7342, 2); T.ombre_bord(0.4, 0.9); T.mettre(-T.rect(0.18, 0.18, T.w - 0.18, T.h_ - 0.18), "#5f6848", 1)
    with o.piece("bmun%d%s%s" % (ouverte, txt, "v" if vide else "")): b = (bout, {"D": 5}); o.boite((-2.4, 0, -1.4), (2.4, 3.3 if not ouverte else 3.0, 1.4), None, "", a=(flanc, {"D": 5.6}), g=b, d=b, h=(rien if vide else ded if ouverte else des, {"D": 5}), r=(m, {"D": 1.6}))


@ouvrable("t4_caisses_munitions", (1, 1, 1), matiere="metal")
def t4_caisses_munitions(o):
    """Boîtes à munitions empilées, une ouverte dont la bande sort, couvercle au sol."""
    for x, z, a in ((3.4, 2.0, 2), (8.4, 2.0, -3), (13.2, 2.0, 4)):
        with o.place(x, 0, z, ry=a): boite_mun(o)
    for x, z, a, u in ((6.0, 2.0, -4, False), (11.0, 2.1, 5, True)):
        with o.place(x, 3.3, z, ry=a): boite_mun(o, "7.62", u or o.ouvert, o.ouvert)                 # fouillées : celles du dessus ouvertes et vides
    with o.place(6.4, o.ouv(6.6, 6.3), 2.0, ry=9): boite_mun(o, "7.62", o.ouvert, o.ouvert)
    with o.place(12.6, 0, 6.4, ry=-16): boite_mun(o, "5.56")
    with o.si_ferme(), o.place(5.2, 0, 7.4, ry=20): MI.bande(o, 8.4)
    m = avec(MI.tole_mil, 7341, 0.7)
    with o.place(3.2, 0, 9.2, ry=-28): o.boite((-2.4, 0, -1.4), (2.4, 0.5, 1.4), m, "agd", D=4, h=(lambda T: (m(T), T.ombre_bord(0.12, 0.3), T.mettre(np.abs(T.rect(T.w * 0.24, T.h_ * 0.30, T.w * 0.76, T.h_ * 0.70, 0.2)) - 0.16, "#8a8f80", 1, haut=0.3, rond=0.12)), {"D": 5}))


# ------------------------------------------------------------------------------------------------ caisse de munitions en bois
@ouvrable("t4_caisse_munitions_bois", (1, 1, 1), matiere="bois")
def t4_caisse_munitions_bois(o):
    """Deux caisses de cartouches empilées, celle du dessus ouverte : boîtes de carton et cartouches en vrac."""
    P1, P2 = bois_m("7.62", "", None, (0.18, 0.82), 3, BLANC_M, 1.45, 1.5, y=0.52), bois_m("7.62", "", None, (0.18, 0.82), 4, BLANC_M, 1.45, 1.5, y=0.52)
    with o.place(7.4, 0, 4.4, ry=-2): caisse_fermee(o, 8.4, 2.9, 6.8, P1)
    def ded(T): T.fond("#1b170f"); [(T.mettre(T.rect(0.4 + 1.9 * i, 0.4, 2.1 + 1.9 * i, 2.6, 0.05), "#a08a5c", 1, haut=0.4, rond=0.1), T.mettre(T.rect(0.5 + 1.9 * i, 1.0, 2.0 + 1.9 * i, 1.7), "#4a5a3c", 0.95)) for i in range(2)]; cartouches_haut(T, 0.5, 3.1, 7.0, 5.0, 0.6); T.mettre(T.rect(4.4, 0.4, 6.9, 2.6, 0.05), "#a08a5c", 1, haut=0.2); cartouches_haut(T, 4.6, 0.6, 6.8, 2.4, 0.5); T.ombre_bord(0.3, 0.6)
    def dv(T): P2[2](T); T.c *= 0.9; T.mettre(T.rect(1.6, 1.2, T.w - 1.6, 4.4, 0.05), "#d6cfb0", 1); T.mettre(T.rect(1.6, 1.2, T.w - 1.6, 1.9), "#4a5a3c", 1); lignes(T, 2.0, 2.3, T.w - 2.0, 4.1, 0.55, "#2b2d22", 0.85, 5, 0.17, 0)
    with o.place(7.4, 2.9, 4.4, ry=3): coffre(o, 8.0, 2.8, 6.0, P2[0], ded, 0.6, 0.6, 96, P2[1], dv, P2[2], 0.4, 4, 5.4)


# ------------------------------------------------------------------------------------------------ bobine de câble
@meuble("t4_bobine_cable", (1, 1, 1), matiere="bois")
def t4_bobine_cable(o):
    """Touret de câble de campagne sur son support, téléphone à manivelle, câble déroulé."""
    b = lambda T: (bois(T, "#8a7450", "#5c4a30", g=7361, sens="t", planches=2.4, contraste=0.8, use=0.4), T.crasse(0.25, 7362, 0.4, 0.6)); cy, cx, N, R = 6.3, 8.2, 12, 5.3; no = lambda T: (caoutchouc(T, "#23251f", 7363), T.mettre(np.abs((T.t / 0.55) % 1 - 0.5) - 0.18, "#0f110d", 0.8, haut=0.2))
    def joue(T): b(T); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.abs(q - R + 0.3) - 0.25, "#5a6144", 1, haut=0.15); T.mettre(q - 1.3, "#5a6144", 1, haut=0.2); T.mettre(q - 0.55, "#17190f", 1); [T.mettre(T.disque(T.w / 2 + 0.95 * math.cos(k * 1.571 + 0.78), T.h_ / 2 + 0.95 * math.sin(k * 1.571 + 0.78), 0.18), "#8d9294", 1) for k in range(4)]; T.texte("250 m", T.w / 2, T.h_ * 0.23, 1.7, BLANC_M, force=0.95)
    o.cylindre((cx, cy, 2.4), (0, 0, 1), [(R, 0.6), (R, 0)], N, b, haut=joue, D=3, avant=(0, -1, 0), cle="joue0"); o.cylindre((cx, cy, 8.2), (0, 0, 1), [(R, 0.6), (R, 0)], N, b, haut=joue, bas=b, D=4, avant=(0, -1, 0), cle="joue1")
    o.cylindre((cx, cy, 3.0), (0, 0, 1), [(3.7, 5.2), (3.7, 0)], 10, no, D=3.4, avant=(0, -1, 0))
    v = avec(peinture, "#566040", 7365, 0.5, 0.2)
    for z in (1.8, 9.4): [o.barre((cx, cy, z), (cx + s * 4.6, 0.3, z), 0.5, 0.7, v, "ahrgd", haut=(0, 0, 1), D=3.4, cle="pied") for s in (-1, 1)]
    o.cylindre((cx, cy, 1.4), (0, 0, 1), [(0.45, 8.8), (0.45, 0)], 6, avec(acier, "#8d9294", 7366, "s", 0.45), haut=avec(uni("#8d9294")), D=4, plein=False, avant=(0, -1, 0))
    tuyau(o, [(cx + 3.4, 4.6, 7.6), (cx + 4.4, 1.0, 9.6), (cx + 3.6, 0.25, 11.6), (cx + 0.6, 0.25, 12.8), (cx - 3.4, 0.25, 12.4)], 0.24, no, 4, 3)
    m = avec(MI.tole_mil, 7367, 0.6)
    with o.place(3.4, 0, 13.0, ry=14): o.boite((-1.7, 0, -1.3), (1.7, 3.2, 1.3), m, "agdhr", D=4.4, a=(lambda T: (m(T), cadran(T, T.w * 0.5, 1.2, 0.72, 0.3, "#d6cfb0"), [T.mettre(T.disque(0.8 + 0.9 * i, 2.5, 0.22), "#17190f", 1, haut=0.25) for i in range(3)]), {"D": 6})); o.barre((1.7, 1.8, 0), (2.6, 1.8, 0), 0.3, 0.3, avec(uni("#17190f")), "ahrd", D=4)
    with o.place(3.4, 3.2, 13.0, ry=22): MI.combine(o)


# ------------------------------------------------------------------------------------------------ sac d'infirmier
@ouvrable("t4_sac_infirmier", (1, 1, 1), matiere="tissu")
def t4_sac_infirmier(o):
    """Sac d'infirmier ouvert devant un brancard replié : bandages, garrots, ampoules, paquet de compresses."""
    t = toile_m("#4f5a3e", 7); al = avec(peinture, "#59603f", 7382, 0.5, 0.2)
    for x in (2.4, 14.4): o.barre((x, 0, 3.4), (x, 14.6, 0.9), 0.8, 0.8, al, "ahrgd", D=3, cle="hampe")
    o.plan([(2.8, 13.6, 1.35), (14.0, 13.6, 1.35), (14.0, 1.4, 3.5), (2.8, 1.4, 3.5)], lambda T: (tissu(T, "#6b6f4c", 7383, 0.03, 0.12, 0.2), T.ombre_bord(0.14, 0.5), [T.mettre(np.abs(T.t - T.h_ * q) - 0.35, "#2f3422", 1, haut=0.12) for q in (0.2, 0.62)]), D=3.6)
    def dv(T): t(T); sangles_v(T, (1.3, T.w - 1.3), 0.36, "#2f3422"); T.mettre(np.abs(T.rect(2.0, 0.6, T.w - 2.0, T.h_ - 0.5, 0.3)) - 0.09, "#2f3422", 0.8); glissiere(T, 2.2, T.w - 2.2, 1.0); T.mettre(T.rect(T.w / 2 - 1.3, 1.5, T.w / 2 + 1.3, 3.9, 0.15), "#2c6a48", 1, haut=0.08); T.mettre(T.croix(T.w / 2, 2.7, 0.85, 0.48), "#e6e8e0", 1)
    def ded(T): objets_eparses(T, ("#dcd8cb", "#c9a585", "#3d6f96", "#dcd8cb", "#5a6b48"), 12, 19, "#191c12", (0.7, 1.5), (0.5, 0.9)); [rouleaux_bande(T, x, y) for x, y in ((1.6, 1.4), (3.4, 1.7), (8.2, 3.4))]
    def rab(T): t(T); T.c *= 0.85; [T.mettre(np.abs(T.t - y) - 0.28, "#2f3422", 1, haut=0.15) for y in (1.5, 3.4)]; [(T.mettre(T.rect(0.7 + 1.3 * i, 0.6, 1.2 + 1.3 * i, 2.4, 0.15), ("#d9d6c9", "#8a5a2a", "#3f7f9f")[i % 3], 1, haut=0.3, rond=0.2)) for i in range(7)]; T.mettre(np.abs(ligne_souple(T, [(1.0, 3.0), (4.0, 4.2), (8.6, 3.2)])) - 0.3, "#a5432c", 1, haut=0.3)
    with o.place(8.2, 0, 7.2, ry=-3): coffre(o, 9.8, 4.6, 5.0, t, ded, 1.0, 0.8, 99, dv, rab, t, 0.35, 4, 5.4); [o.coussin((x - 0.7, 0.2, -1.9), (x + 0.7, 3.4, 1.9), t, 0.35, "agd", D=4, cle="pochei%d" % (x > 0)) for x in (-5.5, 5.5)]
    with o.place(11.6, 0, 11.0, ry=22): MI.boite_med(o, 0, "agdh")
    with o.place(5.0, 0, 11.0, ry=24): bande_roulee(o)


# ------------------------------------------------------------------------------------------------ caisse longue
def paille_m(T, g=1): T.fond("#a08a52"); T.c *= (0.5 + 0.8 * bruit3(P3(T.s * 0.7 + T.t * 0.5, T.t * 3.2 - T.s * 1.7, g), 1, 7401 + g, 3))[..., None]; T.h += 0.4 * bruit3(T.P, 2.4, 7402 + g, 3)


def crosse(T, x, y, l=5.4, sens=1):
    """Fusil couché vu de dessus : crosse de bois, boîtier noir, canon."""
    a = sens; T.mettre(T.poly([(x, y - 0.75), (x + a * l * 0.42, y - 0.40), (x + a * l * 0.42, y + 0.40), (x, y + 0.75)]), "#7a5230", 1, haut=0.4, rond=0.25); T.mettre(T.rect(min(x + a * l * 0.42, x + a * l * 0.82), y - 0.42, max(x + a * l * 0.42, x + a * l * 0.82), y + 0.42), "#26292b", 1, haut=0.45, rond=0.15); T.mettre(T.rect(min(x + a * l * 0.82, x + a * l * 1.3), y - 0.36, max(x + a * l * 0.82, x + a * l * 1.3), y + 0.36), "#7a5230", 1, haut=0.4, rond=0.2); T.mettre(T.trait(x + a * l * 1.3, y, x + a * l * 2.0, y, 0.34), "#26292b", 1, haut=0.35, rond=0.12)


@ouvrable("t4_caisse_bois_longue", (2, 1, 1), matiere="bois")
def t4_caisse_bois_longue(o):
    """Longue caisse de matériel, couvercle déplacé sur des fusils dans la paille, pied-de-biche rouge et planche arrachée."""
    P_ = bois_m("MATÉRIEL", "", None, (0.30, 0.70), 5)
    def ded(T): paille_m(T, 1); crosse(T, 2.0, 1.5, 6.2); crosse(T, T.w - 2.0, 3.4, 6.2, -1); crosse(T, 2.6, 5.2, 6.2); T.ombre_bord(0.35, 0.8)
    with o.place(17.2, 0, 4.9): caisse_ouverte(o, 27.2, 6.6, 7.6, P_, ded, 1.0, 0.5, 3.6, 4.6)
    cv = lambda T: bois(T, *VERT_B, g=7411, sens="s", planches=2.2, contraste=0.45, use=0.8)
    with o.refait(), o.place(18.6, 6.65, o.ouv(4.0, 4.8), ry=-3.4), o.place(rx=o.ouv(0, -80), pivot=(0, 0, -3.4)): o.boite((-13.4, 0, -3.4), (13.0, 0.75, 2.6), cv, "agdr", D=3.4, h=(P_[2], {"D": 3.4}), b=(assombri(cv, 0.45), {"D": 1}))
    ro = avec(peinture, "#9a2c22", 7413, 0.5, 0.2)
    with o.place(10.6, 0.35, 11.2, ry=14): tube(o, (-4.0, 0, 0), (2.6, 0, 0), 0.32, ro, 5, 3.6, "a"); tube(o, (2.6, 0, 0), (3.8, 0.9, 0), 0.32, ro, 5, 3.6, "b")
    with o.place(23.6, 0, 11.0, ry=-8): o.boite((-3.4, 0, -0.9), (3.4, 0.7, 0.9), cv, "agdh", D=3.6)


# ------------------------------------------------------------------------------------------------ lit picot
@meuble("t4_lit_picot", (2, 1, 1), matiere="tissu")
def t4_lit_picot(o):
    """Lit de camp : toile tendue, sac de couchage ouvert, gourde, rangers et casque dessous."""
    al = avec(peinture, "#59603f", 7431, 0.45, 0.2); x0, x1, z0, z1, H = 1.4, 30.6, 2.6, 11.0, 7.0
    for z in (z0, z1): tube(o, (x0, H, z), (x1, H, z), 0.42, al, 5, 2.8, "ab", cle="long")
    def toile(T): tissu(T, "#646b48", 7432, 0.03, 0.08, 0.3); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.6, "#464c30", 0.8, haut=0.1); T.ombre_bord(0.14, 0.8); T.crasse(0.2, 7433, 0.3, 0.5)
    o.plan([(x0 + 0.4, H + 0.3, z0), (x1 - 0.4, H + 0.3, z0), (x1 - 0.4, H + 0.3, z1), (x0 + 0.4, H + 0.3, z1)], toile, D=3); o.plan([(x0 + 0.4, H - 0.1, z1 + 0.42), (x1 - 0.4, H - 0.1, z1 + 0.42), (x1 - 0.4, H - 0.9, z1 + 0.42), (x0 + 0.4, H - 0.9, z1 + 0.42)], toile, D=3); o.plan([(x0 + 0.4, H + 0.2, z1), (x1 - 0.4, H + 0.2, z1), (x1 - 0.4, H + 0.2, z0), (x0 + 0.4, H + 0.2, z0)], assombri(toile, 0.45), D=0.8)
    for x in (3.4, 16.0, 28.6): o.barre((x, 0, z0 + 0.3), (x, H, z1), 0.6, 0.5, al, "ahr", D=3, cle="ciseau1"); o.barre((x + 0.7, 0, z1 - 0.3), (x + 0.7, H, z0), 0.6, 0.5, al, "ahr", D=3, cle="ciseau2")
    sc = lambda T: (tissu(T, "#4a5238", 7435, 0.03, 0.14, 0.2), T.mettre(np.abs((T.P[..., 0] / 2.4) % 1 - 0.5) * 2.4 - 0.10, "#2f3524", 0.7, haut=-0.2))
    def dess(T): sc(T); T.mettre(np.abs(T.t - T.h_ * 0.30 - 0.10 * T.s) - 0.14, "#17190f", 1); T.mettre(np.abs(T.t - T.h_ * 0.30 - 0.10 * T.s) - 0.05, "#a48c4e", 0.9); T.mettre(np.maximum(T.t - T.h_ * 0.30 - 0.10 * T.s + 0.2, T.w * 0.62 - T.s), "#8a6a44", 0.9)
    o.coussin((7.0, H + 0.3, 3.6), (22.6, H + 1.6, 10.0), sc, 0.7, "agdr", D=3.6, h=dess); or_ = lambda T: (tissu(T, "#8a8462", 7437, 0.03, 0.12, 0.1), T.ombre_bord(0.14, 0.4)); o.coussin((23.4, H + 0.3, 3.6), (28.4, H + 1.9, 9.8), or_, 0.8, "agdr", D=3.6)
    with o.place(5.0, H + 0.3, 6.4, ry=30): o.cylindre((0, 0, 0), (0, 1, 0), [(0.5, 2.2), (1.1, 1.7), (1.1, 0)], 7, toile_m("#6b6a48", 8), haut=avec(uni("#17190f")), D=4.2, plein=False)
    for x, a in ((23.2, 6), (25.4, -8)):
        with o.place(x, 0, 8.4, ry=a): soulier(o, "#26221d", 1, 21, "#14120f")
    with o.place(10.0, 0, 8.0, ry=20): casque_lourd(o)


# ------------------------------------------------------------------------------------------------ porte-cartes
@meuble("t4_porte_cartes", (1, 1, 1), matiere="bois")
def t4_porte_cartes(o):
    """Porte-cartes de cuir ouvert sur une carte annotée, boussole et jumelles, posés sur une caisse verte."""
    with o.place(8.4, 0, 6.6, ry=1): caisse_fermee(o, 10.8, 5.6, 8.8, bois_m("CARTES", "", ("#cfc9ab", 0.46, 1.0), (0.13, 0.87), 6, "#2b2d22", 1.5, y=0.46))
    cu = lambda T: (cuir(T, "#5f3a24", 81), T.ombre_bord(0.12, 0.3))
    with o.place(7.4, 5.6, 5.8, ry=-7):
        o.boite((-3.6, 0, -2.2), (3.6, 0.6, 2.4), cu, "agd", D=4.4, h=(cu, {"D": 3}))
        with o.place(0, 0.6, -2.2, rx=-24): o.plan([(-3.6, 2.6, 0), (3.6, 2.6, 0), (3.6, 0, 0), (-3.6, 0, 0)], lambda T: (cu(T), T.couture([(0.3, T.h_), (0.3, 0.3), (T.w - 0.3, 0.3), (T.w - 0.3, T.h_)], "#c99a66")), D=4.4, double=True)
        def carte_(T): papier(T, "#d6cda6", 7441, 0.2); q = bruit3(P3(T.s * 0.30, T.t * 0.30, 3.1), 1, 7442, 4); T.c = mel(T.c, hexa("#8fa36f"), 0.85 * lisse(0.50, 0.54, q)); [T.mettre(np.abs(q - 0.30 - 0.06 * i) - 0.012, "#8a6b45", 0.8) for i in range(6)]; T.mettre(ligne_souple(T, [(0, T.h_ * 0.7), (T.w * 0.4, T.h_ * 0.45), (T.w, T.h_ * 0.6)]) - 0.14, "#5f8fa8", 0.95); T.mettre(ligne_souple(T, [(T.w * 0.2, 0), (T.w * 0.45, T.h_ * 0.5), (T.w * 0.9, T.h_)]) - 0.10, "#efe5c0", 1); T.mettre(np.abs(T.disque(T.w * 0.66, T.h_ * 0.36, 0.72)) - 0.09, "#b0302a", 1); T.mettre(np.minimum(T.trait(T.w * 0.25, T.h_ * 0.8, T.w * 0.56, T.h_ * 0.46), np.minimum(T.trait(T.w * 0.56, T.h_ * 0.46, T.w * 0.47, T.h_ * 0.47), T.trait(T.w * 0.56, T.h_ * 0.46, T.w * 0.54, T.h_ * 0.60))) - 0.08, "#b0302a", 1); [T.mettre(np.abs(T.s - T.w * i / 4) - 0.03, "#5c6b72", 0.6) for i in (1, 2, 3)]
        q = np.array([(-3.2, 0.72, -2.0), (3.2, 0.72, -2.0), (3.4, 0.72, 3.0), (-3.0, 0.72, 3.0)]); o.plan(q, carte_, D=6.4, ao=0.3)
        def bous(T): T.fond("#23261f"); cadran(T, T.w / 2, T.h_ / 2, T.w * 0.40, 0.8, "#dcd6bc"); T.mettre(T.trait(T.w / 2, T.h_ / 2, T.w / 2 + 0.35, T.h_ * 0.24, 0.16), "#a5281e", 1)
        with o.place(1.8, 0.75, 1.4): o.cylindre((0, 0, 0), (0, 1, 0), [(0.85, 0.5), (0.9, 0)], 7, avec(acier, "#a48c4e", 7444, "s", 0.5), haut=bous, D=6, plein=False)
    with o.place(11.8, 5.6, 8.0, ry=-24): jumelles(o)


# ------------------------------------------------------------------------------------------------ caisse médicale
@ouvrable("t4_caisse_medicale", (1, 1, 1), matiere="metal")
def t4_caisse_medicale(o):
    """Caisse de santé militaire ouverte : instruments, bandes et flacons, une bande déroulée jusqu'au sol."""
    m = lambda T: (peinture(T, "#566040", 7451, 0.5, 0.25), T.ombre_bord(0.1, 0.35))
    def cote(T): m(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.2, 1.4, T.w / 2 + 1.2, 2.6, 0.4)) - 0.2, "#17190f", 1, haut=0.35, rond=0.12); [T.mettre(np.maximum(np.abs(T.s - x) - 0.8, np.abs(T.t - y) - 0.8), "#6b7352", 1, haut=0.2) for x in (0, T.w) for y in (0, T.h_)]
    def dv(T): m(T); T.mettre(T.rect(T.w / 2 - 1.75, 0.7, T.w / 2 + 1.75, 4.2, 0.2), "#2c6a48", 1, haut=0.06); T.mettre(T.croix(T.w / 2, 2.45, 1.25, 0.72), "#e6e8e0", 1); [T.mettre(T.rect(x - 0.5, 0.0, x + 0.5, 1.4, 0.1), "#8d9294", 1, haut=0.3, rond=0.1) for x in (1.8, T.w - 1.8)]
    def ded(T):
        T.fond("#1b1e14"); T.mettre(T.rect(0.5, 0.5, 4.6, 3.8, 0.1), "#a9adb0", 1, haut=0.3, rond=0.1); [T.mettre(T.trait(0.9 + 0.9 * i, 0.9, 1.1 + 0.9 * i, 3.4, 0.22), "#e2e6e6", 1, haut=0.4, rond=0.1) for i in range(4)]; [rouleaux_bande(T, x, y, 0.85) for x, y in ((5.8, 1.4), (7.7, 1.4), (5.8, 3.3))]; [T.mettre(T.rect(7.1 + 1.1 * i, 2.8, 8.0 + 1.1 * i, 4.4, 0.3), ("#7a4a22", "#3f6f8a")[i], 1, haut=0.4, rond=0.4) for i in range(2)]; T.mettre(T.rect(0.6, 4.6, 5.0, 7.0, 0.1), "#dcd8cb", 1, haut=0.35); T.mettre(T.rect(0.9, 5.4, 4.7, 5.9), "#3d6f96", 0.95); T.mettre(T.rect(5.6, 4.9, 9.2, 7.0, 0.2), "#5a6b48", 1, haut=0.3, rond=0.2); T.ombre_bord(0.3, 0.6)
    def cv(T): m(T); T.c *= 0.8; T.mettre(T.rect(1.4, 1.2, 6.2, 6.8, 0.05), "#d9d3bb", 1); T.mettre(T.rect(1.4, 1.2, 6.2, 2.1), "#2c6a48", 1); lignes(T, 1.8, 2.6, 5.8, 6.4, 0.62, "#3a3d42", 0.85, 6, 0.19, 0); [T.mettre(T.rect(7.2, 1.4 + 1.5 * i, 9.4, 2.4 + 1.5 * i, 0.1), ("#dcd8cb", "#c9a585")[i % 2], 1, haut=0.3) for i in range(3)]
    with o.place(8.0, 0, 5.4): coffre(o, 10.8, 4.8, 7.6, cote, ded, 0.9, 0.9, 90, dv, cv, m, 0.45, 4, 5)
    with o.si_ferme(): ba = lambda T: (papier(T, "#ddd9cb", 7455, 0.1), T.trame(0.05)); bande(o, [(11.0, 4.5, 7.8), (11.0, 4.95, 9.2), (11.0, 4.8, 9.35), (11.2, 0.4, 9.8), (11.4, 0.10, 10.6)], 1.5, ba, 4.4)
    with o.place(11.4, 0, 11.8, ry=4): bande_roulee(o)


# ------------------------------------------------------------------------------------------------ caisse d'explosifs
@ouvrable("t4_caisse_explosifs", (1, 1, 1), matiere="bois")
def t4_caisse_explosifs(o):
    """Caisse d'explosifs cerclée et cadenassée, bandeau orange, boîte de détonateurs et cordeau lové dessus."""
    P_ = bois_m("", "", ("#b5562a", 0.36, 1.0), (0.18, 0.82), g=7)
    def av(T): P_[1](T); T.texte("EXPLOSIFS", T.w / 2, T.h_ * 0.36, 1.45, "#17190f", force=0.97, etire=0.95); x, y = T.w * 0.36, T.h_ * 0.79; d = np.abs(T.s - x) + np.abs(T.t - y) - 1.15; T.mettre(d, "#b5562a", 1); T.mettre(np.abs(d + 0.17) - 0.06, "#17190f", 0.9); T.mettre(np.minimum(T.disque(x, y + 0.1, 0.36), T.etoile(x, y + 0.1, 0.72, 0.42, 7, 0.2)), "#17190f", 1); T.mettre(T.rect(T.w / 2 + 0.9, T.h_ * 0.60, T.w / 2 + 2.3, T.h_ * 0.86, 0.15), "#a48c4e", 1, haut=0.35, rond=0.15); T.mettre(T.disque(T.w / 2 + 1.6, T.h_ * 0.72, 0.2), "#17190f", 1)
    with o.place(7.8, 0, 4.2, ry=1): caisse_fermee(o, 12.6, 5.8, 6.8, (P_[0], av, P_[2]), ouvre=True)
    m = lambda T: (MI.tole_mil(T, 7461, 0.6), T.ombre_bord(0.12, 0.3), T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.28, "#b5562a", 1) if T.h_ < 2.4 and T.w > 2.4 else None)
    with o.si_ferme(), o.place(5.4, 5.8, 3.8, ry=12): o.boite((-2.0, 0, -1.3), (2.0, 1.8, 1.3), m, "agdhr", D=4.6)
    with o.si_ferme(): ajouree(o.plan([(8.6, 6.0, 1.8), (12.8, 6.0, 1.8), (12.8, 6.0, 6.0), (8.6, 6.0, 6.0)], corde_lovee("#c2602c", 1.95, False), D=5.6, ao=0.3))


# ------------------------------------------------------------------------------------------------ cantine d'officier
@ouvrable("t4_cantine_officier", (1, 1, 1), matiere="metal")
def t4_cantine_officier(o):
    """Cantine d'officier ouverte : veste à boutons dorés pliée, étui de pistolet, flasque, photos dans le couvercle."""
    m = lambda T: (peinture(T, "#3f4d4a", 7471, 0.5, 0.2), T.ombre_bord(0.1, 0.35))
    def coins(T): [T.mettre(np.maximum(np.maximum(np.abs(T.s - x) - 1.1, np.abs(T.t - y) - 1.1), np.abs(T.s - x) + np.abs(T.t - y) - 1.7), "#a48c4e", 1, haut=0.2, rond=0.1) for x in (0, T.w) for y in (0, T.h_)]
    def cote(T): m(T); coins(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.4, 1.8, T.w / 2 + 1.4, 3.0, 0.4)) - 0.22, "#4a2c19", 1, haut=0.35, rond=0.12)
    def dv(T): m(T); coins(T); [T.mettre(np.abs(T.s - x) - 0.5, "#4f5f5b", 1, haut=0.15) for x in (3.0, T.w - 3.0)]; T.mettre(T.rect(T.w / 2 - 2.4, 2.4, T.w / 2 + 2.4, 4.6, 0.1), "#a48c4e", 1, haut=0.12, rond=0.1); lignes(T, T.w / 2 - 2.0, 2.8, T.w / 2 + 2.0, 4.3, 0.55, "#2b2418", 0.85, 3, 0.18, 0); T.mettre(T.rect(T.w / 2 - 0.8, 0.1, T.w / 2 + 0.8, 1.8, 0.15), "#a48c4e", 1, haut=0.3, rond=0.12)
    def ded(T):
        T.fond("#17191a"); T.mettre(T.rect(0.6, 0.6, 7.4, T.h_ - 0.6, 0.4), "#59603f", 1, haut=0.5, rond=0.5); T.mettre(np.maximum(np.abs(T.s - 4.0) - 0.08, T.rect(0.6, 0.6, 7.4, T.h_ - 0.6)), "#2f3422", 1); [T.mettre(T.disque(4.5, 1.6 + 1.5 * i, 0.26), "#c9a53c", 1, haut=0.3) for i in range(4)]; [T.mettre(T.rect(1.0, 1.4 + 0.7 * i, 2.8, 1.8 + 0.7 * i), "#c9a53c", 1) for i in range(3)]
        T.mettre(T.poly([(8.2, 0.8), (11.8, 0.8), (11.8, 2.4), (10.2, 2.6), (9.8, 4.2), (8.4, 4.0)]), "#4a2c19", 1, haut=0.45, rond=0.3); T.mettre(T.disque(9.2, 3.2, 0.22), "#b99a4e", 1); T.mettre(T.rect(8.4, 5.0, 10.0, 7.4, 0.5), "#a9adb0", 1, haut=0.45, rond=0.4); T.mettre(T.rect(10.4, 4.8, 12.2, 7.2, 0.05), "#d9d3bb", 1, haut=0.2); lignes(T, 10.6, 5.1, 12.0, 6.9, 0.4, "#3a3d42", 0.8, 3, 0.13, 0); T.ombre_bord(0.3, 0.7)
    def cv(T): T.fond("#5a4a38"); T.grain(0.06, 4, 7473, 2); T.ombre_bord(0.2, 0.5); T.mettre(T.rect(1.2, 1.4, 5.0, 4.4, 0.05), "#d9d3c4", 1); T.mettre(T.rect(1.5, 1.7, 4.7, 3.9), "#8d9294", 1); [T.mettre(T.disque(2.3 + 0.95 * i, 2.7, 0.34), "#c9a585", 1) for i in range(3)]; [T.mettre(T.rect(1.95 + 0.95 * i, 3.05, 2.65 + 0.95 * i, 3.9), "#59603f", 1) for i in range(3)]; T.mettre(T.rect(6.4, 1.0, 9.2, 5.0, 0.05), "#d6cfb0", 1); lignes(T, 6.7, 1.5, 8.9, 4.7, 0.5, "#3a3d42", 0.8, 5, 0.16, 0); T.mettre(np.abs(T.t - 6.2) - 0.3, "#3a2c1e", 1, haut=0.15); T.mettre(T.rect(10.0, 3.6, 11.6, 7.2, 0.2), "#8a3a2c", 1, haut=0.3, rond=0.2)
    with o.place(7.6, 0, 7.4): coffre(o, 13.4, 6.4, 8.4, cote, ded, 0.9, 1.0, 99, dv, cv, m, 0.45, 3.8, 5)
