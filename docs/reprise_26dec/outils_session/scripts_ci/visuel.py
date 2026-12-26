"""ci_visuel_avant.json et ci_visuel_apres.json : les mêmes huit vues de la carte, sans puis avec les textures proposées."""
from commun import *
VUES=[('1_foret',560.5,73,440.5,200,-4),('2_plage',-1690.5,64,-160.5,150,3),('3_pente',-1699.5,70,-476.5,-75,2),('4_riviere',-1060.5,70,80.5,40,4),
      ('5_neige',-160.5,82,-1660.5,20,0),('6_zone_morte',1345.5,68,1345.5,200,4),('7_desert',1340.5,68,-459.5,300,2),('8_ville',-1000.5,70,770.5,90,-4)]
for suite,opt in (('avant',{"vue":8,"largeur":1600}),('apres',{"vue":8,"textures":["A_feuillages","B1_troncs","C_eau","D_sable","E_terre","F_litiere"],"packs":["visuel"],"largeur":1600})):
    s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause")
    for n,x,y,z,ry,rx in VUES:
        s.con("cycle heure 12:00","weather clear 100000"); s.tp(x,y,z,260,ry,rx); s.E.append({"regard":[ry,rx]}); s.att(20); s.e(ips=f'{n} {suite}'); s.cap(f'v{n}_{suite}')
    s.ecrire(f'ci_visuel_{suite}.json',"Rendu visuel (étude b15 du 23/12) : huit vues de la carte à midi, profil Performance, "+("sans les textures proposées." if suite=='avant' else "avec les textures proposées (maquettes/visuel_23dec), actives dès le démarrage. Rien n'est posé dans le jeu des joueurs."),opt)
