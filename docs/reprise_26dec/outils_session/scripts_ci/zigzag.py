"""Écrit ci_zigzag.json (nouveau calcul des balles) et ci_zigzag_avant.json (ancien calcul) : cible qui change de sens sans arrêt."""
import json
D='/home/user/HeraliZ-ServeurMain/outils/capture/scripts/'
base=json.load(open(D+'ci_tirs.json',encoding='utf-8'))
et=base['etapes']
debut=et[:15]                      # monde vide, midi, joueur protégé, à sa place
assert debut[-1]=={'case':0},debut[-1]
ARME='item replace entity @j weapon.mainhand with tacz:modern_kinetic_gun{GunId:"tacz:ak47",GunCurrentAmmoCount:900,GunFireMode:"AUTO",HasBulletInBarrel:1b}'
l=list(debut)
premier=True
for ping in (0,60,120):
    l+=[{'reseau':[ping,0]},{'attendre':30},{'console':f'bots cible ping @j {ping}'},{'attendre':10}]
    for loin,z in ((15,215.5),(40,240.5)):
        for nom,long,allure in (('zigzag',3,'course'),('zigzag en sautant',5,'saut')):
            l+=[{'console':f'execute in minecraft:overworld positioned 190.5 -60 {z} run bots cible {long} {allure} true 0'},{'console':ARME},
                {'attendre':100 if premier else 30},
                {'tir_cible':'HzBot001','nom':f'{loin} m, {nom}, ping {ping}','de':170.5,'a':190.5+long+20,'tirs':24,'hauteur':1.1,'decalages':[-0.3,0.0,0.3]}]
            premier=False
l+=[{'console':'bots cible stop'},{'attendre':40},{'fin':True}]
def ecrire(n,d):
    with open(D+n,'w',encoding='utf-8') as f: json.dump(d,f,ensure_ascii=False,indent=1); f.write('\n')
ecrire('ci_zigzag.json',{'_lisez_moi':["Essai de tir automatique (23/12) : la cible change de sens toutes les demi-secondes (3 blocs), ou tous les 5 blocs en sautant, face au tireur, comme un vrai joueur en combat. Même monde, même arme et même visée que ci_tirs.json ; le tireur suit parfaitement l'image. À comparer avec ci_zigzag_avant.json (ancien calcul)."],
 'options':base['options'],'depart':base.get('depart',200),'etapes':l})
ecrire('ci_zigzag_avant.json',{'_lisez_moi':["Le même essai que ci_zigzag.json, avec l'ancien jugement des balles (places devinées avec la vitesse)."],
 'options':{'comme':'ci_zigzag.json','reglages':{'heralisz_tactical-server.toml':{'places_vues':'false'},'tacz-common.toml':{'ServerHitboxOffset':'3.0'},'spartan-common.toml':{'reculPingMesure':'false'}}}})
print(len(l),'étapes')
