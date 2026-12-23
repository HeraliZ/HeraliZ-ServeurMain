# Bases et construction : fluidité (deuxième passage, 23/12)

Relecture indépendante de tout `modules/bases` sous l'angle des lags : côté joueur (images par seconde, réaction) et
côté serveur (TPS). Cas visé : 40 clans, bases de 50 à 800 pièces, 30 joueurs autour d'un raid.

**Comment lire les chiffres.** Ils viennent de petits programmes qui font tourner les vraies classes du mod, hors du
jeu, sur une machine lente et partagée (2,1 GHz). Le vrai serveur et le PC d'un joueur vont environ deux fois plus vite :
c'est une estimation, pas une mesure. **Rien n'a été testé en jeu.** « 46 / 200 / 800 » = taille de la base en pièces ; deux
bases de 800 ont été essayées, une en triangles et une en carrés.

## 1. Comment ça marche

- Toute une base est faite d'un seul bloc, `crac:structure`. Chaque case retient les morceaux de pièces qui la
  traversent. Une pièce occupe environ 14 cases ; une base de 800 pièces, 6 600 à 8 300 cases sur 4 tronçons.
- La vérité est dans un fichier du serveur (`crac_buildings`) : liste des pièces, vie, propriétaire. Les blocs du monde
  n'en sont que la copie visible.
- Plan en main, le jeu du joueur calcule l'accrochage à chaque image, puis le verdict (bleu ou rouge) au plus 20 fois par
  seconde, avec les mêmes règles que le serveur. Au clic, il envoie la pièce et attend la réponse.
- Le serveur vérifie, pose, recalcule la solidité de tout le bâtiment, met à jour les cases changées.
- Pièces, murs et portes sont dessinés avec le terrain : aucun dessin par pièce et par image. Seuls les coffres,
  l'armoire, le cœur du clan et les échelles ont leur propre dessin, limité en distance.
- Une passe d'entretien par minute : paiement, réparation, usure. Elle est étalée sur plusieurs ticks.
- Usure : 10 % de la vie par heure, puis 5 % sous 30 %, soit environ 13 h pour une base sans entretien.

## 2. Liens avec les autres mods

- **Clans** : à qui est la zone, droits, cœur du clan, base réservée 24 h après un raid.
- **Anticheat (anti-ESP)** : lit la forme des murs de base sur le fil du serveur (`StructuresCrac`).
- **Loot, zombies, vitres (Tactique), frappes aériennes, crash d'hélico, largages, table d'armurier** : demandent « à qui est
  cette case » (`ClaimManager.getAt`). Coût mesuré : **0,065 µs** par demande avec 40 bases. Aucun problème, même des milliers de fois.
- **HeraliZ Utils (lueur dans les bases)** : une demande par tick chez le joueur, sur une courte liste. Rien à gagner.
- **Zombies** : le bloc de base répond « infranchissable » sans calculer de forme (`StructureBlock.isPathfindable`). Leurs
  recherches de chemin ne coûtent rien de plus près d'une base.

## 3. Ce que ça coûte

### Côté joueur

| Quoi | Cas normal | Pire cas | Avis |
|---|---|---|---|
| Accrochage du fantôme, à chaque image | 3 à 85 µs | 370 µs (99 %) | bon |
| Verdict bleu ou rouge, 20 fois par seconde | 0,4 à 67 µs | 1,1 ms (99 %) | bon |
| Dessin du fantôme, à chaque image | 0,15 ms | 0,3 ms (1 081 faces) | bon |
| Solidité pour le fantôme, 2 fois par seconde | 0,04 à 0,9 ms, toutes les bases en vue | 3 à 4 ms avec 4 grosses bases | **corrigé** : une seule base |
| Arrivée près d'une base (copie des pièces) | 0,6 à 1,3 ms | 5,5 ms, étalé par tronçon | bon |
| Téléchargement d'une base | 2 à 13 Ko | 61 Ko | bon |
| Terrain redessiné après une pose, une casse, une porte | en fond | 3 à 12 ms pour la base entière, en fond | bon : ne bloque jamais l'image |
| Faces dessinées | 5 800 (46 pièces) | 188 000 (800 en triangles), 6 à 15 Mo | acceptable, gain possible plus tard |
| Marcher dans une base (collisions) | 6 à 8 µs par déplacement | 64 µs | bon |
| Zone rouge, plan en main | 0 | 2 à 5 ms (estimé), une fois tous les 16 blocs | petit |

**Du clic à la pièce visible** (calculé) : 120 à 145 ms à 30 ms de ping, 150 à 175 ms à 60, 210 à 235 ms à 120. Le jeu attend
la réponse du serveur, comme Rust ; le bras bouge tout de suite, le son vient avec la pièce. Un clic = une pièce, 5 par
seconde au plus ; maintenir le clic ne répète pas.

### Côté serveur

| Quoi | Cas normal | Pire cas | Avis |
|---|---|---|---|
| Poser une pièce (règles, solidité, puis blocs estimés à 0,3 ms) | 0,3 à 0,5 ms | 1,2 ms (base de 800) | bon |
| Un C4 qui détruit une pièce (8 à 17 cases changées) | 0,2 à 1,2 ms | 3,2 ms | bon |
| Effondrement complet de 800 pièces | rare | 35 à 110 ms + 60 à 100 ms de blocs (estimé) | acceptable |
| Tronçons d'une base qui se chargent | 2 à 9 ms | première base après un démarrage, avant : 290 à 370 ms d'un coup ; maintenant 73 à 94 ms, **2 ms par tick au plus** | **corrigé** |
| Base abandonnée qui finit de s'user | rien | avant : 837 à 1 217 ms d'un coup ; maintenant 9 à 14 ms par tick, plus environ 5 ms de blocs (estimé), pendant 32 ticks | **corrigé** |
| Passe d'entretien, 40 bases (32 000 pièces), estimé sur le code | 0,1 à 0,2 ms par tick | une quarantaine de ticks par minute | bon |
| Marcher dans une base (10 µs par recherche, mesuré ; 6 recherches par déplacement, estimé) | 0,06 ms par joueur et par tick | 1,8 ms par tick à 30 joueurs | bon |
| Anti-ESP près d'une base | 0 | avant : 17 à 70 ms en un tick ; maintenant 2 ms par tick | **corrigé** (autre relecteur) |
| Joueur qui arrive près d'une base | 1 à 2 ms | 5,7 ms, étalé par tronçon | bon |
| Sauvegarde automatique, 40 bases de 800 | 25 à 28 ms toutes les 10 min | 51 à 90 ms si tout a changé | acceptable |
| Écriture sur le disque | 0,16 à 0,2 s, en fond | 0,5 Mo | bon |
| Démarrage, 40 bases de 800 | 1 à 1,2 s | | bon |
| Masque des zones interdites | au démarrage | avant : 271 ms au premier plan en main | **corrigé** |

Siège de zombies : coupé, sort tout de suite. Carrières, protections, tutoriel, ramassage des objets : lus, ils ne font
rien quand il n'y a rien à faire.

**Bilan d'un raid à 30 joueurs autour d'une base de 800 pièces** (la plus mauvaise seconde, cette machine) : collisions
1,8 ms, anti-ESP 2 ms, vérification 2 ms, un C4 3 ms, soit moins de 9 ms par tick. Sur le vrai serveur : environ 6 ms (les deux
limites de 2 ms ne changent pas).

### Preuves venues du vrai serveur

Deux rapports de blocage automatiques confirment les défauts, avec UN seul joueur connecté :
- 27/11 : **741 ms** de gel, 100 % dans la vérification des murs d'une base qui se charge ;
- 30/11 : **271 ms** de gel, 97 % dans la lecture du masque des zones interdites.

### Les 10 gains, du plus rentable au moins rentable

1. Vérification des murs étalée et calculée sans construire de formes. Fait par l'autre relecteur, contrôlé ici.
2. Base abandonnée : pièces retirées par lots. Fait (mon patch).
3. `/wipe serveur` et effacement d'une base : 11 à 25 fois moins de calcul pour une base de 800 pièces. Fait (même patch).
4. Limite de 2 ms par tick pour l'anti-ESP. Fait par un autre relecteur.
5. Masque des zones lu au démarrage. Fait par l'autre relecteur.
6. Clics de pose perdus quand le serveur a un à-coup. Fait (mon patch).
7. Solidité du fantôme : une seule base. Fait (mon patch).
8. Son et fantôme plein dès le clic : 100 à 200 ms de mieux au ressenti. **Question au propriétaire** (partie 7).
9. Ne pas dessiner les faces collées entre deux pièces : utile aux petites cartes graphiques. Après l'ouverture.
10. Formes des murs : ne refaire que ceux près de l'objet posé, pas toutes les bases. Après l'ouverture.

## 4. Défauts trouvés

Les chemins partent de `modules/bases/src/`.

| Gravité | Où | Ce qui arrive | État |
|---|---|---|---|
| IMPORTANT | `StructureIntegrity.verifyBlocks` | On arrive près d'une grosse base : tout le serveur gèle (741 ms relevés). | corrigé |
| IMPORTANT | `ClaimMaintenanceManager.java:408` | Une base sans entretien arrive à 0 : 350 à 650 pièces partent dans le même tick, chacune refait seule tout le calcul du bâtiment. Environ 0,5 à 0,7 s de gel, à chaque base abandonnée. | corrigé (mon patch) |
| IMPORTANT | `EffacerBase.java:220`, appelé par `WipeBases.java:70` | `/wipe serveur` effaçait les bases pièce par pièce, en un seul tick : 20 à 30 s estimées pour 40 grosses bases (3 à 6 s maintenant, hors vidage des coffres), alors que le serveur se coupe de lui-même à 60 s. | corrigé (mon patch) |
| IMPORTANT | `ZonesConstruction.java:96` | Premier plan de construction en main après un redémarrage : 271 ms de gel pour tous. | corrigé |
| IMPORTANT | anticheat, `StructuresCrac.java:124` | Jusqu'à 1 024 formes de murs calculées dans un tick : 17 à 70 ms. | corrigé |
| PETIT | `C2SPlacePieceTraitement.java:36` | Le serveur a un à-coup, deux clics bien espacés sont traités ensemble : le deuxième est refusé sans un mot. Simulation : 1,7 % des clics rapides avec 2 % de ticks à 120 ms, 7,2 % en gros raid. | corrigé (mon patch) : 0 % |
| PETIT | `MirrorStability.java:32` | Pendant la construction, le jeu recalculait la solidité de toutes les bases en vue. | corrigé (mon patch) |
| PETIT | `ZonesInterdites.java:130` | Plan en main dans une zone rouge : 6 400 colonnes de sol relues tous les 16 blocs. | laissé, voir partie 5 |

**Contrôle des corrections de l'autre relecteur** : j'ai comparé l'ancien et le nouveau calcul des faces sur 212 542 cases à
une pièce (les 14 sortes, toutes les orientations, tous les états) et 139 985 cases à plusieurs pièces : **0 différence**. Le
module entier compile avec mes trois patchs et ses corrections : 500 classes, 0 erreur.

### Patchs : à appliquer ou non

Dossier : `/tmp/claude-0/s/673933148454/scratchpad/p6_bases_fluidite/`.

| Patch | Gravité | Gain mesuré | À appliquer |
|---|---|---|---|
| `3_usure_par_lots.patch` | IMPORTANT | base de 800 : 837 à 1 217 ms d'un coup, puis 9 à 14 ms par tick | oui, **déjà fait** |
| `5_clic_de_pose.patch` | PETIT | clics perdus : 1,7 à 7,2 %, puis 0 % (simulation) | oui, **déjà fait** |
| `6_stabilite_du_fantome.patch` | PETIT | 0,9 ms au lieu de 3 à 4 ms, 2 fois par seconde | oui, **déjà fait** |
| `1_verification_etalee`, `2_faces_en_bits`, `4_zones_au_demarrage` (rangés dans `pas_a_appliquer/`) | | même défaut déjà corrigé autrement | **non** |
| Garder les bords des pièces en mémoire (différence entre `2_` et la version en place) | IDÉE | base de 800 rechargée : 5 à 9 ms au lieu de 29 à 30 ms, déjà étalés à 2 ms par tick | **non** : rien à voir en jeu, jusqu'à 11,5 Mo de mémoire en plus |
| Son dès le clic | IDÉE | 100 à 200 ms au ressenti | **question au propriétaire** |

## 5. Pas logique ou à améliorer

Rien d'urgent, tout peut attendre l'ouverture.

- **Faces cachées entre pièces** : deux murs collés dessinent aussi leurs faces qui se touchent.
- **`Adosse.java:90`** : un seul compteur pour toutes les bases. Poser un coffre chez un clan fait refaire, à la demande, les
  formes de murs de tous les autres. Borne haute : 0,5 à 1 ms par tick avec 50 joueurs dans des bases.
- **`ZonesInterdites.java:130`** : garder les hauteurs de sol déjà lues quand on avance de 16 blocs éviterait 80 % du travail.
- **`StructureService.eraseBlocks`** : une case partagée par plusieurs pièces est réécrite plusieurs fois pendant un
  effondrement. L'écrire une seule fois éviterait ce travail en double (gain pas mesuré).
- **Grosse chute** : 40 particules et un son par pièce. Un plafond allégerait les PC faibles, mais ça se verrait.

## 6. À nettoyer

- `StructureBlock.stateFor` (`StructureBlock.java:113`) : plus appelé nulle part, essais compris, depuis la correction des
  faces. À retirer après l'ouverture.
- Le message « blocs que le fichier ne connaît pas » compte maintenant par paquet de 8 et n'est écrit qu'une fois : le
  nombre affiché ne veut plus rien dire. Seulement un journal, aucun effet en jeu.

## 7. À décider par le propriétaire

1. **Veux-tu entendre le son de pose dès le clic, sans attendre le serveur ?** Conseil : oui, après l'ouverture. La
   construction paraîtra plus vive (100 à 200 ms). Risque : si le serveur refuse la pièce, le son aura joué pour rien.
2. **Une base abandonnée s'écroule maintenant du haut vers le bas, en 2 secondes environ.** Avant, tout partait d'un coup avec
   un gel. Conseil : garder.

## 8. À tester en jeu

1. Redémarrer le serveur, se téléporter près d'une grosse base : aucun gel, murs complets, pas de trou.
2. Prendre le plan de construction juste après un redémarrage : aucun gel.
3. Poser 20 pièces aussi vite que possible, serveur chargé : aucune pièce ne manque.
4. Viser une base puis une autre avec le plan : le bleu et le rouge restent justes.
5. C4 sur un mur du rez-de-chaussée d'une base de 3 étages : ce qui n'est plus tenu tombe, sans à-coup.
6. Serveur d'essai, usure réglée très haut, base sans entretien : elle part du haut vers le bas, sans gel ; coffres renversés
   au sol comme avant.
7. Serveur d'essai, plusieurs bases, puis `/wipe serveur` : durée, et plus aucun bloc de base ensuite.

**Pas testé en jeu : tout ce rapport.** Restent des estimations : le rapport de vitesse avec le vrai serveur, le temps
d'écriture des blocs, la durée de `/wipe serveur`, la zone rouge. Pour les mesurer : `/diag profil` pendant les essais 1, 5 et 6.
