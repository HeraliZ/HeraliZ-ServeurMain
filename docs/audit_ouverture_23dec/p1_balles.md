# Les balles touchent-elles bien ? (2e passage, 23/12)

**Rien n'a été testé en jeu par moi.** Tout vient du vrai code (TaCZ 1.1.8 décompilé, nos mixins, Mohist), de mesures faites avec les vraies
classes et les vraies animations, d'une simulation du tir complet (jeu de la cible, serveur, réseau, jeu du tireur, balle) et des journaux du
vrai jeu automatique de GitHub (23/12, version 614ec754).

**En une phrase : non, pas assez. Contre un joueur qui bouge, 63 balles bien visées sur 100 comptaient ; avec les correctifs, 90 à 91 (calcul).**
Deux causes : le serveur juge le corps 1,5 à 2 ticks DEVANT l'image du tireur, et ce corps n'a pas la forme du joueur armé affiché.
En plus, le grillage militaire de la carte arrête toutes les balles alors qu'on voit à travers (défaut 12).
Enfin, le premier tir après chaque connexion est perdu (défaut 13, vu dans le vrai jeu).
Les correctifs 1 à 8 sont enregistrés (version bbd6051b) ; 9 à 12 attendent dans le dossier temporaire `scratchpad/p1_balles/` (point 4).

## 1. Comment ça marche
1. Clic : TaCZ regarde la touche une fois par tick du jeu (50 ms), joue le tir tout de suite chez le joueur, puis envoie l'heure du tir.
2. Le serveur vérifie la cadence, l'horloge (300 ms), l'arme, puis crée la balle avec le dernier regard reçu. Premier déplacement au tick suivant.
3. La balle avance d'un trait par tick (24 blocs pour l'AK-47). Chaque trait est comparé aux joueurs proches.
4. Comme le tireur voit les autres en retard (son ping, l'envoi des positions un tick sur deux, 3 ticks pour les rejoindre à l'écran), le serveur
   recule la cible dans le temps. TaCZ garde une place par tick, puis la décale d'un nombre fixe de ticks (`ServerHitboxOffset`).
5. Notre `HitboxCorps` pose six morceaux (tête, torse, bras, jambes) à cette place ; la tête compte « tête ».
6. Dégâts en deux parts (normale, perce-armure), puis le serveur envoie la croix et le son au tireur.

## 2. Liens avec les autres mods
- **Spartan** : borne le ping utilisé (faux lag), compte et étale les tirs trop rapides. **Noyau** : à terre, combat. **Bases** : pas de tir sur une échelle.
- **Monde** : passagers du train (calcul à part, inchangé), usure. **Équipement** : armures. **Emotes** : pas de tir pendant un geste.
- **Bases, décors** : une balle s'arrête sur la forme solide du bloc, la même que celle qui arrête le joueur.

## 3. Ce que ça coûte
- Correctif 5 : la place de chaque joueur est notée à chaque tick (tableaux déjà créés, aucun objet) : 5 à 10 µs par tick à 150 joueurs (estimation).
  C'est la seule boucle ajoutée sur tous les joueurs ; elle est nécessaire (c'est la donnée jugée). Par balle, le corps est posé une fois au lieu de trois.
- Zone de recherche autour d'une balle : 4 → 6 blocs à 80 ms de ping. Images par seconde : aucun effet.

## 4. Défauts trouvés
### Tableau « situation → balles qui touchent » (sur 100 balles tirées sur le corps AFFICHÉ, n'importe où)
« Avant » : sans les correctifs. 20 ticks par seconde, ping du tireur 20 à 200 ms, 5 à 100 blocs. « Réglage seul » : `ServerHitboxOffset` 3,0 → 2,0.

| Cible | Avant | Réglage seul | Avec les correctifs |
|---|---|---|---|
| Immobile | 87 | 87 | **94** |
| Marche vers le tireur | 70 | 87 | **93** |
| Course de profil | 49 | 68 | **92** |
| Course en biais | 65 | 79 | **94** |
| Zigzag en marchant (demi-tour toutes les 0,3 à 0,8 s) | 68 | 77 | **88** |
| Zigzag en courant | 60 | 70 | **86** |
| Course en sautant | **25** | 40 | **82** |
| Saut sur place | 68 | 65 | **91** |
| Accroupi qui avance | 82 | 85 | **96** |
| S'accroupit et se relève sans arrêt | 80 | 80 | **94** |
| Allongé | 77 | 78 | **93** |
| Passager, véhicule à 29 km/h | 56 | 71 | **92** |
| Passager, véhicule à 58 km/h | 41 | 62 | **87** |

| Moyenne des cibles à pied qui bougent | Avant | Réglage seul | Avec les correctifs |
|---|---|---|---|
| à 5 / 20 / 50 / 100 blocs | 60 / 65 / 67 / 56 | 73 / 74 / 74 / 62 | **94 / 93 / 89 / 74** |
| ping du tireur 20 / 60 / 120 / 200 ms | 70 / 55 / 69 / 59 | 75 / 68 / 75 / 72 | **90 / 90 / 90 / 91** |
| ping de la cible 20 / 200 ms | 63 / 63 | 72 / 72 | 91 / 91 |
| serveur à 20 / 15 / 10 ticks par seconde | 63 / 71 / 33 | 72 / **52** / **22** | **91 / 84 / 80** |
| pistolet / arme de précision | 56 / 60 | 69 / 72 | **92 / 92** |

À 200 blocs, un joueur n'est pas affiché (distance de vue 8 = 128 blocs) : aucun tir honnête possible.

| Visée à la tête : touches (dont comptées « tête ») | Avant | Avec les correctifs |
|---|---|---|
| Marche / course de profil | 76 (76) / 75 (75) | 100 (99) / 98 (98) |
| Zigzag en courant / course en sautant | 60 (60) / 20 (10) | 92 (92) / 87 (74) |
| Saut sur place / s'accroupit sans arrêt | 76 (19) / 79 (63) | 95 (63) / 99 (97) |
| Allongé | 81 (78) | 100 (99) |

### Liste des défauts
| n° | Gravité | Où | Ce qui se passe (preuve) | Correctif |
|---|---|---|---|---|
| 1 | **IMPORTANT** | `serveur/config/tacz-common.toml:49`, TaCZ `HitboxHelper.getFixedBoundingBox` | Corps jugé devant l'image : +0,3 à +0,7 bloc en course, +0,5 à +1 en course sautée, +0,5 à +1,1 en véhicule. Il manque 1,5 à 2 ticks de recul. Notre mêlée, elle, recule de ping + 4 ticks, les balles de ping + 2 : les deux ne pouvaient pas être justes. | `5_places_vues` (et `2_reglage_tacz` en secours) |
| 2 | **IMPORTANT** | TaCZ `HitboxHelper.onPlayerTick` | **Joueur qui saute** : TaCZ garde la place APRÈS le mouvement que le serveur invente, puis la prolonge avec la vitesse d'UN tick. Au départ du saut, au sommet et à la retombée, la boîte est au-dessus ou au-dessous. Pareil à chaque demi-tour. | `5_places_vues` |
| 3 | **IMPORTANT** | Minecraft, calcul du ping | Ping remis à 0 à chaque connexion ET **à chaque mort**, puis un quart de chaque mesure, une toutes les 25 s : 25 s = 25 % du vrai ping, 50 s = 44 %, 100 s = 68 %, 150 s = 82 %. À 120 ms : 30 touches sur 100 juste après la mort, 37 après 30 s, 51 après 1 min 45 (69 normalement). | `1_ping_garde` |
| 4 | **IMPORTANT** | `HitboxCorps.java` | Le corps jugé a la pose « arc » de Minecraft ; le joueur armé affiché a celle de TaCZ (torse de trois quarts, jambes écartées, accroupi plus haut). Part du corps affiché qui compte : debout 80 à 84 %, **accroupi 70 %**, tête accroupie 66 à 75 %. Après : 93 à 98 %, tête 94 à 97 %. | `3_corps_arme` |
| 5 | **IMPORTANT** | `HitboxCorps.java` (allongé) | Allongé arme en main, le corps affiché tourne avec le regard, pas celui du serveur : 82 % quand il regarde devant, 67 % à 25°, **51 %** à 45°. Après 3 et 4 : 91 à 98 % (85 % en rampant). | `3_corps_arme` + `4_corps_allonge_couche` |
| 6 | PETIT | `RamperSansArme.java:57` | La couche « corps droit » (corps démembré, 24/10) a la priorité 50, TaCZ 93 à 96 : arme en main elle ne sert à rien, le torse tordu et la jambe pliée restent affichés. | `4_corps_allonge_couche` |
| 7 | **IMPORTANT** (pompes automatiques) | `DegatsArmes.java` (`fenetre`) | Deux tirs partis à 1 tick d'écart partagent un seul plafond : le second ne fait **rien, même pas de croix**. Saiga 12 cliquée à fond : 0 % avec 5 ms d'écarts du réseau, 22 % avec 10 à 20 ms, 50 % à 15 ticks par seconde. AA-12 : 0 % à 20 ticks, 2 à 24 % à 15. Après : 0 %. | `6_deux_tirs_de_pompe` |
| 8 | PETIT | TaCZ `ShootKey:50` | Clic enfoncé et relâché entre deux regards du jeu : aucun tir. Clic de 40 ms : 1 sur 5 perdu ; 30 ms : 2 sur 5 ; plus de 50 ms : jamais. | `7_clic_bref` |
| 9 | PETIT | TaCZ `EntityKineticBullet:372` | Tireur en l'air : sa montée ou sa chute s'ajoute à la balle : 0,2 bloc à côté du viseur en moyenne à 20 blocs, 0,37 au plus (0,57 au pistolet). | `9_tir_en_sautant_AU_CHOIX` |
| 10 | PETIT | TaCZ `EntityKineticBullet:431-459` | Croix et son de touche envoyés même si les dégâts sont refusés (zone sans PvP, coéquipier en match). Jamais de croix sur une balle qui n'a pas touché. | laissé |
| 12 | **IMPORTANT** | `Grillage.java` (décors), étiquette `tacz:bullet_ignore` | Le **grillage militaire** est une plaque pleine pour les balles : un ennemi visible derrière est intouchable (0 %). Maille vide à 78 % ; 30 098 blocs posés sur la carte. Les barreaux de fer, clôtures en bois, portails et feuilles, eux, laissent déjà passer les balles. | `10_grillage_traverse` |
| 13 | **IMPORTANT** | Spartan `PorteJoueurs.java:172-210`, TaCZ `ClientMessageSyncBaseTimestamp` | **Le premier tir après chaque connexion ne part pas** (son et animation, aucune balle). L'anticheat retient la mise à l'heure des tirs jusqu'au /login : l'horloge du serveur est fausse de tout ce temps. Vu dans le vrai jeu : `NETWORK_FAIL=1` au premier tir, puis tout va bien. En automatique, 1 à 2 balles. Rien si le joueur a changé de monde ou est mort entre-temps. | `11_premier_tir_apres_connexion` |
| 11 | IMPORTANT (essai) | `TirCible.java` | L'essai automatique vise avec l'image SUIVANTE : jusqu'à 1 tick en retard, soit +0,17 à +0,25 bloc sur un coureur même si le serveur est parfait. | `8_essai_visee` |
| 14 | IMPORTANT (essai) | `outils/jeu_essai.py` | Un zombie met le faux tireur à terre pendant son inscription : 3 mesures sur 9 de « tir en courant » faites couché (0 balle). `ci_tirs` ne le replace qu'une fois : s'il meurt, toute la suite est fausse. | `12_essai_sans_zombies` |

### Réponses aux quatre questions sur la compensation du ping
- **a) Ping lent à s'établir : vrai** (défaut 3), et surtout après chaque mort. Le correctif 5 en dépend : sans le 1, il descend à 49 touches sur 100 à 120 ms juste après une mort.
- **b) Boîte d'un joueur qui saute : vrai** (défaut 2). C'est le pire cas : 25 → 82.
- **c) Envoi des positions (un tick sur deux) : pas un défaut.** L'envoyer à chaque tick ne change rien (90,3 au lieu de 90,5) et doublerait les paquets. Nos allégements du suivi ne changent pas ce rythme. À laisser.
- **d) Balle par ticks entiers et torse de profil : vrai, petit puis grand.** Le trait d'un tick était jugé sur une seule place (±0,14 bloc en course) : le correctif 5 suit la balle dans le tick (+1 à +3 points à 50 blocs). Le torse de profil manquait parce que l'image tient le torse de trois quarts (défaut 4) : course de profil 77 → 92 avec le bon corps.

### Tirs honnêtes qui peuvent encore être perdus
| Cause | Fréquence | État |
|---|---|---|
| Corps devant l'image / mauvaise forme | 37 sur 100 contre une cible qui bouge | 9 à 10 après correctifs |
| Premier tir après une connexion | à chaque connexion sur la carte | corrigé par le 11 |
| Ping compté à 0 après une mort ou une connexion | 25 s à 2 min après chaque mort | corrigé ; reste les 25 premières secondes d'une connexion |
| Coupure du réseau de plus de 300 ms | les tirs de la coupure | normal ; l'horloge est recalée (02/11) |
| Tir étalé par l'anticheat, suivant refusé | très rare, déjà noté le 17/11 | laissé |
| Changement accroupi/debout du tireur | 0,35 bloc de hauteur pendant 2 à 3 ticks | laissé (vient du réseau) |
| Cible en emote, tenue ou sac plus gros que le corps | le serveur ne connaît pas le geste ; tenue et sac ne comptent pas | laissé, voulu |
| Cible sans arme TaCZ qui court | 78 à 80 % du corps compte (bras et jambes balancés) | laissé |
| Carrosserie d'un véhicule lancé | pas de rattrapage du ping ; peut arrêter une balle tirée sur un passager | laissé |

### Correctifs
**Déjà enregistrés par le coordinateur** (bbd6051b, relus : identiques aux miens, plus `/recharger armes` qui relit les deux réglages) : 1 `ping_garde`,
2 `reglage_tacz` (jamais seul : pire qu'avant sous 20 ticks par seconde), 3 `corps_arme`, 4 `corps_allonge_couche`, 5 `places_vues`, 6 `deux_tirs_de_pompe`,
7 `clic_bref`, 8 `essai_visee`. Risque principal : le 5, cœur du tir ; retour en arrière sans refabriquer par `[balles] places_vues = false`.
Le 3 rend touchables les jambes en marche à trois places : 14 % du corps jugé reste à côté de l'image, comme avant.

**À appliquer** (`git apply --check` bon sur bbd6051b ; `armes` compile avec 9 et 11, aucune erreur nouvelle) :

| Fichier | Conseil | Risque |
|---|---|---|
| `11_premier_tir_apres_connexion.patch` (armes, serveur) | **oui** | très faible : deux petits messages par connexion |
| `10_grillage_traverse.patch` (monde, un fichier de données) | **oui**, à dire au propriétaire | faible : plus à l'abri derrière un grillage, comme derrière une clôture |
| `12_essai_sans_zombies.patch` (essai seulement) | oui | nul |
| `9_tir_en_sautant_AU_CHOIX.patch` (armes) | question 2 | on sautera davantage en combat |

Le 5 lit `LatenceCheck.pourRecul` de Spartan par réflexion : **ne plus renommer** cette méthode. Aucun paquet, identifiant ou format de sauvegarde ne change.

### Prouvé bon
- La première balle d'un tir part tout de suite (sauf défaut 13) ; Spartan ne refuse aucun tir honnête (alertes et étalement seulement).
- Vrai jeu automatique (Glock 17, 10 clics) : 10 balles sur 10 parties en marchant à 60 et 120 ms, et touche de course tenue à 60 ms.
- Deux tireurs dans le même tick, plombs, deux parts de dégâts : tout compte (l'invulnérabilité de Minecraft est remise à zéro avant chaque part).
- Croix et son viennent du serveur, juste après les dégâts, et seulement pour le tireur.
- Balles jamais figées en vol (`BallesEnVol`) ; bruit lointain et tir automatique des armes de serveur : sans effet sur les touches.
- Ping de la cible sans effet ; rythme des positions intact ; tir à la tête compté sur la vraie tête, casque compris.
- Feuilles, clôtures, portails et barreaux de fer de Minecraft traversés. **Aucune barrière invisible sur la carte** : 79 524 tronçons lus, aucun illisible,
  0 `barrier`, 0 `structure_void` ; décors techniques invisibles (effets, ambiance) sans forme solide.
- Garde-corps : seuls les montants et les lisses arrêtent une balle. Vitre : la première balle la casse et s'y arrête (décidé), la suivante passe.
- Pièces des bases : la balle suit la vraie découpe (ouverture de fenêtre, demi-mur, porte ouverte), arrondie au 1/16 de bloc : au plus 0,06 bloc
  invisible sur un mur droit, 0,09 sur un mur de biais, 0,4 au ras d'un toit. Jamais de balle au travers d'un mur.
- Corps morts, joueurs en spectateur : jamais touchés. Clan allié : les balles comptent (tous les endroits qui annulent des dégâts ont été relus :
  protégé du tutoriel, casino, match, à terre ; aucun ne regarde le clan).

## 5. Pas logique ou à améliorer
- Accroupi, la caméra est à 1,1 bloc mais l'ennemi voit la tête jusqu'à 1,64 : on se croit caché et on dépasse d'environ 0,3 bloc (question 3).
- Emotes, tenues et sacs : l'image dépasse le corps touchable. Normal dans un jeu de tir, à savoir.

## 6. À nettoyer
- Rien d'inutile à retirer. Le calcul de TaCZ reste en secours (train, explosions, réglage coupé).

## 7. À décider par le propriétaire
1. **Une balle bien visée touche une cible qui vient de se mettre à couvert ?** Avec le 5, jusqu'à son ping + 0,2 s après (0,3 s à 100 ms ; plafond de 350 ms gardé).
   Conseil : oui, c'est la règle des grands jeux de tir. Risque : « je suis mort derrière le mur », un peu plus souvent qu'aujourd'hui (0,1 s de plus).
2. **Tirer en sautant : aussi précis qu'au sol ?** Conseil : oui (la balle va où on vise). Risque : on sautera davantage en combat.
3. **Accroupi : monter la caméra ou baisser le corps affiché ?** Conseil : après l'ouverture, rendu à valider.
4. **Grillage : les balles passent au travers ?** Conseil : oui (correctif 10). Risque : moins d'abris dans les bases militaires.
5. **Barreaux posés dans une fenêtre de base : les balles passent, comme dans Rust ?** Aujourd'hui une plaque pleine arrête tout (noté le 28/10) alors qu'on voit
   par 57 % de l'ouverture. Conseil : oui pour les barreaux, non pour la vitre. Risque : tirer depuis sa base devient possible, y être touché aussi. Pas de correctif fait.

## 8. À tester en jeu (compte NON op, en survie, zone PvP)
1. Cible qui court de côté à 20 blocs, puis qui court en sautant : viser le corps, avec l'avance de la balle. Compter 30 tirs.
2. Cible accroupie armée à 20 blocs : viser le haut de la tête. Puis allongée, vue de côté, après avoir tourné la tête.
3. Passager d'une voiture qui passe à 20 blocs.
4. Mourir, revenir, tirer tout de suite sur un coureur avec 80 ms de ping ou plus.
5. Saiga 12 cliquée le plus vite possible sur un joueur en armure : chaque tir qui touche fait des dégâts.
6. En créatif, F3+B : le corps dessiné colle au joueur armé debout, accroupi, allongé.
7. Tirer sur un joueur derrière le grillage d'une base militaire.
8. Se reconnecter sur la carte, tirer UNE balle : le chargeur doit baisser de 1 et la balle toucher.

### Lire l'essai automatique `ci_tirs.json`
Le premier passage (0 touche, même immobile) ne mesurait rien : le faux joueur n'était pas connecté à AuthMe. Pour le suivant, regarder d'abord que le tireur
est debout et près de la cible (défaut 14) : des 0 partout ou « jamais vue » voudraient dire qu'il était à terre ou mort, pas que les balles ratent.
Milieu des décalages qui touchent, prévu AVANT la mesure (blocs, + = il faut viser devant) :

| | Sans `8_essai_visee` (614ec754) | Avec (bbd6051b) |
|---|---|---|
| Avant (3,0) | +0,52 à +0,66 ; saut +0,68 à +0,71 | +0,40 à +0,50 |
| `places_vues = false`, réglage 2,0 | +0,31 à +0,51 ; saut +0,50 à +0,58 | +0,11 à +0,22 |
| `places_vues = true` | +0,17 à +0,31 ; saut +0,25 | 0 à 0,05 près |

Si, avec le correctif 8, le milieu n'est pas à 0 : ajouter **18 ms** à `retard_image_ms` par 0,1 bloc positif (en retirer si négatif), puis `/recharger armes`.
