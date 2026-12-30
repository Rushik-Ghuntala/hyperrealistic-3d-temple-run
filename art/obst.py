# The obstacles, sculpted for a close look: fallen column, lintel, ember shrine, fire bowl, rubble,
# great bell and its timber frame, millstone, fire vent, and the broken lips of the gaps.
# colour channels: ambient, moss, wear (0 weathered .. 1 freshly broken or rubbed), material
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import *
TIMBER,CHAR,IRON=2,3,6                # timber: wear<.5 = grain runs up, >.5 = grain runs along x
P=Pack();g=np.random.default_rng(21);kit.R=np.random.default_rng(22)
damp=lambda a=.5,b=.6:(lambda v,n,ao:sm(.5,.2,ao)*a+sm(.12,.6,fbm(v*.9,5))*b*sm(.1,.8,n[:,1]))
import bpy
from mathutils.kdtree import KDTree
SIZE=dict(log=16,beam=27,shrine=22,bowl=17,rubble=14,bell=27,gallow=14,mill=22,vent=11,lip=13,lipA=14,lipB=12)
def slim(q,n):
    """the same sculpt in about n triangles: flat stone gives up its points first, carving keeps them; shade comes from the full sculpt"""
    v,f,c,nr=q['v'],q['f'],q['c'],q['n'];k=n/len(f);mt=np.round(c[f[:,0],3]).astype(int);V=[];N=[];C=[];F=[];b=0
    for i in np.unique(mt):
        fi=f[mt==i];u,ix=np.unique(fi,return_inverse=True);me=bpy.data.meshes.new('q');me.from_pydata(v[u].tolist(),[],ix.reshape(-1,3).tolist());o=bpy.data.objects.new('q',me);bpy.context.collection.objects.link(o);d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,k);d.use_collapse_triangulate=True
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();w=np.empty(len(e.vertices)*3);e.vertices.foreach_get('co',w);w=w.reshape(-1,3);t=np.empty(len(e.loop_triangles)*3,int);e.loop_triangles.foreach_get('vertices',t)
        en=np.empty(len(w)*3);e.vertices.foreach_get('normal',en);en=en.reshape(-1,3);T=KDTree(len(u))
        for j,p in enumerate(v[u]):T.insert(p,j)
        T.balance();h=[]
        for p,a in zip(w,en):z=T.find_n(p,4);h.append(max(z,key=lambda s:float(nr[u[s[1]]]@a)-s[2]*40)[1])
        h=u[np.array(h)];V.append(w);N.append(nr[h]);C.append(c[h]);F.append(t.reshape(-1,3)+b);b+=len(w);bpy.data.objects.remove(o)
    return dict(v=np.concatenate(V),n=np.concatenate(N),c=np.concatenate(C),f=np.concatenate(F),w=None)
def done(m,nm,ao=36,dist=.8,mossy=None,k=1.,pw=1.):
    """finish, then bake where edges stick out: that is where stone is rubbed pale and bronze bright"""
    q=finish(m,ao,dist,mossy=mossy,pw=pw)
    if q is None:return
    v,n,f,c=q['v'],q['n'],q['f'],q['c'];E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);d=v[E[:,0]]-v[E[:,1]];l=np.linalg.norm(d,axis=1)+1e-9
    cnt=np.maximum(np.bincount(E[:,0],minlength=len(v)),1);x=np.bincount(E[:,0],(d*n[E[:,0]]).sum(1)/l,len(v))/cnt;x=.5*x+.5*np.bincount(E[:,0],x[E[:,1]],len(v))/cnt
    w=np.isin(np.round(c[:,3]),(STONE,BRONZE,IRON,CHAR));c[:,2]=np.where(w,np.clip(c[:,2]+k*(sm(.03,.34,x)*.75-sm(.03,.3,-x)*.4),0,1),c[:,2]);P.put(nm,slim(q,SIZE[nm]*1000));P.put(nm+'_',slim(q,2600))
def shard(m,c,s,n=9,mat=STONE,wear=.25,mt=None,box=.6,rough=.035,cuts=9):
    """a lump of broken stone: hard flat fractures meeting at real edges"""
    V=[];F=[];b=0;t=np.linspace(-1,1,n+1);t=np.tan(t*math.pi/4)
    for a,u,w,sg in kit.FACES:
        U,W=np.meshgrid(t,t,indexing='ij');p=np.empty((U.size,3));p[:,a]=sg;p[:,u]=U.ravel();p[:,w]=W.ravel();f=grid(n,n)
        if np.cross(np.eye(3)[u],np.eye(3)[w])[a]*sg<0:f=f[:,::-1]
        V.append(p);F.append(f+b);b+=len(p)
    d=nz(np.concatenate(V));G=[nz(np.eye(3)[i]*q+g.normal(size=3)*.16)for i in range(3)for q in(1,-1)]+list(nz(g.normal(size=(cuts,3))));O=[g.uniform(.80,1.)*box/.6*.62 for i in range(6)]+[g.uniform(.60,.92)for i in range(cuts)]
    r=np.full(len(d),1.3)
    for q,o in zip(G,O):k=d@q;r=np.minimum(r,np.where(k>1e-3,o/np.maximum(k,1e-3),9))
    p=d*r[:,None];sd=g.uniform(0,90);p=p+d*(rough*(fbm(p*3+sd,3,4)*1.3+np.abs(fbm(p*8+sd,7,2))*.7))[:,None];p=p*np.asarray(s,float)
    if mt is not None:p=p@np.asarray(mt).T
    m.add(p+np.asarray(c,float),np.concatenate(F),0,wear,mat);return m
def chips(m,n,X,Z,s=(.02,.07),y=0,mat=STONE):
    for i in range(n):k=g.uniform(*s);shard(m,(g.uniform(*X),y+k*.35,g.uniform(*Z)),(k*1.3,k*.7,k),3,mat,.4,rot('y',g.uniform(0,6)))
# ---- fallen column ------------------------------------------------
def drum(m,x0,x1,r,at,mt,ends,seed,nx=16):
    """one fluted drum along x. ends: 0 = dressed joint, 1 = snapped"""
    F=20;S=F*8;a=np.linspace(0,math.tau,S+1);L=x1-x0;xs=np.r_[0,.012,.03,np.linspace(.07,L-.07,nx),L-.03,L-.012,L];rr=[.0,.35,.62,.82,.94]
    prof=[(0,q,0)for q in rr]+[(x,1-(.03 if i in(0,len(xs)-1)else .012 if i in(1,len(xs)-2)else 0),1)for i,x in enumerate(xs)]+[(L,q,2)for q in rr[::-1]]
    A,I=np.meshgrid(a,np.arange(len(prof)),indexing='ij');X=np.array([p[0]for p in prof])[I];Q=np.array([p[1]for p in prof])[I];K=np.array([p[2]for p in prof])[I]
    ph=(A*F/math.tau)%1;fl=np.sqrt(np.clip(1-((ph-.5)/.44)**2,0,1))*.062
    q=np.stack([np.cos(A)*Q,np.sin(A)*Q],-1);nd=np.c_[(X*1.3).ravel(),(q*1.6).reshape(-1,2)]
    chip=sm(.10,.42,fbm(nd*1.5+seed,seed,4)).reshape(A.shape)*np.maximum(np.exp(-X/.10),np.exp(-(L-X)/.10))*.16+sm(.24,.46,fbm(nd*np.array((1.1,1.6,1.6))+seed*3.1,seed+4,3)).reshape(A.shape)*.10
    rad=r*Q*(1-fl*(K==1)*sm(.0,.04,chip*-1+.05))-r*chip*(Q>.9);rad=rad+r*.012*fbm(nd*6,seed+2,3).reshape(A.shape)*(Q>.5)
    jag=np.zeros(A.shape)
    for e,s in((0,-1),(1,1)):
        if ends[e]:j=(.20*fbm(np.c_[(q*1.7).reshape(-1,2),np.full(q[...,0].size,seed+e*5.)],seed+e,4)+.05*np.abs(fbm(np.c_[(q*7).reshape(-1,2),np.full(q[...,0].size,2.)],3,2))).reshape(A.shape);jag+=j*np.clip(1-np.abs(X-(L if e else 0))/.35,0,1)*1.15
        else:jag+=-s*.010*(Q<.7)*(K==(2 if e else 0))
    p=np.stack([x0+X+jag,np.cos(A)*rad,np.sin(A)*rad],-1).reshape(-1,3);w=np.where(((K==0)&bool(ends[0]))|((K==2)&bool(ends[1])),.62,.12)+chip*3.2
    p=p@np.asarray(mt).T+at;fc=grid(S,len(prof)-1);o=p-p.mean(0);t=o[fc];fc=fc if np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()>0 else fc[:,::-1];m.add(p,fc,0,.3,STONE);m.c[-1][:,2]=np.clip(w.ravel(),0,.8);return m
m=M();r=.405
for i,(x0,x1,e,dy,dz,yw,sp)in enumerate(((-3.12,-1.62,(0,0),0,-.02,.012,.3),(-1.60,-.12,(0,1),.0,.015,-.018,1.1),(-.02,1.52,(1,0),-.012,-.04,.045,2.0),(1.545,3.12,(0,0),.0,.03,-.01,.7))):drum(m,x0,x1,r,np.array((0,r-.012+dy,dz)),rot('y',yw)@rot('x',sp),e,11+i)
for i in range(9):x=g.normal(-.05,.22);s=g.uniform(.05,.15);shard(m,(x,s*.45,g.choice([-1,1])*g.uniform(.36,.72)),(s*1.4,s,s*1.1),7,wear=.5,mt=rot('y',g.uniform(0,6)))
for i in range(12):s=g.uniform(.05,.13);shard(m,(g.uniform(-2.9,2.9),s*.4,g.choice([-1,1])*g.uniform(.38,.6)),(s*1.4,s,s),5,wear=.3,mt=rot('y',g.uniform(0,6)))
chips(m,34,(-2.8,2.8),(-.85,.85));done(m,'log',36,.8,damp(.5,.75))
# ---- lintel to slide under ----------------------------------------
m=M()
for s in(-1,1):
    for i,(w,h,y)in enumerate(((.80,.30,.13),(.70,.62,.585),(.72,.60,1.20))):block(m,(s*3.05+g.normal()*.012,y,g.normal()*.012),(w,h-.012,w+.06),(9,8,9),.022,.010,.75,tint=.15,mt=rot('y',g.normal()*.02))
def ent(sd):
    def f(q,h):# carved face: stepped fascia, a running wave between two fillets
        x=q[:,0]+sd*1.71;y=q[:,1];o=.0*x;fz=np.abs(q[:,2])>h[2]*.72
        o=o-.040*sm(.02,.0,y+.17)-.030*sm(.02,.0,y+.30)+.028*sm(.022,.010,np.abs(y-.36))+.022*sm(.018,.008,np.abs(y+.115))
        u=(x*1.75)%1-.5;v=(y-.115)/.175*.30;R_=np.hypot(u,v);an=np.arctan2(v,u);sp=np.abs(((R_*8.5-an/math.tau)%1)-.5)*2;o=o+(.034*sm(.30,.62,sp)*sm(.42,.36,R_)+.030*sm(.10,.05,R_)-.012*sm(.44,.40,R_))*sm(.205,.18,np.abs(y-.115));return o*fz
    return f
for s in(-1,1):block(m,(s*1.715,2.03,0),(3.42,.92,.76),(150,44,8),.022,.008,.9,rel=ent(s),tint=.18,mt=rot('z',-s*.012),seed=5+s)
for i in range(26):
    if i in(7,16,17):continue
    x=-3.0+i*.24;block(m,(x,2.565,0),(.125,.13,.90),(2,2,6),.012,.006,.5,tint=.2)
for x,w,t in((-2.2,2.0,.0),(-.42,1.50,.012),(1.55,2.30,-.01)):
    block(m,(x,2.745,0),(w,.21,1.02),(int(w*16),5,9),.030,.012,.9,tint=.2,mt=rot('z',t)@rot('y',t))
for sd in(-1,1):# iron cramps across the crack
    for y in(1.80,2.28):block(m,(0,y,sd*.385),(.34,.045,.03),(6,1,1),.008,.003,.1,mat=IRON,tint=.3);[lathe(m,[(.034,0),(.034,.012),(.02,.026),(.004,.03)],10,(x,y,sd*.398),mt=rot('x',sd*math.pi/2),rough=.001,mat=IRON,caps=False)for x in(-.13,.13)]
for i in range(46):
    x=g.uniform(-2.7,2.7);L=g.uniform(.05,.34);z=g.choice([-1,1])*g.uniform(.41,.47);w=g.normal()*.10;tube(m,spline([(x,2.835,z*.85),(x+.02,2.852,z/abs(z)*.505),(x+.02+w*.1,2.78,z/abs(z)*.525),(x+w*.3,2.62,z/abs(z)*.50),(x+w*.5,2.40,z/abs(z)*.415),(x+w,1.9,z*1.02),(x+w*1.4,1.60,z*.98),(x+w*1.4+g.normal()*.05,1.60-L,z*.9)],20),np.linspace(g.uniform(.010,.034),.004,20),6,BARK,.25,g.random(),rough=.22)
chips(m,16,(-2.6,2.6),(-.6,.6),(.02,.06));done(m,'beam',36,.9,damp(.5,.8))
# ---- ember shrine: four colonnettes round a burning lamp ----------
m=M()
for w,h,y in((1.36,.26,.12),(1.18,.16,.33),(1.06,.30,.56),(1.20,.12,.765)):block(m,(0,y,0),(w,h-.006,w),(16,5,16),.02,.010,.7,tint=.15,mt=rot('y',g.normal()*.012))
for a in range(4):# a ripple roundel on every side of the plinth
    mt=rot('y',a*math.pi/2)@rot('x',math.pi/2);lathe(m,[(.118,.0),(.118,.026),(.100,.030),(.088,.012),(.072,.012),(.064,.028),(.050,.028),(.040,.010),(.028,.010),(.020,.030),(.004,.034)],36,np.array(rot('y',a*math.pi/2)@np.array((0,.56,.525))),mt=mt,rough=.003,caps=False,tint=.25)
    for s in(-1,1):o=rot('y',a*math.pi/2)@np.array((s*.33,.56,.525));lathe(m,[(.045,0),(.045,.018),(.02,.03),(.004,.033)],16,o,mt=mt,rough=.002,caps=False,tint=.25)
for i,(x,z)in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
    H=.98;top=H if i!=2 else .98;c=(x*.42,.825,z*.42);lathe(m,[(.125,0),(.125,.035),(.10,.05),(.112,.075),(.112,.095),(.085,.115)]+[(.080-.010*t,.13+t*.70)for t in np.linspace(0,1,12)]+[(.092,.845),(.092,.865),(.075,.875),(.13,.945),(.135,.98)],40,c,rough=.006,flute=0,tint=.2,seed=i+3)
block(m,(0,1.885,0),(1.22,.15,1.22),(16,3,16),.02,.010,.9,tint=.2,mt=rot('y',.01));block(m,(0,2.005,0),(1.36,.09,1.36),(18,2,18),.018,.010,1.0,tint=.2,mt=rot('y',-.015))
S=[(.60,2.05),(.605,2.10),(.57,2.13),(.565,2.20),(.53,2.33),(.46,2.46),(.35,2.585),(.23,2.665),(.17,2.69),(.165,2.72),(.21,2.745),(.215,2.775),(.16,2.80),(.10,2.83),(.125,2.88),(.135,2.93),(.10,3.0),(.045,3.07),(.012,3.12)]
def rib(p):
    a=np.arctan2(p[:,2],p[:,0]);k=1-.075*np.sqrt(np.clip(1-(((a*16/math.tau)%1-.5)/.42)**2,0,1))*sm(2.12,2.2,p[:,1])*sm(2.68,2.6,p[:,1]);b=sm(.12,.34,fbm(p*2.2+4,9))*sm(2.7,2.3,p[:,1])*.10;q=p.copy();q[:,[0,2]]*=(k-b)[:,None];return q
lathe(m,S[:7]+S[7:],128,rough=.006,cut=rib,caps=False,tint=.2)
lathe(m,[(.10,0),(.16,.012),(.15,.04),(.07,.06),(.06,.12),(.09,.15),(.19,.20),(.245,.27),(.25,.285),(.235,.285),(.17,.235),(.02,.22)],36,(0,.825,0),rough=.003,mat=BRONZE,tint=.35,caps=False)
for i in range(16):a=i*2.4;q=.05*math.sqrt(i);s=g.uniform(.035,.06);shard(m,(math.cos(a)*q,1.075+g.uniform(0,.03),math.sin(a)*q),(s,s*.8,s),6,GLOW,.5,rot('y',a))
for i in range(12):a=g.uniform(0,6.28);s=g.uniform(.05,.17);q=.80+s*.4;shard(m,(math.cos(a)*q,s*.42,math.sin(a)*q),(s*1.3,s,s),7,wear=.35,mt=rot('y',a))
chips(m,18,(-.95,.95),(-.95,.95));done(m,'shrine',36,.8,damp(.55,.7))
# ---- fire bowl ----------------------------------------------------
m=M();lathe(m,[(.475,0),(.48,.03),(.48,.10),(.455,.125),(.44,.13),(.455,.165),(.45,.195),(.41,.22),(.355,.235),(.33,.255)],64,rough=.007,tint=.15)
def flu(p):a=np.arctan2(p[:,2],p[:,0]);k=1-.075*np.sqrt(np.clip(1-(((a*18/math.tau)%1-.5)/.43)**2,0,1))*sm(.27,.31,p[:,1])*sm(.62,.58,p[:,1]);b=sm(.16,.4,fbm(p*3.1+2,4))*.07;q=p.copy();q[:,[0,2]]*=(k-b)[:,None];return q
lathe(m,[(.30+.035*(abs(t-.5)*2)**2,.255+t*.38)for t in np.linspace(0,1,18)],144,rough=.005,cut=flu,caps=False,tint=.15);lathe(m,[(.335,.635),(.355,.65),(.355,.675),(.33,.69),(.37,.715),(.40,.74),(.40,.775)],64,rough=.006,tint=.2)
def ham(p):q=p.copy();a=np.arctan2(p[:,2],p[:,0]);d=np.abs(fbm(np.c_[a*9,p[:,1]*22,a*0],6,2))*.010;q[:,[0,2]]*=(1-d*2)[:,None];return q
lathe(m,[(.17,.775),(.21,.785),(.20,.805),(.30,.825),(.42,.875),(.52,.945),(.585,1.02),(.615,1.075),(.625,1.082),(.632,1.092),(.632,1.128),(.655,1.135),(.678,1.150),(.678,1.166),(.655,1.176),(.620,1.170),(.600,1.150),(.585,1.10),(.50,1.03),(.30,.985),(.02,.975)],112,rough=.003,mat=BRONZE,cut=ham,tint=.25,caps=False)
for i in range(28):a=i*math.tau/28;lathe(m,[(.013,0),(.013,.004),(.008,.011),(.001,.013)],8,(math.cos(a)*.631,1.110,math.sin(a)*.631),mt=rot('y',-a)@rot('z',-math.pi/2),rough=0,mat=BRONZE,tint=.5,caps=False)
for s in(0,1,2,3):# ring handles hanging from cast lugs
    a=s*math.pi/2+.4;o=np.array((math.cos(a),0,math.sin(a)));t=np.array((-o[2],0,o[0]));shard(m,o*.615+(0,1.05,0),(.045,.05,.05),6,BRONZE,.3,rot('y',-a),rough=.01);tube(m,[o*(.650+.010*math.sin(q))+t*math.sin(q)*.085+np.array((0,.965+math.cos(q)*.085,0))for q in np.linspace(0,math.tau,29)],.014,9,BRONZE,0,.4,.02)
for i in range(46):a=i*2.4;q=.068*math.sqrt(i);s=g.uniform(.050,.092);shard(m,(math.cos(a)*q,1.045+.10*(1-(q/.5)**2)+g.uniform(-.01,.03),math.sin(a)*q),(s*1.2,s*.9,s),6,GLOW,.5,rot('y',g.uniform(0,6))@rot('x',g.uniform(-.5,.5)),rough=.06)
for a,l,h in((.3,.40,.10),(2.0,.36,.13),(4.1,.42,.09)):d=np.array((math.cos(a),0,math.sin(a)));tube(m,spline([d*l+(0,1.10+h,0),d*.12+(0,1.17+h*.4,0),-d*l*.6+(0,1.12,0)],10),(.05,.054,.05,.052,.047,.05,.052,.047,.044,.036),12,GLOW,0,.1,.25)
done(m,'bowl',36,.6,lambda v,n,ao:sm(.45,.2,ao)*sm(.35,.0,v[:,1])*.8)
# ---- rubble -------------------------------------------------------
m=M()
for x,z,sx,sy,sz,y,q in((-.18,.02,.36,.25,.30,.17,.4),(.30,-.10,.30,.22,.26,.14,2.2),(.06,.30,.24,.17,.20,.11,1.1),(-.46,-.22,.20,.15,.19,.10,4.),(.02,-.06,.24,.15,.21,.36,3.),(.55,.20,.17,.13,.15,.08,5.),(-.10,-.36,.20,.14,.17,.09,.9)):shard(m,(x,y,z),(sx,sy,sz),17,wear=.2,box=.8,mt=rot('y',q)@rot('x',g.normal()*.16)@rot('z',g.normal()*.16),cuts=6)
drum(m,-.02,.36,.205,np.array((-.52,.185,.26)),rot('y',.9)@rot('x',1.),(1,0),31,5)
for i in range(22):a=g.uniform(0,6.28);q=g.uniform(.25,.72);s=g.uniform(.04,.115);shard(m,(math.cos(a)*q,s*.42,math.sin(a)*q),(s*1.3,s*.9,s),6,wear=.4,mt=rot('y',a))
chips(m,40,(-.85,.85),(-.7,.7),(.015,.05));done(m,'rubble',40,.7,damp(.5,.75))
# ---- great bell, hung from y=0 -------------------------------------
m=M();y0=-3.75;pr=[(.612,.0),(.640,.006),(.655,.03),(.652,.07),(.622,.125),(.585,.19),(.548,.27),(.515,.38),(.492,.50),(.476,.62),(.466,.74),(.455,.84),(.430,.93),(.375,1.01),(.28,1.065),(.16,1.10),(.10,1.105)];pp=spline(pr,150)
def band(p):
    y=p[:,1]-y0;a=np.arctan2(p[:,2],p[:,0]);o=0*y
    for c,w,h in((.135,.010,.012),(.165,.006,.008),(.300,.007,.009),(.325,.004,.006),(.60,.006,.008),(.625,.010,.012),(.85,.009,.011),(.825,.004,.006)):o=o+h*sm(w*1.5,w*.6,np.abs(y-c))
    u=(a*14/math.tau)%1-.5;v=(y-.735)/.075;fr=np.hypot(u*2.4*(1.3+1.2*np.maximum(0,v)),v*.95-.02);o=o+.014*sm(.62,.5,fr)-.010*sm(.34,.26,fr)          # a row of embers
    u=(a*30/math.tau)%1;gl=np.floor(a*30/math.tau)%5;v=(y-.232)/.036;s=np.minimum(np.abs(u-.5),np.where(gl<2,np.abs(v-(u-.5)*2),np.where(gl<4,np.abs(np.hypot(u-.5,v*.4)-.28),np.abs(v+.5))));o=o+.008*sm(.13,.07,s)*sm(1.05,.9,np.abs(v))*(np.abs(u-.5)<.40)       # its inscription
    u=(a*4/math.tau)%1-.5;Rr=np.hypot(u*2.05,(y-.46)/.165*.5);o=o+.013*sm(.05,.025,np.abs(Rr-.40))+.010*sm(.035,.015,np.abs(Rr-.27))+.014*sm(.13,.09,Rr)      # ripple medallions
    q=p.copy();rr=np.hypot(p[:,0],p[:,2]);k=(rr+o-.018*sm(.15,.5,fbm(np.c_[np.cos(a)*3,np.sin(a)*3,y*0],3))*sm(.05,.0,y))/np.maximum(rr,1e-6);q[:,[0,2]]*=k[:,None];return q
lathe(m,[(r,y+y0)for r,y in pp],260,rough=.0015,mat=BRONZE,cut=band,caps=False,tint=.2);lathe(m,[(r*.92 if y>.02 else r-.004,y+y0+.004)for r,y in spline(pr,36)][::-1],64,rough=.003,mat=BRONZE,caps=False,tint=.1)
for a in np.linspace(0,math.tau,7)[:-1]:o=np.array((math.cos(a),0,math.sin(a)));tube(m,spline([o*.17+(0,y0+1.08,0),o*.20+(0,y0+1.16,0),o*.15+(0,y0+1.255,0),o*.05+(0,y0+1.27,0)],12),(.034,.036,.034,.031,.030,.030,.030,.030,.030,.031,.033,.033),10,BRONZE,0,.35,.02)
tube(m,[(math.cos(a)*.105,y0+1.27+math.sin(a)*.125,0)for a in np.linspace(0,math.tau,28)],.034,12,BRONZE,0,.4,.02);tube(m,[(0,y0+1.0,0),(.02,y0+.4,.02),(.03,y0+.10,.02)],.026,10,IRON,0,.3);lathe(m,[(.05,-.13),(.10,-.09),(.125,-.02),(.115,.05),(.07,.11),(.03,.16)],28,(.03,y0+.03,.02),rough=.004,mat=IRON,tint=.45)
for i in range(13):# forged chain
    c=y0+1.41+i*.185;A=np.linspace(0,math.tau,25);k=np.sign(np.sin(A))*np.maximum(0,np.abs(np.sin(A))-.0)*.075+np.sign(np.sin(A))*.047*np.abs(np.sin(A))**.5;w=np.cos(A)*.056;tube(m,[(b if i%2 else 0,c+q,0 if i%2 else b)for b,q in zip(w,k)],.0205*(1+.08*np.cos(A*2)),9,IRON,0,.3,.04)
done(m,'bell',32,.6,k=.8)
# ---- its frame: squared oak, iron straps, stone feet ----------------
m=M()
def plank(c,s,along,cuts,mt=None):
    ax=1 if not along else 0;sd=g.uniform(0,50)
    def rel(q,h):
        l=q[:,ax];o=[i for i in range(3)if i!=ax];u=np.c_[q[:,o[0]]*26,q[:,o[1]]*26,l*1.1]+sd;cr=np.abs(fbm(u*np.array((.35,.35,.8)),4,3));return -.016*sm(.045,.0,cr)*sm(-.15,.25,fbm(u*.12,9,2))+.0045*fbm(u,2,3)-.018*sm(.12,.5,fbm(np.c_[l*2.6+sd,q[:,o[0]]*3,q[:,o[1]]*3],7,3))
    block(m,c,s,cuts,.022,.004,.25,tint=.85 if along else .15,mt=mt,rel=rel,mat=TIMBER)
def strap(c,w,h,d,mt=None):
    t=.012
    for s in(-1,1):block(m,(c[0],c[1],c[2]+s*(d/2+t)),(w+t*3,h,t*2),(4,2,1),.006,.003,0,mat=IRON,tint=.3);block(m,(c[0]+s*(w/2+t),c[1],c[2]),(t*2,h,d+t*3),(1,2,4),.006,.003,0,mat=IRON,tint=.3);[lathe(m,[(.026,0),(.026,.012),(.014,.022),(.002,.024)],8,(c[0]+x,c[1],c[2]+s*(d/2+t*2)),mt=rot('x',s*math.pi/2),rough=.001,mat=IRON,tint=.5,caps=False)for x in(-w*.3,w*.3)]
for s in(-1,1):
    block(m,(s*3.33,.02,0),(.86,.34,.90),(9,4,9),.03,.014,.9,tint=.15);block(m,(s*3.33,.30,0),(.66,.24,.70),(8,3,8),.03,.012,.9,tint=.2)
    plank((s*3.33,2.52,0),(.34,4.25,.34),0,(7,90,7));strap((s*3.33,.62,0),.34,.09,.34);strap((s*3.33,3.55,0),.34,.09,.34);strap((s*3.33,4.12,0),.34,.10,.34)
    plank((s*2.78,3.82,0),(.18,1.42,.18),0,(4,34,4),rot('z',s*.82))
plank((0,4.53,0),(7.6,.36,.36),1,(150,8,8));strap((-1.9,4.53,0),.10,.38,.36);strap((1.9,4.53,0),.10,.38,.36)
for x in(-.075,0,.075):tube(m,[(x+math.sin(a*3)*.004,4.53+math.sin(a)*.245*(1 if abs(math.sin(a))>.7 else .98),math.cos(a)*.235)for a in np.linspace(0,math.tau,30)],.030,9,IRON,0,.35,.03)
done(m,'gallow',32,1.,lambda v,n,ao:sm(.45,.2,ao)*sm(.7,.2,v[:,1])*.9+sm(.1,.5,fbm(v*1.2,5))*sm(.5,.9,n[:,1])*.7,k=.9)
# ---- runaway millstone, axle along x --------------------------------
m=M()
def mill(p):
    a=np.arctan2(p[:,2],p[:,0]);r=np.hypot(p[:,0],p[:,2]);q=p.copy();fc=np.abs(p[:,1])>.19;sec=(a*8/math.tau)%1;ang=(sec-.5)*math.tau/8;u=r*np.sin(ang+.36);fr=np.abs(((u*13)%1)-.5)*2                        # dressed in eight harps of furrows
    q[:,1]-=np.sign(p[:,1])*fc*(.026*sm(.45,.95,fr)+.020*sm(.05,.0,np.minimum(sec,1-sec)*r))*sm(.27,.31,r)*sm(.775,.75,r);q[:,1]-=np.sign(p[:,1])*fc*.012*sm(.1,.5,fbm(p*4,8))
    b=sm(.20,.42,fbm(np.c_[np.cos(a)*2.6,p[:,1]*3,np.sin(a)*2.6],5,4));q[:,[0,2]]*=(1-.075*b*sm(.70,.80,r)*sm(.06,.17,np.abs(p[:,1]))-.010*fbm(p*9,3,2)*(r>.5))[:,None];return q
F=[(r,.232)for r in np.linspace(.205,.765,56)];rim=[(.79,.222),(.812,.200),(.822,.170),(.824,.125)]+[(.824,y)for y in np.linspace(.10,-.10,9)]+[(.824,-.125),(.822,-.170),(.812,-.200),(.79,-.222)]
lathe(m,([(.150,0),(.150,.215),(.165,.232)]+F+rim+[(r,-y)for r,y in F[::-1]]+[(.165,-.232),(.150,-.215),(.150,0)])[::-1],280,mt=rot('z',math.pi/2),rough=.003,cut=mill,caps=False,tint=.15)
for y in(-.085,.085):lathe(m,[(.815,-.026),(.834,-.026),(.836,-.022),(.836,.022),(.834,.026),(.815,.026)],120,mt=rot('z',math.pi/2),at=(y,0,0),rough=.003,mat=IRON,caps=False,tint=.35)       # shrunk-on iron tyres
for s in(-1,1):# iron rynd and a stub of the snapped axle
    for q in(0,math.pi/2):block(m,(s*.236,0,0),(.03,.50,.075),(1,8,2),.008,.003,.1,mat=IRON,tint=.35,mt=rot('x',q+.4))
    lathe(m,[(.085,-.02),(.085,.03),(.07,.045)]+[(.052,.05),(.050,.09),(.035,.10),(.003,.085)],22,(s*.225,0,0),mt=rot('z',-s*math.pi/2),rough=.004,mat=IRON,tint=.4,caps=False)
done(m,'mill',32,.35,lambda v,n,ao:sm(.45,.2,ao)*.25)
# ---- fire vent -----------------------------------------------------
m=M()
for i in range(13):a=i*math.tau/13+g.normal()*.08;q=g.uniform(.56,.66);s=g.uniform(.17,.27);shard(m,(math.cos(a)*q,.07+g.uniform(0,.05),math.sin(a)*q),(s,.115,s*.95),11,CHAR,.10,rot('y',-a)@rot('z',g.uniform(.25,.62)),box=.75,cuts=5)
for i in range(11):a=i*math.tau/11+.2;s=g.uniform(.10,.16);shard(m,(math.cos(a)*.44,.02,math.sin(a)*.44),(s,.12,s),8,CHAR,.05,rot('y',-a)@rot('z',g.uniform(.5,1.)))
for i in range(30):a=g.uniform(0,6.28);q=g.uniform(.72,1.05);s=g.uniform(.02,.075);shard(m,(math.cos(a)*q,s*.4,math.sin(a)*q),(s*1.3,s*.8,s),4,CHAR,.2,rot('y',a))
n=28;rr=np.linspace(.02,.52,9);A,I=np.meshgrid(np.linspace(0,math.tau,n+1),np.arange(9),indexing='ij');q=rr[I];v=np.stack([np.cos(A)*q,.02+.05*fbm(np.c_[(np.cos(A)*q*5).ravel(),(np.sin(A)*q*5).ravel(),A.ravel()*0],3).reshape(A.shape),np.sin(A)*q],-1).reshape(-1,3);m.add(v,grid(n,8,True),0,.9,GLOW);done(m,'vent',36,.5,pw=.9)
# ---- broken lips: roots, torn stone and dust along the edges of a gap ----
def lip(nm,zs,xs,edge=None):
    m=M()
    for s in(-1,1):
        x=xs[0]
        while x<xs[1]:w=g.uniform(.24,.52);shard(m,(x+w/2,-.13+g.normal()*.02,s*(zs+g.uniform(-.02,.10))),(w*.72,g.uniform(.12,.17),g.uniform(.16,.26)),10,wear=.45,box=.8,mt=rot('y',g.normal()*.3)@rot('x',s*g.uniform(-.25,.02)),cuts=6);x+=w*.86
        for i in range(12):
            x=g.uniform(*xs);L=g.uniform(.35,1.3);z=s*(zs-.02);tube(m,spline([(x,-.12,s*(zs+.25)),(x+g.normal()*.06,-.13,z-s*.10),(x+g.normal()*.12,-.2-L*.45,z-s*g.uniform(.10,.22)),(x+g.normal()*.18,-.2-L,z-s*g.uniform(0,.2))],14),np.linspace(g.uniform(.010,.030),.003,14),6,BARK,.15,g.random(),rough=.22)
        for i in range(16):k=g.uniform(.02,.06);shard(m,(g.uniform(*xs),k*.35+.0,s*(zs+g.uniform(.12,.5))),(k*1.4,k*.8,k),3,wear=.5,mt=rot('y',g.uniform(0,6)))
    if edge is not None:
        z=-zs+.1
        while z<zs-.1:w=g.uniform(.24,.5);shard(m,(edge+g.uniform(-.03,.10),-.13,z+w/2),(g.uniform(.16,.25),g.uniform(.12,.17),w*.72),10,wear=.45,box=.8,mt=rot('y',g.normal()*.3)@rot('z',g.uniform(-.02,.25)),cuts=6);z+=w*.86
    done(m,nm,32,.6,damp(.5,.6))
lip('lip',1.90,(-2.9,2.9));lip('lipA',2.96,(-2.9,.8),.98);lip('lipB',2.96,(-2.9,-.9),-.76)
P.save('obst')
