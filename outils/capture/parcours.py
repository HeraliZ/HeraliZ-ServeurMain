"""Première heure d'un joueur sur la nouvelle île (24/12) : écrit les scripts ci_vie_*.json, ci_vitres_labo.json et ci_pvp_ile.json du vrai jeu automatique.

    python outils/capture/parcours.py

Un joueur neuf, en survie, sans aucun droit, avec les protections et le lot de commandes de la vraie bascule (options « lot » et « spawn » de
outils/jeu_essai.py). La console du serveur ne sert qu'à le déplacer d'un lieu à l'autre et à lui donner ce qu'il aurait trouvé ; tout le reste (clics, touches,
commandes) est fait par lui. Les places sont celles des bâtiments (qui ne bougent pas d'une île à l'autre) ; ce qu'il vise est cherché en jeu (« viser_bloc »).
Le journal dit tout en toutes lettres : lignes « etat », « contenu », « bandeau< », « barre< », « chat< », « dialogue< », « radio< », « suivi< »."""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent / "scripts"
CARTE = "execute in minecraft:overworld run "
SPAWN = "execute in heralisz:spawn run "
VERT, BLEU, ROUGE = ("heralisz_bunker:keycard_" + c for c in ("green", "blue", "red"))


def a(n):
    return {"attendre": n}


def c(t):
    return {"console": t}


def photo(n):
    return {"capture": n}


def appui(k, n=2):
    return {"appui": k, "ticks": n}


CLIC, TIR = appui("key.use"), appui("key.tacz.shoot.desc")
FERMER = [{"fermer": True}, a(15)]


def aller(x, y, z, lacet=0, tangage=0, attente=60, monde=CARTE):
    return [c("%stp @j %s %s %s %s %s" % (monde, x, y, z, lacet, tangage)), a(attente), {"regard": [lacet, tangage]}, a(6)]


def debut(difficulte_douce=True, spawn=False):
    """Après l'inscription et le personnage (PREAMBULE de jeu_essai.py) : cinématique passée avec Espace, comme un joueur pressé."""
    l = [a(60)] + FERMER
    if spawn:
        l += [a(60), {"maintenir": "key.jump", "ticks": 60}, a(80)]
    l += [c("cycle heure 12:00"), c("weather clear 100000")]
    if difficulte_douce:
        l += [c("effect give @j minecraft:resistance 3600 4 true")]
    return l


def arme(case, gid, balles, mode="AUTO"):
    return c('item replace entity @j hotbar.%d with tacz:modern_kinetic_gun{GunId:"%s",GunCurrentAmmoCount:%d,GunFireMode:"%s",HasBulletInBarrel:%db}'
             % (case, gid, balles, mode, 1 if balles else 0))


def main_vide(case=8):
    return [{"case": case}, a(8)]


def ecrire(nom, aide, options, etapes, depart=120):
    o = dict({"carte": "carte-ile", "lot": "ile_24dec", "vue": 6, "largeur": 1280}, **options)
    texte = ["{", '  "_aide": %s,' % json.dumps(aide, ensure_ascii=False), '  "options": %s,' % json.dumps(o, ensure_ascii=False), '  "depart": %d,' % depart, '  "etapes": [']
    texte += ["    " + json.dumps(e, ensure_ascii=False) + ("," if i < len(etapes) - 1 else "") for i, e in enumerate(etapes)] + ["  ]", "}"]
    (ICI / (nom + ".json")).write_text("\n".join(texte) + "\n", encoding="utf-8", newline="\n")
    print("%s : %d étapes, %d s d'attentes" % (nom, len(etapes), sum(e.get("attendre", 0) for e in etapes) / 20))


# ------------------------------------------------------------------------------------------------ 1. arrivée et spawn
def pnj(nom, x, z, reponses, photo_nom):
    """Aller voir un PNJ, clic droit, une réponse après l'autre ; ce qu'il dit est dans le journal."""
    l = aller(x, 265, z - 2.4, 0, 8, 30, SPAWN) + [{"viser_entite": "heraliz_quetes:pnj", "nom": nom, "rayon": 5}, a(4), CLIC, {"attendre_ecran": "EcranDialogue", "max": 60}, a(50), photo(photo_nom)]
    for r in reponses:
        l += [{"repondre": r}, a(50)]
    return l


def spawn_1():
    l = [a(40), {"commande": "register @mdp @mdp"}, {"attendre_ecran": "CharacterCreatorScreen", "max": 600}, a(40), photo("v00_personnage"), {"widgets": True},
         {"touche_ecran": 257}, a(100), photo("v01_cinematique_a"), a(200), photo("v02_cinematique_b"), a(300), photo("v03_cinematique_c"), a(300),
         photo("v04_cinematique_d"), a(420), photo("v05_reveil"), {"etat": "au réveil"}, {"entites": "au réveil", "rayon": 40}, a(60), photo("v06_suivi_guide")]
    # le joueur tape ce qui lui passe par la tête : aucune de ces commandes ne doit marcher, et chacune doit répondre
    for t in ("gamemode creative", "give @s minecraft:diamond", "op HzCapture", "tp 0 100 0", "eco donner HzCapture 1000", "heraliz givekey HzCapture vote 5", "plugins", "help", "rg list"):
        l += [{"commande": t}, a(12)]
    l += [{"commande": "money"}, a(30), photo("v07_argent")]
    # le Guide, sa visite, puis Varga
    l += pnj("guide", -60.5, 9.5, [], "v10_guide") + [{"repondre": "visiter"}, a(200), photo("v11_visite_1"), a(240), photo("v12_visite_2"), CLIC_SAUT(), a(80),
         photo("v13_visite_3"), CLIC_SAUT(), a(60), photo("v14_visite_4")]
    for _ in range(11):
        l += [CLIC_SAUT(), a(30)]
    l += [a(60), photo("v15_visite_finie"), {"fermer": True}, a(20)]
    l += pnj("varga", -54.5, 9.5, ["première mission"], "v16_varga") + [photo("v17_varga_mission"), {"repondre": "accepte"}, a(40), {"fermer": True}, a(40), photo("v18_suivi_mission"),
         {"touche": "key.heraliz_quetes.journal"}, a(50), photo("v19_journal")] + FERMER
    l += pnj("varga", -54.5, 9.5, ["faire ma base"], "v20_varga_base") + [a(60), photo("v21_faire_base"), {"widgets": True}] + FERMER
    # les marchands, un par un : ce qu'ils disent, ce qu'ils vendent, à quel prix
    l += [c("eco donner @j 5000"), a(20)]
    for n, x in (("mila", -84.5), ("batisseur", -78.5), ("jacqueline", -72.5), ("doyen", -66.5), ("jack", -60.5), ("contremaitre", -48.5), ("passeur", -42.5)):
        l += pnj("", x, 20.5, ["ce que tu vends"], "v3_%s_dialogue" % n) + [a(30), photo("v3_%s_etal" % n), {"widgets": True}] + FERMER
    l += pnj("", -54.5, 20.5, ["hôtel des ventes"], "v3_commissaire_dialogue") + [a(40), photo("v3_commissaire_hdv")] + FERMER
    l += pnj("", -36.5, 20.5, ["recycler"], "v3_recycleur_dialogue") + [a(30), photo("v3_recycleur_ecran")] + FERMER
    # achats : une boisson au Doyen ou un bandage à Jacqueline (le premier article de l'étal), puis vendre à Mila
    l += pnj("", -72.5, 20.5, ["ce que tu vends"], "v40_achat_soin") + [{"clic": [520, 420]}, a(20), photo("v41_achat_quantite"), {"widgets": True}, {"bouton": "confirmer"}, a(30),
         photo("v42_achat_fait")] + FERMER + [{"etat": "après l'achat"}]
    l += [c("bourse donner @j 250"), c("give @j heraliz_composants:ferraille 6"), a(20)] + pnj("", -84.5, 20.5, ["vendre"], "v43_mila") + [a(30), photo("v44_mila_vendre"),
         {"widgets": True}, {"bouton": "tout"}, a(40), photo("v45_mila_vendu")] + FERMER + [{"etat": "après la vente à Mila"}]
    # caisses : sans clé, puis une clé de vote
    l += aller(-65.5, 265, -5.2, 180, 15, 30, SPAWN) + [{"viser_bloc": "heralizcrates:", "rayon": 5}, a(4), CLIC, a(50), photo("v50_caisse_sans_cle"), {"widgets": True}] + FERMER
    l += [c("heraliz givekey @j vote 1"), a(30), {"viser_bloc": "heralizcrates:", "rayon": 5}, a(4), CLIC, {"attendre_ecran": "CaseOpenScreen", "max": 80}, a(20), photo("v51_caisse_vote"),
         {"widgets": True}, {"bouton": "ouvrir"}, a(60), photo("v52_roue"), a(200), photo("v53_lot")] + FERMER + [{"etat": "après la caisse"}]
    # casino, table d'armurier
    l += aller(-42.5, 265, -5.4, 180, 12, 30, SPAWN) + [{"viser_bloc": "heralizcasino:", "rayon": 5}, a(4), CLIC, a(50), photo("v54_distributeur"), {"widgets": True}] + FERMER
    l += aller(-36.5, 265, -5.0, 180, 8, 30, SPAWN) + [{"viser_bloc": "heralizcasino:", "rayon": 6}, a(4), CLIC, a(60), photo("v55_machine"), {"widgets": True}] + FERMER
    l += aller(-48.5, 265, -5.4, 180, 20, 30, SPAWN) + [{"viser_bloc": "tacz:gun_smith_table", "rayon": 5}, a(4), CLIC, a(70), photo("v56_table_armurier")] + FERMER
    # les écrans d'un joueur neuf
    for t in ("kit", "boutique", "journalieres", "warp", "event", "saison", "extractions", "profil", "clan", "hdv", "discord", "emote", "home", "rtp"):
        l += [{"commande": t}, a(60), photo("v6_" + t)] + FERMER
    # la borne : bouger annule, ne pas bouger emmène sur l'île
    l += aller(-60.5, 265, -5.6, 180, 20, 30, SPAWN) + [{"viser_bloc": "heralisz_utils:borne_depart", "rayon": 5}, a(4), CLIC, a(30), photo("v70_borne"), {"maintenir": "key.back", "ticks": 14}, a(40),
         photo("v71_borne_annulee")]
    l += aller(-60.5, 265, -5.6, 180, 20, 220, SPAWN) + [{"viser_bloc": "heralisz_utils:borne_depart", "rayon": 5}, a(4), CLIC, a(260), photo("v72_arrivee"), {"etat": "arrivé sur l'île"},
         {"entites": "à l'arrivée", "rayon": 60}, a(100), photo("v73_arrivee_5s"), appui("key.heraliz_carte.ouvrir"), a(60), photo("v74_carte")] + FERMER
    l += [{"commande": "spawn"}, a(20), photo("v75_spawn_refuse"), {"commande": "warp bellerive"}, a(20), {"commande": "tpa HzCapture"}, a(20), {"commande": "home"}, a(20), {"commande": "rtp"}, a(20), {"etat": "fin"}]
    ecrire("ci_vie_1_spawn", "Première heure (1) : un compte neuf s'inscrit, voit la cinématique, parle au Guide, à Varga, à chaque marchand, ouvre une caisse, essaie le casino et part par la borne.",
           {"spawn": True, "connexion": False}, l, 1)


def CLIC_SAUT():
    return appui("key.jump", 3)


# ------------------------------------------------------------------------------------------------ 2. fouille, faim, soins, zombie, recycleur
MEUBLES = [  # nom, place devant (bâtiments de Bellerive, Val-Dorée et aérodrome)
    ("caisse_outils", -323.5, 69, 1514.5, -90, 6), ("sacs_poubelle", -308.5, 69, 1510.5, 0, 31), ("cartons_archives", -323.5, 70, 1526.5, 0, 31), ("refrigerateur", -322.5, 75, 1530.5, -90, 31),
    ("cartons_eventres", -314.5, 76, 1495.5, 0, 31), ("table_chevet", -326.5, 83, 1522.5, 180, 31), ("malle", -324.5, 87, 1529.5, 180, 31), ("sac_a_dos_militaire", -336.5, 71, 1548.5, -90, 65),
    ("conserves_village", -197.5, 79, 536.5, -90, 31), ("commode_village", -198.5, 88, 531.5, 0, 31), ("etagere_militaire", 78.5, 76, -912.5, -90, 31), ("aide_humanitaire", 54.5, 76, -911.5, -90, 31)]


def fouille_2():
    l = debut() + [c("clear @j"), c("gamemode survival @j"), {"etat": "avant"}]
    loin = None
    for i, (n, x, y, z, la, ta) in enumerate(MEUBLES):
        ici = (round(x / 90), round(z / 90))
        l += aller(x, y, z, la, ta, 40 if ici == loin else 260)
        loin = ici
        l += [{"viser_bloc": "heraliz_loot:", "rayon": 4}, a(6), photo("f%02d_%s" % (i, n)), CLIC, a(120), photo("f%02d_%s_ouvert" % (i, n)), {"contenu": n}, {"prendre": 3}, a(10)] + FERMER
    l += [{"etat": "après la fouille"}, appui("key.inventory"), a(40), photo("f20_inventaire")] + FERMER
    # une porte de maison
    l += aller(-196.5, 84, 536.5, -90, 31, 260) + [{"viser_bloc": "porte.*open=false|_door.*open=false", "rayon": 4}, a(4), CLIC, a(20), {"viser_bloc": "porte|_door", "rayon": 4}, photo("f21_porte")]
    # armé : pistolet trouvé vide, des balles, on recharge, on tire
    l += [c("clear @j"), arme(0, "tacz:glock_17", 0, "SEMI"), c('item replace entity @j inventory.0 with tacz:ammo{AmmoId:"tacz:9mm"} 40'), a(20), {"case": 0}, a(30), TIR, a(20), photo("f22_arme_vide"),
          appui("key.tacz.reload.desc"), a(80), photo("f23_rechargee"), {"etat": "rechargé"}, TIR, a(8), TIR, a(8), photo("f24_tir"), c("data get entity @j SelectedItem.tag.GunCurrentAmmoCount")]
    # faim, boisson, blessure, soin
    l += [c("effect clear @j"), c("effect give @j minecraft:hunger 14 200 true"), a(300), {"etat": "affamé"}, photo("f30_faim"),
          c("item replace entity @j hotbar.3 with geckolib:food_cola{FoodState:0}"), c("give @j geckolib:food_tuna{FoodState:0} 2"), a(10), {"case": 3}, a(20), appui("key.use", 80), a(110), {"etat": "après la boisson"},
          c("damage @j 9"), a(20), photo("f31_blesse"), {"etat": "blessé"}, c('item replace entity @j hotbar.4 with heralisz_tactical:consumable{ConsumableId:"heralisz_heal:bandage"}'), a(10), {"case": 4}, a(20),
          appui("key.use", 140), a(160), photo("f32_soigne"), {"etat": "soigné"}]
    # zombie de face, au fusil trouvé
    l += [c("effect give @j minecraft:resistance 600 4 true"), arme(1, "tacz:ak47", 30), a(10), {"case": 1}, a(40)]
    l += aller(-698, 73, 838, 0, 0, 260) + [c("execute at @j run summon heralisz_utils:zombie_survie ~ ~ ~9"), a(30), {"entites": "zombie arrivé", "rayon": 30}, {"viser_entite": "heralisz_utils:zombie", "rayon": 25}, a(2),
          photo("f40_zombie"), appui("key.tacz.shoot.desc", 12), a(14), {"viser_entite": "heralisz_utils:zombie", "rayon": 25}, appui("key.tacz.shoot.desc", 14), a(16),
          {"viser_entite": "heralisz_utils:zombie", "rayon": 25}, appui("key.tacz.shoot.desc", 14), a(40), photo("f41_zombie_mort"), {"entites": "après les tirs", "rayon": 30}, {"etat": "après le zombie"}]
    # recycleur de la carte (Bellerive)
    l += [c("clear @j"), c("item replace entity @j hotbar.2 with heraliz_composants:ferraille 5"), arme(0, "tacz:m1911", 0, "SEMI")]
    l += aller(-600.5, 65, 1532.5, 90, 31, 260) + main_vide() + [{"viser_bloc": "heraliz_quetes:recycleur_carte", "rayon": 5}, a(4), photo("f50_recycleur"), CLIC, {"attendre_ecran": "EcranRecycleur", "max": 80},
          a(20), photo("f51_recycleur_ouvert"), {"prendre": 2, "poser": True}, a(20), photo("f52_recycleur_rempli"), {"widgets": True}, a(400), photo("f53_recycle"), {"contenu": "recycleur"}, {"prendre": 9}, a(10)] + FERMER
    l += [{"etat": "après le recycleur"}, c("bourse donner @j 120"), a(20), {"etat": "avec une bourse"}, photo("f54_bourse")]
    ecrire("ci_vie_2_fouille", "Première heure (2) : douze meubles et conteneurs fouillés en ville, au village et à l'aérodrome, porte, arme trouvée vide puis rechargée, faim, soin, zombie, recycleur de la carte.",
           {"difficulte": "easy"}, l)


# ------------------------------------------------------------------------------------------------ 3. salles à carte et bunkers
SALLES = [  # nom, bonne carte, mauvaise, place devant le lecteur, place devant la porte et sens pour entrer, intérieur (x0 y0 z0 x1 y1 z1), porte
    ("bellerive_verte", VERT, BLEU, (-287.5, 66, 1345.5, -90, 7), (-288.0, 66, 1347.0, -90), (-285, 66, 1344, -281, 69, 1353), (-286, 66, 1347)),
    ("vertigny_bleue", BLEU, VERT, (417.5, 64, 324.5, 180, 3), (419.5, 64, 324.0, 180), (412, 64, 305, 426, 67, 319), (419, 64, 321)),
    ("aerodrome_rouge", ROUGE, BLEU, (186.5, 76, -872.5, 0, 3), (183.5, 76, -872.6, 0), (178, 76, -869, 189, 82, -862), (183, 75, -870)),
]
BUNKERS = [
    ("bois", "heralisz_bunker:keycard_bunker_bois", "heralisz_bunker:keycard_bunker_pic", (-318.5, 97, 182.5, -90, 3), (-318.5, 97, 179.8, -90), (-316, 97, 179), (-312.5, 97, 182.5, 90, 3)),
    ("pic", "heralisz_bunker:keycard_bunker_pic", ROUGE, (306.5, 132, -582.5, -90, 3), (306.5, 132, -585.2, -90), (309, 132, -586), (312.5, 132, -582.5, 90, 3)),
]


def lecteur(place, photo_nom, objet=None, attente=30):
    """La carte (ou la main vide) sur le lecteur, clic droit ; le lecteur est cherché en jeu."""
    l = aller(*place, attente=30)
    l += [c("item replace entity @j hotbar.0 with %s" % (objet or "minecraft:air")), a(10), {"case": 0}, a(8), {"viser_bloc": "heralisz_bunker:card_reader", "rayon": 5}, a(4), CLIC, a(attente)]
    return l + ([photo(photo_nom)] if photo_nom else [])


def salles_3():
    l = debut() + [c("clear @j"), c("gamemode survival @j"), c("salle liste")]
    for nom, bonne, mauvaise, devant, entree, zone, porte in SALLES:
        l += aller(*devant, attente=280) + [photo("s_%s_0_lecteur" % nom), {"lire": list(porte)}]
        l += lecteur(devant, "s_%s_1_main_vide" % nom) + lecteur(devant, "s_%s_2_mauvaise" % nom, mauvaise) + [{"lire": list(porte)}]
        l += lecteur(devant, "s_%s_3_bonne" % nom, bonne, 60) + [{"lire": list(porte)}, {"etat": nom + ", carte passée"}]
        l += aller(entree[0], entree[1], entree[2], entree[3], 0, 20) + [{"maintenir": "key.forward", "ticks": 26}, a(34), {"position": nom + " entré ?"}, photo("s_%s_4_dedans" % nom)]
        l += [{"viser_bloc": "heraliz_loot:", "rayon": 6}, a(4), CLIC, a(120), photo("s_%s_5_loot" % nom), {"contenu": nom}, {"prendre": 2}, a(10)] + FERMER
        l += [{"entites": nom, "rayon": 12}, a(500), {"lire": list(porte)}, photo("s_%s_6_plus_tard" % nom), {"position": nom + " plus tard"}]
    for nom, bonne, mauvaise, devant, entree, porte, sortie in BUNKERS:
        l += aller(*devant, attente=280) + [photo("b_%s_0_porte" % nom), {"lire": list(porte)}]
        l += lecteur(devant, "b_%s_1_mauvaise" % nom, mauvaise) + [{"lire": list(porte)}] + lecteur(devant, "b_%s_2_bonne" % nom, bonne, 120) + [{"lire": list(porte)}, {"etat": "bunker " + nom}]
        l += aller(entree[0], entree[1], entree[2], entree[3], 0, 10) + [photo("b_%s_3_ouverte" % nom), {"maintenir": "key.forward", "ticks": 40}, a(50), {"position": "bunker " + nom + " entré ?"},
             photo("b_%s_4_dedans" % nom), a(700), {"lire": list(porte)}, photo("b_%s_5_refermee" % nom)]
        l += lecteur(sortie, "b_%s_6_ressortir" % nom, None, 120) + [{"lire": list(porte)}]
    ecrire("ci_vie_3_salles", "Première heure (3) : salles à carte verte, bleue et rouge, puis les deux bunkers : main vide, mauvaise carte, bonne carte, entrer à pied, fouiller, ressortir.", {}, l)


# ------------------------------------------------------------------------------------------------ 7. verre du labo sous-marin
LABO = [1788, 20, 1682, 1892, 40, 1770]
FAMILLES = [  # arme, balles, mode, appuis (ticks)
    ("glock_17", 17, "SEMI", (3, 3, 3, 3, 3)), ("uzi", 20, "AUTO", (30,)), ("ak47", 30, "AUTO", (30,)), ("m870", 5, "SEMI", (3, 3, 3)), ("aiawp", 5, "SEMI", (3, 3)), ("m95", 5, "SEMI", (3, 3)),
    ("m249", 75, "AUTO", (40,)), ("minigun", 200, "AUTO", (40,)), ("m320", 1, "SEMI", (3,)), ("rpg7", 1, "SEMI", (3,))]
VITRES = [  # où, place du tireur, ce qu'il vise
    ("couloir_ouest", (1803.5, 29, 1720.5), "heraliz_decors:verriere"), ("tunnel_effondre", (1853.5, 29, 1698.5), "heraliz_decors:verriere"), ("fosse_hublots", (1869.5, 28, 1726.5), "heraliz_decors:hublot")]


def vitres_7():
    l = debut() + [c("clear @j"), c("gamemode survival @j"), c("effect give @j minecraft:resistance 3600 255 true"), c("effect give @j minecraft:water_breathing 3600 0 true")]
    l += aller(1837.5, 29, 1726.5, 0, 0, 300) + [photo("w00_labo"), {"releve": "labo", "zone": LABO}, c("execute in minecraft:overworld run vitres pourquoi")]
    for ou, (x, y, z), quoi in VITRES:
        l += aller(x, y, z, 0, 0, 120) + [{"viser_bloc": quoi, "rayon": 7}, a(4), photo("w_%s_avant" % ou), {"vise": ou}]
        for g, n, mode, coups in FAMILLES:
            l += [arme(0, "tacz:" + g, n, mode), a(6), {"case": 0}, a(30), {"viser_bloc": quoi, "rayon": 7}, a(4)]
            for t in coups:
                l += [appui("key.tacz.shoot.desc", t), a(t + 9)]
            l += [a(16)]
        l += [photo("w_%s_apres_tirs" % ou), {"releve": "labo", "zone": LABO, "garder": True}]
        # grenades, molotov, puis main nue et couteau
        for t in ("m67", "rgn", "molotov"):
            l += [c('item replace entity @j hotbar.0 with heralisz_tactical:throwable{ThrowableId:"heralisz_grenade:%s"} 2' % t), a(8), {"case": 0}, a(16), {"viser_bloc": quoi, "rayon": 7}, a(3),
                  appui("key.use", 24), a(130)]
        l += [c("item replace entity @j hotbar.0 with crac:c4 2"), a(8), {"viser_bloc": quoi, "rayon": 5}, a(3), CLIC, a(260), photo("w_%s_c4" % ou)]
        l += main_vide() + [{"viser_bloc": quoi, "rayon": 5}, a(3), appui("key.attack", 60), a(70), {"releve": "labo", "zone": LABO, "garder": True}, photo("w_%s_apres" % ou)]
    # frappe aérienne juste au-dessus, puis explosion de Minecraft de force 6 au contact (tout ce que fait un autre mod passe par là)
    l += aller(1803.5, 29, 1720.5, 0, 0, 80) + [c("execute as @j in minecraft:overworld run airstrike call bombing 1837 66 1726"), a(400), {"releve": "labo", "zone": LABO, "garder": True}]
    for x, y, z in ((1801, 30, 1720), (1854, 31, 1698), (1870, 29, 1726)):
        l += [c("execute in minecraft:overworld run summon minecraft:tnt %d %d %d {Fuse:1}" % (x, y, z)), a(40)]
        l += [c("execute in minecraft:overworld run summon minecraft:creeper %d %d %d {Fuse:1,ignited:1b,ExplosionRadius:6b}" % (x, y, z)), a(60)]
    l += [{"releve": "labo", "zone": LABO, "garder": True}, photo("w80_apres_explosions")]
    # portes au bord de l'eau (module inondé), puis un corps au bord des flaques : l'eau ne doit pas se mettre à couler
    for (x, y, z, la) in ((1854.6, 29, 1698.5, -90), (1877.6, 29, 1756.5, -90)):
        l += aller(x, y, z, la, 20, 60) + main_vide() + [photo("w9_flaques_%d_avant" % x), {"viser_bloc": "porte_", "rayon": 4}, a(4), CLIC, a(120), photo("w9_flaques_%d_porte" % x), {"viser_bloc": "porte_", "rayon": 4},
             a(4), CLIC, a(40), {"releve": "labo", "zone": LABO, "garder": True}]
    l += [c("execute in minecraft:overworld run setblock 1855 29 1698 heraliz_decors:gravats"), a(20), c("execute in minecraft:overworld run setblock 1855 29 1698 minecraft:air"), a(200),
          c("execute in minecraft:overworld run setblock 1876 29 1756 heraliz_decors:gravats"), a(20), c("execute in minecraft:overworld run setblock 1876 29 1756 minecraft:air"), a(200)]
    l += aller(1852.5, 29, 1698.5, -90, 20, 60) + [photo("w95_flaques_apres_bloc_pose"), {"releve": "labo", "zone": LABO, "garder": True}]
    ecrire("ci_vitres_labo", "Verre sous l'eau du labo : toutes les familles d'armes, grenades, C4, frappe, explosions, main nue, portes au bord de l'eau et bloc changé près des flaques ; relevé bloc à bloc avant et après.",
           {"vue": 8, "difficulte": "easy"}, l)


if __name__ == "__main__":
    spawn_1()
    fouille_2()
    salles_3()
    vitres_7()
