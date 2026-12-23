# 3e passage : armes, équipement, survie, TaCZ, gunpacks, ping gardé (23/12)

**Je n'ai rien testé en jeu moi-même.** J'ai relu tout le code changé aujourd'hui, vérifié à la main les cibles des mixins, et lu les
journaux de deux essais automatiques de GitHub faits sur `61509bcc` : « Vrai jeu automatique » (vrai jeu + vrai serveur, passage
51387248964) et « Banc de charge » (150 bots, passage 51388102663).

**En une phrase : rien de bloquant, rien d'important. Un petit défaut prouvé, déjà corrigé (`9c1b1391`).**

## 1. Défauts

| n° | Gravité | Où | Ce qui casse, avec la preuve | Correctif |
|---|---|---|---|---|
| 1 | PETIT, **corrigé** | `TaczHitboxCorpsMixin.java:141` et `:190` | **Cible devant un mur.** L'instant du passage de la balle était calculé sur son trait déjà coupé au mur (TaCZ, `EntityKineticBullet.onBulletTick` : `endVec` = point du mur). La balle était crue jusqu'à 45 ms plus tard. Une fois ôtée la marge de 30 ms : 0,1 bloc d'erreur au plus sur un coureur. | `balle_devant_un_mur.patch`, posé dans `9c1b1391`, compile sans erreur |
| 2 | PETIT, laissé | `OngletAccessoires.java:93` | **P90 qui avait déjà un chargeur long** (monté avant aujourd'hui) : il garde 35, 45 ou 50 balles, et l'emplacement n'est plus affiché à l'Atelier, donc le joueur ne peut plus le retirer. Aucune arme donnée par le serveur n'est concernée : 2 140 entrées lues (butin, kits, marchands), aucune déjà montée. | aucun |
| 3 | PETIT, **corrigé ensuite** | Mohist, `ServerGamePacketListenerImpl:361` et `:426` | **25 premières secondes après une connexion** : le serveur n'a pas encore mesuré le ping. À 120 ms, un tir au milieu d'un coureur ne touchait que 2 fois sur 12 (vrai jeu), contre 11 sur 12 avec l'ancien calcul. Juste dès la première mesure, et plus jamais après une mort (`PingGarde`). | `LatenceCheck.pourRecul` : le ping est mesuré à chaque instant (plus petite réponse des 2 dernières secondes, jamais plus que celui de Minecraft + 150 ms), dès la première seconde. **Même correctif pour les à-coups** : le ping de Minecraft est une moyenne lente, une seule réponse en retard le faussait de 130 ms pendant 20 s (vrai jeu à 60 ms : cru à 196 puis 162 ms, zigzag 65 % au lieu de 93) |

**Faute que j'avais retenue, puis écartée : réapparaître près de sa mort.** L'ancienne place du joueur reste connue 0,6 s au plus. Mais
Minecraft refuse tout dégât pendant 3 s après une réapparition (`ServerPlayer.spawnInvulnerableTime` = 60 ticks, vérifié dans Mohist),
et les balles de TaCZ ne passent pas outre (`bypasses_invulnerability` ne contient que `bullet_void`). Aucun effet possible : c'est
pour cela que l'oubli à la réapparition (écoute de `Clone`) a été retiré du correctif. Rien à remettre.

## 2. Ce que le vrai jeu a mesuré

AK-47, faux joueur armé qui court ou saute, 15 / 40 / 80 m, ping 0 / 60 / 120 ms. « Ancien calcul » = la même version avec
`places_vues = false` et `ServerHitboxOffset` 3, donc le calcul en ligne (le journal de l'essai le montre : « réglages de
l'essai : tacz-common.toml {'ServerHitboxOffset': '3.0'} »).

| Visée | Ancien calcul | Nouveau (livré) |
|---|---|---|
| Cible immobile | 90 / 90 | 90 / 90 |
| Au milieu du corps qui bouge | 271 / 276 (98 %) | 273 / 276 (99 %) |
| À 0,2 bloc près | 803 / 828 (97 %) | 800 / 828 (97 %) |
| Course en sautant, à 0,2 bloc près | 97 / 108 | 96 / 108 |
| À 0,6 ou 0,8 bloc du milieu | 651 / 1104 (59 %) | 455 / 1104 (41 %) |

- **Bien viser touche.** Sur une course droite, le nouveau calcul ne perd rien et n'ajoute rien ; il compte surtout moins de balles
  qui passent à côté.
- **Le gain annoncé (63 → 90 balles sur 100) reste un calcul** : il porte sur des points pris au hasard du corps, les demi-tours et
  les véhicules, que cet essai ne mesure pas. L'essai de zigzag lancé par le coordinateur répondra pour les demi-tours.
- **`retard_image_ms` : 200 est bon.** De profil, les bras et l'arme dépassent devant : le corps jugé va de -0,16 à +0,69 bloc à la
  hauteur visée. Un serveur parfait donnerait donc un milieu de +0,27, pas 0 (mesuré : environ +0,2). De face, corps symétrique, le
  milieu est à -0,09 bloc, soit 15 à 20 ms de recul en trop pour le robot, moins pour un humain. La règle de `p1_balles.md`
  (« ajouter 18 ms par 0,1 bloc ») ne vaut donc que pour les courses **de face**.
- **Tir en gardant la touche de course** : Glock 17, 10 clics, 10 balles parties dans les 6 cas (marche ou course, 0 / 60 / 120 ms).
  M4A1, 6 rafales de 0,25 s : 24 balles en marchant, 20 touche de course tenue. M870 vide rechargé en avançant : 5 cartouches (0 avant).
- **150 bots** : 24,8 ms par tick en moyenne, 95 % sous 34,7 ms, 99 % sous 45,6 ms, 20 ticks par seconde. Part de TaCZ : 7,3 % du tick
  (7,6 % avec la version en ligne). Noter la place des joueurs : 0,07 ms par tick, dix fois l'annonce, mais 0,3 % du tick.
- Aucune erreur de mixin ni d'exception de nos armes, côté jeu comme côté serveur.

## 3. Relu et bon

**Balles**
- Place notée au début du tick, avant l'envoi des positions et avant les balles. Changement de monde, train, joueur sans historique,
  tireur qui n'est pas un joueur : retour au calcul de TaCZ. Morts et spectateurs jamais touchés.
- Même véhicule : TaCZ exclut les passagers. Véhicule à 58 km/h : le rayon de recherche suffit.
- Bout portant : une balle née dans le corps compte (entrée à 0). Mur entre le bras et le corps : toujours refusé.
- `HitboxCorps` : sens des rotations et poses vérifiés (debout, accroupi, allongé, assis, course). À terre, vraie nage : pose de Minecraft.
- `/recharger armes` relit bien les deux réglages et récrit le fichier : retour à l'ancien calcul sans redémarrer (`places_vues = false`).
- `PingGarde` : ping gardé à la réapparition, première mesure entière, jamais multipliée deux fois. Pas de fausse alerte « faux lag » :
  il faut 3 mesures suspectes de suite, cette remise à niveau n'en donne qu'une au pire. Joueur honnête : ping jamais rogné par Spartan.
- Premier tir après connexion (`HorlogeTirs`) : cible du mixin présente, un seul échange de plus, oublié au départ.
- Grillage : bonne étiquette, blocs existants, s'ajoute à celle de TaCZ.

**Jeu du joueur**
- Tir en course, clic bref : pas de double tir. Rechargement en course, ramper : bons.
- Zoom lissé (`SecondOrderDynamicsMixin`) : noms et types vérifiés dans TaCZ, même formule, boucles de fond arrêtées.
- Préchauffage des armes, textures d'avance, rendu des modèles, lunettes : cibles vérifiées, chargés sans erreur dans le vrai jeu.
- Annonce de touche envoyée au tireur et à la victime seulement : personne d'autre ne s'en sert.

**Dégâts, mêlée, grenades**
- Deux tirs de pompe rapprochés comptent tous les deux. Dégâts entre joueurs, couteaux lancés, fumée, réservoirs : inchangés aujourd'hui.
- Mêlée : rattrapage de 0,3 s et 6 blocs au plus, jamais plus sévère qu'avant. Anticheat d'accord : la portée suit le chemin de la
  cible, et « hors du regard » demande 3 coups de suite à plus de 60° du corps.
- Grenade aveuglante : 5,5 s au contact, 4,9 s à 3 blocs. Jambe cassée : jugée après la retombée, un second saut la relance.

**Équipement, survie, réglages, gunpacks**
- Table et coffres : noms lus par réflexion présents. Survie : ni objet doublé, ni objet perdu, ni boucle.
- `ServerHitboxOffset` 2, `places_vues`, `retard_image_ms` : acceptés par un vrai serveur, sans « Incorrect key ».
- Les 8 armes présentes dans deux packs sont maintenant identiques : plus de surprise selon l'ordre du disque. Tous les JSON se lisent.
- Recettes retirées : l'objet existe toujours, les inventaires restent valides. Trop de balles pour le nouveau chargeur : pas de plantage.
- `capture`, `banc`, `events` : jamais livrés avec le serveur (`outils/construire.py`).

## 4. À savoir (rien de cassé aujourd'hui)
- Chargeurs longs plus petits si le serveur en ligne lisait le pack `wmags` : AK-47 34/37/40, Type 81 33/36/40, RPK 50/60/75,
  Glock 17 30, UMP45 48. Des joueurs peuvent le remarquer.
- Munitions explosives refusées par les armes de précision et de gros calibre voulues ; **toujours acceptées** par Desert Eagle, Mk14,
  RPK et SCAR-H (comme avant) : environ deux fois moins de balles pour tuer. Une arme qui en porte déjà les garde.
- Un jeu modifié peut sauter le court délai de lever d'arme après une course : accepté par l'auteur du correctif.

## 5. À tester en jeu (compte NON op, survie, zone PvP, deux vrais joueurs à 60 ms ou plus)
1. Coureur à 15 puis 40 blocs, de côté et de face, qui saute, qui change de sens : viser le milieu du corps, compter 30 tirs.
2. Même chose devant un mur, puis à travers une porte ouverte.
3. Cible accroupie, allongée, assise dans un véhicule qui roule, à terre.
4. Mourir, revenir, tirer tout de suite. Se reconnecter sur la carte, tirer **une** balle : le chargeur baisse de 1.
5. Touche de course tenue et clics rapides. Recharger un M870 en courant.
6. Première visée à la lunette x4 : pas d'à-coup, zoom doux.
7. M95 et AWP refusent les munitions explosives, le P90 refuse un chargeur long.
8. Couteau à 2 blocs sur un joueur qui fuit. Grenade aveuglante à 5 blocs.
9. `places_vues = false` dans le fichier du monde puis `/recharger armes` : les tirs marchent encore. Remettre `true`, recommencer.

## 6. Reste incertain
- Demi-tours et zigzag dans le vrai jeu : essai en cours (`ci_zigzag.json`, script relu : il tire bien pendant les demi-tours), résultat
  pas encore lu.
- Vrais réseaux qui sautent, et serveur très en dessous de 20 ticks par seconde : le retard affiché grandit, pas les 200 ms.
- Passagers des véhicules ywzj : leur mouvement à l'écran a son propre lissage, jamais mesuré.
