# b7 — PNJ, quêtes, marchands, recycleur et économie (relecture du 23/12)

Relu en entier : `modules/pnj` (84 fichiers Java, environ 20 700 lignes) et `serveur/config/heraliz_quetes`. Relu par les
données (sans y toucher) : loot, kits, caisses, casino, crafts, récolte, quêtes de clan, événements.
**Rien n'a été testé en jeu et rien n'a pu être compilé ici.** Aucun défaut bloquant trouvé ; 3 défauts importants, corrigés.

## 1. Comment ça marche

### HeraliZ Quêtes (`heraliz_quetes`)

- **À quoi ça sert** : les personnages du spawn (PNJ), leurs missions, leur commerce, le recycleur et la bourse de hérals.
- **Les PNJ** (11 fichiers) : Varga (missions), Mila (rachète), Jacqueline (soins), le Doyen (nourriture), Jack (accessoires),
  le Bâtisseur (matériaux), le Passeur (armes et balles), le Contremaître (échanges de récolte), Rouille (recycleur), Maître
  Verlaine (hôtel des ventes), le Guide (visite). Le staff les pose une fois avec `/pnj creer <id>`.
- **Un nouveau joueur** : cinématique, kit de départ, Guide (visite du spawn), Varga (première mission), puis la carte.
- **Missions de Varga** : 39 missions en 5 chapitres (38 actives), toujours dans l'ordre. Chaque fin de chapitre se paie
  (1 000, 3 000, 5 000, 7 000 hérals) et donne un grade. Vérifié : les récompenses déjà reçues suffisent toujours à payer.
- **Quêtes du jour** (`/journalieres`) : une par jour, facile, moyenne ou difficile ; 3 propositions, une acceptée, un cadeau
  tiré au sort. La journée change à **minuit, heure française** (été comme hiver).
- **Marchands** : achat avec confirmation (prix, place et argent revérifiés par le serveur, tout ou rien), vente, échange.
  Seulement au spawn, jamais en combat, à terre ou en match.
- **Recycleurs** : celui du spawn (3 s par objet) et ceux de la carte (5 s, un peu plus généreux, contenu partagé comme un
  coffre). Chaque pièce a 12,5 % de chances de sortir (13,75 % sur la carte), 2 pièces au plus, sinon quelques hérals.
- **Bourse** : les hérals gagnés au recycleur de la carte sont un objet ; il se perd si on meurt, Mila le change au spawn.
- **Où c'est enregistré** (racine du serveur, hors du monde) : `heraliz_quetes/joueurs/` (progression), `recycleurs/`,
  `bourses/` (registre contre les copies), `journalieres.log`, `marchands_jeu.json` (marchands modifiés en jeu).
- **Réglages qui comptent** : prix dans `outils/marchands.py`, quêtes du jour dans `outils/quetes_journalieres.py`, recycleur
  dans `outils/recyclage.py`, réglages de la bêta dans `serveur/defaultconfigs/heraliz_loot-server.toml` (`[beta]`).
- **À savoir** : un marchand modifié en jeu (Registre) remplace celui du fichier pour toujours, jusqu'à « Revenir au fichier ».

### L'économie, en bref

- Une seule monnaie (hérals). Elle entre par Mila, Varga, les quêtes du jour, les quêtes de clan, les territoires et les
  événements. Elle sort par les marchands, les grades de Varga, la création et l'arbre du clan, l'hôtel des ventes.
- La bêta est active : achats −25 %, recycleur +25 %, arbre du clan −25 %, quêtes +25 %, loot × 1,5 en nombre et en rareté.
- Règle d'or respectée partout : un objet vendu par un marchand ne se revend jamais plus de la moitié de son prix.

## 2. Liens avec les autres mods

| Autre mod | Ce qu'il apporte | S'il manque ou plante |
|---|---|---|
| Clans (économie) | les hérals, les points de saison | achats et ventes refusés, une mission à payer reste « à rendre » : rien n'est perdu |
| Loot | raretés, conteneurs ouverts, zombies tués, réglages de la bêta | ces étapes n'avancent plus, prix normaux |
| Bunker | salles à carte | les missions de salle sont sautées (corrigé aujourd'hui) |
| Décors | zone irradiée (boîte noire) | mission impossible, une ligne dans le journal du serveur |
| TaCZ, Tactique | armes, mêlée, soins, Table d'armurier | étapes d'armes sans effet |
| Réanimation | joueur à terre, exécution | mission 17 impossible |
| CRac (bases) | tutoriel et fiche des bases | Varga donne ses missions sans tutoriel |
| Grades | hôtel des ventes, connexion AuthMe | bouton sans effet, message dans le journal |
| Caisses | clés gagnées | compte de clés en panne : la clé d'une mission est donnée en objet, celle du jour attend. Mod absent : la clé de la mission est perdue (ligne dans le journal) |

Tous ces liens sont facultatifs : le contrôle du projet vérifie 507 appels entre mods, 0 erreur.

**Joueur non op** :
- le monde du spawn n'a pas de région WorldGuard (relevé du 04/11) : parler aux PNJ, recycler et fabriquer y marchent. Si vous
  en ajoutez une un jour, y autoriser `interact`, sinon plus aucun joueur ne pourra parler aux PNJ ;
- sur la carte, le recycleur suit la même règle que les portes : il s'ouvre là où une porte s'ouvre, main vide, avec une arme
  ou un composant en main. Avec un bloc à poser en main, le clic est refusé (changer d'objet suffit) ;
- avant le `/login`, rien ne marche (voulu).

**PNJ** : enregistrés avec le monde, posés seulement par le staff, donc pas de double après un redémarrage. Ils sont
invulnérables, ne bougent pas et ne se poussent pas ; seul le staff les enlève (`/pnj retirer`, `/kill`).

## 3. Ce que ça coûte

**Serveur (TPS)** : très peu. 11 PNJ immobiles ; par joueur, un petit contrôle toutes les demi-secondes (missions en cours) et
trois autres une fois par seconde (suivi, accueil, quête du jour). Le suivi n'est envoyé que s'il change. La progression est
écrite en tâche de fond. Un recycleur ne travaille que s'il contient quelque chose.
- Seul coût visible : chaque achat, vente, échange ou clic au recycleur de la carte écrit le joueur sur le disque tout de suite
  (contre la perte et la copie d'objets), 4 fois par seconde au plus par joueur. **À garder.**
- Reste à gagner (minuscule) : le journal des quêtes du jour s'écrit sur le fil du serveur, une ligne par événement.

**Joueur (FPS)** : le suivi à droite est calculé une fois puis redessiné en un seul envoi ; les traînées et lueurs n'existent
qu'au spawn ou près d'un objectif. Rien à gagner de sensible. Tous les écrans ont été lus : aucun défaut.

## 4. Défauts trouvés

| Gravité | Où | Ce qui se passait | État |
|---|---|---|---|
| **IMPORTANT** | `Dialogues.java:117`, `Accueil.java:281` | Un joueur **sans base de clan** était pris pour un nouveau pour toujours : Varga lui reparlait de sa « première mission » à chaque visite, le texte de fin des missions n'était jamais montré, « Bienvenue » revenait à l'écran entre deux missions. Invisible pour le staff, qui a une base. | Corrigé |
| **IMPORTANT** | `SaisonQuetes.java:175` | **Vol à la Table d'armurier** : l'objet fabriqué tombe au sol sans propriétaire. Un joueur collé à l'artisan pouvait prendre l'arme avant lui, et ses points de saison. | Corrigé : réservé à l'artisan |
| **IMPORTANT** | `Moteur.java:122`, `Ponts.java:133`, `Journalieres.java:291` | S'il manque une salle à carte (verte, bleue ou rouge), la mission était acceptée, impossible à finir, et **bloquait toutes les suivantes**. La règle du 25/10 (« une mission sans son lieu est sautée ») ne couvrait plus ces 3 missions depuis le 18/11. Même souci pour 2 quêtes du jour. | Corrigé : sautée, revient dès que la salle existe, ligne « QUÊTE SAUTÉE » au démarrage |
| PETIT | `Journalieres.java:595` | Cadeau du jour « 3 bandages » (12 % des tirages faciles) : le joueur n'en recevait qu'un. | Corrigé |
| PETIT | `Moteur.java:641` | Mission « fabriquer une arme » : arme fabriquée puis table fermée dans la demi-seconde, pas comptée. | Corrigé |
| PETIT | `varga.json:124` | Réponse fausse : les extractions changent toutes les **30 minutes**, pas toutes les heures. | Corrigé (3 langues) |
| PETIT | `varga.json:1433` | Mission 30 : envoyait à l'aérodrome, où il n'y a **aucun** conteneur T6. Les vrais lieux : île arctique et plateforme pétrolière. | Corrigé (3 langues) |
| PETIT | `LISEZMOI.md` | Guide du staff périmé : prix de Mila, taux du Contremaître, points de quête qui ne servent plus, dossiers. | Corrigé |
| PETIT | `Moteur.java:641` | Cas rare restant : inventaire plein à la fabrication, arme ramassée après avoir fermé la table : pas comptée. | Non corrigé |
| PETIT | `Journalieres.java:346` | Avec 7 cadeaux du jour jamais tirés, le 8e est perdu sans message. Très rare (on les tire au spawn). | Non corrigé |
| PETIT | `outils/recyclage.py:142` | 7 règles du recycleur visent des objets qui n'existent pas (pied-de-biche, extincteur, hameçon, moulinet, houe d'Halloween, katana rose, couteau de GeckoLib). Sans effet. | Hors de ma partie |

**Vérifié et bon** :
- **Identifiants** : tous les objets cités dans les missions, quêtes du jour, marchands, kits, caisses, casino, loot, récolte,
  échanges, événements et crafts existent, sauf les 7 règles ci-dessus. Aucun lot de caisse vide, aucun marchand ne vend un
  objet fantôme.
- **Doublons d'objets** : aucun trouvé (double clic, inventaire plein, fermeture, plantage, deux joueurs au même recycleur).
- **Récompenses** : notées avant d'être données ; ni deux fois, ni jamais (hors le cas du 8e cadeau).
- **Extraction** : un non op ne peut pas rentrer de la carte avec son butin sans elle (`/spawn` et `/tpa` vers le spawn refusés).

## 5. Pas logique ou à améliorer

### Boucles d'argent (calcul par script, bêta comprise)

| Boucle | Ce que ça rapporte |
|---|---|
| Acheter puis revendre à Mila (191 articles) | toujours une perte : 50 % du prix au plus |
| Acheter puis recycler | perte : 50 % au plus, sinon le recycleur refuse (c'est le cas des « Haricots cuits en boîte » du Doyen) |
| Armes et balles du Passeur revendues | 15 % du prix au plus |
| Fabriquer puis revendre (329 recettes) | 0 recette gagnante ; un pistolet coûte 40 hérals de pièces et en rapporte 15 |
| Récolte échangée puis revendue | 0 héral : les matières brutes et échangées ne se vendent pas |
| Kit gratuit de chaque jour | 18 hérals au recycleur, au mieux |
| Kit de départ revendu | 40 hérals, une seule fois par compte |
| Caisses | les clés ne s'achètent pas en hérals |
| Casino | hérals vers capsules : fermé par le code |
| Hôtel des ventes | déplace l'argent entre joueurs, avec 12,5 % de frais |

### Revenus et prix (estimation)

Hypothèses, par joueur et par heure : débutant 40 conteneurs remplis et 40 zombies, 35 % du butin perdu en mourant ; joueur
moyen 60 et 60, 25 % perdu ; membre d'un clan 60 et 40 zombies militaires, 20 % perdu. Tout est vendu à Mila.

| | Débutant seul (T1-T3) | Joueur moyen (T3-T5) | Clan de 5 (T4-T6) |
|---|---|---|---|
| Hérals par heure | ≈ 1 000 | ≈ 3 000 | ≈ 28 000 pour le clan |
| Pistolet du Passeur (1 125) | 1 h 10 | 25 min | — |
| Pistolet-mitrailleur du Passeur (3 000) | 3 h | 1 h | 6 min |
| Créer un clan (1 750) | 1 h 50 | 35 min | 4 min |
| Armoire, plan, marteau (262) | 15 min | 5 min | — |
| Petite base de 17 pièces en bois (3 600) | 3 h 40 | 1 h 10 | 8 min |
| Arbre du clan complet (225 000) | — | — | 8 h |

- **La progression tient** pour un joueur seul ou moyen : ni riche en une heure, ni bloqué. Varga ajoute 51 600 hérals au total
  (35 600 une fois les grades payés).
- **Gros clans** : votre repère était « 13 000 hérals par jour pour un clan actif ». Avec la bêta, un clan de 5 en zones
  militaires les gagne en une demi-heure. Pas un bug, mais les prix ne le freineront pas : seul son niveau (XP) le fera.
- **Zombies** : en hérals encaissés, un zombie (≈ 24) vaut deux conteneurs T2 (≈ 12). Pour un débutant, la batte contre les
  zombies est le meilleur revenu. En comptant aussi soins, balles et nourriture, votre règle « deux fois moins » reste bonne.

### Améliorer une base : ce que prend la deuxième matière

Chaque pièce demande 5 matériaux (achetables, récoltables) **et** 5 objets qui ne se trouvent qu'en fouillant. Pour une petite
base de 17 pièces :

| Niveau | Objet à trouver | Joueur moyen seul | Clan de 5 en zones T4-T6 |
|---|---|---|---|
| Bois | 85 clous | 54 conteneurs (1 h) | 37 conteneurs |
| Pierre | 85 sacs de ciment | 612 (10 h) | 154 (30 min) |
| Métal | 85 équerres | 14 300 (jamais seul) | 3 100 (10 h) |
| Blindé | 85 bobines de fil à souder | hors d'atteinte | ≈ 100 000 (≈ 350 h) |

« Le métal reste rare » est votre choix (proposition de la récolte). Le **blindé**, lui, est affiché dans la roue du marteau mais
presque impossible : une bobine tous les 1 200 conteneurs environ, soit 20 h de fouille à cinq pour **un seul mur**.

### Missions et textes

- **Mission 17 « exécution »** : il faut achever un joueur à terre. Un joueur paisible reste bloqué là : 21 missions perdues.
- Missions longues pour un solo : deux objets de valeur Légendaires (≈ 800 conteneurs T5), salle rouge (≈ 30 h de fouille).
  Un clan ou l'hôtel des ventes les raccourcit. Acceptable sur une saison d'un mois.
- Mission « fabriquer une arme » : le texte ne dit pas où est la Table d'armurier (au spawn) ni ce qu'il faut (canon, ressort,
  kit de pièces, ferraille). Boîte noire : rien ne prévient des radiations. Mission 30 : rien ne prévient du froid.
- **Quêtes du jour** : les cadeaux valent en moyenne 44, 158 et 392 hérals pour 30, 60 et 120 minutes : moins que ce que le
  joueur gagne pendant ce temps en jouant normalement.
- Matériaux trouvés en fouillant (planches, pierres taillées, fragments) : Mila n'en donne rien. C'est la conséquence de la
  règle du 25/10 contre les boucles ; un nouveau peut s'en étonner.
- Varga dit tantôt « vous », tantôt « tu ».
- Le Bâtisseur est le seul PNJ de commerce sans apparence dans son fichier : il ressemble à Steve, sauf si vous lui en avez
  donné une en jeu.

## 6. À nettoyer

Fait aujourd'hui : 3 méthodes jamais appelées retirées (`HudQuetes`, `Apparences`, `Moteur`), commentaires faux ou mal placés
remis en ordre (`Accueil`, `Ponts`, `Echanges`, `Dialogues`). Aucun effet en jeu.

À faire **après** l'ouverture (rien ne presse, rien ne ralentit le jeu) :
- **Kit d'interface du noyau recopié dans 19 modules** (`kit/Ui.java`, et 14 fois `HzScroll.java`) : environ 12 000 lignes.
  Utiliser directement celui du noyau. Dans la copie de ce module, 25 fonctions et tout `HzScroll.java` ne servent à rien.
- `Accueil.java` lignes 380 à 448 : ancienne présentation du Bâtisseur, plus jamais lancée (gardée exprès le 20/10), avec ses
  textes `tuto.batisseur.*` et `tuto.rappel_spawn`. Et `Accueil.lancer` (ligne 290), sans appel.
- `Contrats.java` (170 lignes) et le tableau de contrats : toutes les listes sont vides depuis le 18/10.
- `Bourses.gagner` : prévue pour d'autres sources (zombies, événements), appelée par personne.
- `outils/recyclage.py` : retirer les 7 objets qui n'existent pas.

## 7. À décider par le propriétaire

1. **Mission 17 (achever un joueur)** : la garder obligatoire ? *Conseil : la retirer (`"desactivee": true` sur la
   mission `c3_execution` de `varga.json` : elle disparaît pour tous, la suite continue) ou la mettre en dernier.* Risque :
   aucun, les récompenses qui restent paient toujours les grades.
2. **Niveau blindé** : 5 bobines de fil à souder par pièce, voulu ? *Conseil : 1 par pièce (`crac-building.toml`,
   `[cost.upgrade]`), ce qui laisse 4 h de fouille à cinq par mur.* Risque : à comparer avec le prix des explosifs.
3. **Cadeaux des quêtes du jour** : les doubler ? *Conseil : oui, après une semaine de jeu.* Risque : faible.
4. **Durée de la saison** : Varga annonce « un mois », mais rien ne l'arrête tout seul. *Conseil : programmer `/saison fin
   <date>` le jour de l'ouverture ; les 7 derniers jours, personne ne peut rejoindre un clan.*
5. **Argent des gros clans** : ne rien changer demain ; regarder les soldes après une semaine, puis baisser la bêta si besoin.

## 8. À tester en jeu (avec un compte **non op**, sans clan)

1. **Avant d'ouvrir** : `/salle liste` montre au moins une salle verte, une bleue, une rouge (12 prévues), et le journal du
   démarrage ne contient ni « QUÊTE SAUTÉE » ni « QUÊTE IMPOSSIBLE ».
2. Finir la première mission et revenir voir Varga : son texte de fin s'affiche, puis la mission 2 ; plus de « Bienvenue ».
3. Deux joueurs collés à la Table d'armurier : l'un fabrique un pistolet, l'autre ne peut pas le ramasser. Inventaire plein :
   l'arme attend l'artisan au sol.
4. Fabriquer une arme et fermer la table aussitôt pendant la mission 20 : elle compte.
5. Quête du jour facile : si le cadeau est « 3 bandages », en recevoir 3.
6. Recycleur de la carte, à deux : déposer, reprendre, mourir avec la bourse, la revendre à Mila.
7. Regarder le Bâtisseur : s'il ressemble à Steve, `/pnj apparence batisseur moi` après avoir fait un personnage dans `/perso`.

## Ce que je n'ai pas pu vérifier

Pas de fabrication ici (contrôle de syntaxe et contrôles du projet seulement, tous bons). La carte lue est la copie du 17/11.
Je ne vois ni les salles à carte du serveur en ligne, ni les marchands modifiés en jeu, ni l'apparence du Bâtisseur. Les revenus
par heure sont des estimations : à recaler avec `/heralizloot zombies stats` et les soldes réels.
