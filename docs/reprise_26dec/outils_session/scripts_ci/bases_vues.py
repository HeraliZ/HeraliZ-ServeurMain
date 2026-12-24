"""ci_bases_vues.json : toutes les pièces de base (5 matières) et tous les objets de base, dehors, de près et dedans, de jour."""
from commun import *
s=S(); s.att(60); s.fermer(20)
s.con("gamerule doMobSpawning false","cycle heure 12:00","cycle pause","weather clear 100000","op @j","gamemode creative @j","clear @j")
s.tp(190.5,-58,190.5,160)
s.con("execute in minecraft:overworld run cracbuild showcase 140 -60 200"); s.att(200); s.e(cacher_hud=True)
s.con("gamemode spectator @j"); s.att(20)
for i,t in enumerate(("paille","bois","pierre","tole","blinde")):
    x=140+24*i
    s.tp(x-7,-53,187,80); s.viser(x+4,-56,203,30); s.cap(f'p{i}_{t}_dehors')
    s.tp(x+3,-59,194.6,40); s.viser(x+3.2,-57.4,200,20); s.cap(f'p{i}_{t}_facade')
    s.tp(x+4.6,-59,210.2,40); s.viser(x+4.4,-57.3,206,20); s.cap(f'p{i}_{t}_mur')
    s.tp(x+0.9,-58.9,205.3,40); s.viser(x+5,-57.5,200.4,20); s.cap(f'p{i}_{t}_dedans')
    s.tp(x+17.5,-54,214,60); s.viser(x+9,-57,204,20); s.cap(f'p{i}_{t}_rond')
# objets : posés par un vrai clic, sur une dalle, dos à un mur
s.con("execute in minecraft:overworld run fill 180 -61 226 224 -61 240 minecraft:smooth_stone","execute in minecraft:overworld run fill 180 -60 236 224 -56 236 minecraft:stone_bricks")
s.con("gamemode creative @j"); s.att(20)
OBJ=[("armoire","crac:claim_block",184.5),("malle","crac:malle_chantier",188.5),("casier","crac:casier_metallique",192.5),("caisse_armes","crac:caisse_armes",196.5),
     ("coffre_fort","crac:coffre_fort",200.5),("coeur","crac:coeur_clan",204.5),("table","crac:metal_crate",208.5)]
for n,b,x in OBJ:
    s.con(f"item replace entity @j weapon.mainhand with {b}"); s.tp(x,-60,232.6,20); s.viser(x,-60,235.4,12); s.e(vise=f"{n} avant"); s.droit(20); s.viser(x,-59.7,235.4,8); s.e(vise=f"{n} pose")
# l'armoire ne se pose que dans une base : mise en place par une commande, seulement pour la photo
s.con("execute in minecraft:overworld run setblock 184 -60 235 crac:claim_block[adosse=4,facing=north,tier=1]","execute in minecraft:overworld run setblock 184 -59 235 crac:claim_block_haut[adosse=4,facing=north]")
s.con("clear @j","gamemode spectator @j"); s.att(20)
s.tp(196.5,-57,225.5,60); s.viser(196.5,-59.3,235.4,30); s.cap("o0_ensemble")
for n,b,x in OBJ:
    s.tp(x-1.1,-59.7,232.9,30); s.viser(x,-59.35,235.4,20); s.cap(f'o_{n}')
# la nuit, même façade : lisibilité dans le noir
s.con("cycle heure 22:00"); s.att(60); s.tp(140+48-7,-53,187,60); s.viser(140+48+4,-56,203,30); s.cap("n2_pierre_nuit")
s.tp(196.5,-57,225.5,60); s.viser(196.5,-59.3,235.4,30); s.cap("n_ensemble_nuit")
s.ecrire('ci_bases_vues.json',"Photos de toutes les pièces de base (paille, bois, pierre, tôle, blindé) et de tous les objets de base, pour comparer avant / après un changement de modèles ou de textures (demande du propriétaire du 23/12). Monde plat, midi. Écrit par un petit programme.",{"monde":"plat","vue":8,"largeur":1920,"textures_bases":"maquettes/bases_v4/assets"})
