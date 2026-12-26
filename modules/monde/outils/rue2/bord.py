"""Objets d'avion, de navire, de sous-marin, de phare, de grotte et de prison d'avant le 23/12, refaits. Même méthode que machines.py ; identifiants, états, place et
collisions d'origine, pas une face de plus qu'avant. Avant vers z."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_machines" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_machines", _Path(__file__).resolve().parent / "machines.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_machines"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_machines"]).items() if not k.startswith("_") and k != "FACES"})

ACAJOU, ACAJOU_F, LAITON = "#8a4a2c", "#552a18", "#b08a45"


def acajou(g, sens="s"): return nomme("acajou%d%s" % (g, sens), lambda T: (bois(T, ACAJOU, ACAJOU_F, g, sens, 0, 0.6, 0.35), T.b.__iadd__(0.12)))


def laiton(g=7001, sens="s"): return nomme("laiton%d%s" % (g, sens), lambda T: (acier(T, LAITON, g, sens, 0.5), T.usure("#e2c98a", 0.5, 0.2, g + 1, 1.6), setattr(T, "c", mel(T.c, hexa("#5a5a34"), 0.35 * lisse(0.58, 0.80, bruit3(T.P, 0.9, g + 2, 3))))))


def lueur_max(T, k, v): T.g = np.maximum(T.g, v * k)


# ------------------------------------------------------------------------------------------------ avion
def tissu_avion(T):
    """Tissu de siège d'avion : bleu profond, chevrons fins, dossier lustré par l'usage."""
    T.fond("#2c4163"); u = np.abs((T.s / 1.5) % 1 - 0.5) * 1.5; k = np.abs(((T.t + u) / 1.0) % 1 - 0.5) < 0.16; T.c = np.where(k[..., None], hexa("#37517b"), T.c); q = bruit3(T.P, 0.35, 7011, 3); T.c *= (0.80 + 0.36 * q)[..., None]; T.h += 0.35 * q; T.grain(0.08, 6, 7012, 2); T.trame(0.03)


def siege_avion_(o, x0, x1):
    """Un siège : pieds sur rail, assise et dossier rembourrés, têtière claire, ceinture bouclée, tablette et pochette au dos."""
    gr = alu("#8b9094", 7013); fonce = nomme("plast_a", avec(plastique, "#4a4f55", 7014, 0.25)); b0, b1 = x0 + 0.9, x1 - 0.9
    def pied(T): gr(T); T.a = np.where((T.t > 1.2) & (T.t < T.h_ - 0.9) & (np.abs(T.s - T.w / 2) < T.w / 2 - 1.2), 0.0, 1.0)
    for x in (x0 + 1.6, x1 - 1.6): ajouree(o.plan([(x, 5.4, 9.6), (x, 5.4, 2.0), (x, 0, 2.0), (x, 0, 9.6)], pied, "pied_a", 4, double=True))
    def assise(T):
        tissu_avion(T)
        if T.w > 4 and T.h_ > 6:                                                 # dessus : ceinture bouclée
            y = T.h_ * 0.50; T.c *= (1 - 0.35 * lisse(1.0, 0.3, np.abs(T.t - y)))[..., None]; T.mettre(np.abs(T.t - y - 0.25 * np.sin(T.s)) - 0.42, "#1c1f24", 1, haut=0.12, rond=0.1); T.mettre(T.rect(T.w / 2 - 0.95, y - 0.72, T.w / 2 + 0.95, y + 0.72, 0.15), "#a9aeb1", 1, haut=0.25, rond=0.12, brillant=0.4); T.mettre(T.rect(T.w / 2 - 0.5, y - 0.38, T.w / 2 + 0.6, y + 0.38, 0.1), "#6d7276", 1, haut=0.05)
    o.coussin((b0, 5.4, 1.4), (b1, 8.8, 13.4), assise, 0.7, "agd", D=4, cle="assise_a")
    def dos(T):
        fonce(T); T.mettre(np.abs(T.rect(0.5, 2.6, T.w - 0.5, 7.0, 0.4)) - 0.10, "#1b1d20", 0.9, haut=-0.1); T.mettre(T.rect(T.w / 2 - 0.5, 2.0, T.w / 2 + 0.5, 3.0, 0.2), "#9a9fa2", 1, haut=0.15); T.mettre(T.rect(0.6, 7.8, T.w - 0.6, T.h_ - 0.4, 0.2), "#31476b", 1, haut=0.15, rond=0.2); T.mettre(np.maximum(np.abs(T.t - 8.05) - 0.12, np.abs(T.s - T.w / 2) - T.w / 2 + 0.7), "#141619", 0.8)
    with o.place(0, 7.6, 2.4, rx=-14): o.coussin((b0 + 0.05, 0, -2.0), (b1 - 0.05, 11.6, 0.6), tissu_avion, 0.6, "agd", D=4, cle="dossier_a"); o.plan([(b1 - 0.05, 11.6, -2.0), (b0 + 0.05, 11.6, -2.0), (b0 + 0.05, 0, -2.0), (b1 - 0.05, 0, -2.0)], dos, "dos_a", 5); o.boite((b0 + 0.4, 8.2, 0.5), (b1 - 0.4, 11.75, 1.1), nomme("tetiere", lambda T: (tissu(T, "#d5d0c0", 7016, 0.04, 0.2, 0.1), T.mettre(np.abs(T.t - T.h_ + 0.45) - 0.07, "#8f8a78", 0.7))), "agdbh", D=4, cle="tetiere")


def accoudoir(o, x):
    """Accoudoir relevable : manchette souple, montant, bouton."""
    o.boite((x, 9.6, 1.8), (x + 1.2, 10.8, 11.4), nomme("manch", lambda T: (gomme(T, "#3b3f45", 7017, 0.15), T.mettre(T.disque(T.w - 1.1, T.h_ / 2, 0.32), "#a9aeb1", 1, haut=0.2) if T.w > 5 and T.h_ < 2 else None)), "agdhb", D=4, rond=0.3, cle="manch"); o.boite((x + 0.2, 5.0, 2.0), (x + 1.0, 9.6, 4.6), alu("#8b9094", 7013), "agd", D=3, cle="mont_a")


@meuble("siege_avion", (1, 1, 1), D=4, matiere="tissu")
def siege_avion(o): sobre(o); siege_avion_(o, 1.0, 15.0); accoudoir(o, 1.0); accoudoir(o, 13.8); o.solide((1, 0, 0, 15, 9, 13), (1, 9, 0, 15, 18, 3))


@meuble("siege_avion_double", (1, 1, 1), D=4, matiere="tissu")
def siege_avion_double(o): sobre(o); siege_avion_(o, 0.0, 8.3); siege_avion_(o, 7.7, 16.0); [accoudoir(o, x) for x in (0.0, 7.4, 14.8)]; o.solide((0, 0, 0, 16, 9, 13), (0, 9, 0, 16, 18, 3))


def loquet(T, x, y, l=1.6):
    """Loquet rouge des chariots de cabine."""
    T.mettre(T.rect(x - l / 2 - 0.25, y - 0.55, x + l / 2 + 0.25, y + 0.55, 0.2), "#4a4f52", 1, haut=0.1); T.mettre(T.rect(x - l / 2, y - 0.32, x + l / 2, y + 0.32, 0.15), "#b3281c", 1, haut=0.25, rond=0.15)


@meuble("chariot_repas", (1, 1, 1), D=6, matiere="metal")
def chariot_repas(o):
    """Chariot de cabine : caisse d'aluminium brossé, porte à loquet, consignes, grille d'aération, cafetière et gobelet dessus."""
    sobre(o); al = nomme("alu_ch", lambda T: (inox_photo(T, "#a9adaf", 7021), rivets(T, 0.5, 3.0, 0.12)))
    def porte(T):
        inox_photo(T, "#b2b6b8", 7022); d = T.rect(0.4, 0.5, T.w - 0.4, T.h_ - 0.5, 0.25); T.mettre(np.abs(d) - 0.10, "#1f2224", 0.95, haut=-0.2); loquet(T, T.w / 2, 1.9, 2.0); etiquette(T, 1.4, 5.0, T.w - 1.4, 8.4, "#e8e4d6", "REPAS", "#1f4f8f", 7023, 0.34); persiennes(T, 1.6, 9.6, T.w - 1.6, 12.6, 0.62); T.mettre(T.disque(T.w - 1.1, 9.0, 0.26), "#d9b02c", 1, haut=0.1)
    o.boite((4.5, 1.6, 1.6), (11.5, 15.6, 14.6), al, "gdr", D=4, a=(porte, {"D": 7}), b=(al, {"D": 1.5}), cle="caisse_ch")
    def plateau(T):
        inox_photo(T, "#b9bdbf", 7025); T.mettre(np.abs(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.3)) - 0.10, "#5d6265", 0.8, haut=-0.1); T.mettre(T.rect(1.0, 7.8, 6.4, 12.2, 0.2), "#7b3b2c", 1, haut=0.1); T.mettre(T.disque(2.6, 9.6, 0.95), "#e8e4d6", 1, haut=0.1); T.mettre(T.disque(2.6, 9.6, 0.66), "#d3cfbf", 1); T.mettre(T.rect(4.0, 8.5, 5.9, 11.4, 0.1), "#d8d2be", 1, haut=0.05); lignes(T, 4.2, 8.8, 5.7, 11.0, 0.5, "#5d6066", 0.8, 7026, 0.15, 0.08)
    o.boite((4.2, 15.6, 1.2), (11.8, 16.2, 15.0), al, "agdrb", D=4, h=(plateau, {"D": 5}), cle="tablette_ch"); o.boite((4.6, 13.0, 14.6), (11.4, 13.7, 15.6), caout("#23262a", 7027), "aghdb", D=4, cle="poignee_ch")
    caf = nomme("cafe_ch", lambda T: (inox_photo(T, "#c4c8ca", 7028), T.mettre(np.abs(T.t - 0.35) - 0.12, "#1d1f21", 1))); o.cylindre((8.9, 16.2, 4.2), (0, 1, 0), [(1.0, 1.8), (1.25, 0)], 6, caf, D=6, haut=nomme("cafe_h", avec(plastique, "#1d1f21", 7029)), cle="cafe")
    o.cylindre((6.2, 16.2, 4.6), (0, 1, 0), [(0.62, 1.6), (0.5, 0)], 5, nomme("gob", avec(papier, "#e0dcce", 7030)), D=5, haut=nomme("gob_h", lambda T: (T.fond("#e0dcce"), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.42), "#3a2a1c", 1))), cle="gob")
    for x in (4.9, 10.0):
        for z in (2.4, 12.4): o.boite((x, 0, z), (x + 1.1, 1.6, z + 1.5), caout("#1f2123", 7031), "agdr", D=3, cle="roul_ch")
    o.solide((4, 0, 1, 12, 16, 15))


@meuble("galley_avion", (1, 1, 1), D=6, matiere="metal")
def galley_avion(o):
    """Cuisine de bord : deux fours, plan d'inox à rebord, deux tiroirs à loquet, cafetière dans sa niche."""
    sobre(o); al = nomme("alu_g", lambda T: (inox_photo(T, "#a9adaf", 7041), rivets(T, 0.5, 3.0, 0.12)))
    def haut_(T):
        inox_photo(T, "#b2b6b8", 7042)
        for i, x in enumerate((0.5, 5.9)):
            T.mettre(T.rect(x, 0.6, x + 5.0, 6.7, 0.3), "#83888b", 1, haut=0.12, rond=0.1); d = T.rect(x + 0.6, 1.2, x + 4.4, 4.7, 0.4); T.mettre(d, "#101315", 1, haut=-0.15); q = (T.s - x) * 0.8 + T.t; T.c = np.where(((d < -0.15) & ((np.abs(q - 3.3) < 0.35) | (np.abs(q - 4.3) < 0.12)))[..., None], mel(T.c, hexa("#7f9499"), 0.5), T.c)
            e = T.rect(x + 0.8, 5.2, x + 2.9, 6.1, 0.1); T.mettre(e, "#0f1a12", 1, haut=-0.05); T.texte("180" if i == 0 else "--", x + 1.85, 5.65, 0.6, "#6fd07a", force=1); lueur_max(T, T.m(e) * (T.c.max(-1) > 0.5), 0.6); T.mettre(T.disque(x + 3.8, 5.65, 0.36), "#2a2d30", 1, haut=0.25, rond=0.15)
        d = T.rect(11.4, 0.6, 15.5, 6.7, 0.2); T.mettre(d, "#23272a", 1, haut=-0.3); T.mettre(T.rect(12.3, 1.2, 14.6, 2.6, 0.2), "#8f9497", 1, haut=0.2); T.mettre(T.rect(13.2, 2.6, 13.7, 3.4), "#5d6265", 1); T.mettre(T.rect(12.5, 3.7, 14.4, 6.2, 0.5), "#c3c8ca", 1, haut=0.25, rond=0.3); T.mettre(T.rect(12.5, 4.6, 14.4, 6.2, 0.5), "#33211a", 0.85); T.mettre(np.abs(T.disque(14.6, 4.9, 0.55)) - 0.12, "#1d1f21", 1)
    def bas_(T):
        inox_photo(T, "#a2a7aa", 7043)
        for i, x in enumerate((0.5, 8.2)):
            T.mettre(np.abs(T.rect(x, 0.6, x + 7.3, T.h_ - 0.8, 0.3)) - 0.11, "#1f2224", 0.95, haut=-0.2); loquet(T, x + 3.65, 1.7, 1.8); T.mettre(T.rect(x + 1.6, 3.2, x + 5.7, 3.9, 0.3), "#2b2f32", 1, haut=0.35, rond=0.3); etiquette(T, x + 1.5, 4.7, x + 5.8, 7.0, "#e8e4d6", ("BOISSONS", "REPAS")[i], ("#1f4f8f", "#2f7a4a")[i], 7044 + i, 0.3)
        T.mettre(T.h_ - 0.7 - T.t, "#2c3033", 1)
    def plan_(T): inox_photo(T, "#bcc0c2", 7046); T.mettre(np.abs(T.rect(0.4, -1, T.w - 0.4, T.h_ - 0.4, 0.3)) - 0.09, "#6a6f72", 0.7, haut=0.1); T.c = mel(T.c, hexa("#6a4a30"), 0.35 * T.m(np.abs(T.disque(12.9, 2.0, 0.8)) - 0.08))
    o.boite((0, 0, 0), (16, 8.4, 14.6), al, "gdr", D=3, a=(bas_, {"D": 6}), cle="bas_g"); o.boite((0, 8.4, 0), (16, 16, 10.6), al, "gdrh", D=3, a=(haut_, {"D": 7}), cle="haut_g"); o.boite((0, 8.4, 10.6), (16, 9.0, 15.2), al, "agdb", D=3, h=(plan_, {"D": 5}), cle="plan_g")
    for x in (0.9, 6.3): o.boite((x, 13.6, 10.6), (x + 4.2, 14.2, 11.4), alu("#c4c8ca", 7047), "aghb", D=5, rond=0.2, cle="pg")
    o.solide((0, 0, 0, 16, 9, 15), (0, 9, 0, 16, 16, 11))


# ------------------------------------------------------------------------------------------------ passerelle et sous-marin
def pupitre(o, x0, x1, prof, ecran, bureau, coul, g):
    """Meuble à écran et pupitre incliné. prof : z du dos, haut, z du haut de l'écran, (z, y) du pied de l'écran, (z, y) du bord, (z, y) du genou."""
    zb, H, zt, (ze, ye), (zf, yf), (zk, yk) = prof; p = nomme("pup%d" % g, lambda T: laque_photo(T, coul, g, 0.30, large=0.3)); e = 1.3; q = lambda A, B, pe, cle, D: o.plan([(x0, A[1], A[0]), (x1, A[1], A[0]), (x1, B[1], B[0]), (x0, B[1], B[0])], pe, cle, D)
    q((zb, H), (zt, H), p, "h", 2.5); q((zt, H), (ze, ye), ecran, "e", 8); q((ze, ye), (zf, yf), bureau, "b", 8); q((zf, yf), (zf, yf - e), nomme("chant%d" % g, lambda T: gomme(T, "#24272a", g + 1, 0.2)), "c", 4); q((zf, yf - e), (zk, yk), p, "s", 2)
    def pied(T): p(T); persiennes(T, 1.6, T.h_ - 2.6, T.w - 1.6, T.h_ - 0.9, 0.7); T.mettre(np.abs(T.rect(0.8, 0.5, T.w - 0.8, T.h_ - 0.5, 0.2)) - 0.08, "#17191b", 0.8, haut=-0.1); [boulon(T, x, 1.1, 0.24) for x in (1.4, T.w - 1.4)]
    q((zk, yk), (zk, 0), pied, "k", 4); o.plan([(x1, H, zb), (x0, H, zb), (x0, 0, zb), (x1, 0, zb)], p, "r", 1.5)
    C = ([(zb, H), (zt, H), (ze, ye), (zb, ye)], [(zb, ye), (ze, ye), (zf, yf), (zf, yf - e)], [(zb, ye), (zf, yf - e), (zk, yk), (zb, yk)], [(zb, yk), (zk, yk), (zk, 0), (zb, 0)])
    for i, c in enumerate(C):
        for x, s in ((x0, 1), (x1, -1)): dehors(o, [(x, y, z) for z, y in c], ((x0 + x1) / 2, H / 2, (zb + zk) / 2), p, ("cote", i, s), 3)
    return p


def touches(T, x, y, nx, ny, pas=0.85, g=1, coul=("#c9c4b4",)):
    """Petites touches carrées en rangées."""
    r = np.random.default_rng(g)
    for j in range(ny):
        for i in range(nx): T.mettre(T.rect(x + pas * i, y + pas * j, x + pas * (i + 0.76), y + pas * (j + 0.76), 0.08), coul[int(r.integers(len(coul)))], 1, haut=0.18, rond=0.1)


def scope(T, x, y, r, a0=0.7, coul="#4fd078", echos=()):
    """Écran rond de sonar ou de radar : cercles, graduation, balayage, échos."""
    d = T.disque(x, y, r); T.mettre(T.disque(x, y, r * 1.10), "#17191b", 1, haut=0.15, rond=0.12); T.mettre(d, "#0a1f14", 1, haut=-0.1); X, Y = T.s - x, T.t - y; e = np.hypot(X, Y) / r; a = np.arctan2(-Y, X); m = d < -0.05; c = hexa(coul)
    b = ((a - a0) / (2 * math.pi)) % 1; k = 0.42 * np.clip(1 - b * 3.4, 0, 1) ** 1.6; k = np.maximum(k, 0.45 * lisse(0.09, 0.03, np.abs(((e * 3 + 0.5) % 1) - 0.5) / 3 * r)); k = np.maximum(k, 0.30 * (np.minimum(np.abs(X), np.abs(Y)) < 0.05)); k = np.maximum(k, 0.9 * (np.abs(np.sin(a - a0)) * e * r < 0.07) * (np.cos(a - a0) > 0)); k = np.maximum(k, 0.7 * (e > 0.92) * (np.abs(((a / math.pi * 18) % 1) - 0.5) < 0.12))
    for ex, ey, er in echos: k = np.maximum(k, lisse(er, er * 0.4, np.hypot(X - ex * r, Y - ey * r)))
    k = np.where(m, k, 0); T.c = mel(T.c, c, k); lueur_max(T, k, 0.75)


def carte_marine(T, x0, y0, x1, y1, g=1):
    """Carte électronique : terre, hauts-fonds, route tracée, navire."""
    d = T.rect(x0, y0, x1, y1, 0.2); T.mettre(T.rect(x0 - 0.45, y0 - 0.45, x1 + 0.45, y1 + 0.45, 0.3), "#17191b", 1, haut=0.15, rond=0.1); m = d < 0; q = bruit3(P3(T.s, T.t, np.full_like(T.s, g)), 0.34, g, 3); c = mel(hexa("#12304a"), hexa("#1d4a68"), lisse(0.40, 0.55, q)); c = mel(c, hexa("#2f6f80"), lisse(0.55, 0.57, q)); c = mel(c, hexa("#6d7650"), lisse(0.60, 0.61, q))
    k = lisse(0.05, 0.02, np.minimum(np.abs((T.s - x0) % 2.0 - 1.0), np.abs((T.t - y0) % 2.0 - 1.0))); c = mel(c, hexa("#7fa6b4"), 0.25 * k); T.c = np.where(m[..., None], c, T.c); T.h = np.where(m, 0, T.h); T.b = np.where(m, 0.2, T.b); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; T.g = np.where(m, 0.55, T.g)
    P = ((x0 + 0.4, y1 - 0.5), (mx - 0.6, my + 0.7), (mx + 0.8, my - 0.3), (x1 - 0.4, y0 + 0.6)); [T.mettre(np.maximum(T.trait(*a, *b) - 0.06, d), "#e0913a", 1) for a, b in zip(P[:-1], P[1:])]; T.mettre(T.poly([(mx - 0.6, my + 0.2), (mx - 0.25, my + 1.05), (mx - 0.95, my + 1.05)]), "#e9e4d2", 1)


@meuble("console_navigation", (1, 1, 1), D=5, matiere="metal")
def console_navigation(o):
    """Console de passerelle : deux écrans (carte et radar), clavier, boule de commande, cadrans, bloc de quart."""
    sobre(o)
    def ecran(T): laque_photo(T, "#3c4347", 7051, 0.2, large=0.25); carte_marine(T, 0.9, 0.9, 8.6, T.h_ - 0.9, 7052); T.mettre(T.rect(9.5, 0.5, 14.6, T.h_ - 0.4, 0.3), "#17191b", 1, haut=0.12); scope(T, 12.05, T.h_ / 2, 2.05, 0.9, "#59c98a", ((0.35, -0.4, 0.22), (-0.5, 0.2, 0.30), (0.1, 0.62, 0.18)))
    def bureau(T):
        laque_photo(T, "#6b7478", 7053, 0.35, large=0.3); touches(T, 1.0, 1.0, 7, 4, 0.82, 7054, ("#d3cebe", "#d3cebe", "#b9b4a4")); T.mettre(T.rect(7.4, 0.9, 10.2, 3.9, 0.2), "#2b2f32", 1, haut=0.05); T.mettre(T.disque(8.8, 2.4, 0.85), "#1a1c1e", 1); T.mettre(T.disque(8.8, 2.4, 0.66), "#a83a2a", 1, haut=0.35, rond=0.6); [voyant(T, 11.4 + 1.1 * i, 1.5, 0.30, c, i != 2) for i, c in enumerate(("#58d060", "#e0a030", "#d0382a"))]
        [cadran(T, x, 3.4, 0.72, a) for x, a in ((11.6, 0.4), (13.5, 0.7))]; T.mettre(T.rect(1.0, 5.2, 7.0, 7.2, 0.15), "#e4dfcf", 1); lignes(T, 1.3, 5.45, 6.7, 7.0, 0.42, "#33373c", 0.85, 7055, 0.14, 0.08); T.mettre(T.rect(8.0, 5.0, 13.8, 7.0, 0.5), "#24272a", 1, haut=0.35, rond=0.3); T.mettre(T.rect(9.6, 5.4, 12.2, 6.6, 0.2), "#33373b", 1, haut=-0.1)
    pupitre(o, 0.5, 15.5, (1.0, 16.0, 4.6, (6.0, 10.2), (13.6, 7.4), (11.2, 5.2)), ecran, bureau, "#39424a", 7057); o.solide((0.5, 0, 1, 15.5, 9, 13), (0.5, 9, 1, 15.5, 16, 6))


@meuble("console_sonar", (1, 1, 1), D=5, matiere="metal")
def console_sonar(o):
    """Poste de sonar : grand écran rond, chute d'eau verte, casque d'écoute posé, potentiomètres."""
    sobre(o)
    def ecran(T):
        laque_photo(T, "#3a4148", 7061, 0.2, large=0.25); H = T.h_; scope(T, 4.2, H / 2, 2.75, 0.5, "#4fd078", ((0.45, -0.35, 0.28), (-0.3, -0.55, 0.16), (-0.55, 0.4, 0.22), (0.2, 0.5, 0.14))); d = T.rect(8.2, 0.9, 13.0, H - 0.9, 0.2); T.mettre(T.rect(7.8, 0.5, 13.4, H - 0.5, 0.3), "#17191b", 1, haut=0.12); m = d < 0; r = np.random.default_rng(7062).random((40, 60)); q = r[np.clip((T.t * 6).astype(int), 0, 39), np.clip(((T.s - 8.2) * 12).astype(int), 0, 59)] ** 3
        q = np.maximum(q * 0.5, 0.9 * lisse(0.18, 0.05, np.abs(T.s - 10.1 - 0.5 * np.sin(T.t * 0.9)))) * (0.5 + 0.5 * T.t / H); T.c = np.where(m[..., None], mel(hexa("#08160f"), hexa("#4fd078"), q), T.c); T.g = np.where(m, 0.7 * q, T.g); T.h = np.where(m, 0, T.h)
    def bureau(T):
        laque_photo(T, "#666f74", 7063, 0.35, large=0.3); touches(T, 0.8, 0.8, 6, 3, 0.8, 7064, ("#d3cebe", "#b9b4a4")); [(T.mettre(T.disque(6.9 + 1.7 * i, 1.7, 0.62), "#1b1d1f", 1, haut=0.3, rond=0.25), T.mettre(T.trait(6.9 + 1.7 * i, 1.7, 6.9 + 1.7 * i + 0.45 * math.cos(a), 1.7 - 0.45 * math.sin(a)) - 0.06, "#e8e4d6", 1)) for i, a in enumerate((0.8, 2.2, 1.4))]
        voyant(T, 12.6, 1.4, 0.32, "#d0382a"); T.mettre(np.abs(T.disque(4.0, 5.3, 1.7)) - 0.20, "#1b1d1f", 1, haut=0.3, rond=0.2); [T.mettre(T.disque(x, 5.6, 0.85), "#26292c", 1, haut=0.45, rond=0.5) for x in (2.4, 5.6)]; T.mettre(np.minimum(T.trait(5.8, 6.2, 8.6, 6.6), T.trait(8.6, 6.6, 12.8, 5.0)) - 0.13, "#1b1d1f", 1, haut=0.2); T.mettre(T.rect(9.0, 3.4, 13.0, 4.8, 0.1), "#e4dfcf", 1); lignes(T, 9.2, 3.55, 12.8, 4.7, 0.4, "#33373c", 0.85, 7065, 0.14, 0.08)
    pupitre(o, 1.0, 15.0, (1.0, 16.2, 3.8, (5.6, 9.4), (13.1, 6.8), (10.8, 4.8)), ecran, bureau, "#374049", 7067); o.solide((1, 0, 1, 15, 9, 13), (1, 9, 1, 15, 16, 6))


@meuble("poste_commande_sous_marin", (1, 1, 1), D=5, matiere="metal")
def poste_commande(o):
    """Poste de barre de sous-marin : assiette et profondeur, deux manches de barre, levier de gaz, manette d'alarme."""
    def ecran(T): laque_photo(T, "#5d6a5c", 7071, 0.3, large=0.3); y = T.h_ / 2; [cadran(T, x, y, 1.15, a) for x, a in ((1.9, 0.35), (4.9, 0.6))]; cadran(T, 9.0, y, 1.25, 0.5, "#1c2a22"); k = T.trait(8.0, y + 0.2, 10.0, y - 0.2) - 0.10; T.mettre(k, "#6fd07a", 1); lueur_max(T, T.m(k), 0.7); etiquette(T, 11.2, 0.4, 14.4, T.h_ - 0.4, "#e4dfcf", "PLONGÉE", "#b3281c", 7072, 0.32)
    def bureau(T):
        laque_photo(T, "#7b8678", 7073, 0.4, large=0.3); zebra(T, T.rect(11.2, 0.9, 14.4, 4.1, 0.2), 1.3); T.mettre(T.rect(11.7, 1.4, 13.9, 3.6, 0.2), "#8f1f16", 1, haut=0.1); [T.mettre(T.rect(x, 2.2, x + 0.6, 6.8, 0.25), "#141617", 1, haut=-0.35) for x in (2.6, 5.6, 8.6)]; [(voyant(T, 1.2 + 1.1 * i, 8.0, 0.28, c, i % 2 == 0)) for i, c in enumerate(("#58d060", "#e0a030", "#58d060", "#d0382a", "#58d060"))]; touches(T, 8.0, 7.6, 7, 1, 0.85, 7074)
    pupitre(o, 0.5, 15.5, (1.0, 14.2, 2.8, (3.6, 11.0), (14.2, 7.6), (11.6, 5.6)), ecran, bureau, "#4d5a4e", 7076); al, no = alu("#a4a9ab", 7077), nomme("boule_p", avec(plastique, "#a8321f", 7078, 0.4))
    for i, (x, a, h) in enumerate(((3.4, 18, 4.6), (6.4, -12, 4.6), (9.4, 6, 4.0))):
        with o.place(x, 9.2, 8.0, rx=a): o.barre((0, 0, 0), (0, h, 0), 0.5, 0.5, al, "ahrb", haut=(0, 0, 1), D=3, cle="tige_p"); o.boite((-0.95, h - 0.2, -0.8), (0.95, h + 1.3, 0.8), no if i < 2 else nomme("boule_n", avec(plastique, "#24272a", 7079, 0.4)), "agdrh", D=4, rond=0.4, cle=("boule", i // 2))
    o.solide((0.5, 0, 1, 15.5, 9, 14), (0.5, 9, 1, 15.5, 14, 4))


@meuble("radar_bord", (1, 1, 1), D=5, matiere="metal")
def radar_bord(o):
    """Radar de passerelle : écran sous sa visière de caoutchouc, clavier, antenne à fente sur le capot."""
    p = laque("#48555c", 7081, 0.35)
    def face(T): laque_photo(T, "#4c5960", 7082, 0.3, large=0.3); T.mettre(T.rect(0.8, 0.9, 8.6, 8.7, 0.4), "#17191b", 1, haut=0.1); scope(T, 4.7, 4.8, 3.3, 1.1, "#59c98a", ((0.4, -0.3, 0.32), (-0.45, 0.35, 0.40), (-0.2, -0.6, 0.2))); touches(T, 9.4, 1.2, 2, 5, 0.95, 7083, ("#d3cebe", "#b9b4a4")); [(T.mettre(T.disque(10.3, 7.0 + 1.5 * i, 0.55), "#1b1d1f", 1, haut=0.3, rond=0.2)) for i in range(2)]; T.texte("RADAR", 4.7, 10.2, 0.95, "#d8d2c0", force=0.9); persiennes(T, 1.2, 11.2, 8.0, 12.8, 0.6)
    o.boite((2.0, 0, 2.0), (14.0, 14.0, 12.0), p, "gdrh", D=3, a=(face, {"D": 7}), cle="caisse_r"); no = caout("#1d1f21", 7084); a, b = [(2.7, 13.2, 12.0), (10.7, 13.2, 12.0), (10.7, 5.2, 12.0), (2.7, 5.2, 12.0)], [(1.9, 14.2, 14.5), (11.5, 14.2, 14.5), (11.5, 7.2, 13.6), (1.9, 7.2, 13.6)]
    for i in (0, 1, 3): j = (i + 1) % 4; dehors(o, [a[i], a[j], b[j], b[i]], (6.7, 9, 12.5), no, ("vis", i), 3, double=True)
    o.cylindre((8, 14.0, 7), (0, 1, 0), [(1.1, 3.6), (1.5, 0)], 8, p, D=4, cle="mat_r"); o.boite((1.0, 17.6, 5.9), (15.0, 20.0, 8.1), nomme("ant_r", lambda T: (laque_photo(T, "#d5d2c6", 7085, 0.25), T.mettre(np.abs(T.t - T.h_ / 2) - 0.25, "#8f9190", 0.9, haut=-0.1) if T.w > 6 else None)), "agdhrb", D=4, rond=0.3); o.solide((2, 0, 2, 14, 14, 12), (1, 17, 5, 15, 20, 9))


# ------------------------------------------------------------------------------------------------ navire ancien
@meuble("barre_navire", (1, 1, 1), D=6, matiere="bois")
def barre_navire(o):
    """Roue de gouvernail à huit poignées tournées, cercle de laiton, moyeu, colonne d'acajou à moulures."""
    sobre(o); C, Z, R = np.array([8.0, 13.8, 7.6]), 0.55, 7.75; w = nomme("roue_b", avec(bois, "#95552f", "#5a2f1a", 7091, "s", 0, 0.6, 0.45)); lt = laiton(7092)
    def roue_(T):
        w(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); a = np.arctan2(y, x); u = ((a / (math.pi / 4) + 0.5) % 1 - 0.5) * (math.pi / 4); t, r = d * np.sin(u), d * np.cos(u); jante = np.abs(d - 4.9) - 0.62; prof = 0.24 + 0.13 * np.cos((r - 1.4) * 1.9) * (r < 4.5) + 0.16 * np.exp(-((r - 6.7) / 0.55) ** 2) - 0.08 * np.exp(-((r - 5.85) / 0.2) ** 2); rayon = np.maximum(np.abs(t) - prof, r - 7.6); m = d - 1.55
        k = np.minimum(np.minimum(jante, rayon), m); T.h += 0.45 * np.sqrt(np.clip(-k / 0.5, 0, 1)); T.c *= (1 - 0.35 * lisse(-0.35, 0.0, k))[..., None]; c = T.c.copy(); lt(T); z = (np.abs(d - 4.9) < 0.20) | (d < 1.15); T.c = np.where(z[..., None], T.c, c); T.mettre(np.abs(d - 1.15) - 0.07, "#2a1609", 0.8); [T.mettre(np.hypot(x - 4.9 * math.cos(q), y - 4.9 * math.sin(q)) - 0.14, "#5e4a22", 1) for q in np.arange(16) * math.pi / 8 + 0.2]
        T.a = np.where(k < 0, 1.0, 0.0)
    for s in (1, -1): c = C + [0, 0, s * Z]; ajouree(o.plan([c + [-R * s, R, 0], c + [R * s, R, 0], c + [R * s, -R, 0], c + [-R * s, -R, 0]], roue_, "roue_b", 7, ao=0.4))
    o.cylindre(C - [0, 0, Z], (0, 0, 1), [(5.6, 2 * Z), (5.6, 0)], 12, w, D=4, cle="tranche_b"); o.cylindre(C - [0, 0, 3.0], (0, 0, 1), [(0.9, 4.4), (1.3, 3.0), (1.3, 0)], 6, lt, D=5, haut=lt, cle="moyeu_b"); ca = acajou(7093, "t"); cs = acajou(7094)
    def colonne(T): ca(T); d = T.rect(1.1, 1.6, T.w - 1.1, T.h_ - 1.0, 0.1); T.mettre(np.abs(d) - 0.10, "#2a130a", 0.85, haut=-0.15); T.mettre(np.abs(d + 0.35) - 0.07, "#b97a50", 0.4)
    o.boite((4.6, 1.6, 2.6), (11.4, 14.6, 6.0), ca, "gd", D=4, a=(colonne, {"D": 5}), r=(colonne, {"D": 3}), cle="col_b"); o.boite((4.0, 14.6, 2.2), (12.0, 15.6, 6.4), cs, "agdhrb", D=4, cle="chap_b"); o.boite((3.4, 0, 2.0), (12.6, 1.6, 8.6), cs, "agdhr", D=4, cle="socle_b"); o.solide((3.4, 0, 2, 12.6, 15.6, 8.6), (1, 6, 6, 15, 21, 9))


@meuble("transmetteur_ordres", (1, 1, 1), D=6, matiere="metal")
def transmetteur_ordres(o):
    """Transmetteur d'ordres de laiton : cadran des allures en français, aiguille rouge, manette, colonne cannelée."""
    sobre(o, 4, 6, 8, 10); lt, lv = laiton(7101), laiton(7102, "t")
    def cadran_(T):
        lt(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); T.mettre(d - 4.15, "#2a1d0c", 1, haut=-0.1); T.mettre(d - 4.0, "#e9e2cc", 1); L = ("STOP", "LENTE", "DEMI", "TOUTE", "TOUTE", "DEMI", "LENTE")
        for i, n in enumerate(L):
            a = 2 * math.pi * i / 7 - math.pi / 2; e = 2 * math.pi * (i + 0.5) / 7 - math.pi / 2; T.mettre(np.maximum(T.trait(T.w / 2 + 1.5 * math.cos(e), T.h_ / 2 + 1.5 * math.sin(e), T.w / 2 + 4.0 * math.cos(e), T.h_ / 2 + 4.0 * math.sin(e)) - 0.05, d - 4.0), "#5a4a30", 0.9); T.texte(n, T.w / 2 + 2.85 * math.cos(a), T.h_ / 2 + 2.85 * math.sin(a), 0.62, "#b3281c" if i == 0 else "#23211c", force=1)
        T.mettre(T.poly([(T.w / 2 + 0.35, T.h_ / 2 + 0.6), (T.w / 2 - 0.35, T.h_ / 2 + 0.6), (T.w / 2 + 1.2, T.h_ / 2 - 2.2)]), "#b3281c", 1, haut=0.1); T.mettre(d - 0.6, LAITON, 1, haut=0.3, rond=0.3)
    o.cylindre((8, 17.4, 5.0), (0, 0, 1), [(5.0, 5.6), (5.0, 0)], 10, lt, D=4, cle="tambour"); o.cylindre((8, 17.4, 5.0), (0, 0, 1), [(5.0, 5.6), (5.0, 0)], 10, lt, D=10, garder=lambda k: False, haut=retourne(cadran_), bas=retourne(cadran_), cle="cadran_o"); no = nomme("poi_o", avec(bois, "#3a2a20", "#1f1610", 7103, "t", 0, 0.4, 0.4))
    for z in (4.4, 11.2):
        with o.place(8, 17.4, z, rz=-28): o.boite((-0.35, -0.6, -0.25), (0.35, 5.0, 0.25), lt, "agdr", D=5, cle="bielle_o"); o.boite((-0.6, 5.0, -0.55), (0.6, 7.4, 0.55), no, "agdhr", D=5, rond=0.4, cle="manette_o")
    o.cylindre((8, 0, 7.8), (0, 1, 0), [(1.3, 12.6), (1.5, 2.6), (2.4, 1.4)], 8, lv, D=4, cle="fut_o"); o.boite((3.6, 0, 4.0), (12.4, 1.4, 11.8), acajou(7104), "agdhr", D=4, cle="socle_o"); o.solide((3, 0, 4, 13, 1.5, 12), (6, 1, 6, 10, 13, 10), (3, 12, 4, 13, 23, 12))


@meuble("habitacle_compas", (1, 1, 1), D=6, matiere="bois")
def habitacle_compas(o):
    """Habitacle de compas : fût d'acajou, cuvette de laiton, rose des vents, dôme vitré, sphères de compensation peintes."""
    sobre(o, 4, 6, 8, 10); lt = laiton(7111); ca = acajou(7112, "t")
    def rose(T):
        lt(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d, a = np.hypot(x, y), np.arctan2(y, x); T.mettre(d - 3.1, "#1b1711", 1); T.mettre(d - 2.95, "#eee7d2", 1); u = np.abs(((a / (math.pi / 4) + 0.5) % 1) - 0.5) * (math.pi / 4); T.mettre(np.maximum(d * np.sin(u) - 0.42 * (1 - d / 2.4), d - 2.4), "#22303f", 1); T.mettre(np.maximum(np.maximum(np.abs(x) - 0.4 * (1 - d / 2.6), d - 2.6), y), "#b3281c", 1); [T.texte(n, T.w / 2 + 2.62 * p, T.h_ / 2 + 2.62 * q, 0.55, "#23211c", force=1) for n, p, q in (("N", 0, -1), ("E", 1, 0), ("S", 0, 1), ("O", -1, 0))]
    o.cylindre((8, 0, 7.4), (0, 1, 0), [(3.1, 13.0), (2.9, 12.0), (2.7, 2.4), (3.2, 1.6)], 8, ca, D=4, cle="fut_h"); o.cylindre((8, 13.0, 7.4), (0, 1, 0), [(3.7, 3.0), (3.9, 2.0), (3.1, 0)], 10, lt, D=5, haut=rose, cle="cuv_h"); o.boite((3.4, 0, 2.8), (12.6, 1.6, 12.0), acajou(7113), "agdhr", D=4, cle="socle_h")
    def dome(T): lt(T); d = T.rect(0.5, 0.6, T.w - 0.5, T.h_ - 0.4, 0.4); T.mettre(np.abs(d) - 0.12, "#3a2a12", 0.9); T.mettre(d, "#5f7a7c", 1, haut=-0.1); q = T.s * 0.8 + T.t; T.c = np.where(((d < -0.1) & ((np.abs(q - 2.2) < 0.30) | (np.abs(q - 3.0) < 0.10)))[..., None], hexa("#d9e4e2"), T.c)
    o.cylindre((8, 16.0, 5.0), (0, 1, 0), [(1.0, 5.4), (2.2, 4.4), (2.5, 0)], 6, dome, D=5, haut=lt, cle="dome_h"); o.cylindre((8, 21.4, 5.0), (0, 1, 0), [(0.2, 1.1), (0.55, 0.5), (0.4, 0)], 5, lt, D=5, cle="bouton_h")
    for x, c, g in ((1.9, "#a8321f", 7114), (14.1, "#2f6f4a", 7115)): e = 8 + math.copysign(3.4, x - 8); o.cylindre((x, 12.4, 7.4), (0, 1, 0), [(0.9, 3.9), (1.85, 2.9), (1.85, 1.1), (0.9, 0.1)], 6, laque(c, g, 0.3), D=5, haut=laque(c, g, 0.3), bas=laque(c, g, 0.3), cle=("sph", g)); o.boite((min(x, e), 13.9, 6.9), (max(x, e), 14.7, 7.9), lt, "ahrb", D=4, cle="bras_h")
    o.solide((3, 0, 3, 13, 2, 12), (4, 2, 4, 12, 22, 11))


@meuble("table_cartes_marines", (1, 1, 1), D=5, matiere="bois")
def table_cartes(o):
    """Table à cartes : carte marine cornée, règle graduée, rouleaux sur la tablette, tiroir plat."""
    cs, ct = acajou(7121), acajou(7122, "t")
    def dessus(T):
        cs(T); d = T.rect(0.9, 0.8, 14.1, 11.6, 0.1); T.c *= (1 - 0.35 * lisse(0.5, 0.0, d) * (d > 0))[..., None]; q = bruit3(P3(T.s, T.t, np.full_like(T.s, 7.0)), 0.22, 7123, 4); c = mel(hexa("#dfe3d6"), hexa("#bfd2d2"), lisse(0.42, 0.50, q)); c = mel(c, hexa("#e2cf9c"), lisse(0.56, 0.57, q)); T.c = np.where((d < 0)[..., None], c, T.c); T.h = np.where(d < 0, 0.05, T.h); T.b = np.where(d < 0, 0, T.b)
        for n in (0.46, 0.50, 0.56): T.mettre(np.maximum(np.abs(q - n) * 9 - 0.05, d), "#6a6a58", 0.8)
        T.mettre(np.maximum(np.minimum(np.abs(T.s % 2.6 - 1.3), np.abs(T.t % 2.6 - 1.3)) - 0.035, d), "#8a8f86", 0.5); T.mettre(np.abs(d + 0.35) - 0.06, "#4a463a", 0.8); x, y = 11.2, 3.4; T.mettre(np.abs(T.disque(x, y, 1.5)) - 0.05, "#8c3a2a", 0.9); [T.mettre(np.maximum(T.trait(x - 1.7 * math.cos(a), y - 1.7 * math.sin(a), x + 1.7 * math.cos(a), y + 1.7 * math.sin(a)) - 0.035, d), "#8c3a2a", 0.8) for a in np.arange(4) * math.pi / 4]
        T.mettre(T.trait(2.0, 9.6, 6.2, 6.4) - 0.07, "#b3281c", 0.95); T.mettre(T.trait(6.2, 6.4, 10.0, 7.6) - 0.07, "#b3281c", 0.95); [T.mettre(T.disque(a, b, 0.22), "#b3281c", 1) for a, b in ((2.0, 9.6), (6.2, 6.4), (10.0, 7.6))]; T.c = mel(T.c, hexa("#8a6a3c"), 0.30 * lisse(0.12, 0.02, np.abs(T.disque(4.4, 3.6, 1.0))) * (d < 0)); T.c = mel(T.c, hexa("#b79a62"), 0.35 * lisse(-1.6, 0.0, d) * (d < 0))
    o.boite((0.5, 12.2, 1.5), (15.5, 13.2, 14.5), cs, "agdr", D=4, h=(dessus, {"D": 8}), cle="plat_t")
    for x in (1.2, 13.2):
        for z in (2.2, 12.2): o.boite((x, 0, z), (x + 1.6, 12.2, z + 1.6), ct, "agdr", D=4, cle="pied_t")
    def tiroir(T): cs(T); T.mettre(np.abs(T.rect(0.5, 0.35, T.w - 0.5, T.h_ - 0.35, 0.1)) - 0.08, "#2a130a", 0.85); [T.mettre(T.rect(x - 0.7, 0.9, x + 0.7, 1.4, 0.2), LAITON, 1, haut=0.2, rond=0.15) for x in (T.w * 0.27, T.w * 0.73)]
    o.boite((2.8, 10.0, 3.0), (13.2, 12.2, 13.3), cs, "gdr", D=3, a=(tiroir, {"D": 5}), cle="tir_t"); o.boite((1.8, 3.0, 2.8), (14.2, 3.7, 13.2), cs, "agdrh", D=3, cle="tab_t"); ro = nomme("rouleau_t", lambda T: (papier(T, "#d8cfb4", 7124, 0.3), T.mettre(np.abs(T.s - T.w / 2) - 0.35, "#8c3a2a", 1)))
    for i, (x0, z, l) in enumerate(((3.0, 6.2, 9.8), (3.6, 8.6, 8.6))): o.cylindre((x0, 4.4, z), (1, 0, 0.08), [(0.8, l), (0.8, 0)], 5, ro, D=4, haut=nomme("bout_t", lambda T: (T.fond("#c9bf9f"), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.35)) - 0.1, "#5a503a", 0.9))), cle=("roul", i))
    with o.place(9.4, 13.2, 11.0, ry=24): o.boite((-3.6, 0, -0.55), (3.6, 0.35, 0.55), nomme("regle_t", lambda T: (T.fond("#c9b98a"), T.mettre(np.where(((T.s * 2.2) % 1) < 0.3, T.t - 0.35, 9), "#3a3222", 0.9), T.b.__iadd__(0.2))), "agh", D=6, cle="regle_t")
    o.solide((0.5, 12, 1.5, 15.5, 13.2, 14.5), (1, 0, 2, 15, 12, 14))


@meuble("coffre_capitaine", (1, 1, 1), D=6, matiere="bois")
def coffre_capitaine(o):
    """Coffre de marine : planches sombres, couvercle bombé, ferrures de laiton rivées, serrure, poignées de corde."""
    ca = nomme("coffre_c", avec(bois, "#7d4a2b", "#472616", 7131, "s", 2.4, 0.7, 0.5)); lt = laiton(7132)
    def ferrures(T, xs):
        c, h = T.c.copy(), T.h.copy(); lt(T); m = np.zeros(T.s.shape, bool)
        for x in xs: m |= np.abs(T.s - x) < 0.62
        T.c = np.where(m[..., None], T.c, c); T.h = np.where(m, h + 0.25, h); [T.mettre(np.abs(np.abs(T.s - x) - 0.62) - 0.06, "#1f120a", 0.7) for x in xs]; [T.mettre(T.disque(x, y, 0.17), "#e2c98a", 1, haut=0.2, rond=0.12) for x in xs for y in np.arange(0.7, T.h_, 1.5)]
    def face(T): ca(T); ferrures(T, (0.62, 3.6, T.w - 3.6, T.w - 0.62)); T.mettre(T.rect(T.w / 2 - 1.1, -0.2, T.w / 2 + 1.1, 2.4, 0.3), LAITON, 1, haut=0.35, rond=0.15); T.mettre(T.disque(T.w / 2, 1.0, 0.30), "#17110a", 1, haut=-0.3); T.mettre(T.rect(T.w / 2 - 0.13, 1.0, T.w / 2 + 0.13, 1.8), "#17110a", 1); T.c *= (1 - 0.30 * np.exp(-(T.h_ - T.t) / 0.9))[..., None]
    def flanc(T): ca(T); ferrures(T, (0.62, T.w - 0.62)); d = np.abs(np.hypot(T.s - T.w / 2, (T.t - 2.6) * 1.3) - 1.7) - 0.32; T.mettre(np.maximum(d, 2.4 - T.t), "#a88f62", 1, haut=0.35, rond=0.3)
    def bombe(T): ca(T); ferrures(T, (0.82, 3.8, T.w - 3.8, T.w - 0.82))
    o.boite((1.0, 0, 3.5), (15.0, 6.6, 12.7), ca, "", g=(flanc, {"D": 5}), d=(flanc, {"D": 5}), a=(face, {"D": 7}), r=(face, {"D": 3})); P = [(12.9, 6.6), (12.4, 8.6), (10.2, 10.0), (6.0, 10.0), (3.8, 8.6), (3.3, 6.6)]
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])): dehors(o, [(0.8, b[1], b[0]), (15.2, b[1], b[0]), (15.2, a[1], a[0]), (0.8, a[1], a[0])], (8, 7, 8.1), bombe, ("couv", i), 5)
    for x, s in ((0.8, 1), (15.2, -1)):
        for k in ((0, 1, 4, 5), (1, 2, 3, 4)): dehors(o, [(x, P[j][1], P[j][0]) for j in k], (8, 8, 8.1), ca, ("bout", s, k), 4)
    o.solide((0.8, 0, 3.3, 15.2, 10, 12.9))


# ------------------------------------------------------------------------------------------------ phare, plongée
@meuble("feu_phare", (1, 1, 1), D=5, matiere="metal", lumiere=15)
def feu_phare(o):
    """Optique de phare : lentille à échelons, montants de laiton, socle de fonte, chapeau ventilé."""
    lt = laiton(7141); fo = nomme("fonte_ph", avec(fonte, "#34403c", 7142, 0.1)); N = 8
    def lentille(T):
        y = np.abs(T.P[..., 1] - 8.4); r = (y / 0.72) % 1; T.c = mel(hexa("#fff7dc"), hexa("#7fb7ab"), np.clip(y / 5.4, 0, 1)); T.c *= (0.72 + 0.42 * r)[..., None]; T.mettre(np.where(y > 1.2, (0.5 - np.abs(r - 0.5)) * 0.72 - 0.05, 9), "#3f6f68", 0.55); T.c = mel(T.c, hexa("#fffbea"), 0.85 * lisse(1.5, 0.2, np.hypot(y, (T.s - T.w / 2) * 0.8))); T.g[:] = 0.9; e = np.minimum(T.s, T.w - T.s); T.mettre(e - 0.22, LAITON, 1, haut=0.2); T.g = np.where(e < 0.22, 0, T.g)
    o.boite((2.0, 0, 2.0), (14.0, 1.2, 14.0), fo, "agdhr", D=4, cle="socle_ph"); C = (8, 0, 8); o.cylindre(C, (0, 1, 0), [(4.4, 3.0), (4.8, 2.4), (4.0, 1.2)], N, lt, D=4, cle="bague_ph"); o.cylindre(C, (0, 1, 0), [(3.7, 13.4), (4.7, 10.6), (4.7, 6.0), (4.2, 3.0)], N, lentille, D=6, lum=True, cle="lentille_ph"); o.cylindre(C, (0, 1, 0), [(0.7, 16.0), (0.9, 15.0), (3.2, 14.4), (4.2, 13.4)], N, lt, D=4, haut=lt, cle="chapeau_ph"); o.solide((2, 0, 2, 14, 2, 14), (3, 2, 3, 13, 16, 13))


@meuble("bouee_sauvetage", (1, 1, 1), D=6, matiere="tissu", sol=False)
def bouee_sauvetage(o):
    """Bouée couronne : quartiers rouge brique et blancs, ruban réfléchissant, filin tenu par quatre sangles, crochet au mur."""
    C = np.array([8.0, 8.3]); N = 8; A_ = lambda r, z: [(C[0] + r * math.cos(math.pi / 2 - 2 * math.pi * (k + 0.5) / N) / math.cos(math.pi / N), C[1] + r * math.sin(math.pi / 2 - 2 * math.pi * (k + 0.5) / N) / math.cos(math.pi / N), z) for k in range(N)]
    def peau_(T):
        x, y = T.P[..., 0] - C[0], T.P[..., 1] - C[1]; a = np.arctan2(y, x); d = np.hypot(x, y); u = (a + math.pi / 4) / (math.pi / 2) % 1; bl = np.abs(u - 0.5) < 0.24; T.c = np.where(bl[..., None], hexa("#ddd8c8"), hexa("#b8432a")) * np.ones(T.c.shape); q = bruit3(T.P, 0.8, 7151, 3); T.c *= (0.84 + 0.28 * q)[..., None]; T.trame(0.03); T.c *= (1 - 0.18 * lisse(4.6, 3.4, d))[..., None]
        for k in (-1, 1): m = np.abs((u - 0.5 - k * 0.24) * (math.pi / 2) * d) - 0.42; T.mettre(m, "#aeb4b6", 1, haut=0.12, brillant=0.3); T.mettre(np.abs(m) - 0.05, "#5d6265", 0.7)
        T.c = mel(T.c, hexa("#6a5a40"), 0.35 * lisse(0.60, 0.80, bruit3(T.P, 0.5, 7152, 3))); f = np.abs(d - (5.45 - 0.7 * np.abs(np.sin(a * 2)))) - 0.17; T.mettre(np.where(T.P[..., 2] > 2.2, f, 9), "#c2ab78", 1, haut=0.3, rond=0.2)
    R_ = [A_(5.5, 0.1), A_(5.65, 1.8), A_(4.5, 3.0), A_(3.2, 1.8), A_(3.4, 0.1)]                       # le boudin : chaque face tournée vers le dehors du boudin, pas de la couronne
    for i in range(4):
        for k in range(N): j = (k + 1) % N; m = (np.array(R_[2][k]) + R_[2][j]) / 2; dehors(o, [R_[i][k], R_[i][j], R_[i + 1][j], R_[i + 1][k]], (m[0], m[1], 1.2), peau_, ("bouee", i, k), 6, 0.7)
    o.boite((7.0, 13.6, 0.0), (9.0, 14.5, 2.4), laque("#4a5055", 7153), "agdhb", D=4, cle="croc_b"); o.solide((2, 2.3, 0, 14, 14.5, 3))


@meuble("rack_bouteilles_plongee", (1, 1, 1), D=5, matiere="metal")
def rack_bouteilles(o):
    """Râtelier de plongée : quatre blocs jaunes à calotte sombre, robinets chromés, sangle à boucle, rack galvanisé."""
    sobre(o, 4, 6, 8, 10); ga = nomme("galva_b", avec(tole, "#7d868a", 7161, 0.4)); al = alu("#b9bdbf", 7162)
    def bloc(T):
        if T.h_ < 2.2: laque_photo(T, "#2b3034", 7164, 0.4, sauf="gd"); return
        laque_photo(T, "#c9981d", 7163, 0.45, large=0.3, sauf="gd"); T.mettre(np.abs(T.t - 2.2) - 0.55, "#dcd6c4", 1); T.mettre(np.abs(np.abs(T.t - 2.2) - 0.62) - 0.09, "#23262a", 1); T.mettre(T.h_ - T.t - 1.4, "#1f2123", 1, haut=0.15)
    for i in range(4):
        x = 2.75 + 3.5 * i; o.cylindre((x, 1.0, 4.4), (0, 1, 0), [(0.7, 12.0), (1.62, 10.8), (1.62, 0)], 8, nomme("bloc_b", bloc), D=5, cle="bloc_b"); o.boite((x - 0.55, 12.9, 3.85), (x + 0.55, 14.6, 4.95), al, "agdhr", D=5, rond=0.2, cle="rob_b"); o.boite((x + 0.55, 13.5, 4.1), (x + 1.35, 14.2, 4.7), nomme("mol_b", avec(plastique, "#1f2123", 7165)), "agdh", D=5, rond=0.2, cle="mol_b")
    o.boite((1.0, 0, 2.2), (15.0, 1.0, 6.8), ga, "agdhr", D=4, cle="socle_rb"); [o.boite((x, 1.0, 1.2), (x + 0.8, 15.0, 2.2), ga, "agdhr", D=4, cle="mont_rb") for x in (1.0, 14.2)]; o.boite((1.8, 8.4, 1.4), (14.2, 9.4, 2.0), ga, "arhb", D=4, cle="lisse_rb")
    def sangle(T): T.fond("#23262a"); T.trame(0.06); T.mettre(np.abs(np.abs(T.t - T.h_ / 2) - 0.28) - 0.05, "#8c8f90", 0.6); T.mettre(T.rect(T.w * 0.62, 0.05, T.w * 0.62 + 1.4, T.h_ - 0.05, 0.1), "#a9aeb1", 1, haut=0.2, brillant=0.3)
    o.boite((1.0, 6.0, 1.6), (15.0, 7.0, 6.15), sangle, "agd", D=5, cle="sangle_rb"); o.solide((1, 0, 1, 15, 15, 7))


@meuble("scaphandre", (1, 2, 1), D=5, matiere="tissu")
def scaphandre(o):
    """Scaphandre lourd sur son support : casque de cuivre à hublots grillagés, pèlerine boulonnée, toile tannée, plombs, semelles."""
    cu = nomme("cuivre_s", lambda T: (acier(T, "#a5673d", 7171, "s", 0.5), T.usure("#dca071", 0.5, 0.25, 7172, 1.4), setattr(T, "c", mel(T.c, hexa("#5f8a74"), 0.45 * lisse(0.60, 0.78, bruit3(T.P, 0.7, 7173, 4))))))
    def toile_(T): T.fond("#8d7a53"); q = bruit3(P3(T.P[..., 0], T.P[..., 1] * 1.8, T.P[..., 2]), 0.42, 7174, 4); T.h += 0.8 * q; T.c *= (0.66 + 0.62 * q)[..., None]; T.trame(0.03); T.grain(0.06, 5, 7175, 2)
    no = caout("#2a2723", 7176); O = lambda y, a, b, z=7.6: ovale(8, y, z, a, b, 8, carre=0.3); fuseau(o, [O(22.4, 3.0, 2.2), O(17.2, 3.4, 2.5), O(12.4, 3.0, 2.3)], toile_, "torse_s", 4)
    def botte(T): gomme(T, "#3a2f26", 7178, 0.3); T.mettre(T.h_ - 0.85 - T.t, "#7c8184", 1, haut=0.15) if T.h_ < 3 else None
    for s in (-1, 1):
        L = lambda y, a, b, x, z=7.6: ovale(8 + s * x, y, z, a, b, 6, carre=0.3); fuseau(o, [L(12.8, 1.5, 1.9, 1.5), L(6.0, 1.45, 1.7, 1.7), L(2.4, 1.5, 1.7, 1.8)], toile_, ("jambe_s", s), 4); o.boite((8 + s * 1.9 - 1.6, 0, 4.6), (8 + s * 1.9 + 1.6, 2.6, 11.4), botte, "agdhr", D=4, rond=0.3, cle="botte_s")
        fuseau(o, [L(21.6, 1.2, 1.5, 3.6), L(17.0, 1.3, 1.5, 4.5), L(13.2, 1.2, 1.4, 4.7, 8.6)], toile_, ("bras_s", s), 4); o.boite((8 + s * 4.7 - 1.2, 10.8, 7.4), (8 + s * 4.7 + 1.2, 13.4, 9.8), no, "agdrb", D=4, rond=0.5, cle="gant_s")
    def ceinture(T): gomme(T, "#33271d", 7179, 0.2); [T.mettre(T.rect(x, 0.15, x + 1.5, T.h_ - 0.15, 0.1), "#6b7073", 1, haut=0.3, rond=0.15) for x in np.arange(0.4, T.w - 1.2, 2.1)]
    o.boite((4.7, 12.0, 4.9), (11.3, 13.4, 10.3), ceinture, "agdr", D=5, cle="ceint_s"); fuseau(o, [O(24.6, 2.6, 2.6), O(23.0, 3.6, 3.0), O(21.4, 3.9, 3.2)], nomme("pele_s", lambda T: (cu(T), [boulon(T, x, T.h_ - 0.45, 0.24, "#d0b070") for x in np.arange(0.6, T.w, 1.5)])), "pele_s", 5)
    fuseau(o, [O(30.6, 1.4, 1.4), O(29.6, 2.7, 2.7), O(26.6, 3.1, 3.1), O(24.6, 2.6, 2.6)], cu, "casque_s", 5, bouts=(cu, None))
    def hub(T): cu(T); d = T.disque(T.w / 2, T.h_ / 2, T.w / 2 - 0.65); T.mettre(np.abs(d) - 0.12, "#2a170c", 0.9); T.mettre(d, "#2c3f42", 1, haut=-0.2); q = T.s + T.t; T.c = np.where(((d < -0.1) & (np.abs(q - T.w * 0.75) < 0.28))[..., None], hexa("#a9c4c4"), T.c); [T.mettre(np.maximum(np.minimum(np.abs(T.s - T.w * k), np.abs(T.t - T.h_ * k)) - 0.09, d), "#c58a5a", 1, haut=0.3) for k in (0.36, 0.64)]; [boulon(T, x, y, 0.2, "#d0b070") for x in (0.45, T.w - 0.45) for y in (0.45, T.h_ - 0.45)]
    o.boite((6.3, 25.4, 10.2), (9.7, 28.8, 11.3), cu, "gdhb", D=5, a=(hub, {"D": 8}), cle="hub_s"); [o.boite((min(8 + s * 2.6, 8 + s * 3.5), 26.2, 6.3), (max(8 + s * 2.6, 8 + s * 3.5), 28.6, 8.9), cu, "arhb", D=5, **{("d" if s > 0 else "g"): (hub, {"D": 7})}, cle=("hubl_s", s)) for s in (-1, 1)]; o.solide((3, 0, 4, 13, 31, 12))


# ------------------------------------------------------------------------------------------------ prison, désert, glace, grotte
def lit_prison(o, droite):
    """Couchette de cellule rabattue au mur : tôle à rebord, mince matelas rayé, couverture pliée, chaînes et platines."""
    x0, x1 = 0.0, 16.0; tp = nomme("tole_lp", lambda T: laque_photo(T, "#66706d", 7181, 0.55, large=0.4)); bout = "g" if droite else "d"; xc = 13.5 if droite else 2.5; o.boite((x0, 9.0, 0.3), (x1, 10.5, 12.4), tp, "abh" + bout, D=4, cle="plaque_lp")
    def matelas(T): T.fond("#b9b3a0"); k = np.abs((T.P[..., 2] / 2.2) % 1 - 0.5) < 0.13; T.c = np.where(k[..., None], hexa("#5f7188"), T.c); q = bruit3(T.P, 0.35, 7182, 4); T.c *= (0.80 + 0.34 * q)[..., None]; T.h += 0.35 * q; T.c = mel(T.c, hexa("#7a6242"), 0.45 * lisse(0.58, 0.76, bruit3(T.P, 0.22, 7183, 3))); T.trame(0.03)
    m0, m1 = (0.8, 16.0) if droite else (0.0, 15.2); o.boite((m0, 10.5, 1.2), (m1, 11.5, 11.4), matelas, "ah" + bout, D=4, cle="mat_lp")
    if droite: o.coussin((1.4, 11.5, 2.4), (6.0, 12.6, 10.0), nomme("oreil_lp", avec(tissu, "#b3ad9c", 7184, 0.04, 0.3, 0.2)), 0.7, "agd", D=4, cle="oreil_lp")
    else: o.boite((9.2, 11.5, 1.8), (14.6, 12.7, 10.8), nomme("couv_lp", lambda T: (tissu(T, "#5b5f56", 7185, 0.06, 0.25, 0.2), [T.mettre(np.abs(T.t - y) - 0.06, "#2a2c28", 0.7) for y in (0.4, 0.8)] if T.h_ < 2 else T.mettre(np.abs(T.s - 0.9) - 0.25, "#a43a2c", 0.9))), "agdh", D=4, cle="couv_lp")
    def chaine(T): vide(T); y = T.t / 1.25; i = np.floor(y).astype(int); u = (y % 1 - 0.5) * 1.25; k = np.abs(np.hypot(np.abs(T.s - T.w / 2) * 1.6, np.maximum(np.abs(u) - 0.30, 0)) - 0.33) - 0.13; e = np.maximum(np.abs(T.s - T.w / 2) - 0.13, np.abs(u) - 0.55); d = np.where(i % 2 == 0, k, e); T.mettre(d, "#5a6063", 1, haut=0.2, rond=0.12); T.c = mel(T.c, hexa("#6e4526"), 0.4 * lisse(0.5, 0.8, bruit3(T.P, 1.5, 7186, 3))); T.a = np.where(d < 0, 1.0, 0.0)
    a, b = np.array([xc, 23.0, 1.0]), np.array([xc, 11.2, 11.4]); u = (b - a) / np.linalg.norm(b - a); v = np.cross(u, [1.0, 0, 0])
    for w in (np.array([1.0, 0, 0]), v): ajouree(o.plan([a - w * 0.75, a + w * 0.75, b + w * 0.75, b - w * 0.75], chaine, "chaine_lp", 8, double=True, ao=0.0))
    o.boite((xc - 1.5, 21.0, 0.0), (xc + 1.5, 24.0, 0.8), nomme("plat_lp", lambda T: (tp(T), [boulon(T, x, y, 0.3) for x in (0.6, T.w - 0.6) for y in (0.6, T.h_ - 0.6)] if T.w > 2 and T.h_ > 2 else None)), "agdhb", D=5, cle="plat_lp"); o.boite((xc - 0.9, 10.5, 10.6), (xc + 0.9, 11.9, 12.2), tp, "agdh", D=4, cle="patte_lp"); o.solide((0, 8, 0, 16, 11.5, 12))


@meuble("lit_prison_gauche", (1, 1, 1), D=4, matiere="metal", sol=False)
def lit_prison_gauche(o): lit_prison(o, False)


@meuble("lit_prison_droite", (1, 1, 1), D=4, matiere="metal", sol=False)
def lit_prison_droite(o): lit_prison(o, True)


@meuble("echelle_corde_desert", (1, 1, 1), D=6, matiere="bois", sol=False)
def echelle_corde(o):
    """Échelle de corde : barreaux de bois flotté, chanvre tressé, ligatures (se suit d'un bloc à l'autre)."""
    ch = nomme("chanvre", avec(corde_tex, "#a98d5c", 7191, 0.9)); b = nomme("flotte", avec(bois, "#b09a75", "#7d6848", 7192, "s", 0, 0.8, 0.5))
    for x in (2.6, 13.4): o.barre((x, 16.0, 0.9), (x, 0.0, 0.9), 0.75, 0.75, ch, "ahrb", haut=(0, 0, 1), D=6, cle="corde_ec")
    for i, y in enumerate((2.0, 6.0, 10.0, 14.0)):
        with o.place(8, y, 0.95, rz=(1.2, -0.8, 0.6, -1.4)[i]): o.boite((-6.5, -0.5, -0.5), (6.5, 0.5, 0.6), b, "agdhb", D=4, rond=0.25, cle=("barreau", i % 2)); [o.boite((s * 5.4 - 0.65, -0.95, -0.7), (s * 5.4 + 0.65, 0.95, 0.75), ch, "agdhb", D=5, rond=0.3, cle="ligature") for s in (-1, 1)]
    o.solide((1.4, 0, 0, 14.6, 16, 1.7))


@meuble("carottier_glace", (1, 2, 1), D=5, matiere="metal")
def carottier_glace(o):
    """Carottier à glace : trépied d'aluminium, moteur jaune, tarière hélicoïdale, poignées, bac à carottes gradué."""
    sobre(o, 4, 6, 8, 8); al, j = alu("#a9aeb1", 7201), laque("#c9981d", 7202, 0.45); top = np.array([8.0, 26.0, 7.0])
    for p in ((2.2, 0, 13.6), (13.8, 0, 13.6), (8.0, 0, 1.4)): o.barre(top + (np.array(p) - top) * 0.02, p, 0.9, 0.9, al, "ahrb", haut=(0, 0, 1), D=4, cle="pied_ca")
    def moteur(T): j(T); (persiennes(T, 0.6, 0.7, T.w - 0.6, 2.4, 0.5), T.mettre(T.rect(0.5, 3.0, T.w - 0.5, 4.2, 0.1), "#23262a", 1), T.texte("40", T.w / 2, 3.6, 0.8, "#e8e2d0", force=1)) if T.h_ > 4 else None
    o.boite((6.4, 20.6, 5.4), (9.6, 25.4, 8.6), moteur, "agdhrb", D=6, rond=0.25, cle="mot_ca"); o.boite((4.6, 28.2, 6.6), (11.4, 29.0, 7.4), caout("#1f2123", 7203), "agdhrb", D=4, cle="poig_ca"); o.barre((8, 29.0, 7), (8, 25.4, 7), 0.8, 0.8, al, "ahrb", haut=(0, 0, 1), D=4)
    def vrille(T): inox_photo(T, "#b4b9bb", 7204); a = np.arctan2(T.P[..., 2] - 7.0, T.P[..., 0] - 8.0) / (2 * math.pi); k = np.abs(((T.P[..., 1] / 2.6 + a) % 1) - 0.5); T.h += 0.9 * lisse(0.20, 0.10, k); T.c *= (0.50 + 0.62 * lisse(0.30, 0.12, k))[..., None]; T.c = mel(T.c, hexa("#c9e2e6"), 0.45 * lisse(7.0, 0.0, T.P[..., 1]))
    fuseau(o, [[(8 + 1.05 * math.cos(2 * math.pi * k / 6), y, 7 + 1.05 * math.sin(2 * math.pi * k / 6)) for k in range(6)] for y in (20.6, -0.3)], vrille, "vrille", 5)
    def carotte(T): q = bruit3(T.P, (0.5, 1.6, 0.5), 7205, 4); T.c = mel(hexa("#dcebec"), hexa("#8fbcc8"), q); T.mettre(np.abs((T.s % 1.7) - 0.85) - 0.05, "#5f8b98", 0.5); T.b += 0.4
    o.boite((3.4, 0, 9.4), (12.6, 1.2, 12.0), nomme("bac_ca", lambda T: (tole(T, "#5d676c", 7206, 0.3), T.mettre(np.where((T.s % 1.0) < 0.12, T.t - 0.5, 9), "#e8e2d0", 0.9) if T.h_ < 2 and T.w > 4 else None)), "agdrh", D=5, cle="bac_ca"); o.cylindre((3.8, 1.4, 10.7), (1, 0, 0), [(0.85, 8.4), (0.85, 0)], 6, carotte, D=5, haut=carotte, bas=carotte, cle="carotte"); o.solide((2, 0, 1, 14, 2, 14), (6, 0, 5, 10, 24, 9))


def concretion(o, anneaux, sens, g):
    """Stalactite ou stalagmite : calcaire en coulées, cannelures, bout humide. anneaux : (hauteur depuis la roche, rayon)."""
    def calc(T):
        y = T.P[..., 1]; q = bruit3(P3(T.P[..., 0] * 1.4, y * 0.22, T.P[..., 2] * 1.4), 0.9, g, 4); r = bruit3(T.P, 0.35, g + 1, 3); T.fond("#a99e8b"); T.c = mel(T.c, hexa("#7d705c"), lisse(0.35, 0.75, q)); T.c = mel(T.c, hexa("#cfc6b2"), 0.7 * lisse(0.60, 0.40, q) * lisse(0.35, 0.6, r)); T.h += 1.1 * q + 0.5 * r; T.c = mel(T.c, hexa("#94663c"), 0.30 * lisse(0.62, 0.78, r)); T.grain(0.06, 4, g + 2, 2); T.b += 0.22
    N = 6; J = np.random.default_rng(g).uniform(-0.12, 0.12, (len(anneaux), N)); y0 = 16.0 if sens < 0 else 0.0; A_ = [[(8 + r * (1 + J[i, k]) * math.cos(2 * math.pi * k / N) + 0.10 * r * math.sin(i * 1.7), y0 + sens * h, 8 + r * (1 + J[i, k]) * math.sin(2 * math.pi * k / N) + 0.10 * r * math.cos(i * 2.3)) for k in range(N)] for i, (h, r) in enumerate(anneaux)]
    fuseau(o, A_, calc, "calc", 3, ao=0.6)


TAILLES = {"petit": ([(0, 2.4), (3.0, 1.6), (6.2, 0.85), (8.3, 0.25)], 7211), "moyen": ([(0, 3.5), (3.2, 2.7), (7.4, 1.8), (12.6, 1.0), (16.2, 0.25)], 7221), "grand": ([(0, 4.9), (4.4, 3.7), (10.0, 2.7), (17.5, 1.8), (25.0, 1.0), (30.2, 0.25)], 7231)}
CRISTAUX = {"petit": [((8.0, 8.0), 1.5, 9.6, 0, 0), ((5.2, 8.6), 1.1, 6.2, 24, 200), ((10.8, 7.6), 1.1, 6.8, 26, 10)], "moyen": [((8.0, 8.0), 1.9, 14.4, 0, 0), ((5.0, 8.8), 1.4, 9.6, 22, 195), ((10.8, 8.4), 1.4, 10.4, 20, -10), ((8.6, 11.2), 1.2, 7.6, 24, 85), ((7.6, 4.8), 1.2, 7.4, 22, 265)], "grand": [((8.0, 8.0), 2.4, 18.4, 0, 0), ((4.6, 9.0), 1.7, 12.6, 20, 195), ((11.4, 8.2), 1.7, 13.4, 18, -10), ((8.8, 11.6), 1.5, 10.0, 24, 85), ((7.2, 4.4), 1.5, 9.4, 22, 265)]}


def grappe(o, L, sens, teintes, g):
    """Cristaux à cinq pans et pointe taillée : cœur profond, arêtes claires, fractures internes, pied dans la roche."""
    f0, f1, f2 = (hexa(c) for c in teintes); N = 5
    def pan(T):
        h = T.t / T.h_; q = bruit3(P3(T.s * 0.7, T.t * 0.35, np.full_like(T.s, g)), 0.8, g, 4); T.c = mel(f1, f0, lisse(0.10, 0.95, h)); T.c = mel(T.c, f2, 0.55 * lisse(0.55, 0.70, q) * (1 - 0.6 * h)); e = np.minimum(T.s, T.w - T.s); T.c = mel(T.c, f2, 0.75 * lisse(0.24, 0.06, e)); z = np.abs(((T.t + 0.9 * T.s) / 3.1 + q) % 1 - 0.5); T.c = mel(T.c, f2, 0.45 * lisse(0.035, 0.0, z)); T.c = mel(T.c, hexa("#4d463c"), 0.75 * lisse(0.90, 1.0, h + 0.12 * q)); T.b += 0.45; T.g[:] = 0.35 * (1 - h)
    def pointe(T): q = bruit3(T.P, 0.8, g + 3, 3); T.c = mel(f1, f2, np.clip(0.25 + 0.6 * q, 0, 1)); T.mettre(np.minimum(T.s, T.w - T.s) - 0.05, np.clip(f2 * 1.1, 0, 1), 0.5); T.b += 0.5; T.g[:] = 0.4
    for i, ((x, z), r, h, a, d) in enumerate(L):
        A_ = lambda y, k, dx=0.0: [(dx + k * r * math.cos(2 * math.pi * j / N + i), y, k * r * math.sin(2 * math.pi * j / N + i)) for j in range(N)]
        with o.place(x, -0.6, z, ry=-d):
            with o.place(0, 0, 0, rz=-a): fuseau(o, [A_(h - r * 1.7, 1.0), A_(0, 0.86)], pan, ("pan", i), 4, ao=0.5); fuseau(o, [A_(h, 0.03, 0.25 * r), A_(h - r * 1.7, 1.0)], pointe, ("pointe", i), 4, ao=0.3)
    if sens < 0:                                                                  # pendu au plafond : même grappe, tournée tête en bas
        R, c = rot(180, 0, 0), np.array([8.0, 8.0, 8.0])
        for f in o.faces: f.tl = R @ (f.tl - c) + c; f.eu, f.ev, f.n = R @ f.eu, R @ f.ev, R @ f.n; f.exact = None if f.exact is None else (f.exact - c) @ R.T + c


def _poses():
    for t, (A, g) in TAILLES.items():
        for q, s in (("sol", 1), ("plafond", -1)): meuble(f"stalactite_{t}_{q}", (1, 1, 1), D=3, matiere="pierre", sol=False)(lambda o, A=A, g=g, s=s: concretion(o, A, s, g))
    for t, L in CRISTAUX.items():
        for q, s in (("sol", 1), ("plafond", -1)): meuble(f"cristal_bleu_{t}_{q}", (1, 1, 1), D=4, matiere="verre", sol=False, lumiere=7)(lambda o, L=L, s=s: grappe(o, L, s, ("#24506e", "#4d8fae", "#c4e4ea"), 7241))


_poses()


@meuble("cristaux_mine", (1, 1, 1), D=4, matiere="verre", sol=False, lumiere=10)
def cristaux_mine(o): grappe(o, [((8.0, 8.0), 1.9, 14.0, 0, 0), ((4.6, 9.0), 1.4, 9.6, 26, 195), ((11.2, 8.4), 1.5, 10.8, 22, -10), ((8.8, 11.4), 1.2, 7.4, 26, 85), ((7.4, 4.8), 1.2, 7.0, 24, 265), ((11.0, 11.4), 0.9, 4.8, 34, 40)], 1, ("#7a4a1c", "#c58a35", "#f4dca0"), 7251)
