from voir import *
W,H=380,380; noms=["nocturne_cheveche","nocturne_hulotte","nocturne_effraie","nocturne_grand_duc"]; im=Image.new("RGB",(W*4,H*2))
for i,n in enumerate(noms):
    for j,v in enumerate((0,1)):
        sc=tenue(AVANT,n,nvg=v,lueur=bool(v)); im.paste(carte(sc,W,H,30,dist=44,fov=26,cible=(0,28,0),ombre=False),(i*W,j*H))
im.save("../sortie/avant_nvg.png")
