# Audit d'avant ouverture (23/12) · b9 : survie (à terre, exécutions) et ClashWar

Relu en entier : `modules/survie`, `modules/clashwar`, `serveur/heraliz_clashwar`, `serveur/defaultconfigs/reanimation-server.toml`.

**Rien n'a été testé en jeu et la vraie fabrication (GitHub) reste à faire.** Vérifié ici : compilation d'essai avec le vrai
Mohist 916 (aucune erreur dans les fichiers modifiés), 93 000 tournois simulés hors du jeu avec le vrai code du tableau (2 à 32
équipes, aucune anomalie), traductions, liens entre mods, et les mesures du vrai serveur du 19/11 au 23/12.

**En bref** : 1 défaut bloquant (plantage du serveur, un joueur pouvait le provoquer exprès), 2 importants et 5 petits
**corrigés**. 1 important reste à faire **avant le wipe**, dans un autre module (Quêtes, une ligne). Et une vraie question de jeu : contre
une arme automatique, « à terre » ne dure presque jamais (question 1).

## Avant le wipe d'ouverture

1. **Exécutions débloquées pendant la bêta** : `/wipe reouverture` efface camos et emotes à vie, mais oublie les exécutions
   (« finishers »). Votre consigne du 05/11 était « tout repart à 0, contenu à vie compris ». Il faut ajouter
   `"reanimation_executions"` à la liste `MARQUES_REOUVERTURE` (`modules/pnj/.../quetes/serveur/Commandes.java:498`) et mettre
   en ligne **avant** de lancer le wipe : après, on ne saura plus qui avait quoi.
2. **Mur du ClashWar au spawn** : il gardait en grand le champion de la bêta, un clan dissous. Corrigé : il part avec le wipe. Si un
   ClashWar a été joué depuis le dernier démarrage, un redémarrage après le wipe vide aussi son tableau.
3. Le numéro d'édition continue (« ClashWar #7 » par exemple). Pour repartir à #1 : serveur arrêté, effacer
   `heraliz_clashwar/clashwar_etat.json`.

## 1. Comment ça marche

### Survie : à terre, relever, achever
- Un joueur dont la vie tombe à zéro ne meurt pas tout de suite : il tombe **à terre** avec 4 cœurs et 30 secondes.
- Balle, zombie, chute, noyade, feu, explosion, froid, radiation, train, hélicoptère : à terre d'abord. Vide, `/kill`, `/suicide` et
  déconnexion en combat : mort directe. La faim ne tue jamais (le serveur est en difficulté facile).
- À terre, il rampe très lentement, ne tire pas, n'a presque plus de commandes. L'écran devient gris (voulu), un bandeau donne le
  temps qui reste, on entend son cœur.
- **Relever** : Maj + clic droit pendant 6 s. Le chrono s'arrête pendant ce temps. Le joueur repart avec 3 cœurs, ralenti 8 s. Un
  coup reçu par l'un des deux annule.
- **Fouiller** : clic droit. **Achever** : un tir ou un coup, ou une exécution (touche I maintenue, à 3 blocs).
- **Abandonner** : touche Retour arrière maintenue 2,5 s.
- **Seul** : 30 s au plus, ou 2,5 s en abandonnant. C'est clair et court. Un zombie achève bien un joueur à terre.
- Au volant, il est sorti du véhicule ; un écran ouvert se ferme.
- Vraie mort : un seul corps avec toutes ses affaires, une seule mort comptée. L'écran de mort propose « Au camp » (toujours) ou « À la
  base » (s'il en a une et si le délai de `/home` est fini).
- **Exécution** : une scène de 6 s. Avant la 3e seconde un coup reçu l'arrête ; ensuite, seule la mort du bourreau l'arrête. Elle ne
  part que si un coup normal ferait mal (PvP, zone protégée) et jamais à travers un mur.
- Se déconnecter à terre = mourir. Si c'est le serveur qui s'arrête, le joueur revient à terre avec son temps restant.
- Réglages : `reanimation-server.toml` (30 s, 4 cœurs, 6 s pour relever, liste des exécutions gratuites). Exécutions débloquées :
  gardées avec le joueur, même après sa mort.

### ClashWar : le tournoi des clans
- Un admin tape `/clashwar lancer 2v2 10` (format, minutes). Tout le monde est prévenu, avec rappels à 5 min et 1 min.
- Au spawn, un membre du clan qui en a le droit inscrit des équipes de joueurs connectés (`/clashwar`). Quitter le spawn ou le jeu
  retire son équipe. Moins de 2 équipes : annulé.
- À la clôture, les affaires de chacun sont mises de côté **sur le disque**, vérifiées, puis seulement retirées de l'inventaire.
- Salle d'attente, choix de la classe, puis matchs en 3 manches gagnantes : 10 s de choix, 10 s de préparation, 4 min de combat, puis la
  zone se resserre. Un match dure 35 min au pire, 5 à 12 le plus souvent (estimé). 20 s de pause entre les tours.
- Un éliminé peut regarder (`/clashwar regarder`) ou partir (`/clashwar quitter`) et retrouve ses affaires.
- À la fin : podium, primes, retour au spawn après 20 s, affaires rendues **une seule fois**, jamais à un joueur mort.

| Équipes | Tours | Matchs | Particularité |
|---|---|---|---|
| 2 | 1 | 1 | finale directe |
| 3 | 2 | 2 | une équipe passe la demi-finale sans jouer ; la 3e place est donnée sans match |
| 4 | 2 | 4 | deux demi-finales, puis finale et 3e place en même temps |
| 8 | 3 | 8 | quarts, demies, finale et 3e place |

- **Un clan part ou se déconnecte** : forfait, l'autre équipe avance. **Un admin annule** : tout le monde rentre au spawn avec ses
  affaires, les absents à leur prochaine connexion. **Redémarrage ou plantage** : le tournoi est perdu, les affaires sont rendues à la
  connexion.
- Primes : 5 000 / 2 000 / 1 000 / 750 hérals à la banque du clan et une clé d'événement par gagnant, à partir de **3 clans différents**.
  Points de saison (×2) à partir de **4 clans**.
- Fichiers, à la racine du serveur, dans `heraliz_clashwar/` : `clashwar.json` (réglages), `coffres/` (affaires en attente),
  `clashwar_etat.json`, `clashwar_classement.json`, `cartes_retouchees/`.
- Staff : `cloturer`, `annuler`, `mur`, `coffre etat`, `coffre rendre <joueur>`, `carte poser|sauver|quitter`, `/recharger clashwar`.

## 2. Liens avec les autres mods

| Lien | À quoi ça sert | Si l'autre manque ou plante |
|---|---|---|
| Survie → noyau | combat, style des écrans | obligatoire (le serveur refuse de démarrer sans lui) |
| Noyau, armes, voix, emotes, quêtes, boutique, extraction → survie | savoir qui est à terre | personne n'est jamais à terre |
| Survie → monde (corps) | un seul corps, avec les objets du bon moment | affaires au sol, comme dans Minecraft |
| Survie → clans | celui qui a mis à terre a le kill si la victime saigne ou abandonne | kill non compté |
| Caisses → survie | objet « Finisher » (clic droit = débloqué) | la caisse ne le propose plus, une ligne au journal |
| ClashWar → clans | équipes, droits, primes, saison | pas d'inscription possible |
| ClashWar → armes, équipement | armes et tenues prêtées | un objet inconnu est sauté, avec une ligne au journal |
| ClashWar → boutique | clés d'événement | gagnants sans clé, ligne au journal |
| Bases, monde, quêtes, clans, boutique → ClashWar | rien ne compte et rien n'est permis pendant un match | personne n'est en match |
| Événements → ClashWar | pas de largage pendant un tournoi | largages comme d'habitude |
| Quêtes (`/wipe`) → ClashWar | vider dépôts, classement et champion | ligne au journal, le reste du wipe continue |

Joueur **non op** dans une région protégée par WorldGuard : relever et fouiller marchent (vérifié dans le code de WorldGuard), achever
aussi si le combat y est permis ; `/clashwar` marche au spawn et est refusé sur la carte avec un message clair.

## 3. Ce que ça coûte

**Serveur, sans personne à terre et sans tournoi : rien de mesurable.** Mesuré aujourd'hui sur le vrai serveur : le monde des arènes a
0 morceau de terrain chargé et 0 entité, 0,01 ms par tick (sur 50 disponibles). Les deux mods n'apparaissent même pas dans la liste.

| Moment | Coût |
|---|---|
| Un joueur à terre | quelques comparaisons par tick, un petit paquet par changement |
| Un joueur se connecte | 8 à 25 ms la première fois après un démarrage (mesuré), presque rien ensuite ; quelques Ko envoyés |
| Cartes déjà posées | environ 18 Mo de mémoire au plus (estimé), aucun temps |
| Pose d'une carte de match | 6 ms par tick au plus, pendant les inscriptions |
| Affaires mises de côté ou rendues | 4 joueurs ou 6 ms par tick au plus |
| Clôture des inscriptions | 43 à 158 ms, une fois (mesuré à 2 joueurs) |
| Arrivée en salle et retour au spawn | **0,8 à 1,7 s de gel pour tous** en novembre (mesuré) ; corrigé aujourd'hui dans le noyau 1.1.14 : à vérifier en jeu |
| `/clashwar carte sauver` (staff) | **0,8 à 1,4 s de gel pour tous** à chaque fois (mesuré le 25/11), voir tableau 4 |

**Joueur (images par seconde), quand personne n'est à terre** : chaque affichage sort dès sa première ligne. Restent un petit calcul par
image pour la traînée des couteaux et une vérification par joueur visible et par tick : trop peu pour être mesuré.
- Sur 22 362 lignes côté joueur, environ 28 fichiers sont les scènes d'exécution : utiles, une par exécution, elles ne tournent que
  pendant une scène (6 000 particules au plus). Le code mort (environ 700 lignes) et deux scènes jamais proposées (845 lignes) ne coûtent rien
  en jeu (partie 6).
- Mur du ClashWar : une seule image de 2 048 × 1 024, redessinée seulement quand le tableau change, visible à 96 blocs.
- Reste à gagner : presque rien. Le seul vrai gel qui dépend de mes modules est `/clashwar carte sauver`.

## 4. Défauts trouvés

| Gravité | Où | Ce qui se passe | État |
|---|---|---|---|
| **BLOQUANT** | `survie/.../core/ServerEventsServeur.java:129` | Inventaire plein, caisse ouverte, un objet tenu à la souris, et le joueur tombe à terre : Minecraft jette l'objet, le mod le remet, Minecraft le rejette… sans fin. **Le serveur plante**, ou le joueur meurt sans corps et perd tout. Facile à provoquer exprès | **corrigé** : l'objet tombe à ses pieds |
| **IMPORTANT** (triche) | `clashwar/.../coffre/Coffres.java:1539` | Se déconnecter en plein match puis revenir : le joueur était remis dans l'arène, visible, sans arme et intouchable. Il arrêtait les balles, voyait les ennemis, puis rejouait à la manche suivante | **corrigé** : il attend en salle la fin du match (règle du 25/10), puis joue le suivant |
| **IMPORTANT** (visible) | `clashwar/.../client/HudMatchCw.java:306` | Haut du panneau de fin de match : « clashwar.tour.demi · BO5 » au lieu de « Demi-finales · BO5 » | **corrigé** |
| **IMPORTANT** (avant le wipe) | `pnj/.../serveur/Commandes.java:498` | Les exécutions débloquées survivent à `/wipe reouverture` | **à faire** (hors de ma partie, une ligne) |
| PETIT | `clashwar/.../tournoi/CwClassement.java:96` | Le champion de la bêta restait sur le mur du spawn après le wipe | corrigé |
| PETIT | `survie/.../core/DownedManagerServeur.java:777` | Quand le serveur plantait, les joueurs à terre étaient tués (même défaut que dans le noyau 1.1.14) | corrigé |
| PETIT | `clashwar/.../tournoi/MatchCw.java:740` | À 3 équipes, le perdant de la demi-finale lisait « Prochain match : 3e place », qui ne se joue pas | corrigé |
| PETIT | `clashwar/.../tournoi/CwConfig.java:39` | Si `clashwar.json` était perdu ou illisible, le ClashWar se relançait tout seul le mercredi et le dimanche | corrigé : jamais tout seul |
| PETIT | `clashwar/.../tournoi/CwCommandes.java:143` | `/clashwar lancer 10` ouvrait à tous un format non choisi, sans prévenir | corrigé : « Format inconnu », rien n'est ouvert |
| PETIT | `clashwar/.../moteur/EditionCartes.java:126-149` | `/clashwar carte sauver` fige tout le serveur environ 1 s (lecture, compression, relecture sur le fil principal) | non : staff seulement, à passer en fond après l'ouverture |
| PETIT | `noyau/.../combat/CombatService.java:372` | Joueur à terre **et** en combat qui tape une commande : le refus s'écrit là où l'écran « à terre » le cache, il ne voit rien | non (hors de ma partie) : `boolean aTerre = ATerre.aTerreReanimation(p);` suffit |
| PETIT | `reanimation-server.toml:50` | Le texte dit qu'on peut vendre une exécution d'arme (karambit, m9…) en la retirant de la liste : faux, celles des armes marchent toujours | non : aucun effet aujourd'hui |
| PETIT (très rare) | `clashwar/.../tournoi/Recompenses.java:80` | Un gagnant déconnecté juste avant le podium reçoit sa clé plus tard, même si le wipe est passé entre-temps | non |

Cherché et **non trouvé** : mort double, joueur bloqué à terre ou immortel, objets copiés ou perdus par le dépôt du ClashWar, exécution à
travers un mur, bourreau intouchable, conflit avec l'anticheat, équipe sans adversaire.

**Ce qui change pour un joueur honnête** : celui dont la connexion coupe en plein match attend maintenant la fin du match au lieu de revenir
à la manche suivante. C'était la règle écrite, mais elle n'était pas appliquée (question 2).

## 5. Pas logique ou à améliorer

- **« À terre » ne dure presque jamais contre une arme** (calculé avec vos 118 armes, victime sans armure). Il n'y a aucune protection en
  tombant, donc si le tireur garde la détente :

  | Arme | Temps à terre avant la vraie mort |
  |---|---|
  | Fusil d'assaut, mitraillette, mitrailleuse | 2 balles de plus, soit **0,15 s** (0,25 s avec une armure moyenne) |
  | Pistolet | 0,2 s |
  | Fusil à pompe de près | aucun : pour 9 sur 11, la 2e décharge met à terre **et** tue. La 1re ne tue pas : votre « pas de one tap » est respecté |
  | Précision, à la tête sans casque | 7 sur 13 tuent d'une seule balle, les 6 autres mettent seulement à terre |

  Cause : chaque balle frappe en deux fois (partie normale, puis perforante) ; la première met à terre, la seconde peut tuer dans le même
  instant. Relever un ami ou faire une exécution demande donc que le tireur s'arrête à temps (question 1).
- **Kill perdu** : un joueur mis à terre par un autre, puis fini par un zombie, le feu ou une chute, ne rapporte rien à personne
  (`clans/.../server/ClanEvents.java:296`). S'il saigne ou abandonne, le kill est bien compté (question 3).
- **2 clans seulement** : pas de prime, et les joueurs ne l'apprennent qu'à la fin. À dire à la fermeture des inscriptions.
- **Finale** : les finalistes attendent la fin du match pour la 3e place avant le podium. Normal, mais long si ce match va au bout.
- **Taille des clans** : 4 places au niveau 1. Un 4v4 demande donc tout le clan connecté. Commencer par **2v2 ou 3v3**.
- **Nouveau joueur** : à terre, il lit qu'un allié peut le relever et quelle touche maintenir pour abandonner. Viser un joueur à terre
  affiche « Réanimer, Fouiller, Exécuter » avec les touches et le temps qui reste. Rien à ajouter.
- Réglages relus un par un : tous logiques pour 150 joueurs, aucun changé. 30 s à terre et 6 s pour relever sont de bonnes valeurs.

## 6. À nettoyer (après l'ouverture, aucun effet en jeu)

Preuve : aucune citation ailleurs dans le dépôt, réflexion et fichiers de données compris.
- **Survie, fichiers entiers** : `client/kit/HzField.java`, `client/kit/HzScroll.java`, `commun/pont/Usine.java`, `UsineEntite.java`,
  `UsineBlocEntite.java` (549 lignes).
- **Survie, deux scènes finies jamais proposées** : `LamesFantomes.java`, `Pantin.java` (845 lignes) et leurs musiques (174 Ko). Voir
  question 4.
- **Survie, petites méthodes** : `ExecutionScreen.outline`, `SceneFx.watchedBy`, `Script.partPoint`, `ScriptFx.rip`, `Spectacle.rollOver`,
  `Knife.sceneDirToPart`, `Keys.linear`, `HzButton.setBounds`, `DownedManagerServeur.kneelSpot`, `Downed.isReviving`, environ 17 dans
  `kit/Ui`. **Garder** `Downed.isActing` (lu par le mod des armes).
- **ClashWar** : classe `moteur/client/Silhouettes.java` (117 lignes) ; `CwHud.basToasts`, `CwClient.recueMs`, `MatchsNet.versProches`,
  `Equipe.ranimer`, `Equipement.matchDe`, `Kits.deClasse`, `Partie.equipesEnVie`, `Pose.rotationAnnexe`, `ArenesService.eteindreFeux`,
  `Coffres.niveauExiste`, `Compat.poserCurio`, `Tacz.presente`, `ChoixService.forcerFactice`, `Format.deTaille`, `Tableau.rencontreDe`.
- **ClashWar, restes** : affichage des anciens duels (`HudMoteur`), outils du banc (`Tournoi.facticesBanc`, `Tournoi.resultatSimule`),
  4 textes (`clashwar.cmd.simulation`, `.avance`, `.avance_fini`, `.direct`), son `moteur_invitation`, points `bombe_*` et `site_*`.

## 7. À décider par le propriétaire

1. **Une seconde de protection en tombant à terre ?** La fin de la rafale ne tuerait plus ; il faudrait tirer de nouveau pour achever.
   Conseil : oui. C'est ce qui fait vivre la réanimation et les exécutions gagnées dans les caisses. Risque : le combat change pour tous (un
   clan relève plus souvent les siens) ; à essayer à deux avant. Petit changement (`ServerEventsServeur`), pas fait sans votre accord.
2. **Un joueur dont la connexion coupe en plein match : attendre la fin du match (aujourd'hui), ou revenir à la manche suivante ?** Conseil :
   garder. Risque : une équipe de 2 joue à 1 jusqu'à la fin du match.
3. **Joueur mis à terre par un autre puis fini par un zombie : à qui le kill ?** Conseil : à celui qui l'a mis à terre. Risque : presque
   aucun, c'est déjà la règle quand il saigne.
4. **Deux exécutions au couteau sont finies mais jamais proposées (« Lames fantômes », « Pantin ») : les donner ou les retirer ?** Conseil :
   ne rien faire avant l'ouverture, puis les mettre dans une caisse. Il faudra d'abord vous montrer les scènes.
5. **Wipe : effacer aussi les exécutions débloquées, comme les camos et emotes ?** Conseil : oui (c'était votre consigne). Risque : une
   exécution promise à un acheteur sera à redonner avec `/reanimation execution unlock <joueur> <nom>`.

## 8. À tester en jeu (avec un compte **non op** quand c'est possible)

1. **Le plantage corrigé** : inventaire plein, caisse ouverte, un objet tenu à la souris, se faire mettre à terre par un zombie. Le
   serveur tient, l'objet est aux pieds, l'écran « à terre » s'affiche ; laisser finir : le corps contient tout.
2. **Relever** : un ami non op relève un joueur à terre dans une zone protégée. Le chrono s'arrête, il repart avec 3 cœurs.
3. **Seul** : à terre, attendre 30 s ; recommencer avec Retour arrière 2,5 s. Un seul corps à chaque fois.
4. **Déconnexion à terre** : le joueur revient mort, son corps est là. Puis redémarrer le serveur pendant qu'il est à terre : il revient à
   terre.
5. **ClashWar 2v2 avec 2 ou 3 clans** : un joueur quitte en plein match et revient. Il attend en salle, joue le match suivant, retrouve ses
   affaires une seule fois. Le panneau de fin dit « Demi-finales · BO5 ». Aucun gel à l'arrivée ni au retour.
6. **`/clashwar annuler` en plein match**, puis une autre fois un redémarrage : tout le monde retrouve affaires et place.
7. **`/clashwar lancer 10`** : « Format inconnu », rien ne s'ouvre. `/clashwar lancer 2v2 10` : s'ouvre.
8. **Après le wipe** : mur du ClashWar et classement vides ; touche `=` d'un joueur normal : seulement les exécutions gratuites.

## Fichiers modifiés

Numéros de version **non changés** : à augmenter pour `survie` (1.16.15, serveur seulement) et `clashwar` (1.4.2, serveur et joueur).

- `modules/survie/.../core/ServerEventsServeur.java` : objet jeté en tombant à terre, plus de boucle sans fin.
- `modules/survie/.../core/DownedManagerServeur.java` : un plantage du serveur ne tue plus les joueurs à terre.
- `modules/clashwar/.../moteur/coffre/Coffres.java` : joueur revenu en plein match laissé en salle d'attente.
- `modules/clashwar/.../tournoi/client/HudMatchCw.java` : nom du tour traduit dans le panneau de fin.
- `modules/clashwar/.../tournoi/MatchCw.java` : bon texte pour le perdant de la demi-finale à 3 équipes.
- `modules/clashwar/.../tournoi/CwConfig.java` : jamais de lancement automatique par défaut.
- `modules/clashwar/.../tournoi/CwCommandes.java` : format inconnu refusé.
- `modules/clashwar/.../tournoi/CwClassement.java` : le wipe efface aussi le dernier champion.
- `modules/clashwar/.../lang/fr_fr.json`, `en_us.json`, `ru_ru.json` : texte « Format inconnu ».

**Pas vérifié** : rien en jeu ; les cartes d'arènes que vous avez retouchées sur le serveur (je n'ai que celles du dépôt) ; un tournoi à
plus de 2 vrais joueurs ; le numéro d'édition et le champion actuels du serveur ; `outils/verifier.py`, qui demande les mods fabriqués.
