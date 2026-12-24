"""Casse auto : cour de terre battue derrière sa palissade de tôle ; bureau et magasin de pièces à l'entrée, presse et grue au fond, râteliers et allées d'épaves empilées."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [{"classe": "place", "mat": "gravier", "y": 72.0, "points": [[312, 889], [331, 888], [341, 890], [340, 903], [328, 905], [316, 904], [307, 901]]},      # cour d'entrée, à plat
         {"classe": "piste", "mat": "gravier", "pente": .22, "points": [[295.4, 892], [303, 893], [314, 895]]},
         {"classe": "piste", "mat": "gravier", "points": [[334, 899], [336, 911], [330, 922], [319, 927], [309, 922], [306, 911], [312, 899]]},
         {"classe": "piste", "mat": "gravier", "points": [[335, 895], [344, 889], [350, 881], [352, 873]]}]
POSES = [["casse_bureau", 0, 303, 864, 0, {"route": 1}], ["casse_presse", 0, 343, 896, 1, {"route": 1}], ["casse_ratelier", 1, 308, 934, 2, {"route": 1}], ["casse_ratelier", 2, 334, 933, 2, {"route": 1}], ["casse_ratelier", 3, 362, 868, 1, {"route": 1}]]
VUES = [["entree", 291, "+1.7", 893, 265, -4], ["cour", 315, "+1.7", 897, 300, -6], ["grue_haut", 356, "+17", 912, 120, 14], ["magasin", 310.5, 73.6, 879.5, 240, 12], ["allee_epaves", 320, "+1.7", 916, 20, 2], ["vue_haute", 285, "+26", 925, 235, 24]]


def amenager(T, poses):
    from _industrie import Dehors
    d = Dehors(T, 33)
    r = d.r
    # sol : terre battue et cailloux dans la cour, taches d'huile
    fen = (288, 858, 382, 950)
    mat, occ, nap = d.fenetre(*fen), d.fenetre(*fen, "occupe"), d.nappes(*fen, 6.0)
    import numpy as np
    zz, xx = np.mgrid[fen[1]:fen[3] + 1, fen[0]:fen[2] + 1]
    cour = ((xx - 334) / 42.0) ** 4 + ((zz - 903) / 42.0) ** 4 + .10 * nap < 1
    libre = ~np.isin(occ, (1, 2, 4)) & (mat < 40)
    mat[cour & libre] = 2
    mat[cour & libre & (nap > .7)] = 12
    # palissade de tôle, portail ouvert
    d.palissade([(300, 884), (299, 866), (302, 861), (320, 859), (350, 860), (374, 863), (378, 880), (377, 905), (374, 932), (362, 945), (334, 947), (306, 946), (298, 934), (299, 902)], trous=[(376, 906, 2.5), (320, 859, 1.6)])
    # allées d'épaves : rangées, parfois deux l'une sur l'autre
    ep = ("=u:epave_rouge", "=u:epave_bleue", "=u:epave_brulee", "=u:epave_retournee")
    k = 0
    for x0, z0, dx, dz, n in ((312, 906, 5, 0, 4), (312, 912, 5, 0, 4), (312, 917, 5, 0, 3), (340, 924, 6, 0, 4), (372, 888, 0, 5, 8), (330, 866, 5, 0, 5), (344, 870, 0, 5, 3)):
        for i in range(n):
            x, z = x0 + dx * i + int(r.integers(-1, 2)), z0 + dz * i
            t = ep[int(r.integers(4))]
            if d.objet(x, z, t, "s" if dx else "e", pente=1):
                k += 1
                if r.random() < .55:
                    y = d.haut(x, z) + 2
                    d.bloc(x, y, z, ep[int(r.integers(4))][1:] + "[facing=%s]" % ("north" if dx else "west"))
    for x, z, t, f in ((338, 880, "=d:tas_fer[taille=grand]", "s"), (352, 926, "=d:tas_fer[taille=grand]", "s"), (322, 902, "=d:pneu", "s"), (323, 902, "=d:pneu", "s"), (322, 903, "=d:pneu", "s"), (304, 898, "niche_chien", "e"), (330, 884, "l:vehicules_camionnette_rouge", "o"), (358, 892, "l:t2_caisse_outils", "s"),
                       (346, 928, "l:t3_extincteurs", "s"), (314, 930, "l:t4_sac_a_dos", "n"), (364, 936, "l:t4_caisse_genie", "o"), (370, 924, "l:t2_brouette", "s"), (328, 943, "l:t1_pneus", "n"), (356, 868, "=d:tas_fer[taille=moyen]", "s"), (302, 926, "l:t3_sac_carabine", "e"), (340, 912, "moteur_diesel", "s"), (296, 899, "=d:pneu", "s")):
        d.pres(x, z, t, f, 3, pente=1)
    d.lampadaires([(300, 893), (325, 895), (335, 912), (319, 927)], 22, 5.5, 5, .4)
    return d.rendre()
