# The Undermason: a giant centipede of living masonry. Real centipede anatomy (overlapping back plates, wrinkled joints,
# eye clusters, venom claws, five-part legs, feelers), every plate laid like stonework with ember light in the joints.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=Pack();HIDE,FLESH,HORN,EYE,GLOW_=0,1,2,3,5
E2=lambda x,w:np.exp(-(x/w)**2)
def lin(a,b,n,e=.12,k=3):
    """even steps with extra rows close to both edges, so the rims stay crisp"""
    t=np.concatenate([np.linspace(0,e,k,endpoint=False)**1.5/e**.5,np.linspace(e,1-e,n),1-np.linspace(0,e,k,endpoint=False)[::-1]**1.5/e**.5]);return a+(b-a)*t
def norm(p):
    n=np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1));return nz(n)
def skin(m,p,out,mat=HIDE,tint=.5,moss=0):
    """a grid of points as a surface facing away from (or, for a function, along) `out`"""
    a,b=p.shape[:2];v=p.reshape(-1,3);f=grid(a-1,b-1);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);c=v[f].mean(1);d=out(c)if callable(out)else c-np.asarray(out,float)
    if (fn*d).sum()<0:f=f[:,::-1]
    m.add(v,f,moss,np.broadcast_to(tint,(a,b)).ravel(),mat)
def slab(m,F,U,S,th,inn,relief,mat=HIDE):
    """thick curved plate: F(u,s) -> points, relief(p,u,s) -> height, heat"""
    u,s=np.meshgrid(U,S,indexing='ij');p=F(u,s);n=norm(p);c=p-np.asarray(inn,float)
    if (n*c).sum()<0:n=-n
    h,t=relief(p,u,s);e=np.minimum(np.minimum(1-np.abs(u),np.minimum(s,1-s)*2)*9,1);e=np.sqrt(np.clip(1-(1-e)**2,0,1));top=p+n*(h-th*.45*(1-e))[...,None];bot=p-n*(th*(.55+.45*e))[...,None]
    skin(m,top,inn,mat,t);k=lambda c:np.asarray(inn,float)-c
    skin(m,bot,k,FLESH,.2)
    for a,b in((top[0],bot[0]),(top[-1],bot[-1]),(top[:,0],bot[:,0]),(top[:,-1],bot[:,-1])):
        g=np.stack([a,(a+b)/2,b],1);q=p.reshape(-1,3).mean(0);skin(m,g,q,mat,.5)
def limb(m,pts,rad,n=26,seg=16,mat=HIDE,tint=.5,rough=.06,seed=1,flat=1,ridge=0):
    q=spline(np.c_[np.asarray(pts,float),np.asarray(rad,float)],n);r=np.maximum(q[:,3],.0015);a=len(m.v);tube(m,q[:,:3],r,seg,mat,0,np.repeat(np.broadcast_to(np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(tint))),np.atleast_1d(tint)),(n,)),seg+1),rough,seed,flat)
    if ridge:v=m.v[a];ax=np.repeat(q[:,:3],seg+1,0);an=np.tile(np.linspace(0,math.tau,seg+1),n);m.v[a]=ax+(v-ax)*(1+ridge*np.cos(an*6))[:,None]
    return q
def spike(m,at,d,L,r,tint=(.2,.9),mat=HORN,bend=(0,0,0),n=9,seg=9,flat=1):
    at=np.asarray(at,float);d=nz(np.asarray(d,float));b=np.asarray(bend,float);limb(m,[at-d*r*.6,at+d*L*.33+b*.1,at+d*L*.7+b*.45,at+d*L+b],[r,r*.86,r*.46,.001],n,seg,mat,tint,.05,3,flat)
def masonry(L,wide,seed,spiral=1,joint=.34):
    def rel(p,u,s):
        x,z=p[...,0],(s-.5)*L;ax=np.abs(x);q=p.reshape(-1,3);N=lambda f,sd,o:fbm(q*f+seed*3.7,sd,o).reshape(x.shape);wob=N(2.6,seed,2)*.045
        j1=E2(ax-joint*wide-wob,.020);out=sm(joint*wide,joint*wide+.05,ax);j2=E2(z+.02+wob*.8-.10*(ax-.4),.018)*out;j3=E2(ax-.70*wide-wob,.016)*sm(.0,.05,z+.02)*out;rim=E2(s-.84+wob*.3,.016)
        j=np.maximum.reduce([j1,j2,j3,rim]);h=-.040*j-.012*np.maximum.reduce([E2(ax-joint*wide-wob,.06),E2(z+.02,.055)*out,E2(s-.84,.05)])
        if spiral:r=np.hypot(x,z+.03)/(.27*wide);g=np.cos(r*3.1*math.tau*.72-np.arctan2(z+.03,x));h=h+.013*np.sign(g)*np.abs(g)**.6*sm(1.02,.86,r)*sm(.05,.16,r)*(1-j)
        chip=sm(.30,.62,N(4.5,seed+4,3))*sm(.72,1.,s);h=h+.022*N(1.7,seed+1,3)+.016*N(6.5,seed+2,3)+.006*N(19,seed+3,2)+.020*sm(.86,.95,s)-.055*chip
        return h,.5+.5*np.clip(j*1.1,0,1)*sm(-.12,.22,N(2.1,seed+7,2))
    return rel
def tergite(m,z,L,W,H,y0,seed,spine=.16,th=.075,nu=62,nv=26,spiral=1):
    def F(u,s):
        a=u*1.44;k=.885+.125*sm(0,.34,s)+.045*sm(.72,1,s);x=W*np.sign(u)*np.abs(np.sin(a))**.92*k;y=y0+H*np.clip(np.cos(a),0,1)**.72*k+.035*s
        zz=z-L/2+L*s+spine*E2(np.abs(u)-.86,.10)*sm(.45,1,s)-.05*E2(u,.35)*sm(.6,1,s);return np.stack([x,y,zz],-1)
    slab(m,F,lin(-1,1,nu,.05),lin(0,1,nv,.10),th,(0,y0-.35,z),masonry(L,W,seed,spiral))
def body(m,L,W,H,y0,z=0,seed=2,nu=44,nv=30):
    """soft body between the plates: deep wrinkles that open and close"""
    a,s=np.meshgrid(np.linspace(0,math.tau,nu),np.linspace(-.5,.5,nv),indexing='ij');q=np.stack([np.cos(a)*3,np.sin(a)*3,s*5],-1).reshape(-1,3);w=fbm(q*.8,seed,3).reshape(a.shape);r=1-.045*np.abs(np.sin(s*L*17+w*3.2))**.6-.03*np.abs(np.sin(a*5+w*4))+.03*w;r=r*(1-.12*(2*np.abs(s))**4)*np.sqrt(np.clip(1-sm(.86,1.,2*np.abs(s))**2,0,1))
    skin(m,np.stack([np.cos(a)*W*r,y0+np.sin(a)*H*r,z+s*L],-1),lambda c:c*(1,1,0)-(0,y0,0),FLESH,.5+.5*sm(.05,.4,w))
def ringl(m,c,r,t,ax='x',mat=HIDE,sc=1.,n=26):
    A=np.linspace(0,math.tau,n);q=[np.asarray(c)+((0,math.sin(a)*r*sc,math.cos(a)*r)if ax=='x' else (math.cos(a)*r,math.sin(a)*r*sc,0))for a in A];tube(m,q,t,9,mat,0,.4,.10)
mos=lambda v,n,ao:sm(.50,.20,ao)*.30+sm(.10,.50,fbm(v*1.5+2,8,4)+(n[:,1]-.75)*.4)*sm(.55,.95,n[:,1])*.75
# ---- one body ring
m=M();tergite(m,.03,1.24,.93,.50,.02,3)
body(m,1.16,.80,.40,-.10)
for s in(-1,1):
    # side plates, a breathing hole with fire behind it, and the socket of the leg
    for z,y,l,h,sd in((-.30,-.02,.34,.24,5),(.22,.0,.30,.20,6)):
        F=lambda u,t,z=z,y=y,l=l,h=h:np.stack([s*(.835-.10*u*u-.05*(2*t-1)**2),y+u*h*.5,z-l/2+l*t],-1);slab(m,F,lin(-1,1,8,.12),lin(0,1,8,.12),.05,(0,y,z),lambda p,u,t,sd=sd:(.012*fbm(p.reshape(-1,3)*7+sd,sd,3).reshape(u.shape),.5))
    ringl(m,(s*.80,-.03,-.03),.060,.026,'x',HIDE,1.45);q=M();lathe(q,[(.05,-.02),(.052,0),(.03,.02)],14,(0,0,0),rot('z',math.pi/2),rough=0,mat=GLOW_);m.join(q,np.diag([1,1.45,1]),(s*.782,-.03,-.03))
    limb(m,[(s*.56,-.26,0),(s*.72,-.25,0),(s*.86,-.22,0),(s*.93,-.20,0)],[.10,.215,.19,.10],14,18,HIDE,.5,.10,8);ringl(m,(s*.905,-.205,0),.125,.032,'x',FLESH)
F=lambda u,t:np.stack([u*.60,-.475-.03*np.cos(u*1.4),-.50+1.0*t],-1);slab(m,F,lin(-1,1,12),lin(0,1,8),.05,(0,0,0),masonry(1.,.6,9,0))
P.put('seg',finish(m,44,.7,mossy=mos))
# ---- leg, each part along +x from its own joint
def joint(m,x,r):ringl(m,(x,0,0),r,r*.30,'x',FLESH,1.,18)
m=M();limb(m,[(-.05,0,0),(.03,0,0),(.18,.015,0),(.42,.0,0),(.56,.0,0),(.66,0,0)],[.03,.105,.142,.098,.118,.03],24,16,HIDE,.5,.10,4,1,.05);joint(m,.61,.072)
for x in(.24,.44):spike(m,(x,.115,0),(.5,1,0),.13,.030)
P.put('legU',finish(m,32,.4,mossy=mos))
m=M();limb(m,[(-.04,0,0),(.04,0,0),(.20,.02,0),(.50,.015,0),(.74,0,0),(.82,0,0)],[.03,.092,.106,.070,.074,.02],24,15,HIDE,.5,.10,5,1,.05);joint(m,.785,.048)
for i in range(4):spike(m,(.16+.15*i,-.085+.008*i,.03*(-1)**i),(.45,-1,.2*(-1)**i),.12-.012*i,.024)
P.put('legL',finish(m,32,.4,mossy=mos))
m=M();limb(m,[(-.03,0,0),(.03,0,0),(.12,.008,0),(.24,0,0),(.27,0,0)],[.02,.060,.064,.044,.02],14,13,HIDE,(.5,.5,.5),.08,6);limb(m,[(.23,0,0),(.32,.010,0),(.40,-.002,0),(.475,-.045,0)],[.042,.036,.022,.001],14,11,HORN,(.35,.8,1.,1.),.03,7)
for s in(-1,1):spike(m,(.235,-.02,s*.03),(.8,-.5,s*.5),.11,.018)
P.put('legT',finish(m,32,.4))
# ---- one bead of a feeler
m=M();limb(m,[(-.01,0,0),(.01,0,0),(.08,0,0),(.15,0,0),(.17,0,0)],[.012,.021,.024,.033,.012],12,11,HORN,(.30,.5,.7),.10,8);[spike(m,(.135,.026*math.cos(a),.026*math.sin(a)),(.7,math.cos(a),math.sin(a)),.030,.005,(.6,.9),HORN,(0,0,0),4,5)for a in(.4,2.5,4.6)];P.put('feel',finish(m,20,.2))
# ---- head, facing -z
Z0,ZL=-1.34,1.42;OC=[(.76,.235,.098),(.915,.335,.080),(.60,.150,.066),(.90,.190,.058)]
def HF(u,s):
    a=u*1.44;w=.30+.50*sm(-.02,.50,s)-.05*sm(.6,1,s);h=.13+.36*sm(0,.55,s)-.03*sm(.7,1,s);x=w*np.sign(u)*np.abs(np.sin(a))**.95;return np.stack([x,.0+.05*s+h*np.clip(np.cos(a),0,1)**.80-.05*E2(s,.10),Z0+ZL*s+.10*(1-np.cos(a))*(1-s)+.10*E2(np.abs(u)-.8,.14)*sm(.6,1,s)],-1)
oc=[]
for u,s,r in OC:
    for sg in(-1,1):
        e=1e-3;p0=HF(np.array([[sg*u,sg*u],[sg*u+e,sg*u+e]]),np.array([[s,s+e],[s,s+e]]));n=nz(np.cross(p0[1,0]-p0[0,0],p0[0,1]-p0[0,0]));n=n if n@(p0[0,0]-(0,-.2,-.7))>0 else -n;oc.append((p0[0,0],n,r))
hm=masonry(ZL,.80,21,0,.27)
def hrel(p,u,s):
    h,t=hm(p,u,s);ax=np.abs(p[...,0]);f=sm(.10,.24,s)
    br=E2(ax-(.235+.30*sm(.1,.8,s)),.060)*f*sm(.98,.66,s);h=h*sm(.03,.16,s)+.105*br+.030*E2(p[...,0],.035)*sm(.15,.4,s)
    for c,n,r in oc:d=np.linalg.norm(p-c,axis=-1)/r;h=h*sm(.6,1.7,d)-.030*sm(1.15,.75,d)+.030*E2(d-1.28,.20);t=np.where(d<1.7,.5,t)
    # chiselled lines sweeping back from the brow
    return h+.010*np.sin((ax*1.0-s*.30)*58)*sm(.34,.46,ax)*sm(.42,.55,s)*sm(.95,.8,s),t
m=M();slab(m,HF,lin(-1,1,84,.04),lin(0,1,50,.07),.085,(0,-.25,-.62),hrel)
for c,n,r in oc:
    q=M();lathe(q,[(r*math.sin(a),r*math.cos(a))for a in np.linspace(1.75,.02,12)],22,rough=0,mat=EYE,caps=False);y=n;x=nz(np.cross(y,(.2,.1,1.)));m.join(q,np.stack([x,y,np.cross(x,y)],1),c-n*r*.42)
tergite(m,.36,.95,.86,.46,.02,14,.12)
body(m,1.05,.62,.34,-.12,-.02,5)
# crown of back-swept horns
for s in(-1,1):
    for x,y,z,L,r,d in((.50,.40,-.30,.46,.075,(.42,.52,1)),(.66,.24,-.12,.36,.060,(.8,.28,1)),(.27,.50,-.42,.24,.050,(.18,.75,1))):spike(m,(s*x,y,z),(s*d[0],d[1],d[2]),L,r,(.12,.55,1.),HORN,(0,.10,.02),16,13)
# maw: a throat of fire behind two rings of chisel teeth
mc=np.array((0,-.155,-1.13));a,t=np.meshgrid(np.linspace(0,math.tau,40),np.linspace(0,1,20),indexing='ij');rr=np.interp(t,[0,.10,.20,.35,.6,1],[.36,.335,.285,.24,.17,.01]);zz=np.interp(t,[0,.10,.20,.35,.6,1],[.10,-.035,.0,.14,.36,.62]);w=fbm(np.stack([np.cos(a)*2,np.sin(a)*2,t*4],-1).reshape(-1,3),4,3).reshape(a.shape);rr=rr*(1+.05*w-.03*np.abs(np.sin(a*9)))
p=mc+np.stack([np.cos(a)*rr*1.12,np.sin(a)*rr*.74,zz],-1);skin(m,p[:,:11],lambda c:(mc+(0,0,-.35))-c,FLESH,.45);skin(m,p[:,10:],lambda c:(mc+(0,0,-.2))-c,GLOW_,.5)
o=mc+np.stack([np.cos(a)*(rr*1.12+.035),np.sin(a)*(rr*.74+.03),zz+.012],-1);skin(m,o[:,1:],lambda c:(c-mc)*(1,1,0),FLESH,.4)# cheeks: the outside of the throat
for n,r0,z0,L,r in((15,.315,-.015,.175,.036),(12,.235,.125,.12,.026)):
    for i in range(n):
        a=(i+.5)*math.tau/n;d=np.array((-math.cos(a)*1.0,-math.sin(a)*.75,-.42));k=1+.22*math.sin(i*2.4);spike(m,mc+(math.cos(a)*r0*1.12,math.sin(a)*r0*.74,z0),d,L*k,r,(.05,.35,.8),HORN,(0,0,.05),10,9,.62)
# lower face: broad plate that carries the claws, then two pairs of palps working at the maw
F=lambda u,t:np.stack([u*(.44+.22*t),-.46-.05*np.cos(u*1.5)+.10*(1-t)**3,-1.12+1.35*t+.10*u*u],-1);slab(m,F,lin(-1,1,30),lin(0,1,20),.085,(0,-.1,-.5),masonry(1.35,.62,23,0,.30))
for i in range(7):x=(i-3)*.115;spike(m,(x,-.41,-1.10+.10*(x/.5)**2),(x*.3,.10,-1),.13-.012*abs(i-3),.036,(.1,.7),HORN,(0,.05,0),8,9)
for s in(-1,1):
    limb(m,[(s*.33,-.30,-.86),(s*.44,-.33,-1.10),(s*.36,-.35,-1.32),(s*.20,-.33,-1.40)],[.06,.066,.046,.012],20,12,HIDE,.5,.10,11);spike(m,(s*.22,-.332,-1.395),(-s*1,.2,-.25),.12,.020)
    limb(m,[(s*.50,-.20,-.72),(s*.66,-.27,-.80),(s*.72,-.30,-.86)],[.17,.185,.09],12,18,HIDE,.5,.10,12);ringl(m,(s*.20,.115,-1.30),.040,.018,'z',HIDE,1.,18)
P.put('bhead',finish(m,48,.7,mossy=mos))
# ---- venom claw: hinge at the origin, reaching forward and hooking inward
m=M();C=[(0,0,.06),(.02,0,-.04),(.17,.01,-.24),(.235,.012,-.52),(.17,0,-.82),(.0,-.02,-1.06),(-.20,-.05,-1.17)];q=limb(m,C,[.06,.165,.178,.140,.098,.052,.001],54,24,HIDE,(.5,.5,.5,.5,.5),.07,9,.86,.03)
v=m.v[0];k=np.repeat(np.linspace(0,1,54),25);bl=sm(.40,.52,k+.05*fbm(v*7,3,3));m.c[0][:,3]=np.where(bl>.5,HORN,HIDE);m.c[0][:,2]=np.where(bl>.5,.12+.88*sm(.5,.86,k),.5+.5*(E2(k-.20,.012)+E2(k-.40,.010)))
ax=np.repeat(q[:,:3],25,0);m.v[0]=ax+(v-ax)*(1-.13*E2(k-.20,.016)-.11*E2(k-.40,.014)+.05*E2(k-.24,.02)+.05*E2(k-.44,.02))[:,None]
for i in range(6):
    j=int(19+i*3.2);c=q[j,:3];t=nz(q[j+1,:3]-q[j-1,:3]);n=np.array((t[2],0,-t[0]));n=n if n[0]<0 else -n;spike(m,c+n*q[j,3]*.80,n+t*.35,.105-.010*i,.034,(.3,.9),HORN,(0,0,-.02),8,9)
P.put('mand',finish(m,36,.5,mossy=lambda v,n,ao:0*ao))
P.save('beast')
