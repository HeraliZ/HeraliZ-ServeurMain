"""Port-Margot : port de commerce au fond du golfe. Le quai suit l'anse des pêcheurs, la ville monte derrière en gradins : trois rues en terrasses qui épousent la pente,
une grande rue en lacets, des ruelles raides, maisons de pêcheurs tournées vers le large. Les quais, grues, jetées et bateaux sont dans port_quais.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "port"
VOIES, POSES = U.lire(ID)


def amenager(T, poses):
    return U.amenager(ID, T, poses)


VUES = [["place_du_port", -1338, "+1.7", 560, 160, 0], ["quai_ouest", -1440, "+1.7", 512, 120, 0], ["anse", -1398, "+1.7", 557, 200, 0], ["capitainerie", -1312, "+1.7", 545, 180, -6], ["grande_rue", -1348, "+1.7", 638, 200, 2],
        ["terrasse_haute", -1418, "+1.7", 735, 190, 4], ["vue_du_port", -1330, "+16", 690, 175, 14], ["rue_des_filets", -1440, "+1.7", 595, 95, 0], ["montee", -1420, "+1.7", 650, 180, 4], ["gare", -1170, "+1.7", 650, 270, 0],
        ["plage", -1541, "+1.7", 560, 200, 0], ["entrepots", -1480, "+1.7", 522, 300, 0]]

PECHEURS = ["pecheur_pierre", "pecheur_haute", "mitoyenne_redents", "mitoyenne_boutique", "mitoyenne_brique", "mitoyenne_oriel", "bourg_galerie", "bourg_etroite"]
MAISONS = ["pecheur_pierre", "pecheur_haute", "maison_village_lucarnes", "maison_bois_galerie", "maison_plain_pied", "ferme_maison_seule"]
Y = 65


def dessiner():
    import _jardins as J
    import _ouest as W
    v = U.Ville(ID, marge=50, graine=41)
    n3, n4, d6 = (v.porte(q)[0] for q in ("N3", "N4", "D6"))
    v.rue("quai_commerce", "avenue", [(-1540, 566), (-1522, 540), (-1490, 520), (-1455, 517), (-1424, 526), (-1406, 546), (-1384, 566), (-1356, 565), (-1334, 546), (-1306, 538), (-1280, 548), (-1252, 570), (-1218, 584), n4], R=20)
    v.rue("grande_rue", "rue", [("quai_commerce", -1318, 540), (-1314, 568), (-1330, 600), (-1352, 634), (-1346, 670), (-1318, 698), (-1296, 736), (-1292, 780), (-1274, 815), d6], R=22)
    v.rue("route_haute", "rue", [("grande_rue", -1295, 742), (-1262, 740), (-1228, 752), (-1200, 772), n3], R=24)
    v.rue("rue_filets", "rue", [("quai_commerce", -1534, 556), (-1506, 584), (-1464, 598), (-1424, 590), (-1382, 600), ("grande_rue", -1334, 607), (-1298, 616), (-1258, 612), (-1218, 624), (-1184, 640), (-1168, 660)], R=20, onde=(2.0, 85))
    v.rue("rue_bastions", "rue", [("rue_filets", -1506, 584), (-1514, 620), (-1494, 650), (-1450, 662), (-1406, 652), ("grande_rue", -1350, 660), (-1312, 668), (-1270, 676), (-1228, 668), (-1192, 680), (-1168, 662)], R=20, onde=(2.2, 95))
    v.rue("rue_vigie", "rue", [("grande_rue", -1306, 716), (-1346, 732), (-1390, 722), (-1434, 732), (-1474, 720), (-1496, 690), ("rue_bastions", -1490, 652)], R=20)
    v.rue("montee_chats", "ruelle", [("rue_filets", -1424, 590), (-1430, 620), ("rue_bastions", -1420, 654)])
    v.rue("montee_voiles", "ruelle", [("rue_bastions", -1404, 652), (-1398, 686), ("rue_vigie", -1404, 725)])
    v.rue("montee_sel", "ruelle", [("rue_filets", -1262, 612), (-1256, 642), ("rue_bastions", -1262, 675)])
    v.rue("rue_quai", "ruelle", [("quai_commerce", -1451, 517), (-1466, 543), (-1458, 572), ("rue_filets", -1463, 598)])
    v.rue("rue_gare", "rue", [("rue_filets", -1169, 656), (-1158, 660), (-1148, 660)])
    v.place("place_port", [(-1346, 550), (-1318, 541), (-1318, 575), (-1334, 594), (-1352, 580), (-1356, 564)], "paves")
    v.tracer()
    R = lambda x0, z0, x1, z1: J.reserver(v, J.cases(v, x0=x0, z0=z0, x1=x1, z1=z1))  # noqa: E731
    R(-1506, 390, -1280, 507)
    # le bord de l'eau
    B = dict(style="rien", verifier=True)
    v.poser("halle_poissons", -1359, 508, 0, y=Y, **B)
    v.poser("capitainerie", -1326, 508, 0, y=Y, **B)
    v.poser("atelier_naval", -1392, 516, 2, y=Y, route=1, **B)
    v.sur("entrepot_brique", "quai_commerce", (-1484, 519), "d", retrait=1, style="industrie")
    v.poser("entrepot_frigo", -1449, 547, 2, style="industrie")
    v.sur("hangar_charpente", "rue_bastions", (-1514, 616), "d", retrait=2, style="industrie")
    v.sur("douane", "quai_commerce", (-1290, 543), "d", retrait=1, style="public")
    v.sur("bar_port", "quai_commerce", (-1374, 566), "d", retrait=1, style="mitoyen")
    v.sur("ville_petits_bureaux", "quai_commerce", (-1254, 568), "d", retrait=1, style="mitoyen")
    v.sur("ville_garage", "route_haute", (-1226, 752), "g", retrait=2, style="commerce")
    v.sur("ville_station_service", "grande_rue", (-1284, 800), "d", retrait=1, style="commerce")
    v.sur("ville_poste_police", "grande_rue", (-1349, 650), "g", retrait=1, style="mitoyen")
    J.angles(v, lieux=[(-1318, 540), (-1334, 607), (-1295, 742)], maxi=3)
    v.sur("ville_cabinet_medical", "rue_bastions", (-1290, 672), "d", retrait=2, style="public")
    J.sur_route(v, "petit_accident", "quai_commerce", (-1230, 580))
    J.sur_route(v, "petit_bus_travers", "route_haute", (-1212, 760))
    # terrasses serrées
    S = dict(style="mitoyen", ecart=(0, 1), retrait=(0, 1), dmax=5.0, degats=.25, loin=80, rangee=2)
    J.rangee(v, "quai_commerce", "d", 118, 250, PECHEURS, limite=5, **S)
    J.rangee(v, "grande_rue", "g", 12, 120, PECHEURS + ["ville_immeuble_laverie", "ville_immeuble_cafe"], limite=6, **S)
    J.rangee(v, "grande_rue", "d", 40, 120, PECHEURS + ["ville_immeuble_epicerie"], limite=5, **S)
    J.rangee(v, "rue_filets", "d", 40, 190, PECHEURS, limite=8, **S)
    J.rangee(v, "rue_filets", "g", 60, 190, PECHEURS, limite=6, **S)
    P = dict(style="village", ecart=(5, 9), retrait=(1, 3), dmax=5.0)
    for r, n in (("rue_bastions", 6), ("rue_vigie", 7), ("rue_filets", 4), ("grande_rue", 5), ("route_haute", 3)):
        for c in ("g", "d"):
            v.remplir(r, c, 8, -8, MAISONS, limite=n, **P)
    v.poser("pecheur_ponton", -1556, 576, 1, style="rien", verifier=False) if False else None
    J.annexes(v)
    W.hauteurs(v)
    J.au_ras(v)
    J.annexes_au_sec(v)
    W.garages_accessibles(v, J)
    J.teindre(v)
    J.colorer(v, 4, zone=(-1600, 500, -1200, 640))                      # port de pêche : une façade sur quatre côté quai, en teintes passées
    J.abimer(v, .25)
    v.parcelles()
    J.eviter_voisins(v)
    # cour du port : du dur partout entre la rue du quai et les quais, jamais une bande d'herbe
    cour = J.cases(v, [(-1506, 498), (-1506, 522), (-1490, 514), (-1455, 511), (-1424, 520), (-1406, 540), (-1386, 560), (-1356, 559), (-1334, 540), (-1306, 532), (-1284, 540), (-1284, 498)])
    m = J.etaler(v, cour, "paves")                                      # vieux port pavé, dalles de béton seulement au bord de l'eau
    J.etaler(v, m & J.cases(v, x0=-1506, z0=490, x1=-1280, z1=502), "beton")
    v.des.nappe |= m
    for x, z, n, f in ((-1476, 509, "t1_palette_cartons", "south"), (-1430, 510, "t1_palette_cartons", "north"), (-1345, 533, "t2_caisse_peche", "south"), (-1361, 506, "t2_caisse_peche", "east"), (-1322, 533, "t1_benne", "south"),
                       (-1398, 536, "t1_pneus", "east"), (-1414, 507, "t1_jerricans", "south"), (-1294, 512, "t3_bouee_sauvetage", "west"), (-1450, 506, "t1_fut_brule", "south"), (-1410, 529, "t2_caisse_outils", "west")):
        J.objet(v, "c", x, z, n, f)
    for x, z, n, f in ((-1340, 505, "filet_peche", "south"), (-1352, 506, "casier_peche", "south"), (-1351, 506, "casier_peche", "south"), (-1332, 505, "casier_peche", "west"), (-1396, 528, "touret_cable", "south"), (-1489, 510, "touret_cable", "east"),
                       (-1420, 542, "filet_peche", "east")):
        J.objet(v, "m", x, z, n, f)
    for x, z, f in ((-1470, 508, "east"), (-1436, 507, "west"), (-1300, 536, "north")):
        J.objet(v, "voiture", x, z, "vehicules_camionnette_verte" if f != "north" else "vehicules_pick_up", f)
    J.quai_vivant(v, m, n=64, pas=6)
    J.place_vivante(v, "cour", masque=m, arbres=0, bancs=4, etals=2, jardinieres=0, lampes=6, voitures=4, marge=3)
    J.tout_amenager(v)
    J.pentes_au_naturel(v)
    J.fleurir_facades(v)
    W.details(v, J, 6)
    J.place_vivante(v, "place_port", arbres=4, fam="pin", ks=(0, 1), bancs=5, etals=4, jardinieres=4, lampes=4, voitures=1)
    J.plage(v, [(-1590, 540), (-1520, 505), (-1500, 520), (-1540, 560), (-1560, 640), (-1600, 700)], n=12)
    v.cloturer(lambda b: b.get("clot"))
    W.allees(v)
    J.poteaux(v)
    J.breches(v, .7)
    for b in v.b:
        if b["nom"] in ("bar_port", "ville_immeuble_cafe"):
            J.terrasse(v, b)
    J.pignons(v)
    J.lampadaires(v, pas=28)
    J.signalisation(v)
    J.trottoirs(v)
    J.garees(v)
    J.scenes_de_rue(v, 7)
    J.vie_de_rue(v)
    J.grand_objet(v, "kiosque_journaux", -1328, 570, "south", rayon=16, zones=(7,))
    J.affiches(v, [("quai_commerce", -46, "d"), ("grande_rue", -40, "g"), ("route_haute", -44, "d")])
    for x, z, f in ((-1424, 742, "south"), (-1408, 744, "north"), (-1534, 548, "south")):
        J.grand_objet(v, "table_pique_nique", x, z, f, rayon=16, zones=(0, 7), devant=1, lot=True)
    J.grand_objet(v, "t1_caravane_abandonnee", -1238, 772, "east", rayon=26, genre="c", lot=True, devant=1)
    J.arbres_modeles(v)
    J.retirer_voisins(v)
    J.degager_vues(v, VUES)
    v.sauver()
    return v


if __name__ == "__main__":
    import time
    t = time.time()
    v = dessiner()
    print("%.1f s" % (time.time() - t), len(v.des.obj), "objets", sum(b.get("parent") is None for b in v.b), "bâtiments", len(v.b), "avec annexes", [(r.nom, round(r.L), "droit", r.droit()) for r in v.rues.values() if r.droit() > 56])
    print("\n".join(v.avis))
    print(v.image(str(U.ILE / "planches/villes/port_plan.jpg"), 3, noms="noms" in sys.argv))
