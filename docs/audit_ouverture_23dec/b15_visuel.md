# Rendu visuel du jeu : 5 propositions en images (étude b15, 23/12)

Étude et maquettes seulement : **rien n'a été changé dans le jeu**. Tout est dans `maquettes/visuel_23dec/`, à valider sur images
par le propriétaire (règle 6). Textures dessinées par nos programmes, rien de copié.

**En deux mots** : le plus gros défaut visuel est dans les arbres. Le profil Performance (celui de tout le monde) dessine les
trous des feuilles en **noir pur**. Quatre propositions de textures le corrigent, avec les troncs, l'eau, le sable et la terre :
même nombre de faces à dessiner, grande texture des blocs à la même taille, image plus claire. La cinquième (la nuit) demande de
changer du code et touche au jeu : c'est un choix du propriétaire.

**Aucune de ces textures n'a été vue dans le vrai jeu.** Les images sont calculées hors du jeu, à partir de la vraie carte (copie
publique du 17/11), avec les textures, les couleurs et la lumière du jeu (ni zombies, ni armes, ni interface). Pour savoir si on peut
s'y fier, `0_vraie_capture_et_calcul.jpg` met une vraie capture d'aujourd'hui à côté de l'image calculée au même endroit : ciel et
herbe ont les mêmes couleurs à 5 % près. Dans le vrai jeu, le feuillage proche est même un peu plus noir, et les arbres lointains sont
plus brumeux. L'image de nuit, elle, n'a pas pu être comparée (aucune vraie capture de nuit). Les images par seconde n'ont pas été
mesurées : les coûts ci-dessous viennent du nombre de faces et du code.

## Les 5 propositions, de la plus visible à la moins visible

| N° | Image à regarder | Ce qui change | Images par seconde | Sans risque avant l'ouverture |
|---|---|---|---|---|
| 1 | `1_feuillages.jpg` | Les trous des feuilles ne sont plus noirs ; 2 à 4 dessins par arbre au lieu d'un seul | 0 par image | **oui** |
| 2 | `2_ecorces.jpg` | Troncs et branches en écorce, au lieu de bois pelé jaune, de murets et de barrières | 0 | **oui** pour les troncs ; branches : **pas avant d'avoir regardé le spawn** |
| 3 | `3_eau_et_sable.jpg` | Eau plus claire, sans quadrillage ; sable à petites rides, sans taches | 0 | **oui** |
| 4 | `4_terre_et_litiere.jpg` | Terre douce au bord de l'herbe au lieu de bandes noires ; litière brune au lieu du jaune et noir | 0 | **oui** |
| 5 | `5_nuit.jpg` | Nuit bleutée où l'on distingue le sol et les murs, lampes un peu plus chaudes | 0 | **non** : code à changer, et la nuit devient plus facile |

`0_ensemble.jpg` montre les propositions 1 à 4 ensemble à 8 endroits. `planches_4x4/` montre chaque texture répétée 4 x 4, avant et après.

Mon conseil : 1, troncs de 2, 3 et 4 avant l'ouverture si les images plaisent ; branches de 2 dès que le spawn a été regardé ;
5 après, sauf si le propriétaire trouve la nuit trop noire. **Avant la mise en ligne**, refaire les captures automatiques du vrai jeu
avec ces textures : c'est le seul contrôle qui manque.

### Fichiers à changer et retour en arrière

Pack à nous : `modules/monde/src/client/resources/resourcepacks/heraliz_terrain/assets` (il passe devant tous les autres : les textures
des autres auteurs ne sont pas touchées). On y copie le contenu des dossiers `maquettes/visuel_23dec/textures_proposees/<lot>/assets` :

| N° | Lots | Fichiers | Déjà présents dans le pack |
|---|---|---|---|
| 1 | `A_feuillages` | 58 (29 images, 29 modèles et états) | aucun |
| 2 | `B1_troncs`, `B2_branches` | 19 et 37 (3 images communes aux deux) | aucun |
| 3 | `C_eau`, `D_sable` | 4 et 8 | aucun |
| 4 | `E_terre`, `F_litiere` | 2 et 1 | `minecraft/textures/block/grass_block_side.png` (remplacé) |
| 5 | code | `CielHeraliz.java`, `Ambiance.java` (section 7) | |

- En une commande : `python maquettes/visuel_23dec/outils/fabriquer.py --lots A,B1,C,D,E,F --vers <le dossier du pack>`, puis
  `python outils/construire.py monde` et `python outils/verifier.py monde`. Pose essayée dans un dossier vide : 126 fichiers identiques.
- Revenir en arrière : effacer les fichiers du lot (`fabriquer.py --liste` les donne) et reprendre `grass_block_side.png` dans
  l'historique Git. Chaque lot se retire seul ; si on retire `B2` en gardant `B1`, garder `sombre.png`, `rousse.png` et `bouleau.png`.
- Aucun identifiant, aucun bloc de la carte, aucun fichier du serveur ne change.

## 1. Comment ça marche

- **Qui gagne** : Minecraft, puis les mods, puis nos packs `textures` et `herbe`, puis `heraliz_terrain`, toujours au-dessus. Le jeu
  ne montre donc presque plus de texture de Minecraft : une dizaine, dont l'eau.
- **Profil Performance** (`Qualite.java:34`, donné à tout le monde) : graphismes « Rapides », vue 6, pas de nuages, pas de lumière
  douce. En « Rapide », les feuilles sont dessinées pleines : la couleur cachée derrière les trous devient visible.
- **Arbres de la carte** : construits avec des blocs détournés. Bois de bouleau pelé et murets pour les troncs ; portillons,
  barrières et trappes pour les branches. D'où les troncs jaune crème et les « H » de bois qui sortent des arbres.
- **Ciel** : déjà bon (soleil rond, halo de lune, étoiles, voie lactée, étoiles filantes, couchant orange). Je n'y ai rien changé.

### État des lieux (toute la carte lue : 79 524 morceaux, 1 040 sortes de blocs)

Ce qu'un joueur debout voit (736 vues tirées au hasard, à midi, profil Performance) :

| Part de l'écran | Quoi | Verdict |
|---|---|---|
| 29,9 % | ciel | bon |
| 19,2 % | dessus de l'herbe | bon (validé le 10/11) |
| environ 13 % | feuilles (bouleau, épicéa, chêne, azalée, jungle, chêne noir) | **mauvais** : trous noirs, un seul dessin répété ; proposition 1 |
| 6,9 % | sable | taches qui se répètent ; proposition 3 |
| 6,8 % | neige | bon |
| 4,0 % | touffes d'herbe (16 points) | correct ; plus tard |
| 2,7 % | bord des blocs d'herbe | bandes noires ; proposition 4 |
| 2,0 % | litière (podzol) | jaune et noir ; proposition 4 |
| 1,8 % | bois de bouleau pelé (troncs) | jaune crème, jure avec le reste ; proposition 2 |
| 1,2 % | eau (Minecraft, 16 points) | quadrillage visible ; proposition 3 |

Le reste (bâtiments, routes, toits) est correct. Encore en 16 points et assez vus : briques de terre, ardoise en carreaux, béton gris
clair, pierre moussue (moins de 1 % des faces chacun).

## 2. Liens avec les autres mods

- **Embeddium** dessine le terrain. Il remplit les trous des textures avec une couleur moyenne, sauf si le chemin contient « leaves » :
  nos feuilles sont donc rangées dans `block/leaves/`, sinon elles paraissent délavées (vu et corrigé pendant l'étude).
- **ModernFix** assemble la grande texture des blocs : taille recalculée avec sa méthode et avec celle de Minecraft.
- **`herbe_sol.py`** (herbe validée) lit seulement `grass_block_side.png` : la proposition 4 ne le gêne pas.
- **Structures de ClashWar** : barrières de sapin et de chêne noir dans les enclos, poteaux et balançoires ; en bois brut, elles
  restent logiques. **Spawn, casino et monde du tutoriel** : pas dans la copie publique, donc **pas vérifiés**.
- **Casques de vision nocturne** (`heraliz_armory`) : une nuit plus claire les rend moins utiles (proposition 5).

## 3. Ce que ça coûte

- **Serveur** : rien (0 TPS), tout est chez le joueur.
- **Images par seconde** : même nombre de faces par bloc avant et après (compté : feuille 6, portillon 40, barrière 26, trappe 6). Aucun
  dessin en plus à chaque image.
- **Quand un morceau de carte se construit** : chaque feuille et chaque sable tire un dessin au hasard, comme l'herbe aujourd'hui. Petit
  calcul fait à côté de l'image, pas à chaque image ; non mesuré.
- **Mémoire graphique** : 0 de plus. Grande texture des blocs : 8192 x 8192 avant et après, remplie à 94,00 % puis 94,06 %
  (29 images de plus dans la place libre). Toutes les tailles sont des puissances de 2, aucune texture ne manque.
- **Eau** : image 4 fois plus grande, mais changée toutes les 3 étapes de jeu au lieu de 2. Négligeable.
- **Nuit** : quelques multiplications sur une table de 256 cases déjà recalculée par le jeu.

### L'image reste-t-elle claire ?

Mesuré sur 736 vues au hasard, propositions 1 à 4 ensemble : clarté moyenne **+1,4 %**. 581 vues plus claires, 134 égales,
**21 plus sombres**. Les plus sombres (jusqu'à −8,9 %) : le joueur a le nez contre un tronc, qui passe du jaune crème au brun. J'ai
regardé quatre des vues les plus sombres : toujours un arbre, jamais une maison.

- L'écorce seule assombrit un peu la forêt (−0,6 %). Avec les feuillages, la forêt gagne +6,5 %. **Poser 2 avec 1.**
- Points presque noirs dans la vue de forêt : 16,4 % de l'image aujourd'hui, 4,2 % avec les nouveaux feuillages.
- Avec les 4 ensemble, couleurs aussi vives ou plus vives qu'avant (au pire 1 % de moins, zone morte). Le sable et la litière
  étaient ternes au premier essai : corrigés. L'écorce de bouleau a été redessinée après la mesure, dans les mêmes tons.

## 4. Défauts trouvés

| Gravité | Fichier | Scénario | Corrigé ? |
|---|---|---|---|
| IMPORTANT | `modules/interface/src/main/resources/resourcepacks/textures/assets/minecraft/textures/block/*_leaves.png`, avec `Qualite.java:34` | Profil Performance : la couleur cachée des trous est noire. 14 à 39 % de chaque feuillage devient des points noirs, chez tout le monde. Confirmé sur une vraie capture | Non : prêt, proposition 1, attend l'accord |
| IMPORTANT (choix) | `CielHeraliz.java:57` | Nuit sans lune (1 nuit sur 8) : image presque noire en forêt (clarté 1,7 %). Aucune lampe torche n'éclaire dans le jeu. La nuit dure 4 minutes sur 24 | Non : proposition 5, à décider |
| PETIT | `grass_block_side.png` de `heraliz_terrain` | Bandes noires sur toutes les pentes | Non : prêt, proposition 4 |
| PETIT | eau de Minecraft, 16 points | Quadrillage visible sur la mer | Non : prêt, proposition 3 |
| PETIT | `podzol_top.png` du pack `textures` | Sol jaune et noir dans la zone morte | Non : prêt, proposition 4 |
| PETIT | `Ciel.java:259` | Les nuages s'arrêtent à 320 blocs : on ne les voit qu'en levant la tête, même en Équilibré et Qualité | Non : après l'ouverture |

Aucun défaut bloquant.

**Pas un défaut** : sur une vraie capture à midi, la pièce en `-408 71 1619` est presque noire. Elle est éclairée par la réglette du
casino en `-411 74 1620`, qui grésille et se coupe exprès (`FlickerDecorBlock.java:15-31`) ; la capture est tombée pendant une coupure.

## 5. Pas logique ou à améliorer (après l'ouverture)

Par ordre de gain :

1. **De vraies branches, plus légères.** Un portillon qui sert de branche coûte 40 faces, et il y en a 569 698 sur la carte : 38 % du
   décor de la forêt nord (le rapport b14 arrive à la même idée). Un modèle de branche simple (10 à 12 faces) serait plus beau et ferait
   gagner des images par seconde. À dessiner et à valider ; attention aux vrais portillons de la carte.
2. **Nuages jusqu'à l'horizon** : les dessiner avec le ciel, avant le terrain. Un seul carré, coût faible.
3. **Ciel en dégradé** (plus clair à l'horizon, plus profond en haut) : aujourd'hui une seule couleur fondue dans la brume (`Ciel.java`).
4. **Lampe torche qui éclaire** : n'existe pas (objets de loot et accessoire d'arme sans lumière). Gros travail, coût à mesurer.
5. **Petites particules** (feuilles, poussière, brume sur l'eau) : à couper tout de suite en profil Performance.
6. **Textures encore en 16 points** : touffes d'herbe, briques de terre, ardoise, béton gris clair, pierre moussue.

Écarté : **la lumière douce en profil Performance** (ombres au pied des murs). Pas de coût par image, mais la ville perd 0,9 % de
clarté et la forêt 1,8 % : contraire à « image toujours claire ». Elle existe déjà en Équilibré et Qualité.

## 6. À nettoyer

- Si la proposition 1 est posée, les 9 anciennes feuilles du pack `textures` ne servent plus (à retirer plus tard, sans urgence).
- Rien d'autre : l'étude n'a ajouté que `maquettes/visuel_23dec/` (7 Mo) et ce rapport.

## 7. À décider par le propriétaire

1. **Feuillages (image 1) : on les met avant l'ouverture ?** Conseil : oui, c'est le plus gros gain. Risque : un joueur habillé en
   sombre se voit un peu mieux devant un arbre plus clair.
2. **Écorces (image 2) ?** Conseil : troncs oui, avec les feuillages. Branches : regarder d'abord les barrières et trappes de sapin
   du spawn et du casino, elles prendraient l'aspect de bois brut.
3. **Eau et sable (image 3), terre et litière (image 4) ?** Conseil : oui. Risque : une question de goût.
4. **La nuit (image 5) : presque noire comme aujourd'hui, ou bleutée et lisible ?** Conseil : lisible, car il n'y a pas de lampe torche.
   Risque : les casques de vision nocturne servent moins, on se cache moins bien. Elle resterait un peu plus sombre que la nuit
   normale de Minecraft.

Pour la question 4, si c'est oui. Le minimum tient en une ligne, `CielHeraliz.java:57` (aujourd'hui `0.08f, 0.50f` et `0.6f`) :

```java
float attNuit = Mth.lerp(Ambiance.lune, 0.80f, 1.05f) * Mth.lerp(clair, 0.85f, 1f);
```

L'image 5 montre la version complète, avec en plus :
- le vert du clair de lune : `bg + sr * (1f + 0.18f * n)` dans le calcul de `g` ;
- les lampes, avec `m = Math.max(0f, 1f - b)` : `br` x `(1 + 0.105 m)`, `bg` x `(1 + 0.054 m)`, `bb` x `(1 - 0.30 m)` ;
- le ciel, après `Ambiance.java:94` : minimum de `nuit` x `(0.032, 0.050, 0.100)`.

## 8. À tester en jeu (seulement si une proposition est posée)

1. Captures automatiques d'abord (tâche GitHub du 23/12), avec une vue de forêt et une vue de plage.
2. Profil Performance, forêt en `560 440` : plus de points noirs dans les feuilles, pas de carré violet et noir. Même endroit
   en profil Qualité : feuilles à trous, pas délavées de loin.
3. Images par seconde au même endroit, avant et après, sans bouger : elles doivent être égales.
4. Mer en `-1690 -160` : l'eau bouge doucement, sans quadrillage.
5. Pente en `-1700 -476` et zone morte en `1345 1345` : terre et litière brunes, sans raccord visible.
6. Spawn et casino : regarder barrières, portillons et trappes de sapin avant de garder les branches.
7. Si la nuit change : de nuit, en forêt puis dans une base, avec et sans casque de vision nocturne.

## Refaire les images

Programmes dans `maquettes/visuel_23dec/outils/` (numpy, scipy, Pillow, numba) : `fabriquer.py` (textures), `avant_apres.py` (images, et
comparaison avec une vraie capture par `--capture`), `planches.py` (4 x 4), `mesures_carte.py` (part de l'écran, clarté, faces, arbres).
Il faut une copie de la carte (`--regions`).
