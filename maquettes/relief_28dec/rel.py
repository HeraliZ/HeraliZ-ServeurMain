import sys; sys.path.insert(0,'/home/user/HeraliZ-ServeurMain/outils/ile/terrain')
import numpy as np, coffre
from scipy import ndimage as nd
from pathlib import Path
d=coffre.lire(Path('/home/user/HeraliZ-ServeurMain/outils/ile/terrain/terrain.xz'))
print({k:(v.dtype,v.shape) for k,v in d.items()})
h=d['h'].astype(np.float32); eau=d['eau']
terre=(h>=62)&(eau<=-90)
np.savez(sys.argv[1],h=h.astype(np.int16),eau=eau.astype(np.int16),bio=d['bio'])
hh=h[::4,::4]; t=terre[::4,::4]
g=np.hypot(*np.gradient(nd.gaussian_filter(hh,2),4.0))
print('hauteur au-dessus de la mer: mediane %.0f, 75%% %.0f, 90%% %.0f, max %.0f'%(*np.percentile(h[terre]-62,[50,75,90]),h.max()-62))
for s in(.1,.25,.5,1): print('pente >%.2f : %.0f %% des terres'%(s,100*(g[t]>s).mean()))
r=nd.maximum_filter(hh,25)-nd.minimum_filter(hh,25)
print('denivele dans un carre de 100 blocs: mediane %.0f, 75%% %.0f, 90%% %.0f'%tuple(np.percentile(r[t],[50,75,90])))
