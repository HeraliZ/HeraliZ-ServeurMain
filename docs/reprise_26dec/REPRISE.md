# Reprise du samedi 26/12 (pause demandée par le propriétaire le 24/12 à 20 h)

**À lire en premier.** Le propriétaire a mis tout en pause faute de crédit. Rien n'est en ligne depuis l'audit du 23/12 au soir (`main` = 3d236c75) ;
tout le travail du 24/12 est sur `claude/gifted-thompson-n29t1o`. Il n'a **pas** dit oui à une mise en ligne : la demander à la fin, avec la bascule de carte.
Économiser le crédit : deux ou trois équipes à la fois, pas huit, et les essais sur GitHub (gratuits) plutôt qu'en conversation.

## Choix du propriétaire le 24/12 au soir (faits, ne pas les redemander)
- Vie et nourriture : cœurs et boîtes de conserve en pixels avec le chiffre ; barre d'objets façon Minecraft (posés, vus en vrai jeu).
- Carte M : proposition 2 « vue du ciel » (`images/carte_m_validee_*.jpg`), les 28 extractions, bunkers jamais montrés.
- Kukri et Katana supprimés (l'autocollant et « Mille coupes » restent, en ligne depuis longtemps ; « Katana rose » vient de GeckoLib).
- ClashWar : salle d'accueil et arènes 1v1, 2v2, 3v3, 4v4 neuves, « simples mais propres », validées en images et posées (1.6.1).
- Armures : style de Citadin et Ours validé (posés) ; les huit autres dans ce style, « Oui à tout ».
- Boutique du jeu : ligne « cartes Zombies » retirée.

## Question en attente (à reposer, avec le tableau)
Quatre réglages, conseil : oui aux quatre.
1. Bunker rempli en entier quand sa porte s'ouvre avec une carte (aujourd'hui 88 % des T6 y sont vides). Idée : à l'ouverture, `bunker` demande à `loot`
   (`SallesLoot`) de remplir une fois les zones `bunker_bois/…` ou `bunker_pic/…` ; jamais tant que la porte reste ouverte.
2. Salle pas encore rechargée : « Salle déjà fouillée, retour dans X min » et la carte est gardée.
3. Salles vertes entre 619 et 744 hérals (243 à 631 aujourd'hui), Mirage et cargo vers 1 667 (717 et 926) : **prêt**, passer
   `SALLES_RELEVEES = True` dans `outils/ile/niveaux.py` avant de fabriquer l'île.
4. Morceaux de carte verte deux fois plus fréquents (environ 400 contenants pleins par carte pour un joueur seul).
Les points 1, 2 et 4 ne sont pas écrits.

Autres questions déjà posées, sans réponse : icône « micro coupé » cachée aux ennemis (conseil oui, `noms_carte = "CLAN"`) ; plus d'essence (un véhicule trouvé
roule 2 min 30 ; les jerricans T1 et T4 n'en donnent jamais) ; vue 6 ou 8 ; acceptation automatique des nouveaux comptes ; date d'ouverture.

## Où en est chaque chantier
| Chantier | Posé sur la branche | Reste |
|---|---|---|
| Construire | barricades en pente, fondations (9 sur 9, voisines 32 sur 32), on monte sur sa fondation | arrêt brutal, base entière (coffre, marteau, porte, réparation), creuser sous un bâtiment |
| Arbres façon Rust | repousse ailleurs (86 arbres avant, 86 après, prouvé) | arrêt brutal, 500 arbres, retour exact par /wipe, planche pour le propriétaire |
| Île du soir | passerelles, grue, 92 scènes de route, 718 scènes de nature, 170 replats, trous de mer, passe `asseoir.py` : tout est dans `outils/ile` | **la fabriquer** (voir plus bas), photos aux points de vue du propriétaire : `ci_photos_18h45.json` |
| Butin | contenu logique des meubles, petites scènes hors de la règle des 40 blocs | les quatre réglages ci-dessus |
| Carte M | fond à 1 bloc par point, masque sans bunkers | écran : `en_cours/carte_m_lot3_ecran.patch` (avec un contrôle des bunkers), finir, photographier, mesurer |
| Cœurs | posés | `ci_coeurs_longue` : trancher les images lentes, puis retirer la copie de la craie du module capture |
| Feuillages | rien dans le mod | trop lourds (-29 à -36 %, limite -40 % à `ci_foret`, aujourd'hui -43 %) : alléger la 3 (mélange) puis la 2 ; sources `en_cours/feuillages_*`. Le propriétaire choisit en images |
| Armures | Citadin, Ours | Ranger et Gardien dessinés (retouches : manches du Ranger jusqu'au poignet, pas de damier sur la casquette), Cobra et Sibérie commencés : `en_cours/armures_en_cours.patch`, puis Vipère, Bélier, Blizzard, Mastodonte ; planche des dix, foule de 60 |
| ClashWar | cinq lieux | photos des trois dernières arènes, lampes dans les abris de départ, tournoi complet avec robots : `en_cours/clashwar_en_cours.patch` |
| Nouveau joueur | fouille, combat, mort, extraction, largage, PvP, vitres du labo prouvés ; néons, caisses, borne, fumée corrigés | spawn (Guide, Varga, marchands, caisses, casino), train, clics (`ci_vie_10_clics`), néons de Bellerive (`ci_vie_3_salles`), témoin d'eau du labo ; `en_cours/15_tutoiement_partout.patch` et `16_script_du_train.patch` à relire et poser |
| Page et film | anciens | page privée à refaire (retirer Kukri et Katana), film à retourner sur l'île finale |

**Les fichiers de `en_cours/` n'ont été ni relus ni essayés** : arrêtés en plein travail. Les relire avant de les poser (base : la branche du 24/12 vers 20 h).
`parcours_en_cours.patch` recoupe les lots 15 et 16 : n'en garder qu'un.

## Essais finis pendant la pause, à lire (images gardées 7 jours, jusqu'au 31/12)
`gh api repos/HeraliZ/HeraliZ-ServeurMain/actions/runs/<n°>` : base 51648580851, forêt 51648601760, forêt en photos 51647652567, arrêt brutal 51647327199,
500 arbres 51647098594, creuser 51647095668, ClashWar 51647612364, clics 51648005569, salles 51647179059, spawn 51647562603, base du nouveau joueur 51647567924,
PvP 51647573644, labo 51647579165, cœurs 51646080671, carte M (serveur seulement) 51646084302, contrôle de branche 51648244737.
Répétition de l'île 51648453912 : échec au déballage de l'archive (`tar`, code 2), avant toute fabrication ; à comprendre d'abord.

## Ordre conseillé samedi
1. Lire les essais ci-dessus, corriger ce qui casse. 2. Reposer la question des quatre réglages. 3. Fabriquer l'île : un envoi de `outils/ile/**` sans `[skip ci]`
lance `ile.yml` (environ 25 min, puis l'éclairage), ensuite tracés, fond de carte, `outils/reglages_carte.py --bascule`, contrôle à 0 point, photos.
4. Finir carte M, ClashWar (tournoi), armures, feuillages. 5. Contrôles complets : `demarrage.yml` (mixins stricts), `essai_mise_a_jour.yml` (les jars en ligne ne sont
gardés sur GitHub que jusque vers le 26/12 au soir), `banc.yml` à 150 robots, conduite. 6. Page à jour, puis demander la mise en ligne.

## Pour refaire l'atelier (l'espace de travail du 24/12 a pu disparaître)
`outils_session/` : scripts de la session ; `@ATELIER@` y remplace le dossier de travail (à remplacer partout par le nouveau). L'atelier de l'île se recrée en copiant
`outils/ile` dans `@ATELIER@/ile`. Deux parties du même script s'annulent sur GitHub : attendre la fin de la première. L'île éclairée du 24/12 à 19 h 06 est dans la
Release `carte-ile`. Mise en ligne : `docs/NOUVELLE_CARTE.md` et `docs/MISE_EN_LIGNE_GITHUB.md`, seulement après un oui clair du propriétaire.
À lui rappeler : la version en ligne a encore des trous dans les arènes 1v1, 2v2 et 3v3, ne pas y lancer de ClashWar.
