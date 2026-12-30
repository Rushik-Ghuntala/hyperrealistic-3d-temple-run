# The High Causeway: the opening land. Crazy-paved road with carved parapets, the Ember Gate and the landmarks along it.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=Pack();T=6.;g=np.random.default_rng(77)
damp=lambda a=.55,up=.5:(lambda v,n,ao:sm(.62,.25,ao)*a+sm(.0,.5,fbm(v*.55+3,8,4)+(n[:,1]-.6)*.25)*sm(.2,.8,n[:,1])*up)
# ---- paving: irregular flagstones. Stones near the tile ends are the same in every tile, and mirror-symmetric, so any two tiles meet cleanly
def rows(rg,z,n=7):
    x=np.linspace(-2.55,2.55,n+int(rg.integers(0,2)));return[(a+rg.uniform(-.17,.17),z+rg.uniform(-.16,.16))for a in x]
sg=np.random.default_rng(5);half=rows(sg,-.35)+rows(sg,-1.05);SEAM=half+[(-x,-z)for x,z in half]
def clip(p,n,d):# keep the part of polygon p where p.n<=d
    o=[];s=p@n-d
    for i in range(len(p)):
        a,b=p[i-1],p[i];sa,sb=s[i-1],s[i]
        if(sa<=0)!=(sb<=0):o.append(a+(b-a)*sa/(sa-sb))
        if sb<=0:o.append(b)
    return np.array(o)
def paving(m,seed,lod=0,keep=lambda x,z:True):
    rg=np.random.default_rng(seed);own=[(x,z+3)for x,z in SEAM if z<0]+[(x,z-3)for x,z in SEAM if z>=0]
    for z in(-1.3,-.65,0,.65,1.3):own+=rows(rg,z)
    al=np.array(own+[(x,z+3)for x,z in SEAM if z>=0]+[(x,z-3)for x,z in SEAM if z<0]);cr=np.random.default_rng(9)
    for i,(x,z)in enumerate(own):
        if not keep(x,z):continue
        c=np.array((x,z));p=np.array([(x-2,z-2),(x+2,z-2),(x+2,z+2),(x-2,z+2)],float);gp=.022
        for s in(-1,1):p=clip(p,np.array((s,0.)),2.93)
        for q in al:
            d=q-c;L=np.hypot(*d)
            if 1e-6<L<2.4 and len(p):p=clip(p,d/L,((q+c)/2)@(d/L)-gp)
        if len(p)<3:continue
        if lod<2:
            for _ in range(2 if lod==0 else 1):p=np.concatenate([[a*.8+b*.2,a*.2+b*.8]for a,b in zip(p,np.roll(p,-1,0))])# worn corners
        if lod==0:
            q=[]
            for a,b in zip(p,np.roll(p,-1,0)):k=max(1,int(np.hypot(*(b-a))/.15));q+=[a+(b-a)*t/k for t in range(k)]
            p=np.array(q);o=nz(p-p.mean(0));p=p+o*(.022*fbm(np.c_[p*3,np.zeros(len(p))],3,3))[:,None]
        ce=p.mean(0);R0=np.hypot(*(p-ce).T).mean();rings={0:[(0,-.16),(0,-.030),(.014,-.010),(.045,.002),(.38,.006)],1:[(0,-.1),(.02,0)],2:[(0,0)]}[lod]
        y0=rg.normal(0,.010);tx,tz=rg.normal(0,.016,2);V=[]
        for k,(ins,y)in enumerate(rings):f=1-(ins/R0 if k<4 else ins);q=ce+(p-ce)*f;V.append(np.c_[q[:,0],np.full(len(q),y),q[:,1]])
        V.append([[ce[0],0,ce[1]]]);v=np.concatenate(V)
        if lod<2:v[:,1]+=(y0+(v[:,0]-ce[0])*tx+(v[:,2]-ce[1])*tz)*(v[:,1]>-.15)+(.012*fbm(v*4,4,3)+.010*fbm(v*11,6,2)-.012*sm(1.6,.2,np.abs(v[:,0])))*(v[:,1]>-.03)
        n=len(p);f=[]
        for r in range(len(rings)-1):
            for j in range(n):a,b=r*n+j,r*n+(j+1)%n;f+=[(a,a+n,b),(b,a+n,b+n)]
        l=(len(rings)-1)*n;f+=[(l+j,len(v)-1,l+(j+1)%n)for j in range(n)]
        f=np.array(f);t=v[f[-1]];
        if np.cross(t[1]-t[0],t[2]-t[0])[1]<0:f=f[:,::-1]
        m.add(v,f,0,rg.uniform(.1,1))
    n=18 if lod==0 else 8 if lod==1 else 2;X,Z=np.meshgrid(np.linspace(-3,3,n+1),np.linspace(-3,3,n+1),indexing='ij');v=np.c_[X.ravel(),0*X.ravel(),Z.ravel()];pz=np.c_[v[:,0],0*v[:,0],np.cos(v[:,2]*math.pi/3)*.95+5]# periodic along the road
    v[:,1]=-.045+(.085*sm(2.0,2.85,np.abs(v[:,0]))+.05*fbm(pz*1.7,2,4))*(lod<2)-(lod==2)*.02
    f=grid(n,n,True);ct=v[f].mean(1);f=f[[keep(a[0],a[2])for a in ct]]
    if len(f):
        t=v[f[0]];f=f if np.cross(t[1]-t[0],t[2]-t[0])[1]>0 else f[:,::-1];m.add(v,f,.95,.4)
# ---- carved parapet stone: an ember in a ring of ripples, on both faces
def emb(q,h):
    y,z=q[:,1]+.03,q[:,2];r=np.hypot(y,z);a=np.arctan2(z,y);side=sm(h[0]*.6,h[0]*.9,np.abs(q[:,0]));o=.055*sm(.052,.020,np.abs(r-.305))
    fl=np.hypot(z*(1.25+1.5*np.clip(y,0,1)),(y-.01)*.88);o+=.085*sm(.185,.12,fl)-.060*sm(.075,.035,np.hypot(z*1.5,y+.05))
    o+=.045*sm(.15,.55,np.cos((np.abs(z)-.44)*math.tau/.135))*sm(.38,.42,np.abs(z))*sm(.68,.65,np.abs(z))*sm(.32,.27,np.abs(y+.02));o-=.03*sm(.33,.36,r)*sm(.40,.37,np.abs(z))*sm(.36,.3,np.abs(y));return o*side
def parapet(m,lod,keep,seed):
    rg=np.random.default_rng(seed)
    for s in(-1,1):
        for i in range(4):
            z=-T/2+(i+.5)*1.5
            if not keep(s*2.6,z):continue
            block(m,(s*3.26,.02,z),(.66,.34,1.48),(2,1,0)[lod],.05,.02,.6,skip=(3,));k=rg.random();H=.80
            if k<.10:# broken away
                for j in range(3 if lod<2 else 0):block(m,(s*3.25+rg.normal(0,.05),.27+rg.uniform(0,.05),z+(j-1)*.42),(rg.uniform(.3,.44),rg.uniform(.2,.42),rg.uniform(.3,.42)),(2,1,0)[lod],.05,.03,1.2,mt=rot('y',rg.normal(0,.15)))
                continue
            block(m,(s*3.26,.17+H/2,z),(.40,H,1.43),((1,20,36),(1,2,4),(1,1,3))[lod],.05,.012,.5 if lod==0 else 0,rel=emb if lod==0 else None,tint=rg.uniform(.35,.8),mt=rot('y',rg.normal(0,.012))@rot('z',rg.normal(0,.018)))
            v=m.v[-1];y=v[:,1]-.17;u=(v[:,2]-z)/.72;v[:,1]=.17+y*(1-np.clip(y/H,0,1)*.30*np.clip(np.abs(u),0,1)**2.4)
def under(m,lod,keep):
    for s in(-1,1):
        for i in range(4):
            q=-T/2+(i+.5)*T/4
            if keep(s*2.6,q):
                block(m,(s*3.10,-.40,q),(1.05,.44,T/4-.02),(2,1,0)[lod],.05,.03,.7);block(m,(s*2.95,-.86,q),(1.0,.46,T/4-.03),(2,1,0)[lod],.06,.03,.7)
                if lod<2:block(m,(s*3.42,-.84,q),(.42,.42,.40),1,.06,.03,.5);block(m,(s*3.30,-1.18,q),(.36,.3,.34),1,.06,.03,.5)
def base(m,keep=lambda x,z:True):
    for i in range(3):
        for j in range(3):
            c=((i-1)*2.,-.85,(j-1)*2.)
            if keep(c[0],c[2]):block(m,c,(2.02,1.15,2.02),2,.12,.07,.8,skip=(2,))
def road(seed,lod=0,keep=lambda x,z:True):
    m=M();paving(m,seed,lod,keep);parapet(m,lod,keep,seed);under(m,lod,keep);rg=np.random.default_rng(seed+50)
    if lod==0:
        for i in range(34):
            x=math.copysign(rg.uniform(1.5,2.85),rg.normal());z=rg.uniform(-2.9,2.9)
            if keep(x,z):k=rg.uniform(.02,.075);block(m,(x,.02+k*.3,z),(k*1.6,k,k*1.2),1,k*.35,.008,1.2,mt=rot('y',rg.random()*6))
    return m
for i in range(4):m=road(i);base(m);P.put(f'hroad{i}',finish(m,40,1.2,mossy=damp(.5,.35)))
for i in range(2):P.put(f'hroadL{i}',finish(road(i,1),20,1.2,mossy=damp(.5,.35)))
P.put('hroadM',finish(road(0,2),12,1.2,mossy=damp(.5,.35)))
jag=lambda x:.22*math.sin(x*3.1)+.15*math.sin(x*7.7)
def debris(m,n,f):
    for i in range(n):block(m,f(),g.uniform(.25,.65,3),2,.08,.05,1,mt=rot('y',g.random()*3)@rot('x',g.normal(0,.3)))
k=lambda x,z:abs(z)>1.75+jag(x)*(1 if z>0 else-1);m=road(6,0,k);base(m,lambda x,z:abs(z)>1.9)
for s in(-1,1):debris(m,16,lambda:(g.uniform(-2.8,2.8),g.uniform(-1.5,-.3),s*g.uniform(1.75,2.1)))
P.put('hgap',finish(m,40,1.2,mossy=damp(.5,.35)))
for nm,two in(('hholeA',1),('hholeB',0)):
    lim=.88 if two else-.86;k=lambda x,z,l=lim:x>l or abs(z)>2.5;m=road(7+two,0,k)
    for i in range(3):block(m,((lim+3)/2+.1,-.85,(i-1)*2.),(3-lim,1.15,2.02),2,.12,.07,.8)
    debris(m,14,lambda:(lim+g.uniform(-.12,.1),g.uniform(-1.4,-.35),g.uniform(-2.5,2.5)))
    for s in(-1,1):debris(m,6,lambda:(g.uniform(-2.9,lim),g.uniform(-1.3,-.3),s*2.62))
    P.put(nm,finish(m,40,1.2,mossy=damp(.5,.35)))
# ---- the Ember Gate. Front face at z=0 looking down the road (-z), tunnel running back to z=9.
def disc(m,at,r,cut=56):# the great seal: ember, ripples and rays, with a live coal at its heart
    n,s=cut,100;A,Q=np.meshgrid(np.linspace(0,math.tau,s+1),np.linspace(1,0.004,n),indexing='ij');y=np.cos(A)*Q;x=np.sin(A)*Q;h=.10*sm(.05,.02,np.abs(Q-.95))+.055*sm(-.2,.3,np.sin(Q*46))*sm(.44,.47,Q)*sm(.72,.70,Q)+.07*sm(.1,.5,np.cos(A*20))*sm(.74,.76,Q)*sm(.90,.88,Q);fl=np.hypot(x*(1.3+1.5*np.clip(y,0,1)),y*.9-.02);h+=.16*sm(.36,.24,fl)-.12*sm(.17,.12,np.hypot(x*1.35,y+.06));h-=.30*(Q>.985)
    v=np.stack([x*r,y*r,-h*r*.8+0*x],-1).reshape(-1,3);v+=(0,0,1)*(.02*fbm(v*3,5,4))[:,None];f=grid(s,n-1);t=v[f[len(f)//2]];f=f if np.cross(t[1]-t[0],t[2]-t[0])[2]<0 else f[:,::-1];m.add(v+at,f,0,.8)
    a=np.linspace(0,math.tau,33);v=[(0,-.06*r,0)]+[(math.sin(b)*.135*r,-.06*r+math.cos(b)*.17*r,0)for b in a];f=np.array([(0,i,i+1)for i in range(1,33)]);v=np.array(v)+at+(0,0,-.055*r);t=v[f[0]];f=f if np.cross(t[1]-t[0],t[2]-t[0])[2]<0 else f[:,::-1];m.add(v,f,0,.5,GLOW)
def column(m,h,at,r=.42):
    p=[(r*1.5,0),(r*1.5,.2),(r*1.28,.24),(r*1.36,.34),(r*1.12,.42)]+[(r*(1.04-.12*(y/h))*(1-.06*sm(.06,.0,abs((y-.45)%1.6-.05))),y)for y in np.arange(.45,h-.1,.12)];lathe(m,p,72,at,flute=18,fd=.09,rough=.018,seed=5);lathe(m,[(r*.95,h-.12),(r*1.02,h-.04),(r*.98,h),(r*1.35,h+.18),(r*1.5,h+.34),(r*1.42,h+.4)],44,at,rough=.012,seed=6);block(m,(at[0],at[1]+h+.52,at[2]),(r*3.3,.26,r*3.3),3,.04,.012,.5)
m=M();ar=3.15;sp=3.3
inside=lambda x,y,p=.25:abs(x)<ar+p and(y<sp or math.hypot(x,y-sp)<ar+p)
y=-.4;i=0
while y<8.3:# front masonry, stepping back as it climbs
    h=g.uniform(.52,.70);W=7.4-.12*i;x=-W-(i%2)*.4
    while x<W:
        w=g.uniform(.85,1.6);a=max(x,-W);b=min(x+w,W);c=(a+b)/2
        if b-a>.3 and not inside(c,y+h/2,.62 if y>sp-1 else .1):block(m,(c,y+h/2,.55+g.normal(0,.03)+.02*i),(b-a-.03,h-.03,1.3),1,.05,.025,.6)
        x+=w
    y+=h;i+=1
for i in range(15):a=(i+.5)/15*math.pi;block(m,(math.cos(a)*(ar+.42),sp+math.sin(a)*(ar+.42),.30),(.92,.80,1.35+.2*(i==7)),(3,3,2),.06,.02,.5,mt=rot('z',a-math.pi/2)@rot('y',0)if 0 else rot('z',a))
for i in range(23):a=(i+.5)/23*math.pi;block(m,(math.cos(a)*(ar+1.02),sp+math.sin(a)*(ar+1.02),.02),(.24,.50,.7),1,.05,.012,.3,mt=rot('z',a))
for s in(-1,1):
    for i in range(5):block(m,(s*(ar+.42),.32+i*.60,.30),(.92,.58,1.4),(4,3,3),.05,.02,.5)
    for xx in(4.75,6.45):
        block(m,(s*xx,.35,-.75),(1.5,1.1,1.5),3,.07,.03,.6);block(m,(s*xx,1.0,-.75),(1.25,.24,1.25),3,.05,.02,.5);column(m,6.1,(s*xx,1.1,-.75),.46)
    block(m,(s*5.6,8.0,-.55),(3.7,.5,1.9),(6,1,2),.06,.025,.7)
for j,(w,h,d)in enumerate(((7.75,.42,1.9),(7.2,.55,1.5),(7.5,.32,1.75))):# entablature with dentils
    yy=8.42+sum((.42,.55,.32)[:j])+h/2;n=int(w*2/1.5)
    for i in range(n):block(m,((i+.5-n/2)*(2*w/n),yy,.35-(d-1.5)*.5),(2*w/n-.03,h-.02,d),2,.05,.02,.7)
for i in range(27):block(m,((i-13)*.53,9.18,-.68),(.27,.30,.34),1,.04,.01,.4)
for i in range(8):# stepped crown
    W=6.2-i*.66;n=max(3,int(W*2/1.25));yy=9.98+i*.56
    for q in range(n):
        x=(q+.5-n/2)*(2*W/n)
        if i>5 and g.random()<.3:continue
        if math.hypot(x,yy-10.7)<1.85:continue
        block(m,(x,yy,.55+i*.05),(2*W/n-.03,.54,1.5),1,.05,.025,.8)
for i in range(22):a=i/22*math.tau;block(m,(math.cos(a)*2.12,10.7+math.sin(a)*2.12,-.05),(.42,.57,.9),2,.05,.015,.4,mt=rot('z',a))
disc(m,np.array((0,10.7,-.28)),1.95)
for zz in range(7):# tunnel vault
    for i in range(13):a=(i+.5)/13*math.pi;block(m,(math.cos(a)*(ar+.35),sp+math.sin(a)*(ar+.35),1.7+zz*1.25),(.8,.86,1.22),1,.06,.03,.5,mt=rot('z',a))
    for s in(-1,1):
        for i in range(5):block(m,(s*(ar+.35),.32+i*.60,1.7+zz*1.25),(.8,.58,1.22),1,.06,.03,.5)
    for i in range(5):block(m,((i-2)*1.28,-.2,1.2+zz*1.25),(1.25,.42,1.22),2,.05,.015,.4)
for q in(-1,1):# solid core behind the facing stones
    block(m,(q*5.25,3.7,4.9),(3.7,8.8,9.2),0,tint=.1);block(m,(q*5.2,4.,.75),(3.0,8.6,.5),0,tint=.1)
block(m,(0,8.35,5.0),(8,1.7,9.2),0,tint=.1);block(m,(0,10.8,.8),(7.,4.6,.7),0,tint=.1)
for i in range(5):block(m,((i-2)*1.4,3.2,10.6),(1.5,7.4,.6),0)
for i in range(26):# foundation dropping into the cloud
    for x in np.arange(-6.6,6.7,2.2):block(m,(x+(i%2)*.3,-.9-i*.95,.4),(2.15,.92,2.4),0,.07,.05,.5)
for i in range(34):# vines over the brow
    x=g.uniform(-7,7);L=g.uniform(.8,3.2);y0=8.45 if abs(x)>3.6 else sp+math.sqrt(max(.1,(ar+.9)**2-x*x))-.1;z=-1.5 if abs(x)>3.7 else-.42;tube(m,spline([(x,y0+.4,z+.5),(x,y0+.1,z),(x+g.normal(0,.08),y0-L*.5,z+.04),(x+g.normal(0,.14),y0-L,z+.1)],14),np.linspace(g.uniform(.02,.05),.007,14),5,BARK,.45,g.random())
P.put('egate',finish(m,40,2.6,mossy=lambda v,n,ao:damp(.6,.9)(v,n,ao)*sm(5,2,v[:,2])))
# ---- lantern arch: two stone tusks leaning together over the road, a bronze lantern between them
def lantern(m,at,s=1.):
    at=np.array(at,float);L=lambda pr,mat,**k:lathe(m,[(r*s,y*s)for r,y in pr],28,at,mat=mat,rough=.003,**k)
    L([(.05,.98),(.09,.92),(.10,.84),(.30,.70),(.47,.60),(.50,.56),(.44,.54)],BRONZE);L([(.30,-.06),(.46,.0),(.48,.06),(.40,.09)],BRONZE);L([(.10,-.34),(.05,-.28),(.12,-.18),(.28,-.08),(.30,-.04)],BRONZE);L([(.20,.09),(.30,.22),(.31,.36),(.22,.50),(.1,.54)],GLOW)
    for a in np.arange(6)*math.tau/6:tube(m,[at+np.array((math.cos(a)*r,y,math.sin(a)*r))*s for r,y in((.42,.05),(.45,.3),(.42,.57))],.026*s,6,BRONZE,0,.5,.02)
def chain(m,a,b,n):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/n
    for i in range(n):
        c=a+d*(i+.5);tube(m,[c+(math.cos(t)*(.055 if i%2 else 0),math.sin(t)*.62*abs(d[1]),math.cos(t)*(0 if i%2 else .055))for t in np.linspace(0,math.tau,11)],.018,5,BRONZE,0,.5,.01)
def tusk(m,s,upto):
    c=spline([(s*4.35,-1.2,0),(s*4.75,1.5,0),(s*4.6,4.6,0),(s*3.4,7.3,0),(s*1.7,8.9,0),(s*.25,9.5,0)],22);n=len(c)
    for i in range(int(n*upto)-1):
        a,b=c[i],c[i+1];d=b-a;L=np.hypot(d[0],d[1]);k=1-i/n*.52;an=math.atan2(d[1],d[0])-math.pi/2
        if upto<1 and i==int(n*upto)-2:an+=.12
        block(m,(a+b)/2,(1.25*k,L-.02,1.35*k),(4,3,4)if i%4 else(5,3,5),.07,.022,.6,mt=rot('z',an))
        if i%4==2:
            block(m,(a+b)/2,(1.36*k,.16,1.46*k),3,.03,.008,.0,mat=BRONZE,mt=rot('z',an))
    for i in range(24):block(m,(s*(4.5+.0*i),-1.9-i*1.05,0),(1.8+.02*i,1.02,1.9+.02*i),0,.07,.05,.5)
    for i in range(6):block(m,(s*4.35+g.normal(0,.4),-.55+g.uniform(0,.2),g.choice([-1,1])*g.uniform(.6,1.)),g.uniform(.4,.8,3),2,.08,.04,1,mt=rot('y',g.random()*3))
m=M();tusk(m,-1,1);tusk(m,1,1);block(m,(0,9.62,0),(1.2,.9,1.),5,.09,.025,.7);chain(m,(0,9.2,0),(0,7.2,0),14);lantern(m,(0,6.2,0),1.05)
P.put('larch',finish(m,36,2,mossy=damp(.5,.8)))
m=M();tusk(m,-1,.98);tusk(m,1,.55);chain(m,(-.55,9.1,0),(-.55,7.6,0),11);lantern(m,(-.55,6.6,0),1.05)
for i in range(5):block(m,(4.9+g.uniform(-.2,1.2),-.75+i*.1,g.uniform(-1.6,1.6)),g.uniform(.6,1.1,3),3,.1,.04,1.2,mt=rot('y',g.random()*3)@rot('z',g.normal(0,.5)))
P.put('larchb',finish(m,36,2,mossy=damp(.5,.8)))
# ---- fire beacon: a banded obelisk with a burning bronze cage
def band(q,h):return .030*sm(-.2,.2,np.sin(q[:,1]*26))*sm(.40,.36,np.abs(q[:,1]))
m=M()
for i in range(22):block(m,(0,-1.6-i*1.1,0),(1.5+.03*i,1.07,1.5+.03*i),0,.07,.05,.5)
block(m,(0,-.55,0),(1.7,1.0,1.7),3,.08,.03,.7);block(m,(0,.15,0),(1.4,.4,1.4),3,.06,.02,.6)
y=.35
for i in range(9):h=.78;w=1.06-.062*i;ca=i%3==1;block(m,(0,y+h/2,0),(w,h-.015,w),(12,24,12)if ca else(3,3,3),.05,.015,.6 if not ca else .2,rel=band if ca else None);y+=h
block(m,(0,y+.10,0),(.86,.2,.86),3,.05,.015,.4,mat=BRONZE);lathe(m,[(.20,.2),(.34,.28),(.50,.46),(.54,.6),(.50,.58),(.42,.48),(.05,.44)],32,(0,y,0),mat=BRONZE,rough=.004)
for i in range(16):a=g.random()*6;r=g.uniform(0,.36);block(m,(math.cos(a)*r,y+.54+g.uniform(0,.1),math.sin(a)*r),g.uniform(.1,.2,3),1,.03,.02,1,mat=GLOW,mt=rot('y',a))
for a in np.arange(6)*math.tau/6:tube(m,spline([(math.cos(a)*.52,y+.55,math.sin(a)*.52),(math.cos(a)*.60,y+1.0,math.sin(a)*.60),(math.cos(a)*.34,y+1.5,math.sin(a)*.34),(0,y+1.75,0)],10),.028,6,BRONZE,0,.5,.02)
P.put('beacon',finish(m,36,1.6,mossy=damp(.5,.6)))
# ---- gatehouse: two round towers under green copper roofs, a broken wall-walk across the road
def rtower(m,x,z,r,top,seed,roof=1):
    rg=np.random.default_rng(seed);y=-.6;i=0
    while y<top:
        h=.62;n=int(r*math.tau/1.05)
        for k in range(n):
            a=(k+(i%2)*.5)/n*math.tau;win=abs(((a-math.pi*.5*(1+(int(y/3)%3))+math.pi)%math.tau)-math.pi)<.24 and 1.0<(y%3.3)<2.6
            if win or(not roof and y>top-1.8 and math.sin(a*2+seed)>.1+(top-y)*.45):continue
            block(m,(x+math.cos(a)*r,y+h/2,z+math.sin(a)*r),(.62,h-.025,r*math.tau/n-.03),1,.05,.03,.6,mt=rot('y',-a))
        y+=h;i+=1
    lathe(m,[(r-.24,-.6),(r-.24,top)],24,(x,0,z),rough=.01,tint=.05)
    for k in range(int(r*8)):a=k/int(r*8)*math.tau;block(m,(x+math.cos(a)*(r+.22),top+.02,z+math.sin(a)*(r+.22)),(.5,.34,.36),1,.05,.015,.4,mt=rot('y',-a))
    pr=[]
    for i in range(42):y=-26.6+i*.62;pr+=[(r+.36,y),(r+.38,y+.05),(r+.38,y+.53),(r+.36,y+.58),(r+.27,y+.60)]
    lathe(m,pr,30,(x,0,z),rough=.05,seed=seed,tint=.4)
    if roof:
        H=r*1.9;nr=11
        for i in range(nr):# overlapping copper scales
            q0=(r+.62)*(1-i/nr)**.86;yy=top+.2+H*(i/nr)**1.12;y1=top+.2+H*((i+1.35)/nr)**1.12;q1=(r+.62)*max(0,1-(i+1.35)/nr)**.86;n=max(7,int(q0*math.tau/.50))
            for k in range(n):
                a=(k+(i%2)*.5)/n*math.tau;w=q0*math.tau/n*.56;t=np.array((-math.sin(a),0,math.cos(a)));o=np.array((math.cos(a),0,math.sin(a)));c=np.array((x,0,z));V=[]
                for u,lift in((0,.10),(.18,.085),(.6,.05),(1,.01)):
                    q=q0+(q1-q0)*u;yv=yy+(y1-yy)*u;ww=w*(.62 if u==0 else 1)*(q/q0*.35+.65)
                    for s in(-1,-.4,.4,1):V.append(c+o*(q+lift+.04*(1-s*s))+t*ww*s+(0,yv+lift*.6,0))
                m.add(V,grid(3,3,True)if 1 else 0,0,rg.random(),BRONZE)
        lathe(m,[(.28,0),(.2,.15),(.10,.3),(.16,.5),(.17,.62),(.05,.8),(.03,1.5),(.004,1.7)],18,(x,top+H+.05,z),mat=BRONZE,rough=.004)
m=M();rtower(m,-5.75,0,2.05,8.6,1);rtower(m,5.75,.3,2.05,7.3,2,0)
for s in(-1,1):
    for i in range(9):block(m,(s*3.95,.1+i*.6,0),(1.3,.58,2.),2,.05,.025,.6)
for i in range(13):a=(i+.5)/13*math.pi;block(m,(math.cos(a)*3.65,5.0+math.sin(a)*1.9,0),(.86,.82,2.),(3,3,3),.06,.025,.5,mt=rot('z',math.atan2(math.sin(a)*1.75,math.cos(a))))
for j in range(3):
    for i in range(8):
        x=(i-3.5)*.98
        if j==0 and abs(x)<2.2:continue
        if j==2 and(i%2 or x>1.4):continue
        if j==1 and x>2.6:continue
        block(m,(x,6.75+j*.66,0),(.95,.64,1.7 if j<2 else .6),2,.05,.025,.8)
def seal(q,h):r=np.hypot(q[:,0],q[:,1]);return .05*sm(-.2,.2,np.sin(r*24))*sm(.56,.52,r)*sm(.2,.3,np.abs(q[:,2]))
block(m,(0,7.05,-.35),(1.3,1.25,1.5),(26,26,3),.10,.02,.4,rel=seal)
P.put('gatehouse',finish(m,32,2.4,mossy=damp(.6,.9)))
# ---- crags that shoulder up beside the road, and small things people left behind
def crag(seed,H,r,n,s):
    A=np.linspace(0,math.tau,s+1);V=[]
    for y in np.linspace(0,1,n):q=r*(.35+.75*sm(0,.62,y)-.95*sm(.78,1.03,y)**1.3);V.append(np.stack([np.cos(A)*q,np.full(s+1,y*H),np.sin(A)*q*.9],-1))
    v=np.concatenate(V);k=v/r;o=nz(v*(1,0,1));a=fbm(k*(1.3,.6,1.3),seed,4);c=1-np.abs(fbm(k*(2.6,1.5,2.6)+9,seed+1,4))*3.;b=v[:,1]/r*3.+1.4*fbm(k*1.1,seed);fr=b-np.floor(b);led=sm(0,.12,fr)*(1-fr)
    v=v+o*(r*(.42*a+.14*c+.10*led+.07*fbm(k*(9,6,9),seed+3,4)))[:,None];v[:,1]+=r*.16*fbm(k*2.4,seed+4,4)*sm(.5,1,v[:,1]/H);v[s::s+1]=v[0::s+1]
    R0=v[-(s+1):];ce=R0[:-1].mean(0)+(0,r*.05,0);cap=[]# close the top, so it holds when seen from above
    for t in np.linspace(0,1,9)[1:]:w=R0+(ce-R0)*t;w[:,1]+=r*.10*fbm(w/r*2.4,seed+6,4)*math.sin(math.pi*min(1,t*1.0))+r*.05*math.sin(math.pi*t);w[-1]=w[0];cap.append(w)
    v=np.concatenate([v,*cap]);m=M();m.add(v,grid(n-1+len(cap),s,False),0,.6);return m
for i,(H,r)in enumerate(((19,5.2),(15,4.2),(24,6.5))):P.put(f'crag{i}',finish(crag(80+i,H,r,90,84),16,3,mossy=lambda v,n,ao:sm(.35,.85,n[:,1]+.4*fbm(v*.5,5))*.9+sm(.1,.5,fbm(v*(.4,.15,.4),8))*.5))
def rip(q,h):
    x=(q[:,0]+3)%1.5-.75;r=np.hypot(x,q[:,2]*1.0);o=.030*sm(-.2,.3,np.sin(r*27))*sm(.60,.57,r)+.018*sm(.03,.01,np.abs(np.abs(q[:,2])-.62));return o*sm(0,.04,q[:,1])
m=M();block(m,(0,-.06,0),(5.7,.22,1.5),(96,1,30),.03,.006,.8,rel=rip,tint=.75);P.put('sill',finish(m,30,.4,mossy=damp(.5,.15)))
def jar(m,at,s,mt=None,cut=None,sd=1):
    q=M();pr=spline([(.09,0),(.15,.03),(.25,.20),(.27,.34),(.20,.50),(.11,.58),(.10,.64),(.145,.69),(.135,.70),(.08,.63)],34)*s;pr[:,0]*=1+.03*np.sin(pr[:,1]/s*60)*(pr[:,1]/s>.24)*(pr[:,1]/s<.42);lathe(q,pr,36,rough=.004,tint=1.,cut=cut,seed=sd)
    for a in(-1,1):tube(q,spline([(a*.11*s,.61*s,0),(a*.24*s,.60*s,0),(a*.235*s,.44*s,0)],10),.022*s,7,STONE,0,1.,.03)
    m.join(q,mt,at)
m=M();jar(m,(0,0,0),1.15);jar(m,(.42,0,.28),.8,rot('y',1.));jar(m,(-.30,.17,.52),.95,rot('y',.6)@rot('z',1.42),sd=4)
for i in range(7):a=g.random()*6;block(m,(math.cos(a)*.5,.03,.3+math.sin(a)*.45),(g.uniform(.08,.18),.025,g.uniform(.06,.14)),1,.01,.004,1.4,tint=1.,mt=rot('y',a)@rot('x',g.normal(0,.2)))
P.put('jars',finish(m,40,.6))
P.save('start')
