"""ci_feuilles_24.json : vraies feuilles sur la vraie carte (forêt, cimes, lisière, buisson de près, neige de près, soir), avec toutes les images proposées."""
from commun import S
s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause")
def vue(n,x,y,z,ry,rx,h='12:00',att=300,sol=False,temps='clear'):
    s.con(f"cycle heure {h}",f"weather {temps} 100000"); s.tp(x,y,z,att,ry,rx)
    if sol: s.con(f"execute in minecraft:overworld positioned {x} 0 {z} positioned over motion_blocking_no_leaves run tp @j ~ ~ ~ {ry} {rx}"); s.att(60)
    s.E.append({"regard":[ry,rx]}); s.con(f"cycle heure {h}"); s.att(40); s.cap('v_'+n)
vue('foret_dedans',639.5,72,481.5,140,-14); vue('foret_cimes',560.5,73,440.5,215,-38); vue('foret_lisiere',560.5,73,440.5,200,-4,att=60)
vue('buisson',492.5,90,575.5,180,14,sol=True); vue('neige_de_pres',-1115.5,83,-1836.5,180,-22); vue('neige_soir',-160.5,82,-1660.5,60,2,'18:00')
vue('riviere',-1060.5,70,80.5,40,4); vue('foret_matin',560.5,73,440.5,290,-2,'07:00'); vue('foret_pluie',560.5,73,440.5,200,-4,'12:00',temps='rain',att=160)
s.ecrire('ci_feuilles_24.json',"Vraies feuilles du 24/12 sur la vraie carte : forêt, cimes, lisière, buisson, neige, rivière, brume du matin et pluie, profil Performance.",{"vue":8,"largeur":1920,"textures":["paysage_teintes","paysage_feuilles","paysage_herbes","paysage_sols","paysage_pluie","paysage_troncs","paysage_branches","ville_rues","ville_facades","ville_toits","ville_industrie"],"modeles":["maquettes/bases_v4/assets","maquettes/modeles_24dec/assets"]})
