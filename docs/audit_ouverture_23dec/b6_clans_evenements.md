# Audit d'avant ouverture (23/12) · b6 : clans, hérals, saison, territoires, événements

Relu : `modules/clans`, `modules/evenements` et leurs réglages (`heralisz_clans/`, `heralisz_clans-common.toml`,
`heralisz_economie-common.toml`, `heraliz_evenements/`).

**Rien n'a été testé en jeu et la vraie fabrication (GitHub) reste à faire.** Vérifié ici : relecture du code, compilation
d'essai de la partie serveur des clans (aucune erreur nouvelle), traductions, liens entre mods, listes synchronisées (0 erreur).

**En bref** : aucun défaut bloquant, aucune perte ni copie d'objets ou de hérals trouvée. 3 défauts importants et 9 petits
corrigés ; 8 petits et une idée laissés (tableau 4). Le plus gênant pour demain : l'exemple de `/saison fin` disait « 25/12/2026 ».

## Le jour de l'ouverture, dans l'ordre

1. `/territoire liste` : chaque zone doit montrer la place de son drapeau. Un « - » = pas de drapeau = personne ne peut la
   capturer (dans le dépôt, les 14 zones n'ont pas de drapeau : ils ne sont que sur le serveur). `/territoire drapeau <zone>`
   en pose un là où vous êtes.
2. Remise à zéro complète, par la même personne : `/wipe reouverture`, puis `/wipe reouverture confirmer <code>` (1 min), puis
   `/wipe reouverture valider <code>` (30 s) ; 10 s de compte à rebours, `/wipe reouverture annuler` l'arrête. Pour ma partie :
   tous les clans dissous (banque et coffre compris, même ceux du staff), hérals à 0 sauf Fondateurs et Admins, saison archivée et
   nouvelle saison à 0, meilleurs tueurs et profils vidés.
   Seulement les points : `/saison reset` puis `/saison reset confirmer` (30 s).
3. `/saison fin 24/01/2027 20:00` (heure de Paris) si vous voulez une date. Plus personne ne fonde ni ne rejoint un clan les 7
   derniers jours (dès le 17/01 à 20 h). Sans date, la saison continue jusqu'à un `/saison reset`.
4. Le numéro affiché sera celui de la bêta + 1 (« Saison 2 »...). Pour repartir à « Saison 1 » : serveur arrêté, effacer
   `heralisz_clans/saison_etat.json` et le dossier `heralisz_clans/saisons/` (en garder une copie si la bêta avait des prix), puis
   démarrer.
5. Une fois du monde sur la carte : `/event lancer largage avec_points` pour ouvrir avec un largage qui compte.

Dates écrites en dur dans le code : il n'y en a plus. Heures : quêtes de clan 6 h, plafonds du jour à minuit, planning : tout est
en heure de Paris même si le serveur est en UTC.

## 1. Comment ça marche

### Clans (touche K, `/clan`)
- Fonder coûte 1 750 hérals. Tag de 2 à 5 lettres ou chiffres, nom de 3 à 24 caractères, uniques sans compter les majuscules.
- 4 places au départ, 5 au niveau 2, 6 au 5, 7 au 10, 8 au 15. Quatre grades : Chef, Haut gradé, Membre, Recrue ; le chef règle
  les droits par grade et par joueur. Par défaut le Haut gradé peut tout sauf changer nom et tag (donc aussi vider la banque).
- Invitations : 10 par 5 min et par joueur, 50 par clan, pas de nouvelle invitation 10 min après un refus. Partir ou être exclu :
  12 h d'attente avant un autre clan. Un chef seul dissout, un chef accompagné doit d'abord passer la direction.
- Le clan gagne de l'XP (quêtes, zombies, joueurs tués, zones, dons d'objets de valeur), 45 niveaux. Les niveaux donnent des
  points pour l'arbre (Base, Téléportation, Revenu, Ravitaillement, Loot, Territoires), payé par la banque du clan.
- Quêtes de clan : 3 par jour (6 h) et 2 par semaine (lundi 6 h). Celles de la semaine données le 24/12 finissent lundi 28/12.
- Banque et coffre communs : une opération à la fois, l'argent est retiré d'un côté avant d'être ajouté de l'autre, tout est
  écrit sur le disque aussitôt. Coffre ouvert à deux : une seule vraie liste d'objets, pas de copie possible trouvée.
- Enregistré dans `heralisz_clans/` à la racine du serveur, hors du monde : un journal ligne par ligne protège d'un plantage.

### Saison (le but du serveur)
- Trois classements : PVE, PVP, événements. Le général additionne les places dans les trois (le plus petit total gagne).
- **Un clan sans cœur posé dans sa base ne marque aucun point** : à dire aux joueurs le premier soir.
- PVE : zombie 0,01, conteneur 0,05 (T1) à 5 (T7), 1 000 hérals vendus = 1, fabrication 1 à 8, quête de Varga 2, le tout plafonné à
  50 points par joueur et par jour. Salles à carte 5 / 15 / 40 et quête de clan 5, hors plafond.
- PVP : +1 par joueur tué, -1 pour le clan du mort, 40 par jour et par clan. La même victime rapporte la moitié la 2e fois, puis rien,
  sur 6 h. Rien non plus si elle n'a ni arme ni protection « Peu commun » ou mieux, si elle est du même clan ou de la même adresse
  Internet. Capture : 4,8 (ville) à 12 points (site militaire), 40 par jour et par clan.
- Événements : largage 8, objets 2 à 12, ClashWar 200 / 120 / 80 / 40. Cœur pris : la victime perd 15 % de ses points, l'attaquant
  en gagne 10 %.
- Fin de saison : classement figé et archivé avec les membres de chaque clan ; les prix se donnent ensuite à la main.

### Territoires (14 zones)
- Au drapeau (10 blocs), 2 min suffisent, même à un seul joueur ; plus vite à plusieurs (1,5 fois au plus). Deux clans au drapeau :
  bloqué. Personne : la barre redescend. La progression survit à un redémarrage.
- La zone est ensuite protégée 2 h, puis redevient libre. À 1 h 30, une caisse de ravitaillement arrive, une seule fois. Des vagues
  de zombies viennent pendant la capture.
- Il faut un clan **niveau 5** et l'amélioration Territoires (1 zone, puis 2 au niveau 10). Clan dissous pendant une capture : tout est annulé.

### Hérals (`/herals`)
- Un compte par joueur (départ 0, 10 millions au plus). Payer un joueur : `/herals payer`, un paiement toutes les 2 s.
- Donner ou retirer (`/eco`) : op 4 connecté sur AuthMe, ou console ; chaque opération est notée dans `journal_admin.log`.
- Fichier des comptes illisible : rien n'est écrit par-dessus, l'économie se met en pause et les op sont prévenus.

### Événements
- **Largage** : toutes les 3 h 30, s'il y a au moins 4 joueurs en survie sur la carte et pas de ClashWar. Annonce avec la position 6 min
  avant, rappel à 3 min, avion, caisse. Le clan du premier qui ouvre prend les points (3 par jour). Trop peu de monde : aucune annonce,
  prochain essai 3 h 30 plus tard (votre choix). Lieu tiré hors des bases, de l'eau et des zones VIP, toujours sur la carte construite.
- **Hélicoptère** : 4 à 6 h après le précédent, au moins 10 joueurs sur la carte. Abattu : coffre T7, 2 conteneurs T6, boîte noire.
- **Boss** : mis de côté, jamais lancés ; leurs quêtes de clan sont retirées du tirage. **ClashWar** : lancé par un admin. **Purge** : arrêtée.

Première semaine, si le serveur redémarre le 24/12 à 18 h (décaler d'autant sinon ; les vraies heures : `/event`) :

| Jour | Largages (heure de Paris) |
|---|---|
| jeu. 24 | 18:30, 22:00 |
| ven. 25 | 01:30, 05:00, 08:30, 12:00, 15:30, 19:00, 22:30 |
| sam. 26 | 02:00, 05:30, 09:00, 12:30, 16:00, 19:30, 23:00 |
| dim. 27 | 02:30, 06:00, 09:30, 13:00, 16:30, 20:00, 23:30 |
| lun. 28 | 03:00, 06:30, 10:00, 13:30, 17:00, 20:30 (nouvelles quêtes de la semaine à 06:00) |
| mar. 29 | 00:00, 03:30, 07:00, 10:30, 14:00, 17:30, 21:00 |
| mer. 30 | 00:30, 04:00, 07:30, 11:00, 14:30, 18:00, 21:30 |

Hélicoptère : premier entre 18:30 et 19:00 s'il y a alors 10 joueurs sur la carte (sinon 4 à 6 h plus tard), puis 4 ou 5 par jour au hasard. Un largage et un hélicoptère peuvent tomber ensemble :
deux annonces, sans conflit. Environ 15 messages d'événement en 12 h : pas trop.

## 2. Liens avec les autres mods

| Lien | À quoi il sert | Si l'autre manque ou plante |
|---|---|---|
| Loot (et salles à carte), Quêtes, Bases, Événements, ClashWar → saison | donner les points | pas de points, une ligne au journal, le jeu continue |
| Clans → Bases (cœur) | un clan sans cœur ne marque rien | **aucun clan ne marque de points** (prudent) |
| Quêtes, Hôtel des ventes, Casino, Boutique → hérals | payer, vendre | « indisponible », l'objet n'est pas pris |
| Boutique (grades) → clans | tag dans le chat et la liste Tab, panneau du staff | pas de tag, boutons refusés |
| Clans → Boutique | staff caché, statut AuthMe | personne n'est vu comme caché ; création d'argent refusée |
| Clans → Loot | rareté des équipements, prix réglés pour la bêta | aucun kill ne rapporte de point (victime vue sans équipement), prix normaux |
| Clans → ClashWar | rien ne compte pendant un match | comme s'il n'y avait pas de match |
| Clans → LuckPerms, LiteBans | joueur muet : pas de chat de clan | personne n'est muet dans le chat de clan |
| Clans, Événements → Noyau ; Événements → Frappes aériennes | écriture en fond, bandeaux ; avion et caisse | obligatoires : le serveur ne démarre pas sans |
| Événements → Loot, Bases, Clans | coffre T7, éviter les bases, points | sans T7, sans points ; le reste marche |

Joueur non op, en survie : `/clan`, `/saison`, `/herals`, `/event`, `/profil` ne demandent aucun droit. Un événement qui plante est annulé
et noté, il n'arrête jamais le serveur. Drapeau, caisse et coffres d'événement s'ouvrent par le même chemin que les conteneurs de loot :
s'ils s'ouvrent pour un non op, eux aussi (à vérifier, essai 2).

## 3. Ce que ça coûte (estimé à la lecture, pas mesuré ; `/diag profil` donnera les vrais chiffres)

Serveur, avec 150 joueurs et 40 clans :
- zones : toutes les 0,5 s, 150 joueurs x 14 zones = 2 100 distances, bien moins de 0,1 ms ;
- membres (temps de jeu, distance) : une fois par seconde, 150 petits calculs ; quêtes et invitations : toutes les 20 s ;
- tags de clan : relus toutes les 2 s, seules les différences partent ;
- fiche du clan (quelques Ko) : 1 fois par seconde au plus par clan, à ses membres ; les statistiques toutes les 10 s et seulement à ceux
  dont l'écran est ouvert ;
- événements : une fois par seconde, presque rien hors événement. La recherche du lieu du largage se fait en fond ;
- disque : clans, comptes, saison, tueurs, profils au plus une fois par minute, à des secondes différentes, écrits en fond.
- **Gagné aujourd'hui** : une invitation, un départ ou un changement de réglage remettait TOUS les clans en texte à la minute ; maintenant
  seulement celui qui change. Utile demain, quand 30 clans se créent et s'invitent.

Joueur (FPS) :
- barre de zone : rien n'est créé à chaque image, textes refaits seulement quand la zone change ;
- icône de clan au-dessus des têtes : une recherche et 5 petits carrés par joueur visible ;
- cercle de capture : seulement à moins de 58 blocs, recalculé toutes les 10 s ; drapeau : modèle allégé au-delà de 48 blocs ;
- images, sons et polices du module : 0,8 Mo.

Reste à gagner : rien qui se verrait avant l'ouverture.

## 4. Défauts trouvés

Chemins : `S/` = `modules/clans/src/serveur/java/fr/heralisz/clans/` ; `E/` = `modules/clans/src/serveur/java/fr/heralisz/economie/`.

| Gravité | Où | Scénario | État |
|---|---|---|---|
| IMPORTANT | `S/saison/SaisonCommandes.java:139,158` | L'exemple de `/saison fin` était « 25/12/2026 20:00 ». Recopié le jour de l'ouverture : plus personne ne peut fonder ni rejoindre un clan (7 derniers jours), et la saison s'arrête le lendemain. | **Corrigé** : exemple = dans un mois ; avertissement si la date ferme les clans tout de suite |
| IMPORTANT (staff) | `S/server/Moderation.java:77` | Un op a tous les droits, donc aussi celui qui rend muet : le staff ne pouvait pas parler dans le chat de son clan. | **Corrigé** |
| IMPORTANT (staff) | `S/server/ClanCommands.java:81`, `S/server/ClanService.java:411`, `E/server/EconomieCommands.java:198` | `/clan inviter` puis Tab donnait à tous le nom du staff caché ; l'inviter ou le payer répondait comme s'il était là. | **Corrigé** : comme un joueur absent |
| PETIT | `S/server/ClanService.java:83,324,983` | N'importe qui pouvait prendre le tag `ADMIN`, `STAFF`, `MODO`, `GUIDE`... et afficher « [ADMIN] » devant son nom. | **Corrigé** : « déjà pris », sauf pour un op |
| PETIT | `S/server/ClanEvents.java:202,625` | Se reconnecter remettait à zéro les 10 min entre deux kills de la même victime (meilleurs tueurs, XP, quêtes du clan). | **Corrigé** |
| PETIT | `S/server/ClanService.java:262` et les autres endroits du même genre | Tous les clans réécrits au lieu d'un seul (section 3). | **Corrigé** |
| PETIT | `S/saison/Saison.java:745` | L'archive qui sert aux prix pouvait dater de 30 s (clan dissous ou renommé entre-temps). | **Corrigé** |
| PETIT | `S/saison/Saison.java:736` | Annonce de fin de saison avec la date à l'envers : « 2027-01-24 20:00:00 ». | **Corrigé** : 24/01/2027 20:00 |
| PETIT | `S/server/Quetes.java:353` | Une quête de clan remplacée payait 20 % de moins qu'une quête tirée normalement. | **Corrigé** |
| PETIT | `heralisz_clans/lang/*.json` l. 643-644 | Bannière : « niveau 2 » et « niveau 12 » alors que le jeu demande 3 et 25. | **Corrigé** (3 langues) |
| PETIT | `E/server/EconomieCommands.java:398` | `journal_admin.log` en heure UTC, une heure de décalage avec `/eco journal`. | **Corrigé** |
| PETIT | `S/ClansConfig.java:96`, `heralisz_clans-common.toml:69` | « Heure du serveur » alors que c'est l'heure de Paris ; « lundi 06:00 » de même. | **Corrigé** (commentaires) |
| PETIT | `S/territory/Territoires.java:594` et `ClanHud.java` | Au drapeau, un clan qui n'a pas le droit de capturer lit « vous comptez » et, dessous, « Capture verrouillée ». Tous les clans seront dans ce cas les premiers jours. | Laissé : texte visible, question 2 |
| PETIT | `modules/evenements/.../Largage.java:268` | Redémarrage pendant les 6 min d'annonce : la caisse annoncée ne vient jamais, la suivante est 3 h 30 plus tard. | Laissé : relancer à la main |
| PETIT | `S/server/ClanService.java:347` | À la fondation, 3 modèles de bannière tout prêts contiennent des formes du niveau 25, acceptées ; ensuite le jeu les refuse. | Laissé : question 5 |
| PETIT | `S/territory/Territoires.java:411` | Un joueur à terre près du drapeau continue de capturer ou de bloquer. | Laissé : question 4 |
| PETIT | `S/server/ClanStore.java:425` | Plantage juste entre deux écritures : un membre parti peut réapparaître dans son ancien clan. Très rare. | Laissé |
| PETIT | `S/server/ClanCommands.java:348` | Le staff ne peut ni renommer un clan (nom insultant) ni changer son chef (chef banni) : seulement le supprimer. | Laissé : question 6 |
| PETIT | écran Saison | Le plafond de 50 par jour n'est écrit que sur « Zombies » et les quêtes, alors que conteneurs, ventes et fabrication le partagent. | Laissé : texte visible |
| PETIT | fiche du clan (`Sync.java`) | Les membres d'un clan voient les hérals personnels des autres, alors que `/profil` les cache. | Laissé : question 7 |
| IDÉE | noms de clan | Lettres d'un autre alphabet acceptées : deux noms peuvent se ressembler. Le tag, lui, reste unique. | Laissé |

Regardé et bon : clan dissous pendant une capture, capture pendant un redémarrage, banque à deux, coffre à deux, exclusion coffre
ouvert, invitations en masse, plafonds du jour, staff en créatif et spectateurs exclus des points, objets d'événement infalsifiables.

## 5. Pas logique ou à améliorer

- **Aucune zone capturable les premiers jours.** Niveau 5 = 15 800 XP : au mieux 3 jours pour un clan très actif qui donne chaque jour
  des objets de valeur, 8 à 10 jours pour un clan normal. Les 14 drapeaux seront donc décoratifs à Noël.
- **Fonder un clan le premier soir** : 1 750 hérals, départ à 0, et la 8e quête de Varga en demande 1 000. À quatre, chacun donne sa
  part avec `/herals payer`... mais cette commande est refusée sur la carte (à dire aux joueurs : au spawn).
- **Points** : un clan de 8 peut faire 400 points de PVE par jour contre 40 en PVP. Sans gravité, car le général compte les places et non
  les points, mais un grand clan garde un avantage net en PVE.
- Règle « même adresse Internet = pas de point » : juste contre les doubles comptes, mais deux frères dans la même maison ne se
  rapportent rien. Et si l'hébergeur montrait la même adresse pour tous, **aucun** kill ne compterait (essai 3).

## 6. À nettoyer (rien d'urgent, rien d'effacé)

- 30 textes jamais utilisés dans les fichiers de langue des clans (`gui.niveau.*`, `gui.creation.*`, `gui.tuile.clashwar*`,
  `gui.hud.zone_de`...) : aucun code ne les cite.
- `ClientSolde.delta()`, `motif()` et `simuler()` : 0 appel. Image `textures/entity/zone_capture.png` : jamais citée.
- `JournalZone.java` : outil d'essai resté dans le jeu livré, éteint (un test par tick).
- Trois copies du même kit de dessin dans le module (`clans/.../kit/Ui`, `economie/.../kit/Ui`, `clansetbases/.../kit/Ui`, 1 190 lignes).
- Réglages sans effet tant que la protection de 2 h existe : `protection_min`, `duree_capture_s` et, dans `saison.json`, `prise_coef` et
  `tenue_min_minutes` (une zone n'est jamais prise à un clan). `pve.boss` ne sert pas sans les boss.
- Hors de ma partie : `docs/TESTS_EN_JEU_05NOV_wipe-reouverture.md` contient des pseudos de joueurs (règle 3) ; `ARCHITECTURE.md` donne
  encore `/saison fin 25/12/2026 20:00` en exemple ; `docs/AVANT_OUVERTURE.md` parle encore du tournoi du mercredi et du dimanche.

## 7. À décider par le propriétaire

1. **Captures dès l'ouverture ?** Rester au niveau 5 (votre choix du 31/10), ou descendre le temps des fêtes ? Conseil : garder, et
   l'annoncer. Risque si on baisse : les premiers clans formés prennent de l'avance.
2. **Texte au drapeau** quand la capture est verrouillée : écrire seulement « Capture verrouillée » ? Conseil : oui. Risque : aucun.
3. **`/herals payer` sur la carte ?** Aujourd'hui refusé. Conseil : garder (évite de payer sous la menace),
   et le dire aux joueurs.
4. **Joueur à terre au drapeau** : ne plus le compter ? Conseil : oui, après l'ouverture. Risque : change les combats de zone.
5. **Bannières rares à la fondation** : les laisser choisir, ou les refuser avant le niveau 25 ? Conseil : laisser, c'est la fête.
6. **Commandes staff « renommer un clan » et « changer le chef »** : les ajouter ? Conseil : oui, la première semaine. En attendant :
   `/clan admin supprimer <tag>`, ou `/clan admin perm <tag> <joueur> inviter autorise` pour débloquer un clan sans chef.
7. **Hérals des membres visibles dans le clan** : garder ? Conseil : garder (utile pour s'organiser), ou cacher comme `/profil`.
8. **Date de fin de la saison** : 24/01/2027 à 20 h, ou pas de date ? Conseil : une date, annoncée le premier jour.

## 8. À tester en jeu (avec un compte NON op)

1. Fonder un clan, inviter un ami, accepter, déposer à la banque, ouvrir le coffre à deux en même temps.
2. Aller à un drapeau : le bandeau s'affiche (« Capture verrouillée » au niveau 1). Ouvrir une caisse de largage sur la carte.
3. Deux joueurs de clans différents, avec cœur, équipés, depuis **deux connexions Internet différentes** : un kill doit écrire
   `[saison] +1 pvp` dans la console, pas « même adresse IP ».
4. Staff caché : un joueur tape `/clan inviter` puis Tab ; le nom caché n'apparaît pas. Taper son nom : « pas en ligne ».
5. Un op écrit dans le chat de son clan : le message passe.
6. Un joueur essaie le tag `ADMIN` : « Ce tag est déjà pris. »
7. `/saison fin` seul : l'exemple donne une date dans un mois.
8. `/event lancer largage avec_points` avec 4 joueurs : annonce, caisse, points au clan de celui qui ouvre.
