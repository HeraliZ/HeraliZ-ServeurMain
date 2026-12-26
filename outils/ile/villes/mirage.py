"""Mirage, la ville du désert : porte de l'ouest et remparts à moitié debout, Grande Rue, place du Puits, souk en croix sous ses coupoles, trois îlots de médina aux ruelles tortueuses,
palais, belles demeures, quartier du sud le long de la route, fort sur sa butte, palmeraie et canaux entre la rivière et les murs.

  python villes/mirage.py     recalcule (villes/_mirage.json, .npz) et dessine planches/desert/mirage_plan.jpg"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "mirage"
VOIES, POSES = U.lire(ID)
O = 2048


# photos du vrai jeu : nom, x, hauteur de l'œil ("+" : au-dessus du sol), z, lacet, tangage
VUES = [["porte_ouest", 1152, "+1.7", 285, 270, -5], ["grande_rue", 1202, "+1.7", 281, 270, -2], ["passage_terrasse", 1229.2, 86.62, 287, 185, 8], ["place_du_puits", 1300, "+1.7", 289, 180, -4],
        ["souk_allee", 1300.5, 72.62, 237, 180, -3], ["cafe", 1322.5, 72.62, 239.4, 180, 2], ["medina_toits", 1242.5, 82.62, 242.5, 270, 18], ["palais_bibliotheque", 1388.6, 75.62, 238.4, 230, 10],
        ["fort_porterie", 1424, "+1.7", 418, 290, -8], ["fort_reserve", 1514, 81.62, 455.4, 240, 10], ["fort_poudriere", 1525.4, 76.62, 417.4, 200, 6], ["dispensaire_pharmacie", 1326.4, 72.62, 316.4, 262, 12],
        ["hammam", 1314.4, 73.62, 157.5, 135, -8], ["caravanserail", 1211.5, 76.62, 142, 180, -6]]


def _rempart(v, segments, x, z, sens, y):
    """Suite de morceaux de rempart bout à bout. sens : « n » (monte vers le nord, façade à l'ouest), « s » (vers le sud, façade à l'ouest), « e » (vers l'est, façade au nord)."""
    for t in segments:
        nom, n = {"m": ("desert_rempart", 12), "r": ("desert_rempart_ruine", 12), "t": ("desert_rempart_tour", 11), ".": (None, 8)}[t[0]]
        dy = int(t[1:]) if len(t) > 1 else 0
        y += dy
        if sens == "n":
            z -= n
            if nom:
                p = {"m": 7, "r": 9, "t": 11}[t[0]]
                v.poser(nom, x - {"m": 2, "r": 3, "t": 3}[t[0]], z, 1, style="rien", verifier=False, y=y, chevauche=True)
        elif sens == "s":
            if nom:
                v.poser(nom, x - {"m": 2, "r": 3, "t": 3}[t[0]], z, 1, style="rien", verifier=False, y=y, chevauche=True)
            z += n
        else:
            if nom:
                v.poser(nom, x, z - {"m": 2, "r": 4, "t": 3}[t[0]], 2, style="rien", verifier=False, y=y, chevauche=True)
            x += n
    return x, z, y


# ------------------------------------------------------------------------------------------------ contours (monde)
MURS = [(1190, 178), (1262, 172), (1292, 146), (1328, 146), (1336, 158), (1398, 156), (1400, 214), (1402, 290), (1342, 298), (1336, 366), (1290, 366), (1222, 362), (1190, 352)]      # sol pavé entre les maisons
PLACE = [(1268, 249), (1332, 249), (1338, 262), (1333, 286), (1318, 294), (1284, 294), (1268, 286), (1265, 266)]
OASIS = [(1112, 196), (1176, 186), (1184, 262), (1182, 300), (1180, 372), (1150, 392), (1104, 380), (1112, 338), (1122, 300), (1124, 262)]
SOURCE = (1172, 232)
CANAUX = [[(1172, 232), (1160, 240), (1146, 243), (1132, 252), (1122, 262)],                                    # de la source à la rivière, par le nord de l'avenue
          [(1160, 240), (1158, 256), (1162, 268)],
          [(1146, 243), (1143, 228), (1148, 212), (1160, 202)],
          [(1168, 310), (1156, 306), (1140, 308), (1126, 306)],                                                 # au sud, prise d'eau sous le rempart
          [(1168, 310), (1170, 330), (1166, 352), (1150, 368), (1130, 374), (1112, 372)]]


def dessiner():
    v = U.Ville(ID, marge=60, graine=5)
    n7, d1, p1 = ((v.porte(q) or [None])[0] for q in ("N7", "D1", "P1"))
    n7, d1, p1 = n7 or (1052, 316), d1 or (1135, 460), p1 or (1163, 19)
    # ------------------------------------------------------------------ voies
    med = dict(mat="medina")
    v.rue("avenue_oasis", "avenue", [n7, (1072, 309), (1096, 299), (1122, 296), (1146, 289), (1164, 280), (1178, 279)], onde=(1.6, 70))
    v.rue("grande_rue", "rue", [(1176, 279), (1200, 281), (1224, 280), (1248, 276), (1274, 270)], **med)
    v.rue("rue_gare", "rue", [(1000, 262), (1022, 280), (1040, 300), n7], mat="use")
    v.rue("rue_fort", "piste", [(1322, 284), (1342, 296), (1360, 318), (1382, 338), (1404, 354), (1419, 376), (1422, 400), (1425, 418), (1437, 430)], onde=(2.0, 60), mat="sable")
    v.rue("rue_sud", "rue", [d1, (1158, 440), (1190, 426), (1226, 414), (1258, 398), (1284, 372), (1296, 340), (1298, 312), (1300, 290)], mat="use")
    v.rue("route_nord", "piste", [p1, (1178, 52), (1200, 84), (1230, 104), (1254, 126), (1264, 152), (1265, 176)], mat="sable")
    v.rue("rue_palais", "rue", [(1338, 264), (1343, 247), (1341, 226), (1350, 211), (1376, 214), (1400, 219)], **med)
    v.rue("piste_villas", "piste", [(1400, 219), (1426, 222), (1450, 230), (1466, 250), (1468, 274), (1456, 298), (1438, 318), (1420, 336), (1407, 355)], R=18, mat="sable")
    v.place("place_puits", [(1270, 251), (1330, 251), (1336, 262), (1331, 284), (1318, 292), (1284, 292), (1270, 284), (1267, 266)], "dalle_sable")
    v.tracer()
    # ------------------------------------------------------------------ souk en croix (centre 1300, 215)
    s = dict(style="rien", verifier=False, y=70)
    v.poser("desert_souk_porte", 1291, 183, 2, 0, **s)
    v.poser("desert_souk_allee", 1291, 192, 0, 1, **s)
    v.poser("desert_souk_croisee", 1291, 206, 0, 0, **s)
    v.poser("desert_souk_allee", 1291, 225, 0, 2, o_degats=1, **s)
    v.poser("desert_souk_porte", 1291, 239, 0, 1, **s)
    v.poser("desert_souk_allee", 1277, 206, 1, 3, **s)
    v.poser("desert_souk_porte", 1268, 206, 1, 0, **s)
    v.poser("desert_souk_allee", 1310, 206, 1, 4, **s)
    v.poser("desert_souk_porte", 1324, 206, 3, 1, **s)
    # ------------------------------------------------------------------ médina
    v.poser("desert_medina_ouest", 1203, 190, 0, 0, style="rien", y=72)
    v.poser("desert_medina_sud", 1226, 308, 0, 0, style="rien", y=71, degats=2)
    v.poser("desert_medina_nord", 1340, 160, 0, 0, style="rien", y=69)
    # rangées de maisons étroites sur la Grande Rue (mitoyennes : pas de 9)
    #   (echoppe 0 ou 1 : boutique sous une toile ; ouvert : côtés où la terrasse communique avec la voisine)
    for k, (z, b, c) in enumerate(((254, 0, "e"), (254, 3, "we"), (254, 1, "we"), (253, 3, "we"), (251, 3, "we"), (249, 0, "w"))):
        v.poser("desert_maison_medina", 1200 + 9 * k, z, 0, k, style="rien", verifier=False, y=71, chevauche=True, o_echoppe=b, o_ouvert=c, **({"degats": 1} if k == 4 else {}))
    for k, (z, b, c) in enumerate(((288, 3, "w"), (288, 3, "we"), (287, 3, "we"), (286, 1, "we"), (285, 3, "we"), (284, 1, "e"))):
        v.poser("desert_maison_medina", 1206 + 9 * k, z, 2, k + 6, style="rien", verifier=False, y=71, chevauche=True, o_echoppe=b, o_ouvert=c, **({"degats": 2} if k == 1 else {}))
    # passage habité entre les deux rangées, toiles en travers, marchandises devant les façades, voitures laissées là
    R = dict(style="rien", verifier=False, route=1)
    v.poser("desert_sabat", 1226, 268, 1, 0, y=71, chevauche=True, **R)
    R["y"] = 71
    for x, z, q, g, a in ((1214, 272, 0, 3, "safran"), (1240, 269, 0, 1, None), (1254, 267, 0, 4, "bleue"), (1206, 285, 2, 0, None), (1215, 285, 2, 4, "rouge"), (1242, 282, 2, 2, None), (1200, 290, 2, 1, None)):
        v.poser("desert_marchandises", x, z, q, g, o_genre=g, **dict(R, **({"o_auvent": a} if a else {})))
    v.poser("desert_epave_rue", 1244, 271, 1, 0, o_genre=0, **R)
    v.poser("desert_epave_rue", 1203, 272, 1, 1, o_genre=1, **R)
    for nom, x, z, q, g, o in (("desert_charrette", 1220, 276, 0, 0, dict(o_genre=0)), ("desert_charrette", 1236, 280, 2, 1, dict(o_genre=1)), ("desert_etal", 1235, 270, 0, 6, dict(o_genre=2)), ("desert_etal", 1220, 283, 2, 7, dict(o_genre=0)),
                               ("desert_ombriere", 1257, 273, 0, 2, dict(o_genre=2)), ("desert_marchandises", 1199, 272, 1, 3, dict(o_genre=3))):
        v.poser(nom, x, z, q, g, **o, **R)
    R.pop("y")
    for x, z, y, d in ((1207, 271, 71, 1), (1216, 271, 71, 0), (1242, 268, 71, 1)):
        v.poser("desert_toile_rue", x, z, 1, d, y=y, o_dechire=d, chevauche=True, **R)
    v.poser("desert_maison_potier", 1267, 184, 1, 0, style="rien", verifier=False, y=70)
    v.poser("desert_cafe", 1311, 225, 0, 0, style="rien", verifier=False, y=70)
    v.poser("desert_maison_medina", 1311, 184, 0, 3, style="rien", verifier=False, y=70, chevauche=True)
    v.poser("desert_maison_medina", 1320, 184, 0, 14, style="rien", verifier=False, y=70, chevauche=True)
    # ------------------------------------------------------------------ palais, belles demeures
    v.poser("desert_palais", 1352, 230, 1, 0, style="rien", y=68)
    v.poser("desert_maison_riche", 1398, 174, 0, 0, style="rien", y=67)
    v.poser("desert_maison_riche", 1404, 240, 2, 1, style="rien", y=66, degats=2)
    v.poser("desert_maison_patio", 1434, 194, 0, 2, style="rien", y=66)
    # ------------------------------------------------------------------ porte de l'ouest, remparts, fort
    v.poser("desert_porte_ville", 1184, 265, 1, 0, style="rien", verifier=False, y=70, route=1)
    _rempart(v, ["m", "m", "r", "t", "m", "m", "r", "t"], 1188, 265, "n", 70)
    _rempart(v, ["m", "r", "m", "t", "r"], 1188, 293, "s", 70)
    _rempart(v, ["m", "r", ".", "m", "r"], 1199, 174, "e", 72)
    v.poser("desert_fort", 1460, 394, 1, 0, style="rien", verifier=False, y=79)
    # ------------------------------------------------------------------ services : hammam derrière le souk, dispensaire et grenier au sud de la place, école
    v.poser("desert_hammam", 1297, 150, 0, 0, style="rien", y=71, degats=1)
    v.poser("desert_dispensaire", 1307, 299, 1, 0, style="rien", y=70)
    v.poser("desert_grenier", 1307, 331, 1, 0, style="rien", y=70)
    v.poser("desert_ecole", 1216, 367, 0, 0, style="rien", y=72, degats=1)
    v.poser("desert_station", 1146, 393, 0, 0, style="rien", y=72)
    # ------------------------------------------------------------------ hors les murs : caravansérail, tour, fermes de l'oasis, quartier du sud
    v.poser("desert_caravanserail", 1190, 114, 0, 0, style="rien", y=74, degats=1)
    v.poser("desert_tour_guet", 1150, 108, 0, 0, style="rien", y=74)
    v.poser("desert_ferme_oasis", 1134, 318, 0, 0, style="rien", y=68)
    v.poser("desert_ferme_oasis", 1140, 152, 0, 1, style="rien", y=72, degats=1)
    v.poser("desert_maison_potier", 1246, 420, 2, 1, style="rien", y=71)
    v.poser("desert_maison_patio", 1190, 374, 0, 4, style="rien", y=72)
    v.poser("desert_maison_patio", 1206, 438, 2, 5, style="rien", y=71, degats=2)
    # ------------------------------------------------------------------ petits éléments : place, rues, désert autour
    for nom, x, z, q, g, o in (("desert_puits", 1297, 264, 0, 0, {}), ("desert_fontaine", 1318, 261, 0, 1, {}), ("desert_citerne", 1404, 288, 1, 0, {}),
                               ("desert_palmier_bac", 1289, 258, 0, 0, {}), ("desert_palmier_bac", 1307, 258, 0, 1, {}), ("desert_palmier_bac", 1289, 273, 0, 2, {}), ("desert_palmier_bac", 1307, 273, 0, 3, {}),
                               ("desert_etal", 1282, 251, 0, 0, dict(o_genre=0)), ("desert_etal", 1274, 252, 0, 1, dict(o_genre=1)), ("desert_pergola", 1273, 261, 0, 0, {}), ("desert_etal", 1275, 274, 3, 2, dict(o_genre=3)),
                               ("desert_marchand_tapis", 1280, 281, 2, 0, {}), ("desert_etal", 1306, 283, 2, 4, dict(o_genre=5)), ("desert_marchandises", 1316, 277, 1, 2, dict(o_genre=2)), ("desert_marchandises", 1327, 255, 3, 0, dict(o_genre=0)),
                               ("desert_etal", 1312, 251, 0, 3, dict(o_genre=2)), ("desert_etal", 1291, 176, 0, 5, dict(o_genre=4)), ("desert_epave_rue", 1326, 272, 1, 3, dict(o_genre=3)),
                               ("desert_ombriere", 1267, 281, 0, 0, dict(o_genre=0)), ("desert_ombriere", 1310, 264, 1, 1, dict(o_genre=1)), ("desert_charrette", 1282, 269, 1, 2, dict(o_genre=2)), ("desert_charrette", 1304, 250, 0, 0, dict(o_genre=0)),
                               ("desert_etal", 1288, 250, 0, 8, dict(o_genre=1)), ("desert_charrette", 1318, 285, 3, 1, dict(o_genre=1)),
                               ("desert_campement", 1478, 292, 0, 0, {}), ("desert_tente", 1110, 180, 2, 1, {}), ("desert_tente", 1244, 90, 1, 2, {}), ("desert_pompe_petrole", 1478, 112, 0, 0, {}),
                               ("desert_voiture_ensablee", 1194, 56, 1, 1, {}), ("desert_voiture_ensablee", 1152, 454, 0, 0, {}), ("desert_voiture_ensablee", 1434, 330, 2, 3, {}),
                               ("desert_ruine_pise", 1420, 300, 0, 0, {}), ("desert_ruine_pise", 1450, 336, 1, 1, {}), ("desert_ruine_pise", 1284, 108, 3, 2, {}), ("desert_ruine_pise", 1282, 424, 2, 3, {}), ("desert_ruine_pise", 1356, 118, 0, 4, {}),
                               ("desert_arche", 1352, 344, 3, 0, {}), ("desert_abri_berger", 1398, 402, 0, 0, {}), ("desert_abri_berger", 1440, 128, 2, 1, {}),
                               ("desert_muret", 1406, 330, 0, 0, {}), ("desert_muret", 1378, 372, 1, 1, {}), ("desert_muret", 1270, 128, 0, 2, {}), ("desert_muret", 1176, 356, 1, 3, {}), ("desert_muret", 1338, 134, 0, 4, {})):
        plat = {"y": 70} if 1266 <= x <= 1330 and 250 <= z <= 290 else {}                # la place est un plateau
        v.poser(nom, x, z, q, g, style="rien", verifier=False, route=1, **plat, **o)
    v.parcelles()
    v.des.sol[:] = 0                                                  # les sols sont faits par `amenager`, plus bas
    return v


# ------------------------------------------------------------------------------------------------ sols, eau, palmiers (sur le sol fini)
def _dans(poly, xx, zz):
    """Masque des cases dans un polygone."""
    import numpy as np
    m = np.zeros(xx.shape, bool)
    n = len(poly)
    for i in range(n):
        (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % n]
        c = ((z0 > zz) != (z1 > zz)) & (xx < (x1 - x0) * (zz - z0) / (z1 - z0 + 1e-9) + x0)
        m ^= c
    return m


def _taches(rg, forme, taille):
    import numpy as np
    from scipy import ndimage as nd
    g = nd.gaussian_filter(rg.normal(size=forme), taille)
    return g / g.std()


def amenager(T, poses):
    import numpy as np
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    import blocs as B
    from _palmiers import blocs as palmier
    pts, loot = U.amenager(ID, T, poses)
    P = U.Pinceau(T)
    x0, z0, x1, z1 = 1040, 0, 1560, 500
    c = (slice(z0 + O, z1 + O), slice(x0 + O, x1 + O))
    h, n, eau, mat, occ = T["h"][c], T["n"][c], T["eau"][c], T["mat"][c], T["occupe"][c]
    zz, xx = np.mgrid[z0:z1, x0:x1]
    rg = np.random.default_rng(24)
    voie = np.isin(occ, (1, 2, 4, 5))
    bati, dur = np.zeros(h.shape, bool), np.zeros(h.shape, bool)      # tout ce qui est posé ; murs et planchers des vrais bâtiments
    for p in poses:
        f = U.fiche(p["nom"], p["graine"], p["quarts"], {k: v for k, v in p["opts"].items() if k not in ("chevauche", "route", "y")})
        a, b = p["z"] - z0, p["x"] - x0
        r = bati[max(0, a):a + p["p"], max(0, b):b + p["l"]]
        e = f.bati[max(0, -a):max(0, -a) + r.shape[0], max(0, -b):max(0, -b) + r.shape[1]]
        r |= e
        if p["genre"] != "petit":
            dur[max(0, a):a + p["p"], max(0, b):b + p["l"]] |= e
    mouille = eau > h
    libre = ~voie & ~bati & ~mouille

    def bloc(m, e, dy=0):
        j, i = np.nonzero(m)
        P.pts.append(np.stack([i + x0, h[j, i] + dy, j + z0, np.full(len(i), B.ID(e))], 1))
    # ---- sol pavé dans les murs (rues comprises) : pentes douces en couches fines, aucune marche, jamais de goudron gris
    lac = _dans(PLACE, xx, zz)
    d = (_dans(MURS, xx, zz) | lac) & ~dur & ~mouille & (occ != 4) & (occ != 5)
    H = h + 1 + n / 8.0
    coeur = nd.binary_erosion(lac, iterations=1) & ~dur
    fixe = ~d | coeur
    H0 = np.where(coeur, 71.0, H)
    for p in poses:                                                   # sous chaque chose posée, le sol est plat, à sa hauteur : la pente s'étale entre elles
        if p["sol"] == "" or p["nom"] == "desert_porte_ville":
            q = (slice(max(0, p["z"] - z0), max(0, p["z"] - z0 + p["p"])), slice(max(0, p["x"] - x0), max(0, p["x"] - x0 + p["l"])))
            H0[q], fixe[q] = p["y"] + 1.0, True
    H = H0.copy()
    for _ in range(60):                                               # la pente s'étale entre les seuils des maisons
        H = nd.gaussian_filter(H, 1.6)
        H = np.where(fixe, H0, H)
    e8 = np.round(H * 8).astype(int)
    h[d], n[d] = (e8 // 8 - 1)[d], (e8 % 8)[d]
    COUCHE = {k: c if "heraliz_decors:" + c[2:] in B.DEFS else "d:couche_sable_tasse" for k, c in (("d:paves_medina", "d:couche_paves_medina"), ("d:dallage_sable", "d:couche_dallage_sable"), ("d:sable_tasse", "d:couche_sable_tasse"))}

    def sol(m, e):
        """Revêtement : bloc plein, et couche fine par-dessus là où le sol monte."""
        bloc(m, e)
        c = COUCHE.get(e, "d:couche_sable_tasse")
        for k in range(1, 8):
            bloc(m & (n == k), "%s[niveau=%d]" % (c, k), 1)
    t = _taches(rg, h.shape, 3.4) + .28 * _taches(rg, h.shape, .8)     # nappes de sable aux bords mangés
    sable = d & (t > 1.05) & ~(lac & (np.hypot(xx - 1300, zz - 267) < 15))
    rx, rz_ = xx - 1300, zz - 267                                      # place : dessin rayonnant autour du puits
    ray = np.hypot(rx, rz_)
    ang = np.arctan2(rz_, rx)
    ecart = np.abs(ray * np.sin(ang - np.round(ang / (np.pi / 4)) * (np.pi / 4)))
    usure = _taches(rg, h.shape, 1.1)
    motif = lac & (usure < 1.5) & ((ray < 5.6) | (np.abs(ray - 13.4) < .62) | (np.abs(ray - 21.4) < .62) | ((ecart < .75) & (ray < 27)))
    anneau = lac & (np.abs(ray - 6.1) < .55)
    clair = d & motif & ~sable & ~anneau
    sol(d & ~sable & ~clair & ~anneau, "d:paves_medina")
    sol(clair, "d:dallage_sable")
    sol(d & anneau, "d:pierre_sable")
    sol(sable & ~anneau, "d:sable_tasse")
    n0 = np.zeros(h.shape, bool)
    deja = np.zeros(h.shape, bool)                                    # restes des voies (bordures, marquages) : retirés du pavage, sauf là où une chose est posée
    if len(pts):
        q = np.asarray(pts, np.int64).reshape(-1, 4)                  # l'outil commun raccorde les trottoirs aux maisons : pas dans une médina pavée
        gris = np.array([any(k in B.NOMS[int(i)] for k in ("trottoir", "bordure", "caniveau", "asphalte", "marquage")) for i in q[:, 3]], bool)
        dans = (q[:, 0] >= x0) & (q[:, 0] < x1) & (q[:, 2] >= z0) & (q[:, 2] < z1)
        ici = np.zeros(len(q), bool)
        ici[dans] = d[q[dans, 2] - z0, q[dans, 0] - x0]
        ici |= np.hypot(q[:, 0] - 1400, q[:, 2] - 219) < 15
        pts = q = q[~(gris & ici)]
        q = q[(q[:, 0] >= x0) & (q[:, 0] < x1) & (q[:, 2] >= z0) & (q[:, 2] < z1)]
        deja[q[:, 2] - z0, q[:, 0] - x0] = True
    pres_voie = nd.distance_transform_edt(~voie) < 9
    for k in (1, 2):
        bloc(d & pres_voie & ~deja & ((n == 0) | (k == 2)), "air", k)
    bout = ~d & ~voie & ~bati & (mat == 5) & (np.hypot(xx - 1400, zz - 219) < 15)      # là où la rue pavée devient piste : le sable reprend ses droits
    bloc(bout & (n == 0), "air", 1)
    for k in range(1, 8):
        bloc(bout & (n == k), "d:couche_sable[niveau=%d]" % k, 1)
    occ[d & ~voie] = 7
    # ---- rampe du fort : pavée, droite, bordée de deux murets ; demi-marches tous les trois blocs
    a0, a1, zc = 1437, 1459, 430
    bas = float(h[zc - z0, a0 - x0]) + 1
    fine = "heraliz_decors:couche_dallage_sable" in B.DEFS
    for x in range(a0, a1 + 1):
        i = x - x0
        y8 = int(round(8 * (bas + (80 - bas) * min(1.0, (x - a0) / (a1 - a0 - 2.0)))))
        y8 = y8 if fine else y8 // 4 * 4
        for z in range(zc - 5, zc + 6):
            j_ = z - z0
            if bati[j_, i]:
                continue
            bord_ = abs(z - zc) == 5
            haut, reste = y8 // 8, y8 % 8
            if bord_:                                                 # muret droit, un bloc au-dessus de la rampe, coiffé d'une dalle
                for y_ in range(min(int(h[j_, i]), haut - 1), haut + 1):
                    P.pts.append((x, y_, z, B.ID("d:pierre_sable")))
                P.pts.append((x, haut + 1, z, B.ID("d:pierre_sable_dalle[type=bottom]")))
                libres = haut + 2
            else:
                for y_ in range(min(int(h[j_, i]), haut - 1), haut):
                    P.pts.append((x, y_, z, B.ID("d:dallage_sable")))
                if reste:
                    P.pts.append((x, haut, z, B.ID("d:couche_dallage_sable[niveau=%d]" % reste if fine else "d:pierre_sable_dalle[type=bottom]")))
                libres = haut + (1 if reste else 0)
            for y_ in range(libres, haut + 5):
                P.pts.append((x, y_, z, B.ID("air")))
            h[j_, i], n[j_, i] = haut - 1, 0
            occ[j_, i] = 7
            libre[j_, i] = False
    # ---- canaux d'irrigation : de la source vers la rivière, bords de pierre, à fleur de terre
    Q = []
    for l in CANAUX:
        for (a, b), (e, f) in zip(l, l[1:]):
            m = max(1, int(np.hypot(e - a, f - b) * 2))
            Q += [(a + (e - a) * k / m, b + (f - b) * k / m) for k in range(m + 1)]
    dq = cKDTree(np.asarray(Q)).query(np.stack([xx.ravel() + .5, zz.ravel() + .5], 1), distance_upper_bound=8)[0].reshape(h.shape)
    ds = np.hypot(xx + .5 - SOURCE[0], zz + .5 - SOURCE[1])
    lit = ((dq <= 1.05) | (ds <= 4.2)) & libre
    bord = ((dq <= 2.1) | (ds <= 5.3)) & libre & ~lit
    b2 = nd.minimum_filter(h, 3)
    y = np.where(lit, np.minimum(h, b2 + 0), h)
    n[lit | bord] = 0
    h[bord] = np.maximum(h[bord], nd.maximum_filter(np.where(lit, y, -99), 3)[bord])
    h[lit] = y[lit]
    bloc(lit, "water"); bloc(lit, "d:pierre_sable", -1); bloc(lit, "sandstone", -2)
    bloc(bord, "d:pierre_sable"); bloc(bord, "sandstone", -1)
    occ[lit | bord] = 7
    # ---- jardins de l'oasis : carrés cultivés le long des canaux, herbe rase près de l'eau
    oasis = _dans(OASIS, xx, zz) & libre & ~lit & ~bord
    pres = dq < 7.9
    dv = nd.distance_transform_edt(~(voie | bati))
    motif = ((xx // 7) + (zz // 6)) % 3
    allee = (xx % 7 == 0) | (zz % 6 == 0)
    jardin = oasis & pres & (dv > 3) & ~allee & (motif != 1) & (nd.maximum_filter(h, 3) - nd.minimum_filter(h, 3) <= 1)
    n[jardin] = 0
    bloc(jardin, "farmland[moisture=7]")
    u = rg.random(h.shape)
    genre = ((xx // 7) * 7 + (zz // 6) * 13) % 4
    for k, e in enumerate(("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]")):
        bloc(jardin & (genre == k) & (u < .8), e, 1)
    herbe = oasis & ~jardin & (_taches(rg, h.shape, 4) + np.clip(1.6 - dq / 6, -1, 1.6) > .7)
    n[herbe] = 0
    bloc(herbe, "grass_block")
    bloc(herbe & (u < .20), "grass", 1)
    bloc(herbe & (u >= .20) & (u < .235), "fern", 1)
    occ[jardin | herbe] = 7
    occ[_dans(OASIS, xx, zz) & (occ == 0)] = 7                        # ni rocher ni arbre du désert au milieu des jardins
    creux = _dans(OASIS, xx, zz) & libre & ~lit & ~bord & ~jardin & ~herbe & (occ != 1) & (occ != 2)
    G0 = h + 1 + n / 8.0
    G = G0.copy()
    for _ in range(12):
        G = np.where(creux, nd.gaussian_filter(G, 1.2), G0)
    g8 = np.round(G * 8).astype(int)
    h[creux], n[creux] = (g8 // 8 - 1)[creux], (g8 % 8)[creux]
    # ---- palmeraie : serrée dans l'oasis, clairsemée le long de l'avenue et sur la place
    bon = libre & ~lit & ~bord & ~jardin & (dv > 2.3) & ~n0
    H4 = ("north", "east", "south", "west")
    pris = []
    def planter(m, ecart, combien, hmin=7, hmax=13):
        j, i = np.nonzero(m & bon)
        o = rg.permutation(len(i))
        k = 0
        for q in o:
            x, z = int(i[q]) + x0, int(j[q]) + z0
            if any((x - a) ** 2 + (z - b) ** 2 < ecart ** 2 for a, b in pris):
                continue
            ht = int(rg.integers(hmin, hmax + 1))
            cb = [None, None, "leger", "fort"][int(rg.integers(4))]
            cb = "leger" if cb == "fort" and ht < 9 else cb
            n[j[q], i[q]] = 0
            for dx, dy, dz, e in palmier(hauteur=ht, courbe=cb, sens=H4[int(rg.integers(4))], couronne=int(rg.integers(3)), tour=int(rg.integers(4))):
                a, b = z + dz - z0, x + dx - x0
                if 0 <= a < h.shape[0] and 0 <= b < h.shape[1] and not (bati[a, b] and dy < 24):
                    P.pts.append((x + dx, int(h[j[q], i[q]]) + 1 + dy, z + dz, B.ID(e)))
            pris.append((x, z))
            k += 1
            if k >= combien:
                break
        return k
    planter(oasis & (dq < 5), 4.5, 46)
    planter(oasis, 5.5, 70)
    planter(_dans([(1080, 280), (1184, 262), (1184, 298), (1080, 320)], xx, zz) & (dv > 2.3) & (dv < 6), 9, 16, 9, 13)
    j, i = np.nonzero(oasis & bon & (u > .985))                       # jeunes palmiers au pied des grands
    for a, b in zip(j, i):
        n[a, b] = 0
        P.pts.append((b + x0, int(h[a, b]) + 1, a + z0, B.ID("d:palmier_jeune")))
    out = [np.asarray(q, np.int64).reshape(-1, 4) if isinstance(q, np.ndarray) else np.array([q], np.int64) for q in P.pts]
    return np.concatenate([np.asarray(pts, np.int64).reshape(-1, 4)] + out), list(loot) + P.loot


if __name__ == "__main__":
    v = dessiner()
    for a in v.avis:
        print("  -", a)
    v.sauver()
    f = str(U.ILE / "planches/desert/mirage_plan.jpg")
    print(f, v.image(f, 2, cadre=(1040, 0, 1560, 500)))
