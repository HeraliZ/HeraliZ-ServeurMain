"""Refait le tracé de quelques routes sur le terrain du moment, sans bouger les portes des villes ni les autres routes."""
from completer import *
def porte_fixe(a,bout):
    """Point fixe à la porte d'une ville, pour repartir exactement du même endroit."""
    z=a['de'] if bout==0 else a['vers']; k='porte_%s_%s'%(z,a['nom']); x,y=a['P'][0 if bout==0 else -1]; LIEU[k]=dict(id=k,nom='',x=float(x),z=float(y),r=4,ville=z); PASSE.add(k); return k
def refaire(r,l):
    """l : [(nom, de, vers, classe, étapes)] ; les anciennes sont retirées d'abord ; '=' devant une étape : porte de ville gardée."""
    vieux={}
    for nom,de,vers,_,_ in l:
        for a in list(r.aretes):
            if a['nom']==nom and a['de']==de and a['vers']==vers: vieux[(nom,de,vers)]=a; r.aretes.remove(a)
    for i,a in enumerate(r.aretes): a['id']=i
    r.pts=np.concatenate([a['P'] for a in r.aretes]); r.qui=[(i,k) for i,a in enumerate(r.aretes) for k in range(len(a['P']))]
    for nom,de,vers,cl,et in l:
        a=vieux.get((nom,de,vers)); e=[]
        for q in et: e.append(porte_fixe(a,0 if a['de']==q[1:] else 1) if q[0]=='=' else q)
        n0=len(r.aretes); r.itineraire(nom,cl,e)
        for b in r.aretes[n0:]:
            for k in('de','vers'):
                if b[k] and str(b[k]).startswith('porte_'): b[k]=LIEU[b[k]]['ville']
            if a and a.get('opt'): b['opt']=a['opt']
if __name__=='__main__':
    r,d=relire()
    refaire(r,[('D4','belcourt',None,'departementale',['=belcourt','bois_noir','rochebrune']),('D12',None,None,'departementale',['marbois','bois_noir']),('D10',None,'barrage_o','departementale',['saint_aubert','barrage_o']),('C2',None,'observatoire','chemin',['bois_noir','observatoire']),('C9','radio','embarcadere_labo','chemin',['=radio','embarcadere_labo'])])
    r.finir(); r.controle(); ecrire(r,ICI/'reseau.json'); image(r,ICI/'planches/reseau.jpg')
    for a in r.aretes[-8:]: print(a['id'],a['nom'],a['de'],a['vers'],a['stat'])
