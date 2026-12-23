# Déplacements et combat : un joueur honnête est-il ramené en arrière, figé, freiné ou expulsé ? (23/12)

Deuxième regard, indépendant du premier. Question posée : pendant un combat, est-ce que le jeu répond tout de suite, sans
retour en arrière, à 30, 120 et 250 ms de ping, et quand le serveur ou la connexion saccade ?

**Réponse courte.** Courir, sauter, monter une base, grimper, se coucher, conduire : pas de retour en arrière, à aucun ping,
sauf deux cas rares et petits qu'aucun jeu en ligne n'évite tout à fait (porte qu'un autre ferme juste devant soi, passage bas
pris au moment même où l'on s'accroupit). L'anticheat ne ramène jamais un joueur et n'expulse jamais pour un déplacement ou un combat.
J'ai trouvé quatre vrais défauts qui se sentaient en PvP (coups de mêlée refusés, couteau qui « touche » sans blesser, joueur
couché chez les autres alors qu'il court, balle qui arrête net la victime) et sept petits. Dix correctifs sont posés et
compilés ; un onzième est prêt.

**Ce rapport vient de la lecture du code et de calculs. Rien n'a été essayé en jeu** : voir la partie 8.

## 1. Comment ça marche

- **Le joueur décide de sa position, le serveur la contrôle.** Le jeu calcule le déplacement tout de suite (0 ms, quel que
  soit le ping) puis envoie sa position 20 fois par seconde. Le serveur refait le même mouvement contre les mêmes murs.
- **Deux raisons de renvoyer un joueur en arrière** (Mohist) :
  1. « moved too quickly » : plus de **10 blocs** entre deux passages du serveur (écrit en dur dans Mohist ; la valeur de
     `spigot.yml` ne sert à rien). La vitesse de course ou les effets ne sont **jamais** comparés ;
  2. « moved wrongly » : plus de **0,25 bloc** d'écart horizontal entre le calcul du joueur et celui du serveur (un mur que
     l'un voit et pas l'autre).
- **Quand il renvoie en arrière**, le serveur ignore le joueur jusqu'à sa réponse : figé pendant un aller-retour.
- **Vitesse et attributs** (armes lourdes, sac, armure, bouclier, jambe cassée, à terre, palmes) : le serveur envoie la
  nouvelle vitesse, le jeu l'applique à l'arrivée. Comme la vitesse n'est pas comparée, un décalage ne fait jamais reculer.
- **Les autres joueurs** : leur position part 10 fois par seconde, puis leur image rejoint le point en 3 ticks. Un ennemi est
  donc affiché là où il était il y a environ **170 ms + le ping**. Les balles en tiennent compte (mémoire des positions de
  TaCZ) ; la mêlée, non, jusqu'à aujourd'hui.
- **Anticheat** : `alertOnly = true` et `movementSetback = false` (`spartan-common.toml:227` et `:31`). Les contrôles de
  déplacement ne font qu'alerter le staff. Seuls trois contrôles de combat agissent (portée, visée, cadence) : coup annulé,
  puis **mêlée bloquée 3 secondes** (`:36` et `:41`).

## 2. Liens avec les autres mods

| Partie | Module | Ce qui compte pour un déplacement |
|---|---|---|
| Couché, plongeon, jambe cassée, couteaux, balles | armes (TaCZ, LR Tactical) | position forcée, élan envoyé par le serveur, dégâts qui freinent |
| Pièces, rampes, échelles, saut de rebord | bases | formes de collision calculées dans le code commun |
| À terre, réanimation | survie | vitesse réduite, position forcée |
| Train, ascenseur, véhicules, extraction | monde (et Limitless Vehicle) | le serveur déplace le joueur ou son siège |
| Arrivées, paquets en rafale, suivi des joueurs | noyau | mouvement refusé si le terrain n'est pas prêt ; rafales |
| Portée, visée, cadence | anticheat | seuls contrôles qui gênent vraiment un joueur |
| Régions | WorldGuard (sur le serveur) | une région qui interdit l'entrée renvoie en arrière : à vérifier sur place |

## 3. Ce que ça coûte (serveur et images par seconde)

Rien de mesurable. Mémoire des positions pour la mêlée : deux nombres écrits par joueur et par tick. Rafales : une
soustraction par paquet reçu. Le reste ne tourne qu'au moment d'un coup, d'une chute ou d'un changement de monde. Aucun
calcul ajouté à l'affichage. La mémoire de TaCZ pour les balles existait déjà : la mêlée la relit, sans rien garder de plus.

### Mécanisme, marge, risque

| Mécanisme | Vitesse la plus haute (blocs par tick) | Ce que vérifie le serveur | Marge | Risque restant |
|---|---|---|---|---|
| Marche / course | 0,22 / 0,28 | 10 blocs, écart de mur 0,25 | × 35 | aucun |
| Course + saut ; couteau en main (+10 %) | 0,36 ; 0,39 | idem | × 25 | aucun |
| Vitesse I / Vitesse II, en sautant | 0,43 / 0,50 | idem | × 20 | aucun |
| Chute libre (au plus vite) | 3,9 | idem | × 2,5 | aucun (gel compris, corrigé) |
| Plongeon au sol | 0,7 (élan du serveur) | idem | × 14 | aucun |
| Saut de rebord | un coup de pouce du serveur | idem | large | arrive trop tard au-dessus d'environ 185 ms de ping : pas d'aide, pas de recul |
| Accroupi, couché | 0,065 à 0,1 | hauteur du corps, même code des deux côtés | égal | passage bas pris dans le tick où l'on s'accroupit : petit accroc (5 à 20 % si le réseau tremble) |
| Murs, rampes, demi-marches, échelles, décors | — | mêmes formes des deux côtés | écart 0 sur 0,25 permis | aucun |
| Porte qui se ferme juste devant soi | — | mur vu plus tard par le joueur | — | recul d'au plus 0,7 bloc à 120 ms : inévitable dans tout jeu en ligne |
| Jambe cassée (saut bridé) | hauteur 1,4 à 2,3 | 2,5 à 3,9 permis | 1 bloc et plus | aucun (corrigé pour un gel) |
| Poids, sac, armure, bouclier, à terre, lenteur, palmes | plus lent que la normale | vitesse non comparée | totale | aucun |
| Coup reçu, balle qui repousse, explosion | 1,5 au plus par coup | 10 blocs | × 6 | aucun |
| Véhicules | conduits par le serveur seul | rien à comparer | totale | aucun recul ; le volant répond après un aller-retour |
| Train en marche | déplacement par le serveur | budget de marche | 9 blocs de réserve (3,6 avant) | aucun jusqu'à 1,6 s de rafale (1,25 s en sautant) |
| Ascenseur | déplacement par le serveur | idem | — | corrigé (partie 4) ; utile seulement si un ascenseur est posé |
| Emotes | bougées par le joueur lui-même | idem | totale | aucun ; coupées en combat |
| Extraction, /spawn, arrivée | téléportation voulue | terrain prêt exigé | — | un pas refusé si le terrain arrive à peine : rare, compté dans `/diag` |

### Coupure ou serveur qui saccade

| Situation | Avant | Maintenant |
|---|---|---|
| Serveur à 10 TPS pendant 2 s | 0 recul | 0 recul |
| Coupure réseau de 1 s puis tout d'un coup | 0 recul | 0 recul |
| Gel ou coupure de 1,5 s en course + saut | 0,7 bloc perdu, puis figé un aller-retour | 0 |
| 2 s | 3,6 blocs (1,4 en course simple) | 0 |
| 3 s | 7,1 blocs (10 avec Vitesse II) | 0 |

### Coups de mêlée sur un joueur qui s'enfuit en courant (8 000 à 20 000 coups simulés par case)

Part des coups **justes sur l'écran de l'attaquant** mais refusés par le serveur :

| Arme | 30 ms | 60 ms | 120 ms | 250 ms |
|---|---|---|---|---|
| Batte de départ, machette, tuyau, hache, masse, poings, outils : avant | 13 % | 17 % | 25 % | 38 % |
| — maintenant | 0 % | 0 % | 0 % | 0 % (au plus 6 % s'il saute) |
| Couteaux et armes à vie : avant | 58 % | 69 % | 90 % | 100 % |
| — maintenant | 0 % | 0 % | 0 % | 15 % |
| Couteaux TaCZ : avant | 84 % | 92 % | 99,7 % | 100 % |
| — maintenant | 0 % | 0,3 % | 0,5 % | 42 % |

Un coup accepté par la nouvelle règle reste toujours sous la limite de l'anticheat (0,3 bloc de marge au pire, vérifié jusqu'à
400 ms et Vitesse II). À 250 ms, la mémoire de TaCZ s'arrête à 0,3 s : même limite que pour les balles.

### Délai entre l'appui et l'effet

| Action | Pour soi | Pour les autres |
|---|---|---|
| Marcher, courir, sauter | tout de suite | 170 ms + ping |
| S'accroupir, se coucher | tout de suite | moitié du ping de chacun + 100 ms environ ; le corps met 0,6 s à s'allonger, la zone touchable est basse tout de suite |
| Changer d'arme | tout de suite à l'écran | moitié du ping de chacun + 100 ms environ |
| Premier tir après un changement d'arme | temps de sortie de l'arme + aller-retour + 0 à 100 ms (voulu par TaCZ, aucun tir perdu) | — |
| Porte de Minecraft | tout de suite | moitié du ping de chacun + 50 ms |
| Porte de base | aller-retour + 25 à 75 ms | pareil |
| Plongeon | aller-retour + 100 ms au plus | — |
| Volant d'un véhicule | aller-retour + 50 à 150 ms | — |

**Ennemi qui court à 10, 50, 100 et 128 blocs** : même fréquence partout (10 positions par seconde, lissées), donc même
fluidité. Au-delà de 128 blocs, un joueur n'est plus envoyé du tout (choix : distance de vue 8). L'anti-triche « à travers
les murs » le fait apparaître en 0 ms sous 16 blocs, 50 ms au plus jusqu'à 32, 100 ms jusqu'à 64, 150 ms jusqu'à 128.

## 4. Défauts trouvés

| Gravité | Où | Ce qui arrivait | État |
|---|---|---|---|
| IMPORTANT | anticheat `check/combat/ReachCheck.java`, `SpartanEvents.java:86-98`, `Mitigation.java:80-82` | Batte de départ, armes de mêlée trouvées, poings, outils : frapper un joueur qui court est pris pour une triche de portée. Coup annulé, puis mêlée bloquée 3 s **dès la première fois**. La vitesse de la cible était lue à 0 une fois sur trois | corrigé : la marge suit le chemin que la cible vient de faire |
| IMPORTANT | armes `melee/PorteeMelee.java`, `ConeFilter.java`, `MeleeItemServeur.java` | Couteaux : le jeu joue le bruit du coup reçu (`CouteauxClient.java:173-179`), le serveur ne blesse pas : « coup fantôme ». Les balles suivent la cible en arrière dans le temps, pas la mêlée | corrigé : cible jugée aussi là où l'attaquant la voyait, jamais plus sévère qu'avant |
| IMPORTANT | armes `LocalPlayerCrawlMixin.java`, `AllongeServeur.java` | Couché qui descend une marche basse, de la neige, une rampe : son jeu le relève, le serveur le croit couché. Les autres le voient couché alors qu'il court, ses tirs partent du sol. 6 à 22 % des marches selon le réseau, une sur deux à 10 TPS | corrigé (serveur + jeu du joueur) |
| IMPORTANT (ressenti) | TaCZ `EntityKineticBullet.tacAttackEntity` | Chaque balle, même sans recul (109 armes sur 129), arrête net la victime : 0,34 bloc perdu au sol, 1,1 en l'air ; sous une rafale elle court à 52 à 64 % de sa vitesse et ses sauts repartent plus haut | corrigé ; choix du propriétaire (partie 7) |
| PETIT | noyau `MouvementsPretsMixin.java` | Gel ou coupure de plus de 1,4 s : ramené de 0,4 à 7 blocs, puis figé un aller-retour | corrigé |
| PETIT | armes `JambeCasseeServeur.java` | Saut jambe cassée puis gel de 0,6 à 1 s : remonté jusqu'à 3 blocs en arrière | corrigé |
| PETIT | noyau `no_impact.json` | Feu, radiations, poison, saignement, froid, faim, zone de la mort subite du ClashWar (`MatchCw.java:504`) : chaque dégât coupait la course | corrigé |
| PETIT | armes `AllongeClient.java` | Couché au moment d'une extraction ou d'un `/spawn` : icône « couché » qui reste, vu couché jusqu'au premier saut | corrigé |
| PETIT | monde `VoyageursServeur.java:109` | Train : marche refusée après une rafale de 0,65 s | corrigé (réserve 9 au lieu de 3,6) |
| PETIT | monde `CabineServeur.java` | Ascenseur qui monte : 32 à 59 reculs en marchant sur 20 blocs de montée (120 à 30 ms de ping) | corrigé : 0 en marchant, 7 à 10 en sautant |
| PETIT | anticheat `GardienServeur.java:370-374` | Le launcher n'a pas donné sa preuve 3 minutes après la connexion : expulsion, même en plein combat ; or quitter en combat tue et laisse le corps | **à appliquer** : attend la fin du combat, 2 minutes au plus |

### Retours en arrière possibles chez un honnête (tous ceux trouvés en lisant le code)

1. Gel ou coupure de plus de 1,4 s — corrigé. 2. Ascenseur qui monte — corrigé en marchant. 3. Jambe cassée + gel — corrigé.
4. Train + rafale de 0,65 s — corrigé. 5. Porte fermée par un autre au moment où l'on passe — inévitable, 0,7 bloc au plus à
120 ms. 6. Passage bas pris dans le même tick que l'accroupissement — rare, petit. 7. Pas vers un terrain pas encore arrivé
juste après une téléportation — rare, voulu. 8. Voulus, hors combat : train à l'arrêt qui écarte, porte de bunker qui pousse,
réanimateur placé à côté du blessé, casino, `/spawn`, zone VIP, téléportations.

### Expulsions possibles : aucune pour un déplacement ou un combat

Vol, vitesse, paquets en trop : pas d'expulsion (`allow-flight=true`, limite de 1 000 paquets par seconde, très loin). Frapper
une flèche ou un objet au sol expulse dans Minecraft : aucune de nos entités n'en est une. Sans réponse du joueur pendant 25 à
30 s, la connexion est coupée (normal). Il ne reste que les contrôles du launcher : jeu modifié, ou launcher muet (ligne « à
appliquer »). Trois défis d'intégrité sans réponse demandent 160 s de silence au moins : impossible en plein combat.

### Prouvé bon

- **34 formes de collision de nos blocs** (tous les modules livrés) : aucune ne dépend du côté, d'un réglage ou de l'heure ;
  celles qui lisent des données (pièces de base, échelle, portes de bunker, étagère à sacs) reçoivent les mêmes chez le joueur.
  Les changements de ce jour dans les bases ne touchent que la lumière et le clic, pas les murs.
- **Véhicules** : le serveur conduit seul, aucun recul possible ; se faire pousser par une voiture ne ramène pas en arrière.
- **Visée et cadence** (KillAura, AutoClicker) : un joueur honnête reste sous la limite (59° au pire pour 91° permis de près,
  et il faut trois écarts de suite) ; 20 clics par seconde permis.
- **Aucun effet, attribut ou élan retiré puis remis à chaque tick** par nos mods : pas d'effet élastique de ce côté.
- **Les portes ne se ferment jamais sur un joueur**, et l'anticheat n'enlève jamais un effet donné par nos mods.

### Ce qui reste incertain, et comment le savoir

- **Régions WorldGuard du serveur en ligne** : une région qui interdit l'entrée ou la sortie renvoie en arrière. Le dépôt ne les
  contient pas : `/rg list` puis `/rg info` sur la carte.
- **Part réelle des gels de plus de 1,4 s** le soir de l'ouverture : compter « moved too quickly » dans la console (une seule
  fois dans tous les journaux gardés jusqu'ici).
- **Réseau des vrais joueurs** : mes calculs prennent 5 à 20 ms de tremblement. Les alertes « Reach » avec une batte ou les
  poings diront si la marge suffit.

## 5. Pas logique ou à améliorer (sans urgence)

- Couché dans une rampe de base : on se relève à chaque petite marche, puis il faut attendre 4,5 s pour se recoucher.
- La position des autres pourrait partir 20 fois par seconde au lieu de 10 (ennemis affichés 25 à 50 ms plus tôt), mais il
  faudrait régler de nouveau les balles et la mêlée ensemble, et ces paquets doublent. **Pas avant l'ouverture.**
- L'ascenseur ne donne plus de recul, mais les autres voient les pieds des passagers un peu trop bas pendant la montée.

## 6. À nettoyer

- `spigot.yml:21` (`moved-too-quickly-multiplier`) ne sert à rien avec Mohist : un commentaire éviterait de le régler pour rien.

## 7. À décider par le propriétaire

1. **Une balle sans recul doit-elle ralentir celui qui la reçoit ?** Avant oui, par accident. Corrigé : non. *Conseil : garder.*
   Risque : un fuyard touché s'échappe un peu mieux ; les armes qui repoussent (fusils à pompe, M82…) et les explosions gardent
   leur effet.
2. **Un coup de couteau qui touche sur l'écran doit-il toucher pour de vrai ?** Corrigé : oui, comme les balles. *Conseil :
   garder.* Risque : celui qui s'enfuit, poursuivi par quelqu'un qui court aussi, peut être touché alors qu'il le voit encore
   à 4 ou 5 blocs derrière lui (3,5 à 4 avant). C'est la même règle que pour les balles, et la portée reste de 2 blocs sur
   l'écran de celui qui frappe. Si les joueurs s'en plaignent : baisser `portee_couteaux` (2 aujourd'hui) d'un quart de bloc.
3. **Y a-t-il un ascenseur sur la carte ?** Si oui, faire l'essai 7. Sinon, rien à faire.

## 8. À tester en jeu (deux joueurs, l'un avec 60 ms de ping ou plus)

1. **Batte ou poings** sur un joueur qui court : aucun coup « avalé », jamais 3 secondes sans pouvoir frapper.
2. **Couteau** en poursuite : chaque bruit de coup reçu enlève de la vie.
3. **Courir sous une rafale** d'arme automatique : la course continue sans à-coup.
4. **Se coucher**, descendre une rampe, de la neige et une trappe en rampant : l'autre joueur le voit debout quand il l'est, et
   ses tirs partent des yeux. Puis se coucher juste avant une extraction : debout à l'arrivée, plus d'icône.
5. **Couper le Wi-Fi 2 secondes** en courant et en sautant : pas de retour en arrière.
6. **Courir en feu, dans les radiations, en saignant** : pas de coupure de la course.
7. **Marcher dans le train** en marche (et dans l'ascenseur s'il y en a un).
8. **Sur le serveur** : `/rg list` (aucune région qui interdit l'entrée sur la carte), puis, après la première soirée, chercher
   « moved too quickly » et « moved wrongly » dans la console et les alertes « Reach » : il doit y en avoir presque zéro.
