"""ci_corps_arme.json : le corps d'un joueur armé vu de l'extérieur (vue de dos puis de face), animation d'origine de TaCZ puis la nôtre."""
from commun import S
s=S(); Y=-60
A='item replace entity @j weapon.mainhand with tacz:modern_kinetic_gun{GunId:"tacz:m4a1",GunCurrentAmmoCount:30,GunFireMode:"AUTO",HasBulletInBarrel:1b}'
P='item replace entity @j weapon.mainhand with tacz:modern_kinetic_gun{GunId:"tacz:glock_17",GunCurrentAmmoCount:17,GunFireMode:"SEMI",HasBulletInBarrel:1b}'
s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 5000','weather clear','gamemode adventure @j','gamerule doMobSpawning false'); s.e(cacher_hud=True); s.tp(500,Y,500,60)
s.e(case=0); s.att(10); s.touche('key.togglePerspective',10); s.touche('key.togglePerspective',20)
for m in ('origine','maillage'):
    s.e(commande='dessinarmes '+m); s.att(20)
    for n,arme in (('m4',A),('glock',P)):
        s.tp(500,Y,500,20); s.con(arme); s.att(50); s.E.append({"regard":[0,0]}); s.att(30); s.cap(f'{m}_{n}_repos')
        s.e(maintenir="key.forward",ticks=50); s.att(30); s.cap(f'{m}_{n}_marche'); s.att(40)
        s.e(maintenir=["key.forward","key.sprint"],ticks=50); s.att(30); s.cap(f'{m}_{n}_course'); s.att(40)
        s.e(appui="key.tacz.aim.desc",ticks=50); s.att(30); s.cap(f'{m}_{n}_visee'); s.att(40)
        s.e(maintenir="key.sneak",ticks=50); s.att(30); s.cap(f'{m}_{n}_accroupi'); s.att(40)
        s.E.append({"regard":[60,-25]}); s.att(6); s.cap(f'{m}_{n}_tourne'); s.att(30); s.cap(f'{m}_{n}_tourne_fin'); s.E.append({"regard":[0,0]}); s.att(20)
        s.e(case=3); s.att(5); s.cap(f'{m}_{n}_range'); s.att(30); s.e(case=0); s.att(40)
s.e(commande='dessinarmes serveur'); s.att(10)
s.ecrire('ci_corps_arme.json',"Corps d'un joueur armé vu de l'extérieur : animation d'origine de TaCZ, puis celle qui n'est plus relancée à chaque image (24/12). Les images des deux doivent être les mêmes.",{"monde":"plat","vue":6,"largeur":1280})
