"""Codes de terrain.npz : matières du dessus, biomes, types de forêt. Une matière = (blocs du dessus avec leur part, blocs de la sous-couche,
épaisseur de la sous-couche, couche fine de même matière). Sous une couche fine, on pose le premier bloc de la sous-couche (jamais d'herbe)."""
HERBE, HERBE_SECHE, TERRE, GRAVIER, ROCHE, SABLE, NEIGE, GRES, LITIERE, BOUE, SABLE_TASSE, HERBE_MORTE, GALETS, GLACE, FALAISE, MOUSSE = range(16)
MATIERES = {
    HERBE: ("herbe", [("minecraft:grass_block", 1.0)], ["minecraft:dirt"], 3, "d:couche_herbe"),
    HERBE_SECHE: ("herbe sèche", [("minecraft:grass_block", 1.0)], ["minecraft:dirt"], 3, "d:couche_herbe"),
    TERRE: ("terre", [("minecraft:dirt", 0.7), ("minecraft:coarse_dirt", 0.3)], ["minecraft:dirt"], 3, "d:couche_terre"),
    GRAVIER: ("gravier", [("minecraft:gravel", 0.8), ("minecraft:coarse_dirt", 0.2)], ["minecraft:dirt", "minecraft:stone"], 2, "d:couche_gravier"),
    ROCHE: ("roche", [("minecraft:stone", 0.72), ("minecraft:andesite", 0.28)], ["minecraft:stone"], 4, "d:couche_roche"),
    SABLE: ("sable", [("minecraft:sand", 1.0)], ["minecraft:sand", "minecraft:sandstone"], 4, "d:couche_sable"),
    NEIGE: ("neige", [("minecraft:snow_block", 1.0)], ["minecraft:snow_block", "minecraft:dirt"], 3, "minecraft:snow"),
    GRES: ("grès", [("minecraft:smooth_sandstone", 0.6), ("minecraft:sandstone", 0.4)], ["minecraft:sandstone"], 6, "d:couche_sable_tasse"),
    LITIERE: ("litière de forêt", [("d:litiere", 1.0)], ["minecraft:dirt"], 3, "d:couche_litiere"),
    BOUE: ("boue de berge", [("minecraft:mud", 0.6), ("minecraft:dirt", 0.4)], ["minecraft:dirt"], 3, "d:couche_terre"),
    SABLE_TASSE: ("sable tassé", [("d:sable_tasse", 0.7), ("minecraft:sand", 0.3)], ["minecraft:sand", "minecraft:sandstone"], 4, "d:couche_sable_tasse"),
    HERBE_MORTE: ("herbe jaunie (couleur donnée par le biome)", [("minecraft:grass_block", 1.0)], ["minecraft:dirt"], 3, "d:couche_herbe"),
    GALETS: ("galets", [("minecraft:gravel", 0.6), ("minecraft:cobblestone", 0.2), ("minecraft:mossy_cobblestone", 0.2)], ["minecraft:gravel", "minecraft:stone"], 2, "d:couche_gravier"),
    GLACE: ("glace", [("minecraft:packed_ice", 1.0)], ["minecraft:packed_ice", "minecraft:stone"], 3, None),
    MOUSSE: ("mousse", [("d:mousse_sol", 1.0)], ["minecraft:dirt"], 3, "d:couche_mousse"),
    FALAISE: ("falaise", [("minecraft:stone", 0.55), ("minecraft:andesite", 0.30), ("minecraft:tuff", 0.15)], ["minecraft:stone"], 8, "d:couche_roche"),
}
BIOMES = ["minecraft:ocean", "minecraft:deep_ocean", "minecraft:beach", "minecraft:river", "minecraft:plains", "minecraft:forest", "minecraft:birch_forest", "minecraft:taiga",
          "minecraft:desert", "minecraft:savanna", "minecraft:snowy_plains", "minecraft:snowy_beach", "minecraft:ocean", "minecraft:swamp",
          "minecraft:wooded_badlands", "minecraft:stony_peaks"]                 # herbe jaunie de la zone morte ; herbe un peu sèche (il y pleut comme en plaine)
ESSENCES = ["aucune", "feuillus (chêne, hêtre)", "bouleaux", "pins", "sapins", "mixte", "morte", "palmiers", "sapins enneigés", "saules et aulnes"]
