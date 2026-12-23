# À-coups chez le joueur et réseau (deuxième regard, 23/12)

Relecture du code, mesures hors du jeu (petits programmes Java, vrai décodeur d'images, vraie bibliothèque réseau) et lecture
des deux bancs de 100 bots du 23/12 (15 h 44 et 16 h 02 UTC). **Rien n'a été essayé dans un vrai jeu.** Quand un chiffre est
une estimation, c'est écrit.

État : 8 correctifs de cette relecture sont déjà dans le dépôt (commit 89170425). 3 nouveaux sont prêts à appliquer, 1 autre est
prêt mais livré coupé (à essayer après l'ouverture).

## 1. Comment ça marche

**L'image du joueur.** Un seul fil dessine l'image. À 144 images par seconde, il a 7 ms par image. Dès qu'un travail prend plus
de 8 ms sur ce fil, l'image saute ; à partir de 50 ms, le joueur dit « ça a figé ». Les travaux dangereux sont ceux qui arrivent
**la première fois** : une texture jamais vue est lue dans le jar, décodée puis envoyée à la carte graphique, tout ça pendant
l'image. Une grande texture (4096 × 4096) coûte 100 à 400 ms sur un PC moyen.

La solution utilisée partout : la texture est décodée en arrière-plan (`TextureManager.preload`) ; l'objet apparaît une fraction
de seconde plus tard, sans figer. Deux aides font ça dans le noyau : `TexturesDouces` (on attend que l'image soit prête pour
dessiner) et `TexturesDAvance` (on demande la texture avant d'en avoir besoin). Les deux peuvent rester ensemble : une texture
déjà chargée n'est jamais rechargée.

**Le réseau.** Le serveur fabrique 20 fois par seconde des paquets pour chaque joueur : ce que font les joueurs, zombies, balles
et objets autour de lui. Minecraft 1.20.1 pousse **chaque paquet tout seul** vers internet. Un déplacement pèse 12 octets, mais
son enveloppe (adresse, contrôle) en pèse environ 66 : en ville, le nombre de paquets compte plus que leur taille.

## 2. Liens avec les autres mods

| Mod | Ce qui passe par ici |
|---|---|
| TaCZ | course reposée à chaque tick, touches envoyées à tout le monde, arme complète envoyée 3 fois par tir, valeurs synchronisées |
| Curios | paquet complet des emplacements à chaque arrivée près d'un joueur (1,3 % du débit au banc) |
| Zombie Awareness | ses « bruits » étaient des entités suivies par tous (19 à 20 % des paquets au banc) : corrigé aujourd'hui (commit 1e4be9a6) |
| Embeddium, EntityCulling | reconstruisent le terrain et cachent les entités sur leurs propres fils : bien |
| MAtmos | ses analyses coûtent moins de 0,1 ms et seulement pour le joueur local : bien |
| Voix (caracrea) | UDP 24454, fils à part ; passe par la connexion du jeu si l'UDP est bloqué |
| Noyau | `/diagclient` (images lentes du joueur), `/diag profil` (tableau des paquets), `/diag client` (staff) |
| Mohist / Spigot | portées de vue des entités : `serveur/spigot.yml` et `server.properties`, **multipliées entre elles** (voir section 7) |

## 3. Ce que ça coûte

### Chez le joueur (FPS), classement des à-coups trouvés

| Quoi | Avant | Maintenant |
|---|---|---|
| 1. Premier hélicoptère ou première épave de la session | 0,4 à 1,5 s d'image figée, chacun | 0 sur l'image ; décodé en 100 à 550 ms derrière |
| 2. Première visite du casino | 40 à 120 ms par machine, 1 à 2 s au total | 0 sur l'image |
| 3. Fouille d'un corps avec une grande échelle d'interface | barre d'objets repeinte à l'ouverture ET à la fermeture : 28 à 79 ms | gardée en mémoire par échelle : 0 après la première fois |
| 4. Premier train | 130 à 150 ms (estimation) | en arrière-plan |
| 5. Jumelles, première utilisation | 24 à 214 ms | en arrière-plan |
| 6. Chaque nouvelle tenue vue sur un joueur | 9 à 31 ms | en arrière-plan |
| 7. Premier coffre de loot fait par nous, premier arbre à couper, premier minerai | 10 à 26 ms | en arrière-plan |
| 8. Ampoules de la Prison (223) | jusqu'à 3 ms par tick | 6 à 9 fois moins (celles qui sont loin ne sont plus recalculées) |
| Première bannière de clan de la session | 20 à 34 ms, une fois | laissé : une seule fois par session |
| Autres bannières et drapeaux | 0,3 à 2,6 ms chacun | bon |

Mesures : décodage et envoi rejoués hors du jeu avec le décodeur du jeu ; machine plus chargée qu'un PC de joueur.

### Le réseau, au banc de 100 bots

Pendant les 5 minutes de mesure (deux bancs) : **27 à 29 Mbit/s, 33 000 à 38 000 paquets par seconde, 33 à 36 Ko/s par joueur**.

| Poste | Paquets/s | Ko/s | Part des octets | Part des paquets | Où |
|---|---|---|---|---|---|
| 1. Tronçons de carte | 560 | 1 700 | 48 à 51 % | 2 % | normal (les bots se téléportent beaucoup : 58 fois par minute) |
| 2. **Vitesse des joueurs qui courent** | 3 800 à 4 000 | 470 à 500 | **14 %** | **11 %** | TaCZ `LivingEntityMixin.java:250` ; `course_sans_renvoi.patch` |
| 3. **Particules** (poussière bleue des départs, très probable) | 5 000 à 5 400 | 320 à 350 | 10 % | **15 %** | `DepartServeur.java:433-460` ; `anneau_depart_groupe.patch` |
| 4. Tirs (deux messages avec l'arme complète) | 800 à 1 200 | 120 à 180 | 4 à 5 % | 3 % | TaCZ `LivingEntityShoot.java`, `ModernKineticGunScriptAPI.java:113` |
| 5. Déplacements et tête qui tourne | 8 600 à 9 500 | 100 à 120 | 3 % | 25 % | normal |
| 6. Valeurs synchronisées de TaCZ | 2 800 à 3 500 | 92 à 116 | 3 % | 9 % | TaCZ `SyncedEntityDataEvent.java:80-130` |
| 7. Objets portés (arme avec tout son contenu) | 660 à 850 | 90 à 116 | 3 % | 2 % | Minecraft, `ServerEntity` |
| 8. **Balle qui touche, envoyée à TOUT le monde** | 1 240 à 1 630 | 80 à 105 | 2,4 à 2,9 % | 4 % | TaCZ `EntityKineticBullet.java:440,453` ; `touches_aux_interesses.patch` |
| 9. Compteurs des bruits de Zombie Awareness | 6 600 à 7 250 | 72 à 79 | 2,2 % | **19 à 20 %** | corrigé aujourd'hui (1e4be9a6) |
| 10. Balles qui apparaissent | 400 à 500 | 67 à 85 | 2 % | 1 % | TaCZ `EntityKineticBullet.java:580` |

### Un joueur en ville avec 30 joueurs et 60 zombies proches (recomposé paquet par paquet)

- déplacements des zombies : 13,6 Ko/s et 1 200 paquets/s ; des joueurs : 6,6 Ko/s et 600 paquets/s ;
- **joueurs qui courent (la moitié) : environ 20 Ko/s**, plus 10 Ko/s d'enveloppes ; presque rien avec le correctif ;
- chaque tireur en rafale : 10 à 14 Ko/s (0,9 à 1,3 Ko par balle ; 2,5 Ko avec 4 autocollants sur l'arme) ;
- voix : 6,3 Ko/s par personne qui parle (UDP) ;
- tronçons : 15 Ko/s en courant, 55 Ko/s en véhicule, 0,3 à 0,9 Mo à chaque arrivée ;
- pas et sons : 3 à 5 Ko/s (estimation).

Total : environ 24 Ko/s au calme, 50 à 70 Ko/s en combat (estimation, sans les enveloppes).

### Pour 150 joueurs (estimation haute)

Le guide annonce 35 à 50 Mbit/s en moyenne (`docs/DEPLOIEMENT.md:295-306`). C'est trop bas pour deux raisons : les
19,5 Mbit/s du guide viennent sans doute de la ligne « état » du banc, qui compte aussi la montée en charge (pendant la mesure
elle-même : 27 à 29), et le banc ne compte pas les enveloppes (les bots n'ont pas de vraie connexion).

| | Moyenne | Pics (le double) |
|---|---|---|
| Hier, avant les correctifs du 23/12 | 70 à 100 Mbit/s | 140 à 200 Mbit/s : toute la ligne demandée |
| Avec Zombie Awareness (déjà fait) et les trois correctifs réseau | 50 à 65 Mbit/s | 100 à 130 Mbit/s |
| Avec `envois_groupes` en plus | 35 à 45 Mbit/s | 70 à 90 Mbit/s |

**Les 200 Mbit/s demandés à l'hébergeur suffisent, mais la marge vient de ces correctifs.** La voix s'ajoute (5 à 15 Mbit/s).

## 4. Défauts trouvés

| Gravité | Où | Scénario | État |
|---|---|---|---|
| IMPORTANT | TaCZ `LivingEntityMixin.java:250`, Minecraft `LivingEntity.setSprinting` | Un joueur court. À chaque tick TaCZ redit « il court » ; Minecraft retire puis remet le même bonus de vitesse et renvoie 125 octets, 10 fois par seconde, au coureur et à tous ceux qui le voient. 14 % des octets et 11 % des paquets du serveur. En retard, ces paquets peuvent aussi remettre la vitesse de course chez un joueur qui vient de s'arrêter | **`course_sans_renvoi.patch`** |
| IMPORTANT | `serveur/spigot.yml:98-104` et `entity-broadcast-range-percentage=80` | Les portées ont été réduites de 20 % le 21/11 dans `spigot.yml` **à la place** du réglage de `server.properties`, puis ce réglage a aussi été mis à 80 le 29/11. Les deux se multiplient : zombies vus à 38 blocs au lieu des 48 annoncés et acceptés ; balles (traceurs), véhicules vides, corps à 40 au lieu de 51 | à décider (section 7), correctif déjà écrit : `b4_monde_reste/portees_spigot.patch` |
| IMPORTANT, puis PETIT | TaCZ `EntityKineticBullet.java:440,453` | Chaque balle qui touche un joueur ou un zombie est annoncée aux 150 joueurs, où qu'ils soient (qui tire sur qui, avec quelle arme). Seuls le tireur et la victime s'en servent. Grandit avec le carré du nombre de joueurs ; donne aussi à un tricheur la liste des combats de toute la carte | **`touches_aux_interesses.patch`** |
| PETIT (utile le jour de l'ouverture) | `DepartServeur.java:433-460` | À la borne de départ, l'anneau bleu part grain par grain : jusqu'à 340 envois par seconde pour chaque joueur du camp, 41 à chaque départ | **`anneau_depart_groupe.patch`** (même image) |
| IMPORTANT si la ligne sature, sinon PETIT | Minecraft `Connection.doSendPacket` | Un envoi système et une enveloppe par paquet. En pleine ville un joueur reçoit environ 1 800 paquets/s : jusqu'à 115 Ko/s d'enveloppes pour 19 Ko/s de contenu (déplacements seuls). Regroupés : 1 à 1,5 Ko/s d'enveloppes, et 150 à 175 envois par tick au lieu de 13 350 pour 150 joueurs en ville (mesuré avec le vrai Netty, hors du jeu) | `envois_groupes.patch`, livré **coupé** (interrupteur de secours) |
| PETIT | `docs/DEPLOIEMENT.md:295-306` | Débit prévu trop bas (voir « Pour 150 joueurs ») | à corriger dans le guide |
| IMPORTANT à PETIT | hélicoptère, épave, casino, barre d'objets, train, jumelles, tenues, coffre, arbres, ampoules | Image figée au premier regard (section 3) | **déjà dans le dépôt** (89170425) |

### Les correctifs prêts

Dossier : `/tmp/claude-0/s/673933148454/scratchpad/p8_acoups_joueur_reseau/`. Tous passent `git apply --check` sur la version actuelle
et se compilent avec les vraies classes du jeu, sans erreur. Les deux premiers ont été appliqués aux vraies classes de Minecraft et
de TaCZ avec la vraie bibliothèque Mixin, hors du jeu : ils prennent bien, au bon endroit.

1. `course_sans_renvoi.patch` (noyau). Si le joueur court déjà et a déjà son bonus, on ne refait rien. Aucun changement visible.
2. `touches_aux_interesses.patch` (armes). Le message de touche va au tireur et à la victime. Aucun changement visible.
3. `anneau_depart_groupe.patch` (monde). Les 8 grains d'un dessin partent en un seul envoi, comme les étoiles du loot. Même image.
4. `envois_groupes.patch` (noyau). Nouveau réglage `[perf] envois_groupes = false`. Ne fait rien tant qu'il est à `false`. À `true`,
   il pose sur la connexion de chaque arrivant le regroupeur livré avec Netty, celui que Paper pose par défaut sur toutes les siennes
   ([réglage de Paper](https://docs.papermc.io/paper/reference/system-properties/)). Relu à chaque arrivée : on revient en arrière sans
   redémarrer.

En les appliquant : monter les versions des modules noyau, armes et monde, puis `python outils/construire.py noyau armes monde`
et `python outils/verifier.py noyau armes monde` (pas lancés ici, dossier partagé avec les autres relecteurs).

## 5. Pas logique ou à améliorer (après l'ouverture)

- **L'arme complète part 3 fois par tir** à chaque joueur qui voit le tireur (deux messages de TaCZ et l'objet en main). Une arme
  avec 6 accessoires et 4 autocollants pèse 0,8 Ko : 2,5 Ko par balle. Le nom de l'arme suffirait. Pas la veille de l'ouverture :
  c'est le cœur du tir.
- **Regrouper les envois** (`envois_groupes`) : à essayer d'abord à froid, quelques joueurs connectés, puis le laisser. Le fil du jeu
  ne change pas ; les fils du réseau font à peu près le même travail.
- **Rails** (`VoieRendu.java:148`) : un morceau de voie visible est refait à tour de rôle toutes les 5 s, même si rien n'a changé
  (1 à 3 ms, estimation). Le refaire seulement si la lumière a changé.
- **Premiers regards restants**, une fois par session : fond de l'écran-titre 33 ms (sans gêne), carte 14 ms, trempe des armes de
  mêlée 19 ms, autocollants 13 ms, charge explosive 11 ms.
- **Ramasse-miettes du launcher** (`configmanager.js:538-551`) : pauses visées de 50 ms, valeur de Mojang. 30 ms serait plus doux,
  mais à mesurer sur un vrai PC avant de toucher.

## 6. À nettoyer

- `docs/DEPLOIEMENT.md:295-306` : écrire 50 à 65 Mbit/s en moyenne avec les correctifs du 23/12, enveloppes comprises (70 à 100
  sans), le double dans les pics ; 200 Mbit/s demandés inchangés.
- `modules/banc/.../Cerveau.java:417` : le bot redit « je cours » à chaque tick. Sans gravité après `course_sans_renvoi.patch`,
  mais seulement au changement serait plus juste.
- L'atlas des blocs fait 8192 × 8192, rempli à 94 % (environ 340 Mo de mémoire vidéo). S'il déborde, il double et les petites cartes
  graphiques ne suivent plus : `outils/verifier.py` le surveille, ne pas ajouter de grandes textures de blocs sans le lancer.

## 7. À décider par le propriétaire

1. **Portées de vue des zombies et des balles.** Tu avais accepté 48 blocs pour les zombies (60 avant). La réduction s'est faite deux
   fois : ils apparaissent à 38 blocs, et les traceurs, véhicules vides et corps à 40 au lieu de 51. On remet les valeurs
   prévues ? Conseillé : **oui**. Coût : les zombies entre 38 et 48 blocs sont de nouveau envoyés, 5 à 8 Ko/s de plus par joueur en
   ville (estimation), moins que ce que `course_sans_renvoi.patch` fait gagner.
2. **Regrouper les envois** : livré coupé. D'accord pour l'allumer si le graphique réseau du Ptero approche 150 Mbit/s, ou après
   l'ouverture ?

## Vérifié et bon

- Aucun téléchargement ni lecture web chez le joueur pendant le jeu (skins, images et site compris).
- Polices : 202 fichiers ; un écran plein de texte tracé pour la première fois coûte 2 à 5 ms (3 à 13 µs par lettre, mesuré).
- Emblèmes de clan décodés en arrière-plan au chargement ; fond de la carte et cinématiques préparés à l'avance.
- 66 textures animées, 184 Ko par tick, et seulement celles qui sont à l'écran.
- Liste Tab gardée 250 ms ; synchronisation des clans, territoires, carte, sacs : par petits morceaux, seulement aux intéressés.
- Arrivée d'un joueur : listes de 33 Ko pour 150 joueurs, règles des armes 77 Ko, traitées sous l'écran de chargement. Le plus gros
  tronçon de la carte pèse 9 Ko : **aucun paquet énorme ne bloque les déplacements**.
- `network-compression-threshold=256`, `rate-limit=1000`, réseau natif, 4 fils réseau, vue 8 sur la carte et 6 au spawn : bons réglages.
- Blocs à rendu par image autour des villes (17 × 17 tronçons) : Bellerive 2 532, Marbois 623, Valmont 607, Port-Margot 543,
  Gaz 435, Prison 426, les autres moins de 360. À l'écran après tri : 6 à 8 en moyenne à Bellerive, 48 à 66 à la Prison
  (la pire, 108 au plus).
- Launcher : 4 Go pour un PC de 8 Go, 6 Go pour 16 Go, minimum égal au maximum. Bien.

## Ce qui reste incertain, et comment le mesurer

- **La part des anneaux de départ dans les particules** : déduite de la taille des paquets (64 octets, celle d'une poussière colorée).
  À confirmer avec `/diag profil` quand plusieurs joueurs partent de la borne (ligne `ClientboundLevelParticlesPacket`).
- **Le vrai débit** : graphique réseau du Ptero à l'heure de pointe, avant et après les correctifs ; chez un joueur, F3 (`tx`, `rx`).
- **Les vraies pauses du joueur** : `/diagclient 60` sur un PC modeste, à Bellerive puis à la Prison.
- **Le ramasse-miettes chez les joueurs** : les pauses se voient dans `/diagclient`, pas depuis le serveur.

## 8. À tester en jeu

1. **Premier hélicoptère de la session** : relancer le jeu, lancer `/diagclient 60`, regarder arriver un hélicoptère. Attendu : il
   apparaît, sans image figée ; aucune image au-dessus de 50 ms dans le rapport.
2. **Trois corps fouillés de suite**, avec l'échelle d'interface la plus grande : pas d'à-coup à l'ouverture ni à la fermeture, barre
   d'objets intacte.
3. **Première visite du casino** et **premier passage du train** après un démarrage du jeu : pas d'arrêt de l'image.
4. **Course** (après `course_sans_renvoi`) : à deux joueurs, courir 20 s, s'arrêter net, viser, recourir, tomber à zéro de faim.
   Attendu : vitesse et champ de vision normaux, l'autre joueur voit bien la course ; dans `/diag profil`, la ligne
   `ClientboundUpdateAttributesPacket` presque vide.
5. **Touches** (après `touches_aux_interesses`) : A tire sur B, puis tue B ; A tue un zombie. Attendu : marque de touche, son et
   marque de mort chez A ; secousse chez B ; rien ne change pour les autres.
6. **Borne de départ** : trois joueurs partent ensemble, un quatrième regarde. Attendu : mêmes anneaux bleus, même éclair.
7. **Portées** (si le propriétaire dit oui) : en plaine, reculer d'un zombie : il doit rester visible jusqu'à 48 blocs environ.
8. **Prison** : `/diagclient 60` en marchant à l'intérieur, comparer avec avant.
