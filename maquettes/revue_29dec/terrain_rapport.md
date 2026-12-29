# Revue visuelle du terrain de l'île (29/12)

Juge : l'œil seulement. 528 photos du vrai jeu vues du ciel (une tous les 192 blocs, dans deux sens), les 59 planches
regardées dans l'ordre, les photos d'origine ouvertes dès qu'il y avait un doute. Rien n'a été corrigé, rien n'a été
touché dans le dépôt. Les positions (x, z) sont celles du défaut lui-même, estimées sur la photo (à une quinzaine de
blocs près) ; celles marquées « mesuré » ont été recoupées avec les hauteurs du terrain.

Images : `planche_defauts.jpg` et `planche_defauts_2.jpg` (24 défauts, cadre sur le défaut), `planche_reussi.jpg`
(9 belles vues). Liste complète : `constats.json`. Notes au fil de l'eau : `notes.md`.

## Verdict

**Le relief de l'intérieur de l'île est maintenant dans le goût demandé : des bosses rondes et basses presque
partout, pas un seul pic vu dans les terres, à part le Bunker du Pic.** Les rivières, les lacs, les plages et les
forêts sont la plus belle partie de la carte. Les routes et le rail sont propres.

Ce qui ne va pas, par ordre d'importance :

1. **Le bord de l'île est encore une falaise de pierre** en beaucoup d'endroits (ouest, nord, sud, prison). C'est
   exactement le « c'est une falaise » refusé. Déjà connu et en cours d'adoucissement par l'autre équipe.
2. **De très grandes étendues sont vides** : herbe rase avec un arbre tous les trente blocs (sud, sud-ouest, tour de
   l'aérodrome), dunes totalement nues (est), champs de neige (nord). Le relief y est bon, mais ça fait « pas fini »,
   et un joueur y est visible et sans abri sur plus de cent blocs.
3. **Les matières changent d'un coup** : la neige s'arrête sur un trait, le sable est posé en plaques sur l'herbe, des
   rayures de sable dessinent des courbes de niveau.
4. Quelques accidents isolés : une marche de roche en pleine neige, un chemin sur un mur de roche, une ravine, un
   ruisseau au fond d'une fente, des gradins droits.

Aucun bloc flottant, aucun arbre en blocs de feuilles, aucun damier, aucun arbre planté sur une route ou dans un
bâtiment n'a été vu. Aucune eau « perchée » ni eau qui s'arrête net n'a été vue non plus.

## L'île, région par région

- **Nord-ouest (Belcourt, Silo)** : sapinières et Belcourt sous la neige réussis. Côte ouest en falaise de pierre
  (−1600, −570 à −740), herbe rase autour du silo, limite neige / herbe en trait net.
- **Nord (zone de neige, aérodrome)** : la neige est presque illisible sur les photos (blanc sur blanc) ; ce qu'on y
  voit : fourrés en rangs sur un sol vide, côte en falaise (−20, −1398), une marche de roche plantée dans la neige
  (495, −1731). Autour de l'aérodrome : herbe rase à perte de vue.
- **Nord-est (éoliennes, prison)** : très belle forêt dense vers (930, −990). La presqu'île de la prison est un
  plateau d'herbe presque nu, perché 11 à 17 blocs au-dessus de la mer tout autour.
- **Ouest (Marbois, port, avion)** : la meilleure région avec le centre : sapinières le long du rail, rivière en
  forêt (−1000, 550), route de la baie et ses ponts. Seul reproche : les collines nues au nord de Valmont.
- **Centre (observatoire, barrage, Clairval, Vertigny)** : rivières à berges de sable, lac aux nénuphars, étang,
  collines douces : très réussi. Le Bunker du Pic reste un gros massif de roche à pic. Deux clairières nues.
- **Est (désert, Oasis, Mirage, Base Sentinelle)** : les dunes sont exactement les « sphères qui montent un peu et
  redescendent », et les rivières à palmiers sont superbes. Mais le désert est totalement nu entre les lieux, le
  sable est en plaques et en rayures, et la limite avec l'herbe est un trait.
- **Sud-ouest (Valmont, château)** : la région la plus vide : collines d'herbe rase partout. Un chemin sur un mur de
  roche (−1140, 1110) et une ravine sèche (−1186, 1270). Embouchures et plages jolies.
- **Sud (camping, Tcherno, casse, Gaz)** : Tcherno, la jetée et les plages sont propres. Entre les lieux : prairie
  rase. La côte sud est un mur de roche droit vers (125, 1160).
- **Sud-est (Radio, zone morte, côte est)** : la zone morte (terre brune, arbres morts, brume jaune) est cohérente et
  se lit tout de suite. Côte est (forêt, plages, méandre) réussie. Un peu de roche en pointillés sous la tour.

## Défauts graves (12 constats, 3 causes)

### A. Côte en falaise de pierre (8) — déjà en cours de correction
Paroi de pierre nue verticale entre l'herbe et la mer, bord en dents de scie, aucun accès à l'eau.

| Où (x, z) | Photo | Ce qu'on voit |
|---|---|---|
| (−20, −1398) | `ciel_-0032_-1376_a.jpg` (et `_b`) | côte nord, falaise sous la neige |
| (−1600, −570) | `ciel_-1568_-0608_a.jpg` | côte ouest, bord de roche et entaille |
| (−1585, −650) | `ciel_-1568_-0608_b.jpg` | la même, de l'autre côté |
| (−1600, −740) | `ciel_-1568_-0800_a.jpg` | pan de roche vertical |
| (125, 1160) | `ciel__0160__1120_a.jpg` | côte sud, mur droit de 5 à 7 blocs |
| (480, −1755) | `ciel__0544_-1760_a.jpg` | crique aux parois verticales |
| (1464, −1010) | `ciel__1504_-0992_a.jpg` | prison, rive ouest (mesuré : 11 à 17 blocs) |
| (1712, −1256) | `ciel__1696_-1184_b.jpg` | prison, pointe nord (mesuré : jusqu'à 17 blocs) |

Les deux falaises déjà réparées (sous les éoliennes du nord et sous le Silo) ne sont pas comptées. Pour la prison,
une île-forteresse haute peut être voulue : à faire trancher par le propriétaire.

### B. Marche de roche isolée (1)
- (495, −1731), `ciel__0544_-1760_a.jpg` : une marche de roche verticale de 4-5 blocs, longue de 30, au milieu de la
  neige, avec une colonne détachée au bout (mesuré : sol de 73 à 78). On dirait un morceau oublié.

### C. Grandes prairies nues (3 zones)
Herbe rase, un arbre tous les trente blocs, ni fourré, ni rocher, ni clôture. Le relief y est bon ; c'est le vide
qui choque, et un joueur y est visible de très loin.

- **Sud**, vers (−260, 960) : `ciel_-0224__0928_a.jpg`, et aussi `ciel_-0032__1120_a/b`, `ciel_-0032__1312_a`,
  `ciel_-0224__0736_a`, `ciel_-0224__1120_a`, `ciel_-0416__0736_a/b`, `ciel_-0416__0928_b`, `ciel_-0608__1120_a`,
  `ciel_-0608__1312_a`.
- **Ouest et sud-ouest**, vers (−840, 390) : `ciel_-0800__0352_a.jpg`, et aussi `ciel_-0800__0160_a/b`,
  `ciel_-0800__0736_a/b`, `ciel_-0800__0928_a`, `ciel_-0800__1120_a/b`, `ciel_-0992__1120_a/b`,
  `ciel_-1184__0736_b`, `ciel_-1184__1120_a`, `ciel_-1376__1120_b`, `ciel_-1568__0736_b`.
- **Tour de l'aérodrome**, vers (320, −960) : `ciel__0352_-0992_a.jpg`, et aussi `ciel_-0032_-0800_a`,
  `ciel_-0224_-0800_a/b`, `ciel_-0224_-0992_a`, `ciel__0160_-0800_a`, `ciel__0352_-0800_a/b`.

Le classement « grave » est un jugement : c'est le défaut le plus étendu de la carte, pas un défaut de fabrication.

## Défauts moyens (25 constats, 11 causes)

- **Prairies nues plus petites (5)** : autour du silo (−1400, −780) `ciel_-1376_-0800_a` ; au nord de la Base
  Sentinelle (1100, −800) `ciel__1120_-0800_b` ; plateau de la prison (1680, −1000) `ciel__1696_-0992_a` ; clairière
  (−440, −200) `ciel_-0416_-0224_a` ; pente à l'est du Bunker du Pic (520, −620) `ciel__0544_-0608_a`.
- **Désert sans aucun détail (2 zones)** : (890, 580) `ciel__0928__0544_a` et (1500, −200) `ciel__1504_-0224_a` :
  dunes rondes mais nues sur plus de cent blocs, deux sables en plaques aux bords nets. Une trentaine de photos.
- **Falaise de roche dans les terres (2)** : Bunker du Pic (290, −590) `ciel__0352_-0608_a` : massif en gradins,
  paroi d'une dizaine de blocs en surplomb au-dessus de l'héliport ; chemin porté par un mur de roche de 5 à 7 blocs
  (−1140, 1110) `ciel_-1184__1120_b`.
- **Ravine ou fente (2)** : ravine sèche aux parois de roche (−1186, 1270) `ciel_-1184__1312_b` ; ruisseau d'un bloc
  de large au fond d'une fente de 2-3 blocs (−777, −618) `ciel_-0800_-0608_b` (du ciel : des points bleus ; à pied :
  on y tombe). La mesure en trouve cinq autres, plus courts, non vus en photo : (66, −1674), (−442, −172),
  (765, −827), (238, −1532), (−551, −1804).
- **Gradins trop réguliers (1)** : (−790, 1492) `ciel_-0800__1504_b` : quatre ou cinq marches droites et parallèles
  à côté du bunker à toit d'herbe.
- **Aiguilles et rochers à pic en mer (3)** : (−1613, −775) `ciel_-1568_-0800_a`, (105, 1150) `ciel__0160__1120_a`,
  (−1614, 732) `ciel_-1568__0736_a`. Ils sont voulus, mais ce sont de petits pics : à garder ou non, au choix du
  propriétaire.
- **Neige qui s'arrête d'un trait (3)** : (−590, −800) `ciel_-0608_-0800_a` ; (−1020, −780) `ciel_-0992_-0800_a`
  (pas sûr de la position) ; sable jaune et herbe verte au milieu de la neige (−950, −1210) `ciel_-0992_-1184_b`.
- **Sable posé sur l'herbe (3)** : (700, −570) `ciel__0736_-0608_a` ; (700, −230) `ciel__0736_-0224_a` ; dune au bord
  de la route et dalles de pierre perdues (1330, −790) `ciel__1312_-0800_a`.
- **Rayures de sable (2)** : (1090, −10) `ciel__1120_-0032_a` ; (1000, −280) `ciel__0928_-0224_b`.
- **Zone de neige : fourrés en rangs, champs vides (1 zone)** : (−640, −1730) `ciel_-0608_-1760_a`, et une vingtaine
  de photos au nord de z = −1300.
- **Côte nord, pointe enneigée (1, pas sûr)** : (160, −1980) `ciel__0160_-1952_a` : bords de roche qui semblent à
  pic, photo blanche.

## Défauts légers (14)

- Le même losange de terre brune, de la même taille, sous chaque arbre : vu du ciel, un tampon (partout ; exemple
  `ciel_-0224__0352_a`).
- Roche en pointillés sur la pente sous la tour de refroidissement (1470, 1150) `ciel__1504__1120_a`.
- Plaques de gravier en ronds très nets dans la zone morte (`ciel__0736__1312_b`, `ciel__0928__1312_a/b`).
- Grandes taches de terre nue près de la gare (560, 1100) `ciel__0544__1120_a/b`.
- Mare entourée d'un anneau brun trop régulier (−32, 160) `ciel_-0032__0160_a`.
- Petite grotte posée sur un socle carré d'herbe (−34, −201) `ciel_-0032_-0224_a`.
- Trottoir de ville qui finit en escalier dans l'herbe (−240, −1000) `ciel_-0224_-0992_a`.
- Culées du pont du rail en gros escaliers de pierre (−395, −815) `ciel_-0416_-0800_b`.
- Pente raide et régulière sous les arbres, chaque marche en trait sombre (−380, 120) `ciel_-0416__0160_b` (pas sûr).
- Talus de pierre et d'herbe mêlées en confettis au bord de la route du barrage (400, −70) `ciel__0352_-0032_b`
  (pas sûr : le bas est dans la brume).
- Carré d'herbe verte seul dans la neige au bord de l'eau (−960, −1150) `ciel_-0992_-1184_a`.
- Plaque blanche rectangulaire seule dans l'herbe (−583, −789) `ciel_-0608_-0800_a` (neige ou objet : pas sûr).
- Arbres plantés dans le sable, sable et herbe mêlés (350, 1700) `ciel__0352__1696_a/b`.
- Cratère de terre sur la piste de l'aérodrome (`ciel_-0032_-0992_b`) : sans doute voulu.

## Vu en passant, pour le juge des bâtiments (pas du terrain)

- Bâtiment de Valmont vu sans toit, intérieur visible, vers (−615, 745) : `ciel_-0608__0736_a`.
- Hangar de l'aérodrome au toit troué vers (175, −815) : `ciel__0160_-0800_b`.
- Clôture basse en zigzag près de l'aérodrome : `ciel_-0224_-0992_a` ; grillage extérieur de la Base Sentinelle qui
  paraît haut de 1 ou 2 blocs seulement : `ciel__0928_-0416_b`, `ciel__1120_-0416_b` (hauteur pas sûre vue du ciel).

## Ce qui est réussi

- **L'eau** : grande rivière à berges de sable (`ciel_-0032__0352_b`), rivière en forêt (`ciel_-0992__0544_a`), lac
  aux nénuphars (`ciel_-0416__0544_a`), étang (`ciel__0160_-0416_a`), rivières du désert bordées d'herbe et de
  palmiers (`ciel__1312__0736_a`, `ciel__1120__0736_b`, `ciel__0928_-0032_a`), embouchures sur la plage.
- **Les collines** : douces et rondes dans toutes les terres (`ciel_-0224_-0224_a`), dunes du désert comprises.
- **Les forêts** : sapinières denses de l'ouest et du centre, forêt du nord-est (`ciel__0928_-0992_a`) : arbres
  modelés, sous-bois, aucune longue vue.
- **Routes, rail, ponts** : accotements nets, route de la baie (`ciel_-1184__0544_a`), rail sur son mur de
  soutènement (`ciel__0544_-0800_a`), pont suspendu de la prison.
- **Les lieux** : jetée et bateaux (`ciel_-0416__1696_a`), hameau au bord de la rivière (`ciel__0928__0928_a`),
  palmeraie de Mirage (`ciel__1120__0352_b`), Belcourt sous la neige, zone morte.

## Ce que ces photos ne permettent pas de juger

- **Sous les arbres** : en forêt dense on ne voit pas le sol (trous, marches, ruisseaux en fente).
- **Les fonds de vallée et tout ce qui est à plus de 130 blocs** : dans la brume.
- **La zone de neige** : une quarantaine de photos sont blanc sur blanc, le relief n'y est pas lisible.
- **Le sol des villes à tours** (Vertigny, Radio) : l'œil est au-dessus des toits.
- **Entre les points de la grille** : une photo tous les 192 blocs, un défaut de 20 blocs peut passer entre deux.
- **La vue à pied** : du ciel, un talus paraît plus doux qu'il ne l'est. Rien n'a été vu à hauteur de joueur.
- **Les talus des routes et du rail** : ils ne sont pas dans le fichier des hauteurs, je n'ai que la photo.
- **Faux défauts écartés** : sur une dizaine de photos, des triangles blancs, des « pyramides » ou des « îles
  flottantes » au loin sont des morceaux de carte pas encore affichés au moment de la photo, pas du terrain
  (`ciel_-0032_-0032_b`, `ciel_-0224_-0608_b`, `ciel_-0800_-0416_b`, `ciel_-1184_-0608_b`, `ciel_-1568__0160_b`,
  `ciel_-0992_-0224_a`, `ciel__0352__1120_a`, `ciel__0928_-0992_b`, `ciel__1504_-0608_a`). Ces photos seraient à
  refaire pour être sûr.
