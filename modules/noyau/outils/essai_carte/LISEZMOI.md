# Essai de l'enregistrement de la carte (24/12)

`Essai.java` lance le vrai code d'enregistrement de Minecraft 1.20.1 (Mohist 916, noms de Mojang), sans serveur : chaque
tronçon est enregistré, puis redemandé aussitôt, comme quand un joueur meurt ou se téléporte et revient. La relecture pose et
retire le repère `__context` sur un autre fil, exactement comme `ChunkMap.readChunk`.

| 2 000 tronçons | Écritures ratées | Illisibles sur le disque | Durée |
|---|---|---|---|
| Minecraft 1.20.1 (Mohist 916) | 715 | 715 | 5,5 s |
| Avec `TronconEnAttenteMixin` et `TronconEntierMixin` | 0 | 0 | 5,6 s |

« Avec » : les deux classes `IOWorker` et `RegionFileStorage` de Mohist recompilées avec le corps des deux mixins et la vraie
classe `EcritureTroncons`. Que les mixins se posent bien sur le serveur est vérifié par le démarrage strict
(`demarrage.yml`, `mixins_stricts`), et le jeu par `outils/capture/scripts/ci_allers_retours.json` et `ci_morts.json`.

Dans un vrai serveur, le cas est rare (une fois sur 40 morts dans nos essais) et Minecraft réécrit d'habitude le tronçon au
passage suivant ; mais un tronçon illisible relu avant est remplacé par un terrain neuf.

Lancer : `javac` puis `java -cp <Mohist aux noms de Mojang et ses bibliothèques> net.minecraft.world.level.chunk.storage.Essai 2000`.
