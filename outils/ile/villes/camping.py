"""Camping du lac : l'allée descend du portail ouest jusqu'à la plage ; emplacements, chalets, plateau panoramique, camp barricadé dans le creux près de la porte est."""
import math
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

PIEU = "d:poutre_pente_bois[bout=non,facing=east,pente=droite,waterlogged=%s]"
EAU = 70                                                              # surface du lac
ALLEE = [[-101.8, 949.8], [-107, 941], [-111, 926], [-112, 910], [-110, 895], [-103, 881], [-93, 871], [-80, 866], [-65, 863.5], [-50, 863], [-35, 863.5], [-22, 866], [-13, 870]]
COL = [[-107, 941], [-95, 941], [-82, 943], [-68, 947], [-54, 951], [-40, 955], [-29, 956], [-19.0, 953.7]]
HAUT = [[-89, 869], [-84, 879], [-77, 889], [-67, 898], [-57, 902.5], [-47, 903.5]]
VOIES = [{"classe": "chemin", "mat": "gravier", "points": ALLEE}, {"classe": "chemin", "mat": "gravier", "pente": .18, "points": COL}, {"classe": "sentier", "points": HAUT}]
POSES = [
    ["camping_accueil", 0, -134, 918, 3, {}],
    ["camping_sanitaires", 0, -132, 888, 3, {}],
    ["camping_epicerie", 0, -133, 857, 3, {}],
    ["camping_jeux", 0, -95, 842, 0, {}],
    ["camping_vigie", 0, -46, 849, 0, {}],
    ["camping_chalet", 0, -72, 868, 2, {"genre": 0}],
    ["camping_chalet", 1, -54, 868, 2, {"genre": 1, "degats": 1}],
    ["camping_refuge", 0, -16, 920, 0, {}],
    # vallon, à l'est de l'allée
    ["camping_emplacement", 0, -105, 926, 1, {"genre": 2}], ["camping_emplacement", 1, -106, 912, 1, {"genre": 0}], ["camping_emplacement", 2, -106, 898, 1, {"genre": 7}], ["camping_emplacement", 3, -100, 884, 1, {"genre": 4}],
    # bord du lac
    ["camping_emplacement", 4, -72, 848, 0, {"genre": 8}], ["camping_emplacement", 5, -59, 848, 0, {"genre": 3}], ["camping_emplacement", 6, -28, 850, 0, {"genre": 0}],
    # au-dessus du chemin de la plage
    ["camping_emplacement", 7, -37, 868, 2, {"genre": 1}], ["camping_emplacement", 8, -23, 875, 2, {"genre": 6}],
    # plateau panoramique
    ["camping_emplacement", 9, -70, 903, 3, {"genre": 1}], ["camping_emplacement", 10, -59, 888, 0, {"genre": 5}], ["camping_emplacement", 11, -45, 889, 0, {"genre": 4}], ["camping_emplacement", 12, -32, 890, 0, {"genre": 3}],
    ["camping_emplacement", 13, -52, 907, 2, {"genre": 7}],
    ["camping_emplacement", 14, -40, 902, 2, {"genre": 0}], ["camping_emplacement", 15, -9, 876, 2, {"genre": 2}], ["camping_emplacement", 16, -107, 848, 0, {"genre": 1}],
]
VUES = [["arrivee", -102, "+1.7", 946, 128, -4], ["allee", -109, "+1.7", 905, 160, -2], ["plage", -58, "+1.7", 862, 215, -2], ["ponton", -33.5, 73.2, 836, 0, 4], ["lac", -30, "+16", 838, 45, 16],
        ["plateau", -47, "+1.7", 905, 60, -2], ["refuge", 1, "+1.7", 954, 180, -4], ["vue_haute", -50, "+36", 960, 170, 24]]


def ponton(d):
    """Ponton de planches sur pieux, bout en T, barques et pédalos amarrés."""
    from _industrie import B
    T, x0 = d.T, -34
    bord = next(z for z in range(860, 820, -1) if T["eau"][z + 2048, x0 + 2048] > T["h"][z + 2048, x0 + 2048])
    fin = bord - 21
    cases = [(x, z) for z in range(fin, bord + 3) for x in (x0, x0 + 1, x0 + 2)] + [(x, z) for z in (fin, fin + 1, fin + 2) for x in range(x0 - 6, x0 + 9)]
    manque = {(x0, bord - 7), (x0 + 1, bord - 7), (x0 + 7, fin + 1)}
    for x, z in cases:
        if (x, z) in manque:
            continue
        sec = T["eau"][z + 2048, x + 2048] <= T["h"][z + 2048, x + 2048]
        if sec and int(T["h"][z + 2048, x + 2048]) >= EAU + 1:
            continue
        d.bloc(x, EAU + 1, z, "spruce_slab[type=bottom]"), d.pris.add((x, z))
    for z in range(fin, bord, 4):
        for x in (x0 - 1, x0 + 3):
            for y in range(int(T["h"][z + 2048, x + 2048]) + 1, EAU + 3):
                d.bloc(x, y, z, PIEU % ("true" if y <= EAU else "false"))
    for x in range(x0 - 7, x0 + 11, 4):
        for y in range(int(T["h"][fin - 1 + 2048, x + 2048]) + 1, EAU + 3):
            d.bloc(x, y, fin - 1, PIEU % ("true" if y <= EAU else "false"))
    return x0, bord, fin


def sur_l_eau(d, x, z, txt, face, y=EAU + 1):
    """Bateau posé sur l'eau : toute sa place doit être de l'eau libre."""
    import numpy as np
    from _industrie import Volume, objet
    v = Volume(17, 8, 17)
    objet(v, 8, 1, 8, txt, {"n": "north", "s": "south", "e": "east", "o": "west"}[face])
    c = [(int(a) - 8, int(b) - 1, int(k) - 8, int(v.a[b, k, a])) for b, k, a in np.argwhere(v.a > 0)]
    if v.avis or not c or any((x + a, z + k) in d.pris or d.T["eau"][z + k + 2048, x + a + 2048] <= d.T["h"][z + k + 2048, x + a + 2048] for a, b, k, e in c):
        return False
    for a, b, k, e in c:
        d.bloc(x + a, y + b, z + k, e), d.pris.add((x + a, z + k))
    d.loot += [[x + a - 8, y + b - 1, z + k - 8, n] for a, b, k, n in v.loot]
    return True


def pedalo(d, x, z, vers=1, retourne=False):
    """Pédalo blanc : deux flotteurs, plancher, deux sièges, capot de roue."""
    q = lambda a, b: (x + a, z + b * vers)  # noqa: E731
    c = [q(a, b) for a in range(3) for b in range(4)]
    if any(t in d.pris for t in c):
        return
    y = max(EAU + 1, max(d.haut(*t) for t in c)) if any(d.T["eau"][t[1] + 2048, t[0] + 2048] <= d.T["h"][t[1] + 2048, t[0] + 2048] for t in c) else EAU + 1
    f = "south" if vers > 0 else "north"
    for a in range(3):
        for b in range(4):
            e = "d:neige_dalle[type=bottom]"
            if b == 2 and a != 1:
                e = "d:neige_escalier[facing=%s,half=bottom,shape=straight]" % f
            elif b == 3 and a == 1:
                e = "d:beton_peint_bleu"
            elif b == 0 and a == 1:
                continue
            d.bloc(*(q(a, b)[0], y, q(a, b)[1]), e)
    d.pris |= set(c)


def planter(d, x, z, espece, forme=None):
    import _arbres3d as A3
    F = A3.FICHES[espece]
    f = int(d.r.integers(len(F))) if forme is None else forme
    l = A3.blocs(espece, f, int(d.r.integers(4)))
    if not all(d.libre(x + a, z + c, (0, 3, 8)) for a, b, c, _ in l[:F[f]["troncs"]] if b == 0) or any(math.hypot(x - a, z - b) < 5 for a, b in d.arbres):
        return False
    y = d.haut(x, z)
    for a, b, c, e in l:
        p = (x + a, y + b, z + c)
        if p in d.pts or p[1] < d.haut(p[0], p[2]) or d.occ(p[0], p[2]) == 9 and b < 9:
            continue
        d.bloc(*p, e)
    d.pris.add((x, z)), d.arbres.append((x, z))
    d.T["occupe"][z + 2048, x + 2048] = 7
    return True


def amenager(T, poses):
    import numpy as np
    from _industrie import Dehors
    d = Dehors(T, 23)
    d.arbres = []
    # plage : bande de sable le long de l'eau, plus large devant le ponton
    from scipy import ndimage as nd
    fen = (-84, 826, 2, 872)
    h, e, occ, mat = (d.fenetre(*fen, k) for k in ("h", "eau", "occupe", "mat"))
    loin = nd.distance_transform_edt(e <= h)
    xs = np.arange(fen[0], fen[2] + 1)[None, :]
    bouts = np.clip(np.minimum(xs + 82, 4 - xs) / 14.0, 0, 1)                                                       # la plage s'amincit à ses deux bouts
    large = (6.0 + 3.0 * np.exp(-((xs + 38) / 20.0) ** 2) + 1.2 * np.sin(xs * .35)) * bouts
    mat[(e <= h) & (loin <= large) & np.isin(occ, (0, 3, 7, 8, 9)) & (h <= EAU + 3)] = 5
    for q in poses:
        if q["nom"] == "camping_vigie":
            m, w = (d.fenetre(q["x"] - 2, q["z"] - 2, q["x"] + q["l"] + 1, q["z"] + q["p"] + 1, k) for k in ("mat", "occupe"))
            m[np.isin(m, (0, 11)) & ~np.isin(w, (1, 2))] = 5
    d.socles(poses, largeur=1, herbe=0, loin=3, sauf=("camping_emplacement", "camping_jeux", "camping_refuge", "camping_vigie"), nus=())
    # ponton, bateaux, pédalos
    x0, bord, fin = ponton(d)
    for x, z, t, f in ((x0 - 4, fin + 7, "barque_a_flot", "s"), (x0 + 6, fin + 8, "l:t2_barque_a_flot", "s"), (x0 + 8, fin - 5, "barque_a_flot", "e"), (x0 - 12, fin + 14, "l:t2_barque_a_flot", "e"),
                       (x0 + 9, bord - 7, "barque_a_flot", "n"), (x0 - 6, bord - 8, "barque_a_flot", "s")):
        for r in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (2, 0), (-2, 0)):
            if sur_l_eau(d, x + r[0], z + r[1], t, f):
                break
    for x, z, t, f in ((x0 - 10, bord + 3, "barque_retournee", "e"), (x0 + 8, bord + 4, "=d:bouee_sauvetage", "s"), (-60, 846, "transat", "s"), (-55, 846, "parasol", "s"), (-53, 846, "transat", "s"), (-49, 848, "l:t2_glaciere", "s"), (-22, 850, "transat", "s"), (-20, 851, "parasol", "s"),
                       (-66, 846, "l:t2_sac_sport", "s"), (-30, 850, "l:t1_sac_a_main", "s"), (-12, 858, "barque_retournee", "s"), (-16, 862, "l:t2_glaciere", "s")):
        d.pres(x, z, t, f, 6, pente=1)
    d.pres(-52, 852, "barque_retournee", "e", 6, pente=1)            # les pédalos en blocs blancs faisaient brut à côté des barques modelées (24/12)
    # entrée : barrière, panneaux, voitures arrivées chargées et jamais reparties
    d.objet(-114, 914, "barriere_levante_levee", "s", sur=(0, 1, 2, 3, 7, 8), pente=2) or d.pres(-114, 914, "barriere_levante_levee", "s", 3, pente=2)
    for x, z, t, f in ((-104, 937, "panneau_affichage", "o"), (-106, 945, "panneau_direction", "s"), (-114, 944, "l:t1_vehicule_civil_3", "e"), (-122, 946, "l:t1_vehicule_civil_5", "e"), (-116, 951, "l:t1_vehicule_civil_8", "e"), (-126, 951, "vehicules_bus_bleu" if False else "l:t1_vehicule_civil_2", "e"),
                       (-112, 948, "l:t1_valise_ouverte", "s"), (-118, 948, "l:t1_cartons_ecrases", "s"), (-116, 914, "l:t1_boite_lettres_pied", "e"), (-106, 909, "poubelle_ville", "o"), (-99, 878, "l:t1_poubelle_ville", "s"), (-114, 889, "panneau_direction", "e"),
                       (-100, 861, "velo_abandonne", "s"), (-102, 866, "velo_abandonne", "e"), (-96, 866, "table_pique_nique", "s"), (-69, 859, "table_pique_nique", "s"), (-40, 860, "table_pique_nique", "s"), (-16, 873, "table_pique_nique", "s"), (-43, 858, "barbecue", "s"), (-13, 875, "barbecue", "s"),
                       (-76, 862, "banc_parc", "n"), (-34, 859, "banc_parc", "n"), (-20, 869, "banc_parc_casse", "n"), (-83, 870, "corde_linge", "s"), (-115, 905, "corde_linge", "e"), (-90, 901, "corde_linge", "s"), (-86, 905, "l:t2_outils_jardin", "s"), (-60, 902, "table_pique_nique", "s"),
                       (-58, 906, "=campfire[lit=false,facing=south]", "s"), (-56, 907, "chaise_bois", "o"), (-60, 906, "chaise_bois_renversee", "e"), (-28, 906, "banc_parc", "n"), (-22, 902, "l:t2_sac_randonnee", "s"), (-9, 953, "l:t1_vehicule_civil_6", "e"), (-22, 949, "panneau_affichage", "s"),
                       (-3, 951, "=d:barricade[facing=south]", "s"), (4, 951, "=d:barricade[facing=south]", "s"), (12, 953, "l:t1_vehicule_civil_9", "e")):
        d.pres(x, z, t, f, 5, pente=1)
    # trois tombes au bord du plateau, face au lac
    for k, (x, z) in enumerate(((-75, 899), (-75, 904), (-76, 909))):
        if all(d.libre(x + a, z + b) for a in (-1, 0, 1) for b in (0, 1, 2)):
            y = d.haut(x, z)
            for a, q in ((0, 0), (0, 1), (0, 2), (-1, 1), (1, 1)):
                if a == 0 or d.haut(x + a, z) <= y + 1:
                    d.bloc(x + a, y + q, z, "d:poutre_pente_bois[bout=%s,facing=east,pente=%s]" % (("deux", "plate") if a else ("non", "droite")))
            for b in (1, 2):
                d.T["mat"][z + b + 2048, x + 2048] = 2
                d.T["occupe"][z + b + 2048, x + 2048] = 7
            d.pris |= {(x + a, z + b) for a in (-1, 0, 1) for b in (0, 1, 2)}
    d.pres(-73, 902, "l:t2_panier", "s", 3, pente=1)
    # lampadaires de l'allée, peu hauts
    d.lampadaires(d.courbe(ALLEE), 27, 4.6, 4, .4)
    # arbres : saules au bord de l'eau, tilleuls et platanes le long de l'allée, pins sur le plateau
    for l, esp in (([(-78, 850), (-86, 842), (-12, 862), (-3, 868), (-61, 861), (-31, 860)], ("saule", "bouleau")),
                   ([(-117, 940), (-104, 924), (-117, 914), (-104, 909), (-117, 884), (-104, 895), (-101, 886), (-90, 877), (-76, 872), (-56, 867), (-40, 867), (-26, 870), (-10, 876), (-96, 858), (-104, 868), (-88, 862)], ("tilleul", "platane", "chene", "hetre")),
                   ([(-80, 902), (-62, 886), (-47, 886), (-34, 887), (-20, 898), (-22, 890), (-56, 912), (-40, 912), (-30, 910), (-66, 915), (-60, 920), (-78, 915), (-82, 905), (-88, 912), (-84, 924), (-90, 932), (-76, 934), (-64, 936), (-58, 944)], ("pin", "pin", "chene", "bouleau"))):
        for x, z in l:
            for r in ((0, 0), (2, 1), (-2, 1), (1, -2), (-1, 3), (3, -2), (-3, -3)):
                if planter(d, x + r[0], z + r[1], esp[int(d.r.integers(len(esp)))]):
                    break
    return d.rendre()
