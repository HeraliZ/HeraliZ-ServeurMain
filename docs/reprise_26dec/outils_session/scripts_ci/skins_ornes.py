"""Skins avec cinq autocollants et un StatTrack : des deux côtés sur un mur, puis en main, au repos et en tir."""
import json, re
from pathlib import Path
R = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts")
src = next(e["console"] for e in json.load(open(R / "ci_fps_autocollants.json"))["etapes"] if "Stickers" in e.get("console", ""))
tag = src[src.index("{GunId"):]                       # {GunId:"tacz:m4a1",...,HeraliszDecor:{...},HeraliszKills:1337}
def arme(skin, balles=30, mode="SEMI"):
    t = tag.replace("GunCurrentAmmoCount:30", "GunCurrentAmmoCount:%d" % balles).replace('GunFireMode:"AUTO"', 'GunFireMode:"%s"' % mode)
    return t[:-1] + ',HeraliszCamo:"%s"}' % skin
E = [{"console": c} for c in ("difficulty peaceful", "gamerule doDaylightCycle false", "gamerule doMobSpawning false", "time set 5000", "weather clear", "gamemode survival @j", "effect give @j minecraft:resistance infinite 4 true", "clear @j")]
E += [{"console": "execute in minecraft:overworld run tp @j 160 -60 200 0 0"}, {"attendre": 60}, {"console": "execute in minecraft:overworld run tp @j 160 -60 200 0 0"}, {"attendre": 40}, {"cacher_hud": True}]
L = [["gold", "phenix", "dark_matter"], ["black_ice", "pull_noel", "liquid_chrome"], ["seraphin", "singularity", "sakura"]]
for k, groupe in enumerate(L):
    for i, s in enumerate(groupe):
        for y, tour in ((-56.35, 180), (-58.75, 0)):
            E.append({"console": 'execute in minecraft:overworld run summon minecraft:item_display %.2f %.2f 205.40 {Rotation:[%df,0f],item_display:"fixed",brightness:{block:15,sky:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.9f,1.9f,1.9f]},item:{id:"tacz:modern_kinetic_gun",Count:1b,tag:%s}}' % (164.4 - 4.4 * i, y, tour, arme(s))})
    E += [{"attendre": 60}, {"capture": "o%d_%s" % (k, "_".join(groupe))}, {"console": "execute in minecraft:overworld positioned 160 -60 200 run kill @e[type=minecraft:item_display,distance=..30]"}, {"attendre": 10}]
E += [{"cacher_hud": False}]
for s in ("gold", "phenix", "sakura", "singularity"):
    E += [{"console": "item replace entity @j weapon.mainhand with tacz:modern_kinetic_gun" + arme(s)}, {"attendre": 50}, {"capture": "m_" + s}]
E += [{"fin": True}]
(R / "ci_skins_ornes.json").write_text(json.dumps({"_lisez_moi": ["Skins d'armes avec cinq autocollants et un StatTrack : les deux côtés de l'arme sur un mur, puis en main. Écrit par un programme de l'atelier du 24/12."],
    "options": {"monde": "plat", "vue": 6, "largeur": 1920}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(E), "étapes")
