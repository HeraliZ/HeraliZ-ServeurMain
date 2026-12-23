# b11 : Noyau, interface, launcher, fabrication (23/12/2026)

Relu en entier : `modules/noyau` (19 400 lignes), `modules/interface` (8 000 lignes) et `heraliz_noyau-server.toml`. En lecture
seule : launcher, site (comptes et pack), tâches GitHub, outils, gradle. **Rien n'a été compilé ni testé en jeu ici.** Ce que
a8, v8, a9 et v9 avaient déjà trouvé (corrigé ou refusé par le propriétaire) n'est pas répété.

**En bref** : aucun défaut bloquant dans le code. Un choix peut par contre bloquer l'ouverture : chaque nouveau compte doit être
accepté à la main par le staff (question 1). Quatre défauts importants : un plantage tuait les joueurs en combat (corrigé) et les
joueurs à terre (corrigé par b9), `/spawn` expliquait n'importe quoi (corrigé), `/event` ne répond rien aux joueurs (à corriger).

## 1. Comment ça marche

### 1.1 Noyau (`heraliz_noyau`, serveur et joueurs)

Le socle commun : presque tous nos mods s'appuient dessus. Le joueur ne le « voit » qu'à travers ses règles.

- **Combat** : toucher un joueur ou être touché = « en combat » 15 s. Pendant ce temps, presque aucune commande, et quitter le jeu
  tue le personnage (son équipement reste sur le corps). Pas au spawn, pas en ClashWar, pas en créatif, pas quand c'est le serveur
  qui s'arrête ou, depuis aujourd'hui, qui plante.
- **Sur la carte** : seules les commandes de la liste `[carte] commandes_permises` passent ; les autres se font au spawn.
- **À terre** : pas de tir, presque pas de commandes (l'état vient du mod Réanimation).
- **Portes et clics** : une porte s'ouvre au clic droit même arme en main. Un objet de mod qui n'agit pas sur les blocs (arme,
  soin, nourriture) est jugé par WorldGuard comme une main vide ; sinon un joueur normal ne pouvait ni manger ni ouvrir une porte
  en visant un bloc.
- **Survie** : faim presque trois fois plus lente (0,35), un cœur rendu toutes les 10 s si la faim est à 18 ou plus et 10 s après le
  dernier dégât, pas entendus à 24 blocs, pas de succès Minecraft.
- **Messages** : les bandeaux à droite et la barre d'action de tous nos mods, dans le même style.
- **Staff** : `/combat`, `/recharger` (relit les réglages sans couper), `/redemarrage <minutes>` (compte à rebours, sauvegarde, puis les
  jeux reviennent seuls), `/diag` (qui ralentit le serveur, rapports de blocage automatiques).
- **Écritures en fond** : clans, quêtes, bases, loot... donnent leurs fichiers à un fil à part. L'arrêt attend qu'il ait fini.
- **Où c'est gardé** : presque rien. Le tag de combat dans le fichier du joueur, les rapports dans le dossier `diag/`.
- **Réglages qui comptent** (`serveur/defaultconfigs/heraliz_noyau-server.toml`) : `tag_secondes`, `mort_deconnexion`, les deux listes de
  commandes, `faim_facteur`, `regen_*`, `[perf]` (tout allumé), `tics_aleatoires`, `[redemarrage] code_sortie`.

**Les allègements de Minecraft, relus un par un.** Un allègement qui ne s'applique pas laisse Minecraft normal, sans plantage.

| Allègement | Ce qui change | Ce que j'ai cherché à casser | Verdict |
|---|---|---|---|
| Entités envoyées aux joueurs | recherche par morceau de carte au lieu de tout comparer | entité figée ou invisible, véhicule, changement de monde | bon |
| Travail des morceaux de carte étalé sur 20 ticks | 1 morceau sur 20 par tick, avec les mêmes chances | pluie, foudre, blocs qui changent | bon ; sous la pluie, le coût normal revient |
| Chargement, déchargement, tickets | 50 déchargements au plus par tick, tickets retirés à l'heure | morceau jamais déchargé, déchargé sans sauvegarde | bon |
| Sauvegardes étalées (monde, joueurs, entités, `level.dat`) | un peu à chaque tick, en fond | sauvegarde sautée, arrêt au milieu | bon ; à l'arrêt tout est écrit |
| Mondes sans point de départ chargé (spawn, tuto, arènes) | 2 200 morceaux par monde en moins | téléportation dans un monde vide | bon ; la 1.1.14 enlève le gel de 1 à 2 s |
| Paquets partagés | un paquet fabriqué une fois pour tous | joueur qui reçoit le paquet d'un autre | bon |
| Monstres (joueurs proches, mélange, comptage) | mêmes règles, moins de calculs | zombies absents, trop nombreux | bon |
| Plantes, feu, gel, neige au sol coupés | choix de jeu (`tics_aleatoires = 0`, `gel_eau`, `neige_au_sol`) | récolte, arbres | voulu : la repousse vient du mod Récolte |

Aucun réglage par défaut ne m'a paru trop agressif.

**Ce qu'on perd à l'arrêt**

| Cas | Perdu |
|---|---|
| `/redemarrage`, `/stop`, bouton Stop | rien |
| Plantage de Minecraft (erreur) | rien de connu : Mohist sauve tout ; personne n'est tué (corrigé) |
| Bouton « Kill », manque de mémoire, blocage de plus de 60 s | inventaires, positions et carte : 10 min au plus ; clans, points, profils, coffre du clan : 1 min au plus |

Dans le dernier cas seulement, un objet déposé dans un coffre de clan juste avant peut exister deux fois (déjà connu, section 42).

### 1.2 Interface (`heraliz_interface` et `dayzhotbar`, joueurs seulement)

- **Écran titre** : JOUER (tout droit sur `play.heraliz.fr`, avec joueurs en ligne et ping), OPTIONS, QUITTER, trois drapeaux de langue.
- **Échap** : informations, Discord, boutique (au spawn seulement), options, joueurs, langue, sprint, qualité graphique, déconnexion,
  et la carte du joueur (clan, hérals, ping, extractions ouvertes). L'écran Informations liste 13 commandes et 6 règles.
- **En jeu** : barre d'objets façon DayZ avec la couleur de rareté, regard libre (Alt gauche), on marche avec l'inventaire, un coffre
  ou la carte ouverts. Vue extérieure, F3+B, contour des blocs et packs de textures des joueurs bloqués.
- **Qualité graphique** : trois profils. Performance (par défaut) : distance 6, peu de particules, ni ombres ni nuages, lumière
  « carrée ». Équilibré : distance 8, lumière douce, nuages. Qualité : distance 8, ombres, toutes les particules.
- **Premier lancement** : les touches et réglages HeraliZ sont posés une seule fois ; ce que le joueur change ensuite est gardé.
- **Après `/redemarrage`** : l'écran attend et reconnecte seul, pendant 10 min.
- **Où c'est gardé** : sur le PC du joueur (`options.txt`, `config/heraliz_interface*`, `config/dayzhotbar-client.toml`). Rien au serveur.
- Un écran HeraliZ qui plante laisse la place à celui de Minecraft : le joueur n'est jamais coincé.

### 1.3 Launcher et site

- L'installeur, le pack et le compte viennent **d'une seule machine, celle du site**. Minecraft vient de Mojang, Java 17 d'Adoptium.
  GitHub ne sert pas aux joueurs (aucune limite de GitHub à craindre).
- **Parcours d'un nouveau** : compte sur le site, Discord lié, **attente de la validation du staff**, installeur (Windows affiche son écran
  bleu « éditeur inconnu », le site montre quoi cliquer), connexion, téléchargement, titre du jeu.
- **À télécharger** : environ 423 Mo de pack (3 800 petits fichiers) et 600 à 700 Mo de Minecraft. Une coupure ne fait pas tout
  recommencer : on reclique JOUER, les fichiers finis sont gardés. Pas de droits administrateur, Java installé tout seul.
- **Mémoire du jeu** : 6 Go si le PC a 12 Go ou plus, 5 Go dès 8 Go, sinon 4 Go. Un PC « 8 Go » annonce 7,9 : il reçoit 4 Go.
- **Sécurité** : pack signé, vieux pack refusé, jeton de jeu de 6 h donné par le site, surveillance légère toutes les 10 à 20 s.
- **Site coupé** : ceux qui jouent continuent. Personne ne peut lancer le jeu, et après 6 h de jeu une déconnexion oblige à relancer
  par le launcher. Discord coupé : le dernier état connu sert, seuls les comptes jamais vérifiés sont bloqués.

### 1.4 Fabrication et mise en ligne

Un envoi sur `main` : fabrication sans secret, vrai démarrage du serveur sur une machine de GitHub (il doit arriver à « Done »),
contrôles, envoi au Ptero, puis pack signé envoyé au site. Un échec arrête tout avant l'envoi. Si seule la dernière étape (le pack)
échoue, la relancer aussitôt : le serveur a déjà les nouveaux mods, les joueurs gardent les anciens et sont refusés. Les réglages faits
à la main sur le Ptero (`defaultconfigs`, `serverconfig`, `bukkit.yml`, `spigot.yml`) sont remplacés à chaque fois ; `server.properties`
jamais.

## 2. Liens avec les autres mods

| Qui | Se sert de | Si l'autre manque ou plante |
|---|---|---|
| Armes, bases, boutique, clans, ClashWar, équipement, événements, loot, monde, quêtes, survie | noyau (combat, à terre, écritures, bandeaux) | obligatoire : le serveur refuse de démarrer sans lui |
| Noyau : « à terre » | Réanimation | personne n'est jamais à terre |
| Noyau : « en match » | ClashWar | personne n'est en match |
| Noyau : portes | bases, bunker (ils ajoutent les leurs) | seules les portes de Minecraft |
| Noyau : clic et commandes | WorldGuard, AuthMe, plugins (événements Bukkit) | la correction du clic s'éteint, une ligne au journal |
| Interface : barre, Échap | loot (couleurs), clans, hérals, extraction, TaCZ | la ligne ou la couleur manque, le reste marche |
| Interface : reconnexion | message de `/redemarrage` du noyau | écran « déconnecté » normal |
| Anticheat | noyau (à terre), launcher (jeton, liste des mods) | sans jeton valable, le joueur n'entre pas |
| Launcher | site, puis Discord | voir 1.3 |

Un lien vers un mod absent ne fait rien, sans erreur. Une erreur au démarrage du noyau, elle, empêche le serveur de démarrer : le vrai
démarrage fait sur GitHub avant chaque envoi le verrait.

## 3. Ce que ça coûte

**Serveur** (mesures des audits précédents et du banc ; objectif : 30 ms par tick en moyenne)

| Poste | Avant | Maintenant |
|---|---|---|
| Suivi des entités, 100 puis 150 joueurs | 14,6 puis 77,4 ms par tick | recherche par morceau : ne grimpe plus au carré |
| Travail des morceaux de carte, 100 joueurs | 7,8 ms par tick | environ un vingtième, **sauf sous la pluie** |
| Déchargements, 100 joueurs | 8,1 ms par tick | limités à 50 par tick |
| Visibilité des joueurs pour les plugins, 150 joueurs | 18,5 ms par tick | presque rien |
| Mort et réapparition (liste des commandes) | 35 à 60 ms à chaque fois | presque rien |
| Changement de monde (1.1.14) | gel de 0,8 à 2,5 s | plus de gel (à voir en jeu) |

- Règles du combat, portes, clics, bandeaux : seulement quand il se passe quelque chose, presque rien à chaque tick.
- Aucun appel réseau bloquant dans le noyau : les pannes de nom de domaine du Ptero ne peuvent pas figer le jeu par lui.
- Réseau : 35 à 50 Mbit/s en moyenne pour 150 joueurs, plus 5 à 15 pour la voix, sur 200 garantis.

**Images par seconde** (lecture du code, pas mesuré ici) : la barre d'objets est peinte une fois puis réutilisée, les textes sont gardés
d'une image à l'autre, le flou ne tourne que menu ouvert et se coupe seul s'il échoue. Je ne vois rien à gagner de visible.

**Téléchargements le jour J** : 150 joueurs font environ 63 Go. À fond, il faut 9 min à 1 Gbit/s, 34 min à 250 Mbit/s, 1 h 25 à 100 Mbit/s.
Chaque launcher ouvre 15 téléchargements à la fois, soit 2 250 connexions, alors que le site garde les réglages d'usine de son serveur
web (de mémoire : 768 connexions par processus, 5 pages PHP à la fois). C'est le point le plus fragile du jour J.

## 4. Défauts trouvés

| Gravité | Où | Scénario | État |
|---|---|---|---|
| IMPORTANT | `noyau/.../combat/CombatService.java:192` | Le serveur plante : Minecraft déconnecte tout le monde sans dire « je m'arrête », le noyau croyait à une fuite et tuait tous les joueurs en combat | **corrigé** (parti dans la 1.1.14) |
| IMPORTANT | `survie/.../DownedManagerServeur.java:775` | Même chose pour les joueurs à terre | corrigé par b9 (vu dans le dossier) |
| IMPORTANT | `evenements/.../serveur/Commandes.java:78` | `/event` tapé par un joueur : **aucune réponse**. Elle passe par `sendSuccess`, que le monde cache (`sendCommandFeedback = false`) ; un op la voit, donc jamais remarqué. C'est la seule commande de joueur dans ce cas (40 vérifiées) | **à corriger**, une ligne : `if (s.getEntity() instanceof ServerPlayer p) p.sendSystemMessage(c); else s.sendSuccess(() -> c, false);` |
| IMPORTANT | `NoyauConfig.java:34`, `heraliz_noyau-server.toml:19`, `informations_defaut.json` | Sur la carte, `/spawn` disait « seulement au spawn », et tapé au spawn « seulement depuis ta base » ; l'écran Informations promettait un retour depuis la base, interdit depuis le 23/10. Un op ne voit rien de tout ça | **corrigé** : la bonne réponse (« une extraction ») s'affiche, ligne fausse retirée |
| PETIT | `interface/.../Reconnexion.java` | Après `/redemarrage`, 150 jeux revenaient dans la même seconde | **corrigé** (étalé sur 20 s) |
| PETIT | `informations_defaut.json` | Ligne `/home` coupée par « ... » et dépassée depuis `/sethome` | **corrigé** (fr, en, ru) |
| PETIT, vu par tous les nouveaux | premier lancement | Avant notre titre, l'écran « Accessibilité » de Minecraft (narrateur). Jamais vu en essai : nos outils le coupent (`client_essai.py:75`) | question 3, correction prête |
| PETIT | `noyau/.../diag/profil/Origines.java:98` | `/diag profil` rangeait le mod Récolte dans « mods des autres auteurs » (seul module oublié de la liste) | **corrigé** |
| PETIT | `bunker/.../BarricadeRegistry.java:33` | La barricade se fabrique (18 planches, 18 clous, 3 cordes) mais WorldGuard refuse très probablement sa pose à tout joueur non op | question 4 |
| PETIT | `serveur.yml:615` | Les 8 plugins (30 Mo) sont réécrits **sur place** pendant que le serveur tourne : une partie de plugin utilisée à cet instant reste cassée jusqu'au redémarrage. `/mods` n'a pas ce problème | à changer (envoi par `mirror`) |
| PETIT | `serveur.yml:657` | La case « redémarrer » coupe tout le monde sans prévenir (rien n'est perdu) ; si l'arrêt dépasse 5 min, l'ordre de démarrage part trop tôt | question 9 |
| PETIT | launcher | Erreurs de réseau ou de disque plein affichées en anglais brut ; un téléchargement figé ne s'arrête pas seul (relancer le launcher) | après l'ouverture |
| PETIT | `plugins/KauriVPN/config.yml` | Joueur derrière un VPN expulsé avec « Proxies are not allowed on our server », sans savoir quoi faire. Service du plugin en panne : le joueur entre, rien ne se bloque | texte à traduire |
| PETIT | `clans/.../AvionEntity.java:106` | Traînée de l'avion jamais visible au-delà de 32 blocs | b6 |

**Un joueur honnête puni à tort ?** Coupure d'internet : le serveur ne s'en rend compte qu'après 15 à 30 s, le combat est alors souvent
fini. Expulsion (staff ou anticheat) et jeu planté pendant les 15 s : mort (question 5).

## 5. Pas logique ou à améliorer

- Une commande inconnue sur la carte (`/hub`, `/shop`) répond « seulement au spawn », ce qui est faux.
- `/voix` (qui ouvre seulement les réglages du micro) et `/herals` sont refusées sur la carte, alors que `/money` passe (question 12).
- Texte de CRac tapé au spawn : « /spawn ne marche que depuis ta base » ; plus juste : « tu es déjà au spawn » (b1).
- Le règlement affiché en jeu porte encore « Règlement provisoire » ; launcher et site disent encore « bêta » (question 7).
- `AVANT_OUVERTURE.md` essai 35 : `/event liste` n'existe pas, c'est `/event` ; `COMMANDES.md:26` : `/spawn` faux aussi.
- Le launcher conseille « 5 Go » sur un PC de 8 Go alors qu'il en donne 4 : c'est 4 le bon chiffre.
- Aucun jeu de joueur n'est lancé avant une mise en ligne : un mod qui empêche le jeu de s'ouvrir passerait tous les contrôles. La
  tâche « Vrai jeu automatique » d'aujourd'hui sait le voir, mais elle ne se lance pas sur `main` (question 10).

## 6. À nettoyer (après l'ouverture)

| Quoi | Preuve |
|---|---|
| « Lettres nettes » : `PolicesDensite.java`, `nettete/mixin/` (3 classes), `heraliz_interface_net.mixins.json`, 2 lignes du `build.gradle` (500 lignes) | refusé par le propriétaire, jamais chargé (absent du manifeste). Garder `TexteNetMixin` et `PolicesNettes`, utiles |
| `noyau/client/kit/HzArea.java` (164 lignes) | utilisé nulle part |
| `outils/apercu_caisse.py`, `barricade_modele.py`, `icones_sans_contour.py`, `textures_raccord.py` | cités nulle part |
| `outils/verif_dependants.py` | remplacé par le contrôle de `construire.py` |
| Rappels `/spawn` du tuto (`tuto.spawn`, `tuto.rappel_spawn`, `Accueil.java`) | plus appelés depuis le 20/10 (b7) |
| `CLAUDE.md` : modules `recolte` et `capture` absents du tableau ; renvois à « section 8 » dans launcher, `serveur.yml`, `site.yml` | cette section n'existe plus |
| `COMMANDES_INVENTAIRE.md` en retard de 3 sous-commandes | relancer `python outils/commandes.py` |

## 7. À décider par le propriétaire

1. **Comptes validés à la main le 24/12 ?** Aujourd'hui oui (`site/vm/theme.sh:23`). Conseil : automatique (`VALIDATION=auto`, puis tâche « Site
   HeraliZ »), ou deux personnes sur Discord toute la soirée. Risque sinon : des dizaines de joueurs bloqués dès la première heure.
2. **Préparer le site au rush ?** Conseil : oui, plus de connexions pour le serveur web et PHP, et inviter les joueurs à installer et télécharger
   **la veille**. Demander aussi à l'hébergeur le débit de la machine. Risque : téléchargements en erreur le soir J.
3. **Retirer l'écran « Accessibilité » du premier lancement ?** Conseil : oui (3 lignes prêtes, non appliquées car visible).
4. **Barricade en bois** : la permettre avec une limite et une durée, ou la retirer de la table et des caisses ? Conseil : la retirer pour
   l'ouverture. Permise telle quelle, elle se pose partout, sans limite, et ne disparaît jamais.
5. **Expulsé ou jeu planté en plein combat = mort ?** Conseil : garder (sinon c'est une porte de sortie), le staff rend si besoin.
6. **Profil Performance pour tous ?** Conseil : garder (jeu fluide d'abord). Possible en plus : lumière douce allumée (petit coût au chargement
   seulement), ou les trois profils proposés une fois au premier lancement.
7. **Enlever « bêta » et « Règlement provisoire » ?** Conseil : oui avant l'ouverture, ce ne sont que des textes.
8. **PC de 8 Go** : garder 4 Go et le dire dans l'annonce (« fermez navigateur et Discord ») ? Conseil : oui.
9. **Mise à jour pendant que des joueurs jouent** : prévenir dans le chat avant de la lancer ? Conseil : oui (« mise à jour vers telle heure,
   relancez ensuite le launcher ») ; plus tard, GitHub pourrait envoyer lui-même le compte à rebours.
10. **Lancer « Vrai jeu automatique » à la main avant chaque passage sur `main` ?** Conseil : oui, c'est le seul contrôle du jeu des joueurs.
11. **Supprimer le code des « lettres nettes » ?** Conseil : oui, après l'ouverture.
12. **Permettre `/voix` et `/herals` sur la carte ?** Conseil : oui pour `/voix` ; `/herals` au choix (payer un joueur depuis la carte).

## 8. À tester en jeu

1. `/redemarrage 1` : le serveur revient **seul** (cela dépend du réglage du panel), les jeux aussi en 2 à 3 min, pas tous à la même seconde.
2. PC jamais utilisé et compte neuf : temps du compte à l'arrivée en jeu, premier écran, langue française.
3. 5 à 10 personnes qui téléchargent en même temps : noter les Mo/s de chacun.
4. PC de 8 Go, 30 min avec Discord ouvert : pas de fermeture brutale.
5. **Compte non op** : `/event` (répond ?), `/spawn` sur la carte (parle d'extraction), manger et ouvrir une porte arme en main dans une zone
   protégée, poser une barricade.
6. Échap puis Informations, en français et en russe : aucune ligne coupée.
7. Se déconnecter en combat sur la carte = mort ; au spawn = vivant.
8. Pluie avec beaucoup de joueurs : `/diag etat` avant et pendant.

## Fichiers modifiés par b11, et limites

- Noyau : `combat/CombatService.java`, `NoyauConfig.java`, `diag/profil/Origines.java`, `serveur/defaultconfigs/heraliz_noyau-server.toml`.
  Interface : `client/Reconnexion.java`, `informations_defaut.json`. Versions à monter : noyau (après la 1.1.14) et interface.
- Pas vérifiable d'ici : régions WorldGuard du Ptero, réglages du panel, débit de la machine du site, comportement en jeu.
