import numpy as np,re
from collections import Counter
from graphe import N,LA,Q,E
Z=np.load('monde.npz'); NOMS=Z['noms']; CH={k:Z[k] for k in Z.files if k!='noms'}; Y0=48
PASSE=re.compile(r'(^|:)(air|cave_air|void_air|grass|tall_grass|fern|large_fern|dead_bush|snow|vine|water|light|structure_void|dandelion|poppy|azure_bluet|oxeye_daisy|cornflower|allium|lily.*|sunflower|lilac|rose_bush|peony|seagrass|.*_tulip|sweet_berry_bush|torch|wall_torch|.*carpet|rail|redstone_wire|.*button|.*pressure_plate|cobweb|glow_lichen)(\[|$)')
nom=np.array([n.split('[')[0] for n in NOMS]); 
passe=np.array([n=='' or bool(PASSE.search(n)) for n in NOMS])
# feuillages et herbes du mod : traversables
passe|=np.array([bool(re.search(r'herbe|fougere|fleur|roseau|feuilles_mortes|flaque|papier|journa|tache|lichen|bruyere|ortie|ronce|buisson_bas',n)) for n in nom])
def col(x,z):
    x=int(np.floor(x)); z=int(np.floor(z)); c=CH.get('%d_%d'%(x>>4,z>>4)); return None if c is None else c[:,z&15,x&15]
if __name__=='__main__':
    k=Counter(); n=0; sol=Counter(); ec=[]
    for i in range(0,len(N),7):
        x,y,z=N[i]; c=col(x,z)
        if c is None: k['absent']+=1; continue
        yy=int(np.floor(y+.45))-Y0
        for d in range(0,4):
            b=c[yy+d]
            if d>=1 or True:
                if not passe[b]: k[(d,nom[b])]+=1
        # dessus du sol sous le milieu
        t=yy+2
        while passe[c[t]]: t-=1
        sol[nom[c[t]]]+=1; ec.append(t+Y0+1-y); n+=1
    print(n,k.most_common(40)); print(sol.most_common(25)); print(np.percentile(ec,[1,10,50,90,99]))
