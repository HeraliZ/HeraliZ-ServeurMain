"""Machines et petits engins refaits : lavage auto, présentoir d'huile, station météo, pompe, treuil, crochet de grue, berlines de mine, butoir, rails de manège, puits,
basket, tas de charbon. Même méthode qu'engins.py ; identifiants, états, place et collisions d'origine. Avant vers z."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

for _n in ("engins_2", "objets_1"):
    if "rue2_" + _n not in _sys.modules: _d = _iu.spec_from_file_location("rue2_" + _n, _Path(__file__).resolve().parent / (_n + ".py")); _m = _iu.module_from_spec(_d); _sys.modules["rue2_" + _n] = _m; _d.loader.exec_module(_m)
_A, _B = _sys.modules["rue2_objets_1"], _sys.modules["rue2_engins_2"]
globals().update({k: v for k, v in vars(_A).items() if not k.startswith("_") and k != "FACES"}); globals().update({k: v for k, v in vars(_B).items() if (not k.startswith("_") or k in ("_par", "_anneau")) and k != "FACES"})


# ------------------------------------------------------------------------------------------------ station de lavage
@meuble("rouleau_lavage", (1, 2, 1), D=5, matiere="metal")
def rouleau_lavage(o):
    """Brosse de portique : poils bleus en faisceaux, spirale jaune, arbre d'inox, moteur sous carter, poutre et rail."""
    def poils(T): y, a = T.P[..., 1], np.arctan2(T.P[..., 2] - 8, T.P[..., 0] - 8) / (2 * math.pi); sp = np.abs(((y / 10.5 + a) % 1) - 0.5) < 0.12; T.c = np.where(sp[..., None], hexa("#d9b02c"), hexa("#1f5fae")) * np.ones(T.c.shape); n = np.random.default_rng(6301).random((400, 3)); q = bruit3(P3(T.P[..., 0] * 5, y * 0.30, T.P[..., 2] * 5), 1.0, 6302, 3); r = bruit3(P3(T.P[..., 0] * 9, y * 0.8, T.P[..., 2] * 9), 1.0, 6303, 2); T.c *= (0.40 + 0.80 * q + 0.30 * r)[..., None]; T.c *= (0.72 + 0.30 * np.abs(np.sin(y * math.pi / 1.75)))[..., None]; T.c = mel(T.c, hexa("#cfdce2"), 0.35 * lisse(0.70, 0.9, r))
    o.cylindre((8, 0.9, 8), (0, 1, 0), [(5.3, 20.4), (5.7, 19.6), (5.7, 0.6), (5.3, 0)], 10, poils, D=4, haut=nomme("dessus_p", lambda T: (poils(T), T.c.__imul__((0.55 + 0.5 * np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) / (T.w / 2))[..., None]))), bas=nomme("dessus_p", lambda T: poils(T)), cle="brosse")
    def frange(T): poils(T); q = bruit3(P3(np.zeros_like(T.t), T.P[..., 1] * 3.4, T.s * 0.2), 1.0, 6304, 3); e = T.s; T.c *= (0.75 + 0.5 * e / T.w)[..., None]; T.a[:] = np.where(e < T.w * (0.42 + 0.62 * q), 1.0, 0.0)
    for k in range(10):
        a = 2 * math.pi * (k + 0.5) / 10; u = np.array([math.cos(a), 0, math.sin(a)]); p, q = np.array([8, 0, 8]) + u * 4.9, np.array([8, 0, 8]) + u * 6.6; f = o.plan([p + [0, 21.4, 0], q + [0, 21.4, 0], q + [0, 0.5, 0], p + [0, 0.5, 0]], frange, ("frange", k % 2), 4, double=True, ao=0.2); ajouree(f)
    al = alu("#b3b7b9", 6305); o.cylindre((8, 21.0, 8), (0, 1, 0), [(1.1, 3.2), (1.1, 0)], 8, al, D=5, cle="arbre"); o.cylindre((8, 21.2, 8), (0, 1, 0), [(2.4, 0.5), (2.8, 0)], 10, laque("#3a3f44", 6306), D=5, haut=laque("#3a3f44", 6306), cle="plateau")
    def moteur(T):
        laque_photo(T, "#c99a1c", 6307, 0.42, large=0.35); (etiquette(T, 0.5, 0.6, T.w - 0.5, 2.6, "#e4dfcf", "LAVAGE", "#1f4f8f", g=6308, nb=0.36), [boulon(T, x, y, 0.2) for x in (0.5, T.w - 0.5) for y in (3.2,)]) if T.w < 7 else [T.mettre(T.rect(0.8, 0.7 + 0.62 * i, T.w - 0.8, 1.02 + 0.62 * i, 0.1), "#141516", 1, haut=-0.25) for i in range(4)]
    o.boite((5.0, 24.0, 4.0), (11.0, 28.0, 12.0), moteur, "agdrb", D=6, rond=0.25, cle="moteur_l")
    def poutre(T): inox_photo(T, "#a9adaf", 6309); [boulon(T, x, y, 0.26) for x in (0.9, T.w - 0.9) for y in (0.8, T.h_ - 0.8)]; zebra(T, T.rect(-1, T.h_ - 0.75, T.w + 1, T.h_ - 0.1), 1.8) if T.w > 10 else None
    o.boite((0.0, 28.0, 5.0), (16.0, 32.0, 11.0), poutre, "arbhgd", D=5, rond=0.1, cle="poutre_l"); tuyau(o, [(11.0, 26.4, 6.0), (12.6, 26.0, 5.4), (13.4, 27.2, 5.0), (13.4, 28.2, 5.2)], 0.35, caout("#1c1d1f", 3310, 0.1), 5, 4)
    o.solide((2, 0, 2, 14, 21, 14), (0, 28, 5, 16, 32, 11))


@meuble("lance_haute_pression", (1, 1, 1), D=7, matiere="metal", sol=False)
def lance_haute_pression(o):
    """Borne de lavage à jetons : coffret d'inox, façade bleue et jaune, minuterie, touches de programme, fente à jetons, lance dans son étui, flexible lové."""
    ino = nomme("inox_l", lambda T: (inox_photo(T, "#aeb3b5", 6311), coulures(T, ((0.8, 1.0), (T.w - 0.8, 1.0)), "#7a6a4a", 0.25, 0.2, 3.0, 6312)))
    def facade(T):
        laque_photo(T, "#d3a01f", 6313, 0.30, large=0.25); w, h = T.w, T.h_; d = T.rect(-1, -1, w + 1, 3.9); c = T.c.copy(); laque_photo(T, "#1f4f8f", 6314, 0.2, large=0.25); k = T.m(d)[..., None]; T.c = c * (1 - k) + T.c * k; T.mettre(np.abs(T.t - 3.9) - 0.09, "#e8e2d0", 1); T.texte("LAVAGE", w / 2, 1.45, 1.55, "#f2ead2", force=1); T.texte("HAUTE PRESSION", w / 2, 3.0, 0.62, "#f2ead2", force=0.95)
        e = T.rect(1.0, 4.6, 5.0, 6.4, 0.15); T.mettre(e, "#121416", 1, haut=-0.12); T.texte("02:45", 3.0, 5.5, 0.85, "#e2553a", force=1); T.g = np.maximum(T.g, 0.5 * T.m(e) * (T.c.max(-1) > 0.6)); T.mettre(np.abs(e) - 0.10, "#8f9496", 1, haut=0.12)
        T.mettre(T.rect(5.9, 4.6, 9.0, 6.4, 0.2), "#aeb3b5", 1, haut=0.12, rond=0.1); T.mettre(T.rect(7.3, 4.95, 7.6, 6.05, 0.08), "#0b0c0d", 1, haut=-0.3); T.texte("JETONS", 7.45, 6.9, 0.5, "#2a2410", force=0.95)
        for i, (c, n, t) in enumerate((("#2a6fb0", "1", "MOUSSE"), ("#2f8a57", "2", "RINÇAGE"), ("#d8d2bc", "3", "CIRE"), ("#c5281a", "0", "ARRÊT"))): y = 7.9 + 1.25 * i; T.mettre(T.rect(1.1, y - 0.48, 2.5, y + 0.48, 0.25), c, 1, haut=0.28, rond=0.2, brillant=0.4); T.texte(n, 1.8, y, 0.62, "#f5f1e2" if i != 2 else "#2a2410", force=1); T.texte(t, 5.2, y, 0.55, "#2a2410", force=0.95)
        etiquette(T, 7.6, 8.6, 9.4, 11.4, "#e4dfcf", None, g=6315, nb=0.34); boue(T, 0.9, 0.5, g=6316)
    o.boite((3.0, 1.0, 0.0), (13.0, 14.8, 6.0), ino, "gdb", D=5, a=(facade, {"D": 9}), rond=0.15, cle="coffret_l"); o.boite((2.6, 14.8, 0.0), (13.4, 15.6, 6.6), ino, "agdhb", D=5, rond=0.2, cle="auvent_l")
    no = caout("#1d1f21", 3306, 0.2); al = alu("#c1c5c7", 6317); o.boite((1.6, 6.8, 5.4), (3.0, 9.6, 7.4), nomme("etui_l", lambda T: gomme(T, "#24272a", 6318, 0.2)), "agdhb", D=6, rond=0.25, cle="etui_l")
    o.barre((2.3, 9.4, 6.4), (2.3, 11.6, 6.7), 0.9, 1.1, no, "ahrbgd", haut=(0, 0, 1), D=6, cle="crosse"); tube(o, (2.3, 9.0, 6.6), (2.3, 1.6, 6.6), 0.28, al, 6, 6, "b", cle="canon_l"); o.boite((1.95, 1.2, 6.2), (2.65, 2.2, 7.0), nomme("buse", lambda T: (T.fond("#c5281a"), T.b.__iadd__(0.2))), "agdr", D=5); o.boite((1.7, 11.4, 6.0), (2.9, 12.4, 7.4), laque("#1f4f8f", 6319, 0.2), "agdhb", D=6, rond=0.2, cle="poign_l")
    fl = nomme("flex_l", lambda T: (gomme(T, "#1d1f21", 6320, 0.2), T.c.__imul__((0.85 + 0.25 * (np.abs((T.t / 0.45) % 1 - 0.5) < 0.3))[..., None]))); tuyau(o, [(2.3, 12.3, 7.0), (1.3, 11.4, 7.0), (1.1, 6.0, 7.0), (1.9, 2.6, 6.9), (4.6, 1.5, 6.9), (10.6, 1.5, 6.9), (13.4, 2.6, 6.9), (14.5, 5.6, 6.9), (14.4, 8.8, 6.7), (13.3, 11.0, 6.5)], 0.34, fl, 6, 6); o.boite((12.6, 10.6, 5.6), (14.2, 11.6, 7.0), al, "agdhb", D=5, rond=0.2, cle="crochet_l")
    o.solide((3, 1, 0, 13, 15.6, 6))


BIDONS = (("#b3281c", "#f0e6c8", "5W40"), ("#1f4f8f", "#e8e2d0", "15W"), ("#2f7a4a", "#f0e6c8", "2T"), ("#c99a1c", "#23211c", "10W"))


@meuble("presentoir_huile", (1, 1, 1), D=7, matiere="metal")
def presentoir_huile(o):
    """Présentoir de station : bidons moulés à poignée, étiquettes, étagères de fil, fronton."""
    fil_ = laque("#34383c", 6331, 0.30); ens = nomme("fronton_h", lambda T: (laque_photo(T, "#1f4f8f", 6332, 0.35, large=0.25), T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.2)) - 0.10, "#d9b02c", 1), T.texte("HUILES", T.w / 2 - 1.6, T.h_ / 2, 1.75, "#f2ead2", force=1), T.mettre(np.minimum(T.disque(T.w - 3.0, T.h_ * 0.58, 0.62), T.poly([(T.w - 3.55, T.h_ * 0.52), (T.w - 3.0, T.h_ * 0.16), (T.w - 2.45, T.h_ * 0.52)])), "#d9b02c", 1) if T.w > 10 else None))
    for x in (0.6, 14.6):
        for z in (3.2, 12.4): o.boite((x, 0, z), (x + 0.8, 14.0, z + 0.9), fil_, "agdr", D=4, cle="mont_h")
    def bidon(i):
        c, f, t = BIDONS[i]
        def face(T):
            T.fond(c); T.b += 0.35; w, h = T.w, T.h_; T.c *= (0.90 + 0.18 * lisse(0, w * 0.5, np.abs(T.s - w * 0.35)))[..., None]; T.mettre(T.rect(0.35, h * 0.40, w - 0.35, h - 0.35, 0.15), f, 1, haut=0.03); T.texte(t, w / 2, h * 0.55, 0.92 if len(t) < 3 else (0.72 if len(t) < 4 else 0.56), c if f != "#23211c" else "#f0e6c8", force=1); T.mettre(T.rect(0.35, h * 0.70, w - 0.35, h * 0.80), c if f != "#23211c" else "#d9b02c", 0.9); lignes(T, 0.6, h * 0.84, w - 0.6, h * 0.94, 0.22, "#5a5648", 0.7, 6340 + i, 0.10, 0.1); d = T.rect(w * 0.50, 0.40, w - 0.45, h * 0.30, 0.25); T.mettre(d, hexa(c) * 0.25, 1, haut=-0.4, rond=0.2); T.a[:] = np.where((T.t < h * 0.12) & (T.s < w * 0.45) | (np.hypot(np.maximum(0, w * 0.45 - T.s), 0) > 9), 0.0, 1.0)
        def cote(T): T.fond(c); T.b += 0.35; T.c *= (0.80 + 0.2 * lisse(0, T.w / 2, np.abs(T.s - T.w / 2)))[..., None]; [T.mettre(np.abs(T.t - T.h_ * q) - 0.10, hexa(c) * 0.6, 0.7, haut=-0.2) for q in (0.45, 0.62, 0.79)]
        return nomme("bidon_a%d" % i, face), nomme("bidon_c%d" % i, cote)
    bou = nomme("bouchon_h", lambda T: (T.fond("#23262a"), T.b.__iadd__(0.3), T.c.__imul__((0.8 + 0.4 * (np.abs((T.s / 0.22) % 1 - 0.5) < 0.25))[..., None])))
    for r, (y, L) in enumerate(((0.7, (0, 3, 1, 0)), (5.3, (3, 1, 0, 2)), (9.9, (2, 0, 3, 1)))):
        o.boite((0.9, y - 0.5, 3.4), (15.1, y, 13.2), fil_, "ahrgd"[:5], D=3.5, cle="etag_h")
        for k, i in enumerate(L):
            if (r, k) == (1, 3): continue                                   # un bidon pris
            x = 1.6 + 3.35 * k; dz = (0.0, -0.4, 0.2, -0.2)[(k + r) % 4]; a, b = bidon(i); o.boite((x, y, 8.6 + dz), (x + 2.7, y + 3.7, 12.6 + dz), b, "gdh", D=6, cle=("bidon", i), rond=0.2); ajouree(o.plan([(x, y + 3.7, 12.6 + dz), (x + 2.7, y + 3.7, 12.6 + dz), (x + 2.7, y, 12.6 + dz), (x, y, 12.6 + dz)], a, ("bidon_a", i), 10)); o.boite((x + 0.25, y + 3.4, 11.3 + dz), (x + 1.05, y + 4.1, 12.1 + dz), bou, "agdh", D=6, cle="bouchon_h")
        o.plan([(1.4, y + 3.6, 8.4), (14.6, y + 3.6, 8.4), (14.6, y, 8.4), (1.4, y, 8.4)], nomme("fond_h", lambda T: (T.fond("#26292c"), T.ombre_bord(0.4, 1.5))), D=1.5) if r else None
    o.boite((0.4, 13.8, 11.6), (15.6, 17.2, 13.4), laque("#1f4f8f", 6332, 0.35), "rgdhb", D=4, a=(ens, {"D": 7}), cle="fronton_b"); o.plan([(15.2, 13.8, 3.3), (0.8, 13.8, 3.3), (0.8, 0.6, 3.3), (15.2, 0.6, 3.3)], nomme("dos_h", lambda T: laque_photo(T, "#34383c", 6333, 0.3)), D=2.5); o.solide((0.5, 0, 3, 15.5, 17, 13.6))


# ------------------------------------------------------------------------------------------------ station météo
@meuble("station_auto", (1, 1, 1), D=6, matiere="metal")
def station_auto(o):
    """Station météo automatique : mât haubané sur croisillon, coffret, abri à lamelles, panneau solaire, anémomètre et girouette."""
    al, gr = alu("#b3b7b9", 6341), laque("#3a3f44", 6342); bl = nomme("blanc_s", lambda T: laque_photo(T, "#dcdad0", 6343, 0.25, large=0.25))
    for a, b in (((2, 0.5, 8), (14, 0.5, 8)), ((8, 0.5, 2), (8, 0.5, 14))): o.barre(a, b, 1.1, 1.0, gr, "ahrgd", D=4, cle="croix_s")
    for x, z in ((2.4, 8), (13.6, 8), (8, 2.4), (8, 13.6)): o.boite((x - 0.8, 0, z - 0.8), (x + 0.8, 1.3, z + 0.8), nomme("lest", lambda T: matiere(T, "Concrete044D", "#a9a498", 16.0, 1.0, 0.4, 1.0, 0.6)), "agdrh", D=4, cle="lest"); tube(o, (x, 1.2, z), (8 + (x - 8) * 0.08, 14.6, 8 + (z - 8) * 0.08), 0.10, gr, 3, 3, cle="hauban")
    tube(o, (8, 0.8, 8), (8, 29.6, 8), 0.62, al, 8, 4, "b", cle="mat_s")
    def coffret(T): bl(T); T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.25)) - 0.07, "#6d6a60", 0.8, haut=-0.12); T.mettre(T.rect(0.9, 0.9, 3.4, 2.1, 0.1), "#1b2a1c", 1); T.texte("-14.2", 2.15, 1.5, 0.75, "#8fe08a", force=1); etiquette(T, 0.9, 2.9, 3.6, 4.8, "#e4dfcf", "METEO", "#1f4f8f", g=6344, nb=0.34); T.mettre(T.rect(T.w - 1.0, 2.4, T.w - 0.6, 3.6, 0.1), "#2a2c2e", 1, haut=0.2); T.c = mel(T.c, hexa("#eef2f4"), 0.7 * lisse(0.8, 0.1, T.t + 0.8 * bruit3(T.P, 1.2, 6345, 3)))
    o.boite((5.4, 7.6, 8.7), (10.6, 13.4, 11.4), bl, "gdhb", D=6, a=(coffret, {"D": 8}), r=(gr, {"D": 3}), rond=0.2, cle="coffret_s"); tuyau(o, [(7.0, 7.7, 10.0), (7.0, 6.2, 9.8), (8.0, 4.8, 9.0), (8.2, 2.0, 8.8)], 0.18, caout("#1d1f21", 3307, 0.2), 4, 3)
    for i in range(5): o.cylindre((8, 8.4 + 1.1 * i, 5.0), (0, 1, 0), [(1.3, 0.75), (2.0, 0)], 8, bl, D=4, haut=bl if i == 4 else None, bas=nomme("sombre_s", lambda T: T.fond("#8d8b82")) if i == 0 else None, cle="lamelle")
    o.barre((8, 10.6, 6.6), (8, 10.6, 7.6), 0.8, 0.8, gr, "ahrb", D=3)
    def solaire(T): T.fond("#15294d"); u, v = T.s % 2.0, T.t % 2.0; T.c *= (0.85 + 0.3 * bruit3(T.P, 2.4, 6346, 2))[..., None]; T.mettre(np.minimum(np.minimum(u, 2.0 - u), np.minimum(v, 2.0 - v)) - 0.05, "#9fb0c4", 0.9); T.mettre(np.minimum(np.abs(u - 0.7), np.abs(u - 1.3)) - 0.03, "#8092ab", 0.7); T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.35, "#b9bdbf", 1, haut=0.2, rond=0.1); T.b += 0.5; T.c = mel(T.c, hexa("#e8eef2"), 0.75 * lisse(1.6, 0.6, T.h_ - T.t + 1.4 * bruit3(T.P, 0.8, 6347, 3)))
    with o.place(8, 16.6, 9.0, rx=26): o.boite((-5, 0, -4), (5, 0.55, 4), al, "agdrb", D=3, h=(solaire, {"D": 7}), cle="solaire"); o.barre((0, -1.0, -0.6), (0, 0, -0.6), 1.0, 1.0, gr, "ahrb", haut=(0, 0, 1), D=3)
    # girouette, bras, anémomètres
    ro = laque("#b3281c", 6348, 0.2); tube(o, (8, 25.8, 3.6), (8, 25.8, 12.2), 0.2, al, 5, 4); o.plan([(8, 27.0, 2.6), (8, 27.0, 5.0), (8, 24.6, 5.0), (8, 24.6, 2.6)], ro, "derive", 6, double=True); o.cylindre((8, 25.8, 12.0), (0, 0, 1), [(0.05, 1.4), (0.5, 0)], 6, ro, D=5, cle="fleche")
    tube(o, (2.4, 28.8, 8), (13.6, 28.8, 8), 0.24, al, 5, 4, cle="bras_s"); tube(o, (8, 28.8, 2.4), (8, 28.8, 13.6), 0.24, al, 5, 4, cle="bras_s")
    for a in range(4): w = a * math.pi / 2; c = np.array([8 + 6.0 * math.cos(w), 28.8, 8 + 6.0 * math.sin(w)]); t = np.array([-math.sin(w), 0, math.cos(w)]); o.cylindre(c - t * 0.6, t, [(0.35, 1.3), (0.85, 0.8), (0.95, 0)], 7, ro if a % 2 else bl, D=5, haut=ro if a % 2 else bl, bas=nomme("creux_s", lambda T: (T.fond("#5a5852"), T.ombre_bord(0.5, 0.8))), cle=("coupe", a % 2))
    o.solide((7, 0, 7, 9, 30, 9), (5, 8, 4, 11, 14, 12), (3, 16, 4, 13, 17, 13))


# ------------------------------------------------------------------------------------------------ pompe, treuil, crochet
def bride_f(coul, g): return nomme("bride%d" % g, lambda T: (laque_photo(T, coul, g, 0.35, large=0.3), T.mettre(np.abs(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - T.w * 0.30) - 0.05, "#1a1a1a", 0.6), [boulon(T, T.w / 2 + T.w * 0.40 * math.cos(a), T.h_ / 2 + T.w * 0.40 * math.sin(a), 0.24) for a in np.arange(8) * math.pi / 4]))


@meuble("pompe_hydraulique", (1, 1, 1), D=6, matiere="metal")
def pompe_hydraulique(o):
    """Pompe centrifuge : volute de fonte verte, moteur bleu à ailettes, grille jaune, conduites rouges à brides boulonnées, manomètre, volant, flaque d'huile."""
    sobre(o, 3, 6, 6, 8, seuil=0.45); ve, bl, ro, gr = laque("#2f6b4a", 6351, 0.42, brille=0.28), laque("#27548a", 6352, 0.35), laque("#a8321f", 6353, 0.40), laque("#3a3f44", 6354, 0.40)
    def soc(T): matiere(T, "Concrete044D", "#a39d90", 24.0, 1.1, 0.4, 1.0, 0.7); ecailler(T, 0.5, 0.6, nu="Concrete044D", coul="#c2bcae") if T.h_ < 3 else (T.mettre(T.poly([(6.2, 7.6), (9.8, 6.8), (11.2, 9.4), (8.8, 10.9), (5.6, 10.0)]) + 1.2 * (bruit3(T.P, 0.8, 6355, 3) - 0.5), "#23211d", 0.75, brillant=0.6), [T.mettre(T.rect(4.0, y, 12.0, y + 1.6, 0.1), "#3a3f44", 1, haut=0.4) for y in (1.0, 7.4)], [boulon(T, x, y, 0.34) for x in (0.9, T.w - 0.9) for y in (0.9, T.h_ - 0.9)])
    o.boite((1, 0, 2), (15, 1.5, 14), soc, "agdrh", D=5, rond=0.3, cle="socle_p"); o.boite((4.6, 1.5, 9.4), (11.4, 4.4, 11.0), gr, "agd", D=4, cle="pied_p")
    o.cylindre((8, 6.5, 5.6), (0, 0, 1), [(3.7, 6.2), (3.7, 1.2)], 8, nomme("ailettes_p", lambda T: (laque_photo(T, "#27548a", 6352, 0.0), T.h.__iadd__(0.5 * (np.abs((T.s / 0.71) % 1 - 0.5) < 0.24)), T.c.__imul__(np.where(np.abs((T.s / 0.71) % 1 - 0.5) < 0.24, 1.08, 0.50)[..., None]))), D=6, cle="moteur_p")
    def capot_v(T): laque_photo(T, "#27548a", 6356, 0.4, large=0.3); e, a = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2), np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); [T.mettre(np.where((np.abs(((a / (2 * math.pi) * 6) % 1) - 0.5) < 0.40), np.abs(e - r) - 0.16, 9), "#101214", 1, haut=-0.3) for r in (1.2, 1.9, 2.6, 3.2)]; T.mettre(e - 0.5, "#8b8f91", 1, haut=0.2)
    o.cylindre((8, 6.5, 11.6), (0, 0, 1), [(3.8, 2.0), (4.1, 0)], 8, bl, D=5, haut=capot_v, cle="capot_v"); o.boite((5.9, 9.4, 7.8), (10.1, 11.4, 10.6), None, "", h=(nomme("bornes", lambda T: (laque_photo(T, "#27548a", 6357, 0.35, large=0.25), [boulon(T, x, y, 0.2) for x in (0.5, T.w - 0.5) for y in (0.5, T.h_ - 0.5)])), {}), a=(nomme("plaque_m", lambda T: (bl(T), plaque(T, 0.5, 0.35, T.w - 0.5, T.h_ - 0.3, 6358))), {"D": 9}), g=(bl, {}), d=(bl, {}))
    ja = nomme("grille_j", lambda T: (laque_photo(T, "#d3a01f", 6359, 0.35, large=0.25), T.mettre(np.maximum(np.maximum(np.abs((T.s / 0.6) % 1 - 0.5) - 0.28, np.abs((T.t / 0.6) % 1 - 0.5) - 0.28), -9) * 0.6, "#15161a", 1, haut=-0.2))); o.cylindre((8, 6.5, 5.2), (0, 0, 1), [(2.4, 1.7), (2.4, 0)], 6, ja, D=6, cle="grille_p")
    o.cylindre((8, 6.5, 2.3), (0, 0, 1), [(3.6, 3.2), (4.6, 2.2), (4.6, 0)], 8, ve, D=5, haut=nomme("volute", lambda T: (ve(T), [boulon(T, T.w / 2 + T.w * 0.42 * math.cos(a), T.h_ / 2 + T.w * 0.42 * math.sin(a), 0.24) for a in np.arange(8) * math.pi / 4 + 0.2])), bas=nomme("volute_r", lambda T: (ve(T), T.mettre(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - 1.6, "#1d1f21", 1))), cle="volute")
    tube(o, (8, 10.4, 3.5), (8, 16.0, 3.5), 1.35, ro, 6, 5, cle="refoul"); br = bride_f("#a8321f", 6360); o.cylindre((8, 14.4, 3.5), (0, 1, 0), [(2.2, 1.0), (2.2, 0)], 6, nomme("tranche_br", lambda T: (ro(T), T.mettre(np.abs(T.t - T.h_ / 2) - 0.08, "#1a1a1a", 1, haut=-0.2))), D=5, haut=br, cle="bride_p")
    tube(o, (11.6, 6.5, 4.4), (16.0, 6.5, 4.4), 1.15, ro, 6, 5, cle="aspi"); o.cylindre((14.8, 6.5, 4.4), (1, 0, 0), [(1.75, 1.2), (1.75, 0)], 6, ro, D=5, bas=bride_f("#a8321f", 6361), cle="bride_q")
    o.boite((6.9, 11.4, 4.8), (9.1, 13.6, 5.6), gr, "gdhb", D=5, a=(nomme("mano", lambda T: (T.fond("#23262a"), cadran(T, T.w / 2, T.h_ / 2, T.w * 0.45, 0.62))), {"D": 9}), cle="mano"); volant(o, (12.8, 9.2, 4.4), 1.5, laque("#b3281c", 6363, 0.35), 6, 0.45, 4, (0, 1, 0)); tube(o, (12.8, 7.4, 4.4), (12.8, 9.2, 4.4), 0.4, alu("#b59a5a", 6362), 3, 4)
    o.solide((1, 0, 2, 15, 1.5, 14), (3.4, 1.5, 2.3, 12.6, 11.1, 13.6), (6.6, 10, 2.5, 9.4, 16, 4.5))


@meuble("treuil_cable", (1, 1, 1), D=6, matiere="metal")
def treuil_cable(o):
    """Treuil : tambour garni d'un câble tressé, flasques, bâti boulonné, moteur et réducteur, frein à levier, câble qui descend par l'avant."""
    sobre(o, 3, 4, 8, 9, seuil=0.3)
    gr, ve = laque("#3a3f44", 6371, 0.42), laque("#2f6b4a", 6372, 0.42)
    def bati(T): gr(T); [boulon(T, x, y, 0.32) for x in (0.9, T.w / 2, T.w - 0.9) for y in (0.9, T.h_ - 0.9)] if T.h_ > 4 else zebra(T, T.rect(-1, 0.25, T.w + 1, T.h_ - 0.2), 1.7); ecailler(T, 0.45, 0.35)
    o.boite((1, 0, 3), (15, 1.5, 13), bati, "agdrh", D=5, rond=0.15, cle="bati_t")
    def cable(T): T.fond("#7a7f82"); y = T.s if T.h_ > T.w * 1.5 else T.s; u = (T.P[..., 0] / 0.60) % 1 - 0.5; q = ((T.P[..., 0] / 0.60 * 0.5 + T.t * 1.1) % 1); T.c *= (0.52 + 0.42 * np.sqrt(np.clip(1 - (u * 2) ** 2, 0, 1)))[..., None]; T.c *= (0.82 + 0.35 * np.abs(np.sin(q * math.pi)))[..., None]; T.h += 0.10 * np.sqrt(np.clip(1 - (u * 2) ** 2, 0, 1)); T.c = mel(T.c, hexa("#3a3020"), 0.45 * lisse(0.5, 0.8, bruit3(T.P, 0.8, 6373, 3))); T.b += 0.25
    o.cylindre((3.2, 8, 8), (1, 0, 0), [(3.6, 9.6), (3.6, 0)], 12, cable, D=7, cle="tambour")
    def flasque(T): laque_photo(T, "#c99a1c", 6374, 0.42, large=0.4); e, a = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2), np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); [T.mettre(np.hypot(e * np.cos(a) - 2.6 * math.cos(w), e * np.sin(a) - 2.6 * math.sin(w)) - 0.72, "#15161a", 1, haut=-0.35, rond=0.1) for w in np.arange(6) * math.pi / 3]; T.mettre(e - 1.0, "#8b8f91", 1, haut=0.25, rond=0.1); T.mettre(np.abs(e - 4.3) - 0.10, "#241a08", 0.7)
    for x in (2.6, 12.8): o.cylindre((x, 8, 8), (1, 0, 0), [(4.7, 0.6), (4.7, 0)], 14, laque("#c99a1c", 6375, 0.5), D=4, haut=flasque, bas=flasque, cle="flasque")
    for x in (1.4, 13.4): o.barre((x + 0.6, 1.5, 8), (x + 0.6, 10.0, 8), 1.2, 3.8, gr, "ahrb", haut=(0, 0, 1), D=4, cle="palier_t"); o.cylindre((x - 0.05, 8, 8), (1, 0, 0), [(1.9, 1.3), (1.9, 0)], 9, gr, D=5, haut=bride_f("#3a3f44", 6376), bas=bride_f("#3a3f44", 6376), cle="roulement"); [o.barre((x + 0.6, 1.6, 8 + s * 4.4), (x + 0.6, 6.6, 8 + s * 1.6), 0.9, 0.7, gr, "ahrb", haut=(1, 0, 0), D=4, cle="jambe_t") for s in (-1, 1)]
    def mot(T): laque_photo(T, "#2f6b4a", 6377, 0.0); k = np.abs((T.t / 0.62) % 1 - 0.5) < 0.24; T.c *= np.where(k, 1.08, 0.5)[..., None]; T.h += 0.5 * k
    o.boite((1.4, 1.5, 2.0), (5.8, 5.8, 5.4), None, "", a=(ve, {}), r=(mot, {}), g=(mot, {}), d=(mot, {}), h=(ve, {}), rond=0.2, cle="moteur_t"); o.boite((5.8, 2.0, 2.4), (8.4, 5.0, 5.0), ve, "agdhr", D=5, rond=0.3, cle="reducteur"); tube(o, (12.0, 1.5, 11.6), (13.0, 9.6, 12.4), 0.3, gr, 5, 4); o.cylindre((12.95, 9.2, 12.35), (0.1, 1, 0.1), [(0.4, 1.0), (0.6, 0.5), (0.4, 0)], 7, nomme("pom_t", lambda T: (T.fond("#b3281c"), T.b.__iadd__(0.4))), D=6, haut=nomme("pom_t", lambda T: (T.fond("#b3281c"), T.b.__iadd__(0.4))))
    fc = nomme("brin", lambda T: (T.fond("#7a7f82"), T.c.__imul__((0.72 + 0.36 * np.abs(np.sin((T.t * 1.9 + T.s * 1.2) * math.pi)))[..., None]))); tube(o, (8, 8.0, 11.7), (8, 0.0, 11.7), 0.4, fc, 6, 6); o.solide((1, 0, 3, 15, 1.5, 13), (2.6, 3.4, 3.4, 13.4, 12.6, 12.6))


@meuble("crochet_grue", (1, 1, 1), D=6, matiere="metal", sol=False)
def crochet_grue(o):
    """Moufle de grue : joues jaunes boulonnées, poulies, crochet forgé à linguet, deux brins de câble."""
    ja = laque("#d39a1c", 6381, 0.45, large=0.4); fc = nomme("brin", lambda T: (T.fond("#7a7f82"), T.c.__imul__((0.72 + 0.36 * np.abs(np.sin((T.t * 1.9 + T.s * 1.2) * math.pi)))[..., None])))
    for x in (6.5, 9.5): tube(o, (x, 16, 8), (x, 9.6, 8), 0.38, fc, 4, 6, cle="brin_c")
    def joue(T): ja(T); x, y = T.w / 2, 2.3; T.mettre(T.disque(x, y, 1.45), "#33373b", 1, haut=0.2, rond=0.15); T.mettre(T.disque(x, y, 0.75), "#9a9ea0", 1, haut=0.25, rond=0.2); [boulon(T, x + 1.08 * math.cos(a), y + 1.08 * math.sin(a), 0.2) for a in np.arange(6) * math.pi / 3]; [boulon(T, T.w * q, 0.9, 0.24) for q in (0.24, 0.76)]; T.texte("8 T", T.w * 0.80, 2.6, 1.15, "#23211c", force=0.92); etiquette(T, 1.1, 1.9, 2.7, 3.2, "#e4dfcf", None, g=6382, nb=0.3); zebra(T, T.rect(-1, T.h_ - 0.85, T.w + 1, T.h_ + 1), 1.3)
    C = [(5.2, 11.0), (10.8, 11.0), (12.0, 8.6), (10.4, 5.8), (5.6, 5.8), (4.0, 8.6)]; fuseau(o, [[(x, y, 9.7) for x, y in C], [(x, y, 10.4) for x, y in C]], ja, "joue_a", 5, bouts=(ja, joue)); fuseau(o, [[(x, y, 6.3) for x, y in C], [(x, y, 5.6) for x, y in C]], ja, "joue_r", 5, bouts=(ja, joue))
    po = nomme("gorge", lambda T: (matiere(T, "MetalPlates010", "#6d7276", 14.0, 1.0, 0.3, 1.0, 0.5), T.mettre(np.abs(T.t - T.h_ / 2) - 0.5, "#23262a", 0.9, haut=-0.4))); o.cylindre((8, 8.4, 6.3), (0, 0, 1), [(2.0, 3.4), (2.0, 0)], 6, po, D=4, cle="poulie_c")
    fe = nomme("forge", lambda T: (matiere(T, "MetalPlates010", "#80868a", 16.0, 1.2, 0.5, 1.0, 0.5), T.usure("#c9cdcf", 0.6, 0.2, 6383, 1.5), T.c.__imul__((0.85 + 0.2 * (np.abs(T.t - T.h_ / 2) < T.h_ * 0.3))[..., None]))); o.cylindre((8, 3.9, 8), (0, 1, 0), [(0.9, 2.2), (1.3, 0)], 4, fe, D=6, cle="tige_c")
    A_ = [(8.0, 4.2, 0.80), (6.6, 2.6, 0.88), (7.2, 1.0, 1.0), (8.9, 0.95, 0.95), (10.1, 2.8, 0.45)]; P = [np.array([x, y, 8.0]) for x, y, _ in A_]; fuseau(o, [_anneau(P[i], P[min(i + 1, 4)] - P[max(i - 1, 0)], r * 1.1, r * 1.15, 4, (0, 0, 1)) for i, (_, _, r) in enumerate(A_)], fe, "crochet_c", 6, bouts=(None, fe)); o.barre((7.3, 3.7, 8), (9.9, 2.7, 8), 0.7, 0.28, laque("#c5281a", 6384, 0.3), "ar", D=5)
    o.solide((4, 5.6, 5.6, 12, 11, 10.4), (6.4, 0.5, 7, 10.6, 5.6, 9))


# ------------------------------------------------------------------------------------------------ mine : berlines, butoir, charbon
def voie(o):
    ajouree(o.plan([(0.4, 0.12, 0), (15.6, 0.12, 0), (15.6, 0.12, 16), (0.4, 0.12, 16)], cailloux, D=3.5, ao=0.6)); [traverse(o, (1.2, 1.7, 1.3)[i], (14.6, 14.7, 14.9)[i], z, 0, 2.5, 1.9, (0.8, -1.2, 0.5)[i], i) for i, z in enumerate((2.6, 8.0, 13.4))]; rail_droit(o, 16)


def rocher(teinte, g, eclat, brille=0.25):
    """Tas de blocs : morceaux facettés dessinés par cellules, arêtes au jour, creux noirs."""
    def f(T):
        R = np.random.default_rng(g); P = T.P * np.array([0.95, 1.1, 0.95]); G = np.floor(P); d1, d2, idn = np.full(T.s.shape, 9.0), np.full(T.s.shape, 9.0), np.zeros(T.s.shape); L_ = np.zeros(T.s.shape)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1): c = G + [i, j, k]; h = [(np.sin(c @ np.array(v) + g) * 43758.5453) % 1 for v in ((12.99, 78.23, 37.72), (39.35, 11.14, 83.16), (73.16, 52.24, 9.15))]; q = c + np.stack(h, -1); d = np.linalg.norm(P - q, axis=-1); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idn = np.where(m, h[0], idn); n = (P - q); L_ = np.where(m, n[..., 1] * 0.7 - n[..., 0] * 0.35 + n[..., 2] * 0.3 + (h[1] - 0.5) * 0.8, L_); d1 = np.where(m, d, d1)
        e = d2 - d1; T.c = np.ones(T.c.shape) * hexa(teinte); T.c *= (0.70 + 0.45 * idn + 0.55 * np.round(L_ * 4) / 4)[..., None]; T.c = np.clip(T.c, 0.015, 1); T.c = mel(T.c, hexa(eclat), 0.55 * lisse(0.10, 0.16, e) * lisse(0.26, 0.18, e) * (L_ > 0.05)); T.c *= (0.22 + 0.78 * lisse(0.02, 0.13, e))[..., None]; T.b += brille * (idn > 0.6)
    return f


def tas(o, x0, z0, x1, z1, y, p, n=9, cle="tas", D=6, carre=2.6):
    """Tas de blocs : pied irrégulier, flancs qui s'éboulent, sommet décentré. n côtés, trois étages."""
    R = np.random.default_rng(int(x0 * 7 + z1 * 3 + y[1] * 5)); c, a = np.array([(x0 + x1) / 2, 0, (z0 + z1) / 2]), np.array([(x1 - x0) / 2, 0, (z1 - z0) / 2]); h = y[1] - y[0]; som = np.array([R.uniform(-0.08, 0.08), 0, R.uniform(-0.08, 0.08)]) * (x1 - x0); K = R.uniform(0.90, 1.04, (4, n)); A = []
    for i, (f, r) in enumerate(((0.0, 1.0), (0.42, 0.80), (0.78, 0.47), (1.0, 0.16))):
        q = []
        for k in range(n): w = 2 * math.pi * (k + 0.15 * i) / n; s = (abs(math.cos(w)) ** carre + abs(math.sin(w)) ** carre) ** (-1 / carre); m = r * s * min(1.0, K[i, k]) if i == 0 else r * s * K[i, k]; q.append(c + som * f + a * np.array([math.cos(w), 0, math.sin(w)]) * m + [0, y[0] + h * f * (R.uniform(0.94, 1.05) if 0 < i < 3 else 1), 0])
        A.append(q)
    fuseau(o, A[::-1], p, cle, D, ao=0.8, bouts=(p, None))


CHARBON, FER_ = rocher("#24262b", 6391, "#7f8894", 0.5), rocher("#7a3f24", 6392, "#c98a5a", 0.1)


def cuve_b(o):
    """Berline : caisse évasée rivetée à bords roulés, châssis, essieux, tampons, attelage, numéro."""
    ac = nomme("tole_b", lambda T: (laque_photo(T, "#4f5a60", 6393, 0.50, large=0.6), T.c.__setitem__(slice(None), mel(T.c, hexa("#7a4526") * (0.7 + 0.6 * bruit3(T.P, 2.4, 6394, 3))[..., None], 0.70 * lisse(0.60, 0.72, bruit3(T.P, (0.6, 0.30, 0.6), 6395, 4) + 0.16 * lisse(8.5, 4, T.P[..., 1]) + 0.10 * np.exp(-bords(T) / 0.4)))), rivets(T, 0.6, 1.9, 0.20, "#8d6a4a") if min(T.w, T.h_) > 3 else None))
    def num(T): ac(T); T.texte("17", T.w / 2, T.h_ * 0.45, 2.3, "#e0d8c0", force=0.85); T.c = mel(T.c, hexa("#6a4a30"), 0.25 * lisse(0.45, 0.7, bruit3(T.P, 1.4, 6396, 3)))
    R = [bouclier_h(14.0, 1.1, 0.4, 0.9), bouclier_h(7.4, 1.7, 1.0, 0.9), bouclier_h(4.6, 3.6, 2.6, 0.9)]; fuseau(o, R, _par(lambda i, k: num if i == 0 and k in (2, 6) else ac), "caisse_b", 5); I = [bouclier_h(14.0, 1.6, 0.9, 0.7), bouclier_h(7.4, 2.2, 1.5, 0.7), bouclier_h(5.0, 4.0, 3.0, 0.7)]; ids = nomme("dedans_b", lambda T: (laque_photo(T, "#43484c", 6397, 0.3), T.c.__setitem__(slice(None), mel(T.c, hexa("#6a4028"), 0.55 * lisse(0.45, 0.65, bruit3(T.P, 0.7, 6398, 4)))), T.c.__imul__((0.55 + 0.45 * lisse(5, 14, T.P[..., 1]))[..., None])))
    for i in range(2):
        for k in range(8): j = (k + 1) % 8; q = [I[i][k], I[i][j], I[i + 1][j], I[i + 1][k]]; c = np.mean(q, 0); dehors(o, q, c * 2 - np.array([8, c[1], 8]), ids, ("dedans", i, k % 4), 2.5)
    o.bouchon(I[2][::-1] if np.cross(np.subtract(I[2][1], I[2][0]), np.subtract(I[2][2], I[2][1]))[1] > 0 else I[2], ids, "fond_b", 2.5); ro = nomme("rebord_b", lambda T: (matiere(T, "MetalPlates010", "#7a7470", 16.0, 1.1, 0.4, 1.0, 0.5), T.usure("#b5b0a6", 0.7, 0.2, 6399, 1.4))); E, G_ = R[0], I[0]
    for k in range(8): j = (k + 1) % 8; a, b = np.array(E[k], float), np.array(E[j], float); o.barre(a + [0, 0.05, 0], b + [0, 0.05, 0], 0.9, 0.7, ro, "ahr", D=4, cle=("rebord", k % 4))
    ch = laque("#33302c", 6400, 0.35); o.boite((4.9, 3.9, 1.6), (11.1, 5.0, 14.4), ch, "agdr", D=4, cle="chassis_b")


def bouclier_h(y, m, n, r):
    """Contour couché à coins cassés : marges en x et en z."""
    return [(m + r, y, n), (16 - m - r, y, n), (16 - m, y, n + r), (16 - m, y, 16 - n - r), (16 - m - r, y, 16 - n), (m + r, y, 16 - n), (m, y, 16 - n - r), (m, y, n + r)]


def roues_b(o):
    fr = nomme("roue_b", lambda T: (matiere(T, "MetalPlates010", "#6d6a66", 14.0, 1.1, 0.4, 1.0, 0.5), [T.mettre(np.hypot(T.s - T.w / 2 - 0.95 * math.cos(a), T.t - T.h_ / 2 - 0.95 * math.sin(a)) - 0.32, "#141414", 1, haut=-0.3) for a in np.arange(5) * 1.2566], T.mettre(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - 0.4, "#8f8a82", 1, haut=0.2), T.mettre(np.abs(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - 1.45) - 0.08, "#b5b0a6", 0.8))); ba = nomme("bandage", lambda T: matiere(T, "MetalPlates010", "#a5a39c", 14.0, 0.8, 0.2, 0.8, 0.4))
    for z in (4.0, 12.0):
        tube(o, (3.0, 4.9, z), (13.0, 4.9, z), 0.42, nomme("essieu", lambda T: fonte(T, "#3a3d3f", 6401, 0.2)), 5, 2, cle="essieu")
        for x, s in ((3.4, -1), (12.6, 1)): o.cylindre((x + 0.5 * s, 4.95, z), (s, 0, 0), [(1.65, 0.6), (1.75, 0)], 9, ba, D=4, haut=fr, bas=fr, cle="roue_b")
    ta = nomme("tampon_b", lambda T: (fonte(T, "#4a4643", 6402, 0.4)))
    for z, s in ((14.4, 1), (1.6, -1)): [o.cylindre((x, 4.6, z), (0, 0, s), [(0.95, 1.5), (0.95, 1.2), (0.5, 1.1), (0.5, 0)], 7, ta, D=4, haut=ta, cle="tampon_b") for x in (6.0, 10.0)]; o.boite((7.6, 4.0, min(z, z + 1.3 * s)), (8.4, 4.8, max(z, z + 1.3 * s)), ta, "agdhr", D=3, cle="attel_b")


@meuble("berline_vide", (1, 1, 1), D=5, matiere="metal")
def berline_vide(o): voie(o); cuve_b(o); roues_b(o); o.solide((0, 0, 0, 16, 2, 16), (1, 3, 0.5, 15, 14.3, 15.5))


@meuble("berline_charbon", (1, 1, 1), D=5, matiere="metal")
def berline_charbon(o): voie(o); cuve_b(o); roues_b(o); tas(o, 1.7, 1.0, 14.3, 15.0, (12.6, 17.0), CHARBON, 9, "tas_b", 6, 4.0); o.solide((0, 0, 0, 16, 2, 16), (1, 3, 0.5, 15, 16, 15.5))


@meuble("berline_fer", (1, 1, 1), D=5, matiere="metal")
def berline_fer(o): voie(o); cuve_b(o); roues_b(o); tas(o, 1.7, 1.0, 14.3, 15.0, (12.6, 17.0), FER_, 9, "tas_f", 6, 4.0); o.solide((0, 0, 0, 16, 2, 16), (1, 3, 0.5, 15, 16, 15.5))


@meuble("berline_renversee", (1, 1, 1), D=5, matiere="metal")
def berline_renversee(o):
    voie(o)
    with o.place(18.4, 1.9, 0, rz=82): cuve_b(o); roues_b(o)
    tas(o, -0.4, 1.0, 6.6, 15.4, (0.2, 4.6), CHARBON, 8, "tas_r"); o.solide((0, 0, 0, 16, 2, 16), (3, 2, 0.5, 15.5, 14.8, 15.5))


@meuble("butoir", (1, 1, 1), D=5, matiere="bois")
def butoir(o):
    """Butoir de voie : montants de rail contreventés, traverse de chêne à bandes rouges et blanches, deux tampons."""
    voie(o); fe = nomme("fer_bu", lambda T: (matiere(T, "MetalPlates010", "#6d6863", 18.0, 1.1, 0.4, 1.0, 0.5), T.c.__setitem__(slice(None), mel(T.c, hexa("#7a4526"), 0.45 * lisse(0.45, 0.65, bruit3(T.P, 0.8, 6411, 4))))))
    for x in (4.0, 12.0): o.barre((x, 3.0, 4.2), (x, 10.0, 4.2), 1.3, 1.1, fe, "ahrbd", haut=(0, 0, 1), D=5, cle="mont_bu"); o.barre((x, 2.6, -1.6), (x, 9.2, 3.8), 1.1, 1.0, fe, "ahrb", haut=(0, 1, 0), D=5, cle="jambe_bu"); o.boite((x - 1.0, 5.6, 4.6), (x + 1.0, 9.6, 5.2), fe, "agdh", D=5, cle="platine")
    def pout(T): bois(T, "#8a6238", "#5c3f22", 6412, "s", 0, 0.8, 0.6); q = ((T.s + T.t) / 2.6) % 1; k = (T.t > 0.5) & (T.t < T.h_ - 0.5); g = bruit3(T.P, 1.6, 6413, 4) > 0.36; T.c = np.where((k & g)[..., None], np.where((q < 0.5)[..., None], hexa("#b3281c"), hexa("#e4dcc6")) * (0.80 + 0.3 * bruit3(T.P, 1.2, 6414, 3))[..., None], T.c); [boulon(T, x, T.h_ / 2, 0.42) for x in (3.3, 11.3)] if T.w > 10 else None
    o.boite((0.7, 5.7, 5.2), (15.3, 9.5, 7.4), pout, "agdhbr", D=6, rond=0.25, cle="poutre_bu"); ta = nomme("disque_bu", lambda T: (matiere(T, "MetalPlates010", "#77716a", 16.0, 1.1, 0.4, 1.0, 0.5), T.mettre(np.abs(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - T.w * 0.42) - 0.12, "#2a2622", 0.7), T.c.__imul__((0.75 + 0.5 * lisse(2.0, 0.2, np.hypot(T.s - T.w / 2, T.t - T.h_ / 2)))[..., None])))
    for x in (4.2, 11.8): o.cylindre((x, 7.6, 7.4), (0, 0, 1), [(1.9, 2.4), (2.1, 2.0), (0.9, 1.8), (1.2, 0)], 10, fe, D=5, haut=ta, bas=None, cle="tampon_bu")
    o.solide((0, 0, 0, 16, 2, 16), (0.7, 3, 3, 15.3, 10, 9))


for _n, _h, _m, _k in (("petit", 6.4, 2.0, 9), ("moyen", 10.6, 0.2, 10), ("grand", 14.6, -0.3, 11)):
    def _faire(n=_n, h=_h, m=_m, k=_k):
        @meuble("tas_charbon_" + n, (1, 1, 1), D=6, matiere="charbon")
        def f(o):
            tas(o, m, m, 16 - m, 16 - m, (0.0, h), CHARBON, k, "tas_" + n, 6, 2.2 if h < 7 else 3.4); R = np.random.default_rng(int(h * 10))
            for i in range(3): x, z = [(m + 0.4, 12.6), (14.6 - m, 3.0), (11.6, 15.0 - m)][i]; r = R.uniform(0.7, 1.2); o.barre((x - r, r * 0.55, z), (x + r, r * 0.6, z + 0.5), r * 1.5, r * 1.1, CHARBON, "ahrgd", D=6, cle=("bloc", i))
            o.solide((max(0, m), 0, max(0, m), min(16, 16 - m), h * 0.6, min(16, 16 - m)))
        return f
    _faire()


# ------------------------------------------------------------------------------------------------ rails de montagnes russes
def P_piste(T): laque_photo(T, "#c3c8c9", 6421, 0.30, large=0.3); T.c = mel(T.c, hexa("#f0f2f2"), 0.6 * lisse(0.5, 0.15, np.abs(T.n[1] - 1) + 0 * T.s)); T.b += 0.25


def P_epine(T): laque_photo(T, "#b0301f", 6422, 0.38, large=0.4, brille=0.28)


def longeron(o, pts, r, N, p, cle, D=4, haut=(0, 1, 0)):
    """Tube suivi le long d'une ligne ; les bouts restent ouverts (la voie continue)."""
    P = [np.asarray(q, float) for q in pts]; fuseau(o, [_anneau(P[i], P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)], r, r, N, haut) for i in range(len(P))], p, cle, D, bouts=(nomme("bout_mr", lambda T: T.fond("#3a3d40")),) * 2)


def attache(o, C, u, h):
    """Traverse triangulaire : deux bras de l'épine aux rails, platine boulonnée. C : centre de la voie, u : vers la droite, h : vers le haut."""
    C, u, h = (np.asarray(v, float) for v in (C, u, h)); pl = nomme("platine_r", lambda T: (P_epine(T), [boulon(T, T.w / 2 + s, T.h_ / 2, 0.3) for s in (-0.8, 0.8)]))
    for s in (-1, 1): o.barre(C - h * 2.6 + u * 0.9 * s, C - h * 0.5 + u * 4.0 * s, 1.4, 1.1, P_epine, "ahrb", haut=h, D=4, cle="bras_r")
    o.barre(C - h * 0.75 - u * 4.6, C - h * 0.75 + u * 4.6, 1.5, 0.7, pl, "ahrb", haut=h, D=5, cle="trav_r")


@meuble("rail_montagnes_russes", (1, 1, 1), D=5, matiere="metal", sol=False)
def rail_mr(o):
    """Voie de montagnes russes : deux tubes de roulement clairs, épine rouge, attaches boulonnées."""
    for x in (4.0, 12.0): longeron(o, [(x, 2, 0), (x, 2, 16)], 1.12, 6, P_piste, "piste")
    longeron(o, [(8, -2.4, 0), (8, -2.4, 16)], 2.1, 6, P_epine, "epine"); [attache(o, (8, 2, z), (1, 0, 0), (0, 1, 0)) for z in (4.0, 12.0)]; o.solide((3, 0, 0, 13, 3, 16))


@meuble("rail_montagnes_russes_pente", (1, 1, 1), D=5, matiere="metal", sol=False)
def rail_mr_pente(o):
    """La même à 45 degrés, qui monte vers l'avant, sur son poteau."""
    d, h = np.array([0, 1, 1]) / math.sqrt(2), np.array([0, 1, -1]) / math.sqrt(2); C = np.array([8.0, 10, 8]); L = 8 * math.sqrt(2)
    for x in (-4.0, 4.0): longeron(o, [C + [x, 0, 0] - d * L, C + [x, 0, 0] + d * L], 1.12, 6, P_piste, "piste", 4, h)
    E_ = C - h * 4.4; longeron(o, [E_ - d * L, E_ + d * L], 2.1, 6, P_epine, "epine", 4, h); [attache(o, C + d * q, (1, 0, 0), h) for q in (-7.54, 0.0, 7.54)]; tube(o, (8, 0.0, 13.5), (8, 9.0, 13.5), 1.2, P_epine, 6, 4, cle="poteau_r"); o.boite((6.0, 0, 11.5), (10.0, 0.7, 15.5), nomme("semelle_r", lambda T: (P_epine(T), [boulon(T, x, y, 0.32) for x in (0.7, T.w - 0.7) for y in (0.7, T.h_ - 0.7)] if T.h_ > 2 else None)), "agdrh", D=5); o.solide((3, 0, 0, 13, 8, 8), (3, 8, 8, 13, 16, 16))


@meuble("rail_montagnes_russes_virage", (1, 1, 1), D=5, matiere="metal", sol=False)
def rail_mr_virage(o):
    """Quart de tour autour du coin arrière gauche."""
    pt = lambda r, a, y: np.array([r * math.cos(a), y, r * math.sin(a)])
    for r, n in ((4.0, 3), (12.0, 5)): longeron(o, [pt(r, math.pi / 2 * k / n, 2) for k in range(n + 1)], 1.12, 6, P_piste, ("piste_v", n))
    longeron(o, [pt(8.0, math.pi / 2 * k / 4, -2.4) for k in range(5)], 2.1, 6, P_epine, "epine_v"); [attache(o, pt(8.0, a, 2), (math.cos(a), 0, math.sin(a)), (0, 1, 0)) for a in (math.radians(15), math.radians(45), math.radians(75))]; o.solide((0, 0, 0, 14, 3, 14))


# ------------------------------------------------------------------------------------------------ puits : seau, poulie, corde
def P_corde(T): T.fond("#b3945c"); q = (T.t * 0.75 + T.s * 0.42 + np.arctan2(T.P[..., 2] - 8, T.P[..., 0] - 8) * 0.48) % 1; T.c *= (0.68 + 0.42 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)))[..., None]; T.h += 0.10 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); T.grain(0.10, 7.0, 6431, 2)


@meuble("corde", (1, 1, 1), D=8, matiere="tissu", sol=False)
def corde(o): tube(o, (8, 0, 8), (8, 16, 8), 0.68, P_corde, 6, 8, cle="corde"); o.solide((7.3, 0, 7.3, 8.7, 16, 8.7))


@meuble("seau_corde", (1, 1, 1), D=7, matiere="bois", sol=False)
def seau_corde(o):
    """Seau de puits : douelles, cercles de fer, eau au fond, anse, corde nouée."""
    fe = nomme("cercle_s", lambda T: (fonte(T, "#474a4c", 6432, 0.5)))
    def douelles(T): bois(T, "#8d6438", "#5c3f22", 6433, "t", 0, 0.8, 0.5); T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.abs(T.s - T.w / 2)) - 0.06, "#1c1209", 0.8, haut=-0.2); T.c = mel(T.c, hexa("#4a4a2c"), 0.35 * lisse(3.0, 0.5, T.P[..., 1]) * bruit3(T.P, 1.2, 6434, 3) * 2); [T.mettre(np.abs(T.P[..., 1] - y) - 0.42, "#4a4d4f", 1, haut=0.25, rond=0.1) for y in (2.4, 5.9)]; T.mettre(T.t - 0.22, "#b98a54", 0.7)
    N = 8; an = lambda r, y: [(8 + r * math.sin(2 * math.pi * (k + 0.5) / N), y, 8 + r * math.cos(2 * math.pi * (k + 0.5) / N)) for k in range(N)]; fuseau(o, [an(3.25, 7.2), an(2.75, 0.5)], douelles, "seau", 7, bouts=(None, nomme("fond_s", lambda T: bois(T, "#6b4a2a", "#4a3320", 6435)))); ide = nomme("dedans_s", lambda T: (bois(T, "#6d4c2a", "#452f1a", 6436, "t"), T.c.__imul__((0.35 + 0.65 * lisse(4.4, 7.2, T.P[..., 1]))[..., None]), T.mettre(T.t - 0.3, "#a57a48", 1))); A_, B_ = an(3.2, 7.2), an(2.75, 5.0)
    for k in range(N): j = (k + 1) % N; q = [A_[k], A_[j], B_[j], B_[k]]; c = np.mean(q, 0); dehors(o, q, c * 2 - np.array([8, c[1], 8]), ide, "ded_s", 4)
    o.bouchon(an(2.75, 5.0)[::-1] if np.cross(np.subtract(A_[1], A_[0]), np.subtract(A_[2], A_[1]))[1] < 0 else an(2.75, 5.0), nomme("eau_s", lambda T: (T.fond("#2f4f52"), T.b.__iadd__(0.7), T.c.__imul__((0.75 + 0.6 * lisse(0.45, 0.62, bruit3(T.P, 1.2, 6437, 3)))[..., None]))), "eau", 5)
    P = [(4.85, 6.4, 8), (5.2, 9.6, 8), (8, 10.6, 8), (10.8, 9.6, 8), (11.15, 6.4, 8)]; [tube(o, P[i], P[i + 1], 0.32, fe, 3, 4, cle=("anse_s", min(i, 3 - i))) for i in range(4)]; tube(o, (8, 10.2, 8), (8, 16, 8), 0.66, P_corde, 4, 8, cle="corde_s"); o.solide((4.8, 0.5, 4.8, 11.2, 7.2, 11.2), (7.4, 7, 7.4, 8.6, 16, 8.6))


@meuble("poulie", (1, 1, 1), D=7, matiere="bois", sol=False)
def poulie(o):
    """Poulie de puits : réa de bois dans sa chape de fer, corde des deux côtés."""
    fe = nomme("chape", lambda T: (fonte(T, "#474a4c", 6441, 0.5), T.usure("#9a9d9f", 0.6, 0.2, 6442, 1.4), T.mettre(T.disque(T.w / 2, 4.4, 0.55), "#a9acad", 1, haut=0.35, rond=0.2) if T.h_ > 4 and T.w > 1 else None))
    def rea(T): bois(T, "#9a6f42", "#66482a", 6443, "s", 0, 0.8, 0.5); e, a = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2), np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); [T.mettre(np.hypot(e * np.cos(a) - 1.75 * math.cos(w), e * np.sin(a) - 1.75 * math.sin(w)) - 0.55, "#140d07", 1, haut=-0.4) for w in np.arange(6) * math.pi / 3]; T.mettre(np.abs(e - 2.75) - 0.08, "#2a1a0c", 0.7); T.mettre(e - 0.75, "#5a5d5f", 1, haut=0.3, rond=0.1); T.mettre(e - 0.3, "#a9acad", 1, haut=0.2)
    go = nomme("gorge_p", lambda T: (bois(T, "#7d5833", "#4f361e", 6444), T.mettre(np.abs(T.t - T.h_ / 2) - 0.42, "#c0a06a", 0.9, haut=-0.3), T.c.__imul__((0.8 + 0.3 * (np.abs((T.s / 0.5) % 1 - 0.5) < 0.3))[..., None]))); o.cylindre((7.05, 9.0, 8), (1, 0, 0), [(3.45, 1.9), (3.45, 0)], 10, go, D=6, haut=rea, bas=rea, plein=False, cle="rea")
    o.boite((6.55, 8.2, 7.1), (7.0, 13.4, 8.9), fe, "agr", D=6, cle="flasque_p"); o.boite((9.0, 8.2, 7.1), (9.45, 13.4, 8.9), fe, "adr", D=6, cle="flasque_q"); o.boite((6.55, 13.0, 7.1), (9.45, 13.7, 8.9), fe, "arh", D=6, cle="chape_h"); tube(o, (8, 13.6, 8), (8, 16, 8), 0.55, fe, 4, 5)
    for z in (4.9, 11.1): tube(o, (8, 0, z), (8, 9.0, z), 0.62, P_corde, 4, 7, cle="corde_p")
    o.solide((6.8, 5.5, 4.4, 9.2, 13, 11.6), (7.4, 0, 4.4, 8.6, 7, 5.6), (7.4, 0, 10.4, 8.6, 7, 11.6))


# ------------------------------------------------------------------------------------------------ basket
P_mat = nomme("mat_bk", lambda T: (laque_photo(T, "#234f8f", 6451, 0.40, large=0.4, brille=0.28), T.c.__setitem__(slice(None), mel(T.c, hexa("#7a4526"), 0.0 * T.s))))


@meuble("poteau_basket", (1, 1, 1), D=5, matiere="metal")
def poteau_basket(o):
    """Poteau du panier : tube carré laqué bleu, collier boulonné, mousse de protection rouge usée."""
    o.boite((6.5, 0, 0.5), (9.5, 16, 3.5), P_mat, "agdr", D=5, rond=0.25, cle="mat_bk"); so = nomme("semelle_bk", lambda T: (laque_photo(T, "#234f8f", 6452, 0.5, large=0.4), [boulon(T, x, y, 0.32) for x in (0.6, T.w - 0.6) for y in (0.7, T.h_ - 0.7)] if T.h_ > 2 else None, boue(T, 0.8, 0.6, g=6453))); o.boite((5.5, 0, 0.0), (10.5, 1.0, 4.5), so, "agdrh", D=6, cle="semelle_bk"); o.solide((6.5, 0, 0.5, 9.5, 16, 3.5))


@meuble("panier_basket", (1, 1, 1), D=5, matiere="metal", sol=False)
def panier_basket(o):
    """Panneau de basket : contreplaqué blanc à cadre rouge, cible, impacts de ballon, arceau orange, filet de corde, bras contreventé."""
    o.boite((6.5, 0, 0.5), (9.5, 12.0, 3.5), P_mat, "agdrh", D=5, rond=0.25, cle="mat_pb"); o.boite((6.9, 9.6, 3.5), (9.1, 11.6, 5.6), P_mat, "gdhb", D=5, cle="bras_pb"); o.barre((8, 5.0, 3.3), (8, 9.8, 5.4), 1.4, 1.0, P_mat, "ahrb", D=5, cle="jambe_pb")
    def pann(T):
        laque_photo(T, "#e2ddcc", 6454, 0.0, large=0.3); w, h = T.w, T.h_; e = np.minimum(np.minimum(T.s, w - T.s), np.minimum(T.t, h - T.t)); T.mettre(np.abs(e - 0.75) - 0.45, "#b3301f", 1); d = np.abs(T.rect(w / 2 - 6, h - 9.2, w / 2 + 6, h - 1.9, 0.1)) - 0.42; T.mettre(d, "#b3301f", 1); T.c = mel(T.c, hexa("#8f8a78"), 0.22 * lisse(0.45, 0.75, bruit3(T.P, 0.6, 6455, 4)) * lisse(9, 3, np.hypot((T.s - w / 2) * 0.7, T.t - h * 0.6))); rayures(T, 10, 6456, 0.25, 4.0); k = lisse(0.02, 0.08, 0.55 * np.exp(-e / 0.5) + 0.55 * bruit3(T.P, 1.0, 6457, 4) - 0.62); T.c = mel(T.c, hexa("#9a7a4e") * (0.8 + 0.4 * bruit3(T.P, 3.0, 6458, 2))[..., None], k); [boulon(T, w / 2 + x, h - 3.0 + y, 0.32) for x in (-1.6, 1.6) for y in (-0.9, 0.9)]
    do = nomme("dos_pb", lambda T: (bois(T, "#a5834f", "#7d6038", 6459, "s", 0, 0.6, 0.4), [T.mettre(np.abs(T.t - y) - 0.8, "#4a4d50", 1, haut=0.3, rond=0.1) for y in (4.0, 14.0)])); o.boite((-8, 8, 5.6), (24, 26, 6.9), laque("#b3301f", 6460, 0.45), "gdhb", D=3.5, a=(pann, {"D": 5}), r=(do, {"D": 3}), cle="panneau_pb")
    ar = laque("#d8641f", 6461, 0.25); N = 10; C = np.array([8, 10.4, 11.5]); P = [C + [4.3 * math.sin(2 * math.pi * k / N), 0, 4.3 * math.cos(2 * math.pi * k / N)] for k in range(N)]; [o.barre(P[k], P[(k + 1) % N], 0.42, 0.42, ar, "ahrb", D=5, cle="arceau") for k in range(N)]; o.boite((6.4, 9.8, 6.9), (9.6, 11.0, 7.4), ar, "agdhb", D=5, cle="platine_pb"); [o.barre((8 + s * 1.4, 9.9, 7.1), (8 + s * 2.4, 10.3, 8.0), 0.4, 0.4, ar, "ahrb", D=4, cle="equerre") for s in (-1, 1)]
    def filet(T): T.fond("#d9d4c4"); u = T.s / T.w * 2; v = T.t / 2.05; d = np.minimum(np.abs(((u + v) % 1) - 0.5), np.abs(((u - v) % 1) - 0.5)); T.a[:] = np.where(d < 0.09, 1.0, 0.0); T.c *= (0.75 + 0.35 * bruit3(T.P, 2.0, 6462, 2))[..., None]
    Q = lambda r, y: [C + [r * math.sin(2 * math.pi * k / 5 + 0.3), y - 10.4, r * math.cos(2 * math.pi * k / 5 + 0.3)] for k in range(5)]; A_, B_, D_ = Q(4.2, 10.3), Q(3.0, 6.6), Q(2.6, 3.2)
    for a, b, c in ((A_, B_, "h"), (B_, D_, "b")): [ajouree(o.plan([a[k], a[(k + 1) % 5], b[(k + 1) % 5], b[k]], filet, ("filet", c), 6, double=True, ao=0.1)) for k in range(5)]
    o.solide((6.5, 0, 0.5, 9.5, 12, 3.5), (-8, 8, 5.6, 24, 26, 7), (3.5, 9.8, 7, 12.5, 10.8, 16))
