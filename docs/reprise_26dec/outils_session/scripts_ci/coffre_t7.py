"""Essai de l'écran du coffre T7 et de la caisse de largage."""
import json
from pathlib import Path
E=[{"attendre":60},{"fermer":True},{"attendre":20},{"console":"op @j"},{"console":"cycle heure 12:00"},{"console":"weather clear 100000"},{"attendre":30},
 {"console":"execute in minecraft:overworld run tp @j -411.5 71 1619.5 90 5"},{"attendre":200},{"commande":"gamemode survival"},{"commande":"effect give @s minecraft:resistance 900 10 true"},
 {"console":"give @j minecraft:bread 3"},{"console":"loot give @j loot minecraft:empty"},{"regard":[0,5]},{"attendre":40}]
def coffre(n):
    e=[{"attendre":90}]
    for k,(att,nom) in enumerate(((0,"a_ouverture"),(25,"b_trace"),(60,"c_revele"),(100,"d_suite"),(300,"e_suite"),(700,"g_tout"))):
        if att: e.append({"attendre":att})
        e.append({"capture":n+"_"+nom})
    return e+[{"fermer":True},{"attendre":20}]
E+=[{"commande":"heralizloot apparaitre mallette ~2 ~ ~ 600"},{"attendre":120},{"bloc":["~2","~","~"]}]+coffre("t7")
E+=[{"console":"execute as @j at @s run summon airstrike:supply_crate ~ ~ ~3 {Items:[{Slot:2b,id:\"heraliz_composants:canon_4\",Count:1b},{Slot:4b,id:\"minecraft:bread\",Count:5b},{Slot:12b,id:\"heraliz_composants:canon_2\",Count:2b},{Slot:22b,id:\"heraliz_recolte:hache_pioche\",Count:1b}]}"},{"attendre":100},{"regard":[0,20]},{"attendre":10},{"capture":"l0_caisse"},{"entite":"airstrike:supply_crate"}]+coffre("l7")
E+=[{"fin": True}]
p=Path("/home/user/HeraliZ-ServeurMain/outils/capture/scripts/ci_coffre_t7.json")
p.write_text(json.dumps({"_lisez_moi":["Écran du coffre T7 et de la caisse de largage : ouverture, carré tracé, révélation, tout identifié. Écrit par un programme de l'atelier du 24/12."],"options":{"largeur":1920},"depart":120,"etapes":E},ensure_ascii=False,indent=1)+"\n",encoding="utf-8"); print(len(E),"étapes")
