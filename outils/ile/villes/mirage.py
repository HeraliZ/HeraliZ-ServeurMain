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


def dessiner():
    v = U.Ville(ID, marge=60, graine=5)
    n7, d1, p1 = ((v.porte(q) or [None])[0] for q in ("N7", "D1", "P1"))
    n7, d1, p1 = n7 or (1052, 316), d1 or (1135, 460), p1 or (1163, 19)
    # ------------------------------------------------------------------ voies
    med = dict(mat="medina")
    v.rue("avenue_oasis", "avenue", [n7, (1074, 307), (1098, 298), (1128, 291), (1156, 284), (1178, 279)])
    v.rue("grande_rue", "rue", [(1176, 279), (1200, 279), (1224, 276), (1248, 272), (1272, 269)], **med)
    v.rue("rue_gare", "rue", [(1000, 262), (1022, 280), (1040, 300), n7], mat="use")
    v.rue("rue_fort", "rue", [(1322, 284), (1340, 298), (1362, 318), (1386, 344), (1410, 372), (1430, 400), (1444, 420), (1460, 430)], **med)
    v.rue("rue_sud", "rue", [d1, (1158, 440), (1190, 426), (1226, 414), (1258, 398), (1284, 372), (1296, 340), (1298, 312), (1300, 290)], mat="use")
    v.rue("route_nord", "rue", [p1, (1178, 52), (1200, 84), (1230, 104), (1254, 126), (1264, 156), (1266, 182)], mat="sable")
    v.rue("rue_souk", "ruelle", [(1266, 178), (1265, 204), (1266, 230), (1264, 252), (1266, 268)], **med)
    v.rue("rue_palais", "rue", [(1330, 262), (1342, 246), (1342, 224), (1352, 212), (1376, 214), (1400, 218), (1424, 224), (1446, 236), (1462, 256)], **med)
    v.rue("rue_jardins", "ruelle", [("rue_palais", 1424, 224), (1420, 250), (1412, 276), (1404, 300), (1392, 322), ("rue_fort", 1386, 344)], **med)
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
    v.poser("desert_medina_sud", 1226, 308, 0, 0, style="rien", y=71)
    v.poser("desert_medina_nord", 1340, 160, 0, 0, style="rien", y=69)
    # rangées de maisons étroites sur la Grande Rue
    for k in range(6):
        v.poser("desert_maison_medina", 1200 + 9 * k, 250 - (k > 3), 0, k, style="rien", verifier=False, y=72 if k < 3 else 71, chevauche=True, **({"degats": 1} if k == 4 else {}))
    for k in range(6):
        v.poser("desert_maison_medina", 1206 + 9 * k, 285 - (k > 2) - (k > 4), 2, k + 6, style="rien", verifier=False, y=71 if k < 4 else 70, chevauche=True, **({"degats": 2} if k == 1 else {}))
    v.poser("desert_maison_potier", 1269, 183, 1, 0, style="rien", verifier=False, y=70)
    v.poser("desert_maison_patio", 1308, 226, 3, 1, style="rien", verifier=False, y=70)
    v.poser("desert_maison_medina", 1311, 184, 0, 3, style="rien", verifier=False, y=70, chevauche=True)
    v.poser("desert_maison_medina", 1320, 184, 0, 14, style="rien", verifier=False, y=70, chevauche=True)
    # ------------------------------------------------------------------ palais, belles demeures
    v.poser("desert_palais", 1352, 230, 1, 0, style="rien", y=68)
    v.poser("desert_maison_riche", 1396, 176, 0, 0, style="rien", y=67)
    v.poser("desert_maison_riche", 1430, 246, 1, 1, style="rien", y=66)
    v.poser("desert_maison_patio", 1432, 186, 0, 2, style="rien", y=66)
    # ------------------------------------------------------------------ porte de l'ouest, remparts, fort
    v.poser("desert_porte_ville", 1184, 265, 1, 0, style="rien", verifier=False, y=70, route=1)
    _rempart(v, ["m", "m", "r", "t", "m", "m", "r", "t"], 1188, 265, "n", 70)
    _rempart(v, ["m", "r", "m", "t", "r"], 1188, 293, "s", 70)
    _rempart(v, ["m", "r", ".", "m", "r"], 1199, 176, "e", 72)
    v.poser("desert_fort", 1460, 394, 1, 0, style="rien", verifier=False, y=79)
    # ------------------------------------------------------------------ hors les murs : caravansérail, fermes de l'oasis, quartier du sud
    v.poser("desert_caravanserail", 1204, 114, 0, 0, style="rien", y=74)
    v.poser("desert_ferme_oasis", 1128, 318, 0, 0, style="rien", y=68)
    v.poser("desert_ferme_oasis", 1138, 214, 2, 1, style="rien", y=70, degats=1)
    v.poser("desert_maison_potier", 1246, 420, 2, 1, style="rien", y=71)
    v.poser("desert_maison_patio", 1196, 386, 0, 4, style="rien", y=72)
    v.poser("desert_maison_patio", 1206, 438, 2, 5, style="rien", y=71, degats=2)
    v.parcelles()
    return v


def amenager(T, poses):
    return U.amenager(ID, T, poses)


if __name__ == "__main__":
    v = dessiner()
    for a in v.avis:
        print("  -", a)
    v.sauver()
    f = str(U.ILE / "planches/desert/mirage_plan.jpg")
    print(f, v.image(f, 2, cadre=(1040, 0, 1560, 500)))
