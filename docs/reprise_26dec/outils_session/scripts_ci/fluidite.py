"""ci_fluidite.json : « 0 lag » : durée des images aux mêmes endroits, sans puis avec toutes les images proposées, sur la même machine."""
from commun import S
s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause")
def vue(n,x,y,z,ry,rx,h='12:00',att=300,photo=True):
    s.con(f"cycle heure {h}","weather clear 100000"); s.tp(x,y,z,att,ry,rx); s.E.append({"regard":[ry,rx]}); s.con(f"cycle heure {h}"); s.att(60); s.E.append({"mesurer":n,"secondes":10})
    if photo: s.cap('f_'+n)
vue('foret_dedans',639.5,72,481.5,140,-14); vue('foret_cimes',560.5,73,440.5,215,-38); vue('foret_lisiere',560.5,73,440.5,200,-4,att=60)
vue('pente',-1699.5,70,-476.5,-75,2); vue('riviere',-1060.5,70,80.5,40,4); vue('neige',-160.5,82,-1660.5,20,0)
vue('grande_ville_270',-269,71.7,1656,270,0); vue('grande_ville_180',-269,71.7,1656,180,0,att=60); vue('grande_ville_90',-269,71.7,1656,90,0,att=60); vue('voisine_90',-610,71.7,1624,90,0); vue('belcourt',-1049.5,110,-722.5,230,0)
s.ecrire('ci_fluidite.json',"« 0 lag » (24/12) : durée des images dans la forêt, au bord de l'eau, dans la neige et en ville, sans puis avec toutes les images proposées, sur la même machine.",
 {"avant_apres":True,"vue":8,"largeur":1600,"textures":["paysage_teintes","paysage_feuilles","paysage_herbes","paysage_sols","paysage_pluie","paysage_troncs","paysage_branches","ville_rues","ville_facades","ville_toits","ville_interieurs","ville_industrie"],"modeles":["maquettes/bases_v4/assets","maquettes/modeles_24dec/assets"]})
import json
from commun import D
d=json.load(open(D+'ci_fluidite.json')); o=dict(d['options']); o['textures']=[x for x in o['textures'] if x!='paysage_feuilles']+["paysage_feuillages"]; o['comme']='ci_fluidite.json'
open(D+'ci_fluidite_sans_feuilles.json','w',encoding='utf-8').write(json.dumps({"_lisez_moi":["Le même essai que ci_fluidite.json, sans les vraies feuilles : dit ce que coûte ou rapporte tout le reste."],"options":o},ensure_ascii=False,indent=2)+"\n")
