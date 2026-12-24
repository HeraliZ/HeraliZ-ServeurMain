"""Photos de la pose, voie ferrée et lignes comprises : photos.py sortie "x,z,dessus,lacet,tangage[,champ];..." ; dessus : hauteur de l'oeil au-dessus du sol ou du pont ; « yN » : hauteur absolue."""
import sys,time,pickle; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np
import assembler as AS, vues as VU, dessin as DE, voie_tri as VT
from rail import Voie
from PIL import Image,ImageDraw
def remettre(P):
    """Les numéros de blocs.py changent à chaque lancement : on repasse par les noms."""
    import blocs as B
    if P.get('noms_blocs'):
        t=np.array([B.ID(n) if i>1 else i for i,n in enumerate(P['noms_blocs'])],np.int32); P['extra']=P['extra'].copy(); P['extra'][:,3]=t[P['extra'][:,3]]; P['noms_blocs']=None
    return P
def scene(P,cx,cz,r,veg):
    """Comme vues.scene, avec les grands modèles entiers (poutres et câbles en pente, véhicules) : classe de l'aperçu commun."""
    import apercu as AP, blocs as B
    x0,z0=cx-r,cz-r; A,_=AS.zone(P,x0,z0,2*r,2*r,veg); B.raccorder(A,x0,z0); u,inv=np.unique(A,return_inverse=True); noms=[B.NOMS[i] or 'minecraft:air' for i in u]; b=inv.reshape(A.shape).astype(np.uint16); del A,inv
    if noms[0]!='minecraft:air': noms.insert(0,'minecraft:air'); b+=1
    bio=AS.tables_matieres()[1].BIOMES[int(P['T']['bio'][min(4095,max(0,cz+2048)),min(4095,max(0,cx+2048))])]; h=int(np.flatnonzero((b!=0).any((1,2))).max())+40; return AP.Scene(b[:min(len(b),h)],noms,(x0,-64,z0),bio,mip=2)
def main(f,l,plan='plan_routes.pkl',r=112,L=900,H=506,cols=2,veg=False,vue=8,rubans=None):
    P=pickle.load(open(AS.CACHE/plan,'rb')) if isinstance(plan,str) else plan
    if P.get('poses'): AS.R.charger()
    P=remettre(P); s=AS.surface(P['T']); ex=P['extra']; ims=[]; sc=None; ou=None; R=None
    if P.get('rail'): p,h,g=P['rail']; R=Voie.lire({'points':np.column_stack([p[:,0],h,p[:,1]]),'genre':g})
    ponts={}; import blocs as B, lignes as LI
    for i in np.unique(ex[:,3]) if len(ex) else []:
        n=B.NOMS[i]
        if ':couche_' in n:
            for x,y,z,_ in ex[ex[:,3]==i]: ponts[(x,z)]=max(ponts.get((x,z),-99),y+int(n.split('niveau=')[1][0])/8)
    def dessus(x,z): k=(int(np.floor(x)),int(np.floor(z))); return ponts.get(k,float(s[k[1]+2048,k[0]+2048]))
    for q in l.split(';'):
        a=q.split(','); x,z,la,ta=float(a[0]),float(a[1]),float(a[3]),float(a[4]); ch=float(a[5]) if len(a)>5 else 70
        d=np.radians(la); cx,cz=x-np.sin(d)*r*.55,z+np.cos(d)*r*.55
        if ou is None or max(abs(cx-ou[0]),abs(cz-ou[1]))>r*.35: sc=scene(P,int(cx),int(cz),r,veg); ou=(cx,cz); sc.s_ao[[i for i,n in enumerate(sc.noms) if 'couche_' in n]]=1.0
        if a[2][0]=='y': y=float(a[2][1:])
        else:
            y=float(s[int(z)+2048,int(x)+2048]); m=(ex[:,0]==int(np.floor(x)))&(ex[:,2]==int(np.floor(z)))&(ex[:,3]>1); y=(max(y,float(ex[m,1].max())+1) if m.any() else y)+float(a[2])
        tri=[]
        if R is not None: tri.append(VT.triangles(R,x,z,vue*16+10))
        def cote(x,z): m=int(P['T']['mat'][min(4095,max(0,int(np.floor(z))+2048)),min(4095,max(0,int(np.floor(x))+2048))]); return {46:11,54:11,48:12,49:12,53:12,50:13,51:13}.get(m)
        if P.get('bandes'): tri.append(LI.triangles(P['bandes'],x,z,96,dessus,cote))
        ims.append(DE.Sc.en_image(DE.image(sc,(x,y,z),la,ta,int(L*1.5),int(H*1.5),ch,None,vue,tri)).resize((L,H),Image.LANCZOS))
    n=len(ims); c=min(cols,n); o=Image.new('RGB',(L*c+6*(c-1),(H+6)*((n+c-1)//c)-6),(20,20,20))
    for i,m in enumerate(ims): o.paste(m,((i%c)*(L+6),(i//c)*(H+6)))
    o.save(f,quality=88)
if __name__=='__main__': t=time.time(); main(sys.argv[1],sys.argv[2]); print('%.0f s'%(time.time()-t))
