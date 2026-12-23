# Audit d'avant ouverture (23/12) · b8 : loot et bunkers

Relu : `modules/loot`, `modules/bunker`, `serveur/config/heraliz_loot/`, `heralisz_bunker-common.toml`,
`serveur/defaultconfigs/heraliz_loot-server.toml`, et la copie publique de la carte de l'île (17/11).

**Rien n'a été testé en jeu et la vraie fabrication (GitHub) reste à faire.** Vérifié ici : relecture du code, compilation d'essai de
noyau + loot + bunker (côté serveur 255 fichiers, côté joueur 327 : 0 erreur), carte lue bloc par bloc, 20 000 tirages par niveau de
conteneur, relevés du serveur en ligne du 23/12.

**En bref**
- **Un défaut bloquant, corrigé** : aucun joueur non op ne pouvait passer une carte d'accès. Les salles à carte (12 prévues) et les 2
  bunkers étaient fermés à tout le monde, sauf au staff. Prouvé en lisant WorldGuard et Mohist à la version du serveur, pas en jeu.
- **Deux défauts importants, corrigés** : un lecteur de carte resté bloqué pour toujours (plateforme pétrolière), et les barricades
  posées sans limite au spawn.
- **Le loot est sain** (copie du 17/11) : 55 275 conteneurs déclarés, tous à leur place, aucun enterré, aucun hors d'atteinte, aucune table vide, tous les
  objets de quête trouvables, aucune boucle pour faire réapparaître du loot.
- **Côté serveur, il ne coûte presque rien** (0,02 ms par tick). **Côté joueur, les conteneurs font 71 % du décor à dessiner en grande
  ville** : c'est le premier gain possible pour les petits PC, après l'ouverture.
- **À vérifier ce soir** : `/salle liste`, et `/salle bunker` devant chaque porte de bunker (je ne les vois pas d'ici).

## 1. Comment ça marche

### Loot (`heraliz_loot`)

- **À quoi ça sert** : remplir les 55 275 conteneurs de la carte (armoires, caisses, frigos, distributeurs...), les coffres T7 des
  événements et les poches des zombies.
- **Ce que vit le joueur** : des étoiles montrent, à moins de 24 blocs, les conteneurs qui ont quelque chose. Clic droit : écran de
  fouille de 3 rangées, on prend, on ne dépose pas. Sans étoiles, il lit « Vide. ».
- **La rotation** : la carte est découpée en 145 zones, une par lieu et par niveau. Une part seulement des conteneurs est pleine à la fois
  (T1 42 %, T2 à T5 environ 25 %, T6 16 %, bêta comprise). Un conteneur vidé ne se remplit pas lui-même : **un autre** de la zone, au
  hasard, se remplit 4 à 6 minutes plus tard. Des restes laissés dedans disparaissent au bout de 5 minutes.
- **Les niveaux** : T1 (maisons) à T6 (militaire rare), plus nourriture, soins et munitions. Le contenu est tiré à l'ouverture, dans
  `serveur/config/heraliz_loot/coffres/`.
- **Les T7** (largage, épave d'hélicoptère, coffre-fort, mallette...) : 27 cases, animation d'ouverture, objets cachés puis identifiés un par
  un. Le coffre disparaît 30 s après avoir été vidé. L'épave refuse de s'ouvrir tant qu'elle brûle. Ses points de saison ne se
  gagnent qu'une fois.
- **Les zombies** : un tirage par zombie tué (85 % donnent quelque chose). Le butin baisse après 100 zombies par heure, ou 25 au même
  endroit en 20 minutes : rester planté devant un point d'apparition ne paie pas.
- **Réglages qui comptent** (`heraliz_loot-server.toml`) : `[rotation]` (part de conteneurs pleins, délai de retour) et `[beta]`
  (quantité, raretés hautes et conteneurs pleins × 1,5 ; 20 objets au plus par conteneur).
- **Commandes du staff** : `/heralizloot zones`, `zone <nom> info`, `zone <nom> part <pourcent>`, `proche` (le conteneur visé : sa zone, son
  état), `beta`, `point liste` (coffres T7).
- **Où c'est enregistré** : dans le monde, `data/heraliz_loot_rotation.dat` (conteneurs pleins, délais) et `heraliz_loot/zombies_etat.json`.
  Écrit en arrière-plan. Un redémarrage garde tout.

### Bunkers et salles à carte (`heralisz_bunker`, avec les portes de HBM)

- **La carte d'accès** : verte (4 passages), bleue (3), rouge (2), bunker (2). On la passe dans un lecteur ; à son dernier passage elle
  se casse. Il faut 4 fragments différents pour en faire une : verts dès les T2, bleus dès les T4, rouges dès les T5, bunker dans les T7
  seulement (un pour 53 coffres). Les zombies donnent aussi des fragments verts, bleus et rouges, 6 par jour au plus.
- **La salle à carte** : la porte s'ouvre, on a 20 s pour entrer. Elle reste ouverte tant que quelqu'un de vivant est dedans ou sur le
  seuil, et se ferme 4 s après le dernier. Le loot revient quand la salle est **vide** depuis 30 min (verte), 2 h (bleue) ou 4 h (rouge),
  tout d'un coup : camper dedans l'empêche de revenir.
- **Le bunker** : sa porte ronde s'ouvre avec la carte bunker et reste ouverte 20 minutes pour tout le monde (annonce dans le chat 5 minutes
  avant la fin). Celui qui est encore dedans sans carte à la fermeture n'a plus de sortie (votre choix, dit dans l'annonce).
- **Un joueur peut-il rester coincé dans une salle ?** Non, aucun chemin trouvé. Déconnecté dedans, il est remis dehors à son retour,
  même après un redémarrage ; la porte qui se ferme pousse dehors ceux qui sont sur le seuil.
- **La barricade** : mur de rondins de 150 points de vie, cassé en une dizaine de coups. Interdite au spawn depuis aujourd'hui.
- **Réglages** : `serveur/config/heralisz_bunker-common.toml`. **Enregistré** : `data/heralisz_bunker_salles.dat` dans le monde.
- **Commandes** : `/salle liste`, `/salle voir <nom>`, `/salle creer <nom>`, `/salle bunker` (en visant une porte : est-ce un bunker ?).

### Les trois lecteurs déjà posés sur la copie de la carte

| Lecteur | État dans la copie | Ce que voit un joueur maintenant | Utile ? |
|---|---|---|---|
| Silo bas, **bleu**, -1600 104 -784 | en attente | carte bleue : lecture, lumière verte, la porte d'à côté s'ouvre 10 s | **non** : porte ordinaire, elle s'ouvre déjà à la main ; un passage perdu |
| Silo haut, **bleu**, -1595 106 -740 | en attente | la même chose | **non**, même raison |
| Plateforme pétrolière, **rouge**, -2146 85 259 | **bloqué sur « refusé »** | avant : toutes les cartes refusées, pour toujours. Maintenant : une carte rouge ouvre la porte en métal 10 s | **non** : elle s'ouvre aussi à la main ; derrière, une salle de 11 conteneurs T6 en libre accès |

Aucune vraie porte à carte n'existe dans cette copie : elles devaient être posées en ligne après le 17/11. Le silo bas et la plateforme font
partie des 12 salles prévues, pas le silo haut. **Si la porte de la plateforme est encore ordinaire en ligne, sa salle T6 est gratuite** :
essai 1.

## 2. Liens avec les autres mods

| Lien | À quoi il sert | Si l'autre manque ou plante |
|---|---|---|
| Bunker → Loot | recharger les conteneurs d'une salle | la salle s'ouvre, mais rien ne s'y recharge |
| Bunker → Grades | savoir si le joueur a fait `/login` | les cartes sont de nouveau refusées aux non op, une ligne au journal |
| Loot → Clans (saison) | points pour les salles et les T7 | pas de points, le jeu continue |
| Loot → Monde, Événements | largage, épave, coffres T7 | l'événement ne pose pas de coffre |
| Quêtes → Loot et Bunker | conteneurs ouverts, raretés, couleur de la salle où l'on est | ces étapes n'avancent plus |
| Économie → Loot | prix, recyclage et quêtes réglés par `[beta]` | prix normaux |
| Noyau, barre DayZ → Loot | couleur du nom des objets | nom blanc |
| Loot → **Noyau** | style de l'écran de fouille | **obligatoire** : sans lui, Loot ne démarre pas |

**Pour un joueur non op** (région de la carte qui refuse de construire) :
- Conteneur, coffre T7, distributeur **à main vide**, porte de bunker : il faut le drapeau `interact` sur `allow` (question 1 du rapport b12).
- Les mêmes conteneurs et la caisse de largage **avec un objet en main** : passent toujours, Loot envoie sa propre demande.
- Carte d'accès sur un lecteur : passe depuis aujourd'hui, quel que soit le réglage de la région.

## 3. Ce que ça coûte

**Serveur**
- Mesuré en ligne le 23/12 (presque personne) : loot 0,02 ms par tick, bunker 0,02 ms, sur 50 ms disponibles. Banc de 100 bots : loot
  0,02 ms aussi, mais sur un monde **sans conteneurs** : il ne dit rien de la fouille à 150.
- Étoiles : un seul paquet groupé par joueur et par seconde. Rotation : un vingtième des conteneurs regardés à chaque tick. Aucun
  morceau de carte chargé exprès. Sauvegarde écrite en arrière-plan.
- Démarrage : le premier tick dure 0,2 à 0,5 s, dont 11 à 46 % pour le loot (55 000 conteneurs à relire). Sans joueur, sans effet.
- Sur 138 blocages relevés avec des joueurs, 3 citent le loot, tous pendant un `//cut` de WorldEdit du staff. **Éviter WorldEdit sur les
  zones de loot quand le serveur est ouvert.**

**Joueur (images par seconde)**

| Lieu (x, z) | Part des conteneurs dans le décor à dessiner |
|---|---|
| Grande ville (-264, 1656) | **71 %** (b14 trouve 72 %) |
| (-1560, 920) | 47 % |
| (1700, -300) | 31 % |

- En grande ville, avec la distance de vue du serveur (6) : 1,75 million de faces de conteneurs chargées, 134 Mo de carte graphique.
- Ils sont cuits dans le décor : rien n'est recalculé à chaque image, c'est leur **nombre de faces** qui pèse.
- Les plus lourds : armoire T2 (1 025 posées × 1 675 faces), étagère de conserves (735 × 2 056), extincteurs T3 (945 × 1 031), trousse de
  secours (1 383 × 501), caisse de bouteilles (291 × 2 186), vaisselier (232 × 2 580).
- **À gagner après l'ouverture** : une version allégée au-delà de 48 blocs, environ moitié moins de décor en grande ville (calcul et
  mode d'emploi : b14, section 5). Portes HBM et coffres T7 : négligeables.

## 4. Défauts trouvés

| Gravité | Fichier:ligne | Scénario | État |
|---|---|---|---|
| **BLOQUANT** | `bunker/.../keycard/KeycardItem.java:39` (`useOn`) | Joueur non op, carte en main, clic sur un lecteur : WorldGuard ne connaît pas l'objet, le juge « construire » et refuse. Même permis, le lecteur qui change d'état comptait comme un bloc posé, refusé aussi. Toutes les salles et les bunkers fermés aux joueurs ; un op ne voyait rien | **corrigé** |
| **IMPORTANT** | `bunker/.../keycard/CardReaderBlock.java:158` | Lecteur enregistré pendant un passage, puis carte refaite par un outil ou collée par WorldEdit : sa minuterie disparaît, il refuse toutes les cartes à vie. Trouvé tel quel sur la copie de la carte (plateforme) | **corrigé** : la carte suivante le débloque |
| **IMPORTANT** | `bunker/.../barricade/BarricadePlacement.java:33` | Au spawn (aucune région), un joueur murait un marchand ou une porte avec autant de barricades qu'il voulait, jamais retirées | **corrigé** : aperçu rouge et message existant, sauf en créatif |
| **IMPORTANT** | `bunker/.../barricade/BarricadeRegistry.java:33` | Barricade fabricable (18 planches, 18 clous, 3 cordes) mais refusée partout à un non op | **réglé par un autre relecteur** (b12, choix a) : permise sur la carte, retirée seule après 24 h. Relu, compile |
| PETIT | `loot/.../rendu/coffres/Designs.java:30` | Le premier coffre T7 vu de la partie figeait l'image 5 à 87 ms, souvent en plein largage | **corrigé** : préparés pendant le chargement |
| PETIT | carte, étage bas du labo sous-marin (y 15, x 1898 à 2062, z 1956 à 2084) | 260 conteneurs (63 T3, 105 T4, 92 T5) ne sont dans aucune zone de loot : chacun n'entre dans la rotation qu'une fois ouvert par un joueur, donc presque toujours « Vide. » la première fois. Étage presque vide à l'ouverture | **reste à faire** (question 2) |
| PETIT | `loot/.../ConfigLoot.java`, `loot/.../ButinZombies.java` (vers 320) | commentaires placés au-dessus de la mauvaise fonction | laissé, sans effet |

### Fichiers modifiés ou créés (7 avec ce rapport)

| Fichier | Ce qu'il répare |
|---|---|
| `modules/bunker/src/serveur/java/fr/heralisz/bunker/serveur/LecteursServeur.java` (**créé**) | la carte passe avant que WorldGuard ne juge le clic ; jamais avant `/login`, jamais sur un clic déjà refusé |
| `modules/bunker/src/serveur/java/fr/heralisz/bunker/serveur/PartieServeur.java` | une ligne : branche le fichier ci-dessus |
| `modules/bunker/src/commun/java/fr/heralisz/bunker/keycard/CardReaderBlock.java` | remet en attente un lecteur bloqué sans minuterie |
| `modules/bunker/src/commun/java/fr/heralisz/bunker/keycard/KeycardItem.java` | débloque le lecteur, puis passe la carte |
| `modules/bunker/src/commun/java/fr/heralisz/bunker/barricade/BarricadePlacement.java` | jamais de barricade au spawn, sauf en créatif |
| `modules/loot/src/client/java/fr/heraliz/loot/client/PreparationConteneurs.java` | prépare aussi les 7 coffres T7 en fond |
| `docs/audit_ouverture_23dec/b8_loot_bunker.md` (**créé**) | ce rapport |

- Aucun identifiant, format de sauvegarde ni paquet changé. Numéros de version non touchés (loot 0.20.13, bunker 0.14.10 : à monter).
- Le journal du joueur dira « **253** maillages de conteneurs prêts » au lieu de 246 : c'est normal.
- **Pas de moi** dans ces dossiers : `BarricadeEntity.java`, `BarricadeRegistry.java` (barricade 24 h). `HDTexture.java` du loot : pas touché,
  le correctif de p8 peut être appliqué.

## 5. Pas logique ou à améliorer

**Le loot est-il bien dosé ?** (vraies tables, bêta × 1,5 comprise ; valeur = revente à Mila)

| | Posés | Pleins à la fois | Objets | Valeur (hérals) | Armes | Rare ou mieux |
|---|---|---|---|---|---|---|
| T1 | 17 587 | 7 376 | 2,4 | 9 | 0,10 | 0,26 |
| T2 | 16 567 | 4 077 | 3,0 | 14 | 0,16 | 0,47 |
| T3 | 11 076 | 2 667 | 3,8 | 27 | 0,23 | 0,90 |
| T4 | 7 402 | 1 854 | 5,2 | 54 | 0,42 | 1,7 |
| T5 | 2 540 | 681 | 7,6 | 113 | 0,69 | 3,2 |
| T6 | 103 | 16 | 11,4 | 232 | 1,17 | 5,6 |
| T7 | événements | — | 16,5 | 698 | 1,96 | 10,9 |

- **Un T7 vaut 77 T1.** La progression est régulière (× 1,5 à × 3 par niveau) : ni trop riche, ni trop pauvre.
- **Assez pour 150 joueurs** : environ 16 670 conteneurs pleins à la fois, soit 111 par joueur.
- À 60 conteneurs pleins par heure : environ 550 hérals en T1, 1 600 en T3, 3 200 en T4, 6 800 en T5.
- **Zones les plus riches** : grande ville (tcherno) 67 900 hérals de stock, zone radioactive 55 200, campagne 35 200, aérodrome 34 600.
- **Boucle de farm** : aucune. Une équipe enfermée dans un bunker est limitée par ses sacs et par la carte bunker, rare.

**Ce qui cloche**
- **Mission 12 de Varga** (3 batteries et 3 circuits imprimés) : 1 h 30 à 2 h pour un joueur moyen, contre 30 min pour les missions
  voisines. En demander 2 et 2 suffirait (dossier `pnj`).
- **Caisses de munitions** : les mêmes chances à tous les niveaux, seul le nombre de piles change. Une pile de caisse civile est aussi souvent du
  calibre .50, une grenade de 40 mm ou une roquette (5 %) qu'une pile de caisse militaire.
- **Armures Mastodonte et Titan** (Unique, les plus fortes) : ni loot, ni caisse, ni quête, ni fabrication. Un joueur ne peut pas les obtenir
  (question 3). L'exclusion des autres absents (skins, attelle-bandage, sacs vache et cochon) est voulue.
- **Carte passée sur une porte déjà ouverte** : un passage perdu pour rien.
- **Deux coins construits sans aucun conteneur** alors qu'ils ont des portes : x 1600 à 1663, z -1024 à -961 ; x -384 à -321, z -256 à -193.
- **Salle de Belcourt** (coordonnée prévue -960 100 -783) : dans la copie, ce point est en pleine roche, sans conteneur à 14 blocs. C'est le même z
  que le Silo : sûrement une erreur de recopie. Bellerive n'avait qu'un T4, la Sentinelle 3 conteneurs.

## 6. À nettoyer (après l'ouverture)

| Quoi | Preuve |
|---|---|
| Rendu Iris de HBM : `IrisCompanionMesh`, `IrisInstancedBatchRenderer`, `shader/Iris*` (2 892 lignes) | `ShaderCompatibilityDetector` répond toujours non : jamais atteint. Code GPL : garder licence et crédits |
| `KeycardCinematic` (178 lignes), `CameraMixin`, `heralisz_bunker.mixins.json` | plus aucun appel ne lance la cinématique |
| `ShaderReloadListener`, `IEnergyConnector` (HBM), `pont/Usine*` de bunker et loot (environ 280 lignes) | aucune classe ne les appelle (vérifié sur le code compilé) |
| `RenduTypes` : `category`, `highlight`, `staticSolid`, `staticTranslucent`, `staticGlow` ; `DesignCoffre.centreObjet` et `echelleObjet` ; `LotT4bKit.decalLong` ; `LotT56Kit.charniereX` | 0 appel |
| 8 textures de portes HBM (36 Ko) : `silo_hatch_large_base`, `silo_hatch_base`, `blast_door_base`, `_tooth`, `_tooth_alt`, `_tooth_alt_alt`, `_block`, `_slider` | aucun modèle ne les cite |

Loot : 0 modèle et 0 texture inutiles. Rien de tout cela ne ralentit le jeu : inutile d'y toucher avant demain.

## 7. À décider par le propriétaire

1. **Les trois lecteurs du silo et de la plateforme** : si leurs portes sont encore ordinaires en ligne, mettre de vraies portes à carte ou retirer
   les lecteurs ? *Conseil : une vraie porte rouge sur la plateforme avant demain ; retirer le lecteur du haut du silo, aucune salle n'y est
   prévue.* Risque de ne rien faire : 11 conteneurs T6 en libre accès, et des cartes dépensées pour rien.
2. **Étage bas du labo sous-marin** : l'ajouter aux zones de loot ? *Conseil : oui, après l'ouverture (fichier de zones dans le monde, je ne peux pas
   y toucher d'ici).* Risque de ne rien faire : un étage qui paraît vide les premiers jours.
3. **Mastodonte et Titan** : gardées pour les boss, ou un très petit pourcentage dans les T7 ? *Conseil : ne rien changer demain.* Risque : aucun.
4. **Bêta × 1,5 sur le loot** : la garder à l'ouverture ? *Conseil : oui, puis baisser `conteneurs_remplis` après une semaine si les coffres des
   joueurs débordent.* Risque : la baisser d'un coup se voit et déplaît.
5. **Version allégée des conteneurs vus de loin** : la faire après l'ouverture ? *Conseil : oui, avec des images à valider par vous.* Risque : aucun avant
   validation.

## 8. À tester en jeu (compte **jamais op**, en survie)

1. **Ce soir, staff** : `/salle liste` montre 12 salles, chacune avec au moins une porte et un conteneur (Belcourt en premier). Viser la porte du
   Bunker des Bois (-282 85 162), puis celle du Bunker du Pic (837 120 -963), et taper `/salle bunker` : « Porte de bunker », avec au moins un
   lecteur à côté. Sur la plateforme : la porte à côté du lecteur rouge s'ouvre-t-elle à la main ?
2. **Le plus important** : une carte verte dans une salle verte. Lumière verte, porte ouverte, un passage en moins. Puis une bleue, une rouge, une bunker.
3. Plateforme : une carte rouge dans le lecteur qui était bloqué.
4. Entrer dans une salle, se déconnecter, attendre 1 minute, revenir : on est dehors.
5. Ouvrir un conteneur à main vide, puis avec une arme en main ; un distributeur ; la caisse d'un largage ; l'épave une fois éteinte.
6. Une barricade au spawn (« Impossible de poser la barricade ici »), puis sur la carte (posée).
7. Étage bas du labo : `/heralizloot proche` (staff) en regardant un conteneur : « hors rotation » confirme le défaut.

**Ce que je n'ai pas pu vérifier** : le jeu lui-même, les salles et portes de bunker en ligne (au moins une salle existe, le relevé du 23/12 le
montre), les drapeaux de la région WorldGuard, la fouille à 150 joueurs, les images par seconde sur un vrai PC, ce que le staff a
changé sur la carte depuis le 17/11.
