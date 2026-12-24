"""Clairval : bourg du centre de l'île, à cheval sur la rivière, au carrefour des routes. Grand-Rue en S et vieux pont, place du marché et mairie sur la rive haute,
quais plantés, pont neuf, moulin sur son îlot, lotissements en boucles, école, stade, supermarché, ferme et silo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "clairval"
VOIES, POSES = U.lire(ID)


def amenager(T, poses):
    return U.amenager(ID, T, poses)


VUES = [["place_du_marche", 141, "+1.7", 420, 320, 2], ["mairie", 145, "+1.7", 436, 190, -8], ["grand_rue", 200, "+1.7", 412, 75, -2], ["eglise", 234, "+1.7", 446, 180, -10], ["quai", 168, "+1.7", 476, 150, 0],
        ["moulin", 121, "+1.7", 511, 180, -6], ["moulin_du_quai", 146, "+1.7", 463, 60, 2], ["vieux_pont", 88, "+1.7", 467, 195, 0], ["rue_des_jardins", 40, "+1.7", 440, 60, 3], ["ecole", 180, "+1.7", 296, 92, -3],
        ["stade", 84, "+3", 645, 215, 8], ["supermarche", 233, "+1.7", 612, 270, 0], ["pont_neuf", 233, "+1.7", 545, 175, 0], ["ferme", 55, "+1.7", 309, 84, 0]]

MAISONS = ["pavillon_sous_sol", "villa_tour", "maison_bois_galerie", "maison_village_lucarnes", "maison_brique_equerre", "maison_plain_pied", "maison_de_maitre"]
BOURG = ["mitoyenne_boutique", "mitoyenne_brique", "mitoyenne_oriel", "mitoyenne_porche", "mitoyenne_redents"]
IMM = ["ville_immeuble_boulangerie", "ville_immeuble_pharmacie", "ville_immeuble_cafe", "ville_immeuble_epicerie", "ville_immeuble_coiffeur", "ville_immeuble_librairie", "ville_immeuble_laverie"]


def dessiner():
    import _jardins as J
    import _ouest as W
    v = U.Ville(ID, marge=60, graine=11)
    n2, n1, n6, d14, d15, n7 = ((v.porte(q) or [None])[0] for q in ("N2", "N1", "N6", "D14", "D15", "N7"))
    est, nord = n7 or (304, 393), d15 or (190, 264)
    # rive gauche : la Grand-Rue arrive de Valmont, franchit la rivière d'équerre par le vieux pont, longe la place et file vers Vertigny
    v.rue("grand_rue", "avenue", [n2, (-14, 535), (14, 527), (42, 508), (64, 488), (84, 472), (94, 456), (95, 436), (95, 419), (101, 407), (114, 402), (132, 404), (152, 408), (172, 409), (198, 418), (228, 422), (256, 411), (280, 398), est], R=17, onde=(1.0, 90))
    v.rue("route_lac", "rue", [n1, (20, 595), (44, 577), (58, 552), (58, 522), ("grand_rue", 64, 487)], R=26)
    v.rue("route_nord", "rue", [d14, (62, 312), (82, 334), (98, 356), (107, 380), ("grand_rue", 118, 402)], R=26)
    v.rue("pont_neuf", "avenue", [n6, (208, 632), (214, 604), (229, 578), (234, 552), (231, 526), (234, 502), (238, 474), (233, 448), ("grand_rue", 230, 420)])
    v.rue("rue_ecoles", "rue", [("grand_rue", 172, 409), (178, 388), (191, 362), (187, 332), (172, 306), (178, 282), nord], onde=(1.5, 70))
    v.rue("rue_chateau_eau", "rue", [("rue_ecoles", 191, 350), (214, 341), (240, 332), (268, 342), (284, 364), ("grand_rue", 284, 397)])
    v.rue("quai_droit", "rue", [("grand_rue", 134, 405), (138, 434), (152, 461), (172, 484), (200, 499), ("pont_neuf", 234, 502)], onde=(1.0, 60))
    v.rue("rue_stade", "rue", [("route_lac", 54, 563), (84, 572), (112, 562), (142, 566), (170, 580), (196, 580), ("pont_neuf", 228, 580)], onde=(1.5, 80))
    v.rue("rue_jardins", "rue", [("grand_rue", 4, 530), (2, 508), (-14, 484), (-16, 456), (2, 436), (28, 436), (46, 452), ("grand_rue", 60, 490)], R=24)
    v.rue("chemin_moulin", "chemin", [("rue_stade", 142, 567), (138, 548), (126, 530), (124, 512)])
    # place du marché, entre la Grand-Rue, le quai et une rangée d'immeubles
    v.place("place_marche", [(138, 412), (194, 413), (195, 502), (190, 500), (168, 482), (150, 462), (136, 438)], "paves")
    v.tracer()
    ilot = J.cases(v, [(104, 462), (128, 462), (166, 500), (170, 520), (140, 520), (104, 484)])
    J.reserver(v, ilot)
    stade = J.cases(v, x0=78, z0=592, x1=150, z1=640)
    J.reserver(v, stade)
    parc = J.cases(v, x0=234, z0=590, x1=259, z1=640)
    J.reserver(v, parc)
    # grands bâtiments
    v.sur("ville_mairie", "grand_rue", (142, 411), "g", retrait=2, style="public", o_salle="verte")
    v.poser("ville_marche_couvert", 153, 431, 0, style="rien", verifier=False, route=1)
    v.poser("urbain_fontaine", 176, 463, 0, style="rien", verifier=False, route=1)
    v.poser("urbain_refugies", 100, 604, 0, style="rien", verifier=False)
    v.sur("ville_ecole", "rue_ecoles", (173, 306), "g", retrait=2, style="public")
    v.sur("ville_eglise", "grand_rue", (233, 421), "g", retrait=2, style="public")
    v.poser("ville_supermarche", 262, 588, 1, style="commerce")
    v.sur("ville_station_service", "pont_neuf", (209, 622), "g", retrait=1, style="commerce")
    v.sur("ville_garage", "grand_rue", (-18, 536), "d", retrait=2, style="commerce")
    v.sur("ferme_longere", "route_nord", (60, 308), "d", retrait=3, style="ferme")
    v.poser("ferme_silo", 6, 270, 0, style="annexe", verifier=False)
    # moulin entre son bief et la rivière
    v.poser("urbain_moulin", 114, 478, 0, style="rien", y=72)
    v.poser("urbain_roue", 109, 480, 0, style="rien", y=71, verifier=False)
    v.sur("ville_bibliotheque", "route_lac", (58, 526), "d", retrait=1, style="public")
    v.sur("ville_cinema", "pont_neuf", (236, 468), "d", retrait=2, style="public")
    v.sur("ville_poste_police", "pont_neuf", (234, 446), "d", retrait=1, style="public")
    v.sur("ville_cabinet_medical", "grand_rue", (198, 418), "g", retrait=1, style="public")
    J.angles(v, lieux=[(230, 420), (64, 487), (228, 580)], maxi=3)
    J.sur_route(v, "petit_barrage", "grand_rue", 18)
    J.sur_route(v, "petit_accident", "pont_neuf", 20)
    # centre : rangées mitoyennes
    M = dict(style="mitoyen", ecart=0, retrait=1, arriere=2, rangee=2, degats=.2)
    RUE = ["mitoyenne_boutique", "mitoyenne_oriel", "maison_colombages", "mitoyenne_porche", "mitoyenne_brique", "bourg_echoppe", "bourg_galerie", "bourg_etroite"]
    g, p = v.rues["grand_rue"], v.rues["pont_neuf"]
    J.rangee(v, "pont_neuf", "g", p.pres(236, 498), p.pres(231, 428), IMM, style="mitoyen", ecart=0, retrait=1)
    for c in ("g", "d"):                                              # la vieille rue, du bas de la ville jusqu'au vieux pont
        J.rangee(v, "grand_rue", c, g.pres(66, 487), g.pres(94, 458), RUE, limite=4, **M)
        J.rangee(v, "grand_rue", c, g.pres(8, 529), g.pres(54, 498), RUE, limite=4, **M)
    J.rangee(v, "grand_rue", "g", g.pres(244, 418), g.pres(276, 401), BOURG + IMM, style="mitoyen", ecart=0, retrait=1)
    J.rangee(v, "grand_rue", "d", g.pres(244, 418), g.pres(276, 401), BOURG + IMM, style="mitoyen", ecart=0, retrait=1)
    v.remplir("grand_rue", "d", 350, -6, MAISONS, "maison", ecart=(5, 8))
    for r in ("rue_jardins", "route_lac", "route_nord", "rue_ecoles", "rue_chateau_eau", "quai_droit", "rue_stade", "pont_neuf", "grand_rue"):
        for c in ("g", "d"):
            v.remplir(r, c, 6, -4, MAISONS, "pavillon", ecart=(6, 9))
    J.annexes(v)
    W.hauteurs(v)
    J.au_ras(v)
    J.annexes_au_sec(v)
    W.garages_accessibles(v, J)
    J.teindre(v)
    J.abimer(v, .25)
    v.parcelles()
    J.eviter_voisins(v)
    J.quai(v, "quai_droit", "d", 2, 128)
    J.alignement(v, "quai_droit", "d", 30, 126, 1.6, 13, "platane", (0, 1, 2))
    J.terrain_foot(v, 80, 594, 70, 44)
    v.des.canaux.append(dict(pts=[(119, 463), (112, 470), (111.5, 478), (111.5, 492), (115, 499), (124, 503), (138, 507), (152, 508), (167, 509)], demi=2.4, y=71, prof=2))
    J.objet(v, "passerelle", 121, 499, 4, 9, "z")
    v.des.nappe |= J.etaler(v, ilot & (v.lot == 0), "pelouse")
    J.etaler(v, J.cases(v, [(121, 493), (125, 493), (126, 513), (121, 513)]), "gravier", True)
    for x, z, f, k in ((130, 474, "saule", 3), (146, 497, "saule", 4), (104, 474, "saule", 2), (136, 498, "bouleau", 3), (102, 492, "chene", 4), (118, 512, "saule", 1), (150, 516, "chene", 5)):
        J.arbre(v, x, z, f, k, 5)
    J.parking(v, 234, 590, 259, 640, "z", entrees=(20,))
    J.tout_amenager(v)
    J.pentes_au_naturel(v)
    J.fleurir_facades(v)
    W.details(v, J, 12)
    J.place_vivante(v, "place_marche", arbres=9, bancs=7, etals=6, jardinieres=8, lampes=5, voitures=2)
    J.abribus(v, "grand_rue", 262, "d")
    v.cloturer(lambda b: b.get("clot"))
    W.allees(v)
    J.poteaux(v)
    J.breches(v)
    for b in v.b:
        if "cafe" in b["nom"] or "boulangerie" in b["nom"]:
            J.terrasse(v, b)
    J.pignons(v)
    J.lampadaires(v)
    J.signalisation(v)
    J.trottoirs(v)
    J.garees(v)
    J.scenes_de_rue(v, 7)
    J.vie_de_rue(v)
    J.grand_objet(v, "kiosque_journaux", 187, 436, "west", rayon=16, zones=(7,))
    J.affiches(v, [("grand_rue", 36, "d"), ("pont_neuf", 38, "d"), ("grand_rue", -34, "g")])
    for x, z, f in ((76, 612, "east"), (153, 606, "west"), (108, 512, "south")):
        J.grand_objet(v, "table_pique_nique", x, z, f, rayon=12, zones=(0, 7), devant=1)
    J.grand_objet(v, "charrette_foin", 40, 300, "east", rayon=18, devant=1, lot=True)
    J.grand_objet(v, "tracteur_rouille", 24, 292, "south", rayon=20, devant=1, lot=True)
    J.arbres_modeles(v)
    J.retirer_voisins(v)
    J.degager_vues(v, VUES)
    v.sauver()
    return v


if __name__ == "__main__":
    import time
    t = time.time()
    v = dessiner()
    print("%.1f s" % (time.time() - t), sum(b.get("parent") is None for b in v.b), "bâtiments", len(v.b), "avec annexes,", len(v.des.obj), "objets", [(r.nom, round(r.L), "droit", r.droit()) for r in v.rues.values() if r.droit() > 50])
    print("\n".join(v.avis))
    print(v.image(str(U.ILE / "planches/villes/clairval_plan.jpg"), 3, noms="noms" in sys.argv))
