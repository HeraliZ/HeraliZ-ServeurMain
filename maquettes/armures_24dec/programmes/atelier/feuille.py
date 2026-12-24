import sys, re
from reprise import *
from PIL import ImageDraw
sets="citadin rescape ranger woodland nomade gardien cobra sentinelle rempart vipere siberie scorpion contrat belier fennec blizzard barricade beton meute corbeau ours mastodonte titan".split()
piece, nom, k, col, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
T=[]
for s in sets:
    a=Ancienne(s)
    if piece not in a.pieces: continue
    for e in a.pieces[piece][1]:
        if re.fullmatch(nom,e.nom) and e.pave and e.part in ("body","right_arm","right_leg","head"):
            U=np.concatenate(e.uv)*(a.W,a.H); x0,y0=U.min(0).astype(int); x1,y1=np.ceil(U.max(0)).astype(int); T.append((s,Image.fromarray((a.img[y0:y1,x0:x1]*255).astype(np.uint8),"RGBA"))); break
w=max(t.width for _,t in T)*k+8; h=max(t.height for _,t in T)*k+20; n=(len(T)+col-1)//col
im=Image.new("RGB",(w*col,h*n),(90,60,110)); d=ImageDraw.Draw(im)
for i,(s,t) in enumerate(T): x,y=(i%col)*w,(i//col)*h; d.text((x+2,y+2),s,fill=(255,255,255)); q=t.resize((t.width*k,t.height*k),Image.NEAREST); im.paste(q,(x,y+16),q)
im.save(out); print(im.size,len(T))
