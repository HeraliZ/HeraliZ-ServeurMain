"""Objets d'avant le 23/12 refaits, deuxième lot : fenêtre à volets, lanternes orientales, rayonnages, laboratoire, bunkers et grand froid. Identifiants,
états, place et collisions d'origine (fabriquer_objets.py écrit les modèles). x à droite, y en haut, avant vers celui qui regarde (z)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

for _n in ("objets_1", "portes"):
    if "rue2_" + _n not in _sys.modules: _d = _iu.spec_from_file_location("rue2_" + _n, _Path(__file__).resolve().parent / (_n + ".py")); _m = _iu.module_from_spec(_d); _sys.modules["rue2_" + _n] = _m; _d.loader.exec_module(_m)
    globals().update({k: v for k, v in vars(_sys.modules["rue2_" + _n]).items() if not k.startswith("_") and k != "FACES"})
from outils_rue2 import *  # noqa: E402,F401,F403
from photos import bois, peinture, tole, fonte, acier, ecailler, coulures  # vraies matières (photos.py)  # noqa: E402


def percee(o, coins, p, cle=None, D=5, double=True, ao=0.3, lum=False): return ajouree(o.plan(coins, p, cle, D, double=double, ao=ao, lum=lum))


def peau(o, q, p, cle, D=3.5, ao=0.6):
    """Facette aux quatre coins exacts, même s'ils ne sont pas dans un même plan (pas de jour entre deux facettes)."""
    f = o.plan(q, p, cle, D, ao=ao); f.exact = np.array(q, float); return f


def mur(x0, y0, x1, y1, z): return [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)]


def sol(x0, z0, x1, z1, y=0.12): return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


# ------------------------------------------------------------------------------------------------ fenêtre à volets bleus (une à plusieurs cases de haut)
def fenetre(nom, bas, haut):
    @meuble("fenetre_volets_" + nom, (1, 1, 1), matiere="bois", sol=False)
    def monter(o):
        bl = nomme("bleu_f", lambda T: (peinture_bois(T, "#48647c", 2001, 0.07), T.usure("#8f7450", 0.8, 0.30, 2002, 1.0))); nu = avec(bois, "#927049", "#5f452a", 2003, "t", 0, 0.7, 0.2); fe = nomme("fer_f", avec(fonte, "#33373a", 2004, 0.3))
        for x0, x1, q in ((0, 1.6, "ard"), (14.4, 16, "arg")): o.boite((x0, 0, 6), (x1, 16, 10), bl, q, D=4, cle="montant")
        if bas: o.boite((1.6, 0, 6), (14.4, 1.3, 10), bl, "arh", D=4, cle="appui")
        if haut: o.boite((1.6, 14.7, 6), (14.4, 16, 10), bl, "arb", D=4, cle="linteau")
        def croisee(T):
            """Deux battants vitrés : montants, petits bois, vitres sales qu'on traverse du regard."""
            bl(T); d = np.minimum(np.minimum(T.s, T.w - T.s) - 0.75, np.abs(T.s - T.w / 2) - 0.95)
            for q in (0.0, 5.33, 10.67, 16.0): d = np.minimum(d, np.abs(T.t + (1.3 if haut else 0) - q) - 0.42)
            c = T.c.copy(); v = (np.abs(((T.s * 0.9 + T.t + 3) / 5.3) % 1 - 0.4) < 0.10) | ((bruit3(T.P, 2.6, 2005, 2) > 0.86 - 0.16 * (d < 0.6))); T.c = np.where((d > 0)[..., None], hexa("#aebfc0"), c); T.a = np.where((d < 0) | v, 1.0, 0.0); T.h += 0.25 * lisse(0, 0.25, -d); T.mettre(np.abs(T.s - T.w / 2) - 0.07, "#1a222a", 0.8)
        y0, y1 = (1.3 if bas else 0), (14.7 if haut else 16); percee(o, mur(1.6, y0, 14.4, y1, 7.6), croisee, None, 4)
        for x in (4.8, 11.2): o.boite((x - 0.28, y0, 8.6), (x + 0.28, y1, 9.16), fe, "agdr", D=3, cle="barreau")
        def persienne(T):
            """Volet à lames : cadre, lames inclinées, peinture partie par endroits."""
            bl(T); m = 1.05; h = 0.7 if haut else -1; b = T.h_ - (0.7 if bas else -1); d = np.maximum(np.maximum(m - T.s, T.s - T.w + m), np.maximum(h - T.t, T.t - b)); q = ((T.t + 0.1) / 1.6) % 1; k = d < 0; r = 0.6 * bruit3(T.P, (1.0, 0.3, 1.0), 2006, 4) + 0.4 * bruit3(T.P, 2.3, 2007, 3); zone(T, (0.655 - r) * 9, nu)
            T.c = np.where(k[..., None], T.c * (0.38 + 0.78 * lisse(0.0, 0.75, q))[..., None], T.c); T.h -= np.where(k, 0.45 * (1 - q), 0); T.mettre(np.abs(d) - 0.07, "#131a20", 0.6)
        for s in (0, 1):
            with o.place(1.0 if not s else 15.0, 0, 10.0, ry=-45 if not s else 45): x0, x1 = (0.0, 7.0) if not s else (-7.0, 0.0); o.boite((x0, 0.5 if bas else 0, -0.45), (x1, 15.5 if haut else 16, 0.45), bl, "gd" + ("h" if haut else "") + ("b" if bas else ""), D=3, cle="volet", a=(persienne, {"D": 4, "cle": "persienne"}), r=(persienne, {"D": 4, "cle": "persienne"}))
        o.solide((0, 0, 6, 16, 16, 10))
    return monter


for _q in (("seule", True, True), ("bas", True, False), ("milieu", False, False), ("haut", False, True)): fenetre(*_q)


# ------------------------------------------------------------------------------------------------ lanternes orientales
def P_cuivre(T): acier(T, "#97773d", 2011, "s", 0.45); T.crasse(0.35, 2012, 1.2, 0.35, (0.20, 0.13, 0.05)); T.usure("#d8bd7c", 0.6, 0.12, 2013, 1.5)


def verre_ajoure(tons, g):
    """Panneau de laiton ciselé : étoile et gouttes de verre de couleur, allumées."""
    def f(T):
        T.c = hexa("#7d5f2c") * (0.8 + 0.35 * bruit3(T.P, 1.2, g, 3))[..., None]; m = min(T.w, T.h_); cx, cy = T.w / 2, T.h_ / 2; T.g[:] = 0.7
        def goutte(d, c): k = T.m(d, 0.3); v = mel(hexa(c), hexa("#fff2c8"), 0.55 * lisse(0, -m * 0.16, d)); T.c = T.c * (1 - k[..., None]) + v * k[..., None]; T.mettre(np.abs(d) - 0.10, "#3b2a10", 0.75)
        goutte(T.etoile(cx, cy, m * 0.36, 0.55, 8), tons[0])
        for s in (-1, 1):
            if T.h_ > 1.5 * T.w: goutte(T.etoile(cx, cy + s * T.h_ * 0.33, m * 0.24, 0.6, 6), tons[1])
            for q in (-1, 1): goutte(T.disque(cx + q * m * 0.34, cy + s * m * 0.40, m * 0.085), tons[(q + 1) // 2])
        T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.28, "#b08e4a", 0.95)
    f.__name__ = "ajoure%d" % g; return f


def corps_lanterne(o, C, r, y0, y1, dome, N=6, pied=True):
    """Lanterne à pans : socle, panneaux allumés, dôme à côtes et pointe."""
    tons = (("#e0792a", "#d8b13a"), ("#c23b26", "#e0792a"), ("#d8b13a", "#c23b26")); pn = [verre_ajoure(t, 2015 + i) for i, t in enumerate(tons)]; x, z = C; n = len(o.faces)
    o.cylindre((x, y0, z), (0, 1, 0), [(r, y1 - y0), (r, 0)], N, pn[0], D=5, lum=True, cle="panneaux")
    for i, f in enumerate(o.faces[n:]): f.peindre = pn[i % 3]; f.cle = (o.nom, ("pan", i % 3))
    def cotes(T): P_cuivre(T); q = np.abs((T.s / T.w) - 0.5) * 2; T.c *= (1.08 - 0.42 * q ** 3)[..., None]; T.h -= 0.3 * q ** 4
    o.cylindre((x, y1, z), (0, 1, 0), [(0.18, dome), (0.45, dome * 0.80), (0.35, dome * 0.70), (r * 0.42, dome * 0.62), (r * 0.86, dome * 0.30), (r * 1.10, 0.35), (r * 1.10, 0)], N, cotes, D=4, bas=P_cuivre, cle="dome")
    if pied: o.cylindre((x, 0, z), (0, 1, 0), [(r * 1.06, y0), (r * 0.92, y0 * 0.55), (r * 1.15, y0 * 0.3), (r * 1.15, 0)], N, cotes, D=4, haut=P_cuivre, cle="pied")
    else: o.cylindre((x, y0, z), (0, 1, 0), [(r * 1.08, 0.1), (r * 1.08, -0.4), (r * 0.5, -1.3), (0.2, -1.9)], N, cotes, D=4, haut=P_cuivre, cle="cul")


@meuble("lampe_orientale_sol", (1, 1, 1), matiere="metal", lumiere=14)
def lampe_orientale_sol(o): corps_lanterne(o, (8, 8), 3.9, 2.4, 9.6, 6.4, 8); o.solide((3.5, 0, 3.5, 12.5, 16, 12.5))


@meuble("lanterne_orientale_murale", (1, 1, 1), matiere="metal", lumiere=13, sol=False)
def lanterne_murale(o):
    """Applique : platine ciselée en ogive, col de cygne, petite lanterne à six pans."""
    def platine(T):
        P_cuivre(T); x, y = np.abs(T.s - T.w / 2), T.t; d = np.where(y < 5.2, np.hypot(np.maximum(x, 0) + 1.6, y - 5.2) - 4.6, np.where(y > T.h_ - 3.4, x + (y - T.h_ + 3.4) * 0.85 - 3.0, x - 3.0)); T.a = np.where(d < 0, 1.0, 0.0); T.mettre(np.abs(d + 0.55) - 0.12, "#4a3515", 0.8, haut=-0.15); T.mettre(np.abs(T.etoile(T.w / 2, 5.4, 1.7, 0.55, 8)) - 0.10, "#4a3515", 0.8); T.mettre(np.abs(T.disque(T.w / 2, 10.6, 0.8)) - 0.12, "#4a3515", 0.8); [T.vis(T.w / 2, q, 0.3, "#c9ad6a") for q in (2.4, 12.8)]
    percee(o, mur(5, 1.6, 11, 16, 0.5), platine, None, 5, True, 0.6); la = P_cuivre
    P = [(8, 10.0, 0.4), (8, 12.6, 1.8), (8, 13.9, 4.2), (8, 13.6, 6.4), (8, 12.6, 7.3)]; [o.barre(a, b, 0.75, 0.75, la, "ahrb", haut=(0, 1, 0.01), D=4, cle=("col", i)) for i, (a, b) in enumerate(zip(P[:-1], P[1:]))]
    corps_lanterne(o, (8, 7.3), 2.35, 3.4, 8.2, 4.4, 6, False); o.solide((5, 1.5, 0, 11, 16, 10.5))


# ------------------------------------------------------------------------------------------------ rayonnages de boutique
def produits(genre, g=1, n=None, vides=()):
    """Rangée d'articles vue de face : 0 paquets, 1 conserves, 2 bidons d'huile, 3 bouteilles, 4 boîtes basses."""
    T_ = (("#a5402c", "#c08a2c", "#3f6b4d", "#5a4a72"), ("#4a7a86", "#a5402c", "#b89a3c", "#5c7a3c"), ("#c09a2c", "#34556e", "#3f6b4d", "#8c2f26"), ("#5a3a22", "#2f5a3c", "#7a6a3a", "#5a3a22"), ("#8c6a3c", "#a5402c", "#48647c", "#c0b08a"))[genre]
    def f(T):
        T.fond("#141516"); k = n or (5, 7, 5, 8, 4)[genre]; l = T.w / k; a = np.random.default_rng(g)
        for i in range(k):
            if i in vides: continue
            x0, x1 = l * i + 0.10, l * (i + 1) - 0.10; c = T_[(i // 2 + g) % 4]; h = T.h_ * (1 - a.uniform(0.02, 0.10)); y0 = T.h_ - h; m = (x0 + x1) / 2
            if genre in (0, 4): T.mettre(T.rect(x0, y0, x1, T.h_, 0.08), c, 1, haut=0.2, rond=0.15); T.mettre(T.rect(x0 + 0.15, y0 + h * 0.22, x1 - 0.15, y0 + h * 0.48), "#d9d2bc", 0.95); T.mettre(T.rect(x0 + 0.4, y0 + h * 0.30, x1 - 0.4, y0 + h * 0.40), "#4a3a2c", 0.8); T.mettre(T.disque(m, y0 + h * 0.74, min(l, h) * 0.15), "#d9d2bc", 0.7)
            elif genre == 1: T.mettre(T.rect(x0, y0, x1, T.h_, 0.1), c, 1, haut=0.35, rond=l * 0.4); [T.mettre(T.rect(x0, y, x1, y + 0.28), "#b6b9b8", 0.9) for y in (y0, T.h_ - 0.3)]; T.mettre(T.rect(x0 + 0.1, y0 + h * 0.36, x1 - 0.1, y0 + h * 0.66), "#d9d2bc", 0.9)
            elif genre == 2: T.mettre(T.rect(x0, y0 + h * 0.18, x1, T.h_, 0.25), c, 1, haut=0.3, rond=0.3); T.mettre(T.rect(x1 - l * 0.38, y0, x1 - l * 0.12, y0 + h * 0.2), "#1c1d1f", 1); T.mettre(T.rect(x0 + 0.25, y0 + h * 0.45, x1 - 0.25, y0 + h * 0.82), "#ddd8c6", 0.95); T.mettre(T.rect(x0 + 0.5, y0 + h * 0.55, x1 - 0.5, y0 + h * 0.68), "#34383c", 0.85); T.mettre(T.rect(x0 + 0.25, y0 + h * 0.22, x0 + l * 0.42, y0 + h * 0.36, 0.15), "#141516", 0.8)
            else: T.mettre(T.rect(x0 + l * 0.06, y0 + h * 0.36, x1 - l * 0.06, T.h_, 0.15), c, 1, haut=0.35, rond=l * 0.35); T.mettre(T.rect(m - l * 0.13, y0, m + l * 0.13, y0 + h * 0.42), c, 1, haut=0.2, rond=0.15); T.mettre(T.rect(x0 + l * 0.1, y0 + h * 0.56, x1 - l * 0.1, y0 + h * 0.80), "#d9d2bc", 0.92); T.mettre(T.rect(m - l * 0.14, y0, m + l * 0.14, y0 + h * 0.07), "#b89a3c", 1)
    f.__name__ = "produits%d_%d" % (genre, g); return f


def dessus_prod(genre):
    def f(T):
        T.fond("#141516"); k = (5, 7, 5, 8, 4)[genre]; l = T.w / k; c = ("#8a6a44", "#a9adac", "#b08c2c", "#2a2d2c", "#8c6a3c")[genre]
        for i in range(k):
            for j in range(int(T.h_ / l) + 1): T.mettre(T.rect(l * i + 0.1, l * j + 0.1, l * (i + 1) - 0.1, l * (j + 1) - 0.1, 0.1 if genre != 1 else l * 0.45), c, 1, haut=0.15, rond=0.12)
    f.__name__ = "dessusp%d" % genre; return f


def P_blanc(T): peinture(T, "#b9bab3", 2021, 0.12, 0.18)


def gondole(o, prof=11.6):
    """Rayonnage d'épicerie : fond perforé, trois niveaux, articles ; repère : 16 x 16, le fond en z = 0."""
    def fond_(T): P_blanc(T); u, v = (T.s / 1.6) % 1 - 0.5, (T.t / 1.6) % 1 - 0.5; T.mettre(np.maximum(np.hypot(u, v) * 1.6 - 0.30, T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6)), "#3a3d3c", 0.9)
    def etiq(T): T.fond("#8d8f8a"); [T.mettre(T.rect(x, 0.12, x + 1.4, T.h_ - 0.12, 0.05), "#dcd8c4" if i % 3 else "#c9a53c", 1) for i, x in enumerate(np.arange(0.8, T.w - 1.6, 2.5))]
    o.boite((0, 0, 0), (0.7, 16, prof), P_blanc, "agdrh", D=3, cle="joue"); o.boite((15.3, 0, 0), (16, 16, prof), P_blanc, "agdrh", D=3, cle="joue"); o.boite((0.7, 0, 0), (15.3, 16, 0.5), None, "", a=(fond_, {"D": 3}), r=(fond_, {"D": 3})); o.boite((0.7, 15.3, 0), (15.3, 16, prof), P_blanc, "ahb", D=3)
    for i, (y, h, ge, g, v) in enumerate(((1.4, 4.0, 2, 1, (1,)), (6.6, 3.2, 1, 2, (2, 5)), (11.2, 3.3, 0, 3, (3,)))):
        o.boite((0.7, y - 0.6, 0.5), (15.3, y, prof - 0.3), P_blanc, "h", D=2, cle=("tab", i), a=(etiq, {"D": 5})); q = produits(ge, g, None, v); o.boite((1.0, y, 1.6), (15.0, y + h, prof - 1.6), None, "", a=(q, {"D": 5}), h=(dessus_prod(ge), {"D": 3}), cle=("art", i))
    o.boite((0.7, 0, prof - 0.8), (15.3, 0.8, prof - 0.4), P_blanc, "a", D=2)


@meuble("rayonnage_boutique", (1, 1, 1), matiere="metal")
def rayonnage_boutique(o):
    with o.place(0, 0, 1.2): gondole(o)
    o.solide((0, 0, 1, 16, 16, 13))


@meuble("rayonnage_renverse", (1, 1, 1), matiere="metal")
def rayonnage_renverse(o):
    """Le même tombé en avant, le fond en l'air ; ses articles ont roulé devant."""
    with o.place(0.0, 0, -0.2, rx=84, ry=2, pivot=(8, 0, 0), sol=0): gondole(o, 9.6)
    def boite_(c, g): return nomme("bte%d" % g, lambda T: (T.fond(c), voile(T, 0.12, g), T.mettre(T.rect(0.25, T.h_ * 0.25, T.w - 0.25, T.h_ * 0.55), "#d9d2bc", 0.9), T.mettre(T.rect(0.5, T.h_ * 0.33, T.w - 0.5, T.h_ * 0.45), "#4a3a2c", 0.8)))
    for i, (x, z, a, w, h, p, c) in enumerate(((2.4, 20.6, 20, 2.6, 3.6, 1.4, "#a5402c"), (6.6, 19.0, -35, 2.6, 1.4, 3.4, "#c08a2c"), (13.6, 20.8, 48, 3.0, 2.0, 3.4, "#3f6b4d"), (10.2, 21.4, 8, 2.4, 1.3, 3.2, "#48647c"))):
        with o.place(x, 0, z, ry=a): o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), boite_(c, 2031 + i), "agdhr", D=4.5, cle=("bte", i))
    al = nomme("alu_r", avec(acier, "#a9adac", 2036)); co = nomme("conserve_r", lambda T: (T.fond("#4a7a86"), T.mettre(T.rect(0, 0.6, T.w, 1.5), "#d9d2bc", 0.9), [T.mettre(T.rect(0, y, T.w, y + 0.25), "#b6b9b8", 0.9) for y in (0, T.h_ - 0.25)]))
    for x, z, a in ((4.4, 22.4, 70), (8.4, 17.9, 15), (15.4, 18.4, -30)):
        with o.place(x, 0.85, z, ry=a, rz=90):
            with o.piece("conserve"): o.cylindre((0, -1.1, 0), (0, 1, 0), [(0.85, 2.2), (0.85, 0)], 7, co, D=5, haut=al, bas=al)
    o.solide((0, 0, 0, 16, 9.6, 16))


# ------------------------------------------------------------------------------------------------ laboratoire et zone contaminée
def chair_sp(T): T.fond("#6f8a72"); q = bruit3(T.P, 0.9, 2043, 4); T.c = mel(T.c, hexa("#5a4a52"), 0.55 * lisse(0.5, 0.75, q)); T.h += 0.3 * q; v = np.abs(bruit3(T.P, 0.7, 2044, 3) - 0.5); T.c = mel(T.c, hexa("#6a3a44"), 0.6 * lisse(0.02, 0.0, v)); T.g[:] = 0.35


def specimen(o, C):
    """Corps recroquevillé qui flotte : tête trop grosse, dos voûté, bras repliés."""
    chair = chair_sp
    def visage(T): chair(T); [T.mettre(np.hypot((T.s - T.w / 2 - s * T.w * 0.20) / 0.62, (T.t - T.h_ * 0.5) / 0.5) - 1, "#141012", 0.95, haut=-0.2, rond=0.3) for s in (-1, 1)]; T.mettre(T.trait(T.w * 0.38, T.h_ * 0.80, T.w * 0.62, T.h_ * 0.80, 0.18), "#2a1a1e", 0.9)
    x, y, z = C; debut = len(o.faces)
    with o.place(x, y, z, rz=6, rx=8):
        R_ = [(8.4, -0.3, 0.9, 0.8), (6.6, -0.9, 2.0, 1.4), (3.4, -1.4, 1.8, 1.6), (0.4, -0.6, 1.7, 1.5)]; A_ = [ovale(0, yy, zz, rx, rz, 6) for yy, zz, rx, rz in R_]; o.gaine(A_, chair, "torse", 3.5, ao=0.5); o.bouchon(A_[-1][::-1], chair, "bassin", 3)
        B_ = [ovale(0.1, 12.6, 0.7, 0.9, 1.0, 6), ovale(0.1, 11.6, 0.8, 1.9, 2.1, 6), ovale(0.1, 9.6, 0.9, 1.8, 2.0, 6), ovale(0, 8.0, 0.6, 0.8, 0.9, 6)]; n = len(o.faces); o.gaine(B_, chair, "tete", 4, ao=0.5); o.bouchon(B_[0], chair, "crane", 4)
        for f in o.faces[n:]:
            if f.n[2] > 0.85 and f.h > 1.4: f.peindre = visage; f.cle = (o.nom, "visage")
        for s in (-1, 1):
            tube(o, (s * 2.0, 6.4, -0.6), (s * 2.5, 3.6, 1.6), 0.55, chair, 4, 3, r1=0.45, cle="bras"); tube(o, (s * 2.5, 3.6, 1.6), (s * 0.7, 5.4, 3.0), 0.45, chair, 4, 3, "b", r1=0.3, cle="avantbras"); tube(o, (s * 1.0, 0.8, -0.4), (s * 1.7, 2.0, 3.0), 0.8, chair, 5, 3, r1=0.6, cle="cuisse"); tube(o, (s * 1.7, 2.0, 3.0), (s * 1.0, -2.6, 1.4), 0.6, chair, 5, 3, "b", r1=0.35, cle="jambe")
        fil(o, [(0, 2.6, 0.4), (1.2, 0.2, 2.2), (0.4, -3.6, 1.0), (0, -7.0, 0.2)], 0.22, avec(caoutchouc, "#2a2c2a"), 4, 3)
    for f in o.faces[debut:]: f.lumiere, f.ao = True, 0.15                # baigné par la lueur du liquide


def socle_cuve(o, y, haut):
    """Socle (ou coiffe) d'acier, voyants, boulons ; y : hauteur de sa face posée."""
    no = nomme("socle_cuve", lambda T: (fonte(T, "#3b4043", 2045, 0.12), T.mettre(np.abs(T.t - 0.6) - 0.10, "#17191a", 0.6), [T.vis(T.w * q, T.h_ - 0.9, 0.24, "#8a8f90") for q in (0.25, 0.75)] if T.h_ > 1.8 else None))
    def dessus(T): fonte(T, "#3b4043", 2045, 0.12); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.30)) - 0.14, "#17191a", 0.7); T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.16), "#8c2f26", 0.9, haut=0.2, rond=0.4)
    if haut: o.cylindre((8, y, 8), (0, 1, 0), [(5.6, 3.6), (6.9, 2.8), (6.9, 0)], 10, no, D=4, haut=dessus, bas=no, cle="coiffe")
    else: o.cylindre((8, 0, 8), (0, 1, 0), [(6.9, y), (6.9, 0.8), (7.3, 0)], 10, no, D=4, haut=no, cle="socle")


def armature(o, y0, y1):
    fe = nomme("montant_cuve", avec(acier, "#7b8284", 2046, "t", 0.3))
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; x, z = 8 + 6.5 * math.cos(a), 8 + 6.5 * math.sin(a); o.barre((x, y0, z), (x, y1, z), 0.8, 0.8, fe, "ahrb", haut=(math.cos(a), 0, math.sin(a)), D=3, cle="montant")


@meuble("cuve_specimen", (1, 2, 1), matiere="metal")
def cuve_specimen(o):
    """Cuve de deux cases : le liquide éclaire de l'intérieur (parois tournées vers le dedans), le verre n'a que des reflets : rien de transparent à trier."""
    socle_cuve(o, 4.2, False); socle_cuve(o, 28.2, True); armature(o, 4.0, 28.4); y0, y1 = 4.2, 28.2; N = 10
    def liquide(T): y = 32 - T.P[..., 1]; q = bruit3(T.P, (0.25, 0.10, 0.25), 2047, 3); T.c = mel(hexa("#8fd6b8"), hexa("#1f5a50"), np.clip((y - 4) / 26 + 0.45 * (q - 0.5), 0, 1)); T.g[:] = 1
    pt = lambda k, y, r: (8 + r * math.sin(2 * math.pi * (k - 0.5) / N), y, 8 + r * math.cos(2 * math.pi * (k - 0.5) / N))
    for k in range(N): o.plan([pt(k + 1, y1, 5.6), pt(k, y1, 5.6), pt(k, y0, 5.6), pt(k + 1, y0, 5.6)], liquide, "liquide", 1.5, lum=True, ao=0.0)
    def verre_(T):
        T.fond("#cfe6dd"); u = T.s / T.w; T.a = np.where((np.abs(u - 0.16) < 0.05) | (np.abs(u - 0.30) < 0.02) | (T.t < 0.25) | (T.t > T.h_ - 0.25) | (bruit3(T.P, 2.8, 2048, 2) > 0.84), 1.0, 0.0); a = np.random.default_rng(5)
        for _ in range(9): b = np.abs(T.disque(a.uniform(0.6, T.w - 0.6), a.uniform(2, T.h_ - 2), a.uniform(0.18, 0.4))) - 0.07; T.a = np.where(b < 0, 1.0, T.a)
        T.b += 0.4
    n = len(o.faces); o.cylindre((8, 4.2, 8), (0, 1, 0), [(5.9, 24.0), (5.9, 0)], N, verre_, D=4, cle="verre", ao=0.2); [ajouree(f) for f in o.faces[n:]]
    specimen(o, (8, 11.4, 7.6)); o.solide((1.4, 0, 1.4, 14.6, 32, 14.6))


@meuble("cuve_specimen_cassee", (1, 2, 1), matiere="metal")
def cuve_cassee(o):
    """La même, vide : verre éclaté, liquide répandu, câbles arrachés sous la coiffe."""
    socle_cuve(o, 4.2, False); socle_cuve(o, 28.2, True); armature(o, 4.0, 28.4)
    def tesson(T): T.fond("#c4dcd5"); a = np.random.default_rng(int(abs(T.P[0, 0, 0] * 31 + T.P[0, 0, 2] * 7)) + 1); x = np.array([0, 0.22, 0.4, 0.62, 0.8, 1.0]) * T.w; h = a.uniform(0.15, 1.0, 6) * T.h_; l = np.interp(T.s, x, h); T.a = np.where((T.h_ - T.t < l) & ((T.h_ - T.t > l - 0.35) | (np.abs((T.s + T.t) / 2.2 % 1 - 0.3) < 0.10) | (T.t > T.h_ - 0.3)), 1.0, 0.0); T.b += 0.4
    n = len(o.faces); o.cylindre((8, 4.2, 8), (0, 1, 0), [(5.9, 8.0), (5.9, 0)], 10, tesson, D=4, double=True, ao=0.2); [ajouree(f) for f in o.faces[n:]]
    for i, f in enumerate(o.faces[n:]): f.cle = (o.nom, ("tes", i))
    def flaque(T): T.c = mel(hexa("#5fae8a"), hexa("#2f6f5c"), bruit3(T.P, 0.5, 2051, 3)); r = np.hypot((T.s - T.w * 0.5) / (T.w * 0.5), (T.t - T.h_ * 0.54) / (T.h_ * 0.46)); q = bruit3(T.P, 0.45, 2052, 3); T.a = np.where(r + 0.7 * (q - 0.5) < 0.86, 1.0, 0.0); T.h += 0.2 * lisse(0.86, 0.7, r + 0.7 * (q - 0.5)); T.mettre(T.disque(T.w * 0.3, T.h_ * 0.7, 0.5), "#a8e0c4", 0.8); T.b += 0.3; T.g[:] = 0.4
    percee(o, sol(-2, -2, 18, 18, 0.1), flaque, None, 3, False, 0.0)
    for a, b in (((6.6, 28.2, 7.0), (6.0, 20.6, 6.4)), ((9.4, 28.2, 8.8), (10.2, 22.4, 9.6)), ((8.2, 28.2, 8.0), (8.0, 17.4, 8.4))): fil(o, [a, ((a[0] + b[0]) / 2 + 0.6, (a[1] + b[1]) / 2, a[2]), b], 0.24, avec(caoutchouc, "#2a2c2a"), 4, 3)
    def eclats(T):
        vide(T); T.c[:] = hexa("#cfe3dd"); a = np.random.default_rng(8)
        for x, y in a.uniform(1, 15, (13, 2)): T.a = np.where(T.poly([(x + a.uniform(-0.8, 0.8), y + a.uniform(-0.8, 0.8)) for _ in range(3)]) < 0, 1.0, T.a)
    percee(o, sol(0, 2, 16, 18, 0.2), eclats, None, 4, False, 0.0); o.solide((1.4, 0, 1.4, 14.6, 8, 14.6), (1.4, 28, 1.4, 14.6, 32, 14.6))


def P_nrbc(T): T.fond("#b8922f"); q = bruit3(T.P, (0.45, 0.22, 0.45), 2061, 4); T.h += 0.9 * q; T.c *= (0.84 + 0.30 * q)[..., None]; T.crasse(0.20, 2062, 0.6, 0.5, (0.24, 0.17, 0.08)); T.b += 0.12


@meuble("combinaison_nrbc", (1, 2, 1), matiere="tissu", sol=False)
def combinaison_nrbc(o):
    """Combinaison étanche pendue à sa patère : capuche à visière, masque et cartouche, gants et bottes de caoutchouc noir."""
    p = P_nrbc; no = nomme("caout_n", avec(caoutchouc, "#202325", 2063)); fe = nomme("patere_n", avec(acier, "#83898a", 2064))
    o.boite((6.6, 27.0, 0), (9.4, 30.6, 0.5), fe, "agdhb", D=3); o.barre((8, 29.6, 0.4), (8, 29.6, 3.4), 0.5, 0.5, fe, "ahrbd", D=3); o.barre((8, 27.2, 3.2), (8, 29.6, 3.2), 0.4, 0.4, fe, "ahrb", haut=(0, 0, 1), D=3)
    C = 3.6
    def torse(T): p(T); T.mettre(np.abs(T.P[..., 1] - 13.4) - 0.55, "#26292b", 0.95, haut=0.2)
    def devant(T): torse(T); T.mettre(np.abs(T.s - T.w * 0.5) - 0.32, "#8a6a1e", 0.9, haut=0.12); T.mettre(np.abs(T.s - T.w * 0.5) - 0.07, "#3a2c10", 0.9)
    A_ = [ovale(8, 24.4, C, 1.5, 1.4, 8, carre=0.3), ovale(8, 22.9, C, 3.9, 1.9, 8, carre=0.5), ovale(8, 18.0, C, 3.6, 2.1, 8, carre=0.5), ovale(8, 13.4, C, 3.1, 1.9, 8, carre=0.5), ovale(8, 10.6, C, 3.5, 2.2, 8, carre=0.5)]; n = len(o.faces); o.gaine(A_, torse, "torse", 4, ao=0.7)
    for f in o.faces[n:]:
        if f.n[2] > 0.9: f.peindre = devant
    for s in (-1, 1):
        J_ = [ovale(8 + s * 1.7, 11.4, C, 1.8, 2.0, 7, carre=0.3), ovale(8 + s * 1.9, 6.0, C + 0.2, 1.55, 1.7, 7, carre=0.2), ovale(8 + s * 2.0, 2.6, C + 0.2, 1.7, 1.8, 7, carre=0.2)]; o.gaine(J_, p, ("jambe", s), 4, ao=0.7)
        with o.place(8 + s * 2.1, 0, C - 0.2, ry=s * 12): o.coussin((-1.55, 0, -1.6), (1.55, 3.0, 3.0), no, 0.9, "agdr", D=4, cle="botte")
        B_ = [ovale(8 + s * 3.4, 23.0, C, 1.2, 1.4, 6), ovale(8 + s * 5.0, 17.6, C + 0.3, 1.25, 1.35, 6), ovale(8 + s * 5.5, 12.4, C + 0.8, 1.15, 1.2, 6)]; o.gaine(B_, p, ("bras", s), 4, ao=0.7); o.bouchon(B_[0], p, ("epaule", s), 3)
        G_ = [ovale(8 + s * 5.5, 12.6, C + 0.8, 1.35, 1.35, 6), ovale(8 + s * 5.6, 10.6, C + 0.9, 1.0, 1.1, 6), ovale(8 + s * 5.6, 8.6, C + 1.0, 0.5, 0.8, 6)]; o.gaine(G_, no, ("gant", s), 4, ao=0.7); o.bouchon(G_[-1][::-1], no, ("doigts", s), 3)
    # capuche penchée en avant, visière, masque
    with o.place(8, 23.4, C + 0.3, rx=16):
        H2 = [ovale(0, 5.6, 0, 1.2, 1.2, 8, carre=0.2), ovale(0, 4.7, 0.1, 2.5, 2.4, 8, carre=0.3), ovale(0, 2.2, 0.2, 2.7, 2.7, 8, carre=0.3), ovale(0, 0.0, 0, 2.0, 2.0, 8, carre=0.3)]; o.gaine(H2, p, "capuche", 4, ao=0.7); o.bouchon(H2[0], p, "calotte", 3)
        def visiere(T): plastique(T, "#1c2022", 2065, 0.3); d = T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.5); T.mettre(d, "#38474a", 1, haut=-0.12, rond=0.15); q = (T.s * 0.8 + T.t) / T.h_; T.c = mel(T.c, hexa("#a9c0c0"), 0.6 * T.m(d) * ((np.abs(q - 0.7) < 0.12) | (np.abs(q - 1.0) < 0.04)))
        ca = nomme("cartouche", avec(tole, "#4a5140", 2066, 0.4)); cf = nomme("cartouche_f", lambda T: (tole(T, "#4a5140", 2066, 0.4), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.5), "#17191a", 1), T.mettre(np.minimum(np.abs(T.s - T.w / 2), np.abs(T.t - T.h_ / 2)) - 0.07, "#6a7060", 0.8)))
        o.boite((-1.9, 1.8, 2.4), (1.9, 4.2, 3.0), no, "gdhb", D=4, a=(visiere, {"D": 5})); o.cylindre((0, 0.9, 2.4), (0, -0.25, 1), [(0.75, 1.9), (0.95, 1.4), (0.95, 0)], 7, ca, D=5, haut=cf)
    o.solide((1, 0, 0, 15, 16, 3))


@meuble("armoire_combinaisons", (1, 2, 1), matiere="metal")
def armoire_combinaisons(o):
    """Armoire de décontamination vitrée : trois combinaisons jaunes pendues, masques sur la tablette, bottes en bas."""
    p = nomme("armoire_c", avec(peinture, "#a7aca8", 2071, 0.18, 0.18)); x0, x1, z0, z1, h = 1.2, 14.8, 1.0, 12.0, 30.0; no = nomme("caout_n", avec(caoutchouc, "#202325", 2063))
    def flanc(T): p(T); persiennes(T, 3.2, 3.0, T.w - 3.2, 6.6, 0.85); persiennes(T, 3.2, T.h_ - 6.0, T.w - 3.2, T.h_ - 2.6, 0.85)
    o.boite((x0, 1.4, z0), (x1, h, z1), p, "", g=(flanc, {"D": 3}), d=(flanc, {"D": 3}), r=(p, {"D": 1.5}), h=(p, {"D": 3})); o.boite((x0 + 0.5, 0, z0 + 0.5), (x1 - 0.5, 1.4, z1 - 0.8), avec(uni("#25282a")), "agdr", D=2)
    dd = nomme("dedans_c", lambda T: (T.fond("#7f8583"), T.ombre_bord(0.35, 1.6))); X0, X1, Y0, Y1, Z0, Z1 = x0 + 0.6, x1 - 0.6, 2.4, h - 0.6, z0 + 0.6, z1 - 0.6
    o.plan(mur(X0, Y0, X1, Y1, Z0), dd, D=2); o.plan([(X0, Y1, Z1), (X0, Y1, Z0), (X0, Y0, Z0), (X0, Y0, Z1)], dd, "cotei", 2); o.plan([(X1, Y1, Z0), (X1, Y1, Z1), (X1, Y0, Z1), (X1, Y0, Z0)], dd, "cotei", 2); o.plan(sol(X0, Z0, X1, Z1, Y0), dd, D=2)
    o.boite((X0, 23.4, Z0), (X1, 24.0, Z1 - 0.8), dd, "ahb", D=2, cle="tablette"); o.barre((X0, 22.2, 6.2), (X1, 22.2, 6.2), 0.5, 0.5, avec(acier, "#9da2a3", 2072), "ahrb", D=2)
    def masque(T): plastique(T, "#26292b", 2073, 0.25); [T.mettre(T.disque(T.w / 2 + s * T.w * 0.24, T.h_ * 0.36, T.w * 0.17), "#7f9a9a", 1, haut=-0.1) for s in (-1, 1)]; T.mettre(T.disque(T.w / 2, T.h_ * 0.76, T.w * 0.18), "#5b6252", 1, haut=0.2, rond=0.3)
    for i, x in enumerate((4.2, 8.0, 11.8)):
        with o.place(x, 0, 6.2, ry=(8, -5, 10)[i]):
            with o.piece("combi"): A_ = [ovale(0, 22.0, 0, 0.5, 0.7, 6), ovale(0, 20.4, 0, 1.6, 2.7, 6, carre=0.4), ovale(0, 12.6, 0, 1.3, 2.4, 6, carre=0.4), ovale(0, 5.4, 0, 1.0, 1.9, 6, carre=0.4)]; o.gaine(A_, P_nrbc, D=3, ao=0.7); o.boite((-0.9, 2.4, -1.6), (0.9, 5.2, 2.2), no, "agdh", D=3)
        with o.place(x, 24.0, 6.6, ry=(12, -8, 5)[i]): o.coussin((-1.4, 0, -1.4), (1.4, 3.2, 1.4), no, 0.8, "gdra", D=3, cle="masque", a=masque)
    def porte(T):
        p(T); d = T.rect(1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.2); T.mettre(np.abs(d) - 0.16, "#1f2324", 1); carreau(T, 1.1, 1.1, T.w - 1.1, T.h_ - 1.1, 2074, 0.12, "#b4c6c6", 0.10, d + 0.12); m = T.rect(1.0, T.h_ * 0.50, T.w - 1.0, T.h_ * 0.50 + 1.7); T.a = np.where(m < 0, 1.0, T.a); T.c = np.where((m < 0)[..., None], hexa("#c09a2c"), T.c); k = (np.abs(((T.s + T.t) / 1.6) % 1 - 0.5) < 0.25) & (m < 0); T.c = np.where(k[..., None], hexa("#1f2224"), T.c)
    percee(o, mur(x0, 1.4, x1, h, z1), porte, None, 4, False, 0.5); o.boite((12.9, 13.4, z1), (13.6, 17.6, z1 + 0.6), avec(plastique, "#202325", 2075), "agdhb", D=4); o.solide((1, 0, 1, 15, 30, 12.4))


@meuble("sac_mortuaire", (1, 1, 1), matiere="tissu")
def sac_mortuaire(o):
    """Housse fermée : la forme d'un corps dessous, fermeture à glissière, poignées de sangle, étiquette."""
    def toile_(T): T.fond("#2b2e33"); q = bruit3(P3(T.P[..., 0] * 0.5, T.P[..., 1] * 0.7, T.P[..., 2] * 0.32), 1, 2081, 4); T.h += 1.1 * q; T.c *= (0.66 + 0.75 * q)[..., None]; T.grain(0.05, 5, 2082, 2); T.b += 0.18
    def haut_(T): toile_(T); x = T.P[..., 0]; T.mettre(np.abs(x - 8 - 0.5 * np.sin(T.P[..., 2] * 0.3)) - 0.30, "#141518", 0.95, haut=-0.12); T.mettre(np.where(((T.P[..., 2] * 2.2) % 1) < 0.5, np.abs(x - 8 - 0.5 * np.sin(T.P[..., 2] * 0.3)) - 0.13, 9), "#8f9290", 0.9)
    S_ = [(17.0, 2.4, 0.9), (15.4, 3.4, 3.0), (11.6, 3.0, 2.2), (6.0, 3.9, 2.6), (0.8, 4.4, 3.7), (-5.0, 4.8, 3.9), (-7.6, 2.8, 2.6), (-10.4, 2.6, 3.5), (-13.0, 1.8, 0.8)]                          # pieds, jambes, ventre, épaules, cou, tête
    A_ = [[(8 - w, 0.0, z), (8 - w * 0.92, h * 0.55, z), (8 - w * 0.40, h, z), (8 + w * 0.40, h, z), (8 + w * 0.92, h * 0.55, z), (8 + w, 0.0, z)] for z, w, h in S_]
    for i, (a, b) in enumerate(zip(A_[:-1], A_[1:])):
        for k in range(5): peau(o, [b[k], b[k + 1], a[k + 1], a[k]], haut_ if k == 2 else toile_, ("p", i, k))
    for A, q in ((A_[0], 1), (A_[-1], -1)): L = A[::q]; o.plan([L[1], L[4], L[5], L[0]], toile_, ("bout", q), 3, ao=0.6); o.plan([L[2], L[3], L[4], L[1]], toile_, ("bouth", q), 3, ao=0.6)
    sa = avec(tissu, "#8a8468", 2083, 0.1, 0.03, 0.2); an = nomme("poignee_m", lambda T: (sa(T), T.a.__imul__(~(T.rect(0.6, 0.0, T.w - 0.6, T.h_ - 0.55) < 0))))
    for s in (-1, 1):
        for z in (-3.6, 7.6): ajouree(o.plan([(8 + s * 4.75, 1.8, z - 1.8 * s), (8 + s * 4.75, 1.8, z + 1.8 * s), (8 + s * 6.2, 0.4, z + 1.2 * s), (8 + s * 6.2, 0.4, z - 1.2 * s)], an, "poignee", 4, double=True, ao=0.3))
    def eti(T): T.fond("#d9d2ba"); lignes(T, 0.3, 0.3, T.w - 0.3, T.h_ - 0.2, 0.42, "#3a3d42", 0.85, 2084, 0.18, 0); T.mettre(T.disque(0.4, T.h_ / 2, 0.16), "#2a2c2e", 1)
    with o.place(9.6, 0, 16.6, ry=20): o.plan([(-1.2, 1.7, -0.7), (1.2, 1.7, -0.7), (1.2, 0.6, 0.5), (-1.2, 0.6, 0.5)], eti, D=5, double=True)
    o.solide((3, 0, 0, 13, 4, 16))


@meuble("masque_gaz_au_sol", (1, 1, 1), matiere="tissu")
def masque_gaz_au_sol(o):
    """Masque à gaz abandonné : caoutchouc noir, deux oculaires ronds, cartouche verte, sangles étalées."""
    def no(T): caoutchouc(T, "#25282a", 2091); q = bruit3(T.P, 0.9, 2092, 3); T.h += 0.3 * q; T.c *= (0.8 + 0.4 * q)[..., None]
    with o.place(8, 0, 7.4, ry=14):
        S_ = [(0.0, 3.5, 4.0), (1.5, 3.3, 3.8), (2.7, 2.4, 2.9), (3.3, 1.1, 1.4)]; A_ = [ovale(0, y, 0, a, b, 8, carre=0.15) for y, a, b in S_[::-1]]; o.gaine(A_, no, "calotte", 4, ao=0.7); o.bouchon(A_[0], no, "dessus", 4)
        def oeil(T): plastique(T, "#17191a", 2093, 0.3); d = T.disque(T.w / 2, T.h_ / 2, T.w / 2 - 0.42); T.mettre(np.abs(d - 0.1) - 0.13, "#7f8485", 1, haut=0.1); T.mettre(d, "#4f6a66", 1); q = (T.s + T.t) / T.w; T.c = mel(T.c, hexa("#b9d0ca"), 0.7 * T.m(d) * ((np.abs(q - 0.8) < 0.10) | (np.abs(q - 1.05) < 0.04)))
        ba = nomme("bague_m", avec(plastique, "#17191a", 2094, 0.3))
        for s in (-1, 1):
            with o.place(s * 1.45, 2.35, 1.5, rx=38, rz=-s * 16): o.cylindre((0, 0, 0), (0, 1, 0), [(1.15, 0.7), (1.25, 0)], 8, ba, D=4, haut=oeil, cle="oeil")
        def ve(T): tole(T, "#565e48", 2095, 0.6); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.25, "#c0a040", 0.8)
        def fond_c(T): tole(T, "#4b523f", 2096, 0.5); r = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.where(r < T.w * 0.36, np.hypot((T.s / 0.55) % 1 - 0.5, (T.t / 0.55) % 1 - 0.5) - 0.25, 9), "#15170f", 0.95)
        o.cylindre((0, 1.6, 3.2), (0, 0.10, 1), [(1.0, 1.0), (1.2, 0)], 7, no, D=4, cle="groin"); o.cylindre((0, 1.7, 4.1), (0, 0.10, 1), [(1.55, 1.9), (1.55, 0)], 8, ve, D=4, haut=fond_c, bas=ve, cle="cart")
        def sangles(T): tissu(T, "#4a4636", 2097, 0.1, 0.03, 0.3); d = np.minimum(np.minimum(T.trait(0.4, 0.6, T.w / 2, T.h_, 0.9), T.trait(T.w - 0.6, 1.4, T.w / 2 + 0.6, T.h_, 0.9)), T.trait(T.w / 2, 0.3, T.w / 2, T.h_, 0.9)); T.a = np.where(d < 0, 1.0, 0.0)
        percee(o, sol(-4.4, -7.0, 4.4, -2.6, 0.15), sangles, None, 4, False, 0.2)
    o.solide((3.5, 0, 2, 12.5, 3.2, 14))


@meuble("microscope_labo", (1, 1, 1), matiere="metal")
def microscope_labo(o):
    """Microscope de laboratoire : socle, platine et lame, tourelle d'objectifs, oculaires inclinés, molettes."""
    bl = nomme("emaille", avec(peinture, "#b7bab4", 2101, 0.05, 0.12)); no = nomme("noir_mi", avec(plastique, "#23272a", 2102, 0.3)); ch = nomme("chrome_mi", avec(acier, "#a9adae", 2103))
    o.coussin((5.0, 0, 4.2), (11.0, 1.4, 11.4), bl, 0.5, "agdr", D=4.5); o.boite((6.7, 1.4, 4.4), (9.3, 9.6, 6.6), bl, "agdr", D=4.5, rond=0.3); o.boite((6.4, 9.0, 4.4), (9.6, 10.8, 9.4), bl, "agdrhb", D=4.5, rond=0.3)
    o.cylindre((8, 1.4, 8.8), (0, 1, 0), [(0.9, 0.7), (1.1, 0)], 7, no, D=5, haut=nomme("lampe_mi", lambda T: (plastique(T, "#23272a", 2102), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.6), "#e8dca0", 1))))
    def platine(T): no(T); T.mettre(T.rect(T.w / 2 - 1.8, T.h_ / 2 - 0.5, T.w / 2 + 1.8, T.h_ / 2 + 0.7), "#b9cfd0", 0.9); T.mettre(T.disque(T.w / 2, T.h_ / 2 + 0.1, 0.35), "#7a2f3a", 0.9); [T.mettre(T.rect(x, T.h_ / 2 - 0.9, x + 0.35, T.h_ / 2 + 1.0), "#a9adae", 1) for x in (1.0, T.w - 1.35)]
    o.boite((5.4, 4.6, 6.6), (10.6, 5.1, 10.8), no, "agdb", D=4.5, h=platine); [o.cylindre((8 + s * 1.3, 3.0, 5.5), (s, 0, 0), [(0.95, 1.1), (0.95, 0)], 8, no, D=4.5, haut=ch, cle="molette") for s in (-1, 1)]
    o.cylindre((8, 8.3, 8.4), (0, 1, 0), [(1.2, 0.7), (1.2, 0)], 8, ch, D=4, cle="tourelle"); [tube(o, (8 + a, 8.4, 8.4 + b), (8 + a * 1.9, y, 8.4 + b * 1.9), 0.36, ch, 6, 4.5, "b", cle=("obj", i)) for i, (a, b, y) in enumerate(((0.0, 0.25, 5.9), (0.6, -0.4, 6.7), (-0.6, -0.4, 6.7)))]
    for s in (-1, 1): tube(o, (8 + s * 0.75, 10.6, 7.6), (8 + s * 0.95, 13.4, 9.6), 0.55, no, 7, 4.5, "b", cle="oculaire")
    o.solide((5, 0, 4, 11, 13.6, 11.4))


# ------------------------------------------------------------------------------------------------ poste de commandement
@meuble("radio_militaire", (1, 1, 1), matiere="metal")
def radio_militaire(o):
    """Poste de radio de campagne : façade à cadrans et boutons, poignées, combiné posé dessus, antenne fouet."""
    ve = nomme("vert_r", avec(peinture, "#565d42", 2111, 0.25, 0.18)); no = nomme("noir_r", avec(plastique, "#1f2224", 2112, 0.25))
    def face(T):
        ve(T); T.mettre(np.abs(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.4, 0.2)) - 0.08, "#23271b", 0.7); d = T.rect(1.0, 1.0, 5.4, 3.0, 0.15); T.mettre(d, "#141a14", 1, haut=-0.1, rond=0.1); T.texte("47.25", 3.2, 2.0, 1.0, "#7fd07a", force=0.95); cadran(T, 7.6, 2.1, 0.95, 0.6)
        for i, x in enumerate((1.7, 3.6, 5.5, 7.8)): T.c *= (1 - 0.4 * lisse(1.0, 0.6, np.hypot(T.s - x - 0.15, T.t - 5.35)))[..., None]; T.mettre(T.disque(x, 5.1, 0.68), "#1f2224", 1, haut=0.35, rond=0.3); T.mettre(T.trait(x, 5.1, x + 0.4 * math.cos(i * 1.7), 5.1 + 0.4 * math.sin(i * 1.7), 0.14), "#d9d5c0", 0.9)
        for y in range(4): T.mettre(T.rect(1.0, 6.7 + 0.42 * y, 5.6, 6.9 + 0.42 * y), "#15180f", 0.9)
        voyant(T, 7.0, 7.4, 0.3, "#c23b26"); voyant(T, 8.3, 7.4, 0.3, "#58b060"); [T.vis(x, y, 0.2, "#8f9180") for x in (0.75, T.w - 0.75) for y in (0.75, T.h_ - 0.75)]
    o.boite((3.0, 0.4, 4.0), (13.0, 9.4, 10.6), ve, "gdhr", D=4, a=(face, {"D": 6}), rond=0.2); o.boite((3.6, 0, 4.6), (12.4, 0.4, 10.0), no, "agdr", D=2)
    for x in (3.4, 12.0): o.boite((x, 3.0, 10.6), (x + 0.6, 7.0, 11.4), no, "agdhb", D=4, cle="poignee")
    with o.place(8.6, 9.4, 7.2, ry=-14): o.boite((-3.0, 0.5, -0.55), (3.0, 1.3, 0.55), no, "aghdr", D=4); [o.boite((x, 0, -0.75), (x + 1.4, 1.5, 0.75), no, "agdhr", D=4, cle="ecouteur") for x in (-3.4, 2.0)]
    fil(o, [(12.0, 9.7, 7.8), (13.6, 8.0, 8.8), (13.4, 4.6, 10.2), (12.6, 2.4, 10.8)], 0.22, no, 4, 3); o.cylindre((4.2, 9.4, 5.2), (0, 1, 0), [(0.4, 1.2), (0.7, 0)], 6, no, D=4, haut=no); tube(o, (4.2, 10.4, 5.2), (4.5, 16.0, 5.2), 0.16, no, 4, 3, "b"); o.solide((3, 0, 4, 13, 9.4, 11.2))


@meuble("carte_murale_tactique", (1, 1, 1), matiere="bois", sol=False)
def carte_murale(o):
    """Carte d'état-major punaisée sur un panneau : relief, quadrillage, flèches au crayon gras, zone entourée."""
    bo = bois_n("#6b4c30", "#442d1b", 2121, "s", 0.4)
    def carte(T):
        q = bruit3(P3(T.s * 0.16, T.t * 0.16, 3), 1, 2122, 4); T.c = mel(hexa("#c6c39a"), hexa("#9fae84"), lisse(0.38, 0.62, q)); T.c = mel(T.c, hexa("#8fb0b8"), lisse(0.335, 0.325, q)); T.mettre(np.abs((q * 9) % 1 - 0.5) * 0.9 - 0.06, "#8a7a4e", 0.45)
        for i in range(1, 6): T.mettre(np.abs(T.s - T.w * i / 6) - 0.035, "#5d6b70", 0.45)
        for i in range(1, 5): T.mettre(np.abs(T.t - T.h_ * i / 5) - 0.035, "#5d6b70", 0.45)
        L = [(0.5, 8.4), (3.2, 7.4), (5.6, 8.0), (8.4, 5.6), (11.0, 5.2), (13.4, 2.6)]; [T.mettre(T.trait(*a, *b, 0.18), "#8a4a34", 0.85) for a, b in zip(L[:-1], L[1:])]
        for x, y in ((3.2, 7.4), (8.4, 5.6), (11.0, 5.2)): a = np.random.default_rng(int(x * 9)); [T.mettre(T.rect(x + u, y + v, x + u + 0.4, y + v + 0.3), "#4a4038", 0.85) for u, v in a.uniform(-1.0, 0.8, (6, 2))]
        T.mettre(np.abs(np.hypot((T.s - 4.4) / 1.35, (T.t - 3.4)) - 1.6) - 0.13, "#9c2f26", 0.9); T.mettre(T.trait(12.0, 9.8, 8.6, 7.6, 0.34), "#9c2f26", 0.9); T.mettre(T.poly([(7.9, 7.15), (9.2, 7.3), (8.6, 8.35)]), "#9c2f26", 0.9); T.mettre(np.abs(T.rect(9.6, 7.9, 12.6, 10.4)) - 0.10, "#2f4d6b", 0.85); T.mettre(np.minimum(T.trait(9.9, 1.4, 11.0, 2.5, 0.22), T.trait(11.0, 1.4, 9.9, 2.5, 0.22)), "#2f4d6b", 0.9)
        T.mettre(np.minimum(np.abs(T.s - T.w * 0.5), np.abs(T.t - T.h_ * 0.5)) - 0.05, "#6f6a4c", 0.5); T.c = mel(T.c, hexa("#a88f5c"), 0.25 * bruit3(T.P, 0.6, 2123, 3)); T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3)) - 0.06, "#4a4a3c", 0.7)
    o.boite((0.6, 1.6, 0), (15.4, 14.4, 0.7), bo, "agdhb", D=3.5, rond=0.2); o.plan(mur(1.3, 2.2, 14.7, 13.8, 0.78), carte, D=6); pu = lambda c, i: nomme("punaise%d" % i, avec(uni(c)))
    for i, (x, y) in enumerate(((1.8, 13.3), (14.2, 13.3), (1.8, 2.7), (14.2, 2.7), (5.7, 10.4), (12.2, 8.6))): o.boite((x - 0.28, y - 0.28, 0.78), (x + 0.28, y + 0.28, 1.35), pu("#a9adac" if i < 4 else "#9c2f26", int(i > 3)), "agdh" if i > 3 else "ah", D=3, cle=("pun", i > 3))
    o.solide((0.6, 1.6, 0, 15.4, 14.4, 1.5))


def ardoise(T, g=2131):
    """Tableau noir : traces de chiffon, poussière de craie."""
    T.fond("#2c3a33"); q = bruit3(P3(T.s * 0.35, T.t * 0.9, 2), 1, g, 4); T.c = mel(T.c, hexa("#8d968c"), 0.30 * lisse(0.45, 0.85, q)); T.c = mel(T.c, hexa("#a9aea2"), 0.25 * lisse(T.h_ - 2.2, T.h_, T.t)); T.grain(0.04, 6, g + 1, 2)


def craie(T, pts, ep=0.24, force=0.85, coul="#dfe0d6"):
    k = np.min([T.trait(*a, *b) for a, b in zip(pts[:-1], pts[1:])], 0) - ep / 2; T.c = mel(T.c, hexa(coul), np.clip(force * T.m(k, 0.8) * (0.55 + 0.6 * bruit3(T.P, 4.0, 2133, 2)), 0, 1))


@meuble("tableau_compteur_jours", (1, 1, 1), matiere="bois", sol=False)
def tableau_compteur(o):
    """Ardoise où l'on compte les jours : bâtons barrés par cinq, les derniers tremblent."""
    bo = bois_n("#8a6a44", "#5b4229", 2134, "s", 0.45)
    def face(T):
        ardoise(T); a = np.random.default_rng(4)
        for i in range(8):
            x, y = 1.0 + 3.15 * (i % 4), 1.3 + 4.5 * (i // 4); n = 4 if i < 7 else 3
            for k in range(n): u = x + 0.55 * k; craie(T, [(u + a.uniform(-0.1, 0.1), y), (u + a.uniform(-0.12, 0.12), y + 2.7)])
            if n == 4: craie(T, [(x - 0.35, y + 2.2), (x + 2.0, y + 0.5)])
        T.texte("JOURS", T.w * 0.30, T.h_ - 0.95, 0.85, "#c9cbbf", force=0.55)
    o.boite((0.5, 2.0, 0), (15.5, 14.5, 0.9), bo, "agdhb", D=3.5, rond=0.2); o.plan(mur(1.4, 2.9, 14.6, 13.6, 0.95), face, D=5); o.boite((2.4, 2.0, 0.9), (13.6, 2.4, 2.0), bo, "aghdb", D=3); o.boite((4.2, 2.4, 1.1), (6.6, 2.75, 1.5), avec(uni("#dcdccf")), "agdh", D=4); o.boite((9.6, 2.4, 1.0), (11.8, 3.2, 1.8), avec(tissu, "#4a4a46", 2135), "agdh", D=4); o.solide((0.5, 2, 0, 15.5, 14.5, 2))


@meuble("tableau_ecole", (1, 1, 1), matiere="bois", sol=False)
def tableau_ecole(o):
    """Tableau noir d'école : une addition, un triangle, des mots à demi effacés ; craies et brosse sur la tablette."""
    bo = bois_n("#7e5a38", "#523820", 2136, "s", 0.45)
    def face(T):
        ardoise(T, 2137); T.texte("27", 3.6, 2.0, 1.25, "#d6d8cc", force=0.7); T.texte("+ 48", 2.9, 4.0, 1.25, "#d6d8cc", force=0.7); craie(T, [(1.0, 5.2), (5.0, 5.2)]); T.texte("75", 3.6, 6.6, 1.25, "#d6d8cc", force=0.7)
        craie(T, [(8.0, 6.8), (12.6, 6.8), (9.6, 2.6), (8.0, 6.8)]); craie(T, [(9.6, 2.6), (9.6, 6.8)], 0.16, 0.6); lignes(T, 7.2, 8.0, 13.2, 10.2, 0.95, "#b9bdb0", 0.45, 2138, 0.3, 0)
        k = T.rect(1.0, 8.0, 6.0, 9.8, 0.6); T.c = mel(T.c, hexa("#7f8a80"), 0.45 * lisse(0.4, -0.6, k))
    o.boite((0, 2.8, 0), (16, 15.6, 0.9), bo, "agdhb", D=3.5, rond=0.2); o.plan(mur(0.9, 3.7, 15.1, 14.7, 0.95), face, D=5); o.boite((0.6, 2.4, 0.9), (15.4, 2.9, 2.6), bo, "aghdb", D=3); cr = avec(uni("#e0e0d4")); [o.boite((x, 2.9, z), (x + 1.7, 3.25, z + 0.4), cr, "agdh", D=4, cle="craie") for x, z in ((3.0, 1.3), (5.4, 1.8))]
    o.boite((10.2, 2.9, 1.1), (12.8, 3.5, 2.2), avec(tissu, "#5a5146", 2139), "agd", D=4, h=bo); o.solide((0, 2.2, 0, 16, 15.6, 2.8))


# ------------------------------------------------------------------------------------------------ panneaux de danger, porte arrachée
def trefle(T, cx, cy, r, noir="#1b1c1a"):
    """Symbole de la radioactivité."""
    x, y = T.s - cx, T.t - cy; d = np.hypot(x, y); a = (np.arctan2(y, x) / (2 * math.pi) * 3 + 0.25) % 1; T.mettre(np.maximum(np.maximum(d - r, r * 0.30 - d), (np.abs(a - 0.5) - 0.25) * d * 2.09), noir, 0.95); T.mettre(T.disque(cx, cy, r * 0.20), noir, 0.95)


def plaque_danger(T, g, texte="DANGER"):
    tole(T, "#c19a2e", g, 0.3, sale=0.12); T.mettre(np.abs(T.rect(0.45, 0.45, T.w - 0.45, T.h_ - 0.45, 0.4)) - 0.16, "#1b1c1a", 0.95); trefle(T, T.w / 2, T.h_ * 0.42, T.w * 0.27); T.mettre(T.rect(0.8, T.h_ * 0.74, T.w - 0.8, T.h_ - 0.9), "#1b1c1a", 0.95); T.texte(texte, T.w / 2, T.h_ * 0.825, 1.25, "#d3b04a", force=0.95); [T.vis(x, y, 0.26, "#a9aaa2") for x in (1.05, T.w - 1.05) for y in (1.05, T.h_ - 1.05)]
    e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); q = bruit3(T.P, 1.1, g + 1, 4); T.c = mel(T.c, hexa("#7a4526") * (0.75 + 0.5 * bruit3(T.P, 2.6, g + 2, 2))[..., None], 0.85 * lisse(0.0, 0.06, 0.42 * np.exp(-e / 0.45) + 0.35 * (q - 0.5) - 0.13)); coulures(T, [(x, y + 0.3) for x in (1.05, T.w - 1.05) for y in (1.05, T.h_ - 1.05)], "#8a4f2c", 0.5, 0.22, 2.2, g)


@meuble("panneau_danger", (1, 1, 1), matiere="metal", sol=False)
def panneau_danger(o): o.boite((2, 2, 0.2), (14, 14, 0.8), nomme("tranche_p", avec(tole, "#8f7430", 2141, 0.5)), "gdhb", D=3, a=(lambda T: plaque_danger(T, 2142), {"D": 5})); o.solide((2, 2, 0, 14, 14, 1))


@meuble("panneau_radiation", (1, 1, 1), matiere="metal")
def panneau_radiation(o):
    """Le même, sur son poteau planté (le pied descend dans la case du dessous)."""
    fe = nomme("poteau_r", avec(peinture, "#6d7370", 2143, 0.6, 0.25)); tube(o, (8, -16, 7), (8, 18.8, 7), 0.75, fe, 6, 3, "b"); o.boite((0.6, 4.6, 7.8), (15.4, 19.4, 8.4), nomme("tranche_p", avec(tole, "#8f7430", 2141, 0.5)), "gdhb", D=3, a=(lambda T: plaque_danger(T, 2144, "ZONE"), {"D": 5}), r=(fe, {"D": 2})); [o.boite((6.9, y, 6.0), (9.1, y + 0.9, 7.9), fe, "gdhbr", D=3, cle="collier") for y in (7.4, 15.6)]; o.solide((0, 0, 6, 16, 20, 9))


@meuble("porte_au_sol", (1, 1, 1), matiere="metal")
def porte_au_sol(o):
    """Porte de service arrachée, à plat : tôle pliée, hublot vide, traces de coups."""
    def face(T):
        T.t = T.t * 32 / T.h_; T.w, T.h_, T.dec = 16.0, 32.0, 0; peinture(T, "#5d6f79", 2151, 0.45, 0.25); creux(T, 1.3, 1.3, 14.7, 30.7, 0.12, 0.35); rouille(T, 0.8, 2152, 0.9, 0.63); q = T.rect(3.6, 4.0, 12.4, 9.4, 0.3); T.mettre(q, "#15181a", 1); T.mettre(np.abs(q) - 0.25, "#7f8688", 1); T.mettre(T.trait(4.0, 20, 12, 23, 0.3), "#33414a", 0.8); rosace(T, 2.6, 16.8, 1.5, 4.4, "#7f8688")
    with o.place(8, 0.2, 8, ry=11, rx=1.5): o.boite((-8, 0, -8.6), (8, 1.3, 8.6), avec(peinture, "#556670", 2153, 0.6), "agdr", D=3, h=(face, {"D": 4}))
    o.solide((0, 0, 0, 16, 2, 16))


# ------------------------------------------------------------------------------------------------ fauteuil, vanne
@meuble("fauteuil_renverse", (1, 1, 1), matiere="tissu")
def fauteuil_renverse(o):
    """Fauteuil de bureau en cuir, tombé sur le dossier : piètement à cinq branches en l'air, roulettes."""
    def cu(T): T.fond("#6d4630"); voile(T, 0.2, 2161, 0.3); T.h += 0.5 * bruit3(T.P, 0.45, 2162, 3); T.usure("#8a6a4c", 0.5, 0.35, 2163, 1.0); T.b += 0.14
    no = nomme("noir_fa", avec(plastique, "#25282a", 2164, 0.25, 0.4)); ch = nomme("chrome_fa", avec(acier, "#8f9496", 2165))
    def capiton(T): cu(T); [T.mettre(np.abs(T.t - T.h_ * q) - 0.10, "#1d120c", 0.7, haut=-0.45, rond=0.35) for q in (0.27, 0.52, 0.77)]; [T.mettre(T.disque(T.w * x, T.h_ * y, 0.24), "#20140d", 0.9) for x in (0.3, 0.7) for y in (0.27, 0.52, 0.77)]
    with o.place(8, 0.2, 3.6, rx=-90, ry=180):
        # debout dans son repère : l'assise en y = 0, le dossier vers le haut, l'avant en z, les roulettes en y = -8 ; puis couché
        o.coussin((-5.0, 0, 0.4), (5.0, 2.6, 9.4), cu, 0.8, "agdr", D=4); o.plan([(-5.0, 0, 9.4), (5.0, 0, 9.4), (5.0, 0, 0.4), (-5.0, 0, 0.4)], no, D=2)
        o.boite((-4.6, 1.4, 0.0), (4.6, 12.0, 2.4), None, "", a=(capiton, {"D": 4}), r=(cu, {"D": 3}), g=(cu, {"D": 3}), d=(cu, {"D": 3}), h=(cu, {"D": 3}), rond=0.5)
        for s in (-1, 1): o.boite((s * 6.3 - 0.8, 5.0, 1.6), (s * 6.3 + 0.8, 6.0, 8.6), no, "agdhbr", D=3.5, cle="accoudoir", rond=0.25); o.boite((s * 6.0 - 0.35, 0.8, 4.4), (s * 6.0 + 0.35, 5.0, 5.8), no, "agdr", D=3, cle="support")
        tube(o, (0, 0.2, 4.8), (0, -5.0, 4.8), 0.8, ch, 7, 4)
        for k in range(5):
            a = 2 * math.pi * k / 5 + 0.3; p1 = (5.6 * math.sin(a), -6.2, 4.8 + 5.6 * math.cos(a)); o.barre((0, -5.2, 4.8), p1, 1.0, 0.8, no, "ahrb", D=3.5, cle="branche"); o.boite((p1[0] - 0.55, -7.9, p1[2] - 0.55), (p1[0] + 0.55, -6.3, p1[2] + 0.55), no, "agdrb", D=3.5, cle="roulette")
    o.solide((1.2, 0, 0, 14.8, 12, 15))


@meuble("vanne", (1, 1, 1), matiere="metal")
def vanne(o):
    """Volant de vanne à plat sur sa tige : jante rouge écaillée, trois rayons, presse-étoupe boulonné."""
    ro = nomme("rouge_v", avec(peinture, "#92322a", 2171, 0.5, 0.2)); fo = nomme("fonte_v", avec(fonte, "#4b5052", 2172, 0.3)); ac = nomme("tige_v", avec(acier, "#8a8f90", 2173, "t"))
    bride(o, (8, 0, 8), (0, 1, 0), 3.4, 1.1, fo, 10, 4, "h", 6); o.cylindre((8, 1.1, 8), (0, 1, 0), [(1.1, 1.4), (1.7, 0.8), (1.7, 0)], 8, fo, D=4, haut=fo); tube(o, (8, 2.4, 8), (8, 5.9, 8), 0.45, ac, 6, 4, "b"); volant(o, (8, 4.5, 8), 5.9, ro, 12, 1.1, 3, (0, 1, 0)); o.solide((1.5, 0, 1.5, 14.5, 6, 14.5))


# ------------------------------------------------------------------------------------------------ grand froid
@meuble("caisse_materiel_polaire", (1, 1, 1), matiere="metal")
def caisse_polaire(o):
    """Caisse d'expédition en polymère orangé, usée et givrée ; un coffret kaki sanglé dessus."""
    def or_(T): plastique(T, "#b5622f", 2181, 0.2, 0.4); T.crasse(0.10, 2182, 0.5, 0.5)
    no = nomme("noir_c", avec(plastique, "#23272a", 2183, 0.25)); ka = nomme("kaki_c", avec(peinture, "#5a6248", 2184, 0.25, 0.2))
    def nervures(T): or_(T); [T.mettre(np.abs(T.s - T.w * q) - 0.55, None, 1, haut=0.12, rond=0.25) for q in (0.16, 0.38, 0.62, 0.84)]; T.mettre(np.abs(T.t - 1.9) - 0.10, "#2a1a10", 0.8, haut=-0.15)
    def avant(T): nervures(T); d = T.rect(T.w * 0.42, 3.1, T.w * 0.58 + 2.4, 6.2, 0.1); T.mettre(d, "#d3cdb8", 1); T.texte("POLE 4", T.w * 0.42 + 2.3, 4.1, 0.95, "#8c2f26", force=0.9); lignes(T, T.w * 0.44, 4.9, T.w * 0.70, 6.0, 0.5, "#3a3d42", 0.8, 5, 0.2, 0)
    def dessus(T): or_(T); T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.4)) - 0.2, None, 1, haut=0.25, rond=0.2); g = lisse(0.52, 0.62, bruit3(T.P, 0.5, 2185, 4) + 0.14 * lisse(2.4, 0, np.minimum(np.minimum(T.s, T.w - T.s), T.t))); T.c = mel(T.c, hexa("#dbe5ea"), g); T.h += 0.4 * g
    o.boite((0.8, 0, 2.8), (15.2, 7.8, 13.2), nervures, "gdr", D=4, a=(avant, {"D": 5}), h=(dessus, {"D": 4}), rond=0.35, cle="caisse"); lo = nomme("loquet_c", lambda T: (no(T), T.mettre(T.rect(0.3, 0.4, T.w - 0.3, T.h_ * 0.55, 0.1), "#4a5054", 1, haut=0.15) if T.w > 1 else None))
    for x in (3.0, 11.6): o.boite((x, 4.9, 13.2), (x + 1.4, 7.2, 13.7), lo, "agdhb", D=4, cle="loquet")
    for x, q in ((0.3, "agrhb"), (15.2, "adrhb")): o.boite((x, 4.2, 6.2), (x + 0.5, 5.2, 9.8), no, q, D=3, cle="anse")
    with o.place(8.6, 7.8, 7.4, ry=-7):
        def coffret(T): ka(T); T.mettre(np.abs(T.t - 1.6) - 0.09, "#23271b", 0.8, haut=-0.12); [T.mettre(np.abs(T.s - T.w * q) - 0.5, "#8a8468", 0.95, haut=0.15, rond=0.1) for q in (0.24, 0.76)]
        def coffret_h(T): ka(T); [T.mettre(np.abs(T.s - T.w * q) - 0.5, "#8a8468", 0.95, haut=0.15, rond=0.1) for q in (0.24, 0.76)]; g = lisse(0.58, 0.66, bruit3(T.P, 0.6, 2186, 4)); T.c = mel(T.c, hexa("#dbe5ea"), g)
        o.boite((-4.8, 0, -3.2), (4.8, 4.8, 3.2), ka, "gdr", D=3.5, a=(coffret, {"D": 4}), h=(coffret_h, {"D": 4}), rond=0.25); o.boite((-1.8, 4.8, -0.4), (1.8, 5.7, 0.4), no, "agdhr", D=3.5)
    o.solide((0.8, 0, 2.8, 15.2, 7.8, 13.4), (3.6, 7.8, 4, 13.6, 13.5, 11))


@meuble("poele_a_bois_arctique", (1, 2, 1), matiere="metal", lumiere=7)
def poele(o):
    """Poêle de fonte : porte vitrée où rougeoie le feu, tiroir à cendres, plaque et bouilloire, tuyau à clef qui monte au plafond."""
    fo = nomme("fonte_po", avec(fonte, "#454e56", 2191, 0.06)); la = nomme("laiton_po", avec(acier, "#94763d", 2193))
    for x in (3.4, 11.0):
        for z in (3.4, 10.4): o.boite((x, 0, z), (x + 1.6, 2.4, z + 1.6), fo, "agdr", D=3, cle="pied")
    def flanc(T): fo(T); T.mettre(np.abs(T.rect(1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.3)) - 0.14, None, 1, haut=0.25, rond=0.12); T.mettre(np.abs(np.hypot((T.s - T.w / 2) / 1.3, T.t - T.h_ / 2) - 1.8) - 0.16, None, 1, haut=0.22, rond=0.12)
    o.boite((3.0, 2.4, 3.0), (13.0, 11.6, 12.6), fo, "", g=(flanc, {"D": 4}), d=(flanc, {"D": 4}), r=(fo, {"D": 2}), a=(fo, {"D": 4}), b=(fo, {"D": 1.5}), cle="corps")
    def plaque_(T): fo(T); T.mettre(np.abs(T.disque(T.w * 0.70, T.h_ * 0.55, 2.3)) - 0.10, "#131416", 0.9, haut=-0.12); T.mettre(np.abs(T.disque(T.w * 0.70, T.h_ * 0.55, 1.1)) - 0.10, "#131416", 0.9, haut=-0.12); T.usure("#6d7274", 0.5, 0.15, 2194, 1.2)
    o.boite((2.6, 11.6, 2.6), (13.4, 12.4, 13.6), fo, "agdr", D=4, h=(plaque_, {"D": 4}), b=(fo, {"D": 1.5}), rond=0.2)
    def porte(T):
        fo(T); d = T.rect(1.2, 1.2, T.w - 1.2, T.h_ - 1.2, 0.8); T.mettre(np.abs(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.4, 0.5)) - 0.12, None, 1, haut=0.2, rond=0.1); q = bruit3(P3(T.s * 0.9, T.t * 0.55, 1), 1, 2195, 4) + 0.35 * (T.t / T.h_) - 0.10; f = mel(mel(hexa("#5a1408"), hexa("#e0601c"), lisse(0.35, 0.62, q)), hexa("#ffd878"), lisse(0.62, 0.85, q)); k = T.m(d); T.c = T.c * (1 - k[..., None]) + f * k[..., None]; T.g = np.maximum(T.g, k); T.mettre(np.maximum(np.abs(T.t - T.h_ / 2) - 0.14, d), "#1b1c1e", 1); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.14, d), "#1b1c1e", 1)
    o.boite((4.4, 5.2, 12.6), (11.6, 10.8, 13.1), fo, "gdhb", D=3.5, a=(porte, {"D": 5, "lum": True})); o.boite((5.0, 2.9, 12.6), (11.0, 4.6, 13.0), nomme("tiroir_po", lambda T: (fo(T), T.mettre(np.abs(T.rect(0.2, 0.2, T.w - 0.2, T.h_ - 0.2)) - 0.06, "#131416", 0.7) if T.w > 1 else None)), "agdhb", D=4); [o.boite(a, b, la, "agdhb", D=4, cle="bouton") for a, b in (((7.4, 3.5, 13.0), (8.6, 4.0, 13.6)), ((11.0, 7.4, 13.1), (11.5, 9.0, 13.9)))]
    def tu(T): fonte(T, "#474b4e", 2196, 0.2); T.mettre(np.abs((T.P[..., 1] % 8) - 4) - 0.18, "#26292b", 0.7, haut=0.2)
    o.cylindre((8, 12.4, 5.6), (0, 1, 0), [(1.6, 19.6), (1.6, 0.8), (2.0, 0.6), (2.0, 0)], 8, tu, D=3, cle="tuyau"); o.barre((9.5, 18.0, 5.6), (11.0, 18.0, 5.6), 0.3, 0.3, la, "ahrb", D=3); o.boite((10.8, 17.4, 5.3), (11.2, 18.6, 5.9), la, "agdhbr", D=3)
    em = nomme("email_po", avec(peinture, "#6d8590", 2197, 0.25, 0.15))
    def anse_b(T): caoutchouc(T, "#23262a", 2198); T.a = np.where(np.abs(np.hypot((T.s - T.w / 2) / 1.0, (T.t - T.h_) / 1.25) - 1.1) < 0.17, 1.0, 0.0)
    with o.place(10.4, 12.4, 9.4, ry=30): o.cylindre((0, 0, 0), (0, 1, 0), [(0.5, 2.5), (1.3, 2.1), (1.7, 0.9), (1.6, 0)], 8, em, D=4, haut=em, cle="bouilloire"); tube(o, (1.4, 0.9, 0), (2.6, 2.1, 0), 0.32, em, 4, 4, "b", r1=0.22); percee(o, mur(-1.4, 2.0, 1.4, 3.7, 0), anse_b, None, 5)
    o.solide((2.5, 0, 2.5, 13.5, 12.4, 13.6), (6, 12.4, 3.6, 10, 32, 7.6))


@meuble("skis_croises", (1, 1, 1), matiere="bois", sol=False)
def skis_croises(o):
    """Vieux skis de bois croisés au mur, fixations de cuir, deux bâtons."""
    b = bois_n("#a8814e", "#74522d", 2201, "t", 0.5); cu = nomme("cuir_sk", avec(tissu, "#4a3524", 2202)); fe = nomme("acier_sk", avec(acier, "#8a8f90", 2203))
    def dessus(T): b(T); T.mettre(np.abs(T.s - T.w / 2) - 0.12, "#5a3c20", 0.5, haut=-0.12); [T.mettre(np.abs(T.t - q) - 0.28, "#8c2f26", 0.85) for q in (3.0, 4.0)]
    def rondelle(T): cu(T); T.a = np.where(np.abs(np.hypot((T.s - T.w / 2) / 1.0, (T.t - T.h_ / 2) / 0.7) - 0.82) < 0.2, 1.0, 0.0)
    for i, (a, z) in enumerate(((19, 1.0), (-19, 1.9))):
        with o.place(8, 8, z, rz=a):
            o.boite((-0.95, -9.4, 0), (0.95, 7.2, 0.45), b, "gd", D=4, a=(dessus, {"D": 4}), b=(b, {"D": 3}), cle="ski"); P = [(7.2, 0.45), (8.6, 0.85), (9.5, 1.6)]
            for (y0, z0), (y1, z1) in zip(P[:-1], P[1:]): w0, w1 = (0.95, 0.8) if y0 < 8 else (0.8, 0.3); o.plan([(-w1, y1, z1), (w1, y1, z1), (w0, y0, z0), (-w0, y0, z0)], b, ("spatule", y0), 4, double=True)
            o.boite((-1.05, -1.6, 0.45), (1.05, 0.4, 1.0), cu, "agdhb", D=4, cle="fixation")
    for s in (-1, 1):
        with o.place(8 + s * 0.4, 8, 0.6, rz=s * 33): tube(o, (0, -8.6, 0), (0, 8.0, 0), 0.24, fe, 4, 3, "b", cle="baton"); o.boite((-0.35, 6.4, -0.35), (0.35, 8.4, 0.35), cu, "agdh", D=4, cle="poignee"); percee(o, [(-1.1, -7.2, -0.5), (1.1, -7.2, -0.5), (1.1, -7.2, 0.9), (-1.1, -7.2, 0.9)], rondelle, "rondelle", 5)
    o.solide((3.4, 0, 0.6, 12.6, 16, 3.6))


@meuble("barque_buche", (1, 1, 1), matiere="bois")
def barque_buche(o):
    """Pirogue creusée dans un tronc : bords taillés à l'herminette, deux planches pour s'asseoir, une pagaie."""
    def de(T): bois(T, "#7a6244", "#4a3826", 2211, "s", 0, 0.75, 0.5); T.h += 0.5 * bruit3(T.P, (0.7, 0.7, 0.25), 2212, 3); T.crasse(0.3, 2213, 0.4, 0.8, (0.13, 0.12, 0.08))
    def di(T): bois(T, "#a3825a", "#6f5436", 2214, "s", 0, 0.65, 0.3); T.h += 0.5 * bruit3(T.P, (0.9, 0.9, 0.5), 2215, 2); T.crasse(0.2, 2216, 0.5, 0.6)
    Z = [(-8.0, 1.2, 8.4, 4.2), (-4.0, 4.6, 7.4, 1.2), (3.0, 6.4, 7.0, 0.2), (12.0, 6.6, 7.0, 0.2), (20.0, 5.0, 7.6, 1.0), (27.0, 1.4, 9.2, 4.6)]                                       # z, demi-largeur, bord, fond
    E_ = lambda z, w, h, b: [(8 - w, h, z), (8 - w * 0.98, h * 0.45 + b * 0.55, z), (8 - w * 0.55, b, z), (8 + w * 0.55, b, z), (8 + w * 0.98, h * 0.45 + b * 0.55, z), (8 + w, h, z)]; I_ = lambda z, w, h, b: [(8 - w * 0.80, h, z), (8 - w * 0.46, b + 1.3, z), (8 + w * 0.46, b + 1.3, z), (8 + w * 0.80, h, z)]
    for i in range(5):
        a, b = E_(*Z[i]), E_(*Z[i + 1]); [peau(o, [a[k], b[k], b[k + 1], a[k + 1]], de, ("e", i, k), 3) for k in (0, 1)]; [peau(o, [b[k + 1], a[k + 1], a[k], b[k]], de, ("e", i, k), 3) for k in (3, 4)]
        c, d = I_(*Z[i]), I_(*Z[i + 1]); peau(o, [d[0], c[0], c[1], d[1]], di, ("i", i, 0), 3); peau(o, [c[1], c[2], d[2], d[1]], di, ("i", i, 1), 3); peau(o, [c[3], d[3], d[2], c[2]], di, ("i", i, 2), 3)
        peau(o, [a[0], c[0], d[0], b[0]], di, ("bord", i), 3); peau(o, [c[3], a[5], b[5], d[3]], di, ("bord", i, 1), 3)
    e = E_(*Z[5]); o.plan([e[0], e[5], e[4], e[1]], de, ("bout", 5), 3); o.plan([e[1], e[4], e[3], e[2]], de, ("boutb", 5), 3); e = E_(*Z[0]); o.plan([e[5], e[0], e[1], e[4]], de, ("bout", 0), 3); o.plan([e[4], e[1], e[2], e[3]], de, ("boutb", 0), 3)
    pl = bois_n("#94754c", "#604729", 2217, "s", 0.5); [o.boite((8 - w, 5.4, z), (8 + w, 6.2, z + 2.6), pl, "arh", D=3.5, cle="banc") for z, w in ((1.0, 5.0), (13.4, 5.2))]
    with o.place(9.4, 7.4, 9.0, ry=8, rx=-3): tube(o, (0, 0, -9.0), (0, 0, 6.0), 0.4, pl, 4, 3, "a"); o.boite((-1.5, -0.2, 6.0), (1.5, 0.2, 11.6), pl, "aghdb", D=3.5)
    o.solide((1, 0, 0, 15, 8, 16))


# ------------------------------------------------------------------------------------------------ gare
@meuble("horloge_gare", (1, 1, 1), matiere="metal", sol=False)
def horloge_gare(o):
    """Horloge de quai à deux faces, pendue au plafond ; arrêtée à 9 h 42."""
    no = nomme("noir_h", avec(peinture, "#26292c", 2221, 0.12, 0.12))
    def cadran_(T):
        T.fond("#ddd9c8"); voile(T, 0.06, 2222); c, R = T.w / 2, T.w / 2; T.c = mel(T.c, hexa("#a59468"), 0.25 * lisse(0.5, 0.8, bruit3(T.P, 0.5, 2223, 3)))
        for i in range(60): a = 2 * math.pi * i / 60; g = i % 5 == 0; T.mettre(T.trait(c + R * (0.62 if g else 0.78) * math.sin(a), c - R * (0.62 if g else 0.78) * math.cos(a), c + R * 0.86 * math.sin(a), c - R * 0.86 * math.cos(a), 0.46 if g else 0.14), "#1c1e20", 0.95)
        for a, l, e in ((2 * math.pi * (9.7 / 12), 0.44, 0.56), (2 * math.pi * (42 / 60), 0.72, 0.36)): T.mettre(T.trait(c - 0.9 * math.sin(a), c + 0.9 * math.cos(a), c + R * l * math.sin(a), c - R * l * math.cos(a), e), "#1c1e20", 1, haut=0.08)
        a = 0.7; T.mettre(T.trait(c, c, c + R * 0.55 * math.sin(a), c - R * 0.55 * math.cos(a), 0.12), "#9c2f26", 1); T.mettre(T.disque(c + R * 0.55 * math.sin(a), c - R * 0.55 * math.cos(a), 0.36), "#9c2f26", 1); T.mettre(T.disque(c, c, 0.34), "#1c1e20", 1); T.mettre(-T.disque(c, c, R - 0.45), "#26292c", 1, haut=0.25, rond=0.2)
    o.cylindre((8, 6.2, 6.2), (0, 0, 1), [(5.2, 3.6), (5.2, 0)], 12, no, D=4, haut=cadran_, bas=cadran_, cle="boite"); tube(o, (8, 11.2, 8), (8, 15.4, 8), 0.55, no, 6, 3); o.cylindre((8, 15.2, 8), (0, 1, 0), [(1.6, 0.8), (1.9, 0)], 8, no, D=3, bas=no); o.solide((2.5, 1, 6, 13.5, 16, 10))


@meuble("distributeur_billets", (1, 2, 1), matiere="metal")
def distributeur_billets(o):
    """Automate de gare : bandeau, écran fêlé, clavier, fente à carte et bac, tôle bleu-gris taguée."""
    p = nomme("tole_d", avec(peinture, "#5b6b78", 2231, 0.25, 0.2)); no = nomme("noir_d", avec(plastique, "#202427", 2232, 0.25))
    def face(T):
        p(T); T.mettre(T.rect(0.6, 0.7, T.w - 0.6, 3.6, 0.2), "#263340", 1, haut=0.08); T.texte("BILLETS", T.w / 2, 2.2, 1.35, "#dfe0d6", force=0.95); d = T.rect(1.4, 5.0, 8.6, 10.6, 0.2); T.mettre(np.abs(d) - 0.25, "#1a1d1f", 1, haut=0.1); T.mettre(d, "#23384a", 1); q = (T.s * 0.8 + T.t) % 7; T.c = mel(T.c, hexa("#6f8fa5"), 0.35 * T.m(d) * (np.abs(q - 3) < 0.7)); fissure(T, 6.6, 7.2, 3, 8, 2.6); lignes(T, 2.0, 5.6, 6.0, 8.0, 0.75, "#9fc0cf", 0.7, 2233, 0.26, 0.1)
        for i in range(3):
            for j in range(4): T.mettre(T.rect(9.5 + 0.95 * i, 5.4 + 1.05 * j, 10.2 + 0.95 * i, 6.15 + 1.05 * j, 0.1), "#c3c5bf", 1, haut=0.15, rond=0.1)
        T.mettre(T.rect(9.5, 10.6, 12.1, 11.1, 0.1), "#101214", 1, haut=-0.1); T.mettre(T.rect(9.3, 11.5, 12.3, 12.1, 0.1), "#c99a2c", 0.9); T.mettre(T.rect(1.4, 12.2, 8.6, 13.0, 0.1), "#101214", 0.9); lignes(T, 1.4, 13.8, 8.4, 16.0, 0.6, "#d3d5cd", 0.7, 2234, 0.22, 0.1)
        T.mettre(T.rect(0.8, 21.0, T.w - 0.8, T.h_ - 0.8, 0.1), "#4d5b66", 0.9); T.mettre(np.abs(T.rect(0.8, 21.0, T.w - 0.8, T.h_ - 0.8, 0.1)) - 0.07, "#23292e", 0.7); bombe(T, [(1.6, 24.6), (3.2, 22.2), (4.6, 24.8), (6.2, 22.0), (7.6, 24.4), (9.8, 22.6), (11.2, 24.6)], 0.6, "#9c2f26", 2235)
    o.boite((1.6, 1.0, 2.6), (14.4, 26.4, 12.6), p, "gd", D=3, a=(face, {"D": 5}), r=(p, {"D": 1.5}), cle="corps"); o.boite((1.2, 26.4, 2.4), (14.8, 27.4, 13.6), no, "agdhb", D=3, rond=0.2); o.boite((2.2, 0, 3.2), (13.8, 1.0, 12.0), no, "agdr", D=2)
    def bac(T): no(T); T.mettre(T.rect(0.6, 0.4, T.w - 0.6, T.h_ - 0.5, 0.3), "#0c0d0e", 1, haut=-0.3)
    o.boite((3.0, 6.0, 12.6), (12.0, 9.2, 13.6), no, "gdhb", D=4, a=(bac, {"D": 4})); o.solide((1.5, 0, 2.5, 14.5, 27, 13.6))
