"""Écrit ci_props.json : props de la carte refaits (maquettes/modeles_24dec), photographiés dans le vrai jeu, de près et à 15 blocs."""
from commun import S
s=S(); Y=-60
s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 5000','weather clear','gamemode spectator @j','gamerule doMobSpawning false'); s.e(cacher_hud=True)
D='heraliz_decors:'
# un petit bâtiment ouvert pour les lampes
s.tp(300,Y+2,300,60)
s.con(f'execute in minecraft:overworld run fill 300 {Y+4} 310 309 {Y+4} 316 minecraft:spruce_planks',f'execute in minecraft:overworld run fill 300 {Y} 316 309 {Y+4} 316 minecraft:spruce_planks')
for i,t in enumerate(('petit','moyen','grand')): s.con(f'execute in minecraft:overworld run setblock {302+3*i} {Y+3} 313 {D}lampe_suspendue[taille={t}]')
s.tp(305.5,Y+1,308.5,40); s.viser(305.5,Y+3.1,313.5,20); s.cap('p_lampes'); s.tp(305.5,Y+1.3,311.6,20); s.viser(305.5,Y+3.4,313.5,16); s.cap('p_lampe_pres')
# garde-corps : un balcon
s.con(f'execute in minecraft:overworld run fill 316 {Y} 310 322 {Y} 313 minecraft:smooth_stone')
def etat(x,z,X,Z): return ','.join(f'{n}={"true" if v else "false"}' for n,v in (('east',(x+1,z) in P),('north',(x,z-1) in P),('south',(x,z+1) in P),('west',(x-1,z) in P)))
P={(x,310) for x in range(316,323)}|{(316,z) for z in range(310,314)}|{(322,z) for z in range(310,314)}
for x,z in sorted(P): s.con(f'execute in minecraft:overworld run setblock {x} {Y+1} {z} {D}garde_corps[north={str(z==310).lower()},west={str(x==316).lower()},east={str(x==322).lower()}]')
s.tp(319.5,Y+1.2,305,24); s.viser(319.5,Y+1.4,311,14); s.cap('p_garde_corps'); s.tp(317.6,Y+1.2,308,14); s.viser(319.2,Y+1.5,310.5,12); s.cap('p_garde_corps_pres')
# grillages : une clôture qui tourne
P={(x,312) for x in range(328,337)}|{(336,z) for z in range(306,313)}
for x,z in sorted(P): e=etat(x,z,0,0)+f',poteau={str(x%3==0 and z%3==0).lower()}'; s.con(f'execute in minecraft:overworld run setblock {x} {Y} {z} {D}grillage[{e}]',f'execute in minecraft:overworld run setblock {x} {Y+1} {z} {D}grillage_haut[{e}]')
s.tp(331.5,Y+.6,306,24); s.viser(332.5,Y+1.1,312.5,14); s.cap('p_grillage'); s.tp(331.5,Y+.4,309.8,14); s.viser(332,Y+1.2,312.5,12); s.cap('p_grillage_pres'); s.tp(331.5,Y+1,294,24); s.viser(332,Y+1,312,12); s.cap('p_grillage_loin')
# gravats : un éboulis
import random; random.seed(3)
for x in range(342,348):
    for z in range(308,313): s.con(f'execute in minecraft:overworld run setblock {x} {Y} {z} {D}gravats[taille={random.choice(("petit","petit","moyen","grand"))}]')
s.tp(345,Y+1.4,303.5,24); s.viser(345,Y+.3,310,14); s.cap('p_gravats'); s.tp(343.6,Y+.7,306.2,14); s.viser(344.6,Y+.2,309,12); s.cap('p_gravats_pres')
import copy
fin=list(s.E)
s.ecrire('ci_props.json',"Props de la carte refaits le 24/12 (maquettes/modeles_24dec), photographiés dans le vrai jeu.",{"monde":"plat","vue":6,"largeur":1920,"modeles":"maquettes/modeles_24dec/assets"})
s.E=fin
s.ecrire('ci_props_avant.json',"Les mêmes vues que ci_props.json avec les modèles d'aujourd'hui, pour comparer.",{"monde":"plat","vue":6,"largeur":1920})
