"""Écrit villes/routes_vues.py : points de vue des ponts, tunnels, viaducs, gares et passages à niveau pour les photos du vrai jeu, calculés sur le tracé du moment."""
import sys,json,math; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS, appliquer as AP, cours_gares as CG, essai_ponts as EP
ILE=AS.ICI; AS.R.charger(); T=AS.lire_terrain(); r=json.loads((ILE/'routes/reseau.json').read_text()); vi=AS.lire_villes(); v=AP.chantier(T,{'general':r,'villes':[dict(q,ville=n) for n,l,*_ in vi for q in l]},(0,0,40,40)); L=EP.liste(v,T); R=np.array(r['rail']['points']); G=''.join(v.rail.G); n=len(R); sol=T['h']+1.0+T['n']/8; eau=T['eau']; V=[]
def bas(x,z): a,b=int(z)+2048,int(x)+2048; return max(float(sol[a,b]),float(eau[a,b])+1)
def lac(dx,dz): return round(math.degrees(math.atan2(-dx,dz)))%360
def ajouter(nom,x,y,z,la,ta): V.append([nom,round(float(x),1),y if isinstance(y,str) else round(float(y),1),round(float(z),1),int(la),int(ta)])
def pont(style,nom=None,k=0): l=[p for p in L if p['style']==style and (nom is None or p['nom']==nom)]; return l[k] if len(l)>k else None
def repere(p): t=np.array([1.,0.] if p['axe']=='x' else [0.,1.]); return np.array([(p['a']+p['b'])/2,p['ligne']] if p['axe']=='x' else [p['ligne'],(p['a']+p['b'])/2]),t,t[::-1]
def cote(nom,p,recul,av=.16,haut=0,ta=2,c=1):
    if p is None: return
    M,t,w=repere(p); e=M+w*recul*c+t*(p['b']-p['a'])*av; d=M-e; ajouter(nom,e[0],max(bas(*e)+1.7,p['h']+haut),e[1],lac(*d),ta)
def tablier(nom,p,s,ta=3,vers=1,haut=1.72,dec=.8):
    """s : part du pont (0 à 1) où l'on se tient ; vers : sens du regard."""
    if p is None: return
    M,t,w=repere(p); e=M+t*(s-.5)*(p['b']-p['a'])+w*dec; ajouter(nom,e[0],p['h']+haut,e[1],lac(*(t*vers)),ta)
def voie(nom,i,recul,haut,ta): a,b=R[(i-recul)%n],R[(i-recul+6)%n]; ajouter(nom,a[0],a[1]+haut,a[2],lac(b[0]-a[0],b[2]-a[2]),ta)
def rail(nom,m,recul,c=1,haut=2,ta=2): p,t=R[m%n],R[(m+3)%n]-R[(m-3)%n]; t=np.array([t[0],t[2]]); t/=np.hypot(*t); w=np.array([-t[1],t[0]])*c; M=p[[0,2]]; e=M+w*recul+t*recul*.3; ajouter(nom,e[0],max(bas(*e)+1.7,p[1]+haut-4),e[1],lac(*(M-e)),ta)
def gare(nom,g,x,z,y,ta,vers):                                            # repère du volume : x le long (0 : milieu), z depuis le bord du quai ; vers : (x, z) regardé
    q=[u for u in r['gares'] if u['nom']==g][0]; b=CG.CHOIX[g]; l,P,bord=CG.TAILLE[b][:3]; e=CG.monde(q,b,l/2+x,bord+z); c=CG.monde(q,b,l/2+vers[0],bord+vers[1]); ajouter(nom,e[0],q['yquai']+y,e[1],lac(*(c-e)),ta)
ajouter('nationale_fontclaire',222,'+1.7',735,325,5); ajouter('carrefour_fontclaire',318,'+9',838,300,26); ajouter('rue_clairval',60,'+1.7',560,205,6)
P=pont('prison'); cote('prison_large',P,105,.05,5,1); cote('prison_rive',P,42,-.46,2,-1); tablier('prison_entree',P,-.06,-2); tablier('prison_milieu',P,.42,-3); tablier('prison_travee_tombee',P,.86,8,1,1.72,1.6); cote('prison_haut',P,60,-.30,46,24)
P=pont('glace'); cote('glace_cote',P,52,.10,1,1,-1); tablier('glace_entree',P,-.08,1); tablier('glace_milieu',P,.36,0); cote('glace_barge',P,60,.45,12,16,1)
P=pont('viaduc','D6'); cote('viaduc_valmont',P,46,.30,-4,-3); tablier('viaduc_valmont_dessus',P,.02,4); P=pont('viaduc','D4'); cote('ravin_bois_noir',P,30,.25,2,10); tablier('ravin_bois_noir_dessus',P,-.15,4)
P=pont('pierre','N6'); cote('pont_pierre',P,26,.20,0,2); tablier('pont_pierre_dessus',P,-.15,4); P=pont('treillis'); cote('pont_casse_auto',P,24,.20,2,2); tablier('pont_casse_auto_dessus',P,-.25,2)
cote('pont_port',pont('beton','N4'),30,.15,1,2); cote('pont_clairval',[p for p in L if p['nom']=='grand_rue'][0],16,.12,2,4); cote('chevalets_observatoire',pont('bois','C2'),30,.15,4,8); P=pont('ponton'); cote('debarcadere_labo',P,34,-.1,4,6); tablier('debarcadere_labo_dessus',P,.1,4)
i=[j for j in range(n) if G[j]=='P' and G[j-1]!='P']; l=[next(k for k in range(n) if G[(j+k)%n]!='P') for j in i]; j=i[int(np.argmax(l))]; voie('tunnel_marbois',j,34,2.6,2); voie('tunnel_dedans',j+40,0,2.4,1)
S=sorted(v.rail.troncons('T'),key=lambda q:-q[1]); rail('viaduc_train_1',S[0][0]+S[0][1]//2,46); rail('viaduc_train_2',S[1][0]+S[1][1]//2,40,-1); voie('viaduc_train_dessus',S[0][0]+8,14,2.6,6)
j=min(range(n),key=lambda q:abs(R[q][0]-930)+abs(R[q][2]-1080)); voie('tunnel_radio',j+34,0,2.4,0); V[-1][4]=(V[-1][4]+180)%360
gare('gare_bellerive','Bellerive',30,58,.7,-3,(0,20)); gare('quai_bellerive','Bellerive',24,2.6,1.7,1,(-30,2.6)); gare('hall_bellerive','Bellerive',8,10.5,1.7,3,(-6,20)); gare('gare_belcourt','Belcourt',24,44,.7,0,(0,14)); gare('gare_mirage','Mirage',-26,48,.7,-2,(0,14))
for m,g in (('port','Port-Margot'),('marbois','Marbois'),('valmont','Valmont'),('lac','Clairval-le-Lac'),('aerodrome','Aérodrome'),('radio','Radio'),('gaz','Gaz')): gare('gare_'+m,g,24,46,.7,-1,(0,14))
x=[j for j in range(n) if G[j]=='x' and G[j-1]!='x']
for c,j in enumerate(x[:2]): voie('passage_niveau_%d'%(c+1),j,16,3.2,10)
ajouter('piste_neige',-1003,'+1.7',-1340,8,6)
def route(nom,j,p,recul,ta=4):
    """Vue de conducteur sur la route j, « recul » mètres avant le point p."""
    A=min((q for q in v.routes if q.nom==j),key=lambda q:np.hypot(*(q.axe.P-p).T).min()).axe; i=int(A.arbre.query(p)[1]); k=max(0,i-int(recul/A.pas)); d=A.P[i]-A.P[k]; ajouter(nom,A.P[k][0],A.h[k]+1.72,A.P[k][1],lac(*d),ta)
P=pont('pierre','D4',1); cote('pont_ravin_bois_noir',P,24,.3,1,4); route('mur_train_n5','N5',(600,-745),26); route('lacet_mur','D4',(-1035,-365),30,8); route('barrage_n1','N1',(-239,836),34); route('barrage_n5','N5',(656,-586),34); route('ruelle_port','montee_chats',(-1424,625),14)
f=ILE/'villes/routes_vues.py'; f.write_text('"""Points de vue des routes, ponts, tunnels, voie ferrée et gares pour les photos du vrai jeu (écrit par routes/faire_vues.py)."""\nVUES = [\n'+''.join('    %s,\n'%json.dumps(q,ensure_ascii=False) for q in V)+']\nVOIES = []\nPOSES = []\n'); print(len(V),'vues'); [print(q) for q in V]
