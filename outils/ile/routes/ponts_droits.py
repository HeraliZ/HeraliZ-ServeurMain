"""Redresse les ponts du réseau général (reseau.json) : ponts_droits.py [--ecrire]. Sans option : calcule, dessine planches/droits_N.jpg et ne change rien."""
import sys,json,pickle,time; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS, appliquer as AP, droit as DR
from voirie import *
from PIL import Image,ImageDraw,ImageFont
ICI=AS.ICI/'routes'
def preparer():
    AS.R.charger(); T=AS.lire_terrain(); res=json.loads((ICI/'reseau.json').read_text()); v=AP.chantier(T,{'general':res,'villes':[]},(0,0,40,40)); return T,res,v
def calculer(T,res,v,choix={},reglages={},seul=None):
    """{indice de route: (nouvelle ligne, ponts)}"""
    n=len(res['routes']); o={}; J={}
    for i,k,j,q,_ in v.carrefours: J.setdefault(i,set()).add(int(k)); J.setdefault(j,set()).add(int(q))
    for j in range(n):
        if seul and j not in seul: continue
        r=v.routes[j]; q=res['routes'][j]; P=reechantillonner(q['points'],.5); m=min(len(P),r.axe.n); P=P[:m] if len(P)>m else P; h=np.interp(np.arange(len(P)),np.arange(r.axe.n),r.axe.h); R={'nationale':44,'departementale':30,'piste':26,'neige':26,'chemin':12}[r.genre]
        b=sorted(J.get(j,())); X,l=DR.redresser(P,float(r.CH[0]),R,v.G,v.GE,v.gx,v.gz,h,bornes=b,choix=choix.get(j),dit=lambda s: print('   !!',j,q['nom'],s),**reglages.get(j,{}))
        if l: o[j]=(X,l,P)
    return o
def planche(v,o,f0='droits',k=3,cote=210):
    import zoom; from sol import Sol
    s=Sol(); ims=[]; F=ImageFont.load_default(15)
    for j,(X,l,P) in o.items():
        r=v.routes[j]
        for n,p in enumerate(l):
            if p.get('deja') and 'a' not in p: M=np.array([p.get('x',0),0]); 
            if p.get('axe') is None: M=P[(p['i'][0]+p['i'][1])//2]
            elif p.get('deja'): continue
            else: M=np.array([(p['a']+p['b'])/2,p['c']]) if p['axe']=='x' else np.array([p['c'],(p['a']+p['b'])/2])
            x0,z0=int(M[0])-cote//2,int(M[1])-cote//2; im,d,Q=zoom.carte(s,x0,z0,x0+cote,z0+cote,k)
            for i,q in enumerate(v.routes):
                m=(q.axe.P>[x0-5,z0-5]).all(1)&(q.axe.P<[x0+cote+5,z0+cote+5]).all(1)
                if m.any(): d.line([Q(*a) for a in q.axe.P[m][::2]],fill=(120,20,20) if i!=j else (230,60,40),width=3)
            if v.rail is not None:
                q=v.rail.P; m=(q>[x0-5,z0-5]).all(1)&(q<[x0+cote+5,z0+cote+5]).all(1); [d.ellipse((Q(*a)[0]-1,Q(*a)[1]-1,Q(*a)[0]+1,Q(*a)[1]+1),fill=(20,20,20)) for a in q[m]]
            m=(X>[x0-5,z0-5]).all(1)&(X<[x0+cote+5,z0+cote+5]).all(1); d.line([Q(*a) for a in X[m][::2]],fill=(255,240,60),width=3)
            if p.get('axe') and not p.get('deja'): a,b=((p['a'],p['c']),(p['b'],p['c'])) if p['axe']=='x' else ((p['c'],p['a']),(p['c'],p['b'])); d.line([Q(*a),Q(*b)],fill=(255,255,255),width=7)
            t='%d.%d %s %s'%(j,n,r.nom,r.genre[:5])+(' axe %s=%g L%.0f R%.0f écart %.0f eau %d'%('z' if p['axe']=='x' else 'x',p['c'],p['b']-p['a'],p['rmin'],p['ecart'],p['eau_dehors']) if p.get('axe') and not p.get('deja') else ' RIEN'); d.rectangle((0,0,cote*k,18),fill=(0,0,0)); d.text((4,1),t,fill=(255,255,255),font=F); ims.append(im)
    for a in range(0,len(ims),6):
        l=ims[a:a+6]; w=cote*k; im=Image.new('RGB',(w*3+12,(w+6)*((len(l)+2)//3)-6),(20,20,20)); [im.paste(m,((i%3)*(w+6),(i//3)*(w+6))) for i,m in enumerate(l)]; im.save(ICI/('planches/%s_%d.jpg'%(f0,a//6)),quality=85)
    print(len(ims),'traversées dessinées')
if __name__=='__main__':
    t=time.time(); T,res,v=preparer(); print('chantier %.0f s'%(time.time()-t)); o=calculer(T,res,v); print('calcul %.0f s'%(time.time()-t))
    for j,(X,l,P) in o.items():
        for n,p in enumerate(l): print(j,n,res['routes'][j]['nom'],{k:(round(a,1) if isinstance(a,float) else a) for k,a in p.items()})
    planche(v,o); pickle.dump({j:(X,l) for j,(X,l,P) in o.items()},open(AS.CACHE/'droits.pkl','wb'))
