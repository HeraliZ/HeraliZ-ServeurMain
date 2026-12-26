import sys
from voir import *
n=sys.argv[1]; r=AVANT if sys.argv[2]=="avant" else Path(sys.argv[2]); out=sys.argv[3]; tours=[int(x) for x in sys.argv[4].split(",")]; W,H=int(sys.argv[5]) if len(sys.argv)>5 else 620,900
im=Image.new("RGB",(W*len(tours),H))
for k,a in enumerate(tours): im.paste(carte(tenue(r,n),W,H,a,dist=66,fov=33,cible=(0,17.2,0)),(k*W,0))
im.save(out)
