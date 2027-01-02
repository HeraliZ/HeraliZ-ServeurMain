# La nouvelle île : règles communes (24/12)

Serveur Minecraft DayZ (Forge 1.20.1) : survie, loot, armes à feu, 100 à 150 joueurs. On refait TOUTE la carte de loot (4096 × 4096, x et z de -2048 à 2047,
dernier bloc d'eau de la mer à y 62). `S=atelier` ; dossier commun : `$S/ile`. Rien n'est mis en ligne par vous.

## Ce que veut le propriétaire (ses mots)
« des vrais beaux bâtiments, vraiment différents, avec des intérieurs logiques » ; « assez grands, bien organisés ; dans les maisons t'as une chambre, une salle de bain,
une cuisine » ; « des props à moitié tombés, des bureaux » ; « dans le bunker, une pièce avec les serveurs, une pièce avec des archives, des trucs qui sont tombés » ;
« le plus clean possible, la plus belle logique possible » ; « une meilleure logique globale de construction ».
Ajouté le 24/12 à 9 h : « garder les mêmes zones, oil rig, underwater lab, zones militaires » ; « remplir un peu plus la map de petites villes, de petits trucs qui se passent sur les
routes, des petits sentiers avec des petits abris pour chasseurs, donner de la vie à la map, un maximum, mais laisser de la place pour que les gens puissent construire leur base » ; « dans un endroit de
chasseur, un petit T5, un petit lot de T5, T4 » ; « te balader sur la plage et trouver un loot T3, T4 un peu random, que ce soit pas que du T1 ». Et : créer de nouveaux blocs, ou changer la texture de blocs
qui ne servent pas, est permis : dites-moi celui qu'il vous faut (nom, à quoi il ressemble), il sera fait.
Ajouté le 24/12 à 9 h 10 : « des bâtiments parfois avec le toit effondré, avec un trou dans le toit, des bâtiments avec différents problèmes ; un arbre tombé qui a cassé un bâtiment et qui rejoint
2 bâtiments entre eux ; une ville avec beaucoup de buildings reliés entre eux par des arbres ou de la végétation ; faut se faire plaisir sur la beauté de la map ». Donc : environ UN bâtiment sur QUATRE est
vraiment abîmé (option `o.get("degats", 0)` de 0 à 3 dans chaque bâtiment, ou variante dessinée) : pan de toit tombé dans l'étage du dessous avec ses gravats, mur ouvert sur une chambre, plancher effondré qui
relie deux niveaux, incendie ancien, lierre et arbustes qui entrent. Toujours lisible, jouable et sans désordre : ce qui est tombé est par terre, dessous. Aides communes : `batiments/_degats.py`.
Ce qu'il déteste : routes toutes droites, trottoir d'un seul côté, bâtiment posé dans un carré de terre ou un cran trop bas, façade avec quatre blocs différents ou en damier, toits
orange, bleus ou verts, maisons toutes rouges avec du gris et du bois, canal relié à rien, palmiers avec une feuille posée dessus, tout ce qui fait « cheap ».
Il aime : réaliste façon DayZ, couleurs franches mais sobres, propre, détaillé de près, jamais futuriste, jamais enfantin, pas de taches partout.

## Méthode
- Chacun écrit SEULEMENT dans ses fichiers : `batiments/<thème>_*.py` (aides : `batiments/_<thème>.py`), images dans `planches/<thème>/`. Ne modifiez pas `blocs.py`, `volume.py`,
  `registre.py`, `plan.py` : dites-moi ce qui manque ou ne va pas (je corrige dans la minute). Pas de git : je range tout dans le dépôt.
- `. $S/ville/env.sh` (Python avec numpy et numba : `$PY`). Au plus 1 calcul lourd à la fois par équipe (4 cœurs pour tout le monde). Aucune commande de plus de 2 minutes.
- Aperçu (prêt, 5 à 7 s) : `cd $S/ile ; $PY apercu.py batiments/<fichier>.py <nom>` (dehors, plan de chaque étage, vues dans les pièces, contrôle de circulation). REGARDEZ vos images, corrigez, recommencez : un
  bâtiment n'est livré que quand vous en êtes fiers, vu de la rue ET dedans. Images de tous nos blocs, meubles et conteneurs : `$S/ile/CATALOGUE.md`, et déjà `$S/villes_est/catalogue/*.jpg`, `$S/villes_est/img/nuancier_0.jpg`.
- Façade principale au SUD (z le plus grand). y = 0 : plancher du rez-de-chaussée, à hauteur du trottoir ; on marche à y = 1. Fondations : descendez les murs extérieurs de 3 blocs
  sous 0 (`cave=3` au moins), l'assembleur adapte le terrain autour. Un bloc jamais posé laisse le terrain ; l'air intérieur doit être posé (`v.piece`, `v.vide`).

```python
from registre import batiment
@batiment("maison_pierre_1", "maison", (15, 16, 13), niveau=1, zones=("valmont", "clairval"), cave=3, note="longère en pierre, 2 chambres")
def maison_pierre_1(v, alea, o):          # v : Volume vide ; alea : hasard de la variante (couleurs, meubles, dégâts) ; o : options
    v.piece(1, 0, 1, 13, 5, 10, mur="stone_bricks", sol="oak_planks", plafond="oak_planks")
    v.porte(7, 1, 10, "d:porte_maison", face="south"); v.entree(7, 11)
    v.conteneur(2, 1, 2, "t1_cuisiniere", "south"); v.meuble(3, 1, 2, "cuisine_evier", "south"); v.volee(...); v.toit_pentes(...)
```
Noms courts : `d:` heraliz_decors, `l:` heraliz_loot, `u:` heralisz_utils, `b:` heralisz_bunker, `c:` heralizcasino, rien = Minecraft. Une faute de nom ou de propriété donne une erreur avec les
noms proches. Clôtures, vitres, murets et escaliers d'angle se raccordent tout seuls. Pas de `cfm:` (meubles d'un autre auteur, vieux) : utilisez nos conteneurs et les nouveaux props.

## Beaux dehors
- Une vraie silhouette : volumes décalés, avancées, porche, cheminée, lucarnes, balcons, auvents, débords de toit. Pas de boîte. Façades en relief : fenêtres en retrait d'un bloc, appuis,
  linteaux, soubassement, chaînages d'angle, gouttières, volets.
- TROIS matières au plus par façade (mur, soubassement, encadrement) + menuiseries et toit. Une matière par rôle, la même tout autour. Usure : `v.usure(...)`, 5 à 15 %, une matière très proche,
  par taches. Jamais de damier ni de blocs au hasard.
- Toits : ardoise (deepslate_tile), tuile brune ou grise, bois sombre, tôle grise, terrasse de graviers. INTERDITS : tole_toit_rouille orange en grand, tole_toit_bleue, tole_toit_verte, purpur, prismarine.
- Fenêtres alignées, à hauteur logique (allège d'1 bloc, 2 de haut), une par pièce au moins. Quelques vitres cassées, une ou deux planches, pas plus.

- Blocs NEUFS à utiliser sans hésiter (liste : `$S/ile/donnees/faire_blocs_neufs.py` ; l'aperçu montre un bloc proche en attendant leur texture) : toits `d:tuile_brune`, `d:tuile_grise`, `d:bardeau`,
  `d:tole_grise`, `d:chaume` (+ `_escalier`, `_dalle`) ; murs `d:enduit_gris`, `d:enduit_terre`, `d:bardage_blanc`, `d:bardage_gris`, `d:bardage_rouge`, `d:pierre_seche`, `d:brique_claire` ; intérieurs
  `d:carrelage_blanc`, `d:carrelage_damier`, `d:carrelage_vert`, `d:linoleum_gris`, `d:linoleum_vert`, `d:moquette_grise`, `d:moquette_rouge`, `d:parquet_clair`, `d:parquet_sombre`, `d:papier_peint_fleurs`,
  `d:papier_peint_rayures`, `d:papier_peint_vert`, `d:papier_peint_enfant`, `d:lambris_blanc`, `d:plafond_dalles`, `d:beton_peint_vert`, `d:beton_peint_bleu`, `d:mur_serveurs`, `d:sol_technique`.
- Une rue n'a jamais deux maisons voisines avec le même toit et le même mur.

## Beaux dedans
- Des pièces qui servent à quelque chose, reliées par des portes et un couloir : maison = entrée, séjour, cuisine, chambre(s), salle de bain, escalier normal, parfois cave, grenier, garage.
  Hauteur sous plafond 3 (4 dans le public), couloirs de 2, portes de 1 × 2, escaliers droits d'au moins 1 (2 dans le public), jamais une échelle comme accès principal.
- Meublé comme en vrai : contre les murs, face à ce qui se regarde, passage libre d'au moins 1 bloc partout. Sol, murs et plafond choisis pièce par pièce (carrelage dans la cuisine…).
- Une petite histoire par bâtiment : départ en catastrophe, barricade, campement d'un survivant, fuite d'eau, dossier brûlé… Un ou deux meubles tombés par pièce au plus, le reste en place.
- Lumière : le jour entre par les fenêtres ; quelques lampes (`d:lampe_suspendue`, `c:ampoule_fil`, `c:neon_plafond`, `d:lampe_urgence`) ; une cave ou un couloir aveugle doit avoir de quoi se repérer.
- Jeu : au moins deux entrées ou une fenêtre par où fuir, pas de cul-de-sac mortel, tout est accessible (`v.controler()` : 0 défaut), aucun conteneur hors d'atteinte.

## Butin
- Le niveau est dans le nom du conteneur : t1 civil, t2 campagne et maison, t3 services (police, pompiers, secours), t4 militaire, t5 militaire lourd et ONU, t6 labo et secret ; soins1-6, munitions1-6,
  nourriture1-5. Prenez celui qui va avec la PIÈCE (cuisinière dans la cuisine) et avec le niveau de la zone (`plan.py`). Aucune donnée de bloc à écrire. T7 : jamais posé (le jeu s'en charge).
- **Meubles à fouiller (24/12, 9 h 25, le propriétaire devant nos bureaux et nos étagères d'archives : « c'est exactement ce type de props qu'il nous faut pour absolument partout, dans les maisons, dans les zones militaires, en rapport avec la zone ; ces props lootables, c'est une masterclass »).**
  Les nouveaux meubles se fouillent : `v.conteneur(x, y, z, "t5_etagere_archives_penchee", face)` pose `heraliz_loot:t5_etagere_archives_penchee`, dessiné exactement comme le prop `heraliz_decors:etagere_archives_penchee`, même encombrement. Liste et niveaux permis :
  `donnees/meubles_fouillables.json` (339 noms : bureaux, classeurs, étagères, baies de serveurs, cuisine, armoires, bibliothèques, rayons de magasin, casiers, paillasses, pupitres…). Neuf thèmes d'étagères, chacune pleine, `_penchee`, `_tombee` : `etagere_militaire`,
  `etagere_medicale`, `etagere_garage`, `etagere_conserves`, `etagere_labo`, `etagere_scelles`, `etagere_atelier`, `etagere_polaire`, `etagere_vetements` ; et `caisses_militaires_renversees`, `cartons_medicaux_eventres`, `casier_militaire_ouvert`/`_tombe`,
  `bureau_militaire`/`_renverse`, `armoire_fusils_ouverte`, `etabli_outils`, `chariot_soins_renverse`. Pas encore dessinés : l'aperçu montre une boîte, posez-les quand même. Règle : dans chaque lieu, la MOITIÉ du butin environ est dans ces meubles neufs (le reste dans nos conteneurs
  d'avant, déjà beaux), et chaque lieu a au moins une pièce « signature » façon salle d'archives : rangées d'étagères, une penchée sur sa voisine, une au sol, cartons éventrés, papiers, une allée où l'on passe. Même ambiance partout, contenu propre au lieu.
- Quantité : petite maison 6 à 10, grande maison ou commerce 10 à 18, grand public ou militaire 20 à 45. Le reste du mobilier en props sans butin : sinon tout le monde fouille des meubles vides.
- Des surprises : dans un petit lieu à l'écart (cabane de chasseur, épave sur la plage, bivouac), UN ou DEUX conteneurs d'un niveau bien au-dessus (t3 à t5), cachés ou mérités, parmi quelques t1 et t2.
- Véhicules posés (`l:vehicules_...`) : décor seulement.

## Salles à carte (12 sur l'île ; seulement si votre mission le dit)
Porte à carte + lecteur DEHORS à côté (à 1 ou 2 blocs, à hauteur d'œil) ; salle derrière avec 6 à 12 conteneurs ; `v.notes["salle"] = {"couleur": "verte|bleue|rouge", "boite": [x0,y0,z0,x1,y1,z1], "porte": [x,y,z]}`.

## Composer un lieu : `villes/<zone>.py`
- `VOIES = [{"classe": "avenue|rue|ruelle|place|chemin|sentier|piste", "points": [[x, z], ...]}, ...]` : lignes COURBES, jamais 60 blocs tout droit ; la route générale (`$S/ile/routes/reseau.json`) arrive aux portes de la zone.
- Le réseau général est tracé : `$S/ile/routes/reseau.json`, image `$S/ile/routes/planches/reseau.jpg`. Clé `portes` = où chaque route arrive au bord de chaque grande zone (x, z, sens, largeur) : vos rues partent de
  là. Dans les hameaux, la grande route TRAVERSE le hameau et devient toute seule une rue avec trottoirs : n'ajoutez que les petites rues. Clé `gares` : amenez une rue devant votre gare ; gardez la voie ferrée
  libre sur 12 de large (Belcourt vers z -838, Valmont vers z 1010).
- `POSES = [[nom, graine, x, z, quarts, {options}], ...]` : x, z = coin nord-ouest du volume une fois tourné ; quarts = quarts de tour dans le sens des aiguilles d'une montre (0 : façade au sud, 1 : à
  l'ouest, 2 : au nord, 3 : à l'est). Options : `"y"` = hauteur imposée du plancher (bâtiments reliés entre eux), sinon l'assembleur prend celle de la rue ou du terrain.
- `v.notes["sol"]` : rien (l'assembleur aplanit sous le bâtiment et raccorde en pente douce autour, sur 3 à 6 blocs), `"pilotis"` (terrain laissé tel quel, poteaux jusqu'à y = -8), `"enterre"` (le volume apporte
  sa butte, on raccorde seulement), `"eau"` (posé sur l'eau ou le fond, rien n'est aplani).
- Jardins, clôtures, places, mobilier de rue : fonction facultative `amenager(T, poses)` dans `villes/<zone>.py`, appelée quand le sol est fini ; elle rend `(points, loot)` : points = tableau [x, y, z, ID]
  en coordonnées du monde, loot = `[[x, y, z, "t2_…"], …]` ; elle peut retoucher T et marquer ses parcelles (`T["occupe"] = 7`) : rien n'y pousse tout seul.
- Entre deux bâtiments : au moins 3 blocs, sauf mitoyens. Façade tournée vers sa voie, à 2 à 6 blocs du trottoir. Devant : un vrai aménagement (allée, muret, haie, cour), jamais un carré de terre.
- Hauteur du terrain et eau : `$S/ile/terrain/terrain.npz` (`h` dernier bloc plein, `n` huitièmes de couche au-dessus, `eau`, `mat`, `bio`, `foret`, indice [z + 2048, x + 2048]).

## Performances (condition du propriétaire : zéro perte d'images)
Pas plus de blocs « modèle » (props, vitres, clôtures, escaliers décoratifs) que nécessaire ; pas de façade entière en escaliers ; pas de boutons, trappes ou panneaux par dizaines ; intérieurs meublés sans
entasser. Rien d'animé. Blocs à données (lits de Minecraft, bannières, têtes, coffres) : évitez.

## Interdits
Aucun prénom, pseudo, marque, enseigne réelle, adresse. Pas de croix rouge sur fond blanc (croix blanche sur fond vert ou rouge). Pas de lieu de culte hors église et chapelle, pas de symbole politique ni
d'armée réelle. Blocs de commande, barrières, blocs de structure, spawners, blocs de base (`crac:`) : jamais.

## Collines rondes (28/12)

Le propriétaire a choisi la version D de `maquettes/relief_28dec` : montagnes bien plus basses, moins pentues, arrondies ; le reste de l'île ne bouge pas.
`terrain/collines.py` a retouché une fois `terrain.xz` (lire son en-tête avant d'y revenir) : villes, hameaux, côte, rivières, lac et barrage gardés ; l'observatoire
(70 blocs) et le bunker du Pic (24 blocs) sont descendus avec leur sommet ; château, mine, bunker du Bois et éoliennes gardent leur butte. Un nouveau lieu se pose
donc sur des collines : plus de sommet au-dessus de 145, plus de falaise à contourner. Photos : `outils/capture/scripts/ci_collines.json`.

### Mini collines (28/12, 14 h)

Retour du propriétaire sur les photos des collines D : « ça monte d'un coup, c'est pas une colline, c'est une falaise, c'est un pic » ; il veut « vraiment des sortes de mini
collines ». `terrain/buttes.py` a retouché `terrain.xz` une deuxième fois (lire son en-tête) : l'observatoire (38 blocs de plus) et le château (28 blocs) descendent avec leur
plateau, le terrain libre est plafonné vers y 103, aucune pente ne dépasse 0,42 bloc par bloc (les côtes gardent au plus une dizaine de blocs de falaise), et le sol ne
descend d'un lieu bâti qu'en pente douce. L'eau n'a pas bougé. Le passage secret du château n'est plus posé (il descendait 40 blocs dans une falaise), la gare haute du
téléphérique de Belcourt ne tient plus son sommet (Belcourt est reprise de l'ancienne carte).
Le soir même, le propriétaire précise : « il faut jamais vraiment des vrais pics de montagne ; des sortes de sphères qui montent un peu, un peu plat, et qui
redescendent ; c'est très chiant, les reliefs ». Le Bunker du Pic a donc suivi : sa terrasse descend de 21 blocs (y 86 ; pas plus bas, le lac du sud est à y 92), son piton
de 44 blocs est devenu un dôme de 30 (`batiments/bunker_pic.py`, `massif`), enterré depuis le 29/12 dans une colline d'herbe écrite dans le terrain (`terrain/dome.py`, voir la revue du terrain plus bas). Le Bunker
des Bois garde sa colline (13 blocs). Point le plus haut du terrain : y 113, contre 143.
Règle pour un nouveau lieu : jamais de pic, jamais de falaise ; une bosse ronde d'une quinzaine de blocs au plus, au sommet plat.
Cuvettes comblées (28/12, 16 h) : en comparant les photos du jeu au terrain, des trous sont apparus là où des buttes avaient été rabotées au bord de l'eau (une fosse de
57 blocs au nord de l'observatoire, descendue sous le niveau de la mer, une cuvette de 36 blocs à l'ouest, une presqu'île enfoncée de 16 blocs dans le lac du Pic derrière une
digue de deux blocs, des rivières perchées sur une levée). `terrain/cuvettes.py` les a comblés jusqu'à leur niveau de débordement, avec un léger bombé : il ne fait que monter,
ne touche ni l'eau ni ce qui est bâti, et peut être relancé. Après toute retouche du relief, chercher ces cuvettes fermées (le terrain d'origine n'en avait aucune de plus de
6 blocs).
Côtes adoucies (29/12) : il restait deux falaises de bord de mer, là où un plateau bâti arrivait jusqu'au rivage : sous les éoliennes du nord (33 blocs d'un coup) et sous
la base du Silo (26 blocs). `terrain/cotes.py` les a fondues (lire son en-tête ; `python terrain/coffre.py sortir ; python terrain/cotes.py [essai=dossier] ; python
terrain/coffre.py ranger`) : il ne fait que baisser, ne touche pas à l'eau, ne laisse aucune cuvette, et peut être relancé (la deuxième fois, rien ne bouge de plus d'un
quart de bloc).
- Éoliennes : tout le plateau descend de quinze blocs avec ce qu'il porte (y 95 -> 80 ; planchers des mâts, vues et hauteur de la zone recopiés dans
  `villes/ferme_vent.py` et `plan.py` : `python terrain/cotes.py hauteurs`), le poste d'observation enterré du sud-ouest aussi (y 89 -> 80, `villes/petits_lieux.py`).
- Silo : le puits ne peut pas descendre (son fond et la bouche de sa galerie de vidange sont au niveau de la mer) : le plateau reste à y 91, seule la côte descend. La bouche
  de la galerie garde une petite butte de 8 blocs, sinon sa voûte de béton sortirait de terre. Les gradins et la corniche de roche de `villes/silo.py` sont retirés.
- Partout dans ces deux zones : on sort de l'eau à pied (berge de moins d'un bloc), puis le sol monte à 0,42 bloc par bloc au plus jusqu'au replat. Plus grande marche au
  bord de la mer : 32,8 -> 8,5 blocs aux éoliennes (la rive d'une rivière qui tombe dans la mer, l'eau ne bouge pas) et 26,0 -> 9,6 au Silo (la butte de la galerie).
- Au bord de chaque zone, sur 56 blocs, la côte voisine se raccorde sans mur : il y reste donc ce que la côte d'à côté a de raide (au sud-ouest du Silo, une dizaine de
  blocs, là où commence la falaise de la grotte marine, qui n'a pas bougé).
- Reste ailleurs sur l'île (`python terrain/cotes.py mesurer`) : 45 endroits où le sol dépasse de plus de 10 blocs l'eau du niveau de la mer qu'il touche, hors bâti. Les
  pires : 29,6 blocs vers (-816, -1648), 27,1 vers (160, -1464), 22,9 vers (-552, -1796), 20,4 vers (584, -1244), 20,0 vers (-1582, -637). Ce sont surtout des bras d'eau
  étroits bordés d'un bourrelet plus haut que le terrain derrière lui. Pour en reprendre un : une zone de plus dans `ZONES` de `terrain/cotes.py`, puis le plan complet.
Images : `maquettes/relief_28dec/cotes_avant_apres.jpg` ; vrai jeu : `outils/capture/scripts/ci_cotes.json` (écrit par `python terrain/cotes.py photos`).

Revue du terrain (29/12, `maquettes/revue_29dec/terrain_rapport.md`) : des passes, chacune une règle générale sans liste d'endroits, relançable, à faire dans cet ordre
après `python terrain/coffre.py sortir` (puis `ranger`, le plan complet et ses contrôles). Chiffres avant et après : `python terrain/revue.py mesurer [--ou]`.
1. Côtes : `python terrain/cotes.py tenir` (après un plan : les lieux à hauteur écrite entrent dans le bâti tenu), puis `python terrain/cotes.py partout`. De la mer, le
   sol ne monte plus que de 0,30 à 0,42 bloc par bloc partout où rien n'est bâti ; on ne fait que baisser, l'eau ne change pas, aucune cuvette. La presqu'île de la
   prison y est passée comme le Silo : le plateau bâti garde sa hauteur, seule la rive descend. Les aiguilles de roche en mer sont des îlots bas (`terrain/paysage.py`).
2. Accidents des terres : `python terrain/accidents.py`. Trous et crevasses étroits comblés, plus de pente au-dessus de 0,75 (0,5 près d'une eau douce), roche fondue
   rendue à l'herbe.
3. Matières : `python terrain/raccords.py`, UNE fois par version (relancé sur son propre résultat, il mêle un peu plus). Les limites entre neige, herbe, herbe sèche et
   sable ondulent et s'effilochent en taches ; rives, plages et bâti tenu ne changent pas. La limite de la neige de Belcourt est peinte par `villes/belcourt.py`, pas ici :
   elle y est mêlée de la même façon (`masque_neige` : bruit fin `MELE`, et la neige s'arrête `RECUL` blocs avant le bord droit de la fenêtre de la ville).
4. Bosquets : `python terrain/bosquets.py semer` après un plan. La liste `terrain/bosquets.json` (x, z, rayon, phase) est une donnée : `vegetation.py` y plante quelques
   arbres de l'essence du pays et un rocher, `sous_bois.py` ses fourrés. Rien dans le cercle d'un lieu (sa végétation lui appartient), sauf au large de la piste de
   l'aérodrome. Coût : 293 bosquets, moins de 1 % d'arbres et 2,4 % de fourrés en plus. Ôter un bosquet : ôter sa ligne.
5. Colline du Bunker du Pic : `python terrain/dome.py`. Les salles (23 blocs de haut) ne peuvent pas descendre : c'est le sol qui monte autour, de loin (0,38 par bloc au
   plus), jusqu'au sommet du massif, sur tous les côtés sauf celui de la cour ; le bâtiment (`batiments/bunker_pic.py` : `berges`, `talus`, `habiller`) taille sa façade en
   deux épaulements d'herbe et ne garde en roche que le front autour de la porte (22 blocs de large : l'armurerie est juste au-dessus du sas), `villes/bunkers.py` rend
   le dessus du dôme à la forêt. On ne fait que monter ; chemin d'accès et sentiers gardent leur pente, les creux fermés par la colline sont comblés (0 cuvette nouvelle),
   l'eau ne change pas. Relancé sur son résultat : « déjà faite, rien ne bouge ».
6. Remblais des chemins : `python terrain/remblais.py` (pose les routes comme le plan, deux minutes par tour, quatre tours). Là où une route ou un chemin à flanc de
   pente tenait sur un mur de soutènement de plus de 3 blocs, le sol monte à la hauteur de la voie, garde un replat de 5 blocs, puis redescend en épaule d'herbe ; deux
   tours de finition font ensuite du talus de la voie le terrain lui-même, là où un muret restait. Murs de plus de 3 blocs sur toute l'île : 970 cases avant, 675 après ;
   en pleine pente 608 → 314 (le chemin de (-1140, 1110) : 73 cases de mur → 0). Ne sont pas touchés, et sont comptés à part : culées de pont (139), routes de rive
   (199 : l'eau ne change pas), rues tenues par le bâti, lacets trop serrés, versants de plus de 0,6 par bloc (une épaule y serait une falaise d'herbe). Le compte rendu
   donne aussi les marches de plus de 3 blocs au bord des voies, hors murs (3 364 → 3 239) : un mur ôté ne doit pas laisser une marche de terre à sa place.
Règles apprises : avant de fondre un relief, tout lieu à hauteur écrite doit être dans le bâti tenu, sinon il reste en l'air ou à nu ; les routes n'ont pas de hauteur
écrite, elles se reposent sur le sol au plan suivant (la voie ferrée et les ponts, si : ils sont tenus) ; une eau au fond d'un creux garde une levée autour d'elle, sinon
une colonne reste au bord de chaque cascade ; une passe qui baisse le sol vérifie qu'aucune cuvette d'avant ne grandit ; une passe qui le monte comble les creux
qu'elle ferme ; le profil d'une route est le sol lissé sous son axe : monter le sol sous elle la fait remonter d'un ou deux blocs, d'où le replat et la finition des
remblais ; le sol ne monte jamais contre du bâti tenu ni contre une autre voie plus basse (sinon une marche de terre à pic remplace le mur) ; **le plan se lance de la
racine du dépôt** (`python outils/ile/assembler.py plan`, comme GitHub) : lancé depuis `outils/ile`, il ne voit pas les modèles du mod et pose la version en blocs de
quelques objets (barques, caravane).
Images : `maquettes/revue_29dec/terrain_avant_apres.jpg` (depuis la racine du dépôt : `python outils/ile/terrain/revue.py vues avant|apres`, puis `planche` ; les aperçus
ne dessinent ni les arbres ni les fourrés modelés : les bosquets ne s'y voient pas) ; vrai jeu : `outils/capture/scripts/ci_revue_terrain.json` (`python
terrain/revue.py photos`, mêmes endroits et même angle que les photos du juge), jamais lancé.
Reste (29/12) : ce qui touche du bâti tenu (pointe de la prison, phare, lagune sous le viaduc de l'ouest, deux buttes de la zone Radio, bord de l'aérodrome) ; les murs de
soutènement des versants raides, des culées de pont et des routes de rive (liste à la fin de `remblais.py`, les pires : départementale à l'ouest de Belcourt vers
(-1036, -830), nationale vers (-598, -965)) ; au Bunker du Pic, les épaulements d'herbe de part et d'autre de la cour sont raides (les salles sont à 20 blocs derrière) ;
les marches autour des postes enterrés (plateforme du lieu) ; les fourrés de neige en arcs ; les marches et cascades de rivière (l'eau ne change pas).
Image : `maquettes/relief_28dec/mini_collines_coupes.jpg`.

## Bâtiments de l'ancienne carte, un par un (28/12, 22 h ; par défaut depuis le 29/12)

Après avoir vu les villes reprises dans le vrai jeu, le propriétaire a changé de cap : « je veux pas les villes en entier, je veux vraiment juste les bâtiments, et après
on met nos routes et tout, parce que la structure générale des anciennes villes était horrible », et « il faudrait revoir aussi les couleurs : un bâtiment orange et gris,
ça me fait serrer le poing ». La pose d'une ville entière (section suivante) est **éteinte** ; nos rues, nos parcelles et nos lieux de jeu restent, et **les bâtiments des
villes, des hameaux et des zones viennent de l'ancienne carte, posés un par un et recolorés** (planches : `maquettes/batiments_anciens_28dec/`). Il faut donc l'ancienne
carte (`cache/ancienne/`, Release `carte-loot`) pour fabriquer l'île.

**Revenir aux bâtiments fabriqués** : `HZ_ANCIENS=0 HZ_VILLES=villes/fabriques` devant `assembler.py`, `jeu.py` et les suivants (`villes/fabriques/` garde les plans des
villes du 28/12 ; rien d'autre à refaire).

- **Catalogue** (`anciennes/catalogue.py extraire`, puis `compter` ; refait tout seul s'il manque) : chaque bloc couvert entier de l'ancienne carte (murs, toit, dedans,
  meubles à fouiller), sans son terrain, sa rue ni son jardin. Chaque fiche dit l'emprise, la porte d'entrée, le genre et le milieu d'origine (`classer.py`), et ce que
  l'on voit du ciel : `trous` (cases à ciel ouvert au milieu du toit : le modèle n'est jamais posé), `cour` (grande cour fermée), `toit_pente`, `toit_objets`, `grilles`.
- **Couleurs** (`anciennes/couleurs.json`, lu par `couleurs.py` : `verifier`, `compter`, `restes`) : table de remplacement de blocs par milieu. Plus de toit orange, bleu
  ni vert, plus de crépi saumon ni ocre, plus de brique rouge orangé. Seulement des blocs qui existent déjà et de la même forme. **Piège** : dans le pack du jeu, un bloc
  n'a pas l'allure de son nom (le béton gris a les côtés en brique rouge : c'était lui, les « rapiéçages orange dans les murs gris ») : `python anciennes/couleurs.py
  restes` regarde toutes les faces et compte ce qui reste de vif dehors (29/12 : 12 murets de brique sur 387 modèles ; bandes d'enseigne rouges laissées, 597 blocs).
  Vu dans le vrai jeu le 29/12, puis corrigé : le soubassement brun-rouge sous la tôle grise d'un hangar repris (« orange et gris ») devient gris dans les zones militaires et
  industrielles (règle des rapiéçages, milieux `militaire` et `industriel`), et les murs de jardin de nos rues (`mur_brique`, `pilier_brique` de `villes/_urbain.py`), qui
  étaient en terre cuite grise, une brique rouge orangé dans le pack, passent au brun sombre des murs de brique repris.
  Toujours regarder une planche après un changement (`anciennes/planches.py couleurs sortie.jpg ident…`).
- **Pose dans les villes et hameaux** (`villes/_anciens.py`, branché dans `villes/_urbain.py`) : le plan d'une ville choisit dans le catalogue, avec les vraies emprises,
  un ancien bâtiment du genre voulu et du milieu du lieu, porte vers la rue ; jamais deux fois le même à la suite. Règles (`convient`, `GENRES`) : ni militaire ni prison
  hors de leurs zones, pas d'industrie dans une rue d'habitation ; village et hameau : seulement maisons, fermes, granges et petits commerces à toit en pente, sans
  fenêtres grillagées ; désert : ses modèles, plus les bâtiments à toit plat des villes, fondus dans le sable par la table. Restent fabriqués : salles à carte,
  recycleurs, lieux reconnaissables (`GARDES`), ruines voulues, médina et souk de Mirage ; un bâtiment public sans ancien à sa taille reste fabriqué plutôt qu'un vide.
  Devant chaque porte : un couloir vidé de tout objet, où rien ne glisse non plus quand le sol est fini (`couloir`). Les emprises des autres lieux (caves, gares,
  Vertigny…) sont réservées (`autres_lieux`).
- **Pose dans les lieux écrits à la main** (`_anciens.zones`, appelé par l'assembleur) : dans les zones militaires et d'industrie, seuls les bâtiments ordinaires
  (`ORDINAIRES` : casernement, mess, bureaux, poste de garde…) laissent leur place à un ancien bâtiment du même genre, porte sur la porte ; tentes, miradors, hangars
  d'avions, cuves, tours et enceintes restent. Prison et Vertigny ne changent pas. `anciennes/gardes.json` (facultatif) : `[lieu, x, z, raison]` pour en garder un.
- **Butin** : les anciens bâtiments gardent tous leurs meubles ; un lieu qui a ainsi plus de conteneurs que son barème (`anciennes/bareme_butin.json`, les nombres du
  plan fabriqué) en remplit moins à la fois (`jeu.py`, `frein`) : rien n'est retiré, le lieu ne donne pas plus qu'avant.
- **Après tout changement** (catalogue, table, règles) : `python anciennes/essai_ville.py tout dessiner` (les 7 villes et les 12 hameaux, 2 minutes ; `<lieu> dessiner`
  pour un seul), `python assembler.py plan` (0 avis), `python jeu.py` (0 point à revoir), puis les contrôles : `python anciennes/essai_ville.py ile anciens portes`
  (porte dégagée et de plain-pied, par lieu), `… ile anciens bilan` (anciens posés, fabriqués gardés, parcelles vides, par lieu), `python anciennes/controler.py
  --en-l-air` (0 amas), `python anciennes/couleurs.py restes`. Planches et script de captures du vrai jeu (points de vue choisis sur le plan du moment) :
  `python anciennes/planches_ile.py planches` et `… photos` (`outils/capture/scripts/ci_batiments_anciens.json`).
- **Toujours lancer le plan depuis la racine du dépôt** (`python outils/ile/assembler.py plan`, comme GitHub), après `python outils/ile/terrain/coffre.py sortir` si
  `terrain.xz` a changé : lancé depuis `outils/ile`, le plan ne voit pas les modèles du mod (`Path("modules")`) et pose la version en blocs de quelques objets
  (barques, caravane) ; et un `terrain.npz` resté d'une version d'avant fait tourner le plan sur l'ancien terrain sans rien dire (vu le 29/12 au soir).
- **Chiffres du 29/12** : 683 anciens bâtiments posés (93 modèles), 373 bâtiments fabriqués gardés dans ces lieux, 0 parcelle vide ; 683 portes sur 683 dégagées.
  Sur les 387 modèles du catalogue, 126 sont écartés pour un creux dans le toit (certains ne sont qu'un toit plus bas entre deux pignons, ou un toit de neige perdu
  au découpage sur l'île arctique : à affiner si l'on veut plus de variété).

## Revue de logique du 29/12 : les règles apprises

Le propriétaire a demandé une revue de toute la carte (« que ce soit pas devant des portes, les étagères collées au mur, une voiture, faut pas qu'elle fasse qu'un bloc
de largeur, les grillages des zones militaires au moins hauts de 3 »). Un juge a relu le monde bloc par bloc ; ses programmes sont dans `revue/` (notice :
`revue/LISEZMOI.md`, tout relancer après une fabrication : `python3 revue/tout.py`). Ce qui en reste, pour tout nouveau lieu :

- **Grillage d'enceinte : 3 blocs au moins** (aérodrome, Silo, Base Sentinelle, postes, Gaz, industrie, carrière, bunkers), comme la prison : deux `d:grillage` et un
  `d:grillage_haut`, plus haut encore au pied d'une pente (`enceinte.py` : `colonne` pour une clôture qui suit le terrain, `volume` pour celles d'un bâtiment). Une
  brèche se demande (`trous=`), elle ne se tire plus au sort. Les clôtures basses de jardin restent basses ; le square de Radio a une barrière de bois.
- **Plus aucune épave de voiture d'une case** (`u:epave_rouge`, `epave_bleue`, `epave_brulee`, `epave_retournee`, `voiture_couchee`) : au plan, chacune devient la
  voiture accidentée pleine taille (`heraliz_decors:voiture_accidentee`, 2 × 4) si elle a sa place (pas dans un mur, pas devant une porte, au sol), sinon elle est
  retirée (`epaves.py`, ligne « épaves : … » du plan). Les 35 bus un peu courts (6,6 × 2,2) restent.
- **Jamais de gravier ni de sable au-dessus du vide** : une dalle haute dessous (`regles.soutenir`, dans chaque bâtiment et à l'écriture des régions).
- **Rien contre une porte, meubles dos au mur** dans les bâtiments fabriqués (`regles.degager`, `regles.adosser`, mêmes familles de meubles que le juge) : l'objet posé
  devant ou derrière une porte glisse contre un mur ou part, un meuble à adosser de profil ou face au mur est retourné, un objet mural sans mur est retiré.
- **Anciens bâtiments** : une seule matière par mur (`anciennes/couleurs.py`, `unifier` ; contrôle `couleurs.py rapiecages`) : un rapiéçage prend la couleur du mur
  qui l'entoure, jamais une couleur à part (dans le vrai jeu, les rapiéçages bruns faisaient un damier) ; plus de rouge vif ni de sol criard (table) ; un sol sous
  les pièces qui laissaient voir l'herbe. Sortis du catalogue (`anciennes/ecartes.json`, `catalogue.ecarter`) : les modèles jugés sur photo, les jumeaux, et d'office
  tout modèle sans porte ni pièce close ou dont un étage est à ciel ouvert. Deux jumeaux comptent pour un seul modèle quand on évite les répétitions (`famille`).
- Fausse alerte à connaître : les arcades orientales se traversent ; la médina de Mirage n'était pas fermée.
- Les règles ne touchent jamais à la moitié d'un objet en deux blocs (lit de prison, lit superposé : `regles.LIES`), ni aux mâts d'éclairage de l'aérodrome.
- Chiffres du juge, avant puis après (carte fabriquée ici le 29/12, `maquettes/revue_29dec/logique_rapport_apres.md`) : colonnes de grillage sous 3 blocs dans les
  zones militaires et d'industrie 5 217 → 121 ; petites épaves 226 → 0 ; conteneurs hors de portée 447 (291 sans la fausse alerte des arcades) → 68 ; gravier ou
  sable sur le vide 827 blocs → 0 ; objets contre une porte 97 → 0 ; objets muraux sans mur 56 → 1 ; meubles seuls au milieu d'une pièce 297 → 133. Les falaises
  et l'eau tenue par rien sont du ressort du terrain (`terrain/`).

Dernier lot du 29/12 au soir (les restes de la liste) :

- **Épaves variées** (`epaves.py`) : une petite épave devient un des véhicules pleine taille qui existent déjà sans butin (deux familles de voitures en quatre
  couleurs, pick-up, camionnettes, tracteur rouillé à la campagne et à la casse) ou la voiture accidentée, tournée dans un des deux sens de la rue (quatre dans
  une casse) ; jamais deux fois le même modèle à moins de 14 blocs quand un autre tient. Sur un râtelier de la casse et dans un tas (une épave posée sur une
  autre), la voiture accidentée seule : un autre modèle dessous laissait celle du dessus en l'air. Dans les
  casses et sur les parkings et fourrières seulement, au plus une épave sur quatre devient une voiture à fouiller (`t1_vehicule_civil_*`) : son butin est écrit
  dans `poses.json` (`amenagement_epaves_<zone>`), ligne « épaves : N voitures à fouiller ajoutées » du plan.
- **Dedans, pour tout bâtiment, anciens compris** (`regles.finir`, après `degager` et `adosser`) : un lit qu'aucun côté ne touche glisse tout droit jusqu'à un mur
  (trois cases au plus, les deux moitiés ensemble) ; un meuble large à adosser, seul au milieu d'une pièce couverte, recule jusqu'au mur (cinq cases au plus) ; un
  meuble pris entre deux murs part, sauf dans une cabine ; un conteneur dont une case invisible manque est complété, ou retiré avec son butin si un mur ou un autre
  objet tient la case ; un objet de décor en plusieurs cases coupé par autre chose part ; un objet à poser sans rien dessous, à l'étage, part. Quand la montée de
  niveau donne un meuble plus grand (bibliothèque d'une case → deux), ses cases en plus sont posées là où la place est libre (`niveaux.poser`).
- **Dehors, à l'écriture d'une région** (`regles.dehors`) : un transat, un panneau de route ou une balise coupés par un mur ou une haie partent ; un banc en l'air,
  une boîte aux lettres sur l'asphalte, un tag face au mur du voisin aussi ; un panneau planté dans une chaussée en pente est vu. Une colonne d'enceinte au bord
  d'un talus ou d'un trottoir posé après elle est montée à trois blocs depuis le côté haut, de deux blocs au plus (`enceinte.rehausser`, même filet dans
  `revue/grillages.py`) ; le côté haut doit être du vrai sol qui continue une case plus loin : jamais un bac, un vélo, un panneau accroché, un muret ni un mur
  (premier essai sans cette règle : 366 colonnes montées, dont des bosses à côté d'objets ; avec : 236). Un véhicule de décor dont aucune case ne repose sur
  rien descend jusqu'au sol (`regles.au_sol` : l'épave d'avion de l'aérodrome flottait à deux blocs sur le terrain retouché).
- **Seuil plus bas que la rue** (`regles.seuils`, au plan) : devant la porte d'un ancien bâtiment, la couche de pavés posée en plus sur le bloc de la rue est
  retirée et une dalle fait la demi-marche (Clairval). Dans une rue qui demande deux genres de bâtiments, un modèle bon pour le premier n'est plus compté comme
  « à défaut » (`villes/_anciens.py`, `_candidats` : Pont-Rouge avait une parcelle vide).
- **Brèches voulues** : les trous des enceintes sont tous écrits dans les programmes des lieux (`trous=`, portillons, pan couché) ; leur liste relue est dans
  `revue/breches.json`, et le juge ne compte plus grave qu'un trou qui n'y est pas. Le juge compte aussi un lit en deux blocs comme un seul objet (avant, le pied
  d'un lit dont la tête touche le mur sortait « au milieu » : 230 fausses alertes sur 370).
- Commissariat : dans les cellules du sous-sol, le lit était derrière la porte et la grille devant le passage ; le lit est passé derrière la grille, dos au mur.
- Plateforme en mer : le treillis du derrick passait au-dessus du haut de l'échelle (passerelle de l'accrocheur jamais atteinte) : ouvert. La salle à carte rouge
  du pont bas est fermée exprès (porte de coffre) : le juge la compte « jamais atteinte », fausse alerte.
- Troncs géants de Vertigny : essai d'une section en octogone avec chicots (`maquettes/revue_29dec/troncs_vertigny_essai.jpg`), pas nettement mieux : rien changé.
  Dans le pack du jeu, leur bois (`dark_oak_wood`, `mangrove_wood`) porte déjà une vraie écorce ; c'est l'aperçu qui les montre bruns et lisses.

## Terrains de clan (02/01) : `villes/zx_terrains.py`

Les places fixes du nouveau système de bases (31 × 31 blocs, `ARCHITECTURE.md`, « Terrains de clan ») sont écrites par l'île, jamais à la main :

- **La liste** : `donnees/terrains.json` (id figé `t01`…, x y z du bloc de sol au milieu, sens de l'entrée, genre, climat, chemin). Un terrain retiré laisse un trou
  dans les numéros : on ne renumérote jamais. `python outils/ile/villes/zx_terrains.py ecrire` recopie la liste dans `serveur/config/crac/terrains.json`.
- **Dans le plan** (`zx_terrains.amenager`, après les villes et les scènes de bord de route, avant les replats) : un carré de 37 × 37 (le terrain et 3 blocs de bord)
  d'un seul niveau et d'une seule matière (herbe, terre ou sable tassé selon le lieu), raccord en pente douce comme les replats, clairière (aucun arbre à moins de
  4 blocs du carré), carré noté « bâti » : ni arbre, ni fourré, ni herbe, ni replat, ni petite scène dessus. Quatre piquets aux coins, deux plus hauts à l'entrée,
  tous hors du carré (poteaux de clôture en sapin : aucun bloc neuf) ; chemin de terre (piste de sable tassé dans le désert) jusqu'à la voie si elle passe à moins de 60 blocs. Une place prise par autre chose est sautée et dite.
- **Choisir les places** (`villes/_terrains_placer.py` ; refait et renumérote toute la liste : seulement avant la mise en ligne, avec `--refaire` ; ensuite, la liste
  se retouche à la main) :
  `HZ_TERRAINS=photo python3 outils/ile/assembler.py plan` (le sol tel que les terrains le trouvent, 5 min, s'arrête tout seul), un `jeu.py` récent (masque des
  bases, points du jeu), puis `python3 outils/ile/villes/zx_terrains.py placer 72 --refaire`. Règles : carré libre et sec, hors des zones interdites à la construction,
  3 blocs de terrassement au plus, 60 blocs au moins (depuis le bord du terrain) d'un lieu militaire, d'un bunker, d'une gare, d'une extraction, d'un coffre de
  bunker, de la zone irradiée, d'une plage du cargo et de tout le disque d'une zone d'arrivée de joueurs, 90 blocs entre deux terrains (bord à bord) ; pas de
  sommet voisin qui plonge dedans (12 blocs plus haut à 70 blocs du milieu, 18 à 110), pas de cuvette, accès à pied ; un tiers près d'une ville (80 à 200 blocs),
  un tiers en campagne avec un chemin, un tiers reculé. D'abord les places les plus éloignées les unes des autres, puis on remplit.
- **`jeu.py` vient après** : extractions et zones d'arrivée sont rechoisies à chaque plan et s'écartent maintenant des terrains (`LOIN_TERRAIN`, 60 blocs, tout
  le disque d'une zone d'arrivée). « placer » évite les zones d'arrivée du dernier `jeu.py` : sans cela, `jeu.py` perdait ses grandes zones (24 → 17).
- **Contrôle** : `revue/c8_terrains.py`, lancé à la fin de `revue/tout.py`, dans les vrais blocs de la carte fabriquée (plat, d'une seule matière, libre sur
  24 blocs, zones interdites, distances, accès à pied, fichier du serveur identique à la liste ; code 1 au moindre problème ; sur les 3 blocs de bord, la couche
  pleine de même hauteur que l'assembleur pose au bord d'une marche est admise, jamais dans le carré de 31). Il lit le masque et les points du
  dernier `jeu.py` : toujours plan, puis `jeu.py`, puis régions, puis la revue.
- **Limites connues** : aucun terrain dans la neige (toute l'île arctique est interdite à la construction) ; les deux tiers de la terre sont interdits à la
  construction, d'où des terrains groupés dans le centre-nord et l'est ; la forêt perd environ 1 400 arbres (1,8 %) sous les clairières. Un arbre abattu peut
  repousser sur un terrain vide (`heraliz_recolte` ne connaît pas les terrains) : à régler dans le mod. Images : `python3 outils/ile/terrains_planches.py carte`,
  `vues` (notre aperçu) et `captures` (script du vrai jeu `ci_terrains.json`) ; planches dans `maquettes/bases_1jan/terrains/`.
- **Arbres dans notre aperçu** : il ne dessine les arbres modelés que si leurs modèles sont dans `outils/ile/props/` (45 Mo, jamais enregistré) :
  `python3 modules/monde/outils/rue/fabriquer.py --sortie <dossier temporaire>/assets/heraliz_decors --seulement arbres --apercu outils/ile/props/assets/heraliz_decors`
  (avec `--sortie`, rien n'est écrit dans `modules/`). Sans cela, une forêt sort comme un pré nu.

## Villes entières de l'ancienne carte (28/12, éteint par défaut le soir même)

Le propriétaire ne veut plus des bâtiments écrits par programme dans les villes (objets devant les portes, toits « cassés », trous) : « tous nos anciens bâtiments étaient
bons ». Les villes et villages de l'ancienne carte (« Île 4 », Release `carte-loot`, lue seulement, jamais modifiée) sont donc repris bloc pour bloc et posés sur le nouveau
terrain : `anciennes/` (`lire.py` lit l'ancienne carte, `greffer.py` fait tout le reste, `boites.json` dit quoi prendre, `villes.json` où le poser).

- **Ce qui est repris** : les 14 villes (Bellerive, Port-Margot, Valmont, Marbois, Belcourt, Clairval, Gaz, Mirage, Aérodrome, Base Sentinelle, Silo, Prison, Arctique,
  Radio), Vertigny (l'ancien « parc »), Rochebrune (l'ancienne « faille ») et 11 anciens villages à la place des autres hameaux. Une ville reprise ne garde de neuf que ses
  raccords aux routes générales et, si elle en portait une, le bâtiment de sa salle à carte (`SALLES` de `greffer.py`), reposé tout seul au bord de l'ancienne ville.
- **Restent neufs** (ils portent du jeu) : gares et voie ferrée, bunkers des Bois et du Pic, barrage, observatoire, château, mine, quais du port et cargo, plateforme, labo,
  casse, camping, carrière, éoliennes, oasis, ponts, et les petites scènes au bord des routes, sur les plages et dans la nature.
- **Règles de la reprise** : un bâtiment est pris entier ou pas du tout (ce qui toucherait l'eau, la voie ferrée, une gare, une route générale, un lieu gardé ou une ville
  voisine n'est pas repris). Un bâtiment, c'est un bloc couvert d'au moins 4 de haut et 3 de large, murs, toit et dedans, avec ce qui le touche à 2 cases
  (`_batiments` de `greffer.py`) ; les clôtures, murets et objets vont par petits morceaux entiers, et une longue clôture peut être coupée par une route. La rue au pied
  d'un bâtiment non repris reste, sans son bord de toit ; une rue passe en remblai sur un ruisseau de moins de 9 blocs ; l'ancienne voie ferrée et ses gares ne viennent pas ; les anciens arbres en blocs de feuilles sont remplacés par des arbres modelés au même pied
  (les haies basses restent) ; le sol sous la ville prend ses anciennes hauteurs (+ `dy`), fondu autour à 0,3 bloc par bloc au plus (ni butte ni marche) ; une ville verte
  posée dans le froid reçoit une couche de neige, une ville de neige posée au chaud la perd.
- **Changer la place d'une ville** : `python anciennes/greffer.py caler [ville…]` cherche la meilleure place (peu de terre à bouger, aucun côté qui dépasse du terrain de plus de 6 blocs : ni butte
  ni trou, peu de bâtiments perdus, pas de rivière au milieu, près de sa zone du plan) et écrit `villes.json` (dx, dz, dy). Dans `boites.json` : `"large"` (jusqu'où chercher), `"vers": [x, z]` (viser ailleurs que le centre
  du plan), `"fixe": [dx, dz]` (place imposée). Sans nom, tout est recalé, les grandes villes d'abord : à refaire après tout changement du terrain ou du réseau de routes.
- **Refaire ensuite** : `assembler.py plan`, `jeu.py`, puis `python anciennes/vues.py photos` (script des photos du vrai jeu, `outils/capture/scripts/ci_villes_anciennes.json`)
  et `python anciennes/vues.py planches [ville]` (une planche par ville, `maquettes/villes_anciennes_28dec/`). Après `assembler.py regions` :
  `python anciennes/controler.py [ville] [--ou] [--quoi=mot]` compare les blocs écrits à ceux de l'ancienne carte (`--ou` : où sont les différences). Ce qui reste
  « différent » : les branches des anciens arbres en blocs, qui ne tenaient plus à rien.
- **Petites scènes** : celle qui tomberait dans une ville reprise ou en travers d'une de ses rues n'est pas posée (avis « laisse la place »).
- **Rien en l'air** : un amas de blocs d'une ancienne ville qui ne tient à rien (aucun chemin de blocs, même en diagonale, jusqu'au sol ou à l'eau) n'est pas repris
  (`_tient` de `greffer.py`) : ce sont les branches en clôtures, murets, portillons et trappes des anciens arbres en blocs, dont le tronc et les feuilles sont retirés. Ce
  qui est accroché à un bâtiment reste. La dernière passe (`asseoir.py`) ne retire donc plus rien d'un morceau d'ancienne ville. Compter, après `plan`, sans écrire de
  région : `python anciennes/controler.py --en-l-air [ville] [--ou]` (0 amas attendu partout).
- **Anciens arbres à tronc de murets** (`_arbres_en_murets` de `greffer.py`) : l'ancienne carte a aussi des arbres « dessinés », tronc en murets (andésite, briques de
  boue), branches en clôtures, portillons et trappes. Ils sont retirés en entier et remplacés par un arbre modelé au même pied, comme les arbres à tronc de bois ; sans
  cela ils restaient debout, nus, une fois leurs feuilles parties. N'est pris pour un arbre qu'un amas isolé de murets et de clôtures, haut d'au moins 6 blocs, qui part
  du sol, qui portait des feuilles, sans clôture courant à son pied, et qui ne touche aucun bâtiment : pilier de portail, poteau, mur bas, pied de mirador restent. Les
  arbres morts voulus de la zone radio (même forme, sans feuilles) deviennent des arbres morts modelés. Un cas douteux est laissé et dit à chaque plan
  (« amas de murets laissé en … »). Changer cette règle : augmenter `VERSION` de `greffer.py`, pour que `cache/ancienne/` soit refait.
  Les petits aussi (arbrisseau : un poteau de clôtures et deux ou trois branches, dès 3 blocs de haut), avec une preuve plus stricte : 3 feuilles au moins, trois
  colonnes au plus au pied, et rien d'autre que le sol et ses feuilles ne le touche (un lampadaire, un poteau d'enseigne, un poteau sous un auvent restent) ; un
  jeune arbre est replanté (`JEUNES` : jeune bouleau, petit épicéa, sinon jeune arbre tordu). Un arbre posé sur un chemin, un pavé ou de la terre battue compte
  comme posé au sol, et un rocher contre le tronc n'est pas un bâtiment. Tout arbre est replanté à la hauteur exacte de l'ancien pied.
- **Plan recentré** : `greffer.recentrer()` déplace le centre et le rayon des lieux de `plan.py` sur ce qui est vraiment posé (appelé par l'assembleur puis par `jeu.py`) :
  zones de loot, territoires, drapeaux, arrivées et noms de la carte suivent tout seuls. `plan.py` lui-même garde la place des villes neuves.
- **Butin** : les anciennes maisons ont 14 à 19 meubles ; `jeu.py` ramène donc le nombre de meubles pleins à la fois à celui de l'ancienne carte (`PLAFOND_ANCIEN`).
- **Éteint par défaut** depuis le 28/12 au soir : sans rien, l'île a ses villes neuves. `HZ_GREFFES=toutes` repose toutes les villes entières (nécessaire aussi à
  `greffer.py caler`, `controler.py`, `vues.py`) ; `HZ_GREFFES=gaz,radio` ne pose que celles-là.

## Vérifier avant un envoi (24/12)

- `python assembler.py verifier 3` : construit une fois chaque bâtiment posé (2 minutes) et dit ceux qui échouent. La fabrication s'arrête si un seul lieu manque.
- Une ville seule : `python villes/_essai.py <ville> plan`, puis `vue x z rayon image.jpg --oeil "x,+1.7,z,lacet,tangage;…"`.
- Sans occuper la machine : `python outils/ile/atelier_github.py <nom> '<commande>'` fait tourner la même commande sur une machine de GitHub et ramène les images.
- Lumière des pièces : `registre.construire` pose les lampes manquantes puis des points de lumière invisibles (`batiments/_lumiere.py`, `adoucir` : 9 au moins, 8 en souterrain,
  7 en ruine). Vos lampes gardent leur tache plus vive ; `v.notes["sombre"] = True` pour un lieu que vous voulez noir. Les passages `registre.py` + `_lumiere.py` vont ensemble.
- Une ville tient dans DEUX fichiers calculés ensemble (`_<ville>.json` et `_<ville>.npz`) : jamais l'un sans l'autre.
- Les aperçus de pièces sont éclairés à 7 au moins : ajouter `--vraie-lumiere` à `apercu.py` pour voir l'obscurité du jeu.
- `lampe_rouge_fixe`, `gyrophare` et les lampes de bunker rougissent TOUT l'écran à moins de 20 blocs : seulement devant une porte à carte.
- `large_vehicle_door` (bunker) est dessinée de travers dans le jeu : prendre `vault_door`.

## Photos du vrai jeu (24/12)
Chaque `villes/<lieu>.py` peut donner une liste écrite telle quelle : `VUES = [["place", 128, "+1.7", 432, 250, 2], ["entrepot_dedans", -1400, 67.7, 455, 90, 5]]` : nom, x, hauteur de l'œil au-dessus du sol ("+1.7") ou y exact de l'œil
(dedans, sur un toit), z, lacet (0 sud, 90 ouest, 180 nord, 270 est), tangage (+ vers le bas). 8 à 14 vues par lieu : c'est ce que le vrai jeu photographie à chaque version de l'île ; je vous renvoie les photos. La machine d'ici est très chargée :
préférez ces photos aux grandes vues `assembler.py vue` (réservez-les aux contrôles de pose), et jamais plus de 2 aperçus à la fois par équipe.

Salles à carte : `SALLES_RELEVEES` de `niveaux.py` (vertes de 619 à 744 hérals, Mirage et cargo vers 1 667) est à `True` : accord du propriétaire le 26/12.
