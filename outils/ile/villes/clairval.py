"""Clairval : bourg du centre de l'île, à cheval sur la rivière, au carrefour des routes. Grand-Rue en S et vieux pont, place de la mairie sur la rive haute,
quais plantés, pont neuf, lotissements en boucles, école, stade, supermarché, silo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "clairval"
VOIES, POSES = U.lire(ID)


def amenager(T, poses):
    return U.amenager(ID, T, poses)


MAISONS = ["pavillon_sous_sol", "villa_tour", "maison_bois_galerie", "maison_village_lucarnes", "maison_brique_equerre", "maison_plain_pied", "maison_de_maitre"]
BOURG = ["mitoyenne_boutique", "mitoyenne_brique", "mitoyenne_oriel", "mitoyenne_porche", "mitoyenne_redents"]
IMM = ["ville_immeuble_boulangerie", "ville_immeuble_pharmacie", "ville_immeuble_cafe", "ville_immeuble_epicerie", "ville_immeuble_coiffeur"]


def dessiner():
    import _jardins as J
    v = U.Ville(ID, marge=60, graine=11)
    n2, n1, n6, d14 = (v.porte(q)[0] for q in ("N2", "N1", "N6", "D14"))
    # rive gauche : la Grand-Rue arrive de Valmont, franchit la rivière d'équerre par le vieux pont, longe la place et file vers Vertigny
    v.rue("grand_rue", "avenue", [n2, (-14, 535), (14, 527), (42, 508), (62, 488), (86, 467), (104, 445), (120, 424), (142, 411), (170, 409), (198, 418), (226, 421), (256, 411), (280, 398), (304, 393)], onde=(1.6, 90))
    v.rue("route_lac", "rue", [n1, (20, 595), (44, 577), (58, 552), (58, 522), ("grand_rue", 64, 487)], R=26)
    v.rue("route_nord", "rue", [d14, (62, 312), (82, 334), (98, 356), (104, 384), ("grand_rue", 124, 420)], R=26)
    v.rue("pont_neuf", "avenue", [n6, (210, 632), (216, 604), (229, 578), (232, 552), (230, 526), (231, 500), (226, 474), (214, 448), ("grand_rue", 214, 420)])
    v.rue("rue_ecoles", "rue", [("grand_rue", 172, 409), (178, 388), (190, 362), (186, 332), (172, 306), (178, 280), (190, 262)], onde=(1.5, 70))
    v.rue("rue_chateau_eau", "rue", [("rue_ecoles", 190, 352), (214, 345), (240, 334), (268, 342), (284, 364), ("grand_rue", 284, 397)])
    v.rue("quai_droit", "rue", [("grand_rue", 134, 415), (140, 436), (154, 462), (170, 482), (194, 497), ("pont_neuf", 231, 500)], onde=(1.0, 60))
    v.rue("rue_stade", "rue", [("route_lac", 54, 563), (84, 572), (112, 562), (142, 566), (170, 580), (196, 580), ("pont_neuf", 226, 582)], onde=(1.5, 80))
    v.rue("rue_jardins", "rue", [("grand_rue", 4, 530), (2, 508), (-14, 484), (-16, 456), (2, 436), (28, 436), (46, 452), ("grand_rue", 60, 490)], R=24)
    v.tracer()
    # grands bâtiments
    v.sur("ville_mairie", "grand_rue", (142, 411), "g", retrait=2, style="public")
    v.sur("ville_supermarche", "pont_neuf", (214, 612), "d", retrait=26, style="commerce")
    # rues
    v.remplir("grand_rue", "g", 118, 172, IMM, "mitoyen", ecart=0, retrait=1)
    v.remplir("grand_rue", "d", 118, 172, IMM, "mitoyen", ecart=0, retrait=1)
    v.remplir("grand_rue", "g", 285, 372, BOURG + IMM, "mitoyen", ecart=0, retrait=1)
    v.remplir("grand_rue", "d", 232, 290, IMM, "mitoyen", ecart=0, retrait=1)
    v.remplir("grand_rue", "d", 322, -6, MAISONS, "maison", ecart=(5, 8))
    for r in ("rue_jardins", "route_lac", "route_nord", "rue_ecoles", "rue_chateau_eau", "quai_droit", "rue_stade", "pont_neuf", "grand_rue"):
        for c in ("g", "d"):
            v.remplir(r, c, 6, -4, MAISONS, "pavillon", ecart=(6, 9))
    J.annexes(v)
    v.parcelles()
    for b in v.b:
        if b["style"] in ("pavillon", "maison"):
            J.jardin(v, b)
    v.cloturer(lambda b: b.get("clot"))
    J.poteaux(v)
    J.breches(v)
    J.lampadaires(v)
    J.garees(v)
    v.sauver()
    return v


if __name__ == "__main__":
    import time
    t = time.time()
    v = dessiner()
    print("%.1f s" % (time.time() - t), len(v.b), "bâtiments,", len(v.des.obj), "objets", [(r.nom, round(r.L), "droit", r.droit()) for r in v.rues.values() if r.droit() > 50])
    print("\n".join(v.avis))
    print(v.image(str(U.ILE / "planches/villes/clairval_plan.jpg"), 3, noms="noms" in sys.argv))
