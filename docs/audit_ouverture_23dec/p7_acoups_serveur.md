# À-coups du serveur : deuxième regard (23/12, avant l'ouverture)

Sujet : ce qui peut faire **un tick long** (80, 200, 1000 ms) avec 150 joueurs. Tous les modules, sauf `events` et `banc`.
Sources : code, serveur Mohist 916 lu en Java, rapports de blocage du serveur en ligne (61, du 18/11 au 21/12), les deux
bancs du 23/12 (100 bots), et des essais faits ici (compilation, mesures de formes, petit serveur Minecraft local).
**Rien n'a été testé en jeu.** « Estimation » veut dire : calculé, pas mesuré.

**En bref.** Le plus gros à-coup prouvé chez nous (une base qui entre dans la vue : 741 ms en ligne avec UN joueur) est
corrigé, ainsi que six autres (mes 8 premiers patchs sont dans HEAD). Il reste **5 petits patchs** à prendre, dont deux
importants : une balle qui attend le disque (jusqu'à 491 ms au banc) et les tronçons réécrits pour rien.

## 1. Comment ça marche

- Le serveur fait un « tick » 20 fois par seconde, sur **un seul fil**. Au-delà de 50 ms, tout le monde attend : c'est l'à-coup.
- Ce fil ne doit donc jamais lire ou écrire un fichier, ni attendre qu'un morceau de carte (« tronçon ») soit lu.
- Nos outils pour ça, dans le noyau : `EcrituresFond` (écrit sur 2 fils à part), `Etalement` (répartit les travaux répétés),
  `Arrivees` (charge la zone avant d'y envoyer un joueur), `Troncons.charge` (« ce tronçon est-il prêt ? », sans attendre).
- Le processeur en ligne date de 2013 : environ deux fois plus lent par cœur que les machines des bancs. Les 27 ms par tick
  mesurés au banc à 100 bots font donc plutôt 40 ms ou plus en vrai (estimation) : la marge est mince.

## 2. Liens avec les autres mods

- **CRac (bases)** : la vérification des bases passe à chaque chargement de tronçon ; l'anticheat relit ses formes.
- **TaCZ** : chaque balle demande chaque bloc de son trajet ; notre mixin des vitres est au même endroit.
- **Mohist** : marque « à réécrire » tout tronçon quitté par un joueur (section 4, ligne 2).
- **ModernFix** : lâche les tronçons du bord au bout de 5 s, donc les écrit et les relit plus souvent. Pas la cause des écritures.
- **LuckPerms, AuthMe, LiteBans** : pèsent à la connexion (liste des commandes, permissions).

## 3. Ce que ça coûte

| À-coup (classé) | Durée | Quand, en vrai | État |
|---|---|---|---|
| 1. Une base entre dans la vue : tout est revérifié d'un coup | **741 ms en ligne** (27/11, 1 joueur) ; ici 115 à 241 ms pour une base tournée de 1 800 blocs | chaque arrivée près d'une base, chaque raid | dans HEAD : 2 ms par tick |
| 2. Une balle vole dans un tronçon pas encore lu | **168, 284 et 491 ms au banc** (80 à 89 % à cet endroit) ; jamais vu en ligne | tir juste après une arrivée, sniper vers le bord de la zone | **à appliquer** |
| 3. Liste des commandes refaite à chaque réapparition et changement de monde | 50 à 63 ms par `/spawn` en ligne (liste comprise), environ 18 fois par minute à 150 joueurs (estimation) | extraction, mort, `/spawn` | dans HEAD |
| 4. Première image des zones de construction | 271 ms en ligne (30/11) ; 113 ms au banc | premier plan de construction après un redémarrage | dans HEAD |
| 5. Première sauvegarde automatique | 137, 170 et 150 ms en ligne, sans joueur | 10 min après chaque démarrage | dans HEAD |
| 6. Anticheat : formes d'une base jamais vue | 70 à 250 ms (estimation, 1 024 formes par tick) | arrivée près d'une base | dans HEAD : 2 ms par tick |
| 7. Quêtes : tous les joueurs écrits au même tick | 150 fichiers toutes les 30 s ; un joueur qui part attendait la file (jusqu'à 1 s, estimation) | en continu | dans HEAD |
| 8. Tutoriel : attente du disque pour chaque nouveau | 10 à 30 ms (estimation) | 50 à 60 nouveaux à l'ouverture | dans HEAD |
| 9. Tronçons réécrits pour rien | écritures de tronçons : **3,43 ms par tick au banc (12,5 %)**, dont une part inutile pas encore mesurée au banc ; allonge les ticks déjà chargés, ne fait pas seul un gel | en continu, surtout arrivées et tutoriel | **à appliquer** |
| 10. Murs invisibles du tutoriel : 3 000 blocs par tick | +10 à 30 ms pendant 6 ticks par nouvelle parcelle (estimation) | chaque nouveau joueur | **à appliquer** |
| 11. Contrôle du suivi des entités au même tick que la sauvegarde automatique | environ 10 ms de plus (un relevé sur 11) sur un tick de 112 ms au banc | toutes les 10 min | **à appliquer** |
| 12. Connexion d'un joueur | 132 et 150 ms en ligne | chaque connexion ; 60 en 2 min = une toutes les 2 s | en partie |
| 13. Fiche du joueur écrite tout de suite (vente, quête, recycleur, casino, hôtel des ventes) | 10 à 20 ms par clic (estimation) | en continu | question |
| 14. Pauses de la mémoire | 100 à 891 ms en ligne, serveur vide (41 pauses en 53 h) | hébergeur | hors de notre code |

Côté joueur (images par seconde), rien ici : ces correctifs sont tous sur le serveur.

## 4. Défauts trouvés

| Gravité | Où | Ce qui se passe | Corrigé |
|---|---|---|---|
| IMPORTANT | `armes/…/TaczVerreBalleMixin.java:39` et TaCZ `BlockRayTrace` | la balle demande un bloc avec `getBlockState` : si le tronçon n'est pas lu, le serveur s'arrête et attend le disque | patch `armes_balle_sans_lecture_disque` |
| IMPORTANT | Minecraft `ChunkSerializer.read`, Mohist `ChunkHolder.updateFutures` | tout tronçon lu, puis tout tronçon quitté, est marqué « à réécrire » même intact | patch `noyau_troncons_intacts` |
| PETIT | `SuiviParTroncon.java:750` | contrôle complet toutes les 60 s, tombé pile sur le tick de la sauvegarde (12 000 = 10 × 1 200) | patch `noyau_verification_hors_sauvegarde` |
| PETIT | `bases/…/PlotsTuto.java`, `BLOCS_PAR_TICK` | 17 000 blocs barrière posés en 6 ticks par nouvelle parcelle | patch `bases_tuto_murs_etales` |
| PETIT | `ListesCommandes.java:14`, `NoyauConfig.java`, `heraliz_noyau-server.toml` | texte faux de ma part : la liste pèse un tiers d'une connexion (21 et 33 % vus en ligne), pas la moitié | patch `noyau_liste_commandes_texte` |
| IMPORTANT | `StructureIntegrity.java:103`, `StructureService.java:663` (syncFaces) | base entière vérifiée en un tick | oui, dans HEAD (2 patchs) |
| IMPORTANT | `PlayerList.sendPlayerPermissionLevel` | liste des commandes refaite pour rien | oui, dans HEAD |
| IMPORTANT | `InventaireTuto.java:595` | `sync` du disque sur le fil du serveur | oui, dans HEAD |
| IMPORTANT | `Donnees.java:163` (quêtes) | tout écrit au même tick | oui, dans HEAD |
| PETIT | `StructuresCrac.java`, `ZonesConstruction.java:96`, `Prechauffage.java` | premiers calculs en plein jeu | oui, dans HEAD (3 patchs) |
| PETIT | `Moteur.java:209` (quêtes) | une quête rendue avec des objets = 4 écritures attendues en un clic (40 à 60 ms, estimation) | non : ordre voulu contre la copie d'objets |
| PETIT | `WipeServeur.java:444` | relit `wipe.dat` à chaque connexion | non (petit fichier) |
| PETIT | `SauvegardesEtalees.java:83` | à la sauvegarde (toutes les 10 min), tous les joueurs avec un menu ouvert sont écrits au même tick : 50 à 200 ms pour 10 à 20 menus (estimation) | non : voulu contre la copie d'objets |

### Les écritures du monde du tutoriel (question du coordinateur)

Constat du banc : 588 tronçons écrits toutes les 10 s pour 7 joueurs (84 par joueur), 436 pour 5 joueurs (87 par joueur).

**Écarté, avec preuve :** aucun mod tiers, aucun plugin et aucune de nos sources ne marque un tronçon (tous les jars relus, appels
et champ compris) ; ModernFix (sa logique recopiée dans un serveur local : 0 écriture en 45 s au calme) ; les voisins qui
chargent (0) ; Bukkit ; pluie, tics aléatoires, créatures. « 1 919 chargés » veut dire 1 919 **chargements** en 300 s, pas
1 919 tronçons présents (il y en avait 5 696).

**Cause trouvée (au moins une partie) :** à chaque pas de 16 blocs, la rangée de tronçons qu'un joueur laisse derrière lui n'est
plus « complète », et **Mohist la marque toujours « à réécrire »** (`ChunkHolder.updateFutures`, au cas où de l'eau ou une
pousse y serait en attente). Un joueur qui va et vient dans ses 64 blocs marque sans fin les mêmes tronçons. Rien ne se charge ni
ne se décharge : c'est pour ça que les compteurs ne montraient rien.
Essai local, un joueur (81 tickets) qui va et vient sur un seul axe, un pas toutes les 2,5 s : **13 à 39 écritures par 10 s, toutes de cette cause**.
**Avec le correctif, même essai : 0 écriture en 60 s.** À la lecture : 485 écritures au lieu de 2 981. Deux blocs changés pendant
l'essai étaient toujours là après un redémarrage.
Le banc en montre 84 par joueur : les bots vont sur les deux axes, arrivent et repartent, et appellent des frappes aériennes
(6 tickets « airstrike » dans le tutoriel, impossible pour un vrai nouveau). **La part exacte de chaque cause au banc n'est pas
prouvée** : la refaire tourner avec le correctif le dira.
Donc : pas seulement un effet du banc, un vrai nouveau joueur le provoque aussi, mais moins fort.

**Prudence voulue dans le patch :** un tronçon qui contient un coffre, une machine ou une pièce de base (tout « bloc-entité »), ou
qui a de l'eau ou une pousse en attente, garde exactement le comportement de Mohist. Aujourd'hui, la réécriture systématique
cache peut-être un bloc qui oublierait de se dire changé : je n'ai pas voulu le découvrir le jour de l'ouverture.

**Ne plus écrire le tutoriel au fil de l'eau : je le déconseille.** La liste des parcelles retient « murs posés » ; après un
plantage, une parcelle pourrait rester sans murs pour toujours. Avec le correctif, il n'y a presque plus rien à écrire.

### Les 491 ms de `verreQuiCasse`

**Oui, une balle peut charger un tronçon en attendant.** `level.getBlockState(pos)` attend la fin de la lecture. TaCZ fait le même
appel juste après : sans notre mixin, l'attente serait la même. Au banc, c'est arrivé 5 fois, toujours pendant la chauffe (des
bots qui tirent à peine posés) ; jamais dans les 61 rapports du serveur en ligne. En vrai : un tir juste après `/rtp` ou une
arrivée, ou une balle de sniper qui sort de la zone chargée. Avec le patch, la balle continue comme dans l'air et ne charge plus rien.

### Autres chemins après un changement de monde

Aucun autre trouvé qui lise un tronçon de l'ancien monde. Les téléportations sans préchargement restent dans le même monde, à
quelques blocs (`SortieSalles`, `Ejection`, `ZoneManager`, `CabineServeur`, `SortieSure`), dans une arène déjà chargée (`Pose`,
`PodiumSalle`, `Spectateurs`, `BordureArenes`) ou sont réservées au staff (`ArmoiresStaff`, `CommandesMoteur`). Relevé fait
fichier par fichier, sans suivre chaque appel de `Pose`.

## 5. Pas logique ou à améliorer

- L'étape de la lumière marque encore une fois chaque tronçon complet relu (485 écritures sur 2 981 dans l'essai). À faire après
  l'ouverture : plus délicat.
- À la connexion, la liste des commandes pourrait être partagée entre joueurs de mêmes droits (idée).
- TaCZ refait un texte pour chaque bloc traversé par chaque balle (nom du bloc comparé à une liste) : mémoire gaspillée en
  combat. Idée : garder la réponse par bloc.
- Les machines, coffres et zombies des vagues ont été relus moins en détail (section 8, « pas vérifié »).

## 6. À nettoyer

- Le mixin des vitres porte maintenant deux rôles (vitres et tronçon pas lu) : à renommer un jour, pas maintenant.
- Rien d'autre : je n'ai rien changé dans le dépôt.

## 7. À décider par le propriétaire

1. **Rien d'urgent pour l'ouverture.** Les cinq patchs restants ne changent rien de visible.
2. Plus tard : accepter que la fiche d'un joueur soit écrite une seconde après une vente plutôt que tout de suite ? Gain 10 à
   20 ms par clic (estimation), mais un plantage de la machine dans cette seconde peut perdre la vente. **Pas la veille de l'ouverture.**
3. L'hébergeur : pauses de 100 à 891 ms même serveur vide. Demander si la mémoire est rangée sur le disque ou le processeur partagé.

## 8. À tester en jeu

1. Construire une base 5 × 5 de deux étages, s'éloigner de 300 blocs, revenir en courant : pas de gel à l'arrivée.
2. `/rtp`, tirer tout de suite vers l'horizon avec un sniper : pas de gel ; la balle touche toujours murs, vitres et joueurs proches.
3. Poser un coffre rempli et trois murs, partir loin, **redémarrer le serveur**, revenir : tout est là (vérifie les tronçons intacts).
4. Verser de l'eau, partir loin aussitôt, revenir : l'eau a bien coulé.
5. Faire le tutoriel avec un compte neuf et marcher vers le bord dès l'arrivée : on reste dans la parcelle.
6. `/spawn` puis `/` et Tab : les commandes sont bien proposées. Changer un grade : la liste suit.
7. Attendre 10 min après un redémarrage : pas d'à-coup.

### Banc précis pour les 3 pires

À faire deux fois, avec et sans les réglages (`[perf]` de `heraliz_noyau-server.toml`), 100 puis 150 bots, 300 s :
1. **Base dans la vue** (aucun banc ne le fait aujourd'hui) : poser avec `BancApi` 6 bases d'environ 1 800 blocs, dont 3 tournées ;
   faire passer un groupe de 5 bots à 300 blocs puis au pied de chaque base. Regarder le pire tick dans les 2 s de l'arrivée.
   Objectif : moins de 60 ms.
2. **Arrivée et tir** : 20 bots envoyés ensemble par la borne, qui tirent dès le premier tick. Objectif : aucun blocage avec
   `BlockRayTrace`.
3. **Écritures** : le scénario « téléportations » du 23/12, tel quel. Lire le tableau « écrits (disque) » et
   « tronçons intacts pas réécrits » dans `/diag etat`. Objectif : écritures au moins divisées par deux dans `crac:tuto`,
   et la ligne `processUnloads` nettement sous 3,4 ms.

### Prouvé bon

- Coffres de ClashWar (fil à part), comptes, clans (journal d'une ligne), sauvegardes étalées, `data/` et `level.dat` en fond,
  déchargements bornés, arrivées préchargées, pose d'une pièce (0,06 à 0,5 ms, 2 à 5 ms au pire), réveil du nouveau joueur gardé chargé.
- Attentes trouvées dans le code (`HdvServeur`, `Recharges`, `CollectionCamos`, `Coffres`, `ClanStore`…) : arrêt du serveur,
  remise à zéro ou opérations rares.
- **Panne de DNS** : KauriVPN interroge son site sur ses 2 fils à part (seule une lecture de sa base locale reste sur le fil du
  serveur) ; AuthMe lit sa base pendant la pré-connexion, sur un fil à part. Aucune requête réseau sur le fil du serveur dans nos mods.
- `RechercheRecycleurs` n'attend que ce qui est fini ; `MessageSyncBackpacks` attend sur le jeu du joueur.
- Serveur vide : 0,6 à 0,8 ms par tick.

### Pas vérifié

- Rien en jeu, rien à 150 vrais joueurs, aucun banc relancé avec les patchs.
- Zombies (vagues, chemins), rotation du loot, véhicules et mort d'un joueur chargé : relus en partie, pas mesurés à part.
- LiteBans quand sa base de données ne répond pas : son code est brouillé, fil utilisé pas confirmé.
- Les 5 patchs restants compilent (0 erreur) et s'appliquent ensemble, dans n'importe quel ordre. Le vrai passage des mixins dans
  Mohist n'a pas été essayé : regarder « tronçons intacts pas réécrits » dans `/diag etat`, il doit monter.
- Mémoire : les listes par joueur jamais vidées n'ont pas été toutes cherchées ; le rapport du 26/11 ne permet pas de conclure.
