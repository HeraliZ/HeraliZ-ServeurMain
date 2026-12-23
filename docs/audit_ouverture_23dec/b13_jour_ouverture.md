# b13 : le jour de l'ouverture (réglages, réseau, pannes, mise en ligne)

Relecture en lecture seule du 23/12. **Rien n'a été testé en jeu ni sur le vrai Ptero** : les preuves viennent du code,
des vrais fichiers de réglages, des journaux publics de GitHub et d'essais faits à part. Le détail du site, du launcher
et du joueur sans droits est dans `b11` et `b12` ; je n'en répète que ce qui compte pour demain.

## Ce soir, dans l'ordre

1. **Sauvegarde** : panel du Ptero → « Backups » → créer une sauvegarde (il reste environ 33 Go de place).
2. **Comptes du site** : décider de la validation automatique (question 1). Sans elle, chaque nouveau attend un clic du staff.
3. **Mise en ligne** : fusionner la branche dans `main`, **annuler** tout de suite la tâche « Serveur HeraliZ » partie
   toute seule, puis la lancer à la main avec la case **« redemarrer »** (12 à 21 minutes en général).
4. Tâche « Journaux du serveur » : aucune erreur nouvelle.
5. Console du serveur : `/whitelist off` (elle était encore active aujourd'hui ; le réglage reste après un redémarrage).
6. Un compte **neuf, sans droits**, fait tout le chemin : site, Discord, launcher, `/register`, départ sur l'île.
7. Annoncer aux joueurs d'**installer et de créer leur compte dès ce soir** : demain, 150 installations en une heure
   représentent 63 à 90 Go à envoyer par la petite machine du site.

## 1. Comment ça marche

**Le chemin d'un nouveau** : compte sur le site → Discord lié et membre → validation du staff → launcher (423 Mo, plus
600 à 700 Mo de Minecraft) → jeton d'accès → whitelist → contrôle de l'anticheat → `/register`. Une seule étape bloquée et
il n'entre pas.

**Les portes, vérifiées une par une**
- Places : **160** dans le dépôt comme sur le Ptero (la note « 50 » de `outils/banc_charge.py:68` est périmée).
- Pas de délai entre deux connexions, anti-bot d'AuthMe coupé (votre choix), mots de passe calculés sur des fils à part :
  150 connexions ne bloquent pas le serveur de ce côté.
- Même box : 5 comptes et 5 joueurs au plus ; 6 mauvais mots de passe = 30 minutes d'attente.
- VPN détecté = refusé. Service de contrôle en panne ou quota dépassé = **il laisse entrer** (bon choix).

**Les réglages** sont de deux sortes, et c'est le piège de demain :
- fichiers `.json` (événements, casino, récolte, boutique) : modifiables en marche, puis `/recharger <nom>` ;
- fichiers `.toml` : **lus seulement au démarrage**, malgré ce que disent nos documents (défaut 4), sauf l'usure des armes et,
  dans la nouvelle version, l'anticheat (`/recharger anticheat`).

**Plantage** : le panel relance tout seul (deux plantages en moins d'une minute : il reste éteint). On perd au pire
10 minutes de monde et d'inventaire. Argent, ventes, échanges, clés et quêtes sont écrits tout de suite, l'objet étant
retiré **avant** l'argent : on perd plutôt que de copier. Restent possibles en double : lot de caisse en attente, objet
sorti d'un corps ou d'un coffre du clan dans les 5 secondes avant le plantage.

## 2. Liens : ce qui a besoin d'Internet, et ce qui se passe sans

Les « UnknownHostException » d'aujourd'hui viennent toutes d'AzLink, sur un fil à part : sans effet sur le jeu.

| Qui | Pour quoi | Si ça ne répond pas |
|---|---|---|
| AzLink | commandes du site (achats, grades) | erreur au journal, réessaie ; commandes gardées côté site |
| KauriVPN | contrôle des VPN | laisse entrer |
| Grades : Discord et PB | comptes liés, solde de PB | en fond (5 à 10 s au plus), dernier état connu gardé |
| Spartan : alertes et captures | salons du staff | en fond ; message Discord perdu, gardé dans `alerts.log` |
| AuthMe, LiteBans, LuckPerms, WorldGuard, Mohist | rien : bases locales | aucun effet |
| **Le site** (sa machine) | jeton pour **lancer** le jeu | personne de nouveau n'entre ; ceux qui jouent continuent |

Aucun appel réseau sur le fil du serveur trouvé. `docs/DEPLOIEMENT.md` demande encore une base MySQL : périmé.

## 3. Ce que ça coûte

Même banc de charge du 23/12, 100 faux joueurs, 5 minutes, machine de GitHub :

| | version en ligne (29/11) | branche (Noyau 1.1.14) |
|---|---|---|
| temps moyen d'un tick (limite 50 ms) | 27,3 ms | 27,8 ms |
| 95 % des ticks sous | 47,6 ms | 41,8 ms |
| pire tick pendant 10 `/spawn` d'un coup | **835 ms** | **134 ms** |
| pire tick pendant 6 extractions | 323 ms | 97 ms |

- Le Ptero est plus lent (processeur de 2013) : 61 ms à 90 faux joueurs le 27/10, avant les allègements. **À 150 vrais
  joueurs, il sera sans doute autour ou au-dessus de la limite. C'est une estimation : personne ne l'a mesuré**, et le
  serveur n'a presque pas eu de monde depuis le 29/11.
- Réseau du jeu à 150 : 35 à 50 Mbit/s. Mise en ligne : 12 à 21 minutes, 28 au pire.

## 4. Défauts trouvés

« Dépôt » = corrigé dans la branche mais **pas encore en ligne**. Je n'ai moi-même rien modifié dans le dépôt.

| # | Gravité | Où | Ce qui arrive | État |
|---|---|---|---|---|
| 1 | **BLOQUANT** | `site/vm/theme.sh:23` | `VALIDATION=manuelle` : ni launcher ni jeton sans un clic du staff ; 150 nouveaux = 150 clics | à décider |
| 2 | **IMPORTANT** | Minecraft (bloc d'appui gardé) | gel de 1 à 2,5 s pour tous à chaque retour au spawn | dépôt (f913c3e7) |
| 3 | **IMPORTANT** | scripts d'armes, détail plus bas | arme échangée pendant un rechargement : joueur expulsé, et **mort** s'il était en combat | dépôt (posé par un autre relecteur, pas encore en commit) |
| 4 | **IMPORTANT** | `serveur/defaultconfigs/heraliz_noyau-server.toml:47,54,68` | aucun `.toml` ne change en marche ; ceux du monde envoyés sans « redemarrer » reviennent en arrière | façon de faire |
| 5 | **IMPORTANT** | `.github/workflows/serveur.yml:682-684` | un simple envoi sur `main` donne le nouveau jeu aux joueurs alors que le serveur garde l'ancien : refusés | façon de faire |
| 6 | **IMPORTANT** | `mohist-config/mohist.yml:115`, `spigot.yml:22-24` | serveur figé pour de bon : rien ne le relance et rien ne prévient | geste à connaître |
| 7 | **IMPORTANT** | panel | aucune sauvegarde automatique complète trouvée | à faire ce soir |
| 8 | **IMPORTANT** | `serveur/server.properties:59` | `white-list=true` : personne n'entre sans `/whitelist off` ; « installation complète » la remet | à faire |
| 9 | PETIT | `.github/workflows/serveur.yml:512` | adresse du serveur de jeu lisible dans le journal public | correctif prêt |
| 10 | PETIT | `server.properties:16` + `spigot.yml:98-104` | distances réduites deux fois : zombies vus à 38 blocs au lieu de 48, objets au sol à 10 au lieu de 13 | après l'ouverture |
| 11 | PETIT | `plugins/LiteBans/templates.yml:62` à `121` | `/eco take` n'existe pas chez nous : les amendes ne sont jamais prises | à corriger |
| 12 | PETIT | `serveur/spigot.yml:37,39,40,41` | « Maintenance pour optimisation & update » et « The server is full! » | à corriger |
| 13 | PETIT | panel (`enable-query`) | repasse à `true` (sans doute remis par le panel au démarrage) : liste des joueurs lisible par tous | hébergeur |
| 14 | PETIT | AuthMe | première inscription à l'instant même d'un démarrage : parfois sans réponse, retaper `/register` | rare |

**N° 2, version du coordinateur vérifiée** : `AppuiMondeMixin` agit dans `Entity.setLevel`, le passage obligé de tout
changement de monde ; il couvre plus que mon ancien patch (à jeter) et le banc ci-dessus ne montre plus aucun gel.

**N° 3, en détail.** Six armes du butin (T1 à T7) suivent un script : M870, M870T, G36K, SPR-15, Vector 9, Stakeout. Un joueur
recharge une arme, ouvre son inventaire ou un corps et met une de ces six à la place : jusqu'à ce que son jeu annonce la
nouvelle arme (un tick au plus, donc environ une fois sur deux d'après mon calcul), le serveur lance le script sans ses
données. L'erreur sort dans le tick du joueur : « Internal server error », expulsé, puis `CombatService.java:180-220` le tue
s'il était en combat. Recharger puis fouiller le corps après un combat est un geste courant. Prouvé en faisant tourner les vrais scripts avec le vrai moteur de
TaCZ ; la chaîne complète n'a pas été jouée. L'auteur l'a corrigé dans une version plus récente
(https://github.com/MCModderAnchor/TACZ/commit/fd5ac515). Mon correctif, 5 lignes dans 4 scripts : plus d'erreur, et 48
rechargements complets identiques avant et après. Un autre relecteur l'a posé tel quel dans le dossier du projet
(`m870_gun_logic.lua`, `xmag_reload_logic.lua`, `vector45_gun_logic.lua`, `spas_12_gun_logic.lua`) ; il part avec la mise en
ligne.

**N° 4, en détail.** ModernFix empêche Forge de relire un `.toml` en marche (cela évite des réglages abîmés) et la seule
commande qui le permet, `/mfsrc`, est retirée par notre noyau. À l'arrêt normal, Forge réécrit les réglages du monde avec
ceux gardés en mémoire. Essai répété 4 fois : après un envoi serveur allumé puis un arrêt normal, les 3 réglages changés
étaient revenus aux anciens. La case « redemarrer » n'a pas ce défaut : elle recopie les réglages serveur éteint
(`serveur.yml:668`).

**N° 5, en détail.** L'anticheat accepte l'ancien et le nouveau modpack sans redémarrer (`ScanManager.java:202`), mais
refuse un Spartan d'une autre version (`ChallengeManager.java:69-78`), et Spartan change dans la branche en cours.

**N° 9, avant et après.** Avant : la commande qui vérifie que le Ptero répond écrivait l'adresse trouvée dans le journal,
que tout le monde peut lire ; GitHub masque le nom, pas cette adresse, qui permet d'attaquer le serveur directement.
Après (`adresse_journal_public.patch`, une ligne) : la même vérification est faite, sans rien écrire.

**Mon patch `reglages_serveur_allume` : ne pas l'appliquer.** Il voulait éviter que les réglages, réécrits sur place dans
un serveur allumé, soient relus à moitié écrits et remis à zéro. C'était une erreur de ma part : mon premier essai
n'avait pas ModernFix, qui empêche déjà cette relecture ; le vrai problème est le n° 4.

### Réglages à changer

| Fichier | Avant → après | Pourquoi, risque | Envoyé tout seul ? |
|---|---|---|---|
| `site/vm/theme.sh:23` | `manuelle` → `auto` | nouveaux sans attente ; multi-comptes un peu plus faciles | oui, tâche du site, 1 à 2 min |
| console | `/whitelist off` | ouvrir | à la main |
| `serveur/server.properties:59` | `true` → `false` | une « installation complète » ne refermera plus | non, seulement avec cette case |
| `server.properties` `max-players` | 160 → 100 au début (question 3) | garder le jeu fluide ; joueurs refusés au-delà | non : panel, puis redémarrage |
| `serveur.yml:512` | ajouter `> /dev/null 2>&1` | cacher l'adresse ; aucun risque | c'est la mise en ligne elle-même |
| `spigot.yml:37,39` | textes clairs, français puis anglais | accueil ; aucun risque | oui, compte au redémarrage |
| `LiteBans/templates.yml` | `/eco take` → `/eco retirer`, montants à revoir | amendes vraiment prises | oui, compte au redémarrage |
| `server.properties` `entity-broadcast…` | 80 → 100, plus tard | voir zombies et objets plus loin ; un peu plus de calcul | non : panel, et `menage_ptero.yml:112` |

`server.properties`, `commands.yml`, la whitelist et la liste des ops ne sont **jamais** envoyés par la mise en ligne
normale. Aucune autre valeur dangereuse ni clé inconnue gênante trouvée dans `serveur/`.

### Mods des autres auteurs

Tous servent, sauf MAtmos et TCTcore côté serveur. Aucun plantage ni duplication public connu pour nos versions, hors
n° 3. ModernFix, Mohist 916 et AuthMe 5.6.0 : rien de public trouvé.

| Mod (version) | À savoir |
|---|---|
| ModernFix 5.27.85 | **ne jamais le retirer** : sans lui, un envoi serveur allumé pouvait remettre nos réglages à zéro |
| TaCZ 1.1.8-hotfix | trois versions plus récentes, 269 changements : à regarder **après** l'ouverture, jamais la veille |
| Backpacked (notre version) | la duplication corrigée par l'auteur le 01/04/2026 n'existe pas dans la nôtre (https://github.com/MrCrayfish/Backpacked/commit/c28da2a1327ce86130345721c074575c8b775947) |
| MemoryLeakFix 1.1.5 | bonne version (https://modrinth.com/mod/memoryleakfix/version/v1.1.5) ; un doublon sans danger avec ModernFix (biomes) |
| FerriteCore 6.0.1, PacketFixer 2.0.0 | pas de doublon ; PacketFixer porte l'attente à 90 s, utile aux connexions lentes |
| cfm 7.0.0-pre36, Curios 5.14.1 | rien trouvé sur la duplication ; tickets de l'auteur de cfm non lisibles d'ici |
| Forge 47.4.0 chez les joueurs | ne pas ajouter de mod fait pour 47.4.6 ou plus (https://modrinth.com/project/sU3bP7JE) |

## Fiche réflexe (à garder ouverte)

**Ça rame.** `/diag etat` ; au-dessus de 50 ms : 1) `/whitelist on` (plus d'arrivées, ceux qui jouent restent) ;
2) `/event annuler <type>` si un événement tourne ; 3) `/diag profil`, puis la tâche « Lenteurs du serveur » ;
4) toujours lent : `/redemarrage 5 lenteurs`, puis `/whitelist off`.

**Plus personne ne bouge.** Attendre 2 minutes : si le blocage finit par passer, le serveur s'arrête et repart seul. Sinon il
ne reviendra **jamais** seul : panel → **Arrêter**, puis **Tuer (Kill)** si rien ne se passe, puis **Démarrer**. Faire ensuite
« Journaux du serveur ».

**Il ne démarre plus, ou plante en boucle.** « Journaux du serveur » : lire la dernière erreur. Panel → Démarrer, une fois.
Encore planté : retour en arrière (plus bas). Ne jamais retirer le jar d'un mod qui a des blocs ou des objets : ils
disparaîtraient de la carte et des sacs.

**Des joueurs honnêtes sont refusés.** Lire leur message exact.
- Whitelist : `/whitelist off`. Site « attend la validation » : accepter la demande dans le salon du staff.
- « pas à la version du serveur » : fermer le jeu, relancer par le launcher ; juste après une mise en ligne, attendre 3 min.
- « jeu pas identique » chez beaucoup de monde : `strictOfficial = false` dans `/config/spartan-common.toml`, puis
  `/recharger anticheat` (avec la nouvelle version ; avec celle du 29/11, il faut redémarrer).
- Banni à tort : `/banpc info <pseudo>`, `/unbanpc <pseudo>`.
- Refusé pour VPN à tort : `/lp user <pseudo> permission set antivpn.bypass true`.
- Mot de passe perdu : `/authme password <pseudo> <nouveau>`. « Déjà en ligne » après une coupure : attendre 30 s.

**Couper une fonction.** Sans arrêt : `"actif": false` dans `/config/heraliz_evenements/planning.json`, puis
`/recharger evenements` ; dans `/config/heralisz_clans/assaut.json`, puis `/recharger territoires` ; capsules du casino
(dépôt et retrait) : `"compte"` de `/config/heralizcasino/casino.json`, puis `/recharger casino`. Un `.toml` : panel
**Arrêter** → modifier → **Démarrer** (jamais serveur allumé). Refaire le même changement dans le dépôt, sinon la
prochaine mise en ligne l'efface.

**Tricheur.** `/spartan report <joueur>`, `/spartan capture <joueur>`, garder la preuve, puis `/banpc <joueur> 7d raison`.

**Duplication signalée.** 1) Ne pas corriger à chaud : noter qui, quoi, où, l'heure. 2) `/inspecter <joueur>`,
`/eco journal`, `/bourse info`. 3) Couper la source si elle est connue. 4) Sauvegarde du panel **avant** de retirer quoi que
ce soit. 5) `/eco retirer <joueur> <montant> raison` ; ban si c'est volontaire.

## Mise en ligne pendant l'ouverture, et retour en arrière

**Règle : rien sur `main` pendant la soirée.** Le moindre envoi change le jeu des joueurs une douzaine de minutes plus
tard, sans prévenir.

Correction vraiment urgente : annoncer → envoyer sur `main` → annuler la tâche partie toute seule → relancer « Serveur
HeraliZ » avec « redemarrer » → vérifier les journaux → dire aux joueurs de relancer le launcher. Le serveur s'arrête
**sans prévenir** les joueurs : faire l'annonce soi-même.

Retour en arrière, **12 à 20 minutes** : 1) `git revert` du changement sur `main` (demander à Claude) ; 2) annuler la tâche
automatique ; 3) relancer avec « redemarrer », et « sans_demarrage_essai » pour gagner quelques minutes ; 4) si le serveur
reste éteint : Démarrer dans le panel ; 5) launcher à relancer. Impossible si la machine du site ne répond pas : la tâche
s'arrête alors avant d'envoyer quoi que ce soit. La carte et les inventaires ne reviennent pas en arrière : pour eux, seule
la sauvegarde du panel compte.

## 5. Pas logique ou à améliorer

- **Aucune surveillance** : si le serveur tombe à 4 h du matin, personne ne le sait. IDÉE : une tâche GitHub toutes les
  10 minutes qui prévient sur Discord.
- Commentaires faux « relu tout seul » : `heraliz_noyau-server.toml:47,68`, `heraliz_loot-server.toml:40`,
  `heraliz_decors-server.toml:20`, `heraliz_zombies-server.toml:160`, `docs/GUIDE.md:331`. Vrai seulement pour l'usure.
- IDÉE : rendre `/mfsrc` à la console (retirer `"mfsrc"`, `heraliz_noyau-server.toml:54`) pour changer un `.toml` en
  marche. Pas fiable à 100 % dans mon essai (39 fichiers sur 40 une fois) : après l'ouverture.
- Pas de commande pour baisser le nombre de zombies en marche (`max_total = 400` demande un arrêt), ni pour fermer tout le
  casino ou l'hôtel des ventes d'un coup.

## 6. À nettoyer (rien d'urgent)

- MAtmos et TCTcore côté serveur : jamais utilisés (`docs/AUDIT_25OCT.md:80`) ; effet du retrait sur la connexion à vérifier.
- `serveur/mohist-config/` : `back.yml`, `items.yml`, `qq.yml`, `warps.yml`, `bans/item-moshou.yml` vides.
- Réglages plus lus : `homes_base` et `homes_par_grade` (`crac-bases.toml`), `groupe_hors_match`
  (`heraliz_ping-server.toml`). Note « 50 places » : `outils/banc_charge.py:68`, `docs/TESTS_EN_JEU_01NOV_banc.md:94`.

## 7. À décider par le propriétaire

1. **Valider les comptes automatiquement demain ?** Conseil : oui (un Discord par compte et membre du serveur restent
   exigés). Risque : un peu plus de multi-comptes. Sinon, prévoir une personne qui ne fait que ça.
2. **Est-ce encore la bêta ?** Butin ×1,5, prix d'achat −25 %, recyclage ×1,25 (`heraliz_loot-server.toml:45`), grade
   « BETA à vie » en vente et textes « bêta » du site sont actifs. Conseil : choisir avant, pas en pleine saison.
3. **100 ou 160 places au début ?** Conseil : 100, puis monter si `/diag etat` reste sous 40 ms. Risque à 160 : tout le monde
   rame. Autre frein, sans redémarrer : `/whitelist on`.
4. **Sauvegarde automatique du panel chaque nuit ?** Conseil : oui, en gardant les 2 ou 3 dernières (place limitée).

## 8. À tester en jeu

1. Compte neuf, non op, du site jusqu'à l'île.
2. 12 comptes qui se connectent en 30 secondes, juste après un redémarrage : tous entrent, `/register` répond.
3. `/spawn` et une extraction pendant qu'un autre joueur court : plus de gel chez lui.
4. Recharger une arme et glisser aussitôt un G36K ou un M870 à sa place, 10 fois : jamais expulsé.
5. Panel « Arrêter » puis « Démarrer », puis `/redemarrage 1` : il repart seul dans le second cas.
6. Après la mise en ligne, `/spawn` sur la carte répond comme prévu : preuve que les nouveaux réglages sont pris.
7. Avec de vrais joueurs : noter `/diag etat` à 30, 60 et 100 connectés.
