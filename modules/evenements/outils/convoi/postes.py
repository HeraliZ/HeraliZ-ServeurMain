"""Places des soldats de la plateforme pétrolière, contrôlées sur les blocs de la carte (lecture seule) : écrit postes.json, à recopier dans plateforme.json.
REGIONS : dossier des régions de la carte livrée."""
import sys,zlib,numpy as np
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[4]/'outils')); from blocs_monde import nbt
REG=__import__('os').environ.get('REGIONS','region')+'/'; X0,X1,Y0,Y1,Z0,Z1=-1968,-1792,48,160,240,432
noms={'minecraft:air':0}; V=np.zeros((Y1-Y0,Z1-Z0,X1-X0),np.uint16); be=[]
for cx in range(X0>>4,X1>>4):
    for cz in range(Z0>>4,Z1>>4):
        b=open(REG+f'r.{cx>>5}.{cz>>5}.mca','rb').read(); i=4*((cx&31)+(cz&31)*32); o=int.from_bytes(b[i:i+3],'big')*4096
        if not o: continue
        n=int.from_bytes(b[o:o+4],'big'); d=nbt(zlib.decompress(b[o+5:o+4+n])); d=d.get('',d) if '' in d and len(d)==1 else d
        for e in d.get('block_entities',[]): be.append((e.get('id'),e['x'],e['y'],e['z'],{k:v for k,v in e.items() if k not in('id','x','y','z','keepPacked') and not isinstance(v,(list,dict))}))
        for s in d['sections']:
            y=s['Y']*16
            if y<Y0 or y>=Y1 or 'block_states' not in s: continue
            bs=s['block_states']; P=np.array([noms.setdefault(p['Name']+('' if 'Properties' not in p else '['+','.join(f'{k}={v}' for k,v in sorted(p['Properties'].items()))+']'),len(noms)) for p in bs['palette']],np.uint16)
            if len(P)==1: A=np.full((16,16,16),P[0])
            else: bits=max(4,(len(P)-1).bit_length()); L=np.asarray(bs['data']).astype(np.int64).view(np.uint64); k=64//bits; A=P[((L[:,None]>>(np.arange(k,dtype=np.uint64)*np.uint64(bits)))&np.uint64((1<<bits)-1)).reshape(-1)[:4096].astype(int)].reshape(16,16,16)
            V[y-Y0:y-Y0+16,cz*16-Z0:cz*16-Z0+16,cx*16-X0:cx*16-X0+16]=A
N=list(noms); vide=lambda n: any(k in n for k in ('minecraft:air','cave_air','light[','water','torch','carpet','lichen','button','_sign','seagrass','kelp','bubble','lever','garde_corps')) or n=='minecraft:light'
lib=np.array([vide(n) for n in N]); eau=np.array(['water' in n or 'kelp' in n or 'seagrass' in n for n in N]); L=lib[V]; W=eau[V]
debout=np.zeros_like(L); debout[1:-1]=~L[:-2]&L[1:-1]&L[2:]&~W[1:-1]
D=debout
import json
ok=lambda x,z,y: D[y-Y0,z-Z0,x-X0]
G=[(-1886,340,73,180,'fusilier'),(-1868,322,73,-90,'fusilier'),(-1893,318,73,0,'fusilier'),
   (-1884,354,81,0,'fusilier'),(-1861,335,81,-90,'appui'),(-1917,341,81,90,'fusilier'),(-1880,347,81,-20,'fusilier'),(-1890,313,81,180,'fusilier'),
   (-1886,354,91,0,'precision'),(-1864,315,91,-120,'fusilier'),(-1893,336,91,-60,'fusilier'),
   (-1879,340,96,0,'appui'),(-1874,323,96,-120,'fusilier'),
   (-1912,351,101,20,'fusilier'),(-1900,316,101,-150,'precision'),
   (-1908,337,105,-90,'chef'),(-1902,328,105,-130,'fusilier')]
R=[(-1912,347,73,0),(-1889,322,73,90),(-1864,335,73,-90),(-1881,337,73,0),(-1918,315,81,90),(-1872,341,81,0),(-1889,328,81,-90),(-1893,349,81,-90),(-1864,341,81,-90),(-1876,321,81,180),(-1918,353,81,45),
   (-1890,351,91,45),(-1878,343,91,-90),(-1892,325,91,-90),(-1862,319,91,0),(-1889,338,96,0),(-1887,323,96,180),(-1873,337,96,-90),(-1912,316,101,150),(-1899,350,101,-30),(-1914,330,105,90),(-1905,344,105,0),(-1901,335,105,-90),(-1911,323,105,180)]
RO=[[(-1892,320,91),(-1878,320,91),(-1863,320,91)],[(-1917,344,81),(-1917,322,81),(-1917,313,81)],[(-1885,312,81),(-1866,312,81)],[(-1893,346,73),(-1893,326,73)]]
for n,l in (('garde',G),('renfort',R),('ronde',[p for r in RO for p in r])):
    for p in l:
        if not ok(*p[:3]):
            x,z,y=p[:3]; q=[(abs(a-x)+abs(b-z),a,b) for a in range(x-5,x+6) for b in range(z-5,z+6) if ok(a,b,y)]; print(n,p,'NON ; plus pres',sorted(q)[:3])
o={'postes':[{'x':x+.5,'y':y,'z':z+.5,'cap':c,'role':r} for x,z,y,c,r in G]+[{'role':'fusilier','ronde':[[x+.5,y,z+.5] for x,z,y in r]} for r in RO],'renforts':[{'x':x+.5,'y':y,'z':z+.5,'cap':c} for x,z,y,c in R]}
json.dump(o,open('postes.json','w')); print(len(G),len(RO),len(R),ok(-1910,334,105))
