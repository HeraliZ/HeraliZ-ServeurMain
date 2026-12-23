# Contre-relecture : noyau, anticheat, voix, banc (23/12, troisième passage)

But : chercher ce que les corrections d'aujourd'hui **cassent**, la veille de l'ouverture.

**En bref : rien de BLOQUANT, rien d'IMPORTANT trouvé dans ces quatre modules.** Huit petits points, dont un seul mérite un
correctif (une condition à ajouter). Une optimisation annoncée ne sert à rien sur la vraie carte (sans danger, voir partie 2).

**Comment** : tout le diff lu (2 700 lignes), comparé au vrai code du serveur (Mohist 916 remis en Java), à TaCZ 1.1.8 et aux
mods et plugins des autres auteurs. Les quatre modules compilent (0 erreur nouvelle). La relecture des réglages de l'anticheat
et le fichier de réglages du noyau ont été **exécutés hors du jeu**. **Rien n'a été testé en jeu.**

## 1. Ce qui casse, avec la preuve

| Gravité | Fichier:ligne | Ce qui casse, et la preuve | Patch |
|---|---|---|---|
| PETIT | `modules/noyau/src/serveur/java/fr/heraliz/noyau/serveur/allege/TronconIntactMixin.java:36` | **Arbres coupés au bord d'un tronçon, terrain naturel seulement.** Le commentaire dit que tout vrai changement remet la marque « à écrire ». C'est faux pour un tronçon pas encore fini : son voisin y pose ses arbres (`ChunkStatus.FEATURES`, rayon 1) par `ProtoChunk.setBlockState`, qui ne marque rien. Chemin : tronçon relu du disque (marque retirée), le voisin y plante la moitié d'un arbre, le joueur fait demi-tour : cette moitié n'est jamais écrite, et le voisin ne recommencera pas. Ne touche pas la vraie carte (tous ses tronçons sont finis), ni le spawn, le tutoriel et les arènes (mondes plats, sans arbres) : seulement le terrain créé au-delà du bord de la carte et les mondes d'essai. | `troncon_intact_pas_fini.patch` |
| PETIT | `modules/noyau/src/serveur/java/fr/heraliz/noyau/serveur/combat/PingGarde.java:59` | **Ping trop haut quelques minutes si le serveur se fige pile à la première mesure.** La première mesure compte maintenant entière : mesurée pendant un gel de 1,2 s, elle donne 1 200 ms au lieu de 300, puis redescend d'un quart toutes les 25 s (2 à 4 min). Effet borné : les balles ne remontent jamais à plus de 100 ms au-dessus du ping mesuré par l'anticheat (`LatenceCheck.pourRecul`), les coups de mêlée à plus de 0,3 s (TaCZ). | aucun, accepté |
| PETIT | `serveur/config/spartan-common.toml:240` | **Délai du jeton du launcher passé de 15 à 60 s** (voulu : PC lents). Un jeu lancé hors du launcher, avec une session AuthMe encore ouverte (10 min, même connexion internet), peut donc marcher, frapper et ouvrir des coffres 60 s au lieu de 15 avant d'être renvoyé. Il ne peut ni tirer ni utiliser nos écrans (`PorteJoueurs` retient ces messages). | aucun, choix assumé |
| PETIT | `serveur/config/spartan-common.toml:7` | **La note « Urgence » disparaîtra sans doute du fichier sur le Ptero** : au premier démarrage, Forge trouve des commentaires différents des siens et récrit le fichier (0 valeur changée, vérifié hors du jeu). La marche à suivre reste dans `modules/anticheat/README.md:146`. | aucun |
| PETIT | `modules/anticheat/src/serveur/java/com/Spartan/esp/StructuresCrac.java:59` | En arrivant pour la première fois près d'une base, un joueur derrière une fenêtre peut apparaître une fraction de seconde plus tard : le calcul des pièces est étalé (2 ms par tick). C'est le prix pour ne plus figer le serveur 50 à 250 ms. | aucun, accepté |
| PETIT | `modules/noyau/src/serveur/java/fr/heraliz/noyau/serveur/perf/EntitesToujoursActives.java:24` | Commentaire un peu trop fort : une entité de la liste posée au sol saute encore un tick sur quatre (règle de Spigot, comme avant). En l'air, plus aucun arrêt : c'était le but. | aucun |
| PETIT | `modules/voix/src/client/java/com/caracrea/client/voice/Microphone.java:157` | Un micro qui s'ouvre puis tombe en erreur aussitôt écrit deux lignes toutes les 10 s dans le journal de ce joueur. Rien d'autre. | aucun |
| PETIT (ancien, 21/11) | `modules/noyau/src/serveur/java/fr/heraliz/noyau/serveur/perf/ArriveesServeur.java:127` | Pendant l'attente d'une arrivée (3 s au plus), une téléportation faite par un autre chemin n'annule pas celle qui attend : elle part quand même après. Pas dû aux corrections du jour. | aucun aujourd'hui |

Correctif : `/tmp/claude-0/s/673933148454/scratchpad/t3_noyau/troncon_intact_pas_fini.patch` (`git apply --check` bon, compilé,
0 erreur nouvelle). Il ne retire la marque que des tronçons qui ont déjà leur lumière : Minecraft attend que les huit voisins
aient fini leurs arbres avant cette étape. Il corrige aussi le commentaire.

## 2. À savoir : une optimisation sans effet sur la vraie carte

`TronconIntactMixin` a été mesuré sur un monde neuf (452 tronçons sur 501). Sur `dayz_map`, les 79 524 tronçons sont tous
finis, et pour ceux-là `ImposterProtoChunk.isUnsaved()` répond toujours non : le mixin sort sans rien faire. Chaque tronçon lu
est donc encore réécrit **une fois**, à cause de l'étape de la lumière (`ThreadedLevelLightEngine.lightChunk`). Seul
`TronconQuitteMixin` sert sur la vraie carte : il évite les réécritures **suivantes** (joueurs qui vont et viennent).
Conséquence : ne pas compter ces 12,5 % du tick dans les prévisions à 150 joueurs. Aucun danger.

## 3. Relu et bon

**Noyau, sauvegarde du monde**
- Tronçon quitté (`TronconQuitteMixin`) : blocs, lumière, hauteurs et structures marquent le tronçon **avant** ce passage, donc
  il est écrit ; coffre, machine, pièce de base ou tic en attente : exclus, écrits comme avant ; entités et points d'intérêt
  ont leurs propres fichiers ; données Bukkit comptées dans la marque. Aucun mod ni plugin ne garde de données par tronçon.
  Seule perte : le temps de présence d'un tronçon inchangé (rien ne s'en sert).
- Arrêt du serveur : la sauvegarde complète est celle de Minecraft, inchangée.
- Première sauvegarde faite au démarrage, avant le premier joueur : même appel que la sauvegarde automatique, erreur rattrapée.

**Noyau, joueurs**
- Changement de monde (`AppuiMondeMixin`) : oublie seulement le bloc sous les pieds, cas prévu par Minecraft.
- Arrivées : joueur mort, parti, réapparu, ou nouvelle destination pendant l'attente : traité ; au pire départ après 3 s.
- Liste des commandes : un op la reçoit toujours ; promotion, retrait de grade et Purge la renvoient eux-mêmes ; aucun plugin ne
  la filtre avant le `/login` (seul WorldEdit y retire ses propres commandes). Un droit changé à la main dans LuckPerms ne se
  voit dans la complétion qu'à la reconnexion, mais la commande marche tout de suite.
- Course (`CourseSansRenvoiMixin`) : début et fin de course partent toujours ; seul le rappel inutile de chaque tick disparaît.
- Rafale de positions après un gel : la limite d'un paquet seul et les murs sont toujours contrôlés.
- Envois groupés : coupés, donc rien n'est posé dans la connexion (un seul test à l'arrivée du joueur).
- Suivi par tronçon : seul l'instant du contrôle change (plus au même tick que la sauvegarde).
- Combat : un plantage ou un arrêt du serveur ne tue plus personne ; refus avec message, y compris `/bukkit:…` et majuscules.
- Barricade en bois : posable par un joueur sans droits sur la carte, toujours refusée au spawn et chez les autres clans.
- Brûlure, poison, faim, froid : plus de secousse à chaque dégât, les dégâts restent les mêmes.
- `heraliz_noyau-server.toml` : passé dans le vrai lecteur de réglages, 0 correction.

**Anticheat**
- `/recharger anticheat` exécuté hors du jeu sur une copie du vrai fichier : une valeur juste est prise tout de suite ; faute de
  frappe, valeur hors limites, fichier vide, illisible ou absent : refusé avec un message clair, rien ne change, le fichier n'est
  pas touché, aucun secret affiché.
- Messages retenus avant le `/login` : ordre gardé, 128 messages et 2 Mo au plus, libérés à la déconnexion. Le jeu en envoie
  environ 90 au pire pendant les 185 s laissées par AuthMe.
- Gardien : 180 s, plus 120 s au plus en combat (pas d'échappatoire sans fin) ; identifiant du PC lu à côté du jeu, un PC banni
  reste refusé.
- Mêlée : un coup accepté « là où l'attaquant voyait sa cible » reste toujours sous la limite de portée de l'anticheat (même
  retard, même déplacement compté) ; l'angle de visée demande trois coups de suite à plus de 60° : pas atteint par un joueur honnête.
- Nouveau tir : tirs refusés en course pas comptés, horloge de TaCZ recalée prise en compte, aucun contrôle de place des balles.
- `PingGarde` et le contrôle « faux lag » : la correction fabrique un ou deux relevés bizarres, il en faut trois de suite pour
  une simple alerte.
- Serveur lent, ping de 150 ms, véhicules, changement de monde : aucun nouveau renvoi trouvé (les contrôles de déplacement
  n'envoient que des alertes : `movementSetback = false`).
- Lecture du ping de l'anticheat par le module armes (`LatenceCheck.pourRecul`, par réflexion) : nom, droits et type justes.

**Voix**
- Micro ou casque débranché puis rebranché : reprise en 10 s au plus, hors du fil du jeu, arrêt propre.
- Créateur de personnage (attend le `/login`, se rouvre si le joueur était occupé), joueur muet, portée de la voix : relus, pas
  modifiés aujourd'hui.

**Côté joueur et banc**
- Textures lues d'avance (armes) et douces (tenues) : pas de conflit entre elles ; une texture absente ou en erreur ne bloque rien.
- Banc : jamais livré avec le serveur (`MODULES_A_PART` dans `outils/construire.py`).

**150 joueurs en 5 minutes** : ces quatre modules n'ajoutent que trois petits tests à l'arrivée d'un joueur, et en retirent un
gros (la liste des commandes n'est plus refaite à chaque monde).

## 4. À tester en jeu

1. **Tout de suite après la mise en ligne** : `/diag etat` après quelques changements de monde. Les compteurs « changements de
   monde sans attente », « listes de commandes pas refaites » et « tronçons intacts pas réécrits » doivent être au-dessus de 0.
   À 0, la correction ne s'est pas posée (le serveur se comporte comme avant, sans danger) : ces mixins ne le disent pas seuls.
2. Poser un bloc et remplir un coffre près du bord d'un tronçon, partir loin, revenir, redémarrer : tout est là.
3. Joueur **sans droits** : spawn, carte, extraction, retour : la complétion du chat marche toujours. Puis lui donner un grade.
4. Un micro débranché puis rebranché ; un PC sans micro.
5. À 150 ms de ping : frapper au couteau un joueur qui court, frapper un arbre de tout près, puis `/spartan vl <joueur>` :
   « aucune violation ».
6. Tirer en pleine course, puis lire `config/spartan/tirs.log` : pas de refus en série.
7. Changer une valeur de `spartan-common.toml` sur le Ptero, puis `/recharger anticheat` : le message nomme la valeur.
8. Barricade en bois posée par un joueur sans droits : oui sur la carte, non au spawn.
9. Quitter en combat : mort. Redémarrer le serveur pendant un combat : pas de mort.
10. Premier passage complet : inscription, personnage, tutoriel, voix.

## 5. Ce qui reste incertain

- Les endroits visés par les mixins ont été contrôlés à la main sur le serveur remis en Java, pas sur un vrai démarrage.
- La limite du monde (`level.dat`) n'est pas dans le dépôt : impossible de dire si un joueur peut s'approcher assez du bord de
  la carte pour créer du terrain naturel (premier point du tableau).
- Le comportement à 150 vrais joueurs n'est pas mesuré.
