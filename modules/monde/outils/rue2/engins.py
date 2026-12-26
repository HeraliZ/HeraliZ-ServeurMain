"""Engins et machines refaits (pompe à essence, chenillette...) : images fines tirées de vraies matières (photos.py), vitres transparentes, intérieur visible.
Identifiants, états, place et collisions d'origine. x à droite, y en haut, avant vers celui qui regarde (z) ; objets de plusieurs cases : coin avant gauche en (0, 0)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

for _n in ("photos", "objets_2"):
    if "rue2_" + _n not in _sys.modules: _d = _iu.spec_from_file_location("rue2_" + _n, _Path(__file__).resolve().parent / (_n + ".py")); _m = _iu.module_from_spec(_d); _sys.modules["rue2_" + _n] = _m; _d.loader.exec_module(_m)
    globals().update({k: v for k, v in vars(_sys.modules["rue2_" + _n]).items() if not k.startswith("_") and k != "FACES"})


# ------------------------------------------------------------------------------------------------ formes communes
def dehors(o, q, centre, p, cle=None, D=6, ao=1.0, exact=True, **k):
    """Face à quatre points, tournée toute seule vers l'extérieur (loin de « centre »)."""
    q = [np.asarray(v, float) for v in q]; n = np.cross(q[1] - q[0], q[3] - q[0]); n = n if np.linalg.norm(n) > 1e-9 else np.cross(q[2] - q[1], q[3] - q[2])
    if -n @ (sum(q) / 4 - np.asarray(centre, float)) < 0: q = [q[1], q[0], q[3], q[2]]
    f = o.plan(q, p, cle, D, ao=ao, **k)
    if exact: f.exact = np.array(q)
    return f


def fuseau(o, anneaux, p, cle, D=6, ferme=True, sauf=(), ao=1.0, bouts=(None, None)):
    """Peau tendue entre des contours successifs, dans n'importe quelle direction ; p : peintre ou (rang, côté) -> peintre ; bouts : peintres des deux extrémités."""
    A_ = [np.asarray(a, float) for a in anneaux]; n = len(A_[0])
    for i, (a, b) in enumerate(zip(A_[:-1], A_[1:])):
        c = (a.mean(0) + b.mean(0)) / 2
        for k in range(n if ferme else n - 1):
            if (i, k) in sauf or k in sauf: continue
            j = (k + 1) % n; q = p(i, k) if getattr(p, "par_face", False) else p; dehors(o, [a[k], a[j], b[j], b[k]], c, q, (cle, i, k), D, ao)
    for a, autre, q, e in ((A_[0], A_[1], bouts[0], 0), (A_[-1], A_[-2], bouts[1], 1)):
        if q is None: continue
        N = np.cross(a[1] - a[0], a[2] - a[1]); d = a.mean(0) - autre.mean(0); o.bouchon(list(a) if -N @ d > 0 else list(a[::-1]), q, (cle, "bout", e), D, ao=ao)


def cadre_arrondi(x0, x1, y0, y1, r, z):
    """Contour rectangulaire aux coins cassés, à plat en z (huit points)."""
    return [(x0 + r, y1, z), (x1 - r, y1, z), (x1, y1 - r, z), (x1, y0 + r, z), (x1 - r, y0, z), (x0 + r, y0, z), (x0, y0 + r, z), (x0, y1 - r, z)]


# ------------------------------------------------------------------------------------------------ pompe à essence
ROUGE_P, CREME = "#c0301f", "#ded8c6"


@meuble("pompe_essence", (1, 2, 1), D=8, matiere="metal")
def pompe_essence(o):
    """Distributeur à deux faces : bandeau rouge, afficheur à cristaux liquides sous sa casquette, consignes, deux pistolets dans leurs étuis, tuyaux, îlot de béton zébré."""
    sobre(o, 3, 4, 6, 8)
    creme = nomme("creme_p", lambda T: laque_photo(T, CREME, 3201, 0.42, 0.0, large=0.35)); rouge = nomme("rouge_p", lambda T: laque_photo(T, ROUGE_P, 3202, 0.42, 0.0, large=0.35, brille=0.30)); noir = nomme("noir_p", lambda T: (gomme(T, "#25272a", 3203, 0.18)))
    # îlot
    def beton(T):
        matiere(T, "Concrete044D", "#a9a498", 26.0, 1.2, 0.4, 1.0, 0.7)
        if abs(T.n[1]) < 0.5: zebra(T, T.rect(-1, -0.2, T.w + 1, 1.55), 2.4); ecailler(T, 0.62, 0.8, nu="Concrete044D", coul="#a9a498"); boue(T, 0.8, 0.6)
        else: d = T.rect(1.5, 1.2, T.w - 1.5, T.h_ - 1.2); T.c = mel(T.c, hexa("#3a3630"), 0.5 * lisse(1.2, 0.0, np.abs(d)) * (d > -0.3)); [T.mettre(T.disque(x, y, r), "#2b2a2c", f) for x, y, r, f in ((3.2, 10.6, 1.0, 0.45), (12.4, 10.9, 0.6, 0.4), (10.6, 11.2, 0.35, 0.5))]
    o.boite((0.4, 0, 2.0), (15.6, 2.0, 14.0), beton, "agdrh", rond=0.25, cle="ilot")
    # caisson du bas : porte de visite, serrure, aération
    def bas(T):
        creme(T); T.mettre(np.maximum(T.rect(-1, 8.6, T.w + 1, 9.9), -9), None, 1); c = T.c.copy(); rouge(T); k = T.m(T.rect(-1, 8.2, T.w + 1, 12)); T.c = c * (1 - k[..., None]) + T.c * k[..., None]
        T.mettre(np.abs(T.t - 8.2) - 0.05, "#5a1a12", 0.6); d = T.rect(0.8, 0.7, T.w - 0.8, 10.2, 0.25); T.mettre(np.abs(d) - 0.09, "#1c1a17", 0.85, haut=-0.16, rond=0.08); T.c *= (1 - 0.18 * lisse(0.5, 0.0, np.abs(d)))[..., None]
        for i in range(6): y = 5.0 + 0.46 * i; T.mettre(T.rect(3.0, y, T.w - 3.0, y + 0.22, 0.08), "#121212", 1, haut=-0.2, rond=0.08); T.mettre(T.rect(3.0, y + 0.22, T.w - 3.0, y + 0.30, 0.02), "#f2ede0", 0.5)
        T.mettre(T.disque(T.w - 1.8, 3.2, 0.42), "#8f9396", 1, haut=0.12, rond=0.15); T.mettre(T.rect(T.w - 1.86, 3.0, T.w - 1.74, 3.45), "#101010", 1); etiquette(T, 1.4, 1.4, 5.2, 4.2, "#d9b32a", None, g=3204, nb=0.42); danger(T, 2.3, 2.6, 1.5)
        coulures(T, ((3.6, 7.8), (6.4, 7.8), (8.6, 7.8), (T.w - 1.8, 3.6)), "#6b4a30", 0.45, 0.22, 2.6, 3205); ecailler(T, 0.30, 0.35, (0.2, 0.7), d=d); boue(T, 1.5, 0.75, g=3206)
    def flanc_bas(T): creme(T); c = T.c.copy(); rouge(T); k = T.m(T.rect(-1, 8.2, T.w + 1, 12)); T.c = c * (1 - k[..., None]) + T.c * k[..., None]; [boulon(T, x, y, 0.24) for x in (0.8, T.w - 0.8) for y in (0.8, T.h_ - 1.0)]; coulures(T, ((0.8, 1.1), (T.w - 0.8, 1.1)), "#6b4a30", 0.5, 0.2, 3.0, 3207); boue(T, 1.8, 0.75, g=3208)
    o.boite((2.0, 2.0, 3.2), (14.0, 13.0, 12.8), None, "", a=(bas, {"cle": "bas"}), r=(bas, {"cle": "bas"}), g=(flanc_bas, {}), d=(flanc_bas, {"miroir": True}), rond=0.25, cle="caisson")
    # caisson du haut : afficheur
    def chiffres(T, txt, x, y, h): T.texte("8" * len(txt), x, y, h, "#2f3a2c", force=0.35); T.texte(txt, x, y, h, "#11160f", force=0.95)
    def face(T):
        creme(T); w = T.w; d = T.rect(0.7, 1.4, w - 0.7, 8.0, 0.35); T.mettre(d, "#1b1d1f", 1, haut=-0.12, rond=0.12, brillant=0.6); T.mettre(np.abs(d) - 0.10, "#8f9396", 0.95, haut=0.12, rond=0.08)
        for i, (t, n, y) in enumerate((("0088.40", "EUROS", 2.75), ("0046.77", "LITRES", 4.65), ("1.89", "PRIX / L", 6.55))):
            x0, x1 = (3.6, w - 1.2) if i < 2 else (6.0, w - 1.2); e = T.rect(x0, y - 0.72, x1, y + 0.72, 0.1); T.mettre(e, "#a9b48f", 1, haut=-0.10, rond=0.08); T.c = mel(T.c, hexa("#c8d2ac"), 0.35 * T.m(e) * lisse(0.3, -0.5, T.t - y)); chiffres(T, t, (x0 + x1) / 2, y, 0.92); T.texte(n, (1.0 + x0) / 2, y, 0.52, "#e6e2d2", force=0.95)
        q = (T.s * 0.8 + T.t) / 6.0; T.c = mel(T.c, hexa("#e8f0f0"), 0.14 * T.m(d + 0.1) * ((np.abs(q - 0.95) < 0.13) | (np.abs(q - 1.25) < 0.035))); fissure(T, w - 3.0, 6.0, 7, 9, 2.4, "#c9d2d0", 2)
        # touches du carburant et consignes
        for i, (c, n) in enumerate((("#2f7a4a", "95"), ("#2a4f86", "98"), ("#c99a1c", "GO"))): x = 1.7 + 2.1 * i; T.c *= (1 - 0.4 * lisse(1.05, 0.7, np.hypot(T.s - x - 0.12, T.t - 9.5 - 0.18)))[..., None]; T.mettre(T.rect(x - 0.85, 8.85, x + 0.85, 10.0, 0.2), c, 1, haut=0.22, rond=0.18, brillant=0.4); T.texte(n, x, 9.42, 0.62, "#f2efe2", force=1)
        etiquette(T, w - 3.5, 8.5, w - 0.6, 10.9, titre="STOP", g=3211, nb=0.36); boue(T, 0.6, 0.4, g=3212)
    def flanc_haut(T): creme(T); T.mettre(T.rect(0.9, 1.0, T.w - 0.9, T.h_ - 0.8, 0.3), None, 1, haut=0.10, rond=0.2); pochoir(T, "4", T.w / 2, 1.95, 1.5, "#a5281f", 0.9, 3213)
    o.boite((2.6, 13.0, 3.8), (13.4, 24.4, 12.2), None, "", a=(face, {"D": 11, "cle": "face"}), r=(face, {"D": 11, "cle": "face"}), g=(flanc_haut, {}), d=(flanc_haut, {}), rond=0.2, cle="hautc"); o.boite((1.85, 12.6, 3.05), (14.15, 13.2, 12.95), rouge, "agdrh", cle="tablette", rond=0.2)
    for z0, z1 in ((12.2, 13.3), (2.7, 3.8)): o.boite((2.9, 23.2, z0), (13.1, 23.9, z1), nomme("casquette", lambda T: inox_photo(T, "#b3b7b9", 3214)), "agdhbr", D=6, cle="casquette", rond=0.15)
    # bandeau : caisson de plastique rouge et enseigne
    def bandeau(T):
        rouge(T); w = T.w; d = T.rect(0.6, 0.55, w - 0.6, T.h_ - 0.7, 0.5); T.mettre(d, "#e9e3cf", 1, haut=0.06, rond=0.10, brillant=0.35); T.mettre(np.abs(d + 0.28) - 0.05, "#c0301f", 0.8); T.c = mel(T.c, hexa("#b59a5e"), 0.30 * T.m(d) * lisse(0.4, 0.8, bruit3(T.P, 0.5, 3215, 3))); T.texte("CARBURANT", w / 2, T.h_ / 2 - 0.1, 1.22, "#a5281f", force=0.95)
        fissure(T, 2.6, 3.8, 5, 7, 1.7, "#5a4a3a", 1); coulures(T, ((1.2, 4.6), (w - 1.4, 4.4)), "#5a3a26", 0.4, 0.2, 1.4, 3216)
    fl = nomme("flancb", lambda T: rouge(T)); o.coussin((1.2, 24.4, 2.8), (14.8, 30.0, 13.2), rouge, 0.8, "agdr", D=6, a=bandeau, r=bandeau, cle="bandeau"); o.boite((4.0, 30.0, 6.0), (12.0, 30.6, 10.0), noir, "agdrh", D=4, cle="chapeau")
    # pistolets, étuis et tuyaux
    def etui(T): noir(T); T.mettre(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.2), "#0d0e0f", 1, haut=-0.3, rond=0.3)
    al = nomme("alu_pist", lambda T: inox_photo(T, "#9da2a5", 3217))
    for s, coul, g in ((1, "#2f7a4a", 3218), (-1, "#c99a1c", 3219)):
        X = lambda x: 8 + s * x; pl = nomme("gaine%d" % g, lambda T, coul=coul, g=g: (gomme(T, coul, g, 0.15), T.b.__iadd__(0.2)))
        o.boite((X(5.4), 15.0, 6.2), (X(6.4), 21.6, 9.8), None, "", **{"d" if s > 0 else "g": (etui, {"cle": "etui"}), "a": (noir, {}), "r": (noir, {}), "h": (noir, {}), "b": (noir, {})}, D=6)
        with o.place(X(6.9), 18.2, 8.0, rz=-s * 6):                          # corps, poignée gainée, canon, pontet
            o.barre((0, -2.6, 0.2), (0, 1.8, 0.0), 1.1, 1.3, pl, "ahrbgd", haut=(s, 0, 0), D=8, cle=("poignee", g), rond=0.25); o.barre((0, 1.4, -0.3), (0, 2.9, 1.3), 1.0, 1.1, al, "ahrbgd", haut=(s, 0, 0), D=8, cle="tete"); tube(o, (0, 2.6, 1.0), (0, 1.4, 3.6), 0.34, al, 6, 7, "b", cle="canon")
            def pontet(T): gomme(T, "#1d1f21", 3220, 0.1); k = np.abs(T.rect(0.4, 0.5, T.w - 0.3, T.h_ - 0.5, 0.7)) - 0.20; g_ = T.trait(T.w * 0.42, 0.7, T.w * 0.60, T.h_ - 1.0, 0.32); T.a = np.where(np.minimum(k, g_) < 0, 1.0, 0.0)
            percee(o, [(0, 1.5, 0.3), (0, 1.5, 2.6), (0, -2.2, 2.6), (0, -2.2, 0.3)], pontet, "pontet", 8)
        T_ = [(X(6.9), 15.6, 8.2), (X(7.0), 12.4, 8.8), (X(7.5), 8.0, 9.4), (X(7.4), 4.6, 9.0), (X(6.9), 3.0, 7.6), (X(6.6), 4.2, 6.0), (X(6.0), 6.4, 5.4)]; tuyau(o, T_, 0.44, nomme("tuyau_p", lambda T: (gomme(T, "#1f2123", 3221, 0.30), T.c.__imul__((0.88 + 0.16 * (np.abs((T.t / 0.5) % 1 - 0.5) < 0.3))[..., None]))), 6, 6)
        o.cylindre((X(5.9), 6.4, 5.4), (s, 0.25, 0), [(0.62, 0.7), (0.75, 0)], 6, al, D=6, haut=al, cle="raccord")
    o.solide((0.4, 0, 2, 15.6, 32, 14))


# ------------------------------------------------------------------------------------------------ chenillette
ROUGE_C, GRIS_C = "#b2301f", "#3c4146"
TRAIN = [(4.6, 9.0), (1.4, 7.4), (0.7, 4.2), (4.2, 0.0), (39.6, 0.0), (43.8, 3.6), (43.6, 7.0), (40.2, 9.0)]                 # contour du train de chenille : (z, y)
GALETS = [(8.4, 2.9, 2.75), (14.9, 2.9, 2.75), (21.4, 2.9, 2.75), (27.9, 2.9, 2.75), (34.4, 2.9, 2.75), (3.7, 4.7, 3.1), (40.4, 4.5, 3.1)]


def flanc_train(T):
    """Côté de la chenille : bande vue de côté, galets de caoutchouc à voile rouge, barbotin denté, boue tassée."""
    z, y = T.P[..., 2], T.P[..., 1]; T.fond("#17181a"); T.c = mel(T.c, hexa("#5d4c34"), 0.55 * lisse(0.35, 0.7, bruit3(T.P, 0.5, 3231, 4)) * lisse(8, 1, y)); T.h -= 0.8
    s, t = T.s, T.t; T.s, T.t = z, -y; b = T.poly([(a, -c) for a, c in TRAIN]); gomme_ = np.abs(b + 0.42) - 0.42; T.mettre(gomme_, "#34363a", 1, haut=0.7, rond=0.3); d = b + 0.95; k = (np.abs(((z + y * 0.5) / 1.5) % 1 - 0.5) < 0.2) & (np.abs(d) < 0.45); T.c = np.where(k[..., None], hexa("#8f9396"), T.c)
    f = T.poly([(9.0, -5.2), (35.0, -5.2), (38.2, -7.4), (6.0, -7.4)]); c0 = T.c.copy(); laque = hexa(GRIS_C) * 1.35; T.mettre(f, laque, 1, haut=0.35, rond=0.2); [T.mettre(np.hypot(z - q, y - 6.3) - 0.55, "#141516", 1, haut=-0.3, rond=0.1) for q in np.arange(11.0, 36.0, 3.0)]; T.mettre(np.abs(f) - 0.05, "#0d0e0f", 0.8)
    for i, (a, c, r) in enumerate(GALETS):
        e = np.hypot(z - a, y - c); T.c *= (1 - 0.5 * lisse(r * 1.25, r * 0.95, e))[..., None]; T.mettre(e - r, "#303236", 1, haut=0.8, rond=0.3); T.c *= np.where((e < r) & (e > r * 0.68), 0.85 + 0.35 * np.sin(e * 9) ** 2, 1.0)[..., None]; c0 = T.c.copy(); matiere(T, "CorrugatedSteel005", ROUGE_C, 14.0, 1.3, 0.1, 0.8, 0.4, dec=(i * 0.3, 0.1)); m = T.m(e - r * 0.66)[..., None]; T.c = c0 * (1 - m) + T.c * m; T.h += 0.25 * lisse(r * 0.66, r * 0.4, e) - 0.5 * lisse(r * 0.42, r * 0.2, e)
        T.mettre(np.abs(e - r * 0.66) - 0.07, "#0c0c0d", 0.9); T.mettre(e - r * 0.24, "#8b8f91", 1, haut=0.5, rond=0.25, brillant=0.3)
        for q in range(6): w = 2 * math.pi * q / 6 + i; h = np.hypot(z - a - r * 0.44 * math.cos(w), y - c - r * 0.44 * math.sin(w)); T.mettre(h - r * (0.13 if i > 4 else 0.055), "#141414" if i > 4 else "#a9adae", 1, haut=-0.3 if i > 4 else 0.15, rond=0.1)
    T.s, T.t = s, t; g = T.t; q = 0.6 * bruit3(T.P, 0.55, 3232, 4) + 0.4 * bruit3(T.P, 2.6, 3233, 3); k = lisse(0.0, 0.12, q - 0.34 - 0.075 * y); T.c = mel(T.c, hexa("#7a6242") * (0.7 + 0.6 * bruit3(T.P, 1.6, 3234, 3))[..., None], 0.62 * k); T.b *= 1 - k


def bande_train(T):
    """Tapis de la chenille : bandes de caoutchouc, barrettes d'aluminium à crampons, une tous les deux points."""
    gomme(T, "#2a2b2d", 3235, 0.4); L = T.t if T.h_ > 0 else T.t; q = ((L + 0.35) / 2.05) % 1; k = np.abs(q - 0.5) - 0.20; T.mettre(k * 2.05, "#8d9294", 1, haut=0.45, rond=0.2, brillant=0.35); T.mettre((np.abs(q - 0.5) - 0.05) * 2.05, "#c3c7c8", 0.8, haut=0.25, rond=0.1); [T.mettre(np.maximum(np.abs(T.s - x) - 0.32, 0 * T.s), "#1c1d1f", 0.9, haut=-0.2) for x in (T.w * 0.28, T.w * 0.72)]
    [T.mettre(np.hypot(T.s - x, (q - 0.5) * 2.05) - 0.20, "#5a5d5f", 1, haut=0.2, rond=0.1) for x in (0.8, T.w * 0.5, T.w - 0.8)]; m = 0.6 * bruit3(T.P, 0.6, 3236, 4) + 0.4 * bruit3(T.P, 3.0, 3237, 3); T.c = mel(T.c, hexa("#6f5a3c"), 0.6 * lisse(0.45, 0.62, m))


def tole_c(coul, g, ecaille=0.42, bas=0.0): return nomme("tole_c%d" % g, lambda T: laque_photo(T, coul, g, ecaille, bas, large=0.45, brille=0.28))


@meuble("chenillette", (2, 1, 3), D=6, matiere="metal")
def chenillette(o):
    """Chenillette de base polaire : deux trains de chenilles, cabine vitrée où l'on voit sièges, tableau de bord et leviers, plateau chargé, lame à neige."""
    ro = tole_c(ROUGE_C, 3241); gr = tole_c(GRIS_C, 3242, 0.40); no = nomme("noir_c", lambda T: gomme(T, "#26282b", 3243, 0.25)); al = nomme("alu_c", lambda T: inox_photo(T, "#a4a9ab", 3244)); larme = nomme("larmee_c", lambda T: (matiere(T, "DiamondPlate008D", "#8f9599", 26.0, 1.2, 0.0, 1.5, 0.7), poussiere_haut(T, 0.30, "#8a7a5c", 3245)))
    # trains de chenilles
    for x0, x1 in ((0.4, 8.2), (23.8, 31.6)):
        for i in range(8): (z0, y0), (z1, y1) = TRAIN[i], TRAIN[(i + 1) % 8]; dehors(o, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], ((x0 + x1) / 2, 4.5, 22), bande_train, ("bande", i), 5, 0.6, False)
        for x, s in ((x0, -1), (x1, 1)): L = [(x, y, z) for z, y in TRAIN]; N = np.cross(np.subtract(L[1], L[0]), np.subtract(L[2], L[1])); o.bouchon(L if -N[0] * s > 0 else L[::-1], flanc_train, "flanc" if (x0 < 8) == (s < 0) else ("flancint",), 6 if (x0 < 8) == (s < 0) else 2, ao=0.5)
    # garde-boue en tôle larmée
    def bavolet(T): gr(T); zebra(T, T.rect(-1, 0.15, T.w + 1, T.h_ - 0.15), 2.0) if T.w < 12 else None; ecailler(T, 0.45, 0.3)
    for x0, x1 in ((0.0, 9.0), (23.0, 32.0)): o.boite((x0, 9.6, 1.6), (x1, 10.4, 42.6), gr, "agdr", D=5, h=(larme, {"D": 5}), a=(bavolet, {"D": 6}), r=(bavolet, {"D": 6}), cle="gardeboue", rond=0.12)
    # châssis, attelage arrière, calandre basse
    def ventre(T): gr(T); [boulon(T, x, 1.2, 0.35) for x in np.arange(1.4, T.w - 1, 3.0)]; boue(T, 3.0, 0.8, g=3246)
    o.boite((8.2, 3.0, 2.4), (23.8, 10.4, 43.0), ventre, "ar", D=5, cle="chassis"); o.boite((14.2, 4.0, 0.2), (17.8, 6.2, 2.4), gr, "gdhbr", D=5); o.cylindre((16, 6.2, 1.2), (0, 1, 0), [(0.5, 1.4), (0.7, 1.0), (0.5, 0)], 6, al, D=6, haut=al)
    # plateau arrière : capot moteur
    def capot_f(T):
        ro(T); T.mettre(np.abs(T.rect(1.0, 0.9, T.w - 1.0, T.h_ - 0.8, 0.3)) - 0.08, "#2a0d08", 0.8, haut=-0.14, rond=0.08); d = T.rect(2.2, 1.9, 8.2, T.h_ - 1.9, 0.2); T.mettre(d, "#101112", 1, haut=-0.2); [T.mettre(np.maximum(T.rect(2.3, 2.1 + 0.62 * i, 8.1, 2.1 + 0.62 * i + 0.36, 0.08), 0 * T.s - 9), "#a32a1b", 1, haut=0.35, rond=0.18) for i in range(int((T.h_ - 4.2) / 0.62) + 1)]
        [boulon(T, x, y, 0.22, six=False) for x in (1.5, T.w - 1.5) for y in (1.4, T.h_ - 1.3)]; T.mettre(T.rect(9.4, 4.0, 10.6, 4.5, 0.2), "#1c1d1f", 1, haut=0.25, rond=0.15); coulures(T, ((9.9, 4.6), (1.5, 1.8), (T.w - 1.5, 1.8)), g=3247, long=3.0)
    def arriere(T):
        ro(T); w = T.w; d = T.rect(3.2, 1.6, w - 3.2, T.h_ - 2.2, 0.3); T.mettre(np.abs(d) - 0.22, "#1a1b1c", 1, haut=0.15, rond=0.1); T.mettre(d, "#0f1011", 1, haut=-0.2); q = (np.abs((T.s / 0.62) % 1 - 0.5) < 0.17) | (np.abs((T.t / 0.62) % 1 - 0.5) < 0.17); T.c = np.where((q & (d < -0.1))[..., None], hexa("#6d7274"), T.c); T.h += 0.12 * (q & (d < -0.1))
        for s in (0, 1): x = 1.7 if not s else w - 1.7; T.mettre(T.rect(x - 0.9, 2.0, x + 0.9, 3.7, 0.2), "#3a0c08", 1); T.mettre(T.rect(x - 0.75, 2.15, x + 0.75, 3.55, 0.15), "#d8412a", 1, haut=0.2, rond=0.3, brillant=0.6); T.mettre(T.rect(x - 0.75, 4.1, x + 0.75, 5.0, 0.15), "#d98a24", 1, haut=0.15, rond=0.2, brillant=0.5)
        pochoir(T, "04", w - 2.0, 7.2, 1.7, "#e8e2d0", 0.92, 3248); etiquette(T, 0.7, 6.0, 2.8, 8.0, "#d9b32a", None, g=3249, nb=0.36)
    o.boite((7.0, 10.4, 2.6), (25.0, 19.6, 16.4), ro, "", a=None, r=(arriere, {"D": 7}), g=(capot_f, {"D": 6}), d=(capot_f, {"D": 6}), h=(nomme("plateau", lambda T: (gr(T), T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.3)) - 0.10, None, 1, haut=0.2, rond=0.1), poussiere_haut(T, 0.35, "#a39878", 3250))), {"D": 5}), cle="capot", rond=0.35)
    # chargement : jerricans, bâche roulée et corde, coffre
    def jerrican(T): laque_photo(T, "#a32c1e", 3251, 0.45, large=0.3); (T.mettre(np.minimum(np.abs(T.trait(0.7, 0.8, T.w - 0.7, T.h_ - 0.8) - 0.16), np.abs(T.trait(T.w - 0.7, 0.8, 0.7, T.h_ - 0.8) - 0.16)) - 0.10, None, 1, haut=0.22, rond=0.12), T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.3)) - 0.12, None, 1, haut=0.22, rond=0.12)) if T.h_ > 3 and T.w > 2 else None
    for i, x in enumerate((9.2, 13.4)): o.boite((x, 19.6, 11.4), (x + 3.6, 24.4, 13.6), jerrican, "agdhr", D=6, cle="jerrican", rond=0.25); o.boite((x + 0.5, 24.4, 12.0), (x + 1.9, 24.9, 13.0), no, "agdh", D=5, cle="bouchon_j"); o.boite((x + 2.2, 24.4, 12.3), (x + 3.2, 24.8, 12.7), nomme("anse_j", lambda T: laque_photo(T, "#8a2419", 3252, 0.3)), "agdh", D=5, cle="anse_j")
    def bache(T): tissu(T, "#4c5a35", 3253, 0.05, 0.14, 0.25); T.h += 0.5 * bruit3(T.P, (0.9, 0.9, 0.9), 3254, 3); [T.mettre(np.abs(T.P[..., 0] - x) - 0.24, "#b59a62", 1, haut=0.25, rond=0.15) for x in (10.2, 16.0, 21.8)]
    def rouleau(T): tissu(T, "#435030", 3255, 0.05, 0.05, 0.2); r = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); q = (r * 1.7 + a / (2 * math.pi)) % 1; T.c *= (0.55 + 0.6 * lisse(0.0, 0.5, np.abs(q - 0.5) * 2))[..., None]
    o.cylindre((8.0, 21.5, 7.4), (1, 0, 0), [(1.9, 16.0), (1.9, 0)], 9, bache, D=5, haut=rouleau, bas=rouleau, cle="bache")
    coffre = nomme("coffre_c", lambda T: (laque_photo(T, "#c98f1e", 3256, 0.45, large=0.35), T.mettre(np.abs(T.t - 1.2) - 0.07, "#2a1c08", 0.8, haut=-0.1), pochoir(T, "OUTILS", T.w / 2, 2.4, 1.0, "#23201a", 0.9, 3257) if T.w > 5 and T.h_ > 3 else None)); o.boite((18.0, 19.6, 11.0), (24.0, 23.2, 14.4), coffre, "agdhr", D=6, rond=0.2)
    # cabine : caisse basse, montants, toit, vitres vraies, intérieur
    X0, X1, Z0, Z1, YB, YV, YT = 5.6, 26.4, 16.4, 37.6, 10.4, 16.6, 25.4; ZH = 35.0                    # bas des vitres, haut des vitres ; le pare-brise recule de Z1 à ZH
    def porte_c(T):
        ro(T); z = T.P[..., 2]; g = T.f.n[0] < 0; u = (z - Z0) if g else (Z1 - z); u = z - Z0; s0 = T.s.copy(); T.s = u; d = T.rect(8.4, -4, 18.6, T.h_ - 0.7, 0.4); T.mettre(np.abs(d) - 0.08, "#240b07", 0.9, haut=-0.16, rond=0.08); T.c *= (1 - 0.15 * lisse(0.5, 0, np.abs(d)))[..., None]; p = lambda T: T.rect(9.2, 1.0, 11.0, 1.7, 0.25); ombre_sous(T, p, 0.45); T.mettre(p(T), "#1f2123", 1, haut=0.3, rond=0.25, brillant=0.4); T.mettre(T.disque(11.5, 1.35, 0.22), "#a9adae", 1); [T.mettre(T.rect(18.3, y, 18.9, y + 0.9, 0.1), "#7a2015", 1, haut=0.3, rond=0.2) for y in (0.6, 4.2)]
        T.s = s0; c = T.w - (13.6) if not g else 13.6; pochoir(T, "BASE 4", c if g else T.w - 13.6 + 0.0, 3.5, 1.35, "#e8e2d0", 0.92, 3258); coulures(T, (((9.6 if g else T.w - 9.6), 1.8),), g=3259, long=2.4); [boulon(T, x, T.h_ - 0.55, 0.2, six=False) for x in np.arange(1.0, T.w, 2.4)]; boue(T, 1.4, 0.7, g=3260)
    def nez(T):
        ro(T); w = T.w; d = T.rect(5.6, 1.3, w - 5.6, T.h_ - 1.2, 0.3); T.mettre(d, "#101112", 1, haut=-0.25, rond=0.15); [T.mettre(np.maximum(np.abs(T.t - y) - 0.16, d + 0.15), "#8b9092", 1, haut=0.25, rond=0.12) for y in np.arange(1.9, T.h_ - 1.4, 0.75)]; T.mettre(np.abs(d) - 0.14, "#a9aeb0", 1, haut=0.15, rond=0.1)
        for x in (2.9, w - 2.9): T.c *= (1 - 0.4 * lisse(2.4, 1.6, np.hypot(T.s - x, T.t - 3.1 - 0.2)))[..., None]; T.mettre(T.disque(x, 3.0, 1.75), "#1b1c1e", 1, haut=0.2, rond=0.2); T.mettre(np.abs(T.disque(x, 3.0, 1.52)) - 0.13, "#b9bec0", 1, haut=0.15, rond=0.1); r = np.hypot(T.s - x, T.t - 3.0); T.c = np.where((r < 1.38)[..., None], mel(hexa("#f0ead0"), hexa("#8d9494"), lisse(0.1, 1.35, r)) * (0.85 + 0.22 * (np.abs((T.s / 0.32) % 1 - 0.5) < 0.3))[..., None], T.c); T.b = np.where(r < 1.38, 0.7, T.b)
        coulures(T, ((5.4, 1.4), (w - 5.4, 1.4)), g=3261, long=2.6); boue(T, 1.6, 0.7, g=3262)
    o.boite((X0, YB, Z0), (X1, YV, Z1), None, "", a=(nez, {"D": 7}), g=(porte_c, {"D": 7}), d=(porte_c, {"D": 7}), cle="cabine", rond=0.3)
    # montants
    mo = tole_c(ROUGE_C, 3263, 0.5); nn = nomme("joint_c", lambda T: gomme(T, "#1d1f21", 3264, 0.1))
    for x in (X0 + 0.55, X1 - 0.55): o.barre((x, YV - 0.1, Z1 - 0.55), (x, YT, ZH - 0.55), 1.1, 1.1, mo, "ahrb", haut=(0, 0, 1), D=6, cle="montav"); o.boite((x - 0.55, YV, Z0), (x + 0.55, YT, Z0 + 1.1), mo, "agdr", D=6, cle="montar"); o.boite((x - 0.45, YV, 25.0), (x + 0.45, YT, 26.0), mo, "agdr", D=6, cle="montmi")
    o.boite((X0 - 0.4, YT, Z0 - 0.5), (X1 + 0.4, YT + 1.6, ZH + 1.2), ro, "", a=(ro, {}), g=(ro, {}), d=(ro, {}), r=(ro, {}), h=(nomme("toit_c", lambda T: (laque_photo(T, "#d9d6cb", 3265, 0.4, poussiere_=0.4), [T.mettre(np.abs(T.t - q) - 0.35, None, 1, haut=0.2, rond=0.2) for q in (4.0, 9.0, 14.0)], pochoir(T, "04", T.w / 2, 11.5, 3.4, ROUGE_C, 0.85, 3266))), {"D": 5}), b=(nomme("plafond_c", lambda T: (T.fond("#b9b3a2"), T.ombre_bord(0.35, 1.8), voile(T, 0.1, 3267))), {"D": 2}), cle="toit", rond=0.35)
    # vitres
    e = 1.1; vitre_vraie(o, [(X0 + e, YT, ZH - 0.35), (X1 - e, YT, ZH - 0.35), (X1 - e, YV, Z1 - 0.35), (X0 + e, YV, Z1 - 0.35)]); vitre_vraie(o, [(X1 - e, YT, Z0 + 0.4), (X0 + e, YT, Z0 + 0.4), (X0 + e, YV, Z0 + 0.4), (X1 - e, YV, Z0 + 0.4)])
    for x, s in ((X0 + 0.35, -1), (X1 - 0.35, 1)):
        for a, b, h in ((Z0 + 1.1, 25.0, 0.0), (26.0, Z1 - 1.0, 1.0)): q = [(x, YT, a), (x, YT, b - (Z1 - ZH) * h), (x, YV, b), (x, YV, a)]; vitre_vraie(o, q if s < 0 else [q[1], q[0], q[3], q[2]])
    percee(o, [(X0 + e, YT, ZH - 0.2), (X1 - e, YT, ZH - 0.2), (X1 - e, YV, Z1 - 0.2), (X0 + e, YV, Z1 - 0.2)], nomme("essuie", lambda T: (gomme(T, "#17181a", 3268, 0.1), T.a.__imul__((np.minimum(np.minimum(T.trait(5.2, T.h_, 9.4, 1.8, 0.22), T.trait(7.4, 0.9, 10.6, 3.2, 0.34)), np.minimum(T.trait(T.w - 7.6, T.h_, T.w - 4.0, 2.4, 0.22), T.trait(T.w - 5.6, 1.2, T.w - 2.6, 3.6, 0.34))) < 0) | (np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) < 0.22)))), "essuie", 9, True)
    # intérieur : plancher, cloison, tableau de bord, volant, leviers, sièges, radio
    g_i = nomme("interieur", lambda T: (matiere(T, "Concrete042A", "#5b5f5c", 20.0, 0.8, 0.0, 0.5, 0.4), T.ombre_bord(0.35, 1.5))); xi0, xi1 = X0 + 0.7, X1 - 0.7
    o.plan(sol(xi0, Z0 + 0.6, xi1, Z1 - 0.6, 12.0), nomme("tapis", lambda T: (gomme(T, "#2b2d2f", 3271, 0.5), T.c.__imul__((0.85 + 0.25 * (np.abs((T.s / 0.7) % 1 - 0.5) < 0.25))[..., None]))), D=4); o.plan(mur(xi0, 12.0, xi1, YV, Z0 + 0.7), g_i, D=4)
    for x, s in ((xi0, 1), (xi1, -1)): q = [(x, YV, Z1 - 0.7), (x, YV, Z0 + 0.6), (x, 12.0, Z0 + 0.6), (x, 12.0, Z1 - 0.7)]; o.plan(q if s > 0 else [q[1], q[0], q[3], q[2]], g_i, "flanci", 4)
    def planche_bord(T):
        plastique(T, "#2a2c2e", 3272, 0.25); T.h += 0.1 * bruit3(T.P, 3.0, 3273, 2); w = T.w; [cadran(T, x, 1.35, 0.95, a, "#e8e4d2") for x, a in ((w - 6.6, 0.55), (w - 4.2, 0.2))]; cadran(T, w - 2.2, 1.35, 0.7, 0.75)
        for i in range(8): T.mettre(T.rect(1.0 + 1.05 * i, 0.6, 1.7 + 1.05 * i, 1.5, 0.12), ("#c9c5b4", "#b2301f", "#c9c5b4", "#c99a1c")[i % 4], 1, haut=0.2, rond=0.12)
        for i, c in enumerate(("#58d060", "#d8412a", "#d98a24", "#58d060", "#3a3a3a")): voyant(T, 1.4 + 1.0 * i, 2.35, 0.24, c, c != "#3a3a3a")
        etiquette(T, 6.6, 1.8, 10.4, 3.0, "#d9b32a", None, g=3274, nb=0.34)
    o.boite((xi0, 12.0, 33.4), (xi1, YV + 0.6, Z1 - 1.2), nomme("bord_c", lambda T: plastique(T, "#2a2c2e", 3275, 0.2)), "gd", D=4, h=(nomme("dessus_bord", lambda T: (plastique(T, "#2a2c2e", 3275, 0.2), poussiere_haut(T, 0.3, "#8d8268", 3276), T.mettre(T.rect(9.0, 0.7, 13.2, 3.0, 0.1), "#d8d2bc", 1), lignes(T, 9.3, 0.9, 12.9, 2.8, 0.42, "#3a3d42", 0.8, 5, 0.16, 0.1))), {"D": 6})); o.plan([(xi1, YV + 0.6, 33.4), (xi0, YV + 0.6, 33.4), (xi0, 13.4, 34.0), (xi1, 13.4, 34.0)], planche_bord, D=9)
    si = nomme("siege_c", lambda T: vinyle(T, "#8a5a34", 3277, 2.2 if T.w > 4 else None))
    for x in (10.6, 21.4):
        o.coussin((x - 3.0, 13.4, 22.4), (x + 3.0, 15.6, 28.4), si, 0.7, "agdr", D=5, cle="assise"); o.boite((x - 2.0, 12.0, 23.4), (x + 2.0, 13.4, 27.4), no, "agd", D=3, cle="pied_s")
        with o.place(x, 15.0, 22.9, rx=-10): o.coussin((-2.9, 0, -1.1), (2.9, 8.0, 0.9), si, 0.7, "agdr", D=5, cle="dossier"); o.coussin((-1.5, 8.2, -0.8), (1.5, 10.0, 0.7), si, 0.5, "agdr", D=5, cle="tete")
    with o.place(21.4, 17.2, 31.8, rx=-52): volant(o, (0, 0, 0), 2.3, no, 10, 0.5, 3, (0, 0, 1))
    tube(o, (21.4, 14.6, 33.6), (21.4, 17.0, 32.0), 0.35, no, 5, 4); [(tube(o, (x, 12.0, 29.6), (x + 0.3, 16.6, 28.8), 0.22, al, 5, 5, cle="levier"), o.cylindre((x + 0.3, 16.5, 28.8), (0, 1, 0), [(0.35, 0.9), (0.5, 0.5), (0.35, 0)], 6, nomme("pommeau", lambda T: (T.fond("#a5281f"), T.b.__iadd__(0.4))), D=6, haut=nomme("pommeau", lambda T: (T.fond("#a5281f"), T.b.__iadd__(0.4))), cle="pommeau")) for x in (15.4, 16.6)]
    def poste(T): plastique(T, "#1f2224", 3278, 0.25); T.mettre(T.rect(0.4, 0.4, 2.4, 1.2, 0.1), "#7fc58a", 0.95); T.texte("16", 1.4, 0.8, 0.6, "#143018", force=1); [T.mettre(T.disque(x, 0.9, 0.3), "#8b8f90", 1, haut=0.2, rond=0.15) for x in (3.1, 4.0)]
    o.boite((13.6, YT - 2.0, 32.0), (18.4, YT - 0.2, 34.0), nomme("poste_c", lambda T: plastique(T, "#1f2224", 3278, 0.25)), "gdb", D=4, r=(poste, {"D": 9})); fil(o, [(17.6, YT - 1.6, 32.0), (18.6, YT - 4.4, 31.0), (18.2, YT - 3.0, 30.2)], 0.14, no, 4, 4)
    # rampe de phares, gyrophare, échappement, rétroviseurs, marchepieds, mains courantes
    def rampe_(T): no(T); [(T.mettre(np.abs(T.disque(T.w * (i + 0.5) / 4, T.h_ / 2, 0.86)) - 0.10, "#b9bec0", 1, haut=0.15), T.mettre(T.disque(T.w * (i + 0.5) / 4, T.h_ / 2, 0.78), "#f2ecd0", 1, haut=0.1, rond=0.6, brillant=0.7)) for i in range(4)]
    o.boite((8.0, 27.0, 33.4), (24.0, 29.0, 34.8), no, "gdhr", D=4, a=(rampe_, {"D": 7})); o.cylindre((22.6, 27.0, 20.0), (0, 1, 0), [(0.7, 1.9), (1.0, 1.4), (1.0, 0)], 7, nomme("ambre", lambda T: (T.fond("#d9861c"), T.b.__iadd__(0.5), T.mettre(np.abs((T.s / 0.4) % 1 - 0.5) - 0.12, "#f0b04a", 0.5))), D=6, haut=nomme("ambre", lambda T: (T.fond("#d9861c"), T.b.__iadd__(0.5))), cle="gyro")
    ec = nomme("echap", lambda T: (matiere(T, "Metal022", None, 14.0, 1.1, 1.0, 1.0, 0.5), T.c.__imul__(0.85))); tube(o, (8.6, 19.4, 14.6), (8.6, 28.6, 14.6), 0.75, ec, 7, 5, "b", cle="pot"); o.cylindre((8.6, 20.6, 14.6), (0, 1, 0), [(1.15, 5.0), (1.15, 0)], 7, nomme("pare_ch", lambda T: (al(T), T.mettre(np.where((np.abs((T.t / 0.9) % 1 - 0.5) < 0.22) & (np.abs(T.s - T.w / 2) < T.w * 0.3), -1.0, 9.0), "#141414", 1, haut=-0.1))), D=6, haut=ec, bas=ec, cle="pare_ch")
    for s in (-1, 1): x = 16 + s * 10.8; o.barre((x, 22.4, 35.4), (x + s * 2.4, 22.8, 36.4), 0.3, 0.3, no, "ahrb", D=4, cle=("bras_r", s)); o.boite((min(x + s * 1.6, x + s * 3.4), 20.4, 36.0), (max(x + s * 1.6, x + s * 3.4), 23.6, 36.7), no, "agdhb", D=4, cle="retro", r=(nomme("miroir_c", lambda T: (no(T), T.mettre(T.rect(0.2, 0.2, T.w - 0.2, T.h_ - 0.2, 0.2), "#9fb4ba", 1, brillant=0.7))), {"D": 6}))
    # lame à neige : tôle cintrée, lisière d'usure, bras
    def lame(T): y = T.P[..., 1]; laque_photo(T, "#c9921c", 3281, 0.60, large=0.7, sauf="bgd" if y.max() > 9.5 else "hbgd"); c = T.c.copy(); matiere(T, "MetalPlates010", "#8f9396", 20.0, 1.2, 0.6, 1.0, 0.5); k = lisse(3.0, 1.5, y + 1.6 * (bruit3(T.P, 0.5, 3282, 3) - 0.5)); T.c = mel(c, T.c, k); rayures(T, 14, 3283, 0.35, 5.0); [boulon(T, x, T.h_ - 0.6, 0.34) for x in np.arange(2.0, T.w, 4.0)] if y.min() < 1 else None
    PL = [(10.2, 47.6), (7.2, 46.4), (3.2, 46.0), (0.3, 47.4)]
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(PL[:-1], PL[1:])): o.plan([(0.2, y0, z0), (31.8, y0, z0), (31.8, y1, z1), (0.2, y1, z1)], lame, ("lame", i), 5); o.plan([(31.8, y0, z0 - 0.5), (0.2, y0, z0 - 0.5), (0.2, y1, z1 - 0.5), (31.8, y1, z1 - 0.5)], gr, ("lamed", i), 3)
    o.plan([(0.2, 10.2, 47.1), (31.8, 10.2, 47.1), (31.8, 10.2, 47.6), (0.2, 10.2, 47.6)], lame, D=4)
    for x in (10.4, 20.0): o.barre((x + 0.8, 5.4, 43.0), (x + 0.8, 5.0, 45.9), 1.6, 1.8, gr, "ahrb", D=4, cle="bras_l")
    o.solide((0, 0, 0, 32, 10.4, 44), (5.6, 10.4, 2.6, 26.4, 27, 37.6), (0, 0, 44, 32, 10, 48))
