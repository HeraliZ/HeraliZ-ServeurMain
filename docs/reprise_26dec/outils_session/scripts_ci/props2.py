"""Écrit ci_props_2.json et ci_props_2_avant.json : lots 8 et 9 des modèles du 24/12 dans le vrai jeu (caisse de largage, lanternes, barricade, lits, fenêtres, fûts, jarres, lustre, rochers, arcades, garde-corps)."""
from commun import S
s=S(); Y=-60; D='heraliz_decors:'; R='execute in minecraft:overworld run '
def bloc(x,y,z,b): s.con(f'{R}setblock {x} {y} {z} {b}')
def rempli(a,b,c,d,e,f,n): s.con(f'{R}fill {a} {b} {c} {d} {e} {f} minecraft:{n}')
s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 5000','weather clear','gamemode spectator @j','gamerule doMobSpawning false'); s.e(cacher_hud=True)
# caisse de largage, fermée et ouverte
s.tp(402,Y+2,303,60); s.con(f'{R}summon airstrike:supply_crate 400.5 {Y} 310.5 {{Landed:1b}}',f'{R}summon airstrike:supply_crate 405.5 {Y} 310.5 {{Landed:1b,OpenAt:0L}}'); s.att(60)
s.tp(398.6,Y+.6,305.6,24); s.viser(400.5,Y+.9,310.5,14); s.cap('q_caisse_fermee'); s.tp(403.6,Y+1.2,306,24); s.viser(405.5,Y+.6,310.5,14); s.cap('q_caisse_ouverte')
# lanternes, le jour et la nuit
s.tp(421,Y+1,306,50); rempli(416,Y,314,427,Y+3,314,'bricks'); rempli(416,Y-1,306,427,Y-1,314,'smooth_stone')
for i,n in enumerate(('lanterne_orientale','lanterne_fer')): bloc(420+2*i,Y+2,313,f'{D}{n}[facing=north,pose=mur]'); bloc(420+2*i,Y,312,f'{D}{n}[facing=north,pose=sol]')
s.tp(421.5,Y+.2,309.4,24); s.viser(421.5,Y+1.1,313.5,14); s.cap('q_lanternes'); s.con('time set 18000'); s.att(30); s.cap('q_lanternes_nuit'); s.con('time set 5000')
# barricade dans une fenêtre
s.tp(442,Y+1,306,50); rempli(438,Y,314,446,Y+3,314,'bricks'); rempli(441,Y+1,314,442,Y+2,314,'air')
for x in (441,442):
    for y in (Y+1,Y+2): bloc(x,y,314,f'{D}barricade[facing=north]')
s.tp(441,Y+.4,310,24); s.viser(442,Y+1.9,314,14); s.cap('q_barricade')
# lits superposés
s.tp(462,Y+1,306,50); rempli(456,Y-1,306,466,Y-1,316,'spruce_planks'); bloc(460,Y,310,D+'lit_superpose[facing=south,partie=tete]'); bloc(460,Y,311,D+'lit_superpose[facing=south,partie=pied]')
s.tp(463.6,Y+.6,313.4,24); s.viser(460.6,Y+.9,311,14); s.cap('q_lit')
# fenêtres ajourées
s.tp(482,Y+1,306,50)
for i,n in enumerate(('fenetre_moucharabieh_blanc','fenetre_moucharabieh','fenetre_claustra')):
    for y,p in enumerate(('bas','milieu','haut')): bloc(480+2*i,Y+y,311,f'{D}{n}[facing=north,partie={p}]')
s.tp(482.5,Y+.4,307,24); s.viser(482.5,Y+1.4,311,14); s.cap('q_fenetres'); s.tp(483.3,Y+.4,309.2,14); s.viser(483.9,Y+1.4,311,12); s.cap('q_fenetres_pres')
# fûts
s.tp(502,Y+1,306,50); rempli(498,Y-1,306,506,Y-1,315,'smooth_stone'); bloc(502,Y,311,D+'fut_radioactif[facing=north]'); bloc(504,Y,310,D+'fut_renverse[facing=north]')
s.tp(502.6,Y+.1,307.6,24); s.viser(503.3,Y+.4,311,14); s.cap('q_futs')
# jarres
s.tp(522,Y+1,306,50); rempli(516,Y-1,304,530,Y-1,316,'sandstone')
for x,b in ((520,'petite_jarre'),(521,'jarre[taille=petit]'),(522,'jarre[taille=moyen]'),(523,'jarre[taille=grand]')): bloc(x,Y,310,D+b)
s.tp(522,Y+.1,307.2,24); s.viser(522,Y+.4,310.5,14); s.cap('q_jarres')
# lustre
s.tp(544,Y+1,306,50); rempli(540,Y+4,306,549,Y+4,316,'spruce_planks'); rempli(540,Y,316,549,Y+4,316,'spruce_planks'); bloc(544,Y+3,311,D+'lustre_oriental')
s.tp(544.5,Y+1.2,308.6,24); s.viser(544.5,Y+3.2,311.5,14); s.cap('q_lustre')
# rochers
s.tp(562,Y+1,306,50)
for x,t in ((560,'grand'),(562,'moyen'),(564,'petit')): bloc(x,Y,310,f'{D}rocher[taille={t}]')
s.tp(561.6,Y+.2,307,24); s.viser(561.8,Y+.3,310.5,14); s.cap('q_rochers')
# arcades
s.tp(584,Y+1,305,50); rempli(576,Y-1,302,596,Y-1,316,'sandstone')
for k,c in enumerate(('sable','blanc')):
    x=580+6*k
    for r,y in (('haut',Y+2),('milieu',Y+1),('bas',Y)):
        for i,cote in enumerate(('gauche','droite')): bloc(x+i,y,311,f'{D}grande_arcade_{c}[axis=x,cote={cote},rang={r}]')
s.tp(584.5,Y+.6,305.4,24); s.viser(584.5,Y+1.5,311,14); s.cap('q_arcades')
# garde-corps sombre
rempli(616,Y,310,622,Y,313,'smooth_stone'); s.tp(619.5,Y+1.2,305,50)
P={(x,310) for x in range(616,623)}|{(616,z) for z in range(310,314)}|{(622,z) for z in range(310,314)}
for x,z in sorted(P): bloc(x,Y+1,z,f'{D}garde_corps[north={str(z==310).lower()},west={str(x==616).lower()},east={str(x==622).lower()}]')
s.tp(617.6,Y+1.2,308,24); s.viser(619.2,Y+1.5,310.5,12); s.cap('p_garde_corps_pres')
fin=list(s.E)
s.ecrire('ci_props_2.json',"Lots 8 et 9 des modèles refaits le 24/12 (maquettes/modeles_24dec), photographiés dans le vrai jeu.",{"monde":"plat","vue":6,"largeur":1920,"modeles":"maquettes/modeles_24dec/assets"})
s.E=fin; s.ecrire('ci_props_2_avant.json',"Les mêmes vues que ci_props_2.json avec les modèles d'aujourd'hui.",{"monde":"plat","vue":6,"largeur":1920})
