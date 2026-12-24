"""Planches du réseau d'essai (jaune) contre l'actuel (rouge), un carré par pont : voir_ponts.py [numéros de route...]"""
import sys,json; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import carte_poses as C, assembler as AS, refaire_ponts as RP, numpy as np
from sol import Sol
from PIL import Image,ImageDraw,ImageFont
AS.R.charger(); V=AS.lire_villes(); s=Sol(); neuf=json.load(open(AS.CACHE/'reseau_essai.json')); seul=[int(q) for q in sys.argv[1:]]; ims=[]
for i,l in RP.RECETTES:
    if seul and i not in seul: continue
    for dep,ver,et,R,_ in l:
        p=[((q[2]+q[3])/2,q[1]) if q[0]=='x' else (q[1],(q[2]+q[3])/2) for q in et if isinstance(q[0],str) and q[0] in 'xz']
        if not p: p=[q for q in et if not isinstance(q[0],str)][:1]
        if not p: continue
        M=np.mean(p,0); L=max(170,max([abs(q[3]-q[2]) for q in et if isinstance(q[0],str) and q[0] in'xz']+[0])+90); k=600/L; x0,z0=int(M[0]-L/2),int(M[1]-L/2); im=C.carte(x0,z0,int(x0+L),int(z0+L),k,neuf,s,V,False).resize((600,600)); d=ImageDraw.Draw(im)
        for q in et:
            if isinstance(q[0],str) and q[0] in'xz': a,b=((q[2],q[1]),(q[3],q[1])) if q[0]=='x' else ((q[1],q[2]),(q[1],q[3])); d.line([((a[0]-x0)*k,(a[1]-z0)*k),((b[0]-x0)*k,(b[1]-z0)*k)],fill=(255,255,255),width=9)
        d.rectangle((0,0,600,17),fill=(0,0,0)); d.text((4,1),'%d %s %s'%(i,neuf['routes'][i]['nom'],[q for q in et if isinstance(q[0],str)]),fill=(255,255,255),font=ImageFont.load_default(13)); ims.append(im)
for a in range(0,len(ims),9):
    l=ims[a:a+9]; im=Image.new('RGB',(1812,606*((len(l)+2)//3)-6),(20,20,20)); [im.paste(m,((i%3)*606,(i//3)*606)) for i,m in enumerate(l)]; im.save(AS.ICI/('routes/planches/neufs_%d.jpg'%(a//9)),quality=84)
print(len(ims))
