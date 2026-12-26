import sys
from PIL import Image
n,x,y,w,h,k,o=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
Image.open(f"DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory/textures/models/armor/{n}.png").convert("RGBA").crop((x,y,x+w,y+h)).resize((w*k,h*k),Image.NEAREST).save(o)
