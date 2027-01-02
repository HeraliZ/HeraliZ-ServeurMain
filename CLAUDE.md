# HeraliZ v2 — règles du projet

Serveur Minecraft **DayZ** (Forge 1.20.1 / Mohist) : survie, loot, armes TaCZ, zombies, clans, bases, events, ClashWar.
Le plan d'ensemble et l'ordre des travaux sont dans `ARCHITECTURE.md` : le lire avant de commencer.
L'ancien dépôt reste dans l'historique Git (avant le 26/10) : on y pioche, on n'y revient pas.

Les propriétaires ne sont pas développeurs : leur répondre en français simple, sans jargon, avec des questions courtes
quand un choix leur revient.

## Règles d'or

1. **On modifie les sources** (`modules/<module>/src/...`) puis on refabrique. Jamais de retouche dans un jar.
2. **Fabriquer et vérifier avant de livrer** : `python outils/construire.py [modules]` puis
   `python outils/verifier.py [modules]` (0 problème exigé).
3. **Aucun prénom, pseudo, mail, chemin de PC, mot de passe, clé ou adresse de serveur** dans le code ou les fichiers.
   L'auteur de nos mods est **HeraliZ**. Seule adresse permise : `play.heraliz.fr`.
4. **Jamais notre nom sur le code des autres** (TaCZ, Curios, cfm, GeckoLib, Backpacked, HBM, LR Tactical, Emotecraft…),
   jamais retirer leurs licences ni leurs crédits.
5. **Pas de test en jeu par Claude** : les propriétaires testent. Chaque compte rendu dit ce qui n'a PAS été testé.
6. **Contenu visuel nouveau** (modèle, arme, interface importante) : rendus validés par le propriétaire d'abord.
7. **La carte se construit sur le serveur** (monde `dayz_map`) : on ne touche jamais aux fichiers du monde.
8. **Identifiants figés** : les identifiants des blocs, objets et entités posés sur la carte ou gardés dans les
   inventaires (`heraliz_decors:…`, `heralisz_utils:…`, `heraliz_loot:…`, `crac:…`, `cfm:…`…) ne changent jamais, même si
   leur code change de module. Même règle pour les clés de données lues par plusieurs mods (`heralisz:combat_jusqua`,
   `heralisz:en_match`, `HeraliszMatch`).
9. **Mise en ligne par GitHub** (depuis le 26/10) : un envoi sur `main` fabrique, contrôle et met à jour le Ptero
   (`.github/workflows/serveur.yml`, secrets GitHub injectés à l'envoi : jamais de secret dans un fichier). Une
   branche de travail est seulement fabriquée et contrôlée (`branches.yml`). Guide : `docs/MISE_EN_LIGNE_GITHUB.md`.

## Organisation

```
modules/<module>/      un jar (qui peut regrouper plusieurs mods), sources coupées en trois :
    src/commun         enregistrements, paquets, état synchronisé, API lues des deux côtés
    src/serveur        ce qui décide : IA, règles, dégâts, butin, commandes, sauvegardes, data/
    src/client         l'affichage : rendus, HUD, écrans, sons, assets/
settings.gradle        la fabrication unique (un include par module)
gradle/module-coupe.gradle   fabrication commune des modules (sources, mixins, trois jars)
libs/                  jars des autres auteurs utiles à la compilation (une seule copie de chaque)
serveur/               configs, plugins, mods des autres auteurs, gunpacks (ce qui va sur le Ptero)
outils/                fabrication, contrôles, générateurs
```

Les modules (dossier → mods qu'il contient) :

| Module | Contenu |
|---|---|
| `noyau` | heraliz_noyau : état du joueur, règles du combat, kit d'interface |
| `armes` | heraliz_tactique (+ LR Tactical, GPL) : TaCZ, mêlée, soins, grenades, camos |
| `equipement` | heraliz_armory, heraliz_composants : armures (24/12, choix du propriétaire : dix tenues complètes de 8 pièces, toutes différentes, deux par rareté de Commun à Légendaire, aucune Unique ; les treize autres retirées, identifiants gardés : `outils/donnees/objets_retires.json` « tenues » et `SetDef.RETIREES`, à tenir à jour ensemble, puis relancer `outils/loot_armes.py` et `outils/marchands.py`), combinaisons, composants |
| `sacs` | backpacked (Backpacked de MrCrayfish, LGPL) |
| `loot` | heraliz_loot : conteneurs, rotation, raretés |
| `bunker` | heralisz_bunker (+ HBM Modernized, GPL) : portes, cartes d'accès, salles à carte |
| `monde` | heralisz_utils (+ carte, corps, ping, usure, véhicules), heraliz_decors, heraliz_extraction, airstrike |
| `recolte` | heraliz_recolte : tous les arbres modelés de l'île se coupent et repoussent à une autre place, à moins de 10 blocs de la leur (`serveur/arbres/Ailleurs` ; `rayon`, `rayon_max`, `ecart_troncs`, `marge_base` de `recolte.json`), jamais contre une base ni devant un joueur ; `/recolte arbres retablir` et `/wipe tout` remettent la forêt d'origine (données `heraliz_arbres.dat`, aucun parcours de tous les arbres), gisements de pierre et de métal, hache-pioche de survie (barème : `serveur/config/heraliz_recolte/recolte.json`) |
| `survie` | reanimation : joueurs à terre, réanimation, exécutions |
| `clans` | heraliz_clansetbases (clans, hérals, saison, territoires) |
| `bases` | crac : bases des clans façon Rust |
| `events` | heraliz_boss : les 5 boss — **mis de côté pour l'ouverture** (fabriqué, livré nulle part : `MODULES_DE_COTE` de `outils/construire.py`) |
| `clashwar` | heraliz_clashwar : tournoi des clans |
| `evenements` | heraliz_evenements : Directeur d'événements (planning, annonces, journal), événements de la carte (largage public toutes les 3 h 30…) et objets d'événement à revendre à Mila (identifiants figés `heraliz_evenements:dossier_classe`, `mallette_scellee`, `disque_dur_militaire`) ; contrat : `docs/EVENEMENTS.md` |
| `pnj` | heraliz_quetes : Varga, quêtes, marchands, recycleur (écran à barre de progression et aperçu ; règles écrites par `outils/recyclage.py`) ; recycleur de la carte (`heraliz_quetes:recycleur_carte`, figé) : contenu partagé comme un coffre, gardé hors du monde (`heraliz_quetes/recycleurs/`), profil « carte » (+10 %) ; bourse de hérals (`heraliz_quetes:bourse`, figé) : les hérals gagnés sur la carte, revendus à Mila, registre anti-copie `heraliz_quetes/bourses/` (`serveur/Bourses`) |
| `boutique` | heraliz_grades, heralizcasino, heralizcrates |
| `emotes` | heraliz_emote (+ Emotecraft, Player Animator) |
| `voix` | caracrea : créateur de personnage, voix de proximité |
| `interface` | heraliz_interface, dayzhotbar (joueurs seulement) |
| `anticheat` | spartan (toujours un jar à part) |
| `banc` | heraliz_banc : bots de charge, **jamais livré avec le serveur normal** (`livraison/banc/`) |
| `capture` | heraliz_capture : joue un script dans un vrai client et fait des captures, **jamais livré** (`outils/client_essai.py` sur un PC, `outils/jeu_essai.py` et le workflow « Vrai jeu automatique » sur GitHub) |

Les mods qui contiennent du code d'autres auteurs (sacs, bunker, armes, emotes, voix, anticheat) restent des jars à part :
leurs licences ne doivent pas s'appliquer à notre code.

- Un module dépend d'un autre par `compileOnly project(path: ':<module>', configuration: 'devComplet')`.
- Pièges déjà payés (24/12) : pas de données du monde principal pendant le chargement d'un tronçon (`overworld()` est nul au tout premier démarrage : à faire au premier tick) ;
  dans une commande, jamais un mot fixe et un argument du même nom côte à côte (`/warp nom` avalait `/warp <nom>`, qui n'a jamais marché).
- Le compilateur interdit à `commun` de voir `client` ou `serveur` (méthode : `docs/METHODE_CLIENT_SERVEUR.md`).
- Une classe avec de la logique est coupée en `X` (commun) + `XServeur` ; on la crée par son type ou son usine, jamais
  par `new X(...)`.

## Le noyau (`modules/heraliz-noyau`)

Ce que tout le serveur partage :
- **`fr.heraliz.noyau.api.CombatTag`** : tag de combat de 15 s en PvP ; clé `heralisz:combat_jusqua` du joueur ;
- **`Matchs`** : en match, partie, équipe, spectateur (branché par ClashWar) ; clé `heralisz:en_match` ;
- **`ATerre`** : joueur à terre (Réanimation) ;
- **`EtatClient`** : état côté joueur (combat, en match) ;
- **`Portes`** : portes qui s'ouvrent au clic droit (Minecraft, plus celles déclarées par CRac et le bunker), ouvertes
  avec une arme en main (Tactique, `PortesEnMain`).
- **`Notifs`** (serveur) et **`client/Bandeaux`** (joueur) : le style commun des messages à l'écran (bandeau de verre,
  trait de couleur, titre gras 6 et texte 5,5 ; `client/kit/Bandeau`) : pile à droite de l'écran, et la barre d'action
  de tous les mods au-dessus de la barre d'objets (`BarreActionMixin`).
- **Diagnostic** (`serveur/diag`) : `/diag profil` remplace spark, retiré (mod, fichier:ligne, arbre des appels, temps par système,
  pendant et entre les ticks ; `diag/profil-<date>.txt`, noms lisibles par `outils/diag_noms.py` et le workflow « Lenteurs
  du serveur », qui peut aussi le lancer), rapports de blocage automatiques ; guide : `docs/GUIDE.md` section 10.

Enregistrement de la carte (24/12) : `TronconEnAttenteMixin` et `TronconEntierMixin` empêchent qu'un tronçon relu pendant son
écriture soit enregistré coupé (défaut de Minecraft 1.20.1 ; au pire, un trou dans la carte). Ne jamais les retirer ; essai :
`ci_allers_retours.json`, compteur dans `/diag etat`.

Côté serveur, un objet de mod sans effet sur les blocs est jugé par WorldGuard comme une main vide
(`serveur/interactions/ClicObjetBukkit`) : sans ça, portes, nourriture et soins étaient refusés en visant un bloc.

Le noyau porte aussi les règles du combat : déconnexion en combat = mort, commandes refusées en combat, à terre et sur
la carte (`serveur/defaultconfigs/heraliz_noyau-server.toml`), pas de tir à terre, et le kit d'interface « style
clan » (`fr.heraliz.noyau.client.kit`). Ces classes sont lues par réflexion par d'autres mods : **ne jamais les renommer**.

## La nouvelle île (`outils/ile`, 24/12)

La carte de loot est écrite par des programmes et refabriquée par GitHub (`ile.yml`, Release `carte-ile`) : jamais de retouche à la main dans le monde.
Vue d'ensemble : `ARCHITECTURE.md` section 7 ; règles et goûts : `outils/ile/LISEZMOI.md`. Le 28/12 au matin, les villes et hameaux de l'ancienne carte ont été repris en entier (`outils/ile/anciennes/greffer.py`) ; le soir, le propriétaire n'en a plus voulu (« je veux pas les villes en entier, juste les bâtiments, et après on met nos routes : la structure des anciennes villes était horrible » ; « un bâtiment orange et gris, ça me fait serrer le poing ») : la pose d'une ville entière est éteinte par défaut (`HZ_GREFFES=toutes` pour la revoir), et, depuis le 29/12, les bâtiments de toutes les villes, des hameaux et des zones sont ceux de l'ancienne carte, posés un par un sur nos rues et recolorés (`anciennes/catalogue.py`, `couleurs.json`, `villes/_anciens.py` ; planches `maquettes/batiments_anciens_28dec/` ; retour aux bâtiments fabriqués : `HZ_ANCIENS=0 HZ_VILLES=villes/fabriques` ; après tout changement : LISEZMOI, « Bâtiments de l'ancienne carte ») : jamais un modèle à toit troué, hameaux en maisons et granges à toit en pente, ni militaire ni industrie dans une rue d'habitation ; piège des couleurs : dans le pack du jeu, le béton gris a des côtés en brique rouge (`couleurs.py restes`). Restent neufs les lieux qui portent du jeu (gares, bunkers, barrage, observatoire, château, mine, quais, salles à carte, recycleurs…), la prison, Vertigny, la médina de Mirage. Revue de logique du 29/12 (juge bloc par bloc, programmes `outils/ile/revue/`, à relancer après chaque fabrication : `revue/tout.py`), règles apprises : grillage d'enceinte de 3 blocs au moins (`enceinte.py`), plus aucune épave de voiture d'une case (`epaves.py` : la voiture accidentée pleine taille ou rien), jamais de gravier ni de sable au-dessus du vide, rien contre une porte et meubles dos au mur dans les bâtiments fabriqués (`regles.py`), une seule matière par mur dans les anciens (`anciennes/couleurs.py unifier`, damier refusé), modèles sortis du catalogue dans `anciennes/ecartes.json` (plus, d'office, ni porte ni pièce close, étage à ciel ouvert) ; le soir : épaves variées avec ce qui existe (au plus une sur quatre à fouiller, casses et parkings seulement), lits et meubles larges poussés au mur et conteneurs entiers dans tout bâtiment (`regles.finir`), brèches d'enceinte voulues listées dans `revue/breches.json` ; jamais vu dans le vrai jeu (`ci_revue_corrections.json`). Vu dans le vrai jeu le 29/12 (`ci_batiments_anciens.json`, 52 vues, planche `maquettes/batiments_anciens_28dec/en_jeu.jpg`) ; le rouge brique de quelques murs de jardin et le soubassement brun-rouge d'un hangar de l'aérodrome ont été corrigés ensuite (murs de jardin brun sombre, soubassement gris en zone militaire ou industrielle), pas encore revus dans le vrai jeu. Images par seconde de cette version, même partie (`ci_villes_fps.json`, 29/12, machine plus lente) : forêt témoin 17,9 et 18,3, mine neuve 17,2, Bellerive 15,1 et 16,7, Port-Margot 24,9 et 21,6, Gaz 21,5 et 22,7, Radio 31,0 : pas plus lourd que les villes entières, rapporté à la forêt. Villes entières vues dans le vrai jeu le 28/12 (`ci_villes_anciennes.json`, planche `maquettes/villes_anciennes_28dec/en_jeu.jpg`) ; images par seconde dans la même partie (`ci_villes_fps.json`) : forêt témoin 22,1 et 22,6, mine neuve 17,2, Bellerive 17,3 et 17,4, Port-Margot 23,8 et 24,9, Gaz 22,6 et 25,9, Radio 26,5 : une ville reprise ne coûte pas plus qu'un lieu neuf. À chaque version livrée, recopier dans le mod les tracés de
`pour_le_mod.tar.gz` (lignes de route, rails), toujours AVANT de lancer des photos : sinon trottoirs et lignes manquent par endroits. Après un nouveau meuble : `python modules/loot/outils/meubles_fouillables.py`. Plus aucun arbre en blocs de
feuilles, ni damier, ni toit orange, bleu ou vert (refusés par le propriétaire). Terrains de clan (02/01) : 66 places fixes écrites par l'île (`outils/ile/donnees/terrains.json`, `villes/zx_terrains.py`, contrôle
`revue/c8_terrains.py`, fichier du serveur `serveur/config/crac/terrains.json` ; identifiants `t01`… figés : ne jamais relancer « placer » une fois la carte en ligne ; jamais vu dans le vrai jeu).

## Événements et points de saison

Le but du serveur est le **classement des clans** : tout événement, toute nouvelle activité rapporte des points de saison.
Avant d'ajouter un événement, suivre la liste de branchement de **`docs/EVENEMENTS.md`** (points via `SaisonApi`, ligne
dans `saison/SaisonVue.bareme()` pour l'onglet Saison, annonces, loot, objet d'événement, textes, perfs, tests).

## Textes et interfaces

- Jamais de texte en dur : clés dans `assets/<modid>/lang/` en **français** (référence), **anglais** et **russe**.
  Côté serveur : `Component.translatableWithFallback(clé, texte français, args...)`.
- Style de toutes les interfaces : celui des écrans de clan (verre, DM Sans, texte net à sa vraie taille). Exceptions :
  inventaire, fouille du loot et sacs (style DayZ de base), machines du casino.
- Message d'information à l'écran (quête, vente, extraction, clan, gain...) : toujours un bandeau du noyau (`Notifs`
  côté serveur, `Bandeaux` côté joueur ; maquette validée `maquettes/notifications/`), jamais un panneau ou un titre à
  part, ni une ligne de chat pour une information du moment.
- Texte net : une police par taille (copie de `ui_bold.json` en changeant `size`), jamais `pose().scale` ni `Ui.gros` sur
  du texte ; `outils/polices_nettes.py` règle l'oversample (plafonné pour les grandes tailles) ; outils de dessin net :
  `fr.heraliz.quetes.client.kit.Net`. Symboles ☢ ⚠ ❄ ✔ ✓ ✖ ✕ ☠ ★ ✦ ▲ ▼ ▶ ◀ ■ ● ◆ : police `symboles.ttf` du noyau
  (mesures de DM Sans, `modules/noyau/outils/symboles_police.py`), ajoutée à chaque police par
  `outils/polices_partagees.py` ; un autre caractère absent de DM Sans (▾…) sort en police pixel, trop bas : l'ajouter à
  `symboles_police.py` ou utiliser ← → ↑ × ›.
- Couleur du nom d'un objet = sa rareté HeraliZ (`raretes.json`), mise par Loot dans l'infobulle et au-dessus de la barre
  (`fr.heraliz.loot.client.NomsRarete`) : un nouvel objet reçoit sa rareté là, pas une couleur dans `getName` ni une
  rareté de Minecraft (Épique = rose).
- Contrôle en jeu : captures automatiques dans un vrai client (`docs/AUDIT_UI.md` : `outils/client_essai.py`, mod
  `modules/capture` jamais livré, scripts `outils/capture/scripts/`). Serveur d'essai local seulement : sans AuthMe, lancer
  avec `-Dheraliz.essai.sansAuthme=true` ET `server-ip=127.0.0.1` (jamais sur le Ptero).

## Goûts du propriétaire (visuel)

- Armures (24/12) : réalistes, façon DayZ, jamais futuristes ni chevaliers ; près du corps, couleurs franches, le regard du joueur visible, une
  histoire par tenue (police, ranger, neige…). Montrer chaque pièce séparée, puis la tenue portée, à côté de celle d'aujourd'hui. Le Titan ne
  revient pas.
  Style validé le 24/12 à 20 h sur Citadin et Ours (`maquettes/armures_24dec/planches/essai_deux_tenues.jpg`) : pixels à la taille de la peau, couleurs franches,
  un signe reconnaissable par tenue, la rareté lue à la carrure ; les huit autres suivent ce modèle.
- Skins d'armes (24/12) : propres comme dans CS ou Call of Duty, jamais de morceau en 3D autour de l'arme ou du sac. Une idée par skin,
  des zones calmes, canon, poignée et petites pièces en métal (`seconde()`). Méthode : `docs/SKINS_PROTEGES.md`, collection :
  `maquettes/skins_24dec`. Les skins de couteaux lui conviennent.
- Interface pendant le jeu (24/12, 19 h) : rester dans la direction artistique de Minecraft (« un truc MC, avec les cœurs »), en pixels ; la craie
  (`dayzhotbar.client.JaugeArt`) et les styles trop modernes ne lui plaisent plus pour la vie et la nourriture. Choisi en images (24/12, 19 h 15) :
  cœurs et boîtes de conserve en pixels avec le chiffre au bout, barre d'objets façon Minecraft (ces deux-là remplacés le 28/12, voir plus bas), carte M « vue du ciel » avec contour rouge des zones
  interdites à la construction, les deux bunkers jamais montrés sur la carte. Arbres : feuilles ajourées, vraies branches.
- **Demandes du 28/12** : barre d'objets d'avant le 24/12 remise (cases penchées à la craie, `HotbarOverlay`), vie et nourriture en deux capsules lisses, croix et
  couverts blancs, petite police (`Capsules`, « excellent » ; cœur et canette en pixels refusés, cœurs gardés en option, `gaugeStyle`). Plein jour 15 % moins clair (`clarte_jour` de `heraliz_affichage-server.toml`) et sols plus sombres (`modules/monde/outils/sols_clarte.py`, à relancer si une image de
  sol est refaite). Île gardée, mais montagnes bien plus basses, moins pentues, arrondies : version D choisie (« collines rondes », `maquettes/relief_28dec`, `outils/ile/terrain/collines.py`) ; en voyant les photos du jeu (28/12, 14 h) : encore trop haut, « c'est une falaise, c'est un pic », il veut « vraiment des sortes de mini collines » : plus aucune butte ni falaise (`outils/ile/terrain/buttes.py`). Le soir (28/12, 15 h) : « il faut jamais vraiment des vrais pics de montagne », mais « des sortes de sphères qui montent un peu, un peu plat, et qui redescendent » ; « c'est très chiant, les reliefs » : le piton du Bunker du Pic est devenu un dôme bas dans une colline douce. Comme ses photos montraient encore une falaise de roche, le massif est enterré depuis le 29/12 dans une large colline d'herbe écrite dans le terrain (`terrain/dome.py`), roche seulement autour de la porte (jamais vu dans le vrai jeu). Trous laissés par ces retouches au bord de l'eau comblés (`terrain/cuvettes.py`, à relancer après toute retouche du relief). Les deux falaises de bord de mer qui restaient, sous les éoliennes du nord et sous le Silo, sont fondues depuis le 29/12 (`terrain/cotes.py`, relançable : le plateau des éoliennes a descendu de 15 blocs, le Silo garde sa hauteur et seule sa côte descend ; planche `maquettes/relief_28dec/cotes_avant_apres.jpg`, captures `ci_cotes.json`, jamais vu dans le vrai jeu). Revue du terrain du 29/12 (`maquettes/revue_29dec/terrain_rapport.md`), passes relançables et sans liste d'endroits, dans cet ordre : toute la côte (`terrain/cotes.py tenir` puis `partout` : plus de falaise au bord de l'eau hors du bâti, rive de la prison comprise), accidents des terres (`terrain/accidents.py` : marches, colonnes, trous, ravines, ruisseaux en fente), limites de matières mêlées (`terrain/raccords.py`, une seule fois par version), bosquets des étendues nues (`terrain/bosquets.py semer` après un plan, liste `terrain/bosquets.json` : moins de 1 % d'arbres en plus), aiguilles en mer devenues îlots bas ; chiffres `python terrain/revue.py mesurer`, détail dans le LISEZMOI. Règle apprise : avant de fondre un relief, tout lieu à hauteur écrite doit être dans le bâti tenu (sinon il reste en l'air) ; les routes suivent le sol, la voie ferrée et les ponts non. Planche `maquettes/revue_29dec/terrain_avant_apres.jpg`, captures `ci_revue_terrain.json`, jamais vu dans le vrai jeu. Pour tout nouveau lieu : une bosse ronde, jamais un pic. Un conteneur fouillé reste ouvert jusqu'à son remplissage (`Fouilles`, état
  `fouille` ; un conteneur n'y passe que s'il a un modèle ouvert). Masque à gaz, ghillies et brassards lui plaisent : ne pas y toucher.
- **Personnages (28/12)** : zombies façon « L'Éventré » (os, côtes, crâne visibles) : « exactement ce qu'il nous faut, il en faut plein » ; doigts fins, jamais en pavés, plus adultes, corps
  toujours en blocs ; démembrement voulu (chair qui part, os, jambe cassée, sans tête il marche encore). PNJ façon MMO RPG avec gestes et vraie bulle dessinée : validé. Joueur : créateur à
  refaire entièrement, peinture très nette et peu pixelisée (yeux, nez, coupes propres), sans être réaliste. Sang : sombre, presque brun, dégoulinant, jamais rouge vif.
- **Zombies, suite (28/12, 10 h)** : la famille de L'Éventré lui plaît ; il en veut 20 à 30, différents selon la zone (bord de l'eau, sable, zone radioactive, militaire, police, prison, gardiens, forêt, citoyens), et
  des animaux sauvages zombies (chèvre, mouton, bouc, gazelle, cerf, chien…). Démembrement sur tout le corps (mains, bras, cou, torse, jambes) : chaque tir détruit l'endroit précis touché, sauf sous une protection
  (un casque sauve la tête) ; blessures variées (un coin de crâne creusé, pas seulement « la tête manque net »). Maquettes : `maquettes/zombies_28dec`. Les mains des PNJ et du nouveau personnage ne lui plaisent pas
  (à reproposer : `maquettes/mains_28dec`).
- **Retours du 28/12, 12 h** : personnage et créateur « bien, mais trop clean, trop nets, trop propres : on n'est pas dans DayZ » : formes nettes gardées, mais peau, cheveux et vêtements de survivant (grain, saleté, usure,
  couleurs sourdes), PNJ compris. Bâtiments de la nouvelle île : il n'en veut pas tels quels (objets posés devant les portes ou en travers du passage, toits « cassés » en demi-dalles et escaliers, trous dans les toits, style pas
  cohérent par zone). « Tous nos anciens bâtiments étaient bons » : reprendre les bâtiments, voire les villes entières, de l'ancienne carte (Release `carte-loot`, « Île 4 ») et les poser sur le nouveau terrain, en changeant les blocs
  qui ont changé. Il a dit aussi : « ne me demande pas de retour, prends les meilleures idées » (toujours rien sur `main` sans son accord).
- **Retour du 28/12, 22 h, sur les villes reprises entières** : « je veux pas les villes en entier, je veux vraiment juste les bâtiments, et après on met nos routes et tout : la structure générale des
  anciennes villes était horrible ». Donc : le plan des villes de la nouvelle île (routes, rues, parcelles) reste, seuls les bâtiments viennent de l'ancienne carte, posés un par un sur nos parcelles. Et leurs
  couleurs sont à revoir : « quand je vois un bâtiment orange et gris, ça me fait serrer le poing » (toits et briques orange sur murs gris) ; toujours aucun toit orange, bleu ou vert.
- **Sur la branche de travail depuis le 28/12, jamais essayé par un joueur** : 28 zombies par zone et démembrement précis (`fr.heralisz.utils.zombies`, générateur `modules/monde/outils/zombies_28dec/`, réglages `heraliz_zombies-server.toml`,
  retour à l'ancien : `zombies_nouveaux = false`) ; neuf animaux zombies (chèvre, bouc, mouton, gazelle, cerf, chien, loup, sanglier, vache : une entité `heralisz_utils:animal_zombie`, à figer à la mise en ligne ; `fr.heralisz.utils.zombies.animaux`, générateur `fabriquer_animaux.py`, réglages et retour en arrière `"actif": false` de `serveur/config/heraliz_zombies/animaux.json` ; un animal prend la place d'un zombie, tête et pattes seulement pour le démembrement ; livrer `monde`, `loot`, `clans` et `armes` ensemble) ; nouveau personnage « survivant », créateur refait (`com.caracrea.perso2`, générateur `modules/voix/outils/perso_28dec/`, retour : `newCharacter = false`) ; PNJ avec gestes et bulle crème
  (`modules/pnj`) ; train à l'intérieur soigné (`TRAIN_INTERIEUR` de `modules/monde/outils/train/fabriquer.py`). Choix pris pour lui : hommes seulement, bulle crème, intérieur 1 et extérieur A du train. Mains (28/12, 13 h) : la main à vrais doigts (J4) est « beaucoup trop réaliste » ; il veut bien plus simple : le bout du bras en bloc de Minecraft, trois traits (`MAIN_JEU = "BLOC"` de `generer.py`).
- ClashWar (24/12, 19 h 30) : arènes et salle d'accueil « assez simples mais propres » : un plan compris en dix secondes, peu d'objets, trois ou quatre
  matières par lieu, sols nets, lumière égale ; les quatre arènes et la salle d'accueil sont validées en images. Jamais de sable ni de gravier au-dessus du vide.
- Forêts (26/12) : nouveaux feuillages validés partout (branches visibles, ciel à travers, neige posée sur les branches), et des bosquets de fourrés entre les
  arbres pour casser les longues lignes de tir (« qu'on se fasse pas tirer dessus à l'autre bout de la map ») : en forêt, jamais une vue libre sur toute la portée.
  Les 17 fourrés (`heraliz_decors:arbre_…`, figés, validés en images le 26/12) sont écrits par `modules/monde/outils/rue/sousbois.py` : ils cachent un joueur, joueurs, zombies et balles les
  traversent ; coût mesuré à part par `ci_foret_fourres.json`.
- Textures (26/12) : « un très beau modèle avec des textures moches, ça rend moche » ; il refuse le lisse, le gris et le « très Minecraft » (ancien train, premier essai du cargo). Règle : `docs/visuel/REGLE_TEXTURES.md`
  (image fine, matière vraie cuite, couleurs franches, usure logique, vitres transparentes avec un vrai intérieur derrière). Toujours un échantillon en gros plan validé avant de généraliser.
- **Rester dans la direction artistique de Minecraft** (26/12, 18 h 20) : « faut garder le style Minecraft, surtout pour les zombies, sinon au pire on refait un jeu ». Personnages, zombies et soldats toujours en blocs, avec des
  textures en pixels ; les zombies sculptés réalistes sont refusés, on garde ceux du jeu, dans la cinématique aussi. La finesse des images sert aux objets et aux décors, jamais à quitter ce style.
- **Modèles 3D légers** (26/12) : « qu'il fasse vraiment pas laguer du tout » (train, avions, véhicules, navire). Une version de loin pour tout gros modèle, le nombre de faces annoncé à chaque lot, et le coût mesuré dans le vrai jeu avant toute mise en ligne.
- Outils en main : grands à l'écran, tenus à deux mains, sous le panneau de quête (`GestesOutils`, généré par
  `modules/recolte/outils/outils_v2/gestes.py`).

## Performances (priorité)

- **Zéro lag** (condition du propriétaire, 24/12) : une nouveauté visuelle ne va en ligne que si elle ne fait perdre aucune image par
  seconde. Le prouver dans le vrai jeu, sur la même machine : option `avant_apres` de `outils/jeu_essai.py` (`ci_fluidite.json`, étapes
  `mesurer`), avec son témoin (`ci_fluidite_temoin.json` : les machines de GitHub varient de 25 %, et le ciel ou la météo changent d'un
  passage à l'autre) ; pour un interrupteur, alterner dans la même partie (`ci_arbres.json`). La brume est tirée au sort par le serveur : `jeu_essai.py` la fixe
  (`brume leger 0`), sinon deux parties ne se comparent pas.
- Rien ne tourne pour rien : un système sans travail sort tout de suite de son tick (exemple : ClashWar hors tournoi).
- Casino (28/12, `ci_casino_fps.json`) : comparer les « sans_peinture » entre elles (travail du processeur) ; près des machines, tout l'écran était refait à chaque image. L'étape
  « creations » de Capture comptait à tort, dans son premier relevé, toute la mémoire créée depuis le lancement (corrigé) : ne pas croire ses anciens chiffres énormes.
- Pas d'allocation par tick dans les boucles chaudes ; pas de parcours de tous les joueurs ou entités à chaque tick.
- Ce qui peut être une donnée (loot, prix, zones, réglages) va dans un fichier rechargeable plutôt que dans le code.
- Armes TaCZ (24/12) : le modèle de chaque arme est mis à plat une fois et gardé (`fr.heralisz.camo.client.maillage`), et l'animation
  de rotation des joueurs armés n'est plus relancée à chaque image (`FonduRotation`). Retour au dessin de TaCZ sans nouvelle version :
  `[affichage] dessin_armes = "ORIGINE"` puis `/recharger armes` (tout le monde), `/dessinarmes origine` (un joueur). Icône de HUD
  immobile : `FormesGardees` du noyau, jamais retracée à chaque image.
- **Bloc à beaucoup d'états** (24/12) : WorldEdit garde une entrée par état ET par valeur de chaque propriété. Une seule propriété de 2 821 valeurs (`heralisz_utils:corps`)
  occupait 1,9 Go en permanence sur le serveur. Au-delà d'une cinquantaine de valeurs, couper en petites propriétés (`CorpsBlock` : 15 × 14 × 14).
  Même chose pour les grands arbres (`Arbre.COUPURE` : `case` + `dizaine` au-delà de 50 cases) : changer cette écriture oblige à livrer le mod et l'île refabriquée ensemble.
- **Vue des joueurs** : tout le monde voit à 6 tronçons (Mohist annonce le `view-distance` du `server.properties`, et le profil Performance demande 6), même si le serveur en prépare 8.
  Passer à 8 coûte environ 16 % par image (`ci_vue_6_8.json`) : réglage prêt, `vue_joueurs` de `heraliz_distances-server.toml`, 0 tant que le propriétaire n'a pas choisi.
- **Jamais un calque invisible sur tout l'écran** (24/12) : la vignette de Minecraft éteinte (`VignetteUtile`), une page vide d'ApricityUI (`PageVide`, mod des véhicules) et l'image
  des contours d'entités (`ContoursUtiles`) repeignaient quatre écrans pour rien à chaque image : un quart du temps. Pour chercher : étape « decoupe » de Capture (`ci_decoupe.json`),
  qui compte les écrans peints par chaque élément ; pour prouver : étape « comparer » (0 point différent).
- Le ciel est peint **après** le terrain, seulement là où il se voit (`Ciel.apresLeTerrain`), et les routes lisses avant les blocs qu'elles recouvrent : ne pas revenir en arrière.
- **Images trouées** (feuilles, grillages, rideaux : `cutout`) : chaque point plein ou vide, jamais entre 0,1 et 0,5 d'opacité. Embeddium dessine
  un point dès 0,1 : les points à moitié vides sortent pleins et noirs en jeu alors que nos aperçus les montraient vides (24/12, forêt).
- **Lumière lissée** (occlusion ambiante) allumée dans les trois profils depuis le 24/12 : 0 image perdue en 15 endroits (`ci_lumiere_douce.json`) ;
  sans elle, des carrés de lumière partout dans les pièces.
- **Beaucoup de petits modèles** : les regrouper en un fichier (arbres : 7 400 modèles dans `arbres.bin`, lus en 10 ms au lieu de 2 à 6 s au lancement).
- Arbres de la carte (24/12) : branches (`fr.heralisz.utils.ambiance.Branches`) et feuilles ajourées (`Feuillage`) sont choisies par bloc
  quand un morceau de carte se construit, jamais à chaque image. Sans nouvelle version : `/arbres anciens` (un joueur), `arbres_nouveaux
  = false` de `heraliz_affichage-server.toml` (tout le monde ; seul ce fichier-là, avec `meubles_legers`, est envoyé aux joueurs : `ReglagesGardes`). `RegleBranche.java` et `Touffes.java` ont leur jumeau dans
  `maquettes/visuel_24dec/outils/paysage/` (`regle_branches.py`, `touffes24.py`) : les changer ensemble.
- Conteneurs de loot (24/12) : les 246 sont des modèles de 10 à 134 faces (184 599 → 15 559 en tout), écrits par `modules/monde/outils/rue2/`
  (`fabriquer_rue2.py`, un fichier `conteneurs_N.py` par lot), jamais à la main. Après un changement : `python modules/loot/outils/meubles_fouillables.py`.
- Conteneurs fouillés (28/12, branche de travail, jamais essayé par un joueur) : 98 conteneurs (dont coffres-forts, armoires d'armes et caisses militaires à couvercle, second lot du 28/12), les 9 voitures à fouiller (`t1_vehicule_civil_1` à `9` : coffre, hayon ou ridelle) et la camionnette (`t1_camionnette_bleue` : portes arrière rabattues) ont un second
  modèle `<nom>_ouvert` (partie mobile ouverte, dedans vidé), montré par l'état `fouille` qui existait déjà : aucun identifiant nouveau, aucun calcul par image. Dans le programme du conteneur :
  `@ouvrable` au lieu de `@meuble`, puis `o.ouv(fermé, ouvert)`, `o.si_ferme()`, `o.si_ouvert()`, `o.pivote(...)` pour une porte ou un couvercle clos, `couvercle_leve`, `a_soi` contre l'ombre d'un objet parti (`outils_rue2.py`) ; voitures : `OUVERTURES` et `Fourgon.portes_ouvertes` de `rue2/vehicules.py`. Règles : au plus une vingtaine de
  faces en plus, rien ne sort par les côtés ni par le dos, une demi-case au plus vers l'avant ou le haut, collisions inchangées. La liste lue par le serveur (`conteneurs_ouvrables.json`) est écrite
  avec les modèles : livrer `monde` et `loot` ensemble. Meubles « au modèle du décor » : seulement ceux qui ont déjà un jumeau ouvert dans les décors (`MeubleFouillable.OUVERTS` : casier militaire, casiers d'école, réfrigérateur, classeur de métal). Planches : `maquettes/conteneurs_ouverts_28dec/planches/` (`2_coffres_et_armes.jpg`, `en_jeu.jpg`) ; essais du vrai jeu (28/12, premier lot) : `ci_conteneurs_ouverts.json` (une vraie fouille ouvre la malle et le coffre de la voiture) et `ci_conteneurs_ouverts_fps.json` (fermés contre ouverts, alternés deux fois : aucune image perdue, 29,2 et 27,9 contre 29,6 et 29,8 images/s de près). Second lot vu dans le vrai jeu le 28/12 (`planches/en_jeu_2_coffres_et_armes.jpg`), aucune image perdue non plus (41,1 et 41,7 fermés contre 41,0 et 41,0 ouverts de près).
