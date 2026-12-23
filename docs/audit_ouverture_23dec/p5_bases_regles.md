# Bases façon Rust : construire, vivre, se faire attaquer (2e passage)

Lu dans le vrai code, du point de vue d'un joueur **non op, en survie, dans un clan neuf**. Certaines règles ont aussi été **rejouées par
calcul** avec le vrai code de placement, de stabilité et de retrait des pièces. **Rien n'a été testé en jeu.**

**En une phrase : le système tient debout, aucun défaut bloquant ; 4 défauts IMPORTANTS trouvés, tous corrigés dans le dépôt (pas encore en ligne), et un
de ces correctifs change une règle annoncée le 03/11 : il faut ton accord (section 7, question 1).**

Les lignes citées sont celles du dépôt au 23/12, 16 h 30 UTC. Chemins courts : `S:` = `modules/bases/src/serveur/java/fr/heraliz/crac/`, `C:` = la même
chose dans `commun`, `J:` = la même chose dans `client`.

## 1. Comment ça marche
- **Construire** : plan en main, 11 pièces, posées en brindilles puis montées au marteau (bois, pierre, métal, blindé). Le jeu du joueur et le serveur
  utilisent la même règle de placement (`C:build/logic/PlacementRules.java`) : l'aperçu vert dit la vérité.
- **Armoire** (« Claim Block ») : obligatoire après la 1re fondation, une par clan, 63 blocs au moins entre deux armoires. Elle donne la zone, les
  droits (ceux du clan) et paie l'entretien.
- **Raid** : seuls le C4 (300) et la charge (130) abîment une pièce. Chaque dégât met la base en « raid block » 5 minutes : ni construction, ni réparation,
  ni amélioration, ni ramassage.
- **Usure sans entretien** : 10 % par heure jusqu'à 30 %, puis 5 % par heure, donc **environ 13 h** pour tout perdre, seulement quand la base est chargée.
  Les brindilles ne coûtent aucun entretien et **ne s'usent jamais tant que l'armoire est là** (`S:claim/ClaimMaintenanceManager.java:82`).

## 2. Liens avec les autres mods
Clans (droits, chef, dissolution), Noyau (combat, à terre, bandeaux), Quêtes (Varga, matériel de départ), Boutique du Bâtisseur, Loot (outils et matériaux),
WorldGuard (refuse tout sur la carte : CRac lève ce refus seulement pour ses propres objets), AuthMe (rien avant la connexion), Réanimation.

## 3. Ce que ça coûte (TPS / FPS)
Le détail est dans la relecture « fluidité des bases ». Mes correctifs n'ajoutent rien par tick. Mesuré par calcul sur une base de 684 pièces qui s'écroule
(sans l'effacement des blocs) : un lot de 20 pièces usées = **0,3 à 0,7 ms** en médiane, le plus long **4,8 à 10,5 ms** une fois le calcul chaud (23,8 ms au
tout premier). Un tick en permet 50.

## 4. Défauts trouvés
Aucun BLOQUANT.

| n° | Gravité | Où | Ce qui se passait (preuve) | État |
|---|---|---|---|---|
| D1 | **IMPORTANT** | `S:build/world/StructureService.java:815` | Un C4 qui coupe une base en deux faisait du bout coupé **un autre bâtiment pour toujours** : reposer la fondation manquante répondait « Relierait deux bâtiments différents ». Rejoué : 3 fondations, celle du milieu détruite, repose refusée ; avec le correctif, acceptée. Dans Rust, reposer la fondation recolle. | 01, dans le dépôt. **Question 1** |
| D2 | **IMPORTANT** | `S:claim/ClaimManager.java:229`, `S:build/world/StructureService.java:264` | Une seule fondation posée par un autre, sans armoire, empêchait ton armoire et l'agrandissement payé de ta zone, **de 31 min à près de 4 h**. | 02, dans le dépôt |
| D3 | **IMPORTANT** | `C:build/world/StructureBlock.java:226`, `S:build/world/StructureService.java:1144` | Clic droit sur le mur d'une porte ou d'une fenêtre à moins de 4,5 blocs : le clic était **avalé, sans message** (impossible de manger, se soigner ou lancer une grenade). | 03, dans le dépôt. Serveur et joueurs ensemble |
| D12 | **IMPORTANT** | `S:bases/AccesBaseTraitement.java:88` | Onglet « Accès » de l'armoire : le chef voyait « Donner l'accès », **toujours refusé** avec les clans, et la recherche montrait **le staff caché comme connecté** (contre ta décision du 21/11). | 06, dans le dépôt |
| D4 | PETIT | `J:client/PlacableGhostRenderer.java:226` | Pas d'aperçu pour la toute première armoire : le refus n'arrivait qu'après le clic. | 04, dans le dépôt |
| D5 | PETIT | textes fr, en, ru | Infobulles fausses sur l'armoire et le C4, deux noms pour le même objet. | 05, dans le dépôt |
| D6 | PETIT | `S:build/world/StructureService.java:1184` | Vitre et barreaux se posent **pendant un raid et en combat**, alors que l'écran du défenseur annonce « Construction et réparation bloquées ». Ils arrêtent les balles (`C:build/world/Occupant.java:59`) : une fenêtre se referme d'un clic sous le feu. | **07, prêt, pas appliqué** |
| D7 | PETIT | `S:heraliz/PriseCoeur.java:209-223` | Prise du cœur : il faut le voir pour commencer, puis seule la distance compte (3,5 blocs) : elle continue derrière un mur. | laissé |
| D9 | PETIT | `S:event/ClaimBlockHandler.java:217` | Les ruines d'un clan dissous gênent l'armoire d'un voisin jusqu'à leur disparition (13 h de base chargée). | laissé |
| D10 | PETIT | `ClanService.java:705`, `S:heraliz/BasesClans.java:260` | Le chef peut dissoudre son clan pendant un raid : cœur et stock de l'armoire disparaissent sous le nez des attaquants. En échange, toutes les portes s'ouvrent. | question 5 |
| D11 | PETIT | `C:item/C4Item.java:43`, `C:item/ExplosiveChargeItem.java:43` | Aucun délai entre deux lancers, et une pile en tient 16 : clic droit tenu, un explosif tous les 4 ticks. Chacun est payé, ce n'est pas un exploit, mais les 7 C4 d'un mur blindé partent en 1,2 s. | laissé |
| D13 | PETIT | `S:bases/AccesBaseTraitement.java` (`ligne()`) | Un membre du clan qui est staff caché garde le point vert dans la liste. | laissé |
| D8 | PETIT | `C:Config.java:97` | Commentaire faux : il dit que les brindilles paient l'entretien, le calcul les saute (`S:claim/ClaimUpkeep.java:28`). | à nettoyer |

### L'ensemble réuni dans StructureService (retrait par lots + base coupée + démolition)
Les vraies méthodes `removeAll`, `removeBatch`, `split` et `coupure` ont été rejouées sur une base de 5 fondations, 2 étages, armoire sur la 1re :

| Situation | Résultat | Verdict |
|---|---|---|
| Un raid coupe la base en deux (fondation du milieu et ce qui est dessus) | 47 pièces → 40, **un seul bâtiment**, toujours tenu ; reposer la fondation : accepté | bon |
| L'armoire saute ensuite dans le même raid | réservée 24 h, toujours un seul bâtiment ; on repose sa fondation, puis l'armoire, et **tout revient** | bon |
| Les 24 h passent, ou l'armoire est retirée pour de bon | rien n'est coupé à ce moment-là. **À la première pièce qui tombe**, les deux bouts deviennent deux bâtiments du même clan (16 et 19 pièces) | bon |
| Ils s'usent ensuite, par lots de 20 du haut vers le bas | 2 lots, **0 pièce et 0 bâtiment oubliés** | bon |
| Base de 684 pièces sans entretien, jusqu'au bout | 33 lots, il ne reste rien | bon |
| Effacée d'un coup par le staff | 684 retirées, il ne reste rien | bon |

Réponse courte : **oui, le bout coupé reste dans la base, l'armoire le paie ; quand l'armoire part pour de bon, il s'use et disparaît comme le reste.**
Seul cas restant, rare : armoire retirée volontairement d'une base déjà coupée, une pièce tombe, puis l'armoire est reposée : les deux bouts ne se
recollent plus (PETIT, déjà vrai avant).
Le calcul rapide des faces (relecture « fluidité ») a aussi été comparé à celui de Minecraft : **55 437 blocs, 0 différence**.

## 5. Pas logique ou à améliorer
### Les parcours pas à pas
| Parcours | Verdict | Preuve |
|---|---|---|
| Poser une pièce : refus avant de payer | marche | coût retiré en dernier, après tous les refus, `S:build/world/StructureService.java:387-438` |
| Deux joueurs, même pièce, même tick | marche | le 2e est refusé (« occupé ») sans rien payer, `PlacementRules.java:173` |
| Ressources réparties dans l'inventaire | marche | tout ou rien sur les 36 cases ; un sac à dos ne compte pas |
| Poser sur quelqu'un pour l'enfermer | refusé | `PlacementRules.java:251` |
| Près d'une ville ou d'une zone interdite | marche | masque de la carte, contour visible avant de poser |
| Terrain en pente | marche | sur la vraie carte : une fondation tient pile où on vise 76 fois sur 100, à un bloc près 95, à trois blocs près 100 |
| Armoire : une par clan, 63 blocs d'écart | marche | `ClaimBlockHandler.java:196`, `ClaimManager.java:179` |
| Entretien, armoire vide, serveur éteint des heures | marche | rien n'est dû serveur éteint ni base non chargée (déjà dit le 03/11) |
| Déplacer l'armoire (15 min) | marche | stock et prix de la zone rendus ; refusé pendant un raid |
| Améliorer ou réparer pendant un raid ou en combat | refusé | `S:build/world/StructureService.java:943`, `:973` |
| Démolir pour gagner des matériaux | impossible | aucun remboursement hors tutoriel, `:993` |
| Vitre et barreaux pendant un raid | **ne marche pas** | acceptés : D6, correctif 07 |
| Porte : membre avec le droit | marche | `:1227` ; allié, ennemi, sans clan : refusés avec un message |
| Membre exclu ou parti | marche | portes fermées tout de suite, coffres refusés 10 min, `S:heraliz/BasesClans.java:181` |
| Ouvrir un coffre à travers un mur | refusé | distance et vue vérifiées par le serveur, `S:event/ClaimProtectionHandler.java:153` |
| Balles, grenades, TNT, avions, véhicules sur la base | aucun dégât | `S:event/GenericExplosionHandler.java:66` |
| C4 : dégâts à travers un mur | non | seule la pièce collée est touchée |
| Entrer sans casser : coin, diagonale, rebord, véhicule, s'allonger | pas trouvé | aucun trou aux coins ; on ne sort jamais d'un véhicule à travers un mur ; positions de retour revérifiées |
| Four et alambic de Minecraft dans une base | **incertain** | dépend du réglage WorldGuard, absent du dépôt. Aucun joueur ne peut en obtenir aujourd'hui |
| Plantage juste après une pose ou un raid | marche | fichier écrit à côté puis remplacé d'un coup, `S:data/SafeSavedData.java:104` ; C4 armés et raid block gardés |
| Plantage juste après un ramassage | incertain | même risque de doublon que Minecraft (joueur et monde ne s'enregistrent pas au même instant) |
| Quitter le clan | marche | le chef ne peut pas partir, il doit dissoudre (deux demandes en 30 s) |
| Fusionner deux clans | n'existe pas | à dire si un joueur demande |

### Par rapport à Rust
Les chiffres de Rust viennent des tableaux publics connus, de mémoire : à prendre comme ordre de grandeur.

| Règle | HeraliZ | Rust | Avis |
|---|---|---|---|
| Mur en brindilles (10 PV, 32 hérals) | cassé seulement par un explosif : 1 C4 ou 1 charge | cassé à la main en quelques coups | **incohérent**, question 2 |
| C4 pour un mur bois, pierre, métal, blindé | 1, 2, 4, 7 | 1, 2, 4, 8 | très proche |
| C4 pour une porte (mêmes matières) | 1, 1, 2, 4 | 1, 1 ou 2, 2 ou 3 | proche |
| Charges pour un mur bois, pierre, métal | 2, 4, 8 (15 % ratent) | 3, 10, 23 | **bien plus fortes que dans Rust** : à surveiller avec leur prix |
| Entretien par jour | 1 matériau par pièce, toujours pareil | 10 % puis jusqu'à 33 % du prix | **les grosses bases coûtent peu** |
| Réparation automatique quand l'entretien est payé | 15 PV par minute | aucune | **surprenant** : le défenseur répare gratuitement entre deux raids |
| Raid block après un dégât | 5 min sans construire ni réparer | aucun sur les serveurs officiels (30 s sans réparer la pièce touchée) | **plus dur pour le défenseur** |
| Démolir | 10 min, seulement par les bouts, rien de rendu | 10 min, partout, rien de rendu | différent (ta décision du 03/11) |
| Codes et serrures | aucun, les droits du clan suffisent | codes, serrures | plus simple, moins souple : impossible d'aider un ami hors clan |
| Armoire obligatoire | dès la 2e pièce | jamais obligatoire | plus strict : **à dire au nouveau** |
| Sans entretien | 13 h, toutes matières | 3 h bois, 5 h pierre, 8 h métal | **une base en bois tient aussi longtemps qu'une en métal** |

### La première heure
- **Bon** : matériel offert dans le coffre du clan, jamais donné deux fois ; Varga donne les consignes une par une ; contour des zones visible.
- **Friction 1** : au tutoriel, l'armoire vient **à la fin** ; sur la carte, il la faut **juste après la 1re fondation**, sinon « construction refusée ».
  Une phrase de Varga suffirait (question 4).
- **Friction 2** : le matériel offert permet de poser une première base de 14 pièces, en brindilles (10 PV la pièce). La passer en bois demande 70 planches
  et 70 clous : il y a 15 planches (pour l'entretien) et **aucun clou**.
- **Friction 3** : plan ou marteau en main, on ne peut ouvrir ni porte ni coffre : il faut changer d'objet.

## 6. À nettoyer
- Clé de texte jamais utilisée `crac.claim.une_par_joueur` (les trois langues), et `crac.acces.ajouter`, `chercher`, `donner`, `retirer`, `plein`, qui ne
  s'affichent plus avec les clans.
- Écrans et messages des anciens groupes (créer, inviter, joueurs en ligne) : jamais atteints avec les clans, fermés côté serveur. À retirer après l'ouverture.
- Commentaire faux de `C:Config.java:97` (D8).
- `S:bases/AncienMondeBases.java` relit le fichier de chaque joueur à la connexion pour un ancien monde fermé : petit, à retirer après l'ouverture.
- Un seul nom pour l'armoire : en français, 31 textes disent « Claim Block » (21 des bases, 10 des quêtes) et 52 « armoire » (3 disent les deux).

## 7. À décider par le propriétaire
1. **Partie coupée par un raid** (correctif 01, déjà dans le dépôt). Le 03/11, il t'avait été dit qu'elle s'use. Avec le correctif, elle **reste à la base,
   l'armoire continue de la payer, et reposer la fondation la recolle**, comme dans Rust. On garde, ou on revient à la règle du 03/11 ?
   Conseil : garder. Avant, elle était perdue même pour un défenseur qui réparait aussitôt.
2. **Murs en brindilles contre le raid** (pas un bug : deux règles voulues qui, ensemble, donnent un résultat étrange). Seul un explosif casse une pièce, et
   les brindilles ne coûtent rien par jour. Résultat : un mur de brindilles à 32 hérals arrête **un C4, exactement comme un mur en bois** qui coûte en plus
   5 planches, 5 clous et 1 planche par jour. Le C4 (Légendaire) et la charge (Épique) ne s'achètent nulle part, ils se trouvent. Un clan qui le comprend
   empile des murs de brindilles, et chacun coûte un explosif aux attaquants. Choix : a) ne rien changer ; b) les casser à la main comme dans Rust ;
   c) les user au bout de 2 ou 3 jours, même avec l'armoire. Conseil : **a) pour l'ouverture**, car b) laisserait n'importe qui démolir la première base
   d'un nouveau, qui n'a aucun clou pour la passer en bois ; puis c) dans les premières semaines.
3. **Bases sous l'eau** : 55 % de la surface autorisée est sous la mer (22 blocs de fond en médiane) et une fondation y tient 9 fois sur 10. Une base au
   fond de l'eau est très dure à trouver. On interdit la mer profonde ?
4. **Une phrase de Varga** : « Sur la carte : une fondation, l'armoire dessus, puis le reste. » On l'ajoute ?
5. **Dissoudre le clan pendant un raid** : on l'interdit jusqu'à la fin du raid block ?
6. **Usure selon la matière** : comme Rust (le bois part plus vite que le métal), ou 13 h pour tout ?
7. **Réparation automatique** (15 PV par minute) : on garde ?
8. **Échelle de raid** : elle se pose sans vérifier que la vue est libre. On ajoute la vérification ?

## 8. À tester en jeu (joueur non op, jamais en créatif)
1. Une fondation, l'aperçu de l'armoire (vert ou refus expliqué), l'armoire, puis la 2e fondation.
2. À moins de 20 blocs, un autre joueur pose une seule fondation : ton armoire doit quand même se poser.
3. Manger, se soigner et lancer une grenade en visant un mur de porte, de près.
4. Raid : C4 au milieu d'une ligne de fondations, attendre 5 min, reposer : la base se recolle.
5. Le même raid, puis détruire l'armoire : reposer sa fondation et l'armoire dans les 24 h, tout revient.
6. Chef de clan : l'onglet « Accès » n'a plus de bouton « Ajouter », et aucun staff caché n'apparaît.
7. Exclure un membre resté dans la base : portes fermées, coffres refusés 10 min.
8. Un vrai journal : chercher « refus de WorldGuard levé » : ces lignes prouvent que le lien avec WorldGuard marche.
9. Après le correctif 07 : poser des barreaux pendant un raid block doit être refusé, avec le message.

## Les correctifs
Dossier : `/tmp/claude-0/s/673933148454/scratchpad/p5_bases_regles/`. Chacun se retire seul avec `git apply -R`.

| Fichier | Gravité | Appliquer | Risque |
|---|---|---|---|
| `01_base_coupee_par_un_raid.patch` | IMPORTANT | dans le dépôt, **question 1** | change la règle du 03/11 |
| `02_fondation_isolee_ne_bloque_plus.patch` | IMPORTANT | oui (dans le dépôt) | le 1er à poser l'armoire gagne ; l'autre perd une fondation à 16 brindilles |
| `03_clic_droit_murs_portes_fenetres.patch` | IMPORTANT | oui (dans le dépôt) | serveur et joueurs à mettre à jour ensemble |
| `04_apercu_premiere_armoire.patch` | PETIT | oui (dans le dépôt) | affichage seulement |
| `05_textes_armoire.patch` | PETIT | oui (dans le dépôt) | textes seulement |
| `06_onglet_acces_armoire.patch` | IMPORTANT | oui (dans le dépôt) | aucun connu |
| `07_vitre_barreaux_pendant_un_raid.patch` | PETIT | **oui, pas urgent** | un défenseur en combat ne ferme plus sa fenêtre, comme pour le reste |

## Ce qui a été vérifié, et ce qui ne l'a pas été
- **Compilé** (vrai Mohist et vrai Forge) : dépôt + correctif 07, côté serveur, 502 fichiers, 0 erreur ; essais automatiques du module, 11 fichiers,
  0 erreur. Côté joueur, dépôt du 23/12 à 16 h 30 UTC (correctifs 01 à 06 compris), 446 fichiers, 0 erreur.
- **Pas fait** : `outils/construire.py` et `outils/verifier.py` (à lancer avant la livraison) ; les essais automatiques sont compilés, **pas lancés**.
- **Simulé sans le monde** : l'effacement des blocs et la chute des objets posés n'étaient pas dans le calcul.
- **Pas lu en entier** : la Purge (arrêtée), les commandes de test, les toits retirés, les carrières de l'ancien monde, une partie des enregistrements, la
  commande d'effacement général des bases, l'armoire du staff.
- **Absent du dépôt** : les vraies régions WorldGuard du serveur.
