# Véhicules, corps, carte, ping, usure, décors, frappes et extraction (relecture b4, 23/12)

**En deux mots**
- **Un trou de sécurité bouché** : on entrait dans une base fermée en quittant le jeu assis dans un véhicule collé au mur.
- **Quatre défauts importants corrigés** : corps qui restaient après leurs 10 minutes, tags de la carte modifiables par tout le
  monde, véhicule vide volable à distance par un jeu modifié, position de tous les véhicules envoyée à chaque
  joueur assis dans l'un d'eux.
- **Trois corrections prêtes, à décider** (questions 1 à 3) : la fumée d'une extraction ne se voit qu'à 40 blocs au lieu de 128 ;
  un jeu modifié peut encore couper le moteur d'un autre ou rendre un véhicule invisible ; des distances réduites deux fois.

Rien n'a été testé en jeu. Les fichiers corrigés ont été compilés à part avec le vrai serveur (654 fichiers, aucune erreur) ; la
vraie fabrication se fait sur GitHub.

## 1. Comment ça marche

### Véhicules (mod d'un autre auteur, avec nos règles)
- Quatre véhicules : moto, buggy, fourgon, camion. 58 km/h au plus ; 20, 60, 60 et 100 points de vie.
- **Clic droit** : monter (conducteur, puis passagers). **Accroupi + clic droit** : le coffre (27, 72, 90 et 144 cases). Deux joueurs
  devant le même coffre voient les mêmes cases, rien ne se copie. Refusé à bord, à terre, en match, en roulant ou à plus de 5 blocs.
- **Essence** : un jerrican fait un plein, environ 1 h 20 de route. **Chalumeau** : répare en restant dessus, 100 usages. Les deux se
  trouvent dans le loot.
- Les passagers ne sont pas protégés : les balles traversent. Sortie refusée au-dessus de 15 km/h. Conducteur mort, à terre ou
  déconnecté : le véhicule freine, coupe son moteur et reste là avec son coffre.
- **Détruit** : tout le coffre tombe par terre, l'épave disparaît une minute après. L'explosion ne casse aucun bloc.
- **Apparition toute seule** : un essai toutes les 90 s, entre 80 et 180 blocs d'un joueur et jamais à moins de 80 blocs de personne,
  sur un sol naturel plat, à plus de 150 blocs du spawn et des autres véhicules ; 40 au plus, avec 3 % d'essence. Un véhicule que
  personne n'a revu depuis 3 jours ne compte plus. Le staff les voit avec `/vehicules apparus`.
- Redémarrage : véhicule, essence et coffre reviennent tels quels, ni perdus ni doublés.

### Corps des morts
- À la mort, **les mêmes objets** passent dans le corps : sac, emplacements Curios, armes, armure, objet tenu à la souris, bourse de
  hérals. Rien n'est copié, donc rien ne se double.
- **Tout le monde peut fouiller tout de suite**, pendant 10 minutes, à moins de 5 blocs et sans mur entre les deux. Vide, il disparaît.
- À plusieurs : chaque clic est revérifié par le serveur. Inventaire plein : un message, l'objet reste dans le corps.
- Dans l'eau, le corps coule. Dans le vide, il reste au fond (staff seulement). Dans un véhicule, il se couche dedans. Déconnexion en
  combat : mort, corps laissé sur place. En match : pas de corps.
- Au plus 16 corps par morceau de carte et 400 en tout ; au-delà, le plus vieux part avec ses affaires.
- Staff : `/corps liste`, `tp`, `vider`, `supprimer`.

### Carte (M) et ping
- **La carte** montre les territoires, les extractions ouvertes, les lieux du staff, les recycleurs, les membres et la base de son
  propre clan, et les pings de son équipe. Clic gauche : la fiche ; clic droit : une marque ; Espace : retour sur soi.
- **Vie privée** : le serveur n'envoie jamais la position des autres joueurs, seulement celle de son clan. Un jeu modifié n'y lit rien
  de plus que ce que la carte affiche.
- **Ping** : bouton de côté de la souris (appui court : ping ; long : roue). Jusqu'à 300 blocs, si on voit vraiment l'endroit, pendant
  10 s, 3 à la fois. Il part à son équipe en match, sinon à son canal (`/canal`, 16 personnes), sinon à son clan.
- Staff : `/carte lieu ajouter`, `/carte recycleurs`, `/canal admin`.

### Usure et réparation
- Une arme passe de 100 à 0 % en environ 1 000 tirs (pistolet), 1 250 (fusil), 555 (précision), 715 (pompe), 2 500 (mitrailleuse).
  Pluie, eau et silencieux usent plus vite. Elle ne s'enraye jamais ; à 0 % elle ne tire plus.
- **Réparation** : un kit en main, clic droit, on pose l'arme ou l'armure dans l'écran. Kit de fortune +25 % (1 fois), standard +35 %
  (2 fois), d'armurier +50 % (3 fois). Une arme commune se répare 3 fois, une légendaire 17 fois ; chaque fois son maximum baisse
  de 4 points. Les armures se réparent sans limite.
- Pas d'usure en match, en créatif, ni sur une arme prêtée. L'objet posé dans l'écran est rendu en cas de déconnexion ou de plantage.
- Staff : `/usure voir`, `reparer`, `definir`, `config`.

### Décors et zones dangereuses
- Presque tout est du décor fixe. Les portes s'ouvrent à la main pour tous ; les blocs techniques ne se cassent pas.
- **Gaz** : nausée, puis poison à 10 s, faiblesse à 25 s, la vie qui fond à 45 s. **Radiation** : dégâts dès 20 s, doublés à 60 s.
  **Froid** : gel dès 8 s. Masque, combinaison Hazmat et tenue arctique protègent, s'usent, mais ne se cassent jamais.
- Staff : `/zones info`, `/recharger zones`, `/brume`.

### Frappes, largage, hélicoptère
- **Frappes** : jumelles + cartouche (table d'armurier). Une cartouche = 2 frappes, à 150 blocs au plus et en voyant la cible, 12 s
  d'attente avec une fumée, 30 s entre deux, 6 à la fois sur le serveur. Aucun bloc cassé, aucun feu posé ; un joueur sous un toit
  dans une base ne prend rien. Refusées en match, au spawn et dans les zones VIP.
- **Largage** : caisse sous parachutes lancée par le module Événements ou le staff (`/airstrike call supply`). Indestructible, ouverte
  à tous, même non op ; elle disparaît 20 minutes après s'être posée.
- **Hélicoptère** : lancé par Événements seulement. 3 600 points de vie, il n'attaque que ceux qui lui tirent dessus. 25 minutes de vol
  au plus, épave 15 minutes au plus. Quelle que soit la fin, tout est nettoyé ; après un redémarrage il n'est plus là.

### Extraction
- **6 zones ouvertes 30 minutes**, puis 6 autres, à plus de 800 blocs l'une de l'autre et réparties sur l'île. Prévenu 2 minutes avant.
- Tenir **30 secondes dans le cercle**, chacun son chrono, seul ou à plusieurs, même sous le feu. Sortir : une demi-seconde de tolérance.
  À terre : on ne compte plus. Déconnexion : on recommence à zéro. À l'arrivée au spawn, le combat est effacé.
- **Terminal portable** (loot rare) : sa propre zone de 8 blocs, 90 secondes à tenir, ouverte 5 minutes, à l'air libre. Tout le monde
  peut s'en servir. Un redémarrage l'efface.
- Un débutant voit : la carte (M), les annonces, le cercle au sol, la fumée rouge et le chrono en haut de l'écran.
- Staff : `/extraction create`, `open`, `close`, `rotation next`. Joueurs : `/extractions`.

### Où ça se règle, où c'est enregistré
| Quoi | Réglages (`serveur/defaultconfigs/` sauf mention) | Enregistré (dans le monde de la carte) |
|---|---|---|
| Véhicules | `heraliz_vehicules-server.toml`, `ywzj_vehicle-server.toml` | avec la carte ; liste `heraliz_vehicules_apparus` |
| Corps | `heraliz_corps-server.toml` (durée, qui peut fouiller) | avec la carte ; index `data/heraliz_corps.dat` |
| Carte | commandes `/carte` | `data/heraliz_carte_lieux.dat`, `heraliz_carte_recycleurs.dat` |
| Ping | `heraliz_ping-server.toml` | canaux : `heraliz_ping/canaux.json` |
| Usure | `heraliz_usure-server.toml` (relu tout seul) | dans chaque objet |
| Zones, brume | `heraliz_decors-server.toml` | `data/heraliz_zones.json`, `heraliz_brume.json` |
| Frappes, largage | `airstrike-server.toml` | caisse posée : avec la carte |
| Extraction | `serveur/config/heraliz_extraction-common.toml` | `data/heraliz_extraction_zones.dat` |

## 2. Liens avec les autres mods

| Avec | Pour quoi | S'il manque ou plante |
|---|---|---|
| Noyau | combat, matchs, joueur à terre, bandeaux, entités jamais figées | obligatoire |
| Survie (réanimation) | pas de coffre, de frappe ni d'extraction à terre | personne n'est jamais « à terre » |
| Clans | territoires et membres sur la carte, pings au clan | la carte perd cette couche, le ping reste pour soi |
| CRac (bases) | arrivée des extractions, frappes sans effet dans une base | arrivée au spawn d'HeraliZ Utils ; plus d'abri |
| Loot | contenu d'un largage découvert un par un ; terminal, jerrican et chalumeau à trouver | caisse ordinaire, rien à trouver |
| Événements | lance largage et hélicoptère, compte les points | rien ne part tout seul ; le staff peut toujours lancer un largage |
| Curios, sacs | masques portés, sac dans le corps | non portés, donc sans effet |
| WorldGuard | juge le clic sur un véhicule, un corps, une caisse : drapeau `interact`, le même que les conteneurs de loot | rien n'est jugé |
| Anticheat | les passagers sont exclus des contrôles de vitesse et de vol ; coffre à travers un mur refusé | rien |

Aucun de ces liens ne peut faire planter le serveur : chaque appel est protégé et la fonction se tait.

## 3. Ce que ça coûte

Relevé du 23/12 sur le vrai serveur vide : **aucun de ces mods n'apparaît** (moins de 0,02 ms par tick). Le reste est estimé.

| Quoi | Serveur | Joueur |
|---|---|---|
| Un véhicule | 0,05 à 0,1 ms par tick en roulant ; garé, presque rien loin des joueurs. Les 40 à la fois : 2 à 4 ms au pire | 0,1 à 0,3 ms par image pour un véhicule vu (rapport b14) |
| Position de tous les véhicules | envoyée chaque seconde à chaque joueur assis dans un véhicule ; **presque zéro après correction** | paquets inutiles en moins |
| Connexion | 1 à 2 ms : le mod des véhicules recompresse ses fiches à chaque arrivée (28 Ko) | rien |
| Corps | une vérification par seconde et par corps | 300 points, 32 corps au plus, jusqu'à 48 blocs |
| Carte (M) | un paquet à la connexion et à chaque changement | 10 Mo de mémoire vidéo ; rien fermée |
| Ping, usure | rien au repos | rien au repos |
| Zones dangereuses | une vérification par joueur et par seconde | brume : quelques microsecondes |
| Extraction | 0,1 à 0,3 ms par seconde et par zone ouverte | 230 fumées par zone vue |
| Hélicoptère | 4 petits paquets par seconde à moins de 320 blocs | comme un gros véhicule |
| Caisse sous parachutes | rien | environ 1 ms par image pendant la descente et 26 s après |

**Reste à gagner** : garder en mémoire le dessin des parachutes (8 600 points refaits à chaque image) ; ne plus recompresser les fiches
des véhicules à chaque connexion.

## 4. Défauts trouvés

| # | Gravité | Où | Ce qui se passe | État |
|---|---|---|---|---|
| 1 | **BLOQUANT** (faille) | `vehicules/SortieSure.java:115,146` | Véhicule garé contre une base, on quitte le jeu assis dedans : le mod pose le joueur à 1 bloc du véhicule sans regarder les murs, Minecraft l'enregistre aussitôt, il revient **dans la base** | **Corrigé** : place vérifiée avant l'enregistrement |
| 2 | IMPORTANT | `corps/entite/CorpsEntityServeur.java:231` | Mohist saute des ticks pour les entités au sol : un corps sur quatre ne voyait jamais passer sa fin près d'un joueur, 19 sur 20 loin de tous. Il restait après ses 10 minutes, puis disparaissait sous les yeux de celui qui arrivait | **Corrigé** : à l'heure du monde |
| 3 | IMPORTANT | `decors/bloc/TagMur.java:52` | Un clic droit changeait le tag d'un mur de la carte, pour toujours et pour tous. Impossible aussi de manger ou se soigner en le visant | **Corrigé** : créatif et main vide seulement |
| 4 | IMPORTANT (jeu modifié) | `vehicules/ArretSansConducteur.java:61,88` | Le mod acceptait « je change de place » de n'importe qui : un véhicule vide conduit de loin, coffre compris, ou toutes ses places prises | **Corrigé** : place rendue si le joueur n'est pas à bord |
| 5 | IMPORTANT | `serveur/defaultconfigs/ywzj_vehicle-server.toml:11` | Chaque seconde, toutes les entités de tous les mondes étaient relues et la place exacte de tous les véhicules partait à chaque joueur assis dans un véhicule : travail pour rien, et vision totale pour un jeu modifié. Ne sert qu'aux radars, que nous n'avons pas | **Corrigé** : une fois par heure (le maximum) |
| 6 | **IMPORTANT** | `extraction/ModRegistry.java:34-40`, `airstrike/registry/ModEntities.java:26-47`, `serveur/spigot.yml:98` | Fumée rouge d'une extraction, caisse sous parachutes et sa fumée verte, épave et sa fumée noire : prévues pour 256 blocs, vues à **40**. Spigot remplace la portée du mod par la sienne. La carte (M) mène à la zone, mais sur place un débutant doit être tout près pour la voir | **Correction prête**, question 1 |
| 7 | IMPORTANT (jeu modifié) | mod des véhicules, `VehiculeMessageMixin.java` (dossier d'un autre relecteur) | De n'importe où : couper le moteur d'un autre, ouvrir ses portes, rendre un véhicule invisible pour tous, y accrocher des décorations sans fin, ou forcer la lecture de morceaux de carte lointains (gel du serveur) | **Correction prête**, question 2 |
| 8 | PETIT | `airstrike/entity/EffectCloudEntityServeur.java:107` | Frappe au gaz : le jeu dit « le masque protège », mais son porteur gardait nausée, faiblesse et lenteur | **Corrigé** : même règle que les zones de gaz |
| 9 | PETIT | `corps/client/TenueCorps.java:69,106` | Si la tenue d'un corps ne pouvait pas se dessiner, le jeu du joueur plantait | **Corrigé** : corps sans tenue |
| 10 | PETIT (jeu modifié) | `airstrike/strike/DesignatorLogic.java:143` | Un joueur à terre pouvait demander une frappe sur celui qui venait de l'abattre | **Corrigé** |
| 11 | PETIT | `serveur/spigot.yml:98-104` et `server.properties:16` | Distances réduites deux fois : zombies vus à 38 blocs au lieu de 48, corps, balles et véhicules vides à 40 au lieu de 51, objets au sol à 10 au lieu de 13. Vu aussi par b14 | Question 3 |
| 12 | PETIT | sauvegarde de Minecraft (`RootVehicle` du joueur) | Plantage du serveur pendant qu'on conduit : le véhicule peut revenir avec son conducteur | Laissé (rare) |

Cherché et **non trouvé** : objet doublé ou perdu par le coffre d'un véhicule (deux joueurs, destruction coffre ouvert, morceau de carte
déchargé, redémarrage, mort ou déconnexion au volant) ou par un corps ; fausse alerte de l'anticheat au volant ; hélicoptère, épave,
nuage ou caisse oubliés ; frappe qui casse un bloc ou touche le spawn ; bloc de décor qui travaille à chaque tick ; extraction bloquée
sous le feu ; position d'un autre joueur envoyée par la carte ; texte manquant (français, anglais et russe complets).

## 5. Pas logique ou à améliorer

- **Le ping suit un ennemi 10 secondes, même derrière un mur** : c'est un radar gratuit (question 4).
- **Pas de touche de ping sans bouton de côté** : beaucoup de souris n'en ont pas, et rien ne le dit (question 5).
- L'annonce des extractions fait 6 lignes de chat et 6 sons d'un coup, alors que nos messages vont en bandeau (question 6).
- Le numéro d'une extraction est son rang alphabétique : il change quand le staff ajoute une zone. Lui donner un nom évite ça.
- Les armes de mêlée et le bouclier s'usent et cassent pour de bon ; aucun kit ne les répare, et le joueur ne l'apprend qu'en les
  posant dans l'écran de réparation (question 7).
- Un véhicule peut apparaître sur le terrain d'un clan ; un véhicule coincé ou au fond de l'eau reste tant qu'on le voit.
- Se déconnecter efface l'exposition au gaz ou à la radiation (les secondes repartent de zéro).
- Un corps dans l'eau coule : affaires récupérables, mais il faut plonger.
- Portée des frappes : 150 blocs, alors qu'on ne voit le terrain qu'à 128.
- Un véhicule garé dans une base prend les dégâts des frappes, les joueurs à l'abri à côté non.

## 6. À nettoyer (après l'ouverture)

| Quoi | Preuve |
|---|---|
| Usure, côté joueur : `FormesHud`, `Maillage`, `TexteEspace` (348 lignes) | ne s'appellent qu'entre eux |
| Copies du kit d'interface : `HzScroll`, `HzField` (corps, ping), `HzButton`, `SonsUi`, `Echelle` (corps) | aucun appel ; copiés par `outils/copier_kit_ui.py` |
| `SupplyCrateBlockEntityServeur.initDrop`, `StrikeManager.strikes(ServerLevel)` | jamais appelés (le bloc de l'ancienne caisse, lui, doit rester : identifiant figé) |
| Réglages `destroyBlocks` et `napalmPlacesFire` (`AirstrikeConfig.java:75`) | sans aucun effet depuis le 26/10 |
| Commentaires « 64 blocs » (`HelicoApi`, `Helicopter`, `HelicoClient`, `docs/EVENEMENTS.md:310`) | la vraie portée est 40 |

## 7. À décider par le propriétaire

1. **Voir de loin la fumée d'une extraction ouverte, la caisse d'un largage et l'épave** (128 blocs au lieu de 40) ? Conseil : **oui, dès
   l'ouverture**. Correction prête et compilée (`portee_reperes.patch`), sans rien de nouveau au démarrage. Risque : une fumée de plus
   à dessiner quand on passe au loin, et la descente d'une caisse vue par plus de monde (environ 1 ms par image, une minute).
2. **Fermer les derniers trous du mod des véhicules** (moteur coupé à distance, véhicule invisible, gel) ? Conseil : oui, mais **seulement
   après un démarrage d'essai**, car cela touche le mod d'un autre auteur (`messages_vehicules.patch`, compilé). Sinon juste après
   l'ouverture. Risque si on attend : faible, il faut un jeu modifié exprès pour ça.
3. **Distances réduites deux fois** : remettre les vraies valeurs du 20/11 ? Conseil : garder pour la soirée d'ouverture, plus léger, puis les
   remettre (`portees_spigot.patch`, 5 nombres). Même avis que b14.
4. **Ping sur un ennemi : le laisser figé là où on l'a vu**, au lieu de le suivre ? Conseil : oui. Petite modification, aucun risque.
5. **Une touche du clavier pour le ping** par défaut ? Conseil : oui, avec une ligne dans l'aide.
6. **Un seul bandeau pour les 6 extractions** au lieu de 6 lignes de chat ? Conseil : oui, après l'ouverture (maquette d'abord).
7. **Kits de réparation pour la mêlée et le bouclier**, ou l'écrire sur l'objet ? Conseil : l'écrire d'abord.
8. **Véhicules sur les terrains de clan, véhicules coincés** : laisser ? Conseil : oui, et regarder `/vehicules apparus` après une semaine.

## 8. À tester en jeu (compte non op)

1. **La faille** : véhicule collé au mur extérieur d'une base, s'asseoir, quitter le jeu, revenir : on doit être dehors.
2. **Corps** : mourir loin de tout, revenir après 10 minutes : plus de corps. Puis à deux sur le même corps, « Tout prendre » ensemble.
3. **Coffre d'un véhicule** : le remplir à deux, le détruire coffre ouvert (tout par terre), redémarrer avec un autre rempli (tout est là).
4. **Conduire à deux** : changer de place en roulant, descendre à plus de 15 km/h (refusé), se déconnecter au volant (il s'arrête).
5. **Extraction** : seul puis à deux, en se faisant tirer dessus, une déconnexion pendant l'attente. Avec la correction 1 : la fumée
   rouge visible d'environ 100 blocs.
6. **Frappe au gaz** avec et sans masque ; clic droit sur un tag de mur, puis manger en le visant.
7. **`/vehicules apparus`** après une demi-heure avec des joueurs sur la carte : des véhicules (20 essais, pas tous réussis), bien posés,
   aucun dans un mur.

**Pas vérifié** : les régions WorldGuard du vrai serveur ; l'apparition des véhicules et leur coffre n'ont jamais tourné en jeu ; tous les
temps marqués « estimé ».

## Annexe : les trois corrections prêtes (aucune n'est appliquée)

**Question 1** — `portee_reperes.patch`. Dans `ExtractionTerminalEntityServeur`, `SupplyCrateEntityServeur`, `HelicopterWreckServeur` et
`EffectCloudEntityServeur`, juste après le constructeur :
```java
    private final java.util.List<net.minecraft.world.entity.Entity> soiMeme = java.util.List.of(this);

    @Override
    public Iterable<net.minecraft.world.entity.Entity> getIndirectPassengers() {
        return soiMeme;   // zone : isOpen() ? soiMeme : super.getIndirectPassengers() ; nuage : pareil avec getKind() == MARKER
    }
```
Pourquoi ça marche : le serveur garde la plus grande portée entre celle de l'entité (remplacée par Spigot) et celle des genres de ses
« passagers » (pas remplacée), `ChunkMap$TrackedEntity.getEffectiveRange`. Cette liste n'est lue ailleurs que pour un véhicule monté
(vérifié dans tout le jar du serveur). Toujours limité par la distance de vue : 128 blocs.

**Question 2** — `messages_vehicules.patch`. `VehiculeMessageMixin` : l'action est refusée si le joueur n'est pas assis dans CE véhicule
(`cancellable = true`, `ci.cancel()`). Nouveau `VehiculeMessagesRetiresMixin` : refuse `ClientVehicleChangeDisplay`, `ClientDecorationAction`,
`ClientFigureBoxUpdate` et `ClientMachineMaxAction`, dont les objets sont déjà retirés du serveur ; à déclarer dans
`heralisz_utils_serveur.mixins.json`.

**Question 3** — `portees_spigot.patch`. `serveur/spigot.yml`, `entity-tracking-range` : animals 50, monsters 60, misc 16, display 60, other 64.
