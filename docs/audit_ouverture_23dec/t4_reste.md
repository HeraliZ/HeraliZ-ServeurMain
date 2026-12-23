# t4 : contre-relecture du 23/12 (carte, butin, bunker, boutique, PNJ, événements, interface, ClashWar, réglages, site)

But : trouver ce que les corrections du jour cassent, avant les joueurs. Lu en entier : les 5 164 lignes de corrections de
ces 8 modules, tous les réglages, plugins, outils, workflows et scripts du site changés aujourd'hui (jusqu'au commit 704ab10a).

**Aucun défaut bloquant ni important trouvé.** 3 petits défauts avec correctif (dont un dans mon premier correctif du site),
2 remarques sans danger, 1 remarque retirée (mon erreur).
**Rien n'a été testé en jeu par moi.** Vérifié ici : compilation des 8 modules (0 erreur nouvelle), calcul de toute l'économie,
outils relancés dans une copie, vrai PHP et vrai nginx pour le script du site, journaux des essais automatiques du soir.

## 1. Ce qui casse ou ne marche pas comme annoncé

| Gravité | Où | Ce qui casse, avec la preuve | Correctif |
|---|---|---|---|
| PETIT (piège pour plus tard) | `outils/equilibrage_armes.py:331-335` | Cet outil calcule la rareté d'un accessoire d'après sa baisse de recul. Le recul de 4 crosses a été adouci aujourd'hui (861ba71f), pas leur rareté. Relancé, il les baisse d'un cran dans `raretes.json` (l. 807, 808, 821, 822) : `stock_heavy1` et `stock_heavy2` Peu commun vers Commun, `hera_cqr_stock` et `hera_cqr_stock_tan` Rare vers Peu commun. Couleur, prix, butin, recyclage et fabrication changeraient sans que personne l'ait voulu. Prouvé : relancé sur la version d'hier, il ne change rien ; sur celle d'aujourd'hui, ces 4 lignes. **Sans effet en jeu tant que personne ne le relance.** | `raretes_crosses.patch` : les 4 raretés sont écrites dans l'outil. Relancé avec : fichier identique |
| PETIT (site) | `site/vm/theme.sh:260-261` | Depuis aujourd'hui, chaque envoi qui touche le site recharge PHP, même si rien n'a changé. Un rechargement coupe les pages en cours. Essai avec un vrai PHP 8.3 et un vrai nginx : la page en cours reçoit l'erreur 502, les suivantes passent tout de suite. Le jour de l'ouverture : une connexion au launcher, une création de compte ou un achat en PB tombé à cet instant échoue. L'achat n'est pas perdu : le serveur le revoit toutes les 30 s et rend les PB | `php_sans_coupure.patch` : PHP rechargé seulement si le réglage a changé. **Déjà en place** |
| PETIT (site), **trou de mon propre correctif** | `site/vm/theme.sh:263-264` (commit cbe31776) | Si le rechargement de PHP échoue une fois, le script s'arrête mais le nouveau réglage reste écrit. À l'envoi suivant, il le trouve identique, affiche « déjà réglé » et ne recharge plus : PHP garde l'ancien nombre de pages (5 d'origine) et le journal dit le contraire. Prouvé en rejouant le bloc avec une panne simulée | `php_sans_coupure_suite.patch` (1 ligne, **à ajouter**) : si le rechargement échoue, l'ancien réglage est remis, le script continue et réessaie au prochain envoi. 5 cas rejoués : bons |
| (retiré à la relecture) | `SupplyCrateEntityServeur.java:47`, `ExtractionTerminalEntityServeur.java:63` | Le rapport disait « 96 blocs au plus » d'après `view-distance=6` de `server.properties` : sur la carte, la distance de vue est de **8**, imposée par `heraliz_distances-server.toml`. Les notes du code (« 128 blocs ») sont justes. Revérifié : `DistanceVue.java:65`. C'était mon erreur ; aucun autre point du rapport n'en dépend | Rien à faire |
| PETIT (affichage) | `EcranBoutique.java:137-140` | Site lent : l'écran s'ouvre sans le solde ; si le solde arrive juste au moment où le joueur valide, « Paiement en cours » s'efface trop tôt. S'il reclique, le serveur refuse (`BoutiqueServeur`, `OCCUPES`) : jamais deux paiements | Rien à faire |
| PETIT (affichage) | `ModModels.java:76`, `ModeleTrain.java:87` | Images de l'hélicoptère et du train lues en arrière-plan : si on les voit avant la fin de cette lecture, ils sont noirs quelques images, une seule fois par partie. Avant, le jeu se figeait | Rien à faire |

Correctifs : `/tmp/claude-0/s/673933148454/scratchpad/t4_reste/`. Aucun ne touche le jeu. `raretes_crosses` et `php_sans_coupure` sont
déjà enregistrés (commit cbe31776, pas par moi) : contenu vérifié, identique. **`php_sans_coupure_suite` reste à ajouter**, avant
l'envoi sur `main` : il s'applique par-dessus (`git apply --check` bon).

**Conseil pour demain** : ne rien envoyer sur `main` qui touche le site pendant l'heure d'ouverture, même avec le correctif.

## 2. Relu et bon

### Argent et objets
- **Calcul complet refait** (189 articles vendus, 327 recettes, 218 règles de recyclage, 5 échanges, prix de la bêta compris) :
  aucun gain sans fin. Au mieux, un objet acheté rend 40 % de son prix. Aucune recette faite seulement d'achats, aucune ne se revend ni ne
  se recycle plus cher que ses matières. Mila n'achète jamais ce que donne le Contremaître.
- **Boutique en PB** : chaque refus répond ; un achat n'est ni livré ni payé deux fois ; site muet : PB rendus plus tard.
- **Bons** : attente de 2 minutes avant de croire « pas versé » ; plus possible d'avoir le bon et les PB.
- **Caisses** : « 3 jours de grade » n'est plus tiré pour un grade à vie ; même règle que l'achat d'un grade.
- **`/wipe reouverture`** : objets en attente effacés, exécutions débloquées remises à zéro, champion du mur effacé.
- **Kits** : nourriture toujours bonne (même donnée que celle lue par le butin). Inventaire plein : l'objet attend.
- **Duel du casino** : redémarrage pendant un duel, chacun reprend sa mise.
- **Table d'armurier** : l'arme posée au sol est réservée à l'artisan, et lui seul touche les points de saison.
- **Cadeau du jour** : les 3 bandages annoncés sont donnés ; sans place, ils attendent.
- **`/trade`, `/tpa`** : demandes répétées limitées, rien d'autre ne change.

### Butin
- Tables T1 à T7 : fichiers valides, 18 copies identiques, seuls les 2 accessoires voulus retirés, parts inchangées (écart le plus
  grand 0,001 point ; + 2,2 % au plus pour un autre accessoire).
- Les 2 accessoires retirés : plus de recette, plus de vente, plus de butin ; ceux qui en ont un peuvent encore le recycler.
- Coffres T7 préparés pendant le chargement : aucun appel à la carte graphique hors du fil d'affichage.

### Cartes d'accès et bunkers (joueur NON op)
- Le passage de carte est fait avant que WorldGuard ne voie le clic ; un joueur à terre, en match ou pas connecté reste refusé ; une
  carte ne perd qu'un passage ; un lecteur bloqué se débloque sans gêner un passage en cours.
- Barricades : refusées au spawn, permises sur la carte, retirées après 24 h. Celles posées avant aujourd'hui n'ont pas de date :
  elles restent (voulu, `BarricadeEntity.java:48`). **À regarder ce soir** : s'il y en a encore au spawn devant un PNJ ou une porte,
  se mettre à côté et taper `/kill @e[type=heralisz_bunker:wooden_barricade,distance=..20]` (enlève aussi celles posées par le staff
  dans ces 20 blocs).

### Carte
- **Borne de départ** : un joueur par tick, les autres restent surveillés ; anneau bleu moins souvent au-delà de 4 départs.
- **Véhicules** : quitter le jeu assis contre une base repose le joueur du bon côté, avant l'enregistrement ; place prise de loin
  rendue ; messages des objets retirés refusés. Un vrai passager ne voit aucune différence.
- **Corps** : disparition à l'heure du monde, comme annoncé ; un corps dont la tenue ne se dessine pas ne fait plus planter le jeu.
- **Zombies** : pas d'apparition naturelle des mutants ; bruits seulement sur la carte, sans envoi inutile. Plafonds inchangés.
- **Gaz de la frappe** : même protection que les zones de gaz (masque dans un emplacement Curios compris).
- **Hélicoptère, caisse, fumées, extraction** : vus de plus loin ; la petite astuce utilisée n'a pas d'autre effet.
- **Train, bagages, tableaux, ascenseur** : bagages hors de vue pas dessinés, voyageurs et cabine bons à deux joueurs.
- **Coffres personnels** : un coffre ouvert sans rien changer n'est plus réenregistré ; tout vrai changement l'est toujours.
- **Portes du spawn** : le refus est dit au joueur. **`/spawn` sur la carte** : toujours refusé à un non op, avec la bonne phrase.
- **Grillages militaires** : les balles passent ; liste ajoutée à celle de TaCZ, rien de remplacé.

### Quêtes, événements, ClashWar
- Missions et quêtes du jour « salle à carte » : sautées si aucune salle de cette couleur, et reviennent dès qu'elle existe.
- Sauvegarde des quêtes étalée sur 10 s : départ d'un joueur, quête payée et arrêt du serveur écrivent toujours tout de suite.
- Fabrication d'une arme : comptée une seule fois, même table fermée aussitôt.
- Varga, mission T6 : vrai sur la copie de la carte (67 conteneurs au nord, 27 à la plateforme, aucun à l'aérodrome).
- ClashWar : retour en plein match = attente en salle, puis match suivant ; calcul des points et du classement inchangé ; jamais de
  lancement tout seul.
- `/event` répond à tous.

### Interface et images par seconde
- Premier écran, reconnexion après redémarrage (étalée sur 40 à 60 s), messages d'information : bons.
- Objets vus de loin : rien ne disparaît ni ne reste après un changement de monde (chaque liste gardée est vidée).
- Captures du soir (vrai jeu) : arrivée, fouille, quêtes, carte, inventaire, saison s'affichent bien.

### Textes, identifiants, réglages
- 11 055 textes présents en français, anglais et russe, mêmes arguments, aucune clé manquante dans le code.
- Aucun identifiant inconnu. Tous les fichiers de réglages se lisent.
- `/recharger anticheat` relit vraiment son fichier ; l'heure des quêtes de clan est bien celle de Paris.
- Essais automatiques du soir : le serveur démarre avec tous les mods, aucune erreur des 8 modules relus ici.

### Site, workflows, outils
- `theme.sh` : chaque réglage est essayé avant d'être pris, sinon l'ancien est remis. Un échec au milieu laisse le site et le
  téléchargement du launcher ouverts (les téléchargements en cours finissent) ; seule la fin du script manque et l'envoi est en
  rouge : relancer « theme ».
- `verifier.sh` : lecture seule.
- « Vrai jeu automatique » : jamais lancé par un envoi sur `main`, aucun secret, ne change que la copie d'essai.
- Outils relancés (crafts, marchands, butin des armes et des zombies, recyclage, quêtes du jour, caisses, accessoires, silencieux,
  raretés) : ils réécrivent exactement les fichiers du dépôt, sauf celui du tableau. `zones_construction.py` demande la carte : pas
  relancé, pas changé aujourd'hui.

## 3. À tester en jeu (compte NON op, en survie)

1. **Carte d'accès** : ouvrir une salle verte, attendre dedans, ressortir ; puis une porte de bunker. C'est le test le plus important.
2. **Départ** : 5 joueurs ou plus sur la borne en même temps ; tous partent, l'un après l'autre.
3. **Véhicule** : quitter le jeu assis contre le mur d'une base (conducteur, puis passager), revenir : jamais dans la base.
4. **`/boutique`** : ouverture, achat, puis achat suivi d'une déconnexion ; vérifier le solde et l'objet.
5. **Caisse** avec un grade à vie ; **bon** avec des PB.
6. **Table d'armurier** à deux, inventaire de l'artisan plein.
7. **Coffre personnel** : prendre un objet, fermer, se déconnecter aussitôt, revenir.
8. **Hélicoptère** : arrivée, chute, épave et fumée vues à une centaine de blocs (128 au plus) ; premier train vu de la partie.
9. **Frappe au gaz** avec un masque, puis sans.
10. **ClashWar** : se déconnecter en plein match, revenir.
11. **`/redemarrage`** : tout le monde revient sans rien faire.
12. **Mission T6 de Varga** : 5 conteneurs sur l'île du nord (peu sont pleins en même temps : prévoir du temps).

## 4. Ce qui reste incertain

- Le vrai trajet d'un clic avec WorldGuard et AuthMe sur le serveur en ligne : lu dans leur code, pas vu en jeu.
- Le nombre de pages PHP selon la mémoire de la machine du site : juste sur le papier, à lire dans le journal de « verifier ».
  Regarder aussi que le dernier envoi du site d'aujourd'hui est en vert : je n'ai pas consulté GitHub.
- L'affluence elle-même (150 joueurs) : aucun essai ici ne la remplace.
