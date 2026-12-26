# Méthode des textures (26/12) : comment atteindre la règle

La règle est dans `REGLE_TEXTURES.md`. Ici, le mode d'emploi de la boîte de peinture validée par le propriétaire sur la pompe à essence, la chenillette et la porte de motel :
`modules/monde/outils/rue2/photos.py`. Elle part de vraies matières (photos CC0 d'ambientCG), pose notre couleur, et cuit le relief et les creux dans l'image, lumière venant d'en haut à gauche.

## Démarrer
```
MATIERES=<dossier des photos> python modules/monde/outils/rue2/fabriquer_objets.py engins
```
Le dossier contient un sous-dossier par matière (`Metal022`, `Wood049`…) avec Color, Normal, AO et Roughness. Les photos ne vont jamais dans le mod : seulement l'image cuite.

Un peintre est une fonction qui reçoit la toile `T` d'une face. Unité : 16 points = 1 bloc. `T.s` va vers la droite, `T.t` vers le bas, `T.w` et `T.h_` sont la taille, `T.P` la place dans l'espace, `T.c` la couleur, `T.h` le relief,
`T.a` l'opacité, `T.b` la brillance, `T.g` la lumière propre. `T.mettre(distance, couleur, force, haut=, rond=, brillant=)` pose une forme.

## Dans l'ordre, pour chaque face
| Étape | Outil | Réglage qui marche |
|---|---|---|
| 1. la matière | `laque_photo` (carrosserie), `tole`, `peinture`, `acier`, `inox_photo`, `fonte`, `bois`, `vinyle`, `gomme`, ou `matiere(T, nom, teinte, taille)` | teinte franche ; `taille` 16 à 26 points pour l'image entière : plus petit, le grain devient du bruit |
| 2. les formes | `T.mettre`, `boulon`, `zebra`, joints sombres de 0,1 à 0,2 point | un joint = un trait sombre, un relief, un filet clair au-dessus |
| 3. l'usure | `ecailler` (arêtes ; `sauf` : côtés à épargner), `coulures` (sous un boulon ou une charnière), `boue` (bas), `poussiere_haut` (dessus) | éclats fins, sur les arêtes et là où ça frotte ; jamais au milieu d'une tôle |
| 4. ce qui raconte | `pochoir`, `etiquette`, `T.texte` | un ou deux par face, en français, aucune marque |

Pour ajouter seulement du vrai grain à un peintre existant : `grain_photo(T, "MetalPlates013", 22, 0.45)`. Il garde les couleurs et enlève les grandes taches de la photo.

## Vitres et intérieurs
`vitre_vraie(objet, coins)` pose une vitre transparente (image commune `rue2/vitre`). Le programme écrit alors tout seul un modèle en deux parties : le corps, et le verre dessiné après. Derrière, il faut un vrai intérieur, même simple :
siège à boudins (`vinyle`), volant, tableau de bord avec cadrans, plancher sombre. L'intérieur peut être à la moitié de la finesse du dehors.

## Finesse et mémoire
`D` = points d'image par point de bloc : 4 = 64 par bloc, 6 = 96, 8 = 128 (poignées, serrures, cadrans). Le troisième nombre de `LOTS` dans `fabriquer_objets.py` multiplie tout un lot. Une seule image par lot, large de 1 024.
Place en mémoire = largeur × hauteur × 4 octets, plus un tiers pour les tailles réduites.

## Matières qui se répètent
`matieres_blocs.py` : `per` (bruit sans raccord) et `grain_per` (photo raccordée sur les quatre bords). Regarder toujours la case répétée trois fois sur trois : une tache qui se voit une fois se voit partout.

## Rester léger, rester Minecraft
- Un objet refait n'a jamais plus de faces qu'avant, sauf s'il existe à moins de dix exemplaires sur l'île. Le détail se peint dans l'image, il ne se sculpte pas.
- `sobre(o)` en tête d'un objet : moins de côtés aux tubes et aux disques, et `elaguer.py` retire à la fabrication les faces qu'on ne voit jamais (dessous, dedans, contre un mur).
- Un objet en morceaux (porte, meuble de plusieurs cases) est dessiné en entier par une seule case ; les autres sont vides.
- Ce qui est porté ou ressemble à un personnage (masques, brassards, cadavres) : cubes droits et points à la taille de la peau, avec les outils des tenues (`modules/equipement/outils/tenues/masques.py`).

## Pièges déjà payés
- Images trouées : chaque point plein ou vide, et la couleur du plein dans le vide (sinon liseré clair de loin). Contrôle : `python outils/images_trouees.py`.
- `CorrugatedSteel005` avec du relief fait des rayures verticales : relief à 0.
- Photo de rouille entière = taches partout. La rouille vient de l'arête ou du boulon, pas de la photo.
- Un texte sur une porte en deux moitiés sort deux fois si on oublie le décalage : `ecrire()` de `portes.py`.
- Toujours regarder l'objet de très près et à 20 blocs avant de le montrer.
