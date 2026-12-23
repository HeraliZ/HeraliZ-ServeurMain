# 3e passage : bases façon Rust, récolte, clans (23/12)

**Je n'ai rien testé en jeu.** J'ai relu toutes les corrections du jour de `modules/bases`, `modules/recolte` et `modules/clans`
(2 544 lignes) avec le code qu'elles appellent, puis je les ai jouées sur un **vrai serveur Mohist complet** (tous nos jars, WorldGuard,
réglages du dépôt), coupé du réseau, avec de faux joueurs **non op, en survie, sans écran**. Chaque geste passe par le vrai chemin du serveur.
La version en ligne et la nouvelle ont été comparées. Ce que VOIT un joueur (aperçu, dessin, sons) n'a pas été vu.

**En une phrase : rien de bloquant, rien d'important.** Aucun correctif à appliquer.

## 1. Défauts

| n° | Gravité | Où | Ce qui casse, avec la preuve | Correctif |
|---|---|---|---|---|
| 1 | PETIT, déjà en ligne | `ClaimManager.java:216` (`foreignBuildingIn`) | **Ruine en plusieurs morceaux.** L'armoire a sauté, les 24 h sont passées, puis la pièce qui reliait la base disparaît : chaque morceau garde le nom de l'ancien clan et bloque l'armoire posée sur l'autre. Vu sur le vrai serveur : base de 5 pièces en 3 morceaux, un autre clan est refusé (« Un bâtiment d'un autre groupe est dans cette zone »), alors que le jeu a annoncé que « n'importe qui pourra la prendre ». Il doit attendre l'usure ou casser le reste. | Aucun : même règle dans la version en ligne, cas rare. À revoir après l'ouverture. |
| 2 | PETIT, déjà en ligne | `CoffreBlock.getStateForPlacement` | **Malle de chantier (2 blocs de large)** : si la case à sa droite est prise par un mur, le clic ne fait rien et ne dit rien. Même réponse avec la version en ligne. | Aucun |
| 3 | PETIT, déjà en ligne | `ClaimBlockLogique.java:69` | **C4 en main, clic sur l'armoire ennemie** : le jeu répond « Ce claim n'est pas à ton groupe » et rien ne part. Il faut s'accroupir ou lancer de plus loin (comme pour un coffre, déjà dit dans `b1`). Seule la porte a été corrigée aujourd'hui. | Aucun : à dire aux joueurs |

## 2. Joué sur le vrai serveur (nouvelle version)

| Parcours | Résultat |
|---|---|
| Clan neuf : fondation, armoire, 9 fondations, murs, porte, planchers posés par un membre, bois puis pierre, dégâts, réparation, démolition, stock, armoire ramassée au marteau puis reposée, clan dissous, base reprise par un autre clan | Tout passe. Armoire rendue une fois, avec ses 30 planches. L'ennemi est refusé partout ; le joueur sans clan n'ouvre pas la porte et ne pose pas d'armoire. |
| Raid : C4 cliqué à la main sur la porte, puis C4 déjà collés sur un mur et sur l'armoire | Un clic, un C4. Porte et mur détruits, raid lancé, armoire détruite, base gardée 24 h : l'ennemi ne peut ni poser son armoire, ni construire, ni démolir ; le clan repose la sienne et retrouve tout. |
| Base coupée en deux (dégâts d'explosion envoyés directement à la fondation), puis rejointe | Reste un seul bâtiment ; on construit et on démolit des deux côtés ; la fondation reposée recolle tout ; coupée une 2e fois, armoire détruite : toujours entière. |
| Carte fermée par WorldGuard (construire interdit partout ; ouvrir, utiliser et se battre permis) | Le clan construit, pose et ouvre ses coffres, le C4 part. L'ennemi : seaux, briquet, TNT, sable, coffre, lit, casse : tout refusé. Rien ne se casse ni ne se pose sur la carte. |
| Armoire cassée en tapant le haut, à la main | Une seule armoire au sol, ses 20 planches une seule fois, base intacte. |
| Coffres (malle, caisse en métal) : 8 places, 4 sens | Tous posés (sauf le point 2 ci-dessus). Ouverts et ramassés à 5 places ; aux 3 autres mon faux joueur était derrière le mur, donc refusé (« pas de vue »), ce qui est la règle. |
| Base abandonnée de 276 pièces, usure par lots, un joueur construit et améliore au milieu | Partie en 14 ticks, jamais une pièce fantôme ; le reste effacé d'un coup, propre. |
| **Bases bâties par la version en ligne, relues par la nouvelle** (33 pièces de toutes les matières, base coupée, fondation seule, ruine de 128 pièces) | Identiques : 0 changée, 0 perdue, 0 en trop, au démarrage puis après une minute d'usure. |
| 81 essais automatiques de CRac | 51 réussis avec la nouvelle, 52 avec celle en ligne. Les 29 échecs communs sont les mêmes dans les deux versions (textes attendus en anglais, réglages). Le seul en plus suppose que toutes les cases sont vérifiées en 2 ticks ; elles le sont maintenant à raison de 2 ms par tick, donc un peu plus tard. |
| **Plantage, puis redémarrage** : 88 pièces sur 276 viennent de tomber ; essai 1, seul le monde est écrit sur le disque ; essai 2, seule la mémoire des bases | Les deux fois : 188 pièces au redémarrage, celles qui restaient, aucune pièce fantôme, l'usure reprend. |
| **Remise à zéro de demain** (la partie bases de `/wipe reouverture`) : deux bases avec armoire dont une coupée, une malle, une fondation seule, deux ruines | 351 pièces et 2 zones effacées en 0,24 s, rien au sol, aucune pièce fantôme ; le clan refait aussitôt sa base au même endroit. |

## 3. Relu et bon

**Bases**
- **Règle neuve des bases coupées** (`StructureService.split`) : une base qui a son armoire, ou qui est gardée 24 h, ne se découpe plus. Le C4 sur la
  fondation sous l'armoire suit la même règle : la garde de 24 h est écrite avant le découpage.
- **Bases déjà coupées en ligne** : elles restent deux bâtiments (la fondation du milieu est refusée : « Relierait deux bâtiments »). Pas de perte ; la
  remise à zéro de l'ouverture les efface.
- **Première fondation d'un autre dans la zone** : ne bloque plus l'armoire ; seul un membre qui a le droit de construire peut la démolir. Hors de
  toute zone, personne ne reçoit ce droit. Une base d'au moins 2 pièces bloque toujours.
- **Portes** : pas de code dans CRac, seulement les droits du clan. Une recrue ne construit pas tant qu'elle n'est pas promue (voulu).
- **Vérification des murs, 2 ms par tick** : une case qui attend garde ses pièces ; un tronçon déchargé est remis en file à son retour.
- **Usure** : une pièce réparée ou améliorée entre deux lots reste ; serveur arrêté au milieu : elle garde 1 PV et part à la passe suivante.
- **Vitre et barreaux, armoire à la main** : refusés en combat et en raid.
- **`/base effacer`, `/wipe`** : la nouvelle garde « jamais la base d'un autre clan » ne gêne pas `/wipe serveur`, qui balaie tout.
- **WorldGuard** : ce que CRac lève ne vaut que pour ses objets et ses bases, jamais avant la connexion AuthMe.
- **Clics de pose** : un seul clic d'avance, pour la pose seulement ; marteau et ramassage gardent leur limite.
- **Horloges** : raid, garde de 24 h et déplacement du cœur en heure absolue, usure sur sa propre horloge, Purge en heure de Paris (coupée).
  Rien ne dépend du fuseau du serveur.
- **Côté joueur (lu, pas vu)** : aperçu de la première armoire, solidité d'une seule base, durée du message du marteau, fissures de l'armoire,
  échelle vue de loin, clic sur un mur à porte ou à fenêtre qui laisse manger et se soigner.

**Clans et récolte**
- Sauvegarde du seul clan changé : chaque endroit qui change un clan le marque. Tags du staff réservés ; un clan qui en a déjà un le garde.
- Staff caché : invitation et paiement répondent comme pour un absent ; la liste des accès de la base ne le montre plus.
- Remplacement d'une quête : même facteur d'argent qu'au tirage.
- Arbres et gisements : la boîte suit la forme vue ; rien ne repousse à moins de 2 tronçons d'une base.

**Onglet Entretien en verre (`9f897776`)** : mêmes cases et mêmes numéros que le menu, onglets, comptes et phrases tiennent en français, anglais et
russe (largeurs calculées avec les vraies polices : 163 sur 196 pour les onglets russes). Le dernier onglet cliqué gagne ; un menu fermé pendant
la réponse du serveur ne plante pas ; ce qui a été retiré n'est plus cité nulle part. Lu seulement, à voir en jeu.

## 4. Incertain

- L'affichage : je n'ai vu aucun écran.
- La région WorldGuard du vrai serveur n'est pas dans le dépôt : si elle interdit aussi d'ouvrir ou d'utiliser, ce cas n'a pas été joué.
- Les 24 h de garde d'une base ont été simulées (heure avancée dans la mémoire), et aucun essai n'a été fait avec beaucoup de joueurs à la fois.
- Ne pas remettre le message de refus de WorldGuard (`deny-message`) : il s'affiche aussi quand la pose réussit (revu ici, déjà dit dans `b12`).

## 5. À tester en jeu (joueur non op, en survie)

1. Clan neuf : armoire en main, l'aperçu dit pourquoi elle ne se pose pas ; puis fondations, murs, porte, coffre, marteau.
2. C4 en main, clic sur une porte ennemie sans s'accroupir : un seul C4 part, il colle à la porte, la porte saute.
3. Couper sa base en deux au C4, attendre la fin du raid, reposer la fondation du milieu : la base se recolle.
4. Casser son armoire en visant le haut, main vide : fissures visibles sur le meuble, une seule armoire au sol.
5. Onglet Entretien : déposer et reprendre des planches, Maj + clic, aller sur Accès puis revenir, en français et en russe.
6. Arriver près d'une grosse base juste après un redémarrage : pas de gel, murs entiers.
7. Construire vite (20 clics d'affilée) : aucune pièce refusée à tort.
