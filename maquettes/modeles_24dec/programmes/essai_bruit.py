import time, sys
from base import CUIT
import atelier3d, catalogue
from cuire import *
ob=catalogue.faire('recycleur')
A=atelier3d.Scene(echantillons=24, **ob.scene)
for c in ob.paves:
    A.piece(c.nom,c.os)
    if c.detail and c.nom in ('montant_0','pupitre','moteur','pont'): c.detail(A,c)
for n,(d,k) in ob.groupes.items():
    A.piece(n,'groupe')
    if n in ('facade','flanc_o'): d(A)
import bpy
s=bpy.context.scene
atelier3d.PX=18
import os
os.makedirs('TRAVAIL/modeles/tmp/bruit',exist_ok=True)
for ech,deb in ((6,False),(24,False),(12,True),(24,True),(48,False)):
    s.cycles.samples=ech; s.cycles.use_denoising=deb
    if deb:
        s.cycles.denoiser='OPENIMAGEDENOISE'
        s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
        try: s.cycles.denoising_prefilter='ACCURATE'
        except Exception as e: print(e)
    for nom,f in (('caisson','north'),('montant_0','north'),('moteur','north'),('pont','up')):
        c=next(q for q in ob.paves if q.nom==nom)
        t=time.time()
        A.photo(c.nom,c.a,c.b,f,f'TRAVAIL/modeles/tmp/bruit/{nom}_{ech}_{int(deb)}.png',avec=c.avec)
        print('TEMPS',nom,ech,deb,round(time.time()-t,2),flush=True)
