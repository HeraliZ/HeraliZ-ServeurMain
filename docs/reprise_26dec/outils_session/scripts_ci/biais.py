"""Écrit ci_biais.json : longer un mur en biais (carré collé à un triangle) en poussant dedans, monter à une trappe sans la viser bien en face."""
import math
from commun import S
s=S(); X,Y,Z=140,-60,200; SOL=Y+1
s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 6000','weather clear','gamemode survival @j','effect give @j minecraft:resistance infinite 4 true','clear @j')
s.tp(X+20,Y,Z+16,40); s.con(f'execute in minecraft:overworld run cracbuild pieces {X} {Y} {Z} stone'); s.att(60)
# bord, sens, départ x z, lacet (35 degrés dans le mur), arrivée avec la glissade (x z, blocs le long du mur), arrivée sans
DEP="""0 1 194.923 195.830 5.00 195.989 197.888 2.31 194.863 196.263 0.34
0 -1 196.073 197.822 115.00 194.675 195.779 2.47 195.113 196.550 1.58
1 1 195.670 199.325 95.00 193.467 200.446 2.47 195.300 199.300 0.31
1 -1 193.678 200.475 -155.00 195.752 199.130 2.47 194.950 199.613 1.53
3 1 191.428 196.577 -85.00 193.631 195.455 2.47 191.700 196.638 0.21
3 -1 193.420 195.427 25.00 191.346 196.772 2.47 192.148 196.325 1.55"""
for i,l in enumerate(DEP.split('\n')):
    b,k,x,z,a,gx,gz,gl,sx,sz,sl=[float(v) for v in l.split()]
    s.tp(x,Y,z,20,a,10); s.e(regard=[a,10]); s.att(4); s.e(position=f'biais {i} depart')
    if i==0: s.cap('biais_depart')
    s.e(maintenir='key.forward',ticks=14); s.att(26); s.e(position=f'biais {i} arrivee (attendu {gx:.2f} {gz:.2f}, {gl} blocs ; avant : {sx:.2f} {sz:.2f}, {sl} bloc)')
    if i==0: s.cap('biais_arrivee')
# longue marche en poussant dans le mur, dans les deux sens, courir et sauter
s.tp(191.428,Y,196.577,20,-85,10); s.e(regard=[-85,10]); s.att(4); s.e(maintenir=['key.forward','key.sprint','key.jump'],ticks=16); s.att(24); s.e(position='biais course et sauts (x attendu > 193)')
# trappe : ouvrir, puis monter en visant de 18 degrés à côté de l'échelle
def trappe(n,cx,cz,lacet,ecart):
    a=math.radians(lacet); dx,dz=-math.sin(a),math.cos(a)
    s.tp(round(cx-dx*.28,3),SOL,round(cz-dz*.28,3),20,lacet,-60); s.e(regard=[lacet+ecart,0]); s.att(3); s.e(maintenir='key.forward',ticks=42); s.att(18); s.e(position=n+' au milieu'); s.att(46); s.e(position=n+' en haut (attendu %.2f)'%(SOL+3))
cx,cz=X+21.5,Z+1.5
s.tp(cx,SOL,cz+.28,20,180,-60); s.viser(cx,SOL+2.81,cz,10); s.droit(14)
trappe('trappe droite, 18 deg a cote',cx,cz,180,18); trappe('trappe droite, 18 deg de l autre cote',cx,cz,180,-18); trappe('trappe droite, en face',cx,cz,180,0)
cx,cz=X+53.549,Z-2.049; a=math.radians(-120)
s.tp(round(cx+math.sin(a)*.28,3),SOL,round(cz-math.cos(a)*.28,3),20,-120,-60); s.viser(cx,SOL+2.81,cz,10); s.droit(14)
trappe('trappe tournee, 18 deg a cote',cx,cz,-120,18); trappe('trappe tournee, 18 deg de l autre cote',cx,cz,-120,-18); trappe('trappe tournee, en face',cx,cz,-120,0)
# trous de balle : mur droit (case du garage, face ouest) puis mur en biais, vus de près
s.con('clear @j','item replace entity @j hotbar.0 with tacz:modern_kinetic_gun{GunId:"tacz:m4a1",GunCurrentAmmoCount:30,GunFireMode:"SEMI",HasBulletInBarrel:1b}'); s.att(30); s.case(0); s.att(20)
def tirer(n,x,z,ax,ay,az):
    s.tp(x,Y,z,20); s.con('gamemode survival @j'); s.viser(ax,ay,az,12); s.e(vise=n)
    for i in range(3): s.viser(ax,ay+.35*(i-1),az,6); s.gauche(8,2)
    s.viser(ax,ay,az,6); s.cap('impacts_'+n)
tirer('mur_droit',X+27.6,Z+1.5,X+29.9,SOL+1.3,Z+1.5)
def milieu(x0,z0,x1,z1): return (x0+x1)/2,(z0+z1)/2
tirer('mur_biais',round(196.073+1.2,3),round(196.826-.2,3),195.05,SOL+1.3,197.02)
s.ecrire('ci_biais.json',"Mur en biais (carré collé à un triangle) longé en poussant dedans, et trappe montée sans viser bien en face : positions du vrai joueur, à comparer aux attendues (24/12).",options={"monde":"plat","vue":6,"largeur":1280,"textures_bases":"maquettes/bases_v4/assets"})
