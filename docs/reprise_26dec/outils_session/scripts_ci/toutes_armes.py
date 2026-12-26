"""ci_toutes_armes.json : chaque arme et couteau TaCZ de raretes.json, un par un, en main (petite fenêtre) : aucun ne doit avoir perdu modèle, image ou geste.
ci_toutes_lames.json : chaque lame à skin, soin, grenade, sac, armure retirée encore portée."""
import json
from pathlib import Path
R = Path("/home/user/HeraliZ-ServeurMain"); D = R / "outils/capture/scripts"
r = json.loads((R / "serveur/config/heraliz_loot/raretes.json").read_text(encoding="utf-8"))
t = json.loads((D / "ci_dix_tenues.json").read_text(encoding="utf-8")); debut = []
for e in t["etapes"]:
    if "persos" in e: break
    debut.append(e)
debut = [e for e in debut if "cacher_hud" not in e and "fov" not in e]
def ecrire(nom, texte, E): (D / nom).write_text(json.dumps({"_lisez_moi": [texte], "depart": t.get("depart", 120), "options": {"monde": "plat", "vue": 4, "taille": "854x480"}, "etapes": debut + [{"fermer": True}, {"cacher_hud": False}, {"attendre": 20}] + E + [{"fin": True}]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(nom, len(E), "étapes")
E = []
for i, g in enumerate(sorted(r["armes"])):
    E += [{"console": 'item replace entity @j hotbar.0 with tacz:modern_kinetic_gun{GunId:"%s",GunCurrentAmmoCount:5,GunFireMode:"SEMI",HasBulletInBarrel:1b}' % g}]
    if i == 0: E += [{"case": 0}]
    E += [{"attendre": 24}, {"capture": "g%03d_%s" % (i, g.replace(":", "__"))}]
ecrire("ci_toutes_armes.json", "Chaque arme et couteau TaCZ, un par un, en main (grand tri du 24/12) : aucun ne doit avoir perdu son modèle, son image ou son geste.", E)
print(len(r["armes"]), "armes")
# --- tous les objets, 36 par page, dans l'inventaire ; puis les sacs portés et les tenues retirées encore portées
O = list(r["objets"]) + list(r["soins"]); E = []
objets = [i for i in O] + ['tacz:attachment{AttachmentId:"%s"}' % a for a in r["accessoires"]] + ['tacz:ammo{AmmoId:"%s"}' % a for a in r["munitions"]]
for p in range(0, len(objets), 36):
    page = objets[p:p + 36]
    E += [{"console": "clear @j"}] + [{"console": "item replace entity @j container.%d with %s" % (k, o)} for k, o in enumerate(page)]
    E += [{"attendre": 12}, {"touche": "key.inventory"}, {"attendre": 16}, {"capture": "o%02d" % (p // 36)}, {"fermer": True}, {"attendre": 4}]
P = next(e["persos"] for e in t["etapes"] if "persos" in e and len(e["persos"]) >= 4)
E += [{"console": "clear @j"}, {"cacher_hud": True}, {"fov": 50}]
sacs = [i for i in r["objets"] if i.startswith("backpacked:")]
retirees = list(json.loads((R / "outils/donnees/objets_retires.json").read_text(encoding="utf-8"))["tenues"])
for p in range(0, len(retirees), 5): E += [{"persos": (P * 2)[:len(retirees[p:p + 5])], "tenues": retirees[p:p + 5], "ecart": 1.3, "distance": 5.6, "lacet": 20}, {"attendre": 20}, {"capture": "r%d_tenues_retirees" % (p // 5)}]
for k, s in enumerate(sacs[::7]): E += [{"persos": P[:3], "curios": {"back": s}, "ecart": 1.4, "distance": 4.6, "lacet": 200}, {"attendre": 20}, {"capture": "s%02d_%s" % (k, s.split(":")[1])}]
E += [{"persos": [], "distance": 5}, {"attendre": 5}]
(D / "ci_tous_objets.json").write_text(json.dumps({"_lisez_moi": ["Tous les objets de raretes.json dans l'inventaire (36 par image), les tenues retirées encore portées (allure du Citadin) et quelques sacs sur le dos (grand tri du 24/12)."],
    "depart": t.get("depart", 120), "options": {"monde": "plat", "vue": 4, "largeur": 1280}, "etapes": debut + [{"fermer": True}, {"console": "gamemode survival @j"}, {"console": "effect give @j minecraft:resistance infinite 4 true"}, {"attendre": 20}] + E + [{"fin": True}]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("ci_tous_objets.json", len(E), "étapes,", len(objets), "objets,", len(sacs), "sacs,", len(retirees), "tenues retirées")
