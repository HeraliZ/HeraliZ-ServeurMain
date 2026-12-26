"""Colonnes du vrai monde (lecture seule) autour des chaussées : pour chaque tronçon utile, blocs de y=40 à y=135, gardés dans un .npz."""
import sys,struct,zlib,time; import numpy as np
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[4]/'outils')); from blocs_monde import nbt
from multiprocessing import Pool
from graphe import N
REG=__import__('os').environ.get('REGIONS','region')+'/'          # régions de la carte livrée (lecture seule)
Y0,Y1=48,144
C=set()
for x,_,z in N[::3]:
    for dx in (-10,0,10):
        for dz in (-10,0,10): C.add((int(np.floor((x+dx)/16)),int(np.floor((z+dz)/16))))
def lire(r):
    rx,rz=r; f=REG+f'r.{rx}.{rz}.mca'; out={}
    try: b=open(f,'rb').read()
    except OSError: return out
    for cx,cz in C:
        if cx>>5!=rx or cz>>5!=rz: continue
        i=4*((cx&31)+(cz&31)*32); o=int.from_bytes(b[i:i+3],'big')*4096
        if not o: continue
        n=int.from_bytes(b[o:o+4],'big'); d=nbt(zlib.decompress(b[o+5:o+4+n])); d=d.get('',d) if isinstance(d,dict) and '' in d and len(d)==1 else d
        A=np.full((Y1-Y0,16,16),'',object)
        for s in d['sections']:
            y=s['Y']*16
            if y<Y0 or y>=Y1 or 'block_states' not in s: continue
            bs=s['block_states']; P=[p['Name']+('' if 'Properties' not in p else '['+','.join(f'{k}={v}' for k,v in sorted(p['Properties'].items()))+']') for p in bs['palette']]
            if len(P)==1: A[y-Y0:y-Y0+16]=P[0]; continue
            bits=max(4,(len(P)-1).bit_length()); L=np.asarray(bs['data']).astype(np.int64).view(np.uint64); k=64//bits; ix=((L[:,None]>>(np.arange(k,dtype=np.uint64)*np.uint64(bits)))&np.uint64((1<<bits)-1)).reshape(-1)[:4096].astype(int)
            A[y-Y0:y-Y0+16]=np.array(P,object)[ix].reshape(16,16,16)
        out[cx,cz]=A
    return out
if __name__=='__main__':
    t=time.time(); G=sorted({(a>>5,b>>5) for a,b in C}); print(len(C),'troncons',len(G),'regions')
    noms={'':0}; res={}
    with Pool(2) as p:
        for d in p.imap_unordered(lire,G):
            for k,A in d.items():
                u,inv=np.unique(A.astype(str),return_inverse=True); m=np.array([noms.setdefault(x,len(noms)) for x in u],np.uint16); res['%d_%d'%k]=m[inv].reshape(A.shape)
    np.savez_compressed('monde.npz',noms=np.array(list(noms)),**res); print(len(res),'lus',len(noms),'etats',round(time.time()-t),'s')
