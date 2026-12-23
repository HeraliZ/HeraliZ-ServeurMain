# Zombies, arrivée des joueurs, train, cinématique et ambiance (relecture b3, 23/12)

Relu en entier : le mod HeraliZ Utils (`modules/monde`, `fr/heralisz/utils` : serveur, commun, joueur), ses textes
(français, anglais, russe : 436 clés, aucune ne manque), les réglages des zombies, du cycle, des distances, du spawn, et ce
que font Zombie Awareness, CoroUtil, Mutants & Zombies et TCTcore. « Relevé » : lu dans les rapports de lenteur du vrai
serveur (26/10 au 23/12). « Estimation » : calculé, pas mesuré.

**En deux mots** : aucun défaut bloquant. Un défaut important trouvé et corrigé (un flot de petits paquets inutiles venus de
Zombie Awareness), six petits corrigés. Les 4 mods de zombies servent encore : ne pas les retirer avant l'ouverture.

**Rien n'a été testé en jeu.** Les fichiers corrigés ont été compilés à part contre une copie de Minecraft et de Mohist : aucune
erreur dans ces fichiers ; contrôle des mixins à 0 erreur (18 mixins) ; réglages relus. La vraie fabrication reste à faire sur
GitHub avant la mise en ligne.

## 1. Comment ça marche

### Les zombies de la carte (notre zombie maison)
- Trois sortes : marcheur (70 %, 30 points de vie, lent), coureur (22 %, 24 points de vie, rapide), costaud (8 %, 60 points
  de vie, frappe plus fort). Tenue selon le lieu : ville, arctique, prison, militaire, zone contaminée.
- Toutes les 3 secondes, pour chaque joueur, le serveur essaie (une fois sur trois) de poser UN zombie entre 32 et 72 blocs,
  jamais à moins de 28 blocs d'un joueur, et surtout là où personne ne regarde. Au plus 2 poses par tick pour tout le serveur.
- La carte est découpée en carrés de 64 blocs avec un nombre de places : 2 en pleine nature (une place revient en 8 min),
  5 à 11 en ville selon la valeur du lieu (5 min par place). Un lieu nettoyé reste donc calme un moment.
- Au plus 14 zombies à moins de 48 blocs d'un joueur, 400 pour toute la carte. Le peuplement s'arrête tout seul si le serveur
  peine (plus de 45 ms par tick).
- Combien on en voit : 6 à 10 autour d'un joueur seul dans la nature, jusqu'à 14 en ville. Un groupe vide la ville, puis
  environ 2 zombies par minute. À 150 joueurs, 400 zombies au total, soit 2 à 3 par joueur (question 2).
- Refusés : dans l'eau, dans les murs, dans une base (zone de l'armoire), dans une zone VIP, hors de la bordure. À
  l'intérieur d'un bâtiment seulement si personne n'est à moins de 40 blocs. Sur un toit : possible jusqu'à 8 blocs au-dessus
  du joueur. Au spawn : toute créature est retirée.
- Jamais oubliés : un zombie à plus de 96 blocs de tout joueur est retiré (vérifié toutes les 3 s), et aucun n'est enregistré
  dans le monde. Les zombies de Minecraft sont refusés à l'arrivée.
- Ils entendent un tir à 80 blocs (16 avec silencieux), une explosion à 96, sentent le sang à 14. Au plus 16 zombies par bruit.
- Un coup de marcheur : 2,5 points (sur 20) avant armure, 3,25 pour un costaud ; il ne touche que si on est encore à portée à la
  fin du geste (on esquive en reculant). Au plus 3 zombies frappent le même joueur en 1,5 s. Joueur neuf : un zombie seul se
  gère sans arme en reculant ; trois autour de soi, immobile, tuent en 4 à 5 secondes. C'est logique.
- Loin des joueurs, ils réfléchissent moins (à 16, 40 puis 64 blocs) et les trajets à calculer sont limités par tick.

### L'arrivée d'un joueur neuf
1. **Connexion** : posé au point de réveil du spawn, sur un cercle libre (plus de 100 places : 50 arrivées en même temps ne
   s'empilent pas). Aucun dégât possible au spawn.
2. **Inscription (AuthMe)**, puis **création du personnage** : le serveur attend, sans rien lancer. Sans inscription en
   185 s, AuthMe l'exclut ; il recommence en revenant.
3. **Cinématique** : 2 minutes 02 (gare, voiture, locomotive, choc, réveil). Tout se passe chez le joueur, le serveur attend
   juste le mot « fini » (ou 4 minutes). Passer : tenir Espace un peu plus d'une seconde.
4. **Réveil au spawn**, puis **Varga** et le tutoriel des bases (parcelle à lui, gardée tant qu'il n'a pas fini).
5. **Borne de départ** : 5 secondes sans bouger, un endroit sûr tiré au hasard (loin des villes, des bases, des joueurs et du
   loot), morceaux de carte préparés en fond, 5 secondes de protection à l'arrivée.
- S'il se déconnecte avant la cinématique : tout recommence. Pendant : elle est notée vue, il se réveille au spawn en revenant.
- S'il bouge, meurt, est blessé ou change de monde pendant le compte à rebours de la borne : départ annulé, avec un message.
- S'il attend des heures au milieu : rien ne tourne pour lui, à part une petite vérification par seconde.

### Le train
- Deux trains de 7 véhicules à l'opposé l'un de l'autre sur la boucle de l'île (9 gares, 40 s d'arrêt). Ce ne sont ni des
  blocs ni des entités : chaque jeu calcule leur place d'après l'heure. Le serveur n'envoie donc presque rien.
- On monte et on descend en gare. Déconnexion à bord : posé sur le quai. Zombies et joueurs devant la locomotive : écrasés.
- Six bagages par voiture, dont deux à fouiller, changés toutes les 20 minutes. Vitres cassées par les balles : réparées après
  5 minutes.
- Si le dessin du train plante chez un joueur, le train disparaît pour lui jusqu'à sa prochaine connexion : le jeu continue.

### Lampes et décors
- Compté sur la copie de l'île : 1 567 blocs de lampadaire, 126 tuyaux, 289 barbelés, etc. Tout ça est du décor fixe : coût nul.
- Seulement 172 blocs animés ou à texte sur toute l'île (radars, drapeaux, gyrophares, tableaux de gare...). Aucun ne coûte
  quoi que ce soit au serveur ; chez le joueur, une version allégée est dessinée de loin.

### Ciel, nuit, brouillard
- Jour 20 min, nuit 4 min (relevé dans le journal du 23/12 : exact). Le serveur pousse l'heure, le jeu du joueur la lisse.
- Nuages, brume et étoiles sont calculés chez le joueur à partir de l'heure : tout le monde voit le même ciel, sans réseau.
- Brume du matin un jour sur deux : on voit à 70 ou 90 blocs pendant 3 minutes, puis elle met 3 minutes à se dissiper. Pluie :
  140 blocs au plus. Aucune brume au spawn (choix du 18/10).
- Lueur minimale dans les bases (27/11). Filtre d'image coupé, F4 bloqué : respecté.

### Coffres du spawn et outil du staff
- Planque (2 lignes au moins) et coffre VIP : gardés avec le monde, refusés en combat, à terre et en match, jamais de sac plein.
- `/inspecter` : inventaire, sac, coffres et base d'un joueur pour le staff ; la base se charge en fond, sans à-coup.

### Les 4 mods de zombies des autres auteurs
- **Zombie Awareness** (serveur et joueurs) : attire les zombies vers les portes, coffres, leviers, blocs posés ou cassés et,
  la nuit, vers la lumière ; petits sons d'alerte. C'est encore lui qui fait ça.
- **CoroUtil** : ne sert qu'à Zombie Awareness.
- **Mutants & Zombies** : rampant, gonflé et brute, posés par les vagues d'attaque des drapeaux de clan (13 créatures sur les 25
  du réglage). Le cracheur n'est utilisé nulle part. Leurs gestes d'attaque sont les nôtres.
- **TCTcore** : seulement la base des menus de MAtmos (sons d'ambiance). À garder tant que MAtmos reste.

### Où ça se règle, où c'est enregistré
| Quoi | Réglages (dossier `serveur/`) | Enregistré |
|---|---|---|
| Zombies | `defaultconfigs/heraliz_zombies-server.toml` : nombre (`max_total`, `max_autour`), vie, vitesse, bruit | rien (jamais gardés) ; zones du staff : `heraliz_zombies/zones.json` |
| Départ, spawn | `defaultconfigs/heraliz_spawn-server.toml`, commande `/depart` | points et zones de départ avec la carte ; « cinématique vue » et « finie » avec le joueur |
| Jour, nuit, distances | `heraliz_cycle-server.toml` (20 et 4 minutes), `heraliz_distances-server.toml` (8, spawn 6, tutoriel 4) | l'heure de la carte |
| Train | tracé dans le mod, commande `/train` | actif, décalage de l'horaire et retouches de la voie, avec la carte |
| Coffres | tailles : éditeur des grades | `data/heraliz_coffres_perso.dat` de la carte, pour tous les joueurs |

## 2. Liens avec les autres mods

| Avec | Pour quoi | S'il manque ou plante |
|---|---|---|
| Noyau | combat, joueur à terre, écritures en fond, suivi des entités | obligatoire |
| CRac (bases) | pas de zombie ni de départ dans une base, retour à la base, lueur | rien n'est protégé, mais rien ne plante |
| Loot | modèles et butin des bagages du train, borne loin du loot | tonneaux à la place des bagages, rien à y fouiller |
| CaraCrea, AuthMe | attendre le personnage et l'inscription | rien n'est attendu, la cinématique part tout de suite |
| Quêtes (Varga), Grades | savoir que la cinématique est finie ; taille des coffres | planque de 2 lignes, coffre VIP fermé |
| Clans | villes et leur valeur (`heralisz_clans/zones.json`), vagues des drapeaux | partout comme en pleine nature, plus de vagues |
| TaCZ, véhicules (YWZJ) | tirs dans le train, balles sur les vitres, bruit | la partie concernée se tait, pas de plantage |
| Zombie Awareness | portes et lumière qui attirent | les zombies n'entendent plus que nos bruits (tirs, explosions, sang) |

## 3. Ce que ça coûte

| Quoi | Serveur | Joueur |
|---|---|---|
| Tout HeraliZ Utils à vide | 0,02 à 0,03 ms par tick (relevé) | presque rien |
| Zombies avec le banc de charge | environ 0,5 ms par tick (relevé du 20/11) | un corps de joueur et une mâchoire par zombie |
| Zombie Awareness à 150 joueurs, avant | 3 à 6 ms par tick et jusqu'à 60 000 petits paquets par seconde (estimation) | paquets reçus pour rien |
| Zombie Awareness, après | l'écoute des zombies seulement | zéro paquet |
| Train | 0,02 ms par tick | environ 200 appels de dessin pour un train entier tout près ; bagages : voir n° 2 |
| Décors animés | zéro | au pire endroit de l'île (11 radars), 0,3 à 0,6 ms par image (estimation) |
| Ciel et lumière | zéro | un appel pour toutes les étoiles, 256 petits calculs par tick |
| Cinématique | un joueur regardé une fois par seconde | tout est local |

Reste à gagner : retirer Zombie Awareness plus tard (question 1), le tableau de gare dessiné sans son texte au loin et de dos, et
l'hologramme de la borne gardé dans la carte graphique (environ 4 300 points refaits à chaque image quand on le regarde).

## 4. Défauts trouvés

| # | Gravité | Où | Ce qui se passe | État |
|---|---|---|---|---|
| 1 | IMPORTANT | `EntityScent` (Zombie Awareness), `serveur/config/zombieawareness/Features.toml:38` | Chaque porte, coffre, levier, bloc posé ou explosion crée 30 s une entité invisible qui envoie 20 paquets par seconde à chaque joueur à moins de 51 blocs, alors que son jeu n'en fait rien. Relevé : 8 à 23 pour 1 ou 2 joueurs, 104 juste après le banc du 27/10, une au spawn depuis des semaines | **Corrigé** : plus jamais envoyée (`ZombieAwarenessBruitMixin`), et seulement sur la carte |
| 2 | PETIT (images par seconde) | `train/BagagesClient.java:106` | À moins de 64 blocs d'un train, tous ses bagages (19 000 faces pour un train) étaient recalculés à chaque image, même dans le dos : gares et passagers | **Corrigé** : seulement les voitures visibles, comme le reste du train |
| 3 | PETIT, compte le jour J | `spawn/DepartServeur.java:437` | L'anneau bleu de la borne : 4 paquets par tick, par départ et par joueur à 32 blocs. 20 départs devant 100 joueurs : 8 000 par tick | **Corrigé** : au-delà de 4 départs à la fois, anneaux redessinés moins souvent (à peine moins denses) |
| 4 | PETIT, compte le jour J | `spawn/DepartServeur.java:372` | Plusieurs joueurs prêts au même tick changeaient de monde tous ensemble : à-coup pour tout le serveur | **Corrigé** : un par tick, les autres juste après |
| 5 | PETIT | `coffres/CoffresPersonnels.java:490` | Ouvrir puis fermer sa planque sans rien toucher enregistrait le joueur et le fichier des coffres de tous | **Corrigé** : rien à enregistrer si rien n'a bougé |
| 6 | PETIT | `zombies/AttaquesZombiesServeur.java:79` | Un paquet inutile à chaque coup de nos zombies | **Corrigé** |
| 7 | PETIT (sécurité) | `serveur/defaultconfigs/mutantszombies-server.toml` | Rampants, gonflés et brutes (100 points de vie, 16 de dégâts) réglés pour apparaître partout ; seule la règle `doMobSpawning = false` l'empêchait | **Corrigé** : double verrou |
| 8 | PETIT | `train/Voyageur` | Position envoyée à chaque tick alors que le jeu du joueur la recalcule | Non corrigé (gain faible) |
| 9 | PETIT | train | Si le serveur plante, un passager revient sur la voie et non sur le quai | Non corrigé (rare) |

Cherché et **non trouvé** : zombie dans un mur, dans l'eau, au spawn ou dans une base ; zombie oublié ; intelligence lancée deux
fois à chaque tick (Zombie Awareness ajoute la sienne toutes les 5 ticks, avec un petit doublon de recherche de cible toutes les
2 secondes, sans conflit) ; joueur coincé dans la cinématique ; serveur gelé par le départ de la borne (il ne lit lui-même un
morceau de carte qu'en tout dernier recours, un seul à la fois).

## 5. Pas logique ou à améliorer

- 400 zombies pour toute l'île : bien à 30 joueurs, un peu vide à 150 (question 2).
- Le spawn est en nuit fixe, mais la lune y change toutes les 24 minutes comme sur la carte : hors des lampes, la lumière du
  ciel y est jusqu'à 10 fois plus faible les « nuits sans lune » que sous la pleine lune (question 3).
- Sur la carte, une nuit sur huit est presque noire sans lampe (question 4).
- La brume du matin coupe la vue à 70 ou 90 blocs un jour sur deux : beau, mais gênant pour un serveur de tir (question 5).
- **Plus beau sans assombrir et sans coût**, à montrer au propriétaire avant : lune toujours aux trois quarts au spawn, nuits sans
  lune un peu plus claires et bleutées, brume du matin plus légère mais dorée au lever du soleil.

## 6. À nettoyer (après l'ouverture)

| Quoi | Preuve |
|---|---|
| Entité `zombie_cinematique`, son rendu et sa texture | enregistrés (`CineReseau.java:35`), jamais créés ; à retirer en même temps chez les joueurs et au serveur |
| `deco/Vent` | zone de l'ancienne carte ; sur l'île c'est de la mer gelée : une rafale pour un nageur, toutes les 3 minutes |
| Tempête de sable (`DesertStorm`) | attend le biome `heralisz:desert`, absent de l'île (question 6) |
| `FiltreImage` et son shader | coupés depuis le 25/11 (`ACTIF = false`) |
| Pont, ascenseur, mélangeur, liquide radioactif | aucun posé sur l'île (le spawn n'a pas été compté) ; 1,6 Mo de modèles |
| `reseau.json`, `reseau_v2.json` | anciens tracés du train ; seul `reseau_v3.json` roule (250 Ko) |
| `RYTHME_MOYEN` et `setNewGoalRate` (IaZombies) | sans effet dans cette version de Minecraft |
| Copie du kit d'interface `client/kit/Ui.java` | un seul écran du mode créatif s'en sert |
| Commentaires périmés | cinématique « 57 s » (en vrai 122 s) ; `VarietesZombies` citée, n'existe pas |

## 7. À décider par le propriétaire

1. **Retirer Zombie Awareness et CoroUtil ?** Conseil : pas avant l'ouverture. Il faut changer le pack des joueurs et le serveur
   ensemble, et on perdrait les portes, coffres et lampes qui attirent les zombies. En janvier : refaire ces bruits dans notre
   système (déjà prêt pour les tirs), puis retirer les deux. Gain : l'écoute de chaque zombie, moins de 1 Mo à télécharger.
2. **Plus de zombies quand il y a du monde ?** Conseil : laisser 400 le jour de l'ouverture, regarder `/diag`, puis monter à 500
   ou 600. C'est un seul nombre (`max_total`). Risque : un peu de charge.
3. **Lune fixe au spawn**, pour qu'il ait toujours la même lumière ? Conseil : oui, aux trois quarts. Aucun coût.
4. **Nuits sans lune un peu moins noires sur la carte ?** Conseil : oui, un peu (de 8 % à 20 % de la lumière du ciel). Risque : une
   ambiance un peu moins sombre, 4 minutes par nuit.
5. **Brume du matin** : la garder un jour sur deux, ou un sur quatre ? Conseil : un sur quatre.
6. **Tempête de sable dans le désert de l'île ?** Conseil : non pour l'ouverture (elle réduit la vue en plein combat).
7. **Bagages du train visibles jusqu'à 40 blocs au lieu de 64 ?** Conseil : oui (on ne les voit qu'à travers les vitres ; encore
   un peu d'images par seconde en gare).
8. **Zombies sur les toits bas** (jusqu'à 8 blocs au-dessus de soi) : conseil, garder, ça surprend.

## 8. À tester en jeu

1. **Compte neuf, non op** : inscription, personnage, cinématique jusqu'au bout, Varga, tutoriel, borne. Puis un deuxième compte
   neuf qui quitte au milieu de la cinématique et revient : il doit se réveiller au spawn, sans la revoir.
2. **Bruit des portes** (le plus important après la correction n° 1) : sur la carte, un zombie à 10 ou 15 blocs qui ne vous voit
   pas ; ouvrir et fermer une porte, ouvrir un coffre : il doit venir voir, comme avant.
3. **Train** : sur le quai puis à bord, tourner vite la tête : aucun bagage ne doit manquer ou apparaître en retard.
4. **Borne à plusieurs** : 5 ou 6 joueurs partent ensemble : tous partent, à peine l'un après l'autre, sans à-coup.
5. **Planque** : ouvrir et fermer sans toucher ; y poser un objet, fermer, se déconnecter, revenir : l'objet est là. Le reprendre.
6. **Vague d'un drapeau** : rampants, gonflés et brutes arrivent toujours et frappent avec leur geste.
7. **Spawn la nuit sans lune** : trop sombre hors des lampes ? (réponse à la question 3)
