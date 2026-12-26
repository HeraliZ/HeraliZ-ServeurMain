"""Codes de terrain.npz : matières du dessus, biomes, types de forêt. Une matière = (blocs du dessus avec leur part, blocs de la sous-couche,
épaisseur de la sous-couche, couche fine de même matière). Épaisseur de 6 et plus : roche (une marche de 3 blocs y reste une paroi ombrée) ;
en dessous : sol meuble (toujours lissé en couches pleines par l'assembleur). Un seul bloc par matière : la variété vient des nappes, jamais d'un mélange bloc par bloc (effet damier). Sous une couche fine, on pose le premier bloc de la sous-couche : jamais de bloc d'herbe (il redevient de la terre à l'ombre), mais
un bloc vert sur toutes ses faces (mousse), sinon le flanc brun de la terre dessine des hachures à chaque marche."""
HERBE, HERBE_SECHE, TERRE, GRAVIER, ROCHE, SABLE, NEIGE, GRES, LITIERE, BOUE, SABLE_TASSE, HERBE_MORTE, GALETS, GLACE, FALAISE, MOUSSE, ROCHE_BRUNE, \
    CORNICHE_HERBE, CORNICHE_HERBE_BRUNE, CORNICHE_NEIGE, CORNICHE_NEIGE_BRUNE, CORNICHE_SABLE = range(22)



def _neige():
    """Couche fine de neige : celle de nos décors si elle est déclarée (ses côtés n'ont pas d'ombre), sinon celle de Minecraft."""
    try:
        import blocs
        return "d:couche_neige" if "heraliz_decors:couche_neige" in blocs.DEFS else "minecraft:snow"
    except ImportError: return "minecraft:snow"


NEIGE_FINE = _neige()
MATIERES = {
    HERBE: ("herbe", [("minecraft:grass_block", 1.0)], ["minecraft:moss_block", "minecraft:dirt"], 3, "d:couche_herbe"),
    HERBE_SECHE: ("herbe sèche", [("minecraft:grass_block", 1.0)], ["minecraft:moss_block", "minecraft:dirt"], 3, "d:couche_herbe"),
    TERRE: ("terre", [("minecraft:dirt", 1.0)], ["minecraft:dirt"], 3, "d:couche_terre"),
    GRAVIER: ("gravier", [("minecraft:gravel", 1.0)], ["minecraft:dirt", "minecraft:stone"], 2, "d:couche_gravier"),
    ROCHE: ("roche", [("minecraft:stone", 1.0)], ["minecraft:stone"], 9, "d:couche_roche"),
    SABLE: ("sable", [("minecraft:sand", 1.0)], ["minecraft:sand", "minecraft:sandstone"], 4, "d:couche_sable"),
    NEIGE: ("neige", [("minecraft:snow_block", 1.0)], ["minecraft:snow_block", "minecraft:dirt"], 3, NEIGE_FINE),
    GRES: ("grès", [("minecraft:sandstone", 1.0)], ["minecraft:sandstone"], 6, "d:couche_sable_tasse"),
    LITIERE: ("litière de forêt", [("d:litiere", 1.0)], ["d:litiere", "minecraft:dirt"], 3, "d:couche_litiere"),
    BOUE: ("boue de berge", [("minecraft:mud", 1.0)], ["minecraft:dirt"], 3, "d:couche_terre"),
    SABLE_TASSE: ("sable tassé", [("d:sable_tasse", 1.0)], ["minecraft:sand", "minecraft:sandstone"], 4, "d:couche_sable_tasse"),
    HERBE_MORTE: ("herbe jaunie (couleur donnée par le biome)", [("minecraft:grass_block", 1.0)], ["minecraft:dirt"], 3, "d:couche_herbe"),
    GALETS: ("galets", [("minecraft:gravel", 1.0)], ["minecraft:gravel", "minecraft:stone"], 2, "d:couche_gravier"),
    GLACE: ("glace", [("minecraft:packed_ice", 1.0)], ["minecraft:packed_ice", "minecraft:stone"], 3, None),
    MOUSSE: ("mousse", [("d:mousse_sol", 1.0)], ["d:mousse_sol", "minecraft:dirt"], 3, "d:couche_mousse"),
    FALAISE: ("falaise", [("minecraft:stone", 1.0)], ["minecraft:stone"], 9, "d:couche_roche"),
    ROCHE_BRUNE: ("roche brune, par bancs", [("minecraft:andesite", 1.0)], ["minecraft:andesite"], 9, "d:couche_roche"),
    # bord d'une paroi : le dessus du lieu, la roche nue juste dessous sur toute la hauteur
    CORNICHE_HERBE: ("bord de falaise en herbe", [("minecraft:grass_block", 1.0)], ["minecraft:stone"], 9, "d:couche_herbe"),
    CORNICHE_HERBE_BRUNE: ("bord de falaise en herbe, roche brune", [("minecraft:grass_block", 1.0)], ["minecraft:andesite"], 9, "d:couche_herbe"),
    CORNICHE_NEIGE: ("bord de falaise enneigé", [("minecraft:snow_block", 1.0)], ["minecraft:stone"], 9, NEIGE_FINE),
    CORNICHE_NEIGE_BRUNE: ("bord de falaise enneigé, roche brune", [("minecraft:snow_block", 1.0)], ["minecraft:andesite"], 9, NEIGE_FINE),
    CORNICHE_SABLE: ("bord de falaise en sable", [("minecraft:sandstone", 1.0)], ["minecraft:sandstone"], 9, "d:couche_sable"),
}
BIOMES = ["minecraft:ocean", "minecraft:deep_ocean", "minecraft:beach", "minecraft:river", "minecraft:plains", "minecraft:forest", "minecraft:birch_forest", "minecraft:taiga",
          "minecraft:desert", "minecraft:savanna", "minecraft:snowy_plains", "minecraft:snowy_beach", "minecraft:ocean", "minecraft:swamp",
          "minecraft:wooded_badlands", "minecraft:stony_peaks"]                 # herbe jaunie de la zone morte ; herbe un peu sèche (il y pleut comme en plaine)
ESSENCES = ["aucune", "feuillus (chêne, hêtre)", "bouleaux", "pins", "sapins", "mixte", "morte", "palmiers", "sapins enneigés", "saules et aulnes"]
