"""Le 4×4 tactique, version poussée (26/12) : cabine creuse, vitres transparentes, poste de conduite complet, camouflage à trois teintes, usure logique."""
from pieces3d import *
from matieres import *
VERT,BRUN,SUIE='#4d5b30','#5e4429','#24251d'
def palette_fine():
    p=dict(peau=peinture('peau',(VERT,BRUN,SUIE)),dedans=peinture('dedans',('#75834f','#75834f','#75834f'),boue=0.,poussiere=.18,usure=.7,uni=True),noir=peinture('noir2',('#2b2d2a',)*3,boue=.45,poussiere=.20,usure=.8,haut=.62,uni=True,fin_=True),
     acier=acier('acier2'),chassis=acier('chassis','#3a352c',.35,.95,.7,.2),gomme=gomme(),jante=peinture('jante2',('#5d6a35',)*3,boue=.85,poussiere=.1,usure=1.,haut=.70,uni=True),toile=tissu('toile2','#7d7446',.018),sable=tissu('sable2','#b08f56',.017),siege=tissu('siege','#8c7850',.014,.25,.3),
     cuir=cuir('cuir2'),plast=plastique('plast','#262624'),plast2=plastique('plast2','#4b5236'),bois=bois(),rouge=plastique('rouge2','#a8261b',.35),blanc=plastique('blanc2','#d9d2bd',.5),bleu=plastique('bleu2','#2f5f86',.4),
     tapis=gomme_tapis(),phare=optique('phare2','#e9e6d6','#9fa8a6',.022),ambre=optique('ambre2','#e08a1e','#8d470c',.014),feu=optique('rouge_feu','#c22a1c','#5e0d0a',.014),encre=encre('encre','#e4dcc2',.22),encre_n=encre('encre_n','#15140f',.15),encre_j=encre('encre_j','#d8a21c',.20),encre_r=encre('encre_r','#b5281c',.20),
     rouille=coulure('coul_r','#6b3418'),crasse=coulure('coul_c','#2b2013'),cadran=lampe('cadran','#0f1311',.0),aig=lampe('aig','#f0e3b4',.55),voyant_v=lampe('voyant_v','#48d06a',1.2),voyant_r=lampe('voyant_r','#e2432c',1.0),papier=plastique('papier','#d6c69c',.9,.0),miroir=plastique('miroir','#a9bcc4',.12,.0),episcope=episcope())
    p.update(kaki=p['peau'],kaki2=p['peau'],sombre=p['chassis'],vitre=p['episcope'],bidon=p['plast2'])
    return p
def episcope():
    """Verre épais d'un épiscope : vert profond, le ciel pris dans le haut."""
    n=Noeuds('episcope'); c=n.mel(n.plage(n.bruit(6,2),.35,.65),srvb('#16302b'),srvb('#2c5148')); c=n.mel(n.plage(n.nz,-.2,.9),c,srvb('#46696a')); c,r,_=salir(n,c,(.12,)*3,0,0,.2,.7); return n.fin(c,r)
def gomme_tapis():
    n=Noeuds('tapis'); k=2*math.pi/.05; s=n.plage(n.op('SINE',n.fois(n.y,k)),-.2,.3); c=n.mel(s,srvb('#1b1b19'),srvb('#34332f')); c,r,_=salir(n,c,(.9,)*3,0,0,.65,.8); return n.fin(c,r,0,s,.006,.9)
def texte(t,pos,h,m,rot=(math.pi/2,0,0),ep=.0012,centre=False):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=h; c.extrude=ep; c.align_x='CENTER' if centre else 'LEFT'; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); o.location=pos; o.rotation_euler=rot; c.materials.append(m); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q=bpy.data.objects.new('texte',me); q.matrix_world=o.matrix_world.copy(); bpy.context.scene.collection.objects.link(q); bpy.data.objects.remove(o); q['jeu']=0; q['groupe']='caisse'; PIECES.append(q); return q
def percer(o,outils,biseau=.008,dedans=None):
    """Retire les volumes outils d'une pièce : le résultat est un maillage neuf (même matière), pour le détail comme pour le jeu."""
    for q in outils: q.display_type='WIRE'; d=o.modifiers.new('p','BOOLEAN'); d.operation='DIFFERENCE'; d.solver='EXACT'; d.object=q; d.material_mode='TRANSFER'
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n=bpy.data.objects.new('perce',me); bpy.context.scene.collection.objects.link(n); n['jeu']=o['jeu']; n['groupe']=o['groupe']; PIECES.append(n)
    for q in outils+[o]: PIECES.remove(q); bpy.data.objects.remove(q)
    if biseau: d=n.modifiers.new('b','BEVEL'); d.width=biseau; d.segments=2; d.limit_method='ANGLE'; d.angle_limit=math.radians(38)
    for p in me.polygons: p.use_smooth=False
    return n
def fin(o,f): o['finesse']=f; return o
def trace(P,x,y,z,l,h,cote,m):
    """Coulure posée sur un flanc : bande fine qui descend de h sous le point ; « chute » : 0 en bas, 1 en haut."""
    y0=y+cote*.0016; o=plaque([(x-l/2,y0,z-h),(x+l/2,y0,z-h),(x+l/2,y0,z),(x-l/2,y0,z)][::1 if cote<0 else -1],.0004,m,0,jeu=False); a=o.data.attributes.new('chute','FLOAT','POINT')
    for v in o.data.vertices: a.data[v.index].value=1. if (o.matrix_world@v.co).z>z-h/2 else 0.
    return o
def cordon(P,a,b,m,r=.006):
    """Cordon de soudure : petites écailles."""
    a,b=Vector(a),Vector(b); n=max(2,int((b-a).length/.016))
    for i in range(n): tube(a.lerp(b,i/n),a.lerp(b,(i+.8)/n),r*(1+.15*math.sin(i*2.1)),m,6,jeu=False)
def cadran_(P,c,r,ech,val,n=9,titre=''):
    """Cadran rond, face vers l'arrière du véhicule : graduations, chiffres, aiguille."""
    x,y,z=c; tour([(r*1.18,-.012),(r*1.18,.004),(r*1.02,.006),(r*1.02,-.002)],P['plast'],c,'x',16,ferme=False,jeu=False); tour([(r*1.05,-.004),(.0005,-.004)],P['cadran'],c,'x',16,jeu=False)
    f=lambda a,q: (x-.0060,y-q*math.sin(a),z+q*math.cos(a))
    for i in range(n):
        a=math.radians(-130+260*i/(n-1)); tube(f(a,r*.80),f(a,r*.95),.0016,P['aig'],4,jeu=False)
    a=math.radians(-130+260*val); tube(f(a+math.pi,r*.15),f(a,r*.74),.0024,P['voyant_r'],4,jeu=False);
def siege(P,x,y,l=.50,haut=.62,z=.69):
    """Siège militaire : cadre d'acier, coussins de toile à côtes, appui-tête, sangles."""
    s,c,n=P['siege'],P['cuir'],P['noir']
    boite(x-.24,y-l/2,z,x+.26,y+l/2,z+.05,n,.012); boite(x-.23,y-l/2+.015,z+.05,x+.27,y+l/2-.015,z+.16,s,.035)
    for i in range(4): boite(x-.20,y-l/2+.05+.108*i,z+.150,x+.25,y-l/2+.05+.108*i+.082,z+.172,s,.018,jeu=False)
    B=[(x-.235,y-l/2+.015),(x-.235,y+l/2-.015)]; solide([(x-.19,y-l/2+.02,z+.12),(x-.19,y+l/2-.02,z+.12),(x-.30,y+l/2-.04,z+haut+.12),(x-.30,y-l/2+.04,z+haut+.12),(x-.30,y-l/2+.02,z+.12),(x-.30,y+l/2-.02,z+.12),(x-.40,y+l/2-.04,z+haut+.12),(x-.40,y-l/2+.04,z+haut+.12)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],s,.035)
    for i in range(4):
        w=y-l/2+.06+.102*i; solide([(x-.182,w,z+.18),(x-.182,w+.078,z+.18),(x-.290,w+.078,z+haut+.06),(x-.290,w,z+haut+.06),(x-.20,w,z+.18),(x-.20,w+.078,z+.18),(x-.31,w+.078,z+haut+.06),(x-.31,w,z+haut+.06)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],s,.016,jeu=False)
    boite(x-.415,y-.13,z+haut+.17,x-.315,y+.13,z+haut+.33,c,.03); [tube((x-.36,y+d,z+haut+.10),(x-.36,y+d,z+haut+.18),.010,P['acier'],6) for d in (-.07,.07)]
    for d in (-.15,.15): cintre([(x-.33,y+d,z+haut+.13),(x-.285,y+d,z+haut+.11),(x-.19,y+d*.95,z+.30),(x-.06,y+d*.7,z+.185)],.016,P['sable'],5)
    boite(x-.09,y-.04,z+.175,x-.02,y+.04,z+.20,P['acier'],.006)
def quatre(P):
    k,s,n,ac=P['peau'],P['chassis'],P['noir'],P['acier']; W=1.03; ESS=(1.52,-1.50); R=.52; ep=.05
    # ---- châssis, bas de caisse creux sous la cabine
    fin(boite(-2.25,-.56,.44,2.18,.56,.64,s,.03),.35)
    A=[(2.30,.80),(2.30,1.14),(2.22,1.22),(.98,1.36),(-2.30,1.36),(-2.34,1.30),(-2.34,.78),(ESS[1]-.66,.70)]+arc(ESS[1],.52,.66,165,15,7)+[(-.80,.62),(.82,.62)]+arc(ESS[0],.52,.66,165,15,7)
    bas=profil(A,-W,W,k,0); cab=[(.78,.68),(.92,.86),(.92,1.40),(-1.68,1.40),(-1.68,1.26),(-.86,1.26),(-.80,.68)]; percer(bas,[profil(cab,-W+ep,W-ep,P['dedans'],0)],.012)
    # ---- habitacle creux, vitres percées
    H=[(1.02,1.352),(.30,1.98),(.16,2.03),(-1.50,2.03),(-1.62,1.98),(-1.78,1.352)]; coq=profil(H,-W+.01,W-.01,k,0,y_haut=.84,z_bas=1.35,z_haut=2.03)
    I=[(.93,1.30),(.27,1.94),(.14,1.975),(-1.48,1.975),(-1.58,1.94),(-1.70,1.30)]; dedans=profil(I,-W+.06,W-.06,P['dedans'],0,y_haut=.795,z_bas=1.30,z_haut=1.975); out=[dedans]
    Y=lambda z: (W-.01)*(1-(z-1.35)/.68)+.84*(z-1.35)/.68; q=lambda t,x,z,e=0.: (x,t*(Y(z)+e),z); BAIES=((.84,.04,.36),(-.14,-.86,-.14),(-1.02,-1.56,-1.02))
    for t in (1,-1):
        for x0,x1,xh in BAIES:
            g=[(x0,1.44),(xh,1.90),(x1,1.90),(x1,1.44)]; V=[q(t,a,b,e) for e in (-.12,.06) for a,b in g]; out.append(solide(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k,0))
    d=Vector((.30-1.02,0,1.98-1.35)).normalized(); nn=Vector((d.z,0,-d.x)); p=lambda u,y,e=0.: Vector((1.02,0,1.35))+d*u+Vector((0,y,0))+nn*e; PB=[]
    for t in (1,-1):
        Q=[(.11,t*.055),(.11,t*.89),(.84,t*.765),(.84,t*.055)]; PB.append(Q); out.append(solide([p(a,b,e) for e in (-.14,.06) for a,b in Q],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k,0))
    percer(coq,out,.007)
    # ---- vitres (groupe à part, dessinées en dernier) et joints
    groupe('verre')
    for t in (1,-1):
        for x0,x1,xh in BAIES: g=[(x0,1.44),(xh,1.90),(x1,1.90),(x1,1.44)]; Q=[q(t,a,b,-.018) for a,b in g]; solide(Q,[(0,1,2,3)],P['miroir'],0)
    for Q in PB: solide([p(a,b,-.018) for a,b in Q],[(0,1,2,3)],P['miroir'],0)
    groupe('caisse')
    for t in (1,-1):
        for x0,x1,xh in BAIES:
            g=[(x0,1.44),(xh,1.90),(x1,1.90),(x1,1.44)]
            for i in range(4): a,b=g[i],g[(i+1)%4]; tube(q(t,a[0],a[1],.010),q(t,b[0],b[1],.010),.022,n,6); boulons([q(t,a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,.030) for f in (.18,.5,.82)],.008,ac,(0,t,.2),.007)
    for Q in PB:
        for i in range(4): a,b=[p(*Q[j],.006) for j in (i,(i+1)%4)]; tube(a,b,.024,n,6); boulons([a.lerp(b,f)+nn*.024 for f in (.1,.3,.5,.7,.9)],.008,ac,nn,.007)
    # ---- flancs : portes, blindage, serrures, charnières, coulures
    for t in (1,-1):
        for i,(x0,x1) in enumerate(((.90,.00),(-.06,-.90))):
            bs(t,x1,W-.004,.70,x0,W+.020,1.335,k,.012); bs(t,x1+.10,W+.012,.76,x0-.10,W+.036,1.09,k,.010); L=[(x,t*(W+.036),z) for x in (x1+.15,(x0+x1)/2,x0-.15) for z in (.80,1.05)]; boulons(L,.013,ac,(0,t,0),.010)
            for x,y_,z in L: trace(P,x,t*(W+.036),z-.008,.030,.11,t,P['rouille'])
            bs(t,x1+.05,W+.0195,1.120,x1+.27,W+.0215,1.245,n,.01,jeu=False); bs(t,x1+.07,W+.02,1.170,x1+.25,W+.050,1.200,n,.010); tour([(.001,.006),(.014,.006),(.018,.0)],ac,(x1+.30,t*(W+.022),1.185),'y',12,jeu=False); trace(P,x1+.16,t*(W+.020),1.165,.17,.10,t,P['crasse'])
            for z in (.80,1.22): bs(t,x0-.03,W+.015,z-.035,x0+.09,W+.042,z+.035,k,.008); tube((x0-.028,t*(W+.036),z-.045),(x0-.028,t*(W+.036),z+.045),.013,ac,8,jeu=False); boulons([(x0+.055,t*(W+.042),z+e) for e in (-.018,.018)],.008,ac,(0,t,0)); trace(P,x0+.02,t*(W+.020),z-.035,.07,.16,t,P['rouille'])
            cintre([(x1+.10,t*(W+.03),1.30),(x1+.10,t*(W+.055),1.285),(x1+.42,t*(W+.055),1.285),(x1+.42,t*(W+.03),1.30)],.009,n,6,jeu=False) if i else None
        bs(t,-1.90,W-.004,1.02,-1.02,W+.016,1.335,k,.010); boulons([(x,t*(W+.016),z) for x in (-1.08,-1.46,-1.84) for z in (1.07,1.28)],.010,ac,(0,t,0)); bs(t,-1.62,W+.012,1.11,-1.32,W+.026,1.26,n,.008,jeu=False); [bs(t,-1.60,W+.02,1.125+.022*j,-1.34,W+.034,1.135+.022*j,n,.003,jeu=False) for j in range(6)]
        for ex in ESS: a=arc(ex,.52,.665,170,10,9); b=arc(ex,.52,.725,170,10,9); profil(a+b[::-1],*sorted((t*(W-.02),t*(W+.115))),P['gomme'],.010); boulons([(x,t*(W+.02),z+.012) for x,z in arc(ex,.52,.74,160,20,7)],.009,ac,(0,0,1),.006) if False else None
        bs(t,-.78,W-.02,.52,.80,W+.14,.555,P['chassis'],.008); [bs(t,-.76+.10*j,W+.0,.553,-.72+.10*j,W+.13,.566,ac,.004,jeu=False) for j in range(16)]; [cintre([(x,t*(W-.12),.70),(x,t*(W+.0),.62),(x,t*(W+.10),.545)],.018,n,6) for x in (-.6,.62)]
        cintre([(.98,t*(W-.02),1.40),(1.04,t*(W+.16),1.50),(1.04,t*(W+.17),1.62)],.014,n,8); bs(t,1.00,W+.08,1.56,1.05,W+.26,1.82,n,.016); bs(t,.992,W+.095,1.575,1.0005,W+.245,1.805,P['miroir'],.004)
        # projecteurs
        a,b=milieu(t,0,.58,.86); boite(2.28,a,.86,2.325,b,1.14,n,.014); tour([(.001,.036),(.060,.030),(.088,.012),(.090,.0)],P['phare'],(2.325,t*.72,1.00),'x',20); tour([(.092,.0),(.094,.026),(.112,.030),(.120,.0)],ac,(2.325,t*.72,1.00),'x',20); boulons([(2.326,t*.72+.105*sx,1.00+.105*sz) for sx in (1,-1) for sz in (1,-1)],.008,ac,(1,0,0))
        for z in (.955,1.0,1.045): tube((2.405,t*.59,z),(2.405,t*.85,z),.006,n,6)
        for yy in (.595,.845): cintre([(2.33,t*yy,.90),(2.405,t*yy,.92),(2.405,t*yy,1.08),(2.33,t*yy,1.10)],.007,n,6)
        bs(t,2.285,.875,.94,2.335,1.00,1.04,n,.008); bs(t,2.33,.885,.95,2.350,.99,1.03,P['ambre'],.006); bs(t,-2.40,.78,.93,-2.33,.98,1.18,n,.010); bs(t,-2.412,.795,1.065,-2.395,.965,1.165,P['feu'],.006); bs(t,-2.412,.795,.945,-2.395,.965,1.045,P['ambre'],.006); bs(t,-2.42,.70,.26,-2.40,1.04,.72,P['gomme'],.004)
        texte('LEVAGE',(-2.24 if t<0 else -1.80,t*(W+.0015),.90),.088,P['encre_j'],(math.pi/2,0,0 if t<0 else math.pi))
    # ---- capot
    e=lambda x: 1.22+(2.22-x)*(1.36-1.22)/(2.22-.98); pe=math.atan2(1.36-1.22,2.22-.98); F6=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    solide([(2.14,-.55,e(2.14)-.01),(2.14,.55,e(2.14)-.01),(1.10,.55,e(1.10)-.01),(1.10,-.55,e(1.10)-.01),(2.06,-.48,e(2.06)+.055),(2.06,.48,e(2.06)+.055),(1.16,.48,e(1.16)+.055),(1.16,-.48,e(1.16)+.055)],F6,k,.022)
    solide([(1.86,-.36,e(1.86)+.05),(1.86,.36,e(1.86)+.05),(1.24,.36,e(1.24)+.05),(1.24,-.36,e(1.24)+.05),(1.86,-.36,e(1.86)+.058),(1.86,.36,e(1.86)+.058),(1.24,.36,e(1.24)+.058),(1.24,-.36,e(1.24)+.058)],F6,n,.004)
    for i in range(9): x=1.27+i*.066; solide([(x,-.34,e(x)+.056),(x,.34,e(x)+.056),(x+.045,.34,e(x)+.050),(x+.045,-.34,e(x)+.050),(x,-.34,e(x)+.082),(x,.34,e(x)+.082),(x+.045,.34,e(x)+.060),(x+.045,-.34,e(x)+.060)],F6,k,.004,jeu=False)
    for t in (1,-1):
        for x in (2.08,1.18): boulons([(x,t*(.515),e(x)+.018)],.012,ac,(math.sin(pe),0,math.cos(pe)))
        boite(1.86,t*.79-.022,e(1.95)-.005,2.06,t*.79+.022,e(1.95)+.030,n,.010); tube((1.84,t*.79,e(1.84)+.012),(1.84,t*.79,e(1.84)+.034),.020,ac,10,jeu=False); tube((1.24,t*.80,e(1.24)-.01),(1.24,t*.80,e(1.24)+.022),.034,n,10); cintre([(1.60,t*.90,e(1.6)-.005),(1.60,t*.90,e(1.6)+.035),(1.44,t*.90,e(1.44)+.035),(1.44,t*.90,e(1.44)-.005)],.009,ac,6)
    solide([(2.215,-1.0,1.218),(2.215,1.0,1.218),(2.195,1.0,1.2215),(2.195,-1.0,1.2215),(2.215,-1.0,1.2225),(2.215,1.0,1.2225),(2.195,1.0,1.2260),(2.195,-1.0,1.2260)],F6,n,0,jeu=False) if False else None
    texte('NE PAS MARCHER',(2.115,-.395,e(2.115)+.0035),.088,P['encre_n'],(pe*0,-pe*0,math.pi/2) if False else (0,pe,math.pi/2),.001)
    # calandre
    boite(2.275,-.56,.84,2.315,.56,1.135,n,.012); [boite(2.31,-.535+.0985*i,.862,2.345,-.535+.0985*i+.058,1.112,k,.010) for i in range(11)]; boulons([(2.316,y,z) for y in (-.547,.547) for z in (.855,1.12)],.010,ac,(1,0,0)); cordon(P,(2.30,-.99,1.150),(2.30,.99,1.150),k,.005)
    fin(boite(2.345,-.12,.93,2.352,.12,1.05,P['plast'],.006),2.); texte('217',(2.3535,-.085,.955),.095,P['encre'],(math.pi/2,0,math.pi/2),.0012)
    # pare-chocs, treuil et câble, arceau, manilles
    solide([(2.24,-1.0,.54),(2.24,1.0,.54),(2.50,.72,.54),(2.50,-.72,.54),(2.24,-1.0,.78),(2.24,1.0,.78),(2.50,.72,.74),(2.50,-.72,.74)],[(3,2,1,0)]+F6[1:],n,.02)
    boite(2.495,-.31,.56,2.515,.31,.72,s,.008); tube((2.52,-.21,.64),(2.52,.21,.64),.055,ac,12); [tour([(.0575,y),(.0635,y+.007),(.0575,y+.014)],ac,(2.52,0,.64),'y',12,jeu=False) for y in [-.20+.0145*i for i in range(28)]]; [boite(2.50,y-.02,.57,2.58,y+.02,.71,n,.010) for y in (-.25,.25)]; tour([(.022,-.012),(.032,-.004),(.032,.004),(.022,.012)],P['rouge'],(2.60,.10,.60),'y',12)
    for t in (1,-1):
        boite(2.49,t*.58-.03,.56,2.57,t*.58+.03,.64,ac,.012); cintre([(2.55,t*.58-.030,.60),(2.62,t*.58-.036,.585),(2.655,t*.58,.575),(2.62,t*.58+.036,.585),(2.55,t*.58+.030,.60)],.013,P['rouge'],8); cintre([(2.44,t*.56,.70),(2.49,t*.56,1.10),(2.41,t*.54,1.29)],.028,n,10)
        for i in range(3): solide([(2.5045-.26*0,t*(.70-.0),0)]*0+[(2.502,t*(.33+.085*i),.55),(2.502,t*(.37+.085*i),.55),(2.502,t*(.41+.085*i),.73),(2.502,t*(.37+.085*i),.73),(2.503,t*(.33+.085*i),.55),(2.503,t*(.37+.085*i),.55),(2.503,t*(.41+.085*i),.73),(2.503,t*(.37+.085*i),.73)],F6,P['encre_j'],0,jeu=False)
    for z,x in ((.88,2.475),(1.25,2.425)): tube((x,-.56,z),(x,.56,z),.024,n,10)
    # ---- toit, tourelle
    tour([(.42,2.02),(.42,2.08),(.355,2.085),(.355,2.02)],n,(-.42,0,0),'z',22); tour([(.355,2.045),(.001,2.045)],P['plast'],(-.42,0,0),'z',16); boulons([(-.42+.388*math.cos(a),.388*math.sin(a),2.085) for a in [2*math.pi*i/18 for i in range(18)]],.011,ac)
    boite(-.93,-.36,2.08,-.82,.36,2.12,n,.01); plaque([(-.83,.36,2.10),(-.83,-.36,2.10),(-1.02,-.34,2.52),(-1.02,.34,2.52)],.022,k,.010); boite(-1.0,-.28,2.18,-.86,.28,2.42,P['cuir'],.02) if False else None
    groupe('tourelle'); tube((0,0,2.05),(0,0,2.28),.035,n,8); mitrailleuse2(P,.02,0,2.26,.92)
    for t in (1,-1): 
        plaque(([(.10,t*.09,2.12),(.02,t*.42,2.12),(-.04,t*.42,2.58),(.06,t*.09,2.58)])[::t],.018,k,.008); plaque(([(.02,t*.42,2.12),(-.38,t*.50,2.12),(-.40,t*.50,2.46),(-.04,t*.42,2.58)])[::t],.018,k,.008); boulons([(.115,t*.14,z) for z in (2.18,2.35,2.52)],.011,ac,(1,0,0))
    groupe('caisse')
    # ---- plateau arrière et toit chargés
    boite(-2.28,-.92,1.355,-1.80,.92,1.385,P['tapis'],.008); boite(-2.24,-.60,1.385,-1.86,.26,1.64,P['plast2'],.024); [boite(-2.255,y-.03,1.50,-2.232,y+.03,1.60,ac,.006) for y in (-.42,.08)]; [boite(-2.24,y-.012,1.388,-1.86,y+.012,1.646,P['sable'],.004) for y in (-.30,-.04)]; texte('5,56 mm',(-2.243,.13,1.46),.105,P['encre_j'],(math.pi/2,0,-math.pi/2))
    jerrican(-2.04,.42,1.385,P['plast2'],P,'y'); jerrican(-2.04,.64,1.385,P['sable_t'] if 'sable_t' in P else P['jante'],P,'y'); boite(-2.22,.75,1.385,-1.86,.92,1.60,P['bois'],.012)
    for y in (-.93,.93): cintre([(-2.30,y,1.36),(-2.31,y,1.66)],.014,n,6)
    tube((-2.31,-.93,1.66),(-2.31,.93,1.66),.014,n,6); boite(-2.40,-.50,.80,-2.33,.50,1.28,k,.018); texte('217',(-2.4015,-.16,.98),.16,P['encre'],(math.pi/2,0,-math.pi/2)) if False else texte('217',(-2.4015,.15,.97),.17,P['encre'],(math.pi/2,0,-math.pi/2))
    rouleau(-1.33,-.62,2.135,-1.33,.62,.105,P['toile'],P,4); rouleau(-1.16,-.40,2.115,-1.16,.50,.080,P['sable'],P,3); boite(-2.45,-.98,.52,-2.24,.98,.74,n,.03); [tube((-2.45,t*.6,.6),(-2.55,t*.6,.6),.035,ac,10) for t in (1,-1)]
    # pelle et pioche sanglées sur le pavillon
    tube((.10,.62,2.055),(-1.20,.70,2.055),.018,P['bois'],8); plaque([(.34,.54,2.045),(.34,.70,2.045),(.10,.70,2.045),(.10,.54,2.045)][::-1],.012,ac,.012); [boite(x-.02,.58,2.03,x+.02,.74,2.085,P['sable'],.006) for x in (-.2,-.95)]
    for y,h in ((-.80,1.5),(.80,1.15)): tube((-1.70,y,1.80),(-1.70,y,1.95),.030,n,10); [tour([(.030,z),(.038,z+.012),(.030,z+.024)],P['gomme'],(-1.70,y,0),'z',10,jeu=False) for z in (1.86,1.89,1.92)]; tube((-1.70,y,1.95),(-1.82,y,1.95+h),.009,n,5,r2=.004)
    cintre([(1.05,-W-.02,1.22),(.98,-W-.05,1.42),(.40,-.99,1.98),(.34,-.97,2.10)],.05,n,10); boite(.26,-1.05,2.08,.44,-.88,2.26,n,.02); [boite(.43,-1.04,2.10+.034*i,.452,-.89,2.115+.034*i,ac,.004,jeu=False) for i in range(5)]
    for x,yy,z in ((.86,.995,1.58),(.52,.935,1.86)): boite(x-.03,-yy-.055,z-.02,x+.03,-yy+.02,z+.02,ac,.006)
    texte('217',(.38,-W-.0375,.845),.17,P['encre'],(math.pi/2,0,0),.0012); texte('217',(.62,W+.0375,.845),.17,P['encre'],(math.pi/2,0,math.pi),.0012)
    groupe('dedans'); interieur(P,W); groupe('caisse')
    return [(x,t*.93,R) for x in ESS for t in (1,-1)],R,.32
def mitrailleuse2(P,x,y,z,c):
    n=P['noir']; ac=P['acier']; boite(x-.38*c,y-.055*c,z,x+.32*c,y+.055*c,z+.15*c,n,.010); boite(x-.30*c,y-.058*c,z+.03*c,x+.24*c,y+.058*c,z+.075*c,ac,.004,jeu=False)
    for a,b,r in ((.32,.70,.040),(.70,1.30,.021),(1.30,1.40,.030)): tube((x+a*c,y,z+.085*c),(x+b*c,y,z+.085*c),r*c,ac if r<.03 else n,10)
    for i in range(6):
        for a in range(4): w=math.pi/4+a*math.pi/2; tube((x+(.37+.055*i)*c,y+.036*c*math.cos(w),z+.085*c+.036*c*math.sin(w)),(x+(.37+.055*i)*c,y+.044*c*math.cos(w),z+.085*c+.044*c*math.sin(w)),.011*c,P['cadran'],6,jeu=False)
    boite(x-.12*c,y+.06*c,z-.10*c,x+.16*c,y+.22*c,z+.09*c,P['plast2'],.012); texte('12,7',(x-.08*c,y+.2215*c,z-.03*c),.07,P['encre_j'],(math.pi/2,0,math.pi)) if False else None
    for i in range(6): tube((x+(.02+.022*i)*c,y+.02*c,z+.105*c+.002*i),(x+(.02+.022*i)*c,y+.12*c,z+.098*c),.008*c,ac,6,jeu=False)
    for s in (1,-1): tube((x-.38*c,y+s*.07*c,z+.13*c),(x-.50*c,y+s*.07*c,z+.13*c),.013*c,n,8)
    boite(x-.06*c,y-.015,z+.15*c,x-.02*c,y+.015,z+.19*c,n,.004); boite(x+1.02*c,y-.008,z+.10*c,x+1.05*c,y+.008,z+.17*c,n,.003)
# ------------------------------------------------------------------ poste de conduite
def poste(P,W,gauche=0.,camion=False):
    n,pl,ac,de=P['noir'],P['plast'],P['acier'],P['dedans']; 
    boite(-.79,-W+.055,.676,.775,W-.055,.686,P['tapis'],0); D_=W-.09                                                     # tapis de sol
    for t in (1,-1):                                                                                          # garnitures des portes : poignée, sangle, poche à cartes
        bs(t,-.76,W-.062,.70,.76,W-.050,1.33,de,.006); bs(t,.10,W-.085,.80,.72,W-.058,1.02,P['toile'],.010); bs(t,.22,W-.12,1.20,.52,W-.06,1.225,pl,.010); bs(t,.60,W-.10,1.22,.70,W-.06,1.26,ac,.008); bs(t,-.66,W-.085,.80,-.14,W-.058,1.02,P['toile'],.010)
    # tableau de bord
    F6=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    solide([(.92,-D_,1.10),(.92,D_,1.10),(.62,D_,1.12),(.62,-D_,1.12),(.92,-D_,1.375),(.92,D_,1.375),(.56,D_,1.335),(.56,-D_,1.335)],[(3,2,1,0)]+F6[1:],pl,.022).__setitem__('finesse',2.0)
    boite(.60,-D_,1.09,.92,D_,1.105,n,.006); X=.578
    solide([(.60,.24,1.13),(.60,.72,1.13),(.545,.72,1.14),(.545,.24,1.14),(.60,.24,1.40),(.60,.72,1.40),(.515,.72,1.395),(.515,.24,1.395)],[(3,2,1,0)]+F6[1:],de,.016).__setitem__('finesse',4.0); xc=lambda z: .545-(z-1.14)/.255*.030-.002
    cadran_(P,(xc(1.30),.585,1.30),.066,10,.0,9,'km/h'); cadran_(P,(xc(1.30),.385,1.30),.066,5,.22,9,'tr/min'); cadran_(P,(xc(1.185),.655,1.185),.030,25,.62,5,'°C'); cadran_(P,(xc(1.185),.565,1.185),.030,25,.48,5,'L'); cadran_(P,(xc(1.185),.395,1.185),.030,2,.70,5,'bar'); cadran_(P,(xc(1.185),.305,1.185),.030,4,.55,5,'V')
    for i,m in enumerate(('voyant_v','voyant_r','voyant_r','voyant_v')): tube((xc(1.185)+.004,.462+.018*i,1.20),(xc(1.185)-.006,.462+.018*i,1.20),.0055,P[m],8,jeu=False)
    for i in range(7): y=.16-.058*i; boite(X-.012,y-.022,1.245,X+.02,y+.022,1.315,n,.004,jeu=False); tube((X-.012,y,1.28),(X-.040,y,1.292),.0055,P['blanc'] if i%3 else P['rouge'],6,jeu=False)
    fin(boite(X-.010,-.86,1.17,X+.02,-.34,1.30,de,.010),2.6); tube((X-.045,-.80,1.325),(X-.045,-.40,1.325),.012,n,8); [tube((X-.045,y,1.325),(X+.02,y,1.31),.010,n,6) for y in (-.80,-.40)]
    for y in (.80,-.27): boite(X-.012,y-.045,1.20,X+.02,y+.045,1.30,pl,.006); [boite(X-.020,y-.040,1.212+.016*i,X-.004,y+.040,1.219+.016*i,n,.002,jeu=False) for i in range(5)]
    boite(.62,-.78,1.352,.80,-.46,1.360,P['papier'],.001); [boite(.66+.03*i,-.74,1.3602,.664+.03*i,-.50,1.3606,P['encre_n'],0,jeu=False) for i in range(4)]; tour([(.034,.0),(.036,.085),(.030,.085),(.028,.01),(.001,.01)],P['bleu'],(.70,.12,1.360),'z',14); cintre([(.70,.155,1.375),(.70,.180,1.385),(.70,.180,1.415),(.70,.156,1.425)],.005,P['bleu'],6)
    # volant, colonne, pédales
    c=Vector((.34,.48,1.235)); PIECES[-1]; ax=Vector((-.90,0,.44)).normalized(); u=ax.orthogonal().normalized(); v=ax.cross(u); L=[c+(u*math.cos(2*math.pi*i/20)+v*math.sin(2*math.pi*i/20))*.185 for i in range(21)]; cintre(L,.0165,P['cuir'],8); tube(c-ax*.03,c+ax*.022,.050,pl,12); tube(c-ax*.30,c-ax*.03,.026,n,8)
    for a in (90,210,330): w=math.radians(a); tube(c+(v*math.cos(w)+u*math.sin(w))*.045,c+(v*math.cos(w)+u*math.sin(w))*.180,.011,ac,6)
    cintre([(.50,.56,1.20),(.42,.66,1.24),(.40,.70,1.26)],.008,pl,6); [boite(.70,y-.03,.74,.73,y+.03,.82,P['gomme'],.006) for y in (.36,.48,.60)]
    # console centrale : leviers, poste de radio et son combiné
    boite(-.35,-.17,.68,.50,.17,1.06,de,.016); [(tube((x,y,1.05),(x-.06,y,1.27),.011,ac,8),tour([(.001,.030),(.022,.022),(.028,.0),(.018,-.026)],pl,(x-.062,y,1.285),'z',12)) for x,y in ((.30,.06),(.12,.10))]; tour([(.055,.0),(.045,.03),(.02,.06)],P['gomme'],(.30,.06,1.055),'z',12)
    fin(boite(-.26,-.155,1.06,.05,.155,1.27,P['plast2'],.014),2.2); boite(-.10,-.145,1.268,.045,.145,1.276,pl,.004,jeu=False)
    for i,(x,r) in enumerate(((-.21,.020),(-.13,.014),(-.05,.020))): tour([(.001,.030),(r,.028),(r*1.15,.0)],pl,(x,.085,1.270),'z',12)
    fin(boite(-.225,-.12,1.270,-.06,.03,1.274,P['cadran'],.002),3.); texte('41.250',(-.165,.012,1.2745),.040,P['voyant_v'],(0,0,-math.pi/2),.0006)
    cintre([(-.16,-.13,1.30),(-.10,-.15,1.325),(.04,-.15,1.325),(.10,-.13,1.30)],.020,pl,8); H=[Vector((-.16+.012*i,-.155-.030*math.sin(i*.35)+.012*math.cos(i*2.2),1.26-.05*math.sin(math.pi*i/26)+.012*math.sin(i*2.2))) for i in range(27)]; cintre(H,.0045,n,5,jeu=False)
    boite(.18,-.15,1.06,.44,-.02,1.075,P['papier'],.002)
    # sièges, extincteur, trousse, caisses, fusil au râtelier
    siege(P,.02,.48); siege(P,.02,-.48)
    tour([(.001,.24),(.030,.235),(.045,.20),(.045,.0),(.001,.0)],P['rouge'],(-.30,.27,.69),'z',14); tour([(.001,.05),(.012,.05),(.018,.0)],n,(-.30,.27,.93),'z',10); cintre([(-.30,.27,.965),(-.27,.30,.935),(-.26,.32,.82)],.007,n,6)
def interieur(P,W):
    n,pl,ac,de=P['noir'],P['plast'],P['acier'],P['dedans']; poste(P,W); boite(-1.66,-W+.055,1.262,-.84,W-.055,1.272,P['tapis'],0)
    for y in (.55,-.55): siege2(P,-.50,y)
    boite(-1.52,-.86,1.272,-1.12,-.36,1.50,P['plast2'],.018); boite(-1.50,.30,1.272,-1.10,.86,1.46,P['bois'],.014); [boite(-1.505,y,1.268,-1.095,y+.03,1.465,ac,.004) for y in (.40,.72)]; boite(-1.42,.40,1.462,-1.18,.66,1.58,P['bleu'] if False else P['jante'],.016); [boite(-1.30-.055,.53-.018,1.581,-1.30+.055,.53+.018,1.584,P['blanc'],0),boite(-1.30-.018,.53-.055,1.581,-1.30+.018,.53+.055,1.584,P['blanc'],0)]
    # pavillon : poignées, plafonnier, viseurs
    [cintre([(x,t*.70,1.965),(x,t*.68,1.92),(x-.22,t*.68,1.92),(x-.22,t*.70,1.965)],.010,n,6) for x in (.10,-.70) for t in (1,-1)]; boite(-.02,-.07,1.945,.10,.07,1.975,P['blanc'],.010); [boite(.18,milieu(t,0,.16,.62)[0],1.90,.33,milieu(t,0,.16,.62)[1],1.925,pl,.010) for t in (1,-1)]
def siege2(P,x,y): siege(P,x-.16,y,.46,.50)
