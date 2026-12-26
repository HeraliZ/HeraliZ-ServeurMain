"""Écrit ci_modeles.json : modèles 3D proposés (maquettes/modeles_24dec) et impacts de balle, photographiés dans le vrai jeu."""
from commun import S
s=S(); Y=-60
s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 5000','weather clear','gamemode survival @j','effect give @j minecraft:resistance infinite 4 true','clear @j','gamerule doMobSpawning false')
s.tp(160,Y,200,60)
# --- impacts : un pan de mur par matière, vu de 2,4 blocs, puis de biais
M=[('pierre','stone_bricks'),('beton','gray_concrete'),('bois','spruce_planks'),('metal','iron_block'),('verre','light_gray_stained_glass'),('terre','dirt'),('gres','smooth_sandstone')]
for i,(n,b) in enumerate(M): s.con(f'execute in minecraft:overworld run fill {150+5*i} {Y} 210 {153+5*i} {Y+3} 210 minecraft:{b}')
s.con('item replace entity @j hotbar.0 with tacz:modern_kinetic_gun{GunId:"tacz:m4a1",GunCurrentAmmoCount:31,GunFireMode:"SEMI",HasBulletInBarrel:1b}'); s.att(40)
for i,(n,b) in enumerate(M):
    x=152+5*i; s.tp(x,Y,207.6,16); s.case(0); s.att(14)
    for dx,dy in ((-.55,.35),(.1,.5),(.6,.1),(-.2,-.1),(.3,-.35)): s.e(viser=[round(x+dx,2),Y+1.62+dy,210]); s.att(4); s.gauche(6,2)
    s.case(8); s.e(cacher_hud=True); s.viser(x,Y+1.75,210,12); s.cap('impact_'+n)
    if n=='pierre': s.tp(x-1.6,Y,208.6,8); s.viser(x+.1,Y+1.7,210,8); s.cap('impact_pierre_biais')
    s.e(cacher_hud=False); s.con('item replace entity @j hotbar.0 with tacz:modern_kinetic_gun{GunId:"tacz:m4a1",GunCurrentAmmoCount:31,GunFireMode:"SEMI",HasBulletInBarrel:1b}')
# murs de base : droit puis en biais
s.con(f'execute in minecraft:overworld run cracbuild pieces 140 {Y} 240 stone'); s.att(70)
X,Z=140,240; SOL=Y+1
def base(n,x,z,ax,az):
    s.tp(x,Y,z,16); s.case(0); s.att(14)
    for d in (-.35,0,.35): s.viser(ax,SOL+1.3+d,az,5); s.gauche(6,2)
    s.case(8); s.e(cacher_hud=True); s.viser(ax,SOL+1.3,az,10); s.cap('impact_base_'+n); s.e(cacher_hud=False)
base('droit',X+27.9,Z+1.5,X+29.9,Z+1.5); base('biais',197.1,236.7,195.05,237.02)
# --- modèles posés : (nom, blocs [(dx, dy, dz, état)], caméra (dx, dy, dz), regard (dx, dy, dz))
POSES=[('recycleur_carte',[(0,0,0,'heraliz_quetes:recycleur_carte[facing=north,marche=false]')]),
       ('recycleur_carte_marche',[(0,0,0,'heraliz_quetes:recycleur_carte[facing=north,marche=true]')]),
       ('recycleur_spawn',[(0,0,0,'heraliz_quetes:recycleur[facing=north]')])]
s.con('gamemode spectator @j'); s.e(cacher_hud=True)
for i,(n,l) in enumerate(POSES):
    x,z=170+8*i,260
    for dx,dy,dz,b in l: s.con(f'execute in minecraft:overworld run setblock {x+dx} {Y+dy} {z+dz} {b}')
    s.tp(x+2.6,Y-.1,z-2.4,18); s.viser(x+.9,Y+1.0,z+.5,14); s.cap('m_'+n)
    s.tp(x+.6,Y+1.4,z-1.9,10); s.viser(x+1.0,Y+.7,z+.5,10); s.cap('m_'+n+'_dessus')
BOITES=['nourriture3_loot_nourriture_1','nourriture3_loot_nourriture_2','nourriture4_loot_nourriture_3','nourriture2_loot_nourriture_4','nourriture1_loot_nourriture_10','soins1_loot_medical_1','soins2_loot_medical_3','soins3_loot_medical_2','munitions1_loot_munitions_1','munitions1_loot_munitions_2','munitions2_loot_munitions_3','munitions2_loot_munitions_5','munitions3_loot_munitions_4','munitions4_loot_munitions_6','munitions5_loot_munitions_7','munitions6_loot_munitions_8']
for i,b in enumerate(BOITES): s.con(f'execute in minecraft:overworld run setblock {200+(i%8)} {Y} {258+(i//8)*2} heraliz_loot:{b}[facing=south]')
for k in range(2): s.tp(202+4*k,Y+1.2,255.6,18); s.viser(202+4*k,Y,258.6,16); s.cap(f'm_boites_{k+1}')
s.tp(203.5,Y+.6,263.4,18); s.viser(203.5,Y+.1,260.5,14); s.cap('m_boites_3')
# --- C4 et charge explosive, posées sur un mur puis au sol
s.e(cacher_hud=False); s.con('gamemode survival @j','clear @j',f'execute in minecraft:overworld run fill 210 {Y} 262 216 {Y+3} 262 minecraft:stone_bricks'); s.tp(212.5,Y,260.2,16)
for n in ('c4','explosive_charge'):
    s.con(f'item replace entity @j hotbar.0 with crac:{n} 4'); s.case(0); s.att(14); s.cap('m_main_'+n)
    s.viser(212.5+(1.2 if n!='c4' else 0),Y+1.7,262,10); s.droit(8); s.case(8); s.e(cacher_hud=True); s.att(4); s.cap('m_pose_'+n); s.e(cacher_hud=False)
s.att(20)
# --- dans l'inventaire et en main
s.con('gamemode survival @j','clear @j','give @j heraliz_quetes:recycleur','give @j heraliz_quetes:recycleur_carte'); s.att(20); s.e(cacher_hud=False)
s.tp(160,Y,200,10); s.case(0); s.cap('m_main'); s.touche('key.inventory',25); s.cap('m_inventaire'); s.fermer(8)
fin=list(s.E)
s.ecrire('ci_modeles.json',"Modèles 3D proposés le 24/12 (maquettes/modeles_24dec) et impacts de balle, photographiés dans le vrai jeu.",options={"monde":"plat","vue":6,"largeur":1920,"textures_bases":"maquettes/bases_v4/assets","modeles":"maquettes/modeles_24dec/assets"})
s.E=fin
s.ecrire('ci_modeles_avant.json',"Les mêmes vues que ci_modeles.json avec les modèles d'aujourd'hui, pour comparer.",options={"monde":"plat","vue":6,"largeur":1920})
