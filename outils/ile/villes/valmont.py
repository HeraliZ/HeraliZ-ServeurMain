"""Valmont : vieux bourg de pierre accroché aux deux pentes de la vallée. Ruelles pavées en terrasses reliées par des montées raides, vieux pont, halle au bord de l'eau,
moulin sur un bief qui coupe le méandre, église tout en haut face au village, mairie et fermes sur les plateaux."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "valmont"
VOIES, POSES = U.lire(ID)


def amenager(T, poses):
    return U.amenager(ID, T, poses)


VUES = [["vieux_pont", -724, "+1.7", 856, 268, 0], ["halle", -654, "+1.7", 862, 62, 0], ["rue_basse", -740, "+1.7", 850, 178, 0], ["rue_haute", -783, "+1.7", 824, 172, 2], ["montee_nord", -738, "+1.7", 812, 92, -4],
        ["moulin", -704, 75.8, 828, 185, 2], ["eglise", -649, "+1.7", 914, 25, -6], ["vue_du_bourg", -650, "+14", 930, 140, 8], ["mairie", -826, "+1.7", 872, 180, -6], ["rue_tanneurs", -745, "+1.7", 904, 180, 0],
        ["ferme", -600, "+1.7", 812, 230, 2], ["champs", -627, "+1.7", 772, 200, 2], ["echafaudage", -764, "+1.7", 735, 20, -10], ["gare", -632, "+1.7", 996, 50, 0]]

VIEUX = ["bourg_etroite", "maison_colombages", "bourg_galerie", "bourg_echoppe", "mitoyenne_porche", "bourg_passage", "mitoyenne_oriel", "bourg_etroite", "bourg_galerie", "maison_colombages", "pecheur_pierre"]
MAISONS = ["maison_village_lucarnes", "maison_de_maitre", "maison_colombages", "pecheur_pierre", "ferme_maison_seule", "ferme_longere_seule", "maison_bois_galerie"]


def dessiner():
    import _jardins as J
    import _ouest as W
    v = U.Ville(ID, marge=50, graine=31)
    n2, n3, n9 = (v.porte(q)[0] for q in ("N2", "N3", "N9"))
    v.rue("grande_rue", "rue", [n3, (-872, 833), (-838, 846), (-806, 856), (-776, 864), (-748, 862), (-726, 858), (-704, 857), (-684, 855), (-660, 846), (-636, 838), (-612, 830), (-580, 814), (-546, 810), n9], R=26, onde=(1.8, 86))
    v.rue("route_plaine", "rue", [("grande_rue", -606, 826), (-592, 800), (-574, 770), n2], R=30)
    # rive ouest : deux ruelles en terrasses, et leurs montées
    v.rue("rue_haute", "ruelle", [("grande_rue", -790, 860), (-788, 832), (-778, 802), (-764, 774), (-748, 754), (-730, 742)])
    v.rue("rue_basse", "ruelle", [("grande_rue", -738, 861), (-742, 838), (-736, 812), (-726, 790), (-721, 768), ("rue_haute", -734, 744)])
    v.rue("montee_nord", "ruelle", [("rue_haute", -779, 804), (-758, 810), ("rue_basse", -736, 812)])
    v.rue("rue_remparts", "ruelle", [("grande_rue", -784, 862), (-789, 886), (-784, 912), (-770, 930), (-752, 928)])
    v.rue("rue_tanneurs", "ruelle", [("grande_rue", -740, 861), (-745, 884), (-742, 906), ("rue_remparts", -752, 928)])
    v.rue("montee_sud", "ruelle", [("rue_remparts", -788, 898), (-766, 901), ("rue_tanneurs", -743, 901)])
    # rive est : la rue qui monte à l'église et la rue du moulin
    v.rue("rue_eglise", "rue", [("grande_rue", -642, 840), (-640, 864), (-648, 888), (-668, 906), (-684, 924), (-676, 938), (-654, 932), (-626, 930), (-604, 914), (-598, 888), (-606, 860), ("grande_rue", -610, 829)], R=14, onde=(1.2, 70))
    v.rue("rue_gare", "rue", [("rue_eglise", -604, 898), (-597, 928), (-602, 954), (-616, 974), (-636, 984), (-654, 988)], R=16)
    v.rue("rue_moulin", "ruelle", [("grande_rue", -664, 848), (-656, 824), (-654, 800), (-644, 776), (-626, 762), (-600, 766), ("route_plaine", -580, 780)])
    v.place("place_halle", [(-692, 864), (-656, 856), (-648, 868), (-655, 888), (-672, 899), (-692, 896)], "paves")
    v.place("place_mairie", [(-842, 854), (-800, 866), (-800, 880), (-846, 872)], "paves")
    v.tracer()
    R = lambda x0, z0, x1, z1: J.reserver(v, J.cases(v, x0=x0, z0=z0, x1=x1, z1=z1))  # noqa: E731
    ilot = J.cases(v, [(-694, 784), (-676, 790), (-664, 815), (-672, 834), (-700, 846), (-716, 838), (-713, 798)])
    J.reserver(v, ilot)
    R(-722, 979, -598, 1034)
    J.reserver(v, J.cases(v, [(-741, 894), (-708, 894), (-708, 936), (-756, 936), (-744, 916)]))      # le mail au bord de l'eau
    # grands bâtiments
    v.sur("ville_mairie", "grande_rue", (-828, 850), "g", retrait=2, style="public")
    v.poser("ville_eglise", -676, 931, 2, style="public")
    v.poser("ville_marche_couvert", -687, 861, 1, style="rien", verifier=False, route=1)
    v.poser("urbain_monument", -826, 860, 0, style="rien", verifier=False, route=1)
    v.poser("urbain_moulin", -702, 806, 0, style="rien", verifier=False, y=72)
    v.poser("urbain_roue", -707, 808, 0, style="rien", verifier=False, y=71)
    v.sur("ferme_cour", "route_plaine", (-566, 762), "d", retrait=5, style="ferme")
    v.sur("ferme_pigeonnier_murs", "grande_rue", (-548, 811), "d", retrait=6, style="ferme")
    v.sur("ferme_longere", "grande_rue", (-880, 834), "g", retrait=5, style="ferme")
    v.sur("ville_garage", "grande_rue", (-506, 819), "d", retrait=2, style="commerce")
    v.sur("ville_cabinet_medical", "grande_rue", (-644, 840), "g", retrait=1, style="mitoyen")
    v.poser("petit_lavoir", -752, 936, 0, style="rien")
    v.poser("petit_verger", -640, 700, 0, style="rien")
    v.poser("petit_rucher", -868, 912, 0, style="rien")
    # bourg serré, des deux côtés des ruelles
    S = dict(style="mitoyen", ecart=(0, 1), retrait=(0, 1), dmax=5.5, degats=.27, loin=70, arriere=2, rangee=2)
    ETROITES = ["bourg_etroite", "bourg_galerie", "bourg_echoppe", "bourg_passage"]
    for r, c, d0, d1, l, n in (("grande_rue", "g", 116, 196, VIEUX, 8), ("grande_rue", "d", 124, 160, ETROITES, 4), ("grande_rue", "d", 170, 198, ETROITES, 3), ("grande_rue", "g", 226, 285, VIEUX, 5), ("grande_rue", "d", 250, 292, VIEUX, 4),
                               ("rue_basse", "g", 8, -8, VIEUX, 7), ("rue_basse", "d", 8, -8, VIEUX, 5), ("rue_haute", "g", 8, -10, VIEUX, 8), ("rue_haute", "d", 8, -10, VIEUX, 5),
                               ("rue_remparts", "d", 8, 76, VIEUX, 5), ("montee_sud", "d", 2, -2, ETROITES, 4), ("rue_remparts", "g", 40, 86, ETROITES, 3), ("rue_tanneurs", "g", 8, 34, ETROITES, 2), ("rue_tanneurs", "d", 8, 66, ETROITES, 4)):
        J.rangee(v, r, c, d0, d1, l, limite=n, **S)
    # maisons à jardin plus loin
    P = dict(style="village", ecart=(5, 9), retrait=(1, 3), dmax=5.0)
    for r, n in (("rue_eglise", 6), ("rue_moulin", 5), ("route_plaine", 2), ("grande_rue", 4)):
        for c in ("g", "d"):
            v.remplir(r, c, 8, -8, MAISONS, limite=n, **P)
    J.annexes(v)
    W.hauteurs(v)
    J.au_ras(v)
    J.annexes_au_sec(v)
    W.garages_accessibles(v, J)
    J.teindre(v)
    J.abimer(v, .25)
    v.parcelles()
    J.eviter_voisins(v)
    v.des.canaux.append(dict(pts=[(-689, 789), (-699, 797), (-704.5, 804), (-704.5, 822), (-704, 833), (-698, 843)], demi=2.4, y=71, prof=2))
    J.objet(v, "passerelle", -709, 824, 10, 4, "x")
    v.des.nappe |= J.etaler(v, ilot & (v.lot == 0), "pelouse")
    J.sentier(v, [(-734, 814), (-722, 822), (-709, 826)], "gravier", 2.4)
    J.sentier(v, [(-699, 826), (-694, 823)], "gravier", 2.4)
    for x, z, f, k in ((-688, 800, "saule", 3), (-680, 826, "saule", 4), (-712, 806, "bouleau", 2), (-716, 836, "saule", 2), (-690, 832, "chene", 3)):
        J.arbre(v, x, z, f, k, 5)
    mail = J.quai(v, "rue_tanneurs", "g", 34, 66, loin=36, parapet="parapet", sol="gravier")      # mail planté au bord de l'eau
    # champs et vergers autour du bourg
    J.champ(v, [(-618, 786), (-594, 756), (-560, 700), (-610, 690), (-640, 730)], "wheat[age=7]", "x")
    J.champ(v, [(-586, 838), (-566, 868), (-566, 905), (-594, 912), (-590, 870)], "potatoes[age=7]", "z")
    J.champ(v, [(-906, 780), (-850, 770), (-820, 790), (-828, 816), (-905, 812)], "wheat[age=7]", "x") if False else None
    J.champ(v, [(-906, 852), (-856, 862), (-852, 900), (-900, 905)], "beetroots[age=3]", "z")
    J.tout_amenager(v)
    J.pentes_au_naturel(v)
    J.fleurir_facades(v)
    W.details(v, J, 20)
    J.place_vivante(v, "place_halle", arbres=5, fam="chene", ks=(0, 1, 2), bancs=5, etals=5, jardinieres=5, lampes=4, voitures=1)
    J.place_vivante(v, "mail", masque=mail, arbres=8, fam="platane", ks=(1, 2, 3), bancs=5, etals=0, jardinieres=0, lampes=2, voitures=1, marge=3)
    J.place_vivante(v, "place_mairie", arbres=3, bancs=4, etals=0, jardinieres=4, lampes=2)
    v.cloturer(lambda b: b.get("clot"))
    W.allees(v)
    J.poteaux(v)
    J.breches(v, .75)
    for b in v.b:
        if b["nom"] in ("mitoyenne_boutique",):
            J.terrasse(v, b, n=2)
    J.pignons(v)
    J.lampadaires(v, pas=30)
    J.signalisation(v)
    J.trottoirs(v)
    J.garees(v, part=.22)
    J.scenes_de_rue(v, 5)
    J.vie_de_rue(v)
    J.grand_objet(v, "kiosque_journaux", -664, 878, "south", rayon=18, zones=(7,))
    J.affiches(v, [("grande_rue", 34, "d"), ("grande_rue", -36, "d"), ("route_plaine", -20, "g")])
    for x, z, f in ((-722, 832, "south"), (-694, 826, "east"), (-676, 896, "north")):
        J.grand_objet(v, "table_pique_nique", x, z, f, rayon=14, zones=(0, 7), devant=1)
    J.grand_objet(v, "charrette_foin", -628, 792, "east", rayon=18, devant=1, lot=True)
    J.grand_objet(v, "tracteur_rouille", -590, 834, "south", rayon=18, devant=1, lot=True)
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
    print(v.image(str(U.ILE / "planches/villes/valmont_plan.jpg"), 3, noms="noms" in sys.argv))
