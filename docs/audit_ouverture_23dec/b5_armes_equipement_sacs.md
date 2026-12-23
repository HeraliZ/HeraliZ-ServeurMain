# Audit d'avant ouverture (23/12) · b5 : armes, équipement, sacs

Relu en entier : `modules/armes`, `modules/equipement`, `modules/sacs`, les données des armes (`serveur/tacz`) et leurs réglages.
Le tableau complet des 120 armes est dans l'annexe `b5_armes_tableau.md`.

**Rien n'a été testé en jeu et la vraie fabrication (GitHub) reste à faire.** Vérifié ici : compilation d'essai contre les vraies classes de
Minecraft, de Mohist et de TaCZ (0 erreur dans noyau, sacs, équipement, armes) ; les 3 greffes appliquées avec la vraie bibliothèque sur les
vrais jars ; leur effet essayé hors du jeu ; `verif_mixins` et `verif_reflexion` sans erreur.

**En bref** : aucun défaut bloquant, aucune duplication trouvée. 3 défauts importants **corrigés** : l'image figée 1 à 2 secondes à chaque
connexion, une recrue qui fabriquait avec les coffres de la base sans en avoir le droit, et des accessoires qu'un jeu modifié pouvait prendre
dans les coffres à travers les murs. 2 défauts importants restent : la SSG 08 trois fois trop faible de près, et 2 accessoires vendus
qui ne vont sur aucune arme.

## 1. Comment ça marche

### Armes (`heraliz_tactique`, camos, LR Tactical)
- TaCZ fait les armes à feu ; notre mod décide des **dégâts contre les joueurs**, un chiffre par arme, dans
  `serveur/config/heraliz_tactique/armes.json` (118 armes). `/recharger armes` le relit sans redémarrer.
- Contre les **zombies**, les dégâts sont doublés, la tête compte beaucoup plus, l'armure ne compte pas.
- Une balle rapide touche là où le tireur voyait sa cible (jusqu'à 350 ms de décalage rattrapé). Corps et tête sont séparés.
- **Tir automatique par défaut** quand l'arme l'a (choix du 23/10). Touche N : décharger. Bruit des tirs entendu à 256 blocs.
- **Vitres** : cassées par les balles, elles reviennent après 5 minutes, même après un redémarrage.
- **Soins** : bandage 4 points de vie en 2,5 s, kit complet en 5 s, attelle pour la jambe cassée.
- **Grenades** : M67, RGN (à l'impact), flash, fumée, molotov. 2 s entre deux. Pas de mine sur le serveur.
- **Mêlée** : couteaux de TaCZ, armes ramassées (batte, hache…) et armes de caisse. Le serveur vérifie la distance et la cadence de chaque coup.
- **S'allonger** et plonger. Jambe cassée : on est ralenti jusqu'à l'attelle.
- **Atelier d'arme** : accessoires et camos, jusqu'à 5 autocollants, compteur de kills. Si cet écran plante, celui de TaCZ prend le relais.
- **Table d'armurier** : fabrique armes, accessoires et munitions avec l'inventaire **et les coffres à 3 blocs**.
- **Objets à vie** (caisses) : ils reviennent à la mort (`heraliz_tactique/objets_a_vie/`). Camos débloqués : `heralisz_camo/collections.json`.

### Équipement (`heraliz_armory`, `heraliz_composants`)
- Le joueur a 20 points de vie. Chaque pièce portée retire un pourcentage, plafonné à **60 %**. Une balle à la tête ne regarde que le
  casque et le visage ; ailleurs, que les pièces du corps. Chute, feu et noyade : aucune protection.

| Tenue complète | Commun | Peu commun | Rare | Épique | Légendaire | Unique |
|---|---|---|---|---|---|---|
| Corps / tête | 12 / 10 % | 22 / 18 % | 32 / 26 % | 41 / 34 % | 50 / 42 % | 60 / 50 % |
| Coups de zombie pour mourir (8 sans rien) | 10 | 11 | 12 | 14 | 16 | 20 |

- **Combinaisons** : radiation (100 % et gaz), grand froid, plongée (250 s d'air). Elles protègent peu des balles (6 à 36 %).
- Chaque coup encaissé use la pièce d'un point. Usée, elle arrête encore les balles, mais plus le gaz, la radiation ni le froid.
- Un seul écran d'inventaire : corps, pièces portées et sac. Casques à vision nocturne.
- Réglages : `heraliz_armory-common.toml`. Tout est gardé avec le joueur (Curios), et part dans le corps à la mort.

### Sacs (`backpacked`)
- 8 sacs, de 2 cases (école) à 20 cases (militaire). Le contenu est écrit **dans l'objet sac** à chaque changement : une coupure ne perd rien.
- Touche B pour ouvrir. Un sac ne va jamais dans un sac, mais va dans un coffre de base (depuis le 14/11). Il ne se pose pas au sol.
- Le vol dans le sac d'un joueur est coupé et doit le rester. À la mort, le sac plein va dans le corps.

### Les armes en chiffres (jusqu'à 15 blocs, au corps, calculé)

| Famille | Dégâts par balle | Temps médian pour tuer : nu / tenue Rare / Légendaire |
|---|---|---|
| Pistolets commun à épique | 3,5 à 9,6 | 0,60 à 0,35 s / 0,93 à 0,54 s / 1,35 à 0,77 s |
| Pistolets-mitrailleurs | 2,6 à 5,0 | 0,42 à 0,22 s / 0,63 à 0,27 s / 0,87 à 0,44 s |
| Fusils rares | 4,3 à 7,3 | 0,28 / 0,43 / 0,60 s |
| Fusils épiques | 4,8 à 7,8 | 0,25 / 0,40 / 0,59 s |
| Mitrailleuses | 4,9 à 6,7 | 0,29 / 0,44 / 0,61 s (minigun : 0,15 / 0,22 / 0,30 s) |
| Fusils à pompe | 7 à 17,5 par tir | 0,13 à 0,60 s / 0,26 à 2,90 s / 0,39 à 2,90 s |
| Snipers | 11,4 à 26 | 1 à 2 balles au corps sans armure (3 pour la SSG 08 de près) |

- Chaque arme utilisable se trouve dans le loot T1 à T7 (4 à 11 % des objets), sauf 2 armes réservées au staff et à la boutique (choix du 31/10).
- **Aucune arme sans munition** : .50 BMG, 40 mm et roquettes ne sont jamais vendues, seulement dans les conteneurs « munitions » (0,5 à
  2 %) et la caisse de clan. C'est rare, mais logique pour ces armes.

## 2. Liens avec les autres mods

| Lien | À quoi il sert | Si l'autre manque ou plante |
|---|---|---|
| Noyau | combat, à terre, matchs, écritures, portes | obligatoire |
| TaCZ, TaCZ Addon, Curios, GeckoLib | armes, table, cases portées, mêlée | obligatoires ; voir le tableau suivant |
| Survie | savoir qui est à terre ou en train de relever | l'arme marche sans ce contrôle |
| Bases (CRac) | droit d'ouvrir les coffres, demandé par la Table d'armurier (**nouveau**) | la table se sert de tous les coffres, une ligne au journal |
| Loot | couleur de rareté des noms | noms sans couleur |
| Clans | couleur du clan dans les écrans | couleur par défaut |
| Anticheat (Spartan) | se greffe sur les mêmes morceaux de TaCZ que nous | les deux cohabitent (vérifié par `verif_mixins`) |
| ClashWar, duels | armes et tenues prêtées, jamais gardées | – |
| Boutique | caisses, camos, objets à vie | rien à gagner |

**Ce qui casserait en silence** si on mettait à jour TaCZ, TaCZ Addon ou Curios :
- sans aucun message : trous de balle, sons d'arme des autres joueurs, poses allongées, accessoires en main, infobulles, icônes d'armes, et
  les 3 corrections de cet audit (le défaut reviendrait) ;
- avec une ligne au journal : boîte de munitions, sac en première personne, droits des coffres ;
- **le jeu ou le serveur ne démarre pas** : les autres greffes d'Armes. C'est voulu : on le voit tout de suite.

Conseil : ne jamais mettre à jour ces 3 mods sans relancer `outils/verif_mixins.py` et `outils/verif_reflexion.py`.

## 3. Ce que ça coûte

- **Serveur, à chaque tick** : rien de lourd. Les contrôles d'inventaire tournent toutes les 10 à 100 ticks, les armures toutes les 10 ticks,
  les vitres une fois par seconde. Avant la correction 2, chaque atelier ouvert faisait relire 146 blocs toutes les 1,5 s : supprimé.
- **À la connexion, côté serveur** : 850 Ko de données d'armes, 63 Ko une fois compressées, environ 8 ms par joueur (mesuré). Correct.
- **À la connexion, côté joueur** : TaCZ relisait 351 listes d'accessoires 351 fois chacune sur l'image. Mesuré avec le vrai code et les
  vraies listes : **1,8 à 2,1 s la première fois, 0,7 à 0,85 s ensuite**. Après correction : 0,2 à 0,5 s la première fois, 2 à 20 ms ensuite.
- **À chaque image** : armures fabriquées une fois, détails retirés au-delà de 24 blocs ; environ 9 envois à la carte graphique par joueur
  équipé, donc 450 à 500 pour 50 joueurs. Camos : effets en relief limités à 24 blocs et 1,5 ms par image. Aucun défaut trouvé.
- **Reste à gagner** (après l'ouverture, voir aussi `b14_fps_client.md`, n° 6 et 7) : pas de version de loin pour les sacs, les autocollants et
  le compteur de kills ; une seule texture commune pour les armures.

## 4. Défauts trouvés

| Gravité | Où | Scénario | État |
|---|---|---|---|
| **IMPORTANT** | TaCZ, `CommonNetworkCache.fromNetwork` | À chaque connexion et à chaque `/reload`, le jeu de **tous les joueurs** se fige 1 à 2 s : chaque liste d'accessoires fait relire toutes les listes (123 201 lectures au lieu de 351). | **Corrigé** : `TaczListesConnexionMixin` (Armes), résultat identique vérifié |
| **IMPORTANT** | TaCZ Addon, `NearbyInventorySourceResolver` ; règle contournée : `ClaimProtectionHandler.java:121` | Une recrue n'a pas le droit « Ouvrir les coffres » (`Grade.java:47`), mais la Table d'armurier de la base prenait les composants de tous les coffres à 3 blocs, jusqu'à 64 fabrications d'un coup. Pareil pour un pillard avec un coffre caché derrière un mur. Aucun jeu modifié nécessaire. | **Corrigé** : `CoffresTable` et `TaczAddonTableMixin` (Équipement) |
| **IMPORTANT** | TaCZ Addon, `RefitSourceResolver` | Un jeu modifié pouvait poser sur son arme un accessoire pris dans n'importe quel coffre à 3 blocs, à travers les murs : base fermée, caisse d'un autre clan, largage. | **Corrigé** : `TaczAddonCoffresMixin` (Équipement) |
| **IMPORTANT** | `serveur/tacz/heraliz_2_armes_nitrogen/data/arkaniaz/data/guns/ssg_08_data.json:22` | SSG 08 à moins de 30 blocs : 6,9 par balle au lieu de 20,8. Il faut 3 balles au corps, ou 2 dans la tête, sur un joueur sans armure. Contraire à votre choix du 24/10 (« comme les autres snipers »). | Non corrigé : fichier d'un autre auteur. Question 1 |
| **IMPORTANT** | `serveur/config/heraliz_quetes/pnj/jack.json:121` et `:476` | `laser_hs507c` (240 hérals) et `sr25s` (1 400 hérals) sont vendus, trouvés et fabriqués, mais **ne vont sur aucune arme**. Le joueur paie pour rien. | Hors de ma partie. Question 4 |
| PETIT | `serveur/tacz/heraliz_4_chargeurs_wmags` | `wmag_556`, `wmag_762` (1 400) et `wmag_smg` (600) n'ajoutent aucune balle. Chargeurs étendus sans effet sur `maxstuff:ar57`, et de niveau I sur `arkaniaz:mod2` et `heraliz_fuse:stakeout`. | À retirer de la vente |
| PETIT | `SetCurioItem.canEquip` | Un casque fermé accepte quand même une pièce de visage d'une autre tenue : Mastodonte + masque Titan = 60 % à la tête au lieu de 50 % au plus. | Question 6 |
| PETIT | `Guard.java`, `PieceDef.java` | Commentaires faux (plafond de 75 %, casque qui protège le corps). | Corrigé (commentaires seulement) |
| PETIT | écran d'inventaire | Maj + clic sur une pièce dont la case est déjà prise : rien ne se passe, sans explication. | Noté |
| PETIT | `ReceptionServeur.appliquerCamo` | On peut changer de camo à terre ou en match. Aucun avantage en combat. | Noté |

**Duplications cherchées et non trouvées** : sac dans un sac ; sac et Curios à la mort, à la déconnexion, au changement de monde ; accessoires posés
et retirés en rafale ; échange d'arme de TaCZ Addon ; boîte de munitions ; mêlée ; grenades ; camos ; écran d'inventaire (Maj + clic,
touches 1 à 9, glisser). L'écran ne fait que déplacer l'affichage des cases : leurs numéros n'ont pas changé, et le serveur garde le dernier mot.

**Joueur non op** : aucune fonction de ma partie n'est réservée aux ops par erreur. Tirer, recharger, poser un accessoire dans l'atelier et ouvrir
son sac ne passent pas par un clic : WorldGuard ne les bloque jamais. Le détail est dans `b12_joueur_non_op.md`.

## 5. Pas logique ou à améliorer

- **MK14 (légendaire) plus faible qu'un AKM (rare)** : contre une tenue Rare, 0,80 s au coup par coup ou 0,79 s en automatique (tout son
  chargeur de 10), contre 0,40 s. Même chose, moins fort, pour le HK G3 épique (0,51 s).
- **Munitions explosives** : leur explosion n'est pas réglée par notre fichier. Avec elles, l'AWP tue en un coup jusqu'à la tenue Épique et la
  M95 même la tenue Unique ; Deagle .50, MK14, RPK et SCAR-H gagnent environ 12 à 16 points par balle avant l'armure (calculé).
- **Armes de caisse au corps à corps** : une batte ou un couteau de la caisse Gemme (argent réel, ou 4 500 capsules) frappe jusqu'à 1,85 fois
  plus fort qu'un couteau trouvé : 2 coups pour tuer un joueur sans armure au lieu de 3, et encore 2 contre une tenue Rare au lieu de 3.
- **Une grenade ne tue jamais** un joueur en pleine santé : 15 points au contact, 10 à 3 blocs. La difficulté « facile » divise les explosions
  par deux.
- **Dégâts réels de près différents du réglage** : TaCZ ne lit que les paliers de distance du pack. Plus faibles : Springfield 1873 (−29 %), PKP
  (−21 %), M4A1 (−17 %). Plus forts : SR-2M (+30 %), Colt Python (+26 %), RO635 (+25 %), AN-94 (+21 %), P250, Glock 18C, SR-16 (+15 à 17 %).
- **Débutant** : il reçoit une tenue citadin, un Glock 17 **vide**, 32 balles, une batte et une attelle, mais aucun bandage.
- **Presque immortel ?** Non : une tenue Unique demande 7 à 12 balles de fusil, et un soin complet prend 5 s sous le feu.
- **Textes** : 90 accessoires sur 178 n'ont pas de nom français et 68 pas de nom russe ; 28 noms ont des codes de couleur écrits dedans, ce qui
  cache la couleur de rareté. 5 silencieux sont en double.

## 6. À nettoyer (après l'ouverture, aucun effet en jeu)

| Quoi | Preuve |
|---|---|
| `camo/fx/FxDraw.java` : 19 dessins sur 24 (environ 450 lignes) | aucun appel dans les modules (`blob`, `box`, `crystal`, `gear`, `loft`, `rock`, `sculpt`, `wings`…) |
| `camo/client/IconesArmes.java` (611 lignes) | seuls `cadre()` et `vider()` sont appelés |
| `tactical/client/overlay/UsingProgressOverlay.java`, `camo/knife/client/KnifeHud.java` | remplacés par `HudSoins` et `HudMunitions` |
| `SkinReveal.has()` rend toujours « non » ; `renderAttackHitBox` est vide ; `SmokeReleaseSound`, `ModItems.fillMeleeWeapons`, `CamoFx.resetBudget` | aucun appel, ou résultat fixe |
| Kit d'interface en double dans Armes (`camo/client/kit` et `tactique/client/kit`, environ 580 lignes) | mêmes classes `Ui` et `SonsUi` |
| Sacs : défis, étagère, marchand ambulant, `backpack_expand1` et `2` | coupés ; garder les 2 derniers objets, une étiquette de GeckoLib les cite |
| `modules/equipement/outils/anciens`, anciennes recettes de soins et de grenades | générateurs remplacés, recettes coupées |

Le code de LR Tactical (GPL) et de Backpacked (LGPL) se retire seulement en gardant leurs licences et la note des changements.

## 7. À décider par le propriétaire

1. **SSG 08 de près : la remettre à 20,8 ?** Conseil : oui, avant l'ouverture. Un chiffre à changer (ligne 22, `5` → `15`). Risque : aucun.
2. **Munitions explosives : les retirer des snipers et des grosses armes ?** Conseil : oui. Sinon une AWP trouvée tue tout le monde en un coup.
3. **MK14 et HK G3 : les remonter au niveau de leur rareté ?** Conseil : oui, après une semaine de jeu.
4. **Les 2 accessoires inutiles (et les 3 chargeurs sans effet) : les retirer de chez Jack, du loot et de la table ?** Conseil : oui. Les listes
   sont écrites par `outils/marchands.py`, `loot_armes.py` et `crafts.py` : les exclure là, puis relancer. Ceux déjà possédés restent.
5. **Armes de caisse au corps à corps : même force que les couteaux trouvés ?** Conseil : oui, pour que l'argent réel n'achète pas de la force.
6. **Casque fermé + masque : l'interdire ?** Conseil : plus tard, 10 % de plus à la tête ne gêne personne.
7. **Grenades : les rendre mortelles au contact ?** Conseil : attendre l'avis des joueurs.
8. **Kit de départ : charger le Glock ou ajouter 2 bandages ?** Conseil : 2 bandages.

## 8. À tester en jeu (avec un compte **non op**)

1. Connexion au serveur : l'image se fige moins longtemps ; dans l'atelier, les accessoires permis sont les mêmes qu'avant.
2. Base du clan, table posée à côté d'un coffre plein de composants. **Recrue sans le droit** : la table ne montre que son inventaire. **Membre
   avec le droit** : elle montre aussi le coffre. Puis joueur sans clan dans sa propre base : le coffre compte.
3. Table d'armurier du spawn : fabriquer une arme, puis une série de munitions.
4. Atelier d'arme : poser et retirer 5 accessoires vite, avec un coffre à côté. Rien ne disparaît, rien ne se double.
5. Sac plein : ouvrir, déplacer avec Maj + clic, mourir sac ouvert, puis reprendre tout dans le corps une seule fois.
6. Tirer à la SSG 08 à 20 blocs sur un joueur sans armure : noter le nombre de balles, avant et après la question 1.
7. Soigner, recharger et lancer une grenade au spawn puis en ville.

## Fichiers modifiés

- **Armes** : `mixin/client/TaczListesConnexionMixin.java` (nouveau : plus d'image figée à la connexion) et sa ligne dans
  `heraliz_tactique_client.mixins.json`.
- **Équipement** : `compat/CoffresTable.java` et `serveur/mixin/TaczAddonTableMixin.java` (nouveaux : la table respecte le droit des coffres) ;
  `serveur/mixin/TaczAddonCoffresMixin.java` (nouveau : plus d'accessoire pris dans un coffre à distance) ; leurs lignes dans
  `heraliz_armory_serveur.mixins.json` ; `armor/Guard.java` et `armor/PieceDef.java` (commentaires justes, aucun effet).
- Aucun identifiant, message réseau, sauvegarde ni fichier d'un autre auteur n'a changé. Versions d'Armes et d'Équipement à augmenter.

**Pas vérifié** : la vraie fabrication, le jeu, les régions WorldGuard du serveur, et la durée du gel sur le PC d'un vrai joueur.
