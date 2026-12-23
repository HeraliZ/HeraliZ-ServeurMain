# Équilibre des armes, munitions, armures et soins (2e passage, par le calcul)

Calculé sur les vraies données : 116 armes à feu + 4 lanceurs, 178 accessoires, 12 munitions, 88 skins de mêlée, grenades, soins, armures.
**Rien n'a été testé en jeu.** Les correctifs sont **déjà dans le dépôt** (pas encore en ligne), sauf `grenades_mortelles.patch`. Avec eux, le Java du module `armes` compile (0 erreur) et les 116 armes ont été recalculées.

**En une phrase : le PvP est dans la bonne zone (93 armes sur 116 tuent un joueur en armure Rare en 0,3 à 1,2 s) ; 7 points IMPORTANTS le rendaient
injuste ou pénible, dont un vrai bug : tirer en avançant avec la touche de course tenue ne marchait presque pas.**

## 1. Comment ça marche
- Dégâts sur un joueur = « degats » de `serveur/config/heraliz_tactique/armes.json` × (dégâts du palier de distance ÷ dégâts de base du gunpack), tête
  ×1,25 à ×2, puis l'armure retire 12 % (Commun), 22, 32 (Rare), 41, 50, **60 % au plus** (Unique complète). Jambes et bras = corps.
- Temps pour tuer (TPT) = (balles − 1) × temps entre deux tirs, toutes les balles au corps ; semi-auto compté à 8 clics par seconde au plus.
- Recul : il bouge seulement la caméra du joueur ; bruit : 256 blocs, 20 blocs avec n'importe quel silencieux (jamais 0).
- L'infobulle de l'arme montre bien les dégâts réels à bout portant, mode de tir compris.

## 2. Liens avec les autres mods
Équipement (protections), Loot (raretés), Quêtes (prix du Passeur et de Jack), Survie (à terre), Anticheat (cadence), TaCZ Addon (tirer coupe la recharge),
et deux gunpacks qui se recouvrent (défaut 5).

## 3. Ce que ça coûte (TPS / FPS)
- TPS : une balle vit 2 à 15 ticks ; un tireur continu en a 3 en l'air (48 au plus pour un pompe automatique). 30 tireurs en même temps ≈ 100 à 200
  entités : faible. Aucun correctif n'ajoute de travail par tick au serveur ; celui du tir en courant retire un paquet par tick pendant les recharges.
- FPS : arme en main, 2 500 faces (médiane) ; les autres joueurs portent toujours le modèle léger. Trois exceptions : RPK du pack de chargeurs
  **15 225 faces** (`heraliz_4_chargeurs_wmags/assets/wmags/geo_models/gun/rpk_geo.json`, 5 fois l'autre version ; seul le porteur le paie),
  AK Alpha 8 700, Stakeout 7 100 ; et 51 skins de couteaux en texture 2048×2048 (16 Mo de mémoire vidéo chacun). PETIT, à faire après l'ouverture.

## 4. Défauts trouvés (n° 1 à 11 : corrigés dans le dépôt ; 12 : laissé exprès ; 13 : au choix)
| n° | Gravité | Où | Ce qui se passait (preuve) | Correctif et effet |
|---|---|---|---|---|
| 1 | **IMPORTANT** | TaCZ `ShootKey` l.38, `LivingEntityShoot` l.94, `LocalPlayerShoot` l.133 | Avancer avec la touche de course tenue, ou « Sprint en un appui », et tirer à la hanche : la course repart entre deux clics, le serveur refuse le tir. Simulation à 30/60/120 ms de ping : Glock du kit à 3 clics/s = **0 % des clics partent** ; à 6 clics/s 27/15/15 % (et 48/67/23 % de tirs à blanc : son et flamme, pas de balle) ; courtes rafales de M4A1 15/2/0 %. Sans course : 100 %. En visant : pas touché. | `tir_en_courant.patch` + `tir_en_courant_suite.patch` : 96 à 100 %, 0 tir à blanc, 1re balle après une course 0,23 s au lieu de 0,31 à 0,44 |
| 2 | **IMPORTANT** | `allow_attachments/m95.json:6`, `aiawp.json:5` | Munitions explosives (Légendaire) : M95 = 24 + 59 d'explosion = **83 dégâts : une balle au corps tue même la tenue Unique complète**, et une balle à 1,3 bloc à côté tue un joueur nu ; AWP : une balle jusqu'à Épique. | `munitions_explosives.patch` : ces armes ne les acceptent plus |
| 3 | **IMPORTANT** | `ssg_08_data.json:22` | SSG 08 : **6,9 dégâts sous 30 blocs**, 19,4 au-delà (TPT à 25 blocs 2,3 / 4,6 / 8,1 s), alors que la décision est « comme les autres snipers, 20,8 ». | `paliers_degats.patch` : 20,8 partout |
| 4 | **IMPORTANT** | `supressed_brake_data.json:6`, `hera_cqr_stock_data.json:5`, `grip_cqr_data.json:36`, `stock_heavy2_data.json:36`… | Les baisses de recul s'additionnent : **46 armes sur 116 pouvaient avoir 0 recul vertical** (35 sans perdre de cadence). Jack vend tout en permanence : M4A1 sans recul **et** silencieuse pour **1 880 hérals** (240 + 1 400 + 240), moins cher qu'une mitraillette Peu commun (4 000). | `recul_accessoires.patch` : au mieux 30 % du recul reste (12 valeurs) |
| 5 | **IMPORTANT** | `heraliz_1_base_tacz` et `heraliz_4_chargeurs_wmags`, `data/tacz/data/guns/` | 8 armes avaient **deux fichiers différents** (AK-47, Deagle, Glock 17, M1911, P90, RPK, Type 81, UMP45). TaCZ garde le dernier lu, dans l'ordre du disque du serveur (`GunPackLoader` l.229, liste non triée) : RPK 0,17/0,26/0,51 s ou 0,28/0,38/0,67 s, AK-47 chargeur de 60 ou de 40, P90 qui passe de 50 à 35 balles avec des munitions spéciales. | `armes_en_double.patch` : fichiers identiques (valeurs du pack de base, déjà rééquilibrées) |
| 6 | **IMPORTANT** | `mk14_data.json:76`, `hk_g3_data.json:69` | MK14 (Légendaire) : malus du tir auto resté à −5 quand les dégâts de base sont passés de 16 à 9,2 : **3 dégâts par balle, 17 balles contre une Unique avec un chargeur de 10**, plus faible que l'AK-47 Rare. Or le jeu le met en automatique au premier usage. Même oubli, moins fort, sur le HK G3. | `mode_auto_mk14_g3.patch` et `mk14_legendaire.patch` : 5,5 dégâts, 0,26/0,44/0,79 s |
| 7 | **IMPORTANT** | `heralisz_grenade/index/throwable/flash_grenade.json:21-39` | Grenade flash vue de face : **écran blanc 11,6 s à 10 blocs, 13,9 s à 3 blocs**, et jusqu'à 32 blocs ; surdité de 4 à 15 s même derrière un mur. On meurt en moins d'une seconde. Fréquente : 1 conteneur T4 à T7 sur 14 à 25. | `flash_plus_courte.patch` : 4,9 s à 3 blocs, 3,5 s à 10, 20 blocs au plus |
| 8 | PETIT | TaCZ `LocalPlayerMixin` l.148-151 | M870, M870 tactique et Stakeout : en avançant avec la course tenue, la recharge s'annulait à chaque tick, **0 cartouche n'entrait**. | dans `tir_en_courant.patch` |
| 9 | PETIT | `m200_data.json:48-49`, `mp5k_data.json:24-29`, `mp5_classic_data.json:74`, `mp7r_data.json:72` | M200 : temps de recharge vide et non vide inversés (1 s bloqué après l'animation) ; MP5K bloqué 0,7 s après l'animation ; MP5 Classic et MP7 prêts 0,5 s après une course (0,2 pour les autres). | `temps_de_manipulation.patch` |
| 10 | PETIT | `type20_data.json:34` | Type 20 : plus de dégâts à 90 blocs (5,9) qu'à 80 (3,9). | `paliers_degats.patch` |
| 11 | PETIT | AR10, AR10b, MK11, HK417, M14, Quatro15, Dragunov, Deagle .50 | Munitions explosives = **moitié moins de dégâts** (÷2, explosion de 0,8) : un accessoire Légendaire qui affaiblit l'arme. | retirées dans `munitions_explosives.patch` |
| 12 | PETIT | `m95_data.json:14` | Munitions HP et FMJ sans effet sur le M95 (dégâts de base 0 dans le fichier). Laissé : sinon une balle tuerait jusqu'à Peu commun. | aucun |
| 13 | PETIT | `server.properties:8` + `CustomExplosion.java:171-195` | Difficulté « easy » : Minecraft divise les explosions par 2 sur les joueurs (vérifié dans le code de Mohist). M67 au contact = 15 dégâts, RGN = 13 : **aucune grenade ne tue un joueur en pleine vie**. | `grenades_mortelles.patch`, pas appliqué : au choix |

**Risques des correctifs :** tir en courant : la course reprend 0,4 s après le dernier tir, et le temps pour relever l'arme est compté par le jeu du joueur (un jeu
modifié tirerait 0,2 s plus tôt, 0,4 au pire) ; munitions explosives : un M95 ou un AWP qui en porte déjà les garde (TaCZ ne vérifie qu'au montage) ; armes en double :
si le serveur lisait le pack de chargeurs, AK-47, Type 81 et RPK perdent 20 à 25 balles de chargeur maximum ; recul : armes très équipées plus dures à tenir ;
les autres : aucun connu. Chaque patch se retire seul (`git apply -R`).

**Ce qui est bon, vérifié par le calcul :** aucune arme à 0 dégât à une distance normale ; aucune balle au corps ne tue plus d'un coup un joueur en armure Rare
ou plus ; pompes jamais mortels en un tir (règle du 24/10) ; armure plafonnée à 60 % (2,5 fois plus de balles, jamais invincible) ; grenades bloquées par les murs
(14 % au plus passe) ; aucune arme ne dépasse la cadence que le serveur et l'anticheat acceptent ; toute arme a sa munition dans le loot, et inversement
(Vector Firmax et VectorHY : retirés du loot exprès le 31/10) ; soins de 1,5 à 5 s, donc impossibles sous le feu ; pas de régénération en combat.

## 5. Pas logique ou à améliorer
**Que se passe-t-il exactement ?**
| Action | Résultat | Avis |
|---|---|---|
| Courir puis tirer | arme prête après 0,05 à 0,25 s (M82A3 et minigun 0,4) ; la course reprend 0,4 s après le dernier tir | bon avec le correctif 1 |
| Viser en marchant ou en sautant | une fois la visée finie, même précision qu'immobile, **même en l'air** | un peu facile : à décider |
| Tirer allongé | recul ÷2, dispersion la plus basse à la hanche ; 0,7 s sans tir en se couchant, 4,5 s avant de pouvoir se recoucher | bon |
| Changer d'arme pendant une recharge | recharge annulée, rien de perdu ; rangement + sortie 0,6 à 0,9 s (pistolet), 0,6 à 1,2 s (fusil), 1,7 à 2,5 s (M249, MG3, PKP, minigun, MP7) | bon ; MP7 lent |
| Tirer pendant une recharge | s'il reste une balle, elle part tout de suite et la recharge s'annule | bon |
| Chargeur vide | clic à vide, pas de recharge automatique | normal, à dire aux joueurs |
| Mode de tir | instantané ; refusé un court instant (0,25 s au plus) après un tir, une sortie d'arme ou une recharge | bon |

**Raretés qui ne suivent pas la force :** trop faibles pour leur rang : Python (R), Springfield 1873 et Gras 1874 (R : 3,2 à 3,6 s contre un joueur nu), SPR15HB (E), ARP (R),
MK11 et AR10b (L, pas mieux que l'AK-47 Rare), Vector 9 (E). Très forts pour leur rang : TEC-9 et CZ75 (P), AN-94 (R). AR57 (E) : presque pas de recul d'origine
(0,1° par balle, P90 : 0,9°). « supressed brake » Commun aussi discret qu'un silencieux Légendaire ; chargeurs à fenêtre Glock, RPK, AA-12 (Peu commun) aussi grands que l'Épique.
**Poids :** 0 kg pour 56 des 83 armes ajoutées : on marche plus vite avec une PKP de 120 balles (100 %) qu'avec une M249 (8 kg, 88 %).

**Temps pour tuer par classe à 25 blocs (nu / Rare / Unique, médiane) — repère des jeux de survie : 0,3 à 1,2 s**
| Classe | TPT (s) | Avis |
|---|---|---|
| Pistolets (17) | 0,75 / 1,2 / 2,1 (à 5 blocs 0,47 / 0,75 / 1,3) | bons de près, faibles de loin : normal |
| Mitraillettes (18) | 0,36 / 0,56 / 0,96 | bonne zone |
| Fusils (44) | 0,29 / 0,46 / 0,82 | bonne zone |
| Mitrailleuses (13) | 0,28 / 0,42 / 0,68 | bonne zone, compensée par le changement d'arme et la recharge (jusqu'à 9 s) |
| Snipers (7) | 1 balle / 1,2 à 2,4 / 1,8 à 4,8 | juste : 2 balles contre une armure Rare |
| Fusils anciens, Dragunov (6) | 1,6 / 1,6 / 6,2 | trop lents, sauf Luger et Dragunov |
| Pompes (11, à 5 blocs) | manuels 0,95 / 0,95 / 1,9 ; doubles 0,15 à 2,8 / 2,8 à 3,5 (rechargent) ; automatiques 0,12 / 0,26 / 0,4 | automatiques très vifs (Légendaires), doubles faibles |
| Lanceurs (M320, M320T, M79, RPG-7) | tuent un joueur nu jusqu'à 1,4 bloc de l'impact (RPG-7 : 3,4 ; Unique 2,4) | juste, grâce à « easy » |

Plus rapides que 0,3 s contre une Rare à 5 blocs : Vector Firmax, VectorHY, AK Alpha, Saiga-12, AA-12 (Légendaires) et SR-16 (Épique). En jeu, ajouter 0,05 à 0,15 s (réseau) et les balles ratées.
**Mêlée :** objets du loot 4 à 6 dégâts (1,7 à 2,5 s) : bien. Skins de caisse : 6,5 à 12 (coup fort 9,8 à 18), 1,2 s entre deux coups ; les plus forts tuent en un coup fort sauté (27) jusqu'à Peu commun.

## 6. À nettoyer
`arkaniaz:r8_data` (aucune arme ne l'utilise) ; faute « distance_ » dans `maxstuff:loudener` (sans effet) ; `score()` de `outils/equilibrage_armes.py` lit mal l'ancien format de recul (accessoires classés trop bas).

## 7. À décider par le propriétaire
**Déjà mis dans le dépôt, à confirmer** (sinon retirer le correctif nommé) :
1. **Recul des accessoires** : au mieux 30 % du recul au lieu de 0 (`recul_accessoires.patch`). Conseil : garder. Risque : des habitués le sentiront.
2. **Flash** : 14 s → 5 s au plus, 20 blocs (`flash_plus_courte.patch`). Conseil : garder.
3. **MK14 Légendaire** au niveau du M14 (`mk14_legendaire.patch`). Conseil : garder.
4. **Chargeurs AK-47, Type 81, RPK** : 40, 40, 75 (pack de base) et non 60, 60, 100. Conseil : garder ; sinon le RPK est la meilleure arme après le minigun.

**Pas mis, à choisir :**
5. **Grenades** : la M67 tue un joueur nu à 1 bloc et fait 11 dégâts à 5 blocs (7 aujourd'hui) ? Conseil : oui ; armure Rare : 15 au plus. Risque : plus fortes aussi sur les zombies.
6. **Skins de couteaux** : la caisse à gemmes vend de 6,5 à 12 dégâts selon le skin, sans lien avec la rareté (avantage payant). Conseil : 8 / 12 pour tous.
7. **Raretés** : Python, Springfield 1873 et Gras 1874 en Peu commun, TEC-9 et CZ75 en Rare ? Conseil : oui, mais après l'ouverture (touche le loot et les prix).
8. **Viser en l'air** aussi précis qu'au sol, et **fusils doubles en rafale** plafonnés à 19 (il reste 1 PV) ? Conseil : laisser pour l'ouverture.

## 8. À tester en jeu
1. Course tenue, avancer et cliquer 3 fois par seconde au Glock : chaque clic doit faire un trou (idem « Sprint en un appui », puis rafales à la M4A1).
   Essai automatique prêt : `essai_tir_en_courant.patch` ajoute `ci_tir_course.json` au « Vrai jeu automatique » (balles comptées par le serveur, ping 0, 60, 120).
2. M870 vide, avancer course tenue, recharger : les cartouches entrent ; tirer ou rappuyer sur course annule.
3. P90 : aucun accessoire « chargeur » ne doit se monter ; RPK : 75 balles au plus (défaut 5 réglé).
4. SSG 08 à 10 et 60 blocs sur un joueur nu : une balle au corps.
5. M4A1 avec « supressed brake », crosse Hera CQR et poignée CQR : l'arme doit encore monter un peu.
6. Flash à 5 blocs, de face : revoir l'écran en moins de 5 s.
7. MK14 en automatique contre une armure Rare : environ 0,5 s.

## Annexe : les 116 armes, correctifs compris
Lecture : `m:` maxstuff, `a:` arkaniaz, `f:` fuse, `c:` vector_custom, rien : TaCZ. Rareté C P R E L. Cadence : s semi, r rafale, v à verrou. TPT nu/Rare/Unique en secondes (.00 : une balle).
Zone (contre Rare, à 5 / 25 blocs) : vif < 0,3 s, ok 0,3 à 1,2 s, lent au-delà ; prix du Passeur. Son : 256 blocs pour toutes, 20 avec silencieux. Toutes les valeurs : `armes_corrige.csv` (dossier des correctifs).

|arme|corps 5/25/50/100|×tête|cadence|TPT 5 blocs|TPT 25|TPT 50|TPT 100|balles nu/Rare/Unique·chargeur|recul V±H °|dispersion debout/marche/accroupi/allongé/visée|visée s|rangement+sortie|après course|recharge vide/non vide|kg·vitesse %/en visant|zone·prix|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|a:p250 C|4.8/2.8/2.4/2.4|1.6|400s|.60/.90/1.5|1.1/1.5/4.7|1.2/1.8/5.2|1.2/1.8/5.2|5/7/11·13-40|1.6±0.2|2/2.5/1.5/0.7/.20|.17|0.3+0.3|.20|2/1.5|0·100/80|ok/lent·1500|
|a:usp C|4.1/2.4/2/2|1.6|460s|.52/.91/3.6|1.0/3.6/4.7|1.2/3.8/7.1|1.2/3.8/7.1|5/8/13·12-40|1.6±0.2|2/2.5/1.5/0.7/.20|.17|0.3+0.3|.20|2/1.5|0·100/80|ok/lent·1500|
|m:m17 C|4.1/2.4/1.4/1.4|1.6|450s|.53/.93/1.6|1.1/1.6/5.1|1.9/5.3/9.7|1.9/5.3/9.7|5/8/13·17-21|0.8±0.2|2/2.2/1.2/0.8/.17|.16|0.3+0.6|.05|2.5/2|1.2·98/98|ok/lent·1500|
|glock_17 C|4.1/3.4/2.8/2.8|1.6|400s|.60/1.1/1.8|.75/1.2/2.1|1.1/1.5/4.6|1.1/1.5/4.6|5/8/13·17-30|1.6±0.2|2/2.5/1.5/0.7/.20|.17|0.3+0.3|.05|1.9/1.5|1·98/98|ok/ok·1500|
|a:tec9 P|4.3/3.5/3.1/3.1|1.6|1000|.24/.36/.66|.30/.48/.84|.36/.54/4.0|.36/.54/4.0|5/7/12·15-50|1.3±0.1|8.2/6.8/5.5/3.7/2.80|.12|0.3+0.3|.08|3.1/2.4|1.5·98/78|ok/ok·3000|
|m:glock_bulpup P|4.3/2.6/1.3/0.9|1.6|800s|.50/.75/1.4|.88/1.4/4.3|1.9/4.6/8.5|4.8/8.0/12.8|5/7/12·17-30|1.6±0.2|2/2.5/1.5/0.7/.20|.17|0.3+0.3|.20|1.9/1.5|0·100/100|ok/lent·3000|
|cz75 P|4.3/3.5/2.6/2.6|1.6|900|.26/.40/.73|.33/.53/.92|.46/.73/3.4|.46/.73/3.4|5/7/12·16-27|0.9±0.3|2.2/2.8/2/0.7/.22|.12|0.3+0.3|.08|2.1/1.4|1.1·98/98|ok/ok·3000|
|a:g18c R|4.5/3.8/3/3|1.6|800|.30/.45/.82|.38/.53/.97|.45/.68/1.2|.45/.68/1.2|5/7/12·20-50|1.6±0.2|2/2.5/1.5/0.7/.20|.17|0.3+0.3|.05|1.9/1.5|0·100/80|ok/ok|
|m:glock_18c R|4.5/3.2/1.9/0.6|1.6|450|.53/.80/1.5|.80/1.2/2.0|1.3/2.0/5.2|6.0/9.7/17.8|5/7/12·17-50|1.6±0.2|2/2.5/1.5/0.7/.20|.17|0.3+0.3|.20|1.9/1.5|0·100/100|ok/ok|
|b93r R|4.5/3.6/1.8/1.8|1.6|900r|.47/.80/1.3|.53/.93/1.7|1.3/2.1/5.7|1.3/2.1/5.7|5/7/12·20-32|1±0.1|2.6/3/1.5/1/.17|.13|0.5+0.3|.10|2.1/1.8|1.5·98/98|ok/ok|
|m1911 C|5.1/3.2/2.3/2.3|1.6|350s|.51/.85/4.0|1.0/4.0/7.5|3.8/4.5/11.0|3.8/4.5/11.0|4/6/10·7-14|2.9±0|1.6/1.9/0.9/0.8/.16|.08|0.3+0.5|.05|2.5/2|1.2·98/98|ok/lent·1500|
|p320 P|5.3/3.7/2.6/2.6|1.6|450s|.40/.67/1.2|.67/.93/4.2|.93/1.5/4.9|.93/1.5/4.9|4/6/10·12-18|1.8±0.2|2/2.2/1.2/0.8/.17|.16|0.3+0.6|.05|2.5/2|1.2·98/98|ok/ok·3000|
|m:mk23 R|5.5/5.5/3.7/3.2|1.6|400r|.38/.62/1.1|.38/.62/1.1|.62/1.0/3.8|.75/1.1/4.1|4/6/10·12-17|1.2±0.2|2/2.2/1.2/0.8/.17|.16|0.3+0.6|.05|2.2/1.7|1.2·98/98|ok/ok·7000|
|a:python R|10.1/9.6/3.8/3.8|1.6|95s|.63/1.3/2.5|1.3/1.9/3.2|3.2/8.2/15.9|3.2/8.2/15.9|2/3/5·6|3±0.3|4.2/5/3.5/2.5/.30|.20|0.3+0.3|.20|3.8/3.7|0·100/80|lent/lent|
|m:glock_54 R|8/6.5/4.6/4.6|1.6|450s|.27/.40/.80|.40/.53/.93|.53/.80/1.3|.53/.80/1.3|3/4/7·19-30|1±0.3|2/2.5/1.5/0.7/.20|.17|0.3+0.3|.05|1.9/1.5|1·98/98|ok/ok|
|deagle E|8.3/7.3/5.9/5.9|1.6|300s|.40/.60/1.2|.40/.80/1.2|.60/1.0/3.6|.60/1.0/3.6|3/4/7·7-12|3±0.3|4.2/5/3.5/2.5/.10|.20|0.3+0.3|.20|2/1.6|2·97/87|ok/ok|
|m:deagle_50bmg L|13.1/4/4/4|1.6|300s|.20/.40/.60|.80/3.4/6.4|.80/3.4/6.4|.80/3.4/6.4|2/3/4·5-10|12.2±0.1|9/12.5/7.5/6/5.00|.20|0.3+0.3|.20|2/1.6|0·100/100|ok/lent|
|a:pp19 P|3.8/3.2/2.7/2.7|1.5|690|.43/.60/1.1|.52/.77/1.3|.60/.86/1.5|.60/.86/1.5|6/8/14·64|1.6±0.1|3.2/4.5/1.5/0.8/.29|.21|0.3+0.5|.20|3.5/2.7|0·100/80|ok/ok·4000|
|a:sr_2m P|5/2.9/1.6/1.6|1.5|900|.20/.33/.59|.40/.66/1.1|.79/1.2/4.6|.79/1.2/4.6|4/6/10·20-35|1.9±0.6|7.2/8.6/6.2/3.5/.17|.20|0.4+0.3|.20|2.6/1.7|0·100/80|ok/ok·4000|
|f:mp5_classic P|3.8/3.8/3.5/2.7|1.5|830|.36/.50/.94|.36/.50/.94|.36/.58/1.0|.50/.72/1.3|6/8/14·30-60|1.2±0.3|3.5/4.5/2.2/1.5/.17|.05|0.5+0.9|.20|3.8/3.6|2.1·97/87|ok/ok·4000|
|f:mp5k P|3.8/3.8/3.8/3.8|1.5|750|.40/.56/1.0|.40/.56/1.0|.40/.56/1.0|.40/.56/1.0|6/8/14·30|1.6±0.4|3/8/2/1.5/.25|.10|0.4+0.6|.20|3.4/1.9|0·100/100|ok/ok·4000|
|m:hk_mp5k P|3.8/3.2/2.9/2.2|1.5|820|.36/.51/.95|.44/.66/1.1|.44/.73/1.2|.58/.95/4.6|6/8/14·20-60|1.4±0.5|3.2/4.5/2.5/1.8/.17|.17|0.3+0.3|.12|3/1.9|0·100/100|ok/ok·4000|
|uzi P|3.8/3.2/2.4/2.4|1.5|600|.50/.70/1.3|.60/.90/1.5|.80/1.2/4.8|.80/1.2/4.8|6/8/14·20-50|0.9±0.1|3.5/4.2/2.8/2.2/.22|.12|0.4+0.4|.15|2.8/1.8|4·94/80|ok/ok·4000|
|a:evo3 R|4/2.9/2.9/2.9|1.5|1050|.23/.40/.68|.34/.57/.97|.34/.57/.97|.34/.57/.97|5/8/13·20-65|1.6±0.1|5/5.8/3.5/2.5/.15|.20|0.4+0.8|.20|2.2/2.2|0·100/80|ok/ok|
|a:ump9 R|4/2/2/1.7|1.5|920|.26/.46/.78|.58/.91/1.6|.58/.91/1.6|.71/1.1/1.9|5/8/13·30|1±0.1|3.2/4/2.8/2.2/.20|.12|0.5+0.5|.15|2.9/2.2|0·100/80|ok/ok|
|f:mp7r R|4/4/3.6/2.8|1.5|870|.27/.48/.82|.27/.48/.82|.34/.54/.88|.48/.68/1.2|5/8/13·30-70|1.2±0.3|3.5/4/1.2/0.7/.17|.05|1+1.3|.20|2.5/1.8|2.1·97/87|ok/ok|
|f:ro635v3 R|4/3.3/3/2.3|1.5|900|.26/.46/.79|.33/.53/.92|.40/.59/1.1|.53/.79/1.4|5/8/13·32-45|1.4±0.1|3.2/4.5/2.5/1.8/.17|.11|0.7+0.7|.10|2.8/2|0·100/100|ok/ok|
|m:hk_mp5sd R|4.3/3.7/3.3/2.3|1.5|820|.29/.44/.80|.36/.58/.95|.36/.58/1.0|.58/.88/1.5|5/7/12·30-60|0.9±0.3|3.2/4.5/2.5/1.8/.17|.17|0.3+0.3|.12|3/1.9|0·100/100|ok/ok|
|m:ar57 E|4.2/3.5/3.5/2.9|1.5|900|.26/.46/.79|.33/.53/.92|.33/.53/.92|.40/.66/1.1|5/8/13·50|0.1±0.4|5/6/4.5/4/.12|.17|0.4+0.3|.18|3/2.7|3.5·95/80|ok/ok|
|m:vector9 E|3.6/2.4/2.1/2.1|1.5|1100|.27/.43/.76|.43/.65/1.1|.49/.76/4.1|.49/.76/4.1|6/9/15·24-50|0.2±0.5|3.5/4.5/2.5/2/.17|.10|0.3+0.4|.20|2.8/2.5|0·100/100|ok/ok|
|p90 E|4.2/3.4/2.3/2.3|1.5|810|.30/.52/.89|.37/.59/1.0|.59/.89/1.6|.59/.89/1.6|5/8/13·50|0.9±0|3.5/4/3/2/.14|.12|0.4+0.8|.15|3/2.7|2.5·96/77|ok/ok|
|ump45 R|4.6/4.6/3.4/2.8|1.5|660|.36/.54/.90|.36/.54/.90|.45/.72/1.3|.63/.90/1.6|5/7/11·25-48|1±0.2|3.2/4/2.8/2.2/.20|.12|0.5+0.5|.15|2.9/2.2|2.6·96/86|ok/ok·9000|
|vector45 E|4.8/4.4/3.7/3.7|1.5|1100|.22/.32/.54|.22/.32/.59|.27/.38/.70|.27/.38/.70|5/7/11·19-40|0.2±0.6|3.5/4.5/2.5/2/.17|.10|0.3+0.4|.20|2.5/2.2|2.7·96/86|ok/ok|
|c:vector_firmax L|5/4.6/3.8/3.8|1.5|1100|.22/.27/.54|.22/.32/.54|.27/.38/.70|.27/.38/.70|5/6/11·19-40|0.2±0.6|3.5/4.5/2.5/2/.17|.10|0.3+0.4|.20|2.5/2.2|2.7·96/86|vif/ok|
|c:vectorhy L|5/4.6/3.8/3.8|1.5|1100|.22/.27/.54|.22/.32/.54|.27/.38/.70|.27/.38/.70|5/6/11·19-40|0.2±0.6|3.5/4.5/2.5/2/.17|.10|0.3+0.4|.20|2.5/2.2|2.7·96/86|vif/ok|
|a:882 R|5.2/4.3/4.3/3.5|1.7|650|.28/.46/.83|.37/.55/1.0|.37/.55/1.0|.46/.74/1.3|4/6/10·100|1.6±0.1|5/5.8/3.5/2.5/.15|.20|0.4+0.8|.20|3.5/3.1|0·100/80|ok/ok|
|a:aks74u R|5.2/4.5/3/2.5|1.7|650|.28/.46/.83|.37/.55/1.0|.55/.83/1.5|.64/1.0/1.7|4/6/10·30-60|1.3±0.1|6/5.8/3/1.2/.35|.20|0.4+0.3|.20|2.6/2|0·100/80|ok/ok|
|m:ak74 R|5.2/5.2/4.8/2.4|1.7|650|.28/.46/.83|.28/.46/.83|.37/.55/.92|.74/1.1/1.8|4/6/10·30-40|1.2±0.1|5/5.8/3.5/2.5/.15|.20|0.4+0.3|.20|2.6/2|0·100/100|ok/ok|
|m:aks74u R|5.2/4.8/3.6/2.4|1.7|700|.26/.42/.77|.34/.51/.85|.42/.68/1.1|.68/1.0/1.7|4/6/10·30-60|1.2±0.1|5/5.8/3.5/2.5/.15|.12|0.4+0.2|.15|2.6/2|0·100/100|ok/ok|
|m:arp R|5.2/4.4/3.6/3.6|1.7|810s|.38/.62/1.1|.50/.75/1.4|.62/1.0/1.6|.62/1.0/1.6|4/6/10·30-100|3.5±1.2|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|0·100/100|ok/ok|
|m:colt_933 R|5.2/4.4/4.4/3.6|1.7|810|.22/.37/.67|.30/.44/.81|.30/.44/.81|.37/.59/.96|4/6/10·30-60|1.4±0.3|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|0·100/100|ok/ok|
|m:g36 R|5.2/4.9/4.7/4.7|1.7|600|.30/.50/.90|.40/.50/1.0|.40/.60/1.0|.40/.60/1.0|4/6/10·30-60|1.4±0.3|5/6/4.5/4/.10|.17|0.4+0.3|.18|3.2/1.9|0·100/100|ok/ok|
|m:xm177 R|5.2/4.5/4.5/3.8|1.7|750|.24/.40/.72|.32/.48/.88|.32/.48/.88|.40/.56/1.0|4/6/10·20-30|1.1±0.2|5/6/4.5/4/.12|.17|0.5+0.4|.20|2.6/1.9|0·100/100|ok/ok|
|m16a1 R|5.2/5.2/4.7/4|1.7|750|.24/.40/.72|.24/.40/.72|.32/.48/.80|.32/.56/.96|4/6/10·20-30|1.1±0.2|3.8/4.5/3.2/4/.10|.17|0.5+0.4|.20|2.6/1.9|3.6·95/76|ok/ok|
|m4a1 R|4.3/3.9/3.9/3.6|1.7|750|.32/.48/.88|.40/.56/.96|.40/.56/.96|.40/.64/1.0|5/7/12·30-60|1.4±0.3|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|3.5·95/80|ok/ok|
|a:galilace E|5.4/5.4/5/4.7|1.7|750|.24/.40/.72|.24/.40/.72|.24/.40/.72|.32/.48/.80|4/6/10·35-75|1.4±0.1|5/6/4.5/4/.12|.20|0.4+0.3|.20|3.5/3|0·100/80|ok/ok|
|a:mod2 E|5.4/5.4/4.7/4.7|1.7|850|.21/.35/.63|.21/.35/.63|.28/.42/.70|.28/.42/.70|4/6/10·30-50|1.4±0.3|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|3.5·95/80|ok/ok|
|a:type20 E|5.2/5.2/4.9/3.4|1.7|600|.30/.50/.90|.30/.50/.90|.40/.60/1.0|.50/.80/1.4|4/6/10·30-60|1.6±0.1|5.5/6/5.2/4/.07|.21|0.4+0.4|.20|2.9/2.5|0·100/80|ok/ok|
|m:adar2 E|5.4/5.4/4.6/3.9|1.7|750s|.38/.62/1.1|.38/.62/1.1|.50/.75/1.2|.62/.88/1.5|4/6/10·15-30|1.4±0.2|3.8/4.5/3.2/4/.10|.15|0.5+0.4|.20|2.6/1.9|0·100/100|ok/ok|
|m:ak12 E|5.4/5.4/5/2.5|1.7|700|.26/.42/.77|.26/.42/.77|.34/.42/.85|.68/.94/1.7|4/6/10·30-40|1.2±0.1|5/5.8/3.5/2.5/.15|.20|0.4+0.3|.20|2.6/2|0·100/100|ok/ok|
|m:aug_a2 E|5.4/5.4/4.6/3.9|1.7|710|.25/.42/.76|.25/.42/.76|.34/.50/.84|.42/.59/1.0|4/6/10·30-50|0.7±0.2|3.8/4.5/3.2/2.8/.14|.20|0.3+0.4|.20|3/2.2|3.1·95/62|ok/ok|
|m:hk_g33 E|5.4/5.4/4.7/4|1.7|790|.23/.38/.68|.23/.38/.68|.30/.45/.75|.38/.53/.90|4/6/10·30-50|1.1±0.2|6/7.5/5.5/5/.10|.24|0.5+0.7|.20|3.1/2|0·100/100|ok/ok|
|m:honey_badger E|5.3/5.1/4.8/4.8|1.7|750|.24/.40/.72|.24/.40/.72|.32/.48/.80|.32/.48/.80|4/6/10·30-45|0.8±0.1|5/6/4.5/4/.12|.15|0.4+0.3|.20|2.2/1.9|0·100/100|ok/ok|
|m:mk18_burst E|5.4/4.6/4.6/3.7|1.7|810r|.30/.43/.90|.37/.60/.97|.37/.60/.97|.43/.67/1.3|4/6/10·30-60|1.4±0.3|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|0·100/100|ok/ok|
|m:scar_pdw E|5.4/4.3/4.3/3.6|1.7|750|.24/.40/.72|.32/.48/.88|.32/.48/.88|.40/.64/1.0|4/6/10·30-60|1.7±0.3|5/5.5/4.9/4/.10|.17|0.4+0.4|.16|2.5/2|0·100/100|ok/ok|
|m:sr16 E|6.2/5.4/5.4/4.6|1.7|810|.22/.30/.59|.22/.37/.67|.22/.37/.67|.30/.44/.74|4/5/9·30-70|1.3±0.2|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|0·100/100|vif/ok|
|m:z15_a E|5.4/5.4/4.7/4|1.7|810|.22/.37/.67|.22/.37/.67|.30/.44/.74|.37/.52/.89|4/6/10·30-60|1.3±0.2|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|0·100/100|ok/ok|
|aug E|5.4/5.4/4.8/4.2|1.7|710|.25/.42/.76|.25/.42/.76|.34/.50/.84|.34/.59/1.0|4/6/10·30-50|0.7±0.2|3.8/4.5/3.2/2.8/.14|.20|0.3+0.4|.20|3/2.2|3.1·95/62|ok/ok|
|g36k E|5.4/5.4/4.6/4.3|1.7|780|.23/.38/.68|.23/.38/.68|.30/.46/.76|.30/.46/.84|4/6/10·30-100|1.2±0.2|3.8/4.2/3.2/3.8/.11|.16|0.6+0.6|.15|3/2.3|3.3·95/81|ok/ok|
|hk416d E|5.4/5.4/4.7/4|1.7|780|.23/.38/.68|.23/.38/.68|.30/.46/.76|.30/.53/.91|4/6/10·30-100|1.1±0.2|4.8/5/4.2/3.8/.10|.16|0.5+0.5|.17|2.3/2|3.4·95/81|ok/ok|
|scar_l E|5.4/5.4/4.8/4.6|1.7|650|.28/.46/.83|.28/.46/.83|.37/.55/.92|.37/.55/.92|4/6/10·30-70|1.2±0.2|5/5.5/4.8/4/.12|.17|0.4+0.4|.16|2.3/1.9|3.5·95/80|ok/ok|
|spr15hb E|6/6/4.9/4.3|1.7|300s|.60/.80/1.6|.60/.80/1.6|.80/1.2/2.0|.80/1.2/2.2|4/5/9·15-30|0.8±0.1|3.4/4/2/1/.03|.13|0.4+0.4|.16|2.5/1.7|3.2·95/48|ok/ok|
|a:9a91 R|6/4.3/4.3/4.3|1.7|600|.30/.40/.80|.40/.60/1.1|.40/.60/1.1|.40/.60/1.1|4/5/9·20-50|1.6±0.1|5/5.8/3.5/2.5/.15|.20|0.4+0.3|.20|3/2.2|0·100/80|ok/ok|
|a:an94 R|7.3/6.6/5.7/5.7|1.7|620|.19/.38/.58|.29/.38/.67|.29/.48/.77|.29/.48/.77|3/5/7·30|1.4±0.1|3.2/4.5/1.5/0.8/.30|.30|0.3+0.3|.20|3.4/2.7|0·100/80|ok/ok|
|ak47 R|6/5/5/4|1.7|600|.30/.40/.80|.40/.50/1.0|.40/.50/1.0|.40/.70/1.2|4/5/9·30-40|1.6±0.3|5/5.8/3.5/2.5/.15|.20|0.4+0.3|.20|2.6/2|3.5·95/76|ok/ok|
|sks_tactical R|6/6/6/5|1.7|510s|.38/.50/1.0|.38/.50/1.0|.38/.50/1.0|.38/.62/1.1|4/5/9·10-25|2.9±0.2|7/8.5/6.5/6/.07|.20|0.5+0.5|.22|2.8/2.2|3.9·94/75|ok/ok·10000|
|type_81 R|6/4.3/4.3/3.8|1.7|630|.28/.38/.76|.38/.57/1.0|.38/.57/1.0|.47/.67/1.2|4/5/9·30-40|1.1±0.2|5/6/4.5/4/.10|.15|0.4+0.7|.18|2.3/1.8|3.5·95/76|ok/ok|
|m:ar762 E|6.2/5.2/4.2/4.2|1.7|810r|.40/.48/.97|.40/.57/1.2|.48/.89/1.6|.48/.89/1.6|4/5/9·25-40|3±0.4|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.3/1.9|3.5·95/80|ok/ok|
|m:hk417 E|5.7/5.7/4.5/4|1.7|600|.30/.50/.80|.30/.50/.80|.40/.60/1.1|.50/.70/1.2|4/6/9·20-35|2±0.3|4.8/5/4.2/3.8/.10|.20|0.5+0.5|.17|2.3/2|0·100/100|ok/ok|
|m:mk47 E|6.6/5.5/5.5/4.9|1.7|750|.24/.32/.56|.24/.40/.72|.24/.40/.72|.32/.48/.80|4/5/8·30-60|1.6±0.3|5/6/4.5/4/.12|.17|0.8+0.3|.18|3.1/2.2|0·100/100|ok/ok|
|m:scar_sbr E|6.2/5/5/4.2|1.7|650r|.30/.37/.73|.37/.43/.97|.37/.43/.97|.37/.67/1.2|4/5/9·30-60|1.2±0.2|5/5.5/4.8/4/.12|.17|0.4+0.4|.16|2.5/2|0·100/100|ok/ok|
|hk_g3 E|5.2/5.2/3.6/2.8|1.7|700|.26/.42/.77|.26/.42/.77|.42/.68/1.1|.59/.85/1.4|4/6/10·20-40|1.8±0.2|6.5/8/6/5.5/.25|.24|0.5+0.7|.20|3.1/2|4.3·94/75|ok/ok|
|scar_h E|6.2/6.2/5.5/5.2|1.7|630|.28/.38/.76|.28/.38/.76|.28/.47/.85|.28/.47/.85|4/5/9·20-30|2±0.2|5.5/6/5.2/4/.07|.21|0.4+0.4|.19|2.5/2|4.6·93/74|ok/ok|
|m:ak_alpha L|6.5/5.4/4.3/4.3|1.7|900|.20/.26/.46|.20/.33/.59|.26/.40/.73|.26/.40/.73|4/5/8·30-75|0.7±1.4|5/5.8/3.5/2.5/.15|.20|0.4+0.3|.20|2.6/2|0·100/100|vif/ok|
|f:m14 E|7.8/7.8/7.8/6.6|1.7|600s|.25/.38/.75|.25/.38/.75|.25/.38/.75|.38/.50/.88|3/4/7·10-20|2.1±0.4|6/7.5/5.2/5/.05|.21|0.5+0.5|.22|2.7/2.5|5.1·92/78|ok/ok|
|mk14 L|5.5/5.5/5.5/4.8|1.7|680|.26/.44/.79|.26/.44/.79|.26/.44/.79|.35/.53/3.3|4/6/10·10-20|2.1±0.4|6.5/8/5.8/5.5/.25|.21|0.5+0.5|.22|2.4/2.1|5.1·92/78|ok/ok|
|m:ar10 L|7.3/7.3/6.2/5.1|1.7|850s|.25/.50/.75|.25/.50/.75|.38/.50/1.0|.38/.62/1.1|3/5/7·20-30|2.3±0.2|5/6/4.5/4/.12|.20|0.4+0.3|.20|2.2/1.9|0·100/100|ok/ok|
|m:ar10b L|6.4/6.4/5.5/4.6|1.7|750s|.38/.50/.88|.38/.50/.88|.38/.62/1.1|.50/.75/1.2|4/5/8·20-30|1.1±0.2|3.8/4.5/3.2/4/.10|.17|0.5+0.4|.20|2.6/1.9|0·100/100|ok/ok|
|m:mk11 L|6.4/6.4/5.4/4.3|1.7|850s|.38/.50/.88|.38/.50/.88|.38/.62/1.1|.50/.75/1.4|4/5/8·20-30|1.4±0.1|5/6/4.5/4/.12|.20|0.4+0.3|.20|2.2/1.9|0·100/100|ok/ok|
|a:hbar E|5.6/5.6/5.3/5.2|1.6|630|.28/.47/.76|.28/.47/.76|.28/.47/.85|.28/.47/.85|4/6/9·30-100|0.4±0.2|8.1/12.1/3/1.2/.10|.28|0.5+0.4|.20|2.6/1.9|0·100/80|ok/ok|
|a:negev E|5.6/5.6/5.1/4.9|1.6|630|.28/.47/.76|.28/.47/.76|.28/.47/.85|.38/.47/.95|4/6/9·65-150|1.1±0.1|1.4/2.3/1/0.8/.10|.30|0.7+1|.20|9/9|0·80/80|ok/ok|
|m:aug_hbar E|5.6/5.6/4.8/4|1.6|750|.24/.40/.64|.24/.40/.64|.32/.48/.80|.32/.56/.96|4/6/9·40-100|0.7±0.2|3.8/4.5/3.2/2.8/.14|.20|0.3+0.4|.20|3/2.2|3.1·95/62|ok/ok|
|m:quatro15 E|6.4/6.4/5.6/4.8|1.6|500|.36/.48/.84|.36/.48/.84|.36/.60/.96|.48/.72/1.2|4/5/8·53|0.9±0.2|5/6/4.5/4/.12|.17|0.4+0.3|.18|2.2/1.9|0·100/100|ok/ok|
|m:rpk16 E|5.6/5.6/5.3/4.9|1.6|670|.27/.45/.71|.27/.45/.71|.27/.45/.80|.36/.45/.89|4/6/9·40-95|1.4±0.4|4.8/5.2/3.5/0.5/.15|.18|0.6+0.7|.23|3.7/2.8|0·100/100|ok/ok|
|m:scar_hamr E|5.6/5.6/4.6/4|1.6|650|.28/.46/.74|.28/.46/.74|.37/.55/.92|.46/.64/1.1|4/6/9·50-100|1±0.2|5/5.5/4.8/4/.12|.17|0.4+0.4|.16|2.5/2|0·100/100|ok/ok|
|m249 E|5.6/5.6/5.4/5.1|1.6|700|.26/.42/.68|.26/.42/.68|.26/.42/.77|.26/.42/.77|4/6/9·75-200|1.1±0.2|7/8.5/6/3/.17|.30|0.7+1|.25|7.6/5.9|8·88/66|ok/ok|
|a:mg3 E|6.7/6.4/6.3/6.1|1.6|630|.28/.38/.67|.28/.38/.67|.28/.38/.67|.28/.38/.76|4/5/8·65-150|1.1±0.1|1.4/2.3/1/0.8/.10|.30|1+1|.20|9/9|0·80/80|ok/ok|
|a:pkp E|5.2/5.2/3.5/2.9|1.6|623|.29/.48/.86|.29/.48/.86|.48/.77/1.3|.58/.96/1.6|4/6/10·120|1.1±0.1|8.1/8.8/6/5/.17|.32|0.7+1.8|.20|9.2/7.9|0·100/80|ok/ok|
|m:rpk_74 E|6.7/6.7/6.2/5.8|1.6|630|.28/.38/.67|.28/.38/.67|.28/.38/.76|.28/.47/.76|4/5/8·40-60|1.4±0.4|4.8/5.2/3.5/2/.15|.18|0.6+0.7|.23|3.7/2.8|4.8·93/74|ok/ok|
|m:rpk_74m E|6.7/6.7/6.2/5.8|1.6|630|.28/.38/.67|.28/.38/.67|.28/.38/.76|.28/.47/.76|4/5/8·40-60|1.4±0.4|4.8/5.2/3.5/2/.15|.18|0.6+0.7|.23|3.7/2.8|4.8·93/74|ok/ok|
|rpk E|6.7/6.7/6.1/5.5|1.6|630|.28/.38/.67|.28/.38/.67|.28/.38/.76|.28/.47/.85|4/5/8·40-75|1.4±0.4|4.8/5.2/3.5/2/.15|.18|0.6+0.7|.23|3.7/2.8|4.8·93/74|ok/ok|
|minigun L|4.9/4.9/4.4/3.9|1.5|1200|.20/.30/.50|.20/.30/.50|.20/.30/.55|.25/.35/.60|5/7/11·0|1.4±0.2|2.2/3/2.2/2.2/.90|.25|0.8+1.4|.44|2.6/2|15.5·77/38|ok/ok|
|a:berthier R|16/16/16/14.3|2|380v|1.4/1.4/7.2|1.4/1.4/7.2|1.4/1.4/7.2|1.4/2.8/7.2|2/2/4·3|6±0.1|8.5/11/6.5/4.5/.05|.25|0.8+0.8|.20|3/5|12.5·81/65|lent/lent|
|a:gew98 R|16/16/16/13.7|2|300v|1.8/1.8/5.2|1.8/1.8/5.2|1.8/1.8/5.2|1.8/3.5/5.2|2/2/4·5|8.3±0.1|8.5/11/6.5/4.5/.05|.25|0.8+0.8|.20|4/4.5|12.5·81/65|lent/lent|
|a:gras1874 R|16/14.5/14.5/14.5|2|200s|3.6/3.6/10.8|3.6/7.2/10.8|3.6/7.2/10.8|3.6/7.2/10.8|2/2/4·1|6.5±0|3.8/5/3.5/2.5/.05|.20|0.7+0.7|.20|3.3/-|12.5·81/65|lent/lent|
|a:luger1906 R|16/16/16/13.9|2|150s|.40/.40/1.2|.40/.40/1.2|.40/.40/1.2|.40/.80/1.2|2/2/4·5|8.3±0.1|8.5/11/6.5/4.5/.05|.25|0.8+0.8|.20|4.8/4.8|0·100/80|ok/ok|
|springfield1873 R|11.4/11.4/8.2/4.6|2|90s|3.2/6.3/12.7|3.2/6.3/12.7|6.3/9.5/19.0|12.7/19.0/31.7|2/3/5·1|4.7±0|3.2/3.5/1.8/1/.21|.15|0.5+0.5|.25|2.5/2.5|3.5·95/47|lent/lent|
|m:dragonuv_svd E|10/10/10/8.2|2|270s|.22/.44/.89|.22/.44/.89|.22/.44/.89|.44/.67/1.3|2/3/5·10-20|4.2±0.1|4.8/5.2/3.5/0.5/.15|.18|0.6+0.7|.23|3.7/2.8|0·100/100|ok/ok|
|a:ssg_08 E|20.8/20.8/20.8/20.8|2|171v|.00/1.1/2.3|.00/1.1/2.3|.00/1.1/2.3|.00/1.1/2.3|1/2/3·10|6±0.1|8.5/11/6.5/4.5/.05|.25|0.8+0.3|.20|2.1/1.8|10.5·84/67|ok/ok|
|aiawp E|20.8/20.8/20.8/20.8|2|171v|.00/1.3/2.6|.00/1.3/2.6|.00/1.3/2.6|.00/1.3/2.6|1/2/3·5-8|6±0.1|8.5/11/6.5/4.5/.05|.25|0.8+0.3|.20|3.2/2.2|6.9·90/54|lent/lent|
|a:m200 L|21.6/21.6/21.6/21.6|2|60v|.00/1.9/3.9|.00/1.9/3.9|.00/1.9/3.9|.00/1.9/3.9|1/2/3·7|6±0.1|8.5/11/6.5/4.5/.05|.25|0.6+0.3|.20|6/5|13.5·72/64|lent/lent|
|a:aw50 L|26/26/26/24.3|2|171v|.00/1.8/1.8|.00/1.8/1.8|.00/1.8/1.8|.00/1.8/3.5|1/2/2·5-10|6±0.1|8.5/11/6.5/4.5/.05|.27|0.9+1|.20|5/4|15·78/62|lent/lent|
|a:gm6_lynx L|23.8/23.8/23.8/23.8|2|25s|.00/2.4/4.8|.00/2.4/4.8|.00/2.4/4.8|.00/2.4/4.8|1/2/3·6|9.5±0.1|9/12.5/7.5/6/.05|.27|0.9+1|.20|5.2/4.1|11.5·83/83|lent/lent|
|a:m82a3 L|23.8/23.8/23.8/23.8|2|50v|.00/1.2/2.5|.00/1.2/2.5|.00/1.2/2.5|.00/1.2/2.5|1/2/3·5-10|12.2±0.1|30/17.5/7.5/6/.25|.45|0.9+1|.40|4.1/4.1|13.5·68/48|lent/lent|
|m95 L|23.8/23.8/23.8/23.8|2|151v|.00/1.9/3.8|.00/1.9/3.8|.00/1.9/3.8|.00/1.9/3.8|1/2/3·5-10|12.2±0.1|9/12.5/7.5/6/.05|.45|0.9+1|.20|5.2/4.1|13.5·68/48|lent/lent|
|m:m870t R|17.5/13.1/8.8/8.8|1.25|180v|.95/.95/1.9|.95/1.9/2.9|1.9/2.9/10.2|1.9/2.9/10.2|2/2/3·5-8|7.2±0|3.6/3.7/3.6/3.6/3.50|.15|0.5+0.2|.13|5.5/1|3.2·95/76|ok/lent|
|m870 R|17.5/13.1/8.8/8.8|1.25|180v|.95/.95/1.9|.95/1.9/2.9|1.9/2.9/10.2|1.9/2.9/10.2|2/2/3·5-8|7.2±0|3.6/3.7/3.6/3.6/3.50|.15|0.5+0.2|.13|5.5/1|3.2·95/76|ok/lent·9000|
|f:stakeout E|18.2/11.4/6.8/6.8|1.25|200v|.90/.90/1.8|.90/1.8/3.6|1.8/3.6/10.8|1.8/3.6/10.8|2/2/3·5-8|4.4±0|2.9/2.9/2.5/2.9/2.50|.21|0.5+0.2|.13|4.5/1.2|4.6·93/93|ok/lent|
|a:686 P|14.4/8/8/8|1.25|390s|.15/3.1/3.2|3.1/3.2/9.2|3.1/3.2/9.2|3.1/3.2/9.2|2/3/4·2|5.2±0|3.5/4/3.5/2.5/2.50|.20|0.2+0.3|.20|2.8/2.8|0·100/80|lent/lent·4000|
|f:olympia P|14.4/8.6/8.6/8.6|1.25|140s|.43/3.2/3.6|3.2/3.6/6.8|3.2/3.6/6.8|3.2/3.6/6.8|2/3/4·2|5.2±0|3.5/4/3.5/2.5/2.50|.20|0.2+0.7|.00|2.4/1.6|3.2·95/95|lent/lent·4000|
|m:db_50 P|14.4/3.8/3.8/3.8|1.25|100s|.60/3.5/4.1|7.6/11.1/21.6|7.6/11.1/21.6|7.6/11.1/21.6|2/3/4·2|6.8±0|4.5/5/4.5/3.5/3.50|.20|0.2+0.3|.20|2.3/1.6|0·100/100|lent/lent·4000|
|db_long P|14.4/8.6/8.6/8.6|1.25|100s|.60/3.5/4.1|3.5/4.1/7.6|3.5/4.1/7.6|3.5/4.1/7.6|2/3/4·2|5.2±0|3.5/4/3.5/2.5/2.50|.20|0.2+0.3|.20|2.3/1.6|3.2·95/95|lent/lent·4000|
|db_short P|10.8/7.2/7.2/7.2|1.25|150r|2.8/2.8/5.7|2.8/5.6/8.4|2.8/5.6/8.4|2.8/5.6/8.4|3/3/6·2|9.3±0|5.6/5.8/5.2/4.8/4.75|.10|0.2+0.3|.07|2.3/1.6|2.1·97/97|lent/lent·4000|
|m:db_short_tactical R|11.2/7.5/7.5/7.5|1.25|150r|2.8/2.8/5.7|2.8/2.9/8.4|2.8/2.9/8.4|2.8/2.9/8.4|3/3/6·2|9.3±0|5.6/5.8/5.2/4.8/4.75|.10|0.2+0.3|.07|2.3/1.6|0·100/100|lent/lent|
|m:saiga12 L|13/10.8/6.5/6.5|1.25|600s|.12/.25/.38|.12/.25/.50|.38/.50/3.5|.38/.50/3.5|2/3/4·5-12|3.2±0.6|4.5/4.8/4/4/4.00|.20|0.4+0.3|.20|2.6/2|0·100/100|vif/vif|
|aa12 L|13/12/7.7/7.7|1.25|450|.13/.27/.40|.13/.27/.53|.27/.40/.80|.27/.40/.80|2/3/4·8-32|0.4±0.5|4.5/4.8/4/4/4.00|.20|0.6+0.6|.21|3.6/3|5.2·92/74|vif/vif|
