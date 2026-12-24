"""Barrage de la gorge : la voûte porte la D10 d'une rive à l'autre ; la gorge en aval est creusée ici (le terrain n'avait qu'une digue de terre), l'usine est au fond, la maison du gardien sur la rive est."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [{"classe": "departementale", "points": [[371.2, -72.6], [374, -76], [378, -79.5], [382, -82]]}, {"classe": "departementale", "points": [[506, -90.5], [511, -89.5], [516, -89]]},
         {"classe": "sentier", "points": [[486, 92], [479, 72], [469, 52], [463, 30], [459, 8], [457, -14], [460, -34], [467, -50], [472, -62]]}]
POSES = [["barrage_voute", 0, 372, -112, 0, {"y": 94, "route": 1, "chevauche": 1}],
         ["barrage_gardien", 0, 463, -306, 3, {}]]
VUES = [["barrage_aval", 478, "+22", -28, 140, 4], ["barrage_pied", 412, "+1.7", -46, 205, -14], ["barrage_crete", 412, 97.2, -97, 262, 6], ["barrage_lac", 470, "+14", -150, 35, 12], ["usine_dedans", 432.5, 70.6, -67.5, 250, 0], ["salle_commande", 424.5, 75.6, -67.5, 150, 4],
        ["gardien", 499, "+5", -292, 82, 8], ["vannes", 398, 91, -74, 235, -6], ["galerie", 445.5, 82.2, -96, 90, 4], ["tour_escalier", 457.5, 98.6, -100.5, 90, 30]]


def amenager(T, poses):
    import numpy as np
    from _industrie import Dehors
    from industrie_barrage import CX, CZ, R0, gorge
    import matieres as M
    d = Dehors(T, 5)
    O = 2048
    X0, Z0, X1, Z1 = 370, -112, 522, 4
    nap, fin = d.nappes(X0, Z0, X1, Z1, 7.0, 8), d.nappes(X0, Z0, X1, Z1, 2.2, 9)
    for Z in range(Z0, Z1):
        for X in range(376, 517):
            if Z <= -34:
                g = gorge(X, Z, (X - CX) ** 2 + (Z - CZ) ** 2 < (R0 - 2) ** 2)
            else:                                                     # au sud, la gorge remonte en pente vers le terrain d'avant : pas de marche
                g = gorge(X, -34, True) + (Z + 34) * .62 + 1.2 * fin[Z - Z0, X - X0]
            sentier = T["occupe"][Z + O, X + O] in (1, 2) and 440 <= X <= 492 and Z > -74      # notre sentier descend avec le terrain
            if g is None or T["occupe"][Z + O, X + O] in (1, 2) and not sentier:
                continue
            j, i = Z + O, X + O
            if sentier:
                if T["h"][j, i] > g:
                    T["h"][j, i], T["n"][j, i] = int(g), 0
                continue
            if T["eau"][j, i] > T["h"][j, i] and Z > -60 or T["h"][j, i] <= g and Z > -58:
                continue
            if T["h"][j, i] > g or T["eau"][j, i] > T["h"][j, i]:
                fond, n = g <= 69, nap[Z - Z0, X - X0]
                T["mat"][j, i] = M.GALETS if fond and (abs(X - 430) < 8 + 4 * n or n > 1.1) else M.HERBE if fond else M.FALAISE if n < .9 else M.ROCHE_BRUNE
                T["h"][j, i], T["n"][j, i], T["eau"][j, i] = int(g), 0, -99
    # canal de fuite : de l'usine à la rivière
    for Z in range(-64, -48):
        for X in range(422, 434 + max(0, (Z + 56) // 3)):
            j, i = Z + O, X + O
            if T["occupe"][j, i] in (0, 3, 8) and T["h"][j, i] >= 64:
                T["h"][j, i], T["n"][j, i], T["eau"][j, i], T["mat"][j, i] = 64, 0, 66, M.GALETS
    # pentes raides laissées par le terrain d'origine : de la roche par nappes, pas des marches d'herbe à flanc de terre
    h = d.fenetre(X0, Z0, X1, Z1, "h").astype(int)
    mat, occ, eau = d.fenetre(X0, Z0, X1, Z1), d.fenetre(X0, Z0, X1, Z1, "occupe"), d.fenetre(X0, Z0, X1, Z1, "eau")
    raide = np.zeros(h.shape, int)
    for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        raide = np.maximum(raide, np.abs(h - np.roll(np.roll(h, a, 1), b, 0)))
    m = (raide >= 2) & (mat < 17) & np.isin(occ, (0, 3, 8, 9)) & (eau < h) & (raide + .9 * nap > 1.6)
    mat[m] = np.where(nap[m] < .6, M.ROCHE, M.ROCHE_BRUNE)
    for x, z, t, f in ((478, -66, "l:vehicules_camionnette_verte", "s"), (482, -58, "l:t2_caisse_peche", "o"), (440, -50, "=u:epave_retournee", "s"), (404, -52, "l:t4_sac_a_dos", "s"), (468, -52, "l:t3_caisse_securite_civile", "s"),
                       (520, -98, "l:vehicules_pick_up", "s"), (376, -70, "=d:barrage_routier", "o"), (512, -84, "=d:panneau_danger", "s"), (396, -60, "=d:tas_fer[taille=moyen]", "s"), (447, -44, "l:t2_materiel_camping", "s")):
        d.pres(x, z, t, f, 4, pente=1)
    return d.rendre()
