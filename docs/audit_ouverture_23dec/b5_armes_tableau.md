# Annexe du rapport b5 : toutes les armes à feu, mesurées contre un joueur

Calculé le 23/12 d'après les fichiers du serveur (`serveur/tacz` et `serveur/config/heraliz_tactique/armes.json`), **rien n'a été
mesuré en jeu**. 116 armes réglées par HeraliZ et 4 lanceurs laissés aux dégâts de TaCZ (marqués *). Ne sont pas comptés : les 66
couteaux et les 2 armes retirées du jeu.

- **Dégâts** : ce que perd un joueur sans armure (il a 20 points de vie), par balle, au corps, dans le mode de tir le plus fort, jusqu'à
  15 blocs puis à 40 blocs. Fusil à pompe : tous les plombs d'un tir.
- **Balles pour tuer** au corps, jusqu'à 15 blocs : sans armure, puis avec une tenue complète Commun, Peu commun, Rare, Épique,
  Légendaire, Unique. **À la tête** : sans casque, casque Rare, casque Épique (avec visage).
- **Temps** : secondes entre la première balle et la mort, sans armure puis en tenue Rare, dans le mode le plus rapide. Tir au coup par
  coup : 8 clics par seconde au plus. Rechargement compté.
- **Modes** : A automatique, S coup par coup, R rafale. **Chargeurs** : d'origine, puis avec un chargeur étendu I, II, III quand l'arme en
  accepte un. **Recul** : le plus fort vers le haut puis sur le côté, sans accessoire (chiffre de TaCZ : plus grand = plus dur).
- **Où** : T1 à T7 = conteneurs de loot ; prix du Passeur en hérals ; table = Table d'armurier ; caisse de clan = ravitaillement.

## Pistolets : 17

| Arme | Rareté | Munition | Dégâts à 15 / 40 blocs | Coups par min | Modes | Dégâts par s | Balles pour tuer | À la tête | Temps nu / Rare (s) | Chargeurs | Recul haut / côté | Où | Identifiant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1911 | Commun | .45 | 5,06 / 2,3 | 350 | S | 30 | 4 5 6 6 7 8 10 | 3 4 4 | 0,51 / 0,86 | 7 9 12 14 | 2,75 / 0,65 | T1 à T7, zombies, Passeur 1500, table, caisse de clan | `tacz:m1911` |
| SIG-P250 | Commun | 9 mm | 4,83 / 2,76 | 400 | S | 32 | 5 5 6 7 8 9 11 | 3 4 4 | 0,6 / 0,9 | 13 20 30 40 | 0,55 / 0,2 | T1 à T7, zombies, Passeur 1500, table | `arkaniaz:p250` |
| M17 | Commun | 9 mm | 4,14 / 2,41 | 450 | S | 31 | 5 6 7 8 9 10 13 | 4 5 5 | 0,53 / 0,93 | 17 19 20 21 | 0,45 / 0,25 | T1 à T7, zombies, Passeur 1500, table | `maxstuff:m17` |
| HK-USP | Commun | 9 mm | 3,55 / 2,37 | 460 | S | 27 | 6 7 8 9 10 12 15 | 4 5 6 | 0,65 / 1,04 | 12 20 30 40 | 0,55 / 0,2 | T1 à T7, zombies, Passeur 1500, table | `arkaniaz:usp` |
| Glock 17 | Commun | 9 mm | 4,14 / 3,45 | 400 | S | 28 | 5 6 7 8 9 10 13 | 4 5 5 | 0,6 / 1,05 | 17 20 25 30 | 0,55 / 0,2 | T1 à T7, zombies, Passeur 1500, table, kit de départ, caisse de clan | `tacz:glock_17` |
| CZ-75 | Peu commun | 9 mm | 4,32 / 2,59 | 900 | A | 65 | 5 6 6 7 8 10 12 | 3 4 5 | 0,27 / 0,4 | 16 19 23 27 | 0,38 / 0,45 | T1 à T7, zombies, Passeur 3000, table, quêtes du jour | `tacz:cz75` |
| Tec9 | Peu commun | 9 mm | 3,93 / 3,14 | 1000 | A | 65 | 6 6 7 8 9 11 13 | 4 5 5 | 0,3 / 0,42 | 15 20 30 50 | 0,57 / 0,1 | T1 à T7, zombies, Passeur 3000, table | `arkaniaz:tec9` |
| P320 | Peu commun | .45 | 5,28 / 3,7 | 450 | S | 40 | 4 5 5 6 7 8 10 | 3 4 4 | 0,4 / 0,67 | 12 14 16 18 | 1 / 0,25 | T1 à T7, zombies, Passeur 3000, table | `tacz:p320` |
| Bullpup Glock | Peu commun | 9 mm | 4,32 / 2,59 | 480 | S | 35 | 5 6 6 7 8 10 12 | 3 4 5 | 0,5 / 0,75 | 17 20 25 30 | 0,55 / 0,2 | T1 à T7, zombies, Passeur 3000, table | `maxstuff:glock_bulpup` |
| MXA Glock 54 | Rare | .50 AE | 8 / 6,48 | 450 | S/R | 60 | 3 3 4 4 5 5 7 | 2 3 3 | 0,27 / 0,4 | 19 20 25 30 | 0,35 / 0,3 | T1 à T7, table | `maxstuff:glock_54` |
| Glock 18C | Rare | 9 mm | 4,5 / 3,75 | 800 | A/S | 60 | 5 6 6 7 8 9 12 | 3 4 5 | 0,3 / 0,45 | 20 30 40 50 | 0,55 / 0,2 | T1 à T7, table | `arkaniaz:g18c` |
| HK MK23 | Rare | .45 | 5,5 / 3,67 | 600 | R/S | 55 | 4 5 5 6 7 8 10 | 3 4 4 | 0,3 / 0,5 | 12 15 16 17 | 0,7 / 0,25 | T1 à T7, Passeur 7000, table | `maxstuff:mk23` |
| B93R | Rare | 9 mm | 4,5 / 2,4 | 480 | R/S | 36 | 5 6 6 7 8 9 12 | 3 4 5 | 0,47 / 0,75 | 20 23 26 32 | 0,65 / 0,25 | T1 à T7, table | `tacz:b93r` |
| Glock 18 | Rare | 9 mm | 4,5 / 3,21 | 450 | A/S | 34 | 5 6 6 7 8 9 12 | 3 4 5 | 0,53 / 0,8 | 17 23 33 50 | 0,55 / 0,2 | T1 à T7, table | `maxstuff:glock_18c` |
| Colt | Rare | .50 AE | 9,58 / 6,3 | 95 | S | 15 | 3 3 3 4 4 5 6 | 2 2 2 | 1,26 / 1,89 | 6 | 0,95 / 0,3 | T1 à T7, table | `arkaniaz:python` |
| Deagle 50 | Épique | .50 AE | 8,32 / 6,85 | 300 | S | 42 | 3 3 4 4 5 5 7 | 2 3 3 | 0,4 / 0,6 | 7 8 10 12 | 0,95 / 0,3 | T1 à T7, table, caisse de clan | `tacz:deagle` |
| Deagle .50bmg | Légendaire | .50 AE | 13,1 / 4,03 | 300 | S | 66 | 2 2 2 3 3 4 4 | 1 2 2 | 0,2 / 0,4 | 5 6 8 10 | 4,5 / 1,2 | T1 à T7 | `maxstuff:deagle_50bmg` |

## Pistolets-mitrailleurs : 18

| Arme | Rareté | Munition | Dégâts à 15 / 40 blocs | Coups par min | Modes | Dégâts par s | Balles pour tuer | À la tête | Temps nu / Rare (s) | Chargeurs | Recul haut / côté | Où | Identifiant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MP5 Classique | Peu commun | 9 mm | 3,84 / 3,46 | 830 | A/R/S | 53 | 6 6 7 8 9 11 14 | 4 5 6 | 0,36 / 0,51 | 30 40 50 60 | 0,45 / 0,28 | T1 à T7, zombies, Passeur 4000, table | `heraliz_fuse:mp5_classic` |
| MP5K | Peu commun | 9 mm | 3,84 / 3,84 | 750 | A | 48 | 6 6 7 8 9 11 14 | 4 5 6 | 0,4 / 0,56 | 30 | 0,7 / 0,4 | T1 à T7, zombies, Passeur 4000, table | `heraliz_fuse:mp5k` |
| PP19 | Peu commun | 9 mm | 3,84 / 3,16 | 690 | A/S | 44 | 6 6 7 8 9 11 14 | 4 5 6 | 0,43 / 0,61 | 64 | 0,7 / 0,35 | T1 à T7, zombies, Passeur 4000, table | `arkaniaz:pp19` |
| HK-MP5K | Peu commun | 9 mm | 3,2 / 2,88 | 820 | A/R/S | 44 | 7 8 9 10 11 13 16 | 5 6 7 | 0,44 / 0,66 | 20 30 50 60 | 0,55 / 0,47 | T1 à T7, zombies, Passeur 4000, table, caisse de clan | `maxstuff:hk_mp5k` |
| SR-2M Veresk | Peu commun | 9 mm | 2,91 / 2,33 | 900 | A/S | 44 | 7 8 9 11 12 14 18 | 5 7 7 | 0,4 / 0,67 | 20 25 30 35 | 0,72 / 1,2 | T1 à T7, zombies, Passeur 4000, table | `arkaniaz:sr_2m` |
| UZI | Peu commun | 9 mm | 3,84 / 3,24 | 600 | A | 38 | 6 6 7 8 9 11 14 | 4 5 6 | 0,5 / 0,7 | 20 32 40 50 | 0,35 / 0,15 | T1 à T7, zombies, Passeur 4000, table | `tacz:uzi` |
| SCORPION EVO 3 A1 | Rare | 9 mm | 4 / 2,9 | 1050 | A/S | 70 | 5 6 7 8 9 10 13 | 4 5 6 | 0,23 / 0,4 | 20 30 45 65 | 0,7 / 0,35 | T1 à T7, table | `arkaniaz:evo3` |
| HK-MP5SD | Rare | 9 mm | 4,33 / 3,33 | 820 | A/R/S | 59 | 5 6 6 7 8 10 12 | 4 5 5 | 0,29 / 0,44 | 30 40 50 60 | 0,35 / 0,28 | T1 à T7, table | `maxstuff:hk_mp5sd` |
| Ro635 v3 | Rare | 9 mm | 4 / 3 | 900 | A/R/S | 60 | 5 6 7 8 9 10 13 | 4 5 6 | 0,27 / 0,47 | 32 37 40 45 | 0,55 / 0,25 | T1 à T7, table | `heraliz_fuse:ro635v3` |
| PXFR 40 | Rare | 9 mm | 4 / 3,6 | 870 | A/S | 58 | 5 6 7 8 9 10 13 | 4 5 6 | 0,28 / 0,48 | 30 50 55 70 | 0,45 / 0,28 | T1 à T7, table | `heraliz_fuse:mp7r` |
| Pistolet mitrailleur UMP45 | Rare | .45 | 4,6 / 3,43 | 660 | A/R | 51 | 5 5 6 7 8 9 11 | 3 4 5 | 0,36 / 0,55 | 25 32 40 48 | 0,5 / 0,2 | T1 à T7, Passeur 9000, table, caisse de clan, quêtes du jour | `tacz:ump45` |
| UMP9 | Rare | 9 mm | 2,57 / 2 | 920 | A/S | 39 | 8 9 10 12 14 16 20 | 6 8 8 | 0,46 / 0,72 | 30 | 0,5 / 0,15 | T1 à T7, table | `arkaniaz:ump9` |
| Pistolet Mitrailleur Vector | Épique | .45 | 4,78 / 4,04 | 1100 | A/R/S | 88 | 5 5 6 7 8 9 11 | 3 4 5 | 0,22 / 0,33 | 19 24 31 40 | 0,2 / 0,65 | T1 à T7, table, caisse de clan | `tacz:vector45` |
| Vector 9mm | Épique | 9 mm | 3,57 / 2,38 | 1100 | A/R/S | 65 | 6 7 8 9 10 12 15 | 4 6 6 | 0,27 / 0,44 | 24 31 42 50 | 0,1 / 0,5 | T1 à T7, table | `maxstuff:vector9` |
| AR-57 | Épique | 9 mm | 4,16 / 3,52 | 900 | A/S | 62 | 5 6 7 8 9 10 13 | 4 5 5 | 0,27 / 0,47 | 50 | 0,11 / 0,45 | T1 à T7, table | `maxstuff:ar57` |
| P90 PDW | Épique | 9 mm | 3,4 / 3,03 | 810 | A/R | 46 | 6 7 8 9 10 12 15 | 4 6 6 | 0,37 / 0,59 | 50 | 0,65 / 0,35 | T1 à T7, table, caisse de clan | `tacz:p90` |
| Vector Enigma | Légendaire | .45 | 4,97 / 4,21 | 1100 | A/R/S | 91 | 5 5 6 6 7 9 11 | 3 4 5 | 0,22 / 0,27 | 19 24 31 40 | 0,2 / 0,65 | staff ou boutique | `arkaniaz_custom:vector_firmax` |
| VectorRedMoon | Légendaire | .45 | 4,97 / 4,21 | 1100 | A/R/S | 91 | 5 5 6 6 7 9 11 | 3 4 5 | 0,22 / 0,27 | 19 24 31 40 | 0,2 / 0,65 | staff ou boutique | `arkaniaz_custom:vectorhy` |

## Fusils : 44

| Arme | Rareté | Munition | Dégâts à 15 / 40 blocs | Coups par min | Modes | Dégâts par s | Balles pour tuer | À la tête | Temps nu / Rare (s) | Chargeurs | Recul haut / côté | Où | Identifiant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Colt 933 | Rare | 5.56 | 5,2 / 4,4 | 810 | A/S | 70 | 4 5 5 6 7 8 10 | 3 4 4 | 0,22 / 0,37 | 30 40 50 60 | 0,55 / 0,35 | T1 à T7, table | `maxstuff:colt_933` |
| Type 81-1 Service Rifle | Rare | 7.62x39 | 6 / 4,33 | 630 | A/S | 63 | 4 4 5 5 6 7 9 | 2 3 3 | 0,29 / 0,38 | 30 33 36 40 | 0,45 / 0,25 | T1 à T7, table | `tacz:type_81` |
| AN94 | Rare | 7.62x39 | 7,29 / 6,57 | 620 | A/R/S | 75 | 3 4 4 5 5 6 7 | 2 3 3 | 0,19 / 0,39 | 30 | 0,55 / 0,25 | T1 à T7, table | `arkaniaz:an94` |
| 9a-91 | Rare | 7.62x39 | 6 / 4,29 | 600 | A/S | 60 | 4 4 5 5 6 7 9 | 2 3 3 | 0,3 / 0,4 | 20 30 40 50 | 0,7 / 0,35 | T1 à T7, table | `arkaniaz:9a91` |
| XM177 | Rare | 5.56 | 5,2 / 4,51 | 750 | A/S | 65 | 4 5 5 6 7 8 10 | 3 4 4 | 0,24 / 0,4 | 20 24 27 30 | 0,38 / 0,25 | T1 à T7, table | `maxstuff:xm177` |
| AKM | Rare | 7.62x39 | 6 / 4,95 | 600 | A/S | 60 | 4 4 5 5 6 7 9 | 2 3 3 | 0,3 / 0,4 | 30 34 37 40 | 0,7 / 0,35 | T1 à T7, table, caisse de clan, quêtes du jour | `tacz:ak47` |
| Fusil d'Assaut M16A1 | Rare | 5.56 | 5,2 / 4,7 | 750 | A/S | 65 | 4 5 5 6 7 8 10 | 3 4 4 | 0,24 / 0,4 | 20 24 27 30 | 0,38 / 0,25 | T1 à T7, table | `tacz:m16a1` |
| AKS74U | Rare | 5.56 | 5,2 / 4,8 | 700 | A/S | 61 | 4 5 5 6 7 8 10 | 3 4 4 | 0,26 / 0,43 | 30 35 40 60 | 0,5 / 0,3 | T1 à T7, table | `maxstuff:aks74u` |
| 88-2 | Rare | 5.56 | 5,2 / 4,29 | 650 | A/S | 56 | 4 5 5 6 7 8 10 | 3 4 4 | 0,28 / 0,46 | 100 | 0,7 / 0,35 | T1 à T7, table | `arkaniaz:882` |
| AKS74U | Rare | 5.56 | 5,2 / 4,5 | 650 | A/S | 56 | 4 5 5 6 7 8 10 | 3 4 4 | 0,28 / 0,46 | 30 35 45 60 | 0,57 / 0,25 | T1 à T7, table | `arkaniaz:aks74u` |
| AK74 | Rare | 5.56 | 5,2 / 4,8 | 650 | A/S | 56 | 4 5 5 6 7 8 10 | 3 4 4 | 0,28 / 0,46 | 30 34 37 40 | 0,5 / 0,3 | T1 à T7, table | `maxstuff:ak74` |
| Carabine M4A1 | Rare | 5.56 | 4,33 / 3,9 | 750 | A/S | 54 | 5 6 6 7 8 10 12 | 3 4 5 | 0,32 / 0,48 | 30 40 50 60 | 0,55 / 0,35 | T1 à T7, table, caisse de clan | `tacz:m4a1` |
| G36-C | Rare | 5.56 | 5,2 / 4,91 | 600 | A/S | 52 | 4 5 5 6 7 8 10 | 3 4 4 | 0,3 / 0,5 | 30 40 50 60 | 0,55 / 0,35 | T1 à T7, table | `maxstuff:g36` |
| Fusil Tactique Sks | Rare | 7.62x39 | 6 / 6 | 480 | S | 48 | 4 4 5 5 6 7 9 | 2 3 3 | 0,38 / 0,5 | 10 15 20 25 | 1,25 / 0,35 | T1 à T7, Passeur 10000, table | `tacz:sks_tactical` |
| ARP | Rare | 5.56 | 4,4 / 3,6 | 480 | S | 35 | 5 6 6 7 8 10 12 | 3 4 5 | 0,5 / 0,75 | 30 35 40 100 | 1,35 / 1,25 | T1 à T7, table | `maxstuff:arp` |
| SR16 | Épique | 5.56 | 6,24 / 5,41 | 810 | A/S | 84 | 4 4 5 5 6 7 9 | 2 3 3 | 0,22 / 0,3 | 30 40 50 70 | 0,5 / 0,3 | T1 à T7, table | `maxstuff:sr16` |
| MK47 | Épique | 7.62x39 | 6,59 / 5,55 | 750 | A/S | 82 | 4 4 4 5 6 7 8 | 2 3 3 | 0,24 / 0,32 | 30 35 40 60 | 0,7 / 0,35 | T1 à T7, table | `maxstuff:mk47` |
| M4 SOPMOD2 | Épique | 5.56 | 5,41 / 5,05 | 850 | A/S | 77 | 4 5 5 6 7 8 10 | 3 3 4 | 0,21 / 0,35 | 30 30 40 50 | 0,55 / 0,35 | T1 à T7, table | `arkaniaz:mod2` |
| MXA SCAR-SBR | Épique | 7.62x39 | 6,24 / 4,99 | 600 | R/S | 62 | 4 4 5 5 6 7 9 | 2 3 3 | 0,3 / 0,37 | 30 40 55 60 | 0,5 / 0,2 | T1 à T7, table | `maxstuff:scar_sbr` |
| Z-15 Auto | Épique | 5.56 | 5,41 / 4,69 | 810 | A/S | 73 | 4 5 5 6 7 8 10 | 3 3 4 | 0,22 / 0,37 | 30 40 50 60 | 0,5 / 0,3 | T1 à T7, table | `maxstuff:z15_a` |
| M14 | Épique | .308 | 7,8 / 7,8 | 480 | S | 62 | 3 3 4 4 5 6 7 | 2 3 3 | 0,25 / 0,38 | 10 15 18 20 | 1,75 / 0,5 | T1 à T7, table | `heraliz_fuse:m14` |
| HK 33 Assault rifle | Épique | 5.56 | 5,41 / 4,69 | 790 | A/S | 71 | 4 5 5 6 7 8 10 | 3 3 4 | 0,23 / 0,38 | 30 40 45 50 | 0,4 / 0,25 | T1 à T7, table | `maxstuff:hk_g33` |
| Fusil d'Assaut SCAR-H | Épique | 7.62x39 | 6,24 / 5,46 | 630 | S/A | 66 | 4 4 5 5 6 7 9 | 2 3 3 | 0,29 / 0,38 | 20 22 24 30 | 1 / 0,3 | T1 à T7, table | `tacz:scar_h` |
| G36K | Épique | 5.56 | 5,41 / 5,41 | 780 | A/S | 70 | 4 5 5 6 7 8 10 | 3 3 4 | 0,23 / 0,38 | 30 50 75 100 | 0,53 / 0,3 | T1 à T7, table, caisse de clan | `tacz:g36k` |
| HK-416D | Épique | 5.56 | 5,41 / 4,71 | 780 | A/S | 70 | 4 5 5 6 7 8 10 | 3 3 4 | 0,23 / 0,38 | 30 40 50 100 | 0,62 / 0,3 | T1 à T7, table, caisse de clan | `tacz:hk416d` |
| IWI Galil ACE-22 | Épique | 5.56 | 5,41 / 5,04 | 750 | A/S | 68 | 4 5 5 6 7 8 10 | 3 3 4 | 0,24 / 0,4 | 35 45 55 75 | 0,55 / 0,25 | T1 à T7, table | `arkaniaz:galilace` |
| Q Honey Badger | Épique | 5.56 | 5,26 / 4,81 | 750 | A/S | 66 | 4 5 5 6 7 8 10 | 3 4 4 | 0,24 / 0,4 | 30 35 40 45 | 0,3 / 0,25 | T1 à T7, table | `maxstuff:honey_badger` |
| SCAR-PDW | Épique | 5.56 | 5,41 / 4,33 | 750 | A/R/S | 68 | 4 5 5 6 7 8 10 | 3 3 4 | 0,24 / 0,4 | 30 40 55 60 | 0,7 / 0,3 | T1 à T7, table | `maxstuff:scar_pdw` |
| AUG-A2 | Épique | 5.56 | 5,41 / 4,64 | 710 | A/S | 64 | 4 5 5 6 7 8 10 | 3 3 4 | 0,25 / 0,42 | 30 34 39 50 | 0,38 / 0,25 | T1 à T7, table | `maxstuff:aug_a2` |
| AUG | Épique | 5.56 | 5,41 / 4,79 | 710 | A/S | 64 | 4 5 5 6 7 8 10 | 3 3 4 | 0,25 / 0,42 | 30 34 39 50 | 0,38 / 0,25 | T1 à T7, table | `tacz:aug` |
| AK12 | Épique | 5.56 | 5,41 / 4,99 | 700 | A/R/S | 63 | 4 5 5 6 7 8 10 | 3 3 4 | 0,26 / 0,43 | 30 34 37 40 | 0,5 / 0,3 | T1 à T7, table | `maxstuff:ak12` |
| MK18-B | Épique | 5.56 | 5,41 / 4,58 | 600 | R/S | 54 | 4 5 5 6 7 8 10 | 3 3 4 | 0,3 / 0,43 | 30 40 50 60 | 0,55 / 0,35 | T1 à T7, table | `maxstuff:mk18_burst` |
| Fusil d'assaut SCAR-L | Épique | 5.56 | 5,41 / 4,83 | 650 | A/R/S | 59 | 4 5 5 6 7 8 10 | 3 3 4 | 0,28 / 0,46 | 30 40 55 70 | 0,5 / 0,2 | T1 à T7, table, caisse de clan, quêtes du jour | `tacz:scar_l` |
| MXA AR-762 | Épique | 7.62x39 | 6,24 / 5,2 | 480 | R/S | 50 | 4 4 5 5 6 7 9 | 2 3 3 | 0,38 / 0,49 | 25 27 30 40 | 1,15 / 0,45 | T1 à T7, table | `maxstuff:ar762` |
| Howa Type 20 | Épique | 5.56 | 5,22 / 4,85 | 600 | A/S | 52 | 4 5 5 6 7 8 10 | 3 4 4 | 0,3 / 0,5 | 30 40 50 60 | 0,7 / 0,35 | T1 à T7, table | `arkaniaz:type20` |
| HK-417 | Épique | 7.62x39 | 5,67 / 4,54 | 600 | S/A | 57 | 4 5 5 6 6 8 9 | 3 3 4 | 0,3 / 0,5 | 20 25 30 35 | 1 / 0,4 | T1 à T7, table | `maxstuff:hk417` |
| Fusil d'Assaut HK G3 | Épique | 7.62x39 | 4,75 / 3,19 | 700 | S/A | 55 | 5 5 6 7 8 9 11 | 3 4 4 | 0,34 / 0,51 | 20 30 35 40 | 1 / 0,3 | T1 à T7, table | `tacz:hk_g3` |
| Adar 2-15 | Épique | 5.56 | 5,41 / 4,64 | 480 | S | 43 | 4 5 5 6 7 8 10 | 3 3 4 | 0,38 / 0,62 | 15 20 25 30 | 0,47 / 0,35 | T1 à T7, table | `maxstuff:adar2` |
| SPR-15 HB "Sagittarius" | Épique | 5.56 | 5,95 / 4,87 | 300 | S/R | 30 | 4 4 5 5 6 7 9 | 2 3 3 | 0,58 / 0,8 | 15 20 25 30 | 0,7 / 0,35 | T1 à T7, table | `tacz:spr15hb` |
| AK 109-Alpha | Légendaire | 7.62x39 | 6,48 / 5,4 | 900 | A/S | 97 | 4 4 4 5 6 7 8 | 2 3 3 | 0,2 / 0,27 | 30 35 40 75 | 0,3 / 1,45 | T1 à T7 | `maxstuff:ak_alpha` |
| SR25 | Légendaire | .308 | 7,34 / 6,21 | 480 | S | 59 | 3 4 4 5 5 6 7 | 2 3 3 | 0,25 / 0,5 | 20 24 27 30 | 1 / 0,3 | T1 à T7 | `maxstuff:ar10` |
| Armalite AR-10B | Légendaire | .308 | 6,42 / 5,5 | 480 | S | 51 | 4 4 4 5 6 7 8 | 2 3 3 | 0,38 / 0,5 | 20 24 27 30 | 0,38 / 0,25 | T1 à T7 | `maxstuff:ar10b` |
| MK11 | Légendaire | .308 | 6,39 / 5,45 | 480 | S | 51 | 4 4 5 5 6 7 8 | 2 3 3 | 0,38 / 0,5 | 20 24 27 30 | 0,6 / 0,2 | T1 à T7 | `maxstuff:mk11` |
| MK14 EBR | Légendaire | 7.62x39 | 2,96 / 2,96 | 680 | S/A | 34 | 7 8 9 10 12 14 17 | 4 6 7 | 0,53 / 0,79 | 10 15 18 20 | 1,75 / 0,5 | T1 à T7, caisse de clan | `tacz:mk14` |

## Mitrailleuses : 13

| Arme | Rareté | Munition | Dégâts à 15 / 40 blocs | Coups par min | Modes | Dégâts par s | Balles pour tuer | À la tête | Temps nu / Rare (s) | Chargeurs | Recul haut / côté | Où | Identifiant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MG3 General-purpose Machine Gun | Épique | 7.62x39 | 6,66 / 6,34 | 630 | A | 70 | 4 4 4 5 6 7 8 | 2 3 3 | 0,29 / 0,38 | 65 75 100 150 | 0,4 / 0,3 | T1 à T7 | `arkaniaz:mg3` |
| RPK-74 | Épique | 7.62x39 | 6,66 / 6,66 | 630 | A/S | 70 | 4 4 4 5 6 7 8 | 2 3 3 | 0,29 / 0,38 | 40 45 50 60 | 0,6 / 0,38 | T1 à T7 | `maxstuff:rpk_74` |
| RPK-74M | Épique | 7.62x39 | 6,66 / 6,66 | 630 | A/S | 70 | 4 4 4 5 6 7 8 | 2 3 3 | 0,29 / 0,38 | 40 45 50 60 | 0,6 / 0,38 | T1 à T7 | `maxstuff:rpk_74m` |
| RPK | Épique | 7.62x39 | 6,66 / 6,15 | 630 | A/S | 70 | 4 4 4 5 6 7 8 | 2 3 3 | 0,29 / 0,38 | 40 50 60 75 | 0,6 / 0,38 | T1 à T7, caisse de clan | `tacz:rpk` |
| AUG-HBAR | Épique | 5.56 | 5,62 / 5,62 | 750 | A/S | 70 | 4 5 5 6 7 8 9 | 3 4 4 | 0,24 / 0,4 | 40 50 70 100 | 0,38 / 0,25 | T1 à T7 | `maxstuff:aug_hbar` |
| Mitrailleuse M249 | Épique | 5.56 | 5,62 / 5,35 | 700 | A | 66 | 4 5 5 6 7 8 9 | 3 4 4 | 0,26 / 0,43 | 75 100 150 200 | 0,4 / 0,3 | T1 à T7, caisse de clan | `tacz:m249` |
| RPK-16 | Épique | 5.56 | 5,62 / 5,62 | 670 | A/S | 63 | 4 5 5 6 7 8 9 | 3 4 4 | 0,27 / 0,45 | 40 60 75 95 | 0,6 / 0,38 | T1 à T7 | `maxstuff:rpk16` |
| SCAR-HAMR | Épique | 5.56 | 5,62 / 4,63 | 650 | A/R/S | 61 | 4 5 5 6 7 8 9 | 3 4 4 | 0,28 / 0,46 | 50 60 70 100 | 0,4 / 0,2 | T1 à T7 | `maxstuff:scar_hamr` |
| M16HBAR | Épique | 5.56 | 5,62 / 5,34 | 630 | A/S | 59 | 4 5 5 6 7 8 9 | 3 4 4 | 0,29 / 0,48 | 30 40 60 100 | 0,15 / 0,25 | T1 à T7 | `arkaniaz:hbar` |
| IWI NEGEV | Épique | 5.56 | 5,62 / 5,09 | 630 | A | 59 | 4 5 5 6 7 8 9 | 3 4 4 | 0,29 / 0,48 | 65 75 100 150 | 0,4 / 0,3 | T1 à T7 | `arkaniaz:negev` |
| Desert Tech Quattro-15 (FRT) | Épique | 5.56 | 6,42 / 5,62 | 500 | A | 54 | 4 4 4 5 6 7 8 | 2 3 3 | 0,36 / 0,48 | 53 | 0,35 / 0,2 | T1 à T7 | `maxstuff:quatro15` |
| PKP | Épique | 7.62x39 | 5,24 / 4,33 | 623 | A | 54 | 4 5 5 6 7 8 10 | 3 4 4 | 0,29 / 0,48 | 120 | 0,4 / 0,3 | T1 à T7 | `arkaniaz:pkp` |
| M134 Minigun | Légendaire | 7.62x39 | 4,86 / 4,86 | 1600 | A/R | 130 | 5 5 6 7 7 9 11 | 3 4 5 | 0,15 / 0,22 | inventaire | 0,6 / 0,3 | T1 à T7 | `tacz:minigun` |

## Fusils à pompe (dégâts d'un tir, tous plombs) : 11

| Arme | Rareté | Munition | Dégâts à 15 / 40 blocs | Coups par min | Modes | Dégâts par s | Balles pour tuer | À la tête | Temps nu / Rare (s) | Chargeurs | Recul haut / côté | Où | Identifiant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Olympia | Peu commun | calibre 12 | 14,4 / 8,64 | 140 | S | 34 | 2 2 2 3 3 3 4 | 2 2 2 | 0,43 / 2,78 | 2 | 3,25 / 1,5 | T1 à T7, zombies, Passeur 4000, table | `heraliz_fuse:olympia` |
| DB-4 Ursus .50 | Peu commun | calibre 12 | 12,48 / 3,84 | 100 | S | 21 | 2 2 3 3 3 4 5 | 2 2 2 | 0,6 / 2,9 | 2 | 4,25 / 2,5 | T1 à T7, zombies, Passeur 4000, table | `maxstuff:db_50` |
| DB-4 Ursus | Peu commun | calibre 12 | 14,4 / 8,64 | 100 | S | 24 | 2 2 2 3 3 3 4 | 2 2 2 | 0,6 / 2,9 | 2 | 3,25 / 1,5 | T1 à T7, zombies, Passeur 4000, table | `tacz:db_long` |
| Beretta 686 | Peu commun | calibre 12 | 14,4 / 8 | 390 | S | 94 | 2 2 2 3 3 3 4 | 2 2 2 | 0,15 / 2,9 | 2 | 3,25 / 1,5 | T1 à T7, zombies, Passeur 4000, table | `arkaniaz:686` |
| DB-2 Durin | Peu commun | calibre 12 | 7,2 / 7,2 | 240 | R/S | 29 | 3 4 4 5 5 6 7 | 3 4 4 | 2,7 / 5,4 | 2 | 3,5 / 1,5 | T1 à T7, zombies, Passeur 4000, table | `tacz:db_short` |
| M870 Tactical | Rare | calibre 12 | 17,5 / 8,75 | 109 | S | 32 | 2 2 2 2 2 3 3 | 2 2 2 | 0,55 / 0,55 | 5 6 7 8 | 5,5 / 1,75 | T1 à T7, table | `maxstuff:m870t` |
| M870 | Rare | calibre 12 | 17,5 / 8,75 | 109 | S | 32 | 2 2 2 2 2 3 3 | 2 2 2 | 0,55 / 0,55 | 5 6 7 8 | 5,5 / 1,75 | T1 à T7, Passeur 9000, table, caisse de clan | `tacz:m870` |
| DB-2 Durin Tactical | Rare | calibre 12 | 7,5 / 7,5 | 240 | R/S | 30 | 3 4 4 4 5 6 7 | 3 3 4 | 2,7 / 2,9 | 2 | 3,5 / 1,5 | T1 à T7, table | `maxstuff:db_short_tactical` |
| Stakeout | Épique | calibre 12 | 17,06 / 5,69 | 180 | S/R | 51 | 2 2 2 2 2 3 3 | 2 2 2 | 0,33 / 0,33 | 5 5 7 8 | 4,25 / 1,2 | T1 à T7, table | `heraliz_fuse:stakeout` |
| Saiga-12 | Légendaire | calibre 12 | 12,96 / 6,48 | 480 | S | 104 | 2 2 2 3 3 4 4 | 2 3 3 | 0,12 / 0,25 | 5 7 10 12 | 1,4 / 0,55 | T1 à T7 | `maxstuff:saiga12` |
| Fusil à pompe AA12 | Légendaire | calibre 12 | 12,96 / 7,71 | 450 | S/A | 97 | 2 2 2 3 3 4 4 | 2 3 3 | 0,13 / 0,27 | 8 16 24 32 | 0,25 / 0,5 | T1 à T7, caisse de clan | `tacz:aa12` |

## Fusils de précision : 13

| Arme | Rareté | Munition | Dégâts à 15 / 40 blocs | Coups par min | Modes | Dégâts par s | Balles pour tuer | À la tête | Temps nu / Rare (s) | Chargeurs | Recul haut / côté | Où | Identifiant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Luger 1906 | Rare | .308 | 16 / 16 | 150 | S | 40 | 2 2 2 2 3 3 4 | 1 1 1 | 0,4 / 0,4 | 5 | 3,2 / 0,6 | T1 à T7 | `arkaniaz:luger1906` |
| Berthier | Rare | .308 | 16 / 16 | 52 | S | 14 | 2 2 2 2 3 3 4 | 1 1 1 | 1,15 / 1,15 | 3 | 2,2 / 0,6 | T1 à T7 | `arkaniaz:berthier` |
| Gew.98 Rifle | Rare | .308 | 16 / 16 | 40 | S | 11 | 2 2 2 2 3 3 4 | 1 1 1 | 1,5 / 1,5 | 5 | 3,2 / 0,6 | T1 à T7 | `arkaniaz:gew98` |
| Gras M1874 Rifle | Rare | .308 | 16 / 14,55 | 200 | S | 53 | 2 2 2 2 3 3 4 | 1 1 1 | 3,3 / 3,3 | 1 | 4,25 / 1,5 | T1 à T7 | `arkaniaz:gras1874` |
| Springfield 1873 Trapdoor Rifle | Rare | .308 | 11,43 / 8,23 | 90 | S | 17 | 2 2 3 3 3 4 5 | 1 2 2 | 2,5 / 5 | 1 1 1 1 | 4 / 0,75 | T1 à T7 | `tacz:springfield1873` |
| Dragunov SVD | Épique | .308 | 10 / 10 | 270 | S | 45 | 2 3 3 3 4 4 5 | 1 2 2 | 0,22 / 0,44 | 10 12 15 20 | 1,55 / 0,6 | T1 à T7 | `maxstuff:dragonuv_svd` |
| AWP | Épique | .338 | 20,8 / 20,8 | 67 | S | 23 | 1 2 2 2 2 2 3 | 1 1 1 | 0 / 0,9 | 5 6 7 8 | 2,2 / 0,6 | T1 à T7, caisse de clan | `tacz:aiawp` |
| SSG | Épique | .308 | 6,93 / 19,41 | 83 | S | 10 | 3 4 4 5 5 6 8 | 2 2 3 | 1,44 / 2,88 | 10 | 2,2 / 0,6 | T1 à T7, caisse de clan | `arkaniaz:ssg_08` |
| M200 | Légendaire | .338 | 21,6 / 21,6 | 60 | S | 22 | 1 2 2 2 2 2 3 | 1 1 1 | 0 / 1 | 7 | 2,2 / 0,6 | T1 à T7 | `arkaniaz:m200` |
| M82A3 | Légendaire | .50 BMG | 23,76 / 23,76 | 50 | S | 20 | 1 1 2 2 2 2 3 | 1 1 1 | 0 / 1,2 | 5 6 8 10 | 4,5 / 0,9 | T1 à T7, caisse de clan | `arkaniaz:m82a3` |
| AW-50 Precision International Anti-Material Sniper Rifle | Légendaire | .50 BMG | 26,02 / 26,02 | 45 | S | 20 | 1 1 1 2 2 2 2 | 1 1 1 | 0 / 1,33 | 5 6 8 10 | 2,2 / 0,6 | T1 à T7 | `arkaniaz:aw50` |
| M95 .50 Cal Anti-matériel | Légendaire | .50 BMG | 23,76 / 23,76 | 42 | S | 17 | 1 1 2 2 2 2 3 | 1 1 1 | 0 / 1,43 | 5 6 8 10 | 4,5 / 1,2 | T1 à T7 | `tacz:m95` |
| Gm6 LYNX | Légendaire | .50 BMG | 23,76 / 23,76 | 25 | S | 10 | 1 1 2 2 2 2 3 | 1 1 1 | 0 / 2,4 | 6 | 3,5 / 0,8 | T1 à T7 | `arkaniaz:gm6_lynx` |

## Lanceurs (dégâts de TaCZ, hors explosion) : 4

| Arme | Rareté | Munition | Dégâts à 15 / 40 blocs | Coups par min | Modes | Dégâts par s | Balles pour tuer | À la tête | Temps nu / Rare (s) | Chargeurs | Recul haut / côté | Où | Identifiant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M79 40mm Grenade Launcher * | Légendaire | 40 mm | 50 / 50 | 150 | S | 125 | 1 1 1 1 1 1 1 | 1 1 1 | - / - | 1 | 2,5 / 0,4 | T1 à T7 | `arkaniaz:m79` |
| M320 Tactical * | Légendaire | 40 mm | 10 / 10 | 150 | S | 25 | 2 3 3 3 4 4 5 | 2 3 4 | - / - | 1 | 2,5 / 0,4 | T1 à T7 | `maxstuff:m320t` |
| M320 Grenade Launcher * | Légendaire | 40 mm | 55 / 55 | 150 | S | 138 | 1 1 1 1 1 1 1 | 1 1 1 | - / - | 1 | 2,5 / 0,4 | T1 à T7 | `tacz:m320` |
| RPG-7 * | Légendaire | roquette | 100 / 100 | 150 | S | 250 | 1 1 1 1 1 1 1 | 1 1 1 | - / - | 1 | 2,5 / 0,4 | T1 à T7 | `tacz:rpg7` |
