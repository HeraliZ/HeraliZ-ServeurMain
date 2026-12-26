"""ci_ville_24b.json : villes avec tous les lots du 24/12 (rues, façades, toits, intérieurs, militaire et usines, végétation, props), sur la vraie carte."""
from commun import S
s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause","cycle heure 12:00","weather clear 100000")
def vue(n,x,y,z,ry,rx,att=260):
    s.tp(x,y,z,att,ry,rx); s.E.append({"regard":[ry,rx]}); s.att(40); s.e(ips=n); s.cap('w_'+n)
vue('bureau',-421.5,86,1745.5,223,-1); vue('refectoire',-452.5,81,1770.5,309,6,120); vue('toit',-415.5,87,1755.5,177,3,120); vue('salle_eau',-304.5,96,1544.5,54,-3)
vue('belcourt',-1049.5,110,-722.5,230,0); vue('valmont',-1128.5,70,742.5,218,4); vue('radio',1305.5,68,1488.5,317,4)
vue('grande_ville_270',-269,71.7,1656,270,0); vue('grande_ville_90',-269,71.7,1656,90,0,60); vue('grande_ville_180',-269,71.7,1656,180,0,60)
vue('voisine_180',-610,71.7,1624,180,0); vue('voisine_0',-610,71.7,1624,0,0,60); vue('voisine_90',-610,71.7,1624,90,0,60)
s.con("cycle heure 18:12"); s.att(60); vue('soir_grande_ville',-269,71.7,1656,270,0,200)
s.ecrire('ci_ville_24b.json',"Villes avec tous les lots proposés le 24/12 : rues, façades, toits, intérieurs, bases militaires et usines, végétation et props, sur la vraie carte.",{"vue":6,"largeur":1600,"textures":["paysage_teintes","paysage_feuillages","paysage_herbes","paysage_sols","paysage_pluie","ville_rues","ville_facades","ville_toits","ville_interieurs","ville_industrie"],"modeles":"maquettes/modeles_24dec/assets"})
