"""ci_branches_24.json : troncs et vraies branches du 24/12 sur la vraie carte ; _avant : les mêmes endroits, images d'aujourd'hui."""
from commun import S,D
import json
s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause")
def vue(n,x,y,z,ry,rx,h,temps='clear',att=200):
    s.con(f"cycle heure {h}",f"weather {temps} 100000"); s.tp(x,y,z,att,ry,rx); s.E.append({"regard":[ry,rx]}); s.con(f"cycle heure {h}"); s.att(30); s.e(ips=n); s.cap('b_'+n)
vue('foret',639.5,72,481.5,140,-14,'12:00',att=300); vue('foret_haut',560.5,73,440.5,215,-38,'12:00',att=240); vue('foret_loin',560.5,73,440.5,200,-4,'12:00',att=60)
vue('morte',1345.5,68,1345.5,200,4,'12:00',att=300); vue('neige_soir',-160.5,82,-1660.5,60,2,'18:00',att=300)
T="Troncs et vraies branches proposés le 24/12 (maquettes/visuel_24dec), sur la vraie carte, profil Performance."
s.ecrire('ci_branches_24.json',T,{"vue":6,"largeur":1600,"textures":["paysage_teintes","paysage_feuillages","paysage_herbes","paysage_sols","paysage_pluie","paysage_troncs","paysage_branches","ville_rues","ville_facades","ville_toits","ville_industrie"],"modeles":"maquettes/modeles_24dec/assets"})
open(D+'ci_branches_24_avant.json','w',encoding='utf-8').write(json.dumps({"_lisez_moi":["Les mêmes endroits que ci_branches_24.json, avec les images d'aujourd'hui."],"comme":"ci_branches_24.json","options":{"vue":6,"largeur":1600}},ensure_ascii=False,indent=2)+"\n")
# --- 24b : trois vrais portillons (ne doivent pas changer) et les trois cas les plus douteux de la règle
s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause")
vue('portillon_desert',1147.5,69,-407.5,0,11,'12:00',att=300); vue('portillon_ferme',1719.5,67,510.5,0,11,'12:00',att=300); vue('portillon_enclos',49.5,82,-71.5,0,8,'12:00',att=300)
vue('doute_ferraille',-1115.5,83,-1836.5,180,-7,'12:00',att=300); vue('doute_grillage',-450.5,83,-1878.5,90,-23,'12:00',att=300); vue('doute_base',95.5,89,-1852.5,90,-23,'12:00',att=300)
s.ecrire('ci_branches_24b.json',"Vraies branches du 24/12 : trois vrais portillons de clôture (inchangés) et les trois branches les plus proches d'un grillage ou d'un objet.",{"vue":6,"largeur":1600,"textures":["paysage_teintes","paysage_feuillages","paysage_herbes","paysage_sols","paysage_pluie","paysage_troncs","paysage_branches"],"modeles":"maquettes/modeles_24dec/assets"})
