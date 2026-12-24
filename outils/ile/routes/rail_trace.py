"""Tracé de la boucle du train : étapes, profil, tunnels et ponts ; image de contrôle."""
import sys; sys.path.insert(0,'atelier/ile/routes')
from rail import *; from sol import *
from PIL import Image,ImageDraw,ImageFont
def boucle():
    """Étapes dans le sens de la marche. L'axe des gares est à 2,25 du bord du quai (bord sur un nombre entier)."""
    return [Gare('Bellerive',-341,1205.75,180,-1,71,'grande'),(-560,1108),
            Gare('Valmont',-780,1010.25,180,1,81,'village'),(-968,1010),(-1043,990),(-1098,935),(-1118,860),
            Gare('Port-Margot',-1117.75,663,270,-1,72,'fret'),(-1118,300),
            Gare('Marbois',-1197.75,-190,270,-1,85,'halte'),(-1197,-440),(-1140,-640),(-1020,-780),
            Gare('Belcourt',-790,-837.75,0,-1,89,'montagne'),(-560,-822),(-360,-786),
            Gare('Aérodrome',60,-769.75,0,-1,77,'village'),(330,-770),(560,-760),(720,-650),(790,-420),(830,-200),(930,0),
            Gare('Mirage',985.75,250,90,-1,74,'desert'),(1010,470),(1120,620),(1290,730),(1355,860),(1355,922),(1335,997),(1280,1052),
            Gare('Radio',1115,1071.75,180,-1,80,'halte'),
            Gare('Gaz',622,1109.75,180,-1,71,'fret'),
            Gare('Clairval-le-Lac',95,912.25,180,1,77,'lac'),(-58,930),(-105,977),(-123,1042),(-123,1076),(-140,1141),(-188,1188)]
def faire(sol,rayon=150):
    v=Voie(boucle(),rayon); P=v.P; mer=sol.masque(sol.mer,P); riv=sol.masque(sol.riv,P)
    y=sol.lire(P,8); eau=mer; yeau=np.full(v.n,63.0); v.poser(y,(eau,yeau),pente=.028); return v
def image(v,sol,f,taille=1600):
    im=fond(sol,taille); d=ImageDraw.Draw(im); k=taille/4096; q=lambda p:((p[0]+2048)*k,(p[1]+2048)*k); C={'p':(40,40,40),'r':(150,90,20),'t':(200,140,60),'T':(230,30,30),'P':(150,40,220),'x':(0,0,0)}
    for z in PL.ZONES+PL.LIEUX: x,y,r=(z['x']+2048)*k,(z['z']+2048)*k,z['r']*k; d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255),width=1); d.text((x-20,y-5),z['nom'],fill=(255,255,255))
    for i in range(0,v.n,3): a,b=q(v.P[i]),q(v.P[(i+3)%v.n]); d.line([a,b],fill=C[v.G[i]],width=4)
    for g in v.gares: x,y=q((g.x,g.z)); d.rectangle((x-6,y-6,x+6,y+6),fill=(255,230,0),outline=(0,0,0))
    im.save(f,quality=90)
def profil_img(v,f):
    W,H=1900,420; im=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(im); X=lambda i:i/v.n*W; Y=lambda y:H-20-(y-55)*1.75
    d.line([(X(i),Y(v.solv[i])) for i in range(0,v.n,4)],fill=(90,150,60),width=2); d.line([(X(i),Y(v.h[i])) for i in range(0,v.n,4)],fill=(200,0,0),width=2)
    for i in range(0,v.n,6):
        if v.G[i]=='P': d.line([(X(i),Y(v.h[i])-3),(X(i),Y(v.h[i])-9)],fill=(150,40,220))
        if v.G[i]=='T': d.line([(X(i),Y(v.h[i])+3),(X(i),Y(v.h[i])+9)],fill=(0,80,255))
    for g in v.gares: d.line([(X(g.i),20),(X(g.i),H)],fill=(200,200,0)); d.text((X(g.i)+3,8),g.nom,fill=(0,0,0))
    for y in range(60,260,20): d.line([(0,Y(y)),(W,Y(y))],fill=(225,225,225)); d.text((2,Y(y)-10),str(y),fill=(120,120,120))
    im.save(f)
if __name__=='__main__':
    sol=Sol(sys.argv[1] if len(sys.argv)>1 else None); v=faire(sol); print(sol.source,'longueur',v.n,'rayon mini',round(v.R.min()),'pente max',round(float(np.abs(np.diff(v.h)).max()),4))
    for l,n in(('T','ponts'),('P','tunnels')): t=v.troncons(l); print(n,len(t),sum(x[1] for x in t),[(x[1],tuple(int(a) for a in v.P[(x[0]+x[1]//2)%v.n])) for x in t])
    print('écart moyen',round(float(np.abs(v.h-v.solv)[~np.isin(v.G,['P','T'])].mean()),1),'remblai max',round(float((v.h-v.solv)[v.G!='T'].max()),1),'tranchée max',round(float((v.solv-v.h)[v.G!='P'].max()),1))
    print('gares',[(g.nom,g.yquai,round(float(v.h[g.i]+QUAI),2),'sol %.1f'%v.solv[g.i]) for g in v.gares])
    print('petits rayons',[(tuple(int(a) for a in v.P[i]),round(v.R[i])) for i in range(0,v.n,40) if v.R[i]<140])
    image(v,sol,ICI/'planches/rail.jpg'); profil_img(v,ICI/'planches/rail_profil.png')
