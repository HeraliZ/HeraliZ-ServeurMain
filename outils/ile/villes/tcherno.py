"""Bellerive : la grande ville du sud. Vieille ville sur sa colline autour de l'église et de la mairie, boulevard de la gare bordé d'immeubles, quartier des barres,
hôpital au nord-est, faubourgs de pavillons, boulevard de la mer, plage, grand hôtel et petit port de plaisance ; gare au nord."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "tcherno"
VOIES, POSES = U.lire(ID)


def amenager(T, poses):
    return U.amenager(ID, T, poses)


VUES = [["place_eglise", -392, "+1.7", 1462, 160, -6], ["mairie", -440, "+1.7", 1440, 90, -4], ["grande_rue", -402, "+1.7", 1548, 180, -2], ["rempart", -334, "+1.7", 1450, 160, 0], ["boulevard_gare", -315, "+1.7", 1360, 178, 0],
        ["gare", -341, "+1.7", 1262, 180, 0], ["hopital", -160, "+1.7", 1328, 180, -6], ["barres", -200, "+1.7", 1457, 300, -4], ["supermarche", -104, "+1.7", 1366, 92, 0], ["promenade", -480, "+1.7", 1660, 290, 2],
        ["plage", -520, "+1.7", 1690, 300, -2], ["jetee", -444, "+2", 1745, 180, 2], ["faubourg_ouest", -575, "+1.7", 1500, 150, 0], ["falaises", -200, "+1.7", 1604, 250, 0], ["arbre_tombe", -352, "+1.7", 1546, 270, -12], ["echafaudage", -380, "+1.7", 1359, 185, -14], ["pont_des_tours", -150, "+1.7", 1446, 178, -38], ["toit_de_la_tour", -166, 104, 1424, 270, 6], ["theatre", -470, "+1.7", 1549, 0, -6]]

MAISONS = ["pavillon_sous_sol", "villa_tour", "maison_village_lucarnes", "maison_brique_equerre", "maison_plain_pied", "maison_de_maitre", "maison_colombages"]
BOURG = ["mitoyenne_boutique", "mitoyenne_brique", "mitoyenne_oriel", "mitoyenne_porche", "mitoyenne_redents"]
IMM = ["ville_immeuble_boulangerie", "ville_immeuble_pharmacie", "ville_immeuble_cafe", "ville_immeuble_epicerie", "ville_immeuble_coiffeur", "ville_immeuble_librairie", "ville_immeuble_vetements",
       "ville_immeuble_armurerie", "ville_immeuble_laverie"]


def rues(v):
    n1, d5, d8 = (v.porte(q)[0] for q in ("N1", "D5", "D8"))
    v.rue("bd_gare", "avenue", [(-341, 1240), (-337, 1264), (-323, 1298), (-313, 1334), (-316, 1370), (-306, 1406), (-293, 1442), (-292, 1480), (-303, 1516), (-303, 1552), (-291, 1590), (-286, 1618), (-292, 1642)])
    v.rue("av_ouest", "avenue", [d5, (-598, 1563), (-560, 1548), (-518, 1541), (-476, 1552), (-432, 1561), (-388, 1549), (-346, 1545), ("bd_gare", -303, 1552)], onde=(1.9, 92))
    v.rue("av_est", "avenue", [("bd_gare", -303, 1552), (-262, 1543), (-222, 1523), (-182, 1514), (-144, 1521), (-108, 1508), (-86, 1476), (-84, 1438), (-96, 1398), (-98, 1352), (-107, 1306), d8], onde=(1.8, 88))
    v.rue("route_nord", "avenue", [n1, (-251, 1212), (-243, 1250), (-233, 1290), (-238, 1328), (-260, 1362), (-286, 1386), ("bd_gare", -307, 1402)], onde=(1.9, 84))
    v.rue("bd_mer", "avenue", [("av_ouest", -603, 1565), (-592, 1602), (-562, 1626), (-526, 1637), (-488, 1650), (-450, 1652), (-412, 1662), (-374, 1660), (-344, 1644), (-318, 1637), ("bd_gare", -291, 1640),
                                 (-256, 1650), (-218, 1652), (-178, 1660), (-138, 1648), (-106, 1628), (-82, 1602), (-76, 1570), (-88, 1540), ("av_est", -108, 1510)], onde=(1.9, 90))
    # vieille ville : rempart en ovale, grande rue du nord au sud, rue des halles, ruelles
    v.rue("rempart", "rue", [(-404, 1354), (-362, 1362), (-336, 1394), (-329, 1436), (-343, 1478), (-380, 1503), (-430, 1509), (-478, 1498), (-508, 1462), (-507, 1416), (-478, 1378), (-440, 1358), (-404, 1354)], R=22)
    v.rue("grande_rue", "rue", [("av_ouest", -404, 1554), (-399, 1530), ("rempart", -402, 1507), (-396, 1486), (-398, 1464)], R=14)
    v.rue("rue_gare", "rue", [("rempart", -384, 1356), (-392, 1330), (-384, 1302), (-364, 1276), ("bd_gare", -339, 1254)], R=20)
    v.rue("rue_halles", "rue", [("rempart", -507, 1412), (-480, 1406), (-452, 1414)], R=14)
    v.rue("rue_basse", "rue", [(-378, 1436), (-354, 1441), ("rempart", -330, 1436)], R=14)
    v.rue("rue_descente", "rue", [("rempart", -332, 1410), (-318, 1418), ("bd_gare", -299, 1424)], R=14)
    v.rue("ruelle_nord", "ruelle", [("rempart", -374, 1360), (-374, 1384), (-369, 1404), (-376, 1426)])
    v.rue("rue_plage", "rue", [("av_ouest", -420, 1560), (-426, 1588), (-416, 1620), ("bd_mer", -418, 1660)], R=18)
    # faubourg ouest
    v.rue("rue_vignes", "rue", [("av_ouest", -556, 1547), (-562, 1514), (-580, 1478), (-574, 1436), (-550, 1410), (-528, 1412), ("rempart", -507, 1420)], R=24, onde=(1.5, 80))
    v.rue("rue_moulins", "rue", [("rue_vignes", -580, 1470), (-612, 1456), (-622, 1420), (-604, 1386), (-566, 1374), (-540, 1384), ("rue_vignes", -541, 1410)], R=20)
    v.rue("rue_depot", "rue", [("rempart", -470, 1372), (-480, 1346), (-496, 1318), (-500, 1284), (-474, 1258), (-436, 1250), (-398, 1254), ("rue_gare", -364, 1276)], R=24, onde=(1.5, 90))
    # quartier des barres
    v.rue("allee_parc", "rue", [("bd_gare", -292, 1470), (-258, 1468), (-226, 1450), (-190, 1456), (-156, 1444), (-120, 1450), ("av_est", -84, 1442)], R=22)
    v.rue("rue_tilleuls", "rue", [("route_nord", -252, 1354), (-222, 1372), (-206, 1400), (-214, 1430), ("allee_parc", -224, 1451)], R=20)
    v.rue("rue_hopital", "rue", [("route_nord", -235, 1306), (-204, 1322), (-168, 1330), (-132, 1322), ("av_est", -104, 1318)], R=22)
    # plateau du sud-est
    v.rue("rue_falaises", "rue", [("av_est", -250, 1538), (-248, 1570), (-226, 1598), (-190, 1606), (-154, 1594), (-118, 1590), ("bd_mer", -80, 1586)], R=24, onde=(1.5, 80))
    v.rue("rue_mouettes", "rue", [("rue_falaises", -190, 1606), (-184, 1630), ("bd_mer", -190, 1658)], R=14)


def batir(v):
    R = lambda x0, z0, x1, z1: J.reserver(v, J.cases(v, x0=x0, z0=z0, x1=x1, z1=z1))  # noqa: E731
    # ce qui reste libre : gare, plage et promenade, stade, parkings
    R(-436, 1190, -262, 1246)
    R(-506, 1364, -418, 1413)
    J.reserver(v, J.cases(v, [(-660, 1610), (-590, 1616), (-560, 1640), (-486, 1662), (-410, 1674), (-370, 1672), (-340, 1656), (-318, 1648), (-256, 1662), (-178, 1672), (-130, 1660), (-60, 1610), (0, 1600), (0, 1760), (-660, 1760)]))
    R(-131, 1343, -106, 1400)
    # vieille ville
    v.poser("ville_eglise", -414, 1370, 0, style="public")
    v.poser("ville_mairie", -491, 1421, 3, style="public")
    v.poser("urbain_monument", -426, 1434, 0, style="rien", verifier=False, route=1)
    v.poser("urbain_kiosque", -474, 1384, 0, style="rien", verifier=False)
    v.poser("urbain_refugies", -446, 1378, 0, style="rien", verifier=False)
    v.poser("urbain_presse", -381, 1244, 3, style="rien", verifier=False, route=1)      # sur la place pavée, devant la gare (le bâtiment de la gare tient jusqu'à z 1236)
    v.poser("urbain_sanisette", -309, 1244, 1, style="rien", verifier=False, route=1)
    v.poser("urbain_presse", -384, 1450, 0, graine=1, style="rien", verifier=False, route=1)
    # deux immeubles reliés par un platane tombé en travers de l'avenue
    r = v.rues["av_ouest"]
    v.poser("urbain_arbre_pont", -341, round(float(r.P[int(r.pres(-329, 1546) * 2)][1]) - 43.5), 0, graine=1, style="rien", verifier=False, route=1)
    v.poser("petit_poste_secours", -512, 1676, 0, graine=3, style="rien", verifier=False)          # sur la plage, face à l'hôtel
    # grands bâtiments
    v.sur("ville_hopital", "rue_hopital", (-160, 1329), "g", retrait=9, style="public")
    v.sur("ville_pompiers", "route_nord", (-242, 1256), "g", retrait=4, style="public")
    v.sur("ville_commissariat", "bd_gare", (-314, 1340), "g", retrait=3, style="public", o_salle="verte")
    v.sur("ville_ecole", "rue_depot", (-440, 1250), "d", retrait=3, style="public")
    v.sur("ville_bureaux", "bd_gare", (-330, 1278), "g", retrait=2, style="public")
    v.sur("ville_hotel", "bd_mer", (-362, 1658), "g", retrait=5, style="public")
    v.sur("ville_marche_couvert", "av_ouest", (-368, 1547), "d", retrait=4, style="public")
    v.poser("ville_supermarche", -178, 1346, 3, style="commerce")
    v.sur("ville_station_service", "av_est", (-104, 1286), "d", retrait=1, style="commerce")
    v.sur("ville_garage", "av_ouest", (-588, 1558), "g", retrait=2, style="commerce")
    v.poser("entrepot_brique", -472, 1214, 0, style="industrie")
    v.sur("urbain_garage", "rue_depot", (-480, 1262), "g", retrait=3, style="industrie") if False else None
    v.sur("ville_theatre", "av_ouest", (-470, 1553), "d", retrait=4, style="public")
    v.sur("ville_banque", "bd_gare", (-291, 1594), "g", retrait=1, style="public")
    v.poser("ville_stade", -590, 1283, 0, style="commerce")
    # barres et tours
    R(-141, 1461, -97, 1498)
    for d, c in (((-254, 1468), "d"), ((-178, 1452), "d")):
        v.sur("ville_barre", "allee_parc", d, c, retrait=5, style="barre")
    tours = [v.poser("ville_tour", -188, 1407, 0, graine=4, style="barre"), v.poser("ville_tour", -141, 1408, 0, graine=5, style="barre")]      # à 47 blocs l'une de l'autre : la passerelle des toits en dépend
    v.tours = tours
    v.sur("ville_barre", "rue_tilleuls", (-240, 1362), "g", retrait=5, style="barre") if False else None
    J.angles(v, lieux=[(-303, 1552), (-307, 1402), (-420, 1560), (-108, 1510), (-291, 1640), (-292, 1470), (-404, 1554)], maxi=7)
    v.sur("ville_cabinet_medical", "rue_hopital", (-196, 1324), "d", retrait=2, style="public")
    # scènes de route : barrage de police à l'entrée nord, bus en travers, accident
    J.sur_route(v, "petit_barrage", "route_nord", 82)
    J.sur_route(v, "petit_bus_travers", "av_est", (-90, 1420))
    J.sur_route(v, "petit_accident", "bd_mer", (-228, 1652))
    J.sur_route(v, "petit_barrage", "av_ouest", 22)
    # boulevard de la gare et avenue : immeubles mitoyens, avec quelques maisons de ville
    M = dict(style="mitoyen", ecart=0, retrait=1, degats=.2, arriere=2)
    J.rangee(v, "bd_gare", "d", 34, 150, IMM, **M)
    J.rangee(v, "bd_gare", "d", 164, 292, IMM + BOURG[:2], **M)
    J.rangee(v, "bd_gare", "g", 60, 150, IMM, **M)
    J.rangee(v, "bd_gare", "g", 172, 222, IMM, **M)
    J.rangee(v, "bd_gare", "g", 236, 300, IMM, **M)
    J.rangee(v, "bd_gare", "d", 318, 396, IMM, **M)
    J.rangee(v, "av_ouest", "g", 150, 322, IMM + BOURG, **M)
    J.rangee(v, "av_ouest", "d", 214, 325, IMM, **M)
    J.rangee(v, "av_est", "d", 10, 48, IMM, **M)
    # vieille ville : rangées de maisons étroites le long du rempart, des deux côtés, avec des trous
    vieux = BOURG + ["maison_colombages", "bourg_etroite", "bourg_echoppe", "bourg_passage"]
    J.rangee(v, "rempart", "d", 6, 100, vieux, **M)
    J.rangee(v, "rempart", "d", 116, 236, vieux + IMM[2:3], **M)
    J.rangee(v, "rempart", "d", 262, 330, vieux, **M)
    J.rangee(v, "rempart", "g", 64, 150, vieux, **M)
    J.rangee(v, "rempart", "g", 250, 330, vieux + ["maison_de_maitre"], **M)
    J.rangee(v, "grande_rue", "g", 8, 40, vieux, **M)
    J.rangee(v, "grande_rue", "d", 8, 40, vieux, **M)
    J.rangee(v, "rue_gare", "g", 12, 110, BOURG + IMM[:4], **M)
    J.rangee(v, "rue_gare", "d", 12, 60, BOURG, **M)
    # petit port de plaisance : jetée, feu, voiliers
    for k in range(4):
        v.poser("jetee_module", -452, 1690 + 16 * k, 1, graine=k, style="rien", verifier=False, y=65)
    v.poser("feu_jetee", -450, 1754, 0, style="rien", verifier=False, y=65, o_couleur="rouge")
    v.poser("voilier", -474, 1716, 0, style="rien", verifier=False, y=62)
    v.poser("voilier", -436, 1732, 2, graine=1, style="rien", verifier=False, y=62)
    # là où une rangée n'a pas tenu : une maison avec son jardin
    for r, n in (("rempart", 6), ("rue_gare", 3), ("rue_plage", 3), ("grande_rue", 2)):
        for c in ("g", "d"):
            v.remplir(r, c, 8, -8, ["maison_colombages", "maison_village_lucarnes", "maison_de_maitre", "ferme_maison_seule", "villa_tour"], "village", limite=n, ecart=(3, 7), retrait=(1, 3))
    # bord de mer
    J.rangee(v, "bd_mer", "g", 150, 330, IMM + ["villa_tour", "maison_de_maitre"], style="mitoyen", ecart=(0, 5), retrait=(2, 3))
    J.rangee(v, "rue_plage", "g", 14, 92, BOURG, **M)
    J.rangee(v, "rue_plage", "d", 14, 92, BOURG + ["pecheur_haute"], **M)
    # faubourgs
    P = dict(style="pavillon", ecart=(6, 10), retrait=(2, 4))
    for r, n in (("rue_vignes", 9), ("rue_moulins", 8), ("rue_depot", 7), ("rue_falaises", 8), ("rue_mouettes", 3), ("route_nord", 5), ("rue_hopital", 4), ("av_est", 7), ("bd_mer", 9), ("av_ouest", 6), ("rue_tilleuls", 3)):
        for c in ("g", "d"):
            v.remplir(r, c, 8, -6, MAISONS[:6], limite=n, **P)


def decors(v):
    J.parking(v, -131, 1343, -107, 1400, "z", entrees=(22,))
    # jardin de la mairie, contre l'église
    J.parc(v, [(-502, 1420), (-506, 1408), (-478, 1372), (-440, 1352), (-404, 1350), (-404, 1420), (-456, 1414)], allees=[[(-470, 1398), (-452, 1386), (-436, 1392), (-420, 1412)], [(-452, 1386), (-440, 1372), (-424, 1364)]], bancs=7)
    # pied des barres : jeux et pelouse
    J.parc(v, J.cases(v, x0=-141, z0=1461, x1=-97, z1=1498), allees=[[(-140, 1470), (-120, 1482), (-100, 1474)]], bancs=4, massifs=1, arbres=.007)
    # bord de mer
    J.promenade(v, "bd_mer", "d", 40, 330, 7, descentes=(70, 118, 166, 214, 262))
    # falaises : pelouse, pins, sentier au bord du vide
    J.parc(v, [(-326, 1652), (-300, 1652), (-256, 1662), (-218, 1664), (-178, 1672), (-136, 1660), (-104, 1640), (-70, 1612), (-40, 1626), (-100, 1672), (-160, 1690), (-240, 1682), (-300, 1666)],
           allees=[[(-318, 1654), (-280, 1660), (-240, 1670), (-200, 1674), (-160, 1674), (-124, 1662), (-92, 1642)]], fams=(("pin", (0, 1, 2, 3)), ("pin", (1, 2)), ("chene", (0, 1))), arbres=.006, massifs=0, bancs=9, lampes=3, herbe="herbe_haute")
    J.plage(v, [(-660, 1610), (-560, 1640), (-400, 1668), (-330, 1680), (-330, 1740), (-660, 1740)], n=34, rangs=4)


def dessiner():
    global J
    import _jardins as J
    import _ouest as W
    v = U.Ville(ID, marge=60, graine=21)
    rues(v)
    v.place("place_eglise", [(-456, 1412), (-416, 1419), (-378, 1420), (-370, 1450), (-388, 1468), (-436, 1468), (-456, 1462)], "paves")
    v.place("place_gare", [(-383, 1238), (-299, 1238), (-299, 1250), (-306, 1256), (-376, 1256), (-383, 1250)], "paves")      # la place peinte par l'équipe des gares, devant le bâtiment
    v.tracer()
    batir(v)
    J.annexes(v)
    W.hauteurs(v)
    J.au_ras(v)
    J.annexes_au_sec(v)
    W.garages_accessibles(v, J)
    J.teindre(v)
    J.colorer(v, 8, tons=("bleu", "sauge", "terre"))                                                     # une façade sur huit, teintes passées, jamais deux voisines
    J.abimer(v, .25)
    v.parcelles()
    J.eviter_voisins(v)
    decors(v)
    J.tout_amenager(v)
    J.pentes_au_naturel(v)
    J.fleurir_facades(v)
    W.details(v, J, 28)
    import numpy as np
    zz, xx = np.mgrid[0:v.H, 0:v.W]
    J.place_vivante(v, "place_gare", masque=(v.zv == 7) & (zz + v.z0 > 1237) & (zz + v.z0 < 1262) & (xx + v.x0 > -396) & (xx + v.x0 < -290), rue=True, arbres=9, bancs=9, etals=0, jardinieres=8, lampes=6, voitures=3, bus=3, bagages=16)
    J.place_vivante(v, "place_eglise", arbres=8, bancs=8, etals=4, jardinieres=8, lampes=6, voitures=1)
    for b in v.b:
        if b["nom"] == "ville_hopital":
            J.cour_hopital(v, b)
    v.cloturer(lambda b: b.get("clot"))
    W.allees(v)
    J.poteaux(v)
    J.breches(v)
    for b in v.b:
        if "cafe" in b["nom"] or "boulangerie" in b["nom"] or b["nom"] == "ville_hotel":
            J.terrasse(v, b, n=7)
    J.pignons(v)
    J.lampadaires(v)
    J.signalisation(v)
    J.trottoirs(v)
    J.garees(v)
    J.scenes_de_rue(v, 16)
    J.vie_de_rue(v)
    J.grand_objet(v, "kiosque_journaux", -322, 1249, "south", rayon=16, zones=(7,), masque=(zz + v.z0 > 1238) & ~v.vo.pont)
    J.grand_objet(v, "kiosque_journaux", -386, 1432, "south", rayon=18, zones=(7,))
    J.affiches(v, [("av_ouest", 30, "d"), ("av_est", -34, "d"), ("route_nord", 30, "g"), ("bd_mer", -60, "g"), ("rue_depot", 90, "d")])
    for x, z, f in ((-446, 1390, "south"), (-428, 1396, "east"), (-122, 1476, "south"), (-240, 1672, "north"), (-128, 1664, "south")):
        J.grand_objet(v, "table_pique_nique", x, z, f, rayon=14, zones=(0, 7), devant=1)
    J.grand_objet(v, "t2_caravane_abandonnee", -476, 1316, "east", rayon=34, genre="c", lot=True, devant=1)
    J.arbres_modeles(v)
    J.retirer_voisins(v)
    J.degager_vues(v, VUES)
    a, b = v.tours                                                      # passerelle de planches et de lianes, de toit à toit, à trente-six blocs du sol
    monte = b["opts"]["y"] - a["opts"]["y"]
    if abs(monte) <= 2 and b["x"] - a["x"] == 47:
        v.poser("urbain_pont_tours", a["x"] + 28, a["z"] + 14, 0, style="rien", verifier=False, route=1, chevauche=True, y=a["opts"]["y"] + 31, o_monte=monte)
    else:
        v.avis.append("passerelle des tours : toits trop décalés (%d)" % monte)
    v.sauver()
    return v


if __name__ == "__main__":
    import time
    t = time.time()
    v = dessiner()
    print("%.1f s" % (time.time() - t), sum(b.get("parent") is None for b in v.b), "bâtiments", len(v.b), "avec annexes", [(r.nom, round(r.L), "droit", r.droit()) for r in v.rues.values() if r.droit() > 56])
    print("\n".join(v.avis))
    print(v.image(str(U.ILE / "planches/villes/tcherno_plan.jpg"), 2, noms="noms" in sys.argv))
