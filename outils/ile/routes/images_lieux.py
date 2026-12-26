"""Images d'essai des routes avant rangement : images_neuf.py [--lot k/n] ; planches/neuf_<nom>.jpg"""
import sys,json,math; from pathlib import Path
N=Path(__file__).resolve().parent; ILE=Path('atelier/ile'); sys.path[:0]=[str(ILE)]
import numpy as np, assembler as AS
for m in [m for m,q in sys.modules.items() if '/routes/' in (getattr(q,'__file__','') or '')]: del sys.modules[m]
sys.path=[str(N)]+[p for p in sys.path if not p.endswith('/routes')]+[str(ILE/'routes')]
import appliquer as AP, blocs as B, lignes as LI, photos as PH
LOT=[int(q) for q in sys.argv[sys.argv.index('--lot')+1].split('/')] if '--lot' in sys.argv else (0,1)
def lac(d): return round(math.degrees(math.atan2(-d[0],d[1])))%360
AS.R.charger(); V=AS.lire_villes(); f=N/'reseau.json'; f=f if f.exists() else ILE/'routes/reseau.json'; G=json.loads(f.read_text()); g={'general':G,'villes':[dict(q,ville=n) for n,l,*_ in V for q in l]}; R=G['routes']; NOM={r['nom']:r for r in R}
# (nom, route, point près duquel on se place, recul)
S=[('bord_desert','',(948,388)),('bord_n1','N1',(-290,837)),('bord_d4','D4',(-1035,-365)),('neige_cretes','rue_des_cretes',(-737,-1033)),('jalons','G2',(-1003,-1330)),('sentier_desert','petits_lieux',(571,618)),('pont_glace','G2',(-923,-1090)),('bord_n6','N6',(500,300))]
for k,(nom,r,p) in enumerate(S):
    if k%LOT[1]!=LOT[0]: continue
    T=AS.lire_terrain(); x,z=p; fen=(int(max(-2048,x-105)),int(max(-2048,z-105)),int(min(2048,x+105)),int(min(2048,z+105))); T,e=AP.appliquer(T,g,fen); v=AP.appliquer.v; P={'T':T,'poses':[],'extra':e,'bandes':LI.bandes(v),'noms_blocs':list(B.NOMS),'rail':(v.rail.P,v.rail.h,''.join(v.rail.G))}
    q=min((q for q in v.routes if q.nom.startswith(r)),key=lambda q:np.hypot(*(q.axe.P-p).T).min()) if r else min(v.routes,key=lambda q:np.hypot(*(q.axe.P-p).T).min() if q.genre=='ruelle' else 1e9); A=q.axe; i=int(A.arbre.query(p)[1]); a=A.P[i]; t=A.T[i]; w=np.array([-t[1],t[0]]); s=AS.surface(T)
    bas=min((1,-1),key=lambda c: s[int(a[1]+w[1]*c*14)+2048,int(a[0]+w[0]*c*14)+2048]); j=max(0,i-44); c=A.P[j]; e1=a+w*bas*26-t*16; y1=max(float(s[int(e1[1])+2048,int(e1[0])+2048])+1.8,A.h[i]-9); e2=a-w*bas*3-t*22
    vs=['%.1f,%.1f,y%.1f,%d,6'%(*c,A.h[j]+1.7,lac(a-c)),'%.1f,%.1f,y%.1f,%d,%d'%(*e1,y1,lac(a-e1),round(math.degrees(math.atan2(y1-A.h[i],30)))),'%.1f,%.1f,y%.1f,%d,22'%(*e2,A.h[i]+13,lac(a+t*6+w*bas*5-e2))]
    (N/'planches').mkdir(exist_ok=True); PH.main(str(N/('planches/neuf_%s.jpg'%nom)),';'.join(vs),plan=P,r=84,L=640,H=400,cols=3); print(nom,'%.0f'%A.h[i],flush=True)
