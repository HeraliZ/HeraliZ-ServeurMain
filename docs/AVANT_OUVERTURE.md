# Avant d'ouvrir le serveur (audit final du 23/11)

Tiré des 440 essais de `TESTS_EN_JEU_17NOV_carte-ile.md` (sections 1 à 57) et des 6 relectures du code du 23/11.
Rien de cette liste n'a encore été testé en jeu. Le numéro (§) renvoie à la section d'origine de la fiche.

## Le jour J

- Sur le Ptero : `/whitelist off` (le fichier du dépôt la remet si on fait une « installation complète »).
- Pendant l'ouverture : toute mise en ligne se fait **avec** la case « redémarrer » (sinon le serveur garde les anciens
  mods alors que le launcher donne déjà les nouveaux : joueurs refusés par l'anticheat).
- Après chaque redémarrage : « Journaux du serveur » sans erreur nouvelle.
- **Version de l'audit du 23/12 en ligne** depuis le 23/12 à 23 h 48 (heure française) : serveur redémarré sans erreur, site et
  launcher à jour ; à vide, 20 TPS et 1 ms par tick.
- Voter une fois sur chaque site de vote, avec un compte du site : hérals et PB arrivent en jeu. (La mise à jour du site n'a pas
  pu confirmer la clé de Top-Serveurs : contrôle trop strict, corrigé sur la branche, à confirmer par un vrai vote.)
- Administration du site → Paramètres → Authentification : exiger la double authentification (un compte admin du site peut
  commander la console du serveur).

- **Caisse de Noël** : posée dans aucun monde (carte lue en entier le 24/12), ses clés ne servent donc à rien sans elle.
  `/heraliz givecrate <pseudo> noel` (op 4), puis la poser au spawn.
- **Bâtisseur** : s'il n'a pas d'apparence, se mettre devant lui et taper `/pnj apparence batisseur moi`.
- **Dans l'ordre** : mise en ligne, 20 minutes d'essai avec un compte neuf et sans droits, sauvegarde sur le panneau du Ptero,
  `/wipe reouverture` (deux codes à recopier), `/whitelist off`.

## Essais à faire avant d'ouvrir

### Connexion et arrivée
1. Lancer par le launcher, jouer 10 min avec Discord ou OBS ouvert, se déconnecter, revenir : « Jeu validé », aucune
   alerte de l'anticheat chez le staff. *1 joueur + 1 staff.* (§33, 46, 47, 51)
2. Un pack de textures dans `resourcepacks` : la partie démarre et la connexion est acceptée. (§33)
3. Se connecter avec le plus gros inventaire possible (sac plein d'armes, Curios pleins), ouvrir coffre du clan, coffre
   VIP, recycleur plein : aucune expulsion « Packet too big ». (§28)
4. Nouveau compte : Guide, Varga, tutoriel des bases ; un 2e compte du même clan clique « Quitter le tuto » : inventaire
   rendu exact, départ sur l'île. *2 comptes.* (§6, 11, 24, 49)
5. Voix et Tab : personne ne s'entend avant `/login`, tout le monde après ; Tab montre grade et tag de clan. *3 joueurs.*
   (§40, 50, 52)
6. **Arrivée en masse** : 12 comptes jamais inscrits se connectent en 30 s : tous entrent (voir la question sur
   l'anti-bot d'AuthMe). (§57)

### Bases et raids
7. Raid d'un clan sur un autre (C4, charges, échelle) : les murs cassent comme prévu. *2 clans.* (§27, 49, 51)
8. Créer un clan : 30 s après, le matériel de la première base est dans le coffre du clan, une seule fois ; déposer et
   prendre pendant une sauvegarde, redémarrer : rien en double ni perdu. (§30, 31, 41)
9. Objet à vie dans un coffre de base, `/base effacer` inventaire plein, libérer une case : l'objet revient une seule
   fois. (§41)
10. `/sethome`, mourir, « À la base » ; `/home` ou `/rtp` sous les tirs : refusé. *2 joueurs.* (§45, 50, 52)
11. Recrue sans le droit « Ouvrir les coffres » : `/clan quitter` dans la base, les coffres restent refusés 10 min. (§57)

### Loot et conteneurs
12. Ouvrir des conteneurs partout (villes, bunkers, salle à carte, T7, largage, corps, joueur à terre), en courant,
    accroupi, arme en main : tout s'ouvre, jamais « Tu ne vois pas ça d'ici » à tort. (§34, 49)
13. Vider des conteneurs et attendre : le loot revient (`/heralizloot zone <zone> info`). (§31)
14. Salles à carte : bonne carte ouvre, mauvaise refusée, carte usée, déconnexion dedans = devant la porte fermée. (§2, 3, 51)
15. Bunkers : carte des Bois au lecteur du dehors ouvre (annonce), carte du Pic et rouge refusées, lecteur du dedans
    rouvre. (§1, 27)

### Argent, boutique, caisses, échanges
16. Bâtisseur : 500 brindilles, « Max » inventaire presque plein, Échap, double clic : solde exact, rien sans
    « Confirmer ». (§25)
17. Arme achetée au Passeur, revendue à Mila, une autre recyclée : jamais plus que prévu. (§25, 29)
18. Bourse de hérals : recycleur de terrain, fusion, rachat par Mila, copie en créatif refusée, hôtel des ventes refusé.
    (§8, 52)
19. Recycleurs du spawn et de la carte : recycler, reprendre, redémarrer : chaque objet une seule fois. (§24, 29, 50)
20. `/trade`, achat en PB avec solde trop bas (objets rendus), hôtel des ventes vente + achat. *2 joueurs.* (§8, 51)
21. Caisses : ouvrir Camo, Événement, Gemme, Vote, Quête ; aucun objet de Noël dedans ; clé de Noël donnée par le staff,
    caisse Noël ouverte (spammer le clic, fermer pendant la roue, se déconnecter pendant la roue : 1 lot par clé). (§54, 55)

### Combat, mort, réanimation, inventaire
22. Déconnexion en combat sur la carte = mort ; au spawn = vivant ; `/spawn` en combat refusé ; deux `/tpa` = une seule
    téléportation. (§27, 51)
23. Extraction, aussi sous le feu : arrivée sans « EN COMBAT », quitter aussitôt et revenir : rien perdu. (§7, 27)
24. Mort avec sac plein et bourse : un autre joueur récupère tout sur le corps. (§8, 37)
25. À terre puis relevé ; à terre puis achevé : une seule mort, pas de tir à terre. (§35, 49)
26. Tirer avec toutes les armes (aussi en 4G) : aucune fausse alerte de l'anticheat. (§34)
27. Après une sauvegarde automatique, déconnexion/reconnexion : inventaire, sac, armes, position intacts. (§30, 49)
28. Première connexion du jour avec des armes à skins : les skins apparaissent (journal du jeu : « 92 programmes
    prêts, 0 en échec »). (§50, 57)

### Clans, saison, quêtes
29. Capturer le drapeau d'une ville : points dans l'onglet Saison. (§7)
30. Quête de Varga : étape finie, déconnexion, progression gardée. (§4, 41)
31. Après un `/stop` propre : banque, membres, territoires, comptes, quêtes, `/profil` intacts. (§30, 31, 35, 50)

### ClashWar (serveur d'essai, `/clashwar lancer`)
32. Partir avec inventaire plein, fusil équipé, sac, Curios, objet à la souris : tout revient une seule fois (même mort
    ou déconnexion à la clôture). *4 comptes.* (§42, 44, 49, 50, 51)
33. `/clashwar regarder` / `quitter` plusieurs fois, recycleur juste après : rien en double. (§24, 42)
34. Moins de 3 clans : pas de primes ; 3 clans ou plus : primes et clés une seule fois. *6 comptes.* (§24, 31)

### Événements
35. `/event`, puis `/event lancer largage avec_points` (op) : un largage tombe sur l'île, sa caisse donne du loot. Tout seul :
    toutes les 3 h 30, avec au moins 4 joueurs. (§6, 49)
36. Hélicoptère abattu : coffre T7 + 2 T6 fermés pendant le feu, puis ouverts. (§13, 31, 44, 51)

### Staff
37. `/depart info` « prêt », `/heralizloot point liste`, `/salle liste` (12), `/pnj liste`, `/zones info`. (§1, 3, 5, 6, 25, 27)
38. Journal après 1 h de jeu : aucune erreur nouvelle ; `/diag etat` sans échec d'écriture. (§27, 30, 45, 49, 52)
39. Droits : un op 2 ne peut pas `/camos ajouter`, `/quete reset`, `/bourse donner` ; `/redemarrage 5` puis
    `annuler` : rien ne redémarre. (§49, 51, 52)

### Bases façon Rust et nouveaux écrans (23/12 au soir, seulement une fois en ligne ; compte NON op, dans sa base)
40. Escalier en L, en U et en colimaçon posés juste derrière une porte : on les monte debout, en courant, sac au dos.
41. Trappe : l'ouvrir d'en bas, grimper (aussi sans viser l'échelle bien en face), la refermer d'en haut ; un zombie en
    dessous ne monte pas.
42. Porte de garage : ouvrir, fermer, un coffre posé juste à côté ; un inconnu ne l'ouvre pas.
43. Marteau, clic droit maintenu sur une porte : « Tourner » la change de sens ; après 10 minutes, le choix a disparu.
44. Barreaux et vitre du Bâtisseur : clic droit en visant l'ouverture de la fenêtre ; on tire entre les barreaux, la vitre
    arrête la balle ; le marteau les rend.
45. C4 : 1 sur le bois, 2 sur la pierre, 4 sur la tôle, 8 sur le blindé ; portes, garage et trappe : 1, 1, 2 et 4.
46. Roue du plan : les 17 pièces, le prix en rouge quand il manque des brindilles ; armoire : les trois onglets.
47. `/clan` : les neuf onglets ; recycleur ; journal de quêtes ; un marchand ; mourir une fois (écran de mort).
48. Atelier d'arme : poser puis retirer un accessoire, un camo et un sticker ; l'arme reste entière à l'écran.
49. Table d'armurier : fabriquer un objet « Fabricable », essayer un objet où il manque quelque chose (refus en rouge).
50. `/hdv` : mettre un objet en vente, l'acheter avec un autre compte, retirer son argent. Distributeur du casino : déposer,
    retirer, mourir : le compte est intact.
51. Carré collé à un triangle : longer ses murs en poussant dedans, dans les deux sens, en courant et en sautant : on glisse sans
    s'accrocher ; accroupi, suivre le bord d'une fondation penchée sans tomber ni s'arrêter.

### Nouveautés de la nuit du 24/12 (seulement une fois en ligne ; à deux, sur un vrai PC)
52. Armes en main, se regarder l'un l'autre : marcher, courir, viser, tourner la tête, ranger l'arme. Corps normal, aucune secousse ;
    les images par seconde doivent être meilleures qu'hier, surtout à plusieurs armés. En cas de souci : `/dessinarmes origine`.
53. Skins d'armes (les 64 refaits, plus aucun morceau en 3D) : Or, Diamant, Damascus, Phénix, Singularité, un skin de Noël, sur
    un fusil, un pistolet et un sac ; les tenir, les inspecter, tirer. Autocollants et StatTrack toujours en place. Atelier, onglet
    Camo : chaque carte montre l'image du skin, un clic l'essaie sur l'arme. Un couteau : comme avant.
54. Tirer sur la pierre, le bois, la tôle, un mur penché d'une base : de petits trous propres, à plat sur le mur.
55. Traverser une grande ville en courant : aucun conteneur ne change de forme sous les yeux (ils sont allégés au-delà de 40 blocs).
56. Forêt, rivière, ville, à midi, au coucher du soleil, sous la pluie et la nuit : aucune image violette et noire, aucun scintillement.
57. Son personnage : mêmes choix qu'avant ; se regarder dans l'inventaire, dans le créateur, et regarder les autres de près.
58. Les quatre casques de vision nocturne, la nuit : chacun a sa vue ; tirer à côté éblouit un instant. En cas de souci : réglage
    `vue_nocturne_par_casque` de `config/heraliz_armory-client.toml`.
59. Lampes, lanternes, fûts, jarres, lits, gravats, grillages, garde-corps, caisse de largage : à leur place, bien éclairés, on passe et on
    s'arrête aux mêmes endroits qu'avant.
60. Forêt et villages : les arbres ont un tronc continu et de vraies branches ; un portillon de clôture, dans un village ou une ferme, est
    toujours un portillon, il s'ouvre et se ferme.
61. Hache et pioche : couper un arbre, miner un gisement, frapper dans le vide, inspecter, courir, changer d'objet au milieu d'un coup, mourir
    au milieu d'un coup. Même vitesse de récolte qu'hier ; vu par un autre joueur, l'outil est bien dans les mains.
62. Créateur de personnage avec un compte neuf : le décor est là, chaque image choisie se voit sur le personnage, « Tout au hasard », la
    flèche de retour en arrière, « Valider ». Puis avec un ancien personnage : il n'a pas changé.
63. Une arme avec des autocollants et un StatTrack : tirer et recharger, tout reste en place et l'image ne saccade plus. Ouvrir l'écran de
    personnalisation : poser un autocollant, puis un StatTrack.
64. Changer de profil graphique en jeu : l'écran de rechargement est noir, plus rouge.
65. En forêt, avec le compteur d'images à l'écran : `/arbres anciens`, regarder 30 secondes, puis `/arbres nouveaux` au même endroit.
    Les nouveaux ne doivent rien faire perdre. Si un PC perd des images : garder « anciens » chez ce joueur, ou pour tous
    `arbres_nouveaux = false` dans `world/serverconfig/heraliz_affichage-server.toml` (compte au redémarrage).
66. Cœurs et nourriture en pixels : se blesser, saigner, avoir faim ; les nombres restent lisibles de jour comme de nuit.
67. Armures : porter deux ou trois tenues complètes (8 pièces), se regarder, viser, s'accroupir, regarder un autre joueur de près et de
    loin. Les treize tenues retirées ne sortent plus d'aucun conteneur ni de l'onglet créatif. Compte neuf : la tenue de départ a ses 8 pièces.
68. Miner chaque sorte de rocher jusqu'au bout, abattre un épicéa et un bouleau : l'entaille s'ouvre, l'arbre tombe, la récolte est la même.
69. Coffre T7 et caisse de largage : le nouvel écran s'ouvre, la fouille avance, le butin se prend, l'écran se ferme en s'éloignant.
70. Mourir près d'une base ou au bord d'une ville, rester 5 secondes sur l'écran de mort, puis revenir ; plus tard `/diag etat`, ligne
    des tronçons : aucune écriture abandonnée.
71. Porte de bunker et sas : ouvrir, passer, s'éloigner de plus de 150 blocs, revenir : le jeu ne plante pas.
72. En grande ville : courir, tourner aux coins de rue, monter aux étages, regarder par les fenêtres et depuis un toit. Aucun bout de mur, de sol ou
    d'immeuble ne doit manquer, même un instant. Puis casser un mur de sa base et regarder au travers. Si quelque chose disparaît : `/lumiere caches non`
    chez ce joueur, ou pour tous `morceaux_caches = false` dans `world/serverconfig/heraliz_affichage-server.toml` (compte au redémarrage).
73. Zombies : rester 3 minutes au même endroit dans la nature, un zombie vient traîner ; refaire dans sa base, porte fermée, avec l'armoire posée :
    aucun ne vient. Marcher 10 minutes sur une route : on en croise, et aucun n'apparaît d'un coup devant soi.

## À prévoir à part

- **Soir chargé** : « Lenteurs du serveur » (profil 60 s) avec de vrais joueurs ; départs groupés à la borne ;
  `/diagclient 30` au spawn avec 20 joueurs armés.
- **Tournoi** (lancé à la main par un admin, `/clashwar lancer`) : essais 32 à 34 en vrai, arènes prêtes à temps en 4v4.
- **Redémarrages** : pendant le feu de l'hélicoptère, pendant une porte de bunker ouverte ; coffre du clan, profils,
  recycleur de la carte intacts après.

- **« Failed to initialize graphics window » au lancement** : bug rare de Forge (sa petite fenêtre de chargement), vu une fois sur une
  soixantaine de lancements automatiques. Le joueur relance le jeu, c'est tout.

## Peut attendre après l'ouverture

Visuels des camos et skins, écrans du ClashWar, bandeaux et textes anglais/russe, images par seconde, équilibrage
(zombies, récolte, tenues), confort (`/money`, `/profil`, staff caché), décor, outils du staff.
