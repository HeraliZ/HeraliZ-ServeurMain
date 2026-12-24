"""Chaque gare (quai, bâtiment, place) : eau comblée, routes ou rues recouvertes, bâtiments d'une ville posés dessus."""
import sys,json; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS, cours_gares as CG
from PIL import Image,ImageDraw
def main():
    AS.R.charger(); T=AS.lire_terrain(); V=AS.lire_villes(); r=json.load(open(AS.ICI/'routes/reseau.json')); eau=T['eau']>T['h']; h=T['h']+T['n']/8+1
    for g in r['gares']:
        cs=CG.cours([g]); m=np.zeros((4096,4096),bool)
        for P,mat,y in cs: im=Image.new('L',(4096,4096)); ImageDraw.Draw(im).polygon([(x+2048,z+2048) for x,z in P],fill=1); m|=np.asarray(im).astype(bool)
        z,x=np.nonzero(m); o=['%-15s x %d à %d, z %d à %d, sol %.0f à %.0f (quai %d)'%(g['nom'],x.min()-2048,x.max()-2048,z.min()-2048,z.max()-2048,np.quantile(h[m],.05),np.quantile(h[m],.95),g['yquai'])]; n=int((m&eau).sum())
        if n: q=np.argwhere(m&eau)-2048; o.append('EAU %d cases (x %d à %d, z %d à %d)'%(n,q[:,1].min(),q[:,1].max(),q[:,0].min(),q[:,0].max()))
        def longe(P): i=np.floor(np.asarray(P,float)).astype(int)+2048; i=i[((i>=0)&(i<4096)).all(1)]; return int(m[i[:,1],i[:,0]].sum())
        for a in r['routes']:
            P=np.array(a['points']); n=longe(P)*2
            if n>6: o.append('route %s sur %d blocs'%(a['nom'],n))
        for n,vo,po,*_ in V:
            if n=='gares': continue
            for q in vo:
                P=np.array(q.get('points') or [[9999,9999]],float)
                if len(P)<2: continue
                s=np.hypot(*np.diff(P,axis=0).T); t=np.concatenate([[0],np.cumsum(s)]); u=np.arange(0,t[-1],1.0); X=np.stack([np.interp(u,t,P[:,0]),np.interp(u,t,P[:,1])],1); k=longe(X)
                if k>14: o.append('rue %s/%s sur %d blocs'%(n,q.get('nom',q.get('classe')),k))
            for q in po:
                b=AS.R.TOUS.get(q[0])
                if not b: continue
                L,_,D=b['taille']; L,D=(D,L) if q[4]%2 else (L,D); a,c=int(q[3])+2048,int(q[2])+2048; k=int(m[max(0,a):a+D,max(0,c):c+L].sum())
                if k>4: o.append('bâtiment %s/%s dessus (%d cases)'%(n,q[0],k))
        print('\n    '.join(o))
if __name__=='__main__': main()
