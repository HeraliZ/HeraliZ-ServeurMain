# Démembrement des zombies : règles proposées

Images : `planches/planche_demembrement.jpg` (étapes), `planche_zombies_v2.jpg` (les huit zombies), `gros_plans.jpg`.
Rien n'est fait dans le jeu : ce sont des règles à valider. Tous les nombres seront réglables sans nouvelle version.

## Les règles, en français simple

Aujourd'hui, un marcheur (30 points de vie) tombe en 3 balles de fusil 5,56 au corps, ou en 1 à la tête. **Ça ne change pas.**
Ce qui change : une balle dans une jambe ou un bras lui enlève moins de vie (un tiers), mais abîme le membre. On choisit donc :
le tuer vite (corps, tête) ou le ralentir (jambe).

**Jambe** (marcheur ou coureur, fusil 5,56)

| Balles dans la même jambe | Ce qu'on voit | Effet |
|---|---|---|
| 1 | la chair éclate, on voit l'os | aucun |
| 2 | l'os casse | il boite : vitesse divisée par 2, il ne court plus |
| 4 | la jambe part | il rampe : très lent, il tape bas et 2 fois moins fort |

**Bras**, mêmes étapes : 1 balle, os à nu ; 3 balles, bras arraché au coude. Un bras en moins : dégâts divisés par 2.
Les deux : il ne peut plus que mordre, de tout près.

**Tête**
- Un tir qui ne le tue pas (petite arme, costaud) : la moitié du crâne part. Il continue, mais voit deux fois moins loin.
- Un tir mortel : la tête part. **Une fois sur trois**, il marche encore 4 à 8 secondes, à l'aveugle, en frappant devant lui,
  puis s'écroule. La moindre balle le finit. Le reste du temps, il tombe tout de suite.
- Fusil de précision : il tombe toujours tout de suite (votre règle du 18/11 : une tête au sniper tue).

**Selon l'arme**
- Pistolet, pistolet-mitrailleur : il faut environ deux fois plus de balles.
- Fusil à pompe de près : un coup casse la jambe ou arrache le bras. De loin : il abîme seulement la chair.
- Fusil de précision : un coup arrache le membre.
- Hache, machette, batte : pas de démembrement au début (elles ne disent pas quelle partie est touchée).
- Le costaud (60 points de vie) : deux fois plus de balles à chaque étape.

**Quand meurt-il vraiment ?** Quand sa vie est à zéro, comme aujourd'hui. Perdre une jambe ou un bras ne le tue pas. Aucun
membre ne repousse. **Le butin ne change pas** : un seul tirage par zombie, à sa vraie mort, pour le joueur qui l'a tué (donc aussi pour celui
qui a fait sauter la tête).

## Trois questions

1. Sans tête, il marche encore : **une fois sur trois** (proposé), toujours, ou rarement ?
2. Une jambe perdue : il **rampe** (proposé) ou il meurt ?
3. Un membre arraché : il **disparaît en 2 secondes** (proposé, le plus léger) ou il reste par terre 10 secondes ?

## Partie technique (lue dans le code le 28/12)

**L'entité** : `heralisz_utils:zombie_survie`, classe `modules/monde/src/commun/java/fr/heralisz/utils/zombies/ZombieSurvie.java`
(zombie de Minecraft avec une tenue, `VARIANTE`). Marcheur, coureur, costaud : vie et vitesse posées par `IaZombies.java`, valeurs dans
`ZombiesConfig.java` (30 / 24 / 60). Les mutants (Brute, Crawler, Blister, Spitter) viennent d'un autre mod : hors du projet.

**Le rendu** : `modules/monde/src/client/java/fr/heralisz/utils/zombies/client/ZombiesSurvieClient.java`. Aujourd'hui `PlayerModel` 64 x 64 et une mâchoire à
part, soit 78 faces. Il faut un modèle à nous, avec coudes et genoux, et une pièce par état (jambe entière, os à nu, os cassé, moignon…) : on
en montre une et on cache les autres, comme `Machoire` suit déjà `tete.visible`. Peaux par `PeauZombie`, 512 x 512 au lieu de 256 (4 fois plus de mémoire par peau). La
mâchoire animée est gardée ; les yeux demandent un dessin de plus (calque lumineux, comme l'araignée).

**Les dégâts** : `EntityHurtByGunEvent.Pre` de TaCZ, reçu par `modules/armes/.../serveur/DegatsArmes.java` (`touche`), qui appelle `ZombiesArmes.touche`
pour les zombies. TaCZ ne dit que « tête ou pas » (`isHeadShot`). Jambe ou bras : à calculer là, avec la hauteur et le côté
du point touché par rapport au corps (`getBullet()`). **À vérifier en premier** : que la position de la balle y est bien celle de l'impact ; sinon, recouper sa trajectoire avec la
boîte du zombie. Le module `armes` calcule la zone, `monde` tient l'état des membres (une petite API dans `monde`).

**L'état envoyé aux joueurs** : un seul entier de plus dans `ZombieSurvie` (à côté de `VARIANTE`) : tête 2 bits, chaque jambe 3, chaque bras 2, soit
12 bits. Il ne part que quand il change. Le jeu du joueur compare l'ancien et le nouveau dans `onSyncedDataUpdated` et lance lui-même les morceaux de chair : aucun
message en plus, et rien n'éclate quand un zombie déjà blessé arrive en vue. L'usure exacte des membres reste au serveur, sauvée avec
le zombie, comme `HeralizTenue`.

**Les effets** : la vitesse se règle une fois, au changement d'état. Coups moins forts, portée plus courte : `AttaquesZombiesServeur.java`. En rampant, la
hauteur du corps descend à 1 bloc au plus : vérifier qu'il ne passe pas sous les murs des bases (`crac`). Sans tête : le coup mortel est retenu, le tireur gardé, puis la vraie mort lui est
attribuée à la fin du délai ; `ButinZombies.java` (loot) et `KillCounter.java` (armes) suivent alors sans changement, à contrôler.

**Le coût, à tenir**
- Zombie intact : rien par tick, un entier à zéro. Blessé : rien non plus, sauf sans tête (un seul compte à rebours).
- 97 à 115 faces selon le zombie (78 aujourd'hui) ; 79 à 95 au-delà d'une dizaine de blocs, sans doigts séparés ; 84 à 108 pour le zombie d'essai selon ses blessures.
- Morceaux : 6 par impact, 60 au plus à l'écran, 2 secondes, aucun au-delà de 24 blocs, coupés en réglage de particules minimal. Pas d'entité, tout se passe chez le joueur.
- Avant toute mise en ligne : 40 zombies à l'écran, anciens puis nouveaux, avec `avant_apres` de `outils/jeu_essai.py`. Une image par seconde perdue : on enlève des faces.

**L'ordre** : 1. les huit modèles sans blessure, mesurés. 2. La jambe. 3. Les bras et la tête. 4. Les réglages dans `heraliz_zombies-server.toml`, après vos essais.
