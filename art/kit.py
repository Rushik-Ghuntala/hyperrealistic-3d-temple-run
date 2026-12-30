# Shared sculpting kit. three.js axes: y up, the road runs toward -z.
import numpy as np, json, os, math, bpy
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,'out');os.makedirs(OUT,exist_ok=True)
R=np.random.default_rng(11)
STONE,BARK,CLOTH,LEATHER,BRONZE,GLOW=range(6)
def _h(i,j,k,s):
    n=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
def vn(p,s=0):
    p=np.asarray(p,float);i=np.floor(p).astype(np.int64);f=p-i;f=f*f*(3-2*f);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+_h(i[:,0]+a,i[:,1]+b,i[:,2]+c,s)*(f[:,0]if a else 1-f[:,0])*(f[:,1]if b else 1-f[:,1])*(f[:,2]if c else 1-f[:,2])
    return o*2-1
def fbm(p,s=0,o=4):
    p=np.asarray(p,float);a=.5;r=0
    for i in range(o):r=r+a*vn(p*2.03**i+i*17.3,s+i);a*=.5
    return r
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nz(v):return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def rot(ax,a):
    c,s=math.cos(a),math.sin(a);return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
class M:
    """a growing mesh; col = ambient, moss, tint, material"""
    def __init__(s):s.v=[];s.f=[];s.c=[];s.w=[];s.n=0
    def add(s,v,f,moss=0,tint=.5,mat=STONE,w=None):
        v=np.asarray(v,float);n=len(v);c=np.ones((n,4));c[:,1]=moss;c[:,2]=tint;c[:,3]=mat;s.v.append(v);s.f.append(np.asarray(f,int)+s.n);s.c.append(c);s.w.append(w);s.n+=n;return s
    def join(s,o,mt=None,at=(0,0,0)):
        v=np.concatenate(o.v);v=(v@np.asarray(mt).T if mt is not None else v)+at;s.v.append(v);s.f+= [f+s.n for f in o.f];s.c+=[c.copy()for c in o.c];s.w+=o.w;s.n+=len(v);return s
def grid(nu,nv,flip=False,wrap=False):
    i,j=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij');a=(i*(nv+1)+j).ravel();b=((i+1)*(nv+1)+j).ravel();q=np.stack([a,b,b+1,a+1],1)
    if flip:q=q[:,::-1]
    return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
FACES=[(0,1,2,1),(0,2,1,-1),(1,2,0,1),(1,0,2,-1),(2,0,1,1),(2,1,0,-1)]
def block(m,c,s,cuts=3,r=.05,rough=.03,chip=.5,moss=0,tint=None,mt=None,rel=None,mat=STONE,skip=(),seed=None):
    """one weathered building stone: rounded, chipped and pitted"""
    c=np.asarray(c,float);h=np.asarray(s,float)/2;seed=int(R.integers(1e6))if seed is None else seed;r=min(r,h.min()*.7);h=h+(.016 if not hasattr(cuts,'__len__')and cuts==0 else 0);V=[];F=[];n=0
    ks=cuts if hasattr(cuts,'__len__')else(cuts,)*3
    ln=[np.array([-1.,1.])for a in range(3)] if ks[0]==0 else [np.concatenate([[-1,-1+.45*r/h[a]],np.linspace(-1+r/h[a],1-r/h[a],ks[a]+1),[1-.45*r/h[a],1]])for a in range(3)]
    for fi,(a,u,w,sg)in enumerate(FACES):
        if fi in skip:continue
        U,W=np.meshgrid(ln[u],ln[w],indexing='ij');p=np.empty((U.size,3));p[:,a]=sg;p[:,u]=U.ravel();p[:,w]=W.ravel();f=grid(U.shape[0]-1,U.shape[1]-1)
        nn=np.cross(np.eye(3)[u],np.eye(3)[w])[a]*sg
        if nn<0:f=f[:,::-1]
        V.append(p*h);F.append(f+n);n+=len(p)
    q=np.concatenate(V);f=np.concatenate(F);inn=np.clip(q,-(h-r),h-r);d=nz(q-inn);q=inn+d*r;rg=np.random.default_rng(seed)
    for _ in range(int(chip*8)):
        g=nz(rg.choice([-1,1],3)*rg.uniform(.15,1,3));o=(np.abs(g)*h).sum()-rg.uniform(.2,1)*min(h.min()*1.1,.22);k=q@g;q=q-np.outer(np.maximum(0,k-o)*.92,g)
    if rel is not None:q=q+d*rel(q,h)[:,None]
    q=q+d*(rough*1.5*fbm(q*2.2+seed%97,seed,3)+rough*.8*fbm(q*9+seed%31,seed+5,2))[:,None]
    if mt is not None:q=q@np.asarray(mt).T
    q=q+c;m.add(q,f,moss,rg.uniform(.15,.95)if tint is None else tint,mat);return m
def lathe(m,prof,seg=32,at=(0,0,0),mt=None,flute=0,fd=.03,rough=.02,moss=0,tint=.5,mat=STONE,cut=None,caps=True,seed=3):
    prof=np.asarray(prof,float);
    if caps:prof=np.concatenate([[[1e-3,prof[0,1]]],prof,[[1e-3,prof[-1,1]]]])
    a=np.linspace(0,math.tau,seg+1);A,I=np.meshgrid(a,np.arange(len(prof)),indexing='ij');r=prof[I,0];y=prof[I,1]
    if flute:r=r*(1-fd*np.abs(np.sin(A*flute/2))**.7)
    p=np.stack([np.cos(A)*r,y,np.sin(A)*r],-1).reshape(-1,3)
    if cut:p=cut(p)
    p=p+nz(p*(1,0,1))*(rough*1.6*fbm(p*2.1,seed,4))[:,None]+np.array((0,1,0))*(rough*fbm(p*3+9,seed,3))[:,None]*sm(0,.1,r.ravel())[:,None]
    if mt is not None:p=p@np.asarray(mt).T
    m.add(p+np.asarray(at,float),grid(seg,len(prof)-1,True),moss,tint,mat);return m
def tube(m,pts,rad,seg=8,mat=BARK,moss=.2,tint=.5,rough=.15,seed=1,flat=1):
    pts=np.asarray(pts,float);n=len(pts);rad=np.broadcast_to(rad,(n,));t=nz(np.gradient(pts,axis=0));x=nz(np.cross(t,(.13,.4,.9)));z=np.cross(t,x);a=np.linspace(0,math.tau,seg+1);v=(pts[:,None]+(x[:,None]*np.cos(a)[None,:,None]+z[:,None]*np.sin(a)[None,:,None]*flat)*rad[:,None,None]).reshape(-1,3)
    ax=np.repeat(pts,seg+1,0);v=v+(v-ax)*(rough*fbm(v*7,seed,3))[:,None]*2;m.add(v,grid(n-1,seg,True),moss,tint,mat);return m
def spline(P,n):
    P=np.asarray(P,float);P=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]);o=[]
    for u in np.linspace(0,len(P)-3-1e-6,n):
        i=int(u);t=u-i;a,b,c,d=P[i:i+4];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
PART=int(os.environ.get('PART','-1'));PARTS=int(os.environ.get('PARTS','4'));_k=[0]
def finish(m,ao=40,dist=1.6,keep=None,weld=1e-4,mossy=None,floor=None,occ=None,pw=1.):
    _k[0]+=1
    if PART>=0 and _k[0]%PARTS!=PART:return None
    v=np.concatenate(m.v);f=np.concatenate(m.f);c=np.concatenate(m.c);w=None if m.w[0]is None else np.concatenate(m.w)
    key=np.round(np.c_[v/weld,c[:,3]*1e3]).astype(np.int64);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();v=v[ix];c=c[ix];w=None if w is None else w[ix];f=inv[f]
    f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])]
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ok=np.linalg.norm(fn,axis=1)>1e-10;f=f[ok];fn=fn[ok];nr=np.zeros_like(v)
    for k in range(3):np.add.at(nr,f[:,k],fn)
    nr=nz(nr)
    if getattr(m,'fix',None):# surfaces that must shade as part of a larger one: (first vertex, normals, weight)
        N0=np.zeros((m.n,3));W0=np.zeros(m.n)
        for a,q,k in m.fix:N0[a:a+len(q)]=q;W0[a:a+len(q)]=k
        nr0=nr;nr=nz(nr*(1-W0[ix])[:,None]+N0[ix]*W0[ix][:,None])
    blend=[]
    for a,k,(h0,h1) in getattr(m,'melt',[]):# patches that melt into the skin (h0..h1) around them: same normals, same shade
        me=inv[a:a+len(k)];hs=np.unique(inv[h0:h1]);lo=v[me].min(0)-.01;hi=v[me].max(0)+.01;hs=hs[((v[hs]>lo)&(v[hs]<hi)).all(1)&~np.isin(hs,me)];D=((v[me][:,None]-v[hs][None])**2).sum(-1);j=np.argsort(D,1)[:,:4];q=1/(np.take_along_axis(D,j,1)+1e-9);q/=q.sum(1,keepdims=True);blend.append((me,hs[j],q,k));nr[me]=nz(nr[me]*(1-k)[:,None]+(nr0[hs[j]]*q[...,None]).sum(1)*k[:,None])
    if ao:
        bv=v.tolist();bf=f.tolist()
        if occ:
            for ov,of in occ:n=len(bv);bv+=[list(q)for q in ov];bf+=[[i+n for i in t]for t in of]
        T=BVHTree.FromPolygons(bv,bf);g=np.random.default_rng(1);d=nz(g.normal(size=(ao,3)));A=np.empty(len(v))
        for i in range(len(v)):
            n=nr[i];o=v[i]+n*.012;h=0.
            for q in d:
                e=q+n;e=e/(math.sqrt(e@e)+1e-6);r=T.ray_cast(o.tolist(),e.tolist(),dist)
                if r[0]is not None:h+=1-.6*r[3]/dist
            A[i]=1-h/ao
        c[:,0]=np.clip(A,0,1)**pw
        for me,j,q,k in blend:c[me,0]=c[me,0]*(1-k)+(c[j,0]*q).sum(1)*k
        cl=c[:,3]==CLOTH
        if w is not None and cl.any():# even out speckled shade on cloth
            E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]])
            for _ in range(3):
                s_=np.bincount(E[:,0],c[E[:,1],0],len(v));n_=np.maximum(np.bincount(E[:,0],minlength=len(v)),1);c[:,0]=np.where(cl,.4*c[:,0]+.6*s_/n_,c[:,0])
    if mossy is not None:c[:,1]=np.clip(np.maximum(c[:,1],mossy(v,nr,c[:,0])),0,1)
    return dict(v=v,n=nr,c=c,f=f,w=w)
class Pack:
    def __init__(s):s.b=bytearray();s.j={}
    def put(s,name,g,bones=None):
        if g is None:return
        v,n,c,f=g['v'],g['n'],g['c'],g['f'];lo=v.min(0);hi=v.max(0);sc=np.maximum(hi-lo,1e-6);e=dict(n=len(v),i=len(f)*3,lo=lo.round(5).tolist(),sc=sc.round(5).tolist())
        def w(k,a):
            while len(s.b)%4:s.b.append(0)
            e[k]=len(s.b);s.b.extend(a.tobytes())
        w('p',np.c_[np.round((v-lo)/sc*65535),np.zeros(len(v))].astype('<u2'));w('q',np.c_[np.round(n*127),np.zeros(len(v))].astype('i1'));cc=c.copy();cc[:,:3]*=255;cc[:,3]*=40;w('c',np.round(np.clip(cc,0,255)).astype('u1'));e['big']=int(len(v)>65535);w('x',f.astype('<u4'if e['big']else'<u2').ravel())
        if g.get('w')is not None:w('w',np.round(g['w']).astype('u1'))
        s.j[name]=e;print(f'{name:10s} {len(v):6d} verts {len(f):6d} tris ao {c[:,0].mean():.2f}',flush=True)
    def save(s,nm):
        if PART>=0:nm=f'{nm}{PART}'
        d=os.path.join(HERE,'../src');open(f'{d}/{nm}.bin','wb').write(s.b);json.dump(s.j,open(f'{d}/{nm}.json','w'));print(nm,len(s.b)//1024,'KB')
