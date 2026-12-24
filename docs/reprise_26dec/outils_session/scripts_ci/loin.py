"""Conteneurs allégés de loin : ci_ville[_avant].json (vraie carte, images par seconde) et ci_loin[_avant].json (monde plat, à l'oeil)."""
from commun import S
SANS={"heraliz_loot-client.toml":"[rendu]\n\tconteneurs_loin = 0\n"}
LIEUX=[('grande_ville',-269,71.7,1656),('ville_voisine',-610,71.7,1624),('desert',1235,73.7,152)]
for suite,cfg in (('',None),('_avant',SANS)):
    s=S(); s.att(60); s.fermer(20); s.con("gamemode spectator @j"); s.e(cacher_hud=True); s.con("cycle pause","cycle heure 12:00","weather clear 100000")
    for n,x,y,z in LIEUX:
        s.tp(x,y,z,260,0,0)
        for ry in (0,90,180,270):
            s.E.append({"regard":[ry,0]}); s.att(110 if ry else 160); s.e(ips=f'{n} {ry}'); s.cap(f'{n}_{ry}')
    # une rue parcourue à la vitesse d'un joueur qui court, puis on revient : images par seconde pendant la marche
    s.tp(-269,71.7,1600,200,0,0)
    for i in range(1,41): s.tp(-269,71.7,1600+2*i,7,0,0)
    s.e(ips='marche'); s.att(60); s.e(ips='arret'); s.cap('apres_marche')
    s.ecrire(f'ci_ville{suite}.json',"Images par seconde en grande ville, "+("conteneurs allégés de loin (24/12)." if not suite else "sans la version de loin des conteneurs (réglage conteneurs_loin = 0), pour comparer."),dict({"vue":6,"largeur":1280},**({"configs":cfg} if cfg else {})))
N=['t2_armoire','t2_etagere_conserves','t3_extincteurs','t2_trousse_secours','t2_caisse_bouteilles','t2_vaisselier','t1_classeur_metal','t3_jerricans_essence','t2_sac_randonnee','t1_etagere_garage','t3_trousse_soins','t1_table_chevet','t4_caisses_munitions','t2_cuisiniere_bois','t1_canape','t1_distributeur_snacks']
Y=-60
for suite,cfg in (('',None),('_avant',SANS)):
    s=S(); s.con('difficulty peaceful','gamerule doDaylightCycle false','time set 5000','weather clear','gamemode spectator @j'); s.e(cacher_hud=True)
    s.tp(300,Y,300,60)
    for i,n in enumerate(N): s.con(f'execute in minecraft:overworld run setblock {288+(i%8)*3} {Y} {304+(i//8)*4} heraliz_loot:{n}[facing=north]')
    # de près d'abord (version de près), puis on recule, puis on revient : la version doit suivre
    for k,(d,z) in enumerate(((6,'pres'),(60,'60'),(47,'47'),(43,'43'),(36,'36'),(6,'retour'))):
        s.tp(299,Y+1.5,304-d,90,0,6 if d<20 else 1); s.E.append({"regard":[0,8 if d<20 else 1]}); s.att(30); s.cap('loin_'+z)
    s.ecrire(f'ci_loin{suite}.json',"Conteneurs vus de près et de loin (24/12)"+("." if not suite else ", sans la version de loin, pour comparer."),dict({"monde":"plat","vue":6,"largeur":1920},**({"configs":cfg} if cfg else {})))
