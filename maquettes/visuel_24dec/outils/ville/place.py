"""Place dans la grande texture des blocs : retire 29 images du pack « textures » que rien n'utilise (aucun modèle, aucun état de bloc, aucun code :
vérifié en lisant les 15 334 fichiers de tous les packs et mods). Elles sont encore rangées dans la grande texture pour rien : 390 144 points,
presque trois fois ce que prennent les dessins en plus des villes. Même méthode que atlases/blocks.json du pack « textures » ; aucune image effacée."""
INUTILES = ["urss", "portal", "normal", "stove", "washer", "television", "torch_on", "scarecrow", "computer", "web", "bathtub", "toilet", "brick", "bench", "brazier", "light",
            "shelf_1", "shelf_2", "shelf_3", "refrigerator", "bed_1", "boiler", "trash_can", "rail_activator", "drawer_1", "chair_1", "trapdoor", "sink_1", "test"]


def dessiner(lot):
    lot.json("minecraft/atlases/blocks.json", {"sources": [{"type": "filter", "pattern": {"namespace": "^minecraft$", "path": "^block/(?:%s)$" % "|".join(INUTILES)}}]})
