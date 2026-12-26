"""Les trois véhicules du convoi militaire, sans marque : 4×4 tactique, camion bâché à six roues, blindé à huit roues. Mètres ; x avant, y gauche, z haut."""
from forge3d import *
KAKI='#686546'
def palette():
    return dict(
     kaki=matiere('kaki',KAKI,'PaintedMetal014',1.4,.35,.62,.0,.75,'#8f8d7c',.62,.85,.42,.0),
     kaki2=matiere('kaki2','#58573d','PaintedMetal014',1.2,.35,.62,.0,.6,'#8f8d7c',.62,.6,.38),
     sombre=matiere('sombre','#2f302a','Metal022',.9,.45,.6,.2,.55,'#77756a',.6,.9,.2),
     noir=matiere('noir','#1b1c1b','Metal022',.9,.35,.55,.1,.35,'#6d6b64',.5,.35,.2),
     gomme=matiere('gomme','#242423',None,1,0,.95,0,0,crasse=.6,boue=.72,tache=.15,bh=(.62,-.18)),
     jante=matiere('jante','#565439','PaintedMetal014',.8,.35,.6,0,.7,crasse=.75,boue=.8,bh=(.80,-.05)),
     vitre=matiere('vitre','#1a2226',None,1,0,.06,0,0,crasse=.35,poussiere=.5,tache=.25),
     acier=matiere('acier','#6d6c66','Metal021',.6,.6,.45,.4,.0,crasse=.6,rouille=.55),
     toile=matiere('toile','#6e6849',None,1,0,.95,0,0,crasse=.30,trame=.07,poussiere=.45,tache=.24),
     sable=matiere('sable','#8a7a58',None,1,0,.95,0,0,crasse=.6,trame=.07,poussiere=.3,tache=.18),
     bidon=matiere('bidon','#7d6f4c','PaintedMetal014',.8,.35,.6,0,.6,crasse=.6,poussiere=.3),
     bois=matiere('bois','#7a6547','Planks037A',1.2,.75,.85,0,.4,'#b09a74',.7,.5,.2),
     blanc=matiere('blanc','#d8d6c8',None,1,0,.5,0,0,crasse=.4,poussiere=.25),
     ambre=matiere('ambre','#c9731c',None,1,0,.35,0,0,crasse=.4),
     rouge=matiere('rouge','#8d1f18',None,1,0,.35,0,0,crasse=.4),
     phare=matiere('phare','#dfe3da',None,1,0,.15,0,0,crasse=.3))
# ------------------------------------------------------------------ roue (axe y, centre à l'origine, face extérieure vers +y)
def roue(P,r=.52,l=.32,crampons=18,ecrous=8):
    g=P['gomme']; j=P['jante']; h=l/2; rj=r*.60
    tour([(rj,-h*.80),(r*.80,-h),(r*.945,-h*.96),(r,-h*.72),(r,h*.72),(r*.945,h*.96),(r*.80,h),(rj,h*.80)],g,n=20,jeu_=([(rj,-h*.85),(r*.93,-h),(r*1.01,-h*.70),(r*1.01,h*.70),(r*.93,h),(rj,h*.84)],12))
    tour([(rj,h*.80),(rj*.96,h*.86),(rj*.90,h*.60),(rj*.62,h*.30),(rj*.55,h*.42),(rj*.24,h*.46),(rj*.22,h*.74),(0.001,h*.76)],j,n=20,jeu_=([(rj,h*.84),(rj*.60,h*.36),(0.,h*.50)],12))
    tour([(rj,-h*.80),(rj*.9,-h*.3),(0.001,-h*.3)],P['sombre'],n=14,jeu_=([(rj,-h*.62),(0.,-h*.62)],6))
    k=2*math.pi/crampons
    for i in range(crampons):
        for s in (1,-1):
            b=i*k+(k/2 if s<0 else 0)
            V=[(rr*math.cos(b+da*k),s*y*h,rr*math.sin(b+da*k)) for rr in (r*.985,r*1.035) for da,y in ((-.42,.06),(.10,.06),(.46,.76),(-.06,.76))]
            solide(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g,.006,jeu=False)
            V=[(q*math.cos(t),s*y,q*math.sin(t)) for y,q in ((h*.955,r*.985),(h*1.03,r*.90),(h*.90,r*.94),(h*.96,r*.86)) for t in (b+.06*k,b+.46*k)]
            solide(V,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],g,0,jeu=False)
    for i in range(ecrous): a=2*math.pi*i/ecrous; p=Vector((rj*.42*math.cos(a),h*.43,rj*.42*math.sin(a))); tube(p,p+Vector((0,.022,0)),.020,P['acier'],6,jeu=False)
    for i in range(16): a=2*math.pi*i/16; p=Vector((rj*.93*math.cos(a),h*.80,rj*.93*math.sin(a))); tube(p,p+Vector((0,.014,0)),.011,P['acier'],6,jeu=False)
def arc(cx,cz,r,a0,a1,n): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def jerrican(x,y,z,m,P,axe='x'):
    """Bidon de 20 litres debout, posé en (x,y,z), large selon axe."""
    a,b=(.17,.085) if axe=='x' else (.085,.17); boite(x-a,y-b,z,x+a,y+b,z+.43,m,.03)
    for d in (-.045,0,.045):
        if axe=='x': boite(x-.12,y+d-.008,z+.45,x+.06,y+d+.008,z+.475,m,.004,jeu=False)
        else: boite(x+d-.008,y-.12,z+.45,x+d+.008,y+.06,z+.475,m,.004,jeu=False)
    q=(x+.11,y) if axe=='x' else (x,y+.11); tube((*q,z+.42),(*q,z+.475),.03,P['noir'],8,jeu=False)
def rouleau(x0,y0,z,x1,y1,r,m,P,sangles=3):
    """Toile roulée et sanglée."""
    a,b=Vector((x0,y0,z)),Vector((x1,y1,z)); tube(a,b,r,m,10); d=(b-a).normalized()
    for i in range(sangles): tour([(r*1.05,-.018),(r*1.05,.018)],P['noir'],a.lerp(b,(i+.5)/sangles),'x' if abs(d.x)>.5 else 'y',12,jeu=False)
def mitrailleuse(P,x,y,z,c=1.0):
    """Mitrailleuse lourde sur son affût, canon vers l'avant ; pivot en (x,y,z)."""
    n=P['noir']; boite(x-.38*c,y-.055*c,z,x+.32*c,y+.055*c,z+.15*c,n,.01)
    for a,b,r in ((.32,.70,.040),(.70,1.30,.021),(1.30,1.40,.030)): tube((x+a*c,y,z+.085*c),(x+b*c,y,z+.085*c),r*c,n,8)
    boite(x-.12*c,y+.06*c,z-.10*c,x+.16*c,y+.22*c,z+.09*c,P['kaki2'],.01); boite(x+.02*c,y+.05*c,z+.09*c,x+.10*c,y+.10*c,z+.14*c,P['acier'],.004,jeu=False)
    for s in (1,-1): tube((x-.38*c,y+s*.07*c,z+.13*c),(x-.50*c,y+s*.07*c,z+.13*c),.013*c,n,6)
    boite(x-.06*c,y-.015,z+.15*c,x-.02*c,y+.015,z+.19*c,n,.003,jeu=False)
def numero(txt,pos,h,m,cote):
    """Chiffres au pochoir sur un flanc (détail seulement : ils n'existent que dans l'image)."""
    c=bpy.data.curves.new('n','FONT'); c.body=txt; c.size=h; c.extrude=.0015; o=bpy.data.objects.new('n',c); bpy.context.scene.collection.objects.link(o); o.location=pos; o.rotation_euler=(math.pi/2,0,math.pi if cote>0 else 0); c.materials.append(m)
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q=bpy.data.objects.new('numero',me); q.matrix_world=o.matrix_world.copy(); bpy.context.scene.collection.objects.link(q); bpy.data.objects.remove(o); q['jeu']=0; q['groupe']='caisse'; PIECES.append(q); return q
def milieu(t,x,a,b): return min(t*a,t*b),max(t*a,t*b)
def placer_roues(P,L,R,l):
    """Copies d'une roue pour l'image d'essai."""
    a=len(PIECES); groupe('roue'); roue(P,R,l); W=PIECES[a:]; groupe('caisse')
    for x,y,z in L:
        M=Matrix.Translation((x,y,z))@(Matrix.Identity(4) if y>0 else Matrix.Rotation(math.pi,4,'Z'))
        for o in W: c=o.copy(); c.matrix_world=M; bpy.context.scene.collection.objects.link(c)
    for o in W: o.hide_render=True
