# Audit profond des bases (23/12) : défauts, preuves, correctifs

Demande : « repasse un audit bien profond sur le système de base ect et le mettre au plus proche de rust ». La comparaison avec
Rust est dans `docs/bases_rust/COMPARAISON.md`. Ici, seulement ce qui casse, se triche, bloque un joueur ou diffère entre le
joueur et le serveur, surtout sur les pièces du 23/12 (escalier en U, colimaçon, cadre de mur, porte de garage, muret, trappe),
le bouton « Tourner », et les barreaux posés par l'ouverture.

**Méthode.** Deux bancs :
- des petits programmes Java qui lisent les vraies classes du mod (`audit_bases/prog/`) ;
- un vrai serveur Mohist isolé du réseau, avec nos vrais jars, WorldGuard et l'anticheat, et de faux joueurs qui envoient de vrais
  paquets (`audit_bases/reel/`).

Personne n'a regardé d'image : l'aspect à l'écran reste à juger par le propriétaire.

## 1. Les défauts, du plus grave au plus petit

| N° | Gravité | Ce que vit le joueur | État |
|---|---|---|---|
| 1 | **BLOQUANT** | Trappe dans une case en biais : personne ne passait (600 positions sur 600). | corrigé (`c20e25c37`), revérifié : 0 sur 600 |
| 2 | IMPORTANT | Escaliers derrière une porte, un cadre ou un garage : debout, on butait contre le haut de l'ouverture. | corrigé (`a65628552`, `7a5b6f816`), revérifié |
| 3 | IMPORTANT | Barreaux ou vitre visés par l'ouverture : refusés avec un message anglais dès qu'on voit le sol de la carte derrière. | correctif 4, posé (`e8a518683`) |
| 4 | IMPORTANT | Un joueur honnête qui pousse en haut de l'échelle d'une trappe est dénoncé au staff pour triche (« Vertical »). | correctif 7, posé (`a02230cf0`) |
| 5 | IMPORTANT | L'échelle d'une trappe pouvait être traversée par un mur de l'étage du dessous tourné autrement. | correctif 1, posé (`36351ab3a`) |
| 6 | PETIT | Le défenseur ouvre sa porte pendant la mèche : le C4 abîmait le demi-mur à la place de la porte. | correctif 2, posé (`c4e15589c`) |
| 7 | PETIT | Barreaux : rien en visant le cadre accroupi ; une porte derrière bougeait à la place ; une fenêtre cachée les prenait. | correctif 5, posé (`e8a518683`) |
| 8 | PETIT | Coffre sans place (case d'une trappe) : refusé sans un mot. | correctif 3, posé (`c4e15589c`) |
| 9 | PETIT | Escalier tourné alors qu'une malle est glissée dessous : la marche passe au travers. | correctif 8, posé (`3af0e1080`) |
| 10 | PETIT | Réseau très irrégulier : une fausse alerte « Vertical » toutes les 15 minutes autour d'une trappe. | reste, voir le détail |
| 11 | PETIT | Deux trappes l'une sur l'autre en sens opposés : le battant levé de l'une et l'échelle de l'autre se mélangent à l'œil. On monte quand même. | reste |

## 2. Le détail de chaque défaut

Les numéros des correctifs sont ceux des fichiers `audit_bases/<n>_*.patch`. Les lignes sont celles de la branche à `a02230cf0`.
Dossier du code : `modules/bases/src/`.

### 1. Trappe infranchissable en biais (BLOQUANT, corrigé)
- **Joueur** : il pose une trappe dans une case tournée de 30 ou 60 degrés et ne peut jamais ni monter ni descendre.
- **Preuve** : `prog/TrappeTrou.java`, 600 positions tirées au hasard, 0 franchissable. Après correction : 600 sur 600, avec au moins
  1,09 px de jeu.
- **Où** : `commun/.../geom/PieceSolids.java:506` (`passage0`, passage élargi à 20 px dans les cases tournées).

### 2. Escaliers derrière une ouverture (IMPORTANT, corrigé)
- **Joueur** : porte simple, double porte, cadre ou garage devant l'escalier : debout, la tête cogne le haut de l'ouverture à la
  première marche.
- **Preuve** : `prog/Monte5.java` et `prog/Monte31.java`. Sur la branche actuelle, les trois escaliers se montent dans les trois
  sortes de cases, debout, en sautant et accroupi, derrière chaque ouverture. Porte simple en case à 30 degrés : 36 combinaisons
  sur 36, depuis 3 départs.
- **Où** : `commun/.../geom/PieceSolids.java:84` et `:89` (première marche reculée).

### 3. Barreaux refusés quand on voit le sol de la carte (IMPORTANT, correctif 4 posé)
- **Joueur** : non op, chez lui, il vise l'ouverture d'une fenêtre. S'il y a un bloc de la carte à moins de 4,5 blocs derrière, rien
  ne se pose et il lit « Hey! Sorry, but you can't place that block here. »
- **Preuve** : `TourBarreaux.java`, 60 refus sur 60 avant, 0 après (863 poses sur 864, la dernière a une porte de garage devant).
- **Où** : `serveur/.../heraliz/PoseBasesBukkit.java:285`, `:329` et `:440` : le C4 et la charge étaient exceptés, pas la vitre ni les
  barreaux.

### 4. Un joueur honnête dénoncé pour triche en haut d'une échelle de trappe (IMPORTANT, correctif 7 posé)
- **Joueur** : il ne sent rien (`alertOnly = true`, `movementSetback = false`). Mais le staff reçoit « Vertical : monte de 0,12 bloc en
  une position, en plein air ». Avec `alertOnly = false`, ce serait une expulsion.
- **Preuve** : `Marcheur.java`, 15 faux clients autour d'une trappe, 60 s par latence. À 0, 100 et 150 ms : 4 alertes en 45 minutes
  cumulées avant, 0 après. Trois tricheurs témoins restent repérés.
- **Cause** : l'anticheat demande si la place annoncée par le joueur est sur l'échelle ; `StructureBlock.isLadder` répondait avec la
  place où le serveur vient de le faire sauter lui-même, jusqu'à un demi-bloc plus haut.
- **Où** : `commun/.../world/StructureBlock.java:286`.
- **Correctif** : au serveur, la réponse vaut pour toute la hauteur de la case demandée. Rien ne change chez le joueur.

### 5. Mur dans l'échelle d'une trappe (IMPORTANT, correctif 1 posé)
- **Joueur** : avec des étages tournés autrement, un mur du dessous pouvait être posé en travers de l'échelle, et l'inverse.
- **Preuve** : `prog/Hasard.java`, 209 cas sur 20 330 pièces posées au hasard, 0 après.
- **Où** : `commun/.../logic/Conflicts.java:154` (`echelleGenee`) ne regardait pas les murs.

### 6. C4 sur une porte ouverte pendant la mèche (PETIT, correctif 2 posé)
- **Joueur** : une porte ou un garage posé à mi-hauteur, C4 collé tout en bas. Le défenseur ouvre pendant la mèche : les dégâts vont au
  demi-mur ou au plancher.
- **Preuve** : `TourRaid.ruse`, 2 cas sur 8 avant, 100 % sur la porte après. À hauteur normale et sur une trappe, c'était déjà juste.
- **Où** : `serveur/.../raid/BlastDamage.java:57`, `:80` et `:183`.

### 7. Barreaux et vitre : la fenêtre visée (PETIT, correctif 5 posé)
- **Joueur** : accroupi en visant le cadre, rien, sans un mot (162 sur 162). Une porte derrière l'ouverture, à portée, bougeait à la
  place. Et une fenêtre cachée dans la même case que le mur visé pouvait prendre les barreaux (36 poses sur 681 au hasard).
- **Où** : `commun/.../item/GlassWindowItem.java:56`, `commun/.../world/StructureBlock.java:240`.
- **Correctif** : une seule question, la même chez le joueur et au serveur : quelle fenêtre vide le regard traverse-t-il ?
- **Déjà bon avant** : aucun objet perdu ni doublé, une fenêtre garnie n'en prend pas un second, droits justes pour les six sortes de
  joueurs, 216 retraits au marteau sur 216, inventaire plein : l'objet tombe aux pieds.

### 8. Coffre refusé sans un mot (PETIT, correctif 3 posé)
- **Joueur** : il clique dans une pièce qui a une trappe, rien ne se pose, rien ne s'affiche.
- **Preuve** : `TourObjets.autour`, 1 350 clics ; après le correctif, plus aucun refus muet.
- **Où** : `commun/.../block/ObjetAdossable.java:170`.

### 9. Escalier tourné dans un coffre (PETIT, correctif 8 posé)
- **Joueur** : une malle est glissée sous une marche du colimaçon. Il tourne l'escalier : une autre marche passe au travers de la
  malle. La malle ne bouge pas et rien n'est perdu, mais les deux sont mélangés.
- **Preuve** : `TourSuite.coffresC4`, 2 cas sur 576 tours avant, 0 après, et aucun tour refusé en trop. Une pièce posée neuve à côté
  d'un coffre ne fait jamais ça (785 poses, 0 cas).
- **Où** : `serveur/.../world/StructureService.java:1039` (`tourner`) regardait si les cases sont libres, pas la partie d'un coffre poussé qui dépasse dans la case
  voisine.
- **Correctif** : `8_tourner_dans_un_coffre.patch` : ce sens-là est sauté, l'escalier prend le suivant.

### 10. Une fausse alerte de temps en temps avec un réseau irrégulier (PETIT, reste)
- Quand plusieurs paquets arrivent d'un coup au moment où le joueur quitte l'échelle de côté : 1 alerte en 15 minutes cumulées.
- Pour l'effacer, l'anticheat devrait demander avec la place annoncée exacte (`modules/anticheat`, `MovementEnv.java:62`). Je n'ai pas touché à
  l'anticheat : à voir seulement si le staff en reçoit.

### 11. Deux trappes superposées en sens opposés (PETIT, reste)
- Le battant levé de celle du bas passe dans l'échelle de celle du haut, à l'œil seulement. On monte quand même.

## 3. Ce qui a été vérifié et qui est juste

| Sujet | Essai | Résultat |
|---|---|---|
| Pose au hasard | 260 bases, 20 330 pièces, 52 828 paires voisines | rien sans appui, solidité juste, relecture sans doublon |
| Passages pour un joueur | portes ouvertes à chaque angle, 720 positions par ouverture | toutes franchissables ; porte simple et garage fermés : 0 passage |
| Entrer dans une base fermée | 670 pièces closes (garage, trappe, demi-mur + muret, barreaux ; carrés, triangles, tous les angles), joueur allongé | 0 entrée |
| Trappe fermée | exploration complète, debout, accroupi, allongé, sauts | 0 passage |
| Tourner | 132 pièces, 816 tours, comparés à une pose neuve | 0 différence, 0 écart chez le joueur ; droits, délai, C4 collé, raid : justes |
| C4 | 75 couples pièce et matière | 1, 1, 2, 4, 8 pour une pièce pleine ; 1, 1, 1, 2, 4 pour ce qui s'ouvre |
| Charge explosive | 10 sortes de pièces, bois et métal | le nombre attendu à chaque fois ; rien ne passe derrière un mur plein |
| Ce qui tombe | 24 cas, comparés à un calcul à part | 0 différence, chez le joueur aussi |
| Coffres | 5 sortes pleines, sol détruit puis C4 direct | tout le contenu tombe, une seule fois ; C4 : caisse 1, malle 1, casier 1, caisse d'armes 2, coffre-fort 2 |
| Droits | 6 joueurs, 23 gestes chacun | 138 justes |
| C4 dans un angle | 11 488 lancers | 0,4 % touchent la pièce voisine, à moins de 3 px |
| Viser avec le plan | 14 sortes de pièces, places permises tirées au hasard | les nouvelles se visent partout ; à mi-hauteur, la trappe a les mêmes angles morts que l'ancien plancher |
| Dessin | 6 pièces, 5 matières, tous les sens | 0 face qui clignote ; ce qu'on voit est ce qui bloque, à 1 ou 2 px près |
| Usure | base abandonnée de 272 pièces, neuves comprises | 25 passes, monde et joueur toujours justes, tout disparaît |
| Redémarrage | 25 pièces à cheval sur quatre tronçons (garage et trappe ouverts, barreaux, vitre, pièces tournées et abîmées), deux C4 à mi-mèche | 25 sur 25 identiques ; les deux C4 finissent leur mèche et enlèvent 285 PV à la bonne pièce |

### Anticheat et retours en arrière
15 faux clients qui marchent, courent, sautent et s'accroupissent au hasard dans toutes les pièces, 60 s par latence, sur
`a02230cf0` plus le correctif 8 :

| Latence | Alertes de l'anticheat | Retours en arrière (15 minutes cumulées) |
|---|---|---|
| 0 ms | 0 | 1 (colimaçon) |
| 100 ms | 0 | 1 (colimaçon) |
| 150 ms | 0 | 1 (escalier en L, l'ancien) |
| 150 ms, réseau irrégulier | 0 | 7 (tous dans des escaliers) |

- Le retour à 0 ms est expliqué tick par tick : le joueur s'accroupit et se glisse sous une marche au tick suivant, avant que le
  serveur ait changé sa taille. Un petit recul, une fois, puis ça passe. Les deux autres n'ont pas été tracés. L'ancien escalier en L
  fait pareil : ce n'est pas propre aux nouvelles pièces, et je n'ai pas de correctif à proposer.
- Trappe : 0 retour en arrière à 0, 100 et 150 ms. Monter et descendre sans arrêt, en s'arrêtant, en glissant, en sautant ou en se
  tenant accroupi : 193 montées et 239 descentes, 0 alerte, 0 retour en arrière.
- Les trois tricheurs témoins (grimpe sans échelle, plane, court trop vite) sont bien repérés : l'anticheat juge vraiment ces joueurs.
- Un tick dure 50 ms : 80 ms n'a pas pu être essayé exactement, 100 le remplace.

### Coût sur une base de 700 pièces (vrai serveur, machine partagée)

| Geste | Base neuve (731 pièces) | Base ancienne (689) |
|---|---|---|
| Retirer puis poser une pièce | 9 à 11 ms, pire 17 | 5 à 9 ms, pire 13 |
| Améliorer | 1,1 ms, pire 2,6 | 1,3 ms, pire 2,1 |
| Tourner | 3,5 ms, pire 10 | 3,1 ms, pire 57 |
| Ouvrir ou fermer | 0,6 à 1 ms, pire 2 | 0,7 ms, pire 1,1 |
| Tout s'effondre d'un coup | 150 ms (425 pièces) | 81 ms (439 pièces) |
| Fantôme du plan, par image (chez le joueur) | 0,03 à 0,06 ms | 0,04 à 0,05 ms |

La base neuve a été mesurée en premier, donc à froid : au tour d'avant, les mêmes gestes donnaient 4 à 6 ms. Rien qui gêne une
partie ; l'effondrement complet reste un à-coup, comme avant.

## 4. À décider par le propriétaire
- **Tirer depuis l'échelle d'une trappe** : interdit depuis l'échelle de raid (sa demande du 03/11), permis depuis celle de la trappe.
  Où : `commun/.../block/EchelleTirs.java:48`. Correctif prêt : `6_choix_pas_de_tir_sur_l_echelle_de_la_trappe.patch`. Il compile sans erreur nouvelle, mais n'a pas été essayé
  sur le serveur.

## 5. À savoir (pas des défauts)
- **Trappe dans une case en biais** : la pièce ne peut presque plus servir de réserve. 5 coffres posés sur 900 clics, contre 516 avec un
  simple plancher. Le passage prend toutes les cases du milieu.
- **Échelle d'un mur de haut** : dans une pièce d'un mur et demi ou plus, elle s'arrête à 1,5 bloc du sol. On descend, on ne remonte
  pas.

## 6. Ce que je n'ai PAS vérifié
- Rien n'a été vu à l'écran d'un vrai joueur : aspect, textures, animations, sons, images par seconde.
- Aucune vraie personne, aucun vrai réseau : mes joueurs sont simulés, 15 à la fois au plus.
- Les régions WorldGuard sont une copie simple (carte fermée à la construction), pas celles du Ptero.
- Un arrêt brutal du serveur en plein effondrement n'a pas été rejoué avec les nouvelles pièces (l'audit t2 l'a fait avec les
  anciennes, et l'effondrement se fait en un seul tick).
- Véhicules, chevaux et zombies avec les nouvelles pièces.

## 7. Rejouer un essai
Ces programmes sont restés hors du dépôt (dossier de travail de la session du 23/12).
- Compiler la branche, avec ou sans correctif : `bash outils/essai.sh <nom> [-p correctif.patch] noyau bases clans`.
- Petit programme : `bash outils/lancer.sh <nom> <Classe>` (`lancerc.sh` pour ceux du dessin et du plan).
- Vrai serveur, depuis `reel/` : `bash outils/crac.sh <nom>`, `bash outils/fabriquer.sh <nom>`, puis
  `bash outils/essai.sh <nom> <scénario> <résultat> neuf`. Scénarios : `barreaux`, `marche`, `grimpe`, `gros`, `charges`, `coffres-c4`,
  `poser-coffre`, `neuves-usure`, `neuves-batir` puis `neuves-relire` (avec `garder` à la place de `neuf`), `tourner`,
  `tourner-droits`, `c4`, `chutes`, `ruse`, `coffres`, `objets`, `grades`.
