# Audit avant l'ouverture (23/12) : par où commencer

Demande du propriétaire : « un gros audit sur tous les mods », puis « le plus important c'est les lags, le système de base
façon Rust et le PvP avec les armes […] faut passer plusieurs fois pour être sûr ».

**Comment** : trois passages par des relecteurs différents (15 rapports `b`, puis 8 sur les priorités `p`, puis une
contre-relecture des corrections `t`), des essais sur de vraies machines (banc de 150 faux joueurs, vrai jeu piloté par un
script), et la relecture des journaux du serveur en ligne. **Personne n'a joué à la main** : voir « Pas testé ».

## Verdict

- Le serveur en ligne est sain : 20 TPS, aucun plantage depuis le 28/10, aucune erreur de nos mods aujourd'hui.
- L'audit a trouvé **7 défauts bloquants pour un joueur sans droits** (cartes d'accès, C4, armoire coincée, plantage du serveur
  à la mise à terre, retour en jeu à l'intérieur d'une base, inscription en jeu qui expulse, validation des comptes à la main).
  Les six premiers sont corrigés dans la branche ; le septième est un choix du propriétaire.
- Le dernier trouvé, en vrai jeu : **un nouveau joueur sur dix environ** tapait `/register`, lisait « Inscription effectuée ! »,
  puis restait bloqué et se faisait expulser. AuthMe relisait sa mémoire avant qu'elle soit à jour : mémoire coupée
  (`caching: false`), et la fabrication refuse qu'on la rallume.
- Troisième passage (contre-relecture de toutes les corrections) : **rien de bloquant, rien d'important**.
- **Rien n'est encore en ligne.** Il faut une mise en ligne avec redémarrage avant d'ouvrir (environ 15 minutes).

## Avant / après, mesuré

| Quoi | Avant (en ligne) | Après (branche) | Comment |
|---|---|---|---|
| Travail du serveur à 150 joueurs, moyenne par tick (limite 50 ms) | 34,1 ms | **24,5 ms** | banc de charge, même processeur |
| 95 ticks sur 100 sous | 46,7 ms | **33,9 ms** | idem |
| Ticks trop longs (plus de 50 ms) en 5 minutes | 218 | **37** | idem |
| Pire tick quand on change de monde (100 joueurs) | 832 ms | **211 ms** | banc de charge |
| Grosse base qui apparaît près d'un joueur | 741 ms d'un coup | **2 ms par tick** | relevé en ligne, puis essai |
| Base abandonnée de 800 pièces qui s'écroule | 837 à 1 217 ms d'un coup | **9 à 14 ms par tick, pendant 2 s** | essai |
| Balles bien visées qui touchent un joueur qui zigzague (15 et 40 m, ping 0, 60 et 120 ms) | 94 % (deux mesures : 93 et 95) | **100 %** (288 sur 288) | vrai jeu, même script des deux côtés |
| Les mêmes, avec celles visées à 0,3 bloc près | 89 % (deux mesures : 88 et 90 ; pire cas 74 %) | **97 %** (pire cas 90 %) | idem |
| Balles bien visées sur un joueur qui court droit (15, 40 et 80 m, ping 0, 60 et 120 ms) | 98 % | **100 %** (288 sur 288) | idem |
| Balles passées à côté (0,6 à 0,8 bloc) comptées à tort comme touchées, course droite | 59 % | **43 %** | idem |
| Tir avec la touche de course tenue | 0 % des clics (certaines armes) | **96 à 100 %** | simulation, puis vrai jeu |
| Coups de couteau refusés sur un joueur qui court | 58 à 100 % | **0 à 15 %** | simulation |
| Clics de construction perdus | 1,7 à 7,2 % | **0 %** | simulation |

Le banc tourne sur une machine de GitHub plus rapide que le Ptero (processeur de 2013) : à 150 vrais joueurs, le Ptero sera
sans doute vers la limite des 50 ms. Conseil : commencer à 100 places et monter en regardant `/diag etat`.

Les images par seconde chez les joueurs ne sont **pas mesurées** sur un vrai PC : gain estimé +1 à +4 images à 60, et surtout
moins d'à-coups (première arme sortie, premier hélicoptère, casino, tenues : préparés en arrière-plan).

## Ce que les joueurs verront changer

PvP :
- une balle est jugée là où le tireur **voyait** sa cible, avec son ping mesuré en direct (celui de Minecraft peut se tromper de
  130 ms pendant 20 secondes après un seul à-coup). Revenir à l'ancien calcul sans redémarrer :
  `places_vues = false` dans `heralisz_tactical-server.toml`, puis `/recharger armes` ;
- on peut tirer la touche de course enfoncée ; une balle reçue n'arrête plus celui qui court ;
- les balles passent au travers du grillage militaire (30 098 blocs sur la carte : un abri de moins) ;
- recul jamais sous 30 % avec les accessoires ; munitions explosives retirées du M95 et de l'AWP ; flash 5 s au lieu de 12 ;
  SSG 08 à 20,8 partout ; MK14 plus forte ; chargeurs AK-47 et Type 81 à 40, RPK à 75 ; deux accessoires inutiles retirés.

Bases :
- une base coupée en deux par un raid se recolle quand on repose la fondation (comme Rust ; le 03/11, il avait été dit que la
  partie coupée s'use : **à confirmer**) ;
- une fondation étrangère isolée n'empêche plus de poser son armoire ; l'armoire peut être reprise après 15 minutes ;
- plus de message en anglais (« Hey! Sorry, but you can't place that block here. ») ni de fumée noire à chaque armoire, coffre,
  cœur ou C4 posé ; ailleurs, la zone protégée est annoncée dans la langue du joueur ;
- un seul mot par chose : l'objet s'appelait « Armoire à outils (Claim Block) », « Claim Block » ou « claim » selon le message, et le
  clan « groupe ». C'est maintenant partout **armoire à outils (TC)**, **base** et **clan**, dans les trois langues, tutoriel de Varga
  compris ;
- vitres et barreaux ne se posent plus pendant un raid ; la barricade est permise sur la carte et disparaît après 24 h ;
- cœur de clan contre un mur : le jeu dit enfin pourquoi c'est refusé (le poser au milieu d'une pièce) ; C4 en main, cliquer une armoire
  ennemie lance le C4 au lieu d'être refusé (sur un **coffre** ennemi, il s'ouvre : s'accroupir pour lancer) ;
- l'onglet Entretien de l'armoire est en verre comme les coffres.

Ailleurs : fumées d'extraction, caisses et épaves vues à 128 blocs au lieu de 40 ; messages de connexion en français et en anglais.

## À décider par le propriétaire

Avant d'ouvrir (conseil entre parenthèses) :
1. mise en ligne ce soir, avec redémarrage (oui) ; le site se met à jour en même temps ;
2. comptes du site validés tout seuls (oui : sinon chaque nouveau attend un clic du staff) ;
3. 100 places au début au lieu de 160 (oui ; `max-players` se change dans le panel, une mise en ligne n'y touche pas) ;
4. est-ce encore la bêta : loot ×1,5, prix −25 %, grade BETA en vente, textes « bêta » (conseil : garder les réglages la première
   semaine ; pour les textes et le grade, choisir avant d'ouvrir) ;
5. textures du décor (`b15_visuel.md`, images dans `maquettes/visuel_23dec/`) (oui pour les quatre lots de décor) ;
6. la base coupée qui se recolle (oui).

Peut attendre : tir en sautant aussi précis qu'au sol, grenades mortelles au contact, barreaux traversés par les balles, zombies vus
à 48 blocs au lieu de 38, brindilles qui s'usent, bases au fond de la mer, amendes LiteBans, exécutions finies jamais proposées,
nuits plus claires. Le détail et le conseil sont à la partie « À décider » de chaque rapport.

## Ordre conseillé

Ce soir : sauvegarde depuis le panel ; mise en ligne avec « redemarrer » ; « Journaux du serveur » ; les 20 minutes d'essai avec un
compte **jamais op** (`b12`, partie 8) ; `/salle liste` (au moins une salle verte, bleue et rouge) ; `/territoire liste` (un drapeau
par zone) ; dire aux joueurs d'installer le launcher ce soir.

Demain : `/wipe reouverture` et ses deux codes, `/saison fin <date>` si vous en voulez une, `/whitelist off`, `/event lancer largage
avec_points`. **Rien sur `main` pendant la soirée.** En cas de souci : fiche réflexe de `b13`.

## Côté fabrication et outils

- La mise en ligne dépendait d'un seul site pour une bibliothèque (JOML) : il a refusé un téléchargement ce soir, ce qui aurait
  bloqué une mise en ligne. Une deuxième source, contrôlée de la même façon, est ajoutée (`serveur.yml`, `branches.yml`).
- `/diag mesure` comptait aussi les entités déjà disparues : les balles y étaient annoncées 18 fois trop lourdes (9,45 ms au lieu de
  0,53). Le staff aurait cherché le lag au mauvais endroit : corrigé.
- GitHub affiche 23 alertes de sécurité : elles viennent des outils qui **fabriquent** le launcher, pas de ce que reçoivent les joueurs. Une
  seule bibliothèque livrée est concernée (mise à jour du launcher, gravité moyenne : une comparaison de versions lente). À mettre à
  jour après l'ouverture, rien d'urgent.

## Pas testé

- Aucun essai à la main, aucun essai à deux vrais joueurs, aucun essai sur le Ptero.
- Les images par seconde sur un vrai PC de joueur.
- Le vrai WorldGuard du serveur (ses régions ne sont pas dans le dépôt) : première chose à essayer, une carte d'accès avec un
  compte jamais op.

## Les rapports

| Passage | Rapports |
|---|---|
| 1. Tous les mods | `b1` bases et récolte, `b2` boutique, `b3` `b4` monde, `b5` armes et équipement (et son tableau), `b6` clans et événements, `b7` PNJ et économie, `b8` loot et bunker, `b9` survie et ClashWar, `b10` anticheat, voix, emotes, `b11` noyau, interface, launcher |
| 1. Vues d'ensemble | `b12` joueur sans droits, `b13` jour de l'ouverture, `b14` images par seconde, `b15` visuel |
| 2. Les priorités | `p1` balles, `p2` fluidité en combat, `p3` équilibre des 116 armes, `p4` déplacements et mêlée, `p5` règles des bases, `p6` bases fluides, `p7` à-coups du serveur, `p8` à-coups du joueur et réseau |
| 3. Contre-relecture | `t1` armes, `t2` bases, `t3` noyau, `t4` reste |
