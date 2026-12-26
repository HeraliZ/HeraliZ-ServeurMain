"""Engins refaits, suite : motoneige, chariot élévateur, tracteur portuaire, traîneau, nacelle de grande roue, auto tamponneuse, cheval de manège, groupe électrogène.
Même méthode que engins.py : vraies matières, vitres transparentes, intérieurs visibles ; identifiants, états, place et collisions d'origine. Avant de l'engin vers z."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_engins" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_engins", _Path(__file__).resolve().parent / "engins.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_engins"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_engins"]).items() if not k.startswith("_") and k != "FACES"})


# ------------------------------------------------------------------------------------------------ pièces communes
def laque(coul, g, ecaille=0.40, **k): k.setdefault("large", 0.35); return nomme("laque%d" % g, lambda T: laque_photo(T, coul, g, ecaille, **k))


def retourne(p):
    """Même peinture, tête en bas (bouchons dont l'image sort à l'envers)."""
    def f(T): T.c = np.zeros_like(T.c) + 0.5; p(T); T.c, T.h, T.a, T.b, T.g = (v[::-1, ::-1].copy() for v in (T.c, T.h, T.a, T.b, T.g))
    f.__name__ = getattr(p, "__name__", "f") + "_r"; return f


def caout(coul="#26282b", g=3301, poudre=0.25): return nomme("caout%d" % g, lambda T: gomme(T, coul, g, poudre))


def alu(teinte="#a4a9ab", g=3302): return nomme("alu%d" % g, lambda T: inox_photo(T, teinte, g))


def disque_roue(jante, g, trous=6, part=0.62):
    """Côté d'une roue : flanc de pneu à nervures, jante laquée, trous, écrous, moyeu, terre dans les creux."""
    def f(T):
        x, y, r = T.s - T.w / 2, T.t - T.h_ / 2, T.w / 2; e = np.hypot(x, y) / r; a = np.arctan2(y, x); gomme(T, "#26282a", g, 0.35); T.c *= (0.88 + 0.22 * (np.abs((e * 14) % 1 - 0.5) < 0.22))[..., None]; T.h += 0.25 * lisse(1.0, 0.8, e); k = (np.abs((a / math.pi * 13) % 1 - 0.5) < 0.18) & (e > 0.90); T.c = np.where(k[..., None], T.c * 0.45, T.c)
        c = T.c.copy(); laque_photo(T, jante, g + 1, 0.0); m = T.m((e - part) * r)[..., None]; T.c = c * (1 - m) + T.c * m; T.mettre((np.abs(e - part) - 0.030) * r, "#0c0d0e", 0.9, haut=-0.15); T.mettre((np.abs(e - part * 0.90) - 0.035) * r, np.clip(hexa(jante) * 1.25, 0, 1), 0.7, haut=0.2, rond=0.1); T.h -= 0.45 * lisse(part * 0.8, part * 0.62, e)
        for q in range(trous): w = 2 * math.pi * q / trous + 0.3; T.mettre(np.hypot(x - r * part * 0.66 * math.cos(w), y - r * part * 0.66 * math.sin(w)) - r * 0.085, "#0e0f10", 1, haut=-0.3, rond=0.1)
        T.mettre((e - part * 0.36) * r, "#8b8f91", 1, haut=0.35, rond=0.15, brillant=0.3); [T.mettre(np.hypot(x - r * part * 0.25 * math.cos(w), y - r * part * 0.25 * math.sin(w)) - r * 0.035, "#d0d3d4", 1, haut=0.15, rond=0.08) for w in np.arange(5) * 2 * math.pi / 5]; T.mettre((e - part * 0.12) * r, "#3a3d3f", 1, haut=0.2, rond=0.1); q = bruit3(T.P, 0.8, g + 2, 4); T.c = mel(T.c, hexa("#6b5638"), 0.5 * lisse(0.52, 0.75, q + 0.12 * lisse(part, part * 0.9, e) + 0.15 * lisse(0.1, 1.0, y / r)))
    return f


def bande_roulement(g):
    """Pneu vu de face : pavés en chevrons, boue sèche au fond."""
    def f(T): gomme(T, "#2a2c2e", g, 0.4); u = np.abs(T.s - T.w / 2); q = np.abs(((T.t + 0.55 * u) / 1.15) % 1 - 0.5) < 0.17; T.h -= 0.5 * q; T.c = np.where(q[..., None], hexa("#5a4a33") * (0.7 + 0.5 * bruit3(T.P, 2.0, g, 3))[..., None], T.c); T.mettre(u - 0.12, "#121314", 0.9, haut=-0.3)
    return f


def roue(o, x0, x1, y, z, r, jante, g, dehors_=1, N=12, D=5, cle="roue", inter=True):
    """Roue debout, axe x ; dehors_ : côté qui montre la jante."""
    s = dehors_; a = x0 if s > 0 else x1; l = x1 - x0; fd = disque_roue(jante, g); o.cylindre((a, y, z), (s, 0, 0), [(r * 0.86, l), (r, l * 0.84), (r, 0)], N, bande_roulement(g + 4), D=D, haut=fd, bas=caout("#1b1c1e", 3303) if inter else None, cle=(cle, s > 0))


def bouclier(cx, dx, y0, y1, r, z): return cadre_arrondi(cx - dx, cx + dx, y0, y1, r, z)


def phare(T, x, y, r, teinte="#f0ead0"):
    """Phare rond dans sa cuvette chromée."""
    T.c *= (1 - 0.4 * lisse(r * 1.5, r * 1.02, np.hypot(T.s - x, T.t - y - 0.12)))[..., None]; T.mettre(T.disque(x, y, r * 1.18), "#1b1c1e", 1, haut=0.2, rond=0.2); T.mettre(np.abs(T.disque(x, y, r)) - r * 0.09, "#c0c4c6", 1, haut=0.15, rond=0.1); q = np.hypot(T.s - x, T.t - y); T.c = np.where((q < r * 0.92)[..., None], mel(hexa(teinte), hexa("#8d9494"), lisse(0.1, r, q)) * (0.85 + 0.22 * (np.abs((T.s / 0.32) % 1 - 0.5) < 0.3))[..., None], T.c); T.b = np.where(q < r * 0.92, 0.7, T.b)


def siege(o, x, y, z, w, l, h, p, cle="siege", rx=-10, D=5):
    """Siège à boudins : assise, dossier penché ; (x, y, z) milieu arrière de l'assise, dossier vers l'arrière (-z)."""
    o.coussin((x - w / 2, y, z), (x + w / 2, y + l * 0.30, z + l), p, 0.6, "agdr", D=D, cle=(cle, "a"))
    with o.place(x, y + l * 0.22, z + 0.4, rx=rx): o.coussin((-w * 0.48, 0, -0.9), (w * 0.48, h, 0.7), p, 0.6, "agdr", D=D, cle=(cle, "d"))


# ------------------------------------------------------------------------------------------------ motoneige
@meuble("motoneige", (1, 1, 1), D=6, matiere="metal")
def motoneige(o):
    """Motoneige de patrouille : capot blanc à bande rouge, bulle transparente, selle noire, chenille à barrettes, skis rouges, porte-bagages chargé. Vingt-six sur l'île : autant de faces qu'avant."""
    sobre(o, 3, 4, 6, 8, seuil=0.35); no, al = caout(), alu(); ro = laque("#b8281e", 3311, 0.42, brille=0.35)
    def coque(T):
        laque_photo(T, "#dcdcd4", 3312, 0.0, large=0.3, brille=0.38, sauf="hbgd"); z, y, x = T.P[..., 2], T.P[..., 1], T.P[..., 0]; u = y - (3.9 + 0.16 * (z - 9)) if abs(T.n[0]) > 0.5 else 9 + 0 * z
        T.mettre(np.abs(u - 1.55) - 0.75, "#b8281e", 1, haut=0.03); T.mettre(np.abs(u - 0.62) - 0.10, "#23262a", 1); T.mettre(np.abs(u - 2.50) - 0.07, "#23262a", 0.9)
        if T.n[1] > 0.4: T.mettre(np.abs(np.abs(x - 8) - 1.25) - 0.45, "#b8281e", 1); T.mettre(np.abs(np.abs(x - 8) - 1.85) - 0.07, "#23262a", 0.9)
        T.c = mel(T.c, hexa("#6a5a42"), 0.45 * lisse(4.6, 3.2, y) * lisse(0.35, 0.7, bruit3(T.P, 1.2, 3313, 3)))
    def ski(T): ro(T); T.mettre(np.abs(T.s - T.w / 2) - 0.22, None, 1, haut=0.3, rond=0.15); poussiere_haut(T, 0.25, "#c9cdd0", 3314)
    ressort = nomme("ressort", lambda T: (al(T), T.c.__imul__((0.35 + 0.8 * (np.abs(((T.t + T.s * 0.35) / 0.62) % 1 - 0.5) < 0.27))[..., None])))
    for x, s in ((2.7, -1), (13.3, 1)):
        P = [(x, 3.4, 31.2), (x, 0.9, 28.6), (x, 0.42, 12.6)]
        for i in range(2): o.barre(P[i], P[i + 1], 2.0 if i else 1.7, 0.6, ski, "ahrbg" if i == 0 else "ahr", D=5, cle=("ski", i))
        o.barre((x, 0.6, 20.4), (x - s * 0.5, 5.2, 19.4), 0.9, 1.1, no, "ahr" if s > 0 else "ahr", haut=(0, 0, 1), D=4, cle="jambe"); tube(o, (x - s * 0.7, 3.4, 19.6), (8 + s * 3.0, 7.2, 19.0), 0.62, ressort, 4, 6, cle="ressort")
    # chenille : tapis cranté, galets et longeron
    TR = [(11.6, 5.4), (12.6, 3.7), (8.6, 0.1), (-10.4, 0.1), (-12.6, 2.4), (-11.8, 5.2)]
    for i in (0, 1, 3, 4): (z0, y0), (z1, y1) = TR[i], TR[(i + 1) % 6]; dehors(o, [(5.0, y0, z0), (11.0, y0, z0), (11.0, y1, z1), (5.0, y1, z1)], (8, 2.8, 0), bande_train, ("tapis", i), 4.5, 0.5, False)
    def flanc_m(T):
        z, y = T.P[..., 2], T.P[..., 1]; T.fond("#141517"); s, t = T.s, T.t; T.s, T.t = z, -y; b = T.poly([(a, -c) for a, c in TR]); T.mettre(np.abs(b + 0.38) - 0.38, "#35373a", 1, haut=0.5, rond=0.2); T.mettre(T.rect(-9.4, -2.0, 8.0, -1.2, 0.3), "#8f9497", 1, haut=0.3, rond=0.15)
        for a, c, r in ((-10.0, 2.8, 1.9), (-5.0, 1.7, 1.15), (0.0, 1.7, 1.15), (5.0, 1.7, 1.15), (10.0, 3.8, 1.6)): e = np.hypot(z - a, y - c); T.mettre(e - r, "#2b2d30", 1, haut=0.5, rond=0.25); T.mettre(e - r * 0.68, "#c9c6b8", 1, haut=0.15, rond=0.1); T.mettre(e - r * 0.25, "#6d7274", 1, haut=0.25, rond=0.1); [T.mettre(np.hypot(z - a - r * 0.46 * math.cos(w), y - c - r * 0.46 * math.sin(w)) - r * 0.12, "#1a1b1d", 1) for w in np.arange(5) * 1.2566]
        T.s, T.t = s, t; q = bruit3(T.P, 0.7, 3315, 4); T.c = mel(T.c, hexa("#c5cacc"), 0.7 * lisse(0.56, 0.66, q + 0.06 * (3 - y)))
    for x, s in ((5.0, -1), (11.0, 1)): L = [(x, y, z) for z, y in TR]; N = np.cross(np.subtract(L[1], L[0]), np.subtract(L[2], L[1])); o.bouchon(L if -N[0] * s > 0 else L[::-1], flanc_m, "flanc_m", 6, ao=0.5)
    # tunnel (feu et bavette peints au dos), marchepieds larmés
    def tunnel(T): inox_photo(T, "#a9adaf", 3316); [boulon(T, x, 0.5, 0.17, six=False) for x in np.arange(1.0, T.w, 2.2)]
    def dos_t(T): gomme(T, "#1f2123", 3317, 0.2); T.mettre(T.t - 1.5, "#a9adaf", 1, haut=0.1); T.mettre(T.rect(1.6, 0.2, T.w - 1.6, 1.3, 0.15), "#c5281a", 1, haut=0.15, rond=0.1, brillant=0.6); T.mettre(np.abs(T.rect(0.4, 1.9, T.w - 0.4, T.h_ - 0.4, 0.3)) - 0.09, "#b8281e", 0.9); T.texte("07", T.w / 2, T.h_ * 0.62, 1.9, "#d8d4c6", force=0.95)
    o.boite((4.4, 5.2, -12.6), (11.6, 6.9, 12.0), tunnel, "gd", D=5, cle="tunnel"); o.plan([(11.6, 6.9, -12.8), (4.4, 6.9, -12.8), (4.4, 1.7, -13.0), (11.6, 1.7, -13.0)], dos_t, D=6)
    larme = nomme("larmee_m", lambda T: (matiere(T, "DiamondPlate008D", "#8f9599", 20.0, 1.2, 0.0, 1.5, 0.7), T.mettre(np.minimum(T.s, T.w - T.s) - 0.25, "#b8281e", 1, haut=0.15, rond=0.1)))
    for x0, x1, q in ((1.9, 4.5, "g"), (11.5, 14.1, "d")): o.boite((x0, 3.9, -6.0), (x1, 4.4, 13.0), al, q + "r", D=3, h=(larme, {"D": 5}), cle="marche")
    # capot : peau continue, prises d'air, phares
    H6 = lambda c, dx, y0, y1, r, z: [(c - dx + r, y1, z), (c + dx - r, y1, z), (c + dx, y1 - r * 1.2, z), (c + dx * 0.86, y0, z), (c - dx * 0.86, y0, z), (c - dx, y1 - r * 1.2, z)]
    R_ = [H6(8, 4.4, 5.6, 9.0, 1.2, 8.6), H6(8, 5.6, 4.2, 10.1, 1.6, 13.4), H6(8, 5.4, 3.5, 9.1, 1.7, 20.0), H6(8, 3.6, 3.6, 6.0, 1.0, 27.4)]
    def peau_c(i, k):
        if k == 0 and i == 2: return nomme("phares_m", lambda T: (coque(T), [phare(T, T.w / 2 + q, T.h_ * 0.80, 1.02) for q in (-1.35, 1.35)]))
        if k == 0 and i == 1: return nomme("ouies", lambda T: (coque(T), [T.mettre(T.rect(T.w / 2 + q - 1.1, 1.6 + 0.8 * j, T.w / 2 + q + 1.1, 1.95 + 0.8 * j, 0.15), "#141516", 1, haut=-0.3, rond=0.1) for q in (-3.2, 3.2) for j in range(4)]))
        return coque
    peau_c.par_face = True; fuseau(o, R_, peau_c, "capot_m", 6, sauf=(3,), bouts=(None, nomme("nez_m", lambda T: (gomme(T, "#1d1f21", 3319, 0.2), T.mettre(np.abs(T.t - T.h_ / 2) - 0.12, "#8f9497", 1))))); o.boite((4.8, 2.7, 25.4), (11.2, 3.6, 28.4), no, "agdh", D=4, cle="parechoc_m", rond=0.2)
    # bulle, guidon, compteurs
    vitre_vraie(o, [(4.6, 12.9, 11.4), (11.4, 12.9, 11.4), (12.4, 9.5, 15.6), (3.6, 9.5, 15.6)], double=True); percee(o, [(4.5, 13.0, 11.35), (11.5, 13.0, 11.35), (12.5, 9.5, 15.65), (3.5, 9.5, 15.65)], nomme("jonc_b", lambda T: (no(T), setattr(T, "a", np.where(T.poly([(0.95 + 0.28, 0.28), (T.w - 1.23, 0.28), (T.w - 0.32, T.h_), (0.32, T.h_)]) > 0, 1.0, 0.0)))), "jonc_b", 7)
    tube(o, (8, 9.0, 11.6), (8, 11.0, 9.2), 0.42, no, 3, 3); [tube(o, (8, 11.2, 9.1), (8 + s * 5.0, 10.8, 8.0), 0.38, nomme("guidon_m", lambda T: (no(T), T.mettre(T.h_ * 0.45 - T.t, "#a4a9ab", 0.0))), 3, 5, "b", cle="poignee_m") for s in (-1, 1)]
    def compteurs(T): plastique(T, "#1c1e20", 3320, 0.3); [cadran(T, x, T.h_ / 2, 0.95, a) for x, a in ((T.w * 0.27, 0.5), (T.w * 0.73, 0.3))]; [voyant(T, T.w / 2, y, 0.16, c) for y, c in ((0.7, "#58d060"), (1.4, "#d8412a"))]
    o.plan([(10.6, 11.0, 11.6), (5.4, 11.0, 11.6), (5.4, 9.2, 10.0), (10.6, 9.2, 10.0)], compteurs, D=9)
    # selle et dosseret d'un seul tenant, porte-bagages, jerrican, couverture
    cuir = nomme("selle_m", lambda T: (vinyle(T, "#25262a", 3321, 2.4 if T.w > 6 or T.h_ > 6 else None), T.mettre(np.abs(np.minimum(T.s, T.w - T.s) - 0.5) - 0.07, "#b8281e", 0.95, haut=0.15, rond=0.06) if T.n[1] > 0.5 else None))
    S6 = lambda y, z, w=3.0: [(8 - w, 6.9, z), (8 - w, y - 0.9, z), (8 - w + 0.9, y, z), (8 + w - 0.9, y, z), (8 + w, y - 0.9, z), (8 + w, 6.9, z)]; fuseau(o, [S6(9.4, 8.8), S6(9.7, -6.8), S6(12.2, -7.4, 2.7), S6(12.0, -8.6, 2.6)], cuir, "selle", 5, ferme=False, bouts=(None, cuir))
    def bat(T): al(T); T.a[:] = np.where(np.minimum(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.38, np.abs((T.s / 1.7) % 1 - 0.5) * 1.7 - 0.22) < 0, 1.0, 0.0)
    percee(o, [(4.4, 7.5, -12.8), (11.6, 7.5, -12.8), (11.6, 7.5, -8.4), (4.4, 7.5, -8.4)], bat, "bat", 6)
    def jer(T): laque_photo(T, "#a32c1e", 3322, 0.45, large=0.3); (T.mettre(np.minimum(np.abs(T.trait(0.7, 0.8, T.w - 0.7, T.h_ - 0.8) - 0.16), np.abs(T.trait(T.w - 0.7, 0.8, 0.7, T.h_ - 0.8) - 0.16)) - 0.10, None, 1, haut=0.22, rond=0.12), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.3)) - 0.12, None, 1, haut=0.22, rond=0.12)) if T.h_ > 3 and T.w > 2 else T.mettre(T.rect(0.5, 1.2, 1.5, 2.2, 0.2), "#23262a", 1, haut=0.3)
    o.boite((4.8, 7.6, -12.4), (7.0, 12.0, -9.0), jer, "agdhr", D=6, cle="jer_m", rond=0.25)
    ro_ = lambda T: (tissu(T, "#5a6238", 3323, 0.05, 0.10, 0.2), T.h.__iadd__(0.4 * bruit3(T.P, 0.9, 3324, 3)), T.mettre(np.abs(np.abs(T.P[..., 0] - 9.4) - 1.2) - 0.18, "#3a2a1a", 1, haut=0.2, rond=0.1)); sp = lambda T: (tissu(T, "#4d5530", 3325, 0.05, 0.1, 0.2), T.c.__imul__((0.55 + 0.6 * lisse(0.0, 0.5, np.abs((np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) * 1.8 + np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2) / 6.283) % 1 - 0.5) * 2))[..., None]))
    o.cylindre((7.3, 9.1, -10.6), (1, 0, 0), [(1.6, 4.4), (1.6, 0)], 6, nomme("couv_m", ro_), D=5, haut=nomme("spir_m", sp), cle="couv"); o.solide((2, 0, -13, 14, 10, 28))


# ------------------------------------------------------------------------------------------------ chariot élévateur
@meuble("chariot_elevateur", (1, 2, 2), D=6, matiere="metal")
def chariot_elevateur(o):
    """Chariot élévateur d'entrepôt : contrepoids arrondi, bouteille de gaz, poste de conduite, arceau, mât à chaînes et vérin, fourches usées."""
    sobre(o)
    ja, gr, no, al = laque("#d39a1c", 3331, 0.42, brille=0.30), laque("#3a3f44", 3332, 0.40), caout(), alu()
    R_ = [cadre_arrondi(2.6, 13.4, 3.4, 11.4, 1.8, 0.4), cadre_arrondi(1.3, 14.7, 2.5, 12.8, 1.3, 2.0), cadre_arrondi(1.3, 14.7, 2.5, 12.8, 0.7, 8.4)]
    def arr(T): ja(T); T.texte("2,5 T", T.w / 2, 2.0, 1.8, "#23211c", force=0.92); T.mettre(T.rect(3.0, 4.3, T.w - 3.0, 6.3, 0.3), "#17181a", 1, haut=-0.3, rond=0.1); [T.mettre(np.maximum(np.abs(T.t - y) - 0.10, T.rect(3.1, 4.3, T.w - 3.1, 6.3)), "#7d7a70", 1) for y in (4.8, 5.4, 6.0)]; coulures(T, ((3.4, 6.3), (T.w - 3.4, 6.3)), g=3334, long=1.8)
    def cot(i, k):
        if k in (2, 6) and i == 1: return nomme("cote_ce", lambda T: (ja(T), zebra(T, T.rect(0.2, T.h_ - 1.4, T.w - 0.2, T.h_ - 0.3), 1.6), ecailler(T, 0.45, 0.35), etiquette(T, 1.6, 1.4, 4.8, 3.8, "#d9d4c2", "GAZ", g=3335, nb=0.4)))
        return ja
    cot.par_face = True; fuseau(o, R_, cot, "contrepoids", 6, bouts=(retourne(arr), ja))
    def feux(T): ja(T); T.mettre(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3, 0.2), "#c5281a", 1, haut=0.15, rond=0.2, brillant=0.6)
    [o.boite((x, 9.2, 0.0), (x + 2.0, 10.6, 0.9), feux, "rgdhb", D=6, cle="feu_ce") for x in (3.0, 11.0)]
    # caisse, plancher, marchepied, roues
    def flanc(T): ja(T); T.mettre(T.rect(1.0, 1.2, 6.2, 3.6, 0.2), "#17181a", 1, haut=-0.3, rond=0.15); T.mettre(np.maximum(np.abs(T.t - 3.4) - 0.15, T.rect(1.0, 1.2, 6.2, 3.7)), "#8f9497", 1, haut=0.3); boue(T, 1.4, 0.6, g=3336); [boulon(T, x, 0.7, 0.2) for x in (0.8, 3.6, 6.6)]
    o.boite((2.0, 2.6, 8.4), (14.0, 8.6, 18.4), None, "", g=(flanc, {}), d=(flanc, {"miroir": True}), a=(ja, {}), h=(caout("#2a2c2e", 3304, 0.5), {}), cle="caisse_ce"); o.boite((2.6, 8.6, 7.6), (13.4, 11.4, 12.6), ja, "agdh", D=6, rond=0.3, cle="capot_ce")
    for x0, x1, s in ((0.1, 3.0, -1), (13.0, 15.9, 1)): roue(o, x0, x1, 3.2, 16.0, 3.2, "#c9c4b4", 3341, s, 12, 6, "roue_av"); roue(o, x0 + (0.3 if s < 0 else 0), x1 - (0 if s < 0 else 0.3), 2.6, 4.8, 2.6, "#c9c4b4", 3351, s, 10, 6, "roue_ar")
    # bouteille de gaz
    def gaz(T): laque_photo(T, "#8f9ba0", 3361, 0.3); [T.mettre(np.abs(T.t - q) - 0.32, "#2a2c2e", 1, haut=0.2, rond=0.1) for q in (2.2, 7.2)]; etiquette(T, 0.6, 3.6, 3.4, 5.8, "#c5281a", None, g=3362, nb=0.4) if T.f.n[1] > 0.3 else None
    o.cylindre((3.2, 14.9, 4.4), (1, 0, 0), [(1.0, 9.8), (1.9, 9.2), (1.95, 0.5), (1.0, 0.0)], 9, gaz, D=5, haut=al, bas=al, cle="bouteille"); tube(o, (13.0, 15.0, 4.4), (13.6, 13.0, 6.0), 0.2, no, 4, 3); [o.boite((x, 12.8, 3.0), (x + 0.8, 13.6, 5.8), gr, "agdr", D=4, cle="berceau") for x in (4.6, 10.4)]
    # poste de conduite
    si = nomme("siege_ce", lambda T: vinyle(T, "#26282b", 3363, 1.9 if T.w > 3 else None)); siege(o, 8, 11.4, 7.9, 6.4, 5.0, 6.4, si, "siege_ce")
    o.boite((3.2, 8.6, 15.6), (12.8, 13.4, 18.2), gr, "agd", D=5, cle="tableau_ce"); o.plan([(12.8, 13.4, 15.6), (3.2, 13.4, 15.6), (3.2, 8.6, 15.0), (12.8, 8.6, 15.0)], gr, D=4)
    def bord(T): plastique(T, "#24272a", 3364, 0.3); cadran(T, 2.0, 1.3, 0.85, 0.5); cadran(T, 4.2, 1.3, 0.85, 0.25); [voyant(T, 6.0 + 0.8 * i, 0.9, 0.2, c) for i, c in enumerate(("#58d060", "#d98a24", "#d8412a"))]; etiquette(T, 5.6, 1.5, 8.6, 2.4, "#d9b32a", None, g=3365, nb=0.3)
    o.plan([(3.2, 13.4, 18.2), (12.8, 13.4, 18.2), (12.8, 13.4, 15.6), (3.2, 13.4, 15.6)], bord, D=8)
    tube(o, (6.8, 13.2, 16.6), (6.8, 14.8, 14.8), 0.32, no, 5, 4)
    with o.place(6.8, 14.9, 14.7, rx=-48): volant(o, (0, 0, 0), 2.0, no, 10, 0.45, 3, (0, 0, 1))
    pom = nomme("pommeau_r", lambda T: (T.fond("#b3281c"), T.b.__iadd__(0.4))); [(tube(o, (x, 13.2, 16.4), (x, 15.4, 15.4), 0.16, al, 4, 4, cle="levier_ce"), o.cylindre((x, 15.2, 15.5), (0, 1, 0), [(0.3, 0.7), (0.42, 0.35), (0.3, 0)], 6, pom, D=6, haut=pom, cle="pom_ce")) for x in (9.8, 10.7, 11.6)]
    # arceau : montants, toit à barreaux, gyrophare, projecteurs
    for x in (2.2, 13.8): o.barre((x, 8.6, 18.0), (x, 27.0, 15.8), 0.9, 1.1, gr, "ahrb", haut=(0, 0, 1), D=5, cle="mont_av"); o.barre((x, 12.4, 3.0), (x, 27.0, 4.6), 0.9, 1.1, gr, "ahrb", haut=(0, 0, 1), D=5, cle="mont_ar")
    def toit(T): gr(T); T.a[:] = np.where(np.minimum(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.6, np.abs((T.t / 1.55) % 1 - 0.5) * 1.55 - 0.36) < 0, 1.0, 0.0)
    percee(o, [(1.7, 27.9, 4.0), (14.3, 27.9, 4.0), (14.3, 27.9, 16.6), (1.7, 27.9, 16.6)], toit, "toit_ce", 5); o.boite((1.6, 26.9, 3.8), (14.4, 27.9, 4.6), gr, "agdr", D=5, cle="trav_t"); o.boite((1.6, 26.9, 15.8), (14.4, 27.9, 16.7), gr, "agdr", D=5, cle="trav_t"); [o.boite((x, 26.9, 4.6), (x + 0.7, 27.9, 15.8), gr, "gd", D=5, cle="long_t") for x in (1.6, 13.7)]
    amb = nomme("ambre2", lambda T: (T.fond("#d9861c"), T.b.__iadd__(0.5), T.mettre(np.abs((T.s / 0.4) % 1 - 0.5) - 0.12, "#f0b04a", 0.5))); o.cylindre((4.0, 27.9, 6.2), (0, 1, 0), [(0.7, 1.8), (1.0, 1.3), (1.0, 0)], 7, amb, D=6, haut=amb, cle="gyro_ce")
    proj = nomme("proj_ce", lambda T: (gomme(T, "#1c1e20", 3366, 0.2), phare(T, T.w / 2, T.h_ / 2, 0.85))); [o.boite((x, 24.2, 16.3), (x + 2.2, 26.2, 17.6), no, "gdhrb", D=4, a=(proj, {"D": 7}), cle="proj_ce") for x in (2.6, 11.2)]
    # mât : profilés, traverses, chaînes, vérin, flexibles
    def prof(T): gr(T); T.mettre(np.abs(T.s - T.w / 2) - T.w * 0.24, "#17181a", 0.85, haut=-0.3, rond=0.1) if T.w < 2.5 else None; T.c = mel(T.c, hexa("#9a9d9f"), 0.5 * lisse(0.25, 0.1, np.abs(T.s - T.w / 2)) * lisse(0.3, 0.7, bruit3(T.P, 0.8, 3367, 3)))
    for x in (2.0, 12.4): o.boite((x, 0.7, 18.9), (x + 1.6, 31.6, 21.2), prof, "agdr", D=5, h=(gr, {}), cle="mat")
    for x in (3.7, 11.3): o.boite((x, 1.2, 19.4), (x + 1.0, 30.6, 20.8), nomme("mat_int", lambda T: (matiere(T, "MetalPlates010", "#7f868a", 22.0, 1.0, 0.0, 0.8, 0.4), T.mettre(np.abs(T.s - T.w / 2) - 0.12, "#23262a", 0.5))), "agdr", D=4, cle="mat_i")
    for y, h in ((1.0, 1.2), (15.4, 1.0), (30.2, 1.2)): o.boite((3.6, y, 18.9), (12.4, y + h, 19.8), gr, "ahrb", D=5, cle=("trav_m", h))
    ch = nomme("chaine_ce", lambda T: (T.fond("#3a3631"), T.c.__imul__((0.55 + 0.85 * (np.abs((T.t / 0.55) % 1 - 0.5) < 0.30))[..., None]), T.b.__iadd__(0.25))); [o.boite((x, 6.6, 20.3), (x + 0.6, 30.2, 20.6), ch, "agdr", D=5, cle="chaine") for x in (5.9, 9.5)]
    o.cylindre((8, 1.6, 19.9), (0, 1, 0), [(0.85, 15.0), (0.85, 0)], 7, gr, D=4, haut=al, cle="verin"); o.cylindre((8, 16.6, 19.9), (0, 1, 0), [(0.5, 13.6), (0.5, 0)], 6, alu("#c9cdcf", 3368), D=5, cle="tige")
    # tablier, dosseret, fourches
    def tab(T): gr(T); [boulon(T, x, T.h_ / 2, 0.24) for x in np.arange(0.9, T.w, 2.6)]; ecailler(T, 0.5, 0.4)
    [o.boite((1.8, y, 21.3), (14.2, y + 1.3, 22.2), tab, "agdhbr", D=5, cle="tablier") for y in (1.6, 6.4)]
    def grille(T): gr(T); T.a[:] = np.where(np.minimum(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.42, np.abs((T.s / 1.95) % 1 - 0.5) * 1.95 - 0.26) < 0, 1.0, 0.0)
    percee(o, [(2.0, 15.0, 21.8), (14.0, 15.0, 21.8), (14.0, 7.6, 21.8), (2.0, 7.6, 21.8)], grille, "dosseret_ce", 6)
    def fourche(T): matiere(T, "MetalPlates010", "#7d8488", 20.0, 1.2, 0.5, 1.0, 0.5); T.c = mel(T.c, hexa("#c5c8ca"), 0.55 * lisse(0.5, 0.05, bords(T))); ro_ = lisse(0.55, 0.75, bruit3(T.P, 0.9, 3369, 4)); T.c = mel(T.c, hexa("#7a4a2c"), 0.35 * ro_); rayures(T, 8, 3370, 0.5, 5.0)
    for x in (2.9, 11.0):
        o.boite((x, 0.35, 22.2), (x + 2.1, 8.2, 23.1), fourche, "agdhr", D=5, cle="talon"); q = lambda y0, y1: [(x, y1, 23.1), (x + 2.1, y1, 23.1), (x + 2.1, y0, 31.8), (x, y0, 31.8)]; c = (x + 1.05, 0.7, 27)
        dehors(o, q(0.65, 1.25), c, fourche, "lame_f", 5); dehors(o, [(x, 0.35, 23.1), (x + 2.1, 0.35, 23.1), (x + 2.1, 0.35, 31.8), (x, 0.35, 31.8)], c, gr, "dess_f", 3); [dehors(o, [(xx, 1.25, 23.1), (xx, 0.65, 31.8), (xx, 0.35, 31.8), (xx, 0.35, 23.1)], c, fourche, "cote_f", 5) for xx in (x, x + 2.1)]; dehors(o, [(x, 0.65, 31.8), (x + 2.1, 0.65, 31.8), (x + 2.1, 0.35, 31.8), (x, 0.35, 31.8)], c, fourche, "bout_f", 5)
    o.solide((1, 0, 0, 15, 13, 19), (1.6, 13, 3, 14.4, 28, 17), (2, 0, 19, 14, 31, 22), (2.9, 0, 22, 13.1, 1.2, 32))


# ------------------------------------------------------------------------------------------------ tracteur portuaire
@meuble("tracteur_portuaire", (2, 1, 2), D=5, matiere="metal")
def tracteur_portuaire(o):
    """Tracteur de quai : cabine décalée entièrement vitrée avec son poste, capot à calandre, châssis nu, sellette graissée, flexibles, échappement debout."""
    ja, gr, no, al = laque("#cf9a20", 3371, 0.42, brille=0.30), laque("#3b4045", 3372, 0.42), caout(), alu(); larme = nomme("larmee_t", lambda T: (matiere(T, "DiamondPlate008D", "#7f868b", 22.0, 1.2, 0.0, 1.5, 0.7), poussiere_haut(T, 0.35, "#8a7a5c", 3373)))
    # châssis, longerons, traverse arrière
    def lon(T): gr(T); [boulon(T, x, 1.0, 0.26) for x in np.arange(1.2, T.w, 2.4)]; boue(T, 1.8, 0.75, g=3374)
    o.boite((3.6, 3.6, 0.6), (28.4, 8.0, 30.6), lon, "agdrb", D=5, h=(larme, {"D": 4}), cle="chassis_t")
    def pare(T): gr(T); zebra(T, T.rect(0.4, 0.5, T.w - 0.4, 2.0), 2.4); T.mettre(T.rect(T.w / 2 - 3.2, 2.5, T.w / 2 + 3.2, 3.9, 0.15), "#d8d2bc", 1, haut=0.1); T.texte("PORT 12", T.w / 2, 3.2, 1.05, "#23262a", force=0.95); [T.mettre(T.rect(x - 0.9, 2.6, x + 0.9, 3.7, 0.2), "#d98a24", 1, haut=0.15, rond=0.2, brillant=0.5) for x in (2.2, T.w - 2.2)]; ecailler(T, 0.4, 0.35)
    o.boite((2.4, 3.2, 30.4), (29.6, 7.8, 31.8), gr, "gdhb", D=4, a=(pare, {"D": 6}), cle="parechoc_t", rond=0.3)
    def feux_ar(T): gr(T); [(T.mettre(T.rect(x - 1.6, 1.0, x + 1.6, 2.6, 0.2), "#c5281a", 1, haut=0.15, rond=0.2, brillant=0.5), T.mettre(T.rect(x - 0.5, 1.0, x + 0.5, 2.6), "#d98a24", 1)) for x in (2.8, T.w - 2.8)]; zebra(T, T.rect(6.4, 1.0, T.w - 6.4, 2.6), 2.0)
    o.boite((3.6, 4.4, 0.2), (28.4, 7.6, 0.6), None, "", r=(feux_ar, {"D": 5}))
    # roues : simples devant, jumelées derrière, garde-boue
    for x0, x1, s in ((0.3, 4.0, -1), (28.0, 31.7, 1)): roue(o, x0, x1, 4.6, 24.2, 4.6, "#c9c4b4", 3381, s, 12, 5, "roue_tav"); roue(o, x0, x1, 4.6, 6.6, 4.6, "#c9c4b4", 3391, s, 12, 5, "roue_tar"); a, b = (0.2, 4.6) if s < 0 else (27.4, 31.8); [o.barre((a / 2 + b / 2, y0, z0), (a / 2 + b / 2, y1, z1), b - a, 0.35, gr, "ahrb", D=4, cle=("aile", i)) for i, (y0, z0, y1, z1) in enumerate(((7.0, 12.2, 10.0, 9.6), (10.0, 9.6, 10.0, 3.6), (10.0, 3.6, 7.4, 1.0)))]
    # sellette et flexibles
    def sel(T): matiere(T, "MetalPlates010", "#6d7376", 20.0, 1.1, 0.4, 1.0, 0.5); d = np.hypot(T.s - T.w / 2, T.t - T.h_ * 0.45); T.c = mel(T.c, hexa("#1e1b17"), 0.75 * lisse(4.6, 3.0, d + 1.4 * bruit3(T.P, 0.8, 3401, 3))); T.b += 0.4 * lisse(4.6, 3.0, d); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.7, T.h_ * 0.45 - T.t), "#0d0d0d", 1, haut=-0.5); T.mettre(d - 0.95, "#0d0d0d", 1, haut=-0.5); T.mettre(np.abs(d - 1.2) - 0.2, "#a4a8aa", 1, haut=0.2)
    with o.place(16, 9.4, 6.4, rx=6): o.boite((-6.0, 0, -4.6), (6.0, 0.9, 4.6), gr, "agdr", D=4, h=(sel, {"D": 6}), cle="sellette")
    o.boite((11.6, 8.0, 5.0), (20.4, 9.3, 8.0), gr, "agdr", D=3); [tuyau(o, [(x, 14.4, 12.6), (x + 0.4, 11.4, 10.6), (x + 1.2, 9.6, 11.6), (x + 1.8, 10.4, 12.4)], 0.32, laque(c, g_, 0.0), 5, 4) for x, c, g_ in ((5.4, "#b3281c", 3402), (7.8, "#2a5590", 3403), (10.2, "#1f2123", 3404))]
    # capot : calandre, phares, numéro
    def calandre(T):
        ja(T); w = T.w; d = T.rect(3.0, 1.4, w - 3.0, T.h_ - 1.2, 0.3); T.mettre(d, "#101112", 1, haut=-0.25, rond=0.15); [T.mettre(np.maximum(np.abs(T.t - y) - 0.17, d + 0.15), "#8b9092", 1, haut=0.25, rond=0.12) for y in np.arange(2.0, T.h_ - 1.4, 0.78)]; T.mettre(np.abs(d) - 0.13, "#a9aeb0", 1, haut=0.15, rond=0.1); [phare(T, x, T.h_ * 0.5, 1.05) for x in (1.5, w - 1.5)]; coulures(T, ((3.2, T.h_ - 1.2), (w - 3.2, T.h_ - 1.2)), g=3405, long=1.5)
    def flanc_cap(T): ja(T); d = T.rect(1.2, 1.2, T.w - 1.2, T.h_ - 1.0, 0.3); T.mettre(np.abs(d) - 0.08, "#241a08", 0.8, haut=-0.14); [T.mettre(T.rect(T.w - 6.6, 2.0 + 0.7 * i, T.w - 2.0, 2.36 + 0.7 * i, 0.1), "#121314", 1, haut=-0.2) for i in range(5)] if T.w > 9 else None; pochoir(T, "12", 3.6, 3.4, 2.2, "#23211c", 0.92, 3406) if T.w > 9 else None
    fuseau(o, [cadre_arrondi(2.6, 14.6, 8.0, 15.4, 0.6, 14.4), cadre_arrondi(2.6, 14.6, 8.0, 15.4, 0.8, 26.0), cadre_arrondi(3.0, 14.6, 8.0, 14.2, 1.2, 30.2)], _par(lambda i, k: flanc_cap if k in (2, 6) and i == 0 else ja), "capot_t", 5, bouts=(gr, calandre))
    ec = nomme("echap2", lambda T: (matiere(T, "Metal022", None, 14.0, 1.1, 1.0, 1.0, 0.5), T.c.__imul__(0.9))); tube(o, (5.0, 9.0, 13.2), (5.0, 25.4, 13.2), 0.8, ec, 7, 4, "b", cle="pot_t"); o.cylindre((5.0, 13.0, 13.2), (0, 1, 0), [(1.3, 8.0), (1.3, 0)], 8, nomme("pare_t", lambda T: (al(T), T.mettre(np.where((np.abs((T.t / 1.0) % 1 - 0.5) < 0.22) & (np.abs(T.s - T.w / 2) < T.w * 0.3), -1.0, 9.0), "#141414", 1, haut=-0.1))), D=5, haut=ec, bas=ec, cle="pare_t")
    # cabine
    X0, X1, Z0, Z1, YB, YV, YT = 15.2, 30.6, 11.8, 30.0, 8.0, 13.6, 24.4; ZH = 28.6
    def porte_t(T):
        ja(T); z = T.P[..., 2]; s0 = T.s.copy(); T.s = z - Z0; d = T.rect(3.6, -4, 13.4, T.h_ - 0.6, 0.4); T.mettre(np.abs(d) - 0.08, "#241a08", 0.9, haut=-0.16, rond=0.08); p = lambda T: T.rect(4.2, 0.9, 6.0, 1.6, 0.25); ombre_sous(T, p, 0.45); T.mettre(p(T), "#1f2123", 1, haut=0.3, rond=0.25, brillant=0.4); T.s = s0; pochoir(T, "QUAI B", T.w / 2, 3.2, 1.25, "#23211c", 0.9, 3407); boue(T, 1.2, 0.6, g=3408); [boulon(T, x, T.h_ - 0.5, 0.18, six=False) for x in np.arange(1.0, T.w, 2.6)]
    def nez_t(T): ja(T); T.mettre(np.abs(T.rect(1.2, 1.0, T.w - 1.2, T.h_ - 1.0, 0.4)) - 0.08, "#241a08", 0.7, haut=-0.12); etiquette(T, T.w - 5.4, 1.6, T.w - 1.8, 4.2, "#d9d4c2", "20 KM/H", g=3409, nb=0.4); phare(T, 2.8, 3.2, 1.05)
    o.boite((X0, YB, Z0), (X1, YV, Z1), ja, "r", a=(nez_t, {"D": 6}), g=(ja, {}), d=(porte_t, {"D": 6}), cle="cabine_t", rond=0.3); mo = laque("#cf9a20", 3410, 0.5)
    for x in (X0 + 0.5, X1 - 0.5): o.barre((x, YV - 0.1, Z1 - 0.5), (x, YT, ZH - 0.5), 1.0, 1.0, mo, "ahrb", haut=(0, 0, 1), D=5, cle="montav_t"); o.boite((x - 0.5, YV, Z0), (x + 0.5, YT, Z0 + 1.0), mo, "agdr", D=5, cle="montar_t"); o.boite((x - 0.4, YV, 19.6), (x + 0.4, YT, 20.4), mo, "agdr", D=5, cle="montmi_t")
    o.boite((X0 - 0.5, YT, Z0 - 0.4), (X1 + 0.5, YT + 1.6, ZH + 1.0), ja, "agdr", D=5, h=(nomme("toit_t", lambda T: (laque_photo(T, "#d9d6cb", 3411, 0.4, poussiere_=0.4), [T.mettre(np.abs(T.s - q) - 0.35, None, 1, haut=0.2, rond=0.2) for q in (4.0, 8.0, 12.0)])), {"D": 4}), b=(nomme("plaf_t", lambda T: (T.fond("#b9b3a2"), T.ombre_bord(0.35, 1.8))), {"D": 2}), cle="toit_t", rond=0.35)
    e = 1.0; vitre_vraie(o, [(X0 + e, YT, ZH - 0.3), (X1 - e, YT, ZH - 0.3), (X1 - e, YV, Z1 - 0.3), (X0 + e, YV, Z1 - 0.3)]); vitre_vraie(o, [(X1 - e, YT, Z0 + 0.4), (X0 + e, YT, Z0 + 0.4), (X0 + e, YV, Z0 + 0.4), (X1 - e, YV, Z0 + 0.4)])
    for x, s in ((X0 + 0.35, -1), (X1 - 0.35, 1)):
        for a, b, h in ((Z0 + 1.0, 19.6, 0.0), (20.4, Z1 - 0.9, 1.0)): q = [(x, YT, a), (x, YT, b - (Z1 - ZH) * h), (x, YV, b), (x, YV, a)]; vitre_vraie(o, q if s < 0 else [q[1], q[0], q[3], q[2]])
    percee(o, [(X0 + e, YT, ZH - 0.15), (X1 - e, YT, ZH - 0.15), (X1 - e, YV, Z1 - 0.15), (X0 + e, YV, Z1 - 0.15)], nomme("essuie_t", lambda T: (gomme(T, "#17181a", 3412, 0.1), T.a.__imul__((np.minimum(np.minimum(T.trait(T.w / 2, T.h_, T.w / 2 + 3.0, 2.6, 0.22), T.trait(T.w / 2 + 1.4, 1.2, T.w / 2 + 4.2, 4.4, 0.34)), np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.22) < 0)))), "essuie_t", 8, True)
    # intérieur
    xi0, xi1 = X0 + 0.6, X1 - 0.6; gi = nomme("int_t", lambda T: (matiere(T, "Concrete042A", "#5b5f5c", 20.0, 0.8, 0.0, 0.5, 0.4), T.ombre_bord(0.35, 1.5))); o.plan(sol(xi0, Z0 + 0.5, xi1, Z1 - 0.5, 9.2), caout("#2b2d2f", 3305, 0.5), D=3); o.plan(mur(xi0, 9.2, xi1, YV, Z0 + 0.6), gi, D=3)
    for x, s in ((xi0, 1), (xi1, -1)): q = [(x, YV, Z1 - 0.6), (x, YV, Z0 + 0.5), (x, 9.2, Z0 + 0.5), (x, 9.2, Z1 - 0.6)]; o.plan(q if s > 0 else [q[1], q[0], q[3], q[2]], gi, "flanci_t", 3)
    def bord_t(T): plastique(T, "#2a2c2e", 3413, 0.25); w = T.w; [cadran(T, x, 1.6, 1.0, a) for x, a in ((w - 8.4, 0.55), (w - 5.8, 0.2), (w - 3.4, 0.75))]; [T.mettre(T.rect(0.8 + 1.0 * i, 0.7, 1.45 + 1.0 * i, 1.6, 0.12), ("#c9c5b4", "#b2301f", "#c99a1c")[i % 3], 1, haut=0.2, rond=0.12) for i in range(4)]; [voyant(T, 1.1 + 0.9 * i, 2.5, 0.2, c) for i, c in enumerate(("#58d060", "#d8412a", "#d98a24"))]
    o.boite((xi0, 9.2, 26.4), (xi1, YV + 0.4, Z1 - 1.0), None, "", h=(nomme("dessus_t", lambda T: (plastique(T, "#2a2c2e", 3414, 0.2), poussiere_haut(T, 0.3, "#8d8268", 3415), T.mettre(T.rect(2.0, 0.6, 6.0, 2.0, 0.1), "#d8d2bc", 1), lignes(T, 2.3, 0.8, 5.7, 1.8, 0.42, "#3a3d42", 0.8, 5, 0.16, 0.1))), {"D": 5})); o.plan([(xi1, YV + 0.4, 26.4), (xi0, YV + 0.4, 26.4), (xi0, 10.4, 27.0), (xi1, 10.4, 27.0)], bord_t, D=8)
    siege(o, 22.9, 10.8, 14.6, 6.4, 6.0, 9.0, nomme("siege_t", lambda T: vinyle(T, "#7d5030", 3416, 2.0 if T.w > 3 else None)), "siege_t"); o.boite((20.9, 9.2, 15.4), (24.9, 10.8, 19.4), no, "agd", D=2)
    tube(o, (22.9, 11.0, 26.6), (22.9, 14.4, 24.4), 0.4, no, 5, 3)
    with o.place(22.9, 14.6, 24.2, rx=-40): volant(o, (0, 0, 0), 2.6, no, 10, 0.5, 3, (0, 0, 1))
    amb = nomme("ambre2", lambda T: (T.fond("#d9861c"), T.b.__iadd__(0.5), T.mettre(np.abs((T.s / 0.4) % 1 - 0.5) - 0.12, "#f0b04a", 0.5))); o.cylindre((18.4, 26.0, 14.6), (0, 1, 0), [(0.7, 1.7), (1.0, 1.2), (1.0, 0)], 7, amb, D=5, haut=amb, cle="gyro_t")
    for x, s in ((X0 - 0.2, -1), (X1 + 0.2, 1)): tube(o, (x, 22.4, 28.6), (x + s * 1.0, 22.0, 29.6), 0.18, no, 4, 3, cle="brasr_t"); xa, xb = sorted((x + s * 0.1, x + s * 1.1)); o.boite((xa, 18.0, 29.4), (xb, 22.0, 29.9), no, "agdhb", D=3, r=(nomme("miroir_t", lambda T: (gomme(T, "#1d1f21", 3417, 0.1), T.mettre(T.rect(0.12, 0.2, T.w - 0.12, T.h_ - 0.2, 0.1), "#9fb4ba", 1, brillant=0.7))), {"D": 5}), cle="retro_t")
    o.boite((30.6, 3.4, 15.4), (31.6, 4.0, 20.4), larme, "agdhb", D=4, cle="marche_t")
    o.solide((3, 3, 0, 29, 8, 31), (2.6, 8, 14, 15, 15.4, 30), (15, 8, 11, 31, 26, 30))


def _par(p):
    """Peintre choisi face par face (rang, côté)."""
    f = lambda i, k: p(i, k); f.par_face = True; return f


# ------------------------------------------------------------------------------------------------ traîneau
@meuble("traineau", (1, 1, 1), D=6, matiere="bois")
def traineau(o):
    """Traîneau de charge : patins de frêne cintrés ferrés, ridelles lacées, bâche sanglée, jerrican, pelle."""
    sobre(o)
    bo, bf = bois_n("#a97a48", "#74502c", 3421, "s", 0.45), nomme("patin_b", lambda T: (bois(T, "#8d6238", "#5d3e22", 3422, "s", 0, 0.7, 0.45), T.mettre(T.h_ - T.t - 0.26, "#9ba1a4", 1, haut=0.1) if abs(T.n[0]) > 0.7 else None)); fe = nomme("fer_tr", lambda T: matiere(T, "MetalPlates010", "#7f868a", 20.0, 1.1, 0.4, 1.0, 0.5)); cu = nomme("lien", lambda T: (corde_tex(T, "#a88f62", 3423, 0.5)))
    for x in (3.0, 13.0):
        P = [(x, 4.6, 30.0), (x, 2.2, 28.6), (x, 0.7, 26.0), (x, 0.55, 3.0)]
        for i in range(3): o.barre(P[i], P[i + 1], 1.1, 1.0, bf, "ahrbgd" if i == 0 else ("ahrg" if i == 2 else "ahrb"), D=5, cle=("patin", i))
        for z in (6.0, 14.0, 22.0): o.barre((x, 1.0, z), (x + (0.5 if x < 8 else -0.5), 4.6, z), 1.0, 1.1, bo, "ahrb", haut=(0, 0, 1), D=5, cle="montant_tr"); o.boite((x - 0.8, 3.7, z - 0.75), (x + 0.8, 4.4, z + 0.75), cu, "gda"[:3], D=5, cle="lien")
    for z in (6.0, 14.0, 22.0): o.boite((2.0, 4.5, z - 0.8), (14.0, 5.4, z + 0.8), bo, "agd", D=5, cle="trav_tr", rond=0.2)
    for i, x in enumerate((1.6, 4.4, 7.2, 10.0, 12.8)): o.boite((x, 5.4, 2.6 + 0.4 * (i % 2)), (x + 1.7, 6.0, 26.6 - 0.5 * ((i + 1) % 2)), bois_n("#a97a48", "#74502c", 3424 + i, "s", 0.5), "ahrgd"[:3] + ("g" if i in (0, 3) else "") + ("d" if i in (4, 1) else ""), D=5, cle=("latte", i), rond=0.15)
    # guidon arrière
    for x in (2.6, 13.4): o.barre((x, 5.6, 3.6), (x, 12.6, 1.8 + 0.6), 0.9, 0.9, bf, "ahrb", haut=(0, 0, 1), D=5, cle="mancheron")
    tube(o, (2.2, 12.6, 2.4), (13.8, 12.6, 2.4), 0.5, bf, 6, 5, "hb", cle="barre_tr"); o.boite((5.6, 12.0, 1.8), (10.4, 13.2, 3.0), nomme("cuir_tr", lambda T: (tissu(T, "#5a3420", 3431, 0.04, 0.05, 0.3), T.c.__imul__((0.75 + 0.35 * (np.abs((T.s / 0.6) % 1 - 0.5) < 0.36))[..., None]))), "agdhbr", D=6, rond=0.3)
    # chargement bâché : trois volumes arrondis, sangles
    def bache(T): tissu(T, "#56663a", 3432, 0.05, 0.12, 0.25); T.h += 0.7 * bruit3(T.P, (0.7, 0.9, 0.5), 3433, 3); T.c *= (0.80 + 0.35 * bruit3(T.P, (0.7, 0.9, 0.5), 3433, 3))[..., None]; [T.mettre(np.abs(T.P[..., 2] - z) - 0.42, "#c98f2a", 1, haut=0.25, rond=0.12) for z in (9.4, 17.0, 23.0)]; [T.mettre(np.abs(np.abs(T.P[..., 2] - z) - 0.42) - 0.05, "#5a3d10", 0.8) for z in (9.4, 17.0, 23.0)]; T.mettre(np.abs(T.P[..., 1] - 6.6) - 0.10, "#2f3a20", 0.7, haut=-0.2)
    H = [(7.4, 4.3, 10.6), (8.6, 5.0, 11.8), (16.0, 5.2, 12.2), (18.4, 5.0, 10.6), (24.0, 4.8, 10.2), (25.4, 4.0, 8.8)]; fuseau(o, [cadre_arrondi(8 - w, 8 + w, 6.0, y, 1.3, z) for z, w, y in H], bache, "bache_tr", 5, sauf=(4, 3, 5), bouts=(bache, bache))
    def jer(T): laque_photo(T, "#a8301f", 3434, 0.45, large=0.3); (T.mettre(np.minimum(np.abs(T.trait(0.7, 0.8, T.w - 0.7, T.h_ - 0.8) - 0.16), np.abs(T.trait(T.w - 0.7, 0.8, 0.7, T.h_ - 0.8) - 0.16)) - 0.10, None, 1, haut=0.22, rond=0.12), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.3)) - 0.12, None, 1, haut=0.22, rond=0.12)) if min(T.w, T.h_) > 3 else None
    o.boite((3.6, 6.0, 3.6), (7.4, 11.0, 6.0), jer, "agdhr", D=6, cle="jer_t", rond=0.3); o.boite((4.2, 11.0, 4.2), (5.4, 11.6, 5.4), caout(), "agdhr", D=4)
    pl = nomme("pelle", lambda T: laque_photo(T, "#b3281c", 3435, 0.5, large=0.5))
    tube(o, (11.0, 6.6, 3.6), (11.0, 13.0, 4.8), 0.38, bo, 6, 5, cle="manche_p"); o.plan([(9.2, 10.6, 3.5), (12.8, 10.6, 3.5), (12.4, 6.1, 2.9), (9.6, 6.1, 2.9)], pl, "pelle", 6, double=True)
    o.solide((2, 0, 3, 14, 6, 28), (3, 6, 7, 13, 12, 25))


# ------------------------------------------------------------------------------------------------ nacelle de grande roue
@meuble("grande_nacelle", (2, 2, 2), D=4, matiere="metal")
def grande_nacelle(o):
    """Nacelle de grande roue : caisse à pans coupés crème et rouge, numéro, main courante, banquettes en lattes, volant central, toit rayé à festons."""
    cr, ro, no, al = laque("#e0d8c0", 3441, 0.45), laque("#b3301f", 3442, 0.42), caout(), alu("#b3b7b9", 3443); O_ = lambda m, c, y: [(m + c, y, m), (32 - m - c, y, m), (32 - m, y, m + c), (32 - m, y, 32 - m - c), (32 - m - c, y, 32 - m), (m + c, y, 32 - m), (m, y, 32 - m - c), (m, y, m + c)]
    def caisse(k):
        def f(T):
            laque_photo(T, "#d39a1c", 3444 + k % 4, 0.45, large=0.4, brille=0.30); y = T.P[..., 1]; w = T.w; c = T.c.copy(); laque_photo(T, "#e6dfc8", 3448, 0.35, large=0.3); u = np.abs(T.s - w / 2) / (w / 2); v = y - 8.6 + 2.2 * u ** 2; m = lisse(-0.08, 0.08, v)[..., None]; T.c = c * (1 - m) + T.c * m; T.mettre(np.abs(v + 0.42) - 0.42, "#b3301f", 1, haut=0.08); T.mettre(np.abs(v + 0.98) - 0.07, "#3a1a10", 0.8); T.mettre(np.abs(v - 0.10) - 0.06, "#3a1a10", 0.6)
            if w > 12:
                d = T.disque(w / 2, T.h_ * 0.47, 2.7); T.mettre(d, "#e9e3cf", 1, haut=0.08); T.mettre(np.abs(d + 0.3) - 0.14, "#b3301f", 1); T.texte("12", w / 2, T.h_ * 0.47, 2.7, "#23262a", force=0.95)
                if k == 4: [T.mettre(np.abs(T.s - w / 2 - q) - 0.09, "#2a2418", 0.9, haut=-0.2) for q in (-5.2, 5.2)]; T.mettre(T.rect(w / 2 + 3.6, 3.4, w / 2 + 4.7, 4.1, 0.2), "#c9cdcf", 1, haut=0.3, rond=0.2, brillant=0.5)
            [boulon(T, x, yy, 0.22, six=False) for x in (0.6, w - 0.6) for yy in (1.2, T.h_ / 2, T.h_ - 1.2)]; coulures(T, ((0.6, 1.4), (w - 0.6, 1.4)), g=3449 + k, long=3.0); boue(T, 1.4, 0.5, g=3450)
        return nomme("caisse_n%d" % (k if k == 4 else (0 if k % 2 == 0 else 1)), f)
    fuseau(o, [O_(1.2, 4.4, 14.0), O_(1.2, 4.4, 1.8), O_(2.6, 4.2, 0.3)], _par(lambda i, k: caisse(k) if i == 0 else ro), "caisse_n", 5)
    inte = nomme("int_n", lambda T: (laque_photo(T, "#c9bf9f", 3455, 0.2, poussiere_=0.2), T.ombre_bord(0.3, 1.6))); I = [O_(2.0, 4.2, 1.6), O_(2.0, 4.2, 14.0)]
    for k in range(8): j = (k + 1) % 8; dehors(o, [I[1][k], I[1][j], I[0][j], I[0][k]], np.mean([I[1][k], I[1][j], I[0][j], I[0][k]], 0) * 2 - [16, 8, 16], inte, ("int", k % 2), 2.5)
    larme = nomme("larmee_n", lambda T: (matiere(T, "DiamondPlate008D", "#7f868b", 24.0, 1.1, 0.0, 1.4, 0.7), poussiere_haut(T, 0.35, "#8a7a5c", 3456))); o.bouchon(O_(2.0, 4.2, 1.7)[::-1], larme, "sol_n", 3); o.bouchon(O_(2.6, 4.2, 0.3), nomme("dessous_n", lambda T: laque_photo(T, "#3b4045", 3457, 0.2)), "dessous", 2)
    # main courante, montants, toit
    Hc, Hh = O_(1.6, 4.3, 14.4), O_(1.6, 4.3, 27.8)
    for k in range(8): j = (k + 1) % 8; o.barre(Hc[k], Hc[j], 1.1, 0.9, al, "ahbr", D=3, cle=("courante", k % 2)); o.barre(np.add(Hc[k], [0, 0.2, 0]), Hh[k], 0.9, 0.9, ro, "ahrb", haut=unite_n(np.subtract(Hc[k], [16, 14.4, 16])), D=4, cle="montant_n")
    def pan(k): return nomme("pan%d" % (k % 2), lambda T: (laque_photo(T, "#b3301f" if k % 2 else "#e6dfc8", 3458 + k % 2, 0.35, large=0.35, poussiere_=0.3)))
    fuseau(o, [O_(9.0, 2.6, 31.0), O_(0.4, 4.6, 28.8), O_(0.4, 4.6, 28.0)], _par(lambda i, k: ro if i else rayures_toit), "toit_n", 4); o.bouchon(O_(9.0, 2.6, 31.0), ro, "chapeau", 3); o.bouchon(O_(0.4, 4.6, 28.0)[::-1], nomme("plafond_n", lambda T: (T.fond("#cfc6ac"), T.ombre_bord(0.35, 2.6), [T.mettre(np.abs(T.trait(T.w / 2, T.h_ / 2, T.w / 2 + 15 * math.cos(a), T.h_ / 2 + 15 * math.sin(a))) - 0.25, "#8f8568", 0.7) for a in np.arange(8) * math.pi / 4 + 0.39], T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.8), "#f4e6b8", 1, haut=0.3, rond=0.4))), "plafond", 2.5)
    def feston(T): laque_photo(T, "#e6dfc8", 3461, 0.2); u = (T.s / T.w * max(1, round(T.w / 2.4))) % 1; n = np.floor(T.s / T.w * max(1, round(T.w / 2.4))) % 2; T.c = np.where((n == 0)[..., None], hexa("#b3301f") * (0.85 + 0.25 * bruit3(T.P, 1.0, 3462, 3))[..., None], T.c); T.a[:] = np.where(T.t < T.h_ - 1.15 + 1.1 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)), 1.0, 0.0); T.mettre(np.abs(T.t - (T.h_ - 1.3 + 1.1 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)))) - 0.08, "#c99a2c", 0.9)
    F_ = O_(0.5, 4.6, 28.1)
    for k in range(8): a, b = np.array(F_[k], float), np.array(F_[(k + 1) % 8], float); percee(o, [a, b, b - [0, 2.4, 0], a - [0, 2.4, 0]], feston, ("feston", k % 2), 4)
    # suspension : poutre et paliers
    o.boite((1.0, 30.9, 15.0), (31.0, 31.9, 17.0), laque("#3b4045", 3463, 0.4), "agdhr", D=4); [o.cylindre((x, 31.4, 14.4), (0, 0, 1), [(1.1, 3.2), (1.1, 0)], 8, al, D=4, haut=al, bas=al, cle="palier") for x in (4.0, 28.0)]
    # banquettes en lattes et volant central
    la = lambda T: (bois(T, "#a5562f", "#6f351b", 3464, "s", 0, 0.7, 0.4), T.b.__iadd__(0.1)); la = nomme("latte_n", la)
    for s in (0, 1):
        X = lambda x: x if s == 0 else 32 - x
        for i in range(3): a, b = sorted((X(2.6 + 1.55 * i), X(3.9 + 1.55 * i))); o.boite((a, 7.2, 5.6), (b, 7.8, 26.4), la, "gdarh", D=3.5, cle=("assise_n", i))
        for i in range(2): a, b = sorted((X(2.2), X(2.7))); o.boite((a, 9.2 + 2.2 * i, 5.6), (b, 10.8 + 2.2 * i, 26.4), la, "gdarh", D=3.5, cle=("dos_n", i))
        for z in (7.0, 24.0): a, b = sorted((X(3.0), X(6.6))); o.boite((a, 1.7, z), (b, 7.2, z + 0.9), laque("#3b4045", 3463, 0.4), "agdr", D=3, cle="pied_n")
    tube(o, (16, 1.7, 16), (16, 9.4, 16), 0.7, al, 7, 3); volant(o, (16, 9.8, 16), 3.6, ro, 12, 0.6, 4, (0, 1, 0)); o.cylindre((16, 1.7, 16), (0, 1, 0), [(1.6, 0.6), (2.0, 0)], 8, ro, D=4, haut=ro)
    o.solide((1, 0, 1, 31, 2, 31), (1, 2, 1, 31, 14, 2), (1, 2, 30, 31, 14, 31), (1, 2, 1, 2, 14, 31), (30, 2, 1, 31, 14, 31), (0, 28, 0, 32, 30, 32))


def unite_n(v): v = np.asarray(v, float); v[1] = 0; return tuple(v / max(1e-9, np.linalg.norm(v)))


def rayures_toit(T):
    """Rayures du toit, du bord vers le centre : crème et rouge, coutures dorées."""
    laque_photo(T, "#e6dfc8", 3465, 0.25, large=0.3, poussiere_=0.35); x, z = T.P[..., 0] - 16, T.P[..., 2] - 16; a = np.arctan2(z, x) / math.pi * 8; k = np.floor(a) % 2 == 0; c = hexa("#b3301f") * (0.80 + 0.35 * bruit3(T.P, 0.8, 3466, 3))[..., None]; T.c = np.where(k[..., None], c, T.c); T.mettre(np.abs((a + 0.5) % 1 - 0.5) * np.hypot(x, z) * 0.39 - 0.10, "#c99a2c", 0.8, haut=0.1)


# ------------------------------------------------------------------------------------------------ auto tamponneuse
@meuble("auto_tamponneuse", (1, 1, 1), D=6, matiere="metal")
def auto_tamponneuse(o):
    """Auto tamponneuse : coque pailletée à flammes, pare-chocs de caoutchouc, banquette deux tons, volant, perche et patin de contact (autant de faces qu'avant)."""
    sobre(o); no, ch = caout(), alu("#c5c9cb", 3471)
    def pail(T): laque_photo(T, "#c0261c", 3472, 0.0, large=0.3, brille=0.45, sauf="hbgd"); a = bruit3(T.P, 9.0, 3473, 1); T.c = mel(T.c, hexa("#f5b9a0"), 0.55 * (a > 0.86)); T.c = mel(T.c, hexa("#7d100c"), 0.4 * (a < 0.16))
    def flammes(T): pail(T); z, y = T.P[..., 2], T.P[..., 1]; e = y - 4.4 - 1.5 * np.abs(((z / 3.6) % 1) - 0.5) * 2 * (0.4 + (z - 1) / 14); T.mettre(np.where(y > 3.0, e, 9), "#dfa324", 1, haut=0.03); T.mettre(np.abs(e) - 0.09, "#f3ead0", 0.95); T.mettre(np.abs(y - 7.9) - 0.16, "#c5c9cb", 1, haut=0.25, rond=0.12, brillant=0.5) if T.w > 9 else None
    def bump(T): gomme(T, "#232528", 3474, 0.35); [T.mettre(np.abs(T.t - y) - 0.22, None, 1, haut=0.35, rond=0.2) for y in (0.7, 1.7, 2.7)]; T.mettre(np.abs(T.t - 1.7) - 0.13, "#d8d2c0", 0.9)
    O_ = lambda m, c, y: [(m + c, y, m), (16 - m - c, y, m), (16 - m, y, m + c), (16 - m, y, 16 - m - c), (16 - m - c, y, 16 - m), (m + c, y, 16 - m), (m, y, 16 - m - c), (m, y, m + c)]
    fuseau(o, [O_(-0.8, 3.0, 3.6), O_(-0.8, 3.0, 0.2)], bump, "bump", 5); o.bouchon(O_(-0.8, 3.0, 3.6), no, "dessus_b", 3)
    # coque : flancs d'une pièce, capot plongeant, nez, dossier
    def nez(T): pail(T); w = T.w; [phare(T, x, T.h_ * 0.50, 0.95) for x in (1.9, w - 1.9)]; d = T.rect(3.6, 0.7, w - 3.6, T.h_ - 0.6, 0.3); T.mettre(d, "#141516", 1, haut=-0.2); [T.mettre(np.maximum(np.abs(T.s - x) - 0.14, d + 0.1), "#c5c9cb", 1, haut=0.2, rond=0.1) for x in np.arange(4.1, w - 3.7, 0.62)]
    def dessus_c(T): pail(T); d = T.disque(T.w / 2, T.h_ * 0.50, 1.75); T.mettre(np.abs(T.s - T.w / 2) - 1.0, "#dfa324", 1); T.mettre(d, "#efe8d4", 1, haut=0.05); T.mettre(np.abs(d + 0.22) - 0.11, "#23262a", 1); T.texte("7", T.w / 2, T.h_ * 0.50, 2.2, "#23262a", force=0.95)
    X = lambda s, w: 8 + s * w; P = [(-0.2, 11.4, 7.2), (2.8, 11.4, 7.2), (3.0, 8.2, 7.3), (9.6, 8.6, 7.3), (13.6, 7.6, 7.0), (16.2, 5.6, 5.8)]                       # z, hauteur, demi-largeur
    for i in range(5):
        (z0, y0, w0), (z1, y1, w1) = P[i], P[i + 1]
        if i == 1: continue
        for s in (-1, 1): dehors(o, [(X(s, w0), y0, z0), (X(s, w1), y1, z1), (X(s, w1), 3.4, z1), (X(s, w0), 3.4, z0)], (8, 5, (z0 + z1) / 2), flammes, ("flanc_a", i), 6)
        if i in (0, 3, 4): dehors(o, [(X(-1, w0), y0, z0), (X(1, w0), y0, z0), (X(1, w1), y1, z1), (X(-1, w1), y1, z1)], (8, 0, (z0 + z1) / 2), {0: nomme("haut_d", lambda T: (pail(T), T.mettre(np.abs(T.t - T.h_ / 2) - 0.75, "#dfa324", 1))), 3: dessus_c, 4: pail}[i], ("dessus_a", i), 6)
    dehors(o, [(X(-1, 5.8), 5.6, 16.2), (X(1, 5.8), 5.6, 16.2), (X(1, 5.8), 3.4, 16.2), (X(-1, 5.8), 3.4, 16.2)], (8, 5, 8), nez, "nez_a", 7)
    def arr(T): pail(T); T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.75, "#dfa324", 1); T.texte("7", T.w / 2 - 3.6, 2.3, 2.6, "#efe8d4", force=0.95); [phare(T, x, 2.0, 0.65, "#e04a34") for x in (1.7, T.w - 1.7)]
    dehors(o, [(X(-1, 7.2), 11.4, -0.2), (X(1, 7.2), 11.4, -0.2), (X(1, 7.2), 3.4, -0.2), (X(-1, 7.2), 3.4, -0.2)], (8, 5, 8), arr, "arr_a", 6)
    # habitacle : banquette, flancs intérieurs, tableau de bord
    ve = nomme("skai_a", lambda T: (vinyle(T, "#26282c", 3478, 1.9), T.mettre(np.abs(T.s - T.w / 2) - 2.6, "#d8d0ba", 1), T.c.__imul__((0.72 + 0.28 * (np.abs((T.s / 1.9) % 1 - 0.5) < 0.42))[..., None]))); no_i = nomme("ded_a", lambda T: (T.fond("#2a2c30"), T.ombre_bord(0.4, 1.5)))
    o.plan([(0.8, 11.4, 2.8), (15.2, 11.4, 2.8), (14.0, 6.0, 4.2), (2.0, 6.0, 4.2)], ve, "dossier_a", 5); o.plan([(2.0, 6.0, 4.2), (14.0, 6.0, 4.2), (14.0, 5.6, 8.4), (2.0, 5.6, 8.4)], ve, "assise_a", 5)
    for s in (-1, 1): dehors(o, [(X(s, 7.0), 8.2, 3.0), (X(s, 7.0), 8.6, 9.6), (X(s, 6.2), 4.0, 9.6), (X(s, 6.2), 4.0, 3.0)], (8 + s * 20, 6, 6), no_i, ("int_a", s), 3); o.plan([(X(s, 7.3), 8.2, 3.0), (X(s, 7.3), 8.6, 9.6), (X(s, 7.0), 8.6, 9.6), (X(s, 7.0), 8.2, 3.0)][::-s], ch, ("jonc_a", s), 4)
    o.plan([(15.2, 8.6, 9.6), (0.8, 8.6, 9.6), (0.8, 4.0, 9.6), (15.2, 4.0, 9.6)], nomme("tab_a", lambda T: (plastique(T, "#23262a", 3475, 0.3), cadran(T, T.w / 2 + 3, 1.6, 1.0, 0.4), etiquette(T, 2.0, 1.0, 5.0, 3.0, "#d9b32a", None, g=3476, nb=0.36))), D=6)
    with o.place(8, 8.4, 7.6, rx=-46): volant(o, (0, 0, 0), 1.9, no, 10, 0.45, 3, (0, 0, 1))
    tube(o, (8, 8.6, -0.5), (8, 30.0, -0.5), 0.42, ch, 4, 4, cle="perche"); la = nomme("patin", lambda T: matiere(T, "MetalPlates010", "#a07840", 16.0, 1.0, 0.3, 1.0, 0.5)); o.barre((8, 29.8, -0.6), (8, 31.7, 3.0), 1.8, 0.5, la, "ahrb", D=4, cle="patin"); o.solide((-1, 0, -1, 17, 8, 17), (7.5, 8, -0.7, 8.5, 32, 0.3))


# ------------------------------------------------------------------------------------------------ cheval de manège
@meuble("cheval_carrousel", (1, 1, 1), D=7, matiere="bois")
def cheval_carrousel(o):
    """Cheval de bois au galop : corps sculpté laqué ivoire, crinière et queue dorées, selle rouge à galons, harnais bleu à cabochons, barre torsadée."""
    sobre(o, 3, 4, 6, 8, seuil=0.32)
    def ivoire(T): T.fond("#e8dfca"); T.c = mel(T.c, hexa("#c9a893"), 0.35 * lisse(0.45, 0.8, bruit3(T.P, 0.45, 3481, 3))); T.c = mel(T.c, hexa("#9b9187"), 0.35 * lisse(7.4, 5.4, T.P[..., 1])); T.grain(0.05, 5.0, 3482, 3); craq = np.abs(bruit3(T.P, 2.6, 3483, 3) - 0.5); T.c = mel(T.c, hexa("#7a6a55"), 0.45 * lisse(0.018, 0.0, craq)); T.b += 0.35
    def dore(T): T.fond("#cf9c36"); w = T.s + 0.5 * np.sin(T.t * 1.1) + 0.35 * bruit3(T.P, 0.7, 3484, 3); q = np.abs(np.sin(w * 2.6)); T.c *= (0.82 + 0.24 * q)[..., None]; T.h += 0.12 * q; T.b += 0.35
    bleu = nomme("bleu_ch", lambda T: (laque_photo(T, "#234f8f", 3485, 0.2, large=0.25), T.mettre(np.abs(np.minimum(T.s, T.w - T.s) - 0.14) - 0.09, "#d3a638", 0.9))); iv, do = nomme("ivoire", ivoire), nomme("dore", dore)
    A_ = lambda c, d, a, b, n=8, up=(0, 1, 0): _anneau(c, d, a, b, n, up)
    corps = [A_((8, 9.0, 0.4), (0, 0, 1), 1.3, 1.4), A_((8, 8.9, 1.8), (0, 0, 1), 2.4, 2.4), A_((8, 8.6, 5.0), (0, 0, 1), 2.35, 2.2), A_((8, 8.6, 10.0), (0, 0, 1), 2.4, 2.3), A_((8, 9.0, 13.0), (0, 0, 1), 2.3, 2.6), A_((8, 9.6, 14.8), (0, 0.15, 1), 1.4, 1.8)]
    def robe(T): iv(T); z, y = T.P[..., 2], T.P[..., 1]; [T.mettre(np.abs(z - q) - 0.42, "#234f8f", 1, haut=0.12, rond=0.1) for q in (12.6,)]; [T.mettre(np.abs(np.abs(z - 12.6) - 0.5) - 0.09, "#d3a638", 0.95, haut=0.1) for _ in (0,)]; k = np.hypot((((y + z * 0.0) / 1.6) % 1 - 0.5) * 1.6, z - 12.6) - 0.26; T.mettre(k, "#c5281a", 1, haut=0.2, rond=0.15, brillant=0.6); T.mettre(np.abs(y - 9.2 - 0.02 * (z - 6) ** 2) - 0.30 if z.mean() < 6 else 9 + 0 * z, "#234f8f", 1, haut=0.1)
    fuseau(o, corps, robe, "corps_ch", 6, bouts=(iv, iv))
    # selle et tapis : coquille posée sur le dos
    def selle(T):
        z, y = T.P[..., 2], T.P[..., 1]; laque_photo(T, "#b3261d", 3486, 0.15, large=0.2, brille=0.35); e = np.minimum(np.minimum(z - 4.8, 10.6 - z), y - 7.2); T.mettre(np.abs(e - 0.30) - 0.16, "#d3a638", 1, haut=0.2, rond=0.12); T.mettre(np.abs(e - 0.75) - 0.06, "#e8dfca", 0.8); a = etoile_(z - 7.7, y - 8.6, 0.55); T.mettre(np.where(np.abs(T.n[0]) > 0.6, a, 9), "#d3a638", 1, haut=0.15, rond=0.1)
    S = [_anneau((8, 8.6, z), (0, 0, 1), 2.75, 2.65 + h, 8, (0, 1, 0)) for z, h in ((4.8, 0.0), (6.0, 0.15), (9.4, 0.15), (10.6, 0.1))]; fuseau(o, S, selle, "selle_ch", 6, sauf=(3, 4, 5), bouts=(None, None))
    cu = nomme("cuir_ch", lambda T: (vinyle(T, "#6d3a1f", 3487), T.b.__iadd__(0.1))); o.coussin((6.6, 11.2, 5.6), (9.4, 12.1, 9.8), cu, 0.5, "agdr", D=6, cle="siege_ch"); [o.boite((7.0, 11.8, a), (9.0, 13.0, a + 0.7), nomme("dore_l", lambda T: dore(T)), "agdhr", D=6, cle="pommeau_ch") for a in (5.4, 9.5)]
    # cou, tête, crinière, oreilles
    cou = [A_((8, 10.0, 13.2), (0, 0.7, 0.7), 1.7, 2.3), A_((8, 12.4, 15.6), (0, 0.75, 0.6), 1.25, 1.7), A_((8, 14.2, 17.0), (0, 0.6, 0.8), 1.05, 1.35)]; fuseau(o, cou, iv, "cou_ch", 6, bouts=(None, iv))
    def face_(T):
        iv(T); P = T.P; z, y = P[..., 2], P[..., 1]; m = lambda c, r, co, k=1.0, h=0.0: T.mettre(np.where(np.abs(T.n[0]) > 0.35, np.hypot(z - c[1], y - c[0]) - r, 9), co, k, haut=h, rond=0.1); m((14.6, 17.9), 0.46, "#6d4a35", 0.8, -0.2); m((14.6, 17.9), 0.32, "#17120f", 1, 0.2); m((14.72, 18.0), 0.09, "#ffffff", 1); m((12.6, 21.0), 0.26, "#8c4a40", 0.95, -0.2)
        d = lambda a, b: np.abs((z - a) * 0.80 + (y - b) * -0.60) - 0.20; [T.mettre(d(a, b), "#234f8f", 1, haut=0.12, rond=0.08) for a, b in ((19.9, 13.0), (17.2, 14.6))]; T.c = mel(T.c, hexa("#c98f80"), 0.5 * lisse(20.6, 21.6, z))
    tete = [A_((8, 14.8, 16.6), (0, -0.35, 1), 1.0, 1.3), A_((8, 14.4, 18.0), (0, -0.55, 0.85), 1.05, 1.35), A_((8, 13.2, 19.9), (0, -0.6, 0.8), 0.78, 0.95), A_((8, 12.2, 21.4), (0, -0.6, 0.8), 0.72, 0.80)]; fuseau(o, tete, face_, "tete_ch", 7, bouts=(None, face_))
    for s in (-1, 1): a = np.array([8 + s * 0.6, 15.6, 16.8]); q = [a + [0, 1.5, -0.2]] * 2 + [a + [s * 0.35, 0, 0.35], a + [-s * 0.25, 0, -0.35]]; dehors(o, [a + [0.05, 1.5, -0.2], a + [-0.05, 1.5, -0.2], a + [-s * 0.3 * s, 0, 0.35], a + [s * 0.3 * s, 0, 0.35]], a + [0, 0.5, -2], iv, ("oreille", s), 6, double=True)
    cr = [_anneau((8, y, z), (0, 0.75, 0.55), a, b, 4, (0, 1, -1)) for y, z, a, b in ((15.9, 15.6, 0.35, 0.5), (15.0, 15.0, 0.75, 1.1), (13.0, 13.2, 0.8, 1.2), (11.6, 11.6, 0.4, 0.6))]; fuseau(o, cr, do, "criniere", 6, bouts=(do, do))
    for s in (-1, 1): percee(o, [(8 + s * 1.35, 14.8, 14.4), (8 + s * 1.35, 13.8, 17.4), (8 + s * 1.95, 10.6, 15.8), (8 + s * 1.95, 11.2, 12.8)][::s], nomme("meches%d" % s, lambda T: (dore(T), T.a.__imul__((T.t < T.h_ * (0.72 + 0.28 * np.abs(np.sin(T.s * 2.3 + 0.6)))) & (T.t > 0.0)))), ("meches", s), 7)
    # queue
    qu = [_anneau(c, d, r, r, 4, (0, 1, 0.01)) for c, d, r in (((8, 10.0, 0.6), (0, 0.4, -1), 0.5), ((8, 9.6, -0.6), (0, -0.7, -0.7), 0.95), ((8, 7.4, -1.0), (0, -1, 0.05), 0.9), ((8, 5.2, -0.4), (0, -1, 0.3), 0.25))]; fuseau(o, qu, do, "queue_ch", 6, bouts=(None, do))
    # jambes au galop
    sab = nomme("sabot", lambda T: (T.fond("#8c6a2a"), T.c.__imul__((0.7 + 0.5 * bruit3(T.P, 1.2, 3488, 3))[..., None]), T.b.__iadd__(0.4)))
    for s, L in ((-1, [((6.9, 7.6, 12.6), 1.15), ((6.4, 5.2, 15.8), 0.72), ((6.2, 2.6, 14.6), 0.55), ((6.2, 1.9, 13.6), 0.72)]), (1, [((9.1, 7.6, 12.6), 1.15), ((9.6, 4.4, 14.6), 0.72), ((9.8, 2.6, 17.2), 0.55), ((9.8, 2.2, 18.2), 0.72)]), (-1, [((6.8, 7.8, 3.0), 1.35), ((6.3, 4.8, 1.6), 0.80), ((6.2, 3.4, -0.6), 0.58), ((6.2, 2.6, -1.0), 0.72)]), (1, [((9.2, 7.8, 3.0), 1.35), ((9.7, 4.6, 4.0), 0.80), ((9.8, 2.6, 1.6), 0.58), ((9.8, 1.8, 1.4), 0.72)])):
        P = [np.array(c, float) for c, _ in L]; R = [_anneau(P[i], P[min(i + 1, 3)] - P[max(i - 1, 0)], r * 1.12, r * 1.12, 4, (0, 0, 1)) for i, (_, r) in enumerate(L)]; fuseau(o, R[:3], iv, ("jambe", s, L[0][0][2]), 5); d = P[3] - P[2]; fuseau(o, [R[2], _anneau(P[3] + d / np.linalg.norm(d) * 0.7, d, 0.95, 0.95, 4, (0, 0, 1))], sab, "sabot_ch", 6, bouts=(None, sab))
    def torsade(T): T.fond("#c99f48"); q = (T.t * 0.5 + np.arctan2(T.P[..., 2] - 8, T.P[..., 0] - 8) / (2 * math.pi)) % 1; T.c *= (0.55 + 0.65 * np.abs(np.sin(q * math.pi)) ** 0.7)[..., None]; T.c = mel(T.c, hexa("#f3dc9a"), 0.55 * lisse(0.12, 0.0, np.abs(q - 0.4))); T.b += 0.4
    tube(o, (8, 0, 8), (8, 16, 8), 0.62, torsade, 8, 5, cle="barre_ch"); o.solide((5, 5, 0, 11, 12, 15), (7, 0, 7, 9, 16, 9), (7, 11, 13, 9, 16, 21))


def etoile_(x, y, r): a = np.maximum(np.abs(x), np.abs(y)); return np.minimum(a, np.maximum(np.abs(x + y), np.abs(x - y)) / math.sqrt(2)) - r


def _anneau(c, d, a, b, n, up):
    """Contour ovale : centre, direction, demi-largeur (côté), demi-hauteur, points, dessus."""
    d = np.asarray(d, float); d = d / np.linalg.norm(d); u = np.asarray(up, float); u = u - d * (u @ d); u = u / max(1e-9, np.linalg.norm(u)); w = np.cross(u, d); return [np.asarray(c, float) + w * a * math.sin(2 * math.pi * (k - 0.5) / n) + u * b * math.cos(2 * math.pi * (k - 0.5) / n) for k in range(n)]


# ------------------------------------------------------------------------------------------------ groupe électrogène
@meuble("groupe_electrogene_polaire", (1, 1, 1), D=6, matiere="metal")
def groupe_electrogene(o):
    """Groupe électrogène capoté : tôle jaune à persiennes, pupitre sous volet, prises et câble, berceau d'acier à passages de fourches, échappement à clapet, givre au pied."""
    sobre(o)
    ja, gr, no, al = laque("#cf9a20", 3491, 0.42), laque("#3a3f44", 3492, 0.42), caout(), alu()
    def ber(T): gr(T); [T.mettre(T.rect(x - 1.4, 0.45, x + 1.4, 1.35, 0.15), "#0f1011", 1, haut=-0.4) for x in (T.w * 0.25, T.w * 0.75)] if T.w > 8 else None; T.c = mel(T.c, hexa("#dfe6ea"), 0.7 * lisse(1.2, 0.2, T.h_ - T.t + 1.2 * (bruit3(T.P, 0.9, 3493, 3) - 0.6)))
    o.boite((1.0, 0, 2.0), (15.0, 1.9, 14.0), ber, "agdrh", D=5, rond=0.2, cle="berceau_g")
    def pers(T, x0, x1, y0, y1): n = int((y1 - y0) / 0.72); [(T.mettre(T.rect(x0, y0 + 0.72 * i, x1, y0 + 0.72 * i + 0.40, 0.08), "#121314", 1, haut=-0.3, rond=0.1), T.mettre(T.rect(x0, y0 + 0.72 * i + 0.40, x1, y0 + 0.72 * i + 0.52), "#f0cf74", 0.6)) for i in range(n)]
    def face(T):
        ja(T); w, h = T.w, T.h_; pers(T, 0.9, 6.4, 6.6, h - 1.0); d = T.rect(w - 5.8, 2.6, w - 0.8, h - 1.4, 0.2); T.mettre(d, "#5d6467", 1, haut=-0.2, rond=0.1); T.mettre(np.abs(d) - 0.12, "#23262a", 0.9); x = w - 5.8; [cadran(T, x + a, 3.9, 0.85, b) for a, b in ((1.3, 0.55), (3.6, 0.3))]; T.mettre(T.rect(x + 0.5, 5.2, x + 4.5, 6.3, 0.1), "#1c2a1c", 1); T.texte("230 V", x + 2.5, 5.75, 0.72, "#7fdc7a", force=1)
        T.mettre(T.disque(x + 1.2, 7.4, 0.55), "#c5281a", 1, haut=0.4, rond=0.3, brillant=0.4); T.mettre(np.abs(T.disque(x + 1.2, 7.4, 0.72)) - 0.12, "#d9b32a", 1); [voyant(T, x + 2.5 + 0.8 * i, 7.4, 0.22, c) for i, c in enumerate(("#58d060", "#d98a24", "#d8412a"))]
        for i, c in enumerate(("#234f8f", "#234f8f", "#b3281c")): T.mettre(T.disque(x + 1.0 + 1.5 * i, 9.2, 0.62), "#17181a", 1, haut=0.2, rond=0.1); T.mettre(T.disque(x + 1.0 + 1.5 * i, 9.2, 0.48), c, 1, haut=0.2, rond=0.2)
        T.texte("GR 40", 3.7, 2.7, 1.45, "#23211c", force=0.92); etiquette(T, 1.2, 4.3, 3.6, 6.0, "#d9d4c2", "DIESEL", g=3495, nb=0.36); danger(T, 5.0, 5.1, 1.5); T.c = mel(T.c, hexa("#e2e8eb"), 0.6 * lisse(1.0, 0.1, h - T.t + 1.0 * (bruit3(T.P, 1.1, 3496, 3) - 0.6)))
    def cote(T): ja(T); pers(T, 1.4, T.w - 1.4, 3.0, T.h_ - 2.0); T.mettre(np.abs(T.rect(0.7, 0.9, T.w - 0.7, T.h_ - 0.8, 0.2)) - 0.07, "#241a08", 0.8, haut=-0.12); [boulon(T, x, y, 0.2, six=False) for x in (1.1, T.w - 1.1) for y in (1.3, T.h_ - 1.2)]; T.mettre(T.rect(T.w / 2 - 1.0, 1.5, T.w / 2 + 1.0, 2.2, 0.2), "#1f2123", 1, haut=0.3, rond=0.2)
    def dos(T): ja(T); d = T.rect(2.0, 2.2, T.w - 2.0, T.h_ - 1.8, 0.3); T.mettre(d, "#101112", 1, haut=-0.3); q = (np.abs((T.s / 0.6) % 1 - 0.5) < 0.15) | (np.abs((T.t / 0.6) % 1 - 0.5) < 0.15); T.c = np.where((q & (d < -0.1))[..., None], hexa("#5d6467"), T.c); T.mettre(np.abs(d) - 0.16, "#23262a", 1, haut=0.15); coulures(T, ((2.4, T.h_ - 1.8), (T.w - 2.4, T.h_ - 1.8)), g=3497, long=1.5)
    def dessus(T): ja(T); T.mettre(np.abs(T.rect(1.2, 1.0, T.w - 1.2, T.h_ - 1.0, 0.4)) - 0.09, None, 1, haut=0.2, rond=0.1); T.c = mel(T.c, hexa("#e8edf0"), 0.85 * lisse(0.50, 0.58, bruit3(T.P, 0.45, 3498, 4))); T.b *= 0.5
    o.coussin((1.6, 1.9, 2.6), (14.4, 13.6, 13.4), ja, 0.6, "agdr", D=7, a=face, g=cote, d=cote, r=dos, h=dessus, sa=ja, sg=ja, sd=ja, sr=ja, cle="capot_g")
    ec = nomme("echap3", lambda T: (matiere(T, "Metal022", None, 14.0, 1.1, 1.0, 1.0, 0.5))); o.cylindre((4.0, 13.4, 5.2), (0, 1, 0), [(1.6, 0.7), (1.7, 0)], 9, gr, D=5, haut=gr, cle="bride_g"); o.cylindre((4.0, 14.0, 5.2), (0, 1, 0), [(0.95, 3.8), (0.95, 0)], 8, ec, D=6, haut=no, cle="pot_g")
    with o.place(4.0, 17.8, 6.1, rx=24): o.boite((-1.1, 0, -2.0), (1.1, 0.25, 0.1), ec, "agdhbr", D=5, cle="clapet")
    o.cylindre((11.6, 13.4, 5.0), (0, 1, 0), [(0.9, 0.9), (1.1, 0)], 8, laque("#b3281c", 3499, 0.3), D=6, haut=laque("#b3281c", 3499, 0.3), cle="bouch_g"); [tube(o, (x0, 13.5, 8.0), (x1, 15.0, 8.0), 0.3, gr, 5, 4, cle="anneau_g") for x0, x1 in ((7.0, 7.9), (9.0, 8.1))]; tube(o, (7.7, 15.0, 8.0), (8.3, 15.0, 8.0), 0.3, gr, 5, 4)
    tuyau(o, [(11.4, 5.4, 13.4), (11.8, 4.4, 14.0), (13.6, 2.6, 14.0), (15.0, 0.9, 13.2), (15.3, 0.5, 9.0)], 0.32, nomme("cable_g", lambda T: gomme(T, "#b3281c", 3500, 0.2)), 5, 4); o.solide((1, 0, 2, 15, 13.6, 14))
