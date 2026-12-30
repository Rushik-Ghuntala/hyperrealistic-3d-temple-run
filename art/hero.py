# The courier: hooded, masked, ember lantern on the back. Built in a relaxed stand facing -z.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
TEAL,CHAR,OCHRE,WOOL=.12,.37,.62,.88;SKIN=6;_FACE,HAIR=.9,.45
B=['hips','spine','chest','neck','head','thL','shL','ftL','toL','thR','shR','ftR','toR','uaL','faL','haL','uaR','faR','haR','pack','lamp']
J=dict(hips=(0,.96,0),spine=(0,1.10,.005),chest=(0,1.27,.01),neck=(0,1.47,.015),head=(0,1.56,.0),pack=(0,1.33,.12),lamp=(.135,1.535,.262))
for s,k in((-1,'L'),(1,'R')):J.update({'th'+k:(s*.095,.93,0),'sh'+k:(s*.10,.51,-.005),'ft'+k:(s*.10,.09,.025),'to'+k:(s*.10,.03,-.10),'ua'+k:(s*.185,1.42,.01),'fa'+k:(s*.235,1.15,.015),'ha'+k:(s*.262,.905,-.01)})
def out(v,f,d):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);return f if (n*(d[f].mean(1))).sum()>0 else f[:,::-1]
def wts(n,*pairs):
    """pairs of (bone, weight array)"""
    W=np.zeros((n,8));tot=sum(np.asarray(w)*np.ones(n)for _,w in pairs)+1e-9
    for i,(b,w)in enumerate(pairs[:4]):W[:,i]=B.index(b);W[:,4+i]=np.asarray(w)*np.ones(n)/tot*255
    return W
def shell(m,rings,seg=40,mat=CLOTH,tint=.4,wr=0,wf=(14,5,14),bones=None,seed=0,moss=0,caps=(0,0),p2=2.,sub=5,warp=None):
    """rings: x,y,z,rx,rz -> smooth swept garment with folds"""
    R_=spline(rings,(len(rings)-1)*sub+1);n=len(R_);A=np.linspace(0,math.tau,seg+1);ca,sa=np.cos(A),np.sin(A);e=2/p2;ca=np.sign(ca)*np.abs(ca)**e;sa=np.sign(sa)*np.abs(sa)**e
    v=np.stack([R_[:,0:1]+R_[:,3:4]*ca,R_[:,1:2]+0*ca,R_[:,2:3]+R_[:,4:5]*sa],-1);C=np.repeat(R_[:,None,:3],seg+1,1);v=v.reshape(-1,3);C=C.reshape(-1,3);d=nz(v-C)
    if warp is not None:v=warp(v)
    if wr:
        f=fbm(v*wf+seed*3.1,seed,3);v=v+d*(wr*(1-np.abs(f)*3.2))[:,None]
    v=v.reshape(n,seg+1,3);v[:,-1]=v[:,0];v=v.reshape(-1,3);nn=len(v);f=[out(v,grid(n-1,seg),v-C)]
    vs=[v]
    for c,i in zip(caps,(0,n-1)):
        if c:
            vs.append(R_[i:i+1,:3]+[(0,c,0)]);a=i*(seg+1)+np.arange(seg);t=np.stack([a,a+1,np.full(seg,nn)],1);vv=np.concatenate(vs);f.append(out(vv,t,np.tile((0,c,0),(len(vv),1))));nn+=1
    v=np.concatenate(vs);m.add(v,np.concatenate(f),moss,tint,mat,bones(v));return m
def rig(name):return lambda v:wts(len(v),(name,1))
def chain(bs,js,soft):# blend along y at each joint
    def f(v):
        y=v[:,1];w=[];up=np.ones(len(v))
        for b,j,s in zip(bs[1:],js,soft):t=sm(j+s,j-s,y);w.append(up*(1-t));up=up*t
        w.append(up);return wts(len(v),*zip(bs,w))
    return f
def ringsq(rings,seg,sub,p2=2.,warp=None):
    R_=spline(rings,(len(rings)-1)*sub+1);n=len(R_);A=np.arange(seg)*math.tau/seg;ca,sa=np.cos(A),np.sin(A);e=2/p2;ca=np.sign(ca)*np.abs(ca)**e;sa=np.sign(sa)*np.abs(sa)**e
    v=np.stack([R_[:,0:1]+R_[:,3:4]*ca,R_[:,1:2]+0*ca,R_[:,2:3]+R_[:,4:5]*sa],-1).reshape(-1,3);v=warp(v)if warp else v
    i,j=np.meshgrid(np.arange(n-1),np.arange(seg),indexing='ij');a=(i*seg+j).ravel();b=(i*seg+(j+1)%seg).ravel();return v,np.stack([a,b,b+seg,a+seg],1),np.repeat(np.linspace(0,1,n),seg)
def smooth(v,q,k=1,w=None):
    for _ in range(k):
        s=np.zeros_like(v);c=np.zeros(len(v))
        for a,b in((0,1),(1,2),(2,3),(3,0)):
            for x,y in((a,b),(b,a)):np.add.at(s,q[:,x],v[q[:,y]]);np.add.at(c,q[:,x],1)
        t=s/c[:,None];v=v+(t-v)*(.5 if w is None else .5*w[:,None])
    return v
def mkobj(v,q,nm):
    me=bpy.data.meshes.new(nm);me.from_pydata(v.tolist(),[],q.tolist());o=bpy.data.objects.new(nm,me);bpy.context.scene.collection.objects.link(o);return o
SC=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
SC.gravity=(0,-9.8,0)
def drape(v,q,pin,body,frames=36,grow=.08,bend=.35,stiff=18,mass=.3,seed=1,gap=.004,selfc=False):
    """real cloth simulation: fabric a little too big for the body, pinned where it is sewn or tucked"""
    v=v+np.random.default_rng(seed).normal(size=v.shape)*.0012
    import hashlib;key=os.path.join(OUT,'drape_'+hashlib.md5(b''.join(np.asarray(a,float).round(6).tobytes()for a in(v,pin,body[0],[frames,grow,bend,stiff,mass,gap,selfc,2]))).hexdigest()+'.npy')
    if os.path.exists(key):return np.load(key)
    b=mkobj(*body,'body');rm=b.modifiers.new('r','REMESH');rm.mode='VOXEL';rm.voxel_size=.009;me=bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get()));b.modifiers.clear();b.data=me;cm=b.modifiers.new('col','COLLISION');b.collision.thickness_outer=gap;b.collision.cloth_friction=12
    o=mkobj(v,q,'cloth');g=o.vertex_groups.new(name='pin')
    for i in np.nonzero(pin>0)[0]:g.add([int(i)],float(pin[i]),'REPLACE')
    c=o.modifiers.new('c','CLOTH');s=c.settings;s.vertex_group_mass='pin';s.quality=9;s.mass=mass;s.tension_stiffness=s.compression_stiffness=stiff;s.shear_stiffness=stiff*.5;s.bending_stiffness=bend;s.air_damping=2;s.shrink_min=-grow;s.shrink_max=-grow
    k=c.collision_settings;k.collision_quality=4;k.distance_min=gap;k.use_self_collision=selfc;k.self_distance_min=.004;c.point_cache.frame_start=1;c.point_cache.frame_end=frames
    for f in range(1,frames+1):SC.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();r=np.array([p.co[:]for p in e.vertices]);print('drape moved',np.abs(r-v).max().round(3),flush=True)
    for x in(o,b):bpy.data.objects.remove(x)
    assert np.isfinite(r).all();np.save(key,r);return r
def qtri(q):return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def cloth(m,v,q,tint,bones,C,hem=0,inner=0,mat=CLOTH):
    """add simulated fabric; hem = 0..1 mask of loose edges, inner = also draw the lining"""
    f=out(v,qtri(q),v-C);n0=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):np.add.at(n0,f[:,k],fn)
    m.add(v,f,hem,tint,mat,bones(v))
    if inner:vi=v-nz(n0)*inner;m.add(vi,f[:,::-1],hem,tint,mat,bones(v))
def body(*parts):
    V=[];Q=[];n=0
    for rings,seg,p2 in parts:
        a,z=rings[0],rings[-1];rings=[(*a[:3],.004,.004)]+list(rings)+[(*z[:3],.004,.004)]
        v,q,_=ringsq(rings,seg,4,p2);V.append(v);Q.append(q+n);n+=len(v)
    return np.concatenate(V),np.concatenate(Q)
m=M()
# trousers, boots
BTS=[]
for s,k in((-1,'L'),(1,'R')):
    x=s*.1;leg=chain(['hips','th'+k,'sh'+k,'ft'+k],[.93,.505,.09],[.07,.075,.03])
    tr=[(s*.07,1.0,.0,.100,.120),(s*.085,.92,.004,.104,.124),(s*.095,.82,.0,.099,.110),(x,.68,-.004,.088,.097),(x,.56,-.006,.076,.083),(x,.49,-.008,.073,.079),(x,.42,.004,.073,.080),(x,.37,.01,.062,.070)]
    lb=[(s*.07,1.02,.0,.09,.11),(s*.085,.92,.012,.092,.116),(s*.095,.82,.002,.086,.098),(x,.68,-.006,.071,.080),(x,.56,-.006,.058,.066),(x,.505,-.012,.058,.066),(x,.44,.004,.053,.060),(x,.38,.022,.055,.064),(x,.30,.02,.05,.06)]
    v,q_,h=ringsq(tr,72,14);v=drape(v,q_,np.where(h<.03,1,np.where(h>.93,1,0)),body((lb,30,2)),40,.095,.25,seed=3+s);v=smooth(v,q_,1);C=np.stack([np.interp(v[:,1],[.37,.8,1],[x,s*.095,s*.07]),v[:,1],0*v[:,1]],1);cloth(m,v,q_,CHAR,leg,C)
    shell(m,[(x,.415,.012,.079,.086),(x,.408,.012,.084,.091),(x,.385,.012,.083,.090),(x,.37,.012,.071,.079),(x,.29,.018,.066,.075),(x,.19,.022,.054,.061),(x,.12,.022,.050,.060),(x,.075,.018,.050,.064)],44,LEATHER,.3,.004,(16,34,16),leg,8+s,sub=7)
    def fb(v,k=k):t=sm(-.075,-.125,v[:,2]);h=sm(.10,.15,v[:,1]);return wts(len(v),('ft'+k,(1-t)*(1-h)),('to'+k,t),('sh'+k,h*(1-t)))
    BT=lambda a,y,o=0.:np.stack([x+np.sin(a)*(np.interp(y,[.12,.19,.29,.37],[.050,.054,.066,.071])+.002+o),y+0*a,np.interp(y,[.12,.19,.29,.37],[.022,.022,.018,.012])-np.cos(a)*(np.interp(y,[.12,.19,.29,.37],[.060,.061,.075,.079])+.002+o)],-1)
    BTS.append((BT,leg,x,k))
    q=M()
    for part,(y0,y1,g,mt,tn)in enumerate(((.022,.10,0,LEATHER,.3),(.0,.024,.0035,LEATHER,.05))):# shoe upper and sole
        n=26;sg=28;A=np.linspace(0,math.tau,sg+1);V=[]
        for i in range(n+1):
            t=i/n;z=.085-.275*t;w=np.interp(t,[0,.03,.10,.25,.42,.62,.76,.88,.96,1],[.012,.024,.034,.036,.034,.043,.047,.042,.028,.010])+g*(.4+.6*min(1,min(t,1-t)*12));top=y1+(.035*sm(.55,.15,t)-.035*sm(.4,1,t)if part==0 else 0);yb=y0+(.009*sm(.30,.36,t)*sm(1,.5,t) if part else 0);mid=(yb+top)/2;hh=(top-yb)/2;lift=.012*sm(.7,1,t)
            V.append(np.stack([x+np.sign(np.cos(A))*np.abs(np.cos(A))**.7*w-s*.006*math.sin(t*3),mid+lift+(.004*np.exp(-((t-.60)/.03)**2)-.002*np.exp(-((t-.55)/.02)**2)-.002*np.exp(-((t-.66)/.02)**2)+.0022*sm(.765,.775,t)if part==0 else 0)+np.sign(np.sin(A))*np.abs(np.sin(A))**(.75 if part==0 else .35)*hh,np.full(sg+1,z)],-1))
        v=np.concatenate(V);ff=np.concatenate([grid(n,sg),[(j,j+1,len(v))for j in range(sg)][::1],[(n*(sg+1)+j+1,n*(sg+1)+j,len(v)+1)for j in range(sg)]]);va=np.concatenate([v,[[x,.04,.087],[x,.035,-.192]]]);ff=np.concatenate([out(va,q,va-(x,.04,-.05))for q in(ff[:2*n*sg],ff[2*n*sg:2*n*sg+sg],ff[2*n*sg+sg:])]);m.add(va,ff,0,tn,mt,fb(np.concatenate([v,[[x,.04,.087],[x,.035,-.19]]])))
    # arms
    ax=lambda y:s*np.interp(y,[.86,.905,1.15,1.42,1.5],[.265,.262,.235,.188,.17]);az=lambda y:np.interp(y,[.86,.905,1.15,1.42],[-.014,-.01,.015,.01])
    arm=chain(['chest','ua'+k,'fa'+k,'ha'+k],[1.43,1.15,.905],[.05,.055,.02])
    sl=[(ax(y),y,az(y),a,b)for y,a,b in((1.475,.045,.06),(1.45,.060,.074),(1.39,.066,.075),(1.28,.060,.066),(1.18,.056,.061),(1.12,.057,.060),(1.05,.055,.058),(1.0,.044,.047))]
    sb=[(ax(y),y,az(y),a,b)for y,a,b in((1.49,.03,.04),(1.45,.050,.062),(1.38,.054,.063),(1.27,.044,.052),(1.17,.040,.046),(1.10,.042,.046),(1.0,.036,.04))]
    v,q_,h=ringsq(sl,60,12);v=drape(v,q_,np.where(h<.04,1,np.where(h>.9,1,0)),body((sb,26,2)),40,.10,.2,seed=12+s);v=smooth(v,q_,1);cloth(m,v,q_,TEAL,arm,np.stack([ax(v[:,1]),v[:,1],az(v[:,1])],1))
    shell(m,[(ax(y),y,az(y),a,a*1.06)for y,a in((1.085,.060),(1.08,.065),(1.06,.064),(1.0,.053),(.94,.040),(.925,.040),(.918,.037))],36,LEATHER,.35,.003,(20,30,20),arm,15+s,sub=6)
    for y in(1.04,.99,.945):r=np.interp(y,[.94,1.0,1.06],[.042,.054,.065]);shell(m,[(ax(y),y+.007,az(y),r,r*1.05),(ax(y),y,az(y),r+.003,r*1.05+.003),(ax(y),y-.007,az(y),r,r*1.05)],30,LEATHER,.8,bones=arm,sub=2)
    hx,hz=ax(.86),-.012;h=rig('ha'+k)
    shell(m,[(ax(.935),.935,-.01,.030,.034),(ax(.925),.925,-.01,.031,.035),(hx,.905,hz,.0225,.031),(hx,.880,hz-.002,.0190,.037),(hx-s*.002,.850,hz-.003,.0170,.0405),(hx-s*.005,.828,hz-.003,.0145,.0385),(hx-s*.006,.820,hz-.003,.008,.034)],30,LEATHER,.42,.0014,(40,40,40),h,sub=5,caps=(0,-.003),p2=2.5)
    for i,(L_f,z)in enumerate(zip((.92,1.0,.95,.78),(-.0305,-.0103,.0100,.0290))):
        z+=hz-.003;c0=np.array((hx-s*.005,.830,z));p=[c0];an=.18+.05*i
        for ln,b in((.040,.42),(.026,.62),(.021,.45)):an+=b;p.append(p[-1]+np.array((-s*math.sin(an)*ln*L_f,-math.cos(an)*ln*L_f,(i-1.5)*.0008)))
        q2=spline(p,22);u=np.linspace(0,1,22);rr=(.0098-.0022*u)*(1+.10*np.exp(-((u-.42)/.05)**2)+.08*np.exp(-((u-.72)/.05)**2))*(.96 if i==3 else 1);rr[-3:]*=(.93,.72,.2);n0=m.n;tube(m,q2,rr,11,LEATHER,0,.42,.04);m.w[-1]=wts(m.n-n0,('ha'+k,1))
        tb_=[c0+np.array((s*.0145,.006,0)),c0+np.array((s*.0125,.022,0)),c0+np.array((s*.0145,.040,0))];n0=m.n;tube(m,tb_,.0016,5,LEATHER,0,.15,0);m.w[-1]=wts(m.n-n0,('ha'+k,1))
    n0=m.n;q2=spline([(hx-s*.002,.892,hz-.026),(hx-s*.010,.868,hz-.043),(hx-s*.022,.842,hz-.050),(hx-s*.034,.822,hz-.046)],20);rr=np.interp(np.linspace(0,1,20),[0,.35,.7,.93,1],[.0135,.0125,.0105,.0085,.0015]);tube(m,q2,rr,11,LEATHER,0,.42,.04);m.w[-1]=wts(m.n-n0,('ha'+k,1))
tor=chain(['chest','spine','hips'],[1.25,1.08],[.09,.07])
shell(m,[(0,1.03,.0,.155,.118),(0,1.10,.0,.148,.112),(0,1.20,.0,.158,.118),(0,1.31,.004,.176,.126),(0,1.40,.008,.176,.118),(0,1.46,.012,.128,.092),(0,1.50,.014,.074,.070)],60,LEATHER,.33,.005,(9,16,9),tor,22,sub=9,p2=2.35)
shell(m,[(0,1.095,0,.157,.121),(0,1.09,0,.163,.127),(0,1.05,0,.165,.129),(0,1.045,0,.159,.123)],60,LEATHER,.72,.002,(20,20,20),tor,sub=4,p2=2.2)
# waist of the trousers, tucked up under the jerkin so no stride can open a gap
shell(m,[(0,.875,.0,.075,.075),(0,.90,.0,.125,.098),(0,.95,.0,.152,.114),(0,1.0,.0,.156,.117),(0,1.05,.0,.149,.113),(0,1.13,.0,.138,.103)],60,CLOTH,CHAR,.003,(12,9,12),chain(['spine','hips'],[1.06],[.06]),5,sub=5,caps=(-.01,0),p2=2.2)
def box(c,s,mat,tint,bone,mt=None,r=.012,cuts=3,rough=.004):
    n0=m.n;block(m,c,s,cuts,r,rough,.0,tint=tint,mat=mat,mt=mt);m.w[-1]=wts(m.n-n0,(bone,1))
# ---- details: jerkin closure, stitches, buckles
def jp(a,y,o=0.):
    r=np.interp(y,[1.03,1.10,1.20,1.31,1.40,1.46],[.155,.148,.158,.176,.176,.128]);q=np.interp(y,[1.03,1.10,1.20,1.31,1.40,1.46],[.118,.112,.118,.126,.118,.092]);e=2/2.35;s,c=np.sin(a),np.cos(a);return np.stack([np.sign(s)*np.abs(s)**e*(r+.004+o),y+0*a,.004-np.sign(c)*np.abs(c)**e*(q+.004+o)],-1)
def tb(p,r,seg,mat,tint,w,flat=1.,o=None):
    o=m if o is None else o;n0=o.n;tube(o,p,r,seg,mat,0,tint,.02,flat=flat);o.w[-1]=w(o.v[-1])
def stitch(path,w,step=.0085,r=.0011,tint=.98,o=None):
    path=np.asarray(path,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];n=int(d[-1]/step)
    for i in range(n):
        u=[(i+k)*step for k in(.12,.4,.68)];p=np.stack([np.interp(u,d,path[:,c])for c in range(3)],1);tb(p,[r*.6,r,r*.6],4,CLOTH,.88,w,o=o)
def buckle(c,wd,ht,nrm,w,o=None):
    n=nz(np.array(nrm,float));up=np.array((0,1.,0));x=nz(np.cross(up,n));u=np.cross(n,x);c=np.asarray(c,float);P_=[]
    for a in np.linspace(0,math.tau,33):e=.45;P_.append(c+x*np.sign(math.cos(a))*abs(math.cos(a))**e*wd+u*np.sign(math.sin(a))*abs(math.sin(a))**e*ht+n*.002)
    tb(P_,.0030,8,BRONZE,.5,w,o=o);tb([c-x*wd+n*.004,c+n*.0065,c+x*wd+n*.004],.0019,6,BRONZE,.5,w,o=o)
def band(P_,wd,th,w,tint,o=None,mat=LEATHER):
    """flat strap following points; P_ = centre line, with outward normals"""
    o=m if o is None else o;c,nn=[np.asarray(a,float)for a in P_];t=nz(np.gradient(c,axis=0));sd=nz(np.cross(t,nn));pr=np.array([(-1,0),(-1,.7),(-.88,1),(0,1.12),(.88,1),(1,.7),(1,0)]);v=(c[:,None]+sd[:,None]*pr[None,:,:1]*wd+nn[:,None]*pr[None,:,1:]*th).reshape(-1,3);o.add(v,out(v,grid(len(c)-1,6),np.repeat(nn,7,0)),0,tint,mat,w(v))
    b_=v-np.repeat(nn,7,0)*.0006;o.add(b_,out(b_,grid(len(c)-1,6),np.repeat(nn,7,0))[:,::-1],0,tint*.6,mat,w(b_));return c,nn,sd
nj=lambda p:nz((p-(0,0,.004))*(1/.176**2,0,1/.126**2))
A_=np.linspace(-.42,.42,18)# front overlap and its straps
yy=np.linspace(1.10,1.435,30);c=jp(np.full(30,.10),yy);band((c,nj(c)),.017,.0045,tor,.42);stitch(jp(np.full(30,.10)-.075,yy,.0045),tor);stitch(jp(np.full(30,.10)+.075,yy,.0045),tor)
for y in(1.145,1.215,1.285,1.355):c=jp(A_,np.full(18,y),.0045);band((c,nj(c)),.0105,.0035,tor,.62);buckle(jp(np.array([-.13]),np.array([y]),.010)[0],.0095,.0135,nj(jp(np.array([-.13]),np.array([y])))[0],tor);[stitch(jp(A_,np.full(18,y+o_),.0085),tor,.007,.0008)for o_ in(-.0078,.0078)]
for a in(-1.02,1.02,-2.1,2.1,3.1416):c=jp(np.full(30,a),yy);tb(c,.0022,6,LEATHER,.12,tor);stitch(jp(np.full(30,a+.045),yy,.0008),tor)
A_=np.linspace(-math.pi,math.pi,90)
for y in(1.053,1.087):e=2/2.2;p=np.stack([np.sign(np.sin(A_))*np.abs(np.sin(A_))**e*.1662,y+0*A_,-np.sign(np.cos(A_))*np.abs(np.cos(A_))**e*.1302],1);stitch(p,tor)
buckle((0,1.07,-.132),.030,.024,(0,0,-1),tor);tb([(-.030,1.07,-.138),(0,1.07,-.142),(.032,1.07,-.138)],.0032,8,BRONZE,.5,tor)
for x,z,w in((-.155,.05,.085),(.15,.075,.07),(.09,.125,.075)):box((x,1.0,z),(w,.10,.06),LEATHER,.45,'hips',rot('y',-math.atan2(x,z)*.6),.02);box((x*1.02,1.035,z*1.08),(w*1.06,.045,.066),LEATHER,.6,'hips',rot('y',-math.atan2(x,z)*.6),.018)
# mantle, hood and headwear are separate pieces so each runner can wear their own
BODY=m;MANT=m=M()
def mw(v):t=sm(1.47,1.55,v[:,1]);a=sm(.12,.2,np.abs(v[:,0]))*sm(1.46,1.36,v[:,1])*.45;return wts(len(v),('neck',t),('chest',(1-t)*(1-a)),('uaL',(1-t)*a*(v[:,0]<0)),('uaR',(1-t)*a*(v[:,0]>=0)))
def hem(v):q=v.copy();a=np.arctan2(v[:,0],v[:,2]);k=sm(1.42,1.27,v[:,1]);q[:,1]-=k*(.06*np.cos(a)+.012*np.sin(a*5+1));return q
torso=[(0,1.0,0,.15,.12),(0,1.2,.002,.174,.134),(0,1.31,.006,.194,.144),(0,1.40,.010,.192,.136),(0,1.462,.014,.145,.108),(0,1.50,.012,.060,.060),(0,1.60,.0,.055,.06)]
def armb(s):return [(s*(.10),1.475,.01,.03,.045),(s*.15,1.47,.01,.045,.06),(s*.19,1.44,.01,.060,.072),(s*.205,1.36,.01,.064,.072),(s*.215,1.27,.012,.058,.064),(s*.23,1.15,.015,.05,.055)]
mr=[(0,1.517,.013,.076,.079),(0,1.500,.014,.092,.090),(0,1.476,.016,.150,.112),(0,1.45,.012,.215,.138),(0,1.40,.010,.262,.160),(0,1.33,.010,.285,.182),(0,1.27,.010,.296,.194)]
v,q_,h=ringsq(mr,132,11,2.15,hem);v=drape(v,q_,np.where(h<.06,1,0),body((torso,40,2.3),(armb(-1),26,2),(armb(1),26,2)),46,.05,.5,seed=31,mass=.45);v=smooth(v,q_,1)
v=smooth(v,q_,6,sm(.16,.05,h)+.6*sm(.93,1,h));cloth(m,v,q_,TEAL,mw,np.stack([0*h,v[:,1]-.05,0*h+.01],1),sm(.80,1,h),.005)
HOOD=m=M()
# hood: a sewn cloth, thrown over the head and left to settle
n=62;sg=76;V=[]
for i in range(n+1):
    t=i/n;a=t*math.pi*.93+.02
    for j in range(sg+1):
        b=(j/sg-.5)*2*2.02;p=np.array((math.sin(b)*math.sin(a)*.120,math.cos(a)*.150,math.cos(b)*math.sin(a)*.138));bk=max(0,p[2]/.138)
        p[2]+=.030*bk*bk*(1+.6*math.cos(a));p[2]-=.024*max(0,(abs(b)-1.5)/.52)*math.sin(a)
        if a>1.9:k=(a-1.9)/1.1;p[0]*=1-.22*k;p[2]*=1-.18*k
        V.append(p+(0,1.662,.004))
v=np.array(V);i,j=np.meshgrid(np.arange(n),np.arange(sg),indexing='ij');a=(i*(sg+1)+j).ravel();q_=np.stack([a,a+1,a+sg+2,a+sg+1],1);tt=np.repeat(np.linspace(0,1,n+1),sg+1);jj=np.tile(np.abs(np.linspace(-1,1,sg+1)),n+1)
skull=[(0,1.50,.012,.066,.066),(0,1.545,.004,.066,.078),(0,1.60,.0,.076,.098),(0,1.66,.004,.082,.104),(0,1.71,.006,.080,.100),(0,1.75,.008,.062,.080),(0,1.775,.008,.028,.036)]
pin=np.where(tt>.93,1.,np.where(tt<.05,.5,0));pin=np.maximum(pin,np.where(jj>.965,.75,0))
v=drape(v,q_,pin,body((skull,40,2),(torso,36,2.3)),44,.06,.35,seed=5,mass=.35);v=smooth(v,q_,1);v=smooth(v,q_,30,sm(.16,.06,tt));v=smooth(v,q_,8,sm(.90,.99,jj)*.8)
hw=lambda v:wts(len(v),('head',sm(1.50,1.57,v[:,1])),('neck',1-sm(1.50,1.57,v[:,1])))
cloth(m,v,q_,TEAL,hw,np.tile((0,1.655,.004),(len(v),1)),.55*sm(.90,1,jj),.006)
E2=np.tile
m=BODY
# ---- four different heads from one anatomy: outlines, bones and features are all measurements in FACES (0 = eye line, metres)
EY=1.657;PH=2.06# how round the head is seen from above
RIB,SHELL,ROPE=6.25,6.375,6.125# hair drawn on flat locks, on stacked shells, and on braided rope
FACES=dict(
 # young, oval, big eyes, short straight nose
 wren=dict(wid=(.985,.97,.955,.93,.90),jaw=.93,chin=(.0060,.0125),lift=.040,len=.97,fore=.0,occ=0.,brow=.0036,cheek=.0056,hollow=.0022,ex=.0312,ew=.0139,uh=.0050,lh=.0042,cant=.0010,hood=.0,
  nl=.0255,nb=.0100,nw=.0086,tip=.0088,ala=.0128,hump=0.,nlen=.96,turn=.0012,mw=.0230,uh_=.0072,ll=.0098,full=1.05,cor=.0010,my=-.0705,by=.0232,arch=.0044,bt=.0030,bang=.0006,bn=80,age=0.,fold=.10,ear=.92,out=.50,asy=.0005,hl=(.062,.066,.062,.046,.022,-.012,.006,-.030,-.066,-.075)),
 # thirties, square jaw, strong high-bridged nose, narrow eyes, wide mouth
 tamsin=dict(wid=(.97,.99,1.02,1.03,1.04),jaw=1.06,chin=(.0072,.0165),lift=.030,len=1.01,fore=.002,occ=0.,brow=.0058,cheek=.0082,hollow=.0050,ex=.0318,ew=.0136,uh=.0041,lh=.0035,cant=.0017,hood=.0006,
  nl=.0300,nb=.0095,nw=.0092,tip=.0092,ala=.0138,hump=.0042,nlen=1.04,turn=-.0010,mw=.0268,uh_=.0058,ll=.0084,full=.88,cor=.0016,my=-.0730,by=.0196,arch=.0026,bt=.0037,bang=.0016,bn=110,age=.22,fold=.35,ear=1.0,out=.55,asy=-.0010,hl=(.070,.074,.072,.050,.020,-.012,.006,-.030,-.066,-.075)),
 # forties, broad and heavy-boned, wide nose, full lips, short beard
 oduya=dict(wid=(1.0,1.02,1.045,1.06,1.10),jaw=1.13,chin=(.0085,.0185),lift=.026,len=1.03,fore=-.001,occ=0.,brow=.0088,cheek=.0072,hollow=.0010,ex=.0330,ew=.0135,uh=.0043,lh=.0037,cant=.0003,hood=.0010,
  nl=.0262,nb=.0135,nw=.0132,tip=.0128,ala=.0186,hump=.0004,nlen=1.0,turn=-.0004,mw=.0280,uh_=.0098,ll=.0122,full=1.45,cor=.0002,my=-.0735,by=.0186,arch=.0014,bt=.0044,bang=-.0004,bn=125,age=.42,fold=.55,ear=1.04,out=.62,asy=.0008,hl=(.064,.065,.056,.042,.028,-.004,.004,-.030,-.066,-.075)),
 # sixties, long and lean, hollow cheeks, hooded pale eyes, thin lips
 fenn=dict(wid=(.98,.965,.985,.93,.92),jaw=.95,chin=(.0095,.0130),lift=.034,len=1.055,fore=.001,occ=0.,brow=.0066,cheek=.0088,hollow=.0090,ex=.0306,ew=.0131,uh=.0038,lh=.0034,cant=-.0009,hood=.0026,
  nl=.0310,nb=.0084,nw=.0082,tip=.0096,ala=.0132,hump=.0026,nlen=1.10,turn=-.0026,mw=.0246,uh_=.0040,ll=.0062,full=.55,cor=-.0014,my=-.0745,by=.0190,arch=.0030,bt=.0034,bang=-.0008,bn=85,age=1.,fold=1.,ear=1.12,out=.60,asy=.0012,hl=(.080,.080,.076,.056,.026,-.010,.006,-.030,-.066,-.075)))
_y=np.array([-.175,-.14,-.118,-.105,-.080,-.055,-.030,0,.030,.055,.080,.098,.110,.117,.1195])
_w=np.array([.052,.050,.049,.0505,.0590,.0655,.0700,.0735,.0755,.0745,.0665,.0520,.0345,.0170,.001]);_f=np.array([-.036,-.036,-.046,-.0715,-.0790,-.0815,-.0830,-.0855,-.0885,-.0835,-.0690,-.0480,-.0240,-.004,.0115]);_b=np.array([.066,.064,.060,.060,.066,.076,.087,.0950,.0975,.0950,.0850,.0680,.0480,.0280,.0125])
def _pch(xs,ys,k_=17):# smooth curve through the table
    g=np.linspace(xs[0],xs[-1],600);v=np.interp(g,xs,ys)
    for _ in range(3):k=np.hanning(k_);k/=k.sum();v=np.convolve(np.pad(v,k_//2,'edge'),k,'valid')
    return lambda y:np.interp(y,g,v)
def sethead(who):
    global HW,HF_,HB,Fc;Fc=F=FACES[who];y=np.where((_y<0)&(_y>=-.12),_y*F['len'],_y)
    s=np.interp(_y,[-.14,-.118,-.080,-.055,-.030,0,.055],[1,1,F['jaw'],F['wid'][4],F['wid'][3],F['wid'][1],F['wid'][0]]);s=np.where(np.abs(_y+.030)<.001,F['wid'][2],s)
    def crown(f,z0):
        t0=f(np.array(.058));return lambda q:np.where(np.asarray(q)>.058,z0+(t0-z0)*np.clip(1-((np.asarray(q)-.058)/.0616)**2.15,1e-6,1)**.53,f(q))
    HW=_pch(y,_w*s);HF_=_pch(y,_f-np.where((_y>.02)&(_y<.09),F['fore'],0));HB=_pch(y,_b);HW,HF_,HB=crown(HW,0.),crown(HF_,.0115),crown(HB,.0115)
def gz(t):return np.exp(-t*t)
def mouthline(x):F=Fc;u=np.clip(np.abs(x)/F['mw'],0,1.25);return F['my']*F['len']+F['cor']*u**2-.0009*gz(x/.0045)+.0006*gz((np.abs(x)-.0075)/.004)+F['asy']*.5*x/F['mw']
def lipshape(x):
    F=Fc;u=np.clip(np.abs(x)/F['mw'],0,1);t=(1-u*u);top=F['uh_']*t**.75*(1-.20*gz(x/.0038)+.10*gz((np.abs(x)-.0062)/.0045));bot=F['ll']*t**.62;return u,t,top,bot
def feat(x,y):
    """forward relief of the face at (x,y)"""
    F=Fc;x=np.asarray(x,float);y=np.asarray(y,float);x=x-F['asy']*sm(.0,-.045,y);ax=np.abs(x);yl=np.where(y<0,y/F['len'],y);yn=np.where(y<0,yl/F['nlen'],y);g=lambda cx,cy,sx,sy:np.exp(-((ax-cx)/sx)**2-((yl-cy)/sy)**2);gn=lambda cx,cy,sx,sy:np.exp(-((ax-cx)/sx)**2-((yn-cy)/sy)**2)
    # nose: bridge, tip, wings, nostrils
    tl=F['nl'];nw=np.interp(yn,[-.056,-.045,-.030,-.012,.004,.020],[F['tip']*1.0,F['tip'],F['nw'],F['nb'],F['nb']*1.08,.016]);pr=sum(np.interp(yn+o_,[-.0590,-.0535,-.0490,-.0445,-.0400,-.030,-.018,-.006,.006,.018,.032],[0,.0045,tl*.62,tl*.93,tl,tl*.80,tl*.60+F['hump']*.5,tl*.40+F['hump'],tl*.24+F['hump']*.5,.0035,0]) for o_ in(-.0034,-.0017,0,.0017,.0034))/5;pr=pr+F['turn']*gz((yn+.047)/.005)
    d=np.exp(-(ax/nw)**2.05)*pr;sk=.34*np.maximum(pr,0)*np.exp(-(ax/(nw*2.0))**2);d=d+sk*np.exp(-(d/(sk+.0012))**2)*.8# the sides run out softly into the cheek
    d=np.maximum(d,0)+.0118*gz((ax-F['ala']*.86)/(.0047+.10*F['ala']*.3))*gz((yn+.0462)/.0068)-.0022*gz((ax-F['ala']*1.26)/.0022)*gz((yn+.0450)/.0075)-.0060*gn(F['ala']*.52,-.0530,F['ala']*.23,.0021)
    # bone and flesh
    d=d+F['brow']*g(.026,.0178,.020,.0068)+.35*F['brow']*g(.0,.017,.012,.007)+.0025*g(.046,.012,.009,.010)-.0128*g(F['ex']-.0004,-.001,.0152,.0108)-.0045*g(.0145,-.001,.0065,.0095)+F['cheek']*g(.043,-.024,.016,.0125)-F['hollow']*g(.046,-.056,.014,.017)+.0025*g(0,.052,.040,.018)
    d=d+.0058*g(0,-.069,.026,.017)+F['chin'][0]*g(0,-.1005,F['chin'][1],.0105)-.0034*g(0,-.0855,.015,.0045)+F['fold']*.0022*g(.031,-.052,.010,.012)
    # lips
    ym=mouthline(x);u,t,top,bot=lipshape(x);q=y-ym;fl=F['full'];k=sm(0,.35,t)
    d=d+k*(.0040*fl*gz((q-top*.42)/(top*.55+.0014))+.0050*fl*gz((q+bot*.50)/(bot*.52+.0014)))*sm(1.02,.80,u)-.0036*gz(q/.0011)*sm(1.06,.82,ax/F['mw'])-.0011*gz((ax-F['mw']-.0012)/.0032)*gz((q)/.0034)+.0007*gz((q-top-.0004)/.0010)*k
    ph=sm(-.0600,-.0565,yl)*0+gz((yl+.0605)/.0052);d=d+ph*(-.0013*gz(ax/.0026)+.0008*gz((ax-.0052)/.0020))
    # age: folds, bags, lines
    fx=np.interp(yl,[-.082,-.074,-.062,-.050,-.043],[F['mw']+.0052,F['mw']+.0058,.0245,.0180,.0150]);d=d-F['fold']*.0024*gz((ax-fx)/.0022)*sm(-.084,-.074,yl)*sm(-.040,-.049,yl)
    a=F['age']
    if a:
        d=d-a*.0016*gz((yl+.0165+.25*np.maximum(0,ax-.030)-.0025*gz((ax-F['ex'])/.012)*-1)/.0016)*sm(.014,.020,ax)*sm(.047,.040,ax)+a*.0016*gz((yl+.0125)/.0032)*sm(.016,.022,ax)*sm(.045,.038,ax)
        for i,y0 in enumerate((.036,.0455,.0555)):d=d-a*.00085*gz((y-y0-.002*np.sin(x*70+i*2)-.0015*gz(ax/.01))/.0011)*sm(.048,.030,ax+.004*np.sin(i*3+x*30))
        d=d-a*.0012*gz((ax-.0048-.05*(y-.014))/.0011)*sm(.006,.011,y)*sm(.030,.022,y)
        for i in range(3):d=d-a*.0008*gz((y-(-.001+(i-1)*(ax-.044)*.50))/.0009)*sm(.0465,.049,ax)*sm(.060,.055,ax)
        d=d+a*.0030*g(.034,-.084,.009,.009)-a*.0016*gz((ax-F['mw']-.004-.12*(-yl-.076))/.0018)*sm(-.074,-.079,yl)*sm(-.098,-.090,yl)
    return d
def jawup(a,y):# the jaw climbs from chin to ear, so further round the head the neck starts higher
    a=np.abs(a);r=Fc['lift']*sm(.30,1.65,a)+.012*sm(1.6,2.8,a);return y-r*sm(-.030,-.082,y)*sm(-.172,-.135,y)
def headp(a,y,o=0.):
    """a = 0 front .. pi back, signed by side"""
    a=np.asarray(a,float);s,c=np.sin(a),np.cos(a);e=2/PH;Y=jawup(a,y);X=np.sign(s)*np.abs(s)**e;Z=np.abs(c)**e;x=(HW(Y)+o)*X;z=np.where(c>0,HF_(Y)-o,HB(Y)+o)*Z
    fr=sm(.15,.62,c);return np.stack([x,y+EY+0*x,z-feat(x,y)*fr],-1)
def headz(x,y):# front surface depth
    X=np.clip(np.abs(x)/HW(y),0,.999);c=(1-X**PH)**(1/PH);return HF_(y)*c-feat(x,y)*sm(.15,.62,c)
def hline(a):return np.interp(np.abs(a),[0,.35,.75,1.02,1.22,1.42,1.62,1.95,2.3,3.15],Fc['hl'])
def hx_(o,v,tn,moss=0):return None
def beard(a,x,y):
    ym=mouthline(x);u,t,top,bot=lipshape(x);ch=sm(-.0,.006,np.interp(np.abs(a),[0,.18,.32,.55,.85,1.15,1.45],[-.0865,-.0850,-.0680,-.0665,-.052,-.030,-.004])*Fc['len']-y)*sm(1.50,1.28,np.abs(a)+.025*np.sin(y*410+np.sin(y*170)*2))*sm(-.136,-.120,jawup(a,y));mu=sm(.0,.0022,y-ym-top-.0010)*sm(-.0560,-.0600,y/Fc['len']+.42*np.maximum(0,np.abs(x)-.011))*sm(.044,.034,np.abs(x))*sm(.0008,.0026,np.abs(x));return np.maximum(ch,mu)*np.maximum(sm(-.0004,.002,np.maximum(y-ym-top,ym-bot-y)),sm(.97,1.06,np.abs(x)/Fc['mw']))
def buildhead(o,who):
    F=Fc;hd=lambda n:wts(n,('head',1));g=np.random.default_rng(sum(map(ord,who)))
    ys=np.concatenate([np.linspace(-.17,-.122,14)[:-1],np.linspace(-.122,-.088,24)[:-1],np.linspace(-.088,-.040,84)[:-1],np.linspace(-.040,.064,82)[:-1],np.linspace(.064,.1195,26)]);nr=len(ys);ns=210
    A=np.arange(ns)/ns*math.tau;A=np.where(A>math.pi,A-math.tau,A);A=A-.46*np.sin(A)*(np.cos(A)*.5+.5);YY,AA=np.meshgrid(ys,A,indexing='ij');v=headp(AA,YY).reshape(-1,3);i,j=np.meshgrid(np.arange(nr-1),np.arange(ns),indexing='ij');a=(i*ns+j).ravel();b=(i*ns+(j+1)%ns).ravel();q_=np.stack([a,b,b+ns,a+ns],1);y=YY.ravel();sx=v[:,0];x=np.abs(sx);al=AA.ravel();front=v[:,2]<-.03
    hr=sm(-.006,.007,y-hline(al)+.0025*fbm(v*(160,60,160),3,2))*(sm(-.074,-.064,y)+.0)
    side=np.sign(sx);yb=lambda x:F['by']+F['arch']*np.sin(np.clip((x-.012)/.036,0,1)*2.35)-(.0050+F['arch']*.35)*sm(.034,.052,x)-F['bang']*sm(.020,.010,x)*1.6;bw=np.interp(x,[.010,.015,.030,.052],[.85,1.,.85,.25])*F['bt'];br=sm(1.25,.45,np.abs(y-yb(x)-.0006*side*(F['asy']>0))/bw)*sm(.0095,.0145,x)*sm(.053,.045,x)*front*.62
    bd=beard(al,sx,y)*.80 if who=='oduya' else 0*y
    ym=mouthline(sx-F['asy']);u,t,top,bot=lipshape(sx-F['asy']);lip=np.where(y>ym,sm(top+.0006,top-.0008,y-ym),sm(bot+.0009,bot-.0012,ym-y))*sm(1.0,.93,np.abs(sx-F['asy'])/F['mw'])*front*.5
    yn=y/F['len']/F['nlen'];nos=gz((np.abs(sx-F['asy'])-F['ala']*.52)/(F['ala']*.23))*gz((yn+.0532)/.0019)*front;crv=gz((y-ym)/.0007)*sm(1.02,.9,np.abs(sx-F['asy'])/F['mw'])*front*.75;mo=np.maximum(np.maximum(lip,np.where(nos>.45,.55+.45*nos,0)),np.where(crv>.55,crv,0))
    o.skin=(o.n,o.n+len(v));o.add(v,out(v,qtri(q_),v-(0,EY,0)),mo,_FACE-(_FACE-HAIR)*np.maximum(np.maximum(hr,br),bd),SKIN,wts(len(v),('head',sm(-.150,-.105,y)),('neck',1-sm(-.150,-.105,y))))
    def hairs(P0,D,L,r,sink=.0004,tint=None):
        r=r*.62
        for p,d,l in zip(P0,D,L):n0=o.n;tube(o,[p,p+d[0]*l*.5,p+d[1]*l],[r,r*.8,r*.2],3,SKIN,0,HAIR-.10*g.uniform()if tint is None else tint,0);o.w[-1]=hd(o.n-n0)
    for s in(-1,1):# brow hairs lie outward and a little up, then down past the arch
        n=F['bn']*2;x=g.uniform(.0105,.050,n);yy=yb(x)+g.normal(size=n)*np.interp(x,[.010,.015,.030,.052],[.85,1.,.85,.25])*F['bt']*.50+.0006*s*(F['asy']>0);P=np.stack([s*x,yy+EY,headz(s*x,yy)-.0001],-1);up=np.interp(x,[.010,.020,.036,.052],[1.5,.7,.05,-.5]);d=nz(np.stack([s*np.ones(n),up+g.normal(size=n)*.15,-.38+0*x],-1));d2=nz(np.stack([s*np.ones(n),up*.7-.05,-.02+(x-.02)*9],-1));hairs(P,np.stack([d,d2],1),g.uniform(.0045,.0082,n)*(1+.35*F['age']),.00026+.00003*F['bn']/100)
    if who=='oduya':# close beard, hair by hair
        n=1500;aa=g.uniform(-1.5,1.5,n);yy=g.uniform(-.128,-.0,n);p=headp(aa,yy);k=beard(aa,p[:,0],yy)>g.uniform(.25,.9,n);aa,yy,p=aa[k],yy[k],p[k];nn=nz(p-(0,EY-.05,.0));nn=nz(np.stack([nn[:,0],0*aa-.15,nn[:,2]],-1));dn=np.stack([0*aa+g.normal(size=len(aa))*.25,-1+0*aa,0*aa+g.normal(size=len(aa))*.2],-1);hairs(p-nn*.0003,np.stack([nz(nn*.8+dn*.6),nz(nn*.55+dn)],1),g.uniform(.0040,.0078,len(aa)),.00016)
        p=[(-.0445,y_)for y_ in np.linspace(.030,.006,14)]# an old burn-scar through the brow
        P=np.array([(x_+.0011*math.sin(i*1.1)+.004*(i/13),y_+EY,headz(np.array([x_+.004*(i/13)]),np.array([y_]))[0]-.0002)for i,(x_,y_)in enumerate(p)]);n0=o.n;tube(o,P,np.r_[.0002,np.full(12,.0010),.0002],7,SKIN,.30,_FACE,.05);o.w[-1]=hd(o.n-n0)
    ex,r=F['ex'],.0121
    for s in(-1,1):
        ec=np.array((s*ex,EY-.0005,headz(np.array([ex]),np.array([-.0005]))[0]+.0041));g_=36
        P_,B_=np.meshgrid(np.linspace(-1.25,1.25,g_+1),np.linspace(-1.1,1.1,g_+1),indexing='ij');d=np.stack([np.sin(P_)*np.cos(B_),np.sin(B_),-np.cos(P_)*np.cos(B_)],-1).reshape(-1,3);an=np.arccos(np.clip(d@nz(np.array((-s*.030,-.02,-1.))),-1,1));tn=np.where(an<.20,.0,np.where(an<.50,.12,.25));v=ec+d*r*(1+.045*np.exp(-(an/.42)**4))[:,None];o.add(v,out(v,grid(g_,g_),d),0,tn,SKIN,hd(len(v)))
        # lids: a ring of skin from the almond opening out into the socket
        W_,uh,lh=F['ew'],F['uh'],F['lh'];cn=lambda c:F['cant']*np.where(c*s>0,1,-1)*np.abs(c)**2
        nt,nv=80,20;T_,V_=np.meshgrid(np.linspace(0,math.tau,nt+1),np.linspace(0,1,nv+1),indexing='ij');cx,sy=np.cos(T_)*s,np.sin(T_);sk=1+.10*cx*s*-1
        ax_=W_*cx;ay=np.where(sy>0,uh*np.abs(sy)**.85*sk,-lh*np.abs(sy)**.9*(2-sk))+cn(cx)-F['hood']*.35*sm(.2,.9,cx*s)*(sy>0)*np.abs(sy);ox,oy=.0235*cx,.0165*sy+.001;X_=ax_+(ox-ax_)*V_;Y_=ay+(oy-ay)*V_;R2=np.clip(1-(X_/(r+.0016))**2-(Y_/(r+.0016))**2,.02,1);zs=ec[2]-np.sqrt(R2)*(r+.0016);zh=headz(ec[0]+X_,ec[1]-EY+Y_)-.0002*sm(1.,.8,V_);k_=.0016;zs=zs+(zh-k_*np.log1p(np.exp(np.clip((zh-zs)/k_,-40,40)))-zs)*sm(.10,.50,V_);t=sm(.12,.95,V_);Z_=zs+(zh-zs)*t
        cr=.40-.10*(F['hood']>.002);Z_=Z_-.0009*np.exp(-(V_/.09)**2)+.0010*np.exp(-((V_-cr)/.05)**2)*sm(.1,.6,sy)-(.0010+F['hood'])*np.exp(-((V_-cr-.20)/.12)**2)*sm(.05,.6,sy)-(.0006+.0010*F['age'])*np.exp(-((V_-.55)/.12)**2)*sm(-.1,-.7,sy)
        v=np.stack([ec[0]+X_,ec[1]+Y_,Z_],-1).reshape(-1,3);vv,ss=V_.ravel(),sy.ravel();tt=np.where((vv<.06)&(ss>-.05),HAIR+.22,_FACE-.05*np.exp(-(vv/.12)**2));ey_=X_*0+ec[1]-EY+Y_;hx=(headz(ec[0]+X_+4e-4,ey_)-headz(ec[0]+X_-4e-4,ey_))/8e-4;hy=(headz(ec[0]+X_,ey_+4e-4)-headz(ec[0]+X_,ey_-4e-4))/8e-4;o.fix=getattr(o,'fix',[])+[(o.n,nz(np.stack([hx,hy,-1+0*hx],-1).reshape(-1,3)),sm(.55,.95,vv))];o.melt=getattr(o,'melt',[])+[(o.n,sm(.45,.9,vv),o.skin)]
        o.add(v,out(v,grid(nt,nv),np.tile((0,0,-1.),(len(v),1))),.22*(vv<.055)*(ss<=-.05),tt,SKIN,hd(len(v)))
        # wet rim along the lower lid and the pink corner by the nose
        q=np.linspace(math.pi+.1,math.tau-.1,24);px=W_*np.cos(q)*s;py=-lh*np.abs(np.sin(q))**.9+cn(np.cos(q)*s)+.0002;pz=ec[2]-np.sqrt(np.clip(1-(px/(r+.0006))**2-(py/(r+.0006))**2,.02,1))*(r+.0006);n0=o.n;tube(o,np.stack([ec[0]+px,ec[1]+py,pz],-1),.00042,6,SKIN,.4,_FACE,0);o.w[-1]=hd(o.n-n0)
        ic=np.array((ec[0]-s*(W_-.0024),ec[1]-F['cant']*.8,0.));ic[2]=ec[2]-math.sqrt(max(.04,1-((W_-.0024)/.0133)**2))*.0133+.0010;n0=o.n;lathe(o,[(.0001,-.0012),(.0013,-.0006),(.0015,.0003),(.0009,.0010),(.0001,.0013)],10,ic,rough=0,mat=SKIN);o.c[-1][:,1]=.42;o.c[-1][:,2]=_FACE;o.w[-1]=hd(o.n-n0)
        for up,n,Lm in((1,64,.0068),(0,34,.0034)):# lashes
            for k in range(n):
                a_=.42+(math.pi-.84)*(k+g.uniform(-.3,.3))/(n-1);c_=math.cos(a_)*s;px=W_*c_;py=(uh*math.sin(max(a_,.02))**.85 if up else -lh*abs(math.sin(a_))**.9)+float(cn(np.array(c_)));zz=ec[2]-math.sqrt(max(.02,1-(px/.0137)**2-(py/.0137)**2))*.0137-.0004;p0=np.array((ec[0]+px,ec[1]+py,zz));L=Lm*g.uniform(.7,1.1)*(1-.3*F['age'])*(1.12 if who=='wren' else 1.);yv=1 if up else -.8;n0=o.n;tube(o,[p0,p0+(c_*L*.28,yv*L*.08,-L*.60),p0+(c_*L*.50,yv*L*.52,-L*.86)],[.00022,.00018,.00005],3,SKIN,0,HAIR,0);o.w[-1]=hd(o.n-n0)
        # ear: one sculpted shell with rolled rim, inner fold, bowl, tragus and lobe, and a back that joins the head
        es,eo=F['ear'],F['out'];yw=-.015;zc=.0155;hx0=HW(jawup(np.array(1.45),np.array(yw)))*.985;nt_,nr_=64,26;TH,RO=np.meshgrid(np.linspace(0,math.tau,nt_+1),np.linspace(0,1,nr_+1),indexing='ij')
        def earp(TH,RO):
            sn,cs=np.sin(TH),np.cos(TH);wd=.0178*(1-.34*sm(-.1,-1.,sn)+.08*sm(.2,.9,sn));c=wd*cs*RO;b=.0312*sn*RO;lobe=sm(-.45,-.8,sn*RO);bk=sm(-.75,.35,cs);u=(c/.0178+1)/2
            a=.0005+.0225*eo*u**1.25;rim=(1-lobe)*np.maximum(sm(-.9,-.3,cs),sm(.1,.5,sn));a=a+rim*(.0036*gz((RO-.87)/.085)-.0030*gz((RO-.70)/.08));a=a+(1-lobe)*.0036*gz((RO-.52-.05*sn)/.10)*bk*sm(-.75,-.3,sn*1.0+.25)
            a=a-.0072*gz((c+.0030)/.0062)*gz((b+.0035)/.0088)+.0042*gz((c+.0118)/.0030)*gz((b+.0040)/.0048)+.0016*lobe*gz((RO-.72)/.22)-.0032*sm(.92,1,RO);return a,b,c
        def eput(a,b,c):y=b*es;return np.stack([s*(hx0+a),EY+yw+y,zc+c*es+.20*y],-1).reshape(-1,3)
        a,b,c=earp(TH,RO);v=eput(a,b,c);cc=np.tile((s*.02,EY+yw,zc),(len(v),1));o.add(v,out(v,grid(nt_,nr_),np.tile((s*1.,0,-.25),(len(v),1))),0,_FACE-.05*(gz((c+.003)/.006)*gz((b+.0035)/.009)).ravel(),SKIN,hd(len(v)))
        K=np.linspace(0,1,9);TK,KK=np.meshgrid(TH[:,0],K,indexing='ij');a,b,c=earp(TK,1+0*KK);a=a+(-.004-a)*KK**1.4;sh=1-.42*KK;v=eput(a,b*sh,(c+.0178)*sh-.0178+.002*KK);o.add(v,out(v,grid(nt_,8),v-np.array((s*hx0,EY+yw,zc-.006))),0,_FACE,SKIN,hd(len(v)))
def neckwrap(o,seed=9,back=None):# scarf pulled down: three loose turns round the neck
    n,sg=60,170;g=np.linspace(0,1,n+1);AS=np.arange(sg)*math.tau/sg;pr=spline([(.000,-.158),(.001,-.137),(.006,-.124),(.015,-.121),(.0225,-.128),(.0255,-.142),(.0235,-.158),(.016,-.172),(.006,-.180)],n+1);H,A=np.meshgrid(np.arange(n+1),AS,indexing='ij');R,Y=pr[H,0],pr[H,1];h=H/n;f=.5+.5*np.cos(A)
    R=R*(1.32+.50*f**2)*(1 if back is None else back+(1-back)*sm(.05,.6,f))+.002;Y=Y-.013*f**3*sm(0,.2,h)+.012*(1-f)*sm(0,.2,h);P=np.stack([np.sin(A)*(.053+R),Y+EY,.013-np.cos(A)*(.052+R)],-1);d=np.stack([np.sin(A),.9*sm(.62,.2,h),-np.cos(A)],-1);w=fbm(np.stack([np.sin(A)*1.6,h*2.2,np.cos(A)*1.6],-1).reshape(-1,3)+seed,seed,2).reshape(A.shape);ph=h*3.1+.42*np.sin(A+.6)+.18*np.sin(2*A+seed)+w*1.1;fo=np.abs(np.sin(ph*math.pi))**.62-.55;P=P+d*(((.0062*fo+.0013*np.sin(ph*15+A*4)+.0010*np.sin(ph*31-A*7))*sm(.02,.16,h)*sm(1,.9,h))[...,None])
    v=P.reshape(-1,3);i,j=np.meshgrid(np.arange(n),np.arange(sg),indexing='ij');a=(i*sg+j).ravel();b=(i*sg+(j+1)%sg).ravel();q=np.stack([a,b,b+sg,a+sg],1);c=np.stack([np.sin(A)*.060,Y*0+EY-.150,.013-np.cos(A)*.058],-1).reshape(-1,3);w_=lambda v:wts(len(v),('neck',.75),('chest',.25));cloth(o,v,q,OCHRE,w_,c)
# pack: rolled blanket, frame and the ember lantern
def onchest(n0,b='pack'):m.w[-1]=wts(m.n-n0,(b,1))
box((0,1.235,.165),(.21,.25,.085),LEATHER,.38,'pack',None,.03,6,.010);box((0,1.31,.172),(.222,.12,.10),LEATHER,.55,'pack',None,.03,5,.006)
n0=m.n;q=[(x,1.082+.006*math.sin(x*30),.178)for x in np.linspace(-.17,.17,30)];rr=np.full(30,.052)+.004*np.sin(np.linspace(0,18,30));rr[[0,-1]]=.0004;rr[[1,-2]]=.040;rr[[2,-3]]=.050;tube(m,q,rr,30,CLOTH,0,WOOL,.10,4);onchest(n0)
for sx in(-1,1):n0=m.n;u=np.linspace(0,1,70);R=.007+.036*u;tube(m,np.stack([sx*(.1655-.006*u),1.082+R*np.sin(u*20),.178+R*np.cos(u*20)],1),.0042,6,CLOTH,0,WOOL,.05);onchest(n0)
for x in(-.08,.08):
    n0=m.n;A=np.linspace(0,math.tau,24);tube(m,[(x,1.082+math.sin(a)*.057,.178+math.cos(a)*.057)for a in A],.008,8,LEATHER,0,.7,.02);onchest(n0);box((x,1.27,.224),(.022,.17,.008),LEATHER,.75,'pack',r=.003);box((x,1.225,.231),(.03,.026,.008),BRONZE,.5,'pack',r=.003)
LN=np.array((.135,1.425,.262))# lantern sits high on the pack
n0=m.n;lathe(m,[(.036,-.062),(.040,-.058),(.040,-.050),(.030,-.046)],28,LN,rough=0,mat=BRONZE);onchest(n0,'lamp');n0=m.n;lathe(m,[(.034,.046),(.042,.050),(.040,.058),(.026,.074),(.010,.082),(.008,.094)],28,LN,rough=0,mat=BRONZE);onchest(n0,'lamp')
for i in range(6):a=i*math.tau/6;n0=m.n;tube(m,[LN+(math.cos(a)*.036,-.05,math.sin(a)*.036),LN+(math.cos(a)*.040,0,math.sin(a)*.040),LN+(math.cos(a)*.036,.048,math.sin(a)*.036)],.0035,6,BRONZE,0,.5,0);onchest(n0,'lamp')
n0=m.n;lathe(m,[(.012,-.04),(.024,-.024),(.027,-.002),(.022,.018),(.012,.034),(.003,.044)],20,LN,rough=.003,mat=GLOW);onchest(n0,'lamp')
n0=m.n;tube(m,spline([(.10,1.20,.205),(.10,1.36,.20),(.104,1.52,.205),(.115,1.578,.225),(.135,1.572,.258),(.137,1.545,.264)],30),.0062,8,BRONZE,0,.5,0);onchest(n0)
n0=m.n;A=np.linspace(0,math.tau,18);tube(m,[(.135+math.cos(a)*.016,1.525+math.sin(a)*.016,.262)for a in A],.0025,6,BRONZE,0,.5,0);onchest(n0,'lamp')
# boot laces, cuffs and stitching
for BT,leg,x,k in BTS:
    ys=np.linspace(.135,.345,9)
    for i in range(8):
        for sg_ in(-1,1):a=np.linspace(-.30,.30,7)*sg_;tb(BT(a,np.linspace(ys[i],ys[i+1],7),.0035),.0021,6,CLOTH,.88,leg)
    for sg_ in(-1,1):
        c=BT(np.full(20,.40*sg_),np.linspace(.125,.352,20));nn=nz((c-(x,0,.018))*(1,0,1));band((c,nn),.0085,.003,leg,.45);stitch(c+nn*.0036+nz(np.cross((0,1.,0),nn))*.0055,leg,.0075,.0009)
        for y in ys:p=BT(np.array([.33*sg_]),np.array([y]),.0045)[0];lathe(m,[(.0012,-.0008),(.0034,-.0006),(.0036,.0006),(.0016,.0014)],10,p,mt=rot('x',-math.pi/2)@rot('z',0),rough=0,mat=BRONZE);m.w[-1]=leg(m.v[-1])
    a=np.linspace(-math.pi,math.pi,50)
    c=BT(a,np.full(50,.128),.001);band((c,nz((c-(x,0,.02))*(1,0,1))),.0105,.0032,leg,.55);buckle(BT(np.array([1.45 if x>0 else -1.45]),np.array([.128]),.006)[0],.010,.0135,(1 if x>0 else -1,0,0),leg);stitch(BT(a,np.full(50,.366),.0035),leg)
def straps(o,over):# pack straps that lie on the clothes
    V_=np.concatenate(over.v);F_=np.concatenate(over.f);bv=np.concatenate(BODY.v);bw=np.concatenate(BODY.w);bi=bw[np.arange(len(bw)),bw[:,4:].argmax(1)];bf=np.concatenate(BODY.f);ok=np.isin(bi,[B.index(b)for b in('hips','spine','chest')]);bf=bf[ok[bf].all(1)]
    if over is BODY:V_,F_=bv,bf
    else:F_=np.concatenate([F_,bf+len(V_)]);V_=np.concatenate([V_,bv])
    T_=BVHTree.FromPolygons(V_.tolist(),F_.tolist());w=lambda v:wts(len(v),('chest',1-.12*sm(1.38,1.45,v[:,1])),('spine',0))
    for s in(-1,1):
        P_=spline([(s*.080,1.33,.17),(s*.088,1.43,.14),(s*.094,1.49,.05),(s*.098,1.48,-.03),(s*.104,1.40,-.14),(s*.112,1.28,-.16),(s*.150,1.18,-.10),(s*.168,1.15,.0),(s*.120,1.14,.12)],64);c0=np.stack([P_[:,0]*.45,np.minimum(P_[:,1],1.40),.01+0*P_[:,2]],1);C_=[];N_=[]
        for p,q in zip(P_,c0):
            d=nz(p-q);best=None;o_=q+d*.60
            h=T_.ray_cast(o_.tolist(),(-d).tolist(),.6);C_.append(np.array(h[0])if h[0]is not None else p);N_.append(d)
        C_=np.array(C_);H_=C_.copy()
        for _ in range(10):C_[1:-1]=C_[1:-1]*.5+(C_[:-2]+C_[2:])*.25
        N_=np.array(N_);C_+=N_*(.0065+np.maximum(0,((H_-C_)*N_).sum(1)))[:,None];cc,nn,sd=band((C_,N_),.0165,.0042,w,.58,o);[stitch(cc+nn*.0050+sd*k_,w,.0085,.0010,o=o)for k_ in(-.0108,.0108)];buckle(cc[33]+nn[33]*.006,.0125,.019,nn[33],w,o)
# ---- headwear for the other runners
def strand(o,p,r,w,tint=HAIR,seg=6):n0=o.n;tube(o,p,r,seg,SKIN,0,tint,.25,seed=o.n%97);o.w[-1]=w(np.concatenate(o.v)[n0:])
def hairw(v):h=sm(1.50,1.60,v[:,1]);return wts(len(v),('head',h),('chest',1-h))
def onskull(d,o=0.):# where a direction from the middle of the head meets the scalp
    d=nz(np.asarray(d,float));lo,hi=np.zeros(len(d)),np.full(len(d),.2)
    for _ in range(26):
        t=(lo+hi)/2;p=d*t[:,None]+(0,.030,.004);w=HW(np.clip(p[:,1],-.17,.1194))+1e-6;zz=np.where(p[:,2]<0,-HF_(np.clip(p[:,1],-.17,.1194)),HB(np.clip(p[:,1],-.17,.1194)))+1e-6;ins=((np.abs(p[:,0])/w)**PH+(np.abs(p[:,2])/zz)**PH<1)&(p[:,1]<.1194);lo=np.where(ins,t,lo);hi=np.where(ins,hi,t)
    return d*(lo+o)[:,None]+(0,.030+EY,.004)
def lock(o,q,wd,w,outn,bow=.45):
    """a flat lock of hair; across and along are kept for the strands drawn on it"""
    q=np.asarray(q,float);n=len(q);t=nz(np.gradient(q,axis=0));N=nz(outn-t*(outn*t).sum(1)[:,None]);sd=np.cross(t,N);u=np.array((-1.,-.5,.5,1.));wd=np.broadcast_to(wd,(n,))
    v=(q[:,None]+sd[:,None]*(u[None,:]*wd[:,None])[...,None]-N[:,None]*(.18*u[None,:]**2*wd[:,None])[...,None]).reshape(-1,3);nn=nz(N[:,None]+sd[:,None]*u[None,:,None]*bow).reshape(-1,3);n0=o.n;f=out(v,grid(n-1,3),np.repeat(N,4,0))
    o.fix=getattr(o,'fix',[])+[(n0,nn,1.)];o.add(v,f,np.tile((u+1)/2,n),np.repeat(np.linspace(0,1,n),4),RIB,w(v))
def swept(o,n,knot,seed=2,lift=.007,r=.0016,part=0.,loose=0.,wave=1.):
    """combed hair: every lock starts on the hairline and follows the scalp to the knot"""
    g=np.random.default_rng(seed);c0=np.array((0,.030+EY,.004));kd=nz(np.array(knot)-c0)
    for i in range(n):
        lay=i%4;rt=i%5<2;a=(-1+2*g.uniform())*(1.7 if rt else 2.3);y=hline(a)+(g.uniform(-.0015,.012) if rt else g.uniform(.0,.078));y=min(y,.112);s0=headp(np.array([a]),np.array([y]))[0]-(0,.030+EY,.004);u=np.linspace(0,1,15)[:,None];d=nz(s0)*(1-u)+kd*u+np.array((0,.34,.0))*np.sin(u*math.pi)*(.5+.5*math.cos(a))*(abs(a)<1.7)+np.array((math.copysign(.22,a),0,0))*np.sin(u*math.pi)*sm(.3,1.,abs(a))
        ph=g.uniform(0,6.3);d=d+np.array((1,.4,0))*(np.sin(u*(7+3*g.uniform())+ph)*.018*wave*np.sin(u*math.pi))
        L=lift*(.22+.78*np.sin(np.clip(u[:,0]*1.25,0,1)*math.pi*.55))*(1+.16*lay)+g.normal()*.0007;L[0]=.0003;L[1]=max(L[1]*.6,.0014)
        p=onskull(d,L);p[-1]=np.array(knot)+g.normal(size=3)*.006;p[-2]=p[-3]*.4+p[-1]*.6;q=spline(p,16);wd=(.0036+.0034*g.uniform())*np.interp(np.linspace(0,1,16),[0,.1,.7,1],[.55,1,.9,.45]);lock(o,q,wd,hairw,nz(q-c0))
    for i in range(int(loose)):# strays that catch the light
        a=g.uniform(-1.6,1.6);b=a+g.normal()*.10+math.copysign(.05,a);l=g.uniform(.5,1.25);h=hline(a)-g.uniform(0,.004);P=[headp(np.array([a+(b-a)*u]),np.array([h+.030*l*u]),.0002+.0045*l*u*u)[0]for u in(0,.33,.66,1.)];strand(o,spline(P,9),np.r_[np.full(6,.00020),.00016,.00011,.00005],hairw,HAIR,3)
FC=np.array((0,1.655,0.))
def fuzz(o,n,hgt,A,Y,dens,w):
    """very short hair: stacked shells, thinned to separate hairs by the shader. A, Y = grid over the head, dens = 0..1"""
    V=headp(A,Y);ra=nz(V-FC);nu,nv=A.shape
    for i in range(n):
        h=(i+1)/n;v=(V+ra*(hgt*h)).reshape(-1,3);f=grid(nu-1,nv-1);D=dens.ravel();f=f[(D[f]>.02).any(1)];f=out(v,f,v-FC);nn=ra.reshape(-1,3);o.fix=getattr(o,'fix',[])+[(o.n,nn,.8)];o.add(v,f,D,h,SHELL,w(v))
def roll(o,tint,y=1.475,r=.030):# hood pushed back, or a wool collar
    n0=o.n;A=np.linspace(-.06,math.tau+.10,64);tube(o,[(math.sin(a)*.105,y+.030*math.cos(a)-.012*(math.cos(a)<-.5),.012+math.cos(a)*.098)for a in A],r*(1+.35*np.cos(A))+.004*np.sin(A*9),16,CLOTH,0,tint,.25);v=np.concatenate(o.v)[n0:];o.w[-1]=mw(v)
def withhead(o,who):sethead(who);buildhead(o,who);neckwrap(o,3+len(who),.30 if who=='wren' else None);return o
h1=withhead(M().join(MANT),'tamsin');roll(h1,TEAL,1.485,.036);swept(h1,1150,(0,1.612,.122),lift=.0095,loose=150)
for j in range(3):# braid falls beside the pack
    t=np.linspace(0,1,44);c=spline([(0,1.60,.125),(-.045,1.55,.15),(-.115,1.46,.165),(-.150,1.33,.170),(-.152,1.20,.168),(-.150,1.12,.166)],44);ph=t*21+j*math.tau/3;n1=h1.n;strand(h1,c+np.stack([.014*np.cos(ph),0*ph,.010*np.sin(2*ph)],1)*(1-.45*t)[:,None],.0145*(1-.5*t),hairw,HAIR,10);h1.c[-1][:,1]=np.tile(np.linspace(0,1,11),44);h1.c[-1][:,2]=np.repeat(t,11);h1.c[-1][:,3]=ROPE
n0=h1.n;tube(h1,[(-.151,1.135-.012*i,.167)for i in range(4)],.017,12,LEATHER,0,.7,.05);h1.w[-1]=wts(h1.n-n0,('chest',1))
h2=withhead(M(),'oduya');roll(h2,WOOL,1.468,.044)
for s_ in(-1,1):# layered leather shoulder guards
    for i in range(3):
        U,W=np.meshgrid(np.linspace(-1.5,1.5,22),np.linspace(0,1,8),indexing='ij');r=.092-.006*i;y0=1.468-.040*i;x0=.185+.018*i;v=np.stack([s_*(x0-.03+np.sin(.25+W*1.15)*r*np.cos(U*.55)),y0+np.cos(.25+W*1.15)*r*.8-.03,.012+np.sin(U)*r*(.75+.2*W)],-1).reshape(-1,3);f=out(v,grid(21,7),v-(s_*.15,1.40,.012));k='uaL'if s_<0 else'uaR'
        for q,g_,in((v,f),(v-nz(v-(s_*.15,1.40,.012))*.005,f[:,::-1])):h2.add(q,g_,0,.25+.12*i,LEATHER,wts(len(v),(k,.62),('chest',.38)))
A_,Y_=np.meshgrid(np.linspace(-math.pi,math.pi,130),np.linspace(-.075,.1193,64),indexing='ij');_n=fbm(np.stack([A_*22,Y_*150,A_*0],-1).reshape(-1,3),4,2).reshape(A_.shape);fuzz(h2,10,.0052,A_,Y_,sm(-.002,.010,Y_-hline(A_)+.004*_n)*(.55+.45*sm(-.03,.05,Y_)),hairw)
A_,Y_=np.meshgrid(np.linspace(-1.55,1.55,150),np.linspace(-.138,-.0,100),indexing='ij');X_=headp(A_,Y_)[...,0];fuzz(h2,8,.0050,A_,Y_,beard(A_,X_,Y_),lambda v:wts(len(v),('head',1)))
h3=withhead(M().join(MANT),'fenn');roll(h3,WOOL,1.480,.030);swept(h3,620,(0,1.575,.108),7,lift=.006,loose=70,wave=1.5)
for i in range(26):# small knot at the nape
    g=np.random.default_rng(40+i);t=np.linspace(0,math.tau*1.15,20)+i;R_=.0030+.0165*(i%5)/5;ti=g.uniform(-.5,.5);q=np.stack([R_*np.cos(t),R_*np.sin(t)*.92,.010*(1-(i%5)/5)+.004*np.sin(t*2+i)+ti*.010*np.cos(t)],1);strand(h3,q+(0,1.575,.112),np.r_[.0004,np.full(18,.0030),.0004],hairw,HAIR,6);h3.c[-1][:,1]=np.tile(np.linspace(0,1,7),20);h3.c[-1][:,2]=np.repeat(np.linspace(0,1,20),7);h3.c[-1][:,3]=ROPE
A,I=np.meshgrid(np.linspace(0,math.tau,121),np.arange(34),indexing='ij');pr=spline([(.004,1.822),(.045,1.818),(.078,1.795),(.094,1.758),(.102,1.722),(.16,1.708),(.235,1.690),(.285,1.672)],34);r=pr[I,0];y=pr[I,1]+.012*np.sin(A*2+.6)*sm(.10,.28,r)+.004*np.sin(A*5)*sm(.12,.28,r)+.0016*np.sin(I*math.pi)+.0012*np.sin(A*60+I*3.14)
v=np.stack([np.cos(A)*r,y,np.sin(A)*r*1.02+.01],-1).reshape(-1,3);v[:,1]-=.16*(v[:,2]-.01)*0+.10*v[:,2]*.6;hd=lambda v:wts(len(v),('head',1));f=out(v,grid(120,33),np.tile((0,1,0),(len(v),1))+(v-(0,1.7,0))*(1,0,1)*3);h3.add(v,f,0,WOOL,CLOTH,hd(v));h3.add(v-(0,.006,0),f[:,::-1],0,WOOL,CLOTH,hd(v))
n0=h3.n;tube(h3,[(math.cos(a)*.098,1.727-.06*math.sin(a)*.098,math.sin(a)*.100+.01)for a in np.linspace(0,math.tau,50)],.009,8,CLOTH,0,OCHRE,.05,flat=1);h3.w[-1]=wts(h3.n-n0,('head',1))
hood=withhead(M().join(MANT).join(HOOD),'wren');swept(hood,820,(0,1.60,.112),5,lift=.0065,loose=110,wave=1.6)
for o,ov in((hood,MANT),(h1,MANT),(h3,MANT),(h2,BODY)):straps(o,ov)
P=Pack();AO=int(os.environ.get('AO',44));occ=[(np.concatenate(BODY.v),np.concatenate(BODY.f))]
P.put('hero',finish(BODY,AO,.35,pw=1.15))
for nm,o in(('h0',hood),('h1',h1),('h2',h2),('h3',h3)):P.put(nm,finish(o,AO,.3,occ=occ,pw=1.1))
if'hero'in P.j:P.j['hero'].update(bones=B,joints={k:list(v)for k,v in J.items()},lamp=LN.tolist())
P.save('hero')
