# Les événements de la carte — guide de branchement

Ce document est le **contrat** de tout événement du serveur (largage, zone chaude, hélicoptère, cargo, convoi…).
Avant d'en coder un, le lire ; quand il est fini, chaque case de la section 2 doit être cochée. Un événement qui ne
coche pas tout ne part pas en ligne.

Le but du serveur est le **classement des clans** : un événement qui ne rapporte pas de points de saison ne sert à rien.

Repères : **[existe]** = déjà dans le code ; **[à faire]** = pas encore codé ; **[à valider]** = chiffre ou choix des
propriétaires.

---

## 1. Le principe

- Un événement = **une classe**, rangée dans **un seul module** : `modules/evenements` (mod `heraliz_evenements`)
  **[existe depuis le 25/10]**. Plus jamais d'événement éparpillé dans un autre module.

### Ajouter un événement, concrètement (le module existe)
1. Une classe `modules/evenements/src/serveur/java/fr/heraliz/evenements/serveur/<Nom>.java` qui implémente `Evenement`
   (`id`, `refus`, `demarrer`, `actif`, `seconde`, `annuler`, `coffreOuvert` ; `minute` pour un événement sans heure fixe
   qui décide lui-même quand partir, comme l'hélicoptère) ; modèles : `Largage.java` (planning), `Helico.java` (hasard).
2. Une ligne dans `PartieServeur.init` : `Directeur.enregistrer(new <Nom>());`.
3. Ses outils communs dans `Outils` : `annoncer` (notification en haut à gauche, par secteur), `secteur`, `journal`,
   `pointsSaison(joueur, "<id>")` ; mémoire sur le disque dans `Etat` (`ouvrir`, `recompenser` AVANT les points).
4. Ses points : `events.points.<id>` et `events.par_jour.<id>` dans `serveur/config/heralisz_clans/saison.json` (l'onglet
   Saison les montre tout seul) + textes `gui.saison.l.<id>` et `gui.saison.c.<id>_plafond` dans les langues du mod des
   clans. Pour un classement de clans (zone chaude) : `SaisonApi.event("<id>", classement, participants)` et
   `events.multiplicateurs.<id>`.
5. Ses textes : `heraliz_evenements.nom.<id>` et ses annonces dans les 3 langues du module.
6. Son planning : un créneau dans `serveur/config/heraliz_evenements/planning.json` ; ses lieux : `/event point ajouter
   <id> <nom>` en jeu.
7. Les tests à faire en jeu dans `docs/TESTS_EN_JEU_*.md`.
- Un **Directeur d'événements** (dans ce module) les lance tout seul : planning dans un fichier
  (`serveur/config/heraliz_evenements/planning.json`, relu sans redémarrer), conditions vérifiées, un seul exemplaire actif
  par type, annonces par **secteur** de la carte M (A1, B2… : jamais la position exacte), journal, points.
- **Rien ne tourne hors événement** : sans événement en cours, le Directeur fait un seul contrôle par minute.
- On **réutilise les briques qui existent** (tableau ci-dessous) au lieu de les recoder.
- Tout ce qui est un chiffre (durées, points, butin, lieux) est **une donnée** dans un fichier, pas dans le code.

### Les briques déjà là (détail : `docs/GAME_DESIGN_25OCT.md` §2.2)

| Brique | Où | Sert à |
|---|---|---|
| Trajectoire d'avion calculée des deux côtés (pas d'entité) | `monde` · `airstrike/strike/FlightPath` | avion cargo, patrouille et chute d'un hélicoptère |
| Caisse larguée en parachute | `monde` · `airstrike/entity/SupplyCrateEntity` | largage public |
| Zone de feu sans blocs de feu, fumée de signal | `monde` · `airstrike/entity/EffectCloudEntity` (`NAPALM`, `MARKER`) | épave en feu, colonne de fumée visible de loin |
| Coffre T7 temporaire (apparaît, disparaît, vidé plus tôt) | `loot` · `PointsT7.apparaitre(...)`, `declencher(...)` | caisses d'un événement |
| Partage des points selon les dégâts | `clans` · `ClanEvents` (`DEGATS_BOSS`) | qui a abattu l'hélicoptère, le boss |
| Vagues de zombies autour d'un point | `clans` · `territory/Assauts`, `assaut.json` | défense d'une zone, d'une épave |
| Capture de zone (rayon, contestation, barre) | `clans` · territoires | zone chaude |
| Extractions par vagues | `monde` · `com.heraliz.extraction` | cargaison à ramener |
| Train calculé d'après l'horaire (pas fait de blocs, balles qui s'arrêtent dessus) | `monde` · `train/` (`BallesTrain`) | modèle du cargo en mer |
| Carte M (secteurs de 500 m, calques) | `monde` · `heraliz_carte` | afficher un événement par secteur |
| Notification en haut à gauche | celle des vagues d'extraction | annonce d'un événement |
| Saison des clans | `clans` · `SaisonApi` (`pve`, `event`, `raid`) | tous les points |

---

## 2. Brancher un nouvel événement : la liste obligatoire

Recopier cette liste dans le compte rendu de l'événement et cocher.

**Directeur**
- [ ] La classe de l'événement est dans `modules/evenements` et se déclare au Directeur : identifiant (`largage`,
      `zone_chaude`, `helico`…), durée maximale, conditions de lancement.
- [ ] Conditions minimales : assez de joueurs **sur la carte** (réglable, ex. 15 pour l'hélicoptère) ; jamais pendant un
      ClashWar ; jamais au-dessus ou à côté du spawn, d'une zone VIP ou d'une base de clan (distance réglable) ; un seul
      exemplaire actif de ce type.
- [ ] Entrée dans `planning.json` (jours, heures, probabilité) ; commandes staff `/event lancer|annuler|liste`.
- [ ] Redémarrage du serveur pendant l'événement : soit annulé proprement (rien de donné), soit repris avec le temps
      restant ; jamais donné deux fois.

**Lieux**
- [ ] Points préparés **hors ligne**, en lecture seule d'une copie de la carte (outil sur le modèle de
      `outils/extractions_carte.py`) : sol valide, jamais dans l'eau (sauf événement en mer), accessible à pied.
- [ ] Commande staff pour en poser en jeu : `/event point ajouter|retirer|liste <type> <nom>`.
- [ ] Contrôle léger au moment du lancement (claim de base proche, zone VIP, bloc du dessus).

**Annonces**
- [ ] Textes en **français, anglais et russe** : clés dans `assets/heraliz_evenements/lang/`, envoyées par
      `Component.translatableWithFallback(clé, texte français, args...)`.
- [ ] Notification en haut à gauche (comme les vagues d'extraction), **par secteur** (« Largage dans le secteur B2 »),
      jamais les coordonnées exactes.
- [ ] Annonce avant le début si c'est un rendez-vous (10 à 15 min avant), annonce de fin et du gagnant.

**Points de saison** (le plus important)
- [ ] Une **clé du barème** dans `serveur/config/heralisz_clans/saison.json` (ex. `"largage": 5`, `"helico": 10`), avec sa
      valeur par défaut aussi dans `Bareme.defaut()`.
- [ ] Appel côté serveur : `SaisonApi.pve(joueur, "<clé>", quantité)` pour un exploit, ou
      `SaisonApi.event("<événement>", classement, participants)` pour un classement de clans (multiplicateur dans
      `events.multiplicateurs` du barème).
- [ ] Partage par **contribution** (dégâts, temps tenu…), pas au dernier tir ; contribution liée au clan du joueur **au
      moment** où il agit.
- [ ] La récompense est **notée sur le disque AVANT d'être donnée** (numéro d'événement « récompensé ») : après un
      plantage, jamais donnée deux fois.
- [ ] Un événement lancé par le staff est **« sans points »**, sauf option explicite pour un event officiel.
- [ ] **Plafond par clan et par jour** pour cet événement (ex. 2 hélicoptères récompensés par clan et par jour).
- [ ] La nouvelle clé est ajoutée à l'onglet **« Saison »** du clan (voir plus bas) avec son libellé et sa condition.

**Butin**
- [ ] Tables T6 / T7 existantes de HeraliZ Loot (`PointsT7`, `t7_largage`, `t7_mallette`…) ; contenu tiré **une seule
      fois**, à la première ouverture, puis gardé.
- [ ] Jamais un objet vendu par un PNJ (sinon on l'achète pour le revendre : règle déjà en place chez Mila).
- [ ] **Un objet d'événement à revendre** dans chaque coffre d'événement (règle ci-dessous).

**Carte M, journal, performances**
- [ ] Calque « Événements » de la carte M : secteur de l'événement en cours (pas le point exact).
- [ ] Journal : une ligne par étape dans `heraliz_evenements/journal.log` (début, lieu, participants, gagnants, points,
      fin, annulation).
- [ ] Hors événement : **rien** ne tourne. Pendant : une seule entité si possible, contrôles **une fois par seconde** sur la
      liste des joueurs (jamais de recherche d'entités dans une zone à chaque tick), effets dessinés chez les joueurs.
- [ ] Mesuré avec `/diag mesure` pendant l'événement et au banc (`/bots scenario`) : ticks dans les objectifs (moyenne
      ≤ 30 ms, 95 % ≤ 40, 99 % < 50).

**Tests** (à faire en jeu par les propriétaires ; à lister dans `docs/TESTS_EN_JEU_*.md`)
- [ ] Lancement par le planning et par le staff ; deux événements à la même heure ; aucun lieu valide.
- [ ] Points : 3 clans + un solo ; vérifier `/saison journal <tag>` ; redémarrage au milieu ; plafond du jour.
- [ ] Déconnexion, mort, changement de clan pendant l'événement.
- [ ] Les 3 langues : aucun texte qui déborde.

### L'objet d'événement à revendre (règle du propriétaire) — **codé le 25/10** (rien testé en jeu)

Chaque coffre d'événement contient **toujours** un objet d'événement. **Revendu à Mila** (marchand racheteur du spawn), il
donne des hérals au vendeur **et des points de saison à son clan**. Trois objets (rendus validés le 25/10,
`maquettes/evenements/objet_evenement_propositions.png`), du plus courant au plus rare : plus il est rare, plus il vaut.

| Objet (identifiant figé) | Rareté | Prix chez Mila | Points de saison | Plafond / clan / jour | Chance (largage) |
|---|---|---|---|---|---|
| Dossier classé (`heraliz_evenements:dossier_classe`) | Rare | 120 hérals | 2 | 5 | 65 % |
| Mallette scellée (`heraliz_evenements:mallette_scellee`) | Épique | 300 hérals | 4 | 3 | 28 % |
| Disque dur militaire (`heraliz_evenements:disque_dur_militaire`) | Légendaire | 700 hérals | 8 | 2 | 7 % |
| Boîte noire d'hélicoptère (`heraliz_evenements:boite_noire_helico`, 25/10, enregistreur de vol orange refait à la demande du propriétaire : `maquettes/helico/boite_noire_v2_zoom.png`) | Légendaire | 400 hérals (choix du propriétaire) | 12 (choix du propriétaire ; seuls points de l'hélicoptère) | 2 | hélicoptère seulement (100 %) |

En moyenne, l'objet d'un largage vaut environ 210 hérals et 3 points (≈ 1/3 des 8 points du largage) : un bonus, pas une
source principale (Mila paie 200 hérals un composant légendaire, 250 une arme légendaire).

| Règle | Détail |
|---|---|
| Où c'est réglé | prix et chances par événement : `serveur/config/heraliz_evenements/objets.json` ; points et plafonds : `events.points.objet_<id>` et `events.par_jour.objet_<id>` de `serveur/config/heralisz_clans/saison.json` ; rareté : `RARETES_IMPOSEES` de `outils/loot_armes.py` |
| Jamais achetable | aucun PNJ ne le vend ; pas dans les caisses de la boutique |
| Marqué à la création | étiquette `HeralizObjetEvenement` : numéro unique, événement d'origine (`largage#12`), signature HMAC du serveur (clé `heraliz_evenements/objets.cle` à la racine du serveur, créée au premier démarrage, **jamais dans le dépôt**) |
| Revente une seule fois | numéro écrit dans `heraliz_evenements/objets_vendus.txt` **avant** le paiement ; une copie ou un objet fait à la main n'est jamais racheté (Mila le refuse) |
| Écran de Mila | au survol : prix et « +N points de saison pour ton clan » ; sinon, en orange, pourquoi il n'y aurait aucun point (pas de saison, sans clan, **clan sans cœur**) et « Garde-le pour plus tard : il vaudra des points » ; même ligne sous le total de la vente ; « Tout vendre » laisse de côté les objets d'événement qui ne rapporteraient aucun point |
| Sans clan, sans cœur, hors saison | le vendeur touche les hérals, aucun point |
| Essai du staff | `/event objet <type>` (op 4) : un objet signé dans son inventaire ; il donne des hérals, **jamais** de points |
| Anti-relais | possible plus tard : pas de points si l'objet a changé de clan dans les dernières minutes **[à valider]** |

Avantage : un **solo** peut voler l'objet et le revendre à un clan, ou le garder pour les hérals ; le PvP continue après
l'ouverture du coffre.

**Déclarer un nouvel objet d'événement** (ex. la boîte noire de l'hélicoptère) :
1. `modules/evenements/src/commun/.../objets/ObjetsEvenement.java` : son identifiant dans `IDS` et une ligne `ITEMS.register` ;
2. son modèle dans `modules/evenements/outils/objets.py` (rendus validés d'abord), puis `--installer` ;
3. son nom dans les 3 langues de `heraliz_evenements` (`item.heraliz_evenements.<id>`) ;
4. son prix et ses chances dans `objets.json` (`prix.<id>`, et un tirage pour l'événement : `tirages.helico = {"<id>": 100}`) ;
5. ses points dans `saison.json` (`events.points.objet_<id>`, `events.par_jour.objet_<id>`), les mêmes valeurs par défaut dans
   `Bareme.defaut()`, et ses textes de l'onglet Saison (`gui.saison.l.objet_<id>`, `gui.saison.c.objet_<id>_plafond`) ;
6. sa rareté dans `RARETES_IMPOSEES` de `outils/loot_armes.py`, puis relancer le script ;
7. le coffre de l'événement l'obtient par `EvenementsApi.objetDuCoffre("<événement>#<numéro>")` à sa première ouverture
   (comme `SupplyCrateEntityServeur` pour le largage). Mila le rachète sans rien changer chez elle.

### L'onglet « Saison » du clan (codé le 25/10)

Les joueurs voient **comment gagner des points** dans l'onglet Saison (touche K). La liste est **construite par le
serveur** depuis le barème réel (`modules/clans/.../saison/SaisonVue.bareme()`) : un nouvel événement y ajoute **sa
ligne** (catégorie, clé, forme des points, condition) et ses textes dans les 3 langues du mod des clans :
`gui.saison.l.<clé>` (libellé), `gui.saison.c.<condition>` (condition). Formes de points disponibles :
`gui.saison.pts.<un|paire|plage|par_niveau|vente|plus|moins|coefs|pct|bientot>`. Une clé sans texte apparaît sous son
identifiant : `outils/verifier_langues.py` ne la voit pas, la vérifier dans l'aperçu (`modules/clans/outils/apercu_saison.py`).

---

## 3. Ce qui rapporte des points aujourd'hui

Vérifié dans le code le 25/10. Chiffres dans `serveur/config/heralisz_clans/saison.json` (relu par `/saison recharger`).

**Trois conditions pour tout :**
- **une saison doit être en cours** : elle commence toute seule au premier démarrage, et repart de 0 avec `/saison reset`
  (puis `/saison reset confirmer`) ; elle ne s'arrête qu'à la date posée par `/saison fin jj/mm/aaaa hh:mm` ;
- **le clan doit avoir posé son cœur** (CRac) : sans cœur, aucun point et pas de place au classement ;
- **le joueur doit être en survie** (11/11) : en créatif ou en spectateur (staff), aucune source ne donne ni ne retire de
  points ; le joueur le lit dans le chat.

Depuis le 11/11, chaque point gagné ou perdu a sa ligne dans le journal du serveur (`[saison] +40 pve [TAG] salle_rouge
(Pseudo) -> clan : …` ; zombies et conteneurs : une ligne par joueur et par minute) et chaque point refusé dit pourquoi
(`[saison] pas de points : salle_rouge (Pseudo [TAG]) : clan sans coeur pose dans sa base`, la même raison au plus toutes
les 10 minutes). Le détail reste dans `heralisz_clans/saison_journal.log` (`/saison journal <tag>`).

| Source | Points | Conditions | Où c'est branché |
|---|---|---|---|
| Zombie / mutant / Brute | 0,01 / 0,02 / 0,5 | hors vagues de capture ; plafond 50 pts par joueur et par jour (petites actions) | `ClanEvents` |
| Boss | 60, partagé selon les dégâts | par clan et par boss : 100 %, puis 20 %, puis 0 dans la journée ; **boss mis de côté pour l'ouverture** | `ClanEvents`, `Saison.boss` |
| Salle à carte verte / bleue / rouge | 5 / 15 / 40 | une fois par recharge de la salle, au premier joueur en survie qui ouvre un de ses conteneurs (11/11 : le staff en créatif ne les prend plus) | `loot` · `RotationLoot.ouvrir` |
| Conteneur T1 → T6 | 0,05 / 0,1 / 0,2 / 0,4 / 0,8 / 1,5 | première ouverture ; plafonné | `loot` · `SaisonLoot` |
| Coffre d'événement T7 | 5 | première ouverture | `loot` · `SaisonLoot` |
| Vente aux PNJ | 1 point pour 1 000 hérals | objets trouvés seulement ; plafonné | `pnj` · `SaisonQuetes` |
| Arme fabriquée | 1 / 2 / 4 / 8 selon la rareté | plafonné ; 11/11 : l'arme que TaCZ pose aux pieds du joueur est comptée (avant : jamais) | `pnj` · `SaisonQuetes.ramassage` |
| Quête de Varga | 2 (10 avant le 11/11) | une fois chacune ; plafond des petites actions | `pnj` · `Moteur` |
| Quête de clan | 5 | 3 par jour, 2 par semaine ; temps et distance comptés seulement en jeu actif sur la carte | `clans` · `Quetes` |
| Kill d'un joueur / mort | +1 / −1 | hors même IP, même clan, victime sans arme ni armure ; même victime ×1, ×0,5 puis 0 sur 6 h ; jamais sous 0 | `ClanEvents`, `Saison.kill` |
| ClashWar | places 100 / 60 / 40 / 20, participation 5, **×2** | au moins 4 clans différents | `clashwar` · `Recompenses` |
| Prise du cœur (pendant la Purge ; à toute heure depuis qu'elle est arrêtée, 15/11) | −15 % au clan pris, +10 % à l'attaquant | une fois par clan pris et par Purge ; Purge arrêtée : une fois par 24 h (`prise_hors_purge_heures`) | `bases` · `PriseCoeur` |
| Capture d'un drapeau (25/10) | zone libre : 3 × valeur × difficulté (PVE) ; prise à un clan qui la tenait depuis 60 min : × 2 (PVP) — **depuis le 27/10, une zone n'est tenue que 2 h, protégée tout ce temps, puis redevient libre** (`tenue_min` de `heralisz_clans-common.toml`) : on ne la prend plus à un clan, seule la capture d'une zone libre compte (la ligne PVP de l'onglet Saison n'est montrée qu'avec `tenue_min = 0`) | même zone et même clan : 12 h ; mêmes deux clans sur la même zone : 48 h ; 40 points de capture par clan et par jour | `clans` · `Territoires.capturer`, `Saison.capture` |

| Largage public (25/10) | 8 au clan du premier qui ouvre la caisse | 3 par clan et par jour ; lancé par le staff : sans points sauf `avec_points` | `evenements` · `Largage` |
| Hélicoptère abattu (25/10, rien testé en jeu) | aucun par lui-même : 12 à la revente de sa boîte noire (`objet_boite_noire_helico`) | 2 par clan et par jour ; lancé par le staff : boîte noire « essai » (sans points) sauf `avec_points` | `evenements` · `Helico` |
| Cargo en mer (26/12, rien testé en jeu) | mallette de la passerelle 10, autres caisses 4 chacune, garde tué 0,25 | partagé selon le temps de tenue ; par clan et par jour : 2 mallettes, 6 caisses, 2 cargos pour les gardes (12 au plus par cargo) ; lancé par le staff : sans points sauf `avec_points` | `evenements` · `Escale` |

**Ne rapporte rien aujourd'hui** :
- le **largage d'une frappe aérienne demandée par un joueur** (jumelles) : sa caisse n'est pas un coffre T7 de HeraliZ
  Loot ; seul le largage public ci-dessus donne des points ;
- la **plateforme pétrolière** : clé `oil_rig` (60) dans le barème, mais aucun code ne l'appelle **[à faire]**
  (étude complète : `docs/EVENEMENT_OIL_RIG.md`).

---

## 4. Le catalogue des événements prévus

### 4.1 Largage public disputé — **codé le 25/10** (rien testé en jeu)
- **But** : escarmouche courte et fréquente : **toutes les 3 h 30** (demande du propriétaire, 25/10 ; `planning.json` :
  `"toutes_les": "3:30"`, premier départ 30 min après le démarrage si rien n'est prévu ; l'heure du suivant est gardée
  dans `heraliz_evenements/etat.json` : un redémarrage ne remet pas l'attente à zéro ; **refusé** (pas assez de joueurs,
  ClashWar, aucun lieu… ; règle du propriétaire du 27/10) : **pas de nouvel essai rapproché**, l'attente repart pour
  3 h 30 comme s'il avait eu lieu, et il part à ce moment-là si les conditions sont remplies ; journal : « pas lance (…),
  prochain essai a HH:MM (intervalle normal) » ; l'ancienne clé `reessai_apres` est ignorée).
- **Déroulement** : un point est **tiré au hasard sur la carte** (dans la bordure du monde moins 150 blocs ; sol à ciel
  ouvert, ni eau ni feuillage, terrain à peu près plat, à 48 blocs au moins des bases, jamais dans une zone VIP ni hors
  de la carte construite : 02/11, tirage en tâche de fond, sans gel ni terrain généré, annonce quelques secondes après le
  lancement ; réglages dans
  `serveur/config/heraliz_evenements/largage.json`, `"lieux": "poses"` ou `"les_deux"` pour utiliser aussi les lieux du
  staff). **Annonce à tous, dans le chat ET en notification, avec les coordonnées 6 minutes avant** (« Largage militaire
  dans 6 min · X …, Z … (secteur C4) »), **rappel 3 minutes avant** ; puis l'avion cargo passe et la caisse descend en
  parachute avec sa fumée (l'avion part 40 s avant la fin de l'annonce : passage et chute). La caisse disparaît au bout
  de 20 min si personne ne l'ouvre. Elle contient toujours un objet d'événement à revendre (ci-dessus), et rarement la
  hache-pioche de survie de HeraliZ Récolte (16/11 : 0,4 % des caisses, comme un coffre T7 ; `LARGAGE_RECOLTE` de
  `outils/caisses.py`, qui écrit la table `airstrike:chests/supply_drop` ; ce mod doit être sur le serveur, sinon
  Minecraft refuse toute la table). **Son contenu se
  découvre comme un coffre T7** (25/10, demande du propriétaire, pour le suspense) : même écran, objets cachés « ? »
  identifiés un par un, d'autant plus longtemps qu'ils sont rares, seulement pendant que quelqu'un regarde ; rien ne se
  dépose dedans (`fr.heraliz.loot.RevelationCaisses`, appelé par réflexion par la caisse ; identification gardée en
  mémoire seulement : après un redémarrage, ce qui reste se redécouvre).
- **Points** : 8 (catégorie Événements) au clan du **premier** joueur qui ouvre la caisse, 3 largages récompensés par clan
  et par jour au plus (`events.points.largage`, `events.par_jour.largage` de `saison.json`). Lancé par le staff : sans
  points, sauf `/event lancer largage avec_points`.
- **Code** : `modules/evenements/.../serveur/Largage.java` ; la caisse porte le numéro de l'événement
  (`Strike.evenement`, NBT `Evenement` de la caisse) et prévient `EvenementsApi.coffreOuvert` à sa première ouverture.
- **Lieux posés par le staff** (facultatif depuis le tirage au hasard) : `/event point ajouter largage <nom>` (sol dégagé,
  pas dans l'eau, loin des bases), utilisés seulement avec `"lieux": "poses"` ou `"les_deux"`.
- **Sans joueur près du lieu** : la zone visée reste chargée 2 min 30 (ticket de `StrikeManager`), la caisse apparaît
  donc toujours ; ensuite elle attend (au sol, ou figée en l'air si elle tombait encore) qu'un joueur s'approche. Depuis
  le 02/11, sa fumée et ses 20 min avant de disparaître se comptent à l'heure, que la zone soit chargée ou non, même sans
  joueur à 16 blocs (avant : figées, elle fumait et restait pour toujours) ; une caisse dans une zone déchargée disparaît
  dès que la zone se recharge. Les points sont donnés tant que la caisse est là (au moins 23 min après le lancement).
- **Essai sur le serveur de test (25/10, sans joueur, annonce raccourcie à 2 min)** : point tiré au hasard, annonce et
  rappel avec les coordonnées, départ de l'avion au bon moment, agenda `/event` toutes les 3 h 30, arrêt propre ; la chute,
  l'ouverture de la caisse, l'objet dedans et sa revente restent à voir en jeu.

### 4.2 Zone chaude (règles du propriétaire, 25/10)
- **But** : tenir une zone le plus longtemps possible sur une durée totale de **20 minutes** ; classement « events »
  entre deux ClashWar.
- **Lieux** : jamais au milieu de rien (sinon on campe de loin et on tue tout le monde) : **dans un bâtiment, sur un toit,
  une cour fermée** ; des lieux choisis par le staff (`/event point ajouter zone_chaude <nom>`), petits (rayon 6 à 10
  blocs), avec des murs et des fenêtres : ceux qui tiennent la zone ont un **avantage de position** (couverture), les
  attaquants doivent entrer.
- **Ce que voient les autres** : la **position grossière** de l'équipe qui tient la zone (le cercle de la zone sur la
  carte M et à l'écran, jamais les joueurs eux-mêmes) ; ceux qui tiennent sont **obligés d'être dans le cercle** pour
  compter.
- **Déroulement** : annonce 10 min avant (secteur) ; pendant 20 min, chaque seconde où un seul clan (ou un seul joueur
  sans clan) est dans le cercle lui fait gagner une seconde de tenue ; deux camps dedans = contestée, personne ne gagne ;
  vagues de zombies légères pendant la tenue ; à la fin, classement au temps tenu.
- **Points** : grille des events × 0,3 = **60 / 36 / 24 / 12** pour les 4 premiers clans (× 2 du ClashWar : 200 / 120 / 80
  / 40), 3 de participation ; il faut 60 s de tenue et au moins un combat pour compter ; une zone chaude par jour au départ.
  Coffre T7 au centre pour le 1er (ouvrable par lui seul 1 min, puis par tous) + l'objet d'événement.
- **Existe** : capture de zone (rayon, contestation, barre), cercle lumineux des drapeaux et des extractions, vagues
  `Assauts`, Directeur, annonces, lieux, `SaisonApi.event`.
- **Manque** : la classe `ZoneChaude` (zone temporaire, compteur par camp, HUD du temps tenu), le cercle sur la carte M.
- **Complexité** : moyenne. **Priorité** : 2 (après le largage).

### 4.3 Boss du monde annoncés (quand les boss reviendront)
- **But** : boss disputés au lieu d'être farmés en silence.
- **Déroulement** : le Directeur programme le réveil d'un boss et l'annonce 15 min avant.
- **Points** : 60 partagés selon les dégâts, 100 / 20 / 0 % par clan et par jour (déjà codé).
- **Existe** : donjons, réveil, partage des points. **Manque** : boss placés sur la carte, rééquilibrés (vie, dégâts),
  optimisés ; appel par le Directeur.
- **Complexité** : faible (après le travail sur les boss). **Priorité** : après le retour des boss.

### 4.4 Hélicoptère abattu — **codé le 25/10, revu le 19/11** (rien testé en jeu)
- Fiche d'origine : `docs/GAME_DESIGN_25OCT.md` §5 ; **règles du propriétaire du 25/10, qui l'emportent** : il n'attaque
  **que** les joueurs qui lui ont fait des dégâts (oubliés après 60 s sans nouveau tir) ; apparition **imprévisible** ; il
  s'écrase **là où il est abattu**, jamais dans l'eau, toujours à un endroit accessible.
- **Quand** : aucune heure dans `planning.json`. Après chaque hélicoptère (abattu, parti, annulé) : 4 h de pause, puis un
  instant tiré au hasard dans les 2 h suivantes ; dès le départ d'un hélicoptère, une heure provisoire (pause + hasard) est
  écrite (un arrêt du serveur pendant le vol ne casse pas le cycle). Heure gardée dans
  `heraliz_evenements/helico_etat.json` (hors du monde) ; au démarrage du serveur, une heure absente, passée ou dans la
  minute est repoussée de 30 à 60 min au hasard (jamais d'hélicoptère juste après un redémarrage). À l'heure prévue :
  10 joueurs en survie sur la carte au moins, pas de ClashWar, un seul à la fois ; sinon (27/10, règle du propriétaire)
  **pas de nouvel essai rapproché** : le cycle repart comme s'il avait eu lieu (4 h de pause puis un instant dans les 2 h ;
  l'ancienne clé `reessai_minutes` de `helico.json` est ignorée). Jamais annoncé à l'avance (staff : `/event helico info`). Le Directeur appelle `Evenement.minute` une fois par minute.
- **Vol** (module monde, `airstrike/entity/HelicopterServeur`, `api/HelicoApi`, `helico/Veille`) : entre par le bord de la
  carte le plus proche d'un joueur, au moins 56 blocs à l'intérieur de la bordure ; son tronçon d'arrivée est demandé par
  un ticket et jamais chargé sur le fil du serveur (60 s au plus, sinon perdu). Patrouille entre des points tirés sur la
  terre ferme près des joueurs (jamais au-dessus du point d'apparition, d'une zone VIP ni près d'une base de clan), 30 à
  45 blocs au-dessus du terrain relevé devant lui tous les 16 blocs ; il note au passage le dernier sol où il pourrait
  s'écraser. **Patrouille de 5 à 10 min** (au hasard) ; attaqué, il ne repart que 60 s après le dernier coup reçu, et
  jamais après **25 min de vol** ; il sort par le bord le plus proche (56 blocs à l'intérieur ; aucune récompense).
  Tronçon tenu chargé par un ticket qui le suit (19/11 : rayon 2, `rayon_ticket` de helico.json, avant 3 ; le tronçon
  voisin vers lequel il vole reçoit le sien juste avant qu'il y entre) ; jamais sauvegardé (redémarrage : plus là, rien
  donné).
- **Vu de loin** (19/11, demande du propriétaire : « à 60-70 blocs je ne le vois plus, il faudrait 200-300 blocs ») : le
  serveur n'envoie l'entité qu'à 64 blocs (spigot.yml `entity-tracking-range.other`) et la distance de vue est de 6
  tronçons (~96 blocs) ; ces réglages ne bougent pas (perfs). À la place, le serveur envoie sa position, son cap, son
  assiette, le régime du rotor et sa santé **4 fois par seconde** (`HelicoPositionPacket`, avant une fois) aux joueurs à
  moins de 320 blocs ; les autres n'ont que la marque de la carte M (toutes les 2 s). Chez le joueur, sans l'entité, le
  même modèle est dessiné à cette position jusqu'à **320 blocs** (`HelicoClient.rendreLointains`) : trajectoire prolongée
  et lissée entre deux paquets, pales qui tournent, éclairs des miniguns ; le brouillard de la distance de vue ne l'efface
  pas (celui de la météo, oui) ; trop loin pour la caméra, il est dessiné plus près et plus petit dans la même direction
  (même taille à l'écran). Dès que l'entité arrive (64 blocs), c'est elle qu'on voit, au même endroit et dans le même cap ;
  quand elle repart, le modèle lointain reprend d'où elle était. On le voit aussi tomber de loin. Le bruit du rotor au
  loin suit la même position (il baisse avec la distance, jusqu'à ~260 blocs). Le dessin ne coûte pas plus que celui de
  l'entité (rien de plus alloué à l'image). Un hélicoptère vu de loin ne peut pas être touché (ses morceaux n'existent que
  là où l'entité est envoyée).
- **Dessin** (26/12) : hélicoptère, épave, avions des frappes, cargo du largage et munitions sont écrits par
  `modules/monde/outils/aeronefs/` (`helicoptere.py`, `epave.py`, `avion_attaque.py`, `avion_cargo.py`, `munitions.py`, `ombres.py` ;
  `controle.py` compare leurs cotes à celles du serveur : canons, moteurs, zones touchables, points d'emport) et dessinés par la carte graphique
  (`airstrike/client/gpu`, version légère de loin). Explosions, feux et fumées : une seule nuée de particules, un seul dessin par image
  (`client/fx/Nuee`, recettes dans `Recettes`, image `effets.py`) ; un nouvel événement s'en sert tel quel : `Recettes.explosion`, `flamme`,
  `fumeeDeFeu`, `Traces.brulure`. Une fumée cachée derrière une autre n'est pas dessinée. Au plus 2 500 faces de près et 600 de loin par appareil (les générateurs s'arrêtent au-delà). Après tout
  changement de la nuée ou de l'écran de fumée : `opacite.py <dossier>` (0 cas moins opaque exigé : il cache des joueurs) et l'aperçu par le vrai programme `effets_apercu.py`.
  Une bombe passe par l'explosion de Minecraft (dégâts, recul) : son image et son bruit sont sautés chez le joueur (`ExplosionFrappeMixin`), donc envoyer l'impact AVANT l'explosion.
  Dans la fumée, le brouillard (`CloudFog`) prend le relais des bouffées : il doit être fermé avant qu'elles s'éteignent (`FERME`). Un joueur en survie y est aussi aveuglé
  (`smokeBlinds`), sauf derrière un mur ou à l'abri dans une base : juger la vue en survie, jamais seulement en spectateur.
  Écran de fumée et gaz : au-delà d'environ un écran et demi peint, dessinés en demi-taille (`client/gpu/DemiEcran`, `fumee_demi` de `heraliz_affichage-server.toml`), puis reposés
  d'après la profondeur ; prévu pour l'explosion de la cinématique et l'épave, pas branché. Contrôle des bords : `gl.py` (`demi`), essai `ci_fumee_demi.json`.
  `/appareils carte|fumee|modeles|leurres|demi|anciennes|compte|figer|anneau oui|non` (chez un joueur ; sauf `carte`, seulement en créatif ou en spectateur ; `anciennes` : les fumées
  d'avant le 26/12, `compte` : ce que la nuée envoie, au journal ; `figer` : tout s'arrête net, pour comparer deux dessins du même instant, essai `ci_fumee_fige.json` ;
  `anneau` : le brouillard de la fumée d'avant le 26/12 au soir, qui laissait voir à treize blocs à cinq blocs du centre, essai `ci_fumee_anneau.json`) :
  ancien dessin par le processeur, ou mesure avec et sans ; essais : `ci_helico_1.json`, `ci_helico_2.json`, `ci_frappes_2.json` (photos), `ci_frappes_3.json` (durées), `ci_ecran.json` (fumée et gaz de près), `ci_fumee_ancienne.json`
  (ancienne fumée contre nouvelle, même partie, même machine : seule comparaison sûre).
- **Carte M** : tous les joueurs de la carte voient l'hélicoptère en direct (pictogramme vu de dessus, tourné dans son
  sens de vol, rouge orangé, halo qui pulse) et l'épave tant qu'elle est là (pictogramme ambre), au-dessus des
  extractions ; infobulles « Hélicoptère militaire · abats-le pour récupérer sa boîte noire » et « Épave d'hélicoptère ·
  coffre fermé tant que le feu brûle, boîte noire dedans » (11/11). Le serveur envoie les positions toutes les 2 s
  (`HelicoCartePacket`, canal `airstrike:main` version 4 depuis le 19/11 : jars joueurs et serveur de la même
  fabrication), « retiré » à la fin ; chez le joueur, une marque non rafraîchie s'efface (6 s l'hélicoptère, 12 s
  l'épave), tout est vidé à la déconnexion. Pictogrammes `helico` et
  `epave` de `modules/monde/outils/icones_carte.py` (planche : `maquettes/helico/icones_carte.png`). Rien hors de
  l'événement.
- **Combat** : 3 600 PV (11/11, demande du propriétaire : 6 fois plus qu'avant, 600) ; sans coup reçu depuis 30 s, il
  regagne 1,5 % de ses PV max par seconde. Boîte de touche en 5 morceaux (`PartEntity` de Forge comme le dragon : 2 pour
  la cabine, 3 pour la queue ×1,25) que les balles de TaCZ
  touchent (vérifié dans TaCZ 1.1.8 : `EntityKineticBullet.MaybeMultipartEntity`) ; une balle qui traverse plusieurs
  morceaux ne compte que sur le premier (même projectile, même tick) ; seulement les dégâts d'un joueur, explosions ×2 une
  fois par tick. Un joueur en créatif ou en spectateur qui le touche le passe en « essai » (boîte noire sans points). Contre
  ses agresseurs : tir jusqu'à 60 blocs, poursuite jusqu'à 96 (au-delà, il ne les suit plus), cercle de 40 blocs. **Plus
  aucune alerte** (19/11, demande du propriétaire : « le joueur ne doit pas être prévenu, il doit toujours être prêt à se
  mettre à couvert » ; avant : son de verrouillage chez la cible 1,2 s avant la rafale ; la clé `alerte_s` est ignorée) :
  rafale de 8 coups de 2,5 toutes les 3 à 5 s, dès la fin de la pause (un rayon par coup, arrêté par le premier bloc :
  sous un toit, rien ; personne d'autre que la cible n'est touché) ; la rafale s'arrête si la cible n'est plus en vue, est
  à terre ou n'est plus un agresseur. Seul bruit : celui du minigun, en même temps que les coups (il repart au milieu
  d'une longue rafale).
- **Roquettes** (19/11, demande du propriétaire : « en plus des rafales, des missiles comme dans Rust, qui explosent et
  font plus mal mais moins souvent ; il faut se mettre à couvert dans un bâtiment ») : contre sa cible (toujours un de ses
  agresseurs, en vue, à portée de tir), une **salve de 4 roquettes** toutes les **12 à 18 s** (la première 6 à 9 s après
  le début de l'attaque), une tous les 4 ticks, par les deux flancs (`airstrike/helico/Roquettes`). Chacune vise les
  pieds de la cible, son déplacement anticipé (70 %), à 3 blocs près (au hasard), vole à 2 blocs par tick (un rayon par
  tick) et explose au premier bloc ou à l'eau, au passage de la cible, ou au bout de 5 s. Explosion : **8** au centre,
  moins jusqu'au bord (rayon **4,5**), multipliés par la part visible du corps (le calcul des explosions de Minecraft :
  derrière un mur ou sous un toit, rien) ; armure contre les explosions comprise (type de dégâts `airstrike:helico_roquette`,
  dans `is_explosion`) ; petit recul ; **seulement ses agresseurs** debout et en survie ; aucun bloc cassé, aucun feu.
  Chez le joueur : la roquette (pièce `roquette` du modèle des munitions), sa flamme, sa traînée
  de fumée, le « whoosh » du napalm au départ, et l'explosion des frappes (petite) à l'impact. Les roquettes en vol finissent
  leur vol si l'hélicoptère est abattu ; une roquette qui sort de la zone chargée disparaît (jamais de chargement).
- **Rage** (19/11, demande du propriétaire : « plus il a peu de vie, plus il attaque vite et longtemps ») : en proportion
  des PV perdus, de pleins PV (valeurs de base) à 0 PV : coups par rafale ×2 (`rage_coups`), pauses entre rafales ÷3
  (`rage_pauses`), pauses entre salves ÷2 (`rage_roquettes`). À mi-vie : 12 coups, pauses de 1,5 à 2,5 s, salves toutes les
  8 à 12 s. Sa régénération (sans coup reçu) le calme d'autant.
- **Chute et crash** : point de crash cherché une fois (`airstrike/helico/PointCrash`) : la position un peu en avant, puis
  autour jusqu'à 96 puis 200 blocs : sol naturel (étiquette `airstrike:sol_crash`, jamais de matériau de toit), sans eau ni
  feuillage, plat à 3 blocs près sur 9 × 9, 3 blocs pleins sous la surface au centre et aux 4 coins, surface à ±3 blocs de
  la hauteur médiane d'un anneau à 12 blocs (jamais un toit), tronçons déjà chargés, loin des bases (24), du point
  d'apparition (64) et des zones VIP ; zones VIP ou bases illisibles : point REFUSÉ, une ligne au journal, nouvelle lecture
  plus tard. Chute scénarisée de 5 à 8 s (spirale, rotation, descente qui accélère ; le bruit du rotor au loin s'arrête ; 26/12 : le rotor de queue
  saute, des morceaux se détachent, le nez touche 4 blocs avant le point de crash et laboure le sol jusqu'à lui) ;
  impact : explosion sans casse, petits dégâts tout près, bruit pour les zombies ; épave en feu 2 min à 3 min 30 (zone
  `NAPALM` sans bloc de feu, fumée noire `MARKER`) ; épave et fumée retirées 15 min après le feu (heures de jeu absolues,
  vérifiées même quand l'épave ne tourne pas). Aucun point valide : explosion en l'air, boîte noire posée sur le dernier
  sol valide survolé, sinon le sol le plus proche (contrôles relâchés), sinon rien (journal) ; tronçon pas chargé :
  demandé par un ticket, objet posé dès qu'il est là (60 s au plus), pas de coffre.
- **Coffre de l'épave** (11/11, demande du propriétaire : « les caisses doivent être là dès le début, juste inlootables le
  temps que le feu se dissipe ») : coffre T7 (`t7_coffre_armes`, à 2 blocs de hauteur au plus de l'épave, sur un sol de
  crash, jamais dans ni contre la carcasse) posé **dès l'impact** ; tant que le feu brûle, il refuse de s'ouvrir
  (`EvenementsApi.refusOuverture`, demandé par HeraliZ Loot à chaque essai, avant de tirer le contenu : rien n'en sort
  avant). 19/11 (demande du propriétaire : « pas de bruit de loquet, juste un petit message propre ») : plus de son de
  coffre verrouillé, seulement **« Caisse en feu · s'ouvre dans 1 min 20 s »** au-dessus de la barre d'objets (barre
  d'action, dessinée dans le bandeau du noyau, trait ambre ; `heraliz_evenements.helico.caisse_en_feu`). Seul chemin pour
  l'ouvrir : le clic droit (aucun entonnoir ne le vide ; il est incassable et résiste aux explosions, et sur la carte aucun
  bloc ne se casse, ni à la main ni par explosion). À la fin du feu, il s'ouvre à tous, avec la boîte noire à sa première
  ouverture, et reste 15 min comme avant. Annulé pendant le feu par le staff : le coffre encore fermé est retiré, rien
  n'est donné. **Redémarrage pendant le feu** (19/11, arrêt propre ou plantage) : coffre, boîte noire et caisses T6 restent,
  fermés jusqu'à l'heure de fin du feu (gardée dans `heraliz_evenements/etat.json`, clé `verrous`, rétablie au
  démarrage ; l'épave elle-même n'est jamais sauvegardée) ; à l'arrêt, un coffre qui n'avait pas trouvé de place au crash
  est posé tout de suite (sinon la boîte noire au sol). Pas de place au crash : nouvel essai à la fin du feu, sinon la boîte noire au sol à côté de
  l'épave (jamais dans la carcasse, devenue solide).
- **Deux conteneurs T6** (19/11, demande du propriétaire : « en plus du loot T7, deux lootables T6 aléatoires ») : posés
  dès l'impact avec les règles du coffre (cercles de 5, 8 et 11 blocs autour de l'épave, départ au hasard ; à 2 blocs de
  hauteur au plus de l'épave, sur un sol de crash, chaque case du bas sur un sol solide, ni dans ni contre la carcasse :
  toute leur boîte ; à 3,5 blocs au moins du coffre et l'un de l'autre ; face avant vers l'extérieur), tirés au hasard
  (deux différents) dans `lootables_t6` : des T6 militaires qui tiennent seuls au sol (caisse de missiles, caisse
  militaire scellée, coffre à munitions blindé, valise de drone, loot crash, loots militaires…; liste vide : tous les T6).
  Même feu que le coffre (même numéro d'événement, même message, sans bruit) et même durée (feu restant + 15 min ; vidés :
  retirés 30 s après) ; annulé pendant le feu par le staff : ceux jamais ouverts sont retirés (redémarrage : ils restent,
  fermés jusqu'à la fin du feu, comme le coffre). Pas de place au crash : nouvel essai à la fin du feu. Contenu tiré à la première ouverture dans la table T6 (bonus de loot compris), même écran de fouille qu'un
  conteneur de la carte, étoiles tant qu'il reste quelque chose. Ils sont **hors de la rotation du loot** (HeraliZ Loot,
  `ConteneursEvenement` : jamais rattachés à une zone ; fichier `heraliz_loot_conteneurs_evenements` par dimension, ils
  disparaissent à leur heure même après un redémarrage). Ni points de saison ni quête « fouiller » (comme le coffre de
  l'épave : ses points viennent de la boîte noire).
- **Collision de l'épave** (11/11) : 8 boîtes (`HelicopterWreck.BOITES`, `HelicopterWreckPart` : `PartEntity` comme les
  rondins de la barricade du bunker) relevées sur le modèle : cabine écrasée, bout de poutre, queue arrachée couchée à côté
  (pas les pales, fines). Joueurs, zombies et objets ne passent plus au travers (même calcul chez le joueur : pas de retour
  en arrière) ; les balles s'y arrêtent (étincelles et claquement de métal) : l'épave couvre ceux qui sont derrière.
  N'existe qu'avec l'épave : sans épave, rien.
- **Filet de sécurité** : en heure réelle, un hélicoptère encore en cours après sa vie la plus longue possible (vol
  maximal, sortie, chute, feu, retrait, marge ; ×1,5 contre un serveur qui rame) est retiré (`HelicoApi.annuler`).
- **Points** (choix du propriétaire, 25/10) : **aucun à la destruction**, ni à l'ouverture du coffre de l'épave (un coffre
  d'événement ne donne pas les points d'un coffre T7) : seulement la boîte noire, revendue à Mila : 400 hérals et 12 points
  (`events.points.objet_boite_noire_helico`), 2 par clan et par jour. Hélicoptère du staff sans `avec_points`, ou touché
  en créatif ou en spectateur : boîte noire « essai » (numéro d'événement terminé par `!essai`, hérals seulement). Les
  dégâts de chaque tireur sont notés au journal.
- **Annonces** (joueurs sur la carte) : il patrouille (sans position), il s'est écrasé (secteur), il s'éloigne.
- **Réglages** : `serveur/config/heraliz_evenements/helico.json` (dont `regen_apres_s`, `regen_pct_par_s`,
  `patrouille_min`, `patrouille_max`, `reste_apres_attaque_s`, `vol_max_minutes`, `portee_tir`, `poursuite` ; 19/11 :
  `roquettes_salve` 4, `roquettes_pause_min_s` 12, `roquettes_pause_max_s` 18, `roquettes_degats` 8, `roquettes_rayon` 4,5,
  `roquettes_dispersion` 3, `roquettes_vitesse` 2, `roquettes_avance` 0,7, `rage_coups` 2, `rage_pauses` 3,
  `rage_roquettes` 2, `lootables_t6_nombre` 2, `lootables_t6` ; `alerte_s` ignorée). **Tests** :
  `docs/TESTS_EN_JEU_25OCT.md` §11.
- **Reste (v2)** : pièces d'épave à démonter, projecteur rouge, compte à rebours au-dessus de l'épave, XP de clan, points
  de crash préparés hors ligne. **Tests du 11/11** : `docs/TESTS_EN_JEU_11NOV_evenements-monde.md` ; **du 19/11** :
  `docs/TESTS_EN_JEU_17NOV_carte-ile.md` §13.

### 4.5 Cargaison sensible
- **But** : le meilleur PvP naturel : un objet de grande valeur qu'il faut **ramener** à une extraction.
- **Déroulement** : une « Mallette de renseignement » sort d'un coffre d'événement ; tant qu'on la porte, sa position
  approximative (cercle de 75 blocs) apparaît chaque minute sur la carte de tous ; il faut tenir 90 s dans une extraction.
- **Points** : 15 PVE au clan du porteur à l'encaissement + hérals au porteur **[à valider]**.
- **Existe** : extractions par vagues, carte M, cadavres, coffre T7 mallette.
- **Manque** : objet et règles de transport (pas de sac, pas de coffre, tombe à la mort), marqueur sur la carte,
  encaissement.
- **Complexité** : moyenne. **Priorité** : 4.

### 4.6 Cargo en mer « BELCOURT » — **codé le 26/12** (rien testé en jeu par les propriétaires)
- **But** : un lieu qui vient de la mer. Un cargo de 108 blocs entre par le bord de la carte, corne de brume, longe la côte, jette l'ancre à une centaine de blocs du rivage, reste
  20 minutes, repart. On y va à la nage ou en barque, on monte par les échelles de corde de la coque.
- **À bord** : pont et conteneurs, gaillard, deux cales, salle des machines, cabines, réfectoire, infirmerie, radio, passerelle. **Cinq caisses verrouillées à tenir** : mallette T7 de la
  passerelle (4 min), conteneur T6 de la cale avant et caisson T6 des machines (2 min 30), caisses T5 du pont et du gaillard (1 min 30) ; quatre conteneurs T5 ouverts à tous.
- **Tenir une caisse** : rester à côté, debout, à moins de 5 blocs. Une seconde comptée par seconde tant qu'un seul clan (ou un seul joueur sans clan) est là ; deux camps : contestée, le compte
  s'arrête ; plus personne : après 6 s, il recule d'une demi-seconde par seconde. Tous ceux qui sont à bord voient les cinq comptes à rebours en haut de l'écran. À zéro : une minute pour ceux qui
  l'ont tenue, puis ouverte à tous.
- **Gardes** : une douzaine de soldats (même code que le convoi, `soldats.json`), en cinq groupes qui ne quittent pas leur partie du navire ; ils tirent à vue. Leurs armes ne se récupèrent pas.
- **Départ** : corne et bandeau à 3 min, 1 min et 20 s. Ceux qui restent sont débarqués à l'eau du côté de la côte, vivants ; un joueur à terre, les corps des morts et les objets tombés sur le
  pont sont déposés sur la plage la plus proche (le propriétaire du corps est prévenu, avec la place). Un joueur déconnecté à bord et revenu après le départ réapparaît sur cette plage.
- **Points** (catégorie Événements, `saison.json`) : `cargo_t7` 10 (2 par clan et par jour), `cargo_caisse` 4 par caisse (6), partagés entre les clans selon leur temps de tenue ; `cargo_garde`
  0,25 par garde tué, compté au départ, 12 gardes au plus (2 cargos par jour). Plus l'objet d'événement de chaque caisse, à revendre à Mila (`objets.json`, tirage `cargo`). Lancé par le staff :
  aucun point, sauf `avec_points`.
- **Quand** : **choix du propriétaire (26/12, soir) : lancé uniquement par le staff, par commande ; jamais dans `planning.json` sans son accord**. `/event lancer cargo [avec_points]` ; refusé près d'une base de clan (`loin_des_bases`).
- **Comment c'est fait** : en route, le navire est seulement dessiné ; sa place est calculée d'après l'heure du jeu, le même calcul des deux côtés (comme le train), rien n'est envoyé. À l'ancre,
  son corps est fait de blocs invisibles (`heraliz_evenements:cargo_coque`) posés dans la **mémoire** du serveur seulement.
- **Aucune trace sur la carte** : les tronçons du mouillage ne sont pas enregistrés tant que le navire est là (`TronconsDuCargoMixin`, `TronconsReserves`) ; il ne se pose que si toute sa boîte est
  de la mer et de l'air, et chaque case redevient cela à son départ, contrôlée avant que les tronçons soient rendus. Coupure, plantage ou arrêt pendant l'escale : les fichiers n'ont jamais vu le
  navire. Preuve : `ci_cargo_preuve.json` (vrai serveur, enregistrement forcé, coupure brutale, départ, arrêt ; fichiers de région comparés à la carte livrée par `outils/preuve_carte.py`).
  Ne jamais retirer cette garde ; sans elle, le cargo refuse de partir.
- **Lieux** : `cargo_mouillages.json` (5 mouillages, leurs routes et leurs plages), écrit par `modules/evenements/outils/cargo/mouillages.py` d'après la carte livrée : à refaire quand la côte change
  (`fonds_marins.py` d'abord), puis `python outils/preuve_carte.py` pour vérifier que chaque place est de la mer nue.
- **Dessin** : `modules/evenements/outils/cargo/` (`plan.py` le navire, `matieres.py` les tôles, `objets.py` les meubles, `lumiere.py` les lampes et les ombres) puis `fabriquer.py` ; après un
  changement du plan, refaire aussi `grille.py` (le corps solide) et `reperes.py` (caisses et gardes bien posés). Chargé à l'annonce, oublié au départ.
  **Budget à tenir** (demande du propriétaire : un navire qui ne fait pas laguer) : 6 000 faces dehors, 12 000 à la fois à bord, 1 500 de loin, 24 Mo d'images, et jamais plus cher que la grande
  ville. Aujourd'hui : 5 841, 6 400 au pire endroit, 350, 15 Mo. Formes simples et franches, belles matières : un objet neuf passe par `objets.py` (`LEGERS`).
  **Ce qui coûte est la peinture, pas le nombre de faces** (première version : 240 ms par image en cabine). Règles à garder :
  le navire se dessine **avant le terrain**, du plus proche au plus loin, sans les faces qui tournent le dos (`ModeleCargo.choisir`) : l'écran n'est peint qu'une fois ; rien derrière une cloison :
  `vues.bin` dit, pour chaque case de 2 blocs du bord, ce qu'on en voit (`vues.py`, et son contrôle : des milliers de regards comparés point par point) ; une seule image de matière par point, sans
  filtre anisotrope (il doublait le coût à lui seul), relief et brillance fondus dans la couleur ; grilles, inscriptions et vitres à part, à la fin (`cargo_voile`).
  Après un changement du plan : `fabriquer.py`, `grille.py`, `reperes.py`, `marche.py`, puis `vues.py`. `vrai_dessin.py` dessine les fichiers livrés avec les vrais programmes du jeu, compte les
  écrans peints et mesure. Dans le vrai jeu : `ci_cargo_mesure.json` (avec et sans, même partie), `ci_cargo_decoupe.json` (qui coûte), `ci_cargo_charge.json` (serveur), `ci_cargo_visite.json`.
- **Quand** : **choix du propriétaire (26/12, soir) : lancé uniquement par le staff, par commande ; jamais dans `planning.json` sans son accord**.
- **Commandes** : `/event cargo info`, `lancer [mouillage] [avec_points]`, `mouiller` (il jette l'ancre tout de suite), `partir` (dans 15 s), `verifier` (chaque mouillage est-il de la mer nue ?).
- **Réglages** : `serveur/config/heraliz_evenements/cargo.json`. **Tests** : `docs/TESTS_EN_JEU_26DEC_cargo.md`.

### 4.7 Convoi militaire — **codé le 26/12** (jamais essayé en jeu)
Demande du propriétaire : des véhicules militaires sur les routes avec une cargaison, qui ne se battent que si on les attaque ; plus c'est dur, plus il
y a de butin ; on fouille les corps, jamais les armes.
- **Quand** : **choix du propriétaire (26/12, soir) : lancé uniquement par le staff, par commande ; jamais dans `planning.json` sans son accord** ; jamais pendant un ClashWar. `/event convoi lancer <taille> [avec_points]`,
  `/event convoi info`, `/event convoi arret` (une étape tout de suite), `/event annuler convoi` ; essai à un endroit choisi : `/event convoi essai <taille> <trajet 1 à 20> <mètres>`.
- **Trois tailles** tirées au sort (`convoi.json`, « tailles ») : `patrouille` (4×4, camion, 4 à 5 soldats, 1 caisse T6), `convoi` (4×4, camion, 4×4, 7 à
  8 soldats, 2 caisses T6, 8 % de chance d'un minigun ; à partir de 6 joueurs), `blinde` (4×4, camion, blindé, 10 à 12 soldats, un coffre T7 et une caisse
  T6, 25 % de chance d'un minigun ; à partir de 10 joueurs).
- **Trajets** : 20 trajets calculés d'avance sur les vraies chaussées (`modules/evenements/outils/convoi/trajets.py`, écrits dans
  `heraliz_evenements/trajets.json`, dans le jar des deux côtés ; à refaire si les routes changent, sinon l'événement refuse de partir sur une autre
  version de la carte). Le convoi se calcule d'après l'heure, comme le train : aucune entité sans joueur près, rien d'envoyé entre deux changements
  d'allure. Départ à plus de 120 blocs de tout joueur, 2 à 3 étapes de 1 à 2 min aux endroits permis (jamais un pont, une voie ferrée, une entrée de
  ville), et il attend le train aux passages à niveau.
- **Attaqué** : le premier coup sur un véhicule ou un soldat donne l'alerte. En marche, les tireurs de toit ripostent et le convoi accélère jusqu'au
  premier endroit permis (252 m au plus sur 800 essais du calcul) ; les soldats descendent, se mettent à l'abri derrière les véhicules, tirent par rafales, se
  relaient, lancent rarement une grenade. Personne en vue pendant 60 s : ils remontent et repartent, avec leur cargaison. Tirs de très loin sans riposte possible :
  dégâts réduits, fumigène, et le convoi s'en va.
- **Véhicules** : 700 (4×4), 900 (camion), 2 200 (blindé) points de vie ; une balle compte pour un quart sur le blindé, un explosif pour trois. Détruits
  seulement à l'arrêt ; détruit, son tireur se tait et le convoi ne repart plus.
- **Difficulté visée** (calcul hors jeu avec les vrais réglages, tenue Rare, fusil d'assaut Rare, à 40 blocs derrière un muret) : la patrouille se fait seul en une à deux
  minutes ; le convoi à deux ; le blindé à trois ou quatre, un joueur seul y tient environ 75 s ; avec le minigun, à quatre.
- **Convoi moyen** (difficulté `aguerri`) : chaque soldat choisit un abri et, à un pas ou deux, une place d'où il voit la cible ; il sort, tire sa rafale, rentre. Contre qui reste au même
  endroit, l'écart de ses tirs descend peu à peu jusqu'à une part fixe (`reglage`), la même à toute distance : plus loin reste plus facile ; quatre blocs de côté le remettent à zéro.
  Mesuré en jeu, joueur immobile, à découvert, en tenue Rare : à terre en 25 et 37 s à 38 blocs en moyenne des soldats, pas à terre en 46 s à 50 blocs (blindé : 16 s ; patrouille : 20 → 8
  en 50 s). Réglage validé ; il tient à `pause_s` et `reglage`, jamais à la vie ni aux dégâts. Se mesure en jeu (`ci_convoi_4.json`) : `/event convoi info` et la fin de chaque combat donnent balles tirées, balles au but, distance moyenne, part du temps à l'abri et au bout de combien
  de secondes un joueur est tombé.
- **Caisses d'événement** : toujours posées par `Caisses.t6` et `Caisses.t7` (convoi, plateforme, épave de l'hélicoptère ; à faire pour tout nouvel événement), jamais directement par HeraliZ
  Loot. La fougère ou l'herbe remplacée est gardée dans `caisses.json` et remise quelques secondes après le départ de la caisse. Après une panne : les caisses pas encore gagnées sont enlevées ;
  celles déjà gagnées (épave de l'hélicoptère) restent jusqu'à leur heure, puis sont enlevées même si HeraliZ Loot les a oubliées. La caisse du largage est une entité : elle ne remplace aucun
  bloc, reste après une panne et disparaît à son heure. Essai : `ci_caisses_plantes.json`.
- **Caisses** : posées là où la route est le plus au niveau d'un bloc entier, jusqu'à 12 blocs derrière le camion (HeraliZ Loot remplit la couche de route sous elles).
- **Attaqués de loin** (plus de 45 blocs, `loin_des`) : les soldats se mettent à couvert derrière les véhicules et ripostent peu, un ou deux avancent d'abri en abri. Le convoi repart après
  20 s après leur dernière balle au but (`harcele_s`), ou 8 s après un mort (`perte_s`), et ne redescend plus pour des tirs lointains pendant 90 s : un tireur d'élite en abat un ou deux, jamais
  tous. Au-delà de 75 blocs, ses balles comptent au quart (`portee_max`, `part_loin`).
- **Coupure du serveur** : soldats et véhicules ne sont jamais enregistrés avec la carte ; les caisses pas encore gagnées (convoi et plateforme) sont notées dans
  `heraliz_evenements/caisses.json` et enlevées au redémarrage. Essais du staff : `/event convoi essai <taille> <trajet> <mètres> [avec_points]`, et `… <trajet> train` pour arriver au passage à
  niveau en même temps que le train. Partie complète : `ci_convoi_5.json`, `ci_plateforme_3.json` (option « controles » : une ligne RÉUSSI ou RATÉ par point).
- **Vol** : la cargaison reste fermée tant qu'un soldat est debout. Qui touche à une caisse ou fouille un corps sans s'être battu, avec un soldat debout à moins de 32 blocs, est
  averti une fois ; s'il recommence dans les 30 s, c'est une attaque comme un tir.
- **Cargaison** : posée derrière le camion à chaque arrêt, fermée tant qu'un soldat est debout (« Caisse verrouillée · 5 soldats encore debout »), reprise s'il
  repart. Vaincu : elle s'ouvre pour tous, 12 min au moins. Valeur moyenne à la revente (tables du 26/12) : patrouille 510 hérals, convoi 720, blindé 1 130, contre 665 pour un
  largage et 1 120 pour un hélicoptère. L'objet d'événement est dans le coffre T7 ; sans coffre T7, sur le corps du chef.
- **Points** : `events.points.convoi` (4) multiplié par la taille (1, 2, 3), 3 par clan et par jour. Tout au clan qui a fait le plus de dégâts aux soldats, la moitié à
  un autre qui en a fait un quart au moins. Noté « récompensé » avant de donner.
- **Redémarrage** : le convoi est annulé et ses caisses fermées reprises ; un convoi déjà vaincu laisse ses caisses ouvertes. Après un plantage, une caisse
  jamais gagnée reste scellée jusqu'à sa disparition.
- **Réglages** : `serveur/config/heraliz_evenements/convoi.json` et `soldats.json` (vie, dégâts, adresse, armes, butin des corps, garde-fous), relus par
  `/recharger evenements`.
- **Affichage** : modèles faits par `modules/evenements/outils/convoi` (`cuire.py` : la forme de jeu et ses passes ; `composer.py` : l'image ; `dos.py`, toujours en dernier : trie les
  faces dont on voit le dos). Limites du propriétaire : 2 500 faces de près, intérieur compris, 500 de loin. Dessinés avant le terrain (ce qu'ils cachent n'est pas peint), le plus
  proche d'abord ; habitacle, équipage et vitres transparentes à moins de 20 blocs, version de loin au-delà de 36 (distances divisées par le grossissement d'une lunette). Soldats :
  version légère dès 18 blocs, arme jusqu'à 48, ombre au sol jusqu'à 24. Interrupteurs d'essai de Capture (« basculer ») : `convoi`, `soldats`, `armes_soldats`, `vitres_convoi`,
  `ordre_convoi`.
- **Soldats** (`fr.heraliz.evenements.soldats`) : brique commune au convoi, à la plateforme et au cargo (`Escouades.creer`). Ils tirent de vraies balles TaCZ, ne
  blessent que leurs cibles et les zombies, ne cassent rien, ne donnent pas le marquage de combat PvP. Un soldat coincé est ramené à son poste, puis compté mort.
- **À vérifier en jeu** : le convoi passe sans à-coups ; les trois tailles ; attaque en marche puis à l'arrêt ; caisse fermée, puis ouverte ; corps fouillés ; mort d'un
  joueur (cadavre normal) ; joueur à terre ignoré ; passage à niveau avec le train ; redémarrage au milieu ; plafond de points.

### 4.8 Plateforme pétrolière gardée — **codée le 26/12** (jamais essayée en jeu)
- **Quand** : **choix du propriétaire (26/12, soir) : lancé uniquement par le staff, par commande ; jamais dans `planning.json` sans son accord** ; personne à bord au départ. `/event lancer plateforme [avec_points]`,
  `/event annuler plateforme`. La carte n'est pas touchée : la salle à carte rouge et le butin habituel restent là.
- **Déroulement** : 10 à 14 soldats tiennent les trois ponts et **tirent à vue** sur tout joueur à bord (`plateforme.json`, « postes » : 21 places relevées
  sur la carte par `modules/evenements/outils/convoi/postes.py`). Quand il n'en reste que deux, des renforts arrivent, jamais sous les yeux d'un joueur : une vague,
  deux à partir de 4 joueurs venus, trois à partir de 8. La dernière est la plus dure, avec 40 % de chance d'un minigun.
- **Butin** : un coffre T7 (mallette, avec l'objet d'événement) et une caisse T6 sur l'hélisurface, fermés jusqu'au dernier soldat, puis ouverts 12 min ; les corps
  se fouillent.
- **Points** : `events.points.plateforme` (10), 2 par clan et par jour, partagés selon les dégâts comme pour le convoi.
- **Fin** : après 45 min (55 si l'on se bat), ils s'en vont avec le butin. Redémarrage : annulée, rien n'est donné.
- **À vérifier en jeu** : les gardes à leur place sur les trois ponts et le toit, rondes comprises ; arrivée par l'accostage et par l'échelle ; renforts ; coffre du
  sommet fermé puis ouvert ; aucun soldat à l'eau ; repère sur la carte M.

---

## 5. L'ordre conseillé

| Étape | Contenu | Pourquoi d'abord |
|---|---|---|
| 1 | **Directeur** + **largage public** + **objet d'événement à revendre** + onglet « Saison » du clan | le socle ; tout le reste se branche dessus ; gain rapide, tout existe |
| 2 | **Zone chaude** | conflit court pour la catégorie « events », presque tout le code existe |
| 3 | **Hélicoptère** (rendus et son d'abord) | l'événement phare |
| 4 | **Cargaison sensible** | relie événements et extractions |
| 5 | **Cargo en mer** | gros événement de clan, reprend la technique du train |
| 6 | **Convoi** et **plateforme V2** | demandent un système de PNJ tireurs, à mesurer au banc avant |

À chaque étape : rendus validés pour tout visuel nouveau, fabrication et `outils/verifier.py` sans erreur, liste de la
section 2 cochée, tests ajoutés à `docs/TESTS_EN_JEU_*.md`. **Rien de ce document n'est encore codé ni testé en jeu.**
