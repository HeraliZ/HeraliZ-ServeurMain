"""Première heure d'un joueur sur la nouvelle île (24/12) : écrit les scripts ci_vie_*.json, ci_vitres_labo.json et ci_pvp_ile.json du vrai jeu automatique.

    python outils/capture/parcours.py

Un joueur neuf, en survie, sans aucun droit, avec les protections et le lot de commandes de la vraie bascule (option « lot » de
outils/jeu_essai.py ; spawn_essai.txt pour le spawn). La console du serveur ne sert qu'à le déplacer d'un lieu à l'autre et à lui donner ce qu'il aurait trouvé ; tout le reste (clics, touches,
commandes) est fait par lui. Les places sont celles des bâtiments (qui ne bougent pas d'une île à l'autre) ; ce qu'il vise est cherché en jeu (« viser_bloc »).
Le journal dit tout en toutes lettres : lignes « etat », « contenu », « bandeau< », « barre< », « chat< », « dialogue< », « radio< », « suivi< »."""
import json
import re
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


def batir_spawn():
    """Le spawn d'essai (spawn_essai.txt), le joueur en spectateur au-dessus le temps que tout soit chargé et posé."""
    t = (ICI.parent / "spawn_essai.txt").read_text(encoding="utf-8").splitlines()
    return [c("gamemode spectator @j"), c(SPAWN + "tp @j -60.5 285 2.5 0 90"), a(160)] + [c(x) for x in t if x.strip() and not x.startswith("#")] + [a(80), c("gamemode survival @j"), c(SPAWN + "tp @j -60.5 265 2.5 0 0"), a(30)]


def debut(difficulte_douce=True, spawn=False):
    """Après l'inscription et le personnage (PREAMBULE de jeu_essai.py)."""
    l = [a(60)] + FERMER
    if spawn:
        l += batir_spawn()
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
    for _ in range(3 if reponses else 0):
        l += [{"repondre": "continuer"}, a(40)]                    # les premières répliques n'ont qu'un « Continuer » ; ensuite les choix
    for r in reponses:
        l += [{"repondre": r}, a(50)]
    return l


def spawn_1():
    l = [a(40), {"commande": "register @mdp @mdp"}, {"attendre_ecran": "CharacterCreatorScreen", "max": 600}, a(40), photo("v00_personnage"), {"widgets": True}] + batir_spawn() + [photo("v00b_personnage"),
         {"touche_ecran": 257}, a(260), {"commande": "cinematique"}, a(100), photo("v01_cinematique_a"), a(200), photo("v02_cinematique_b"), a(300), photo("v03_cinematique_c"), a(300),
         photo("v04_cinematique_d"), {"maintenir": "key.jump", "ticks": 80}, a(220), photo("v05_reveil"), {"etat": "au réveil"}, {"entites": "au réveil", "rayon": 40}, a(60), photo("v06_suivi_guide")]
    # le joueur tape ce qui lui passe par la tête : aucune de ces commandes ne doit marcher, et chacune doit répondre
    for t in ("gamemode creative", "give @s minecraft:diamond", "op HzCapture", "tp 0 100 0", "eco donner HzCapture 1000", "heraliz givekey HzCapture vote 5", "plugins", "help", "rg list"):
        l += [{"commande": t}, a(12)]
    l += [{"commande": "money"}, a(30), photo("v07_argent")]
    # le Guide, sa visite, puis Varga
    l += pnj("", -60.5, 9.5, ["visiter"], "v10_guide") + [a(150), photo("v11_visite_1"), a(240), photo("v12_visite_2"), CLIC_SAUT(), a(80),
         photo("v13_visite_3"), CLIC_SAUT(), a(60), photo("v14_visite_4")]
    for _ in range(11):
        l += [CLIC_SAUT(), a(30)]
    l += [a(60), photo("v15_visite_finie"), {"fermer": True}, a(20)]
    l += pnj("", -54.5, 9.5, ["première mission"], "v16_varga") + [photo("v17_varga_mission"), {"repondre": "accepte"}, a(40), {"fermer": True}, a(40), photo("v18_suivi_mission"),
         {"touche": "key.heraliz_quetes.journal"}, a(50), photo("v19_journal")] + FERMER
    l += pnj("", -54.5, 9.5, ["infos sur les bases"], "v20_varga_base") + [a(60), photo("v21_faire_base"), {"widgets": True}] + FERMER
    # les marchands, un par un : ce qu'ils disent, ce qu'ils vendent, à quel prix
    l += [c("eco donner @j 5000"), a(20)]
    for n, x in (("mila", -84.5), ("batisseur", -78.5), ("jacqueline", -72.5), ("doyen", -66.5), ("jack", -60.5), ("contremaitre", -48.5), ("passeur", -42.5)):
        l += pnj("", x, 20.5, ["ce que tu vends"], "v3_%s_dialogue" % n) + [a(30), photo("v3_%s_etal" % n), {"widgets": True}] + FERMER
    l += pnj("", -54.5, 20.5, ["hôtel des ventes"], "v3_commissaire_dialogue") + [a(40), photo("v3_commissaire_hdv")] + FERMER
    l += pnj("", -36.5, 20.5, ["recycler"], "v3_recycleur_dialogue") + [a(30), photo("v3_recycleur_ecran")] + FERMER
    # achats : une boisson au Doyen ou un bandage à Jacqueline (le premier article de l'étal), puis vendre à Mila
    l += pnj("", -72.5, 20.5, ["ce que tu vends"], "v40_achat_soin") + [{"clic": [425, 470]}, a(20), photo("v41_achat_quantite"), {"widgets": True}, {"bouton": "confirmer"}, a(30),
         photo("v42_achat_fait")] + FERMER + [{"etat": "après l'achat"}]
    l += [c("bourse donner @j 250"), c("give @j heraliz_composants:ferraille 6"), a(20)] + pnj("", -84.5, 20.5, ["vendre"], "v43_mila") + [c("give @j heraliz_armory:ranger_head"), c("give @j heraliz_armory:gardien_vest"), a(20), photo("v44_mila_vendre"),
         {"bouton": "tout"}, a(30), photo("v44b_demande"), {"widgets": True}, {"bouton": "les garder"}, a(40), {"etat": "vendu sans les vêtements"},
         {"bouton": "tout"}, a(30), photo("v44c_demande_seule"), {"widgets": True}, {"bouton": "tout vendre"}, a(40), photo("v45_mila_vendu")] + FERMER + [{"etat": "après la vente à Mila"}]
    # caisses : sans clé, puis une clé de vote
    l += aller(-65.5, 265, -5.2, 180, 15, 30, SPAWN) + [{"viser_bloc": "heralizcrates:", "rayon": 5}, a(4), CLIC, a(50), photo("v50_caisse_sans_cle"), {"widgets": True}] + FERMER
    l += [c("heraliz givekey @j vote 1"), a(30), {"viser_bloc": "heralizcrates:", "rayon": 5}, a(4), CLIC, {"attendre_ecran": "CaseOpenScreen", "max": 80}, a(20), photo("v51_caisse_vote"),
         {"widgets": True}, {"clic": [960, 943]}, a(60), photo("v52_roue"), a(240), photo("v53_lot")] + FERMER + [{"etat": "après la caisse"}]
    # casino, table d'armurier
    l += [c("give @j heralizcasino:jeton_10 20"), a(10)]
    l += aller(-42.5, 265, -5.4, 180, 12, 30, SPAWN) + [{"viser_bloc": "heralizcasino:", "rayon": 5}, a(4), CLIC, a(50), photo("v54_distributeur"), {"widgets": True}] + FERMER
    l += aller(-36.5, 265, -5.0, 180, 8, 30, SPAWN) + [{"viser_bloc": "heralizcasino:", "rayon": 6}, a(4), CLIC, a(60), photo("v55_machine"), {"touche_ecran": 32}, a(200), photo("v55b_apres_un_tour"), {"etat": "après un tour de machine"}] + FERMER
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
           {"connexion": False}, l, 1)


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
    l += [arme(0, "tacz:ak47", 30), a(8), {"case": 0}, a(20), {"viser_bloc": "heraliz_quetes:recycleur_carte", "rayon": 5}, a(4), CLIC, {"attendre_ecran": "EcranRecycleur", "max": 60}, photo("f53b_arme_en_main")] + FERMER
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


def lecteur(place, photo_nom, objet=None, attente=30, nez=False):
    """La carte (ou la main vide) sur le lecteur, clic droit ; le lecteur est cherché en jeu."""
    x, y, z, lacet, tangage = place                                # la carte se passe à moins de deux blocs du lecteur : un pas de plus que « devant »
    pas = {-90: (1, 0), 90: (-1, 0), 0: (0, 1), 180: (0, -1)}[lacet]
    l = aller(x + pas[0] * (0 if nez else 1), y, z + pas[1] * (0 if nez else 1), lacet, tangage, attente=30)
    l += [c("item replace entity @j hotbar.0 with %s" % (objet or "minecraft:air")), a(10), {"case": 0}, a(8), {"viser_bloc": "heralisz_bunker:card_reader", "rayon": 5}, a(4), CLIC, a(attente)]
    return l + ([photo(photo_nom)] if photo_nom else [])


def salles_3():
    l = debut() + [c("clear @j"), c("gamemode survival @j"), c("salle liste")]
    for nom, bonne, mauvaise, devant, entree, zone, porte in SALLES:
        l += aller(*devant, attente=280) + [photo("s_%s_0_lecteur" % nom), {"lire": list(porte)}]
        nez = nom.startswith("bellerive")                            # place déjà au plus près
        l += lecteur(devant, "s_%s_1_main_vide" % nom, nez=nez) + lecteur(devant, "s_%s_2_mauvaise" % nom, mauvaise, 100, nez) + [{"lire": list(porte)}]
        l += lecteur(devant, "s_%s_3_bonne" % nom, bonne, 60, nez) + [{"lire": list(porte)}, {"etat": nom + ", carte passée"}]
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
    ("couloir_ouest", (1803.5, 29, 1738.5), "heraliz_decors:verriere"), ("tunnel_effondre", (1853.5, 29, 1698.5), "heraliz_decors:verriere"), ("fosse_hublots", (1869.5, 28, 1726.5), "heraliz_decors:hublot")]


def vitres_7():
    l = debut() + [c("clear @j"), c("gamemode survival @j"), c("effect give @j minecraft:water_breathing 3600 0 true")]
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
    l += aller(1803.5, 29, 1738.5, 0, 0, 80) + [c("execute as @j in minecraft:overworld run airstrike call bombing 1837 66 1726"), a(400), {"releve": "labo", "zone": LABO, "garder": True}]
    for x, y, z in ((1803, 30, 1738), (1854, 31, 1698), (1870, 29, 1726)):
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
    # témoin : une vraie source d'eau posée à sec dans le couloir coule-t-elle ici ? (dit si « 0 bloc d'eau entré » prouve quelque chose), puis retirée
    l += [c("execute in minecraft:overworld run setblock 1852 29 1698 minecraft:water"), a(200), photo("w96_temoin"), {"releve": "labo", "zone": LABO, "garder": True},
          c("execute in minecraft:overworld run fill 1852 29 1697 1855 30 1699 minecraft:air replace minecraft:water"), a(200), {"releve": "labo", "zone": LABO, "garder": True}]
    ecrire("ci_vitres_labo", "Verre sous l'eau du labo : toutes les familles d'armes, grenades, C4, frappe, explosions, main nue, portes au bord de l'eau et bloc changé près des flaques ; relevé bloc à bloc avant et après.",
           {"vue": 8, "difficulte": "easy"}, l)


# ------------------------------------------------------------------------------------------------ 4. récolte, clan, première base
CLAIRIERE = (-744.5, 79, 588.5)      # clairière plate à l'ouest de Valmont, permise par le masque de construction


def reprendre(nom, origine, debut_, fin):
    """Étapes d'un autre script, de l'étape qui contient « debut_ » à celle qui contient « fin » (comprise) ; ses places, comptées depuis « origine », le sont ici
    depuis la marque « f » (la première fondation, où qu'elle soit tombée sur ce terrain)."""
    et = json.loads((ICI / (nom + ".json")).read_text(encoding="utf-8"))["etapes"]
    t = [json.dumps(e, ensure_ascii=False) for e in et]
    i = next(k for k, x in enumerate(t) if debut_ in x)
    j = next(k for k, x in enumerate(t) if k > i and fin in x)
    ox, oy, oz = origine
    out = []
    for e in et[i:j + 1]:
        m = re.match(r"^execute in minecraft:overworld run tp @j (\S+) (\S+) (\S+) (\S+) (\S+)$", e.get("console", ""))
        if m:
            e = {"aller_marque": "f", "ecart": [round(float(m[1]) - ox, 3), round(float(m[2]) - oy, 3), round(float(m[3]) - oz, 3)], "regard": [float(m[4]), float(m[5])]}
        elif "viser" in e:
            e = {"viser_marque": "f", "ecart": [round(e["viser"][0] - ox, 3), round(e["viser"][1] - oy, 3), round(e["viser"][2] - oz, 3)]}
        out.append(e)
    return out


def base_4():
    l = debut() + [c("clear @j"), c("gamemode survival @j")]
    # un arbre, un rocher, un filon : avec l'outil du kit de départ
    l += aller(-740.5, 80, 575.6, 0, 20, 280) + [c("item replace entity @j hotbar.0 with heraliz_recolte:hache_pioche"), a(20), {"case": 0}, a(30), {"viser_bloc": "heraliz_decors:arbre_", "rayon": 4}, a(6), photo("r01_arbre")]
    for i in range(4):
        l += [{"viser_bloc": "heraliz_decors:arbre_", "rayon": 4}, appui("key.attack", 100), a(106), photo("r02_coups_%d" % (i + 1))]
    l += [a(80), photo("r03_arbre_tombe"), {"etat": "après l'arbre"}]
    for quoi in ("pierre", "metal"):
        l += aller(*CLAIRIERE, 0, 25, 60) + [c("execute in minecraft:overworld positioned -744.5 79 590.5 run recolte placer " + quoi), a(30), photo("r1_%s" % quoi)]
        for i in range(3):
            l += [{"viser_bloc": "heraliz_recolte:|arbre_rocher|rocher", "rayon": 4}, appui("key.attack", 100), a(106)]
        l += [a(40), photo("r1_%s_fini" % quoi), {"etat": "après " + quoi}, c("execute in minecraft:overworld positioned -744.5 79 590.5 run recolte retirer"), a(20)]
    # clan et base : les mêmes gestes que ci_base.json, dans la clairière de l'île (le départ exact, l'armoire, les murs, la porte, le coffre, l'entrée)
    l += [c("effect give @j minecraft:saturation 1800 4 true"), {"commande": "clan"}, a(60), photo("k00_sans_clan"), {"widgets": True}] + FERMER + [{"commande": "clan creer"},
         {"attendre_ecran": "ClanCreateScreen", "max": 100}, a(20), {"champ": 0, "valeur": "HZT"}, {"champ": 1, "valeur": "Essai Auto"}, a(10), {"bouton": "Fonder le clan"}, a(60), photo("k01_sans_argent"),
         {"widgets": True}] + FERMER
    l += [c("clan admin argent @j 20000"), c("difficulty peaceful")]
    l += aller(-744.5, 79, 585.5, 0, 0, 100) + [{"commande": "clan creer"}, {"attendre_ecran": "ClanCreateScreen", "max": 200}, a(20), {"champ": 0, "valeur": "HZT"}, {"champ": 1, "valeur": "Essai Auto"}, a(10),
         {"bouton": "Fonder le clan"}, a(80)] + FERMER + reprendre("ci_base", (0, 0, 0), "crac:building_plan", '"plan": "foundation"')
    l += [a(8), {"viser": [-744.5, 79.2, 588.5]}, a(16), {"pieces": "première fondation"}, photo("b10_apercu"), appui("key.attack"), a(30), {"marquer": "f", "bloc": "^crac:structure", "rayon": 8}, {"pieces": "fondation 1"}]
    suite = reprendre("ci_base", (-1067.5, 67, 1258.5), "run tp @j -1067.5 67.1 1256.7 0 0", '"porte refermee"')
    for e in suite:                                                 # la deuxième fondation se vise par le bord sud de la première
        if e.get("viser_marque") and e["ecart"][0] == -0.5 and e["ecart"][2] == 0.2:
            e["ecart"] = [0.0, e["ecart"][1], 1.3]
    l += suite
    l += [c("execute in minecraft:overworld positioned -744.5 79 580.5 run bots cible 2 immobile true 0"), a(100), photo("k90_base_et_inconnu"), {"commande": "clan"}, a(60), photo("k91_clan")] + FERMER
    l += [{"commande": "clan inviter HzBot001"}, a(30), {"etat": "base finie"}]
    # construire là où c'est interdit : en ville et sur une route, et casser un bloc de la carte
    l += [c("clear @j"), c("item replace entity @j hotbar.0 with crac:building_plan"), c("item replace entity @j hotbar.1 with crac:claim_block"), c("item replace entity @j hotbar.2 with heralisz_bunker:wooden_barricade"),
          c("item replace entity @j inventory.0 with heraliz_composants:brindilles 64")]
    l += aller(-698.5, 73, 838.5, 0, 35, 280) + [{"case": 0}, {"plan": "foundation", "rotation": 0}, a(30), {"pieces": "fondation en ville"}, photo("k95_ville_refus"), appui("key.attack"), a(40), {"pieces": "après le clic"},
         {"case": 1}, a(20), CLIC, a(40), photo("k96_armoire_ville"), {"case": 2}, a(20), CLIC, a(40), photo("k97_barricade_ville"), {"viser_bloc": "barricade", "rayon": 5}]
    l += main_vide() + [appui("key.attack", 60), a(66), {"etat": "fin"}]
    ecrire("ci_vie_4_base", "Première heure (4) : un arbre, un rocher, un filon ; clan sans argent puis avec ; première base dans une clairière de l'île ; refus de construire en ville.", {"banc": True}, l)


# ------------------------------------------------------------------------------------------------ 5. combat, mort, retour, déconnexions
def mort_5():
    x, y, z = CLAIRIERE
    affaires = [c("clear @j"), arme(0, "tacz:ak47", 30), c('item replace entity @j inventory.0 with tacz:ammo{AmmoId:"tacz:762x39"} 60'), c("item replace entity @j hotbar.1 with geckolib:food_tuna{FoodState:0} 3"),
                c("item replace entity @j hotbar.2 with heraliz_composants:ferraille 12"), c("bourse donner @j 150"), a(20)]
    coup = lambda n: c("damage @j %s minecraft:player_attack by HzBot001" % n)
    l = debut(False, True) + [c("gamemode survival @j"), {"etat": "au spawn"}, photo("m00_spawn"), c("time set noon")]
    l += aller(x, y, z, 0, 0, 280) + [c("execute in minecraft:overworld positioned %s %s %s run bots cible 2 immobile true 0" % (x, y, z + 8)), a(120)] + affaires
    l += [{"etat": "avant le combat"}, coup(4), a(20), photo("m01_en_combat"), {"etat": "en combat"}]
    for t in ("spawn", "home", "rtp", "warp", "tpa HzBot001", "suicide", "clan", "boutique", "hdv", "trade HzBot001"):
        l += [{"commande": t}, a(16)]
    l += [photo("m02_refus")] + FERMER + [a(340), {"etat": "combat fini"}, {"commande": "spawn"}, a(10)]
    # à terre, puis mort, puis retour
    l += [c("effect give @j minecraft:instant_health 1 4 true"), a(60)]
    l += [{"etat": "avant la mort"}, coup(200), a(20), photo("m10_a_terre"), {"etat": "à terre"}, TIR, a(10), {"commande": "spawn"}, a(10), {"maintenir": "key.forward", "ticks": 30}, a(40), photo("m11_rampe"),
          {"maintenir": "key.reanimation.give_up", "ticks": 80}, a(100), photo("m12_ecran_mort"), {"widgets": True}, a(30), photo("m13_ecran_mort_actif"), {"clic": [960, 730]}, a(200),
          photo("m14_reapparu"), {"etat": "après le clic sur Réapparaître au camp"}, {"reapparaitre": True}, a(100), {"etat": "réapparu"}, {"entites": "réapparu", "rayon": 40}]
    l += aller(x, y, z - 3, 0, 20, 300) + [{"entites": "retour au corps", "rayon": 20}, photo("m15_corps"), {"viser_entite": "heraliz_corps:", "rayon": 8}, a(4), CLIC, a(60), photo("m16_corps_ouvert"), {"contenu": "mon corps"},
         {"prendre": 40}, a(30), photo("m17_repris")] + FERMER + [{"etat": "affaires reprises"}]
    # partir sans combat puis revenir : rien de perdu
    l += [{"reconnecter": 60}, a(100), photo("m20_revenu"), {"commande": "login @mdp"}, a(60), {"etat": "revenu, sans combat"}]
    # partir en plein combat : mort, corps laissé, affaires dedans
    l += aller(x, y, z, 0, 0, 100) + affaires + [coup(4), a(20), {"etat": "en combat, va partir"}, {"reconnecter": 100}, a(100), photo("m21_revenu_mort"), {"commande": "login @mdp"}, a(60), {"widgets": True},
         {"etat": "revenu après une fuite en combat"}, {"reapparaitre": True}, a(160), photo("m22_apres_fuite"), {"etat": "réapparu après la fuite"}]
    l += aller(x, y, z - 3, 0, 20, 300) + [{"entites": "corps après la fuite", "rayon": 20}, {"viser_entite": "heraliz_corps:", "rayon": 8}, a(4), CLIC, a(60), photo("m23_corps_fuite"), {"contenu": "corps après la fuite"}] + FERMER
    # relevé par un allié (console : un bot ne sait pas réanimer), puis coup de grâce
    l += [coup(200), a(60), c("reanimation revive @j"), a(60), photo("m30_releve"), {"etat": "relevé"}]
    ecrire("ci_vie_5_mort", "Première heure (5) : combat et commandes refusées, à terre, mort, réapparition au spawn, retour à son corps, déconnexion sans combat puis en combat.", {"banc": True}, l)


# ------------------------------------------------------------------------------------------------ 6. route, train, largage, extraction, vente
def route_6():
    l = debut(True, True) + [c("gamemode survival @j"), c("event lancer largage avec_points"), a(20), {"commande": "event"}, a(20), photo("t00_annonce_largage")]
    # une voiture trouvée au bord de la route de Clairval (posée par le staff : l'apparition toute seule demande des minutes)
    l += [c("gamemode spectator @j")] + aller(232.25, 76.1, 502.29, 7, 20, 260) + [c("gamemode creative @j"), a(30), c("clear @j"), c("vehicules donner @j fourgon"), a(20), {"case": 0}, {"regard": [7.0, 30]}, a(8),
         c("rg flag __global__ -w dayz_map passthrough allow"), a(6), {"bloc": [231, 75, 506]}, a(40), c("rg flag __global__ -w dayz_map passthrough deny"), c("clear @j"), c("gamemode survival @j"), a(20),
         {"entites": "voiture posée", "rayon": 20}, {"plein": 50}, a(20), {"monter": "fourgon", "cote": "gauche"}, a(30), photo("t10_au_volant"), {"position": "au volant"}, {"maintenir": "key.forward", "ticks": 60}, a(70),
         {"position": "après 3 s"}, photo("t11_roule"), {"maintenir": "key.back", "ticks": 30}, a(80), {"descendre": True}, a(30), {"position": "descendu"}, photo("t12_descendu")]
    # le train à la gare de Clairval : il arrive, on monte à pied, il part
    l += aller(94.5, 77, 906.5, 0, 5, 260) + [c("train gare 9"), c("train info"), a(120), photo("t20_quai"), {"viser_bloc": "tableau_gare", "rayon": 8}, a(10), photo("t21_horaire")]
    l += aller(103.4, 77, 907.5, 0, 5, 20) + [photo("t21b_porte"), {"maintenir": "key.forward", "ticks": 22}, a(50), {"position": "monté dans le train ?"}, photo("t22_dans_le_train"), a(700), {"position": "35 s plus tard"}, photo("t23_en_route"), c("train info"), a(400),
         {"position": "55 s plus tard"}, photo("t24_plus_loin"), {"etat": "dans le train"}]
    # ping, vocal, chat
    l += aller(*CLAIRIERE, 0, 10, 260) + [appui("key.heraliz_ping.ping", 3), a(30), photo("t30_ping"), appui("key.heraliz_ping.ping", 30), a(12), photo("t31_roue_ping"), a(30), {"touche": "key.caracrea.voice.settings"}, a(50),
         photo("t32_vocal"), {"widgets": True}] + FERMER + [appui("key.caracrea.voice.mode"), a(20), photo("t33_mode_voix"), appui("key.caracrea.voice.mute"), a(20), photo("t34_micro"), {"chat": "Il y a quelqu'un ?"}, a(20),
         {"commande": "aide je suis coincé"}, a(30), photo("t35_chat")]
    # le largage : attendu, puis ouvert
    l += [a(3800), {"commande": "event"}, a(1200), c("execute as @e[type=airstrike:supply_crate,limit=1] at @s run tp @j ~2.2 ~ ~ 90 15"), a(280), photo("t40_largage"), {"entites": "près du largage", "rayon": 40},
          {"viser_entite": "airstrike:supply_crate", "rayon": 8}, a(4), CLIC, a(200), photo("t41_largage_ouvert"), {"contenu": "largage"}, {"prendre": 12}, a(20)] + FERMER + [{"etat": "après le largage"}, a(60), photo("t42_bandeaux")]
    # extraction : la zone de Valmont ouverte par le staff, 30 s à tenir, retour au spawn, vente à Mila
    # une zone d'extraction du lot, en plaine de préférence (leurs noms et leurs places changent d'une île à l'autre)
    lot = (ICI.parents[2] / "serveur" / "commandes" / "ile_24dec.txt").read_text(encoding="utf-8")
    z = sorted(re.findall(r"positioned (\S+) (\S+) (\S+) run extraction create (\w+) ", lot), key=lambda t: not t[3].startswith("prairie"))[0]
    l += [c("extraction open " + z[3])] + aller(float(z[0]), float(z[1]) + 0.2, float(z[2]), 0, 0, 260) + [{"commande": "extractions"}, a(20), photo("t50_extraction"), {"etat": "dans la zone"}, a(300), photo("t51_extraction_en_cours"), a(500),
         photo("t52_extrait"), {"etat": "extrait"}, {"entites": "extrait", "rayon": 60}]
    l += pnj("", -84.5, 20.5, ["vendre"], "t60_mila") + [a(30), photo("t61_mila_vendre"), {"widgets": True}, {"bouton": "tout"}, a(40), photo("t62_vendu")] + FERMER + [{"commande": "money"}, a(20), {"etat": "fin"}]
    ecrire("ci_vie_6_route", "Première heure (6) : voiture, train, ping, vocal, largage public, extraction, retour au spawn et vente à Mila.", {}, l)


# ------------------------------------------------------------------------------------------------ 8. PvP dans une rue de l'île
RUE = (1335.5, 71, 171.5)            # rue pavée de Mirage, droite et plate sur plus de 80 blocs vers le sud (cherchée sur la carte)


def pvp_8(rue, lacet):
    import math
    ax, az = -math.sin(math.radians(lacet)), math.cos(math.radians(lacet))
    x, y, z = rue
    l = debut() + [c("gamemode survival @j"), c("clear @j"), c("effect give @j minecraft:saturation 3600 4 true")] + aller(x, y, z, lacet, 0, 280) + [photo("p00_rue"), {"reseau": [60, 5]}]
    for g, n, mode in (("glock_17", 170, "SEMI"), ("ak47", 300, "AUTO"), ("aiawp", 60, "SEMI")):
        for d in (5, 25, 80):
            bx, bz = x + ax * d, z + az * d
            l += [c("execute in minecraft:overworld positioned %.1f %s %.1f run bots cible 2 %s true 0" % (bx - 1, y, bz, "marche" if d == 25 else "immobile")), arme(0, "tacz:" + g, n, mode), a(8), {"case": 0}, a(50),
                  {"tir_cible": "HzBot001", "nom": "%s a %d blocs" % (g, d), "tirs": 12 if g != "aiawp" else 6, "hauteur": 1.1, "decalages": [0.0],
                   "image": "p1_%s_%d" % (g, d), **({} if mode == "AUTO" else {"clics": True})}, a(20)]
    # à terre : le robot tombe, on le réanime (Maj + clic droit), il retombe, on l'exécute (touche tenue)
    l += [c("bots cible stop"), {"reseau": [0, 0]}, c("bots joueurs false"), c("bots action tir false"), c("bots action course false"), c("effect give @j minecraft:resistance 3600 4 true"), c("clear @j"), arme(0, "tacz:m1911", 70, "SEMI")]
    for geste, touches in (("reanime", ["key.sneak", "key.use"]), ("execute", ["key.reanimation.execute"])):
        l += [c("execute in minecraft:overworld positioned %.1f %s %.1f run bots lancer 1 8" % (x + ax * 4, y, z + az * 4)), a(120), c("damage HzBot001 200 minecraft:player_attack by @j"), a(30),
              c("execute at HzBot001 run tp @j ~%.2f ~ ~%.2f" % (-ax * 1.6, -az * 1.6)), a(20), {"viser_entite": "minecraft:player", "nom": "HzBot", "rayon": 6}, a(4), photo("p3_%s_a_terre" % geste), {"vise": geste}]
        l += [{"maintenir": touches[0], "ticks": 150}, a(4), appui(touches[-1], 140), a(60), photo("p3_%s_pendant" % geste), a(110), photo("p3_%s_apres" % geste), c("data get entity HzBot001 Health"),
              {"entites": geste, "rayon": 10}, c("bots retirer"), a(40)]
    # vrai duel : un robot qui tire, se décale et recharge, avec et sans armure
    l += [c("effect clear @j"), c("bots action tir true"), c("bots action course true"), c("bots joueurs true"), a(20)]
    for i, tenue in enumerate(("sans armure", "avec gilet et casque")):
        l += aller(x, y, z, lacet, 0, 40) + [c("clear @j"), arme(0, "tacz:ak47", 300), a(8), {"case": 0}, c("effect give @j minecraft:instant_health 1 4 true")]
        if i:
            l += [c("item replace entity @j armor.head with heraliz_armory:barricade_head"), c("item replace entity @j armor.chest with heraliz_armory:barricade_vest")]
        l += [a(20), {"etat": "duel, " + tenue}, c("execute in minecraft:overworld positioned %.1f %s %.1f run bots lancer 1 8" % (x + ax * 18, y, z + az * 18)), a(80), photo("p2_duel_%d" % i), {"etat": "2 s de duel, " + tenue}]
        for k in range(3):
            l += [{"tir_cible": "HzBot001", "nom": "duel %d.%d" % (i, k), "tirs": 5, "hauteur": 1.1, "decalages": [0.0]}, c("data get entity HzBot001 Health"), {"etat": "duel %d.%d" % (i, k)}, photo("p2_duel_%d_%d" % (i, k))]
        l += [a(60), {"entites": "après le duel", "rayon": 40}, c("bots retirer"), a(60), c("reanimation revive @j"), a(20), {"reapparaitre": True}, a(120)]
    # la même balle (8 de dégâts), sans rien, puis en tenue complète : ce que l'armure retire
    l += [c("bots cible 2 immobile true 0"), a(40)]
    for tenue, pieces in (("sans armure", ()), ("en tenue Ranger", ("head", "face", "chest", "vest", "legs", "feet", "hands", "knees"))):
        l += [c("clear @j"), c("effect clear @j"), a(30)] + [c("give @j heraliz_armory:ranger_" + p) for p in pieces]
        for k in range(len(pieces)):
            l += [{"case": k}, a(6), CLIC, a(6)]
        l += [c("effect give @j minecraft:instant_health 1 4 true"), a(30), photo("p4_tenue_%d" % bool(pieces)), {"etat": "avant la balle, " + tenue}, c("damage @j 8 tacz:bullet by HzBot001"), a(6), {"etat": "après la balle, " + tenue}, a(40)]
    ecrire("ci_pvp_ile", "PvP sur l'île : trois armes à 5, 25 et 80 blocs dans une rue (ping 60 ms), duel contre un robot qui tire, avec et sans armure, à terre, réanimation, exécution.", {"banc": True, "reseau": True}, l)


# ------------------------------------------------------------------------------------------------ 9. quatre fondations là où l'on tombe
def fondations_9(tiers, suffixe, tirages=3):
    """Les zones d'arrivée du lot, une par une : la borne y tire une vraie place (toutes ses règles), le joueur pose sa première fondation droit devant lui, l'armoire
    dessus, puis trois voisines sans bouger du milieu. Trois tirages par zone, les zones partagées entre trois parties. Résultat : outils/capture/lire_fondations.py lit les lignes « pieces » du journal."""
    lot = (ICI.parents[2] / "serveur" / "commandes" / "ile_24dec.txt").read_text(encoding="utf-8")
    zones = re.findall(r"^execute in minecraft:overworld positioned (\S+) (\S+) (\S+) run depart zone ajouter (\w+) (\d+)$", lot, re.M)
    l = debut() + [c("gamemode survival @j"), c("effect give @j minecraft:saturation 3600 4 true"), c("clan admin argent @j 20000"), {"commande": "clan creer"}, {"attendre_ecran": "ClanCreateScreen", "max": 200}, a(20),
                   {"champ": 0, "valeur": "HZT"}, {"champ": 1, "valeur": "Essai Auto"}, a(10), {"bouton": "Fonder le clan"}, a(80)] + FERMER
    l += [c("depart zone retirer " + n) for *_, n, _r in zones] + [a(20)]
    for x, y, z, lieu, r, k0 in [(*zo, k0) for zo in zones[tiers::3] for k0 in range(tirages)]:
        nom = "%s_t%d" % (lieu, k0 + 1)
        l += [c("base effacer @j"), c("clear @j"), c("execute in minecraft:overworld positioned %s %s %s run depart zone ajouter %s %s" % (x, y, z, lieu, r)), a(4), c("execute as @j run depart essai tp"), a(200),
              c("depart zone retirer " + lieu), c("cracbuild clear"), c("item replace entity @j hotbar.0 with crac:building_plan"), c("item replace entity @j hotbar.1 with crac:claim_block")]
        l += [c("item replace entity @j inventory.%d with heraliz_composants:brindilles 64" % k) for k in range(8)]
        l += [a(10), {"position": nom}, {"case": 0}, {"plan": "foundation", "rotation": 0}]
        for k, lacet in enumerate((0, 120, -120)):                      # refusée droit devant : un joueur se tourne et réessaie
            l += [{"regard": [lacet, 35]}, a(16), {"pieces": "%s avant %d" % (nom, k + 1)}] + ([photo("%s_1" % nom)] if not k else []) + [appui("key.attack"), a(24), {"pieces": "%s essai %d" % (nom, k + 1)}]
        l += [{"marquer": "f", "bloc": "^crac:structure", "rayon": 8}, {"aller_marque": "f", "regard": [0, 62]}, a(16), {"case": 1}, a(12), CLIC, a(40), {"viser_bloc": "crac:claim_block", "rayon": 4}, {"case": 0},
              {"plan": "foundation", "rotation": 0}]
        for k, lacet in enumerate((180, 90, -90)):
            l += [{"aller_marque": "f", "regard": [lacet, 52]}, a(18), {"pieces": "%s voisine %d avant" % (nom, k + 1)}, appui("key.attack"), a(24)]
        l += [{"pieces": nom + " BILAN"}, {"aller_marque": "f", "ecart": [-5.5, 3.5, -5.5], "regard": [-45, 28]}, a(5), photo("%s_2" % nom), a(10)]
    ecrire("ci_vie_9_fondations" + suffixe, "Quatre fondations de suite là où l'on tombe : un tiers des 24 zones d'arrivée de la borne, trois tirages chacune, un joueur en survie, sans chercher un endroit plat.", {}, l)


# ------------------------------------------------------------------------------------------------ 10. cliquer n'importe où sur un gros meuble
def clics_10():
    """Chaque gros meuble, visé là où le point tombe le plus loin du centre du bloc annoncé : le serveur de Minecraft refusait ce clic en silence."""
    l = debut(spawn=True) + [c("clear @j"), c("eco donner @j 5000"), a(20)]
    for nom, x, z, rx in (("caisse", -65.5, -5.2, "heralizcrates:"), ("machine", -36.5, -5.0, "heralizcasino:"), ("recycleur", -54.5, -5.6, "heraliz_quetes:recycleur"), ("distributeur", -42.5, -5.4, "heralizcasino:")):
        for k, (dx, dz) in enumerate(((0, 0), (1.6, 0.4), (-1.6, 0.4))):
            l += aller(x + dx, 265, z + dz, 180, 20, 30, SPAWN) + [{"viser_loin": rx}, a(6), CLIC, a(50), photo("g_%s_%d" % (nom, k))] + FERMER
    # l'armurerie de Bellerive : armoire à fusils et caisses de deux blocs et plus
    for k, (x, z) in enumerate(((-282.5, 1346.5), (-282.5, 1348.5), (-283.5, 1350.5))):
        l += aller(x, 66, z, 0, 20, 260 if not k else 40) + [{"viser_loin": "heraliz_loot:"}, a(6), CLIC, a(70), photo("g_loot_%d" % k), {"contenu": "loot %d" % k}] + FERMER
    ecrire("ci_vie_10_clics", "Clic droit au plus loin du centre sur les gros meubles (caisse, machine du casino, recycleur, conteneurs de loot) : aucun ne doit être refusé.", {}, l)


# ------------------------------------------------------------------------------------------------ 11. mains vides, puis pistolet en main
def mains_11():
    """Au spawn, tout ce qui se clique répond pareil mains vides et arme en main (26/12 : arme en main, le clic droit ne faisait que viser)."""
    l = debut(spawn=True) + [a(200)]
    for main, objet in (("vides", []), ("pistolet", [arme(0, "tacz:glock_17", 0, "SEMI")]), ("batte", [c("item replace entity @j hotbar.0 with geckolib:item_bat")])):
        l += [c("clear @j")] + objet + [a(10), {"case": 0}, a(30)]
        for nom, x, z in (("guide", -60.5, 9.5), ("varga", -54.5, 9.5), ("mila", -84.5, 20.5)):
            l += aller(x, 265, z - 2.4, 0, 8, 30, SPAWN) + [{"viser_entite": "heraliz_quetes:pnj", "nom": "", "rayon": 5}, a(4), CLIC, {"attendre_ecran": "EcranDialogue", "max": 60}, a(10), photo("h_%s_%s" % (main, nom))] + FERMER
        for nom, x, z, rx, ecran in (("caisse", -65.5, -5.2, "heralizcrates:", "CaseOpenScreen"), ("machine", -36.5, -5.0, "heralizcasino:", "SlotScreen"), ("recycleur", -54.5, -5.6, "heraliz_quetes:recycleur", "EcranRecycleur"),
                                     ("table", -48.5, -5.4, "tacz:gun_smith_table", "TableArmurier")):
            l += aller(x, 265, z, 180, 20, 30, SPAWN) + [{"viser_bloc": rx, "rayon": 5}, a(4), CLIC, {"attendre_ecran": ecran, "max": 80}, a(10), photo("h_%s_%s" % (main, nom))] + FERMER
        l += aller(-60.5, 265, -5.6, 180, 20, 30, SPAWN) + [{"viser_bloc": "heralisz_utils:borne_depart", "rayon": 5}, a(4), CLIC, a(30), photo("h_%s_borne" % main), {"maintenir": "key.back", "ticks": 14}, a(60)]
    ecrire("ci_vie_11_mains", "Au spawn, mains vides, pistolet en main, batte en main : Guide, Varga, Mila, caisse, machine, recycleur, table d'armurier et borne répondent au clic droit.", {}, l)


# ------------------------------------------------------------------------------------------------ 12. soixante-huit meubles, plein ou vide, par niveau
# lieu, niveau, bloc, place d'où un joueur l'ouvre (tirés au hasard dans les zones de loot de l'île du 26/12 : à retirer d'une nouvelle île si ces meubles bougent)
MEUBLES_60 = [
    ("campagne", 3, "t3_valise_arme", -12.5, 63, 1252.5, -90, 31),
    ("campagne", 2, "t2_ruche", 211.5, 63, 1084.5, 90, 6),
    ("campagne", 2, "t2_coffre_bois", 1404.5, 64, 764.5, -90, 31),
    ("campagne", 1, "t1_chariot_menage", 377.5, 68, 1086.5, 0, 51),
    ("campagne", 1, "t1_table_chevet", 381.5, 68, 1091.5, 45, 41),
    ("campagne", 2, "t2_coffre_bois", 1110.5, 69, 618.5, -90, 31),
    ("campagne", 3, "t3_sac_secours", -361.5, 72, 921.5, -90, 6),
    ("campagne", 2, "t2_sac_randonnee", -76.5, 72, 799.5, -90, 31),
    ("campagne", 3, "t3_boucliers", -1099.5, 73, -776.5, 0, 31),
    ("campagne", 3, "t3_boucliers", 786.5, 83, 520.5, 0, 31),
    ("campagne", 2, "t2_cartons_eventres", -1074.5, 85, 812.5, 0, 31),
    ("campagne", 1, "t1_valise_ouverte", 652.5, 85, -307.5, -45, 41),
    ("campagne", 2, "t2_sac_randonnee", -175.5, 86, -101.5, -90, 31),
    ("campagne", 1, "t1_table_chevet", 673.5, 86, -702.5, -180, 31),
    ("campagne", 2, "t2_caisse_outils", 902.5, 90, 1158.5, -90, 31),
    ("campagne", 1, "t1_valise_ouverte", 508.5, 99, -287.5, -90, 31),
    ("campagne", 1, "t1_tas_vetements", 508.5, 99, -287.5, 90, 31),
    ("campagne", 1, "t1_valise_ouverte", -856.5, 109, -706.5, 45, 41),
    ("campagne", 3, "t3_valise_scientifique", -212.5, 118, 282.5, -90, 31),
    ("campagne", 3, "t3_mallette_radar", -742.5, 186, -520.5, -90, 51),
    ("tcherno", 2, "t2_cartons_eventres", -63.5, 64, 1543.5, 0, 31),
    ("tcherno", 3, "t3_cartons_eventres", -207.5, 65, 1584.5, -180, 31),
    ("tcherno", 2, "t2_outils_jardin", -50.5, 67, 1429.5, -90, 31),
    ("tcherno", 2, "t2_etagere_garage", -318.5, 68, 1463.5, 0, 51),
    ("tcherno", 1, "t1_range_chaussures", -311.5, 68, 1442.5, -90, 31),
    ("tcherno", 1, "t1_poussette", -280.5, 68, 1439.5, 0, 31),
    ("tcherno", 1, "t1_sacs_poubelle", -141.5, 68, 1436.5, -180, 31),
    ("tcherno", 3, "t3_etagere_vetements_penchee", -459.5, 69, 1608.5, 0, 31),
    ("tcherno", 1, "t1_poubelle_metal", -441.5, 69, 1629.5, -180, 6),
    ("tcherno", 2, "t2_casier_vin", -375.5, 69, 1480.5, 90, 51),
    ("tcherno", 3, "t3_caisse_police", -200.5, 71, 1287.5, 117, 29),
    ("tcherno", 2, "t2_clapier", -171.5, 71, 1630.5, 90, 31),
    ("tcherno", 2, "t2_etabli", -162.5, 71, 1637.5, -90, 31),
    ("tcherno", 3, "t3_table_chevet", -64.5, 71, 1462.5, -180, 31),
    ("tcherno", 2, "t2_cartons_eventres", -486.5, 73, 1625.5, 90, 31),
    ("tcherno", 2, "t2_table_chevet", -61.5, 73, 1603.5, 0, 31),
    ("tcherno", 1, "t1_sacs_poubelle", -383.5, 74, 1507.5, -90, 31),
    ("tcherno", 1, "t1_table_chevet_lampe", -403.5, 76, 1596.5, -180, 31),
    ("tcherno", 3, "t3_casiers_ecole", -282.5, 76, 1332.5, -90, 31),
    ("tcherno", 3, "t3_armoire_chambre", -481.5, 77, 1524.5, -90, 51),
    ("tcherno", 2, "t2_poubelle_bureau", -476.5, 77, 1633.5, -90, 31),
    ("tcherno", 1, "t1_table_chevet_lampe", -278.5, 78, 1406.5, 0, 51),
    ("tcherno", 1, "t1_coffre_jouets", -435.5, 79, 1535.5, -90, 31),
    ("tcherno", 3, "t3_cartons_eventres", -468.5, 85, 1628.5, 0, 31),
    ("tcherno", 1, "t1_table_chevet_lampe", -332.5, 87, 1522.5, -90, 31),
    ("tcherno", 3, "t3_armoire_chambre", -161.5, 94, 1413.5, 0, 31),
    ("valdoree", 3, "t3_casier_militaire_ouvert", -203.5, 71, 610.5, -180, 31),
    ("valdoree", 3, "t3_jerricans_essence", -195.5, 71, 608.5, -90, 31),
    ("valdoree", 3, "t3_armoire_electrique_ouverte", -194.5, 71, 610.5, 0, 31),
    ("valdoree", 3, "t3_etagere_atelier", -187.5, 71, 621.5, -90, 51),
    ("valdoree", 1, "t1_presentoir_journaux", -210.5, 78, 588.5, -180, 31),
    ("valdoree", 2, "t2_outils_jardin", -167.5, 82, 532.5, 90, 51),
    ("valdoree", 1, "t1_machine_a_laver", -140.5, 82, 520.5, 90, 31),
    ("valdoree", 2, "t2_malle", -119.5, 82, 543.5, 90, 31),
    ("valdoree", 2, "t2_buffet", -206.5, 84, 531.5, -90, 51),
    ("valdoree", 2, "t2_brouette", -180.5, 84, 527.5, -180, 6),
    ("valdoree", 1, "t1_cartons_archives", -173.5, 85, 511.5, -90, 31),
    ("valdoree", 2, "t2_meuble_tele", -207.5, 86, 479.5, -180, 31),
    ("valdoree", 1, "t1_etagere_vetements_tombee", -138.5, 86, 521.5, 0, 31),
    ("valdoree", 1, "t1_benne", -241.5, 87, 503.5, -90, 31),
    ("valdoree", 2, "t2_etagere_archives_penchee", -230.5, 87, 505.5, 90, 31),
    ("valdoree", 1, "t1_cartons_eventres", -227.5, 87, 502.5, -180, 51),
    ("valdoree", 1, "t1_etagere_vetements_tombee", -140.5, 88, 506.5, 90, 31),
    ("valdoree", 2, "t2_cartons_eventres", -173.5, 89, 514.5, -90, 31),
    ("valdoree", 1, "t1_bibliotheque", -171.5, 89, 511.5, 90, 31),
    ("valdoree", 1, "t1_table_chevet_lampe", -205.5, 92, 534.5, 90, 31),
    ("valdoree", 2, "t2_trousse_secours", -175.5, 93, 469.5, 90, 31),
    ("valdoree", 2, "t2_etagere_archives", -186.5, 97, 468.5, 0, 31)]


def meubles_12():
    l = debut() + [c("gamemode survival @j")]
    avant = None
    for i, (lieu, niv, bloc, x, y, z, lacet, haut) in enumerate(MEUBLES_60):
        loin = avant is None or abs(avant[0] - x) + abs(avant[1] - z) > 90
        avant = (x, z)
        l += [c("clear @j")] if i % 10 == 0 else []
        l += aller(x, y, z, lacet, haut, 260 if loin else 50) + [{"case": 8}, {"etat_court": "%s T%d %s" % (lieu, niv, bloc)}, {"viser_bloc": "^heraliz_loot:%s" % bloc, "rayon": 4}, a(4), CLIC, a(60), {"contenu": "%s T%d %s" % (lieu, niv, bloc)}] + FERMER
    ecrire("ci_vie_12_meubles", "Soixante-huit meubles T1 à T3 tirés au hasard (Bellerive, Val-Dorée, fermes et maisons isolées) : pleins ou vides, par niveau.", {}, [e for e in l if "etat_court" not in e])


# ------------------------------------------------------------------------------------------------ 13. les fourrés : bâtir dessus, courir dedans
FOURRES = [  # famille, milieu (x, hauteur du sol, z), cases de fourré autour (île du 26/12)
    ("buisson", -228, 77.0, 748, ((-228, 77, 747), (-228, 77, 748), (-228, 77, 749))),
    ("ronce", -100, 85.75, 702, ((-103, 86, 699), (-103, 86, 700), (-103, 86, 703), (-103, 86, 704), (-103, 87, 704), (-102, 87, 699), (-102, 87, 704), (-101, 87, 702), (-100, 86, 701), (-100, 86, 702), (-100, 86, 703), (-99, 86, 701), (-99, 87, 702), (-98, 87, 700), (-98, 86, 701), (-98, 87, 702), (-97, 86, 701))),
    ("arbuste", 101, 87.0, -97, ((101, 87, -97), (101, 88, -97))),
    ("noisetier", 249, 68.625, 999, ((246, 69, 999), (247, 68, 998), (247, 68, 999), (247, 68, 1000), (248, 69, 999), (248, 70, 999), (248, 70, 1000), (248, 68, 1002), (248, 69, 1002), (248, 70, 1002), (249, 69, 998), (249, 69, 999), (249, 70, 999), (250, 70, 999), (252, 69, 1002))),
    ("fourre_sec", 906, 90.625, 773, ((905, 91, 773), (906, 92, 771), (906, 91, 772), (906, 91, 773), (906, 92, 773), (907, 91, 771), (907, 92, 771), (907, 91, 772), (908, 92, 770), (908, 92, 771), (909, 91, 770), (909, 92, 770))),
    ("houx", -282, 76.75, 387, ((-285, 76, 386), (-285, 77, 386), (-284, 77, 386), (-282, 77, 387), (-282, 78, 387), (-282, 79, 387), (-280, 76, 384))),
    ("arbuste_double", 226, 66.625, 967, ((226, 66, 967), (226, 67, 967), (226, 68, 967)))]
COURSES = [(28, -443, 79.125, 949, 180, 82.0), (27, -443, 81.625, 897, 0, 78.88), (20, 172, 73.0, 727, 0, 72.25)]  # fourrés traversés, départ (x, sol, z), lacet, hauteur à l'arrivée ; 60 blocs droits


def fourres_13():
    l = debut() + [c("gamemode survival @j"), c("effect give @j minecraft:saturation 3600 4 true"), c("clan admin argent @j 20000"), {"commande": "clan creer"}, {"attendre_ecran": "ClanCreateScreen", "max": 200}, a(20),
                   {"champ": 0, "valeur": "HZT"}, {"champ": 1, "valeur": "Essai Auto"}, a(10), {"bouton": "Fonder le clan"}, a(80)] + FERMER
    # trois courses dans les bosquets : un joueur qui court fait 11,2 blocs en 2 s ; moins, il est freiné
    for k, (n, x, h, z, lacet, _) in enumerate(COURSES):
        l += aller(x + 0.5, h + 0.1, z + 0.5, lacet, 5, 260) + main_vide(0) + [{"position": "course %d depart (%d fourres)" % (k + 1, n)}, photo("j_course_%d_a" % (k + 1)), {"maintenir": "key.sprint", "ticks": 220}, {"maintenir": "key.forward", "ticks": 220}]
        for t in range(1, 6):
            l += [a(40), {"position": "course %d, %d s" % (k + 1, 2 * t)}] + ([photo("j_course_%d_b" % (k + 1))] if t == 3 else [])
        l += [a(40), {"etat": "course %d finie" % (k + 1)}]
    for fam, x, h, z, cases in FOURRES:
        verif = [c("execute in minecraft:overworld if block %d %d %d #heraliz_decors:arbres" % tuple(p)) for p in cases]
        l += [c("base effacer @j"), c("clear @j")] + aller(x + 0.5, h + 0.6, z - 2.9, 0, 40, 260) + [c("cracbuild clear"), c("item replace entity @j hotbar.0 with crac:building_plan"), c("item replace entity @j hotbar.1 with crac:claim_block"),
              c("item replace entity @j inventory.0 with heraliz_composants:brindilles 64"), c("item replace entity @j inventory.1 with heraliz_composants:brindilles 64"), a(10), photo("j_%s_1_avant" % fam), {"marque_console": fam}]
        l += [c("say FOURRE %s AVANT" % fam)] + verif + [{"case": 0}, {"plan": "foundation", "rotation": 0}, {"viser": [x + 0.5, h, z + 0.5]}, a(16), {"pieces": "%s avant" % fam}, photo("j_%s_2_plan" % fam), appui("key.attack"), a(30), {"pieces": "%s apres" % fam},
              {"marquer": "f", "bloc": "^crac:structure", "rayon": 8}, c("say FOURRE %s APRES" % fam)] + verif
        l += [{"aller_marque": "f", "ecart": [0, 0.1, 0], "regard": [0, 62]}, a(16), {"case": 1}, a(12), CLIC, a(40), {"aller_marque": "f", "ecart": [-4.5, 3.0, -4.5], "regard": [-45, 30]}, a(6), photo("j_%s_3_base" % fam), a(10)]
    ecrire("ci_vie_13_fourres", "Fourrés des sous-bois : une fondation posée sur six familles de fourrés (ils doivent disparaître), et trois courses de 60 blocs tout droit dans les bosquets.", {}, [e for e in l if "marque_console" not in e])


# ------------------------------------------------------------------------------------------------ 8. y voit-on clair, et que trouve-t-on dans les salles ?
DEDANS = [  # les 16 salles à carte et les deux bunkers, debout à l'intérieur
    ("aerodrome_rouge", 183.5, 76, -866.5, -50), ("arctique_rouge", -172.5, 48, -1404.5, 121), ("base_sentinelle_bleue", 1042.5, 89, -635.5, -144), ("belcourt_verte", -843.5, 99, -781.5, 127),
    ("clairval_verte", 149.5, 74, 369.5, -108), ("gaz_verte", 509.5, 69, 1262.5, 22), ("cargo_echoue_bleue", -930.5, 63, 1637.5, -99), ("plateforme_rouge", -1867.5, 73, 344.5, 135),
    ("labo_bleue", 1802.5, 29, 1697.5, 127), ("mirage_bleue", 1524.5, 75, 410.5, -41), ("port_margot_verte", -1313.5, 66, 514.5, 124), ("prison_verte", 1522.5, 82, -1056.5, -164),
    ("radio_bleue", 1357.5, 77, 1275.5, -130), ("silo_rouge", -1433.5, 63, -971.5, -120), ("bellerive_verte", -282.5, 66, 1346.5, 8), ("vertigny_bleue", 419.5, 64, 310.5, 38),
    ("bunker_bois", -352.5, 85, 181.5, 180), ("bunker_pic", 270.5, 148, -560.5, 0)]


def salles_8():
    l = debut() + [c("gamemode survival @j")]
    for nom, x, y, z, lacet in DEDANS:
        l += [c("clear @j")] + aller(x, y, z, lacet, 12, 260) + [{"etat": nom}, photo("i_%s" % nom)]
        for k in range(4):
            l += [{"viser_bloc": "^heraliz_loot:t[0-9]", "rayon": 5, "rang": k}, a(4), CLIC, a(90), {"contenu": "%s %d" % (nom, k + 1)}] + FERMER
    ecrire("ci_vie_8_salles", "Les 16 salles à carte et les deux bunkers, de l'intérieur : lumière reçue par le jeu, photo, et contenu de quatre conteneurs par salle.", {}, l)


if __name__ == "__main__":
    spawn_1()
    fouille_2()
    salles_3()
    base_4()
    mort_5()
    route_6()
    vitres_7()
    salles_8()
    pvp_8(RUE, 0)
    clics_10()
    mains_11()
    meubles_12()
    fourres_13()
    for k, suffixe in enumerate(("", "_b", "_c")):
        fondations_9(k, suffixe)
