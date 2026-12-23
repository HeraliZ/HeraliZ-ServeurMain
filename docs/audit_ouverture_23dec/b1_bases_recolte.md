# b1 — Bases des clans (CRac) et récolte (relecture et corrections du 23/12)

Relu : `modules/bases` (CRac), `modules/recolte`, leurs réglages (`serveur/config/crac`, `serveur/config/heraliz_recolte`,
`serveur/defaultconfigs/crac-*`), plus le code de Mohist et de WorldGuard que traverse chaque clic d'un joueur.
**Rien n'a été testé en jeu.** L'arbre, avec mes changements, a été compilé (partie serveur et partie joueur, avec les classes
du jeu préparées par d'autres relecteurs) : 0 erreur. Cette compilation ne contrôle pas les mixins et ne remplace pas GitHub.
Pas lu ligne à ligne : quatre fichiers de dessin des pièces (`MeshBuilder`, `MeshClipper`, `TwigMeshes`, fin de `RoofField`),
quelques outils du kit d'interface, la fin de la commande de débogage, et les anciens écrans de groupe (plus ouverts).

## 0. En bref

- **Armoire reprise à la main : fini.** Le correctif `armoire_casse` de b12 est en place **tel quel** dans `PoseBasesBukkit.java`
  (ne pas l'appliquer une deuxième fois). J'y ai seulement ajouté ce qui manquait : moitié haute, règle du combat, message quand
  l'outil en main ne peut pas la casser, textes en trois langues, refus lisible assez longtemps.
- **Correctifs de p5 et p7 : pas appliqués** (le coordinateur le fait après moi). Essayés ensemble dans une copie, par-dessus mes
  changements : ils s'appliquent tous et l'ensemble compile.
- **Livraison** : bases et récolte ont changé des deux côtés. Il faut livrer le jar du serveur **et** celui des joueurs.

### Fichiers modifiés par moi

Dans `modules/bases/src` (15 fichiers, pas encore enregistrés) :

| Fichier | Changement |
|---|---|
| `serveur/…/heraliz/PoseBasesBukkit.java` | C4, vitres, échelles, portes et coffres de base rendus aux non op ; refus de nos mods jamais levés ; correctif de b12 pour la casse |
| `serveur/…/event/ClaimBlockHandler.java` | armoire incassable en combat ; bon message pour un membre sans le droit |
| `serveur/…/event/CasseBlocsServeur.java` | casser le haut de l'armoire = casser le bas, une seule fois |
| `serveur/…/heraliz/DeplacerArmoire.java` | bon message pour un membre sans le droit |
| `serveur/…/heraliz/CoeurDeplacement.java` | délai du cœur redonné en entier après un redémarrage |
| `serveur/…/bases/EffacerBase.java` | `/base effacer <joueur>` ne vise plus la base d'un autre clan |
| `serveur/…/bases/Deplacements.java` | deux textes de secours justes (`/rtp`, `/spawn`) |
| `serveur/…/build/world/StructureService.java` | C4 ou charge en main : le clic sur une porte ou une fenêtre ennemie le lance |
| `commun/…/block/ClaimBlockHaut.java` | la moitié haute se casse à la même vitesse que la basse |
| `commun/…/event/CasseBlocs.java` | armoire frappée avec un outil qui ne casse rien : refus immédiat et expliqué |
| `client/…/build/client/BuildClientSetup.java` | fissures visibles quand on frappe le haut |
| `client/…/build/client/HammerController.java` | un refus long reste affiché le temps de le lire |
| `client/resources/assets/crac/lang/{fr_fr,en_us,ru_ru}.json` | textes de l'armoire, de `/rtp` et de `/spawn` |

Dans `modules/recolte/src/commun` (déjà enregistrés, récolte 1.1.4) : `entites/Arbre.java` et `entites/Gisement.java`.
Les trois fichiers `client` de la récolte modifiés dans l'arbre ne sont pas de moi.

### Ce qui reste à faire

1. Appliquer les correctifs de p5 et p7, fabriquer bases sur GitHub, livrer serveur et joueurs.
2. Refaire les essais de la partie 8 avec un compte **non op** : aucun n'a été fait.
3. Regarder la région de la carte (`/rg info`) : ses drapeaux ne sont pas dans le dépôt, je n'ai pas pu les lire.
4. Après l'ouverture : partie 6 (nettoyage) et les questions de la partie 7.

## 1. Comment ça marche

### CRac : les bases façon Rust

- **Construire** : un plan de construction (fondations, murs, planchers, portes, fenêtres) et un marteau (améliorer, réparer,
  démolir). Tout commence en brindilles, puis bois, pierre, métal, blindé. Une pièce posée se démolit pendant 10 minutes.
- **L'armoire** (« Claim Block ») : une par clan, sur une fondation. Elle donne une zone au clan (rayon 20 à 29 blocs) et la
  protège. Deux armoires sont à 63 blocs au moins l'une de l'autre. Sans armoire, une seule pièce est permise.
- **L'entretien** : planches, pierre ou métal dans l'armoire, pour 24 h. Réserve vide : la base s'use de 10 % par heure
  jusqu'à 30 %, puis de 5 % par heure.
- **Les objets de base** : caisse en métal, coffres par rareté (14, 12, 10, 8 et 5 par base), four, une seule Table
  d'armurier par base. Ils se posent sur un sol de la base, jamais dans la nature.
- **Le raid** : seuls le C4 (300 dégâts) et la charge (130, ratée 15 fois sur 100) abîment une base. Un raid bloque la
  construction, la réparation et le retrait de l'armoire pendant 5 minutes. Armoire détruite pendant un raid : la base reste
  réservée 24 h à son clan.
- **Le cœur de clan** : il porte les points de saison. Un ennemi le prend en 90 s. Le déplacer coûte 50 000 hérals, puis le
  clan a 10 minutes pour le reposer, sinon il perd **tous** ses points.
- **Commandes du joueur** : `/sethome <nom>` sur une fondation de sa base, `/home`, `/rtp`, `/spawn`, `/base info`,
  `/base abandonner`, `/coeur deplacer`. Staff : `/base armoires`, `/base effacer <joueur>`, `/coffres voir`, `/protection`.
- **Un nouveau joueur** : Varga l'emmène dans un monde à part (`crac:tuto`) où il construit une cabane d'essai avec un kit ;
  son inventaire est mis de côté dans un fichier, puis rendu.
- **Où c'est enregistré** : dans le monde (`data/` : pièces, zones, groupes, cœurs, armoires perdues), écrit en arrière-plan ;
  le point `/spawn` et les inventaires du tutoriel dans `crac/`, à la racine du serveur.

### Déménager : ce que le clan doit faire

1. Vider et ramasser ses coffres (voir plus bas).
2. Moins de 15 minutes après la pose : marteau en main, clic droit sur l'armoire ; tout revient dans l'inventaire.
3. Après 15 minutes : **main vide, clic gauche maintenu environ 6 secondes** sur l'armoire, en haut ou en bas. Elle tombe au
   sol avec son entretien. La base n'est plus protégée aussitôt, et n'importe qui peut la prendre.
4. Poser une fondation ailleurs, l'armoire dessus, puis refaire `/sethome`.
5. **En dernier**, le cœur de clan : `/coeur deplacer` à côté de lui, puis le reposer en 10 minutes dans la nouvelle zone.

Refusé : à un autre clan, à un membre sans le droit « Gérer la base », pendant un raid, en combat. La taille de zone payée en
métal n'est pas rendue à la casse (le marteau, lui, la rend) ; celle payée par l'arbre du clan est gardée.

### Reprendre un objet posé (question du coordinateur)

- **Coffre, caisse, four, table** : accroupi + clic droit, ou clic droit avec le marteau. C'est un message propre à CRac :
  WorldGuard ne le voit pas, donc **le chemin est ouvert à un joueur non op**. Conditions : vide, à 6 blocs au plus et en vue,
  droit de casser du clan, ni combat ni raid. L'objet revient dans l'inventaire (ou aux pieds), avec ses dégâts.
- **Porte, fenêtre** : ce sont des morceaux de pièce, ils partent avec elle au marteau. **Vitre, barreaux** : choix « retirer »
  de la roue du marteau. **Échelle de raid** : détruite à la main ou par balles.
- Rien d'autre ne se casse à la main en survie. L'armoire était donc le seul objet annoncé « à casser » et refusé par la région.

### Récolte : arbres et gisements

- **Le joueur** : hache ou pioche de récolte en main, il frappe un arbre (12 coups, 6 bûches), une pierre (16 coups, 6 à 9), du
  métal (20 coups, 4 à 8) ou du titane (24 coups, 2 à 5). Un coup toutes les 1,2 s, à 3 blocs.
- **La carte** : 1 500 arbres, 1 200 pierres, 300 métaux, 90 titanes au plus. Ils reviennent ailleurs après 30, 40, 120 et
  240 minutes, jamais à moins de 70 blocs d'un joueur ni dans une base ; un sur cinq environ dans la zone de neige.
- **Ce sont des entités, pas des blocs** : rien n'est posé dans la carte. Places dans `<monde>/data/heraliz_recolte.dat`.
- **Redémarrage** : ressources et coups déjà donnés sont gardés, sans doublon.
- **Inventaire plein** : le reste tombe aux pieds du joueur.

## 2. Liens avec les autres mods

| Autre mod | Ce qu'il apporte | S'il manque ou plante |
|---|---|---|
| Noyau | combat, bandeaux, écritures en arrière-plan | obligatoire : CRac ne démarre pas sans lui |
| Clans | un clan = un groupe de base, droits, banque, points de saison | plus de nouveau groupe, donc plus de nouvelle base |
| WorldGuard, AuthMe | régions, connexion | illisibles : aucun refus n'est levé (prudent), avec une ligne au journal |
| Quêtes | Varga, tutoriel, marchands, remise à zéro | pas de tutoriel, le reste marche |
| Loot, Tactique, TaCZ | fouille, objets à vie, table d'armurier | la fonction liée s'arrête, sans plantage |
| Survie, ClashWar | joueur à terre, matchs | règles non appliquées, le reste marche |
| Spartan | cache ce qui est derrière les murs des bases | plus de protection contre la triche de vue |

## 3. Ce que ça coûte

- **Tick mesuré, serveur vide (profil du 23/12)** : récolte 0,03 ms ; CRac trop petit pour apparaître. Avec 150 bots
  (21/11) : CRac 0,4 ms sur les 50 permis.
- **Deux gels mesurés, réglés par les correctifs de p7** : **741 ms** quand une grande base se charge, **271 ms** au premier
  plan pris en main après chaque redémarrage.
- **40 bases pleines (estimé)** : une base de 250 pièces = 20 000 à 30 000 faces, dessinées avec le terrain : rien à recalculer
  à chaque image. À distance de vue 8, on voit 1 à 3 bases : quelques pour cent d'une vue normale. Mémoire du serveur : 50 à
  90 Mo pour 25 bases chargées. Réseau : 40 à 70 Ko par base, une fois, à l'arrivée. Sauvegarde en arrière-plan.
- **À chaque image** : seulement l'écran de l'armoire (à 16 blocs), les points du cœur (24), un coffre ouvert, les échelles.
- **Récolte (estimé)** : une poignée d'arbres visibles, 580 à 1 940 faces chacun ; un petit message par coup.
- **Reste à gagner** : environ 18 faces cachées par mur (−14 %), à faire après l'ouverture.

## 4. Défauts trouvés

| Gravité | Où | Ce qui se passait | État |
|---|---|---|---|
| BLOQUANT (raids) | `PoseBasesBukkit`, `C4Item.java:43`, `ExplosiveChargeItem.java:43` | Joueur non op : aucun C4 ni charge ne partait dès qu'un bloc était à moins de 4,5 blocs | **corrigé** |
| BLOQUANT (déménagement) | `ClaimBlockHandler.onBreak`, `DeplacerArmoire.java:69` | Passé 15 minutes, la région refusait à tout non op de casser son armoire, sans un mot : clan coincé pour toujours | **corrigé** (b12, complété) |
| IMPORTANT | `ClaimBlockHaut` | La moitié haute de l'armoire, celle qu'on vise debout, ne se cassait pas et ne disait rien | **corrigé** |
| IMPORTANT | `CoffresLimites.java:102`, `PoseBasesBukkit.pose` | Depuis le 29/11, limite de coffres et « une table par base » ne tenaient plus, pour personne | **corrigé** |
| IMPORTANT | mêmes écouteurs | Au hasard de chaque démarrage, une armoire refusée (sans clan, zone interdite, deuxième armoire) pouvait passer | **corrigé** |
| IMPORTANT | `StructureService.onUse` | C4 en main sur une porte ennemie : il ne partait que si l'on s'accroupissait (tout le monde) | **corrigé** |
| IMPORTANT | mêmes écouteurs | Non op : vitres et barreaux, deuxième échelle, caisse sur caisse refusés sans un mot | **corrigé** |
| IMPORTANT (PvP) | `Gisement.java:38`, `Arbre.java:49` | Une pierre neuve arrêtait les balles 40 cm au-dessus de ce qu'on voit ; bouleaux trop hauts de 3 m | **corrigé** (récolte 1.1.4) |
| IMPORTANT, rare | `CoeurDeplacement.java:73` | Serveur arrêté plus de 10 minutes pendant un déplacement du cœur : le clan perdait tous ses points | **corrigé** |
| IMPORTANT | `StructureIntegrity.java:139` | Gel mesuré de 741 ms : tous les blocs d'une base vérifiés dans le même tick | correctif de p7, relu, à appliquer |
| IMPORTANT | `ZonesConstruction.charger` | Gel mesuré de 271 ms après chaque redémarrage | correctif de p7, relu, à appliquer |
| IMPORTANT, hors de ma partie | anticheat `KillAuraCheck.java` | Joueur honnête collé à un tronc et visant bas : pris pour un tricheur, coups annulés 3 s, alertes au staff | **corrigé** (déjà dans l'arbre) |
| PETIT | portes, coffres, fours, armoire | Leur ouverture dépendait des drapeaux de la région (`use`, `interact`, `chest-access`) | **corrigé** |
| PETIT | `ClaimBlockHandler.onBreak` | L'armoire se cassait en combat, alors que le marteau le refuse | **corrigé** |
| PETIT | `ClaimBlockHandler`, `DeplacerArmoire` | Un membre sans le droit « Gérer la base » lisait « pas à ton groupe » | **corrigé** |
| PETIT | `HammerController` | Tout refus au marteau disparaissait après 1,5 s, même long | **corrigé** (8 s au plus) |
| PETIT | `EffacerBase.java:165` | `/base effacer <joueur>` pouvait viser la base d'un autre clan restée sans armoire | **corrigé** |
| PETIT | `Deplacements.java` | `/rtp` et `/spawn` donnaient une consigne fausse | **corrigé** |
| PETIT | `Apparition.java:219` | Après un plantage, les places perdues se libèrent une par seconde (jusqu'à 50 min) ; aucun doublon | laissé |

### Casser l'armoire : ce qui a été vérifié dans le code

- **Ordre dans la version exacte de Mohist** (décompilée) : l'événement de Forge part, celui de Bukkit est lancé à l'intérieur.
  L'ordre avec notre règle (`ClaimBlockHandler.onBreak`) change d'un démarrage à l'autre, mais les deux marchent : un refus venu
  de nos mods est noté avant les plugins et n'est jamais levé ; celui de la région est levé en dernier, puis CRac juge.
- **Plugins réels** : seuls WorldGuard et AuthMe écoutent la casse.
- **Cas couverts** : joueur pas encore passé par `/login` (rien n'est levé), casse déjà refusée par nos mods (jamais levée), tout
  autre bloc (reste refusé). b12 a rejoué son correctif au banc, avec et sans AuthMe ; **mes ajouts n'y ont pas été rejoués**.
- **Rien en double** : le stock est vidé une seule fois au retrait du bloc, l'armoire vient de sa table de butin. La moitié
  haute ne donne rien : la casser lance une seule casse normale de la moitié basse.
- **Outil en main** : hache et pioche de récolte ne cassent aucun bloc ; les fissures allaient au bout puis repartaient de zéro.
  C'est maintenant refusé tout de suite, avec « L'armoire de ta base se casse à main vide ».

### Joueur non op : chemin relu pour chaque action

Bon dans le code, après correction : armoire, coffres, caisse, table, four, échelle, vitres, barreaux, cœur, C4, charge ; ouvrir
une porte ou un coffre de base, objet en main ou non ; améliorer, réparer, démolir ; ramasser ; frapper un arbre ou un gisement
(aucun événement Bukkit : une région ne peut pas le refuser). CRac n'a ni lit, ni piège, ni porte de garage à poser.

### Pose de l'armoire : cas relus

Premier clan du serveur, clan dissous, armoire reprise puis reposée, accroupi, base près d'une zone interdite (seules les cases
des pièces et de l'armoire comptent), serveur juste redémarré : bon. Visée ailleurs que sur une base : le joueur lit maintenant
où la poser. Main gauche : coupée en jeu depuis le 31/10.

## 5. Pas logique ou à améliorer

- **Une base que personne n'approche ne coûte rien et ne s'use pas** : l'entretien ne se paie que si ses tronçons sont chargés.
- **Les brindilles** ne coûtent pas d'entretien et ne s'usent pas dans une zone.
- **Un clan parti pour toujours garde sa place** (63 blocs autour) : le retrait des bases abandonnées est coupé.
- **Vocabulaire** : « Claim Block », « claim », « groupe » et « armoire » désignent la même chose dans une soixantaine de textes.
  Un correctif de p5 change le nom de l'objet et ses infobulles ; le reste (bases, pnj, monde) est à reprendre en une fois.
- **C4 en main devant un coffre ennemi** : le clic ouvre la fouille ; il faut s'accroupir pour le lancer. À dire aux joueurs.
- **Pas de réapparition à la base** tant que personne n'a fait `/sethome` (votre choix du 03/11).
- **Arbres et pierres** n'apparaissent qu'à 51 blocs (réglage `other` de `spigot.yml`), alors que le jeu les dessinerait à 96.
- **Une fondation se pose par-dessus un arbre ou une pierre** : sans danger, mais bizarre à voir.
- **Cœur de clan** : casser l'armoire ne rappelle pas que le cœur reste sur place. Un rappel serait utile.

## 6. À nettoyer (après l'ouverture)

- **Anciens écrans de groupe**, jamais ouverts depuis CRac 1.16.0 : `client/group/` (`GroupCreateScreen`, `GroupManageScreen`,
  `AddMemberScreen`, `InvitationsScreen`, `ConfirmScreen`, `ConfirmationEcran`, environ 1 100 lignes) et leurs 7 paquets. Les
  retirer change les numéros des paquets : serveur et joueurs à mettre à jour ensemble.
- **Jamais appelés** : `ClanAccess.viaClan`, `ClaimUpkeep.consumeAndCheck`, `removeByGroup`, `releaseClaim`,
  `releaseClaimAnywhere`, `AccesBase.armoireDe`, `HeralizC4` (liste vide depuis le 19/11), `RadialMenuScreen.benchHold`.
- **Pièces retirées** : toits (26/10) et rampe triangle (28/10). `RoofField.java` (751 lignes) ne sert plus qu'aux bases déjà
  sauvegardées ; à retirer après une remise à zéro complète, sans changer l'ordre des listes de pièces.
- **Règle `#crac:raid_access`** : échelles et trappes de Minecraft, que plus aucun joueur ne peut obtenir.

## 7. À décider par le propriétaire

1. **La région de la carte** : tapez `/rg info` et vérifiez `interact`, `use`, `chest-access` et `pvp` sur `allow`, en laissant la
   pose et la casse de blocs refusées. Risque si c'est faux : PNJ, véhicules ou portes de la carte refusés aux joueurs.
2. **Retirer les bases des clans partis ?** Conseil : oui, après 14 jours sans aucun membre connecté. Risque : un joueur en
   vacances perd sa base ; à annoncer.
3. **Faire payer l'entretien même quand personne n'est près de la base ?** Conseil : pas maintenant ; à voir après une semaine.
4. **Voir les arbres de plus loin (51 blocs aujourd'hui) ?** Conseil : suivre le correctif de b4 sur les distances d'affichage.

## 8. À tester en jeu (avec un compte NON op, en survie)

1. Créer un clan, poser une fondation, puis l'armoire dessus. Ajouter deux coffres et une porte ; les ouvrir.
2. Attendre 16 minutes. Au marteau sur l'armoire : lire le nouveau message (il doit rester environ 8 s).
3. Main vide, clic gauche maintenu sur le **haut** de l'armoire : les fissures avancent, elle tombe avec son entretien. La
   reposer, attendre, recommencer par le **bas**. À chaque fois, une seule armoire au sol.
4. Même chose hache de récolte en main : « se casse à main vide » s'affiche, rien ne bouge.
5. Un joueur d'un autre clan, puis un membre sans « Gérer la base », essaient de casser l'armoire : refusé, avec la raison.
6. Devant une porte ennemie, sans s'accroupir : lancer un C4, puis une charge.
7. Poser un coffre de trop, puis une deuxième Table d'armurier : refusé.
8. Couper un arbre collé au tronc en visant le bas : aucune alerte de l'anticheat.

Dans le journal du serveur, une ligne `[CRac] objets de base : refus de WorldGuard levé (…)` prouve que la région refusait et que
le correctif a servi.
