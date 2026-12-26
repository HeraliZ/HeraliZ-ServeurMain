# Nos bases comparées à Rust

Demande du propriétaire (23/12) : « voir pour le systeme de base si on peut faire en sorte que ce soit le plus proche du
systeme du jeu RUST possible !! tout ce qui est type de build, logique de constructions ».

Ce document compare et propose. **Rien n'a été changé dans le code, rien n'a été essayé en jeu.** Notre côté a été lu dans
les fichiers, ligne par ligne ; le côté Rust vient de recherches sur le web, avec un lien pour chaque fait. Ce qui n'a pas pu
être confirmé est à la partie 8.

**Pour lire**
- `PieceKind:5` veut dire « fichier PieceKind, ligne 5 », dans la version du 23/12 (`3aaf842f8`). La partie 9 dit où est
  chaque fichier.
- **Six pièces étaient en cours d'ajout pendant l'écriture** (escalier en U, cadre de mur, porte de garage, muret,
  colimaçon, trappe à échelle). La comparaison porte sur la version d'avant elles ; la partie 3 et les fiches 4 à 6 disent
  ce que j'ai lu de ce travail et ce qu'il y manque. Des lignes ont donc bougé depuis.
- Tailles de travail : **S** = un réglage ou quelques lignes ; **M** = plusieurs fichiers ; **L** = une pièce nouvelle avec
  son dessin, ses règles et ses essais.
- 1 mètre de Rust = 1 bloc chez nous. 1 px = 1/16 de bloc.

**Fait depuis, le 23/12 au soir** (à valider par le propriétaire avant la mise en ligne) : les six pièces ; 1.1 tourner une pièce
posée ; 1.3 mêmes PV partout ; 1.5 prix de pose ; 1.6 solidité qui se multiplie, affichée avant la pose ; 1.7 réparation toute
seule ; 1.9 C4 à 285 (portes, garage et trappe à 55 %, coffre-fort, casier et table d'armurier ajustés pour garder leur nombre de
C4) ; et les points « à compléter » de la fiche 4 et de la fiche 5 sur les coffres, les tables et les échelles.

**Contrôlé en conditions réelles** (vrai serveur à part, faux joueurs, 23/12 au soir) : 75 essais de C4 sur 15 pièces et 5 matières,
24 chutes en chaîne comparées à un calcul séparé, 138 gestes de droits (chef, haut gradé, membre, recrue, ennemi, sans clan),
1 350 poses de coffres, 816 rotations. Deux petits défauts trouvés, corrigés : le C4 collé en bas d'une porte à mi-hauteur
touchait le demi-mur si le défenseur ouvrait pendant la mèche ; un coffre sans place ne disait rien. Dans le vrai jeu : barreaux et
vitre se posent en visant l'ouverture, le colimaçon se monte aussi par le bord. Barreaux et vitre : 3 328 clics de six joueurs
(chef, haut gradé, membre, recrue, ennemi, sans clan) ; WorldGuard les refusait dès qu'on voyait le sol de la carte par
l'ouverture, corrigé. 250 pièces fermées de toutes les façons : un joueur allongé n'entre dans aucune.

**Anticheat dans les nouvelles pièces** : 15 joueurs automatiques qui marchent, courent, sautent et grimpent au hasard, de 0 à
150 ms de retard. Trois petits retours en arrière en 45 minutes de jeu cumulées, tous dans des escaliers (l'ancien compris), 7 en
15 minutes avec un réseau irrégulier. Sur la trappe, 4 fausses alertes au staff en 45 minutes, corrigées (0 ensuite) ; les
trois tricheurs témoins restent repérés. Il en reste 1 en 15 minutes avec un réseau irrégulier à 150 ms.

**Limite à connaître** : dans une case en biais (30° ou 60°), une trappe prend presque toute la place. 5 coffres posés sur 900 clics,
contre 516 avec un plancher (case droite : 247 sur 450, contre 325). Libérer ces cases laisserait un coffre boucher l'échelle.
L'échelle fait un mur de haut : dans une pièce d'un mur et demi, on descend par la trappe mais on ne remonte pas.

**Codé mais éteint**, à allumer par un réglage quand le propriétaire le voudra (il faut un redémarrage) :
- 1.2 : `maxPiecesWithoutClaim = 15` et `handBreakBeforeClaim = true` dans `crac-building.toml` ;
- 1.8 : `rustBrackets = true` et `slotCapacity = 10000` dans `crac-server.toml`.

| Partie | Contenu |
|---|---|
| 1 | Le verdict |
| 2 | **Liste 1** : logique et réglages à rapprocher de Rust |
| 3 | **Liste 2** : pièces et objets qui manquent |
| 4 | **Liste 3** : différences voulues, et questions pour toi |
| 5 | À ne pas faire, et les limites de Minecraft |
| 6 | Six fiches techniques, pour coder |
| 7 | La comparaison complète, point par point |
| 8 | Ce qui n'a pas pu être vérifié |
| 9 | Où sont les fichiers |

## 1. Le verdict

1. **Le cœur est déjà celui de Rust** : même grille de carrés et de triangles de 3 m, mêmes gestes (on pose en brindilles, on
   améliore au marteau), mêmes cinq matières et mêmes PV de base, presque le même nombre de C4 par mur, effondrement, 10 minutes pour
   démolir, armoire et entretien.
2. **Sur 96 points comparés** : 20 identiques, 23 proches, 25 différents (dont 13 par ton choix) et 28
   absents (dont 4 par ton choix).
3. **Ce qui manque le plus à un joueur de Rust** : tourner une pièce déjà posée, et six pièces, toutes en cours d'ajout :
   porte de garage, cadre de mur, trappe à échelle, escalier en U, colimaçon, muret. Une fois livrées, il ne restera que
   22 absents.
4. **Les règles les plus éloignées** : une seule pièce avant l'armoire, des PV réduits pour les petites pièces, les prix de
   pose, la réparation toute seule trop rapide, l'entretien au même taux pour une petite et une grande base.
5. **Le reste vient de tes choix : on les garde.** Ordre conseillé : les chiffres avant la remise à zéro du 24/12, puis les six
   pièces et le marteau qui tourne ; le début sans armoire et l'entretien par paliers après l'ouverture.

## 2. Liste 1 : logique et réglages à rapprocher de Rust

Du plus utile au moins utile pour un joueur de Rust.

| N° | Ce qu'on change | Dans Rust | Chez nous aujourd'hui | Proposé | Taille | Risque |
|---|---|---|---|---|---|---|
| 1.1 | **Tourner une pièce posée** | au marteau, 10 min après la pose ([Devblog 66](https://rust.facepunch.com/news/devblog-66)) ; les escaliers aussi depuis [novembre 2026](https://rust.facepunch.com/news/printed_and_polished) | impossible : on démolit et on repaie (`C2SHammer:22-27`) | un choix « Tourner » dans la roue du marteau, pendant les mêmes 10 min | M | moyen |
| 1.2 | **Construire avant l'armoire** | aucune limite trouvée ([armoire](https://wiki.facepunch.com/rust/the_tool_cupboard)) ; les brindilles se cassent à la main ([mur en brindilles](https://wiki.rustclash.com/building/twig-wall)) | une seule pièce (`crac-building.toml:7`, `StructureService:373-378`) ; brindilles incassables à la main (`StructureService:1134`, `crac-server.toml:292`) | 15 pièces ; tant qu'il n'y a pas d'armoire, les brindilles se cassent à la main | M | moyen |
| 1.3 | **Mêmes PV pour toutes les pièces** | toutes les pièces d'une matière ont les mêmes PV ([escalier](https://wiki.rustclash.com/building/stone-u-shaped-stairs), [rampe](https://wiki.rustclash.com/building/stone-ramp), [fenêtre](https://wiki.rustclash.com/building/armored-window)) | demi-mur, escalier et rampe à 50 %, fenêtre à 80 % (`crac-building.toml:73-83`) | 100 % partout ; les portes restent à 60 % | S | faible |
| 1.4 | **Barreaux et vitre** | barreaux de bois ou de métal, vitre renforcée ([barreaux](https://wiki.rustclash.com/item/metal-window-bars), [vitre](https://wiki.rustclash.com/item/reinforced-glass-window)) | déjà codés, mais aucun moyen d'en obtenir (`ModItems:27-28`) | en vente chez le Bâtisseur ou à fabriquer ; les balles passent entre les barreaux | S | faible |
| 1.5 | **Prix de pose** | plancher et rampe : moitié d'un mur ; plancher triangle : un quart ; demi-mur et escalier : comme un mur ([mur](https://rusthelp.com/building/twig-wall), [plancher](https://rusthelp.com/building/twig-floor), [triangle](https://rusthelp.com/building/twig-floor-triangle), [demi-mur](https://rusthelp.com/building/twig-wall-half)) | plancher et rampe : comme un mur ; plancher triangle et demi-mur : moitié ; escalier : une fois et demie (`crac-building.toml:93-106`) | les proportions de Rust | S | faible |
| 1.6 | **Solidité** | elle se multiplie : environ × 0,86 par mur empilé, chute sous 5 %, chiffres non officiels ([guide de 2016](https://steamcommunity.com/sharedfiles/filedetails/?id=720344213), [réglage cité](https://umod.org/community/rust/4943-disabling-structure-stability)) | −5 par mur, −35 par plancher dans le vide, pose refusée sous 10 % (`crac-building.toml:13-19`) | le pourcentage affiché avant la pose (S), puis la règle de Rust (M) | S, puis M | faible |
| 1.7 | **Réparation toute seule** | à la vitesse de l'usure ([réglages](https://help.gtxgaming.co.uk/en/article/how-to-adjust-decay-on-your-rust-server-xmh7hb)), soit 1,4 à 2,8 PV par minute (calculé) | 15 PV par minute (`crac-server.toml:263`) | 2 PV par minute | S | faible |
| 1.8 | **Entretien par paliers** | 10, 15, 20 puis 33 % du prix selon la taille de la base ([réglages](https://help.gtxgaming.co.uk/en/article/how-to-adjust-decay-on-your-rust-server-xmh7hb), [calcul](https://www.corrosionhour.com/rust-decay-upkeep-variable/)) | 10 % pour toutes (`ClaimUpkeep:45`) | les quatre paliers, après l'ouverture | M | moyen |
| 1.9 | **C4 par mur** (facultatif) | 1, 2, 4 et 8 ([bois](https://rusthelp.com/building/wood-wall), [pierre](https://rusthelp.com/building/stone-wall), [métal](https://rusthelp.com/building/metal-wall), [blindé](https://rusthelp.com/building/armored-wall)) | 1, 2, 4 et 7 (`crac-server.toml:143`) | 285 dégâts au lieu de 300 | S | faible |

### Le détail

**1.1 Tourner une pièce posée.** C'est le geste qui manque le plus : une porte qui s'ouvre du mauvais côté se démolit et se
repaie. Risque : la pièce change de forme au milieu de la base, il faut refaire les mêmes contrôles qu'à la pose ; serveur et
jeu des joueurs à mettre à jour ensemble. Fiche 1.

**1.2 Construire avant l'armoire.** Les deux moitiés vont ensemble. Avec les 15 pièces seules, un inconnu remplit un terrain de
brindilles que rien ne casse avant l'usure (elle commence après 30 min, `crac-server.toml:236-240`). Avec la casse seule,
n'importe qui efface la première fondation d'un nouveau. **Pas pour le soir de l'ouverture** : l'audit du 23/12 conseille déjà de
ne rien changer là-dessus tout de suite (`p5_bases_regles.md:132-137`). La vraie règle de Rust va plus loin : les brindilles d'une
base **avec** armoire se cassent aussi à la main. Elle corrige le défaut noté par cet audit (un mur de brindilles arrête un C4
comme un mur en bois) : question 6. Fiche 2.

**1.3 Mêmes PV partout.** Un demi-mur en pierre tient 2 C4 au lieu d'un, un escalier en tôle 4 au lieu de 2. Les portes restent
à 60 % : dans Rust aussi, la porte est moins solide que le mur. **À faire avant la remise à zéro** : chaque pièce garde les PV
du jour de sa pose (`Piece:36`), une base déjà posée ne change qu'en améliorant ses pièces.

**1.4 Barreaux et vitre.** Tout existe : on les pose d'un clic droit dans une fenêtre (`StructureService:1184-1211`), le marteau
les rend (`StructureService:1105-1129`). Il manque la vente ou la recette : `outils/marchands.py` ou `outils/crafts.py`, et la
rareté dans `outils/loot_armes.py`. Aujourd'hui les barreaux arrêtent aussi les balles, comme la vitre (`Occupant:57-65`) : à
changer en même temps pour les barreaux seulement (l'audit des balles le conseille déjà, `p1_balles.md:151-152`). Où : dans
`StructureBlock:183-188`, quand c'est une balle de TaCZ qui demande la forme, donner une forme sans les barreaux, gardée en mémoire
comme les autres (`StructureBlockEntity:112-133`). C4, charges et grenades continuent de les toucher.

**1.5 Prix de pose.** La première base de 14 pièces coûte 203 brindilles au lieu de 225 ; le kit du tutoriel suit tout seul
(`Tutoriel:1295-1321`).

**1.6 Solidité.** L'effet réel est faible : 19 étages au lieu de 18 au mieux, et la zone de l'armoire arrête bien avant (5 à 8
étages, `crac-server.toml:35-44`). C'est surtout ce que le joueur lit : 100, 86, 74, 64, 55 % au lieu de 100, 95, 90, 85, 80 %.
Aucune base posée ne tomberait (calcul fait pour tous les cas). Le plus utile est de montrer le pourcentage **avant** de poser.
Fiche 2.

**1.7 Réparation toute seule.** À 15 PV par minute, un mur en pierre à moitié cassé redevient neuf en 17 minutes sans rien
faire ; à 2 PV, en 2 heures : le marteau redevient utile après un raid. L'audit du 23/12 écrit que Rust n'a pas de réparation
automatique (`p5_bases_regles.md:105`) : elle existe, mais à la vitesse de l'usure.

**1.8 Entretien par paliers.** Les petites bases ne paient rien de plus, les grandes bien davantage (tableau dans la fiche 3).
À annoncer aux joueurs, donc pas le premier soir.

**1.9 C4 à 285.** On obtient exactement 1, 2, 4 et 8. Il faut alors passer les portes à 55 % pour garder 1, 1, 2 et 4 C4. Effet de
bord : le coffre-fort et la table d'armurier (600 PV, `crac-placable-hp.txt:11-12`) demanderaient 3 C4 au lieu de 2 ; les mettre à
570 l'évite.

### Les valeurs exactes à changer

| Fichier et ligne | Réglage | Aujourd'hui | Proposé | Même valeur par défaut dans le code |
|---|---|---|---|---|
| `crac-building.toml:73` | `half_wall`, PV du demi-mur | 0.5 | **1.0** | `BuildConfig:78` |
| `crac-building.toml:79` | `window`, PV de la fenêtre | 0.8 | **1.0** | `BuildConfig:80` |
| `crac-building.toml:81` | `l_stairs`, PV de l'escalier en L | 0.5 | **1.0** | `BuildConfig:78` |
| `crac-building.toml:83` | `ramp`, PV de la rampe | 0.5 | **1.0** | `BuildConfig:78` |
| `crac-building.toml:95` | `floor`, brindilles d'un plancher | 16 | **8** | `BuildConfig:93-98` |
| `crac-building.toml:96` | `triangle_floor`, brindilles d'un plancher triangle | 8 | **4** | `BuildConfig:93-98` |
| `crac-building.toml:100` | `half_wall`, brindilles d'un demi-mur | 8 | **16** | `BuildConfig:93-98` |
| `crac-building.toml:104` | `l_stairs`, brindilles d'un escalier en L | 24 | **16** | `BuildConfig:93-98` |
| `crac-building.toml:105` | `ramp`, brindilles d'une rampe | 16 | **8** | `BuildConfig:93-98` |
| `crac-server.toml:263` | `repairHpPerMinute`, réparation toute seule, PV par minute | 15 | **2** | `Config:391` |
| `crac-server.toml:143` (facultatif) | `damage`, dégâts d'un C4 | 300 | **285** | `Config:264` |
| `crac-building.toml:75` et `crac-building.toml:77` (facultatif, avec le C4) | `doorway` et `double_doorway`, PV des portes | 0.6 | **0.55** | `BuildConfig:79` |

**Les six pièces en cours d'ajout**, pour qu'elles partent tout de suite avec les valeurs de Rust :

| Pièce | PV lus dans le travail en cours | Proposé | Brindilles lues | Proposé | Pourquoi |
|---|---|---|---|---|---|
| `u_stairs`, `spiral_stairs` | 0.5 | **1.0** | 24 | **16** | dans Rust, un escalier a les PV et le prix d'un mur |
| `wall_frame` | 0.6 | **1.0** | 12 | **8** | mêmes PV que le mur ([cadre en métal : 1 000](https://wiki.rustclash.com/building/metal-wall-frame)), moitié du prix |
| `garage_door` | 0.8 | **0.6** | 16 | 16 | 600 PV en tôle, donc 2 C4 comme Rust ; à 0.8 il en faut 3 |
| `low_wall` | 0.5 | **1.0** | 8 | 8 | mêmes PV que le mur, moitié du prix |
| `floor_hatch` | 0.6 | 0.6 | 16 | 16 | 1, 1, 2 et 4 C4 ; Rust : 1 pour la trappe simple |

Ces fichiers sont remis à chaque mise en ligne et lus au démarrage : il faut une mise en ligne **et** un redémarrage.

## 3. Liste 2 : pièces et objets qui manquent

Du plus utile au moins utile. Toutes changent l'aspect du jeu : **rendu à valider par le propriétaire avant la mise en ligne**,
avec le jeu de textures retenu. « Faite » : codée et essayée dans le vrai jeu le 23/12 au soir, pas encore en ligne.

| N° | Pièce | Ce que ça apporte en jeu | État le 23/12 | Taille | Risque | Fiche |
|---|---|---|---|---|---|---|
| 2.1 | **Porte de garage** ([Rust](https://rusthelp.com/items/garage-door)) et **cadre de mur** ([Rust](https://rusthelp.com/building/stone-wall-frame)) | une ouverture de 2,4 blocs ; la porte monte au lieu de tourner, donc rien ne gêne devant : c'est la porte des salles de coffres | **faite, à valider** | M | moyen | 4 |
| 2.2 | **Trappe à échelle** ([Rust](https://rusthelp.com/items/ladder-hatch)) | monter d'un étage sans perdre une case pour l'escalier ; une porte de plus à casser entre deux étages | carrée : **faite, à valider** ; triangle : pas commencée | L | moyen | 5 |
| 2.3 | **Escalier en U** ([Rust](https://rusthelp.com/building/stone-block-stair-ushape)) | on ressort au-dessus de l'entrée : plus facile à placer dans une petite base | **faite, à valider** | S | faible | 6 |
| 2.4 | **Escalier en colimaçon carré** ([Rust](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know)) | un étage dans une seule case, en tournant autour d'un poteau | **faite, à valider** | M | faible | 6 |
| 2.5 | **Muret** ([Rust](https://rusthelp.com/building/twig-wall-low)) | tirer par-dessus, border une terrasse | **faite, à valider** | S | faible | 6 |
| 2.6 | **Marches de fondation** ([Rust](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know)) | entrer dans une base posée haut ; notre rampe d'un demi-étage le fait déjà | pas commencé | M | faible | 6 |
| 2.7 | **Murs extérieurs hauts et portail** ([mur](https://wiki.rustclash.com/item/high-external-stone-wall), [portail](https://wiki.rustclash.com/item/high-external-stone-gate)) | une cour devant la base, qui éloigne les raids des portes | pas commencé | L | élevé | non |
| 2.8 | **Volets** ([Rust](https://wiki.rustclash.com/item/wood-shutters)) ou **meurtrière** ([Rust](https://wiki.rustclash.com/item/metal-horizontal-embrasure)) | tirer à couvert depuis une fenêtre | pas commencé | M | moyen | non |
| 2.9 | **Apparences des matières** ([Rust](https://rust.facepunch.com/skins)) | plusieurs styles de bois, de pierre, de métal | pas commencé | L | moyen | non |

### Ce qui existe déjà dans le code pour les faire

| N° | Déjà là | Ce qu'il faut en plus |
|---|---|---|
| 2.1 | la famille des murs : appuis (`Supports:38-48`), accroche (`Sockets:438-455`), conflits (`Conflicts:74-113`), trou réglable (`PieceSolids:274-308`, `PieceMeshes:660-756`) ; toute la vie d'une porte dès que `hasDoor()` dit oui (`PieceKind:137-139`) : ouvrir (`StructureService:1163-1183`), droits (`StructureService:1241-1247`), quelqu'un dans le passage (`StructureService:1303-1311`) | deux pièces dans `PieceKind`, un rideau sans battant, le dessin, deux icônes ; et relire les endroits qui prennent tout mur sans porte pour un mur plein (fiche 4) |
| 2.2 | la famille des sols : appuis (`Supports:49-72`), accroche (`Sockets:399-435`), conflits (`Conflicts:48-57`) ; l'état « ouvert » (`Piece:16`) ; une échelle qu'on grimpe déjà (`EchelleBlock:131`) | un sens pour un plancher (`PieceKey:51-53`, `PieceKey:62-66`), le trou et le battant, la colonne de l'échelle réservée dessous, la montée dans un bloc de construction |
| 2.3 | l'escalier en L entier : forme (`PieceSolids:329-346`), appuis (`Supports:73-86`), sens et sortie (`Sockets:692-723`, `Sockets:729-736`) | la forme, le dessin, la sortie du bon côté |
| 2.4 | l'escalier en L ; une pièce d'un demi-étage existe déjà, la demi-rampe (`PieceKey:211-219`) | la forme en éventail et le poteau |
| 2.5 | le demi-mur : `PieceKind:12`, `PieceSolids:282`, `Conflicts:48-57` | un mur de 16 px qui ne porte rien |
| 2.6 | la case d'à côté (`Topology:21-25`), les hauteurs de marche (`PieceSolids:50-56`) | une accroche vers l'extérieur d'une fondation |
| 2.7 | la barricade : objet posé, 150 PV, durée de vie (`BarricadeEntity:29`, `BarricadeEntity:46-47`) ; les PV des objets posés (`crac-placable-hp.txt:6-12`) | presque tout |
| 2.8 | la place d'un objet dans la fenêtre (`Piece:22-26`), sa pose et son retrait (`StructureService:1184-1211`, `StructureService:1105-1129`) | l'objet, son dessin, sa forme ; il ne reste qu'une valeur libre, donc l'un **ou** l'autre |
| 2.9 | une texture par matière (`Tier:5-9`) | un choix gardé par pièce, les textures, la mémoire vidéo |

### Ce que toute pièce nouvelle doit toucher

« Écrit » : vu dans le travail en cours pour les six pièces, le 23/12 à 19 h 27 (heure universelle). Pas essayé.

| | Où | Pour les six pièces en cours |
|---|---|---|
| 1 | `PieceKind` : **à la fin de la liste**, jamais au milieu, car les numéros d'ordre sont gardés dans les blocs et les paquets (`PieceKind:18-23`) ; hauteurs (`PieceKind:149-155`, `PieceKind:161-166`). 32 pièces au plus (5 bits, `Occupant:77-91`) : 14 avant elles, 20 avec | écrit |
| 2 | `PieceKey` : centre (`PieceKey:234-249`), sens (`PieceKey:36-80`) | écrit |
| 3 | `PieceSolids` : forme (`PieceSolids:215-235`) et place réservée (`PieceSolids:95-112`) | écrit |
| 4 | `Conflicts:48-65`, `Supports:34-89`, `Topology:32-110` : ce qu'elle gêne, ce qui la tient, ce qu'elle tient | écrit |
| 5 | `Sockets:344-357` : où le fantôme s'accroche ; `PlanState:96-138` : la phrase sur le sens | écrit |
| 6 | Dessin : `PieceMeshes:61-71`, `TwigMeshes:64-110` (brindilles), `PieceBakery:172-184`. Viser 150 faces au plus par pièce | écrit ; nombre de faces à mesurer |
| 7 | Réglages : `BuildConfig:76-84` et `BuildConfig:92-100`, puis trois lignes dans `crac-building.toml` (PV, prix de pose, prix d'amélioration) | écrit, **mais valeurs à rapprocher de Rust** (tableau à la fin de la partie 2) |
| 8 | Textes `piece.crac.<id>` en français, anglais et russe | écrit |
| 9 | Icône de la roue (`textures/gui/pieces/<id>.png`) et dessin du plan en main (`textures/item/plan/schematic/<id>.png`) dans `modules/bases/src/client/resources/assets/crac/` | écrit |
| 10 | `NetworkHandler:35-40` : numéro de protocole + 1, une fois par lot : serveur et joueurs changent ensemble | **à faire** : toujours 32 |
| 11 | La roue du plan (`PlanRadialScreen:23`) prend toute seule les pièces nouvelles : 11 avant, 17 avec les six, soit 30 px par case pour des icônes de 21 px | rendu à valider |
| 12 | Un essai par pièce dans `modules/bases/src/essais` | **à faire** |

Identifiants, **figés dès la première mise en ligne** : `u_stairs`, `wall_frame`, `garage_door`, `low_wall`, `spiral_stairs`, `floor_hatch`
(choisis par le travail en cours) ; plus tard `triangle_floor_hatch` et `foundation_steps`. Une fois des pièces nouvelles posées,
ne plus revenir à un ancien jar : il ne saurait pas les lire.

### Les trois qui n'ont pas de fiche

**2.7 Murs extérieurs hauts et portail (L, pas maintenant).** Aspect : pieux de bois ou panneau de pierre, environ deux étages
de haut, 3 blocs de long. Accroche : sur le terrain, dans la zone de sa base, bout à bout. Collision : plaque pleine ; le portail
s'ouvre comme une double porte. PV : 500 comme Rust ; entretien : 20 % du prix, la règle de Rust depuis [août 2026](https://rust.facepunch.com/news/power-trip).
À coder : un objet posé nouveau (sur le modèle de la barricade), ses PV, son portail, son entretien, l'aperçu, et une exception à
la règle « les objets se posent seulement sur un sol de sa base » (`BuildEventHandler:211-266`, ton choix du 11/11). Risque
élevé : terrain en pente, murs partout sur la carte, images par seconde.

**2.8 Volets ou meurtrière (M).** Aspect : deux volets de bois, ou une plaque de métal fendue. Accroche : clic droit dans une
fenêtre, comme les barreaux. Collision : volets fermés = plaque pleine, ouverts = rien ; meurtrière = plaque avec une fente de 4 px.
PV : ceux de la fenêtre. Prix : à fixer avec les barreaux. À coder : `ModItems:27-28`, `Piece:22-26`, `PieceSolids:295-304`,
`PieceMeshes:718-726`, `StructureService:1184-1211`, `HammerRadialScreen:184-192`.

**2.9 Apparences (L, après les textures).** Un style par pièce choisi au marteau, comme Rust. À faire seulement quand le nouveau jeu
de textures sera choisi (proposé dans `maquettes/bases_v4/`). À mesurer avant : mémoire vidéo et images par seconde.

## 4. Liste 3 : différences voulues, et questions pour toi

### Tes choix, gardés

| Ton choix | Date | Où | Par rapport à Rust |
|---|---|---|---|
| Toits retirés | 26/10 | `PieceKind:121-130` | s'écarte : Rust a deux toits |
| Rampe triangle retirée | 28/10 | `PieceKind:125-130` | pareil : elle n'existe pas dans Rust |
| Fondations en marches | 06/11 | `PieceKind:56-63` | pareil |
| Première fondation par quarts de tour | 18/10 | `PlacementRules:59-95` | s'écarte : tournée librement dans Rust |
| Même prix d'amélioration pour toutes les pièces | 19/10 | `BuildConfig:108-111` | s'écarte : question 2 |
| Une seule armoire par clan | 21/10 | `ClaimBlockHandler:195-197`, `BasesClans:28-37` | s'écarte : une par bâtiment, sans limite |
| Droits du clan, ni clé ni code | | `ClanAccess:20-38` | s'écarte |
| Portes d'un triangle : une seule ouverte à la fois (sas) | 20/10 | `StructureService:1249-1273` | s'écarte, en mieux |
| Zones interdites à la construction | 21/10 | `ZonesConstruction:20-28` | proche : les lieux de la carte |
| Cœur de clan | 22/10 | `ModBlocks:32-36` | n'existe pas dans Rust |
| Brindilles sans entretien | 24/10 | `ClaimUpkeep:26-28` | s'écarte |
| Ni sac de couchage ni lit | 25/10 | `Reapparition:20-29` | s'écarte |
| Usure de 13 h pour toutes les matières | 03/11 | `PenteUsure:3-7` | s'écarte : question 3 |
| Démolir une base par ses bouts | 03/11 | `StructureService:1031-1083` | s'écarte |
| Objets posés seulement sur un sol de sa base | 11/11 | `BuildEventHandler:219-261` | s'écarte |
| Armoire détruite : 24 h réservées à son clan | 15/11 | `ArmoiresPerdues:44-60` | proche du mode Softcore |
| Raids à toute heure | 15/11 | `purge.json:3` | pareil |
| Les explosifs ne cassent aucun bloc de la carte | 23/11 | `crac-server.toml:188-190` | même effet |
| 5 min sans construire pendant un raid | | `crac-server.toml:125-135` | n'existe pas dans Rust (plugins) |

### Questions

1. **PV** : un demi-mur, un escalier, une rampe et une fenêtre aussi solides qu'un mur, comme dans Rust ?
   *Conseil : oui, avant la remise à zéro.*
2. **Prix d'amélioration** : moins cher pour une petite pièce, comme Rust ? Tu avais choisi le même prix partout.
   *Conseil : garder ton choix pour l'ouverture.*
3. **Usure sans entretien** : 13 h pour tout, ou comme Rust (bois 3 h, pierre 5 h, tôle 8 h, blindé 12 h) ?
   *Conseil : garder 13 h pour l'ouverture, en reparler après.*
4. **Entretien** : plus cher pour les grandes bases, comme Rust ? *Conseil : oui, une ou deux semaines après l'ouverture.*
5. **Réparation toute seule** : 2 PV par minute au lieu de 15 ? *Conseil : oui.*
6. **Début** : 15 pièces avant l'armoire, et des brindilles que l'on casse à la main tant qu'il n'y a pas d'armoire ? Puis, plus
   tard, dans toutes les bases ? *Conseil : oui, la première étape après l'ouverture, la seconde quelques semaines après.*
7. **Six pièces nouvelles** (escalier en U, colimaçon, porte de garage, cadre de mur, muret, trappe) : tes rendus à valider. Elles
   sortent ensemble ? *Conseil : oui, puis la trappe triangle ; les marches en dernier.*
8. **Charge explosive** : elle vaut une roquette de Rust (4 par mur en pierre), pas une sacoche (10). On garde ? *Conseil : oui.*
9. **Barreaux et vitre** : en vente chez le Bâtisseur (300 et 500 hérals pour commencer), et les balles passent entre les
   barreaux ? *Conseil : oui aux deux.*
10. **Murs extérieurs hauts et portail** ? *Conseil : pas maintenant.*
11. **C4 à 285** pour avoir 1, 2, 4 et 8 ? *Conseil : comme tu veux, la différence est petite.*
12. **5 min sans construire pendant un raid** : Rust ne l'a pas. On garde ? *Conseil : oui.*
13. **Tirer depuis l'échelle d'une trappe** : possible aujourd'hui, alors que c'est interdit depuis l'échelle de raid (ta demande du
    03/11). Même règle partout ? *Conseil : oui, une petite modification prête à poser.*

## 5. À ne pas faire, et les limites de Minecraft

| Idée | Pourquoi non |
|---|---|
| Remettre les toits | ton choix du 26/10 |
| Serrures à clé ou à code | les droits du clan font mieux : un membre exclu perd l'accès tout de suite |
| Portes vendues à part, à poser dans un encadrement | toutes les portes déjà posées sont des pièces complètes : tout serait à refaire |
| Côté faible, pioche, feu, bélier | chez nous seuls le C4 et la charge abîment une base (`crac-server.toml:287-292`) |
| Tourelles, pièges, électricité | elles tireraient avec le système d'armes, contre joueurs et zombies : un chantier à part, avec un vrai coût par joueur connecté |
| Plusieurs armoires par clan | ton choix du 21/10 |
| Taxe de groupe | 8 joueurs au plus par clan : elle ferait 8 % au plus |
| Colimaçon triangle | le passage serait à peine plus large que le joueur |
| Pièces de bateau | sans objet ici |

**Ce que Minecraft ne permet pas, ou coûte trop**
- Les collisions sont des boîtes droites : un mur en biais y est un escalier de dents d'un pixel. Depuis le 24/12, on ne les sent
  plus : le pas du joueur est calculé contre le vrai bord droit (`GlisseBiais`), puis rejoué par Minecraft. On longe un mur en
  biais exactement comme un mur droit (mesuré dans le vrai jeu : 2,47 blocs en 14 ticks au lieu de 0,2 à 1,5 selon le sens), et
  on suit accroupi le bord d'une fondation en biais. Les balles et la visée gardent les dents (1,4 px au plus).
- Reste droit sur la grille : coffres, armoire, échelle de raid (refusée sur un mur en biais).
- Le joueur fait 0,6 bloc de large et monte 0,6 bloc sans sauter : d'où des marches de 6 px et des passages de 12 px au moins.
- Coffres et armoire restent alignés sur les blocs : ils ne se tournent pas librement comme dans Rust.
- Une pièce est dessinée avec le terrain, ce qui garde de bonnes images par seconde. En échange, une porte passe d'un coup de
  fermée à ouverte : pas de battant qui tourne ni de porte de garage qui monte en douceur.
- Chaque face compte : environ 126 faces par pièce carrée et 235 par pièce triangle dans une grosse base
  (`p6_bases_fluidite.md:48`), avec une mémoire de 500 000 faces au plus (`PieceBakery:53`).

## 6. Six fiches techniques

Ordre conseillé : les réglages de la fiche 3 avant la remise à zéro ; puis les six pièces en cours (fiches 4, 5 et 6) et la fiche 1,
dans la même mise en ligne ; enfin la fiche 2 et les paliers de la fiche 3. Rien sur `main` pendant la soirée d'ouverture
(`LISEZMOI.md`, partie « Ordre conseillé »).

### Fiche 1 : tourner une pièce posée, au marteau (1.1, taille M)

**Ce que voit le joueur.** La roue du marteau a un choix « Tourner », avec le même compte à rebours que « Démolir ». Un clic, et la
pièce prend le sens suivant qui passe. Sinon le jeu dit pourquoi, comme Rust le fait depuis novembre 2026.

**Règles**
- Pièces : porte, double porte, escaliers (miroir compris), rampe (elle garde sa hauteur) et trappe à échelle. Pas les fondations,
  planchers, murs, demi-murs, fenêtres, murets, cadres et portes de garage : leurs deux faces sont pareilles, rien ne se verrait.
- Mêmes droits, même portée et mêmes 10 min que « Démolir » (`StructureService:993-1008`). Refusé en combat, et pendant un raid
  comme une amélioration (`StructureService:951-954`).
- Refusé si quelqu'un est dans la nouvelle forme, ou si un explosif est collé à la pièce (sinon on esquive un C4 dont la mèche
  brûle).
- Gratuit.

**À coder**
1. `C2SHammer:22-27` : `TOURNER = 4`. `C2SHammerTraitement:36` : la borne ; `C2SHammerTraitement:61-66` : l'appel ;
   `C2SHammerTraitement:70-71` : la pièce tournée change de numéro, donc répondre « partie » pour l'ancien, puis la fiche de la
   nouvelle (`Outcome.piece()`).
2. `StructureService.tourner(level, player, p)` : les refus ci-dessus, puis les sens dans l'ordre de la touche R. Portes, escaliers
   et trappe : `(rot + i) % kind.rotations`. Rampe : `(rot & 4) | ((rot + i) & 3)`. Le premier accepté gagne ; aucun : « Pas la
   place de tourner ».
3. `StructureService.remplacer(level, p, cle)`, sur le modèle de `StructureService:587-594` et `StructureService:461-477` :
   - `index.removeWithBlocks(p)`, puis `PlacementRules.check` avec la nouvelle clé, `worldProblem`, `privilegeProblem` et les zones
     interdites (`StructureService:402-428`) ; sans la limite de pièces sans armoire, puisque leur nombre ne change pas ;
   - refus : `index.addWithBlocks(p)`, rien n'a changé ;
   - accord : une nouvelle `Piece` avec un **nouveau numéro** (`StructureStore:310`), le même bâtiment, la même matière, les mêmes
     PV, propriétaire et dates (`Piece:35-42`), porte fermée. Puis `addWithBlocks`, `Variants.of`, `setDirty`, `writeBlocks` de la
     nouvelle **avant** `eraseBlocks` de l'ancienne (pas de clignotement), `updateVariantsAround` pour les deux.
   - Le nouveau numéro est obligatoire : le jeu du joueur garde la forme d'une pièce qu'il connaît déjà (`ClientMirror:63-75`).
4. `HammerRadialScreen:29-54` : `TOURNER = -4`, ajouté tant que la pièce se démolit et que son sens se voit ; dessin
   (`HammerRadialScreen:153-200`), centre (`HammerRadialScreen:203-231`), clic (`HammerRadialScreen:234-245`).
5. `NetworkHandler:35-40` : protocole + 1.

**Données et bases existantes.** Rien de nouveau dans les sauvegardes. Une pièce déjà posée se tourne aussi pendant les 10 min qui
suivent une amélioration.

**Textes.** `crac.hammer.tourner`, `crac.build.tourner_place` (français, anglais, russe) ; une flèche ronde dans la roue.

**Essais.** Automatiques : une porte tournée quatre fois revient à son départ ; un refus ne change ni blocs, ni PV, ni numéro ; mêmes
blocs qu'une pose neuve ; refus après 10 min, en combat, en raid, par un étranger, avec un C4 collé. En jeu : porte vue de dedans et
de dehors, quelqu'un dans le passage, escalier entre deux murs, reconnexion.

### Fiche 2 : le début sans armoire, et la solidité (1.2 et 1.6, taille M)

**A. Quinze pièces avant l'armoire, brindilles cassables (M, après l'ouverture)**

*Ce que voit le joueur.* Il monte un petit abri (deux fondations, six murs dont une porte, deux planchers : 10 pièces) avant
d'acheter l'armoire. Tant qu'il n'y en a pas, un voisin peut casser ses murs en brindilles en 4 coups.

*Règles.* 15 pièces au plus par bâtiment sans armoire. Dans la zone d'un autre, rien ne change : refusé
(`StructureService:342-344`). Sans armoire, l'usure commence après 30 min puis va vite, 10 PV par minute : c'est déjà en place
(`crac-server.toml:236-240`). Un coup enlève 3 PV sur 10 (`crac-building.toml:37-45`). Comme dans Rust, un attaquant pourra monter une
petite tour à côté d'une base, hors de sa zone.

*À coder*
1. `crac-building.toml:7` et `BuildConfig:45-47` : 1 devient 15.
2. `StructureService:1134` : laisser passer le coup quand le bâtiment n'a jamais eu d'armoire, avec le test déjà écrit pour les
   pièces d'inconnus (`StructureService:264-268` : `ownerGroup == null` et pas d'armoire). Une base dont l'armoire vient de sauter
   n'est donc pas concernée. La protection des nouveaux reste faite dans `damage` (`StructureService:907-910`).
3. Rien d'autre à changer pour poser son armoire près de l'abri d'un inconnu : `ClaimManager:229` lit déjà le même réglage.
4. Texte `crac.build.claim_first` à réécrire (« Pose ton armoire à outils pour continuer : 15 pièces au plus sans elle »), et la
   phrase de Varga à relire.

*Étape suivante, si tu dis oui à la question 6* : la même casse à la main dans toutes les bases, sauf celles des nouveaux encore
protégés.

*Essais.* 15 pièces acceptées, 16e refusée ; 4 coups cassent un mur sans armoire, 0 dégât avec ; l'abri d'un inconnu n'empêche pas une
armoire ; `ProtectionGameTests:608-640` relu.

**B. Le pourcentage avant de poser (S)**

`PlanController:294` calcule déjà la solidité de la pièce visée (`Plan.stability`, `PlacementRules:101`) : la garder dans l'état du
fantôme (`PlanController:325`) et l'écrire dans la carte sous le viseur (`BuildHud:133-181`), avec le texte `crac.hud.stability` et les
couleurs du marteau (`BuildHud:305-309`). Rien à garder, rien à envoyer. Rust l'affiche au marteau ; avant la
pose, pas trouvé.

**C. La règle de Rust (M)**

*Règle.* Une fondation vaut 100 %. Ce qui est posé directement dessus garde sa valeur. Un étage de plus : × 0,86. Un plancher dans le
vide : × 0,35. Pose refusée et chute sous 5 %.

| Étages empilés | 0 | 1 | 2 | 3 | 4 | 5 | 6 | Hauteur maximale |
|---|---|---|---|---|---|---|---|---|
| Aujourd'hui | 100 | 95 | 90 | 85 | 80 | 75 | 70 | 18 (11 avec un plancher dans le vide, 4 avec deux) |
| Règle de Rust | 100 | 86 | 74 | 64 | 55 | 47 | 40 | 19 (12 et 5) |

*À coder*
1. `Stability:20-35` : des facteurs au lieu de pertes ; `Stability:41-50`, `Stability:56-89` et `Stability:96-111` : multiplier, en
   centièmes de pour cent (0 à 10 000) pour ne pas perdre en arrondis. Le calcul « du meilleur chemin » marche pareil : un facteur
   est toujours plus petit que 1.
2. `Piece:55` : garder la valeur fine à côté du pourcentage affiché (`stability`, 1 % au moins tant que la pièce tient). Les deux
   sont recalculés, jamais sauvegardés.
3. Les endroits qui comparent à 0 ou à 100 : `PlacementRules:142`, `PlacementRules:183`, `Stability:106`,
   `StructureIntegrity:404`, `ClientMirror:80`.
4. Réglages : `BuildConfig:50-52`, `BuildConfig:134-136` et `crac-building.toml:13-19`.
5. Essais à adapter : `LatticeGameTests:243-263`, `BuildGameTests:161-178`, `BuildGameTests:470`.

*Bases existantes.* Aucune pièce ne tombe : tout ce qui tient aujourd'hui garde au moins 5,7 % avec la nouvelle règle (calculé pour
0 à 18 étages et 0 à 2 planchers dans le vide).

### Fiche 3 : les chiffres de Rust (1.3, 1.5, 1.7, 1.8, 1.9)

**A. Les réglages (S, avant la remise à zéro).** Le tableau de la partie 2, dans les deux fichiers de réglages **et** dans les valeurs
par défaut du code (les essais automatiques lisent celles-ci). Rien à migrer : la remise à zéro efface les bases. Sans remise à zéro,
les pièces posées garderaient leurs PV jusqu'à leur prochaine amélioration (`StructureService:965`).

**B. L'entretien par paliers (M, une ou deux semaines après l'ouverture)**

*Règle.* 15 premières pièces × 1, les 50 suivantes × 1,5, les 125 suivantes × 2, le reste × 3,33. Le coefficient moyen de la base
s'applique à chaque matière. Les brindilles ne comptent pas (ton choix).

| Pièces payantes | 15 | 50 | 100 | 190 | 300 | 500 | 800 |
|---|---|---|---|---|---|---|---|
| Objets par jour aujourd'hui | 15 | 50 | 100 | 190 | 300 | 500 | 800 |
| Avec les paliers | 15 | 68 | 160 | 340 | 707 | 1 373 | 2 373 |

*À coder*
1. `ClaimUpkeep:39-48` : additionner les pièces de toutes les matières, calculer le coefficient moyen, puis arrondir au-dessus :
   `needed[i] = ceil(counts[i] * res.perPiece() * coefficient)`.
2. `Config:113-114` et `crac-server.toml:96` : réserve de 2 000 à 10 000 par matière (800 pièces = 2 373 objets par jour). Les paliers
   eux-mêmes dans `[upkeep]`, avec « tout à 1 » par défaut, soit la règle d'aujourd'hui.
3. L'écran, le temps restant et le paiement lisent tous `needed` (`ClaimUpkeepMenu:35-40`, `ClaimUpkeepScreen:118-156`,
   `ClaimBlockEntity:249-268`, `ClaimUpkeep:64-86`) : rien à changer. Une ligne « Palier » dans l'écran est un plus.

*Bases existantes.* Le même stock dure moins longtemps au-dessus de 15 pièces : l'annoncer avant. *Essais :* 15 donne 15, 100 donne 160,
300 donne 707 ; le temps affiché correspond.

**C. L'usure par matière (M, seulement si tu dis oui à la question 3)**

| | Bois | Pierre | Tôle | Blindé |
|---|---|---|---|---|
| Durée sans entretien, comme Rust | 3 h | 5 h | 8 h | 12 h |
| Perte par heure au-dessus de 30 % de PV | 43,3 % | 26 % | 16,2 % | 10,8 % |
| Perte par heure en dessous | 21,7 % | 13 % | 8,1 % | 5,4 % |

À coder : une `PenteUsure` par matière dans `ClaimMaintenanceManager:251-252`, choisie à `ClaimMaintenanceManager:407`. Les objets
posés gardent la pente d'aujourd'hui (`ClaimMaintenanceManager:470`). Les valeurs par défaut restent 10, 30 et 5 partout.

### Fiche 4 : porte de garage et cadre de mur (2.1, taille M, en cours d'ajout)

**Ce que voit le joueur.** Un mur presque tout ouvert. Sans porte, c'est un grand passage. Avec, un clic droit et le rideau remonte
dans son caisson : rien ne bat ni devant ni derrière.

**Déjà écrit** (lu dans le travail en cours) : `wall_frame` et `garage_door` à la fin de `PieceKind` ; ouverture de 38 px sur 39,5
(2,4 blocs sur 2,5) ; rideau ouvert à 33 px, on passe dessous (2,06 blocs) ; aucun conflit d'ouverture avec les voisins ; mêmes
droits, même sas et même refus « quelqu'un dans le passage » que les autres portes ; son de métal.

**Par rapport à Rust.** Dans Rust, le cadre est une pièce et la porte un objet posé dedans. Ici ce sont deux pièces complètes, comme
toutes nos portes : garder. Une grille ou une vitrine à poser dans le cadre vide reste une option (taille L).

**À compléter ou à vérifier**
1. **Les valeurs** : porte de garage 0.6 et non 0.8, cadre 1.0 et 8 brindilles (tableau à la fin de la partie 2).
2. **Les coffres contre la porte de garage.** `Adosse:405` et `CoffreBlock:332` refusent tout objet qui dépasse dans la case d'une
   porte, « son battant ouvert passerait dans l'objet ». Le rideau n'a pas de battant : laisser poser (`hasDoor() && !isFrame()`), sinon
   la pièce perd son intérêt.
3. **Le cadre vide pris pour un mur plein.** Ces endroits demandent seulement « ce mur a-t-il une porte ? » : `Adosse:565`,
   `StructureService:617`, `TableArmurier:124`, `EchelleBlock:390`. Un coffre peut donc prendre la case du montant, le dos dans le
   vide, et cette moitié du montant disparaît. Refuser comme devant une porte (`hasDoor() || isFrame()`).
4. Le rideau est en métal même sur un cadre en brindilles : à montrer au propriétaire avec le rendu.
5. L'anti-triche voit la vraie forme des pièces (`StructuresCrac:24-34`) : un joueur derrière un cadre vide ne sera pas caché.
   Rien à faire, mais à regarder en jeu.

**Données et bases existantes.** L'état « ouvert » existe déjà (`Piece:16`) ; rien de nouveau n'est gardé et aucune base ne change.
**Interface.** Deux cases de plus dans la roue du plan, deux textes, deux icônes.

**Essais.** Automatiques : ouvrir et fermer ; refus de fermer sur quelqu'un ; refus d'un étranger ; un mur, un coffre et une autre porte
juste à côté ; un étage posé dessus ; 1, 1, 2 et 4 C4 ; pas de coffre dans la case du montant. En jeu : passer en courant, à deux, avec
un sac ; tirer à travers le cadre ; fermer sous le feu.

### Fiche 5 : trappe à échelle (2.2, taille L, carrée en cours d'ajout)

**Ce que voit le joueur.** Un plancher percé au milieu, fermé par un battant. Clic droit d'en haut ou d'en bas : le battant se lève, on
grimpe à une échelle d'un étage. La touche R tourne l'échelle.

**Déjà écrit** : `floor_hatch`, passage d'un bloc sur un bloc ; battant levé du côté opposé à l'échelle ; toute la colonne sous la
trappe est réservée, donc ni escalier ni plancher dedans ; rien ne se pose sur le battant ; deux trappes l'une sous l'autre font une
seule échelle ; ce n'est pas une porte de sas ; les murs s'appuient dessus comme sur un plancher.

**Par rapport à Rust.** Même usage, en une seule pièce au lieu d'un cadre de plancher et d'un objet. PV : 600 en tôle et 1 200 en blindé,
contre 250 et 1 000 dans Rust : un peu plus solide, on peut garder.

**À compléter ou à vérifier**
1. **L'échelle et l'anti-triche.** Il demande au jeu si le bloc aux pieds se grimpe (`MovementEnv:62-64`), et la trappe répond oui.
   Essayé le 23/12 avec du retard réseau : aucun retour en arrière à l'échelle, fausses alertes corrigées dans
   `StructureBlock.isLadder`. Rapport complet des essais : `AUDIT.md`.
2. **Les zombies.** Dans Minecraft, toute créature peut monter à une échelle qu'elle pousse. Fait le 23/12 : l'échelle d'une trappe
   ne sert qu'aux joueurs (`StructureBlock.isLadder`) ; à regarder en jeu.
3. **Le message de refus** quand un coffre ou l'armoire est au milieu de la pièce du dessous : dire ce qui gêne, comme Rust depuis
   [novembre 2026](https://rust.facepunch.com/news/printed_and_polished). Fait le 23/12, et aussi quand un coffre n'a pas la place.
4. **L'échelle de raid** ne doit pas s'accrocher au battant levé : `EchelleBlock:316` n'écarte que les murs avec porte.
5. **Se fermer sur quelqu'un** : refus quand il est dans le passage (`StructureService:1303-1311`), à vérifier pieds sur l'échelle.

**La trappe triangle (pas commencée).** `triangle_floor_hatch`, à la fin de `PieceKind` : `SURFACE`, `TRIANGLE`, 3 sens (le côté de
l'échelle). `PieceKey:62-66` ne donne un sens qu'aux rampes triangles : l'ouvrir à cette pièce. Le cercle dans un triangle de 48 px
fait 13,9 px de rayon : un trou de 16 × 14 px y tient, soit 12 px libres devant une échelle de 2 px, pour un joueur de 9,6 px. Serré :
à dessiner et à essayer avant de décider. Prix 12, PV 0.6.

**Données et bases existantes.** Le sens est gardé avec la pièce, comme pour les murs ; les planchers déjà posés gardent le sens 0.
**Interface.** Une case dans la roue, le texte « Échelle face à toi », une icône.

**Essais.** Automatiques : monter et descendre un étage ; aucun escalier, plancher ou coffre dans la colonne ; deux trappes
superposées ; mur posé dessus ; la fondation du dessous détruite. En jeu : monter en combat, tomber dans le trou, fermer sur un
joueur, tirer à travers le trou.

### Fiche 6 : escaliers, muret et marches (2.3 à 2.6)

**Escalier en U (S, en cours).** *Déjà écrit* : deux volées de 20,5 px, un palier de 16 px au fond, 8 marches de 6 px, la sortie
au-dessus de l'entrée, le miroir avec R. *Par rapport à Rust* : pareil. *À vérifier* : le plancher posé après, du côté de la sortie ; la
tête sous la seconde volée ; l'armure la plus large.

**Colimaçon carré (M, en cours).** *Déjà écrit* : huit marches en éventail autour d'un poteau, un étage entier, sortie au-dessus de
l'entrée. *Par rapport à Rust* : là-bas une pièce fait un demi-étage, il en faut deux. Une seule pièce est plus simple : garder. *À
vérifier* : monter sans s'arrêter, car les boîtes d'une marche en biais font de petites dents ; deux colimaçons l'un sur l'autre
(2,8 blocs de libre au-dessus de chaque marche).

**Muret (S, en cours).** *Déjà écrit* : 16 px de haut, rien ne repose dessus. *Par rapport à Rust* : pareil, un tiers de mur. *À
vérifier* : un joueur saute par-dessus (dans Rust aussi, connaissance du jeu) ; un plancher sur ce bord a besoin d'un autre appui.

**Marches de fondation (M, à faire en dernier, ou jamais).** Des sources disent que Rust les a retirées (partie 8), et notre rampe d'un
demi-étage fait déjà ce travail. Si tu les veux :
- `foundation_steps`, à la fin de `PieceKind` : `VOLUME`, `SQUARE`, 4 sens, hauteur d'un demi-étage ; quatre marches de 6 px contre la
  base, 22 px de profondeur ; prix 8, PV 1.0.
- Accroche (`Sockets:458-478`) : sur le bord libre d'une fondation ou d'un plancher visé, la case d'à côté (`Topology:21-25`), un
  demi-étage plus bas.
- Appui (`Supports:73-86`) : la fondation qu'elles touchent, à leur sommet. Elle tombe, elles tombent.
- Refus : terrain à plus d'un bloc dessous, case déjà prise. Pour agrandir la base de ce côté, il faut les démolir.

**Commun aux quatre.** Données : rien de nouveau, seulement de nouveaux numéros de pièce ; aucune base existante ne change. Interface :
une case dans la roue, un texte et une icône chacun. Essais automatiques : monter et descendre dans les huit sens ; pose refusée sous un
plancher trop bas ; chute quand l'appui casse ; un étage posé au-dessus de la sortie. En jeu : monter en courant, sac au dos, à deux,
en arme, et avec du retard réseau.

## 7. La comparaison complète, point par point

96 points, à la version `3aaf842f8` (avant les six pièces en cours d'ajout). « Ton choix » : une décision du propriétaire.
« Connaissance du jeu » : fait connu des joueurs, non retrouvé dans une page lue.

| Partie | Identiques | Proches | Différents | Absents |
|---|---|---|---|---|
| A. Les pièces du plan de construction (20) | 6 | 3 | 1 | 10 |
| B. Prix, PV, réparation (6) | 1 | 1 | 4 | 0 |
| C. Les gestes et les règles de pose (23) | 10 | 3 | 7 | 3 |
| D. L'armoire et l'entretien (17) | 1 | 6 | 9 | 1 |
| E. Portes, fenêtres, défense (17) | 0 | 5 | 1 | 11 |
| F. Dormir, ranger, se défendre (4) | 0 | 1 | 2 | 1 |
| G. Le raid (9) | 2 | 4 | 1 | 2 |
| **Total (96)** | **20** | **23** | **25** | **28** |

### A. Les pièces du plan de construction

| N° | Point | Rust | Chez nous | Écart | Proposition |
|---|---|---|---|---|---|
| A1 | Fondation carrée | 3 m de côté ([pièces](https://wiki.rustclash.com/group=building-blocks), [échelle](https://github.com/danheim/rust-base-builder)) | 3 blocs de côté, 1 bloc d'épaisseur (`PieceKind:5`, `PieceSolids:23`, `PieceSolids:28`) | identique | Rien |
| A2 | Fondation triangle | 3 m de côté, moitié prix de la carrée ([prix](https://rusthelp.com/building/stone-foundation-triangle)) | 3 blocs de côté, moitié prix (`PieceKind:6`, `crac-building.toml:94`) | identique | Rien |
| A3 | Marches de fondation | petit escalier contre la base, qui s'appuie sur une fondation ou un plancher ([Building 3.0](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know), [fiche](https://wiki.rustclash.com/building/twig-steps)) ; peut-être retirées depuis : partie 8 | n'existe pas (`PieceKind:5-23`) | **absent** | 2.6 |
| A4 | Plancher carré | 3 m, moitié prix d'un mur ([prix](https://rusthelp.com/building/stone-floor)) | 3 blocs, 3 px d'épaisseur (`PieceKind:7`, `PieceSolids:27`) ; prix : ligne B1 | identique | Rien |
| A5 | Plancher triangle | quart du prix d'un mur ([prix](https://rusthelp.com/building/stone-floor-triangle)) | même forme (`PieceKind:8`) ; prix : ligne B1 | identique | Rien |
| A6 | Cadre de plancher carré | plancher avec un grand trou, pour une trappe à échelle ou une grille ([cadre](https://rusthelp.com/building/stone-floor-frame)) | pas seul : la trappe en cours d'ajout comprend son plancher (`PieceKind:5-23`) | **absent** | 2.2 |
| A7 | Cadre de plancher triangle | le même, en triangle ([cadre triangle](https://rusthelp.com/building/stone-floor-triangle-frame)) | n'existe pas (`PieceKind:5-23`) | **absent** | 2.2 |
| A8 | Mur | 3 m de haut ([échelle](https://github.com/danheim/rust-base-builder)) | 3 blocs de haut, 4 px d'épaisseur (`PieceKind:11`, `PieceSolids:25`, `PieceSolids:281`) | identique | Rien |
| A9 | Demi-mur | moitié de la hauteur, mais PV et prix d'un mur entier ([Building 3.0](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know), [demi-mur](https://wiki.rustclash.com/building/twig-half-wall)) | 1,25 bloc seul, 1,5 bloc sous une autre pièce ; moitié des PV et du prix (`PieceKind:12`, `PieceSolids:43`, `crac-building.toml:73`, `crac-building.toml:100`) | proche | 1.3 et 1.5 |
| A10 | Muret (« low wall ») | un tiers de la hauteur, moitié prix ([muret](https://rusthelp.com/building/twig-wall-low)) | en cours d'ajout le 23/12 ; absent de la version livrée (`PieceKind:5-23`) | **absent** | 2.5 |
| A11 | Encadrement de porte | mur percé ; la porte est un objet à part ([encadrement](https://rusthelp.com/building/stone-wall-doorway), [porte](https://rusthelp.com/items/wooden-door)) | la porte est comprise dans la pièce et suit sa matière (`PieceKind:13`, `PieceSolids:283-294`) | **différent** | Garder : plus simple, et toutes les portes posées en dépendent |
| A12 | Fenêtre | mur percé qui reçoit barreaux, vitre, volets ou meurtrière ([fenêtre](https://rusthelp.com/building/stone-wall-window)) | même pièce, trou de 28 × 16 px ; place prévue pour barreaux et vitre (`PieceKind:15`, `PieceSolids:35-36`, `Piece:22-26`) | proche | 1.4 |
| A13 | Cadre de mur | grand trou pour double porte, porte de garage, vitrine ou grillage ([cadre](https://rusthelp.com/building/stone-wall-frame)) | en cours d'ajout le 23/12 ; la double porte, elle, est une pièce complète (`PieceKind:14`) | **absent** | 2.1 |
| A14 | Escalier en L | un étage, avec un palier ([escalier en L](https://rusthelp.com/building/stone-block-stair-lshape)) | même chose (`PieceKind:16`, `PieceSolids:329-346`) | identique | Rien |
| A15 | Escalier en U | un étage, entrée et sortie du même côté ([escalier en U](https://rusthelp.com/building/stone-block-stair-ushape)) | en cours d'ajout le 23/12 ; absent de la version livrée (`PieceKind:5-23`) | **absent** | 2.3 |
| A16 | Escalier en colimaçon carré | un demi-étage, s'empile ([Building 3.0](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know)) | en cours d'ajout le 23/12 ; absent de la version livrée (`PieceKind:5-23`) ; d'un étage entier | **absent** | 2.4 |
| A17 | Escalier en colimaçon triangle | le même, en triangle ([colimaçon triangle](https://rusthelp.com/building/stone-block-stair-spiral-triangle)) | n'existe pas (`PieceKind:5-23`) | **absent** | Pas maintenant : trop étroit pour un joueur de Minecraft |
| A18 | Rampe | carrée, moitié prix d'un mur ([rampe](https://rusthelp.com/building/stone-ramp)) | carrée, d'un étage ou d'un demi-étage avec R (`PieceKind:17`, `PieceKey:216-219`) ; rampe triangle retirée (`PieceKind:125-130`) | proche | Rien : la rampe triangle n'existe pas dans Rust |
| A19 | Toit carré | existe ([toit](https://rusthelp.com/building/stone-roof)) | retiré le 26/10 (`PieceKind:121-130`) | **absent** (ton choix) | Garder ton choix |
| A20 | Toit triangle | existe ([toit triangle](https://rusthelp.com/building/stone-roof-triangle)) | retiré le 26/10 (`PieceKind:121-130`) | **absent** (ton choix) | Garder ton choix |

### B. Prix, PV, réparation

| N° | Point | Rust | Chez nous | Écart | Proposition |
|---|---|---|---|---|---|
| B1 | Prix de pose | en bois : 50 pour fondation, mur, demi-mur, escalier ; 35 pour porte et fenêtre ; 25 pour plancher, rampe, cadre, muret, fondation triangle ; 13 pour plancher triangle ([mur](https://rusthelp.com/building/twig-wall), [porte](https://rusthelp.com/building/twig-wall-doorway), [plancher](https://rusthelp.com/building/twig-floor), [demi-mur](https://rusthelp.com/building/twig-wall-half), [triangle](https://rusthelp.com/building/twig-floor-triangle)) | en brindilles : 16 pour fondation, mur, plancher, double porte et rampe ; 12 pour porte et fenêtre ; 8 pour demi-mur et triangles ; 24 pour l'escalier (`crac-building.toml:93-106`) | **différent** | 1.5 |
| B2 | Prix d'amélioration | suit la taille : porte 70 % d'un mur, plancher 50 %, plancher triangle 25 % ([mur](https://rusthelp.com/building/stone-wall), [porte](https://rusthelp.com/building/stone-wall-doorway), [plancher](https://rusthelp.com/building/stone-floor), [triangle](https://rusthelp.com/building/stone-floor-triangle)) | le même pour toutes les pièces (`crac-building.toml:115-143`, `BuildConfig:108-111`) | **différent** (ton choix) | Question 2 |
| B3 | Matière d'un palier | une seule : pour un mur, 200 bois, 300 pierre, 200 métal ou 25 métal haute qualité ([bois](https://rusthelp.com/building/wood-wall), [pierre](https://rusthelp.com/building/stone-wall), [métal](https://rusthelp.com/building/metal-wall), [blindé](https://rusthelp.com/building/armored-wall)) | deux objets par palier, 5 et 5, par exemple 5 planches et 5 clous (`crac-building.toml:110-113`) | **différent** | Garder : ce sont notre récolte et nos marchands |
| B4 | PV des matières | 10, 250, 500, 1 000, 2 000 ([tableau](https://wiki.rustclash.com/building/twig-half-wall)) | les mêmes (`crac-building.toml:45-53`) | identique | Rien |
| B5 | PV selon la pièce | aucune différence : toutes les pièces d'une matière ont les mêmes PV ([escalier](https://wiki.rustclash.com/building/stone-u-shaped-stairs), [rampe](https://wiki.rustclash.com/building/stone-ramp), [fenêtre](https://wiki.rustclash.com/building/armored-window)) | demi-mur, escalier et rampe à 50 %, fenêtre à 80 %, portes à 60 % (`crac-building.toml:73-83`) | **différent** | 1.3 |
| B6 | Réparer au marteau | au plus le prix de construction ([exemple](https://rusthelp.com/building/armored-block-stair-spiral)) | 20 % des PV par coup de 3 s contre 1 objet : au plus la moitié du prix (`crac-building.toml:146-159`) | proche | Rien |

### C. Les gestes et les règles de pose

| N° | Point | Rust | Chez nous | Écart | Proposition |
|---|---|---|---|---|---|
| C1 | Poser en brindilles, améliorer au marteau | [plan](https://wiki.rustclash.com/item/building-plan), [marteau](https://wiki.rustclash.com/item/hammer) | même geste (`StructureService:439`, `StructureService:943-971`) | identique | Rien |
| C2 | Grille de construction | carrés et triangles de 3 m qui se mélangent ([échelle](https://github.com/danheim/rust-base-builder)) | la même (`PieceKind:32-35`, `PieceSolids:23`) | identique | Rien |
| C3 | Sens de la première fondation | tournée librement ([pose libre](https://www.corrosionhour.com/rust-foundation-freehand-placement/) ; angle : connaissance du jeu) | quarts de tour seulement (`PlacementRules:59-95`) | **différent** (ton choix) | Garder ton choix (18/10) |
| C4 | Fondations en marches | accroche un demi-étage plus haut ou plus bas ([Building 3.0](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know)) | par crans d'un demi-mur, jusqu'à un mur entre voisines (`PieceKind:56-63`) ; 3 blocs de vide au plus dessous (`crac-building.toml:10`) | proche (ton choix) | Rien (ton choix du 06/11) |
| C5 | Aperçu avant la pose | fantôme coloré ; depuis novembre 2026, le jeu dit ce qui gêne ([Printed and Polished](https://rust.facepunch.com/news/printed_and_polished)) | vert ou rouge, avec la raison du refus (`PlanController:221-222`, `BuildHud:133-181`) | identique | Rien |
| C6 | Tourner avant de poser | touche R (connaissance du jeu) ; escaliers en miroir avec Maj + R depuis novembre 2026 ([Printed and Polished](https://rust.facepunch.com/news/printed_and_polished)) | R et Maj + R, miroir compris (`PlanController:170-177`) | identique | Rien |
| C7 | Roues du plan et du marteau | clic droit ([marteau](https://wiki.rustclash.com/item/hammer)) | pareil (`PlanRadialScreen:23`, `HammerRadialScreen:38-54`) | identique | Rien |
| C8 | Pièces avant l'armoire | aucune limite trouvée ; l'armoire vient quand on veut ([armoire](https://wiki.facepunch.com/rust/the_tool_cupboard)) | une seule : à la 2e, le jeu demande l'armoire (`crac-building.toml:7`, `StructureService:373-378`) | **différent** | 1.2 |
| C9 | Brindilles cassées à la main | en quelques coups, avec presque tout ([mur en brindilles](https://wiki.rustclash.com/building/twig-wall)) | jamais : seuls le C4 et la charge comptent (`StructureService:1134`, `crac-server.toml:292`) | **différent** | 1.2 |
| C10 | Accroches | murs au bord des sols, planchers sur les murs, escaliers dans une case ([Building 3.0](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know)) | pareil (`Supports:34-89`) | identique | Rien |
| C11 | Solidité par étage | se multiplie : environ × 0,86 par mur empilé ([guide de 2016](https://steamcommunity.com/sharedfiles/filedetails/?id=720344213)) | −5 points par mur empilé (`crac-building.toml:13`) | **différent** | 1.6 |
| C12 | Plancher dans le vide | la solidité baisse vite loin d'un appui ([guide](https://xgamingserver.com/blog/rust-base-building-guide/)) ; nombre exact non trouvé | −35 points par plancher : 2 au plus (`crac-building.toml:16`) | proche | 1.6 (même limite) |
| C13 | Seuil de chute | 5 % ([réglage cité](https://umod.org/community/rust/4943-disabling-structure-stability), non confirmé par Facepunch) | pose refusée sous 10 %, chute à 0 % (`crac-building.toml:19`, `Stability:96-111`) | proche | 1.6 |
| C14 | Affichage de la solidité | en %, marteau en main ([guide](https://xgamingserver.com/blog/rust-base-building-guide/)) | pareil, en couleur (`BuildHud:217-218`) | identique | En plus : l'afficher avant la pose (1.6) |
| C15 | Hauteur maximale | la solidité : 19 étages en théorie ([guide de 2016](https://steamcommunity.com/sharedfiles/filedetails/?id=720344213)), 4 à 7 selon des joueurs ([discussion](https://steamcommunity.com/app/252490/discussions/0/617320628252965920)) | la zone de l'armoire : 16 à 25 blocs au-dessus, soit 5 à 8 étages (`crac-server.toml:35-44`) | **différent** | Garder : la hauteur utile est la même |
| C16 | Effondrement | ce qui n'est plus tenu tombe ([guide](https://xgamingserver.com/blog/rust-base-building-guide/)) | pareil (`StructureService:750-784`, `StructureIntegrity:401-421`) | identique | Rien |
| C17 | Démolir au marteau | 10 min ([Hammer Time](https://umod.org/plugins/hammer-time), [Devblog 66](https://rust.facepunch.com/news/devblog-66)) ; une note officielle de mars 2026 parle de 5 min ([Shipshape](https://rust.facepunch.com/news/shipshape)) | 10 min après la pose ou une amélioration (`crac-building.toml:22`, `StructureService:1005-1008`) | identique | Rien |
| C18 | Démolir n'importe quelle pièce | oui (connaissance du jeu) | sauf une fondation du milieu qui couperait la base (`StructureService:1031-1083`) | **différent** (ton choix) | Garder ton choix (03/11) |
| C19 | Tourner une pièce posée | au marteau, 10 min après la pose ; escaliers en L et en U aussi depuis novembre 2026 ([Devblog 66](https://rust.facepunch.com/news/devblog-66), [Printed and Polished](https://rust.facepunch.com/news/printed_and_polished)) | n'existe pas : améliorer, réparer, démolir, retirer (`C2SHammer:22-27`) | **absent** | 1.1 |
| C20 | Sauter des paliers | des brindilles au métal d'un coup (connaissance du jeu) | pareil (`StructureService:955`) | identique | Rien |
| C21 | Réparer après une attaque | 30 s d'attente ([Devblog 194](https://rust.facepunch.com/news/devblog-194)) | 5 min pour toute la base (`StructureService:952-954`, `StructureService:979-982`) | **différent** (ton choix) | Garder ton choix (blocage de raid) |
| C22 | Côté fort, côté faible | les outils abîment plus la face intérieure ; les explosifs, pareil des deux côtés ([raid](https://www.rustafied.com/raiding-in-rust/)) | n'existe pas : seuls les explosifs comptent (`crac-server.toml:292`) | **absent** | Ne pas faire : sans effet chez nous |
| C23 | Apparences des matières | plusieurs styles par matière ([boutique](https://rust.facepunch.com/skins)) et papiers peints ([papiers peints](https://rust.facepunch.com/store/pack/floorandceiling)) | un seul style par matière (`Tier:5-9`) | **absent** | 2.9 |

### D. L'armoire et l'entretien

| N° | Point | Rust | Chez nous | Écart | Proposition |
|---|---|---|---|---|---|
| D1 | L'armoire | 1 000 de bois, 100 PV, 24 cases ([armoire](https://rusthelp.com/items/tool-cupboard)) | 250 hérals chez le Bâtisseur, 100 PV (`batisseur.json:74-76`, `crac-placable-hp.txt:6`) | proche | Rien |
| D2 | Portée | environ 16 m autour de tout le bâtiment, qui grandit avec lui ([Building 3.0](https://www.rustafied.com/updates/2017/12/5/building-30-what-you-need-to-know), [bases](https://www.corrosionhour.com/rust-tool-cupboard-the-basics/)) | carré fixe : 20 à 29 blocs de chaque côté de l'armoire, selon l'arbre du clan (`crac-server.toml:23-32`, `ArbreBases:18-27`) | **différent** | Garder : récompense de clan |
| D3 | Nombre d'armoires | une par bâtiment, sans limite de bâtiments ([armoire](https://wiki.facepunch.com/rust/the_tool_cupboard)) | une par clan (`ClaimBlockHandler:195-197`, `BasesClans:28-37`) | **différent** (ton choix) | Garder ton choix (21/10) |
| D4 | Deuxième bâtiment | permis, avec sa propre armoire ([armoire](https://wiki.facepunch.com/rust/the_tool_cupboard)) | refusé dans une zone déjà prise, même la sienne (`StructureService:342-344`) | **différent** (ton choix) | Garder (suite du choix précédent) |
| D5 | Autorisations | on s'autorise en ouvrant l'armoire, sauf si elle est verrouillée ([première base](https://www.corrosionhour.com/rust-tutorial-2019-your-first-base/)) | les droits viennent du clan et du grade (`ClanAccess:20-38`, `crac-server.toml:280`) | **différent** (ton choix) | Garder ton choix |
| D6 | Construire chez un autre | seulement brindilles et échelles en bois ([armoire](https://wiki.facepunch.com/rust/the_tool_cupboard)) | échelles de raid seulement (`BuildEventHandler:186-207`) | proche | Rien |
| D7 | Entretien | payé toutes les 24 h dans l'armoire, avec la matière de chaque pièce ([Devblog 189](https://rust.facepunch.com/news/devblog-189)) | pareil : 1 objet par pièce, soit 10 % d'une amélioration (`crac-server.toml:73-93`) | proche | Rien |
| D8 | Paliers d'entretien | 10 % du prix pour les premières pièces, puis 15, 20 et 33 % ([réglages](https://help.gtxgaming.co.uk/en/article/how-to-adjust-decay-on-your-rust-server-xmh7hb), [calcul](https://www.corrosionhour.com/rust-decay-upkeep-variable/)) | 10 % pour toutes (`ClaimUpkeep:45`) | **différent** | 1.8 |
| D9 | Taxe de groupe | rien jusqu'à 4 joueurs, puis +2 % chacun, puis +4 % ([Breach and Clear](https://rust.facepunch.com/news/breach-and-clear), septembre 2026) | n'existe pas ; 8 joueurs au plus par clan (`crac-server.toml:117`) | **absent** | Inutile : +8 % au plus |
| D10 | Réserve de l'armoire | 24 cases ([armoire](https://rusthelp.com/items/tool-cupboard)) | 2 000 objets par matière (`crac-server.toml:96`, `ClaimBlockEntity:86-88`) | proche | 10 000 si on prend les paliers |
| D11 | Brindilles et entretien | elles tombent en 1 h quand l'armoire n'a plus de bois ([armoire](https://wiki.facepunch.com/rust/the_tool_cupboard)) | elles ne coûtent rien et ne s'usent pas dans une base (`ClaimUpkeep:26-28`) | **différent** (ton choix) | Garder ton choix (24/10) |
| D12 | Durée sans entretien | brindilles 1 h, bois 3 h, pierre 5 h, métal 8 h, blindé 12 h ([durées](https://xgamingserver.com/blog/rust-decay-and-upkeep-guide/)) | 13 h pour toutes les matières (`PenteUsure:6-7`, `crac-server.toml:252-258`) | **différent** (ton choix) | Question 3 |
| D13 | Réparation toute seule | oui, à la vitesse de l'usure ([réglages](https://help.gtxgaming.co.uk/en/article/how-to-adjust-decay-on-your-rust-server-xmh7hb)) : 1,4 à 2,8 PV par minute | oui, 15 PV par minute, soit 5 à 11 fois plus vite (`crac-server.toml:263`, `ClaimMaintenanceManager:418-419`) | **différent** | 1.7 |
| D14 | Tout améliorer ou réparer depuis l'armoire | pas dans le jeu officiel : plugins seulement ([BetterTC](https://codefling.com/plugins/bettertc), [Base Repair](https://umod.org/plugins/base-repair)) | n'existe pas non plus (`ClaimUpkeepScreen:118-156`) | identique | Confort possible, hors de Rust |
| D15 | Armoire détruite | 24 h sans usure ([réglages](https://help.gtxgaming.co.uk/en/article/how-to-adjust-decay-on-your-rust-server-xmh7hb)) ; en mode Softcore, la zone reste 48 h aux siens ([Soft Refresh](https://rust.facepunch.com/news/soft-refresh)) | 24 h sans usure, et réservées à son clan (`ArmoiresPerdues:44-58`, `ClaimMaintenanceManager:387-389`) | proche (ton choix) | Garder ton choix (15/11) |
| D16 | Blocage pendant un raid | rien : un plugin seulement ([NoEscape](https://umod.org/community/no-escape/1969-only-blocks-repairsbuilding-for-a-few-seconds)) | 5 min sans construire après chaque explosion (`crac-server.toml:125-135`) | **différent** (ton choix) | Garder ton choix |
| D17 | Zones interdites | les lieux de la carte, contour rouge ([notes de mise à jour](https://steamdb.info/patchnotes/14622975)) | villes, loot, rails, neige…, sol rouge (`ZonesConstruction:20-28`, `ZonesInterdites:25-38`) | proche (ton choix) | Garder ton choix (21/10) |

### E. Portes, fenêtres, défense

| N° | Point | Rust | Chez nous | Écart | Proposition |
|---|---|---|---|---|---|
| E1 | Serrure à clé | sur une porte ou un coffre ([serrures](https://www.corrosionhour.com/how-to-lock-doors-in-rust/)) | n'existe pas : les droits du clan ouvrent (`StructureService:1240-1247`) | **absent** (ton choix) | Garder ton choix |
| E2 | Serrure à code | code à partager ([serrure à code](https://wiki.rustclash.com/item/code-lock)) | n'existe pas, même raison (`StructureService:1240-1247`) | **absent** (ton choix) | Garder ton choix |
| E3 | Porte simple | bois 200 PV, métal 250 ([bois](https://rusthelp.com/items/wooden-door), [métal](https://rusthelp.com/items/sheet-metal-door)) | bois 150 PV, pierre 300, tôle 600 (`crac-building.toml:75`) | proche | Rien |
| E4 | Double porte | se met dans un cadre de mur ([double porte](https://rusthelp.com/items/sheet-metal-double-door)) | pièce complète, mêmes PV que la simple (`PieceKind:14`, `crac-building.toml:77`) | proche | Rien |
| E5 | Porte blindée | 1 000 PV ([porte blindée](https://rusthelp.com/items/armored-door)) | 1 200 PV (`crac-building.toml:53`, `crac-building.toml:75`) | proche | Rien |
| E6 | Porte de garage | 600 PV, s'enroule vers le haut ([garage](https://rusthelp.com/items/garage-door)) | en cours d'ajout le 23/12 ; absent de la version livrée (`PieceKind:5-23`) | **absent** | 2.1 |
| E7 | Trappe à échelle | 250 PV, blindée 1 000 ([trappe](https://rusthelp.com/items/ladder-hatch), [blindée](https://rusthelp.com/items/armored-ladder-hatch)) | en cours d'ajout le 23/12 ; absent de la version livrée (`PieceKind:5-23`) | **absent** | 2.2 |
| E8 | Grille de plancher | 250 PV, on voit au travers ([grille](https://rusthelp.com/items/floor-grill)) | n'existe pas (`PieceKind:5-23`) | **absent** | 2.2 |
| E9 | Barreaux de fenêtre | bois 250 PV, métal 500 ([bois](https://wiki.rustclash.com/item/wooden-window-bars), [métal](https://wiki.rustclash.com/item/metal-window-bars)) | codés, mais aucun moyen d'en obtenir (`ModItems:28`, `StructureService:1184-1211`) | **absent** | 1.4 |
| E10 | Vitre renforcée | 500 PV, arrête les balles ([vitre](https://wiki.rustclash.com/item/reinforced-glass-window)) | codée, mais aucun moyen d'en obtenir (`ModItems:27`, `StructureService:1184-1211`) | **absent** | 1.4 |
| E11 | Volets | 200 PV, s'ouvrent ([volets](https://wiki.rustclash.com/item/wood-shutters)) | n'existe pas (`Piece:22-26`) | **absent** | 2.8 |
| E12 | Meurtrières | 500 PV, fente pour tirer ([horizontale](https://wiki.rustclash.com/item/metal-horizontal-embrasure), [verticale](https://wiki.rustclash.com/item/metal-vertical-embrasure)) | n'existe pas (`Piece:22-26`) | **absent** | 2.8 |
| E13 | Vitrine de boutique | 750 PV, dans un cadre de mur ([vitrine](https://rusthelp.com/items/metal-shop-front)) | n'existe pas (`PieceKind:5-23`) | **absent** | 2.1 (option) |
| E14 | Murs extérieurs hauts et portails | 500 PV ([mur](https://wiki.rustclash.com/item/high-external-stone-wall), [portail](https://wiki.rustclash.com/item/high-external-stone-gate)) ; entretien de 20 % depuis août 2026 ([Power Trip](https://rust.facepunch.com/news/power-trip)) | n'existe pas (`PieceKind:5-23`) | **absent** | 2.7 |
| E15 | Barricades | bois 250 PV, barbelée 400, pierre 100 ([bois](https://wiki.rustclash.com/item/wooden-barricade), [barbelée](https://wiki.rustclash.com/item/barbed-wooden-barricade), [pierre](https://wiki.rustclash.com/item/stone-barricade)) | une seule, en bois, 150 PV, retirée après 24 h (`BarricadeEntity:29`, `BarricadeEntity:46-47`) | proche | Rien |
| E16 | Échelle en bois | 100 PV, posable chez les autres ([échelle](https://wiki.rustclash.com/item/wooden-ladder)) | 150 PV, posable chez les autres (`EchelleBlock:60-61`, `BuildEventHandler:186-207`) | proche | Rien |
| E17 | Sas | deux portes, chacune ouverte à la main (connaissance du jeu) | automatique : ouvrir une porte ferme l'autre (`StructureService:1249-1273`) | **différent** (ton choix) | Garder ton choix (20/10) |

### F. Dormir, ranger, se défendre

| N° | Point | Rust | Chez nous | Écart | Proposition |
|---|---|---|---|---|---|
| F1 | Sacs et lits | sac : 5 min d'attente, lit : environ 2 min, 15 au plus ([sac](https://wiki.rustclash.com/item/sleeping-bag), [lit](https://wiki.rustclash.com/item/bed), [limite](https://rust.facepunch.com/news/bags-to-battles)) | ni sac ni lit : au camp, ou à la base une fois toutes les 8 min (`Reapparition:20-29`, `crac-bases.toml:29`, `PlacableHpManager:106-120`) | **différent** (ton choix) | Garder ton choix (25/10) |
| F2 | Coffres | petit : 18 cases, 150 PV ; grand : 48 cases, 300 PV ([petit](https://rusthelp.com/items/wood-storage-box), [grand](https://rusthelp.com/items/large-wood-box)) | cinq coffres de 18 à 78 cases, 100 à 600 PV, en nombre limité (`ModItems:29-44`, `crac-placable-hp.txt:7-11`, `coffres.json:3-9`) | proche | Rien |
| F3 | Tourelles et pièges | tourelle automatique, lance-flammes, piège à loup ([tourelle](https://rusthelp.com/items/auto-turret), [lance-flammes](https://rusthelp.com/items/flame-turret), [piège](https://rusthelp.com/items/snap-trap)) | n'existe pas (`ModItems:18-56`) | **absent** | Ne pas faire pour l'instant (partie 5) |
| F4 | Où poser les objets | presque partout (connaissance du jeu) | dans la base de son clan, sur une fondation ou un plancher (`BuildEventHandler:219-261`) | **différent** (ton choix) | Garder ton choix (11/11) |

### G. Le raid

| N° | Point | Rust | Chez nous | Écart | Proposition |
|---|---|---|---|---|---|
| G1 | C4 par mur | bois 1, pierre 2, métal 4, blindé 8 ([bois](https://rusthelp.com/building/wood-wall), [pierre](https://rusthelp.com/building/stone-wall), [métal](https://rusthelp.com/building/metal-wall), [blindé](https://rusthelp.com/building/armored-wall)) | 1, 2, 4 et 7 (`crac-server.toml:143`) | proche | 1.9 |
| G2 | C4 par porte | bois 1, métal 1, garage 2, blindée 3 ([bois](https://rusthelp.com/items/wooden-door), [métal](https://rusthelp.com/items/sheet-metal-door), [garage](https://rusthelp.com/items/garage-door), [blindée](https://rusthelp.com/items/armored-door)) | bois 1, pierre 1, tôle 2, blindé 4 (`crac-server.toml:143`, `crac-building.toml:75`) | proche | Rien |
| G3 | Sacoche ou charge | mur : 3, 10, 23 et 46 sacoches ([bois](https://rusthelp.com/building/wood-wall), [pierre](https://rusthelp.com/building/stone-wall), [métal](https://rusthelp.com/building/metal-wall), [blindé](https://rusthelp.com/building/armored-wall)) | mur : 2, 4, 8 et 16 charges ; notre charge vaut une roquette (`crac-server.toml:155`) | **différent** | Question 8 |
| G4 | Roquettes | mur : 2, 4, 8 et 15 ([bois](https://rusthelp.com/building/wood-wall), [pierre](https://rusthelp.com/building/stone-wall), [métal](https://rusthelp.com/building/metal-wall), [blindé](https://rusthelp.com/building/armored-wall)) | aucune arme à roquette n'abîme une base (`crac-server.toml:287-292`) | **absent** | Rien : la charge joue ce rôle |
| G5 | Mèche et ratés | 6 à 12 s, 20 % de ratés ([sacoche](https://wiki.rustclash.com/item/satchel-charge)) | 4 à 10 s, 15 % de ratés (`crac-server.toml:158-160`) | proche | Rien |
| G6 | Dégâts autour | la sacoche n'abîme que sa pièce ([sacoche](https://wiki.rustclash.com/item/satchel-charge)) | C4 : sa pièce ; charge : aussi les voisines visibles, jamais derrière (`BlastDamage:50-61`, `BlastDamage:149-160`) | proche | Rien |
| G7 | Outils, feu, balles, engins | possibles : outils ([outils](https://www.corrosionhour.com/the-best-way-to-destroy-walls-in-rust/)), bélier sur bois et pierre ([bélier](https://wiki.rustclash.com/item/battering-ram)) | aucun effet sur une base (`crac-server.toml:287-292`) | **absent** | Ne pas faire |
| G8 | Décor de la carte | incassable (connaissance du jeu) | aucun bloc de la carte ne casse (`crac-server.toml:188-190`) | identique (ton choix) | Rien (ton choix du 23/11) |
| G9 | Heures de raid | à toute heure ; horaires seulement en mode Softcore ([Common Ground](https://rust.facepunch.com/news/common-ground)) | à toute heure (`purge.json:3`) | identique (ton choix) | Rien (ton choix du 15/11) |

## 8. Ce qui n'a pas pu être vérifié

**Sur Rust.** Les pages n'ont été lues que par les extraits du moteur de recherche : les sites officiels de Rust ne s'ouvraient pas
d'ici. Les chiffres viennent surtout de wikis de joueurs, parfois en retard d'une mise à jour.

| Point | Ce qui reste incertain |
|---|---|
| Règle de solidité (× 0,86, × 0,35) et chute à 5 % | un guide de 2016 et un réglage de serveur, rien d'officiel |
| Marches de fondation | un guide dit qu'elles ont été retirées ([Build 4.0](https://www.corrosionhour.com/rust-base-design-build-4-0-detachable-tcs/)), le [wiki officiel](https://wiki.facepunch.com/rust/item/building.planner) les liste encore |
| Démolir et tourner : 10 min | une note officielle de mars 2026 parle de 5 min ([Shipshape](https://rust.facepunch.com/news/shipshape)), une de novembre 2026 de 10 |
| Portée de l'armoire | 16 m, ou environ 6 fondations selon la source |
| Brindilles | 50 de bois par mur sur un wiki, 10 sur l'autre ; les proportions sont les mêmes |
| Attente après une attaque | 30 s pour réparer ; pas confirmé pour améliorer |
| Lit | 2 min ou 90 s d'attente |
| Pas trouvé du tout | angle de la première fondation, angle des toits, hauteur maximale des fondations, planchers dans le vide, remboursement à la démolition, hauteur des murs extérieurs |
| Murs courbes | une rumeur ([SteamPulse](https://steampulse.pages.dev/news/rust-community-highlights-and-developer-roadmap)), rien chez Facepunch : pas prise en compte |

**Chez nous.** Tout vient de la lecture du code. Rien n'a été fabriqué ni essayé en jeu, aucun essai automatique n'a été lancé, les
images par seconde n'ont pas été mesurées. Les durées, étages et nombres de C4 sont calculés. Les six pièces en cours n'ont été lues
qu'en partie, pendant que leur auteur les écrivait : à relire quand elles seront finies.

## 9. Où sont les fichiers cités

| Dossier | Fichiers |
|---|---|
| `docs/audit_ouverture_23dec/` | `p1_balles.md`, `p5_bases_regles.md`, `p6_bases_fluidite.md` |
| `modules/anticheat/src/serveur/java/com/Spartan/check/movement/` | `MovementEnv` |
| `modules/anticheat/src/serveur/java/com/Spartan/esp/` | `StructuresCrac` |
| `modules/bases/src/client/java/fr/heraliz/crac/build/client/` | `BuildHud`, `HammerRadialScreen`, `PlanController`, `PlanRadialScreen`, `PlanState`, `Sockets` |
| `modules/bases/src/client/java/fr/heraliz/crac/build/client/render/` | `PieceBakery`, `PieceMeshes`, `TwigMeshes` |
| `modules/bases/src/client/java/fr/heraliz/crac/client/` | `ZonesInterdites` |
| `modules/bases/src/client/java/fr/heraliz/crac/client/ui/` | `ClaimUpkeepScreen` |
| `modules/bases/src/commun/java/fr/heraliz/crac/` | `Config` |
| `modules/bases/src/commun/java/fr/heraliz/crac/block/` | `Adosse`, `CoffreBlock`, `EchelleBlock` |
| `modules/bases/src/commun/java/fr/heraliz/crac/block/entity/` | `ClaimBlockEntity` |
| `modules/bases/src/commun/java/fr/heraliz/crac/build/` | `BuildConfig` |
| `modules/bases/src/commun/java/fr/heraliz/crac/build/geom/` | `PieceSolids` |
| `modules/bases/src/commun/java/fr/heraliz/crac/build/logic/` | `Conflicts`, `PlacementRules`, `Stability`, `Supports`, `Topology` |
| `modules/bases/src/commun/java/fr/heraliz/crac/build/model/` | `Piece`, `PieceKey`, `PieceKind`, `Tier` |
| `modules/bases/src/commun/java/fr/heraliz/crac/build/net/` | `C2SHammer` |
| `modules/bases/src/commun/java/fr/heraliz/crac/build/world/` | `ClientMirror`, `Occupant`, `StructureBlock`, `StructureBlockEntity` |
| `modules/bases/src/commun/java/fr/heraliz/crac/menu/` | `ClaimUpkeepMenu` |
| `modules/bases/src/commun/java/fr/heraliz/crac/network/` | `NetworkHandler` |
| `modules/bases/src/commun/java/fr/heraliz/crac/placable/` | `TableArmurier` |
| `modules/bases/src/commun/java/fr/heraliz/crac/registry/` | `ModBlocks`, `ModItems` |
| `modules/bases/src/essais/java/fr/heraliz/crac/build/test/` | `BuildGameTests`, `LatticeGameTests`, `ProtectionGameTests` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/bases/` | `Reapparition`, `Tutoriel` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/build/net/` | `C2SHammerTraitement` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/build/world/` | `StructureIntegrity`, `StructureService`, `StructureStore` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/claim/` | `ClaimMaintenanceManager`, `ClaimManager`, `ClaimUpkeep`, `PenteUsure` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/event/` | `BuildEventHandler`, `ClaimBlockHandler` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/heraliz/` | `ArbreBases`, `ArmoiresPerdues`, `BasesClans`, `ClanAccess`, `ZonesConstruction` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/placable/` | `PlacableHpManager` |
| `modules/bases/src/serveur/java/fr/heraliz/crac/raid/` | `BlastDamage` |
| `modules/bunker/src/commun/java/fr/heralisz/bunker/barricade/` | `BarricadeEntity` |
| `serveur/config/crac/` | `coffres.json`, `purge.json` |
| `serveur/config/heraliz_quetes/pnj/` | `batisseur.json` |
| `serveur/defaultconfigs/` | `crac-bases.toml`, `crac-building.toml`, `crac-placable-hp.txt`, `crac-server.toml` |

Un nom sans extension est un fichier `.java`.
