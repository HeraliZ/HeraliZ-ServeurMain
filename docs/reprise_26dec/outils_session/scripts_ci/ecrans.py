"""ci_ecrans_1..3.json : photo de tous les écrans des joueurs et du staff (chantier des interfaces, 23/12)."""
from commun import *
tour=json.load(open(D+'tour_complet.json',encoding='utf-8'))['etapes']
bout=json.load(open(D+'tour_boutique.json',encoding='utf-8'))['etapes']
def debut(s):
    s.att(60); s.fermer(20); s.con("op @j","cycle heure 12:00","weather clear 100000"); s.att(30)
# 1. HUD, inventaire, clan sans clan, quêtes, emotes, pings, exécutions, warps, carte, menus, voix, chat, soins, arme, T7, mort
def objet(e):
    """Soins et arme dans deux cases sûres (les trousses ne s'empilent pas : l'arme n'était plus dans la 2e case)."""
    c=e.get("commande","")
    for debut_c,case_ in (("give @s heralisz_tactical:consumable",0),("give @s tacz:modern_kinetic_gun",1)):
        if c.startswith(debut_c): return {"commande":c.replace("give @s ","item replace entity @s hotbar.%d with "%case_)+("" if c[-1] in "}" else "")}
    return e
def au_spawn(s):
    """Le sol du spawn se pose une fois ses morceaux chargés (sinon « fill » échoue et le joueur tombe sans fin)."""
    s.con("gamemode spectator @j","execute in heralisz:spawn run tp @j -61 275 2 0 0"); s.att(100)
s=S(); debut(s); s.tp(-411.5,71,1619.5,200,90,5)
s.E+=[objet(x) for x in tour[5:129]]
for e in s.E:      # la trousse ne s'empile pas : « 3 » faisait refuser la commande
    if e.get("commande","").startswith("item replace entity @s hotbar.0 with heralisz_tactical:consumable"): e["commande"]=e["commande"].rsplit(" ",1)[0]
s.con("effect clear @j"); s.att(5); s.E+=tour[130:136]
def atelier(E):
    """Atelier d'arme : accessoires, stickers et camos donnés avant, puis ses trois onglets."""
    j=next(k for k,e in enumerate(E) if "GunRefit" in e.get("ecran",""))
    don=[{"console":"give @j tacz:attachment{AttachmentId:\"tacz:%s\"}"%n} for n in ("muzzle_compensator_trident","muzzle_silencer_ursus","sight_t1","extended_mag_2")]
    don+=[{"console":"give @j heralisz_camo:%s"%x} for x in ("sticker_ace","sticker_reaper_holo","sticker_phoenix_gold","sticker_boom","sticker_wolf_foil","stattrack_module")]
    don+=[{"console":"camos ajouter @j "+c} for c in ("crimson","navy","olive","sand","carbon","woodland","tiger","rust","toxic","gold")]+[{"attendre":30}]
    E[j:j]=don; i=j+len(don)+2; assert E[i]=={"capture":"f03_atelier_arme"}
    E[i+1:i+1]=[{"clic":[272,190]},{"attendre":25},{"capture":"f03b_atelier_bouche"},{"clic":[307,111]},{"attendre":30},{"capture":"f03c_atelier_camo"},{"clic":[493,111]},{"attendre":30},{"capture":"f03d_atelier_perso"}]
atelier(s.E)
s.ecrire('ci_ecrans_1.json',"Photo de tous les écrans, 1re partie : HUD, inventaire, clan, quêtes, emotes, pings, exécutions, warps, carte, menus, voix, chat, soins, arme, coffre T7, mort. Demande du propriétaire du 23/12 (toutes les interfaces). Repris de tour_complet.json ; joueur op.",{"largeur":1920})
# 2. spawn : caisse, marchands, conteneurs, table d'armurier, recycleur, boutique, kits, éditeurs, panneau du staff
s=S(); debut(s); au_spawn(s); s.E+=tour[136:253]; s.E+=[x for x in bout[55:84]]
s.con("eco donner HzCapture 25000"); s.att(10)
s.cmd("hdv",70); s.cap("s07_hdv"); s.fermer()
s.ecrire('ci_ecrans_2.json',"Photo de tous les écrans, 2e partie : caisse, Mila, Varga, marchand et son éditeur, conteneur, coffre personnel, Table d'armurier, registre, recycleur, kits, boutique, éditeurs, panneau du staff, hôtel des ventes. Repris de tour_complet.json et tour_boutique.json ; joueur op.",{"largeur":1920})
# 3. clan rempli (tous les onglets), profil, armoire (3 onglets), coffres, sac, réparation, voix, journalières, casino, ClashWar
s=S(); debut(s); s.con("gamemode survival @j","effect give @j minecraft:resistance 1800 4 true","effect give @j minecraft:saturation 1800 4 true","clear @j","clan admin argent @j 60000")
s.tp(-1067.5,66,1254.5,250)
s.e(commande="clan creer"); s.e(attendre_ecran="ClanCreateScreen",max=200); s.att(20); s.e(champ=0,valeur="HZT"); s.e(champ=1,valeur="Essai Auto"); s.att(10); s.cap("k00_creation_remplie"); s.e(bouton="Fonder le clan"); s.att(80); s.fermer(20)
s.con("execute in minecraft:overworld positioned -1040.5 66 1246.5 run bots cible 2 immobile true 0"); s.att(80); s.con("clan admin forcer HzBot001 HZT"); s.att(40)
for o in ("APERCU","MEMBRES","BANQUE","QUETES","NIVEAU","SAISON","HISTORIQUE","PERMISSIONS","PARAMETRES"):
    s.e(commande="clan"); s.e(attendre_ecran="ClanScreen",max=100); s.att(15); s.e(onglet=o); s.att(35); s.cap("k1_clan_"+o.lower()); s.fermer(10)
s.cmd("profil",60); s.cap("k20_profil"); s.fermer()
for sl,o in (("hotbar.0","crac:building_plan"),("hotbar.1","crac:building_hammer"),("hotbar.2","crac:claim_block"),("hotbar.3","heralisz_utils:kit_standard 5"),("hotbar.4","heralisz_utils:kit_fortune 5")): s.con(f"item replace entity @j {sl} with {o}")
for i in range(4): s.con(f"item replace entity @j inventory.{i} with heraliz_composants:brindilles 64")
s.con("item replace entity @j inventory.4 with heraliz_composants:planches 64","item replace entity @j inventory.5 with heraliz_composants:clou 64","item replace entity @j hotbar.5 with tacz:modern_kinetic_gun{GunId:\"tacz:ak47\",GunCurrentAmmoCount:30,HasBulletInBarrel:1b,GunFireMode:\"AUTO\"}")
s.att(20); s.plan("foundation"); s.viser(-1067.5,66,1257.5); s.e(roue="tenir"); s.droit(12,24); s.cap("k30_roue_plan"); s.fermer(10); s.plan("foundation"); s.gauche(40)
s.tp(-1067.5,67.1,1256.7); s.case(2); s.viser(-1066.5,67,1258.5); s.droit(60); s.case(8); s.viser(-1066.5,67.9,1258.5); s.droit(60); s.cap("k31_armoire_entretien")
s.E.append({"clic":[862,202]}); s.att(40); s.cap("k32_armoire_acces"); s.fermer(20); s.droit(60); s.E.append({"clic":[1022,202]}); s.att(40); s.cap("k33_armoire_base"); s.fermer(20)
s.cmd("base info",60); s.cap("k34_fiche_base")
for n,x in (("poser",208),("reparer",574),("entretien",765),("raids",932)): s.e(clic=[x,231]); s.att(25); s.cap("k34_fiche_"+n)
s.fermer()
s.case(1); s.viser(-1068.5,67,1257.5); s.e(roue="tenir"); s.droit(12,24); s.cap("k35_roue_marteau"); s.fermer(10)
s.case(3); s.viser(-1067.5,80,1300); s.droit(60); s.cap("k36_reparation"); s.fermer(20)
s.tp(-1075.5,66,1250.5,40)
s.con("gamemode creative @j"); s.att(10)
for i,(n,b) in enumerate((("malle","crac:malle_chantier"),("casier","crac:casier_metallique"),("caisse_armes","crac:caisse_armes"),("coffre_fort","crac:coffre_fort"))):
    s.con(f"execute in minecraft:overworld run setblock -1077 67 {1250+2*i} {b}"); s.att(12); s.E.append({"bloc":[-1077,67,1250+2*i]}); s.att(50); s.cap(f"k4{i}_{n}"); s.fermer(15)
s.con("gamemode survival @j"); s.att(10)
s.con("give @j backpacked:backpack"); s.att(10); s.case(2); s.droit(25); s.e(appui="key.backpack",ticks=3); s.att(50); s.cap("k50_sac"); s.fermer(15)
s.touche("key.inventory",50); s.cap("k51_inventaire"); s.fermer(15)
for n,c in (("volumes","com.caracrea.client.gui.VoiceVolumesScreen"),("groupes","com.caracrea.client.gui.VoiceGroupsScreen")):
    s.e(ecran=c); s.att(40); s.cap("k6_voix_"+n); s.fermer(15)
s.cmd("journalieres",70); s.cap("k70_journalieres"); s.fermer(15)
s.cmd("clashwar",60); s.cap("k71_clashwar"); s.fermer(15); s.cmd("clashwar tableau",60); s.cap("k72_clashwar_tableau"); s.fermer(15)
au_spawn(s); s.con("gamemode creative @j","execute in heralisz:spawn run fill -68 264 -5 -54 264 9 minecraft:smooth_stone","execute in heralisz:spawn run fill -68 265 -5 -54 270 9 minecraft:air"); s.tp(-61,265,2,80,0,0,'heralisz:spawn')
for i,m in enumerate(("rotten","portes_olympe","blackjack","roulette","crash","mines","plinko","course","bataille_navale","pierre_feuille_ciseaux","caisse","atm")):
    s.con("execute in heralisz:spawn run fill -68 265 5 -54 270 9 minecraft:air"); s.att(5); s.con(f"execute in heralisz:spawn run setblock -61 265 6 heralizcasino:{m}"); s.att(15); s.E.append({"bloc":[-61,265,6]}); s.att(60); s.cap(f"k8_{m}"); s.fermer(15)
s.con("gamemode survival @j"); s.att(10); s.con("kill @j"); s.att(60); s.cap("k90_mort"); s.e(reapparaitre=True); s.att(80); s.cap("k91_reapparu")
s.ecrire('ci_ecrans_3.json',"Photo de tous les écrans, 3e partie : clan rempli (9 onglets), profil, roues du plan et du marteau, armoire (3 onglets), fiche de base, réparation, coffres de base, sac, voix, quêtes du jour, ClashWar, machines du casino, mort. Joueur op, un faux joueur dans le clan.",{"banc":True,"largeur":1920,"textures_bases":"maquettes/bases_v4/assets"})
