# Audit d'avant ouverture (23/12) · b10 : anticheat, voix et personnage, emotes

Relu : `modules/anticheat` (Spartan), `modules/voix` (CaraCrea : voix et créateur de personnage), `modules/emotes`, et leurs réglages.

**Rien n'a été testé en jeu et la vraie fabrication (GitHub) reste à faire.** Vérifié ici, hors du jeu : mes fichiers du serveur passent le
compilateur avec les vraies classes du serveur ; relecture des réglages et reprise du son essayées avec le vrai code ; coût de la voix mesuré.
Côté joueur, les classes de Minecraft manquent ici : 4 fichiers (`ClientEvents`, `Gardien`, `VoiceClient`, `CaraCreaClient`) sont relus
deux fois mais pas compilés en entier.

**En bref** : aucun défaut bloquant. 4 défauts importants trouvés, tous corrigés dans ma partie. Le plus gênant pour demain : **changer un
réglage de l'anticheat « sans redémarrer » ne marchait pas**, alors que le fichier et les guides le promettaient. C'est réparé pour
l'anticheat (`/recharger anticheat`). **Le même problème touche les réglages `.toml` de tous nos autres mods** : voir question 1.

## Le jour de l'ouverture : « un joueur honnête est refusé »

**Un seul joueur** : il ferme le jeu et relance depuis le launcher. **Plusieurs joueurs avec la même phrase** : c'est la règle qui se trompe,
la couper sans redémarrer :
1. sur le Ptero, ouvrir `config/spartan-common.toml`, changer la valeur (dernière colonne), enregistrer ;
2. dans la console : `recharger anticheat` (ou `/recharger anticheat` en jeu, op 4) ;
3. lire la réponse : « Réglages de l'anticheat relus : integrity.strictOfficial = false ». Si elle dit « inchangés », il y a une faute de
   frappe dans le fichier : rien n'a bougé, corriger et recommencer ;
4. recopier le changement dans `serveur/config/spartan-common.toml` du dépôt, sinon la prochaine mise en ligne remet l'ancien.

La raison exacte n'est jamais dite au joueur : elle est sur Discord (« Informations du staff »), dans `/spartan status <joueur>` et
`/spartan report <joueur>`, et au journal.

| Ce que lit le joueur | Quand | Qui d'honnête peut tomber dessus | À changer si beaucoup de monde est touché |
|---|---|---|---|
| « lancez le jeu depuis le launcher HeraliZ » | pas de jeton du launcher en 60 s, jeton de plus de 6 h ou d'un autre pseudo | jeu resté ouvert plus de 6 h puis reconnexion ; PC très lent (le délai était de 15 s, **corrigé**) | `[integrity] handshakeTimeoutSeconds = 120` ; en dernier recours `[launcher] tokenRequired = false` |
| « acceptez les captures d'écran » | accord refusé, ou pas de réponse en 60 s | celui qui a cliqué « non » : launcher, « J'autorise et je joue » | `[launcher] captureRequired = false` |
| « Ton launcher HeraliZ n'est pas à jour » | launcher d'avant la 1.16 | Mac ou Linux qui ne s'est pas mis à jour tout seul : fermer, rouvrir | `[gardien] ancienLauncher = "alerte"`, et `required = false` pour les très vieux (avant la 1.14) |
| « le launcher HeraliZ ne répond pas » | pas de preuve de l'anticheat du launcher dans les 180 s après `/login` | launcher fermé de force, antivirus qui bloque son petit fichier, PC à genoux (120 s avant, **corrigé**) | `[gardien] preuveExigee = "alerte"` |
| « ton jeu n'est pas à la version du serveur » | jeu ouvert pendant une mise en ligne | tous ceux qui étaient en jeu : relancer | rien (voulu) ; sinon `[integrity] buildCheck = false` (la version d'avant est alors acceptée) |
| « ton jeu n'est pas identique au jeu officiel » | jar en plus, modifié ou manquant ; contrôles sans réponse pendant 3 minutes ou plus | jar abîmé (disque, antivirus) : le launcher le remet ; jeu figé plusieurs minutes | `[integrity] strictOfficial = false` |
| « un programme modifie le jeu ou s'y injecte » | code étranger certain, ou outil de triche ouvert | quasi personne ; développeur avec un outil de la liste ouvert | `[injection] expulser = false` |
| « ce jeu n'a pas été lancé par le launcher officiel » | clé du launcher déjà utilisée par un autre | personne connu | `[gardien] preuveExigee = "alerte"` |
| « les packs de textures ajoutés… sont interdits » | pack ajouté en jeu (le launcher les met de côté avant) | joueur qui en remet un : le retirer | `[resources] refuseCustomResourcePacks = false` |
| « Vous êtes banni » | `/banpc` : compte, PC, ou adresse Internet (72 h au plus) | frère sur le **même PC** ; quelqu'un qui récupère l'adresse d'un banni | `/unbanpc <pseudo>` ; `/banpc info <pseudo>` |
| « Proxies are not allowed on our server » | plugin KauriVPN (pas Spartan) : VPN ou proxy | VPN d'antivirus ou de navigateur, école, entreprise, certaines 4G | `/antivpn allowlist add <joueur>` ; pour tous : `kickPlayers: false` dans `plugins/KauriVPN/config.yml`, puis `/antivpn reload` |
| message d'AuthMe | 6e joueur ou 6e compte de la même adresse ; pseudo avec accent ; 6 mauvais mots de passe en 30 min | grande famille, internat | `maxLoginPerIp`, `maxJoinPerIp`, `maxRegPerIp` |

**Ce qui ne refuse jamais** : mouvement, combat, minage, clics (alerte seulement ; au pire les coups ou le minage sont bloqués 3 s) ;
Discord, Steam, OBS, NVIDIA, Medal, Overwolf et les autres superpositions connues ; clavier programmable ; 5 images par seconde ; serveur
qui rame (les délais s'allongent) ; deux frères derrière la même box ; compte Windows ou dossier avec accents (seuls les noms de fichiers
et leurs empreintes sont comparés) ; horloge du PC fausse (seule celle du serveur compte ; mais avec une date très fausse, le launcher risque
de ne pas pouvoir joindre le site) ; jeu relancé après un plantage. **Il n'y a
aucun bannissement automatique** : tous viennent d'un `/banpc` ou de LiteBans. Les règles les plus récentes se suspendent seules si 3 PC
différents tombent dessus en 1 h.

### Sans site ni DNS
- **Le serveur** n'appelle personne pour laisser entrer : jeton vérifié sur place, bannissements dans des fichiers, AuthMe sur place,
  KauriVPN laisse entrer quand il est en panne. Les alertes Discord partent d'un fil à part (10 s au plus par envoi, jamais sur le fil du
  jeu) ; une alerte perdue sur Discord reste dans `config/spartan/alerts.log`.
- **Le launcher**, lui, demande une autorisation au site à chaque lancement (15 s au plus, un seul essai). Site en panne : plus personne ne
  peut **lancer** le jeu (« réessaie dans une minute »). Ceux qui jouent continuent, et peuvent se reconnecter pendant 6 h sans fermer le
  jeu. Mettre `tokenRequired = false` n'y change rien : c'est le launcher qui refuse de lancer.

## 1. Comment ça marche

### Anticheat (Spartan)
- À la connexion : une porte retient chat, commandes et messages des mods tant que le jeton du launcher et le `/login` ne sont pas passés.
  Ensuite viennent la version, la liste des fichiers, les programmes chargés, puis la preuve de l'anticheat du launcher. Quand tout est bon,
  le staff lit « Jeu validé ».
- En jeu : contrôle complet toutes les 1 min 30 à 4 min, petite énigme toutes les 1 à 4 min, mouvements, coups, minage, tirs.
- **Anti-ESP** : un joueur caché derrière un mur n'est tout simplement pas envoyé aux autres ; un tricheur ne voit donc rien. Les membres
  du clan se voient toujours. Quelqu'un qui tire ou parle est envoyé à ceux qui l'entendent.
- Interactions : ouvrir ou frapper à travers un mur est refusé (« Tu ne vois pas ça d'ici. »).
- Anti-copie : chaque arme, sac ou pièce d'armure a un numéro caché ; deux fois le même au même instant = alerte. Rien n'est supprimé.
- Staff : `/spartan checks`, `status`, `vl`, `scan`, `capture`, `report`, `suspects`, `esp` (op 2) ; `/banpc <joueur> <30m|12h|7d|2w|def> [raison]`
  et `/unbanpc` (op 3), `/banpc info` (op 2) ; `/recharger anticheat` (op 4).

### Voix (CaraCrea)
- Verr. Maj pour parler, X pour chuchoter (24 blocs), parler (48) ou crier (96), « ) » pour le menu, « , » (AZERTY) pour couper son micro.
- La voix a son propre chemin chiffré (UDP 24454). S'il est bloqué, elle passe toute seule par la connexion du jeu en 4 s et réessaie l'autre
  chemin toutes les 15 s : elle marche, mais saccade quand le jeu rame.
- Avant `/login` : ni parler, ni entendre. Mort : entend mais ne parle pas. À terre : voix étouffée. Spectateurs : entre eux. En match :
  seulement son match. Staff caché : entendu du staff seulement. Groupes privés, avec mot de passe (5 essais, puis 1 min).
- Il n'y a ni radio ni porte-voix. L'effet radio est prévu dans le code, aucun mod ne s'en sert.
- Staff (op 2) : `/voix mute <joueurs> [10m|1h|7j|perm] [raison]`, `unmute`, `mutes`, `info <joueur>`, `stats`.

### Créateur de personnage
- Un nouveau est placé au point de réveil, tape `/register`, et l'écran s'ouvre en moins d'une demi-seconde. Échap et Annuler ne marchent pas
  la première fois. « Confirmer » lance la cinématique.
- Déconnexion au milieu : l'écran se rouvre au retour. Pendant la cinématique : elle est notée vue. Personnage bloqué :
  `/perso open <joueur>` (op 2). Les joueurs le changent par `/perso`, au spawn et hors combat.
- Aucune image de peau ne voyage : seulement les choix (30 à 40 octets par joueur) ; chaque PC peint les peaux lui-même, en fond.

### Emotes
- Touche 0 : menu ; Y : roue ; Maj + clic droit, main vide, sur un joueur : copier son emote. 46 emotes, certaines à débloquer (caisses, staff).
- Refusées par le serveur à terre, en match et 15 s après un coup ; arrêtées si le joueur bouge (sauf les emotes de marche), se baisse, nage,
  meurt ou entre en combat.
- **Pas d'abus trouvé** : le corps et la zone touchée par les balles ne bougent pas (ni mur traversé, ni immunité). La vue de dos ne donne pas
  d'avantage gratuit : aucune arme en main pendant l'emote et les 10 s suivantes, même après une déconnexion.

### Fiche staff : « je n'entends personne »
1. Il a fait `/login` ? L'autre est à moins de 48 blocs (24 s'il chuchote) ?
2. Icône en bas à gauche : haut-parleur barré = il a coupé la voix ; micro rouge barré = micro coupé ; micro gris barré = micro introuvable.
3. `/voix`, onglet Son : bon haut-parleur, « Tester le son », volume. Onglet Micro : bon micro, « Test ». Onglet Général : « Couper tout le
   monde » décoché. Volumes « Principal » et « Voix » de Minecraft au-dessus de zéro. Menu « ) » : volume de ce joueur.
4. Pastille de `/voix` : verte (UDP) = parfait ; orange (TCP) = sa box bloque l'UDP, mais ça marche ; « connexion… » : se reconnecter.
5. Staff : `/voix info <joueur>`, puis `/voix stats`. **Zéro joueur en UDP = le port UDP 24454 n'est pas ouvert chez l'hébergeur**
   (deuxième « allocation » du Ptero, `docs/DEPLOIEMENT.md`).

## 2. Liens avec les autres mods

| Lien | À quoi il sert | Si l'autre manque ou change |
|---|---|---|
| Spartan et AuthMe | rien avant le `/login` | sans AuthMe, personne n'est validé |
| Spartan et noyau (`Rechargements`, `Matchs`), clans (`ClansApi`) | `/recharger anticheat` ; alliés jamais cachés | pas de relecture sans redémarrer ; alliés cachés comme les autres, une ligne au journal |
| Spartan et TaCZ, voix | un tireur ou un parleur est envoyé à ceux qui l'entendent | on entend quelqu'un qu'on ne voit pas |
| Spartan et trains (monde), bases (`VueApi`) | voyageurs d'une même rame jamais cachés ; les murs des bases cachent la vue | voyageurs cachés par moments ; murs des bases jugés en gros, bloc par bloc |
| Voix et grades | staff caché entendu du staff seulement ; icône de voix dans Tab | tout le monde l'entend ; pas d'icône |
| Créateur et cinématique (`Arrivee.personnageFait`) | personnage d'abord, cinématique ensuite | les deux se suivent sans s'attendre |
| Corps au sol et personnage | le corps garde l'apparence du mort | corps avec l'apparence de base |
| Voix et noyau (`Matchs`), réanimation | match entendu à part, voix étouffée à terre | repli sur `heralisz:en_match` ; voix normale à terre |
| Emotes et réanimation (`Downed`), données `heralisz:combat_jusqua` et `heralisz:en_match` | refus à terre, en combat, en match | emote permise dans ce cas |
| Emotes et caisses (`EmotesApi`), interface (`CameraEmote`) | emotes déjà débloquées écartées des caisses ; touche F5 pendant une emote | caisses non filtrées ; F5 sans effet pendant une emote |

Ces liens sont lus par leur nom : **ne pas renommer** ces classes. Chacun est protégé : si l'autre mod manque, le reste continue.

## 3. Ce que ça coûte

| Quoi | À 150 joueurs | D'où vient le chiffre |
|---|---|---|
| Voix, fil du jeu | 0,02 ms par tick à 1 joueur ; une copie des positions par tick, aucun joueur × joueur | mesuré le 23/12 |
| Voix, fil à part | **40 personnes qui parlent en même temps au spawn : 16 à 20 % d'un cœur**, 78 000 paquets/s, 79 Mbit/s en sortie (2 Mbit/s par joueur). 10 à la fois, cas courant : 20 Mbit/s | mesuré (vrai code, réseau imitant Docker, 1 128 000 paquets, aucun perdu) ; débit calculé |
| Voix chez le joueur | 5 voix : 2 % d'un cœur ; 39 voix : 15 %, sur un fil à part, sans effet sur les FPS | mesuré |
| Anti-ESP | 0,3 à 1 ms par tick si les 150 sont au même endroit ; lignes de vue sur 4 fils à part | estimé |
| Contrôles de mouvement | le plus gros poste : 3 000 positions/s, avec l'anti-ESP 1 à 3 ms par tick | estimé, **jamais mesuré à 150** |
| Contrôles d'intégrité | 1 rapport par seconde, 2 à 3 ms chacun, fil à part | estimé |
| Contrôle chez le joueur | arrêt de 1 à 5 ms toutes les 1 min 30 à 4 min | estimé |
| 50 arrivées en 5 min | 7 Ko pour l'arrivant, 50 octets aux autres : rien | calculé |
| Mémoire graphique des personnages | 40 au spawn : environ 50 Mo ; libérée 30 s après leur départ | calculé |
| Emotes | 2 Ko en moyenne (13 Ko la plus grosse), 0,03 ms à écrire | mesuré |

Reste à gagner : les contrôles de mouvement, si `/diag profil` les montre haut le jour J (`/spartan esp` donne le coût de l'anti-ESP).
Pour l'hébergeur : `docs/DEPLOIEMENT.md` compte 5 à 15 Mbit/s pour la voix en moyenne ; un pic au spawn peut monter à 80. Si les 150 joueurs
étaient à moins de 48 blocs les uns des autres et que 40 parlaient, il faudrait environ 300 Mbit/s : le réseau céderait avant le processeur.

## 4. Défauts trouvés

| Gravité | Où | Scénario | État |
|---|---|---|---|
| IMPORTANT | tous les `.toml` ; `config/modernfix-mixins.properties:24` | Un réglage changé sur le Ptero n'est jamais relu : ModernFix retient les relectures de Forge, et sa commande `/mfsrc` est retirée du serveur. Le jour J, impossible de couper une règle sans redémarrer. 6 essais avec les vraies classes : 0 pris | **corrigé pour l'anticheat** (`SpartanConfig.relire`, `/recharger anticheat`) ; reste les autres mods : question 1 |
| IMPORTANT | `ClientEvents.java:73`, `ComponentInfo.java` | Numéro de la carte mère lu par un service de Windows sur le fil du jeu, à chaque connexion, sans limite de temps ni protection. Service lent ou bloqué par un antivirus : jeu figé ou fermé, puis « lancez le jeu depuis le launcher » | **corrigé** : lu une fois, dès l'écran titre, sur un fil à part |
| IMPORTANT | `spartan-common.toml:240` | 15 s pour envoyer le jeton : un PC lent figé à l'arrivée était refusé à tort (90 s à l'origine, baissé le 23/10) | **corrigé** : 60 s |
| IMPORTANT | `VoicePlayback.java:155`, `Microphone.java:268` | Casque débranché puis rebranché, Bluetooth coupé un instant, sortie par défaut changée : plus de voix ni de micro jusqu'à la reconnexion, sans rien dire. Reproduit avec l'ancien code | **corrigé** : tout revient seul en 10 s au plus |
| PETIT | `Gardien.java`, `preuveSecondes` | Un seul essai d'écriture du petit fichier que lit le launcher ; retenu par un antivirus, il coûtait 1 des 2 minutes laissées | **corrigé** : 3 essais, 180 s |
| PETIT | `modules/anticheat/README.md`, `docs/LAUNCHER.md` | Consignes fausses : relecture automatique, `/sban`, `/spartan esp bench` | **corrigé** |
| PETIT | `LauncherGate.java` (`checkToken`) | Fichier illisible au moment du calcul de l'empreinte : refus jusqu'au prochain lancement. Le dossier `mods` est vide avec le launcher, donc très rare | laissé |
| PETIT | `FastBreakCheck` | 4G très irrégulière : minage bloqué 3 s, sans message | laissé (rare) |
| PETIT | `Deblocages.java` (`ecrire`) | Le fichier des emotes débloquées est réécrit en entier sur le fil du jeu à chaque déblocage | laissé (petit fichier) |
| PETIT | `VoiceServer.java:809` | Un nom de groupe de voix peut contenir « § » : texte coloré dans la liste | laissé |
| PETIT, non vérifié | `/voix mute <pseudo inconnu>` | Minecraft peut chercher ce pseudo chez Mojang et figer le serveur un instant : choisir le pseudo proposé | laissé |
| PETIT, hors de ma partie | `KauriVPN/config.yml:8` | Joueur derrière un VPN expulsé en anglais, sans savoir quoi faire | signalé aussi par b11 et b12 |

**À ne surtout pas faire** : couper `fix_config_crashes` de ModernFix pour retrouver la relecture automatique. Essayé 60 fois : 13
changements ignorés et 15 fichiers abîmés ou remis aux valeurs par défaut.

## 5. Pas logique ou à améliorer

- Verr. Maj ne fait parler que sans écran ouvert : la voix coupe dès qu'on ouvre l'inventaire ou qu'on fouille un coffre (question 2).
- Le jour de l'ouverture, une alerte toutes les 5 s par joueur et par contrôle, dès le premier doute : le staff risque d'être noyé, et
  Discord ne passe qu'un message par seconde (question 3).
- Un joueur dont les coups ou le minage sont bloqués 3 s ne lit rien : il croira à du lag. C'est voulu (ne pas aider un tricheur) : le savoir
  si quelqu'un se plaint, `/spartan vl <joueur>` le montre.
- Si le micro choisi est encore absent au moment où la voix revient, elle prend celui de Windows et le garde : le rechoisir dans `/voix`.
- Pas de limite au nombre d'emotes lancées par seconde : un jeu modifié peut en envoyer beaucoup (il est signalé au staff).

## 6. À nettoyer (après l'ouverture)

| Quoi | Preuve |
|---|---|
| `Utils/MyPsapi.java`, `Utils/MyKernel32.java` (anticheat) | aucune autre classe ne les cite |
| `gui/kit/HzScroll.java`, 200 lignes, dans la voix **et** dans les emotes | aucune autre classe ne les cite |
| `TestPacket.java` : constante `SERIAL` et 4 imports ; `Microphone.source` | jamais lus |
| `CaraCreaVoicePlugin.java` | ne sert qu'avec Simple Voice Chat, absent du serveur |
| `SpartanConfig.lienLauncher` | deux commentaires empilés, dont un sur une autre méthode |
| Phrases fausses hors de ma partie (« les `.toml` se relisent seuls ») | `heraliz_noyau-server.toml:47` et `:68`, `docs/GUIDE.md:73` et `:345`, `Maintenance.java:37` (noyau) ; `docs/COMMANDES.md:57` : ajouter les réglages de l'anticheat |

## 7. À décider par le propriétaire

1. **Relire les réglages des autres mods sans redémarrer** (`/recharger` du noyau) ? Conseil : oui, avec la méthode de l'anticheat, qui refuse
   un fichier abîmé au lieu de le casser. Aucun risque à attendre : d'ici là, **un réglage `.toml` d'un autre mod demande un redémarrage**.
2. **Parler avec l'inventaire ou un coffre ouvert** ? Conseil : oui, après l'ouverture (il faut éviter les champs de texte).
3. **Alertes du staff** : passer `[alerts] cooldownSeconds` de 5 à 30 ? Conseil : laisser 5, monter à 30 si le staff est noyé (sans redémarrer).
4. **KauriVPN** : continuer à expulser les VPN ? Conseil : oui (sinon un banni revient en deux clics), mais avec un message en français.
5. **Site en panne = plus personne ne lance le jeu.** Conseil : surveiller le site demain soir ; après l'ouverture, étudier un secours dans le
   launcher. Risque : un secours mal fait laisserait entrer d'autres launchers.
6. **5 comptes et 5 joueurs par adresse** (AuthMe). Conseil : garder, monter à la demande.
7. **Une emote au plus toutes les demi-secondes** ? Conseil : oui, après l'ouverture.

## 8. À tester en jeu

1. **Casque** : deux joueurs parlent ; l'un débranche son casque 10 s puis le rebranche. En 10 s au plus il entend et on l'entend de nouveau.
2. **PC le plus lent** : se connecter juste après avoir lancé le jeu. Jamais « lancez le jeu depuis le launcher », même figé 30 s à l'arrivée.
3. **Réglage sans redémarrer** : sur le Ptero, `cooldownSeconds = 30`, puis `recharger anticheat` : la réponse cite ce réglage. Enlever exprès
   un guillemet et recommencer : « inchangés », en rouge. Tout remettre.
4. **Joueur neuf, non op** : `/register`, créateur (Échap ne fait rien), Confirmer, cinématique. Puis avec un autre pseudo, fermer le jeu en
   plein créateur et revenir : il se rouvre.
5. **`/voix stats` à 3 joueurs** : 3 « en UDP ». Zéro : port 24454 à ouvrir.
6. **Emotes** : refusée juste après un coup, à terre et en match ; après une emote, pas d'arme en main pendant 10 s.
7. **`/banpc info <joueur connecté>`** : au moins un numéro de PC affiché (il arrive maintenant quelques secondes après le `/login`).
