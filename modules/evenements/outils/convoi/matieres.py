"""Matières poussées des véhicules (règle des textures du 26/12) : peinture de camouflage, acier, caoutchouc, toile tissée, cuir, plastique, verre. Le relief est cuit
avec la lumière : arêtes écaillées jusqu'à l'apprêt puis au métal, creux sales, boue projetée en bas, poussière dessus. Jamais de tache au hasard."""
from forge3d import *
class Noeuds:
    def __init__(self,nom):
        self.m=bpy.data.materials.new(nom); self.m.use_nodes=True; self.N=self.m.node_tree.nodes; self.L=self.m.node_tree.links; self.b=self.N['Principled BSDF']; g=self.N.new('ShaderNodeNewGeometry'); self.pos=g.outputs['Position']; self.nor=g.outputs['Normal']; self.vraie=g.outputs['True Normal']; self.alea=g.outputs['Random Per Island']
        s=self.N.new('ShaderNodeSeparateXYZ'); self.L.new(self.pos,s.inputs[0]); self.x,self.y,self.z=s.outputs; s=self.N.new('ShaderNodeSeparateXYZ'); self.L.new(self.nor,s.inputs[0]); self.nz=s.outputs[2]; MATIERES[nom]=self.m; self.h=None; self.rug=None
    def _e(self,n,i,v):
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        elif isinstance(v,tuple): n.inputs[i].default_value=(*v,1) if len(v)==3 and n.inputs[i].type=='RGBA' else v
        elif v is not None: self.L.new(v,n.inputs[i])
    def op(self,o,a,b=0.,c=None,borne=False): n=self.N.new('ShaderNodeMath'); n.operation=o; n.use_clamp=borne; self._e(n,0,a); self._e(n,1,b); self._e(n,2,c) if c is not None else None; return n.outputs[0]
    def fois(self,a,b): return self.op('MULTIPLY',a,b)
    def plus(self,a,b): return self.op('ADD',a,b)
    def haut(self,a,b): return self.op('MAXIMUM',a,b)
    def plage(self,v,a,b,c=0.,d=1.): n=self.N.new('ShaderNodeMapRange'); n.clamp=True; self._e(n,0,v); [self._e(n,i+1,q) for i,q in enumerate((a,b,c,d))]; return n.outputs[0]
    def mel(self,f,a,c,g='MIX'): n=self.N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=g; self._e(n,0,f); self._e(n,6,a); self._e(n,7,c); return n.outputs[2]
    def vec(self,ech=(1,1,1),rot=(0,0,0),dep=(0,0,0)): n=self.N.new('ShaderNodeMapping'); n.inputs['Scale'].default_value=ech; n.inputs['Rotation'].default_value=rot; n.inputs['Location'].default_value=dep; self.L.new(self.pos,n.inputs[0]); return n.outputs[0]
    def bruit(self,e,d=4,r=.55,v=None,dist=0.,dep=0.): n=self.N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=e; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; n.inputs['Distortion'].default_value=dist; self.L.new(v or (self.vec(dep=(dep,dep*1.7,dep*.6)) if dep else self.pos),n.inputs['Vector']); return n.outputs[0]
    def cellules(self,e,quoi='Distance',v=None,genre='F1'): n=self.N.new('ShaderNodeTexVoronoi'); n.feature=genre; n.inputs['Scale'].default_value=e; self.L.new(v or self.pos,n.inputs['Vector']); return n.outputs[quoi]
    def rgb(self,c): n=self.N.new('ShaderNodeRGB'); n.outputs[0].default_value=(*srvb(c),1); return n.outputs[0]
    def val(self,c,v): n=self.N.new('ShaderNodeHueSaturation'); self._e(n,'Value',v); self.L.new(c,n.inputs['Color']); return n.outputs[0]
    def arete(self,r=.012): n=self.N.new('ShaderNodeBevel'); n.inputs['Radius'].default_value=r; n.samples=4; d=self.N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; self.L.new(n.outputs[0],d.inputs[0]); self.L.new(self.vraie,d.inputs[1]); return self.op('SUBTRACT',1.,d.outputs['Value'])
    def creux(self,d=.10,a=.35,b=.95): n=self.N.new('ShaderNodeAmbientOcclusion'); n.inputs['Distance'].default_value=d; n.samples=5; return self.plage(n.outputs['AO'],a,b,1.,0.)
    def photo(self,nom,suf,ech,lin=True):
        f=list((MAT/nom).glob('*_'+suf+'.jpg')); t=self.N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(str(f[0]),check_existing=True); t.projection='BOX'; t.projection_blend=.3
        if lin: t.image.colorspace_settings.name='Non-Color'
        self.L.new(self.vec((1/ech,)*3),t.inputs[0]); return t.outputs[0]
    def gris(self,c): n=self.N.new('ShaderNodeRGBToBW'); self.L.new(c,n.inputs[0]); return n.outputs[0]
    def fin(self,c,rug,metal=0.,h=None,dist=.004,force=1.):
        self._e(self.b,'Base Color',c); self._e(self.b,'Roughness',rug); self._e(self.b,'Metallic',metal)
        if h is not None: n=self.N.new('ShaderNodeBump'); n.inputs['Strength'].default_value=force; n.inputs['Distance'].default_value=dist; self.L.new(h,n.inputs['Height']); self.L.new(n.outputs[0],self.b.inputs['Normal'])
        return self.m
def salir(n,c,r,boue=.0,haut=.95,poussiere=.0,creux=.8,cc='#2a2116'):
    """Creux sales, boue projetée d'en bas (bord net, gouttes au-dessus), poussière chaude dessus."""
    q=n.creux(.09); c=n.mel(n.fois(q,creux),c,srvb(cc)); r=n.mel(n.fois(q,creux),(r,)*3 if isinstance(r,float) else r,(.95,)*3)
    if poussiere: f=n.fois(n.fois(n.plage(n.nz,.55,.98),n.plage(n.bruit(3.1,6,.62),.30,.68,.35,1.)),poussiere); c=n.mel(f,c,srvb('#b39a66')); r=n.mel(f,r,(1.,)*3)
    if boue:
        b=n.bruit(4.2,9,.68); niveau=n.plus(n.z,n.plage(b,.3,.7,-.30,.30)); m=n.plage(niveau,haut*.62,haut*.50); g=n.plage(n.cellules(23.,v=n.vec((1,1,.75))),.16,.12); zone=n.plage(n.plus(n.z,n.plage(n.bruit(2.3,4),.3,.7,-.2,.2)),haut*1.25,haut*.55); g=n.fois(g,n.plage(zone,.15,.8)); fin=n.fois(zone,n.plage(n.bruit(38,5,.7),.45,.62)); f=n.fois(n.haut(n.haut(m,g),n.fois(fin,.55)),boue)
        t=n.mel(n.plage(n.bruit(11,7,.7),.35,.65),srvb('#8a683d'),srvb('#5a4024')); c=n.mel(f,c,t); r=n.mel(f,r,(.97,)*3); return c,r,f
    return c,r,0.
def peinture(nom,couleurs,graine=0.,boue=.9,poussiere=.24,usure=1.,haut=.95,uni=False,fin_=False):
    """fin_ : pièces minces (arceaux, cadres) : l'usure polit l'arête au lieu d'écailler partout."""
    n=Noeuds(nom); v,b,k=(n.rgb(q) for q in couleurs)
    if uni: c=v
    else:
        n1=n.bruit(.95,2.2,.45,dist=.9,dep=3.1+graine); n2=n.bruit(1.15,2.2,.45,dist=1.1,dep=9.7+graine); c=n.mel(n.plage(n1,.535,.548),v,b); c=n.mel(n.plage(n2,.605,.617),c,k)
    c=n.val(c,n.plage(n.alea,0,1,.93,1.08)); c=n.val(c,n.plage(n.bruit(2.2,5,.6),.25,.75,.90,1.10)); c=n.val(c,n.plage(n.z,.3,2.0,.92,1.07))
    # éraflures fines, couchées comme des branches qui frottent
    e=n.haut(n.plage(n.bruit(1,3,.6,n.vec((5,5,95),(0,.10,.0))),.725,.745),n.plage(n.bruit(1,3,.6,n.vec((7,7,120),(0,-.16,.0),(5,3,1))),.735,.75)); c=n.mel(n.fois(e,.45),c,srvb('#9a9468'))
    r=n.plage(n.bruit(7,4),.3,.7,.42,.60); r=n.mel(1.,(1.,1.,1.),r,'MULTIPLY')
    c,r,bo=salir(n,c,r,boue,haut,poussiere)
    h=n.plus(n.fois(n.bruit(150,2),.10),n.fois(bo,n.plage(n.bruit(45,6,.7),.3,.7,.6,1.8)) if boue else 0.); return n.fin(c,r,0.,h,.0035,.8)
def acier(nom,c0='#6f6a5f',rouille=.5,boue=.6,sombre=1.,metal=.55):
    n=Noeuds(nom); p=n.gris(n.photo('Metal021','Color',.7)); c=n.val(n.rgb(c0),n.plage(p,.15,.6,.72*sombre,1.25*sombre)); q=n.creux(.07); f=n.fois(n.plage(n.plus(n.fois(n.bruit(10,8,.7),.8),n.fois(q,.35)),.55,.70),rouille); c=n.mel(f,c,n.mel(n.bruit(30,5),srvb('#8a4a20'),srvb('#5a2f18')))
    r=n.mel(f,(.42,)*3,(.9,)*3); c,r,bo=salir(n,c,r,boue,.8,.25); return n.fin(c,r,metal,n.fois(n.bruit(70,5,.7),.4),.002,.7)
def gomme(nom='gomme2'):
    n=Noeuds(nom); c=n.val(n.rgb('#20201f'),n.plage(n.bruit(14,6,.65),.3,.7,.8,1.25)); c,r,bo=salir(n,c,(.85,)*3,.85,.52,.0,.6,'#4d3a22'); return n.fin(c,r,0,n.plus(n.fois(n.bruit(60,4),.3),n.fois(bo,1.2)),.004,.8)
def tissu(nom,c0,pas=.017,poussiere=.3,plis=.5,c1=None):
    """Toile tissée : fils croisés dessus-dessous, plis larges."""
    n=Noeuds(nom); k=2*math.pi/pas; u=n.plus(n.x,n.fois(n.y,.97)); w=n.plus(n.z,n.fois(n.y,.12)); s1=n.op('SINE',n.fois(u,k)); s2=n.op('SINE',n.fois(w,k)); d=n.op('SINE',n.fois(n.plus(u,w),k)); t=n.plage(n.fois(n.op('ABSOLUTE',s1),n.op('ABSOLUTE',s2)),0,1); p=n.bruit(3.2,3,.5)
    c=n.val(n.rgb(c0),n.plage(t,0,1,.70,1.14)); c=n.val(c,n.plage(n.bruit(5,5,.6),.3,.7,.86,1.12)); 
    if c1: c=n.mel(n.plage(n.bruit(1.6,2,.5,dist=.8),.52,.55),c,n.rgb(c1))
    c,r,_=salir(n,c,(.95,)*3,0.,0.,poussiere,.75); return n.fin(c,r,0,n.plus(n.fois(t,.35),n.fois(p,plis*4)),.006,.9)
def cuir(nom,c0='#3c2c20'):
    n=Noeuds(nom); q=n.cellules(95,'Distance'); c=n.val(n.rgb(c0),n.plage(q,.0,.6,.78,1.15)); c=n.val(c,n.plage(n.bruit(4,4),.3,.7,.85,1.15)); c,r,_=salir(n,c,(.5,)*3,0,0,.18,.8); return n.fin(c,r,0,n.plus(n.fois(q,.5),n.fois(n.bruit(5,3),1.5)),.003,.8)
def plastique(nom,c0,rug=.45,usure=.5):
    n=Noeuds(nom); c=n.val(n.rgb(c0),n.plage(n.bruit(9,4),.3,.7,.92,1.08)); c,r,_=salir(n,c,(rug,)*3,0,0,.25,.7); return n.fin(c,r,0,n.fois(n.bruit(190,2),.25),.0015,.7)
def bois(nom='bois2'):
    n=Noeuds(nom); c=n.photo('Wood060','Color',.9,False); c=n.mel(1.,n.val(c,1.5),(1.,.86,.62),'MULTIPLY'); c,r,_=salir(n,c,(.7,)*3,.0,.5,.2,.8); return n.fin(c,r,0,n.photo('Wood060','Displacement',.9),.003,.7)
def lampe(nom,c,f): n=Noeuds(nom); n.b.inputs['Base Color'].default_value=(*srvb(c),1); n.b.inputs['Emission Color'].default_value=(*srvb(c),1); n.b.inputs['Emission Strength'].default_value=f; n.b.inputs['Roughness'].default_value=.25; return n.m
def optique(nom,c0,c1,pas=.018):
    """Verre moulé d'un feu : stries et reflets."""
    n=Noeuds(nom); k=2*math.pi/pas; s=n.plage(n.op('SINE',n.fois(n.y,k)),-1,1); c=n.mel(s,srvb(c0),srvb(c1)); c,r,_=salir(n,c,(.18,)*3,.3,1.1,.1,.6); return n.fin(c,r,0,s,.003,.8)
def encre(nom,c0,use=.45):
    """Peinture au pochoir : à moitié partie."""
    n=Noeuds(nom); f=n.fois(n.plage(n.bruit(42,7,.75),.50,.60),use); t=n.N.new('ShaderNodeBsdfTransparent'); x=n.N.new('ShaderNodeMixShader'); c=n.val(n.rgb(c0),n.plage(n.bruit(12,4),.3,.7,.8,1.05)); n.fin(c,.6); o=n.N['Material Output']; n.L.new(f,x.inputs[0]); n.L.new(n.b.outputs[0],x.inputs[1]); n.L.new(t.outputs[0],x.inputs[2]); n.L.new(x.outputs[0],o.inputs['Surface']); return n.m
def coulure(nom,c0,long=.35):
    """Trace qui descend sous un boulon ou une charnière : dense en haut, elle s'efface (repère de l'objet : v = 0 en haut)."""
    n=Noeuds(nom); g=n.N.new('ShaderNodeAttribute'); g.attribute_name='chute'; f=n.fois(n.plage(g.outputs['Fac'],.0,1.,.0,.85),n.plage(n.bruit(1,4,.6,n.vec((55,55,3.5))),.42,.66)); t=n.N.new('ShaderNodeBsdfTransparent'); x=n.N.new('ShaderNodeMixShader'); n.fin(n.rgb(c0),.9); o=n.N['Material Output']; n.L.new(f,x.inputs[0]); n.L.new(t.outputs[0],x.inputs[1]); n.L.new(n.b.outputs[0],x.inputs[2]); n.L.new(x.outputs[0],o.inputs['Surface']); return n.m
