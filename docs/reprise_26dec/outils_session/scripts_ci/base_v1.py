"""Écrit outils/capture/scripts/ci_base.json : bâtir une base comme un joueur sans droits, puis l'attaquer avec un autre camp."""
import json
D='/home/user/HeraliZ-ServeurMain/outils/capture/scripts/'
E=[]
def e(**k): E.append(k)
def att(n): e(attendre=n)
def con(c): e(console=c)
def tp(x,y,z,n=25): con(f'execute in minecraft:overworld run tp @j {x} {y} {z} 0 0'); att(n)
def viser(x,y,z,n=14): E.append({"viser":[x,y,z]}); att(n)
def gauche(n=30): e(appui="key.attack",ticks=2); att(n)
def droit(n=30,t=2): e(appui="key.use",ticks=t); att(n)
def cap(n): e(capture=n)
def pieces(n): e(pieces=n)
def vise(n): e(vise=n)
def case(n): e(case=n); att(8)
def plan(p): E.append({"case":0}); E.append({"plan":p,"rotation":0}); att(8)
def cmd(c,n=60): e(commande=c); att(n)

SOL=66            # le joueur debout dans l'herbe ; dalle des fondations à 67
X=-1067.5
att(60); e(fermer=True); att(20)
for f in ("passthrough deny","interact allow","use allow","chest-access allow","pvp allow"): con("rg flag __global__ -w dayz_map "+f)
con("cycle heure 12:00"); con("gamemode survival @j"); con("effect give @j minecraft:resistance 1800 4 true"); con("effect give @j minecraft:saturation 1800 4 true")
con("clear @j"); con("clan admin argent @j 20000")
tp(X,SOL,1254.5,300)
# clan fondé par l'écran, comme un joueur
e(commande="clan creer"); e(attendre_ecran="ClanCreateScreen",max=200); att(20)
e(champ=0,valeur="HZT"); e(champ=1,valeur="Essai Auto"); att(10); e(bouton="Fonder le clan"); att(80); e(fermer=True); att(20)
con("clear @j")
for s,o in (("hotbar.0","crac:building_plan"),("hotbar.1","crac:building_hammer"),("hotbar.2","crac:claim_block"),("hotbar.3","crac:malle_chantier"),
            ("hotbar.4","crac:coeur_clan"),("hotbar.5","crac:c4 6")): con(f"item replace entity @j {s} with {o}")
for i in range(6): con(f"item replace entity @j inventory.{i} with heraliz_composants:brindilles 64")
for i in (6,7): con(f"item replace entity @j inventory.{i} with heraliz_composants:planches 64")
con("item replace entity @j inventory.8 with heraliz_composants:clou 64")
att(20)
# 1. fondations
plan("foundation"); viser(X,66,1257.5); pieces("devant l'herbe"); cap("b10_apercu_fondation"); gauche(); pieces("fondation 1")
tp(X,67.1,1257.0); viser(X,67,1258.7); pieces("bord de la fondation 1"); gauche(); pieces("fondation 2")
# 2. armoire (le clic droit que le propriétaire n'arrivait pas à faire sans être op)
tp(X,67.1,1257.6); case(2); viser(X,67,1260.5); vise("armoire avant"); cap("b12_apercu_armoire"); droit(60); viser(X,67.8,1260.5); vise("armoire apres"); cap("b13_armoire")
case(8); droit(60); cap("b14_ecran_armoire"); e(widgets=True); e(fermer=True); att(20)
# 3. murs et porte
plan("wall")
tp(X,67.1,1257.5); viser(-1068.8,67,1257.5); pieces("bord ouest 1"); cap("b15_apercu_mur"); gauche(); pieces("mur ouest 1")
viser(-1066.2,67,1257.5); gauche(); pieces("mur est 1")
tp(X,67.1,1258.5); viser(-1068.8,67,1260.5); gauche(); pieces("mur ouest 2")
viser(-1066.2,67,1260.5); gauche(); pieces("mur est 2")
tp(-1068.2,67.1,1258.5); viser(-1068.6,67,1261.8); gauche(); pieces("mur sud")
plan("doorway"); tp(X,67.1,1257.5); viser(X,67,1256.2); pieces("bord nord"); gauche(); pieces("porte")
# 4. plafond
plan("floor"); tp(X,67.1,1257.9); viser(X,67,1257.2); pieces("dessus de la fondation 1"); gauche(); pieces("plancher 1")
viser(-1068.5,67,1259.6); gauche(); pieces("plancher 2"); cap("b20_dedans")
# 5. coffre, cœur, home
case(3); tp(X,67.1,1258.5); viser(X,67,1257.3); vise("coffre avant"); droit(50); viser(X,67.5,1257.6); vise("coffre apres"); cap("b21_coffre")
case(8); droit(60); cap("b22_ecran_coffre"); e(widgets=True); e(fermer=True); att(20)
# 6. marteau : roue, passage au bois
case(1); tp(-1068.0,67.1,1258.6); viser(-1068.95,68.2,1258.2,50); pieces("mur ouest 1 au marteau"); e(roue="tenir"); droit(10,3); cap("b30_roue_marteau"); e(roue="0"); att(50); pieces("mur ouest en bois"); cap("b31_mur_bois")
cmd("sethome",50); cmd("base info",60); cap("b32_base_info"); e(fermer=True); att(20)
# 7. porte vue de dehors, ouverte, traversée à pied
case(8); tp(X,SOL,1250.5,40); viser(X,68.3,1256.0); cap("b40_dehors"); tp(X,SOL,1254.4); viser(X,68.2,1256.0); vise("porte fermee"); droit(30); vise("porte apres clic"); cap("b41_porte_ouverte")
e(position="avant d'entrer"); e(maintenir=["key.forward","key.jump"],ticks=25); att(45); e(position="apres etre entre")
# 8. l'autre camp : le chef passe la main à un faux joueur, part du clan et attaque
con("execute in minecraft:overworld positioned -1040.5 66 1246.5 run bots cible 2 immobile true 0"); att(100)
con("clan admin forcer HzBot001 HZT"); att(40)
cmd("clan transferer HzBot001",50); cmd("clan quitter",60); e(fermer=True); att(10)
tp(X,SOL,1254.4,40); viser(X,68.2,1256.0); case(8); vise("porte ennemie"); droit(30); vise("porte ennemie apres clic"); cap("b50_porte_ennemie")
plan("foundation"); tp(-1072.5,SOL,1257.5); viser(-1070.5,66,1257.5); pieces("fondation collee a la base ennemie"); gauche(); pieces("apres pose chez l'ennemi"); cap("b51_pose_chez_ennemi")
case(5); viser(-1069.1,68.3,1257.5); vise("mur a faire sauter"); droit(20); cap("b52_c4_pose"); att(200); pieces("apres le C4 sur le mur 1"); cap("b53_apres_c4")
case(8); tp(-1069.8,67.1,1257.5); viser(X,67.5,1257.6); vise("coffre ennemi par le trou"); droit(50); cap("b54_coffre_ennemi"); e(fermer=True); att(20)
case(5); tp(-1070.3,SOL,1258.8); viser(X,68.0,1260.4); vise("armoire ennemie"); droit(20); att(200); vise("armoire apres le C4"); cap("b55_armoire_detruite"); pieces("apres le raid")
con("diag etat"); att(40)
e(fin=True)
json.dump({"_lisez_moi":["Essai automatique des bases façon Rust (23/12) : un joueur SANS droits fonde un clan, pose 2 fondations, l'armoire, 5 murs, une porte, 2 planchers et un coffre, passe un mur au bois, entre et sort ; puis le même joueur, sorti du clan, attaque la base au C4. Vraie carte, vrais clics. Écrit par un petit programme ; coordonnées : terrain plat près de -1067 66 1256."],
 "options":{"banc":True},"depart":120,"etapes":E},open(D+'ci_base.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
open(D+'ci_base.json','a').write('\n')
print(len(E),'étapes, attente totale',sum(x.get('attendre',0) for x in E)/20,'s')
