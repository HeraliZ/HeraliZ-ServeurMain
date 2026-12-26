"""Nouveaux blocs de construction (heraliz_decors) : identifiants figés, posables tout de suite ; `apercu` : bloc existant montré tant que la vraie texture n'est pas là."""
import json
from pathlib import Path
N = {}
def cube(l):
    for x in l.strip().split("\n"):
        n, ap, d = [y.strip() for y in x.split("|")]
        N["heraliz_decors:" + n] = {"p": {}, "plein": True, "opaque": True, "apercu": ap, "note": d}
def trio(l):
    for x in l.strip().split("\n"):
        n, ap, ape, apd, d = [y.strip() for y in x.split("|")]
        N["heraliz_decors:" + n] = {"p": {}, "plein": True, "opaque": True, "apercu": ap, "note": d}
        N["heraliz_decors:" + n + "_escalier"] = {"p": {"facing": ["north", "east", "south", "west"], "half": ["bottom", "top"], "shape": ["straight", "inner_left", "inner_right", "outer_left", "outer_right"],
                                                 "waterlogged": ["false", "true"]}, "plein": False, "opaque": False, "apercu": ape, "note": d}
        N["heraliz_decors:" + n + "_dalle"] = {"p": {"type": ["bottom", "top", "double"], "waterlogged": ["false", "true"]}, "plein": False, "opaque": False, "apercu": apd, "note": d}
trio("""
tuile_brune|minecraft:mud_bricks|minecraft:mud_brick_stairs|minecraft:mud_brick_slab|toit : tuiles de terre cuite brunes, patinées, un peu de mousse (jamais orange)
tuile_grise|minecraft:deepslate_bricks|minecraft:deepslate_brick_stairs|minecraft:deepslate_brick_slab|toit : tuiles gris-brun, plus claires que l'ardoise
bardeau|minecraft:spruce_planks|minecraft:spruce_stairs|minecraft:spruce_slab|toit de chalet : bardeaux de bois gris argenté
tole_grise|minecraft:smooth_stone|minecraft:stone_stairs|minecraft:smooth_stone_slab|toit : tôle ondulée galvanisée, coulures de rouille discrètes
chaume|minecraft:hay_block|minecraft:oak_stairs|minecraft:oak_slab|toit de chaume brun-gris
""")
cube("""
enduit_gris|minecraft:light_gray_concrete|façade : enduit gris clair chaud
enduit_terre|minecraft:white_terracotta|façade : enduit taupe
bardage_blanc|minecraft:birch_planks|clins de bois peints blancs, peinture écaillée
bardage_gris|minecraft:spruce_planks|clins de bois gris
bardage_rouge|minecraft:mangrove_planks|clins de bois rouge sombre passé (granges, chalets)
pierre_seche|minecraft:cobblestone|moellons de pierre calcaire, joints creux
brique_claire|minecraft:mud_bricks|brique beige rosé, joints clairs
carrelage_blanc|minecraft:quartz_block|petits carreaux blancs, joints gris (salle de bain, cuisine)
carrelage_damier|minecraft:smooth_quartz|sol en damier noir et blanc cassé, usé
carrelage_vert|minecraft:cyan_terracotta|carreaux vert d'eau (hôpital, piscine)
linoleum_gris|minecraft:smooth_stone|sol souple gris moucheté (école, hôpital)
linoleum_vert|minecraft:green_terracotta|sol souple vert passé
moquette_grise|minecraft:gray_wool|moquette de bureau
moquette_rouge|minecraft:red_terracotta|moquette d'hôtel, motif discret
parquet_clair|minecraft:birch_planks|parquet à bâtons rompus, clair
parquet_sombre|minecraft:dark_oak_planks|parquet à bâtons rompus, foncé
papier_peint_fleurs|minecraft:white_terracotta|papier peint crème à petites fleurs
papier_peint_rayures|minecraft:light_gray_terracotta|papier peint à rayures bleu gris
papier_peint_vert|minecraft:green_terracotta|papier peint vert sauge à motif
papier_peint_enfant|minecraft:light_blue_terracotta|papier peint bleu pâle à étoiles
lambris_blanc|minecraft:smooth_quartz|soubassement en bois peint blanc
plafond_dalles|minecraft:smooth_quartz|dalles de faux plafond, trame métallique
beton_peint_vert|d:beton_banche|béton à soubassement peint vert (couloirs militaires, école)
beton_peint_bleu|d:beton_banche|béton à soubassement peint bleu gris
mur_serveurs|d:tole_larmee|paroi technique grise à chemins de câbles
sol_technique|minecraft:light_gray_concrete|dalles de plancher technique, certaines grilles
""")
# sols naturels
cube("""
litiere|minecraft:podzol|sol de forêt : feuilles mortes, aiguilles, brins de mousse et d'herbe (teinte fixe, brun-vert)
mousse_sol|minecraft:moss_block|tapis de mousse irrégulier (ville envahie, sous-bois humides)
bitume_fissure|minecraft:gray_concrete|asphalte fendu, herbes dans les fentes (ville envahie)
trottoir_envahi|minecraft:stone_bricks|dalles de trottoir disjointes, mousse et herbes entre les joints
""")
for _n, _a in (("litiere", "minecraft:podzol"), ("mousse", "minecraft:moss_block"), ("neige", "minecraft:snow_block"), ("paves_medina", "d:paves_medina"), ("dallage_sable", "d:dallage_sable")):
    N["heraliz_decors:couche_" + _n] = {"p": {"niveau": [str(i) for i in range(1, 9)]}, "plein": False, "opaque": False, "apercu": "d:couche_terre", "note": "couche fine de " + _a}
# couche fine avec une plante dessus, dans la même case (demande de l'équipe terrain) : ne reçoit rien d'autre, même collision que la couche seule
N["heraliz_decors:couche_touffe"] = {"p": {"niveau": [str(i) for i in range(1, 9)], "sol": ["herbe", "litiere"], "plante": ["herbe", "fougere", "fleur_jaune", "fleur_blanche"]},
                                     "plein": False, "opaque": False, "apercu": "d:couche_herbe", "note": "couche d'herbe ou de feuilles mortes, et une plante dessus"}
# pièces en pente, lisses, qui se suivent de bloc en bloc (à la place des cubes en escalier) ; mode d'emploi et aides de pose : diagonales.py
_CO, _EAU, _P = ["north", "east", "south", "west"], ["false", "true"], ["1x1", "1x2_bas", "1x2_haut", "2x1_bas", "2x1_haut", "plate", "droite"]
_B = ["plate_bas", "droite_bord"]                                           # poutres et treillis seulement : sur le bord de la case, à la suite d'une pente
for _m, _a in (("acier", "d:treillis_acier"), ("rouille", "minecraft:brown_terracotta"), ("jaune", "minecraft:yellow_terracotta"), ("beton", "d:beton_banche"), ("rouge", "d:treillis_rouge"), ("blanc", "d:enduit_blanc"), ("bois", "minecraft:spruce_planks")):
    N["heraliz_decors:poutre_pente_" + _m] = {"p": {"facing": _CO, "pente": _P + _B + ["plate_haut", "croisee"], "bout": ["non", "bas", "haut", "deux"], "waterlogged": _EAU}, "plein": False, "opaque": False, "apercu": _a, "note": "barre lisse en pente, monte vers facing"}
    if _m not in ("beton", "blanc"):
        if _m != "bois":
            N["heraliz_decors:treillis_pente_" + _m] = {"p": {"facing": _CO, "pente": _P + _B, "waterlogged": _EAU}, "plein": False, "opaque": False, "apercu": _a, "note": "treillis d'un bloc de côté, en pente, droit ou debout"}
        for _t in (3, 4) if _m != "rouge" else ():
            N["heraliz_decors:poutre_croix_%s_%d" % (_m, _t)] = {"p": {"facing": _CO, "partie": [str(i) for i in range(8)], "waterlogged": _EAU}, "plein": False, "opaque": False, "apercu": _a,
                                                                "note": "grande croix de %d x %d blocs (à poser avec diagonales.croix)" % (_t, _t)}
N["heraliz_decors:cable_pente"] = {"p": {"facing": _CO, "pente": _P + ["1x4_%d" % i for i in (1, 2, 3, 4)], "suspente": _EAU}, "plein": False, "opaque": False, "apercu": "minecraft:chain", "note": "câble de pont, suspente ; sans collision"}
_N8, _P4 = [str(i) for i in range(1, 9)], [str(i) for i in range(5)]          # passerelles de corde : à poser avec passerelle.py
N["heraliz_decors:passerelle_tablier"] = {"p": {"facing": _CO, "niveau": _N8, "pente": _P4, "traverse": _EAU, "trouee": _EAU}, "plein": False, "opaque": False, "apercu": "minecraft:spruce_slab", "note": "planches de passerelle, en pente douce (à poser avec passerelle.py)"}
N["heraliz_decors:passerelle_corde"] = {"p": {"facing": _CO, "niveau": _N8, "pente": _P4, "cote": ["gauche", "droite"], "montant": _EAU}, "plein": False, "opaque": False, "apercu": "minecraft:chain", "note": "cordes d'un bord de passerelle, dans la case au-dessus des planches ; sans collision"}
N["heraliz_decors:passerelle_poteau"] = {"p": {"facing": _CO, "cote": ["gauche", "droite"]}, "plein": False, "opaque": False, "apercu": "minecraft:spruce_fence", "note": "poteau d'amarrage d'une passerelle, posé sur le sol à chaque tête"}
N["heraliz_decors:glacons"] = {"p": {}, "plein": False, "opaque": False, "apercu": "minecraft:pointed_dripstone[vertical_direction=down]", "note": "trois ou quatre glaçons fins pendus au plafond (à poser sous un bloc) ; sans collision"}
N["heraliz_decors:glace_claire"] = {"p": {}, "plein": True, "opaque": False, "apercu": "minecraft:light_blue_stained_glass", "note": "glace lisse, bleu clair, translucide, sans cadre : bloc à bloc, d'un seul tenant ; le jour passe au travers"}
# industrie
cube("""
treillis_acier|d:barreaux|charpente métallique ajourée : croix de Saint-André dans un cadre, gris acier (cube_all, découpé, sans face cachée entre voisins)
treillis_rouge|d:barreaux|la même, peinture rouge un peu passée
panneau_dore|minecraft:yellow_terracotta|panneaux d'aluminium anodisé jaune sourd, joints fins, sans brillance (couloir de la centrale)
""")
cube("""
panneau_cadrans|minecraft:light_gray_concrete|tôle gris clair des années 70 : rangées de petits cadrans ronds à aiguille, interrupteurs, voyants éteints ; joint fin, se répète
panneau_synoptique|minecraft:cyan_terracotta|tôle vert d'eau passé, lignes blanches et symboles simples (vannes, cuves) comme un schéma d'usine, aucun texte
""")
for _n in ("treillis_acier", "treillis_rouge"):
    N["heraliz_decors:" + _n]["opaque"] = False
for _n in ("jaune", "gris"):
    N["heraliz_decors:gros_tuyau_" + _n] = {"p": {k: ["false", "true"] for k in ("north", "east", "south", "west", "up", "down")}, "plein": False, "opaque": False, "apercu": "d:conduit",
                                           "note": "gros tuyau " + _n + " : même forme et mêmes raccords que d:conduit, section 12 x 12 pixels, bride de 14 au bout"}
N["heraliz_decors:garde_corps_gris"] = {"p": {k: ["false", "true"] for k in ("north", "east", "south", "west")}, "plein": False, "opaque": False, "apercu": "d:garde_corps",
                                       "note": "garde-corps en métal gris propre, sans rouille (bunkers, tour, base arctique) : même forme et mêmes côtés que d:garde_corps"}
# toits sous la neige (Belcourt, arctique) : escalier et dalle de la texture du bloc de neige de Minecraft (le bloc plein est minecraft:snow_block)
trio("neige|minecraft:snow_block|minecraft:quartz_stairs|minecraft:smooth_quartz_slab|neige épaisse posée sur un toit en pente")
del N["heraliz_decors:neige"]
json.dump(N, open(Path(__file__).with_name("blocs_neufs.json"), "w"), ensure_ascii=False, indent=0)
print(len(N), "blocs neufs")
