"""ci_ciel.json : ciel et lumière du 24/12 sur la vraie carte, à plusieurs heures et temps."""
from commun import S
s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause")
def vue(n,x,y,z,ry,rx,h,temps='clear',att=200):
    s.con(f"cycle heure {h}",f"weather {temps} 100000"); s.tp(x,y,z,att,ry,rx); s.E.append({"regard":[ry,rx]}); s.con(f"cycle heure {h}"); s.att(30); s.e(ips=n); s.cap('c_'+n)
vue('plage_midi',-1690.5,64,-160.5,150,3,'12:00'); vue('plage_soleil',-1690.5,64,-160.5,150,-28,'12:00',att=30); vue('plage_matin',-1690.5,64,-160.5,150,3,'07:10',att=30)
vue('foret_midi',560.5,73,440.5,200,-4,'12:00'); vue('foret_matin',560.5,73,440.5,90,-6,'07:00',att=30)
vue('ville_midi',-1000.5,70,770.5,90,-4,'12:00'); vue('ville_soir',-1000.5,70,770.5,90,-4,'18:12',att=30); vue('ville_nuit',-1000.5,70,770.5,90,-14,'23:00',att=30)
vue('riviere_midi',-1060.5,70,80.5,40,4,'12:00'); vue('riviere_couchant',-1060.5,70,80.5,75,-6,'18:36',att=30); vue('riviere_pluie',-1060.5,70,80.5,40,4,'12:00','rain',att=160); vue('riviere_orage',-1060.5,70,80.5,40,4,'12:00','thunder',att=160)
vue('zone_morte',1345.5,68,1345.5,200,4,'12:00'); vue('neige_midi',-160.5,82,-1660.5,20,0,'12:00'); vue('neige_soir',-160.5,82,-1660.5,90,-4,'18:20',att=30); vue('desert_midi',1340.5,68,-459.5,300,2,'12:00')
vue('sous_eau',-1690.5,58,-190.5,150,-10,'12:00')
s.ecrire('ci_ciel.json',"Ciel et lumière refaits le 24/12, sur la vraie carte : midi, matin, soir, couchant, pluie, orage, nuit, zone morte, neige, sous l'eau.",{"vue":6,"largeur":1600})
