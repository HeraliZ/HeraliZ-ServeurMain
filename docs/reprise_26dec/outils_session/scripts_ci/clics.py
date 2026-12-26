"""ci_clics.json : des gestes au hasard dans une trentaine d'écrans, comme un joueur SANS droits (mod capture, étape « clics »)."""
from commun import *
s=S(); s.att(60); s.fermer(20)
s.con("cycle heure 12:00","weather clear 100000","gamemode survival @j","effect give @j minecraft:resistance infinite 4 true","effect give @j minecraft:saturation infinite 4 true","clear @j","clan admin argent @j 60000","eco donner @j 25000"); s.att(20)
X,Y,Z=-1067.5,66,1254.5
def clics(nom,ouvrir,n,*eviter,capture=False):
    s.e(clics=n,nom=nom,ouvrir=ouvrir,**({"eviter":list(eviter)} if eviter else {})); s.att(12)
# clan fondé par le joueur, un faux joueur dedans
s.tp(X,Y,Z,250); s.e(commande="clan creer"); s.e(attendre_ecran="ClanCreateScreen",max=200); s.att(20); s.e(champ=0,valeur="HZT"); s.e(champ=1,valeur="Essai Auto"); s.att(10); s.e(bouton="Fonder le clan"); s.att(80); s.fermer(20)
s.con("execute in minecraft:overworld positioned -1040.5 66 1246.5 run bots cible 2 immobile true 0"); s.att(80); s.con("clan admin forcer HzBot001 HZT"); s.att(40)
clics("clan",{"commande":"clan"},900,"dissoudre","quitter","transférer"); clics("profil",{"commande":"profil"},200)
clics("journal des quêtes",{"touche":"key.heraliz_quetes.journal"},200); clics("quêtes du jour",{"commande":"journalieres"},250)
clics("warps",{"commande":"warp"},80); clics("clashwar",{"commande":"clashwar"},150)
clics("emotes",{"touche":"key.heraliz_emote.open_menu"},300); clics("pings",{"ecran":"fr.heraliz.ping.client.EcranReglages"},150); clics("exécutions",{"touche":"key.reanimation.menu"},150)
clics("carte",{"touche":"key.heraliz_carte.ouvrir"},300); clics("voix",{"touche":"key.caracrea.voice.settings"},200); clics("groupes vocaux",{"ecran":"com.caracrea.client.gui.VoiceGroupsScreen"},200)
clics("informations",{"ecran":"fr.heraliz.interfaces.client.EcranInformations"},120,"discord")
# base : fondation et armoire, puis ses écrans et les coffres
for sl,o in (("hotbar.0","crac:building_plan"),("hotbar.1","crac:building_hammer"),("hotbar.2","crac:claim_block")): s.con(f"item replace entity @j {sl} with {o}")
for i in range(4): s.con(f"item replace entity @j inventory.{i} with heraliz_composants:brindilles 64")
s.con("item replace entity @j inventory.4 with heraliz_composants:planches 64","item replace entity @j inventory.5 with heraliz_composants:clou 64")
s.tp(X,Y,Z,60); s.plan("foundation"); s.viser(-1067.5,66,1257.5); s.att(6); s.gauche(40)
s.tp(-1067.5,67.1,1256.7,30); s.case(2); s.viser(-1066.5,67,1258.5); s.droit(60); s.case(8); s.e(pieces="base posée (FOUNDATION TWIG=1 attendu)")
clics("armoire",{"bloc":[-1067,67,1258]},400); clics("fiche technique",{"commande":"base info"},250)
s.tp(-1075.5,66,1250.5,40); s.con("gamemode creative @j"); s.att(10)
for i,(n,b) in enumerate((("malle","crac:malle_chantier"),("casier","crac:casier_metallique"),("caisse d'armes","crac:caisse_armes"),("coffre-fort","crac:coffre_fort"),("caisse en métal","crac:metal_crate"))):
    s.con(f"execute in minecraft:overworld run setblock -1077 67 {1249+i*2} {b}"); s.att(12)
s.con("gamemode survival @j"); s.att(10)
for i,n in enumerate(("malle","casier","caisse d'armes","coffre-fort","caisse en métal")): s.tp(-1075.5,66,1249.5+i*2,16); clics(n,{"bloc":[-1077,67,1249+i*2]},120)
s.con("give @j backpacked:backpack"); s.att(10); s.e(case=8); s.con("item replace entity @j hotbar.8 with backpacked:backpack"); s.att(10); s.droit(25); clics("sac à dos",{"appui":"key.backpack","ticks":3},200)
clics("inventaire",{"touche":"key.inventory"},250)
# atelier d'arme
s.con("clear @j","item replace entity @j hotbar.1 with tacz:modern_kinetic_gun{GunId:\"tacz:ak47\",GunCurrentAmmoCount:30,HasBulletInBarrel:1b,GunFireMode:\"AUTO\"}")
for n in ("muzzle_compensator_trident","muzzle_silencer_ursus","sight_t1","extended_mag_2"): s.con("give @j tacz:attachment{AttachmentId:\"tacz:%s\"}"%n)
for x in ("sticker_ace","sticker_reaper_holo","sticker_phoenix_gold","sticker_boom","sticker_wolf_foil","stattrack_module"): s.con("give @j heralisz_camo:"+x)
for c in ("crimson","navy","olive","sand","carbon","woodland","tiger","rust","toxic","gold"): s.con("camos ajouter @j "+c)
s.att(30); s.case(1); s.att(30); clics("atelier d'arme",{"ecran":"com.tacz.guns.client.gui.GunRefitScreen"},900)
# au spawn : marchands, table, recycleur, conteneur, planque, casino, caisse
s.con("gamemode spectator @j","execute in heralisz:spawn run tp @j -61 275 2 0 0"); s.att(100)
s.con("execute in heralisz:spawn run fill -68 264 -5 -54 264 9 minecraft:smooth_stone","execute in heralisz:spawn run fill -68 265 -5 -54 270 9 minecraft:air"); s.att(10)
s.tp(-61,265,2,40,0,0,'heralisz:spawn'); s.con("gamemode survival @j","op @j"); s.att(20)      # op : la zone d'essai est dans la région protégée du spawn
for n,x in (("mila",-65),("varga",-61),("batisseur",-57)): s.tp(x+.5,265,2,16,0,0,'heralisz:spawn'); s.e(commande="pnj creer "+n); s.att(24)
clics("boutique",{"commande":"boutique"},400); clics("hôtel des ventes",{"commande":"hdv"},400); clics("kits",{"commande":"kit"},250)
def bloc(nom,x,z,b,n):
    s.con(f"execute in heralisz:spawn run setblock {x} 265 {z} {b}"); s.att(12); s.tp(x+.5,265,z-1.5,14,0,20,'heralisz:spawn'); clics(nom,{"bloc":[x,265,z]},n)
bloc("table d'armurier",-66,7,"tacz:gun_smith_table",500); bloc("recycleur",-62,7,"heraliz_quetes:recycleur[facing=north]",350); bloc("conteneur T1",-59,7,"heraliz_loot:t1_bac_roulant",150); bloc("planque",-56,7,"cfm:safe_planque_1",150)
for nom,x in (("Mila",-65),("Varga",-61),("Bâtisseur",-57)): s.tp(x+.5,265,0.2,16,0,10,'heralisz:spawn'); clics("PNJ "+nom,{"entite":"heraliz_quetes:pnj","nom":nom},300)
s.con("heraliz givekey @j gemme 20"); clics("ouverture de caisse",{"console":"heraliz interface @j gemme"},250)
s.con("execute in heralisz:spawn run fill -68 265 4 -54 270 9 minecraft:air"); s.att(10)
for m,n in (("atm",300),("caisse",200),("blackjack",120),("roulette",120),("crash",100),("mines",120),("plinko",100),("course",100),("rotten",100),("portes_olympe",100),("bataille_navale",120),("pierre_feuille_ciseaux",120)):
    s.con("execute in heralisz:spawn run fill -68 265 5 -54 270 9 minecraft:air"); s.att(4); s.tp(-61,265,3.5,10,0,10,'heralisz:spawn'); s.con(f"execute in heralisz:spawn run setblock -61 265 6 heralizcasino:{m}"); s.att(14); clics("casino "+m,{"bloc":[-61,265,6]},n)
s.con("kill @j"); s.att(60); s.cap("z_mort"); s.e(reapparaitre=True); s.att(60); s.e(position="fin des clics"); s.cap("z_fin")
s.ecrire('ci_clics.json',"Gestes au hasard (clics, molette, glisser, saisie) dans une trentaine d'écrans, joueur sans droits : aucun ne doit planter. Lire les lignes « clics … » et « ERREUR CLIC » du journal (outils : scripts_ci/clics.py).",{"banc":True,"largeur":1280})
