"""Skins dans le vrai jeu : personnages de dos (sac et arme avec le même skin), puis l'onglet Camo de l'atelier."""
import json
from pathlib import Path
P = "skin_tone=fair eye_shape=almond eye_color=blue eye_size=2 eye_spacing=2 eye_height=2 iris_size=2 brow_style=natural nose_style=medium mouth_style=neutral mouth_width=2 hair_style=short_messy hair_color=chestnut facial_hair=stubble shirt_style=henley shirt_color=olive pants_style=jeans pants_color=denim shoes_style=boots shoes_color=brown"
S = ["phenix", "dragon", "abysses", "singularity", "sakura", "pull_noel", "neon", "joyau_imperial", "chaines_enfer", "borealis", "gold", "patine"]
SACS = ["backpacked:backpack", "backpacked:backpack_hiking_black", "backpacked:backpack_sport_military_black"]
E = [{"console": c} for c in ("difficulty peaceful", "gamerule doDaylightCycle false", "gamerule doMobSpawning false", "time set 5000", "weather clear", "op @j", "gamemode survival @j", "clear @j")]
E += [{"console": "execute in minecraft:overworld run tp @j 160 -60 200 0 0"}, {"attendre": 60}, {"fermer": True}, {"cacher_hud": True}, {"fov": 45}]
for k, i in enumerate(S):
    arme = "tacz:modern_kinetic_gun{GunId:\"tacz:ak47\",GunCurrentAmmoCount:30,GunFireMode:\"SEMI\",HasBulletInBarrel:1b,HeraliszCamo:\"%s\"}" % i
    E += [{"persos": [P, P], "distance": 3.4, "ecart": 1.5, "lacet": 196, "objets": {"mainhand": arme}, "curios": {"back": "%s{HeraliszCamo:\"%s\"}" % (SACS[k % 2], i)}}, {"attendre": 34}, {"capture": "s%02d_%s" % (k, i)}]
E += [{"persos": []}, {"cacher_hud": False}, {"fov": 70}]
A = ["dragon", "phenix", "abysses", "singularity", "gold", "sakura", "dark_matter", "black_ice", "neon", "prisme", "guirlande", "borealis"]
E += [{"console": "item replace entity @j hotbar.0 with tacz:modern_kinetic_gun{GunId:\"tacz:m4a1\",GunCurrentAmmoCount:30,GunFireMode:\"SEMI\",HasBulletInBarrel:1b}"}, {"case": 0}]
E += [{"console": "camos ajouter @j " + i} for i in A]
E += [{"attendre": 40}, {"ecran": "com.tacz.guns.client.gui.GunRefitScreen"}, {"attendre": 50}, {"clic": [307, 111]}, {"attendre": 40}, {"capture": "a0_cartes"}]
for k, x in enumerate((153, 354, 555, 757, 958)):
    E += [{"clic": [x, 345]}, {"attendre": 45}, {"capture": "a%d_apercu" % (k + 1)}]
E += [{"fermer": True}, {"attendre": 20}, {"fin": True}]
p = Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts/ci_skins_sacs.json")
p.write_text(json.dumps({"_lisez_moi": ["Skins sur les sacs portés (douze skins, de dos, l'arme assortie), puis les cartes et l'aperçu de l'onglet Camo de l'atelier. Écrit par un programme de l'atelier du 24/12."],
                         "options": {"monde": "plat", "vue": 6, "largeur": 1920}, "depart": 120, "etapes": E}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(E), "étapes")
