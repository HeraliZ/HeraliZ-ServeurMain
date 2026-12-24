"""Aérodrome : piste de 520 blocs est-ouest au bord de la mer, voie de circulation, aire de stationnement, bâtiments au sud, route publique qui longe le tout.
  python villes/aerodrome.py       dessine le plan : planches/militaire/plan_aerodrome.jpg"""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "villes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

Y = 75                                                               # dernier bloc plein du plat
XA, XB, ZC, LARGE = -205, 315, -1012, 30                             # piste : seuils, axe, largeur
AX0, AX1, AZ0, AZ1 = -122, 292, -958, -899                           # aire de stationnement
# route publique : de la porte de la N11 (ouest) à celle de la N5 (est)
ROUTE = [(-258.2, -963.9), (-238, -945), (-216, -916), (-188, -886), (-148, -861), (-102, -845), (-52, -838), (-4, -839), (44, -842), (92, -837), (136, -829), (180, -826), (224, -830), (268, -838), (310, -846), (346, -853),
         (377.3, -858.2)]
ACCES_TOUR = [(-47, -838), (-48.5, -848), (-48, -858), (-47.5, -866)]
PORTAIL = [(118, -833), (113, -843), (107, -852), (101, -866), (98, -882), (101, -898)]


def _courbe(p):
    from _militaire_piste import catmull
    return catmull(p, 6.0)


VOIES = [{"classe": "avenue", "points": _courbe(ROUTE)}, {"classe": "rue", "points": _courbe(ACCES_TOUR)}, {"classe": "rue", "points": _courbe(PORTAIL)}]
POSES = [["aero_tour_controle", 0, -62, -901, 0, {"y": Y}],
         ["aero_terminal", 0, 6, -903, 0, {"y": Y}],
         ["aero_hangar_arche", 0, 118, -902, 2, {"y": Y}],
         ["aero_hangar_charpente", 0, 172, -902, 2, {"y": Y}],
         ["aero_hangar_entretien", 0, 237, -903, 2, {"y": Y}],
         ["avion_transport", 0, 168, -948, 1, {"y": Y, "route": 1}],
         ["avion_chasse_abime", 0, 62, -1016, 1, {"y": Y, "route": 1}]]

VUES = [["piste_ouest", -185, "+1.7", -1012, 270, 2], ["survol", 60, "+80", -760, 180, 30], ["aire_hangars", 80, "+6", -950, 310, 6], ["aerogare_rue", 40, "+1.7", -846, 180, 0], ["tour_et_aerogare", 125, "+25", -1000, 60, 14],
        ["chasseur", 92, "+1.7", -1000, 120, 4], ["transport", 148, "+1.7", -930, 270, 2], ["cratere", 196, "+1.7", -1002, 180, 16], ["vigie_dedans", -33.5, 103.62, -891.5, 20, 6], ["aerogare_hall", 46.5, 77.62, -881.7, 130, 2],
        ["hangar_arche_dedans", 138.5, 77.62, -897.0, 0, 0], ["hangar_charpente_dedans", 195.0, 78.6, -893.0, 0, 0], ["soute_rouge", 185.5, 77.62, -878.5, 15, 2], ["hangar_entretien_galerie", 248.5, 82.62, -868.5, 225, 20]]


def sol():
    """(toile, masque revêtu) : tout ce qui est peint au sol."""
    import _militaire_piste as P
    al = np.random.default_rng(7)
    t = P.Terrain(-290, -1085, 405, -770)
    voie = t.ruban([(-198, -967), (308, -967)], 14)                  # circulation parallèle
    for x in (-198, 308):
        voie |= t.ruban([(x, -967), (x, ZC)], 14)
    voie |= t.ruban([(-86, -967), (-62, ZC)], 13) | t.ruban([(176, -967), (150, ZC)], 13)
    for x in (-70, 60, 200):
        voie |= t.ruban([(x, -967), (x, AZ0 + 4)], 14)
    r = LARGE // 2
    corps = t.rect(XA, ZC - r, XB, ZC + r - 1)
    revetu = t.conges(voie | corps, 9)
    aire = t.rect(AX0, AZ0, AX1, AZ1) & ~(t.xx - AX0 + (AZ1 - t.zz) < 16) & ~((AX1 - t.xx) + (AZ1 - t.zz) < 22) & ~((AX1 - t.xx) + (t.zz - AZ0) < 12) & ~((t.xx - AX0) + (t.zz - AZ0) < 12)
    # accotements de gravier
    import scipy.ndimage as nd
    bord = nd.binary_dilation(revetu | aire, iterations=2) & ~(revetu | aire)
    t.peindre(bord, "gravel")
    t.peindre(bord, "coarse_dirt", 0.35, al, 2.0)
    t.peindre(revetu, P.ASPHALTE)
    t.peindre(revetu, "d:bitume_fissure", 0.05, al, 2.2)
    t.peindre(aire, P.DALLE)
    tout = P.piste(t, XA, XB, ZC, LARGE, "09", "27", al) | revetu | aire
    # axes jaunes des voies de circulation et de l'aire
    hors = ~corps
    ax = t.rect(-198, -967, 308, -967)
    for x in (-198, 308):
        ax |= t.rect(x, ZC + r, x, -967)
    ax |= t.ruban([(-86, -967), (-62, ZC)], 1.1) | t.ruban([(176, -967), (150, ZC)], 1.1)
    for x in (-70, 60, 200):
        ax |= t.rect(x, -967, x, -930)
    ax |= t.rect(-96, -930, 262, -930)
    for x in (36, 138, 197, 262):
        ax |= t.rect(x, -930, x, -904)
    t.peindre(ax & hors & tout, P.JAUNE)
    for x in (-198, 308):                                            # points d'arrêt avant la piste
        t.peindre(t.rect(x - 6, ZC + r + 6, x + 6, ZC + r + 6) & ((t.xx + t.zz) % 2 == 0), P.JAUNE)
        t.peindre(t.rect(x - 6, ZC + r + 4, x + 6, ZC + r + 4), P.JAUNE)
    # postes de stationnement : T jaunes
    for x in range(-40, 100, 34):
        t.peindre(t.rect(x - 7, -918, x + 7, -918), P.JAUNE)
        t.peindre(t.rect(x, -930, x, -918), P.JAUNE)
    # parking public devant l'aérogare
    park = t.rect(4, -868, 72, -851)
    t.peindre(park, P.ASPHALTE)
    t.peindre(park & (((t.zz <= -863) | (t.zz >= -856)) & (t.xx % 5 == 4)), P.BLANC)
    acc = t.rect(34, -851, 41, -846)
    t.peindre(acc, P.ASPHALTE)
    t.peindre(t.rect(18, -874, 58, -869), "smooth_stone")
    return t, tout | bord | park | acc


def amenager(T, poses):
    import _militaire_piste as P
    import _urbain as U
    from _militaire import Volume, B, coin
    t, m = sol()
    al = np.random.default_rng(11)
    O = 2048
    c = (slice(t.z0 + O, t.z1 + O + 1), slice(t.x0 + O, t.x1 + O + 1))
    occ = T["occupe"][c]
    libre = ~np.isin(occ, (1, 2, 4))                                 # chaussées et trottoirs du réseau : on n'y touche pas
    v = Volume(t.forme[1], 16, t.forme[0], cave=4, nom="sol_aerodrome")
    bati = np.zeros(t.forme, bool)
    for p in poses:
        if p.get("ville") != "aerodrome":
            continue
        f = U.fiche(p["nom"], p["graine"], p["quarts"], {k: q for k, q in p["opts"].items() if k not in ("chevauche", "route", "y")})
        a, b = p["z"] - t.z0, p["x"] - t.x0
        bati[a:a + f.bati.shape[0], b:b + f.bati.shape[1]] |= f.bati
    k = m & libre
    T["h"][c][k], T["n"][c][k], T["eau"][c][k] = Y, 0, -99
    occ[k | (m & (occ == 3))] = 7
    import scipy.ndimage as nd
    large = nd.binary_dilation(m, iterations=6) & (occ == 0)         # bande dégagée autour du revêtement
    occ[large] = 7
    pk = k & ~bati
    v.a[v.cave][pk] = t.m[pk]
    X, Z = -t.x0, -t.z0
    P.balises(v, t, XA, XB, ZC, LARGE)
    # clôture, avec brèches ; portails laissés aux routes
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((-262, -1040), (-240, -992), (-220, -950), (-186, -908), (-140, -878), (-96, -862), (-58, -860))], trous=((70, 76), (150, 153)))
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((-39, -860), (-8, -864), (6, -880))])
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((74, -880), (84, -858), (99, -853))])
    P.cloture(v, [(q[0] + X, q[1] + Z) for q in ((114, -849), (150, -846), (206, -844), (262, -848), (300, -858), (338, -878), (368, -908), (388, -950), (396, -1000))], trous=((62, 66), (190, 197)))
    P.manche_a_air(v, -150 + X, 0, -985 + Z, "east")
    P.manche_a_air(v, 268 + X, 0, -986 + Z, "east")
    # vie sur l'aire : groupes, chariots, caisses, cônes
    for x, z, n, f in ((-20, -921, "u:generateur", "south"), (8, -915, "t5_groupe_electrogene", "west"), (52, -921, "t1_palette_cartons", "south"), (112, -915, "t4_futs", "north"), (156, -918, "t5_palette_largage", "south"),
                       (161, -921, "t4_caisse_bois_longue", "east"), (228, -914, "t5_caisse_pieces_blinde", "north"), (-100, -921, "t3_extincteur_chariot", "north"), (40, -1002, "t4_caisse_medicale", "south"), (30, -912, "t2_valise", "south")):
        if v.libre(x + X, 1, z + Z):
            coin(v, x + X, 1, z + Z, n, f)
    for x, z in ((148, -905), (152, -905), (156, -905), (60, -1000), (64, -1000), (92, -1002)):
        v.pose(x + X, 1, z + Z, "d:barrage_routier[facing=north]")
    # cratères de mortier sur la piste
    for cx, cz, ry in ((196, -1014, 4), (-24, -1004, 3)):
        for z in range(cz - ry - 1, cz + ry + 2):
            for x in range(cx - ry - 1, cx + ry + 2):
                d = np.hypot(x - cx, z - cz) + al.normal() * 0.25
                if d <= ry + 0.6:
                    p = int(round((1 - (d / (ry + 0.6)) ** 2) * 2.2))
                    if p:
                        T["h"][z + O, x + O] = Y - p
                        for q in range(p):
                            v.pose(x + X, -q, z + Z, "air")
                        v.pose(x + X, -p, z + Z, "coarse_dirt" if al.random() < 0.7 else "gravel")
                    else:
                        v.pose(x + X, 0, z + Z, "gravel" if al.random() < 0.6 else "coarse_dirt")
    pts, loot = P.vers_points(v, t.x0, Y, t.z0)
    return pts, loot


def dessiner():
    """Plan de contrôle vu d'en haut."""
    from PIL import Image, ImageDraw
    import registre as R
    t, m = sol()
    R.charger(sorted((ILE / "batiments").glob("militaire_*.py")))
    z = np.load(ILE / "terrain/terrain.npz")
    c = (slice(t.z0 + 2048, t.z1 + 2049), slice(t.x0 + 2048, t.x1 + 2049))
    h, e = z["h"][c].astype(float), z["eau"][c]
    im = np.stack([100 + (h - 60), 128 + (h - 60), 82 + (h - 60)], -1)
    im[e > h] = (62, 110, 168)
    import _militaire as MI
    coul = {"black_wool": (70, 70, 74), "d:marquage_blanc": (235, 235, 235), "d:marquage_jaune": (225, 175, 50), "d:beton_piste": (170, 166, 158), "gravel": (128, 122, 112), "coarse_dirt": (112, 92, 70),
            "d:bitume_fissure": (84, 86, 80), "polished_blackstone": (48, 48, 52), "smooth_stone": (176, 172, 164)}
    for k, q in coul.items():
        im[t.m == MI.B.ID(k)] = q
    f = 3
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((t.forme[1] * f, t.forme[0] * f), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for q in VOIES:
        d.line([((a - t.x0) * f, (b - t.z0) * f) for a, b in q["points"]], fill=(52, 52, 56), width=9 * f)
    for nom, g, x, zz, q, *o in POSES:
        l, _, p = R.TOUS[nom]["taille"]
        if q % 2:
            l, p = p, l
        d.rectangle(((x - t.x0) * f, (zz - t.z0) * f, (x + l - t.x0) * f, (zz + p - t.z0) * f), outline=(200, 40, 30), width=3)
        d.text(((x - t.x0) * f + 4, (zz - t.z0) * f + 4), nom, fill=(0, 0, 0))
    s = ILE / "planches/militaire/plan_aerodrome.jpg"
    im.save(s, quality=88)
    print(s, im.size)


if __name__ == "__main__":
    dessiner()
