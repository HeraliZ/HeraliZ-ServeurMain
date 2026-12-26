"""Écrit ci_pieces.json : les pièces de Rust du 23/12 (escalier en U, colimaçon, trappe, garage, cadre, muret), vues et essayées."""
import math
from commun import S
s=S(); s.e(cacher_hud=False)
X,Y,Z=140,-60,200; SOL=Y+1          # pos de /cracbuild : bloc d'air au-dessus du sol ; on marche à Y+1
s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 6000','weather clear','gamemode survival @j','effect give @j minecraft:resistance infinite 4 true','clear @j')
s.tp(X+20,Y,Z+16,40)
s.con(f'execute in minecraft:overworld run cracbuild pieces {X} {Y} {Z} wood'); s.att(60)
s.e(cacher_hud=True); s.att(4)
def photo(n,x,y,z,ax,ay,az): s.con('gamemode spectator @j'); s.tp(x,y,z,12); s.viser(ax,ay,az,10); s.cap(n); s.con('gamemode survival @j'); s.att(4)
def vues(t):
    photo(f'{t}_u',X-3.5,Y+3.6,Z+9.5,X+1.8,Y+1.6,Z+2.2); photo(f'{t}_colimacon',X+6.5,Y+3.6,Z+9.5,X+11.8,Y+1.6,Z+2.2)
    photo(f'{t}_u_dessus',X+3.4,Y+7.4,Z+4.6,X+1.3,Y+2.2,Z+1.2); photo(f'{t}_colimacon_dessus',X+13.4,Y+7.4,Z+4.6,X+11.3,Y+2.2,Z+1.2)
    photo(f'{t}_trappe',X+24.5,Y+7.2,Z+7.5,X+21.5,Y+3.6,Z+1.5); photo(f'{t}_garage',X+34.2,Y+2.6,Z+8.5,X+31.4,Y+2.1,Z+3)
    photo(f'{t}_cadre',X+45.2,Y+3.2,Z+8.0,X+41.5,Y+1.9,Z+1.5); photo(f'{t}_tourne',X+50.2,Y+6.5,Z+4.2,X+53.5,Y+2.6,Z-2.0)
def libres(t):      # les trois escaliers sans murs (cracbuild pieces : X+62, X+68, X+74)
    for i,n in enumerate(('u','colimacon','l')): x=X+62+6*i; photo(f'{t}_{n}_libre',x-2.1,Y+4.1,Z+6.2,x+1.6,Y+2.1,Z+1.4)
vues('bois'); libres('bois')
# escaliers : monter comme un joueur (avancer vers le nord, à l'est sur le palier, revenir vers le sud)
def monter(n,x0,palier=1.5):
    s.tp(x0+.8,SOL,Z+5.2,20,180,0); s.e(position=n+' en bas'); s.e(regard=[180,20]); s.att(3)
    s.e(maintenir='key.forward',ticks=34); s.att(40); s.e(position=n+' palier (attendu %.3f)'%(SOL+palier)); s.cap(n+'_palier')
    s.e(regard=[-90,20]); s.att(3); s.e(maintenir='key.forward',ticks=18); s.att(24)
    s.e(regard=[0,20]); s.att(3); s.e(maintenir='key.forward',ticks=26); s.att(34); s.e(position=n+' en haut (attendu %.2f)'%(SOL+3)); s.cap(n+'_haut')
monter('u',X); monter('colimacon',X+10,1.125)
# trappe : ouvrir d'en bas, grimper, fermer d'en haut, rouvrir, redescendre
def trappe(n,cx,cz,lacet,recul=.28):
    a=math.radians(lacet); dx,dz=-math.sin(a),math.cos(a)      # direction du regard vers l'échelle
    s.tp(round(cx-dx*recul,3),SOL,round(cz-dz*recul,3),20,lacet,-60); s.e(position=n+' en bas')
    s.viser(cx,SOL+2.81,cz,10); s.e(vise=n+' battant'); s.cap(n+'_fermee'); s.droit(14); s.cap(n+'_ouverte')
    s.e(regard=[lacet,0]); s.att(3); s.e(maintenir='key.forward',ticks=38); s.att(15); s.e(position=n+' au milieu'); s.att(45); s.e(position=n+' en haut (attendu %.2f)'%(SOL+3))
    s.viser(round(cx-dx*.47,3),SOL+3.5,round(cz-dz*.47,3),10); s.e(vise=n+' battant levé'); s.cap(n+'_haut'); s.droit(14); s.cap(n+'_refermee')
    s.e(regard=[lacet+180,30]); s.att(3); s.e(maintenir='key.forward',ticks=9); s.att(16); s.e(position=n+' sur le battant fermé (attendu %.2f)'%(SOL+3))
trappe('trappe',X+21.5,Z+1.5,180)
trappe('trappe_tournee',X+53.549,Z-2.049,-120)
# porte de garage : fermée on ne passe pas, ouverte on passe, on la referme de l'intérieur
s.tp(X+31.5,SOL,Z+5.2,20,180,0); s.e(maintenir='key.forward',ticks=24); s.att(30); s.e(position='garage fermé (attendu z >= %.2f)'%(Z+3.3))
s.viser(X+31.5,SOL+1.4,Z+3,10); s.e(vise='rideau'); s.cap('garage_ferme'); s.droit(14); s.cap('garage_ouvert')
s.e(regard=[180,0]); s.att(3); s.e(maintenir='key.forward',ticks=22); s.att(28); s.e(position='garage passé (attendu z < %.2f)'%(Z+2.6))
s.viser(X+31.5,SOL+2.2,Z+3,10); s.e(vise='caisson'); s.droit(14); s.cap('garage_referme'); s.e(regard=[0,0]); s.att(3); s.e(maintenir='key.forward',ticks=22); s.att(28); s.e(position='garage refermé (attendu z <= %.2f)'%(Z+2.7))
# muret : sauter dessus ; cadre : passer
s.tp(X+41.5,SOL,Z+4.6,20,180,0); s.e(maintenir='key.forward',ticks=24); s.att(30); s.e(position='cadre passé (attendu z < %.2f)'%(Z+2.0))
s.e(regard=[-90,10]); s.att(3); s.e(maintenir=['key.forward','key.jump'],ticks=26); s.att(34); s.e(position='par-dessus le muret (attendu x > %.2f)'%(X+43))
# tourner une pièce posée, au marteau (staff en créatif : ces bâtiments n'ont pas de clan) : la roue, puis trois clics
s.e(cacher_hud=False); s.con('gamemode creative @j','clear @j','item replace entity @j hotbar.1 with crac:building_hammer'); s.att(20); s.case(1)
def tourner(n,x,y,z,ax,ay,az,fois):
    s.tp(x,y,z,20)
    for i in range(fois):
        s.viser(ax,ay,az,12); s.e(pieces=f'{n} avant le tour {i+1}'); s.e(roue='tenir'); s.droit(12,24)
        if i==0: s.cap(f'tourner_roue_{n}')
        s.e(roue='5'); s.att(24); s.cap(f'tourner_{n}_{i+1}')
tourner('u',X+1.5,SOL,Z+4.6,X+.7,SOL+.34,Z+1.75,1)
tourner('trappe',X+20.7,SOL,Z+4.6,X+21.5,SOL+2.85,Z+.6,2)
# barreaux et vitre d'une fenêtre (murs ouest des deux escaliers), puis la roue du marteau dessus
s.con('item replace entity @j hotbar.2 with crac:metal_window 2','item replace entity @j hotbar.3 with crac:glass_window 2'); s.att(10)
s.tp(X-2.2,Y,Z+4.5,20); s.case(2); s.viser(X+.05,SOL+1.5,Z+4.5,12); s.e(vise='ouverture de la fenetre (rien attendu : on vise au travers)'); s.droit(20); s.case(8); s.cap('fenetre_barreaux')
s.tp(X+7.8,Y,Z+4.5,20); s.case(3); s.viser(X+10.05,SOL+1.5,Z+4.5,12); s.droit(20); s.case(8); s.cap('fenetre_vitre')
s.case(1); s.viser(X+9.98,SOL+.8,Z+4.5,12); s.e(roue='tenir'); s.droit(12,24); s.cap('roue_fenetre'); s.fermer(10)
s.con('gamemode survival @j','clear @j'); s.e(cacher_hud=True); s.att(4)
# les autres paliers
for t in ('stone','metal','armored','twig'):
    s.con(f'execute in minecraft:overworld run cracbuild tier {X+28} {Y} {Z} 60 {t}'); s.att(50); vues(t)
    if t=='stone': s.con(f'execute in minecraft:overworld run cracbuild tier {X+68} {Y} {Z} 30 {t}'); s.att(50); libres(t)
# la roue du plan, avec toutes les pièces
s.e(cacher_hud=False); s.tp(X+20,Y,Z+16,20); s.con('item replace entity @j hotbar.0 with crac:building_plan','give @j heraliz_composants:brindilles 64'); s.att(20); s.case(0); s.cap('plan_en_main')
s.e(roue='tenir'); s.droit(12,24); s.cap('roue_plan'); s.fermer(10)
for p in ('u_stairs','garage_door','floor_hatch','spiral_stairs'): s.plan(p); s.att(12); s.cap('plan_'+p)
s.ecrire('ci_pieces.json',"Pièces de Rust du 23/12 : photos par palier, montée des escaliers, trappe et porte de garage ouvertes et fermées (outils : scripts_ci/pieces.py).",{"monde":"plat","vue":8,"largeur":1920,"textures_bases":"maquettes/bases_v4/assets"})
