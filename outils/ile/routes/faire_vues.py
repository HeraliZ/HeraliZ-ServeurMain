"""Écrit villes/routes_vues.py : points de vue des ponts, tunnels, viaducs, gares et passages à niveau, calculés sur le tracé du moment."""
import sys,json,math,pickle; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, cours_gares as CG
from pathlib import Path
ILE=Path('atelier/ile'); r=json.load(open(ILE/'routes/reseau.json')); Pt=json.load(open(ILE/'cache/ponts_liste.json')); G=json.load(open(ILE/'routes/pour_le_mod/reseau_v4.json'))['genre']; R=np.array(r['rail']['points']); n=len(R)
T=np.load(ILE/'terrain/terrain.npz'); sol=T['h']+1.0+T['n']/8; eau=T['eau']; V=[]
def bas(x,z): a,b=int(z)+2048,int(x)+2048; return max(float(sol[a,b]),float(eau[a,b])+1)
def lac(dx,dz): return round(math.degrees(math.atan2(-dx,dz)))%360
def ajouter(nom,x,y,z,la,ta): V.append([nom,round(float(x),1),y if isinstance(y,str) else round(float(y),1),round(float(z),1),int(la),int(ta)])
def pont(nom,route,k,recul,cote=1,haut=4,av=.25,ta=6):
    p=[q for q in Pt if q['nom']==route][k]; c=np.array(p['c']); t=np.array(p['t']); w=np.array([-t[1],t[0]])*cote; e=c+w*recul+t*recul*av; d=c-e; ajouter(nom,e[0],max(bas(*e)+1.7,p['y']+haut-3),e[1],lac(*d),ta)
def tablier(nom,route,k,s,ta=4,haut=1.7):
    p=[q for q in Pt if q['nom']==route][k]; a,c,t=(np.array(p[q]) for q in 'act'); e=a+(c-a)*min(1,2*s) if s<=.5 else c+t*p['L']*(s-.5); ajouter(nom,e[0],p['y']+haut,e[1],lac(*t),ta)
def voie(nom,i,recul,haut,ta): a,b=R[(i-recul)%n],R[(i-recul+6)%n]; ajouter(nom,a[0],a[1]+haut,a[2],lac(b[0]-a[0],b[2]-a[2]),ta)
def gare(nom,g,x,z,y,ta,vers): # repère du volume : x le long (0 : milieu), z depuis le bord du quai ; vers : (x, z) regardé
    q=[u for u in r['gares'] if u['nom']==g][0]; b=CG.CHOIX[g]; L,P,bord=CG.TAILLE[b][:3]; e=CG.monde(q,b,L/2+x,bord+z); c=CG.monde(q,b,L/2+vers[0],bord+vers[1]); ajouter(nom,e[0],q['yquai']+y,e[1],lac(*(c-e)),ta)
ajouter('nationale_fontclaire',222,'+1.7',735,325,5); ajouter('carrefour_fontclaire',318,'+9',838,300,26); ajouter('rue_clairval',60,'+1.7',560,205,6)
pont('pont_pierre','N6',0,20); tablier('prison_entree','D7',0,.02); pont('prison_cote','D7',0,70); tablier('prison_travee','D7',0,.44); pont('prison_rampe','D7',0,34,-1,3,-2.6)
k=[q for q in Pt if q['nom']=='G2']; m=max(range(len(k)),key=lambda i:k[i]['L']); tablier('glace_entree','G2',m,.01); pont('glace_cote','G2',m,44); tablier('glace_travee','G2',m,.40)
i=[j for j in range(n) if G[j]=='P' and G[j-1]!='P']; L=[next(k for k in range(n) if G[(j+k)%n]!='P') for j in i]; j=i[int(np.argmax(L))]; voie('tunnel_marbois',j,34,2.6,2); voie('tunnel_dedans',j+40,0,2.4,1)
k=[q for q in Pt if q['nom']=='train']; m=sorted(range(len(k)),key=lambda i:-k[i]['L']); pont('viaduc_lac','train',m[0],60,1,5); pont('viaduc_baie','train',m[1],52,-1,4)
gare('gare_bellerive','Bellerive',30,58,.7,-3,(0,20)); gare('quai_bellerive','Bellerive',24,2.6,1.7,1,(-30,2.6)); gare('hall_bellerive','Bellerive',8,10.5,1.7,3,(-6,20)); gare('gare_belcourt','Belcourt',24,44,.7,0,(0,14)); gare('gare_mirage','Mirage',-26,48,.7,0,(0,14)); gare('quai_lac','Clairval-le-Lac',-22,2.5,1.7,2,(20,4)); gare('gare_port','Port-Margot',-40,42,1.5,2,(0,10)); gare('gare_valmont','Valmont',-20,40,.7,-1,(0,12)); gare('gare_marbois','Marbois',18,30,.7,0,(0,10)); gare('gare_aerodrome','Aérodrome',22,38,.7,-1,(0,12)); gare('gare_radio','Radio',-24,34,.7,0,(0,12)); gare('gare_gaz','Gaz',36,46,1.5,1,(0,18))
x=[j for j in range(n) if G[j]=='x' and G[j-1]!='x']
for c,j in enumerate(x[:2]): voie('passage_niveau_%d'%(c+1),j,16,3.2,10)
f=ILE/'villes/routes_vues.py'; f.write_text('"""Points de vue des routes, ponts, tunnels, voie ferrée et gares pour les photos du vrai jeu (écrit par routes/faire_vues.py)."""\nVUES = [\n'+''.join('    %s,\n'%json.dumps(v,ensure_ascii=False) for v in V)+']\nVOIES = []\nPOSES = []\n'); print(len(V),'vues'); print(f.read_text()[:3000])
