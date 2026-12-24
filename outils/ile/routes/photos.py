"""Photos de la pose (sans végétation ni bâtiments) : photos.py sortie "x,z,dessus,lacet,tangage[,champ];..." ; dessus : hauteur de l'oeil au-dessus du sol ou de la route."""
import sys,time,pickle; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np
import assembler as AS, vues as VU
from PIL import Image,ImageDraw
def remettre(P):
    """Les numéros de blocs.py changent à chaque lancement : on repasse par les noms."""
    import blocs as B
    if P.get('noms_blocs'):
        t=np.array([B.ID(n) if i>1 else i for i,n in enumerate(P['noms_blocs'])],np.int32); P['extra']=P['extra'].copy(); P['extra'][:,3]=t[P['extra'][:,3]]; P['noms_blocs']=None
    return P
def main(f,l,plan='plan_routes.pkl',r=112,L=900,H=506,cols=2,veg=False):
    P=pickle.load(open(AS.CACHE/plan,'rb')) if isinstance(plan,str) else plan; P=remettre(P); s=AS.surface(P['T']); ex=P['extra']; ims=[]; sc=None; ou=None
    for q in l.split(';'):
        a=[float(u) for u in q.split(',')]; x,z,up,la,ta=a[:5]; ch=a[5] if len(a)>5 else 70
        d=np.radians(la); cx,cz=x-np.sin(d)*r*.55,z+np.cos(d)*r*.55
        if ou is None or max(abs(cx-ou[0]),abs(cz-ou[1]))>r*.35: sc=VU.scene(P,int(cx),int(cz),r,veg); ou=(cx,cz)
        y=float(s[int(z)+2048,int(x)+2048]); m=(ex[:,0]==int(np.floor(x)))&(ex[:,2]==int(np.floor(z)))&(ex[:,3]>1); y=max(y,float(ex[m,1].max())+1) if m.any() else y
        ims.append(VU.image(sc,x,y+up,z,la,ta,L,H,ch))
    n=len(ims); c=min(cols,n); o=Image.new('RGB',(L*c+6*(c-1),(H+6)*((n+c-1)//c)-6),(20,20,20))
    for i,m in enumerate(ims): o.paste(m,((i%c)*(L+6),(i//c)*(H+6)))
    o.save(f,quality=88)
if __name__=='__main__': t=time.time(); main(sys.argv[1],sys.argv[2]); print('%.0f s'%(time.time()-t))
