# Audit d'avant ouverture (23/12) · b2 : grades et boutique, casino, caisses

Relu : `modules/boutique` (trois mods : heraliz_grades, heralizcasino, heralizcrates ; 486 fichiers, 100 000 lignes), leurs réglages
(`serveur/config/heraliz_grades`, `heralizcasino`, `heralizcrates`) et `serveur/azlink.txt`. Ce que a1 et v1 avaient trouvé n'est pas répété.

**Rien n'a été testé en jeu et la vraie fabrication (GitHub) reste à faire.** Vérifié ici : compilation d'essai contre une copie de
Minecraft, Forge et Mohist (serveur et joueur : 0 erreur), textes des trois langues, liens entre mods, listes synchronisées (0 erreur),
jeux du casino rejoués des millions de fois hors du jeu, panne du site rejouée avec un faux annuaire d'adresses. Pas relu ligne par
ligne : la plupart des dessins 3D des machines et des caisses (leur coût a été mesuré) et la fin du simulateur du casino.

**En bref** : aucun défaut bloquant. Aucun achat ni vote perdu ou livré deux fois ; une exception, corrigée : un bon avec des PB quand le site est lent.
4 défauts importants et 10 petits corrigés. Le casino gagne à tous les jeux. Aucune commande de joueur ne demande un droit ou un grade.
Le plus gênant pour demain était `/kit` : deux conserves sur trois arrivaient pourries ou périmées.

## Le jour de l'ouverture, pour cette partie

1. **Avant `/wipe reouverture`** : dire aux joueurs de la bêta d'utiliser leurs **bons**. Un bon est un objet : il part avec l'inventaire, même s'il
   contient des PB (les PB déjà sur le compte, eux, restent).
2. **Juste après** : `/casino stats reset` (sinon les tableaux « gagnants, perdants, parieurs » et le record du casino montrent encore la bêta), puis
   `/casino jackpot 5000` (cagnotte de départ).
3. Un joueur de la bêta qui avait pris son `/kit` la veille attend la fin de ses 24 h (48 h pour un kit de grade). Pour un joueur connecté :
   `kit reset <joueur>` dans la console. Pour tous : serveur arrêté, effacer `heraliz_grades/recharges.json` et `recharges.json.journal.*`.

## 1. Comment ça marche

### 1.1 Grades et boutique (`heraliz_grades`)
- **À quoi ça sert** : les grades (joueurs et staff), la boutique en Points Boutique (PB, l'argent du site), les kits, `/tpa`, `/trade`, l'hôtel des
  ventes, les warps, le chat, la liste Tab, le lien avec Discord et le panneau du staff.
- **Un nouveau joueur** est « Survivant ». Il reçoit une fois le kit de départ (tenue, Glock 17 et 32 balles, batte, attelle, 2 porcs, 1 cola), puis le
  kit Survivant toutes les 24 h (masse, soin, 2 conserves, eau).
- **Acheter un grade** (Rescapé 990 PB, Traqueur 1 490, Roi 1 990 pour 30 jours ; moins cher par 90 jours ; pack Bêta à vie 8 990) : plus de lignes dans
  la planque, un coffre VIP, un meilleur kit toutes les 48 h, des téléportations plus rapides. Rien qui donne un avantage au tir.
- **Un achat** : noté sur le disque, PB pris sur le site, livraison, note effacée. Coupure au milieu : revu toutes les 30 s, PB rendus s'ils avaient été pris.
- **Hôtel des ventes** : 5 ventes à la fois, 12, 24 ou 48 h, taxe de 12,5 % payée à la mise en vente, 10 % de frais pour l'acheteur en PB.
- **`/trade`** : les deux au spawn, chacun valide, compte à rebours, tout ou rien.
- **Réglages qui comptent** : `boutique.json` (prix, articles), `hdv.json` (taxe, durées), `kit_depart.json`, `lien.json` (Discord). Les autres kits et
  les droits des grades se règlent en jeu (`/grade editeur`) : `kits.json` n'est lu qu'au tout premier démarrage.
- **Où c'est enregistré** (racine du serveur, dossier `heraliz_grades/`) : grades, définitions et kits, achats, échanges et bons en cours, hôtel des
  ventes (`hdv/`), recharges, warps, zones VIP, journaux. La clé du site n'est jamais dans le dépôt.

### 1.2 Casino (`heralizcasino`)
- **À quoi ça sert** : jouer des **capsules** trouvées sur la carte. Jamais de hérals ni de PB : l'échange est fermé par le code.
- **Le joueur** paie 25 capsules à l'entrée (1 h), joue, puis échange à la caisse contre des clés, des matériaux, des camos ou des finishers. Ses
  capsules peuvent dormir sur un compte (distributeur). Sans une capsule, les videurs le raccompagnent ; un spectateur, non.
- **Jeux** : quatre machines à sous, plinko, roulette, blackjack, fusée, démineur, course, et deux duels entre joueurs. La salle VIP (Souffle du Loup,
  La Niche, La Fusée) demande le grade Rescapé : c'est le seul endroit réservé, et c'est voulu.
- **Le résultat est décidé par le serveur** avec un vrai hasard, la mise est prise avant, le gain est versé sur le compte même si le joueur est parti.
- **Où c'est enregistré** : `heralizcasino/comptes/` et ses journaux (racine) ; zone, tableaux et cagnotte dans le dossier du monde.
  Réglages : `config/heralizcasino/casino.json`, ou la Tablette du Directeur en jeu.

### 1.3 Caisses (`heralizcrates`)
- **À quoi ça sert** : ouvrir une caisse du spawn avec une clé. Clic droit : la roue. Clic gauche : la liste des lots et leurs chances.
- **Les clés sont sur le compte** du joueur, pas dans l'inventaire. Vote (sites de vote), Quête (missions), Événement, Noël (staff), et en vente :
  Gemme, Camo, Émotes. Les autres caisses sont fermées exprès (« fermée pendant la bêta ») : la clé n'est pas prise.
- **Rien ne se perd dans une coupure** : clé retirée sur le disque, tirage noté aussitôt, puis donné. Inventaire plein : l'objet attend, jamais au sol.
- **Réglages** : `config/heralizcrates/<caisse>.json`, ou l'éditeur en jeu, qui remplace alors le fichier (`heraliz_crates/butin_jeu/`).

### 1.4 Ce qu'un joueur tout neuf peut faire, sans aucun droit LuckPerms

Aucune de ces commandes ne demande un droit ni un grade. Sur la carte, seule la liste du noyau passe, les autres répondent « seulement au spawn ».

| Commande | Où | Règle pour un Survivant |
|---|---|---|
| `/tpa` | partout, hors combat | 15 s sans bouger, une fois toutes les 8 min |
| `/home`, `/sethome` | `/home` au spawn ; `/sethome` dans sa base | 1 home, toutes les 8 min |
| `/rtp`, `/warp` | au spawn | `/rtp` toutes les 5 min ; `/warp` : 3 s sans bouger |
| `/kit`, `/trade`, `/hdv`, `/boutique` | au spawn | voir plus haut |
| `/money`, `/pb` | partout | tout de suite (`/pb` : dès que le site répond) |
| Planque | au spawn | 2 lignes |
| Caisses, casino, distributeur | au spawn | la région du spawn ne doit pas refuser `interact` (question 1 de b12) |
| `/spawn` | jamais | voulu : on rentre par une extraction (textes corrigés aujourd'hui par un autre relecteur) |
| `/vote` | **n'existe pas** | question 2 |

## 2. Liens avec les autres mods

| Lien | À quoi il sert | Si l'autre manque ou plante |
|---|---|---|
| Noyau | bandeaux, écritures en fond, « en match » | obligatoire : le serveur ne démarre pas |
| Clans et économie | hérals, tag de clan | obligatoires sur le serveur ; en panne : « indisponible », rien n'est pris |
| Loot | raretés, état de la nourriture | pas de couleur, nourriture ordinaire |
| Armes (Tactique) | reconnaître les objets à vie | ils deviendraient vendables (jamais le cas chez nous) |
| Emotes | lots d'émotes | jamais tirés |
| PNJ, ClashWar → caisses | clés gagnées, remise à zéro | clé donnée en objet ou mise en attente (voir b7) |
| Bases, Monde → grades | homes, recharges, lignes de la planque | leurs réglages par défaut |
| AuthMe | rien avant `/login` | dans le doute, refusé à tous (une ligne rouge au journal) |

### Le site ou Discord ne répond plus (la panne d'aujourd'hui)

Aucun appel n'est fait sur le fil du serveur : pas de lag. Au journal du jour : deux erreurs, venues d'AzLink seulement, sur son propre fil.
**Mesuré** : la limite de 10 s ne compte pas la recherche de l'adresse. Annuaire muet 30 s : réponse après 30 s. D'où la correction de `/boutique`.

| Ce que fait le joueur | Ce qu'il voit | Perdu ou en double ? |
|---|---|---|
| `/boutique` | écran en 1 s, solde « — » (corrigé ; avant : rien) | non |
| Acheter en PB | « Paiement en cours », puis un message clair (corrigé ; avant : bloqué) | non : livré ou remboursé, revu toutes les 30 s |
| Hôtel des ventes, `/trade` en PB | objet ou offre mis de côté jusqu'à la réponse | non |
| Utiliser un bon avec des PB | bon mis de côté | **si** (bon rendu et PB versés) : corrigé |
| `/pb` | rien tant que le site ne répond pas | sans objet |
| `/discord lier`, tag Soutien | « Impossible de joindre Discord » ; dernier tag connu gardé | non |
| `/kit`, `/money`, grades en cours | normal (tout est sur notre serveur) | non |
| Voter | la clé arrive plus tard | non : la commande attend sur le site, une demande par minute |

Seul cas non couvert (pas vérifiable ici) : une coupure exactement pendant qu'AzLink reçoit la commande d'un vote.

## 3. Ce que ça coûte

**Serveur (TPS)**, chiffres mesurés hors du jeu sauf mention :
- Au repos : presque rien (quelques tests, une date de fichier toutes les 10 s). Casino avec 50 joueurs qui jouent : au plus 1 ms par tick (estimation).
- Ouvrir une caisse Événement (184 lots) : 5 ms avant, **0,25 ms** maintenant.
- Hôtel des ventes : 0,75 ms par écriture avec 50 offres, 5 ms avec 750, deux à quatre écritures par vente. Bon pour l'ouverture.
- **Le jour J, 150 joueurs dans l'heure** : `/kit` et `/tpa` = une ligne ajoutée ; clés et capsules = un petit fichier par joueur ; le site au plus une
  fois toutes les 5 s par joueur ; aucune boucle sur tous les comptes. Rien à craindre.

**Joueur (FPS)** :
- Rien n'est dessiné hors du champ de vision ni au-delà de 64 blocs (décor : 56 ; textes : 20 ; nom des caisses : 8). Aucune fuite de mémoire vidéo.
- Tout le casino en vue (12 machines, 25 décors animés) : environ 0,7 ms par image ici, peut-être 1,5 ms sur un PC moyen (estimation). Ce coût ne
  dépend pas du nombre de joueurs autour.
- Debout à moins de 9 blocs des quatre machines à sous : 2,3 Mo de mémoire et 1 ms par image avant ; **0,15 Mo et 0,25 ms** maintenant (mesuré
  hors du jeu, mêmes images au sommet près). Une seule machine, quand on y joue : environ un quart de ces chiffres.
- Tourner la tête vers le casino (100 décors) : 44 Mo de mémoire pris d'un coup, donc un à-coup possible ; **environ 1 Mo** maintenant (calcul).
- Reste à gagner : 42 images de 1024 pixels (235 Mo de mémoire vidéo) lues à la première visite, environ 20 ms chacune, soit une petite seconde
  d'à-coups une seule fois (question 3).

## 4. Défauts trouvés

`serveur` = `modules/boutique/src/serveur/java/fr/heraliz`. Tout est corrigé sauf mention.

| Gravité | Où | Scénario | État |
|---|---|---|---|
| IMPORTANT | `serveur/grades/serveur/DefinitionsGrades.java:190, 211, 237` | `/kit` : la nourriture était donnée sans état ; Loot en tirait un au hasard : bonne 1 fois sur 3, pourrie (infection) ou périmée (intoxication) sinon | corrigé : toujours bonne |
| IMPORTANT | `serveur/grades/serveur/BoutiqueServeur.java:209, 249, 275` | Site coupé : `/boutique` n'ouvrait rien pendant 10 à 30 s ; un achat refusé laissait l'écran sur « Paiement en cours… » | corrigé |
| IMPORTANT | `serveur/grades/serveur/BonServeur.java:542` | Site lent : le bon était rendu alors que les PB arrivaient ensuite, donc utilisable deux fois | corrigé : on attend 2 min avant de croire « pas fait » |
| IMPORTANT | `serveur/crates/loot/EmotesCaisse.java:41`, `GradesApi.java:32` | Un joueur qui a un grade à vie tirait « 3 jours de Rescapé » : clé perdue, rien reçu (11,5 % des caisses Événement pour un pack Bêta) | corrigé : ce lot n'est plus tiré pour lui |
| PETIT | `serveur/casino/block/entity/DuelsServeur.java:80` | Redémarrage pendant un duel : le joueur 2 prenait tout le pot (jusqu'à 10 000 capsules) sans être là | corrigé : chacun reprend sa mise |
| PETIT | `serveur/crates/api/ClesApi.java:99`, `PendingRewards.java:180` | `/wipe reouverture` : les objets qui attendaient de la place (inventaire plein) revenaient **après** la remise à zéro | corrigé |
| PETIT | `serveur/grades/serveur/TpaServeur.java:385`, `EchangeServeur.java:241` | `/tpa` ou `/trade` répété : le chat de l'autre joueur se remplissait sans limite | corrigé |
| PETIT | `serveur/casino/config/CasinoConfigServeur.java:182`, `serveur/crates/loot/LootManager.java:262` | Coupure pendant l'écriture : fichier vide, casino ou caisse repartis avec les réglages d'usine | corrigé |
| PETIT | `serveur/grades/serveur/BoutiqueServeur.java:378, 453` | Achat repris puis remboursé : rien n'était dit ; « rendus » s'affichait avant que ce soit sûr | corrigé (bandeau) |
| PETIT | `serveur/crates/loot/LootEntry.java:78` | Chaque lot recherché de nouveau à chaque ouverture (5 ms) | corrigé |
| PETIT | `src/client/.../casino/client/render/StaticModel.java:100` | 440 Ko réservés par décor vu de loin | corrigé, image identique |
| PETIT | `src/client/.../casino/client/render/mesh/MeshBuilder.java:25` | Écrans des machines à sous : 90 Ko réservés puis jetés pour chacun des dessins refaits à chaque image, soit 0,5 à 0,9 Mo par machine et par image | corrigé, image identique |
| PETIT | `ServeurGrades.java:221` et textes | Fin d'un grade : « rachète-le sur le site », où il n'est pas en vente | corrigé : `/boutique`, au spawn |
| PETIT | `kits.json`, `kit_depart.json` | Notes fausses (fichier lu une seule fois, objets « au sol ») | corrigé |
| PETIT | `serveur/casino/data/CasinoStats.java:138` | Tableaux du casino gardés après la remise à zéro | laissé : `/casino stats reset` |
| PETIT | `serveur/casino/block/entity/RoundsServeur.java:85` | 400 mises par table pour tous : un jeu modifié pourrait bloquer une manche | laissé (triche seulement) |

### L'argent, vérifié
Aucune création d'argent sans contrepartie trouvée. Taxes et frais arrondis vers le haut, prix plafonnés à 10 millions, donc pas de dépassement. Les kits
gratuits ne se revendent pas : Mila n'achète que le Glock du départ, 15 hérals, une fois par compte. Hérals reçus en moyenne par clé, en plus des
objets : Vote 20, Quête 90, Événement 530, Noël (donnée par le staff) 1 050.

**Ce que chaque jeu rend au joueur, en moyenne, pour 100 capsules jouées** (la maison gagne partout) :

| Plinko | Roulette | Fusée | Démineur | Course | Blackjack | Duels | Rotten | Olympe | Souffle du Loup | La Niche |
|---|---|---|---|---|---|---|---|---|---|---|
| 87,8 | 94,7 | 93 | 95 | 84 | 98,1 au mieux | 95 | 86 | 86,9 | 89,3 | 89,3 |

Tours achetés : de 84 à 90,5. La cagnotte ajoute au plus 1 point aux machines à sous.

## 5. Pas logique ou à améliorer (après l'ouverture)

- Pas de `/vote`, alors que les votes donnent des clés, des hérals et des PB et font monter le serveur dans les classements.
- `/pb` ne répond rien pendant une panne du site : écrire tout de suite « je demande au site… ».
- Hôtel des ventes : tout le fichier est réécrit à chaque vente ; n'écrire que la ligne changée quand il y aura des centaines d'offres.
- Casino vu de loin : tous les décors animés se redessinent sur la même image ; les répartir lisserait encore.
- Au gain maximal d'une machine à sous (rarissime), le dernier tour peut afficher plus que la somme versée, qui est plafonnée.
- Un `/kit` déjà enregistré avec une conserve pourrie la garde : à regarder une fois dans `/grade editeur`.
- `/casino stats reset` pourrait être fait par `/wipe reouverture` (code du module `pnj`).

## 6. À nettoyer (après l'ouverture)

Trouvé en suivant tous les appels dans le code fabriqué : 257 méthodes sans appelant, environ 1 480 lignes. Aucun appel oublié parmi elles.

| Quoi | Preuve |
|---|---|
| `casino/.../screen/kit/` et `crates/.../gui/kit/` : `HzButton`, `HzField`, `HzScroll` ; `grades/.../kit/HzScroll` (1 226 lignes) | jamais utilisés ; copiés par `outils/copier_kit_ui.py`. Mieux : prendre le kit du noyau, déjà obligatoire |
| `pont/Usine` (trois mods), `pont/UsineEntite` (grades, caisses), `pont/UsineBlocEntite` (grades) | jamais utilisés |
| `casino/.../scene/Geo.java` (116 lignes) | cité seulement par un import inutile |
| `CrateBlockEntityServeur` : `findKey`, `denyOpen`, `tryOpen` ; réglage `ring_size` de `general.json` | ancienne ouverture dans le monde ; le réglage n'a plus d'effet |
| `CasinoCommand.bot` (l. 152), `NavalBot`, `BotFigure` | commande d'essai jamais inscrite |
| `RtpCalc.slot`, `SlotRules`, presque tout `SlotGame` | anciennes machines Fruits d'Or et Diamant Royal |
| `PontEconomieClient`, `CashierScreen.serverWidgets`, réglages d'échange de `casino.json` | échange hérals et capsules fermé par le code |
| `CrateClientTicker`, `CameraShake`, animations des caisses dans le monde | coupées le 22/10 par `CrateRenderer.ANIMATIONS_MONDE = false` : à garder si vous comptez les rallumer |
| Trois copies de `Ui`, `Echelle`, `SonsUi` ; deux `MeshBuilder` presque pareils (1 400 lignes chacun) ; 63 imports inutiles | doublons |

Classes trop grosses : `LoupDesign` (2 280 lignes), `HdvServeur` (1 900), `NicheDesign` (1 680), `EcranStaff` (1 240), `AdminScreen` (1 080),
`CaseOpenScreen` (1 050). À couper seulement si on doit y retravailler. Tous les autres réglages de nos fichiers sont bien lus.

## 7. À décider par le propriétaire

1. **Rendre les petites pannes du site invisibles ?** Ajouter `-Dsun.net.inetaddr.ttl=3600` à la ligne de démarrage du Ptero (`docs/DEPLOIEMENT.md` §8 et §10) : le
   serveur garde l'adresse du site une heure au lieu de 30 s (vérifié hors du jeu). Une panne comme celle d'aujourd'hui passerait presque toujours inaperçue
   pour la boutique, Discord et les votes. **Conseil : oui.** Risque : si le site change d'adresse, le serveur le suit après une heure ou un redémarrage.
2. **Une commande `/vote`** avec le lien cliquable (comme `/discord`) ? Conseil : oui, juste après l'ouverture. Il me faut l'adresse de la page des votes.
3. **Charger les images du casino pendant l'écran de chargement** (comme les caisses) ? Conseil : oui, après l'ouverture. Risque : quelques
   secondes de chargement en plus et 235 Mo de mémoire vidéo pris même par ceux qui ne vont pas au casino.
4. **Supprimer le code mort** du tableau 6 ? Conseil : oui, mais pas la veille de l'ouverture.
5. **Bons avec des PB** : en avez-vous distribué ? Si oui, prévenir avant la remise à zéro.

## 8. À tester en jeu (avec un compte jamais op, en survie)

1. Au spawn : ouvrir une caisse, jouer à une machine, s'asseoir, ouvrir le distributeur et la caisse du casino, parler au videur.
2. `/kit` : les deux conserves disent « bonne ». Puis regarder les conserves de chaque kit dans `/grade editeur`.
3. `/boutique` : ouverture normale, puis un petit achat (une clé) : PB retirés, clé reçue, message vert.
4. `/tpa` deux fois de suite vers le même joueur : la deuxième est refusée, l'autre n'a reçu qu'une demande. Pareil avec `/trade`.
5. Un duel (pierre-feuille-ciseaux) : les deux joueurs s'éloignent plus de 10 s ; chacun retrouve sa mise.
6. Première visite du casino sur un PC moyen : dire s'il y a un à-coup, et combien de temps.
7. Après `/wipe reouverture` et `/casino stats reset` : tableaux du casino vides, clés de vote gardées, capsules à 0.
