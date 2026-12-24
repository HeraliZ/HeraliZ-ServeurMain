"""Tous les skins d'armes dans le vrai jeu : une galerie (douze par photo, vues de côté), puis chacun en main, puis les phares sur d'autres armes."""
import json
from pathlib import Path
C = json.load(open("@ATELIER@/skins2/camos.json"))      # [id, numéro, rareté, nom]
R = ["COMMON", "UNCOMMON", "RARE", "EPIC", "LEGENDARY", "UNIQUE", "MYTHIC", "CHRISTMAS"]
rang = {r: k for k, r in enumerate(R)}
C = sorted(C, key=lambda c: (rang.get(c[2], 99), c[1]))
gun = lambda arme, camo, n=30: 'tacz:modern_kinetic_gun{GunId:"%s",GunCurrentAmmoCount:%d,GunFireMode:"SEMI",HasBulletInBarrel:1b,HeraliszCamo:"%s"}' % (arme, n, camo)
E = [{"console": c} for c in ("difficulty peaceful", "gamerule doDaylightCycle false", "time set 5000", "weather clear", "gamemode survival @j",
     "effect give @j minecraft:resistance infinite 4 true", "clear @j")]
E += [{"console": "execute in minecraft:overworld run tp @j 160 -60 200 0 0"}, {"attendre": 60}]
Y, Z, PAR = -60, 206, 12
ARMES = ["tacz:m4a1", "tacz:ak47", "tacz:aug", "tacz:hk416d"]
photos = [C[k:k + PAR] for k in range(0, len(C), PAR)]
for q, lot in enumerate(photos):
    x0 = 160 + 40 * q
    E += [{"console": "execute in minecraft:overworld run tp @j %d %d 200 0 0" % (x0, Y)}, {"attendre": 40},
          {"console": "execute in minecraft:overworld run fill %d %d %d %d %d %d minecraft:gray_concrete" % (x0 - 9, Y, Z, x0 + 9, Y + 8, Z)}]
    for k, (i, n, r, nom) in enumerate(lot):
        x, y = x0 + 4.5 - 3.0 * (k % 4), Y + 3.95 - 1.55 * (k // 4)
        t = "{Rotation:[180f,0f],item_display:\"fixed\",brightness:{block:15,sky:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.45f,1.45f,1.45f]},item:{id:\"tacz:modern_kinetic_gun\",Count:1b,tag:{GunId:\"%s\",GunCurrentAmmoCount:30,GunFireMode:\"SEMI\",HasBulletInBarrel:1b,HeraliszCamo:\"%s\"}}}" % (ARMES[k % 4], i)
        E.append({"console": "execute in minecraft:overworld run summon minecraft:item_display %.2f %.2f %.2f %s" % (x, y, Z - 0.6, t)})
    E += [{"cacher_hud": True}, {"attendre": 70}, {"capture": "g%d" % q}]
SACS = [("backpacked:backpack", c[0]) for c in C if c[0] in ("phenix", "abysses", "dragon", "singularity", "sakura", "pull_noel", "neon", "joyau_imperial", "chaines_enfer", "borealis", "gold", "patine")]
x0 = 160 + 40 * len(photos)
E += [{"console": "execute in minecraft:overworld run tp @j %d %d 200 0 0" % (x0, Y)}, {"attendre": 40}, {"console": "execute in minecraft:overworld run fill %d %d %d %d %d %d minecraft:gray_concrete" % (x0 - 9, Y, Z, x0 + 9, Y + 8, Z)}]
for k, (sac, i) in enumerate(SACS):
    t = "{Rotation:[%sf,0f],item_display:\"none\",brightness:{block:15,sky:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.7f,1.7f,1.7f]},item:{id:\"%s\",Count:1b,tag:{HeraliszCamo:\"%s\"}}}" % (0 if k < 6 else 180, sac, i)
    E.append({"console": "execute in minecraft:overworld run summon minecraft:item_display %.2f %.2f %.2f %s" % (x0 + 5.0 - 2.0 * (k % 6), Y + 3.0 - 2.0 * (k // 6), Z - 1.2, t)})
E += [{"cacher_hud": True}, {"attendre": 70}, {"capture": "sacs"}]
E += [{"cacher_hud": False}, {"console": "execute in minecraft:overworld run tp @j 160 -60 180 180 0"}, {"attendre": 30}]
for i, n, r, nom in C:
    E += [{"console": "item replace entity @j hotbar.0 with " + gun("tacz:m4a1", i)}, {"case": 0}, {"attendre": 44}, {"capture": "m_%02d_%s" % (C.index([i, n, r, nom]), i)}]
PHARES = [("tacz:ak47", "gold"), ("tacz:deagle", "dark_matter"), ("tacz:aiawp", "black_ice"), ("tacz:m870", "damascus"), ("tacz:glock_17", "singularity"), ("tacz:ak47", "seraphin"), ("tacz:aiawp", "phenix"), ("tacz:deagle", "abysses")]
for a, i in PHARES:
    if not any(c[0] == i for c in C): i = C[-1][0]
    E += [{"console": "item replace entity @j hotbar.0 with " + gun(a, i, 5)}, {"case": 0}, {"attendre": 50}, {"capture": "p_%s_%s" % (a.split(":")[1], i)}]
E += [{"attendre": 10}, {"fin": True}]
p = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts/ci_skins_tous.json")
p.write_text(json.dumps({"_lisez_moi": ["Tous les skins d'armes : galerie de côté (douze par photo), puis chacun en main sur la M4A1, puis quelques-uns sur d'autres armes. Écrit par un programme de l'atelier du 24/12."],
                         "ordre": [[c[0], c[3], c[2]] for c in C], "options": {"monde": "plat", "vue": 6, "largeur": 1920}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(C), "skins,", len(photos), "photos de galerie,", len(E), "étapes ; raretés :", sorted({c[2] for c in C})); print([c[0] for c in C])
