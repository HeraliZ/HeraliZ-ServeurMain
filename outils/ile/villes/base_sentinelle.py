"""Base Sentinelle : base de l'armée au bord du désert. Double enceinte (mur de béton et grillage), portail à l'ouest vers la N10, sorties à l'est (D7) et au sud (piste),
trois rangées de bâtiments autour de la place d'armes, miradors aux angles.
  python villes/base_sentinelle.py       dessine le plan : planches/militaire/plan_base_sentinelle.jpg"""
import math
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "villes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

import enceinte as ENC  # noqa: E402

X0, Z0, X1, Z1 = 880, -700, 1215, -410                               # fenêtre des aménagements
MUR = [(928, -578), (928, -642), (946, -662), (1150, -664), (1170, -644), (1170, -580)], [(1170, -566), (1170, -472), (1150, -452), (1002, -450)], [(984, -450), (946, -452), (928, -470), (928, -543)]
GRILLE = [(910, -584), (909, -650), (936, -682), (1160, -684), (1190, -652), (1190, -588)], [(1190, -574), (1190, -462), (1160, -432), (1003, -430)], [(983, -430), (936, -432), (909, -460), (910, -538)]


def _c(*p):
    from _militaire_piste import catmull
    return catmull(p, 6.0)


VOIES = [{"classe": "avenue", "points": _c((866.1, -661.9), (882, -645), (891, -622), (889, -596), (892, -574), (904, -560.5))},
         {"classe": "rue", "tr": 0.0, "points": _c((946, -560.5), (974, -558), (1001, -561), (1032, -557), (1064, -560), (1096, -556), (1128, -559))},
         {"classe": "rue", "tr": 0.0, "points": _c((1001, -561), (998, -585), (1002, -606), (1030, -611), (1066, -609), (1100, -612), (1122, -606), (1130, -584), (1128, -559))},
         {"classe": "rue", "tr": 0.0, "points": _c((1002, -607), (976, -612), (946, -610))},
         {"classe": "rue", "tr": 0.0, "points": _c((1001, -561), (998, -532), (1002, -508), (1030, -500), (1064, -503), (1098, -500), (1122, -507), (1131, -531), (1128, -559))},
         {"classe": "rue", "points": _c((1128, -559), (1150, -567), (1174, -573), (1206, -587), (1236.3, -598.8))},
         {"classe": "piste", "points": _c((986.5, -368.9), (990, -398), (986, -428), (993, -452), (1000, -480), (1002, -508))}]
POSES = [["sentinelle_portail", 0, 903, -580, 1, {"route": 1}],
         ["sentinelle_etat_major", 0, 1009, -603, 0, {"degats": 1}], ["sentinelle_infirmerie", 0, 955, -593, 0], ["sentinelle_baraquement_coursives", 0, 1070, -596, 0],
         ["sentinelle_garage_blindes", 0, 947, -655, 0, {"degats": 1}], ["sentinelle_depot_enterre", 0, 1004, -661, 0], ["sentinelle_generateurs", 0, 1078, -640, 0], ["sentinelle_stand_tir", 0, 1136, -653, 0],
         ["sentinelle_armurerie", 0, 955, -548, 2], ["sentinelle_refectoire", 0, 1072, -548, 2], ["sentinelle_baraquement_pavillon", 0, 1010, -491, 2], ["sentinelle_baraquement_pavillon", 1, 1066, -491, 2, {"degats": 2}],
         ["sentinelle_abri_radio", 0, 1134, -491, 2], ["sentinelle_heliport", 0, 938, -506, 0], ["militaire_helicoptere", 0, 943, -504, 1, {"chevauche": 1, "route": 1}],
         ["militaire_tente_tunnel", 0, 1140, -541, 1, {"genre": "pc"}], ["militaire_tente_tunnel", 1, 1140, -525, 1, {"genre": "dortoir"}], ["militaire_tente_tunnel", 2, 1140, -509, 1, {"genre": "soins", "degats": 1}],
         ["militaire_tente_carree", 0, 962, -466, 2, {"genre": "garde"}], ["militaire_tente_carree", 1, 1004, -546, 1, {"genre": "lits"}],
         ["sentinelle_mirador_beton", 0, 931, -659, 0], ["sentinelle_mirador_acier", 0, 1155, -558, 0], ["sentinelle_mirador_beton", 1, 1156, -465, 2], ["sentinelle_mirador_acier", 1, 931, -467, 2], ["sentinelle_mirador_acier", 0, 1056, -466, 2]]
VUES = [["arrivee", 893, "+1.7", -590, 330, 0], ["portail", 899, "+1.7", -561, 270, 0], ["portail_de_haut", 884, "+18", -590, 315, 16], ["place_armes", 1033, "+1.7", -512, 180, -2],
        ["place_de_haut", 1033, "+12", -528, 180, 14], ["garage", 966, "+1.7", -606, 180, 0], ["depot", 1020, "+2.5", -606, 190, 2], ["porte_bleue", 1041.0, 90.62, -625.0, 180, 0],
        ["mirador", 1143, "+1.7", -543, 249, -20], ["archives", 1026.3, 90.62, -595.5, 88, 6], ["refectoire_creve", 1095.5, 90.62, -541.5, 120, 0],
        ["fosse_du_garage", 966.5, 92.62, -626.5, 195, 16], ["soute_bleue", 1045.4, 90.62, -630.6, 145, 6], ["stand_de_tir", 1149.5, 89.62, -602.5, 180, 0]]


def _place(m, x0, z0):
    return (m[1] - z0, m[0] - x0)


def amenager(T, poses):
    from _militaire import Volume, B, coin, sacs
    import _militaire_piste as P
    import _urbain as U
    import scipy.ndimage as nd
    O = 2048
    al = np.random.default_rng(23)
    c = (slice(Z0 + O, Z1 + O + 1), slice(X0 + O, X1 + O + 1))
    h, n, occ = T["h"][c].astype(int), T["n"][c], T["occupe"][c]
    base = int(h.min()) - 4
    v = Volume(X1 - X0 + 1, int(h.max()) - base + 14, Z1 - Z0 + 1, cave=0, nom="sol_sentinelle")
    bati = np.zeros(h.shape, bool)
    for p in poses:
        if p.get("ville") != "base_sentinelle":
            continue
        f = U.fiche(p["nom"], p["graine"], p["quarts"], {k: q for k, q in p["opts"].items() if k not in ("chevauche", "route", "y")})
        a, b = p["z"] - Z0, p["x"] - X0
        r = bati[max(0, a):a + f.bati.shape[0], max(0, b):b + f.bati.shape[1]]
        r |= f.bati[max(0, -a):max(0, -a) + r.shape[0], max(0, -b):max(0, -b) + r.shape[1]]
    voie = np.isin(occ, (1, 2, 4))
    marge = nd.binary_dilation(voie, iterations=2)

    def haut(x, z):
        """Dessus du sol (premier bloc libre), dans le Volume."""
        i = (z - Z0, x - X0)
        return h[i] + 1 - base

    def cases(pts):
        out = []
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            k = int(max(abs(bx - ax), abs(bz - az)))
            for i in range(k + (1 if (bx, bz) == pts[-1] else 0)):
                q = (round(ax + (bx - ax) * i / k), round(az + (bz - az) * i / k))
                if out and q[0] != out[-1][0] and q[1] != out[-1][1]:
                    out.append((q[0], out[-1][1]))
                if not out or q != out[-1]:
                    out.append(q)
        return out
    pris = np.zeros(h.shape, bool)
    # mur d'enceinte : panneaux de béton de 3, tous au même niveau par panneau, barbelés dessus ; deux brèches faites à l'explosif
    for lm in MUR:
        l = cases(lm)
        for i in range(0, len(l), 3):
            pan = [q for q in l[i:i + 3] if not bati[q[1] - Z0, q[0] - X0] and not marge[q[1] - Z0, q[0] - X0]]
            if not pan:
                continue
            y = max(haut(*q) for q in pan)
            breche = min(math.hypot(pan[0][0] - 1090, pan[0][1] + 663), math.hypot(pan[0][0] - 928, pan[0][1] + 505))
            for j, (x, z) in enumerate(pan):
                a, b, g = x - X0, z - Z0, haut(x, z)
                t = 4 if breche > 5 else 0 if breche < 2.5 else 1 + int(al.integers(2))
                m = "d:beton_piste" if j == 2 else "d:beton_banche"
                v.boite(a, g - 3, b, a, y + t - 1, b, m) if t else v.boite(a, g - 3, b, a, g - 1, b, "coarse_dirt")
                pris[b, a] = True
                if t == 4:
                    v.pose(a, y + 4, b, "u:barbeles[facing=%s]" % ("east" if len(pan) > 1 and pan[0][0] == pan[-1][0] else "south"))
                elif breche < 6:
                    for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        if al.random() < 0.5 and v.libre(a + q[0], haut(x + q[0], z + q[1]), b + q[1]):
                            v.pose(a + q[0], haut(x + q[0], z + q[1]), b + q[1], "d:gravats[taille=%s]" % ("moyen" if al.random() < 0.5 else "petit"))
    # grillage extérieur : ouvert seulement là où passe une voie ou un bâtiment (les trous d'un bloc tirés au sort ont été retirés le 29/12 : un trou hors
    # portail ne doit pas être un oubli ; les brèches voulues sont celles du mur de béton, plus haut)
    for lm in GRILLE:
        l = cases(lm)
        for i, (x, z) in enumerate(l):
            a, b = x - X0, z - Z0
            if bati[b, a] or marge[b, a]:
                continue
            yg = haut(x, z)                                               # enceinte : trois blocs au moins, mesurés depuis le côté haut d'une pente (enceinte.py, 29/12)
            for k, q in enumerate(ENC.colonne(T, x, z, int(T["h"][z + 2048, x + 2048]) + 1, lambda i, j: not (X0 <= i <= X1 and Z0 <= j <= Z1) or bati[j - Z0, i - X0])):
                if v.dedans(a, yg + k, b) and (k == 0 or v.libre(a, yg + k, b)):
                    v.pose(a, yg + k, b, q)
            pris[b, a] = True
    # place d'armes : béton, liseré, mât sans drapeau, estrade
    zz, xx = np.mgrid[Z0:Z1 + 1, X0:X1 + 1]
    place = (xx >= 1020) & (xx <= 1060) & (zz >= -550) & (zz <= -512) & ~bati & ~marge
    y = int(np.median(h[place]))
    T["h"][c][place], T["n"][c][place] = y, 0
    h[place] = y
    bord = place & ~nd.binary_erosion(place, iterations=1)
    use = nd.gaussian_filter(al.normal(size=h.shape), 2.2)           # dalles usées par taches
    use = place & (use < np.quantile(use[place], 0.06))
    for b, a in np.argwhere(place):
        v.pose(int(a), y - base, int(b), "d:beton_banche" if bord[b, a] else "gravel" if use[b, a] else "d:beton_piste")
    pris |= place
    g = y + 1 - base
    for x in (1030, 1036, 1042, 1048):                              # lignes d'alignement
        for z in range(-546, -520, 3):
            v.pose(x - X0, y - base, z - Z0, "d:marquage_blanc")
    v.boite(1036 - X0, g, -516 - Z0, 1044 - X0, g, -513 - Z0, "d:beton_banche_dalle[type=bottom]")
    v.boite(1040 - X0, g, -548 - Z0, 1040 - X0, g + 9, -548 - Z0, "u:lampadaire_mat")
    v.pose(1040 - X0, g, -549 - Z0, "d:beton_banche")
    v.pose(1041 - X0, g, -548 - Z0, "d:beton_banche")
    # vie de la base : véhicules garés, caisses, sacs de sable, hérissons, filets
    def pose(x, z, nom, face="south"):
        a, b = x - X0, z - Z0
        if v.dedans(a, haut(x, z), b) and v.libre(a, haut(x, z), b) and not bati[b, a]:
            coin(v, a, haut(x, z), b, nom, face)
    for x, z, nm, f in ((990, -600, "t4_caisse_filet", "south"), (1062, -585, "t4_futs", "south"), (1124, -575, "t1_benne", "west"), (1012, -520, "t4_caisse_bois_longue", "east"), (1066, -520, "t5_palette_largage", "south"),
                        (1130, -640, "t4_caisse_munitions_bois", "west"), (992, -520, "t4_jerricans", "east"), (1112, -625, "t5_bidons_eau_onu", "south"), (1060, -480, "t1_bac_roulant", "north"), (994, -630, "t5_caisse_pieces_blinde", "south"),
                        (1128, -462, "t5_caisse_optiques", "north"), (952, -520, "t4_caisses_militaires_renversees", "south")):
        pose(x, z, nm, f)
    for x, z in ((1172, -573), (1176, -576), (1176, -570), (994, -446), (990, -440), (898, -566), (897, -555)):
        if not voie[z - Z0, x - X0]:
            pose(x, z, "u:herisson")
    for cx, cz in ((1006, -566), (1126, -566), (996, -512)):         # postes de sacs aux carrefours
        for dx, dz in ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (0, 1)):
            x, z = cx + dx, cz + dz - 6
            if not marge[z - Z0, x - X0] and not bati[z - Z0, x - X0] and v.libre(x - X0, haut(x, z), z - Z0):
                v.pose(x - X0, haut(x, z), z - Z0, "c:sacs_sable")
    occ[nd.binary_dilation(pris, iterations=1) & np.isin(occ, (0, 3, 8))] = 7
    # rien ne pousse dans l'enceinte hors des touffes d'herbe sèche
    pts, loot = P.vers_points(v, X0, base, Z0)
    return pts, loot


def dessiner():
    from PIL import Image, ImageDraw
    import registre as R
    R.charger(sorted((ILE / "batiments").glob("militaire_*.py")))
    z = np.load(ILE / "terrain/terrain.npz")
    c = (slice(Z0 + 2048, Z1 + 2049), slice(X0 + 2048, X1 + 2049))
    h = z["h"][c].astype(float)
    q = np.clip((h - np.median(h)) * 6, -60, 60)
    im = np.stack([186 + q, 172 + q, 122 + q], -1)
    f = 4
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((h.shape[1] * f, h.shape[0] * f), Image.NEAREST)
    d = ImageDraw.Draw(im)
    P = lambda x, zz: ((x - X0) * f, (zz - Z0) * f)  # noqa: E731
    for v in VOIES:
        d.line([P(a, b) for a, b in v["points"]], fill=(60, 60, 64), width=(11 if v["classe"] != "piste" else 6) * f)
    for l in MUR:
        d.line([P(*k) for k in l], fill=(110, 108, 104), width=3 * f)
    for l in GRILLE:
        d.line([P(*k) for k in l], fill=(60, 100, 60), width=f)
    for nom, g, x, zz, qt, *o in POSES:
        l, _, p = R.TOUS[nom]["taille"]
        if qt % 2:
            l, p = p, l
        d.rectangle((*P(x, zz), *P(x + l, zz + p)), outline=(200, 40, 30), width=3)
        d.text((P(x, zz)[0] + 4, P(x, zz)[1] + 4), "%s %d" % (nom.replace("sentinelle_", "").replace("militaire_", ""), qt), fill=(0, 0, 0))
    s = ILE / "planches/militaire/plan_base_sentinelle.jpg"
    im.save(s, quality=88)
    print(s, im.size)


if __name__ == "__main__":
    dessiner()
