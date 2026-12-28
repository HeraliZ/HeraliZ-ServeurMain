# Démembrement des zombies : « on détruit l'endroit précis »

Images : `planches/demembrement_v2.jpg` (le principe), `planches/zombies_par_zone_1.jpg` et `_2.jpg` (28 zombies, 11 zones),
`planches/animaux_zombies.jpg` (9 bêtes). Premières planches, toujours valables : `planche_zombies_v2.jpg`, `gros_plans.jpg`,
`planche_demembrement.jpg`.

**Où on en est (28/12 au soir).** Ce plan a été suivi sur la branche de travail ; rien n'a encore été essayé par un joueur, et rien
n'est en ligne.
- Zombies : les 28 tenues et le démembrement précis sont écrits (`fr.heralisz.utils.zombies`, `docs/GUIDE.md` section 13, « Famille du
  28/12 »). Retour à l'ancien : `zombies_nouveaux = false`.
- Animaux : les 9 bêtes sont de vraies entités du jeu (`heralisz_utils:animal_zombie`), avec leur marche, leur caractère, leur
  apparition par lieu, leur butin et leur démembrement **de la tête et des quatre pattes** (`docs/GUIDE.md` section 13, « Animaux
  sauvages zombies »). Images des modèles du jeu : `planches/animaux_du_jeu.jpg`, `animaux_du_jeu_blessures.jpg`,
  `animaux_du_jeu_gestes.jpg`. Retour en arrière : `"actif": false` dans `serveur/config/heraliz_zombies/animaux.json`.

Les règles ci-dessous restent la référence ; la partie technique plus bas a été écrite avant le code, et dit donc encore « proposé »
et « rien n'existe » : ce qui est vrai aujourd'hui est dans le guide. Tous les nombres sont réglables sans nouvelle version.

## Le principe

Le corps est coupé en **31 morceaux** : tête 8 (les quatre coins du haut, les quatre du bas), cou 1, torse 6 (poitrine, côtes,
ventre, à droite et à gauche), chaque bras 4 (épaule, bras, avant-bras, main), chaque jambe 4 (cuisse, genou, tibia, pied).

Chaque morceau a **quatre états** :

| État | Ce qu'on voit |
|---|---|
| Intact | rien |
| Creusé | la chair est à vif à cet endroit |
| Os à nu | la chair est partie, on voit l'os, les côtes ou la cervelle |
| Parti | le morceau n'est plus là (et ce qui pend dessous non plus : sans coude, plus d'avant-bras ni de main) |

La balle abîme **le morceau qu'elle touche, et lui seul**. Deux zombies touchés au même endroit n'ont pas la même blessure :
chaque état a plusieurs dessins, tirés au sort une fois par zombie (un coin de crâne creusé, une orbite éclatée, le dessus
scalpé, la mâchoire partie, la moitié de la tête…).

## Les règles, en français simple

**Ce qui ne change pas.** Un marcheur (30 points de vie) tombe en 3 balles de fusil 5,56 au corps, ou en 1 à la tête. Il meurt
quand sa vie est à zéro, comme aujourd'hui. Aucun membre ne repousse. Le butin ne change pas : un seul tirage par zombie, à sa
vraie mort, pour le joueur qui l'a tué.

**Dégâts.** Une balle dans un bras ou une jambe enlève moins de vie (un tiers), mais abîme le membre. On choisit donc : le tuer
vite (torse, tête) ou le ralentir (jambes).

**Usure d'un morceau** (fusil 5,56, marcheur ou coureur) : 1 balle, creusé ; 2 balles, os à nu ; 4 balles, parti. Le torse ne
« part » jamais : il se troue (on voit les côtes, puis la colonne), mais le zombie tient debout.

**Jambes**

| Ce qui est abîmé | Effet |
|---|---|
| un morceau creusé | aucun |
| genou ou tibia à l'os | il boite : vitesse divisée par 2, il ne court plus |
| un pied ou une jambe partis | il rampe : très lent, il tape bas et 2 fois moins fort |

**Bras** : une main partie, il griffe moins fort de ce côté ; un bras parti, dégâts divisés par 2 ; les deux, il ne peut plus
que mordre, de tout près.

**Tête**
- Creusée ou à l'os sans le tuer (petite arme, costaud) : il continue. Une orbite éclatée ou la moitié du crâne en moins : il
  voit deux fois moins loin. Mâchoire partie : il ne mord plus et ne crie plus (on l'entend moins venir).
- Tir mortel : la tête part. **Une fois sur trois**, il marche encore 4 à 8 secondes, à l'aveugle, en frappant devant lui, puis
  s'écroule. La moindre balle le finit.
- Fusil de précision : il tombe toujours tout de suite (votre règle du 18/11 : une tête au sniper tue).

**Protections** (zombies marqués CASQUE ou GILET sur les planches des zones)
- Casque : il prend les balles qui touchent le haut de la tête. 2 balles, il se cabosse et la tête n'a rien ; à la 3e, il saute
  et tombe par terre. Ensuite la tête s'abîme comme celle des autres. Le bas du visage n'est jamais protégé.
- Gilet : il prend les balles de la poitrine et des côtes (pas le ventre, ni les bras). 4 balles, puis il est percé à cet
  endroit et le torse dessous s'abîme. Tant qu'il tient, la balle fait moitié moins de dégâts.
- Un casque n'empêche pas de viser la mâchoire, le cou ou les jambes : c'est tout l'intérêt.

**Selon l'arme**
- Pistolet, pistolet-mitrailleur : environ deux fois plus de balles à chaque étape.
- Fusil à pompe de près : un coup emporte le morceau (jambe cassée, bras arraché, flanc ouvert). De loin : il creuse seulement.
- Fusil de précision : un coup emporte le morceau, et fait sauter un casque.
- Hache, machette, batte : pas de démembrement au début (elles ne disent pas quelle partie est touchée).
- Le costaud (60 points de vie) : deux fois plus de balles à chaque étape.

**Animaux.** Même idée, en plus simple. Prévu : 8 morceaux (tête, cou, avant du corps, arrière du corps, quatre pattes). **Fait
dans le jeu : 5 morceaux, la tête et les quatre pattes**, trois états (intact, os à nu, parti) ; le cou et le tronc prennent les
dégâts sans blessure dessinée (leurs côtes à vif sont déjà sur le modèle). Une patte à l'os ou partie : la bête boite ; deux
parties : elle se traîne. Crâne à nu à la première balle ; le coup qui tue par la tête l'emporte, et la bête tombe tout de suite
(pas de « marche sans tête » pour les animaux). Une balle dans une patte enlève un tiers de la vie d'une balle au corps.

## Cinq questions

1. Sans tête, il marche encore : **une fois sur trois** (proposé), toujours, ou jamais ?
2. Une jambe perdue : il **rampe** (proposé) ou il meurt ?
3. Le casque arrête-t-il **aussi le fusil de précision** ? Proposé : non, le sniper fait sauter le casque et tue du même coup.
4. Un bras ou un casque tombé : il **disparaît en 2 secondes** (proposé, le plus léger) ou il reste par terre 10 secondes ?
5. Les animaux zombies : ils **attaquent** comme les zombies (proposé pour le chien, le loup et le sanglier) ou ils errent
   seulement et ne mordent que si on s'approche (proposé pour chèvre, mouton, bouc, gazelle, cerf, vache) ?
   Choix pris le 28/12 (réglable par espèce dans `animaux.json`) : chien, loup, sanglier attaquent en meute ; cerf, bouc, vache
   chargent seulement si on vient à moins de 6 blocs ou si on les blesse ; chèvre, mouton, gazelle errent, s'écartent, et ne
   mordent que le joueur collé à eux.

## Partie technique (lue dans le code le 28/12 ; rien n'est écrit ni essayé en jeu)

### Savoir quel morceau la balle touche

Vérifié en lisant le code et le jar de TaCZ (`libs/tacz-1.20.1-1.1.8-hotfix.jar`) :
- `EntityHurtByGunEvent` (et `.Pre`) ne donne **pas** le point d'impact : seulement la balle, la cible, le tireur, l'arme, les
  dégâts et `isHeadShot`. C'est tout ce que lit aujourd'hui `modules/armes/src/serveur/java/fr/heraliz/tactique/serveur/DegatsArmes.java`
  (`touche`), qui passe la main à `ZombiesArmes.touche` pour les zombies.
- Le point d'impact existe un cran plus tôt : `EntityKineticBullet.onHitEntity(TacHitResult, Vec3 départ, Vec3 arrivée)`.
  `TacHitResult` est un `EntityHitResult` : `getLocation()` est le point touché. C'est dans cet appel que TaCZ fabrique et
  envoie l'événement `Pre` (lu dans le code compilé).
- Nous avons déjà des mixins au même endroit : `TaczToucheProcheMixin` (dans `onHitEntity`), `TaczHitboxCorpsMixin` (sur
  `EntityUtil`), et `fr.heraliz.tactique.hitbox.HitboxCorps` qui pose des morceaux (`Morceau`, `toucher(morceaux, de, a)`) sur le
  corps des joueurs.

Proposition : un mixin de plus en tête de `onHitEntity`, qui garde pour cet appel le point touché et les deux bouts du trajet ;
`ZombiesArmes.touche` les lit, puis cherche le morceau avec la méthode de `HitboxCorps` : 31 boîtes posées comme le modèle du
zombie (bras tendus devant), tournées selon l'orientation de son corps. Un seul calcul, pour le seul zombie touché, au moment
du tir. Le module `armes` trouve le morceau ; `monde` tient l'état (petite API dans `monde`).

Pas vérifié : que le point donné par TaCZ est juste pour une balle très rapide ou un zombie qui court (décalage possible d'un
tick) ; le cas des plombs (`TaczPlombsMixin`) ; la pose réelle des bras pendant une attaque. La mêlée ne donne aucun point.

### Garder et envoyer l'état

- 31 morceaux × 2 bits = 62 bits : **un seul nombre** de plus dans `ZombieSurvie`
  (`modules/monde/src/commun/java/fr/heralisz/utils/zombies/ZombieSurvie.java`, à côté de `VARIANTE`), plus un petit entier pour les
  protections (casque : neuf, cabossé, parti ; gilet : morceaux percés). À vérifier : la présence du type « long » synchronisé
  dans cette version de Minecraft ; sinon deux entiers.
- Il ne part vers les joueurs **que quand il change** (une fois par blessure, pas à chaque tick). Sauvé avec le zombie, comme
  `HeralizTenue`.
- Le choix du dessin (quelle variante de blessure) se calcule chez le joueur à partir du numéro du zombie : rien à envoyer.
- L'usure exacte (combien de balles dans chaque morceau) reste au serveur, créée seulement à la première blessure.
- Le jeu du joueur compare l'ancien et le nouveau nombre (`onSyncedDataUpdated`) et lance lui-même les morceaux de chair :
  aucun message en plus, et rien n'éclate quand un zombie déjà blessé arrive en vue.

### Dessiner sans perdre d'images

Aujourd'hui : `modules/monde/src/client/java/fr/heralisz/utils/zombies/client/ZombiesSurvieClient.java`, modèle `PlayerModel` et une
mâchoire à part, 78 faces.

- Un modèle à nous par tenue, **mis à plat une fois** au chargement (comme les armes : `fr.heralisz.camo.client.maillage`). Pour
  chaque morceau, les pièces de chaque état sont prêtes d'avance : à l'image, on ne fait que choisir. Aucun calcul par image.
- La liste des pièces d'un zombie n'est refaite que quand son état change.
- Deux façons de faire les trous, à comparer sur un seul zombie avant de généraliser :
  - **A. Une image déjà trouée par tenue et par état.** C'est exactement ce que montrent les planches. Le plus beau, mais lourd
    en mémoire : 28 tenues × beaucoup d'états.
  - **B. Des blessures communes à toutes les tenues** (proposé d'abord) : une seule image de blessures (cratères, bords
    déchirés, cervelle, côtes, tripes, os) posée par-dessus n'importe quelle tenue ; un morceau « parti » est simplement une
    boîte qu'on ne dessine plus, avec son moignon. Bien plus léger ; les trous seront un peu plus carrés que sur les planches.
- De loin (au-delà d'une dizaine de blocs) : pas de doigts séparés, pas de boîtes du dedans, « creusé » dessiné comme intact ;
  seuls les morceaux partis restent visibles (la silhouette change, c'est ce qui compte de loin).
- Morceaux de chair : 6 par impact, 60 au plus à l'écran, 2 secondes, aucun au-delà de 24 blocs, coupés en réglage de particules
  minimal. Membre ou casque tombé : un objet dessiné chez le joueur seulement (pas une entité), 20 au plus à l'écran.
- Côté serveur : rien par tick pour un zombie intact ou blessé (la vitesse se règle une fois, au changement d'état), sauf le
  compte à rebours du zombie sans tête.

### Les nombres (calculés par les programmes des maquettes)

- 28 zombies : 93 à 120 faces de près, 79 à 100 de loin (78 aujourd'hui).
- Le zombie d'essai selon ses blessures : 82 à 123 faces (96 intact). Un trou ajoute 4 à 13 faces ; un membre parti en retire.
- 9 animaux : 84 à 108 faces de près, 69 à 93 de loin.

### Les zones et les animaux

- Tenues : `ZombiesSurvie.Tenue` en a 10 aujourd'hui (`VILLE_0`… `POLICE`). Les nouvelles s'ajoutent **à la fin**, l'ordre ne
  change jamais (le numéro est sauvé dans chaque zombie).
- Zones : `ZonesZombies` connaît 5 types (police, militaire, danger, village, calme) et n'impose une tenue que pour police et
  militaire. Il faut de nouveaux types (côte, désert, radioactive, prison, gardiens, forêt, hôpital, ateliers), chacun avec sa
  liste de tenues, dans un fichier rechargeable plutôt que dans le code. La commande `/zombies zone ajouter` ne change pas.
- Animaux : une nouvelle entité, `heralisz_utils:animal_zombie` (identifiant figé dès qu'elle sera en ligne), une espèce par
  animal, avec sa boîte de collision et son comportement. Écrit le 28/12 : déplacement, attaque, apparition par lieu, butin,
  démembrement de la tête et des pattes. Jamais essayé en jeu.

### À mesurer dans le vrai jeu avant toute mise en ligne

1. 40 zombies intacts à l'écran, anciens puis nouveaux : `avant_apres` de `outils/jeu_essai.py`, avec son témoin.
2. Les mêmes 40, très abîmés (façon « 10 balles ») ; puis 40 avec casque et gilet.
3. Une rafale sur un groupe : 10 blessures par seconde, pour voir le coût de l'envoi des états.
4. La mémoire prise par les images (façon A contre façon B).
5. Le serveur pendant une fusillade : `/diag profil`.
6. Une image par seconde perdue : on enlève des faces ou des variantes.

### Ce qui n'est pas vérifié

- Rien n'a été essayé en jeu : ni les modèles, ni les règles, ni le coût.
- Le point d'impact : lu dans le code de TaCZ, pas essayé ; le mixin n'est pas écrit.
- La façon B de dessiner les blessures n'a pas été mise en image : les planches montrent la façon A.
- La place des 18 nouvelles tenues dans les images du jeu (taille 512) n'est pas contrôlée.
- Les effets sur l'IA (boiter, ramper, voir moins loin) touchent `IaZombies` et `AttaquesZombiesServeur` : à lire avant d'écrire.
  En rampant, vérifier qu'il ne passe pas sous les murs des bases (`crac`).
- Sans tête : le coup mortel est retenu puis attribué au tireur à la fin du délai ; `ButinZombies` (loot) et `KillCounter`
  (armes) devraient suivre sans changement, à contrôler.

### L'ordre proposé

1. Les 28 modèles sans blessure, mesurés (étape 1 des mesures).
2. Le point d'impact et les 31 morceaux, d'abord sans rien dessiner (un message d'essai dit quel morceau est touché).
3. Un zombie d'essai avec ses blessures, façon B, mesuré ; comparaison avec la façon A.
4. Les effets (jambes, bras, tête), puis les protections.
5. Les nouveaux types de zones ; les animaux en dernier.
6. Les réglages dans `heraliz_zombies-server.toml`, après vos essais.

## Refaire les images

Depuis `maquettes/zombies_28dec/programmes` : `python planches3.py` (tout), ou `python planches3.py zones`, `animaux`, `demembre`.
Le dossier de travail se choisit par la variable `TRAVAIL`. Les programmes : `zones.py` (les 20 nouveaux zombies), `animaux.py`,
`demembre2.py`, `outils3.py` (outils communs).
