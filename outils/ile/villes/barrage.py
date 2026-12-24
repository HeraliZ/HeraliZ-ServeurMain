"""Barrage de la gorge : la voûte porte la D10 d'une rive à l'autre ; la gorge en aval est creusée ici (le terrain n'avait qu'une digue de terre), l'usine est au fond, la maison du gardien sur la rive est."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [{"classe": "departementale", "points": [[371.2, -72.6], [374, -76], [378, -79.5], [382, -82]]}, {"classe": "departementale", "points": [[506, -90.5], [511, -89.5], [516, -89]]},
         {"classe": "sentier", "points": [[470, 96], [463, 74], [456, 52], [452, 30], [449, 8], [448, -14], [453, -34], [463, -50], [471, -62]]}]
POSES = [["barrage_voute", 0, 372, -112, 0, {"y": 94, "route": 1, "chevauche": 1}],
         ["barrage_gardien", 0, 463, -306, 3, {}]]
VUES = [["barrage_aval", 478, "+22", -28, 140, 4], ["barrage_pied", 412, "+1.7", -46, 205, -14], ["barrage_crete", 402, 95.8, -92, 250, 2], ["barrage_lac", 470, "+14", -150, 35, 12], ["usine_dedans", 430, 70.7, -70, 262, 2],
        ["gardien", 496, "+1.7", -296, 90, -4], ["vannes", 392, 97, -76, 262, 8]]


def amenager(T, poses):
    from _industrie import Dehors
    from industrie_barrage import CX, CZ, R0, gorge
    import matieres as M
    d = Dehors(T, 5)
    O = 2048
    for Z in range(-112, -33):
        for X in range(376, 517):
            g = gorge(X, Z, (X - CX) ** 2 + (Z - CZ) ** 2 < (R0 - 2) ** 2)
            if g is None or T["occupe"][Z + O, X + O] in (1, 2):
                continue
            j, i = Z + O, X + O
            riv = T["eau"][j, i] > T["h"][j, i] and Z > -60
            if riv or T["h"][j, i] <= g and Z > -58:
                continue
            fond = g <= 69
            if T["h"][j, i] > g or T["eau"][j, i] > T["h"][j, i]:
                T["mat"][j, i] = M.GALETS if fond and (X * 7 + Z * 3) % 11 < 5 or fond and abs(X - 430) < 9 else M.HERBE if fond else M.FALAISE
                T["h"][j, i], T["n"][j, i], T["eau"][j, i] = min(T["h"][j, i], g) if not fond else g, 0, -99
    # canal de fuite : de l'usine à la rivière
    for Z in range(-64, -48):
        for X in range(422, 434 + max(0, (Z + 56) // 3)):
            j, i = Z + O, X + O
            if T["occupe"][j, i] in (0, 3, 8) and T["h"][j, i] >= 64:
                T["h"][j, i], T["n"][j, i], T["eau"][j, i], T["mat"][j, i] = 64, 0, 66, M.GALETS
    for x, z, t, f in ((478, -66, "l:vehicules_camionnette_verte", "s"), (482, -58, "l:t2_caisse_peche", "o"), (440, -50, "=u:epave_retournee", "s"), (404, -52, "l:t4_sac_a_dos", "s"), (468, -52, "l:t3_caisse_securite_civile", "s"),
                       (520, -98, "l:vehicules_pick_up", "s"), (376, -70, "=d:barrage_routier", "o"), (512, -84, "=d:panneau_danger", "s"), (396, -60, "=d:tas_fer[taille=moyen]", "s"), (447, -44, "l:t2_materiel_camping", "s")):
        d.pres(x, z, t, f, 4, pente=1)
    return d.rendre()
