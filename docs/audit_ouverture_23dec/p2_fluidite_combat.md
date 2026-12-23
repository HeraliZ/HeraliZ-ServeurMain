# Fluidité du combat côté joueur — deuxième passage (23/12)

Question posée : qu'est-ce qui fait baisser les images par seconde, ou fige une image, quand on se bat avec une arme ?
Tout a été lu dans le vrai code (le nôtre, et TaCZ décompilé) et mesuré hors du jeu avec les vraies classes et les vrais
modèles. **Rien n'a été testé en jeu.** « Mesuré » = chronométré sur un banc d'essai ; « estimé » = calculé.

**En bref**
- Le combat perdait surtout sur des **images figées** (première arme, première tenue, première lunette, ménage de la
  mémoire) et sur une **visée qui avance par bonds**, plus que sur la moyenne d'images par seconde.
- 6 corrections sont déjà dans le code (armes plus légères à dessiner, modèles lus 2 à 3 fois plus vite, image noire de
  la première lunette supprimée…). 2 nouvelles sont prêtes : **visée régulière (07)** et textures de combat (08).
- Options Java et réglages livrés par le launcher : corrects, rien à changer avant l'ouverture.

---

## 1. Comment ça marche

- **Arme en main** : modèle complet, dessiné cube par cube à chaque image (13 440 points en moyenne).
- **Armes des autres joueurs** : version allégée quand elle existe (les 66 armes de nos fiches et celles des packs qui en
  ont une), sinon modèle complet.
- **Accessoires** (viseur, chargeur, poignée) : un petit modèle chacun. 137 sur 170 n'ont pas de version allégée.
- **Tenues** : 3 195 points en moyenne par joueur équipé, 2 539 au-delà de 24 blocs.
- **Première fois** : TaCZ ne lit un modèle que quand il en a besoin. S'il n'est pas prêt, l'image attend.
- **Zoom de visée** : TaCZ le calcule à part, dans des tâches de fond qui dorment 6 ms, sans lien avec les images.
- **Mémoire** : chaque image crée des objets jetables ; quand la réserve est pleine, Java arrête tout pour ranger.

## 2. Liens avec les autres mods

| Élément | Lié à | À savoir |
|---|---|---|
| Rendu des armes | TaCZ, Embeddium | nos raccourcis de dessin doivent reconnaître le tampon d'Embeddium (défaut corrigé par 01) |
| `PrechauffageArmes` | TaCZ, noyau | prépare modèles et textures en fond, une demande à la fois |
| `TexturesDAvance` / `TexturesDouces` (noyau) | armes / équipement | deux outils voisins : le premier prépare d'avance, le second à la première vue |
| Zoom, bras, saut | TaCZ `SecondOrderDynamics`, notre `JumpSwayUtil` | même calcul partagé : la correction 07 vaut pour tous |
| Options Java | launcher, filtre de `spartan.js` | rien à changer (§ 3.4) |

## 3. Ce que ça coûte

**Serveur (TPS) : rien.** Tout ce rapport est sur le PC du joueur.

### 3.1 Les 15 coûts les plus lourds en combat

Scène prise pour le classement : moi et 6 joueurs équipés qui tirent, à moins de 24 blocs. Banc = vraies classes de TaCZ,
d'Embeddium et de nos mods. En jeu, compter environ 2,5 fois le banc (même arme complète : 141 µs au banc, 350 µs en jeu
le 19/11). Une image à 60 images/s dure 16 700 µs.

| # | Quoi (fichier) | Fois par image | Coût | Après correction |
|---|---|---|---|---|
| 1 | Fumée, à moins de 5 blocs d'un fumigène (`SmokeGrenadeEntity` l. 46) | 320 nuages | 9 à 11 écrans pleins superposés : 1 500 µs sur petite carte graphique, 6 000 à 7 000 sur carte intégrée (estimé) | choix, § 7 |
| 2 | Effets des camos animés (`CamoFx`) | 8 au plus | plafonné à 1 500 µs | déjà bon |
| 3 | Mon arme, modèle complet (`BedrockGunModel.render`) | 1 | 350 µs en jeu, 800 pour la plus lourde | **−28 %** (01, 06) |
| 4 | Armes des autres joueurs, version allégée | 6 | 70 à 100 µs chacune ; 350 sans version allégée | **−28 %** (01, 06) |
| 5 | Accessoires sans version allégée | 1 à 5 par arme, à toute distance | `wmags:wmag_rpk` : 1 021 cubes = 1,8 arme entière, ≈ 600 µs (estimé) | idée, § 5 |
| 6 | Ordres de dessin par joueur (8 à 10 textures) | 6 | 50 à 200 µs chacun (estimé) | — |
| 7 | Tenue complète | 6 | 38 µs au banc (76 : plongée), ≈ 95 en jeu | déjà bon |
| 8 | Vidage plein écran du « pochoir » des lunettes, après **chaque** arme | 7 | 20 à 150 µs chacun (estimé) | **seulement avec une lunette (05)** |
| 9 | Douilles, un ordre de dessin chacune (`ShellRender` l. 86) | 12 en rafale, 31 au plus (`ro635v3`) | 100 à 300 µs en tout (estimé) | idée, § 5 |
| 10 | Accessoires relus dans les données de l'objet (`BedrockGunModel` l. 240-258) | 7 | 10 à 20 µs chacun (estimé) | idée, § 5 |
| 11 | Sac à dos (1 000 à 1 600 points) | 6 | 15 à 20 µs chacun (estimé) | déjà bon |
| 12 | Objets jetables (déclenchent le ménage de la mémoire) | 7 armes, 6 tenues | 83 Ko par arme, 2 à 26 Ko par tenue | **67 Ko par arme (06)** |
| 13 | HUD (≈ 45 affichages, dont 27 à nous) | 1 | ≈ 30 µs (estimé) | déjà bon |
| 14 | Zoom calculé en tâche de fond (`SecondOrderDynamics`) | 6 à 7 tâches | ≈ 1 000 réveils par seconde, même sans arme | **0 (07)** |
| 15 | Fabrication des dessins des camos (`CamoShaders`, tranches de 25 ms) | à la connexion | images de 25 à 50 ms pendant quelques secondes | idée, § 5 |

**Gain moyen** dans cette scène : 0,25 à 1 ms par image, soit **+1 à +4 images/s à 60, +2 à +10 à 100** (estimé). C'est
modeste ; le vrai gain est dans les images figées ci-dessous et la régularité de la visée.

### 3.2 Les à-coups de « première fois »

| Ce qui apparaît | Image figée | État |
|---|---|---|
| Arme jamais vue prise en main (200 armes mesurées) | 14 ms en général, 105 au pire (`rpk`), 86 (`vector_firmax`) | **divisé par 2 (02)**, et préparé dès l'ouverture d'un coffre ou d'un corps **(04)** |
| Arme jamais vue chez un autre joueur | 2 ms en général, 22 au pire | **1 ms, 7,5 au pire (02)**, et préparée en fond |
| Texture d'arme 2048 × 2048 | 20 à 38 ms | **décodée en fond (04)** |
| Accessoire ou douille jamais vus | 1,3 ms en général, 20 au pire | **préparés en fond (04)** |
| Tenue jamais vue | 11 à 29 ms | **décodée en fond** (`TexturesDouces`) ; reste 1 à 3 ms d'envoi |
| Première lunette de la partie | **une image noire** | **supprimée (05)** |
| Caisse T7 (largage) | ≈ 40 ms | corrigé par une autre relecture |
| Arbre, gisement, hélicoptère | 10 à 41 ms | corrigé par une autre relecture |
| Craie de la barre, à chaque fouille de corps | 10 à 80 ms | corrigé par une autre relecture |
| Arme jamais vue posée au sol : sa texture | 2 à 38 ms | reste (rare : les armes sont dans les corps et les coffres) |
| C4, charge explosive, avion et caisse du largage, avion de frappe, autocollants, 2 couteaux | 5 à 12 ms chacun | **patch 08 prêt** |
| Camo d'un autre joueur vu la première fois | envoi de 8 Mo à la carte au plus | reste (petit) |
| Dessins des camos à la connexion | 25 à 50 ms par image pendant quelques secondes | reste, hors combat |

### 3.3 La visée avance par bonds (nouveau)

TaCZ calcule le zoom de **tout l'écran** dans une tâche de fond qui dort 6 ms. Selon l'image, 0, 1, 2 ou 3 pas sont
passés : même à 60 images/s bien stables, l'écran avance par bonds inégaux. Simulation avec les formules exactes de TaCZ
(visée en 0,2 s, bord de l'écran en 1080p) :

| Zoom | Images/s | Bond irrégulier moyen (pire) aujourd'hui | Avec 07 (vraie classe corrigée) |
|---|---|---|---|
| × 1,35 (viseur) | 60 | 2,6 px (6) | 0,3 px (2) |
| × 2 | 60 | 5,9 px (17) | 0,8 px (5) |
| × 2 | 100 | 7,0 px (17) | 0,1 px (2) |
| × 4 (lunette) | 60 | 14,7 px (48) | 2,0 px (14) |
| × 4 | 100 | 16,9 px (48) | 0,2 px (6) |

Processeur chargé : aujourd'hui jusqu'à 127 px d'un coup en × 4 ; en × 2, 9 % d'images où le zoom ne bouge pas.
Durée de la visée : la même, à 5 ms près (358 ms avant, 363 au pire après).

### 3.4 La mémoire

- Le launcher donne 4 Go sur un PC « 8 Go » (Windows en annonce un peu moins de 8), 5 Go de 8 à 12, 6 Go au-delà :
  c'est correct, il n'y a rien à changer.
- Les options Java sont celles d'origine de Minecraft, et **je conseille de ne pas y toucher**. Simulation d'un client
  (4 Go, 1,6 Go gardés, 250 Mo d'objets jetables par seconde ; Java 21 ici, 17 dans le jeu) : une pause de 25 à 40 ms
  toutes les 3 s au calme, soit 2 images à 60 images/s. Autres réglages essayés :

| Réglage | Résultat | Avis |
|---|---|---|
| `SurvivorRatio=32` + `MaxTenuringThreshold=1` (réglage connu des serveurs) | aucun gain prouvé : même calcul de ménage (≈ 300 ms en 22 s, 2 paires d'essais au calme) | non |
| Pauses visées à 15 ms | 1 essai, machine chargée : 28 ms au lieu de 56, mais 4 fois plus nombreuses | non |
| Ramasse-miettes « sans pause » (Shenandoah) | 2 paires d'essais : 1 image en retard au lieu de 5 en 16 s, pire image 21 ms au lieu de 40, mais 4 à 16 % de calcul en plus par image | idée, § 5 |

- La vraie façon de gagner est de jeter moins : −20 % d'objets créés par arme (06).

### 3.5 Les réglages

- Profil Performance (graphismes rapides, distance 6, particules au minimum, pas d'ombres, synchronisation coupée),
  plafond à 144 images/s : cohérent, posé une seule fois, respecte les choix du joueur.
- TaCZ : versions allégées à toute distance (réglage d'origine 0 = toujours), trous de balle gardés 8 s : bon.
- Embeddium 0.3.31, EntityCulling 1.11.2, ModernFix, FerriteCore : bons choix, livrés. Aucun fichier de réglage
  d'Embeddium ni d'EntityCulling n'est livré : ce sont leurs réglages d'origine, corrects.

### 3.6 Déjà bon (lu et vérifié, ne pas y toucher)

- **Armes** : effets des camos plafonnés, icônes, sons décodés en fond, animations d'attente une fois par tick, secousse du
  couteau, HUD des munitions, viseur, marqueur de touche, traînées, trous de balle (toujours visibles, à 32 blocs).
- **Zombies** : corps de joueur ordinaire et mâchoire (textures 64 × 64), mutants de 14 à 31 cubes : ≈ 5 µs au banc
  chacun, donc ≈ 0,3 ms en jeu pour 20 zombies (estimé). Leurs gestes ne coûtent rien hors attaque.
- **Fumée** : lumière relue une fois par tick au lieu de chaque image (le coût restant est celui de la carte graphique).
- **Tenues et sacs** : calculés une fois par image et par joueur, version de loin au-delà de 24 blocs.
- **Conteneurs** : dans le terrain (coût nul par image), préparés en fond.
- **Interface, noyau, survie, voix, clans, bases, bunker** : tout sort tout de suite quand il n'y a rien à montrer.
- **Corps, brouillard, tempête, hélicoptère, barre de vie des véhicules** : rien créé à chaque image, nombre plafonné.
- **Aucune texture d'arme n'est animée** : les préparer d'avance ne fait perdre aucune animation (vérifié sur les packs).

## 4. Défauts trouvés

| Gravité | Où | Scénario | État |
|---|---|---|---|
| IMPORTANT | TaCZ `SecondOrderDynamics.java` l. 48-73, lu par `CameraSetupEvent.java` l. 91-142 | à chaque visée, l'écran avance par bonds (3 à 15 px en moyenne) et ralentit si le processeur est chargé | **patch 07** |
| IMPORTANT | TaCZ `RenderHelper.enableItemEntityStencilTest` l. 89-108 | première lunette vue de la partie : une image noire | corrigé (05) |
| IMPORTANT | `CubesItem$Deserializer` (TaCZ) : un lecteur refait pour chaque cube | arme jamais vue : 14 ms, jusqu'à 105 | corrigé (02) |
| IMPORTANT | `PrechauffageArmes` : accessoires, douilles, armes d'un coffre et textures pas préparés | image figée au premier tir ou à la prise en main | corrigé (04) |
| IMPORTANT | Tenues 1024 px décodées sur le fil d'affichage | 11 à 29 ms à la rencontre d'un joueur équipé | corrigé (`TexturesDouces`) |
| PETIT | `BedrockCubePerFaceRenduMixin` l. 35 : tampon d'Embeddium jamais reconnu | faces vides dessinées pour rien, +15 % de points | corrigé (01) |
| PETIT | TaCZ `BedrockPart` l. 82 : jusqu'à 3 rotations créées par pièce | 16 Ko jetés de plus par arme et par image | corrigé (06) |
| PETIT | TaCZ `BedrockGunModel` l. 307 : pochoir vidé après chaque arme | carte graphique | corrigé (05) |
| PETIT | C4, charge, avions, caisse de largage, autocollants, 2 couteaux | 5 à 12 ms, une fois par partie | **patch 08** |

### Patchs

Dans le dossier temporaire de l'audit (`p2_fluidite_combat/`), remis au coordinateur. 01, 02, 04, 05, 06 et la partie
noyau de 03 sont déjà enregistrés dans le dépôt.

| Patch | Appliquer ? | Contrôles faits | Risque |
|---|---|---|---|
| `07_visee_reguliere.patch` | **oui** | compilé ; appliqué par le vrai Mixin sur la vraie classe ; même courbe et même durée ; 0 tâche de fond restante ; 0,2 µs par image | très faible : un fichier, côté joueur, aucune donnée touchée |
| `08_textures_de_combat.patch` | oui | compilé ; textures non animées ; une texture absente est ignorée | 19 Mo de mémoire graphique pris à l'arrivée au lieu de plus tard |

## 5. Pas logique ou à améliorer (idées, après l'ouverture)

1. **Versions allégées des accessoires** : les 10 plus lourds suffiraient (`wmag_rpk` 1 021 cubes, `scope_karrina` 392,
   `wmag_762` 311, `scope_pso1_ak` 243…). Change un peu l'aspect de loin : images à valider.
2. **Douilles dessinées en un seul ordre** au lieu d'un par douille : 0,1 à 0,3 ms en rafale, sans changement visible.
3. **Accessoires gardés en mémoire** tant que l'arme ne change pas : 10 à 20 µs par arme.
4. **Dessins des camos** : tranche de 8 ms au lieu de 25 quand le monde est affiché ; arrivée plus douce.
5. **Tenue de loin** : elle ne retire que 20 % des points ; une version plus simple allégerait les gros combats (à valider).
6. **Ramasse-miettes « sans pause »** : à essayer sur un vrai PC de 8 Go avec `/diagclient`, jamais à l'aveugle.

## 6. À nettoyer

- `TexturesDAvance` et `TexturesDouces` font presque la même chose : à réunir après l'ouverture (les deux marchent
  ensemble, l'un saute ce que l'autre a déjà chargé). Le commentaire de `ClientNoyau` parle encore des « tenues ».
- Rien d'inutile à chaque image n'a été trouvé dans nos mods.

## 7. À décider par le propriétaire

1. **Fumée** : 10 nuages par tick au lieu de 16 rendrait 2 à 3 ms par image dans la fumée aux PC sans carte graphique.
   Chaque nuage est opaque à 80-89 %, mais les bords seraient plus clairs : à regarder avant, c'est une cachette en PvP.
2. **Accessoires allégés** (§ 5, point 1) : d'accord pour préparer des images de comparaison ?

## 8. À tester en jeu

1. Viser 10 fois avec une lunette × 4 en marchant : le zoom doit être doux, sans petits bonds, et durer comme avant.
2. Première lunette de la partie (la prendre dans un coffre, la monter) : aucune image noire.
3. Ouvrir un corps avec 3 armes jamais vues, en prendre une, tirer tout de suite : pas d'arrêt.
4. Croiser un joueur en combinaison hazmat pour la première fois : la tenue arrive en un instant, sans image figée.
5. Combat à 6 ou plus pendant 30 s avec `/diagclient 30` avant et après la mise à jour (fichier `diag/client-…txt`) :
   comparer les images par seconde, la pire image et les pauses de mémoire.
6. Rester 10 s dans un fumigène, et poser une C4 : regarder si le jeu se fige ou ralentit.

**Pas vu en détail** : l'affichage de l'anticheat, l'animation d'inspection des skins. **Pas mesuré** : la carte graphique (pas d'écran ici) ; les durées en jeu, à lire avec `/diagclient`.
