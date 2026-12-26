# Skins protégés : les dessins des skins d'armes donnés par le serveur

Mis à jour le 21/11 au soir. **Étapes 1 et 2 faites.** Étape 1 : Armes 2.59.12 (en ligne depuis le 21/11 à 17 h 43).
Étape 2 : **Armes 2.59.14** (branche `carte-ile-reglages`, pas encore en ligne ; à mettre en ligne quand le propriétaire
le décide, serveur et jeux des joueurs de la même fabrication, comme toujours).

## En bref (pour le propriétaire)

**Le problème.** Les « dessins » des skins d'armes sont de petits programmes pour la carte graphique : le motif et
l'animation des camos, les finitions des couteaux (Doppler, Fade…). Avant,
ils étaient dans le jar que chaque joueur télécharge : quelqu'un qui récupérait nos jars pouvait les reprendre tels quels.
Les skins de couteau, eux, étaient déjà protégés d'une autre façon : leurs fiches TaCZ ne sont que sur le serveur.

**Ce qui est fait.**

1. **Étape 1** : le serveur a sa propre copie des dessins. À chaque connexion, il l'envoie au jeu du joueur : 161 dessins
   (167 fichiers avec les mentions de licence que la livraison ajoute dans chaque dossier de nos jars, ignorées par le
   jeu), 87 Ko une fois compressés, en un seul paquet. Le jeu la garde **en mémoire seulement**, jamais sur le disque.
2. **Étape 2** : **le jar des joueurs n'a plus aucun dessin** (seulement le sticker, qui n'est pas un skin). Le jeu
   fabrique ses programmes depuis la copie reçue, tout seul, juste après la connexion, sur le fil de l'image, par petites
   tranches (25 ms au plus par image) : l'écran de chargement reste vivant, jamais un long gel d'un coup.

**Ce qu'un joueur voit.**
- À la première connexion d'une session : rien de spécial. Les skins apparaissent quand leurs programmes sont prêts,
  en général pendant l'écran « Chargement du terrain » (quelques secondes au plus selon le PC). Si le joueur est déjà
  dans le monde avant la fin, il voit quelques skins « sans effet » une ou deux secondes, puis tout est comme avant.
- Ensuite : **exactement le même rendu qu'avant** cette étape (mêmes programmes, mêmes réglages), en main, en 3e personne, dans
  l'atelier, sur les icônes de l'inventaire (refaites toutes seules à la fin) et sur les sacs.
- Reconnexion au même serveur : rien n'est refait (même copie). F3+T : rien n'est refait si rien n'a changé.
- Menu principal, avant toute connexion : les skins n'ont pas d'effet (on n'y voit pas d'armes skinnées de toute façon).
- Monde solo d'essai (jars -complet de `livraison/mods solo/`, jamais donnés aux joueurs) : le serveur intégré envoie
  lui aussi la copie, les skins marchent comme sur le serveur. Avec les jars des joueurs (-client), un monde solo n'a de
  toute façon pas la partie serveur de nos mods : skins sans effet.
- Si rien n'arrive ou si la copie est abîmée : le skin s'affiche **sans effet** (l'arme est dessinée sans son skin),
  jamais de plantage, une ligne dans le journal du jeu (voir plus bas).

**Limites.**
- Cela protège contre la **copie de nos jars** : quelqu'un qui récupère le jar des joueurs (fuite, dossier partagé) n'a
  plus les dessins.
- **Le dépôt GitHub est public** : les sources des dessins (`modules/armes/dessins/`, et leurs modèles
  `modules/armes/outils/camo_gabarit.fsh`) y sont lisibles par tout le monde, comme le reste du code.
  La protection ne vaut vraiment que si le dépôt passe en privé (réglage du dépôt sur GitHub, au choix du propriétaire).
- Cela ne protège pas contre quelqu'un de **très doué** : tout joueur connecté reçoit la copie ; un jeu modifié peut
  l'enregistrer, et un outil de débogage graphique peut relire les programmes dans la carte graphique. C'est vrai de tout
  jeu en ligne : ce qui s'affiche chez le joueur passe par sa machine.
- Seuls les dessins (le code des effets) sont protégés : les images des skins (icônes, textures) restent dans le jar.
- Les finitions des couteaux utilisent les mêmes programmes (`camo_<n>`, `KnifeFinish.programme`) : elles sont
  protégées en même temps.

## Essai à faire avant la mise en ligne de l'étape 2

Un membre du staff, sur son PC, avec le serveur d'essai ou le serveur de la même fabrication (Armes 2.59.14 des deux
côtés). Mettre dans la barre d'objets quelques armes skinnées : un camo animé (Camouflage Dark Matter), un Skin X (Séraphin,
Prisme…), un couteau avec une finition (Doppler Rubis, Fade…), et si possible un sac camouflé.

1. **Premier lancement, connexion** : les skins apparaissent pendant ou juste après l'écran de chargement, puis le rendu
   est **identique** à avant (couleurs, animation, reflets), en main, en 3e personne (sur soi et sur l'arme d'un
   autre joueur), dans l'atelier (onglet Camo), sur les icônes de l'inventaire et sur le sac.
2. **Déconnexion puis reconnexion** : rien n'est refait (journal : « même copie que celle déjà en place »).
3. **F3+T** : rien n'est refait, pas de gel en plus, les skins restent pareils.
4. **`/camos dessins`** (staff, op 2) : le jeu refait tous les programmes depuis la copie, comme à la connexion ; un
   bandeau à droite donne « Dessins des skins — 90 programmes prêts depuis la copie du serveur · … ms » (le temps de
   compilation sur ce PC). Le même résultat arrive dans le journal du serveur.
5. **Monde solo d'essai** (jars -complet) : mêmes skins qu'en ligne.
6. Envoyer le journal du jeu (`logs/latest.log`) si quelque chose cloche.

Ce qu'il ne faut pas voir :
- des skins qui restent sans effet plus de quelques secondes après l'arrivée : regarder le journal du jeu (lignes
  ci-dessous) et celui du serveur (copie absente ou illisible dans son jar ?) ;
- un bandeau rouge « Rien reçu du serveur » ou « Copie du serveur illisible » après `/camos dessins` ;
- un bandeau orange « … prêts, … en échec (voir le journal) » : un ou plusieurs programmes ne se fabriquent pas sur ce
  PC (pilote de carte graphique ?) ; ces skins restent sans effet. Envoyer `logs/latest.log`.

Lignes attendues dans le journal du jeu (`logs/latest.log`) :
- au démarrage du jeu : `[Camos] dessins des skins pas encore reçus : ils arrivent du serveur à la connexion (skins sans effet d'ici là)` ;
- à la connexion : `[Camos] dessins des skins reçus du serveur : 193 fichiers, 800 Ko (103 Ko compressés, 1 paquet(s)), empreinte … ; gardés en mémoire seulement` ;
- quelques instants après : `[Camos] dessins des skins fabriqués depuis la copie du serveur : 90 programmes prêts, 0 en échec, … ms de compilation (… ms en tout)` ;
- à une reconnexion au même serveur : `[Camos] dessins des skins : même copie que celle déjà en place, rien à refaire` ;
- au F3+T : `Shaders des camos inchangés : 90 programmes gardés, rien recompilé` ;
- si le serveur n'envoie rien : `[Camos] aucun dessin des skins reçu de ce serveur 30 s après l'arrivée : …` ;
- si la copie est abîmée : `[Camos] copie des dessins des skins illisible (…) : rien n'est refait (…)`.

Lignes attendues dans le journal du serveur :
- au démarrage : `[Camos] dessins des skins : 193 fichiers (800 Ko) compressés en 103 Ko, 1 paquet(s) par joueur, empreinte …, … ms` ;
- à chaque connexion : `[Camos] dessins des skins envoyés à <pseudo> : 103 Ko en 1 paquet(s)` ;
- à `/camos dessins` : `[Camos] /camos dessins : le jeu de <pseudo> refait ses programmes des skins depuis la copie du serveur`,
  puis le résultat renvoyé par son jeu : `[Camos] /camos dessins chez <pseudo> : 90 programmes prêts, 0 en échec, … ms`.

Le contenu des dessins n'est jamais écrit dans les journaux : seulement des nombres, des tailles et une empreinte.

Chiffres depuis la collection de Noël du 22/11 (13 programmes de plus : 8 camos, 5 couteaux ; avant : 79 programmes,
167 fichiers, 698 Ko, 87 Ko compressés), relus dans le journal du Ptero après la mise en ligne du 22/11 (démarrage de
15 h 33, heure UTC : 193 fichiers, 800 Ko, 103 Ko compressés, 57 ms).

Depuis la refonte du 24/12 : 186 dessins (90 programmes), 1 Mo, 70 Ko compressés (chaque programme est entier mais réduit à
ce qu'il utilise ; plus de fichier commun) ; les chiffres exacts du Ptero sont à relire au journal.

Pourquoi 193 fichiers et pas 187 (167 et 161 avant le 22/11 ; validation du 21/11, journal du Ptero de 17 h 45) : la livraison
(`outils/construire.py`, `marquer`) pose la mention de licence `LISEZ-MOI-HeraliZ.txt` dans chaque dossier de nos jars,
donc aussi dans les 6 sous-dossiers de la copie. Le serveur les envoie avec les dessins (5 Ko, 1 Ko compressé) ; le jeu
les ignore (leur nom, avec des majuscules, n'est pas un nom de ressource valable). Rien d'anormal : 187 dessins + 6
mentions. Le contrôle « dessins » de `outils/verifier.py` regarde les jars fabriqués, avant cette mention.

## Coût

- 103 Ko envoyés à chaque connexion (un paquet ; 87 Ko avant la collection de Noël), environ 0,9 Mo de mémoire chez le joueur (copie et fichiers ouverts). Au
  démarrage du serveur, lecture et compression une seule fois (132 ms sur le Ptero le 21/11).
- La fabrication des 90 programmes une fois par session, étalée sur les images (25 ms de compilation au plus par image).
  24/12 : les skins qu'on voit passent devant ; les autres se font pendant les 12 premières secondes ou dans un menu, puis
  un toutes les 2 s. Même machine, même compilateur (Intel, Mesa) : 71 s de compilation avant, 6 s maintenant ; le plus gros
  programme (couteaux par paliers) demandait 26 s d'un bloc, 0,24 s maintenant (cinq familles de styles, camo_120 à 124).
- Trois textures partagées par tous les dessins (`TexturesPartagees`, `CalculTextures` : nuages, cellules, décor des
  reflets), calculées par le jeu sur un fil à part (une seconde environ, une fois par lancement), 3 Mo sur la carte
  graphique ; aucun fichier. Tant qu'elles ne sont pas prêtes, les skins s'affichent sans effet.
- En jeu, sur une carte intégrée (UHD 620, arme sur un quart d'écran 1080p ; code natif du compilateur Intel, chemin suivi
  par un pixel du corps ou de la lame) : 4,95 ms par image en moyenne avant (17 au plus), 1,04 maintenant (1,98 au plus).

## Pour les développeurs

- **Sources** : un seul exemplaire dans le dépôt, `modules/armes/dessins/heralisz_camo/shaders/core/`, hors des assets du
  jeu : `camo.vsh` et `camo_120.vsh` à `camo_124.vsh` (sommets), `camo_<n>.fsh` et `camo_<n>.json` (90) ; ce qu'ils
  importent (`fog.glsl`, `light.glsl`) est à Minecraft. Écrites par `modules/armes/outils/generer_camos.py` depuis les
  gabarits `camo_gabarit.fsh` (pixels) et `camo_gabarit.vsh` (sommets), et par `skins_couteaux.py` (table des couleurs des
  couteaux par paliers, dans `camo_gabarit.vsh`) :
  jamais à la main. Chaque programme est réduit à ce qu'il utilise (branches, fonctions, commentaires), son `.json` liste
  exactement ce qu'il lit. Le sticker (`sticker.vsh`, `.fsh`, `.json`) reste dans
  `src/client/resources/assets/heralisz_camo/shaders/core/` (jar des joueurs).
- **Plus de morceaux en 3D** (24/12, choix du propriétaire) : ailes, chaînes, flammes, filaments et éclats qui sortaient de
  l'arme ou du sac, et leurs programmes (`fx_<n>`), sont retirés ; tout est dessiné dans la surface.
- **Position sur l'arme** : donnée par chaque sommet quand `CamoRepos` vaut 1 (tampon des armes, codage en tête de
  `camo_gabarit.vsh`), sinon lue dans la carte de positions (`PosMap`), face par face et exacte jusqu'au bord.
- **Règles d'un dessin** : couleur d'après la position 3D au repos seulement ; bruit, cellules et reflets par les textures
  partagées (`nua`, `cel`, `decor`), jamais calculés au pixel ; détail qui s'efface de loin (`pres`, `trait`, `pente`) ;
  environ 400 instructions et 12 lectures (1,1 ms), 2 ms au plus pour les plus riches ; un skin non lumineux reste noir la nuit.
- **Refonte des 64 dessins d'armes** (24/12, demande du propriétaire : aussi beaux que dans CS2 ou Call of Duty) : grandes formes
  et zones calmes, un point fort sur la carcasse, trois couleurs au plus. Les couteaux n'ont pas changé.
  - *Deux matières* : le dessin habille le corps, la carcasse et le chargeur ; canon, poignée et petites pièces restent sobres
    (`seconde()`, choisie par `#define PIECES n` en tête de bloc : 1 acier noir sans rien écrire, 2 acier bruni, 3 or, 4 chrome,
    5 blanc nacré, 0 le skin s'en occupe). Le partage vient du nom des pièces, corrigé d'après leur place et leur taille
    (`PosMap.frontiere`) : au plus 44 % de l'arme en seconde matière, 17 % en moyenne sur les 120 armes.
  - *Même repère pour toutes les armes* : x vers la bouche (longueur 1), y vers le haut, l'axe du canon à y = 0.1134
    (`PosMap.AXE_CANON`) : un dessin posé sur la carcasse du M4A1 tombe à la même hauteur partout. Sur un sac, le dos prend la
    place du côté de la carcasse (`PosMap.poserSac`).
  - *Planche de dessins* : `textures/decor/dessins.png` (jar des joueurs, 1 Mo ; Sampler7), 16 dessins par canal rangés en distance
    à leur bord, nets à toute distance ; faite par `modules/armes/outils/dessins_skins/planche.py`. Fonctions `dessin`, `encre`,
    `dessinPente` et `biseau` (gravure) de `camo_gabarit.fsh`. Seuls les programmes qui la lisent l'attendent ; sans elle, leurs
    skins restent sans effet.
  - Après un changement de dessin : `generer_camos.py`, `apercu_camos/verif_glsl.py`, puis `icones_camos.py` (icônes des objets).
- **Fabrication** (`modules/armes/build.gradle`, `processServeurResources`) : copie de `dessins/` dans les jars -serveur
  et -complet sous `heralisz_camo_dessins/` (hors des assets : jamais lue comme une ressource du jeu) ; le jar -client
  n'a aucun dessin. Contrôle « dessins » de `outils/verifier.py` : copie des jars -serveur et -complet = le dossier des
  sources, et aucun `camo*`, `fx*` ni `heralisz_camo.glsl` dans les assets des jars -client et -complet (le sticker y
  reste).
- **Outils qui lisent les sources** (chemins mis à jour à l'étape 2) : `generer_camos.py`, `skins_couteaux.py`,
  `apercu_camos` (`verif_glsl.py`, `rendre.py`, `README.md`), `outils/video_vitrine/video.py`,
  `outils/textures_inutiles.py` (lit aussi `modules/<m>/dessins/`).
- **Format** (`fr.heralisz.camo.DessinsCopie`, commun) : fichiers « espace:chemin » → octets dans l'ordre du tri,
  compressés en Deflate, découpés en morceaux de 900 000 octets au plus (limite d'un paquet vers un joueur : 1 Mo), 32
  morceaux au plus ; empreinte SHA-256 des noms, tailles et octets ; lecture bornée (4 096 fichiers, 32 Mo).
- **Serveur** (`fr.heralisz.camo.serveur.DessinsServeur`) : au premier `ServerStartingEvent`, lecture du dossier dans le
  jar (`ModList…findResource`) et compression, une seule fois ; à chaque `PlayerLoggedInEvent`, envoi des mêmes morceaux
  (rien n'est refait) ; `/camos dessins` (`CommandeCamos`, op 2) envoie la demande au jeu de celui qui la tape, puis note
  le résultat qu'il renvoie.
- **Paquets** (canal `heralisz_camo:main`, version 4, inchangée à l'étape 2) : 4 = `DessinsPacket` (un morceau : numéro,
  nombre, taille totale, nombre de fichiers, taille décompressée, empreinte, octets ; traité sur le fil du réseau sans
  toucher au jeu) ; 5 = `DessinsRefairePacket` (la demande du staff ; fil du jeu, qui est celui du rendu) ;
  6 = `DessinsBilanPacket` (joueur -> serveur : le résultat, noté au journal du serveur seulement si le serveur a envoyé
  la demande à ce joueur).
- **Jeu** (`fr.heralisz.camo.client.DessinsRecus`) : les morceaux sont mis bout à bout ; la copie complète est gardée en
  mémoire pour la session et `CamoShaders.copieRecue()` est appelée (fil du réseau → `RenderSystem.recordRenderCall`).
  Ouverture (décompression, vérification de l'empreinte annoncée) une fois par copie, pas de nouveau à une reconnexion qui
  apporte la même empreinte. `fournisseur()` est le `ResourceProvider` en mémoire : nos fichiers viennent seulement de la
  copie, le reste (includes de Minecraft) du jeu. Rien reçu 30 s après l'arrivée sur un serveur
  (`ClientPlayerNetworkEvent.LoggingIn`) : une ligne au journal.
- **Programmes** (`CamoShaders`) : `fabriquerDepuisCopie()` (fil du rendu) ne fait rien si les programmes en place ou en
  cours viennent de la même copie (empreinte annoncée) ou de sources identiques ; sinon `demarrer()` ferme les morceaux
  de programme que Minecraft garde en réserve sous leur nom (`Program.Type…getPrograms()`, noms `heralisz_camo:camo…`)
  et les anciens programmes, puis la `Fabrique` compile les 90 programmes un par un, ceux qu'on attend à l'écran d'abord, au début de
  chaque image (`TickEvent.RenderTickEvent`, branché par `PartieClient`), 25 ms au plus par image, rien pendant un écran
  de chargement des ressources ; à la fin, les icônes 3D sont vidées (`IconesArmes.vider()`) et une ligne va au journal.
  `onRegisterShaders` (démarrage, F3+T) : sans copie, rien (une ligne) ; avec la copie, rien si l'empreinte « copie +
  includes de Minecraft » n'a pas changé, sinon tout est refait d'un coup pendant le rechargement. `get()` nul :
  chaque rendu dessine l'arme sans skin (`BedrockGunModelMixin`, `BagCamo`, `MeleeCamo`, `IconesArmes`,
  `PrechauffageCamo`).
- **Compatibilité** (côté réseau) : un jeu de l'étape 2 sur un serveur de l'étape 1 marche (ce serveur envoie déjà la
  copie) ; un jeu de l'étape 1 sur un serveur de l'étape 2 aussi (il garde ses dessins du jar). En pratique, Spartan
  n'accepte que les jars de la même fabrication que le serveur.
