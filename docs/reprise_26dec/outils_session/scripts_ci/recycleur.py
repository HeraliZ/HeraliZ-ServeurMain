"""ci_recycleur.json : le recycleur de la carte et celui du spawn, utilisés par un joueur sans droits ; puis le kit de départ."""
from commun import *
s=S(); s.att(60); s.fermer(20)
for f in ("passthrough deny","interact allow","use allow","chest-access allow","pvp allow"): s.con("rg flag __global__ -w dayz_map "+f)
s.con("cycle heure 12:00","difficulty peaceful","gamemode survival @j","effect give @j minecraft:resistance 1800 4 true","effect give @j minecraft:saturation 1800 4 true","clear @j")
s.tp(-1067.5,66,1254.5,260)
OBJ=('tacz:modern_kinetic_gun{GunId:"tacz:ak47",GunCurrentAmmoCount:0} 1','tacz:attachment{AttachmentId:"arkaniaz:1p87"} 1','tacz:ammo{AmmoId:"tacz:762x39"} 40','heraliz_composants:ferraille 5','tacz:modern_kinetic_gun{GunId:"tacz:m1911",GunCurrentAmmoCount:0} 1')
HB=[(441+66*i,888) for i in range(9)]; IN=[(198,342),(264,342),(330,342),(198,408),(264,408),(330,408)]
def donner():
    s.con("clear @j"); 
    for i,o in enumerate(OBJ): s.con(f"item replace entity @j hotbar.{i} with {o}")
    s.att(20)
def clic(p,n=5): s.E.append({"clic":list(p)}); s.att(n)
def essai(nom,bloc,duree):
    s.E.append({"bloc":bloc}); s.e(attendre_ecran="EcranRecycleur",max=100); s.att(20)
    s.E.append({"souris":list(HB[0])}); s.att(15); s.cap(nom+"1_apercu")
    for a,b in ((0,0),(4,1),(1,2),(2,3)): clic(HB[a]); clic(IN[b])
    s.E.append({"souris":[1700,960]}); s.att(20); s.cap(nom+"2_en_cours"); s.att(duree); s.cap(nom+"3_suite"); s.att(duree); s.cap(nom+"4_fin")
    clic((1134,474),20); s.cap(nom+"5_tout_pris"); s.fermer(20)
# 1. recycleur de la carte (partagé, +10 %, bourse de hérals)
s.con("execute in minecraft:overworld run setblock -1068 66 1257 heraliz_quetes:recycleur_carte[facing=north]"); donner()
s.tp(-1067.5,66,1255.0,20); s.viser(-1067.5,66.5,1257.2,10); s.e(vise="recycleur de la carte"); s.cap("a0_bloc"); essai("a",[-1068,66,1257],300)
s.E.append({"touche":"key.inventory"}); s.att(20); s.cap("a6_inventaire"); s.fermer(20)
# 2. recycleur du spawn
s.con("gamemode spectator @j","execute in heralisz:spawn run tp @j -61 275 2 0 0"); s.att(100)
s.con("execute in heralisz:spawn run fill -70 264 -6 -52 264 12 minecraft:smooth_stone","execute in heralisz:spawn run setblock -61 265 5 heraliz_quetes:recycleur[facing=north]"); s.att(20)
s.con("execute in heralisz:spawn run tp @j -60.5 265 2.6 0 0","gamemode survival @j"); s.att(30); donner()
s.viser(-60.5,265.5,5,10); s.e(vise="recycleur du spawn"); essai("b",[-61,265,5],200)
s.con("clear @j"); s.att(10); s.cmd("kit",40); s.e(attendre_ecran="EcranKits",max=60); s.att(20); s.cap("c1_kit"); s.fermer(20)
s.con("diag etat"); s.att(20)
s.ecrire('ci_recycleur.json',"Le recycleur de la carte et celui du spawn, utilisés par un joueur SANS droits : 2 armes, 1 viseur et 40 munitions recyclés, tout repris ; puis le kit de départ. Audit du 23/12 (l'ancien script cliquait aux anciennes positions de l'écran).",{"largeur":1920})
