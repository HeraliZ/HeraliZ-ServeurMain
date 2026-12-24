"""Ponts droits du réseau général : chaque traversée est reprise à la main (axe, rive à rive), les approches sont recalculées en courbes douces, les routes voisines raccrochées.
refaire_ponts.py            : calcule et écrit cache/reseau_essai.json + planches/neufs_N.jpg
refaire_ponts.py --ecrire   : remplace reseau.json (l'ancien est gardé dans cache/). Part toujours de cache/reseau_base_ponts.json (le tracé d'avant les ponts droits) : on peut relancer sans rien casser."""
import sys,json,time,shutil; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS, droit as DR
from courbes import *
ICI=AS.ICI/'routes'
# route : [(depuis, vers, [étapes], rayon mini voulu, raideur)] ; étape (x, z), ('x', z, x0, x1) ou ('z', x, z0, z1) : pont, dans le sens de la marche ; ('J', route, x, z) : arrivée d'équerre sur une autre route
RECETTES=[
 (4,[('=',(-1152,455),[('z',-1165.5,561,530)],60,14),((-1156,330),(-1328,61),[('z',-1149.5,262,250),(-1159,213),(-1186,181),(-1218,151),('x',128.5,-1261,-1287),(-1308,118)],40,12)]),
 (6,[((639,-444),(653,-673),[('z',645.5,-506,-518),(661,-548),(655,-592)],45,14),((655,-690),(422,-843),[(641,-736),(612,-748),(582,-752),(566,-755),(550,-760),(534,-771),(517,-781),('x',-784.5,494,483,3),(461,-806),(460,-826),(447,-840)],18,8)]),
 (7,[((227,746),(379,904),[(256,782),('x',799.5,279,299),(336,812),(364,848)],45,15)]),
 (11,[((-307,-905),(-452,-860),[('x',-852.5,-365,-378)],40,14)]),
 (12,[((-1103,-181),(-970,-104),[(-1060,-226),('x',-221.5,-1014,-995,3),(-975,-190)],26,11)]),
 (14,[((-92,235),(82,202),[('x',205.5,-9,13)],45,14),((126,184),'=',[(157,151),(182,131),(190,104)],30,12)]),
 (17,[((953,941),(894,1011),[('x',941.5,920,907,3),(886,963),(891,985)],20,8)]),
 (18,[((711,792),None,[(752,860),('z',775.5,935,955),(793,979),(818,975),(850,962),('J',17,884,960)],24,10)]),
 (19,[((-446,432),(-302,526),[('x',472.5,-401,-389)],36,14)]),
 (23,[((-1073,1527),(-1225,1516),[('x',1517.5,-1146,-1163)],45,14)]),
 (24,[((-995,915),(-857,1200),[(-955,936),(-912,962),(-888,994),('z',-885.5,1018,1099),(-884,1130),(-868,1158)],36,12)]),
 (25,[((1302,-749),'=',[(1298,-818),(1289,-862),(1264,-898),(1247,-920),('x',-948.5,1277,1464,3),(1477,-953)],26,9)]),
 (26,[((113,1009),None,[(166,948),(181,912),('x',889.5,241,264),(295,892)],26,10)]),
 (27,[((489,-195),(597,-234),[(480,-250),(491,-277),(507,-284),(530,-280),(549,-262),(553,-238),(563,-221)],18,7)]),
 (31,[('=',(1022,-84),[('x',-19,1131,1120),(1090,-32)],32,13)]),
 (34,[((597,-620),(406,-631),[(568,-618),(549,-603),(538,-568),(531,-543),(510,-541),(495,-552),(470,-574),(451,-585),(434,-597),(420,-611)],12,6)]),
 (36,[('=',None,[(186,850),('J',26,206,890)],14,7)]),
 (41,[((-1106,1102),None,[(-1085,1124),(-1071,1141),(-1045,1169),(-1026,1177),(-1008,1176),(-990,1167),(-970,1163),(-952,1157),(-934,1145),(-914,1136),('J',24,-885,1124)],14,7)]),
 (42,[((-46,-1724),(91,-1863),[('z',14,-1778,-1786)],34,13),((130,-1868),(304,-1740),[('z',204,-1801,-1789)],30,13)]),
 (45,[(None,'=',[('D',44,-943,-1220),('z',-923,-1167,-1090,4),(-917,-1071),(-895,-1059)],24,9)]),
 (48,[((-1033,-494),(-1117,-417),[(-1050,-497),(-1066,-503),('x',-505.5,-1095,-1129,3),(-1149,-489),(-1149,-472),(-1138,-452),(-1124,-434)],17,8)]),
 (49,[(None,(-895,-252),[('J',12,-976,-202),(-945,-209)],30,12),((-779,-142),(-753,8),[('z',-779.5,-88,-62)],45,14),((-766,-6),None,[('z',-728.5,50,62),('J',14,-716,93)],22,10)]),
 (51,[('=',(-713,-156),[('x',-181,-761,-751)],14,7),((-275,-443),(-354,-457),[('x',-486,-295,-328)],12,6)]),
 (52,[((1500,1275),None,[(1527,1277),(1541,1293),(1539,1345),('z',1538,1382,1440)],12,7)]),
]
# grands ponts décidés à la main : route, axe, ligne, début, fin, hauteur de la chaussée, style (les autres sont trouvés tout seuls sur l'eau)
OUVRAGES=[(4,'z',-1165.5,532,559,68,'beton'),(4,'z',-1149.5,251,262,67,'pierre'),(4,'x',128.5,-1286,-1263,68,'beton'),(7,'x',799.5,280,299,71,'pierre'),(24,'z',-885.5,1017,1100,83,'viaduc'),(25,'x',-948.5,1281,1461,75,'prison'),(26,'x',889.5,242,264,71,'treillis'),
 (45,'z',-923.,-1166,-1091,71,'glace'),(48,'x',-505.5,-1129,-1095,103,'viaduc'),(49,'z',-779.5,-88,-62,72,'pierre'),(49,'z',-728.5,49,62,79,'pierre'),(51,'x',-486.,-328,-295,156,'bois'),(52,'z',1538.,1384,1441,65,'ponton')]
def pres(P,q): return int(np.argmin(np.hypot(*(P-np.asarray(q,float)).T)))
def refaire(P,rec,routes,nom,T,avis):
    for depuis,vers,et,R,raide in rec:
        if not et:                                                        # sans étape : l'outil choisit seul
            continue
        ia=0 if depuis in('=',None) else pres(P,depuis); ib=len(P)-1 if vers in('=',None) else pres(P,vers)
        if ia>ib: raise ValueError('%s : sens %s %s'%(nom,depuis,vers))
        pts=[]; fixes=[]
        def ajoute(Q,f): 
            pts.append(np.atleast_2d(np.asarray(Q,float))); fixes.append(np.full(len(pts[-1]),f))
        if depuis is not None: ajoute(P[ia:min(ib,ia+7):2],True)
        for q in et:
            if q[0] in('x','z') and isinstance(q[0],str):
                a,b=q[2],q[3]; s=1 if b>a else -1; e=float(q[4]) if len(q)>4 else 5.0; u=np.arange(0,abs(b-a)+2*e+.01,1.0); w=a-s*e+s*u; ajoute(np.stack([w,np.full(len(u),q[1])],1) if q[0]=='x' else np.stack([np.full(len(u),q[1]),w],1),True)
            elif q[0]=='D':                                               # suite directe d'une route : on repart de son bout, dans le même sens
                H=routes[q[1]]; k=pres(H,q[2:]); routes[q[1]]=H[:k+1]; ajoute(H[max(0,k-0):k+1],True); d=H[k]-H[max(0,k-4)]; d/=np.hypot(*d); ajoute([H[k]+d*1.0,H[k]+d*2.0],True)
            elif q[0]=='J':
                H=routes[q[1]]; k=pres(H,q[2:]); J=H[k]; t=H[min(len(H)-1,k+4)]-H[max(0,k-4)]; t/=np.hypot(*t); n=np.array([-t[1],t[0]]); fin=vers is None and q is et[-1]; autre=pts[-1][-1] if fin else P[ib] if len(et)<2 else np.array([et[1][2],et[1][1]] if et[1][0]=='x' else [et[1][1],et[1][2]] if et[1][0]=='z' else et[1],float)
                n=n if (autre-J)@n>0 else -n; L=J+n*np.arange(0,13.)[:,None]; ajoute(L[::-1] if fin else L,True)
            else: ajoute([q],False)
        if vers is not None: ajoute(P[max(ia,ib-6):ib+1:2],True)
        # ligne brisée, points tous les blocs ; les morceaux fixes gardent leurs points
        X=[]; F=[]
        for Q,f in zip(pts,fixes):
            if X:
                a,b=X[-1],Q[0]; n=int(np.hypot(*(b-a)))
                for k in range(1,n): X.append(a+(b-a)*k/n); F.append(False)
            for p,g in zip(Q,f): X.append(p); F.append(bool(g))
        X=np.array(X); F=np.array(F); k=np.concatenate([[True],np.hypot(*np.diff(X,axis=0).T)>.05]); X,F=X[k],F[k]; F[0]=F[-1]=True
        Y=tendre(X,F,R,longueur=raide,ferme=False,pas=1.0,tours=40); r=rayons(Y,1.0,5.0); r[F]=1e5; m=int(np.argmin(r)); t=T.mouille(Y); t[F]=False; h=T.sol(Y); avis.append('%-12s %s -> %s : R mini %.0f (voulu %d) en (%d,%d) ; eau hors du pont %d ; dénivelé %.0f'%(nom,depuis,vers,r[m],R,*Y[m],int(t.sum()),h.max()-h.min()))
        P=DR.reechantillonner_droit(np.concatenate([P[:ia],Y,P[ib+1:]]))
    return P
def faire():
    AS.R.charger(); T=AS.lire_terrain(); G=T['h'].astype(np.float32)+1+T['n'].astype(np.float32)/8; GE=np.where(T['eau']>T['h'],T['eau']+.9,-99.).astype(np.float32); t=DR.Terrain(G,GE,-2048,-2048); d=json.loads((ICI/'cache/reseau_base_ponts.json').read_text()); R=[reechantillonner(np.array(a['points']),.5) for a in d['routes']]; vieux=[p.copy() for p in R]; avis=[]; faits=set()
    ordre=[17,12,14,24,26]+[i for i,_ in RECETTES if i not in(17,12,14,24,26)]; ordre.sort(key=lambda i: (i not in(17,12,14),i not in(24,26,49),0)); D=dict(RECETTES)
    for i in ordre: R[i]=refaire(R[i],D[i],R,'%d %s'%(i,d['routes'][i]['nom']),t,avis); faits.add(i)
    # bouts de route accrochés à une route qui a bougé : repris sur 45 blocs, d'équerre
    from scipy.spatial import cKDTree
    A=[cKDTree(p) for p in R]; V=[cKDTree(p) for p in vieux]
    for i in range(len(R)):
        for e in(0,-1):
            q=vieux[i][e]; hote=[j for j in range(len(R)) if j!=i and V[j].query(q)[0]<3]
            if not hote: continue
            j=min(hote,key=lambda j:A[j].query(R[i][e])[0]); ec=float(A[j].query(R[i][e])[0])
            if ec<1.5 or np.hypot(*(R[i][e]-q))>.5: continue
            p=R[i]; n=len(p); k=min(90,n//2); X=p[k] if e==0 else p[-1-k]; m=p[min(n-1,24)] if e==0 else p[max(0,n-25)]; J=R[j][A[j].query(m)[1]]; J=(J+R[j][A[j].query(q)[1]])/2
            rec=[(None,tuple(X),[('J',j,*J)],16,8)] if e==0 else [(tuple(X),None,[('J',j,*J)],16,8)]
            try: R[i]=refaire(p,rec,R,'raccord %d %s -> %d'%(i,d['routes'][i]['nom'],j),t,avis)
            except Exception as x: avis.append('raccord %d raté : %s'%(i,x))
    return d,R,vieux,avis,t,G,GE
def finir_reseau(ecrire_vrai):
    """Traversées de hameaux, portes et mesures refaites sur le nouveau tracé ; remplace reseau.json si demandé."""
    import completer as CO
    r,_=CO.relire(str(AS.CACHE/'reseau_essai.json')); r.finir(); r.controle(); f=ICI/'reseau.json' if ecrire_vrai else AS.CACHE/'reseau_essai.json'; av=json.loads((ICI/'cache/reseau_base_ponts.json').read_text())
    if ecrire_vrai: shutil.copy(f,ICI/('cache/reseau_%s.json'%time.strftime('%H%M'))); CO.image(r,ICI/'planches/reseau.jpg')
    CO.ecrire(r,f); ap=json.loads(f.read_text()); q=lambda d: {(p['zone'],p['route'],p['x'],p['z']) for p in d['portes']}; print('portes changées :',sorted(q(av)^q(ap))); print('traversées :',[(a['nom'],a['traversees'],b['traversees']) for a,b in zip(av['routes'],ap['routes']) if a['traversees']!=b['traversees']]); print('ouvrages :',sum(len(a.get('ouvrages',())) for a in ap['routes']))
if __name__=='__main__':
    t0=time.time(); d,R,vieux,avis,t,G,GE=faire(); print('\n'.join(avis))
    # les bouts de route accrochés à une route déplacée
    from scipy.spatial import cKDTree
    A=[cKDTree(p) for p in R]; V=[cKDTree(p) for p in vieux]
    for i,p in enumerate(R):
        for e in(0,-1):
            q=vieux[i][e]; hote=[j for j in range(len(R)) if j!=i and V[j].query(q)[0]<3]
            if hote and min(A[j].query(R[i][e])[0] for j in hote)>3: print('A RACCROCHER : bout %d de %d %s (%.0f,%.0f), hôte %s'%(e,i,d['routes'][i]['nom'],*q,[(j,d['routes'][j]['nom'],round(float(A[j].query(R[i][e])[0]))) for j in hote]))
    for a,p in zip(d['routes'],R): q=reechantillonner(p,2.0) if False else p[np.unique(np.concatenate([np.arange(0,len(p),4),[len(p)-1]]))]; a['points']=[[round(float(x),2),round(float(z),2)] for x,z in q]
    for a in d['routes']: a.pop('ouvrages',None); a.pop('pont',None); a.pop('tirant',None)
    for i,ax,c,a,b,h,st in OUVRAGES: d['routes'][i].setdefault('ouvrages',[]).append(dict(axe=ax,c=c,a=a,b=b,h=h,style=st))
    f=AS.CACHE/'reseau_essai.json'; f.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))); print('%.0f s'%(time.time()-t0))
    finir_reseau('--ecrire' in sys.argv)
