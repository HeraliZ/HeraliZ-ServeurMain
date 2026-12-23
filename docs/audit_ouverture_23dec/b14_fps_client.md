# b14 — Images par seconde : tout ce qui tourne sur le PC du joueur (23/12)

Relecture seule : je n'ai modifié aucun fichier du projet. Les correctifs que j'ai préparés (tableau A du 3.2, défauts 1, 2, 4 et 5) ont été
**appliqués par le relecteur principal le 23/12 à 15 h 59** (commit `58c9bcf6`). Contrôle fait ensuite : les dix fichiers modifiés compilent sans erreur avec les vraies classes de
Minecraft 1.20.1 et de Forge. **Rien n'a été testé en jeu.** D'où viennent les chiffres :
- **mesuré** : le vrai code (icône « allongé », lampes, borne) lancé hors du jeu. La machine a un processeur lent (2,1 GHz), proche
  d'un petit PC ; un bon PC de jeu va environ 2 fois plus vite ;
- **simulé** : la copie de la vraie carte, avec la vraie bibliothèque d'EntityCulling et le parcours du décor d'Embeddium refait ;
- **estimé** : calcul, jamais mesuré. C'est écrit à chaque fois.

## 1. Comment ça marche

Pour 60 images par seconde, le PC a 16,7 ms par image (6,9 ms pour 144). Trois postes se les partagent :

| Poste | Ce qui pèse | Petit PC (carte intégrée, 8 Go) | Gros PC |
|---|---|---|---|
| Décor (carte graphique) | conteneurs de loot, feuilles, sapins | **limite en ville** | négligeable |
| Joueurs, armes, zombies, lampes (processeur) | armes, armures, sacs, visages | **limite au spawn plein** | limite à 100 joueurs vus |
| Interface (processeur) | une icône dessinée avec 22 000 points (corrigé) | perdait 1,3 ms à chaque image | perdait 0,6 ms |

En bref :
1. **L'état est bon.** Presque tout sort tout de suite quand il n'y a rien à faire : aucune boîte de visibilité infinie, aucune
   mémoire qui grossit sans limite trouvée.
2. **Fait, pour tout le monde et tout le temps** : l'icône « allongé » coûte 82 % de moins, pour le même dessin.
3. **Fait, en ville** : les lampes des pièces et étages voisins ne sont plus dessinées à travers les murs (−72 % à l'intérieur).
4. **Le plus gros gain restant sur un petit PC** : une version allégée des conteneurs au-delà de 48 blocs. En grande ville, moitié
   moins de décor à dessiner. Pas avant l'ouverture : il faut la tester.
5. Pas de nouveau mod chez les joueurs avant l'ouverture.

## 2. Liens avec les autres mods

**Livrés aux joueurs** (vérifié dans `outils/construire.py`, `ranger()` : tout `serveur/mods-tiers` part aussi aux joueurs) :
Embeddium 0.3.31, EntityCulling 1.11.2, ModernFix 5.27.85, FerriteCore 6.0.1, MemoryLeakFix 1.1.5. **Aucun fichier de réglage n'est
livré** (`outils/pack_launcher.py`) : ils tournent avec leurs réglages d'origine.

| Mod | Réglages d'origine | À changer ? |
|---|---|---|
| Embeddium | déjà les plus rapides (brouillard, faces cachées, textures animées visibles seulement, format compact) | rien |
| EntityCulling | cache ce qui est derrière un mur ; aucun de nos blocs ni entités n'est exclu | rien ; son défaut au-delà de 64 blocs est contourné (défaut 2) |
| ModernFix | `faster_item_rendering` éteint (icônes seulement) ; `dynamic_resources` éteint | non : le second casserait nos modèles (loot, bases) |
| FerriteCore, MemoryLeakFix | tout allumé | rien |
| TaCZ | armes des autres joueurs toujours en version allégée (`GunLodRenderDistance = 0`) | rien, c'est le plus rapide |

**Mods proposés sur Internet** (Forge 1.20.1) :

| Mod | Apport | Risque chez nous | Avis |
|---|---|---|---|
| [ImmediatelyFast](https://github.com/RaphiMC/ImmediatelyFast/tree/1.20) | regroupe les envois de l'interface, des entités et des textes ; son auteur annonce +40 % sur l'interface | moyen : barre d'objets transparente avec l'établi de TaCZ ([604](https://github.com/RaphiMC/ImmediatelyFast/issues/604), vu en 1.19.2) ; il coupe lui-même `hud_batching` avec Scorched Guns 2 (armes) et Draconic Evolution (programmes de rendu maison, comme nos camos) ([journal](https://modrinth.com/mod/immediatelyfast/changelog), [247](https://github.com/RaphiMC/ImmediatelyFast/issues/247)) | **après**, à 3 ou 4 testeurs, d'abord avec `hud_batching = false` |
| [Dynamic FPS](https://modrinth.com/mod/dynamic-fps) | ralentit le jeu en arrière-plan | faible | après ; 5 lignes dans notre interface feraient pareil |
| [More Culling Reforged](https://www.curseforge.com/minecraft/mc-mods/more-culling-reforged) | cache des faces de feuilles | portage non officiel (page lue seulement dans les résultats de recherche) ; nos feuilles sont déjà en « Rapide » par défaut | non |
| [Radium](https://modrinth.com/project/2gvRmQXx), Canary (Lithium) | accélèrent les calculs du **serveur** | presque rien à gagner sur le PC du joueur | non |

## 3. Ce que ça coûte

### 3.1 Le décor, par endroit (simulé, faces envoyées à la carte graphique par image)

| Endroit (x, z) | Vue 6 (réglage par défaut) | Vue 8 | Dont conteneurs |
|---|---|---|---|
| Grande ville (−264, 1656) | 736 000 (pire 1 068 000) | 1 152 000 | **72 %** |
| Ville voisine (−600, 1624) | 538 000 | 840 000 | 67 à 69 % |
| Forêt nord (−216, −72) | 325 000 | 500 000 | presque 0 : feuilles 30 %, barrières qui servent de branches 38 % |
| Désert (1240, 152) | 224 000 | 255 000 | 70 à 74 % |
| Campagne | 35 000 | 59 000 | – |

Estimé pour la grande ville : 7 ms par image en vue 6 et 11 ms en vue 8 sur une Intel UHD 620, 4 ms sur une GTX 1050, 1 ms sur une RTX
3060. Mémoire graphique du décor : 170 Mo (vue 6) à 300 Mo (vue 8), plus la grande texture des blocs (268 Mo et ses mipmaps).

### 3.2 Les 15 plus gros coûts restants

**A. Appliqués avant l'ouverture : sûrs et invisibles** (commit `58c9bcf6`, le code avant / après y est).

| N° | Coût | Où | Avant → après | Fichier |
|---|---|---|---|---|
| 1 | Icône « allongé » : 38 petits disques à 72 côtés. Allège aussi les cercles des effets et la barre « à terre » | partout, chaque joueur vivant | **1,33 ms → 0,24 ms** par image (21 960 → 4 600 points). Refait avec le vrai tampon de Minecraft, machine chargée : 0,8 à 1,7 ms → 0,14 à 0,23 ms. Écart au vrai cercle : 0,012 unité au plus | `noyau/.../kit/Formes.java:212` |
| 2 | Lampes de plafond (10 305 sur la carte) dessinées à travers murs et plafonds | intérieurs, villes | dedans **0,16 → 0,04 ms**, une vue sur dix 0,39 → 0,12 ms ; dehors 0,09 → 0,05 ms (simulé). Halos et cônes de lumière vérifiés : ils tiennent dans les nouvelles boîtes | `boutique/.../DecorBlockEntity.java:138` |
| 3 | Borne de départ : 106 Ko jetés par image et par borne | spawn | 106 Ko → 0 ; le calcul reste à 0,13 ms (mesuré, dessin identique) | `monde/.../spawn/BorneHologramme.java` |
| 4 | Pose des armes de mêlée revue à chaque image pour tous les joueurs ; passages de carte jamais oubliés ; tableau recréé pour chaque face des ponts | spawn plein, bunker | environ 0,03 ms à 100 joueurs (estimé) ; surtout moins de mémoire jetée | `IdleAnimationHandler`, `KeycardSwipes`, `PontRenderer` |

**B. Plus tard : gain réel, mais à tester en jeu.** Classé par gain sur un petit PC.

| N° | Coût | Où | Chiffre | Piste |
|---|---|---|---|---|
| 5 | **Conteneurs de loot** : même modèle de près et de loin | villes, désert | 80 à 87 % de leurs faces sont à plus de 48 blocs. Version lointaine : 183 695 → 41 163 faces pour les 246 modèles, soit **−46 % (vue 6) à −50 % (vue 8) de décor en grande ville** (simulé), écart d'un pixel d'écran | section 5 |
| 6 | **Joueurs équipés** : arme 0,07 à 0,1 ms, armure jusqu'à 1 668 faces, sac jusqu'à 402 faces à toute distance | spawn plein, ClashWar | environ 0,2 ms par joueur équipé vu, soit 10 ms pour 50 (estimé) | vraie version de loin pour plongée et combinaisons (1 095 à 1 516 faces même de loin) et pour les sacs |
| 7 | **Fabrication des 92 dessins de skins**, 25 ms au moins par image | première connexion de chaque lancement | plusieurs secondes sous 30 images par seconde ; 75 dessins prenaient 5 s le 26/10 | `CamoShaders.java:73` : skins portés d'abord, le reste pendant l'écran de connexion et les menus. Les étaler en jeu ne ferait que des à-coups plus longs |
| 8 | Lustres et ampoules recalculés à chaque image à moins de 9 blocs | intérieurs | lustre 0,27 ms (0,6 ms quand il est refait), ampoule 0,05 ms (mesuré) | modèle gardé dans la carte graphique, balancement par la matrice |
| 9 | Sapins à récolter : 7 744 points par arbre, à toute distance | forêts | 0,15 à 0,27 ms par arbre vu (calculé) | `RenduArbre.java:100` : sans les branches au-delà de 32 blocs, −40 % |
| 10 | Portes de bunker (HBM), dessinées jusqu'à 128 blocs à travers tout | bunkers, et la surface juste au-dessus | environ 0,05 ms par porte (estimé) ; 6 questions à la carte graphique par morceau (`SingleMeshVboRenderer.java:439-444`) | mesurer avec `/diagclient 30` dans un bunker, puis cacher ce qui est enterré |
| 11 | Véhicules (autre auteur) : 6 000 à 15 600 points recalculés à chaque image | routes, spawn des véhicules | 0,1 à 0,3 ms par véhicule vu (calculé) | rien de simple |
| 12 | Interface : une cinquantaine de surcouches, chacune son envoi | partout | non mesuré | ImmediatelyFast (section 2) |
| 13 | Cascades visibles à 160 blocs, même derrière la roche | là où il y en a : aucune sur cette copie de la carte | 0,55 ms chacune (calculé) | moitié moins de colonnes au-delà de 48 blocs |
| 14 | 569 698 barrières de sapin posées comme branches : 40 faces chacune | forêts | 38 % du décor en forêt nord | modèle plus simple : ça se verrait un peu, à montrer au propriétaire |
| 15 | Gares : 10 textes par panneau jusqu'à 96 blocs ; rails refaits toutes les 5 s | gares | 0,05 ms par panneau ; 0,5 à 1 ms par morceau de voie (estimé) | ne dessiner que les textes du côté visible (moitié moins, invisible) ; rails refaits seulement si la lumière a changé |

### 3.3 Ce qui tourne à chaque image et à chaque tick

| Branchement | Combien chez nous | Quand il n'y a rien à faire |
|---|---|---|
| Surcouches d'interface | 24 (+ 26 de Minecraft) : bandeaux, combat, effets, allongé, munitions, soins, barre d'objets, quêtes, radio, solde, extraction, pings, corps, usure, contamination, à terre, voix, construction, raid, purge, plongée, vision nocturne, ClashWar, casino… | sortent tout de suite, **sauf** « allongé », « munitions » (arme en main), barre d'objets et voix, toujours affichées |
| `RenderGui(Overlay)Event` | environ 20 (indicateurs de dégâts, onglet Tab, chat, tutoriel, cinématique…) | un test, puis sortie |
| `RenderLevelStageEvent` | 27 : bases 6, monde 7, armes 2, bunker 3, clans, ClashWar, PNJ 2, sacs, survie, voix, équipement, casino | sortie tout de suite sans plan, marteau, zone, ping ni carte en cours. `renderAttackHitBox` est vide. Exceptions : le train (`TrainClient:219`) teste ses rames à chaque image ; les passages de carte (défaut 5, corrigé) |
| `RenderTickEvent` | 20 (camos, icônes d'armes, son du train, caméra, ambiance, casino, diagnostic…) | un test. `IdleAnimationHandler` parcourait tous les joueurs à chaque image : une fois par tick depuis le correctif 4 |
| `ClientTickEvent` | environ 70, dans tous les modules | sortie immédiate, ou travail toutes les 20 à 200 ticks |
| Caméra, brouillard, champ de vision | environ 25 | un calcul simple |
| `RenderPlayerEvent`, `RenderLivingEvent`, `RenderHandEvent` | 14, 2 et 15 | une recherche dans une liste presque toujours vide |
| Infobulles | 5 | seulement objet sous la souris |
| Couches sur les joueurs | corps 3D (voix), armure, deuxième arme, mannequin, sac, emotes (2), exécution, contour de base, terminal | dessinées seulement si portées ; le corps 3D remplace celui de Minecraft |
| Mixins de rendu | environ 30, dont `EntityRenderDispatcher`, `BlockEntityRenderDispatcher`, `ItemRenderer`, `GameRenderer`, `LevelRenderer`, `Gui`, `Minecraft`, inventaires | un test vrai/faux |

- **Mémoire jetée à chaque image** : la borne et les ponts de corde (corrigé) ; restent les textes du suivi de quête et des panneaux de
  gare. Le reste est petit.
- **Appels qui font attendre la carte graphique** : seulement les portes de bunker en cours de partie ; sinon captures de l'anticheat,
  chargement des camos, photo d'icône d'arme (une par image au plus).
- **Recherche par nom à chaque image** : seulement les portes de bunker, qui refabriquent un texte par morceau pour retrouver leur modèle
  (`DoorRenderer.java:355, 416, 460`). Aucune texture ni aucun tampon recréé à chaque image dans le code relu.
- **Réflexion** : une dizaine d'appels entre nos mods par image (à terre, match, réserve de munitions…). Chaque lien est cherché une seule fois
  puis gardé : 5 à 16 milliardièmes de seconde par appel (mesuré), donc rien.

### 3.4 Distances d'affichage

| Bloc animé | Blocs | Caché par les murs ? |
|---|---|---|
| Coffre de base, casino, caisse à ouvrir, étagère à sacs | 64 (version légère à 24 ou 12) | oui |
| Lampes et petit décor du casino | 56 | oui ; boîte resserrée (correctif 2) |
| Coffre T7, mélangeur | 48 | oui |
| Écran d'armoire / cœur de clan | 16 / 24 | oui |
| Échelle, caisse de ravitaillement, panneau de gare, lanterne de corde | 96 | non depuis la correction du défaut 2 : peu nombreux (4 panneaux de gare au plus à la fois, 0,2 ms au pire) |
| Porte de bunker / sas | 128 / 64 | **non** |
| Drapeau de clan / mur ClashWar / borne | 128 / 96 / 64 | non (se voient de loin, peu nombreux) |
| Ascenseur, pont / cascade / grands décors (éolienne, phare, grue) | 192 / 160 / 64 à 384 | non, voulu |

Entités : corps 48, dépôt de minerai 64, arbre 96, hélicoptère et caisse de largage 256 à 320, avion 512. En pratique c'est le
serveur qui coupe avant, à environ 41 blocs (défaut 3). Les autres joueurs ne sont jamais coupés par le réglage. Boîtes : aucune
infinie ; derrière la caméra, rien n'est dessiné. Les joueurs derrière un mur ne sont même pas envoyés (anticheat).

### 3.5 Mémoire et premières fois

Tout ce que j'ai suivi a une limite ou est libéré : visages (75 Mo pour 150 joueurs), positions des camos (256 Mo au plus), icônes
d'armes (5 Mo), lampes et machines (libérées après 240 images sans être vues), conteneurs (41 Mo, plus 138 Mo au pire quand on les a
tous vus, estimé). À-coups restants : les skins (n° 7), le premier sac camouflé vu (sa texture est calculée sur le moment), le ciel
(2 à 5 ms, une fois). Première arme et premiers conteneurs : déjà préparés à l'avance.

## 4. Défauts trouvés

| N° | Gravité | Fichier:ligne | Scénario | État |
|---|---|---|---|---|
| 1 | **IMPORTANT** (images par seconde) | `Formes.java:207` (avant correction), appelé par `HudAllonge.java:66` | Chaque joueur vivant, à chaque image, même sans rien faire : 22 000 points envoyés pour une icône de 15 unités de large, soit 8 % du temps d'une image à 60 images par seconde sur un petit PC | **Corrigé** |
| 2 | PETIT (visible) | `CullTask.java:129` d'EntityCulling, avec nos blocs vus à 96 : échelle, caisse de ravitaillement, panneau de gare, lanterne de corde | EntityCulling ne revoit pas un bloc au-delà de 64. Un joueur voit une **caisse de ravitaillement** cachée par une colline à 60 blocs, recule à 70 avec la vue dégagée : elle restait invisible. Pareil pour une échelle de raid. Toujours présent dans la [dernière version du mod](https://github.com/tr7zw/EntityCulling/blob/main/src/main/java/dev/tr7zw/entityculling/CullTask.java) | **Corrigé** (`shouldRenderOffScreen` à vrai) |
| 3 | PETIT (choix appliqué deux fois) | `serveur/spigot.yml:98-104` et `serveur/server.properties:16` | Les portées ×0,8 du propriétaire sont déjà dans `spigot.yml` (48, 51, 13…), puis `entity-broadcast-range-percentage=80` les réduit encore : zombies vus à **38 blocs** au lieu de 48, véhicules vides, corps et balles à **41** au lieu de 51, objets au sol à 10 au lieu de 13 | Non corrigé : question 1 |
| 4 | PETIT | `DecorBlockEntity.java:136` (avant correction) | Entrer dans une maison : les lampes des pièces voisines et de l'étage du dessous étaient dessinées pour rien | **Corrigé** |
| 5 | PETIT | `modules/bunker/.../KeycardSwipes.java:116-148` (avant correction) | Un joueur s'éloigne ou se déconnecte pendant qu'il passe sa carte : il n'était plus jamais retiré de la liste, la boucle tournait à chaque image jusqu'à la fin de la partie | **Corrigé** |

Aucun défaut BLOQUANT.

## 5. Pas logique ou à améliorer

- **Conteneurs vus de loin (n° 5)**, comment faire : `ModeleConteneur.getModelData` choisit « près » ou « loin » selon la distance entre la
  section et la caméra ; `getQuads` rend la liste légère, tirée de `Allegement.simplifier` avec une maille de 1,5 px ; un tick client
  demande la reconstruction de quelques sections par tick quand on passe 40 ou 48 blocs (écart entre les deux pour ne pas clignoter).
  Environ 40 reconstructions par seconde en marchant, faites par les fils d'arrière-plan. De près, rien ne change (choix « C » gardé).
- **Portables à deux cartes graphiques** : Minecraft Java part souvent sur la carte intégrée
  ([aide d'OBS](https://obsproject.com/kb/minecraft-java-edition-troubleshooting)). Le jeu peut alors tourner plusieurs fois moins vite. À
  dire dans l'annonce d'ouverture (Windows : Paramètres, Affichage, Graphiques, « Hautes performances » pour le `javaw` du launcher). Plus
  tard : le nom de la carte utilisée dans l'écran Graphismes, et le launcher qui fait ce réglage tout seul (à essayer sur un vrai portable).
- **Jeu en arrière-plan** : il continue à 144 images par seconde. 30 suffiraient quand la fenêtre n'est pas active
  (`InterfaceClient.reglagesSurveilles`, avec `mc.isWindowActive()` et `Window.setFramerateLimit`). Après l'ouverture.
- **Équité** : en Performance (vue 6), un joueur ne voit pas quelqu'un entre 96 et 128 blocs, alors qu'en Équilibré il le voit.

**Premier lancement d'un joueur neuf** (lu dans `ReglagesDefaut.java`, `Qualite.java:34` et `configmanager.js:59-66, 538-552`) :

| Réglage | Valeur | Avis |
|---|---|---|
| Profil | Performance : graphismes rapides, vue 6, particules minimales, pas de nuages, pas d'ombres, pas de lumière douce, entités à 75 % | bon pour un petit PC |
| Images par seconde | plafond 144, synchronisation verticale coupée | bon |
| Fenêtre | 1280 × 720, pas en plein écran | bon |
| Mémoire | 4 Go (PC vendu « 8 Go »), 5 Go (8 à 12 Go), 6 Go au-delà ; réservée dès le départ | garder ; ne rien changer la veille |
| Java | Java 17, ramasse-miettes G1, pauses visées 50 ms, blocs de 32 Mo | bon, garder |

Meilleur compromis : Performance partout, et **Équilibré choisi tout seul pour un joueur neuf sur un PC solide** (RTX, GTX 1060 et plus,
Radeon RX 5000 et plus, 8 fils de processeur, 12 Go). Équilibré envoie 57 % de décor en plus en grande ville. **Pas appliqué** : seulement si le
propriétaire dit oui (question 2). Compilé sans erreur, à mettre dans `ReglagesDefaut.java` :
```java
// ligne 79, à la place de Qualite.parDefaut(Qualite.Profil.PERFORMANCE);
Qualite.parDefaut(avant == 0 && pcSolide() ? Qualite.Profil.EQUILIBRE : Qualite.Profil.PERFORMANCE);
// à ajouter dans la classe ; au moindre doute : faux, donc Performance
private static boolean pcSolide() {
    try {
        String carte = com.mojang.blaze3d.platform.GlUtil.getRenderer().toLowerCase(java.util.Locale.ROOT);
        boolean jeu = carte.matches(".*(rtx \\d{4}|gtx 1(0[678]|6[56])0|radeon rx [5-9]\\d{3}).*");
        long memoire = ((com.sun.management.OperatingSystemMXBean)
                java.lang.management.ManagementFactory.getOperatingSystemMXBean()).getTotalMemorySize();
        return jeu && Runtime.getRuntime().availableProcessors() >= 8 && memoire >= 12L << 30;
    } catch (Throwable e) {
        return false;
    }
}
```

## 6. À nettoyer

- `CrateRenderer.java:231-364` et `DrawList.item` (caisses) : affichage de vraies armes dans les caisses. Preuve : aucun modèle de caisse
  n'appelle plus `item(...)`.
- `ClientEventsHandler.java:194` `renderAttackHitBox` : abonné vide, appelé une dizaine de fois par image.
- `PolicesDensite` et `TexteDensiteMixin` (« lettres nettes » abandonnées) : jamais chargés chez les joueurs, leur fichier de mixins
  manque dans le manifeste (`modules/interface/build.gradle:56`), et le propriétaire n'en veut pas.

## 7. À décider par le propriétaire

1. **Portées réduites deux fois** (défaut 3) : on garde ou on revient à ton choix ? Conseil : **garder pour l'ouverture** (plus léger pour le
   serveur et les joueurs), puis remettre 50, 60, 16, 60 et 64 dans `spigot.yml` si les zombies semblent apparaître trop près. Risque du
   retour : environ moitié plus de zombies et d'objets suivis.
2. **Profil Équilibré automatique sur les bons PC neufs ?** Conseil : oui, mais après l'ouverture. Risque : un PC mal jugé, que le joueur
   corrige en un clic.
3. **ImmediatelyFast** : essai avec 3 ou 4 testeurs la semaine après l'ouverture ? Conseil : oui. Risque : icônes ou barre d'objets abîmées.
4. **Conteneurs allégés de loin** : premier chantier après l'ouverture ? Conseil : oui, c'est le plus gros gain pour les petits PC.

## 8. À tester en jeu

1. Icône « allongé » en bas à gauche : même dessin qu'avant, debout, allongé et en recharge (correctif 1).
2. Anneaux des effets et barre « à terre » : toujours ronds et lisses.
3. Maison avec ampoules, lustre et néon : la lumière ne disparaît pas sur les bords de l'écran ni en passant une porte (correctif 2).
4. Caisse de ravitaillement : la cacher derrière une colline à 60 blocs, reculer à 80 en la gardant en vue : elle s'affiche (défaut 2).
5. Couteau en main puis arme, debout, en marchant, accroupi : la pose suit comme avant (correctif 4).
6. `/diagclient 30` avant et après, au même endroit : grande ville, spawn, bunker. Envoyer les rapports du dossier `diag/`.
7. Un PC à carte intégrée, 8 Go, 30 minutes en grande ville : images par seconde et à-coups.
