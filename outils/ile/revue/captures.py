"""Écrit outils/capture/scripts/ci_revue_corrections.json : les vues du vrai jeu qui montrent les corrections de la revue du 29/12.

    python3 revue/captures.py            (depuis outils/ile, après `assembler.py plan` : lit sorties/poses.json)

Deux temps par vue : un premier tp à hauteur fixe (150) et une attente de 150 pour que le morceau de carte arrive, puis le tp à sa place.
Deux vues par point corrigé, aux endroits des pires cas du rapport, puis les dix anciens bâtiments les plus touchés par les couleurs (devant et dedans, comme les
photos d'origine de `outils/capture/revue_carte.py` : mêmes noms de vue, préfixe « corr_ »). À relancer après chaque plan : les bâtiments des villes changent de
place quand le catalogue change. Attention : `outils/capture/revue_carte.py` efface tous les `ci_revue_*.json` avant d'écrire les siens ; relancer celui-ci ensuite.
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
SCRIPT = ICI.parents[1] / "capture" / "scripts" / "ci_revue_corrections.json"
VEC = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
LACET = {(0, 1): 0, (-1, 0): 90, (0, -1): 180, (1, 0): 270}
DEBUT = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"},
         {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}, {"console": "effect give @j minecraft:night_vision infinite 0 true"}]
# vues posées sur le sol : (nom, x, z, hauteur au-dessus du sol, lacet, tangage)
DEHORS = [
    ("1_grillage_aerodrome", -189.5, -925.5, 2.0, 34, 2), ("1_grillage_silo", -1440.5, -1010.5, 2.6, 135, 0),
    ("2_epaves_rue_tcherno", -76.5, 1464.5, 2.5, 55, 10), ("2_epaves_casse", 345.5, 877.5, 3.2, 180, 10),
    ("3_medina_arcades", 1203.5, 274.5, 1.6, 180, 0),
    ("7_haies_hameau", -238.5, 478.5, 7.0, 0, 30), ("7_lampadaire_clairval", -33.5, 527.5, 2.0, 315, -10),
    # dernier lot du 29/12 : marche d'accès de Clairval, épaves variées (casse vue de l'autre bout, rue de Port-Margot), brèche voulue de Radio, cour de la prison
    ("13_seuil_clairval", 119.5, 423.5, 2.0, 90, 8), ("13_epaves_casse_ouest", 318.5, 925.5, 3.2, 300, 10), ("13_epaves_bellerive", -470.5, 1500.5, 2.5, 90, 10),
    ("13_breche_radio", 1236.5, 1210.5, 2.0, 90, 0), ("13_cour_prison", 1622.5, -1045.5, 3.0, 90, 6),
]
# vues de bâtiments : (nom de vue, modèle, lieu préféré, genre de vue)
BATIMENTS = [
    ("3_escalier", "ancien_m1236_1657", None, "cote"), ("4_gravier_gare_fret", "gare_fret", None, "toit"), ("4_gravier_gare_grande", "gare_grande", None, "toit"),
    ("5_portes_logements_radio", "radio_tour_logements", None, "dedans"), ("5_portes_prison_aile_b", "prison_aile_b", None, "dedans"),
    ("6_meubles_tour", "ville_tour", None, "dedans"), ("6_meubles_silo", "silo_missile", None, "dedans"),
    ("12_carburant", "aero_carburant", None, "dedans"), ("12_casemate", "petit_blockhaus_casemate", None, "devant"), ("12_camping_accueil", "camping_accueil", None, "devant"),
    ("12_camping_epicerie", "camping_epicerie", None, "devant"),
    ("13_lits_dortoir", "ancien_170_527", None, "dedans"), ("13_lits_fort", "desert_fort", None, "dedans"), ("13_meubles_mine", "mine_combe", None, "dedans"),
    ("13_station_service", "petit_station_service", None, "dedans"),
]
ANCIENS = [("ancien_170_527", "clairval"), ("ancien_m101_m320", "aerodrome"), ("ancien_m1130_m1001", "tcherno"), ("ancien_m1437_m191", "belcourt"), ("ancien_222_481", "belcourt"),
           ("ancien_122_533", "port"), ("ancien_m1163_1580", "clairval"), ("ancien_m1138_1718", "clairval"), ("ancien_1030_m530", "aerodrome"), ("ancien_118_472", "tcherno")]


def vue(nom, x, y, z, la, ta, pose=None):
    """Premier tp à hauteur fixe, attente, puis la place exacte (`pose` : hauteur au-dessus du sol, sinon y donné)."""
    e = [{"console": "execute in minecraft:overworld run tp @j %.1f 150 %.1f %d %d" % (x, z, la, ta)}, {"attendre": 150}]
    if pose is None:
        e.append({"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %d %d" % (x, y, z, la, ta)})
    else:
        e.append({"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~%.1f ~ %d %d" % (x, z, pose, la, ta)})
    return e + [{"attendre": 20}, {"regard": [la, ta]}, {"attendre": 14}, {"capture": "corr_" + nom}]


def pose_de(poses, modele, lieu=None):
    l = [p for p in poses if p["nom"] == modele and p["notes"].get("entrees")]
    l.sort(key=lambda p: (p["ville"] != lieu, p["x"], p["z"]))
    return l[0] if l else None


def vues_batiment(nom, p, genre):
    ent = next((q for q in p["notes"]["entrees"] if q.get("principale")), p["notes"]["entrees"][0])
    ox, oz = VEC[ent["face"]]
    x, y, z = (ent["p"][i] + p[c] for i, c in enumerate("xyz"))
    la = LACET[(-ox, -oz)]
    if genre == "devant":
        return vue(nom, x + .5 + ox * 6, y, z + .5 + oz * 6, la, -4)
    if genre == "dedans":
        return vue(nom, x + .5 - ox * 1.5, y, z + .5 - oz * 1.5, la, 8)
    if genre == "toit":                                              # du dessus, de biais : le toit plat et ce qu'il y a dessous
        t = p["taille"]
        return vue(nom, p["x"] + t[0] / 2, p["y"] + t[1] + 8, p["z"] + t[2] + 6, 180, 45)
    # « cote » : de biais devant la porte, pour voir l'escalier extérieur
    return vue(nom, x + .5 + ox * 7 - oz * 5, y + 1, z + .5 + oz * 7 + ox * 5, (la + 35) % 360, -8)


def main():
    poses = json.load(open(ICI.parent / "sorties" / "poses.json", encoding="utf8"))
    e, manque = list(DEBUT), []
    for nom, x, z, dy, la, ta in DEHORS:
        e += vue(nom, x, 0, z, la, ta, pose=dy)
    for nom, modele, lieu, genre in BATIMENTS:
        p = pose_de(poses, modele, lieu)
        if p is None:
            manque.append(modele)
            continue
        e += vues_batiment(nom, p, genre)
    for modele, lieu in ANCIENS:                                     # les dix murs les plus touchés : devant et dedans, comme les photos d'origine
        p = pose_de(poses, modele, lieu)
        if p is None:
            manque.append(modele)
            continue
        e += vues_batiment("bat_%s_%s_1devant" % (p["ville"], modele), p, "devant") + vues_batiment("bat_%s_%s_2dedans" % (p["ville"], modele), p, "dedans")
    e += [{"console": "diag etat"}, {"attendre": 40}, {"fin": True}]
    d = {"_lisez_moi": ["Corrections de la revue du 29/12 : deux vues par point corrigé (grillages d'enceinte, épaves pleine taille, accès, gravier, portes, meubles, dehors,",
                        "bâtiments fabriqués repris), puis les dix anciens bâtiments aux murs les plus rapiécés, devant et dedans. Vision nocturne.",
                        "Écrit par outils/ile/revue/captures.py sur les poses du plan : à relancer après chaque plan."],
         "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": e}
    SCRIPT.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    print("%s : %d vues%s" % (SCRIPT.name, sum("capture" in q for q in e), " ; modèles absents du plan : " + ", ".join(manque) if manque else ""))


if __name__ == "__main__":
    main()
