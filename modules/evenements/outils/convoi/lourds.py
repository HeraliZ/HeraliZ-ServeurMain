"""Camion et blindé, version poussée (26/12) : mêmes formes qu'avant, matières et détails du 4×4, cabine du camion creuse et vitrée."""
from quatre import *
def camion(P):
    """Camion à six roues : cabine creuse et vitrée, poste de conduite, plateau bâché, caisses arrimées."""
    k,k2,s,n,to,ac=P['peau'],P['peau'],P['chassis'],P['noir'],P['toile'],P['acier']; W=1.22; ESS=(2.75,-1.35,-2.75); R=.60; F0=3.95
    for t in (1,-1): boite(-3.85,*sorted((t*.34,t*.50)),.82,3.55,*[],) if False else bs(t,-3.85,.34,.80,3.55,.50,1.06,s,.015)                                       # longerons
    for x in (3.3,1.4,-.2,-2.05,-3.7): boite(x-.06,-.36,.84,x+.06,.36,1.02,s,.01)
    for ex in ESS: tube((ex,-.95,R),(ex,.95,R),.075,s,10); tour([(.001,-.2),(.17,-.12),(.19,0),(.17,.12),(.001,.2)],s,(ex,0,R),'y',12)
    # cabine avancée : bas, haut incliné, pavillon
    A=[(F0,.98),(F0+.02,1.72),(1.98,1.72),(1.98,1.02),(2.06,1.00)]+arc(2.75,R,.74,146,34,7)+[(3.40,.98)]; ep=.055
    H=[(F0+.02,1.71),(F0-.26,2.62),(F0-.38,2.72),(2.08,2.72),(1.98,2.62),(1.98,1.71)]
    percer(profil(A,-W,W,k,0),[profil([(3.85,1.40),(3.88,1.80),(2.03,1.80),(2.03,1.36),(3.60,1.36)],-W+ep,W-ep,P['dedans'],0)],.016)
    coq=profil(H,-W+.005,W-.005,k,0,y_haut=1.08,z_bas=1.72,z_haut=2.72); out=[profil([(3.91,1.66),(3.635,2.575),(3.54,2.665),(2.13,2.665),(2.035,2.58),(2.035,1.66)],-W+.06,W-.06,P['dedans'],0,y_haut=1.03,z_bas=1.66,z_haut=2.665)]
    Y=lambda z: (W-.005)*(1-(z-1.72)/1.0)+1.08*(z-1.72)/1.0
    d=Vector((-.28,0,.91)).normalized(); nn=Vector((d.z,0,-d.x)); p=lambda u,y,e=0.: Vector((F0+.02,0,1.71))+d*u+Vector((0,y,0))+nn*e; q=lambda t,x,z,e=0.: (x,t*(Y(z)+e),z); g=[(3.70,1.84),(3.50,2.52),(2.62,2.52),(2.62,1.84)]
    PB=[[(.17,t*.05),(.17,t*1.07),(.84,t*.97),(.84,t*.05)] for t in (1,-1)]
    for t in (1,-1): out.append(solide([q(t,a_,b_,e) for e in (-.13,.06) for a_,b_ in g],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k,0))
    for Q in PB: out.append(solide([p(a_,b_,e) for e in (-.14,.06) for a_,b_ in Q],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k,0))
    percer(coq,out,.009); groupe('verre')
    for t in (1,-1): solide([q(t,a_,b_,-.018) for a_,b_ in g],[(0,1,2,3)],P['miroir'],0)
    for Q in PB: solide([p(a_,b_,-.018) for a_,b_ in Q],[(0,1,2,3)],P['miroir'],0)
    groupe('caisse'); a=len(PIECES); groupe('dedans'); poste(P,W); groupe('caisse')
    for o in PIECES[a:]: o.matrix_world=Matrix.Translation((2.98,0,.60 if False else .56))@o.matrix_world
    boite(2.03,-W+.06,1.355,3.75,W-.06,1.365,P['tapis'],0)
    for t in (1,-1):
        for i in range(4): e0,e1=p(*PB[(1-t)//2][i],.006),p(*PB[(1-t)//2][(i+1)%4],.006); tube(e0,e1,.026,n,6); boulons([e0.lerp(e1,h_)+nn*.026 for h_ in (.12,.37,.63,.88)],.009,ac,nn,.007)
        tube(p(.18,t*.62,.035),p(.60,t*.34,.03),.008,n,5,jeu=False); tube(p(.30,t*.18,.030),p(.80,t*.52,.030),.007,n,5,jeu=False)
        for i in range(4): e0,e1=g[i],g[(i+1)%4]; tube(q(t,e0[0],e0[1],.010),q(t,e1[0],e1[1],.010),.022,n,6)
        for x_ in (2.62,3.62): trace(P,x_,t*(W+.019),1.40,.05,.20,t,P['crasse'])
        for z_ in (1.40,1.62): trace(P,3.73,t*(W+.004),z_,.07,.15,t,P['rouille'])
        bs(t,2.50,W-.004,1.36,3.72,W+.018,1.73,k,.012); bs(t,2.58,W+.018,1.60,2.78,W+.045,1.635,n,.006); [bs(t,3.68,W+.01,z-.04,3.78,W+.038,z+.04,k2,.008,jeu=False) for z in (1.44,1.66)]
        bs(t,2.06,W-.004,1.10,2.40,W+.012,1.66,k,.01); [bs(t,2.12,W+.01,1.18+.07*i,2.34,W+.026,1.21+.07*i,s,.004,jeu=False) for i in range(6)]                                        # ouïes
        profil(arc(2.75,R,.75,150,30,8)+arc(2.75,R,.81,150,30,8)[::-1],*sorted((t*(W-.05),t*(W+.07))),s,.008)
        bs(t,3.42,W-.28,.52,3.72,W-.02,.56,s,.006); bs(t,3.42,W-.20,.80,3.70,W+.02,.84,s,.006); [tube((x,t*(W-.10),.54),(x,t*(W-.10),1.0),.014,n,6) for x in (3.46,3.68)]                  # marches
        cintre([(3.86,t*(W-.02),2.36),(3.98,t*(W+.20),2.40),(3.98,t*(W+.20),1.86),(3.90,t*(W),1.84)],.014,n,6); bs(t,3.965,W+.10,1.92,4.015,W+.32,2.32,n,.014)
        boite(F0,milieu(t,0,.78,1.10)[0],1.16,F0+.045,milieu(t,0,.78,1.10)[1],1.42,s,.012); tour([(.001,.03),(.088,.022),(.092,.0),(.112,.012),(.118,-.04)],[P['phare'],n],(F0+.05,t*.94,1.29),'x',18,mats=[0,1,1,1])
        bs(t,F0,1.04,1.46,F0+.04,1.18,1.55,P['ambre'],.008); [tube((F0+.115,t*(.82+.08*i),1.18),(F0+.115,t*(.82+.08*i),1.41),.006,n,5,jeu=False) for i in range(4)]
        tube((3.60,t*.70,2.70),(3.60,t*.70,2.75),.05,P['ambre'],10)
    boite(F0,-.66,1.14,F0+.035,.66,1.60,s,.01); [boite(F0+.03,-.62,1.18+.062*i,F0+.06,.62,1.215+.062*i,k,.006) for i in range(7)]                                                     # calandre
    solide([(F0-.12,-1.24,.62),(F0-.12,1.24,.62),(F0+.20,1.0,.62),(F0+.20,-1.0,.62),(F0-.12,-1.24,.96),(F0-.12,1.24,.96),(F0+.20,1.0,.94),(F0+.20,-1.0,.94)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k2,.025)
    boite(F0+.18,-.34,.70,F0+.24,.34,.88,s,.01); tube((F0+.20,-.25,.79),(F0+.20,.25,.79),.06,P['acier'],12); [cintre([(F0+.18,t*.72,.74),(F0+.27,t*.72,.76),(F0+.27,t*.72,.84),(F0+.18,t*.72,.86)],.018,P['rouge'],6) for t in (1,-1)]
    boite(2.20,-.92,2.70,3.40,.92,2.735,k2,.01); rouleau(2.55,-.80,2.86,2.55,.80,.13,P['sable'],P,4); boite(2.80,-.70,2.735,3.28,.10,2.93,k2,.02); jerrican(3.0,.42,2.735,k2,P); jerrican(3.0,.64,2.735,k2,P)
    # derrière la cabine : échappement, prise d'air, roue de secours, réservoirs
    tube((1.78,-1.02,1.10),(1.78,-1.02,2.55),.085,P['acier'],12); tube((1.78,-1.02,2.55),(1.70,-1.02,2.86),.050,n,10); [tour([(.090,-.02),(.090,.02)],n,(1.78,-1.02,z),'z',12,jeu=False) for z in (1.3,1.9,2.4)]
    tube((1.76,.92,1.05),(1.76,.92,2.40),.10,k2,12); tour([(.001,.10),(.17,.06),(.18,-.06),(.001,-.10)],k2,(1.76,.92,2.46),'z',14)
    a=len(PIECES); roue(P,R*.97,.34)
    for o in PIECES[a:]: o.matrix_world=Matrix.Translation((1.76,-.10,1.80))@Matrix.Rotation(-math.pi/2,4,'Z')
    boite(1.60,-.62,1.06,1.92,.50,1.20,s,.01)
    for t in (1,-1):
        tube((.10,t*.92,.86),(1.15,t*.92,.86),.27,k2,14); [tour([(.275,-.03),(.275,.03)],s,(x,t*.92,.86),'x',14,jeu=False) for x in (.35,.90)] if t>0 else None
        bs(t,-.55,.66,.62,.02,1.16,1.06,k2,.02) ; bs(t,-.50,1.16,.68,-.03,1.175,1.00,k2,.006,jeu=False)
    # plateau : plancher, ridelles d'acier à planches, arceaux, bâche
    X0,X1=-3.98,1.46; Z=1.26; boite(X0,-W,Z-.16,X1,W,Z,s,.012); [boite(x-.05,-W+.05,Z-.24,x+.05,W-.05,Z-.15,s,.006) for x in (-3.6,-2.05,-.6,1.1)]
    boite(X0+.02,-W+.06,Z,X1-.02,W-.06,Z+.018,P['bois'],0)
    for t in (1,-1):
        for i in range(3): bs(t,X0+.02,W-.045,Z+.02+.21*i,X1,W-.005,Z+.02+.21*i+.195,k,.010)
        for x in (X0+.05,-2.62,-1.26,.10,X1-.05): bs(t,x-.04,W-.01,Z-.12,x+.04,W+.028,Z+.67,k2,.008); [boulons([(x,t*(W+.028),Z+.12+.21*i)],.013,s,(0,t,0)) for i in range(3)]
        bs(t,X0+.15,W-.42,Z+.40,X1-.15,W-.08,Z+.44,P['bois'],.008); [bs(t,x-.02,W-.24,Z,x+.02,W-.20,Z+.40,s,0) for x in (-3.4,-1.3,.9)]                                                # bancs
        bs(t,X0-.01,W-.36,.98,X0+.03,W-.10,1.10,P['rouge'],.008); bs(t,X0-.01,W-.10,.98,X0+.03,W-.02,1.10,P['ambre'],.006); bs(t,-3.60,W-.34,.24,-3.575,W-.02,1.08,P['gomme'],.004)
        profil(arc(-1.35,R,.74,162,60,5)+[(-1.0,1.10),(-3.1,1.10)]+arc(-2.75,R,.74,120,18,5)[::1]+[(-2.0,1.06)],*sorted((t*(W-.36),t*(W-.02))),s,.006) if False else None
    boite(X1-.03,-W,Z,X1+.02,W,Z+1.0,k,.012); [boite(X1+.01,y-.03,Z+.05,X1+.05,y+.03,Z+.95,k2,.006) for y in (-.8,0,.8)]
    plaque([(X0+.02,-W+.02,Z-.02),(X0-.02,-W+.02,Z-.62),(X0-.02,W-.02,Z-.62),(X0+.02,W-.02,Z-.02)][::-1],.03,k,.008)                                                                 # ridelle arrière rabattue
    n_=5; hz=Z+1.92; S=lambda z0=Z+.60: [(W+.012,z0),(W+.012,Z+1.36),(W-.10,Z+1.72),(W-.46,hz),(0,hz+.05),(-W+.46,hz),(-W+.10,Z+1.72),(-W-.012,Z+1.36),(-W-.012,z0)]
    # toile tendue sur les arceaux : creuse entre deux arceaux
    xs=[]; m=9
    for i in range(m): x=X0+.03+(X1-X0-.02)*i/(m-1); xs.append((x,0 if i%2==0 else .035))
    V=[]; q=S()
    for x,c in xs: V+=[(x,y-math.copysign(min(abs(y),c*(1 if abs(y)>.5 else 0)),y) if abs(y)>.01 else 0,z-(c*1.4 if z>Z+1.6 else 0)) for y,z in q]
    nq=len(q); F=[(i*nq+j,i*nq+j+1,(i+1)*nq+j+1,(i+1)*nq+j) for i in range(m-1) for j in range(nq-1)]; b=len(V); V+=[(X1+.012,y,z) for y,z in q]+[(X1+.012,-W-.012,Z+.6),]; F.append(tuple(range(b,b+nq)))
    o=objet('bache',V,F,to,0,lisse=True); w=o.modifiers.new('e','SOLIDIFY'); w.thickness=.012; o['epais']=1
    for x,c in xs[::2]: cintre([(x,y*1.0-math.copysign(.03,y) if abs(y)>.01 else 0,z-.03) for y,z in S(Z+.55)],.018,n,6); 
    for x,c in xs[::2]: cintre([(x,y+math.copysign(.014,y) if abs(y)>.01 else 0,z+.014) for y,z in S(Z+.62)],.011,P['sable'],5,jeu=False)
    for t in (1,-1):                                                                                                    # corde de la bâche
        for i in range(16): x=X0+.20+i*(X1-X0-.3)/16; tube((x,t*(W+.018),Z+.70),(x+.13,t*(W+.036),Z+.50),.007,P['sable'],4,jeu=False); tube((x+.13,t*(W+.036),Z+.50),(x+.33,t*(W+.018),Z+.70),.007,P['sable'],4,jeu=False)
        q0=[(X0+.02,t*(W+.005),Z+.62),(X0+.02,t*(W+.005),Z+1.36),(X0+.02,t*(W-.12),Z+1.70),(X0+.02,t*(W-.40),Z+1.86),(X0+.02,t*(W-.34),Z+1.2),(X0+.02,t*(W-.18),Z+.66)]; plaque(q0 if t<0 else q0[::-1],.02,to,.01)          # pans arrière relevés
    # chargement : caisses d'armes, bidons
    boite(.10,-.55,Z+.02,1.30,.55,Z+.52,k2,.02); boite(.16,-.50,Z+.52,1.24,.20,Z+.92,P['bois'],.015); boite(-1.15,-.34,Z+.02,-.05,.34,Z+.44,P['bois'],.015); [boite(x,-.36,Z+.01,x+.05,.36,Z+.46,s,.004) for x in (-1.0,-.25)]
    texte('304',(3.40,W+.0195,1.45),.17,P['encre'],(math.pi/2,0,math.pi)); texte('304',(2.98,-W-.0195,1.45),.17,P['encre'])
    for t in (1,-1):
        w_=lambda x: (x,t*(W+.0015-.006),1.53); texte('CHARGE 4 T',(-1.05 if t<0 else -.15,t*(W-.0035),1.51),.105,P['encre'],(math.pi/2,0,0 if t<0 else math.pi)); texte('GAZOLE',(.24 if t<0 else .72,t*(.92+.272),.86),.105,P['encre_j'],(math.pi/2,0,0 if t<0 else math.pi)) if t>0 else None
        for x in (X0+.05,-2.62,-1.26,.10,X1-.05): trace(P,x,t*(W+.0295),Z+.06,.05,.13,t,P['rouille'])
    texte('304',(X0-.0545,.17,.86),.19,P['encre'],(math.pi/2,0,-math.pi/2)); texte('MUNITIONS',(.18,-.505,1.98),.11,P['encre_n'],(math.pi/2,0,0)); texte('OUTILS',(-.92,-.3415,1.42),.12,P['encre_n'],(math.pi/2,0,0))
    fin(boite(F0+.034,-.17,1.62,F0+.045,.17,1.70,P['plast'],.004),2.); texte('304',(F0+.0465,-.10,1.632),.065,P['encre'],(math.pi/2,0,math.pi/2))
    return [(x,t*(1.02),R) for x in ESS for t in (1,-1)],R,.36
# ------------------------------------------------------------------ blindé à huit roues
def blinde(P):
    """Blindé à huit roues : panneaux rapportés, épiscopes, tourelle au canon court."""
    k,k2,s,n,v,ac=P['peau'],P['peau'],P['chassis'],P['noir'],P['episcope'],P['acier']; W=1.18; ESS=(2.45,1.15,-.35,-1.75); R=.56
    # caisse en V : tranches (demi-contour du bas vers le haut)
    def tr(x,bas,h1,w1,h2,w2,h3,w3): return [(x,-w3,h3),(x,-w2,h2),(x,-w1,h1),(x,-.42,bas),(x,.42,bas),(x,w1,h1),(x,w2,h2),(x,w3,h3)]
    coque([tr(3.42,.98,1.16,.80,1.24,.82,1.30,.70),tr(2.92,.62,.98,.94,1.34,1.12,1.50,.90),tr(1.62,.50,.94,.98,1.40,W+.12,1.98,.88),tr(-2.55,.50,.94,.98,1.40,W+.12,1.98,.88),tr(-2.95,.72,1.0,.96,1.40,W+.06,1.94,.86)],k,.022)
    for ex in ESS: tube((ex,-.95,R),(ex,.95,R),.07,s,10); [tour([(.001,-.05),(.16,-.04),(.16,.04),(.001,.05)],s,(ex,t*.80,R),'y',12) for t in (1,-1)]
    for t in (1,-1):
        # jupes au-dessus des roues, coffres latéraux
        L=[(3.05,1.12),(3.02,1.36),(1.70,1.42),(-2.78,1.42),(-2.78,1.16)]
        for i in range(4): x0=2.98-1.40*i; x1=x0-1.36; bs(t,max(x1,-2.75),W+.10,1.20,x0,W+.15,1.43,k,.012); boulons([(x,t*(W+.15),1.40) for x in (x0-.12,(x0+max(x1,-2.75))/2,max(x1,-2.75)+.12)],.012,s,(0,t,0))
        z=lambda y: 1.40+(W+.12-y)/(W+.12-.88)*.58; nn=Vector((0,t*.58,.42)).normalized()
        f=lambda x,u,e=0.: Vector((x,t*(W+.12-(W+.12-.88)*u),1.40+.58*u))+nn*e
        # panneaux de blindage rapportés sur le flanc incliné
        for i in range(5): x0=1.50-.80*i; Q=[f(x0,.12),f(x0-.74,.12),f(x0-.74,.90),f(x0,.90)]; plaque(Q if t>0 else Q[::-1],.035,k,.010); boulons([f(x,u,.035) for x in (x0-.07,x0-.67) for u in (.20,.82)],.014,s,nn)
        for x in (-.10,-1.70): Q=[f(x,.42,.034),f(x-.20,.42,.034),f(x-.20,.66,.034),f(x,.66,.034)]; plaque(Q if t>0 else Q[::-1],.012,v,.004); [tube(Q[i],Q[(i+1)%4],.013,k2,6) for i in range(4)]
        for x in (.35,-.05,-.45): pass
        rouleau(-.9,t*.80,2.06,-2.3,t*.80,.09,P['toile'],P,4) if t>0 else boite(-2.35,-.92,1.985,-1.15,-.62,2.22,k2,.02)
        # phares sur l'étrave, clignotants, rétroviseur
        boite(3.06,*[milieu(t,0,.62,.90)[0]],1.40,3.24,milieu(t,0,.62,.90)[1],1.62,k2,.02); tour([(.001,.03),(.075,.022),(.08,.0),(.098,.012),(.10,-.04)],[P['phare'],n],(3.245,t*.76,1.51),'x',16,mats=[0,1,1,1]); bs(t,3.20,.92,1.42,3.24,1.02,1.52,P['ambre'],.006)
        cintre([(2.70,t*.98,1.52),(2.78,t*1.14,1.76),(2.78,t*1.15,1.90)],.012,n,6); bs(t,2.75,1.06,1.86,2.79,1.24,2.08,n,.012)
        [cintre([(x,t*.60,1.99),(x,t*.60,2.06),(x-.22,t*.60,2.06),(x-.22,t*.60,1.99)],.012,n,6) for x in (1.30,)]
        bs(t,-3.0,.72,1.10,-2.94,.92,1.20,P['rouge'],.008); bs(t,-3.0,.72,.98,-2.94,.92,1.07,P['ambre'],.008); bs(t,-2.98,.66,.30,-2.95,1.10,1.0,P['gomme'],.004) if False else None
        # pots fumigènes
    # étrave : plaque brise-lames, crochets, treuil
    p=[(3.40,-.66,1.28),(3.40,.66,1.28),(2.96,.80,1.50),(2.96,-.80,1.50)]; plaque(p,.03,k2,.010); boulons([(3.30,y,1.365) for y in (-.5,0,.5)],.016,s,(.45,0,.9)); [cintre([(3.40,t*.56,1.02),(3.50,t*.56,1.04),(3.50,t*.56,1.14),(3.40,t*.56,1.16)],.020,P['rouge'],6) for t in (1,-1)]
    boite(3.36,-.24,1.0,3.46,.24,1.16,s,.012)
    # poste de pilotage : trois épiscopes, trappe
    boite(1.95,-.62,1.86,2.30,.62,2.06,k,.025); [ (boite(2.285,y-.15,1.90,2.315,y+.15,2.01,v,.004), boite(2.24,y-.17,2.01,2.33,y+.17,2.04,k2,.006)) for y in (-.40,0,.40)]
    tour([(.30,1.98),(.30,2.03),(.24,2.05),(.001,2.05)],k2,(1.52,.42,0),'z',16); cintre([(1.52,.30,2.05),(1.52,.30,2.09),(1.52,.52,2.09),(1.52,.52,2.05)],.012,n,6)
    boite(.98,-.86,1.97,1.70,-.10,2.02,s,.01); [boite(1.02+.09*i,-.82,2.015,1.07+.09*i,-.14,2.04,k2,.004) for i in range(8)]                                                                     # grille du moteur
    tube((.95,-.96,1.90),(.10,-1.02,1.90),.06,P['acier'],10); tube((.10,-1.02,1.90),(-.02,-1.03,1.98),.055,n,10)
    # arrière : rampe, porte, bidons, roue de secours
    plaque([(-2.94,-.62,.92),(-2.94,-.62,1.84),(-2.94,.62,1.84),(-2.94,.62,.92)],.035,k,.012); boite(-3.0,-.30,1.10,-2.96,.30,1.74,k2,.012); boite(-3.03,-.24,1.36,-2.99,-.12,1.42,n,.006); jerrican(-3.06,.78,1.28,k2,P,'y'); jerrican(-3.06,-.78,1.28,P['bidon'],P,'y')
    boite(-1.10,-.36,1.98,-.70,.36,2.0,s,.004); tour([(.32,1.98),(.32,2.04),(.27,2.055),(.001,2.055)],k2,(-1.85,.10,0),'z',16)
    for y,h in ((-.78,1.7),(.70,1.2)): tube((-2.60,y,1.95),(-2.60,y,2.08),.032,n,8); tube((-2.60,y,2.08),(-2.74,y,2.08+h),.009,n,5,r2=.004)
    tour([(.62,1.98),(.62,2.02),(.55,2.03),(.55,2.0)],s,(.25,0,0),'z',22); boulons([(.25+.585*math.cos(a),.585*math.sin(a),2.03) for a in [2*math.pi*i/18 for i in range(18)]],.012,k2)
    # tourelle : facettes, canon, coaxiale, viseur, fumigènes (pivot à l'origine)
    a_=len(PIECES); groupe('tourelle'); b=[(.62,-.30),(.62,.30),(.30,.56),(-.46,.56),(-.66,.36),(-.66,-.36),(-.46,-.56),(.30,-.56)]; h=[(.42,-.24),(.42,.24),(.18,.42),(-.40,.42),(-.54,.28),(-.54,-.28),(-.40,-.42),(.18,-.42)]
    coque([[(x,y,2.03) for x,y in b],[(x,y,2.42) for x,y in h]],k,.018); boite(.44,-.15,2.10,.76,.15,2.36,k2,.02); tube((.74,0,2.24),(1.12,0,2.24),.062,k2,12); tube((1.12,0,2.24),(2.30,0,2.24),.034,n,10); tube((2.30,0,2.24),(2.50,0,2.24),.052,n,10); tube((.74,.11,2.17),(1.30,.11,2.17),.016,n,6)
    boite(.02,-.40,2.42,.26,-.14,2.62,k2,.015); boite(.255,-.36,2.46,.27,-.18,2.58,v,.004); tour([(.22,2.42),(.22,2.46),(.18,2.475),(.001,2.475)],k2,(-.20,.16,0),'z',14)
    for t in (1,-1):
        for i in range(3): a=Vector((.22-.13*i,t*.50,2.20)); tube(a,a+Vector((.12,t*.12,.10)),.036,n,8)
    rouleau(-.70,-.34,2.18,-.70,.34,.10,P['sable'],P,3); groupe('caisse')
    for o in PIECES[a_:]: o.matrix_world=Matrix.Translation((.25,0,0))@o.matrix_world      # centrée sur sa couronne
    texte('412',(-.66,W+.1515,1.25),.15,P['encre'],(math.pi/2,0,math.pi)); texte('412',(-.96,-W-.1515,1.25),.15,P['encre'])
    for t in (1,-1):
        for i in range(4): x0=2.98-1.40*i; x1=x0-1.36; [trace(P,x,t*(W+.151),1.385,.045,.15,t,P['rouille']) for x in (x0-.12,(x0+max(x1,-2.75))/2,max(x1,-2.75)+.12) if not (2.44<x<2.96 or -1.02<x<-.58)]      # jamais sur un texte
        texte('LEVAGE',(2.45 if t<0 else 2.92,t*(W+.1515),1.265),.088,P['encre_j'],(math.pi/2,0,0 if t<0 else math.pi))
        cordon(P,(1.60,t*.885,1.985),(-2.50,t*.885,1.985),k,.007)
    texte('NE PAS MARCHER',(1.74,-.86,2.0205),.088,P['encre_r'],(0,0,math.pi/2)); texte('412',(-3.0025,.13,1.50),.14,P['encre'],(math.pi/2,0,-math.pi/2))
    cintre([(1.35,.92,1.98),(.40,.96,2.0),(-.70,.94,1.99)],.022,P['sable'],7); [boulons([(x,y,1.985)],.016,ac) for x in (1.75,-.4,-2.45) for y in (-.80,.80)]
    return [(x,t*1.04,R) for x in ESS for t in (1,-1)],R,.34
