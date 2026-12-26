# Règle des textures (26/12) : elle s'impose à tout nouveau modèle

Mots du propriétaire devant le bateau et le convoi : « pas trop mal, mais au niveau des textures il faut vraiment s'appliquer, prendre du temps, des modèles ultra propres. Les textures du bateau, c'est pas très beau, c'est
du même niveau que les modèles pourris qu'on avait avant, ou du train. Le modèle encore ça peut passer, mais un très beau modèle avec des textures moches, ça rend moche. Sur les véhicules, mets les vitres transparentes et
qu'on voie un intérieur. C'est plein de petits détails qui font la différence. Là c'est très lisse, très Minecraft, c'est grisé, c'est pas beau. »

## D'abord : on reste dans Minecraft (propriétaire, 26/12, 18 h 20)
« Il faut quand même rester dans la DA Minecraft. Faut pas qu'on sorte complètement, sinon au pire on refait un jeu. Surtout pour les zombies. Et faire attention au modèle 3D, qu'il soit pas trop lourd, le train, les avions et tout. »
- Personnages, zombies, soldats : en blocs, textures en pixels, comme les joueurs. Jamais de visage ou de corps sculpté.
- Objets, véhicules, décors : volumes simples et francs qui vont à côté d'un joueur en blocs ; belle texture, pas de sculpture.
- Poids : le moins de faces possible, une version de loin, et le coût mesuré dans le vrai jeu.

## Ce qui rend une texture moche (constaté chez nous)
Une image pour tout un navire : murs étirés, flous de près. Couleur moyenne presque grise (saturation 49 sur 255 dans le bateau). Un aplat + un bruit léger + des taches de rouille semées au hasard. Aucune arête marquée,
aucun creux sombre, aucune différence entre bois, tôle, tissu et plastique. Lumière plate.

## La règle
1. FINESSE. De près, au moins 64 points par bloc ; 96 à 128 sur ce qu'on regarde à moins de 3 blocs (tableau de bord, armes montées, visages, portes, lits). Matières qui se répètent (512 × 512 et plus, sans raccord visible) pour les
   grandes surfaces, au lieu d'une image unique étirée ; par-dessus, une planche de détails (panneaux, boulons, étiquettes, câbles, éraflures) posée où il faut.
2. MATIÈRE VRAIE. Partir de matières de photo CC0 (matières CC0 d'ambientCG, Color + Normal + AO + Roughness) et CUIRE leur relief dans l'image avec une lumière venant du dessus : creux sombres, arêtes claires, brillance peinte. On doit
   reconnaître la matière en une seconde, sans la couleur : bois, tôle peinte, inox, caoutchouc, cuir, tissu, béton, verre.
3. COULEUR. Une palette de 4 à 6 teintes franches par lieu ou par engin, un ton chaud contre un ton froid, une couleur d'accent. Jamais un voile gris : saturation moyenne visée 80 et plus (hors métal nu et béton), clarté 110 à 150. Chaque
   grande surface varie doucement (haut plus clair, bas plus sale, panneaux légèrement différents).
4. USURE LOGIQUE. Arêtes écaillées, coulures sous les boulons, trace de main près des poignées, boue sur les bas de caisse, sol usé dans le passage. JAMAIS de taches posées au hasard.
5. OMBRES DOUCES cuites (Blender, occlusion) dans la couleur des sommets ou l'image : dessous des meubles, angles des pièces, joints. Lumière des intérieurs en flaques sous les lampes, coins plus sombres mais lisibles, lampes chaudes.
6. VITRES transparentes (teinte légère, reflet en biais, poussière dans les coins), et DERRIÈRE un vrai intérieur : sièges, volant, tableau de bord avec cadrans dessinés, radio, équipage. Verre dessiné après le reste, jamais un aplat noir ou bleu.
7. DÉTAILS qui racontent : pochoirs, consignes, étiquettes, bandes de sécurité, papiers, câbles, sangles, cadrans lisibles. Aucune marque réelle.
8. Le filtre d'image compte : dans nos tampons du GPU, lissage + mipmaps + anisotropie si disponible ; vérifie le rendu à 1, 5, 20 et 80 blocs.
Zéro lag : c'est la finesse des images qui augmente, pas le nombre de faces ni de matières (une ou deux images par objet). Mémoire : dis combien de Mo, 12 Mo au plus par engin (24 pour le navire et pour le train), chargés seulement quand on en a besoin.

Choix du propriétaire (26/12, soir) : les 17 murs, sols et meubles du 24/12 montrés sur la planche « niveau 24/12 » (béton banché, tôle larmée, armoire…) restent comme ils sont. Ne pas les refaire ni reposer la question.

Choix du propriétaire (26/12, soir) : la combinaison contre le froid (`arctique_suit`, son « manteau de fourrure ») reste comme elle est. Poncho de pluie, cape en bâche et nouveau manteau de fourrure par-dessus l'armure : refusés, ne pas les reproposer.

## Méthode obligatoire
UN ÉCHANTILLON D'ABORD. Avant de refaire quoi que ce soit en entier : un seul morceau, poussé au maximum, montré à côté de l'ancien, en gros plan (deux vues, 1 600 px de large chacune) :
- cargo : la cabine et un angle de la passerelle ; - convoi : le 4×4, vitres transparentes et intérieur visible ; - avions : l'avant de l'hélicoptère et son poste de pilotage ; - cine : une travée de la voiture du train, dedans, + le flanc dehors ;
- objets : la pompe à essence et une porte.
Compare avec une photo de la vraie chose dans ta tête : si on devine tout de suite que c'est « du jeu de blocs », recommence. Le propriétaire choisit sur ces échantillons ; ensuite seulement on généralise. En attendant, avancez le code et les formes.
