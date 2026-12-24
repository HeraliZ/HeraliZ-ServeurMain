"""ci_skins.json : skins d'armes et de couteaux en main, dans l'inventaire et chez un autre joueur, dans le vrai jeu."""
from commun import S
import sys
s=S(); Y=-60
s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 5000','weather clear','gamemode survival @j','effect give @j minecraft:resistance infinite 4 true','clear @j')
s.tp(160,Y,200,60)
s.con(f'execute in minecraft:overworld run fill 154 {Y} 206 166 {Y+5} 206 minecraft:gray_concrete')
CAMOS=[('gold','or'),('diamond','diamant'),('damascus','damascus'),('rubis','rubis'),('abysses','abysses'),('phenix','phenix'),('galaxy','galaxie'),('dragon','dragon'),('obsidian','obsidienne'),('liquid_chrome','chrome'),('dark_aether','dark_aether'),('dark_matter','dark_matter')]
arme='tacz:modern_kinetic_gun{GunId:"tacz:%s",GunCurrentAmmoCount:30,GunFireMode:"SEMI",HasBulletInBarrel:1b%s}'
# un premier passage dans l'inventaire : tous les dessins demandés se fabriquent
for i,(c,n) in enumerate(CAMOS[:9]): s.con(f'item replace entity @j hotbar.{i} with '+arme%('m4a1' if i%2 else 'ak47',',HeraliszCamo:"%s"'%c))
s.att(40); s.touche('key.inventory',60); s.cap('s_inventaire'); s.fermer(10)
# (cacher l'interface cache aussi l'arme en main)
def tenir(o,n,att=46):
    s.con('item replace entity @j hotbar.0 with '+o); s.case(0); s.att(att); s.cap('s_'+n); s.e(ips=n)
s.con('item replace entity @j hotbar.0 with '+arme%('m4a1','')); s.case(0); s.att(60); s.cap('s_00_sans'); s.e(ips='sans skin')
for c,n in CAMOS: tenir(arme%('m4a1',',HeraliszCamo:"%s"'%c),n)
for k in ('karambit__doppler_ruby','karambit__case_hardened','m9__damascus_steel','butterfly__doppler_sapphire','karambit__gamma_emerald'): tenir('tacz:modern_kinetic_gun{GunId:"heralisz_skins:%s"}'%k,k.split('__')[0]+'_'+k.split('__')[1])
# de nuit : seuls les skins lumineux éclairent
s.con('time set 18000'); s.att(20)
for c,n in (('gold','or'),('phenix','phenix')): tenir(arme%('ak47',',HeraliszCamo:"%s"'%c),n+'_nuit')
s.con('time set 5000')
s.ecrire('ci_skins.json',"Skins refaits le 24/12 (dessins plus légers) : en main, dans l'inventaire et de nuit, dans le vrai jeu.",{"monde":"plat","vue":6,"largeur":1920})
