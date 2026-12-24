"""Meubles neufs que l'on peut FOUILLER : conteneurs heraliz_loot:<niveau>_<prop>, même modèle et même encombrement que le prop heraliz_decors:<prop>.
Écrit donnees/meubles_fouillables.json et complète donnees/conteneurs.json (v.conteneur les accepte tout de suite)."""
import json
from pathlib import Path
D = Path(__file__).resolve().parent
T = lambda a, b: ["t%d" % i for i in range(a, b + 1)]  # noqa: E731
N = lambda a, b: ["nourriture%d" % i for i in range(a, b + 1)]  # noqa: E731
S = lambda a, b: ["soins%d" % i for i in range(a, b + 1)]  # noqa: E731
M = lambda a, b: ["munitions%d" % i for i in range(a, b + 1)]  # noqa: E731
F = {
    # maison
    "cuisine_meuble_bas": ["t1"] + N(1, 3), "cuisine_evier": ["t1"], "cuisine_meuble_haut": ["t1"] + N(1, 3), "cuisine_meuble_casse": ["t1"] + N(1, 2),
    "refrigerateur": N(2, 4), "refrigerateur_ouvert": N(1, 3), "refrigerateur_tombe": N(1, 3), "table_chevet": T(1, 3), "armoire_chambre": T(1, 3), "armoire_renversee": T(1, 3),
    "bibliotheque": T(1, 3), "bibliotheque_renversee": T(1, 3), "meuble_tele": T(1, 2), "machine_a_laver": ["t1"], "lavabo_colonne": S(1, 2), "bureau_chambre": T(1, 3), "canape_use": ["t1"],
    # bureau, archives, serveurs
    "bureau_travail": T(1, 5), "bureau_metal": T(2, 6), "bureau_renverse": T(1, 5), "classeur_metal": T(1, 6), "classeur_ouvert": T(1, 6), "classeur_tombe": T(1, 6),
    "etagere_archives": T(2, 6), "etagere_archives_penchee": T(2, 6), "etagere_archives_tombee": T(2, 6), "cartons_archives": T(1, 6), "cartons_eventres": T(1, 6),
    "baie_serveurs_ouverte": T(4, 6), "baie_serveurs_tombee": T(4, 6), "comptoir_accueil": T(1, 3), "photocopieur": T(1, 3), "poubelle_bureau": T(1, 2),
    # santé, labo
    "armoire_pharmacie": S(2, 6), "paillasse_labo": T(5, 6) + S(4, 6), "paillasse_labo_cassee": T(4, 6) + S(3, 6), "moniteur_medical": S(3, 5), "rack_carottes": T(5, 6),
    # commerce, école
    "rayon_magasin": T(1, 2) + N(1, 3), "rayon_magasin_tombe": T(1, 2) + N(1, 3), "caisse_supermarche": T(1, 2), "vitrine_refrigeree": N(2, 4), "chariot_courses": ["t1"] + N(1, 2),
    "portant_vetements": T(1, 3), "pupitre_ecole": ["t1"], "casiers_ecole": T(1, 3), "casiers_ecole_ouverts": T(1, 3),
    # dehors, désert, port, industrie, armée
    "casier_militaire": T(3, 5) + M(3, 5), "table_tactique": T(4, 6), "armoire_electrique_ouverte": T(2, 4), "pupitre_commande": T(3, 6), "pupitre_commande_eteint": T(3, 6), "etal_bois": ["t1"] + N(1, 2),
    "sacs_epices": N(1, 2), "etagere_poteries": T(1, 3), "casier_peche": T(1, 3) + N(1, 2), "boite_lettres_pied": ["t1"], "poubelle_ville": ["t1"], "niche_chien": T(1, 2), "tente_igloo": T(2, 4),
}
# étagères et tas par thème : même charpente que les archives, contenu propre à la zone ; pleine, penchée, tombée
THEMES = {
    "militaire": (T(4, 5) + M(4, 6), "caisses de munitions, casques, bidons, sacs kaki"), "medicale": (S(2, 6), "boîtes de médicaments, flacons, compresses, bacs blancs"),
    "garage": (T(1, 3), "pneus, bidons d'huile, outils, bacs"), "conserves": (N(1, 4), "conserves, bocaux, sacs de farine"), "labo": (T(5, 6), "caisses à échantillons, verrerie, instruments"),
    "scelles": (T(3, 4), "sacs de scellés, classeurs, armes sous plastique"), "atelier": (T(2, 4), "pièces de machine, bobines, caisses à outils"),
    "polaire": (T(4, 6), "matériel d'expédition, sacs, bidons givrés"), "vetements": (T(1, 3), "piles de linge, chaussures, cartons"),
}
for t, (niv, _) in THEMES.items():
    for f in ("", "_penchee", "_tombee"):
        F["etagere_%s%s" % (t, f)] = niv
for n, niv in (("caisses_militaires_renversees", T(3, 5) + M(3, 5)), ("cartons_medicaux_eventres", S(1, 5)), ("casier_militaire_ouvert", T(3, 5) + M(3, 5)), ("casier_militaire_tombe", T(3, 5) + M(3, 5)),
               ("bureau_militaire", T(4, 6)), ("bureau_militaire_renverse", T(4, 6)), ("armoire_fusils_ouverte", T(3, 5)), ("etabli_outils", T(1, 4)), ("chariot_soins_renverse", S(2, 5))):
    F[n] = niv
# vague 4 : objets « signature » des grands lieux
for n, niv in (("caisse_scelles_ouverte", T(3, 4)), ("ratelier_pompier", T(2, 4)), ("table_autopsie", S(3, 5)), ("brancard_renverse", S(2, 4)), ("chariot_linge", T(1, 2)), ("casier_mineur_suspendu", T(1, 3)),
               ("wagonnet_renverse", T(1, 3)), ("etagere_mine", T(2, 4)), ("comptoir_pharmacie_saccage", S(1, 5)), ("coffre_fort_ouvert", T(4, 6)), ("table_navigation", T(2, 4)), ("poste_timonerie", T(3, 5)),
               ("couchette_marin", T(1, 3))):
    F[n] = niv
# très grands objets : bloc principal AU MILIEU de l'emprise, au sol (les parties invisibles vont à 3 cases au plus), dessin entier rangé sous « <nom>_fouille ».
# {nom: (niveaux, (rang de la case du milieu en largeur, en profondeur))}
GRANDS = {"camion_militaire_abime": (["t4"], (1, 3)), "semi_remorque_couche_arriere": (["t2"], (1, 2)), "barque_peche": (["t2", "t3"], (1, 3)), "barque_a_flot": (["t2", "t3"], (1, 3)), "caravane_abandonnee": (["t1", "t2"], (1, 3))}
# noms déjà pris par d'anciens conteneurs (identifiants figés, autre taille) : nom du meuble neuf
AUTRE_NOM = {"t1_etagere_garage": "t1_etagere_garage_double", "t1_bibliotheque": "t1_bibliotheque_haute", "t1_classeur_metal": "t1_classeur_metal_haut", "t1_table_chevet": "t1_table_chevet_lampe"}


def anciens():
    """Conteneurs d'aujourd'hui (conteneurs.json du mod) : cases occupées dans le repère du modèle."""
    import math
    f = next(p for p in (D.parents[2] / "modules/loot/src/commun/resources/assets/heraliz_loot/conteneurs.json",
                         Path("modules/loot/src/commun/resources/assets/heraliz_loot/conteneurs.json")) if p.exists())
    o = {}
    for x in json.loads(f.read_text(encoding="utf-8")):
        cel = [(0, 0, 0)]
        for q in (x.get("collision") or x.get("boites") or [[0, 0, 0, 16, 16, 16]]):
            a, b = (lambda v: math.floor(v / 16 + 1e-3)), (lambda v: math.ceil(v / 16 - 1e-3) - 1)
            for i in range(a(q[0]), b(q[3]) + 1):
                for j in range(a(q[1]), b(q[4]) + 1):
                    for k in range(a(q[2]), b(q[5]) + 1):
                        if (i, j, k) not in cel:
                            cel.append((i, j, k))
        o[x["nom"]] = {"cellules": cel, "matiere": x.get("matiere"), "titre": ""}
    return o


if __name__ == "__main__":
    P = json.loads((D / "props_prevus.json").read_text())
    C = anciens()
    vieux = set(C)
    manque = []
    for n, niv in F.items():
        d = P.get("heraliz_decors:" + n)
        if d is None:
            manque.append(n)
            continue
        l, h, p = d["taille"]
        cel = [[0, 0, 0]] + [[x, y, -z] for y in range(h) for z in range(p) for x in range(l) if (x, y, z) != (0, 0, 0)]
        for t in niv:
            k = AUTRE_NOM.get(t + "_" + n, t + "_" + n)
            assert k not in vieux, "nom déjà pris par un ancien conteneur : " + k
            C[k] = {"cellules": cel, "matiere": "meuble", "titre": d["note"], "prop": n}
    for n, (niv, (mx, mz)) in GRANDS.items():
        d = P["heraliz_decors:" + n]
        l, h, p = d["taille"]
        cel = [[0, 0, 0]] + [[x - mx, y, mz - z] for y in range(h) for z in range(p) for x in range(l) if (x, y, z) != (mx, 0, mz)]
        for t in niv:
            C[t + "_" + n] = {"cellules": cel, "matiere": "meuble", "titre": d["note"] + " ; (x, z) : case du milieu", "prop": n + "_fouille"}
    (D / "conteneurs.json").write_text(json.dumps(C, ensure_ascii=False))
    # {nom du conteneur: [prop, niveau]} : ce que lit le mod
    (D / "meubles_fouillables.json").write_text(json.dumps({k: [v["prop"], k.split("_")[0]] for k, v in C.items() if "prop" in v}, ensure_ascii=False, indent=0))
    print(len(F), "meubles,", sum("prop" in v for v in C.values()), "conteneurs neufs ; pas dans props_prevus :", manque)
