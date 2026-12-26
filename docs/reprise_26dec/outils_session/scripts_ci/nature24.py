"""ci_nature_24.json : végétation, rochers, neige et pluie du 24/12 sur la vraie carte, profils Performance puis Qualité."""
from commun import S
s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause")
def vue(n,x,y,z,ry,rx,h,temps='clear',att=200):
    s.con(f"cycle heure {h}",f"weather {temps} 100000"); s.tp(x,y,z,att,ry,rx); s.E.append({"regard":[ry,rx]}); s.con(f"cycle heure {h}"); s.att(30); s.e(ips=n); s.cap('n_'+n)
F=(560.5,73,440.5)
vue('foret_midi',*F,200,-4,'12:00'); vue('foret_matin',*F,290,-2,'07:00',att=30); vue('foret_pluie',*F,200,-4,'12:00','rain',att=160)
vue('pente',-1699.5,70,-476.5,-75,2,'12:00'); vue('rocher',889.5,102,-770.5,180,-6,'12:00'); vue('neige_midi',-160.5,82,-1660.5,20,0,'12:00'); vue('neige_soir',-160.5,82,-1660.5,60,2,'18:00',att=30)
vue('riviere_midi',-1060.5,70,80.5,40,4,'12:00'); vue('riviere_couchant',-1060.5,70,80.5,75,-6,'18:36',att=30); vue('riviere_pluie',-1060.5,70,80.5,40,4,'12:00','rain',att=160)
s.e(profil='qualite'); s.att(60)
vue('q_foret_midi',*F,200,-4,'12:00',att=300); vue('q_foret_matin',*F,290,-2,'07:00',att=60); vue('q_pente',-1699.5,70,-476.5,-75,2,'12:00',att=300)
s.ecrire('ci_nature_24.json',"Végétation, rochers, neige, eau et pluie proposés le 24/12 (maquettes/visuel_24dec), sur la vraie carte, profils Performance puis Qualité.",{"vue":6,"largeur":1600,"textures":["paysage_teintes","paysage_feuillages","paysage_herbes","paysage_sols","paysage_pluie","ville_rues","ville_facades"],"modeles":"maquettes/modeles_24dec/assets"})
