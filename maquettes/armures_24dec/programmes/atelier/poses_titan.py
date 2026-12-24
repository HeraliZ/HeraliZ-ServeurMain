import sys; sys.argv=['x']
from planche_dz import *
import planche_dz; planche_dz.CLARTE=1.22
from vue_titan import habille
W,H=400,600; L=[('course',30),('course',80),('course',210),('accroupi',80),('accroupi',210),('rampe',30),('rampe',210),('tire',210),('assis',30),('assis',210)]; im=Image.new('RGB',(W*5,H*2))
for i,(p,a) in enumerate(L): sc=habille(S5,'titan',pose(p)); im.paste(jour(sc,W,H,a,15.0,44,8),((i%5)*W,(i//5)*H)); 
im.save(S5/'z_poses.png'); print('poses', sc.faces)
