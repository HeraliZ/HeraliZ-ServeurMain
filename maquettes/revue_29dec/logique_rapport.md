# Revue de la logique de la carte — île fabriquée (carte téléchargée le 29/12)

Ce rapport est écrit par un programme (`rapport.py`) à partir de sept contrôles qui lisent **les blocs du vrai monde fabriqué** (les 100 régions de la carte), pas des photos. **Rien n'a été corrigé, rien n'a été modifié dans la carte ni dans le dépôt.** Un autre juge s'occupe du visuel sur photos.

- **Ce qui a été lu** : 100 régions (île de 4 096 × 4 096, mer à y 62), les 1 566 poses de `poses.json` (683 bâtiments de l'ancienne carte, 850 bâtiments fabriqués), 6 213 portes, 23 656 conteneurs de butin, 61 305 objets posés (meubles, décors, véhicules).
- **Rangs** : **grave** = bloque le joueur, fait perdre du butin ou saute aux yeux ; **moyen** = se voit mais ne bloque pas ; **léger** = détail, ou doute.
- **Coordonnées** : x y z du jeu (`/tp x y z`). « Lieu » = le champ `ville` de `poses.json` (`campagne` = loin de tout lieu).
- **Vérifié à la main** : avant de compter, au moins trois exemples de chaque contrôle ont été regardés bloc par bloc (`voir.py`, `coupe.py`). Les fausses alertes trouvées ont été retirées des programmes ; elles sont listées dans chaque partie, sous « fausses alertes écartées ».
- **Fichiers** : `constats.json` (au plus 30 constats par contrôle, pour les photos en jeu), `sorties/c1…c7.json` (tous les défauts), les programmes `c1_portes.py` … `c7_terrain.py` (à relancer après correction : voir la fin).

## Résumé

| contrôle | ce qui a été jugé | graves | moyens | légers |
|---|---|---|---|---|
| 1. Portes | 6 213 portes, 2 624 entrées déclarées | 172 | 111 | 607 |
| 2. Accès | 1 533 bâtiments, 23 656 conteneurs | 390 | 197 | 67 |
| 3. Meubles au mur | 17 308 meubles et objets accrochés | 81 | 482 | 1043 |
| 4. Échelle | 423 modèles mesurés, 1 392 véhicules posés | 45 | 16 | 26 |
| 5. Grillages | 15 855 colonnes de grillage à ciel ouvert | 312 | 268 | 558 |
| 6. Dehors | 16 066 objets à ciel ouvert, 870 lampadaires | 36 | 143 | 129 |
| 7. Terrain | 8 104 162 colonnes de terre ferme (hors bâtiments) | 183 | 52 | 25 |

Pour les contrôles 4, 5 et 7, un « défaut » est un tronçon ou un groupe (un modèle dans un lieu, 24 blocs de grillage, une falaise), pas un bloc.

### Les défauts les plus graves

1. **Les grillages des zones militaires sont trop bas.** 15 855 colonnes de grillage à ciel ouvert sur la carte ; 14 437 colonnes de grillage ou de barreaux font moins de 3 blocs, dont 5 020 dans les zones militaires et industrielles. Aérodrome, silo, Base Sentinelle et postes militaires : **un seul bloc `grillage_haut`, 1,5 bloc de haut** (le joueur fait 1,8). Gaz, Radio, industrie : 2,5. Seule la prison est bonne (3,5). Cause : six fonctions `cloture` qui posent un ou deux blocs (partie 5).
2. **Les épaves de voitures sont trop petites** : 226 épaves (`heralisz_utils:epave_rouge`, `epave_bleue`, `epave_brulee`, `epave_retournee`, `voiture_couchee`) font environ 3 blocs de long, 1,8 de large et **1 bloc de haut** — une voiture qui arrive à la taille du joueur, dans une seule case. Les vraies voitures de la carte (`vehicules_voiture_civile_*`, `t1_vehicule_civil_*`) sont bonnes : 4,8 × 2,7 × 1,8 (partie 4).
3. **Du butin que personne ne peut atteindre** : 447 conteneurs hors de portée et 140 pièces fermées. Le plus gros : la maison `ancien_m1236_1657`, posée 29 fois dans sept villes, dont l'escalier extérieur commence 2,5 blocs au-dessus du sol : **son étage et ses 232 conteneurs sont perdus** (partie 2).

Viennent ensuite : **97 objets collés contre une porte** dans les bâtiments fabriqués (partie 1) ; **des falaises de plus de 10 blocs au bord de l'eau** (2 603 colonnes ; le terrain n'en permet que 10 au bord de la mer, et le propriétaire n'en veut pas : partie 7) ; et **827 blocs de gravier posés sur du vide**, surtout les toits plats de trois modèles de gare : ils tomberont dans les pièces à la première mise à jour d'un bloc voisin (partie 7).

**Ce qui est sain, en une ligne** : les 683 bâtiments de l'ancienne carte ont leurs meubles au mur et leurs portes libres ; aucun trou vers le vide sous la carte ; les voitures, camions, tracteurs et presque tous les meubles sont à la bonne échelle ; aucun objet posé sur l'eau ; les lampadaires sont hors de la chaussée et entiers (sauf six).

## 1. Portes

**Méthode** : pour chaque porte (vanilla et portes des mods), les deux cases devant et les deux cases derrière, aux pieds et à la tête : un joueur de 0,6 × 1,8 passe-t-il ? Les 2 624 entrées déclarées dans `poses.json` sont jugées de la même façon.

**Chiffres** : 6 213 portes, 890 défauts (172 graves, 111 moyens, 607 légers).

| défaut | rang | nombre | dont bâtiments anciens |
|---|---|---|---|
| objet dans l'axe à deux cases | leger | 519 | 3 |
| objet contre la porte | grave | 97 | 0 |
| cabine d'une case (WC, douche) | leger | 88 | 0 |
| porte murée d'un côté | moyen | 54 | 0 |
| seuil d'un bloc contre la porte | grave | 34 | 0 |
| objet contre un battant de porte double | moyen | 26 | 0 |
| entrée déclarée bouchée | moyen | 24 | 0 |
| porte sur un cul-de-sac | grave | 18 | 0 |
| porte sur le vide | grave | 11 | 7 |
| passage d'un bloc de haut | grave | 9 | 0 |
| porte sur le vide | moyen | 6 | 0 |
| garde-corps contre la porte | grave | 2 | 0 |
| porte coupée | moyen | 1 | 0 |
| entrée déclarée bouchée | grave | 1 | 0 |

**Ce qui est sain** : dans les bâtiments de l'ancienne carte, **aucune porte n'est bouchée par un objet** ; leurs seuls défauts sont 7 portes d'étage qui donnent sur le vide. Presque tous les défauts viennent des bâtiments fabriqués. Lieux sans aucun défaut grave : tous ceux qui ne sont pas dans le tableau ci-dessous avec un chiffre en « graves ».

### Par lieu

| lieu | graves | moyens | légers | objet dans l'axe à deux cases | objet contre la porte | cabine d'une case (WC, douche) | porte murée d'un côté | seuil d'un bloc contre la porte | objet contre un battant de porte double |
|---|---|---|---|---|---|---|---|---|---|
| vertigny | 43 | 18 | 212 | 210 | 17 | 2 | 9 | 9 | 8 |
| radio | 27 | 8 | 163 | 105 | 22 | 58 | 7 | 1 |  |
| tcherno | 21 | 9 | 19 | 15 | 13 | 4 | 3 | 1 | 2 |
| prison | 19 | 7 | 4 | 4 | 4 |  | 3 | 10 | 2 |
| mirage | 13 | 25 | 79 | 79 | 11 |  | 15 | 1 | 2 |
| petits_lieux | 8 | 5 | 22 | 22 | 3 |  | 1 | 4 |  |
| gares | 7 | 18 | 32 | 22 | 7 | 10 | 4 |  | 8 |
| marbois | 6 | 0 | 2 | 2 | 4 |  |  | 1 |  |
| ferme_vent | 5 | 0 | 0 |  |  |  |  | 5 |  |
| arctique | 4 | 1 | 5 | 5 | 2 |  |  | 1 | 1 |
| maritime | 3 | 1 | 7 | 7 |  |  | 1 | 1 |  |
| belcourt | 2 | 1 | 16 | 16 | 1 |  | 1 |  |  |
| bunkers | 2 | 5 | 10 | 7 | 1 | 3 | 5 |  |  |
| camping | 2 | 0 | 12 | 4 | 2 | 8 |  |  |  |
| aerodrome | 2 | 2 | 5 | 5 | 2 |  | 1 |  | 1 |
| clairval | 2 | 2 | 1 | 1 | 2 |  | 1 |  | 1 |
| hameaux | 2 | 0 | 0 |  | 2 |  |  |  |  |
| gaz | 1 | 4 | 7 | 5 | 1 | 2 | 1 |  |  |

### Les pires exemples

| x y z | lieu | rang | défaut | bâtiment | détail |
|---|---|---|---|---|---|
| -1770 88 -979 | petits_lieux | grave | seuil d'un bloc contre la porte | petit_tour_guet | spruce_fence aux pieds, on ne passe pas sous le linteau |
| -1898 91 330 | maritime | grave | garde-corps contre la porte | plateforme | garde_corps fermé du côté de la porte |
| -1450 79 -74 | marbois | grave | objet contre la porte | scierie | cuisine_meuble_bas dans la case derrière la porte (pieds) |
| -1364 79 -35 | marbois | grave | objet contre la porte | petit_station_service | t3_jerricans_essence dans la case derrière la porte (pieds) |
| -1281 80 -153 | marbois | grave | passage d'un bloc de haut | auberge_bois | oak_stairs à hauteur de tête |
| -1326 83 -212 | marbois | grave | objet contre la porte | eglise_bois | t2_trousse_secours dans la case derrière la porte (pieds) |
| -1441 92 -229 | marbois | grave | objet contre la porte | poste_forestier | chaise_bureau dans la case derrière la porte (pieds) |
| -1460 108 -255 | marbois | grave | seuil d'un bloc contre la porte | petit_tour_guet | spruce_fence aux pieds, on ne passe pas sous le linteau |
| -1328 83 813 | port | grave | objet contre la porte | ville_station_service | vitrine_refrigeree dans la case devant la porte (pieds) |
| -655 66 -1095 | belcourt | grave | objet contre la porte | neige_petit_chapelle | t3_armoire_chambre dans la case derrière la porte (pieds) |
| -903 109 -778 | belcourt | grave | porte sur un cul-de-sac | sanatorium | t2_valise à deux cases dans l'axe, rien de libre sur les côtés |
| -663 83 247 | hameaux | grave | objet contre la porte | petit_chapelle | t3_armoire_chambre dans la case derrière la porte (pieds) |
| -968 91 38 | petits_lieux | grave | objet contre la porte | petit_chapelle | t2_armoire_chambre dans la case derrière la porte (pieds) |
| -670 83 1010 | gares | grave | objet contre la porte | gare_bourg_court | t3_cartons_archives dans la case devant la porte (pieds) |
| -577 65 1529 | tcherno | grave | objet contre la porte | ville_garage | bureau_travail dans la case devant la porte (pieds) |
| -935 63 1640 | maritime | grave | seuil d'un bloc contre la porte | cargo_echoue | roche_rouge aux pieds, on ne passe pas sous le linteau |
| -249 66 -1365 | arctique | grave | objet contre la porte | arctique_generateurs | partie dans la case derrière la porte (pieds) |
| -299 68 -1259 | arctique | grave | seuil d'un bloc contre la porte | arctique_port | panneau_polaire_blanc aux pieds, on ne passe pas sous le linteau |
| -337 71 -1398 | arctique | grave | porte sur le vide | arctique_commandement | chute de 4 blocs devant la porte |
| -329 71 -1367 | arctique | grave | objet contre la porte | arctique_serre | cuve_inox dans la case derrière la porte (pieds) |

### Les modèles fautifs et où corriger

| bâtiment (modèle) | défauts | lesquels | où corriger |
|---|---|---|---|
| radio_tour_logements | 21 | objet contre la porte × 20, porte sur le vide × 1 | outils/ile/batiments/industrie_radio_immeubles.py, fonction `radio_tour_logements` |
| desert_maison_medina | 14 | porte murée d'un côté × 14 | outils/ile/batiments/desert_maisons.py, fonction `desert_maison_medina` |
| prison_aile_b | 14 | seuil d'un bloc contre la porte × 10, passage d'un bloc de haut × 4 | outils/ile/batiments/prison_ailes.py, fonction `prison_aile_b` |
| ville_residence_l | 13 | porte sur un cul-de-sac × 10, seuil d'un bloc contre la porte × 2, passage d'un bloc de haut × 1 | outils/ile/batiments/ville_moderne.py, fonction `ville_residence_l` |
| ville_tour_mince | 11 | porte murée d'un côté × 4, objet contre la porte × 3, seuil d'un bloc contre la porte × 3 | outils/ile/batiments/ville_moderne.py, fonction `ville_tour_mince` |
| urbain_arbre_pont | 10 | objet contre la porte × 4, porte sur le vide × 3, seuil d'un bloc contre la porte × 1 | outils/ile/batiments/urbain_arbre_pont.py, fonction `urbain_arbre_pont` |
| ville_commissariat | 7 | objet contre la porte × 6, objet contre un battant de porte double × 1 | outils/ile/batiments/ville_commissariat.py, fonction `ville_commissariat` |
| ancien_m313_1811 | 7 | porte sur le vide × 7 | modèle de l'ancienne carte : `outils/ile/anciennes/catalogue.py` (le réparer ou l'écarter), posé par `outils/ile/villes/_anciens.py` |
| ville_gradins | 7 | objet contre un battant de porte double × 6, seuil d'un bloc contre la porte × 1 | outils/ile/batiments/ville_moderne.py, fonction `ville_gradins` |
| ville_garage | 6 | objet contre la porte × 2, passage d'un bloc de haut × 2, porte murée d'un côté × 1 | outils/ile/batiments/ville_services.py, fonction `ville_garage` |
| ville_mairie | 6 | objet contre la porte × 2, objet contre un battant de porte double × 2, porte murée d'un côté × 2 | outils/ile/batiments/ville_mairie.py, fonction `ville_mairie` |
| ville_tour | 6 | objet contre la porte × 6 | outils/ile/batiments/ville_habitations.py, fonction `ville_tour` |
| mine_combe | 5 | porte murée d'un côté × 5 | outils/ile/batiments/bunker_mine.py, fonction `mine_combe` |
| petit_chapelle | 5 | objet contre la porte × 5 | outils/ile/batiments/petits_campagne.py, fonction `petit_chapelle` |
| eolienne | 5 | seuil d'un bloc contre la porte × 5 | outils/ile/batiments/industrie_hauteurs.py, fonction `eolienne` |
| gare_desert | 5 | entrée déclarée bouchée × 4, objet contre la porte × 1 | outils/ile/batiments/gares_petites.py, fonction `gare_desert` |
| radio_centrale | 5 | porte murée d'un côté × 5 | outils/ile/batiments/industrie_radio_centrale.py, fonction `radio_centrale` |
| petit_tour_guet | 4 | seuil d'un bloc contre la porte × 4 | outils/ile/batiments/petits_foret.py, fonction `petit_tour_guet` |

Dans chaque fichier, le défaut est dans la fonction du bâtiment : l'objet est posé (`v.pose(...)`, `meuble(...)`) dans la case juste derrière la porte. Le contrôle existant `outils/ile/controles.py` (`batiments_accessibles`) ne regarde que l'entrée déclarée, pas les portes intérieures : c'est là qu'ajouter la règle « rien dans la case devant ni derrière une porte ».

**Vérifié à la main** (vrais défauts) : scierie −1450 79 −74 (meuble de cuisine juste derrière la porte d'atelier) ; `radio_tour_logements` 1194 84 1347 (évier derrière la porte du balcon, 20 fois) ; `ville_commissariat` −289 66 1326 (lit de prison derrière la porte de cellule) ; `petit_tour_guet` −1770 88 −979 (barrière de bois au pied de la porte) ; `arctique_port` −299 68 −1259 (muret d'un bloc devant la porte) ; `mine_combe` −1093 96 135 (porte murée par du béton) ; `auberge_bois` −1281 80 −153 (escalier extérieur qui passe à hauteur de tête devant la porte) ; `petit_refuge` 221 88 −588 (porte enterrée dans la mousse).

**Fausses alertes écartées** : toilettes ou douche derrière la porte d'une cabine (rangé « léger », c'est une cabine) ; objet contre un seul battant d'une porte double (rangé « moyen ») ; garde-corps (lisse fine au bord de la case) ; affiches et tags sur un mur.

## 2. Accès

**Méthode** : un marcheur part du dehors et de chaque entrée, et avance comme un joueur (une marche d'un bloc, chute de trois au plus, échelles, lierre, eau, portes ouvertes, grandes portes de bunker et salles à carte comptées ouvertes). Est notée toute pièce couverte où il n'arrive jamais, et tout conteneur de `loot` à plus de 4 blocs d'une case atteinte, ou derrière un mur.

**Chiffres** : 23 656 conteneurs jugés, **447 hors de portée** (1.9 %), 140 pièces jamais atteintes, 67 combles ou recoins fermés (légers).

| butin hors de portée : cause | bâtiments anciens | bâtiments fabriqués |
|---|---|---|
| derrière un mur ou une clôture | 218 | 124 |
| trop loin de toute case où l'on tient debout | 64 | 32 |
| un meuble bouche le passage | 0 | 9 |

**Ce qui est sain** : aucun défaut d'accès dans avion_ecrase, base_sentinelle, carriere, casse, ferme_vent, oasis, observatoire, plages, routes_postes, zx_bord_route, zz_egouts.

### Par lieu

| lieu | bâtiments | conteneurs | hors de portée | pièces jamais atteintes | combles fermés |
|---|---|---|---|---|---|
| mirage | 126 | 1147 | 164 | 55 | 6 |
| tcherno | 224 | 5888 | 73 | 19 | 11 |
| belcourt | 77 | 1276 | 40 | 5 | 4 |
| marbois | 53 | 763 | 40 | 5 | 1 |
| valmont | 78 | 1232 | 33 | 4 | 1 |
| port | 86 | 1745 | 32 | 4 | 4 |
| clairval | 91 | 1500 | 25 | 5 | 4 |
| maritime | 5 | 246 | 13 | 4 | 11 |
| zz_decouvertes | 0 | 1496 | 4 | 0 | 0 |
| bunkers | 16 | 392 | 3 | 2 | 3 |
| port_quais | 39 | 58 | 3 | 1 | 0 |
| radio | 25 | 806 | 3 | 2 | 2 |
| vertigny | 52 | 1311 | 3 | 11 | 0 |
| petits_lieux | 217 | 1073 | 2 | 0 | 0 |
| silo | 11 | 265 | 2 | 1 | 1 |
| hameaux | 134 | 1017 | 2 | 0 | 8 |
| arctique | 26 | 520 | 2 | 10 | 0 |
| chateau | 2 | 61 | 1 | 0 | 0 |
| barrage | 2 | 49 | 1 | 2 | 1 |
| prison | 43 | 411 | 1 | 2 | 1 |
| gares | 10 | 224 | 0 | 2 | 4 |
| industrie_lieux | 7 | 98 | 0 | 1 | 0 |
| aerodrome | 17 | 538 | 0 | 2 | 1 |
| camping | 25 | 146 | 0 | 1 | 1 |
| gaz | 19 | 307 | 0 | 2 | 2 |

### Les pires exemples

| x y z | lieu | rang | défaut | bâtiment | détail |
|---|---|---|---|---|---|
| -1871 73 345 | maritime | grave | pièce jamais atteinte | plateforme | 124 cases au sol (124 en tout), boîte [-1876, 73, 338, -1864, 73, 351] : aucune ouverture à pied |
| -1881 116 329 | maritime | grave | butin hors de portée | plateforme | t5_caisse_optiques : derrière un mur ou une clôture (case atteinte la plus proche à 4.5) |
| -1413 77 -976 | silo | grave | butin hors de portée | silo_missile | t5_caisse_transmissions : derrière un mur ou une clôture (case atteinte la plus proche à 3.5) |
| -1449 93 -893 | silo | grave | pièce jamais atteinte | silo_ergols | 28 cases au sol (28 en tout), boîte [-1450, 93, -897, -1448, 93, -888] : aucune ouverture à pied |
| -1494 86 -72 | marbois | grave | pièce jamais atteinte | ancien_m1236_1657 | 42 cases au sol (42 en tout), boîte [-1498, 86, -75, -1490, 86, -69] : aucune ouverture à pied |
| -1494 86 -69 | marbois | grave | butin hors de portée | ancien_m1236_1657 | t2_armoire : derrière un mur ou une clôture (case atteinte la plus proche à 2.9) |
| -1435 78 470 | port_quais | grave | pièce jamais atteinte | grue_quai | 16 cases au sol (16 en tout), boîte [-1437, 78, 468, -1433, 78, 472] : aucune ouverture à pied |
| -1433 78 469 | port_quais | grave | butin hors de portée | grue_quai | t2_caisse_outils : derrière un mur ou une clôture (case atteinte la plus proche à 3.7) |
| -1057 81 157 | bunkers | grave | butin hors de portée | mine_combe | t3_malle_pompier : derrière un mur ou une clôture (case atteinte la plus proche à 4.5) |
| -1468 76 644 | port | grave | pièce jamais atteinte | ancien_m1236_1657 | 42 cases au sol (42 en tout), boîte [-1472, 76, 641, -1464, 76, 647] : aucune ouverture à pied |
| -1468 76 641 | port | grave | butin hors de portée | ancien_m1236_1657 | t2_armoire : derrière un mur ou une clôture (case atteinte la plus proche à 2.9) |
| -1065 97 1231 | chateau | grave | butin hors de portée | chateau_ruines | t3_sac_secours : derrière un mur ou une clôture (case atteinte la plus proche à 3.5) |
| -279 71 1018 | petits_lieux | grave | butin hors de portée | petit_station_service | t1_poubelle_metal : derrière un mur ou une clôture (case atteinte la plus proche à 2.9) |
| -261 79 1026 | hameaux | grave | butin hors de portée | ancien_127_588 | t1_caisses_biere : derrière un mur ou une clôture (case atteinte la plus proche à 3.1) |
| -486 71 1458 | tcherno | grave | butin hors de portée | ville_mairie | t2_sacoche : derrière un mur ou une clôture (case atteinte la plus proche à 2.9) |
| -320 66 1519 | tcherno | grave | butin hors de portée | urbain_arbre_pont | t1_caisses_biere : derrière un mur ou une clôture (case atteinte la plus proche à 4.6) |
| -384 78 1635 | tcherno | grave | pièce jamais atteinte | ancien_m313_1811 | 78 cases au sol (78 en tout), boîte [-390, 78, 1630, -378, 79, 1639] : aucune ouverture à pied |
| -379 98 1632 | tcherno | grave | butin hors de portée | ancien_m313_1811 | t3_sac_tactique : trop loin de toute case où l'on tient debout (case atteinte la plus proche à 99.0) |
| 256 87 -626 | bunkers | grave | pièce jamais atteinte | bunker_pic | 23 cases au sol (35 en tout), boîte [251, 87, -629, 260, 88, -622] : aucune ouverture à pied |
| 261 86 -629 | bunkers | grave | butin hors de portée | bunker_pic | t5_caisse_optiques : derrière un mur ou une clôture (case atteinte la plus proche à 4.6) |

### Les modèles fautifs et où corriger

| bâtiment (modèle) | défauts | lesquels | où corriger |
|---|---|---|---|
| ancien_m1236_1657 | 261 | butin hors de portée × 232, pièce jamais atteinte × 29 | modèle de l'ancienne carte : `outils/ile/anciennes/catalogue.py` (le réparer ou l'écarter), posé par `outils/ile/villes/_anciens.py` |
| desert_maison_medina | 42 | butin hors de portée × 28, pièce jamais atteinte × 14 | outils/ile/batiments/desert_maisons.py, fonction `desert_maison_medina` |
| desert_fort | 41 | butin hors de portée × 24, pièce jamais atteinte × 17 | outils/ile/batiments/desert_fort.py, fonction `desert_fort` |
| desert_palais | 36 | butin hors de portée × 29, pièce jamais atteinte × 7 | outils/ile/batiments/desert_palais.py, fonction `desert_palais` |
| desert_souk_allee | 21 | butin hors de portée × 16, pièce jamais atteinte × 5 | outils/ile/batiments/desert_souk.py, fonction `desert_souk_allee` |
| ancien_m313_1811 | 20 | butin hors de portée × 14, pièce jamais atteinte × 6 | modèle de l'ancienne carte : `outils/ile/anciennes/catalogue.py` (le réparer ou l'écarter), posé par `outils/ile/villes/_anciens.py` |
| ancien_1346_36 | 18 | butin hors de portée × 17, pièce jamais atteinte × 1 | modèle de l'ancienne carte : `outils/ile/anciennes/catalogue.py` (le réparer ou l'écarter), posé par `outils/ile/villes/_anciens.py` |
| plateforme | 16 | butin hors de portée × 13, pièce jamais atteinte × 3 | outils/ile/batiments/maritime_plateforme.py, fonction `plateforme` |
| desert_maison_potier | 14 | butin hors de portée × 11, pièce jamais atteinte × 3 | outils/ile/batiments/desert_maisons.py, fonction `desert_maison_potier` |
| desert_tour_guet | 13 | butin hors de portée × 11, pièce jamais atteinte × 2 | outils/ile/batiments/desert_publics.py, fonction `desert_tour_guet` |
| ancien_1632_190 | 12 | butin hors de portée × 10, pièce jamais atteinte × 2 | modèle de l'ancienne carte : `outils/ile/anciennes/catalogue.py` (le réparer ou l'écarter), posé par `outils/ile/villes/_anciens.py` |
| ancien_1704_13 | 8 | butin hors de portée × 7, pièce jamais atteinte × 1 | modèle de l'ancienne carte : `outils/ile/anciennes/catalogue.py` (le réparer ou l'écarter), posé par `outils/ile/villes/_anciens.py` |
| vertigny_hotel | 5 | pièce jamais atteinte × 4, butin hors de portée × 1 | outils/ile/batiments/vertigny_hotel.py, fonction `vertigny_hotel` |
| desert_sabat | 5 | butin hors de portée × 3, pièce jamais atteinte × 2 | outils/ile/batiments/desert_rue.py, fonction `desert_sabat` |
| grue_quai | 4 | butin hors de portée × 3, pièce jamais atteinte × 1 | outils/ile/batiments/maritime_quai.py, fonction `grue_quai` |
| arctique_carburant | 4 | pièce jamais atteinte × 4 | outils/ile/batiments/arctique_carburant.py, fonction `arctique_carburant` |
| ville_mairie | 4 | pièce jamais atteinte × 2, butin hors de portée × 2 | outils/ile/batiments/ville_mairie.py, fonction `ville_mairie` |
| urbain_arbre_pont | 4 | pièce jamais atteinte × 2, butin hors de portée × 2 | outils/ile/batiments/urbain_arbre_pont.py, fonction `urbain_arbre_pont` |
| amenagement_zz_decouvertes | 4 | butin hors de portée × 4 | — |
| mine_combe | 3 | butin hors de portée × 2, pièce jamais atteinte × 1 | outils/ile/batiments/bunker_mine.py, fonction `mine_combe` |

- **`ancien_m1236_1657`** (maison de 9 × 14, deux niveaux) : vérifié bloc par bloc sur la copie de −826 78 −927 (Belcourt). L'escalier extérieur a sa première marche à y 75, sur un pilier de pierre ; le sol est à y 72. Il manque les deux marches du bas : on ne monte pas, l'étage (8 conteneurs) et le toit sont perdus, dans toutes les copies. À corriger dans le modèle repris (`outils/ile/anciennes/catalogue.py` : le modèle est coupé deux blocs trop haut, ou posé deux blocs trop haut) ou en ajoutant deux marches à la pose (`outils/ile/villes/_anciens.py`).
- **Médina de Mirage** (`desert_maison_medina`, `desert_fort`, `desert_palais`, `desert_souk_allee`) : des portes s'ouvrent sur le mur de la maison voisine (voir aussi « porte murée d'un côté » au contrôle 1) : vérifié en 1203 72 269. Les maisons sont posées trop serrées (`outils/ile/villes/mirage.py`).
- **`ancien_m313_1811`** (tour de Tcherno, −393 67 1629) : la cage d'escalier monte bien, mais à chaque étage la porte donne sur un vide de trois blocs avant la dalle de l'aile voisine (les 7 « portes sur le vide » du contrôle 1) : cinq dalles et leur butin ne s'atteignent qu'en sautant en courant. Il manque sans doute une passerelle (bloc de l'ancienne carte non repris).
- **`ancien_1346_36`** (Mirage, 1404 67 200) : la pièce de gauche du rez-de-chaussée n'a aucune porte ; son échelle mène à l'étage, lui aussi fermé.
- Les autres : voir la colonne « où corriger ».

**Fausses alertes écartées** : l'intérieur des conteneurs fermés du port (voulu) ; les bunkers et les salles à carte (leur grande porte s'ouvre avec une carte : comptée ouverte) ; les miradors (escaliers à garde-corps) ; un tag sur le mur en haut d'une échelle (`ancien_m259_1721`, compté à tort « bouché » au premier passage) ; les combles de moins de 30 cases sans butin (rangés « légers »).

**Limites** : le marcheur ne saute pas par-dessus un vide, ne monte pas sur un meuble pour atteindre plus haut et ne casse pas les vitres : un « hors de portée » rangé « moyen » (case atteinte à moins de 2,5 blocs, mais un mur entre les deux) peut s'atteindre en vrai par une fenêtre. Les « graves » sont sûrs.

## 3. Meubles au mur

**Méthode** : pour les meubles qui vont contre un mur (étagères, armoires, casiers, bibliothèques, réfrigérateurs, classeurs, meubles de cuisine, lavabos, toilettes…), le côté opposé à leur face (`facing`) est-il un mur, un autre meuble, ou rien ? Pour les objets accrochés (meubles hauts, hottes, armoires à pharmacie, radiateurs, tableaux…), y a-t-il un mur derrière ? Les meubles renversés ou cassés ne sont pas jugés. La convention « le dos est à l'opposé de la face » a été vérifiée sur tous les modèles : dos 13423, rien 2593, cote 633, face 535.

**Chiffres** : 17 308 meubles jugés, 1606 défauts (81 graves, 482 moyens, 1043 légers).

| famille | bâtiments | jugés | bien placés |  | le reste |
|---|---|---|---|---|---|
| meubles à adosser | ancien | 1698 | 1693 | 100 % | de profil contre un mur 5 |
| meubles à adosser | fabriqué | 8952 | 7938 | 89 % | en rangée au milieu de la pièce 547, au milieu de la pièce 297, de profil contre un mur 146, tourné vers le mur 12, dos au mur, face murée 1 |
| objets accrochés | ancien | 1051 | 1042 | 99 % | dos au mur, face murée 8, accroché à rien 1 |
| objets accrochés | fabriqué | 1737 | 1664 | 96 % | accroché à rien 72, dos au mur, face murée 1 |
| rayons de magasin | ancien | 1 | 1 | 100 % |  |
| rayons de magasin | fabriqué | 309 | 149 | 48 % | au milieu de la pièce 159, de profil contre un mur 1 |
| lits | ancien | 912 | 750 | 82 % | au milieu de la pièce 162 |
| lits | fabriqué | 1563 | 1406 | 90 % | au milieu de la pièce 157 |
| bureaux | ancien | 38 | 35 | 92 % | au milieu de la pièce 3 |
| bureaux | fabriqué | 921 | 529 | 57 % | au milieu de la pièce 392 |

| défaut | rang | nombre |
|---|---|---|
| rangée de meubles au milieu de la pièce | leger | 547 |
| lit au milieu de la pièce | leger | 319 |
| meuble au milieu de la pièce | moyen | 297 |
| case invisible manquante | leger | 159 |
| meuble de profil contre un mur | moyen | 151 |
| objet mural sans mur | grave | 56 |
| meuble emmuré | moyen | 22 |
| hotte sans mur au-dessus d'un îlot de cuisine | leger | 17 |
| lit coupé en deux | grave | 10 |
| meuble tourné vers le mur | moyen | 8 |
| coupé | grave | 6 |
| en l'air | grave | 5 |
| meuble tourné vers le mur | grave | 4 |
| à moitié dans le vide | moyen | 3 |
| coupé | moyen | 1 |
| meuble de profil contre un mur | leger | 1 |

**Ce qui est sain** : **les bâtiments de l'ancienne carte** — presque tous leurs meubles sont dos au mur (ligne « ancien » du tableau). Un rayonnage dos à dos, un îlot de cuisine, une rangée de bibliothèques ou de baies de serveurs au milieu d'une salle sont comptés normaux (« rangée », léger). Les bureaux et les rayons de magasin au milieu d'une pièce ne sont pas comptés comme défauts.

### Par type de meuble (les plus touchés)

| meuble | défauts | lesquels |
|---|---|---|
| etagere_archives | 39 | meuble au milieu de la pièce × 23, meuble de profil contre un mur × 16 |
| cuisine_meuble_haut | 34 | objet mural sans mur × 34 |
| meuble_tele | 25 | meuble au milieu de la pièce × 19, meuble de profil contre un mur × 6 |
| armoire_chambre | 25 | meuble de profil contre un mur × 23, meuble au milieu de la pièce × 1, à moitié dans le vide × 1 |
| lavabo_colonne | 23 | meuble au milieu de la pièce × 11, meuble de profil contre un mur × 9, meuble tourné vers le mur × 3 |
| casier_militaire | 20 | meuble au milieu de la pièce × 18, meuble tourné vers le mur × 1, meuble de profil contre un mur × 1 |
| bibliotheque | 20 | meuble au milieu de la pièce × 18, meuble emmuré × 1, meuble de profil contre un mur × 1 |
| classeur_metal | 19 | meuble au milieu de la pièce × 17, meuble de profil contre un mur × 2 |
| toilettes | 11 | meuble de profil contre un mur × 6, meuble au milieu de la pièce × 4, meuble emmuré × 1 |
| lit_superpose | 10 | lit coupé en deux × 10 |
| t2_commode | 10 | meuble de profil contre un mur × 5, meuble au milieu de la pièce × 5 |
| t3_armoire_chambre | 10 | meuble de profil contre un mur × 8, meuble au milieu de la pièce × 2 |
| etagere_garage | 10 | meuble de profil contre un mur × 6, meuble au milieu de la pièce × 4 |
| tag_mur | 9 | meuble emmuré × 8, objet mural sans mur × 1 |
| etagere_conserves | 9 | meuble au milieu de la pièce × 5, meuble de profil contre un mur × 4 |
| etagere_militaire | 9 | meuble de profil contre un mur × 8, meuble au milieu de la pièce × 1 |

### Par lieu

| lieu | graves | moyens | légers | rangée de meubles au milieu de la pièce | lit au milieu de la pièce | meuble au milieu de la pièce | case invisible manquante | meuble de profil contre un mur | objet mural sans mur | meuble emmuré | hotte sans mur au-dessus d'un îlot de cuisine |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vertigny | 41 | 124 | 274 | 244 | 13 | 97 | 3 | 23 | 39 | 3 | 14 |
| mirage | 11 | 49 | 52 | 21 | 30 | 33 | 1 | 16 | 4 |  |  |
| radio | 7 | 54 | 85 | 76 | 9 | 20 |  | 33 | 2 |  |  |
| prison | 6 | 29 | 19 | 15 | 4 | 16 |  | 8 | 3 | 5 |  |
| tcherno | 3 | 25 | 123 | 11 | 30 | 16 | 80 | 6 | 1 | 3 | 1 |
| petits_lieux | 3 | 12 | 10 | 3 | 7 | 5 |  | 7 | 3 |  |  |
| arctique | 2 | 10 | 17 | 7 | 10 | 8 |  | 2 | 1 |  |  |
| gares | 2 | 12 | 9 | 6 | 2 | 3 | 1 | 8 |  |  |  |
| bunkers | 1 | 26 | 116 | 49 | 67 | 19 |  | 7 | 1 |  |  |
| silo | 1 | 25 | 38 | 23 | 14 | 12 |  | 5 |  |  | 1 |
| clairval | 1 | 17 | 44 | 1 | 23 | 11 | 20 | 4 | 1 | 2 |  |
| aerodrome | 1 | 20 | 37 | 15 | 20 | 10 | 2 | 8 |  | 2 |  |
| marbois | 1 | 4 | 10 | 3 | 2 | 1 | 5 | 3 |  |  |  |
| gaz | 1 | 3 | 8 | 8 |  | 3 |  |  | 1 |  |  |
| hameaux | 0 | 6 | 37 |  | 33 | 3 | 4 | 3 |  |  |  |
| valmont | 0 | 5 | 32 |  | 17 | 4 | 15 | 1 |  |  |  |

### Les pires exemples

| x y z | lieu | rang | défaut | bâtiment | détail |
|---|---|---|---|---|---|
| -452 71 -1394 | arctique | grave | lit coupé en deux | arctique_hangar | lit_superpose : une moitié seule (un bloc de long), l'autre moitié manque |
| 1198 73 389 | mirage | grave | lit coupé en deux | ancien_23_m93 | lit_superpose : une moitié seule (un bloc de long), l'autre moitié manque |
| 1553 83 -1022 | prison | grave | lit coupé en deux | prison_porte | lit_superpose : une moitié seule (un bloc de long), l'autre moitié manque |
| -1407 72 -956 | silo | grave | meuble tourné vers le mur | silo_missile | baie_serveurs_ouverte : sa face est contre un mur, son dos à l'air |
| -1282 84 -157 | marbois | grave | meuble tourné vers le mur | auberge_bois | armoire : sa face est contre un mur, son dos à l'air |
| -1214 85 -186 | gares | grave | coupé | gare_halte_bois | etagere_garage : 2 case(s) sur 4 ; à la place : spruce_planks |
| -814 64 1632 | petits_lieux | grave | objet mural sans mur | poste_barrage_routier | armoire_pharmacie : rien derrière lui (vide) |
| -271 71 -1398 | arctique | grave | objet mural sans mur | arctique_labo | radiateur_mural : rien derrière lui (vide) |
| -423 71 1534 | tcherno | grave | coupé | ancien_m267_1852 | etagere_garage : 2 case(s) sur 4 ; à la place : stone_bricks |
| -326 75 1533 | tcherno | grave | objet mural sans mur | urbain_arbre_pont | radiateur_mural : rien derrière lui (vide) |
| -151 66 1485 | tcherno | grave | coupé | ancien_m142_1737 | etagere_garage : 2 case(s) sur 4 ; à la place : stone_bricks |
| 62 81 -891 | aerodrome | grave | meuble tourné vers le mur | aero_terminal | etagere_archives : sa face est contre un mur, son dos à l'air |
| 275 79 -594 | bunkers | grave | objet mural sans mur | bunker_pic | armoire_pharmacie : rien derrière lui (vide) |
| 137 79 364 | clairval | grave | objet mural sans mur | ville_mairie | miroir_mural : rien derrière lui (vide) |
| 315 79 340 | vertigny | grave | objet mural sans mur | ville_tour | cuisine_meuble_haut : rien derrière lui (vide) |
| 323 86 243 | vertigny | grave | objet mural sans mur | ville_residence_l | cuisine_meuble_haut : rien derrière lui (vide) |
| 349 79 247 | vertigny | grave | objet mural sans mur | vertigny_hopital | armoire_pharmacie : rien derrière lui (vide) |
| 357 99 154 | vertigny | grave | objet mural sans mur | ville_gradins | cuisine_meuble_haut : rien derrière lui (vide) |
| 475 71 423 | vertigny | grave | coupé | ville_tour_mince | etagere_garage : 2 case(s) sur 4 ; à la place : enduit_blanc |
| 475 85 413 | vertigny | grave | objet mural sans mur | ville_tour_mince | cuisine_meuble_haut : rien derrière lui (vide) |

### Les modèles fautifs et où corriger

| bâtiment (modèle) | défauts | lesquels | où corriger |
|---|---|---|---|
| radio_tour_logements | 30 | meuble de profil contre un mur × 26, en l'air × 2, objet mural sans mur × 2 | outils/ile/batiments/industrie_radio_immeubles.py, fonction `radio_tour_logements` |
| ville_tour | 29 | objet mural sans mur × 15, meuble au milieu de la pièce × 8, meuble de profil contre un mur × 6 | outils/ile/batiments/ville_habitations.py, fonction `ville_tour` |
| desert_fort | 26 | meuble au milieu de la pièce × 17, meuble de profil contre un mur × 7, objet mural sans mur × 2 | outils/ile/batiments/desert_fort.py, fonction `desert_fort` |
| ville_residence_l | 25 | meuble au milieu de la pièce × 14, objet mural sans mur × 10, meuble emmuré × 1 | outils/ile/batiments/ville_moderne.py, fonction `ville_residence_l` |
| silo_missile | 22 | meuble au milieu de la pièce × 9, meuble tourné vers le mur × 9, meuble de profil contre un mur × 4 | outils/ile/batiments/militaire_silo.py, fonction `silo_missile` |
| ville_mairie | 18 | meuble au milieu de la pièce × 14, meuble de profil contre un mur × 3, objet mural sans mur × 1 | outils/ile/batiments/ville_mairie.py, fonction `ville_mairie` |
| mine_combe | 15 | meuble au milieu de la pièce × 10, meuble de profil contre un mur × 5 | outils/ile/batiments/bunker_mine.py, fonction `mine_combe` |
| vertigny_art_deco | 15 | meuble au milieu de la pièce × 15 | outils/ile/batiments/vertigny_centre.py, fonction `vertigny_art_deco` |
| radio_foyer | 13 | meuble au milieu de la pièce × 7, meuble de profil contre un mur × 3, en l'air × 3 | outils/ile/batiments/industrie_radio_immeubles.py, fonction `radio_foyer` |
| vertigny_bibliotheque | 12 | meuble au milieu de la pièce × 9, meuble de profil contre un mur × 2, meuble emmuré × 1 | outils/ile/batiments/vertigny_public.py, fonction `vertigny_bibliotheque` |
| ville_tour_mince | 12 | objet mural sans mur × 8, meuble au milieu de la pièce × 2, coupé × 1 | outils/ile/batiments/ville_moderne.py, fonction `ville_tour_mince` |
| bunker_pic | 11 | meuble au milieu de la pièce × 9, meuble de profil contre un mur × 1, objet mural sans mur × 1 | outils/ile/batiments/bunker_pic.py, fonction `bunker_pic` |
| ville_petits_bureaux | 11 | meuble de profil contre un mur × 6, meuble au milieu de la pièce × 4, objet mural sans mur × 1 | outils/ile/batiments/ville_habitations.py, fonction `ville_petits_bureaux` |
| conserverie | 10 | meuble au milieu de la pièce × 6, meuble de profil contre un mur × 4 | outils/ile/batiments/industrie_usines.py, fonction `conserverie` |
| vertigny_grand_magasin | 10 | meuble au milieu de la pièce × 10 | outils/ile/batiments/vertigny_commerce.py, fonction `vertigny_grand_magasin` |
| ville_gradins | 9 | meuble au milieu de la pièce × 8, objet mural sans mur × 1 | outils/ile/batiments/ville_moderne.py, fonction `ville_gradins` |

Le contrôle existant `outils/ile/poses_meubles.py` (« flotte / sans mur / coupé ») ne juge que les meubles de `meubles2` : il faut y ajouter les meubles à adosser de cette liste (`GROUPES` de `c3_meubles.py`).

**Vérifié à la main** : `silo_missile` −1422 72 −956 (baies de serveurs tournées vers le mur de serveurs, dos visible depuis l'allée) ; `hangar_charpente` −1537 70 600 (étagère à une case du mur) ; `silo_missile` −1418 82 −943 (toilettes à une case du mur du fond) ; `arctique_labo` −271 71 −1398 (radiateur mural au milieu de la pièce) ; `poste_barrage_routier` −814 64 1632 (armoire à pharmacie murale posée dehors, sans mur) ; `radio_foyer` 1197 98 1270 (évier au-dessus du vide de la cage d'escalier) ; `gare_halte_bois` −1214 85 −186 (étagère de garage à moitié dans la cloison) ; `arctique_hangar` −452 71 −1394 (demi-lit superposé seul).

**À savoir (léger, invisible)** : 159 meubles de butin des bâtiments anciens (bibliothèques, étagères de garage) n'ont pas leurs cases invisibles du haut : le modèle se voit en entier, mais on passe à travers le haut du meuble. Elles n'étaient pas dans l'ancienne carte ; à ajouter à la reprise (`outils/ile/anciennes/reprise.py`, là où les conteneurs sont notés).

**Fausses alertes écartées** : casiers de mineur pendus au plafond (salle des pendus) ; casiers de pêche (des nasses, dehors) ; hotte pendue au-dessus d'un îlot de cuisine (léger) ; lits posés par moitiés. Doute : 6 des 10 « lits coupés en deux » sont dans un bâtiment ancien de Mirage (`ancien_23_m93`, 1198 73 389), où des moitiés de lit superposé sont empilées, peut-être exprès ; les 4 autres (hangar arctique, porte de la prison) sont de vraies moitiés de lit.

## 4. Échelle des objets

**Méthode** : la taille de chaque modèle est mesurée dans ses fichiers (modèles OBJ et JSON du dépôt, toutes les cases d'un objet de plusieurs blocs réunies), en blocs. Le joueur fait 0,6 de large et 1,8 de haut. Puis chaque véhicule posé dans le monde est compté, par lieu. 423 modèles mesurés.

### Les véhicules

| sorte | modèles posés | posés sur la carte | longueur | largeur | hauteur | verdict |
|---|---|---|---|---|---|---|
| voiture | 24 | 598 | 2.9 à 6.1 | 1.5 à 3.1 | 0.8 à 2.4 | **trop petit** : epave_bleue, epave_brulee, epave_retournee, epave_rouge, voiture_couchee |
| vélo couché | 1 | 197 | 1.9 à 1.9 | 1.0 à 1.0 | 0.4 à 0.4 | bon |
| petit engin | 5 | 144 | 1.8 à 3.0 | 0.8 à 2.0 | 0.8 à 2.0 | bon |
| fourgon, caravane | 8 | 114 | 6.2 à 6.8 | 2.9 à 3.2 | 2.4 à 2.8 | bon |
| wagonnet | 8 | 81 | 1.0 à 1.9 | 0.9 à 1.1 | 0.8 à 1.2 | bon |
| aéronef (en morceaux) | 22 | 65 | 1.5 à 7.6 | 0.6 à 4.2 | 0.1 à 3.8 | bon |
| bateau | 11 | 46 | 2.2 à 6.8 | 0.8 à 4.8 | 0.6 à 3.1 | **trop petit** : barque_buche |
| deux-roues | 1 | 38 | 3.4 à 3.4 | 2.1 à 2.1 | 1.3 à 1.3 | bon |
| bus | 4 | 35 | 6.6 à 6.6 | 3.2 à 3.2 | 2.2 à 2.2 | **trop petit** : vehicules_bus_bleu, vehicules_bus_jaune, vehicules_bus_rouge, vehicules_bus_vert |
| camion | 5 | 22 | 6.3 à 6.9 | 2.8 à 3.1 | 2.5 à 2.9 | bon |
| tracteur | 9 | 19 | 4.2 à 4.8 | 2.5 à 2.7 | 2.5 à 3.0 | bon |
| semi-remorque (en morceaux) | 4 | 15 | 3.8 à 5.6 | 3.5 à 3.8 | 2.6 à 2.9 | bon |
| auto tamponneuse | 1 | 14 | 1.1 à 1.1 | 1.1 à 1.1 | 2.0 à 2.0 | bon |
| autocar (en morceaux) | 2 | 4 | 4.9 à 5.4 | 2.7 à 2.9 | 3.0 à 3.0 | bon |

**Les trop petits, un par un** :

| modèle | long × large × haut | cases | posés | où | ce qui ne va pas |
|---|---|---|---|---|---|
| heralisz_utils:epave_brulee | 3.1 × 1.6 × 0.8 | 1 | 74 | tcherno (15), casse (14), radio (8), clairval (7), belcourt (6), marbois (5) | longueur 3.1 < 3.8, hauteur 0.8 < 1.2 |
| heralisz_utils:epave_rouge | 2.9 × 1.8 × 1.0 | 1 | 72 | casse (20), tcherno (13), belcourt (11), marbois (6), hameaux (5), clairval (5) | longueur 2.9 < 3.8, hauteur 1.0 < 1.2 |
| heralisz_utils:epave_bleue | 3.0 × 1.8 × 1.0 | 1 | 55 | tcherno (14), casse (13), marbois (6), port (6), clairval (5), hameaux (4) | longueur 3.0 < 3.8, hauteur 1.0 < 1.2 |
| heralisz_utils:epave_retournee | 2.9 × 1.8 × 0.9 | 1 | 24 | zx_bord_route (8), casse (7), petits_lieux (4), port (1), tcherno (1), industrie_lieux (1) | longueur 2.9 < 3.8, hauteur 0.9 < 1.2 |
| heraliz_decors:barque_buche | 2.2 × 0.8 × 0.6 | 1 | 19 | port_quais (5), port (4), tcherno (4), petits_lieux (2), marbois (1), belcourt (1) | longueur 2.2 < 2.5, largeur 0.8 < 0.9 |
| heraliz_loot:vehicules_bus_bleu | 6.6 × 3.2 × 2.2 | 67 | 14 | vertigny (6), tcherno (2), aerodrome (2), prison (2), radio (2) | longueur 6.6 < 8.0, hauteur 2.2 < 2.6 |
| heraliz_loot:vehicules_bus_vert | 6.6 × 3.2 × 2.2 | 67 | 12 | petits_lieux (5), aerodrome (2), radio (2), port (1), clairval (1), zx_bord_route (1) | longueur 6.6 < 8.0, hauteur 2.2 < 2.6 |
| heraliz_loot:vehicules_bus_jaune | 6.6 × 3.2 × 2.2 | 67 | 8 | zx_bord_route (3), tcherno (2), radio (2), aerodrome (1) | longueur 6.6 < 8.0, hauteur 2.2 < 2.6 |
| heralisz_utils:voiture_couchee | 2.9 × 1.5 × 1.4 | 1 | 1 | oasis (1) | longueur 2.9 < 3.8, largeur 1.5 < 1.6 |
| heraliz_loot:vehicules_bus_rouge | 6.6 × 3.2 × 2.2 | 67 | 1 | aerodrome (1) | longueur 6.6 < 8.0, hauteur 2.2 < 2.6 |

- **Épaves de voitures** (`heralisz_utils:epave_*`, 226 posées) : c'est le défaut vu par le propriétaire. Modèle d'une seule case, 60 % de la taille des vraies voitures. Modèles : `modules/monde/src/client/resources/assets/heralisz_utils/models/block/epaves/*.obj`. Posées par `outils/ile/villes/_jardins.py` (`EPAVES`, ligne 12), `villes/casse.py` (ligne 34), `batiments/industrie_carriere.py` (lignes 303 et 315), `villes/oasis.py`, `villes/_ouest.py`, `villes/radio.py`, `villes/gaz.py`, `villes/industrie_lieux.py`, `batiments/bunker_mine.py`. Deux façons de corriger : refaire les épaves à l'échelle (×1,6, sur plusieurs cases, comme `heraliz_decors:voiture_accidentee`, 4,5 × 2,1 × 1,3), ou les remplacer à la pose par les voitures à fouiller, qui sont bonnes.
- **Bus** (35 posés) : 6,6 de long et 2,2 de haut ; un vrai bus ferait environ 10 × 2,6 × 3. Moyen : il reste plus haut que le joueur, mais c'est un minibus. Modèle : `modules/monde/outils/rue2/vehicules.py`, classe `Bus`.
- Barque creusée (`barque_buche`, 2,2 de long) : petite, mais c'est un tronc creusé : léger.
- **Véhicules en blocs de l'ancienne carte** : aucun bâtiment ancien posé n'est une voiture en blocs. Un seul aéronef en blocs a été trouvé (modèle `ancien_327_m905`, Base Sentinelle, 959 89 −548, 23 × 18 de large) : à l'échelle. Il n'y a pas de recherche automatique des véhicules en blocs (voir « non contrôlé »).

**Ce qui est sain** : les voitures à fouiller (4,8 à 5,8 de long, 2,7 à 3,1 de large, 1,8 à 2,0 de haut), camionnettes, ambulance, camions, citernes, tracteurs, caravane, motos, chenillette, hélicoptères, avions et barques sont à l'échelle.

### Les objets à taille humaine

276 sortes d'objets posés ont été mesurées ; 258 sont dans leur gabarit (chaises 0,9 à 1,3 de haut, tables 0,8 à 1, lits 2 de long, portes 1 × 2, bancs, poubelles, boîtes aux lettres, abribus, cabine, panneaux…).

| objet | sorte | long × large × haut | posés | remarque |
|---|---|---|---|---|
| heraliz_decors:toilettes_sales | toilettes | 0.84 × 0.62 × 1.31 | 370 | hauteur 1.31 hors de 0.6–1.3 |
| heraliz_decors:table_chevet | table basse | 0.68 × 0.66 × 1.12 | 339 | hauteur 1.12 hors de 0.2–0.8 |
| heraliz_decors:poubelle_bureau | corbeille | 0.85 × 0.62 × 0.62 | 121 | longueur 0.85 hors de 0.2–0.6 |
| heraliz_decors:rayonnage_boutique | étagère, rayon | 1.00 × 0.73 × 1.00 | 45 | hauteur 1.00 hors de 1.4–2.5 |
| heraliz_decors:table_tactique | table | 1.93 × 0.88 × 1.75 | 42 | hauteur 1.75 hors de 0.6–1.2 |
| heraliz_decors:bureau_militaire | bureau | 1.96 × 0.91 × 1.61 | 33 | hauteur 1.61 hors de 0.6–1.5 |
| heraliz_decors:table_navigation | table | 1.96 × 0.88 × 1.31 | 5 | hauteur 1.31 hors de 0.6–1.2 |
| heraliz_decors:table_autopsie | table | 1.90 × 0.87 × 1.25 | 4 | hauteur 1.25 hors de 0.6–1.2 |

Aucun n'est grave : la table tactique et le bureau militaire portent du matériel (d'où leur hauteur), la table de chevet a une lampe, la corbeille de bureau est un peu grosse (0,85 de long).

**Lampadaires de rue** (pied + mât + tête) : hauteur des colonnes 3 blocs × 13, 4 blocs × 60, 5 blocs × 693, 6 blocs × 63, 7 blocs × 24, 10 blocs × 1, 12 blocs × 15. La hauteur courante est 5 blocs : bonne échelle. Les colonnes de 10 et 12 sont les mâts d'éclairage de l'aérodrome et de la Base Sentinelle.

## 5. Grillages et clôtures

**Méthode** : toutes les colonnes de clôture à ciel ouvert (grillage, grillage haut, barbelés, barreaux, clôtures de bois, murets). Hauteur = du sol voisin le plus haut jusqu'au sommet (`grillage` = 1 bloc, `grillage_haut` = 1,5 bloc). Trou = deux bouts de grillage alignés à moins de 12 blocs, sans route, porte ni barrière entre les deux.

**Chiffres** : 15 855 colonnes de grillage à ciel ouvert ; **14 437 colonnes de grillage ou de barreaux sous 3 blocs**, dont 5 020 en zone militaire ou industrielle (une colonne = un bloc de long).

### Hauteur des grillages par lieu (nombre de colonnes ; un bloc de long chacune)

| lieu | 1 | 1,5 | 2 | 2,5 | 3 | 3,5 | 4 | 5 | 6 | sous 3 (avec les barreaux) | dont zone militaire | blocs empilés |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tcherno | 1411 | 273 | 326 | 464 | 100 | 2 |  |  |  | 2569 |  | grillage x1 : 1629, grillage+grillage_haut x2 : 935 |
| hameaux | 1460 | 369 | 141 | 169 | 29 |  | 8 |  |  | 2165 |  | grillage x1 : 1879, grillage+grillage_haut x2 : 286 |
| base_sentinelle | 9 | 926 |  |  |  |  | 421 | 329 | 11 | 973 | 973 | grillage_haut x1 : 926, barbeles x1 : 770 |
| clairval | 843 | 226 | 112 | 225 | 62 |  |  |  |  | 1468 |  | grillage x1 : 1060, grillage+grillage_haut x2 : 399 |
| port | 389 | 96 | 281 | 418 | 126 |  |  |  |  | 1303 |  | grillage+grillage_haut x2 : 853, grillage x1 : 454 |
| radio | 311 | 205 | 357 | 228 |  |  |  |  |  | 1134 | 1134 | grillage+grillage_haut x2 : 779, grillage x1 : 322 |
| valmont | 580 | 132 | 133 | 95 | 19 |  |  |  |  | 946 |  | grillage x1 : 729, grillage+grillage_haut x2 : 213 |
| aerodrome |  | 915 |  |  |  |  |  |  |  | 942 | 942 | grillage_haut x1 : 915 |
| prison |  |  |  |  | 11 | 700 |  |  | 84 | 3 | 3 | grillage+grillage_haut x3 : 706, barbeles x1 : 84 |
| silo |  | 676 | 1 |  |  |  |  |  |  | 683 | 683 | grillage_haut x1 : 677 |
| gaz |  | 88 | 319 | 224 |  |  |  |  |  | 632 | 632 | grillage+grillage_haut x2 : 631 |
| petits_lieux | 171 | 407 |  |  |  |  |  |  |  | 598 | 244 | grillage_haut x1 : 405, grillage x1 : 154 |
| belcourt | 138 | 89 | 13 |  |  |  |  |  |  | 240 |  | grillage x1 : 237, barbeles x1 : 3 |
| industrie_lieux |  | 43 | 22 | 116 |  |  |  |  |  | 181 | 181 | grillage+grillage_haut x2 : 181 |
| bunkers | 44 |  |  | 109 |  |  |  |  |  | 153 | 153 | grillage+grillage_haut x2 : 109, grillage x1 : 44 |
| marbois | 3 |  | 45 | 57 | 7 |  |  |  |  | 112 |  | grillage+grillage_haut x2 : 109, barbeles x1 : 3 |
| zx_bord_route | 69 |  |  |  |  |  |  |  |  | 69 |  | grillage x1 : 61, barbeles x1 : 8 |
| zz_egouts | 36 | 13 |  |  |  |  |  |  |  | 49 |  | grillage x1 : 48, barbeles x1 : 1 |
| gares |  |  | 18 | 26 | 2 |  |  |  |  | 80 |  | grillage+grillage_haut x2 : 46 |
| ferme_vent |  | 7 | 16 | 16 |  |  |  |  |  | 39 | 39 | grillage+grillage_haut x2 : 39 |
| mirage | 37 |  |  |  |  |  |  |  |  | 37 |  | grillage x1 : 37 |

Lecture : à l'aérodrome, toutes les colonnes font 1,5 bloc (un seul `grillage_haut`). Dans les villes et les hameaux, les grillages de 1 et 2 blocs sont des clôtures de jardin : moyen ou léger, à voir avec le propriétaire (il a parlé des zones militaires).

### Où la hauteur est écrite (à corriger là)

| fichier (dans `outils/ile/`) | fonction | ce qu'elle pose | lieux |
|---|---|---|---|
| `batiments/_militaire_lieu.py`, ligne 59 | `cloture(self, pts, trous=(), e="d:grillage_haut", barbeles=False)` | un seul `grillage_haut` (1,5) | silo, postes militaires, zones militaires |
| `batiments/_militaire_piste.py`, ligne 128 | `cloture(v, pts, y=1, trous=(), haut=1, e="d:grillage_haut")` | `haut=1` par défaut (1,5) ; la ligne 146 sait déjà empiler `d:grillage` dessous | aérodrome |
| `villes/base_sentinelle.py`, ligne 116 | `v.pose(a, haut(x, z), b, "d:grillage_haut")` | un seul bloc (1,5) | clôture extérieure de la Base Sentinelle |
| `batiments/militaire_aero_technique.py` (l. 156), `militaire_postes.py` (l. 313), `militaire_sentinelle_defense.py` (l. 397 à 401) | poses directes | un seul `grillage_haut` | aérodrome, postes, Sentinelle |
| `batiments/_industrie.py`, ligne 1385 | `cloture(s, pts, bas="d:grillage", haut="d:grillage_haut", trous=(), casse=.03)` | deux blocs (2,5) et 3 % de trous d'un bloc voulus | Gaz, Radio, industrie, bunkers |
| `villes/_urbain.py`, ligne 631 | `pile_cloture(nom, h)` | `grillage` = 1 bloc, `grillage_haut` = 2 blocs (2,5) | jardins des villes (`villes/_jardins.py`, lignes 211, 743, 786, 814, 856) |
| `batiments/prison_exterieur.py` (l. 30), `prison_enceinte.py` (l. 27 et 116) | muret + 2 × `d:grillage` + `d:grillage_haut` | 3,5 : **le bon modèle à recopier** | prison |

Le plus simple : dans les trois premières fonctions, empiler `d:grillage`, `d:grillage` puis `d:grillage_haut` (3,5 blocs), comme la prison.

### Trous hors portail

252 trous trouvés hors portail (25 graves, 23 moyens, 204 légers), plus 214 bouts de grillage qui s'arrêtent net sans rien en face (souvent contre un bâtiment : non comptés).

| lieu | portail ou voie (normal) | trou d'un bloc | trou de 2 à 11 blocs |
|---|---|---|---|
| hameaux | 6 | 7 | 31 |
| tcherno | 16 | 1 | 30 |
| radio | 1 | 23 | 8 |
| petits_lieux | 3 | 18 | 12 |
| port | 6 | 5 | 19 |
| valmont | 6 | 3 | 18 |
| clairval | 4 | 3 | 13 |
| industrie_lieux |  | 10 | 2 |
| gaz | 1 | 5 | 4 |
| bunkers |  | 7 | 1 |
| mirage |  | 5 | 1 |
| prison |  |  | 6 |
| base_sentinelle | 2 |  | 5 |
| ferme_vent |  | 3 | 1 |
| zx_bord_route | 1 | 3 |  |
| carriere |  | 2 | 1 |

Les trous d'un bloc de Gaz, Radio et des lieux d'industrie viennent du réglage `casse=.03` de `_industrie.cloture` (grillage abîmé exprès) : à garder ou à mettre à 0 selon le goût du propriétaire. Dans les villes, un trou de un à trois blocs est le plus souvent l'entrée du jardin (léger).

### Les pires exemples

| x y z | lieu | rang | défaut | bâtiment | détail |
|---|---|---|---|---|---|
| -198 97 287 | industrie_lieux | grave | grillage de moins de 3 blocs | — | 66 colonnes ici, hauteur 2.5 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de relais_radio |
| 923 92 -444 | base_sentinelle | grave | grillage de moins de 3 blocs | — | 47 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de sentinelle_mirador_acier |
| 1612 77 -1038 | prison | grave | trou dans le grillage | — | trou de 11 bloc(s) hors portail (sol : couche_herbe) |
| 1028 91 -683 | base_sentinelle | grave | trou dans le grillage | — | trou de 9 bloc(s) hors portail (sol : couche_sable) |
| 1241 77 1202 | radio | grave | grillage de moins de 3 blocs | — | 43 colonnes ici, hauteur 2.5 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de poste_electrique |
| 591 67 1241 | gaz | grave | grillage de moins de 3 blocs | — | 41 colonnes ici, hauteur 2.5 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de ancien_1175_1361 |
| -1452 89 -1022 | silo | grave | grillage de moins de 3 blocs | — | 40 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de silo_missile |
| -1332 89 -1021 | silo | grave | grillage de moins de 3 blocs | — | 39 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de sentinelle_mirador_acier |
| 1231 78 1182 | radio | grave | grillage de moins de 3 blocs | — | 39 colonnes ici, hauteur 1.6 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de poste_electrique |
| -201 76 -926 | aerodrome | grave | grillage de moins de 3 blocs | — | 36 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de ancien_1167_m607 |
| -179 76 -904 | aerodrome | grave | grillage de moins de 3 blocs | — | 36 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de ancien_213_m756 |
| 587 66 1423 | gaz | grave | grillage de moins de 3 blocs | — | 35 colonnes ici, hauteur 2.2 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de gaz_cuve_petite |
| 1044 69 725 | petits_lieux | grave | grillage de moins de 3 blocs | — | 34 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de poste_camp_onu |
| 919 93 -661 | base_sentinelle | grave | grillage de moins de 3 blocs | — | 34 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de sentinelle_mirador_beton |
| -1097 96 117 | bunkers | grave | grillage de moins de 3 blocs | — | 33 colonnes ici, hauteur 2.5 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de mine_combe |
| -221 97 279 | industrie_lieux | grave | grillage de moins de 3 blocs | — | 31 colonnes ici, hauteur 2.5 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de relais_radio |
| 517 81 646 | petits_lieux | grave | grillage de moins de 3 blocs | — | 26 colonnes ici, hauteur 1.5 bloc(s) (grillage_haut, 1 bloc(s) empilé(s)) — près de poste_camp_onu |
| -1068 96 98 | bunkers | grave | grillage de moins de 3 blocs | — | 22 colonnes ici, hauteur 2.5 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de mine_combe |
| 564 80 544 | carriere | grave | grillage de moins de 3 blocs | — | 17 colonnes ici, hauteur 1.0 bloc(s) (grillage, 1 bloc(s) empilé(s)) — près de carriere_poudriere |
| 744 96 -949 | ferme_vent | grave | grillage de moins de 3 blocs | — | 14 colonnes ici, hauteur 2.2 bloc(s) (grillage_haut, 2 bloc(s) empilé(s)) — près de ancien_m1631_m853 |

**Vérifié à la main** : aérodrome (une colonne = un seul `grillage_haut` sur le sol) ; silo −1483 90 −888 (trou de 7 blocs dans la clôture, sur l'herbe, sans route) ; port −1492 69 616 (trou de 3 blocs dans une clôture de jardin en pente). **Fausses alertes écartées** : grillage posé sur une pente (la colonne voisine plus haute n'est pas le sol) ; couche d'herbe au pied comptée pour son épaisseur ; fenêtres à barreaux et rambardes d'étage (sous un toit : non comptées) ; rouleaux de barbelés en couronne d'un mur (mesurés depuis le pied du mur) ; portes à barreaux.

**Ce qui est sain** : la clôture de la prison (3,5 blocs, 795 colonnes) et son mur couronné de barbelés ; le mur de béton et barbelés de la Base Sentinelle (4 à 5 blocs).

## 6. Logique générale dehors

**Méthode** : les 16 066 objets posés à ciel ouvert : en l'air, sur l'eau, au milieu d'une chaussée, dans un trou, coupés par un mur ou par le sol, meubles d'intérieur dehors, véhicules perchés ou coupés, lampadaires incomplets ; et les arbres modelés : pied sur une chaussée ou une voie, cases d'arbre sous un toit.

**Chiffres** : 308 défauts (36 graves, 143 moyens, 129 légers).

| défaut | rang | nombre |
|---|---|---|
| meuble à ciel ouvert dans un bâtiment | leger | 119 |
| meuble d'intérieur dehors | moyen | 98 |
| arbre sur la chaussée | moyen | 28 |
| objet coupé | grave | 23 |
| objet en l'air | grave | 8 |
| objets qui se chevauchent d'une case | leger | 8 |
| objet coupé | moyen | 5 |
| objet dans un trou | moyen | 5 |
| mobilier de rue sur la chaussée | grave | 4 |
| lampadaire incomplet | moyen | 4 |
| lampadaire incomplet | leger | 2 |
| mobilier de rue sur la chaussée | moyen | 1 |
| véhicule dans un trou | moyen | 1 |
| objet à moitié dans le vide | moyen | 1 |
| arbre sur la chaussée | grave | 1 |

**Ce qui est sain** : **aucun objet posé sur l'eau** ; aucun lampadaire sur la chaussée ni en l'air (870 colonnes jugées) ; aucune voiture dans un mur ni sur un toit ; **aucun arbre sur une voie ferrée ni sur la piste de l'aérodrome** ; hors de Vertigny (la ville envahie par les arbres, voulu : 17 bâtiments), aucun arbre dans un bâtiment. Sur la chaussée, on trouve ce qu'on attend d'une rue abandonnée : plaques d'égout, hérissons, pneus, bennes, voitures, valises (plaque_egout 183, grille_egout 114, pneus 77, herisson 54, benne 50, bac_roulant 34).

### Par lieu

| lieu | graves | moyens | légers | meuble à ciel ouvert dans un bâtiment | meuble d'intérieur dehors | arbre sur la chaussée | objet coupé | objet en l'air | objets qui se chevauchent d'une case | lampadaire incomplet |
|---|---|---|---|---|---|---|---|---|---|---|
| hameaux | 10 | 28 | 0 |  | 1 | 25 | 12 |  |  |  |
| tcherno | 8 | 9 | 9 | 4 | 8 | 1 | 4 | 2 | 5 |  |
| vertigny | 4 | 0 | 55 | 55 |  |  | 2 | 2 |  |  |
| mirage | 3 | 1 | 22 | 22 |  |  | 2 | 1 |  |  |
| petits_lieux | 2 | 25 | 1 | 1 | 23 |  | 2 |  |  |  |
| clairval | 2 | 15 | 5 | 2 | 11 | 1 |  | 1 | 2 | 3 |
| port | 2 | 11 | 4 | 4 | 10 | 2 |  | 1 |  |  |
| marbois | 2 | 12 | 1 | 1 | 12 |  | 1 |  |  |  |
| belcourt | 1 | 6 | 8 | 8 | 6 |  | 1 |  |  |  |
| gares | 1 | 1 | 4 | 4 |  |  | 2 |  |  |  |
| arctique | 1 | 2 | 1 | 1 |  |  | 2 | 1 |  |  |
| valmont | 0 | 8 | 4 | 4 | 8 |  |  |  |  |  |
| zx_bord_route | 0 | 9 | 0 |  | 7 |  |  |  |  |  |
| radio | 0 | 3 | 5 | 5 | 1 |  |  |  |  | 2 |
| prison | 0 | 2 | 4 | 4 | 2 |  |  |  |  |  |
| bunkers | 0 | 3 | 1 | 1 | 2 |  |  |  |  |  |
| campagne | 0 | 3 | 0 |  | 3 |  |  |  |  |  |
| maritime | 0 | 1 | 2 | 2 | 1 |  |  |  |  |  |

### Les pires exemples

| x y z | lieu | rang | défaut | bâtiment | détail |
|---|---|---|---|---|---|
| -1376 79 -15 | marbois | grave | mobilier de rue sur la chaussée | — | panneau_ville : posé sur l'asphalte, à 3 case(s) du bord |
| -1367 79 -28 | marbois | grave | objet coupé | petit_station_service | etagere_atelier_penchee : 2 case(s) sur 4 ; à la place : pneu (un mur ou un bloc de bâtiment) |
| -1214 85 -186 | gares | grave | objet coupé | gare_halte_bois | etagere_garage : 2 case(s) sur 4 ; à la place : spruce_planks (un mur ou un bloc de bâtiment) |
| -1358 78 626 | port | grave | objet en l'air | ancien_m1813_1731 | caisses_biere : rien sous ses 1 case(s) |
| -1074 72 1535 | hameaux | grave | objet coupé | — | panneau_virage : 1 case(s) sur 2 ; à la place : stone_bricks (un mur ou un bloc de bâtiment) |
| -893 66 -1055 | belcourt | grave | objet coupé | — | balise_polaire : 1 case(s) sur 2 ; à la place : stone_bricks (un mur ou un bloc de bâtiment) |
| -609 66 1549 | tcherno | grave | mobilier de rue sur la chaussée | — | panneau_publicitaire : posé sur l'asphalte, à 6 case(s) du bord |
| -575 66 1633 | tcherno | grave | objet en l'air | — | banc_parc : rien sous ses 1 case(s) |
| -276 66 -1300 | arctique | grave | objet en l'air | arctique_carburant | reservoir_souple : rien sous ses 3 case(s) |
| -423 71 1534 | tcherno | grave | objet coupé | ancien_m267_1852 | etagere_garage : 2 case(s) sur 4 ; à la place : stone_bricks (un mur ou un bloc de bâtiment) |
| -340 71 1293 | tcherno | grave | objet coupé | ancien_118_472 | malle_balisage : 1 case(s) sur 2 ; à la place : t1_sacs_poubelle (un autre objet) |
| -276 71 1036 | petits_lieux | grave | objet coupé | petit_station_service | etagere_atelier_penchee : 2 case(s) sur 4 ; à la place : pneu (un mur ou un bloc de bâtiment) |
| -246 72 1247 | tcherno | grave | objet coupé | petit_barrage | panneau_stop : 1 case(s) sur 2 ; à la place : partie (un autre objet) |
| -151 66 1485 | tcherno | grave | objet coupé | ancien_m142_1737 | etagere_garage : 2 case(s) sur 4 ; à la place : stone_bricks (un mur ou un bloc de bâtiment) |
| -271 75 1558 | tcherno | grave | objet en l'air | ancien_m1813_1731 | caisses_biere : rien sous ses 1 case(s) |
| 475 71 423 | vertigny | grave | objet coupé | ville_tour_mince | etagere_garage : 2 case(s) sur 4 ; à la place : enduit_blanc (un mur ou un bloc de bâtiment) |
| 496 98 227 | vertigny | grave | objet coupé | vertigny_tour_coupee | bureau_metal : 1 case(s) sur 2 ; à la place : poutre_croix_jaune_3 (un mur ou un bloc de bâtiment) |
| 515 122 231 | vertigny | grave | objet en l'air | vertigny_tour_coupee | paquetage_tente : rien sous ses 1 case(s) |
| 553 92 443 | vertigny | grave | objet en l'air | ville_petits_bureaux | grand_groupe_ventilation : rien sous ses 1 case(s) |
| 1219 80 152 | mirage | grave | objet coupé | desert_caravanserail | metier_a_tisser : 2 case(s) sur 4 ; à la place : pierre_sable (le sol) |

- **Arbres sur la chaussée** : 28 pieds de buisson (`arbre_buisson_*`) sur de l'asphalte usé, dont 25 en rangées régulières dans un hameau (de −238 87 491 à −229 87 511 : une plantation posée sur une dalle d'asphalte, à regarder en photo), et un pommier au bord d'une rue du port (−1534 66 532). Je n'ai pas trouvé quel programme les pose : chercher `arbre_buisson` dans `outils/ile/villes/` et `outils/ile/terrain/vegetation.py`.
- **Mobilier de rue sur la chaussée** : trois panneaux publicitaires (tcherno −609 66 1549 et −92 71 1310, clairval −5 77 546) et deux panneaux d'entrée de ville (marbois −1376 79 −15, clairval 14 76 612) plantés dans l'asphalte, à plusieurs cases du bord.
- **Objets coupés** : panneaux de signalisation dont le pied est remplacé par un mur (hameaux −238 77 560), étagères à moitié dans une cloison.
- **Objets en l'air** : quelques caisses et un banc au-dessus d'un vide d'un bloc (tcherno −575 66 1633 : la couche de trottoir manque sous le banc ; port −1358 78 626 : caisses de bière au-dessus du vide, sur un balcon de bâtiment ancien).
- **Meubles d'intérieur dehors** (canapés, petits frigos, lave-linge, cuisinières) : probablement des décharges et des campements voulus ; rangés « moyens » pour que le juge visuel les regarde.
- **Meubles à ciel ouvert dans un bâtiment** (léger) : terrasses, cours, ou toits troués ; surtout Vertigny (ruines voulues) et Mirage (toits-terrasses).

**Fausses alertes écartées** : têtes de lampadaire (elles tiennent sur leur mât), tabliers de passerelle, climatiseurs et transformateurs accrochés, rails de montagnes russes ; mâts d'éclairage de 10 à 12 blocs de l'aérodrome ; bus et voitures sur un pont ; piles d'épaves de la casse ; voiture ensablée de Mirage et hélicoptère écrasé (dans leur trou, voulu) ; panneaux « danger » près des barrages routiers ; jeux d'enfants sur le bitume d'une cour d'école.

## 7. Terrain

**Méthode** : la surface réelle (premier bloc plein en descendant, arbres retirés), hors de l'emprise des bâtiments (+3 blocs). Colonne isolée = dépasse de plus de 3 blocs tout ce qui l'entoure (ouverture 3 × 3) ; trou isolé et crevasse = l'inverse (fermetures 3 × 3 et 5 × 5) ; falaise = marche de 6 blocs ou plus entre deux colonnes voisines ; eau qui tient toute seule = eau immobile au contact de l'air sur un côté ; sol posé sur du vide = couche de sol, sable ou gravier avec de l'air dessous (cherché dans toute la carte, bâtiments compris).

| défaut | nombre | dont à moins de 4 blocs de l'eau | par lieu | rang |
|---|---|---|---|---|
| colonnes isolées (plus de 3 blocs au-dessus des voisines) | 241 | 205 | petits_lieux 103, campagne 46, zx_bord_route 41, silo 29, prison 6, aerodrome 5 | grave à partir de 6 |
| trous isolés (plus de 3 blocs, larges de 1 à 2) | 190 | 154 | petits_lieux 85, zx_bord_route 32, silo 29, campagne 24, prison 5, valmont 4 | grave à partir de 6 |
| crevasses étroites (plus de 4 blocs, larges de 3 à 4 au plus) | 58 | 42 | petits_lieux 24, zx_bord_route 14, campagne 7, silo 6, hameaux 3, aerodrome 2 | grave à partir de 7 |
| falaises de plus de 10 blocs d'un coup | 249 | 244 | petits_lieux 121, campagne 53, zx_bord_route 29, maritime 17, aerodrome 11, silo 9 | grave |
| marches de 6 à 10 blocs loin de l'eau | 43 | 14 | silo 14, petits_lieux 9, zx_bord_route 8, campagne 4, ferme_vent 2, prison 2 | moyen |
| eau qui tient toute seule | 334 | 334 | petits_lieux 142, zx_bord_route 92, campagne 36, mirage 24, hameaux 17, clairval 5 | grave à partir de 6 colonnes |
| sol posé sur du vide (hors bâtiments) | 9 | 6 | hameaux 3, campagne 2, petits_lieux 2, routes_postes 1, silo 1 | grave à partir de 6 colonnes |
| creux à sec sous le niveau de la mer | 4 | 3 | belcourt 3, zx_bord_route 1 | moyen ou léger |
| trous vers le vide sous la carte | 0 |  |  | — |

**Falaises** : 8 529 colonnes sont en haut d'une marche de 6 blocs ou plus, dont 7 724 au bord de l'eau. Par taille : 6 à 10 blocs 5 926, 11 à 15 1 969, 16 à 20 434, plus de 20 200. `outils/ile/terrain/buttes.py` permet une « petite falaise » de 10 blocs au bord de la mer (`COTE = 10.0`) et une berge de 5 (`RIVE = 5.0`) : **tout ce qui dépasse 10 est hors de la règle du programme lui-même** (2 476 colonnes au bord de l'eau, 127 dans les terres), et le propriétaire a dit ne plus vouloir de falaise du tout.

**Colonnes, trous et crevasses** : presque tous sont **les dents de ces falaises** — le bord du plateau est en dents de scie (une colonne à y 80, sa voisine à y 64, la suivante à y 78). Vu à la main près du silo (−1586 79 −862 : cinq colonnes seules de 12 à 15 blocs alignées sur le bord) et à la Ferme du Vent (600 96 −1057 : plateau à y 95 qui tombe droit dans l'eau à y 62, bord dentelé).

### Les vingt pires falaises (plus de 10 blocs)

| x y z | lieu | hauteur ou profondeur | colonnes | étendue | près de l'eau |
|---|---|---|---|---|---|
| 600 96 -1057 | ferme_vent | 32 | 256 | 186 × 65 | oui |
| -1572 87 -920 | silo | 23 | 121 | 109 × 34 | oui |
| -559 84 -1804 | campagne | 20 | 40 | 26 × 20 | oui |
| -939 86 -1641 | petits_lieux | 23 | 38 | 34 × 4 | oui |
| 161 85 -1462 | campagne | 21 | 38 | 15 × 11 | oui |
| -816 93 -1648 | zx_bord_route | 30 | 37 | 25 × 14 | oui |
| -911 89 -1612 | petits_lieux | 25 | 37 | 28 × 18 | oui |
| 154 87 -1450 | petits_lieux | 23 | 37 | 27 × 9 | oui |
| -819 90 -1668 | campagne | 26 | 36 | 19 × 9 | oui |
| -1457 81 -1039 | silo | 17 | 27 | 24 × 6 |  |
| 572 81 -1222 | campagne | 17 | 26 | 23 × 19 | oui |
| 182 82 -1439 | campagne | 18 | 22 | 19 × 9 | oui |
| 554 87 -902 | petits_lieux | 23 | 21 | 15 × 10 | oui |
| -1455 79 1480 | maritime | 16 | 21 | 18 × 15 | oui |
| 1712 83 -1255 | petits_lieux | 20 | 20 | 17 × 13 | oui |
| -928 84 -1626 | petits_lieux | 20 | 19 | 17 × 8 | oui |
| -544 83 -1799 | campagne | 19 | 18 | 16 × 9 | oui |
| -1463 80 1510 | maritime | 17 | 18 | 18 × 1 | oui |
| -1258 80 -1009 | silo | 15 | 17 | 16 × 11 | oui |
| -1157 88 125 | petits_lieux | 14 | 17 | 17 × 5 |  |

### Les vingt pires colonnes isolées

| x y z | lieu | hauteur ou profondeur | colonnes | étendue | près de l'eau |
|---|---|---|---|---|---|
| -1556 79 -955 | silo | 16 | 1 | 1 × 1 | oui |
| -1586 79 -862 | silo | 15 | 1 | 1 × 1 | oui |
| -820 81 -1676 | campagne | 15 | 3 | 2 × 2 | oui |
| 141 82 -1451 | petits_lieux | 14 | 6 | 3 × 3 | oui |
| -1587 78 -855 | silo | 14 | 1 | 1 × 1 | oui |
| -1586 79 -858 | silo | 13 | 1 | 1 × 1 | oui |
| -1586 76 -865 | silo | 12 | 1 | 1 × 1 | oui |
| -955 76 -1733 | petits_lieux | 12 | 9 | 5 × 3 | oui |
| 190 75 -1977 | petits_lieux | 12 | 2 | 2 × 1 | oui |
| -555 75 -1809 | campagne | 12 | 2 | 2 × 1 | oui |
| -920 75 -1664 | petits_lieux | 12 | 8 | 3 × 3 | oui |
| -900 77 -1612 | petits_lieux | 12 | 5 | 4 × 3 | oui |
| 186 75 -1980 | petits_lieux | 12 | 6 | 4 × 2 | oui |
| -366 76 -1798 | petits_lieux | 12 | 8 | 4 × 3 | oui |
| 110 76 -1944 | petits_lieux | 11 | 5 | 4 × 2 | oui |
| 587 75 -1230 | campagne | 11 | 2 | 2 × 1 | oui |
| 1093 75 1637 | petits_lieux | 11 | 2 | 2 × 1 | oui |
| -1555 76 -960 | silo | 11 | 1 | 1 × 1 | oui |
| -1194 75 -1516 | petits_lieux | 11 | 3 | 2 × 2 | oui |
| -1558 74 -945 | silo | 11 | 1 | 1 × 1 | oui |

### Les vingt pires trous isolés

| x y z | lieu | hauteur ou profondeur | colonnes | étendue | près de l'eau |
|---|---|---|---|---|---|
| -550 64 -1802 | campagne | 16 | 7 | 5 × 3 | oui |
| -1577 66 -762 | petits_lieux | 14 | 2 | 2 × 1 | oui |
| -556 66 -1803 | campagne | 13 | 1 | 1 × 1 | oui |
| -1556 66 -953 | silo | 13 | 1 | 1 × 1 | oui |
| -1586 66 -857 | silo | 13 | 1 | 1 × 1 | oui |
| -815 64 -1648 | zx_bord_route | 12 | 3 | 2 × 2 | oui |
| -1586 64 -863 | silo | 12 | 1 | 1 × 1 | oui |
| -553 65 -1805 | campagne | 12 | 2 | 2 × 1 | oui |
| -964 64 -1731 | petits_lieux | 11 | 2 | 2 × 1 | oui |
| -377 64 -1803 | petits_lieux | 11 | 4 | 3 × 3 | oui |
| -1555 65 -959 | silo | 11 | 1 | 1 × 1 | oui |
| -559 68 -1806 | campagne | 11 | 2 | 2 × 1 | oui |
| -561 65 -1816 | campagne | 10 | 2 | 2 × 1 | oui |
| 1750 64 -1262 | petits_lieux | 10 | 1 | 1 × 1 | oui |
| -559 65 -1818 | campagne | 10 | 1 | 1 × 1 | oui |
| 14 64 -1417 | petits_lieux | 10 | 9 | 5 × 4 | oui |
| -1578 64 -752 | petits_lieux | 10 | 2 | 2 × 1 | oui |
| 166 64 -1458 | campagne | 10 | 1 | 1 × 1 | oui |
| -1700 64 -100 | petits_lieux | 10 | 14 | 7 × 4 | oui |
| -1523 65 -984 | silo | 9 | 2 | 2 × 2 | oui |

### Les vingt pires crevasses

| x y z | lieu | hauteur ou profondeur | colonnes | étendue | près de l'eau |
|---|---|---|---|---|---|
| -549 64 -1798 | campagne | 18 | 6 | 3 × 3 | oui |
| -1587 64 -854 | silo | 14 | 3 | 3 × 1 | oui |
| -863 64 -1622 | zx_bord_route | 13 | 4 | 4 × 1 | oui |
| -544 64 -1789 | campagne | 12 | 8 | 6 × 3 | oui |
| 583 64 -1235 | campagne | 12 | 3 | 3 × 1 | oui |
| -367 64 -1795 | petits_lieux | 10 | 3 | 3 × 3 | oui |
| -1514 65 -996 | silo | 9 | 29 | 7 × 5 |  |
| -939 64 -1647 | petits_lieux | 9 | 3 | 3 × 1 | oui |
| 667 64 -1261 | petits_lieux | 9 | 7 | 5 × 4 | oui |
| -1741 64 -98 | petits_lieux | 8 | 6 | 6 × 2 | oui |
| 265 64 -1862 | zx_bord_route | 8 | 7 | 4 × 2 | oui |
| 267 64 -1054 | aerodrome | 8 | 4 | 3 × 2 | oui |
| -1681 64 -261 | petits_lieux | 8 | 4 | 4 × 2 | oui |
| -1130 64 1663 | hameaux | 8 | 3 | 3 × 1 | oui |
| -1741 64 -101 | petits_lieux | 8 | 3 | 3 × 2 | oui |
| -1155 64 1643 | petits_lieux | 8 | 3 | 3 × 2 | oui |
| -1800 64 -809 | petits_lieux | 7 | 6 | 4 × 3 | oui |
| -1099 67 396 | zx_bord_route | 7 | 6 | 4 × 2 | oui |
| 1464 64 -985 | prison | 7 | 3 | 3 × 1 | oui |
| -1574 64 -651 | zx_bord_route | 7 | 3 | 3 × 1 | oui |

### Les vingt pires « eau qui tient toute seule »

| x y z | lieu | hauteur ou profondeur | colonnes | étendue | près de l'eau |
|---|---|---|---|---|---|
| 259 65 -1827 | zx_bord_route | 1 | 18 | 12 × 10 | oui |
| -910 63 -306 | petits_lieux | 1 | 17 | 12 × 8 | oui |
| -1139 63 532 | port | 1 | 17 | 17 × 5 | oui |
| 279 64 1007 | casse | 1 | 16 | 16 × 1 | oui |
| 282 65 981 | casse | 1 | 15 | 15 × 8 | oui |
| 287 63 1034 | petits_lieux | 1 | 14 | 14 × 9 | oui |
| 269 71 531 | clairval | 1 | 13 | 13 × 2 | oui |
| -1071 64 585 | petits_lieux | 1 | 13 | 13 × 7 | oui |
| -907 65 495 | bunkers | 1 | 12 | 12 × 1 | oui |
| 371 66 537 | petits_lieux | 1 | 12 | 12 × 1 | oui |
| 336 68 539 | petits_lieux | 1 | 12 | 12 × 2 | oui |
| 1052 64 374 | petits_lieux | 1 | 11 | 9 × 7 | oui |
| 649 63 1405 | gaz | 1 | 11 | 11 × 6 | oui |
| 433 63 -913 | petits_lieux | 2 | 10 | 10 × 5 | oui |
| -778 65 -210 | hameaux | 1 | 10 | 10 × 6 | oui |
| 53 72 398 | clairval | 1 | 10 | 10 × 6 | oui |
| -796 66 439 | petits_lieux | 1 | 10 | 10 × 6 | oui |
| 294 70 536 | clairval | 1 | 10 | 10 × 3 | oui |
| 354 67 534 | petits_lieux | 1 | 10 | 10 × 5 | oui |
| 318 69 534 | clairval | 1 | 10 | 10 × 6 | oui |

### Sol posé sur du vide, hors bâtiments

| x y z | lieu | hauteur ou profondeur | colonnes | étendue | près de l'eau |
|---|---|---|---|---|---|
| -924 71 -1155 | routes_postes | 1 | 18 | 8 × 3 | oui |
| 927 86 1082 | hameaux | 1 | 3 | 3 × 1 |  |
| 900 85 1083 | hameaux | 1 | 2 | 2 × 1 |  |
| 436 74 -1060 | campagne | 1 | 1 | 1 × 1 | oui |
| -1253 74 -1020 | silo | 1 | 1 | 1 × 1 | oui |
| -1801 74 -116 | campagne | 1 | 1 | 1 × 1 | oui |
| 926 86 1078 | hameaux | 1 | 1 | 1 × 1 |  |
| 132 74 1151 | petits_lieux | 1 | 1 | 1 × 1 | oui |
| -1293 70 1276 | petits_lieux | 1 | 1 | 1 × 1 | oui |

### Marches de 6 à 10 blocs loin de l'eau

| x y z | lieu | hauteur ou profondeur | colonnes | étendue | près de l'eau |
|---|---|---|---|---|---|
| -1481 80 -1033 | silo | 10 | 63 | 28 × 14 |  |
| -1519 74 -1001 | silo | 9 | 49 | 20 × 18 |  |
| -1311 82 -1030 | silo | 10 | 30 | 30 × 9 |  |
| -1139 89 1108 | chateau | 7 | 29 | 27 × 23 |  |
| -1300 71 -1034 | silo | 7 | 20 | 19 × 10 |  |
| -1028 109 1214 | zx_bord_route | 8 | 19 | 19 × 6 |  |
| 1254 74 -944 | zx_bord_route | 9 | 18 | 16 × 12 |  |
| 300 82 -710 | aerodrome | 8 | 13 | 13 × 1 |  |
| -1323 75 -1036 | silo | 10 | 11 | 6 × 5 |  |
| -1488 84 -1018 | silo | 10 | 11 | 6 × 6 |  |
| 1565 76 -920 | petits_lieux | 10 | 11 | 11 × 1 | oui |
| -1498 81 -1008 | silo | 9 | 10 | 9 × 8 |  |
| -1511 84 -996 |  | 10 | 10 | 10 × 7 |  |
| 533 72 -1229 |  | 9 | 9 | 9 × 1 | oui |
| 781 91 9 |  | 10 | 9 | 9 × 2 |  |
| -1271 79 -1016 |  | 10 | 8 | 8 × 5 | oui |
| 622 95 -280 |  | 7 | 8 | 8 × 3 |  |
| -1332 85 -1039 |  | 9 | 7 | 6 × 4 | oui |
| 1266 74 -936 |  | 9 | 7 | 7 × 6 |  |
| -1023 102 1208 |  | 6 | 7 | 7 × 2 |  |

### Gravier et sable posés sur du vide (ils tomberont)

**827 blocs de gravier ou de sable n'ont que de l'air dessous.** Dans le jeu, ces blocs tombent dès qu'un bloc voisin change (l'herbe qui pousse à côté, de l'eau, une explosion, un joueur qui pose ou casse) et, en tombant, ils font tomber leurs voisins : le toit entier descend dans la pièce. Ce sont surtout **les toits plats en gravier des gares** et de trois bâtiments anciens : `gare_fret` 256, `gare_halte_beton` 175, `gare_grande` 154, `ancien_m1601_m895` 108, `ancien_m1556_m972` 51, `ancien_m1558_m1009` 33, `mine_combe` 20, `vertigny_tour_miroir` 9, `radio_tour_logements` 5.

| x y z | lieu | rang | défaut | bâtiment | détail |
|---|---|---|---|---|---|
| 1110 84 1087 | gares | grave | gravier ou sable posé sur du vide (il tombera) | gare_halte_beton | 116 case(s) de gravel sans rien dessous (4 bloc(s) de vide) |
| -363 86 1223 | gares | grave | gravier ou sable posé sur du vide (il tombera) | gare_grande | 77 case(s) de gravel sans rien dessous (5 bloc(s) de vide) |
| -1136 78 680 | gares | grave | gravier ou sable posé sur du vide (il tombera) | gare_fret | 46 case(s) de gravel sans rien dessous (6 bloc(s) de vide) |
| 504 79 1220 | gaz | grave | gravier ou sable posé sur du vide (il tombera) | ancien_m1556_m972 | 37 case(s) de gravel sans rien dessous (4 bloc(s) de vide) |
| -1062 99 106 | bunkers | grave | gravier ou sable posé sur du vide (il tombera) | mine_combe | 20 case(s) de gravel sans rien dessous (3 bloc(s) de vide) |
| 605 86 605 | carriere | grave | gravier ou sable posé sur du vide (il tombera) | ancien_m1601_m895 | 13 case(s) de gravel sans rien dessous (4 bloc(s) de vide) |
| 553 72 1222 | gaz | grave | gravier ou sable posé sur du vide (il tombera) | ancien_m1601_m895 | 13 case(s) de gravel sans rien dessous (4 bloc(s) de vide) |
| 1316 82 1281 | radio | grave | gravier ou sable posé sur du vide (il tombera) | ancien_m1558_m1009 | 7 case(s) de gravel sans rien dessous (5 bloc(s) de vide) |
| 426 91 367 | vertigny | moyen | gravier ou sable posé sur du vide (il tombera) | vertigny_tour_miroir | 3 case(s) de gravel sans rien dessous (2 bloc(s) de vide) |
| 429 97 152 | vertigny | moyen | gravier ou sable posé sur du vide (il tombera) | vertigny_residence | 3 case(s) de gravel sans rien dessous (2 bloc(s) de vide) |
| 1205 108 1355 | radio | moyen | gravier ou sable posé sur du vide (il tombera) | radio_tour_logements | 2 case(s) de gravel sans rien dessous (4 bloc(s) de vide) |
| 374 87 346 | vertigny | moyen | gravier ou sable posé sur du vide (il tombera) | vertigny_pont_racines | 2 case(s) de gravel sans rien dessous (2 bloc(s) de vide) |
| 1191 74 190 | mirage | moyen | gravier ou sable posé sur du vide (il tombera) | desert_rempart_ruine | 2 case(s) de sand sans rien dessous (1 bloc(s) de vide) |
| 408 94 268 | vertigny | moyen | gravier ou sable posé sur du vide (il tombera) | vertigny_art_deco | 2 case(s) de gravel sans rien dessous (2 bloc(s) de vide) |

Vérifié à la main : `gare_fret` −1136 78 680 (une couche de gravier à y 78 au-dessus des pièces, de l'air à y 77) et `gare_halte_beton` 1117 84 1083. À corriger dans `outils/ile/batiments/_industrie.py`, ligne 688, `terrasse(self, N, y, sol="gravel", …)` (« Toit plat : gravier » : le gravier est le toit lui-même, sans dalle dessous ; appelée par exemple par `gares_petites.py`, ligne 303) : poser une dalle pleine sous le gravier, ou remplacer `gravel` par `d:couche_gravier` sur une dalle. Pour les bâtiments anciens : remplacer le gravier à la reprise (`outils/ile/anciennes/reprise.py`).

**Couches de sol posées sur du vide** : hors bâtiments, vu à la main au pont de −925 71 −1158 (une bande de neige de 8 × 3 flotte à côté du tablier, au-dessus de l'eau). Dans les lieux bâtis, 1 271 cases de couche de sol, de gravier ou de sable ont de l'air dessous : le gravier et le sable sont comptés ci-dessus ; le reste (couches d'herbe au-dessus des pièces enterrées du silo et des bunkers, planchers de ruines de Vertigny, quais) ne tombe pas : léger (`sorties/c7_chutes.json`).

**Eau qui tient toute seule** : des bouts de rivière dont le bord est plus bas que l'eau (vu à la main en 279 64 1007 : 16 blocs d'eau à y 64 avec de l'air à côté). Petits, mais l'eau fait un mur. À corriger dans `outils/ile/terrain/rivieres.py` et `eau_sure.py` (relever la berge d'un bloc).

**Où corriger** : `outils/ile/terrain/buttes.py` (`COTE`, `RIVE`, `PENTE`) et `terrain/bord.py` (le bord de falaise, `pointes`, `combler`) pour les falaises et leurs dents ; `terrain/cuvettes.py` à relancer après toute retouche du relief.

**Ce qui est sain** : **aucun trou vers le vide** (toutes les colonnes de l'île ont leur fond) ; seulement 4 petits creux à sec sous le niveau de la mer ; à l'intérieur des terres, le relief est doux (127 colonnes seulement en haut d'une marche de plus de 10 blocs loin de l'eau). Les 184 « vides sous le sol » trouvés hors bâtiments sont des ponts et des tunnels (vérifié sur dix : voûtes de tunnel ferroviaire, tabliers de pont) : pas des défauts.

**Fausses alertes écartées** : l'herbe marine comptée comme de l'air à côté de l'eau (8 000 fausses « eaux qui flottent » au premier passage) ; le grès pris pour du sable ; murs, clôtures et objets hors bâtiment (ils prennent la hauteur du terrain voisin) ; une casemate de béton hors de toute pose (−1043 85 −756), comptée d'abord comme douze « colonnes » et « trous ».

## Ce qui n'a pas pu être contrôlé

- **Rien n'a été vu dans le jeu** : tout vient de la lecture des blocs et des fichiers de modèles. Couleurs, textures, lumière, rendu des modèles : c'est le travail du juge visuel.
- **323 blocs n'ont pas de modèle lisible** par le programme (meubles `cfm`, machines du casino, portes du bunker, cases invisibles) : leur taille n'est pas mesurée. Ils sont classés à la main (chaise, table, porte…) ; trois modèles `cfm` qui servent de plancher, d'escalier et de panneau ont été mesurés dans le jar.
- **Portes** : le sens d'ouverture et le battant qui cogne un meuble en s'ouvrant ne sont pas jugés ; les trappes ne sont jugées que comme passages.
- **Accès** : marche simplifiée (voir les limites de la partie 2) ; les salles à carte et les bunkers sont comptés ouverts.
- **Meubles** : seulement ceux qui ont une face (`facing`) et une famille connue ; un comptoir, une table, une chaise ne sont pas jugés contre un mur. « Au milieu de la pièce » ne sait pas reconnaître une mise en scène voulue.
- **Échelle** : la taille d'un modèle, pas sa justesse. Les véhicules construits en blocs à l'intérieur des bâtiments anciens ne sont pas cherchés automatiquement (un aéronef trouvé par ses boutons).
- **Grillages** : seulement à ciel ouvert ; un grillage sous un auvent n'est pas compté. Le programme ne sait pas si une clôture basse est voulue (jardin) : il donne la hauteur.
- **Arbres** : pied sur une chaussée et cases sous un toit seulement ; les branches et le feuillage (choisis par le jeu à l'affichage) ne sont pas dans les blocs : un feuillage qui traverse un mur ne se voit qu'en photo.
- **Terrain** : sous les bâtiments et à 3 blocs autour, rien n'est jugé ; l'intérieur des grottes, des égouts et de la mine non plus.
- **La carte jugée** est celle du dossier téléchargé : elle contient encore 850 bâtiments fabriqués (Vertigny, prison, Mirage, Radio, petits lieux, et quelques-uns dans les villes). Si une version plus récente a été fabriquée depuis, relancer.

## Relancer après correction

Dans ce dossier, un programme à la fois (moins de 2 Go chacun) :

```
python3 -I lecteur.py cache  # régions -> cache (variables HZ_CARTE et HZ_DEPOT pour changer de dossier ; effacer le dossier cache/ si la carte a changé)
python3 -I modeles.py        # tailles des modèles
python3 -I passe.py          # objets et surface (une dizaine de minutes)
python3 -I passe2.py         # arbres
python3 -I c1_portes.py ; python3 -I c2_acces.py ; python3 -I c3_meubles.py ; python3 -I c4_echelle.py
python3 -I c5_clotures.py ; python3 -I c6_dehors.py ; python3 -I c7_terrain.py ; python3 -I c7b_chutes.py    # (c2 : 12 min environ)
python3 -I rapport.py        # rapport.md et constats.json
python3 -I voir.py x y z [rayon] ; python3 -I coupe.py x0 z0 x1 z1 y0 y1 -v      # regarder les blocs à la main
python3 -I essai_acces.py nom_du_batiment [numéro] [y0 y1]                       # ce que le marcheur du contrôle 2 atteint, étage par étage
```
