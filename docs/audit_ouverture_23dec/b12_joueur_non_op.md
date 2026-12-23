# Audit d'avant ouverture (23/12) · b12 : ce qui marche pour un op et pas pour un joueur

Lecture seule : aucun fichier du projet modifié, sauf ce rapport. **Rien n'a été testé en jeu.** Lu : tous les modules, les jars des
plugins, WorldGuard 7.0.9 et Mohist à la version exacte du serveur, tous les réglages. Les points marqués (banc) ont été rejoués
hors du jeu avec les vrais événements de Mohist et un faux WorldGuard qui refuse tout.

**En bref**
- Trois pannes que seuls les joueurs non op avaient sont **déjà corrigées aujourd'hui** par les autres relecteurs : les cartes d'accès
  refusées partout, le C4 qui ne partait pas près d'un mur, `/event` qui ne répondait rien.
- **Deux restent à corriger avant demain** (code prêt, annexe) : passé 15 minutes, un clan ne peut plus jamais retirer son armoire ;
  la barricade se fabrique mais un joueur ne peut la poser nulle part.
- Dans l'autre sens (un joueur qui peut trop) : la barricade posée au spawn sans limite (**corrigé** aujourd'hui), et `/plugins`, `/version`,
  `/help` qui montrent la liste des plugins. Rien d'autre : au spawn, un joueur ne peut ni construire, ni casser, ni blesser.
- Tout le reste passe **si** la région de la carte autorise `interact`, `use` et `pvp`. Je ne peux pas le lire : question 1.

## 1. Comment ça marche

**Qui décide quand un joueur agit.** Nos mods voient l'action d'abord, puis Mohist la montre aux plugins (pour un clic sur une entité, c'est
l'inverse). WorldGuard ne connaît pas nos mods, il devine : un **bloc** de mod = `interact` ; un **objet** de mod utilisé sur un bloc =
« pose d'un bloc », donc construire ; une **entité** de mod (corps, PNJ, véhicule) = `interact`. Un drapeau pas réglé dans la région est
refusé partout où construire est refusé. Le refus est muet : un peu de fumée, pas de message. Trois de nos correctifs rétablissent ce qui
doit marcher : `ClicObjetBukkit` (soins, nourriture, grenades, armes), `PoseBasesBukkit` (bases, C4), `LecteursServeur` (cartes d'accès).
AuthMe bloque tout avant `/login` ; les actions envoyées par nos propres mods attendent aussi (porte de Spartan).

**Ce qu'un op ne voit jamais**, même en survie : les régions (sauf le PvP), la liste des commandes permises sur la carte, les réponses de
commandes cachées aux joueurs, les portes fermées du spawn, les coffres « vides et scellés », l'expulsion pour VPN ou pour messages en
rafale, la liste blanche. **Un compte qui n'a jamais été op est le seul vrai test.**

**La matrice.** « Tout refusé » : la région ne permet rien. « Construire refusé » : elle permet `interact`, `use` et `pvp`.

| Action du joueur | Événement (Forge, puis Bukkit) | Qui juge | Tout refusé | Construire refusé |
|---|---|---|---|---|
| Conteneur de loot, recycleur, caisse, machine du casino, borne, ascenseur, porte de bunker, drapeau | RightClickBlock, PlayerInteract | `interact` | NON | oui |
| Porte, trappe, levier de Minecraft | idem | `interact` + `use` | NON | oui (au spawn : fermés par nous) |
| Porte, coffre, four, table, armoire d'une base | idem | CRac (région levée le 23/12) | oui | oui |
| Coffre ou four de Minecraft posé sur la carte | idem | nous : « vide et scellé » | non, voulu | non, voulu |
| Planque, coffre VIP | idem, puis écran | nous, AuthMe | oui | oui |
| Carte d'accès sur un lecteur | idem | bunker (levé le 23/12) | oui | oui |
| Soigner, manger, boire, grenade, arme en visant un bloc | idem | noyau : comme une main vide | oui | oui |
| C4, charge, échelle, armoire, coffres, table, cœur | PlayerInteract, BlockPlace | CRac (région levée) | oui | oui |
| **Barricade** (et objet véhicule, mannequin) | PlayerInteract | construire ; au spawn : nous | **NON** | **NON** |
| **Casser l'armoire de son clan** après 15 min | BreakEvent, BlockBreak | `block-break` | **NON** | **NON** |
| Casser un autre bloc, en poser un de Minecraft | idem | nous et la région | non, voulu | non, voulu |
| Corps, PNJ, caisse de largage, terminal d'extraction | PlayerInteractEntity, puis Forge | `interact` | NON | oui |
| Véhicule : monter, coffre, jerrican, réparer | idem | `interact` | NON | oui |
| Véhicule ou corps frappé, détruit | aucun événement Bukkit | nous | oui | oui |
| Murs, marteau, reprendre un objet posé, sac, tirer, réanimer, exécuter | paquets de nos mods | nous | oui | oui |
| Frapper un arbre, une pierre, une échelle de raid, un zombie | AttackEntity, LeftClickBlock, EntityDamage | nous ; zombie permis par défaut | oui | oui |
| Coup de couteau à un joueur | EntityDamageByEntity | `pvp` | NON | oui |
| Balle sur un joueur | idem, tireur inconnu de Bukkit | nous | oui | oui |
| Jeter, ramasser | PlayerDropItem, EntityPickup | permis par défaut | oui | oui |
| Capturer un drapeau, extraire, réapparaître à la base | présence dans la zone, paquet | nous | oui | oui |

N'existent pas chez nous : mine, sac posé au sol, remplir une bouteille dans l'eau, dormir dans un lit.

**Commandes.** Les 87 commandes de nos mods ont été relues : aucune commande de joueur n'est refusée par un droit, aucune commande du staff
n'est ouverte. Sur Mohist, une commande de mod sans niveau demandé est ouverte à tous ; avec un niveau, il faut être op ou que LuckPerms donne
`minecraft.command.<nom>`. Sur la carte, seules celles de `[carte] commandes_permises` passent, les autres répondent clairement. Restent
ouvertes chez Minecraft et Bukkit : `/help`, `/list`, `/me`, `/msg`, `/tell`, `/w`, `/plugins`, `/version`, `/forge`, `/config` (ces deux-là
et `/list` ne répondent rien à un joueur : même cause que `/event`). Chez les plugins : son propre compte (`/changepassword`, `/email`, `/logout`,
`/unregister`), ses propres avertissements (`/warnings`) et leur version (`/we version`, `/wg version`) ; `//calc`, `/rg` et le reste demandent un
droit. `/seed` et `/trigger` sont retirées. Un joueur rendu muet (LiteBans) l'est dans les trois canaux du chat, `/me` et `/msg` ; **pas à la
voix** : c'est `/voix mute`, à part. `/list` ne montre pas le staff caché.

**Connexion (AuthMe).** Avant `/login` : ni bouger, ni parler, ni ouvrir, ni frapper ; seulement `/login`, `/register` (`/l`, `/reg`), `/captcha`,
`/email`, `/totp`. 3 min pour le faire. 3 mauvais mots de passe : un code à recopier (`/captcha`) ; 6 en 30 min : son adresse Internet est bloquée
30 min, donc toute la maison. Pseudo : 3 à 16 lettres, chiffres ou `_`. Mot de passe : 8 à 30 caractères, sans accent ni espace, tapé deux fois.
5 comptes et 5 joueurs connectés par adresse. Retour en moins de 10 min : pas de mot de passe. Un nouveau est connecté dès son `/register`.
L'anti-bot et le filtre de pays sont coupés : une arrivée en masse ne ferme pas la porte.

## 2. Liens avec les autres mods

| Lien | À quoi il sert | Si l'autre manque ou change |
|---|---|---|
| Noyau `ClicObjetBukkit` et WorldGuard | soins, nourriture, grenades en visant un bloc | refusés à tous les non op, une ligne au journal |
| Bases `PoseBasesBukkit` et WorldGuard, AuthMe | poser ses objets de base, C4 | refusés comme avant le 25/11 ; AuthMe illisible : rien n'est rétabli (prudent) |
| Bunker `LecteursServeur` et WorldGuard | cartes d'accès | cartes refusées aux non op |
| Noyau `CommandesBukkit` et plugins | règles « combat, à terre, carte » aussi pour leurs commandes | les commandes des plugins ne sont plus filtrées |
| Spartan et AuthMe | aucun paquet de mod avant `/login` | personne n'est validé |
| LuckPerms | groupes ; rien à donner aux joueurs | rien (seul droit lu par nos mods : `heralisz.clans.mute`, muet dans le chat de clan) |
| Chat à canaux et LiteBans, AuthMe | message refusé par eux = pas envoyé | chat ordinaire de Mohist, sans les canaux, une ligne au journal |

Aucun mod (ni nôtre, ni des autres) ne passe par les « permissions » de Forge : le réglage `bukkitpermissionshandler` de Mohist est sans effet.

## 3. Ce que ça coûte

Rien à chaque tick. Les correctifs ne travaillent qu'au clic, à la pose ou à la casse : quelques microsecondes. KauriVPN fait deux petites
lectures sur le fil du serveur à chaque connexion, le reste en fond. Côté joueur (FPS) : zéro. Rien à gagner ici.

## 4. Défauts trouvés

| N° | Gravité | Certitude | Où | Scénario pour un joueur non op | État |
|---|---|---|---|---|---|
| 1 | BLOQUANT | certain | bunker, `KeycardItem` | Carte d'accès au lecteur : rien ne se passe, salles et bunkers fermés à tous | **corrigé** (`LecteursServeur`, bunker) |
| 2 | BLOQUANT | certain (banc) | bases, `PoseBasesBukkit` | C4 ou charge à moins de 4,5 blocs d'un bloc : ne part pas, raids impossibles | **corrigé** (bases) |
| 3 | IMPORTANT | certain | événements, `Commandes.java:83` | `/event` : aucune réponse | **corrigé** et enregistré |
| 4 | IMPORTANT | certain (banc) | bases, `PoseBasesBukkit.java:76` | Depuis le 29/11, la limite de coffres et « une table par base » ne tenaient plus, pour personne | **corrigé** (bases) |
| 5 | **IMPORTANT** | certain (banc) | bases, `ClaimBlockHandler.java:223` | Passé 15 min (`DeplacerArmoire.java:70`), casser son armoire est la seule façon de déménager ; la région refuse, sans un mot. Une seule armoire par clan : le clan est coincé là pour toujours, alors que le jeu lui dit « Retire d'abord l'armoire » | **à corriger** : annexe 1 |
| 6 | **IMPORTANT** | certain | bunker, `BarricadeRegistry.java:33` | Barricade (18 planches, 18 clous, 3 cordes), fabricable depuis le 26/10 à votre demande : la région la refuse à tout joueur sur toute la carte, sans un mot ; dans les bases et au spawn, c'est nous. Un joueur ne peut donc la poser nulle part ; un op, si | **à corriger** : annexe 2, question 2 |
| 6 bis | IMPORTANT | certain | bunker, `BarricadePlacement` | Au spawn, sans région : un joueur en posait autant qu'il voulait, à vie, devant une porte ou un marchand | **corrigé** (bunker) |
| 7 | PETIT | certain | noyau, `CombatService.java:360` | `/plugins`, `/version` et `/help` donnent à tous la liste des plugins, et leur version | à corriger : annexe 3 |
| 8 | PETIT | certain | monde, `ProtectionSpawn.java:248` | Portes, trappes, leviers du spawn : ils ne répondent pas, sans dire pourquoi. Le staff, lui, les ouvre | à corriger : annexe 4 |
| 9 | PETIT | certain | `KauriVPN/config.yml:8` | Joueur derrière un VPN : expulsé avec une phrase en anglais | à corriger : annexe 5 |
| 10 | PETIT | certain | bases, `PoseBasesBukkit` | Vitres, barreaux, 2e échelle sur la première : refusés | **corrigé** (bases) |
| 11 | PETIT | certain | équipement, véhicules, bases | Outils du staff : un objet « véhicule » ou un mannequin donné à un joueur ne se pose pas ; une carrière (`/carriere`) ne se casse que pour un op. Aucun joueur n'en obtient seul | laissé |
| 12 | PETIT | certain | `Tournoi.java:212, 222, 325, 425, 511, 890, 1152` | Liens ClashWar du chat refusés sur la carte (message clair) | question 5 |
| 13 | à savoir | probable | région, drapeau `pvp` | Si `pvp` n'est pas permis, le couteau ne touche pas mais les balles touchent | question 1, essai 4 |
| 14 | PETIT | certain | Mohist, anti-spam | 11 messages ou commandes d'un coup : expulsé (jamais un op). Aucun de nos écrans n'en envoie en rafale | rien à faire |
| 15 | PETIT | probable | AuthMe, droit `authme.vip` | Serveur plein (160) : un op est refusé comme les autres. Mais si un grade du staff a `*` dans LuckPerms, AuthMe le fait entrer en expulsant le joueur connecté depuis le plus longtemps (mort s'il est en combat) | à vérifier : question 6 |

Regardé et sans défaut : les autres tests « op », « créatif », « mode de jeu » de nos modules. Un joueur refusé lit toujours une phrase claire, sauf
aux points 5, 6 et 8, et dans les arènes ClashWar (casser et poser : muet, sans gravité).

## 5. Pas logique ou à améliorer

- `/spawn` ne marche plus jamais pour un joueur, c'est voulu ; les textes du jeu et l'aide ont été corrigés aujourd'hui.
- Avec l'annexe 1, le texte `crac.armoire.trop_tard` devrait dire quoi faire : « … Pour déménager, casse-la par le bas : elle tombe avec son contenu. »
- Les messages d'AuthMe n'existent qu'en français. Le message « trop de comptes » montre les autres pseudos de la même adresse : gênant en famille.
- `/log` (autre nom de `/login`) est refusé avant la connexion.
- Ne pas remettre le message de refus de WorldGuard (`deny-message`) : il s'afficherait aussi pour des actions qui réussissent.

## 6. À nettoyer (après l'ouverture)

| Quoi | Preuve |
|---|---|
| `Accueil.java:385` (`rappelSpawn`) et `:409` (`presentation`), textes `heraliz_quetes.tuto.spawn`, `.rappel_spawn`, `.batisseur.*` | plus aucun appel depuis le 20/10 ; ils disent « Tape /spawn », refusé à tout joueur : à ne pas rallumer |
| `Deplacements.java`, partie `dansSaBase` de `/spawn` | jamais atteinte : la condition d'avant refuse déjà tous les joueurs sur la carte |
| Règle `#crac:raid_access` (échelle, liane, échafaudage, trappes de Minecraft) | aucun de ces blocs ne s'obtient en jeu |
| `docs/COMMANDES.md:26`, `docs/TESTS_EN_JEU_17NOV_carte-ile.md:616` | « `/spawn` depuis sa base » : faux depuis le 23/10 |

## 7. À décider par le propriétaire

1. **La région de la carte.** En op, debout sur la carte puis au spawn : `/rg list`, `/rg info __global__`, puis `/rg info <nom>` ; m'envoyer le texte.
   Il faut `interact`, `use`, `chest-access` et `pvp` sur `allow`. **Laisser `block-place` et `block-break` refusés** : la région est la seule chose
   qui empêche de poser des blocs partout.
2. **La barricade.** a) la permettre sur la carte, retirée toute seule au bout de 24 h (annexe 2), ou b) la retirer du jeu pour l'ouverture (effacer
   `8_barricade.json` et la ligne 147 de `outils/crafts.py`). Conseil : a), ce que vous aviez demandé le 26/10, si l'essai 6 passe ce soir ; sinon b).
   Risque de a) : des passages bouchés, mais une dizaine de coups en enlève une. Ne rien faire : 39 objets dépensés pour rien.
3. **L'armoire.** Appliquer l'annexe 1 ? Conseil : oui. Sinon `claimMoveMinutes = 1440` dans `crac-server.toml` : 24 h pour la déplacer au marteau.
4. **VPN.** Garder l'expulsion ? Conseil : oui, avec la phrase en français et en anglais. Si le service tombe ou atteint sa limite, tout le monde entre.
5. **`/clashwar` sur la carte ?** Conseil : non pour l'ouverture (ce serait une sortie de secours en plein combat).
6. **Un grade du staff a-t-il `*` dans LuckPerms ?** Si oui : `/lp group <grade> permission set authme.vip false`. Pour que vous entriez même serveur
   plein : `"bypassesPlayerLimit": true` à votre nom dans `ops.json`, serveur arrêté.

## 8. À tester en jeu : 20 minutes, avec un compte jamais op

Avant : `/lp user <pseudo> info` ne montre que `default` ; le compte est sur la liste blanche ; il joue **en survie, jamais en créatif**.

1. Avec un clan, sur la carte : une fondation, l'armoire (**noter l'heure**), des coffres jusqu'à la limite (refusés avec un message **et** pas posés),
   la table, une 2e échelle sur la première ; ouvrir coffre et porte une arme en main.
2. Une carte d'accès sur un lecteur vert : la porte s'ouvre.
3. Un C4 lancé au sol à 2 ou 3 blocs, puis contre un mur.
4. Arme en main : conteneur de loot, corps, porte, recycleur, PNJ. Manger, se soigner, lancer une grenade en visant un bloc à 2 blocs. Puis un coup de
   couteau et une balle entre deux joueurs non op.
5. Un véhicule : monter, ouvrir le coffre (accroupi + clic droit), verser un jerrican, réparer.
6. Une barricade sur la carte (posée, avec l'annexe 2), puis au spawn (« Impossible de poser la barricade ici »).
7. Plus de 15 min après l'essai 1, avec l'annexe 1 : casser l'armoire **par sa moitié basse** ; elle tombe avec son contenu et se repose ailleurs. Un joueur
   d'un autre clan ne peut pas la casser (« Ce claim n'est pas à ton groupe »).
8. Un pseudo tout neuf : `/register`, personnage, cinématique ; puis `/event` (répond), `/spawn` sur la carte (« … que par une extraction »), `/warp` sur la
   carte (« seulement au spawn »), `/plugins` et `/help` au spawn (« réservé au staff », « Besoin d'aide ? » avec l'annexe 3).

**Pas vérifié** : les régions, les groupes LuckPerms, la vraie fabrication des correctifs (seulement leur syntaxe ; l'annexe 1, elle, a été rejouée au banc
telle qu'elle est écrite ici : armoire cassée, avec et sans AuthMe ; terre, murs de base, spectateur et refus de nos mods toujours refusés).

## Annexe : corrections exactes

**1. Armoire** — `modules/bases/src/serveur/java/fr/heraliz/crac/heraliz/PoseBasesBukkit.java` (les classes sont déjà importées).
Après la ligne 76 : les deux champs. Après `brancherAuthMe(bukkit, pm);` (l. 171) : l'appel. Avant `private static void erreur(` : les deux méthodes.
```java
    private static Method getPlayerCasse, getBlockCasse, isCancelledCasse, setCancelledCasse;
    private static Object casseDeNosMods;   // casse arrivée déjà refusée par nos mods : jamais levée

            brancherCasse(cl, pm, enregistrer, executeur, e, proprio, haute, basse);

    private static void brancherCasse(ClassLoader cl, Object pm, Method enregistrer, Class<?> executeur, Object ecouteur,
            Object proprio, Object haute, Object basse) {
        try {
            Class<?> casse = Class.forName("org.bukkit.event.block.BlockBreakEvent", false, cl);
            getPlayerCasse = casse.getMethod("getPlayer");
            getBlockCasse = casse.getMethod("getBlock");
            isCancelledCasse = casse.getMethod("isCancelled");
            setCancelledCasse = casse.getMethod("setCancelled", boolean.class);
            Object avant = Proxy.newProxyInstance(cl, new Class<?>[]{executeur}, (px, m, a) -> {
                if (!m.getName().equals("execute") || a == null || a.length != 2) return objet(px, m, a);
                if (casse.isInstance(a[1])) casseDeNosMods = Boolean.TRUE.equals(isCancelledCasse.invoke(a[1])) ? a[1] : null;
                return null;
            });
            Object apres = Proxy.newProxyInstance(cl, new Class<?>[]{executeur}, (px, m, a) -> {
                if (!m.getName().equals("execute") || a == null || a.length != 2) return objet(px, m, a);
                if (casse.isInstance(a[1])) casse(a[1]);
                return null;
            });
            enregistrer.invoke(pm, casse, ecouteur, basse, avant, proprio, false);
            enregistrer.invoke(pm, casse, ecouteur, haute, apres, proprio, false);
        } catch (Throwable ex) {
            Crac.LOGGER.warn("[CRac] armoire cassée : correctif WorldGuard impossible à brancher ({})", ex.toString());
        }
    }

    /** Armoire cassée, refusée par une région : refus levé ; ClaimBlockHandler.onBreak juge ensuite (son clan, hors raid). */
    private static void casse(Object ev) {
        if (ev == casseDeNosMods) { casseDeNosMods = null; return; }
        try {
            if (!Boolean.TRUE.equals(isCancelledCasse.invoke(ev))) return;
            Object bp = getPlayerCasse.invoke(ev);
            if (!authentifie(bp)) return;
            ServerPlayer sp = joueur(bp);
            if (sp == null || sp.isSpectator()) return;
            Object b = getBlockCasse.invoke(ev);
            BlockPos pos = new BlockPos((int) getX.invoke(b), (int) getY.invoke(b), (int) getZ.invoke(b));
            if (sp.serverLevel().getBlockState(pos).getBlock() != ModBlocks.CLAIM_BLOCK.get()) return;
            setCancelledCasse.invoke(ev, false);
            noter("casse", ForgeRegistries.BLOCKS.getKey(ModBlocks.CLAIM_BLOCK.get()));
        } catch (Throwable ex) { erreur("casse", ex); }
    }
```
**2. Barricade permise sur la carte (choix a).** `ObjetsNeutres.java:47` (noyau) devient :
```java
      if (s.isEdible() || id.toString().equals("heralisz_bunker:wooden_barricade")) return true;
```
`BarricadeRegistry.java`, après `b.moveTo(...)` : `if (!ctx.getPlayer().getAbilities().instabuild) b.dater();`. `BarricadeEntity.java` (bunker) :
```java
   private static final long DUREE_MS = 24 * 3_600_000L;
   private long poseeLe;   // 0 : posée par le staff, ou avant le 23/12 : elle reste
   void dater() { this.poseeLe = System.currentTimeMillis(); }
      // à la fin de tick()
      if (this.poseeLe > 0L && this.tickCount % 1200 == 20 && !this.level().isClientSide
            && System.currentTimeMillis() - this.poseeLe > DUREE_MS) this.discard();
      // readAdditionalSaveData, puis addAdditionalSaveData
      this.poseeLe = tag.getLong("PoseeLe");
      if (this.poseeLe > 0L) tag.putLong("PoseeLe", this.poseeLe);
```
**3. Commandes** — `CombatService.refus`, après la ligne 361 ; clés `noyau.commande.reservee` et `noyau.commande.aide` en français, anglais et russe.
```java
        if (Set.of("forge", "config", "plugins", "pl", "version", "ver", "about", "help", "?").contains(racine) && !p.hasPermissions(2)) {
            boolean aide = racine.equals("help") || racine.equals("?");
            return new Refus((aide ? Component.translatableWithFallback("noyau.commande.aide",
                    "Besoin d'aide ? Écris /aide suivi de ta question : le staff la reçoit.")
                    : Component.translatableWithFallback("noyau.commande.reservee", "/%s : réservé au staff.", racine))
                    .withStyle(s -> s.withColor(0xFF8A8A)), false);
        }
```
**4. Portes du spawn** — `ProtectionSpawn.java`, après la ligne 248 ; clé `heralisz_utils.spawn.ferme` en français, anglais et russe.
```java
            if (e.getHand() == net.minecraft.world.InteractionHand.MAIN_HAND) sp.displayClientMessage(net.minecraft.network.chat.Component
                    .translatableWithFallback("heralisz_utils.spawn.ferme", "Au spawn, portes et boutons ne s'utilisent pas."), true);
```
**5. VPN** — `serveur/plugins/KauriVPN/config.yml`, ligne 8 :
`kickMessage: '&cVPN ou proxy détecté : coupe-le, puis reviens. &7/ VPN or proxy detected: turn it off, then come back.'`
