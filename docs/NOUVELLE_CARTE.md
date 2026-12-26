# Nouvelle carte de loot : préparer le remplacement en gardant le spawn (31/10)

Ce document dit ce qui sera remplacé, ce qu'il faut garder et comment, ce qu'il faudra refaire en jeu et ce qu'il
faudra vérifier. Les chemins sont ceux du code (relus le 31/10). Le remplacement se fait par le workflow manuel
**« Remplacer la carte de loot »** (31/10, §8) : rien n'a encore été lancé, rien n'a été changé dans le monde.

## 0. La nouvelle île (24/12) : presque tout est écrit d'un coup

L'île est fabriquée par `outils/ile/` (workflow « Nouvelle carte (fabrication) »), et rangée dans la Release `carte-ile`.
`outils/ile/jeu.py` écrit en même temps tout ce que le serveur doit savoir de la carte :
- **avec la carte** : zones de loot, zones de radiation et de froid, voie du train ;
- **pour le dépôt** (dossier `depot/` de l'archive, mêmes chemins) : territoires, masque de construction, réglages du loot, neige
  de la récolte, eaux du labo, zones sans téléportation, et le lot de commandes `serveur/commandes/ile_24dec.txt` (bordure, train,
  drapeaux, lieux de la carte M, 28 extractions, 24 arrivées, salles à carte, portes des bunkers, points T7, zones de zombies) ;
- **pour nous** : `controle.txt` (chiffres et défauts à revoir), `apercu.jpg`, `apercu_bases.jpg` (en rouge : on n'y bâtit pas).

Une fois les blocs écrits, `jeu.py --apres-regions` relit la vraie carte et complète `controle.txt` : conteneurs recouverts (retirés
des zones de loot), obstacles sur la voie du train, hauteur des quais, routes fermées aux voitures, salles à carte où l'on entrerait
sans la carte. Les huit recycleurs de terrain sont dans leurs bâtiments (`outils/ile/recycleurs.py`), rien à poser en jeu.

**Le jour du changement**
1. Une fabrication réussie, `controle.txt` relu, lumière calculée (message d'envoi avec `[lumière]`) : sinon le serveur la calcule
   pendant que les joueurs explorent, et il rame.
2. Mettre l'île dans le dépôt, d'une seule commande : `python outils/reglages_carte.py --bascule` (télécharge la Release, puis réglages,
   tracé du train, lignes de route, fond de la carte M). **Jamais de copie à la main de `depot/`** : l'archive peut dater d'avant un
   réglage changé depuis (récolte, loot, tenues, armes) ; l'outil garde ces fichiers et n'y change que les morceaux de la carte. Puis
   fabriquer et vérifier `monde`, envoyer sur `main` et attendre la mise en ligne (nouveau jar joueur).
3. Aussitôt après : « Remplacer la carte de loot » (§8) : tout est déjà réglé pour l'île, il ne reste qu'à cocher `/wipe tout` ;
   d'abord à blanc, puis pour de vrai (cocher « executer » et taper la phrase). Entre les deux envois, l'ancienne carte tourne avec les réglages de la nouvelle.
4. **Rien à faire à la main ensuite.** La bascule retire toute seule ce qui a les coordonnées de l'ancienne carte (régions WorldGuard
   nommées, zones VIP, warps, lieux d'événements), en gardant une copie de chaque fichier ; ceux du spawn restent. Le lot remet le
   reste : protection de toute la carte, et un warp du staff par ville et par grand lieu (`/warp <nom>`, invisible des joueurs). Les
   événements n'ont pas besoin de lieu : le largage tire son point au hasard sur l'île, l'hélicoptère arrive par le bord.

**Choix, pas des oublis** (24/12) : aucune extraction en Arctique, on rentre par le pont avec son butin (la première est après
Belcourt, de l'autre côté de la mer) ; toute autre ville en a une à moins de 560 blocs (`VILLE_MAX` de `jeu.py`). Un
lieu nommé sur la carte M mais vide est signalé en tête de `controle.txt` (« DÉFAUT »).

## 1. En bref

- Tous nos mondes sont **dans un seul dossier**, `dayz_map/` (réglage `level-name` de `server.properties`) :
  - la carte de loot est le monde principal (`minecraft:overworld`) : `dayz_map/region`, `entities`, `poi` ;
  - le spawn est un monde à part, `heralisz:spawn`, dans `dayz_map/dimensions/heralisz/spawn/` ;
  - le tutoriel des bases (`crac:tuto`), l'ancien monde des bases (`crac:bases`) et les arènes du ClashWar sont aussi
    sous `dayz_map/dimensions/`.
- Remplacer la carte de loot = remplacer **seulement** `region/`, `entities/` et `poi/` à la racine de `dayz_map/`, et
  trier `dayz_map/data/`. On **garde** `level.dat`, `dimensions/`, `playerdata/` et le reste.
- **Les bases des clans sont sur la carte de loot** depuis CRac 1.16.0 (21/10) : changer de carte efface toutes les
  bases construites. À faire en même temps qu'un wipe (`/wipe tout`, avant le changement), sinon les données des bases
  pointent vers des constructions qui n'existent plus.
- Ne **jamais** reprendre le `level.dat` de la nouvelle carte : il remettrait l'heure du monde à zéro (recharges des
  jumelles, fins des vagues d'extraction, délais gardés en heure du monde : tout serait faux), changerait la graine du
  monde (le monde `crac:bases` se générerait autrement) et la table des identifiants de Forge.
- Le workflow **« Remplacer la carte de loot »** (`.github/workflows/carte_loot.yml`, §8) fait le changement : essai à
  blanc par défaut, vraie exécution seulement avec la case cochée ET une phrase tapée. L'ancienne case « deposer_carte »
  (retirée le 26/10) remplaçait tout le dossier du monde, spawn compris : elle n'est pas revenue.

## 2. Où vit chaque monde

| Monde | Identifiant | Dossier (dans `dayz_map/`) | Avec la nouvelle carte |
|---|---|---|---|
| Carte de loot (et bases des clans) | `minecraft:overworld` | `region/`, `entities/`, `poi/` (racine) | **remplacé** |
| Spawn (grotte du terminus, PNJ, borne de départ) | `heralisz:spawn` | `dimensions/heralisz/spawn/` | **gardé tel quel** |
| Tutoriel des bases (parcelles) | `crac:tuto` | `dimensions/crac/tuto/` | gardé (ou vidé : il se refait seul) |
| Ancien monde des bases (bancs de charge) | `crac:bases` | `dimensions/crac/bases/` | gardé (inutile en jeu) |
| Arènes du ClashWar | `heraliz_clashwar:arenes` | `dimensions/heraliz_clashwar/arenes/` | **gardé** |

Chaque monde à part garde ses propres données dans son dossier (`dimensions/.../data/`) : elles suivent le monde.
Mais beaucoup de données de tout le serveur sont rangées dans `dayz_map/data/` (« données du monde principal ») : c'est
là qu'il faut trier (§4).

Mohist (Bukkit) range aussi `uid.dat` à la racine du monde : le garder. Les régions WorldGuard de la carte sont dans
`plugins/WorldGuard/worlds/dayz_map/`. **À quoi elles servent** : nos mods refusent de casser partout, mais hors d'une base seul
WorldGuard refuse de poser (essayé le 24/12 : sans lui, un joueur pose pierre, torches et TNT n'importe où). Cette règle est maintenant
écrite sur tout le monde (région `__global__`, sans coordonnées) par le lot de la carte ; aucune autre région n'est nécessaire. Une
ancienne région nommée gênerait : un carré sans combat ou une entrée interdite se retrouverait n'importe où sur l'île. La bascule les
retire.

## 3. Ce qui est remplacé

- `dayz_map/region/`, `dayz_map/entities/`, `dayz_map/poi/` : les blocs, les entités (cadavres, caisses, terminaux,
  décors en entités) et les points d'intérêt de la carte de loot, pris dans la nouvelle carte.
- Si la nouvelle carte a un pack de données de loot (`datapacks/heraliz_carte/data/heraliz_loot/zones/`, zones de loot
  par lieu lues par HeraliZ Loot) : il remplace celui de l'ancienne carte dans `dayz_map/datapacks/`.
- Rien d'autre ne vient de la nouvelle carte : son `level.dat`, son `playerdata/`, son `data/` et ses `dimensions/`
  sont laissés de côté.

Les blocs posés sur la nouvelle carte doivent être les nôtres ou ceux de mods du serveur, avec les **mêmes
identifiants** (`heraliz_decors:…`, `heralisz_utils:…`, `heraliz_loot:…`, `cfm:…`) : un bloc d'un mod absent devient de
l'air. La carte doit donc être construite avec les mods du serveur (règle 7 : sur le serveur, par exemple dans une copie
de travail).

## 4. Les données de `dayz_map/data/` : garder ou repartir de zéro

### Garder (pas liées aux lieux de la carte)

| Fichier | Contenu |
|---|---|
| `heraliz_cinematique.dat` | **point de réveil du spawn** (cinématique, `/spawn` par défaut, retour des extractions) : indispensable |
| `heraliz_coffres_perso.dat` | planques et coffres VIP des joueurs |
| `heraliz_cycle.dat` | jour et nuit |
| `heraliz_brume.json` | réglage de la brume |
| `heraliz_clashwar_arenes.dat` | registre des arènes (leur monde est gardé) |
| `heralizcasino_*.dat`, `heralizcrates_pending.dat` | casino (jackpot, paiements et récompenses en attente, statistiques) |
| `heralizcasino_zone.dat`, `heralizcasino_zone_vip.dat` | salles du casino : à garder si le casino est au spawn ; s'il est sur la carte, à refaire |
| `crac_groups.dat`, `crac_purge.dat` | groupes de CRac, état de la Purge |
| fichiers de Minecraft (`idcounts`, `scoreboard`, `random_sequences`, `command_storage_*`, `raids`…) | garder |

### Repartir de zéro (liées à l'ancienne carte)

| Fichier | Contenu | À refaire |
|---|---|---|
| `heraliz_extraction_zones.dat` | zones d'extraction et vagues | `/extraction create` (§6) |
| `heraliz_carte_lieux.dat` | lieux nommés de la carte M et nom de la carte | `/carte lieu ajouter`, `/carte nom` |
| `heraliz_carte_recycleurs.dat` | repères des recycleurs de la carte M (19/11) | rien : retrouvés seuls au démarrage suivant (recherche automatique, `/carte recycleurs`) |
| `heraliz_depart.dat` | points et zones d'arrivée de la borne de départ | `/depart point …`, `/depart zone …` |
| `heralisz_bunker_salles.dat` | salles à carte (boîtes, portes) | `/salle …` |
| `heraliz_loot_rotation.dat` | conteneurs actifs de la rotation du loot | rien : refait seul à partir des conteneurs de la nouvelle carte |
| `heraliz_loot_points_t7.dat` | points d'apparition des coffres T7 | à reposer |
| `heraliz_vitres.dat` | vitres cassées | rien |
| `heraliz_corps.dat` | index des cadavres | rien |
| `heraliz_arbres.dat` | arbres abattus, entamés ou en train de repousser (24/12, HeraliZ Récolte) | rien : la liste repart vide, tous les arbres de la nouvelle carte sont debout |
| `heralisz_train.dat` | état du train | voir §5 (voie du train) |
| `heralisz_clans_territoires.dat` | état des territoires (propriétaire, captures) | rien (suit `zones.json`, §5) |
| `heraliz_zones.json` | zones à effets (gaz, radiation, froid) | à reposer sur la nouvelle carte |
| `chunks.dat` (s'il existe) | tronçons forcés de la carte | retirés au démarrage par le noyau (`retirer_troncons_forces`) |
| `crac_claims`, `crac_buildings`, `crac_placable_positions`, `crac_placable_hp`, `crac_raidblocks`, `crac_placed_terrain`, `crac_carrieres` (`.dat`) | bases construites sur la carte | parties avec la carte |
| `crac_bases_clans`, `crac_coeurs_clans`, `crac_coeurs_deplaces`, `crac_acces_bases` (`.dat`) | base et cœur de chaque clan, accès à l'armoire | `/wipe tout` les vide (à faire avant) |

### À trier (le fichier mélange spawn et carte)

| Fichier | Pourquoi | Comment |
|---|---|---|
| `heraliz_quetes_points.dat` | points de quête : chacun a son monde | garder le fichier ; `/quete points vider_carte confirmer` (17/11, op 4 ou console) efface ceux de la carte et garde les autres ; le workflow l'envoie après la bascule ; rien à reposer : aucune quête en service n'a besoin d'un point (relu le 24/12) |
| `crac_bases.dat` | par joueur : étape du tutoriel, recharge de TP, homes, dernier `/home` et `/rtp` | `/wipe tout` le remet à zéro ; sans wipe, les homes posés sur l'ancienne carte pointent dans le vide de la nouvelle |

Rien n'est supprimé : le workflow (§8) déplace les fichiers « à repartir de zéro » dans
`dayz_map/ancienne_carte_<date>/data/` (liste `DATA_ANCIENNE_CARTE` de `outils/carte_loot.py`) : on peut revenir en
arrière. Les deux fichiers « à trier » restent en place. Si la nouvelle carte apporte son `data/heraliz_zones.json`
(zones à effets dessinées pour elle), il est repris ; tout autre fichier de son `data/` est ignoré.

## 5. Hors du monde : gardé tout seul, ou réglages à refaire

Gardés sans rien faire (hors de `dayz_map/`) : clans, hérals, saison, grades, quêtes des joueurs, comptes de capsules,
AuthMe, bans, `/spawn definir` (`crac/spawn.json`, il désigne le monde du spawn), journal et état des événements.

À refaire pour la nouvelle carte :

| Réglage | Fichier | Comment |
|---|---|---|
| Territoires des clans (drapeaux, villes) | `config/heralisz_clans/zones.json` | la mise en ligne ne l'écrase **jamais** s'il est déjà sur le Ptero, sauf case « villes_du_depot » (lancement à la main de la mise en ligne, ou du workflow de bascule, 17/11) ; centres : conteneurs de loot de chaque ville (17/11) |
| Lieux des événements | `heraliz_evenements/lieux.json` (racine du serveur) | rien (24/12) : ni le largage (`"lieux": "hasard"`) ni l'hélicoptère n'en ont besoin ; l'ancien fichier est mis de côté |
| Zone du largage public | `config/heraliz_evenements/largage.json` (`zone`, `marge_bordure`) | rien : toute la bordure moins 150 blocs ; sur la nouvelle île, 98 points sur 100 sont sur une terre où l'on arrive à pied, les autres sur un îlot |
| Zones VIP | `heraliz_grades/zones_vip.json` (racine du serveur) | rien (24/12) : celles de la carte de loot sont retirées par la bascule, celles du spawn restent |
| Zones de zombies, contenu des recycleurs | `heraliz_zombies/zones.json`, `heraliz_quetes/recycleurs/` (racine du serveur) | mis de côté par la bascule (24/12) ; les zones de zombies sont refaites par le lot |
| Warps | `heraliz_grades/warps.json` (racine du serveur) | rien (24/12) : ceux de la carte de loot sont retirés par la bascule, ceux du spawn restent ; le lot pose ceux du staff (`/warp set <nom> staff`) |
| Labo sous-marin (tenue de plongée, vitres) | `config/heraliz_armory-common.toml` (`labo_zones`), `defaultconfigs/heralisz_tactical-server.toml` (`zones_protegees`) | écrits par `outils/ile/jeu.py` (24/12) |
| Neige de la récolte | `config/heraliz_recolte/recolte.json` (`neige.contour`) | écrit par `outils/ile/jeu.py` (24/12) |
| Masque des zones de construction des bases | `config/crac/zones_construction.json` + `zones_construction_masque.png` (ce que le serveur refuse) + `zones_construction_carte.png` (ce que la carte M montre : sans les bunkers) | nouvelle île : écrit par `outils/ile/jeu.py` ; sinon `python outils/zones_construction.py` sur la nouvelle carte (zones de loot, zones à effets, voie du train), rendu à valider |
| Fond de la carte M | `modules/monde/src/client/resources/assets/heraliz_carte/carte/` | nouvelle île : `python outils/reglages_carte.py` (`fond_carte.tar.gz` de la Release `carte-ile`) ; sinon `python outils/carte_monde.py <copie du monde> --installer --cacher <poses.json> --reseau outils/ile/routes/reseau.json` (vue du ciel seule, un point par bloc ; `--cacher` recouvre les bunkers de forêt, et les ronds de `caches.json` posé à côté). Puis fabriquer : **nouveau jar joueur** |
| Voie du train | `assets/heralisz_utils/train/reseau_v4.json` (dans le mod ; nouvelle île) | `python outils/reglages_carte.py` ; train désactivé si la carte n'en a pas |
| Bordure de la carte | `level.dat` (gardé) | `/worldborder center …` et `/worldborder set …` à la taille de la nouvelle carte |
| Régions WorldGuard de la carte | `plugins/WorldGuard/worlds/dayz_map/` | rien (24/12) : régions nommées retirées par la bascule, protection de toute la carte remise par le lot (`rg flag __global__ …`) |

## 6. À refaire en jeu (staff)

**Pour la nouvelle île : rien de cette liste.** Le lot `ile_24dec`, envoyé par la bascule, fait tout ; elle reste pour une autre carte.

1. Bordure : `/worldborder`.
2. Zones à effets (gaz, radiation, froid) : `/zones …` (HeraliZ Décors).
3. Points d'arrivée de la borne : `/depart point …`, `/depart zone …` ; `/depart info` doit dire « prêt ».
4. Zones d'extraction : `/extraction create <nom> [rayon]`, à ciel ouvert ; ou d'un coup depuis la console avec le
   workflow « Commandes du serveur » (17/11 : lot `serveur/commandes/<lot>.txt`, lignes
   `execute in minecraft:overworld positioned x y z run extraction create <nom> <rayon>` puis `extraction label …`). Il en faut **au moins 12** (deux vagues de 6
   sans reprendre une zone), et plutôt **25 à 30** bien réparties : simulé sur 30 zones de l'ancienne carte, 800 blocs
   d'écart et 2 par quart sont tenus à chaque vague. Aujourd'hui : **45 zones** au dernier relevé (17/10, dont 2 en
   double au même endroit) ; le nombre réel dépend des zones posées depuis (`/extraction list`).
5. Lieux de la carte M : `/carte lieu ajouter …`, `/carte nom …`.
6. Salles à carte du bunker : `/salle …` (boîte, couleur, portes). Portes des bunkers de la carte (17/11) : poser la
   porte (l'écluse à air ronde) et deux lecteurs du bunker (`card_reader_bunker_bois` ou `card_reader_bunker_pic` :
   chacun n'accepte que la carte de son bunker), un dehors et un dedans, à 2 blocs au plus de la porte, et aucun autre
   lecteur à côté ; puis, en regardant la porte, `/salle bunker ajouter [nom]` (nom donné dans l'annonce du tchat).
   Elle ne s'ouvre plus qu'au lecteur, reste ouverte 20 min (`[bunkers]` de `config/heralisz_bunker-common.toml`), est
   annoncée à tout le serveur ; `/salle bunker` dit son état, `/salle bunker retirer` la rend ordinaire. Les cartes
   des bunkers (2 passages, `usesBunker`) sortent des coffres T7 et des salles rouges (`outils/loot_armes.py`).
7. Points des coffres T7 ; points de quête (`/quete point …`) seulement si une quête en demande (clé `groupe` : aucune le 24/12).
8. Territoires des clans : `zones.json` (centres, rayons), drapeaux en jeu (`/territoire drapeau <id>`) ou depuis la
   console (`/territoire drapeau <id> en <x y z> [nord|sud|est|ouest]`, 17/11), puis vérifier `/territoire info`.
9. Conteneurs de loot : posés avec la carte, ils entrent tout seuls dans la rotation ; vérifier `/heralizloot zones`
   (zones de loot du pack de données de la nouvelle carte).
10. Masque de construction, fond de la carte M, voie du train : voir §5.

## 7. Vérifications après le changement

- Un nouveau joueur : cinématique, réveil dans la grotte du spawn, PNJ et borne de départ en place.
- Borne de départ : arrivée sur la nouvelle carte, à ciel ouvert, jamais dans un mur ni dans l'eau.
- `/spawn` depuis la carte (refusé en combat) et `/spawn` du staff : mènent à la grotte.
- Extraction : une zone ouverte, la tenir, retour **au spawn** (et pas au point de départ de la nouvelle carte : c'est le
  signe que `heraliz_cinematique.dat` a été perdu).
- Mort : écran « Au camp » / « À la base » ; réapparition au spawn.
- `/home` : sans base, message clair ou arrivée au hasard sur la nouvelle carte ; après la pose d'une armoire, `/home` y
  mène. Homes posés avant : effacés par le wipe (sinon, à tester un par un).
- Un joueur déconnecté **sur l'ancienne carte** revient aux mêmes coordonnées sur la nouvelle (dans le sol, dans le
  vide, hors de la bordure) : le wipe le renvoie-t-il au spawn ? À vérifier ; sinon prévoir une remise au spawn à la
  première connexion (petit code à écrire, à valider).
- ClashWar : `/clashwar` (arènes en place), tutoriel des bases (`crac:tuto`).
- Carte M : nouveau fond, lieux, extractions ouvertes ; menu Échap : extractions ouvertes.
- Largage public et frappe aérienne : le point tiré tombe dans la nouvelle bordure.
- Journal du démarrage : `forced x0` dans la ligne des tickets de chaque monde (tronçons forcés retirés par le noyau).

## 8. Le workflow « Remplacer la carte de loot » (31/10)

`.github/workflows/carte_loot.yml`, programme `outils/carte_loot.py`. Il ne part **que** par « Run workflow » (onglet
Actions) : aucun envoi sur `main`, aucune heure, aucun autre workflow ne le lance. Il partage la file de la mise en
ligne : jamais en même temps qu'un envoi au Ptero. Secrets : les `PTERO_*` déjà réglés (SFTP et API du panel).

**Où mettre la nouvelle carte** (case « source ») :
- **`dossier_ptero`** (pour une carte construite sur un serveur) : un dossier **`/carte_nouvelle/`
  à la racine du Ptero** (à côté de `dayz_map/`, jamais dedans : le jeu ne le lit pas), avec `region/` (obligatoire),
  et si la carte en a : `entities/`, `poi/`, `datapacks/<pack>/` (zones de loot), `data/heraliz_zones.json`. On peut y
  copier la copie de travail de la carte depuis le gestionnaire de fichiers du panel ou par SFTP.
- **`release`** (par défaut depuis le 24/12) : une Release GitHub du dépôt (tag `carte-ile` par défaut, la nouvelle île) avec **une seule archive `.zip`** qui
  contient la même chose (à la racine ou dans un seul dossier ; 2 Go au plus par fichier sur GitHub). À la vraie
  exécution, elle est envoyée dans `/carte_nouvelle_release_<date>/` **pendant que le serveur tourne**, puis recomptée.
- `data/heralisz_train.dat` (voie et trains de la nouvelle île) est repris aussi (24/12).
- Tout le reste de la nouvelle carte (son `level.dat`, son `playerdata/`, ses `dimensions/`, ses autres fichiers de
  `data/`) est ignoré et le résumé le dit.

**Essai à blanc** (par défaut, rien ne change) : lit `level-name` dans le `server.properties` du Ptero, vérifie que
`level.dat` et le monde du spawn (`dimensions/heralisz/spawn/region`) sont là, que la nouvelle carte a des fichiers de
régions, puis écrit dans le résumé : la nouvelle carte (régions, packs de données, ce qui est ignoré), ce qui serait mis
de côté (dossiers, packs remplacés, fichiers de `data/`), ce qui serait mis en place, ce qui est gardé (racine du monde,
mondes à part, fichiers de `data/`, packs) et la place libre pour une sauvegarde du Ptero. Il prévient si la nouvelle
carte a exactement les mêmes régions que l'actuelle, si `data/heraliz_cinematique.dat` manque, ou si la nouvelle carte
n'apporte pas de pack de données (les zones de loot de l'ancienne resteraient).

Depuis le 24/12, il contrôle aussi : les régions coupées dans l'archive, le dossier `depot/` de l'archive comparé au
dépôt (**une partie de la carte pas à jour : la vraie exécution s'arrête** ; un autre réglage changé depuis, non), la place sur le disque du Ptero, et ce qui sera retiré des régions
WorldGuard, des zones VIP et des warps.

**Vraie exécution** : case **« executer »** cochée **ET** phrase **`REMPLACER LA CARTE DE LOOT`** tapée exactement, depuis
la branche `main` (sinon : erreur, rien n'est changé). Dans l'ordre :
1. mêmes contrôles que l'essai, même résumé ; (source `release`) envoi de la carte à côté, serveur en marche ;
2. annonce aux joueurs (« le serveur s'arrête dans N minutes », N au choix, rappel à 1 minute), arrêt propre par l'API
   du panel (15 minutes au plus, sinon on s'arrête là sans rien changer) ;
3. sauvegarde du Ptero, serveur arrêté, **verrouillée** (case « sauvegarde_ptero », cochée par défaut ; plus de place ou
   sauvegarde ratée : rien n'est changé et le serveur redémarre) ;
4. **bascule par renommages seulement** : `region/`, `entities/`, `poi/` de l'ancienne carte, les packs de données de
   même nom que ceux de la nouvelle carte et les fichiers de `data/` « à repartir de zéro » (§4) vont dans
   **`dayz_map/ancienne_carte_<date>/`** ; ceux de la nouvelle carte prennent leur place. Chaque renommage est
   contrôlé ; au premier échec, tout ce qui a été fait est remis à sa place ;
5. redémarrage dans tous les cas ; une fois le serveur prêt (« Done » au journal) : commandes en plus, `/wipe tout` si la case est
   cochée, puis le **lot de commandes** de la nouvelle carte (case « lot_apres », 24/12), avec ses réponses en erreur ;
6. résumé : ce qui a été déplacé, où est l'ancienne carte, ce qu'il reste à vérifier (§7).

Mis de côté aussi depuis le 24/12 : véhicules apparus tout seuls, conteneurs d'un événement en cours, corrections posées sur
l'ancienne carte (`dayz_map/heraliz_carte/`), zones de zombies, lieux des événements et contenu des recycleurs (racine du serveur).

**Jamais touchés** : `level.dat`, `uid.dat`, `dimensions/` (spawn, tutoriel, ancien monde des bases, arènes),
`playerdata/`, `serverconfig/`, les autres fichiers de `data/` (dont le point de réveil du spawn), les fichiers hors du
monde (clans, hérals, saison, configs), sauf les trois fichiers de la racine cités plus haut. Le `/wipe tout` est une case à cocher ;
sans lui, un joueur déconnecté sur l'ancienne carte se réveille aux mêmes coordonnées sur la nouvelle. `config/heralisz_clans/zones.json`
est remplacé par celui du dépôt (case « villes_du_depot », cochée par défaut).

**Revenir en arrière** : serveur arrêté, remettre les dossiers et fichiers de `ancienne_carte_<date>/` à leur place
(gestionnaire de fichiers du panel), ou restaurer la sauvegarde du Ptero. Supprimer `ancienne_carte_<date>/` et
`/carte_nouvelle/` depuis le panel seulement quand tout va bien (ils prennent de la place dans les sauvegardes).

**Essayé** : sur un faux Ptero local (dossiers et faux panel) : essai à blanc sans aucun changement, refus sans la
phrase ou hors de `main`, vraie exécution, retour en arrière sur un échec de renommage. Rejoué le 24/12 avec une archive de la
nouvelle île : lot de 180 commandes après le wipe, panne au milieu (tout revient identique), dépôt pas à jour (rien ne bouge).
Sur GitHub, le travail « lumiere » rejoue tout le lot sur un vrai serveur à chaque île éclairée (`outils/ile/jouer_lot.py`) : le 24/12,
258 commandes, 0 refusée, 16 salles à carte, 28 extractions, 24 arrivées, 8 coffres T7, 15 territoires, plus aucune ancienne région.
**Jamais lancé sur le vrai Ptero** ; l'envoi par SFTP et le téléchargement de la Release n'ont pas été essayés.

## 9. Questions pour le propriétaire

1. La nouvelle carte arrive-t-elle avec un wipe (`/wipe tout`) ? Sans wipe, les bases des clans sont perdues mais les
   clans gardent leurs données de base (cœurs, homes) qui ne correspondent plus à rien.
2. D'où vient la nouvelle carte : construite sur le Ptero (dans quel dossier ?) ou reçue toute faite (avec quels mods) ?
3. Le casino et les zones VIP sont-ils au spawn ou sur la carte ?
4. La nouvelle carte a-t-elle une voie de train ?
5. Workflow du §8 écrit (31/10, « fais le plus logique ») : à lancer d'abord en **essai à blanc** quand la nouvelle
   carte sera dans `/carte_nouvelle/`, et lire le résumé avant la vraie exécution.
