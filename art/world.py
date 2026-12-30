import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=Pack();T=6.;LX=(-1.7,0,1.7)
damp=lambda a=.55,up=.5:(lambda v,n,ao:sm(.62,.25,ao)*a+sm(.0,.5,fbm(v*.55+3,8,4)+(n[:,1]-.6)*.25)*sm(.2,.8,n[:,1])*up)
def road(keep=lambda x,z:True,seed=0,lod=0,kerb=(1,1)):
    global R
    m=M();z=-T/2
    for r in range(5):
        d=T/5;x=-2.95;
        while x<2.9:
            w=min(R.uniform(.85,1.55),2.95-x)
            if 2.95-x-w<.5:w=2.95-x
            cx=x+w/2;cz=z+d/2
            if keep(cx,cz):block(m,(cx,-.21+R.normal(0,.012),cz),(w-.035,.42,d-.035),(4,1,0)[lod],.045,.012,.35,mt=rot('x',R.normal(0,.008))@rot('z',R.normal(0,.008)),skip=(3,))
            x+=w
        for s in(-1,1):
            if kerb[(s+1)//2]and keep(s*2.6,z+d/2)and R.random()>.13:
                h=R.choice([.34,.34,.52,.42]);block(m,(s*3.2,h/2-.3+.1,z+d/2),(.5,h+.4,d-.03),(3,1,0)[lod],.06,.025,.8,skip=(3,))
        z+=d
    # mortar bed and the carved cornice under the deck
    zs=np.linspace(-T/2,T/2,13)
    for a,b in zip(zs[:-1],zs[1:]):
        for x0,x1 in zip(np.linspace(-3,3,9)[:-1],np.linspace(-3,3,9)[1:]):
            if keep((x0+x1)/2,(a+b)/2):m.add([(x0,-.075,a),(x1,-.075,a),(x1,-.075,b),(x0,-.075,b)],[(0,2,1),(0,3,2)],.9,.3)
    for s in(-1,1):
        for i in range(4):
            q=-T/2+(i+.5)*T/4
            if keep(s*2.6,q):block(m,(s*3.05,-.68,q),(1.1,.5,T/4-.02),(3,1,0)[lod],.05,.03,.7);block(m,(s*3.22,-1.08,q),(.5,.36,.55),(1,1,0)[lod],.05,.03,.5)
    if lod<1:
        for i in range(26): # rubble and fallen chips
            x,q=R.uniform(-3,3),R.uniform(-T/2,T/2);x=math.copysign(abs(x)**.5*3**.5,x)
            if keep(x,q):k=R.uniform(.03,.10);block(m,(x,k*.25,q),(k*1.5,k,k*1.2),1,k*.35,.01,1.2,mt=rot('y',R.random()*6))
    return m
def slabbase(m,keep=lambda x,z:True):# solid mass of the bridge deck
    for i in range(3):
        for j in range(3):
            c=((i-1)*2.,-.95,(j-1)*2.)
            if keep(c[0],c[2]):block(m,c,(2.02,1.05,2.02),2,.12,.07,.8,skip=(2,))
for i in range(4):
    m=road();slabbase(m);P.put(f'road{i}',finish(m,48,1.2,mossy=damp()))
for i in range(2):m=road(lod=1);P.put(f'roadL{i}',finish(m,24,1.2,mossy=damp()))
m=road(lod=2);P.put('roadM',finish(m,16,1.2,mossy=damp()))
jag=lambda x:.22*math.sin(x*3.1)+.15*math.sin(x*7.7)
k=lambda x,z:abs(z)>1.75+jag(x)*(1 if z>0 else-1);m=road(k);slabbase(m,lambda x,z:abs(z)>1.9)
for s in(-1,1):
    for i in range(16):block(m,(R.uniform(-2.8,2.8),R.uniform(-1.6,-.3),s*R.uniform(1.75,2.1)),R.uniform(.3,.75,3),2,.08,.05,1,mt=rot('y',R.random()*3)@rot('x',R.normal(0,.3)))
P.put('gap',finish(m,48,1.2,mossy=damp()))
for nm,side in(('holeA',(0,1)),('holeB',(0,)),):# only some lanes left standing
    lim=.88 if len(side)==2 else -.86;k=lambda x,z,l=lim:x>l or abs(z)>2.5;m=road(k)
    for i in range(3):block(m,((lim+3)/2+.1,-.95,(i-1)*2.),(3-lim,1.05,2.02),2,.12,.07,.8)
    for i in range(14):block(m,(lim+R.uniform(-.12,.1),R.uniform(-1.5,-.35),R.uniform(-2.5,2.5)),R.uniform(.25,.6,3),2,.07,.05,1,mt=rot('y',R.random()*3))
    for s in(-1,1):
        for i in range(6):block(m,(R.uniform(-2.9,lim),R.uniform(-1.4,-.3),s*2.62),R.uniform(.3,.7,3),2,.07,.05,1)
    P.put(nm,finish(m,48,1.2,mossy=damp()))
# aqueduct arch and pier below the deck, one per tile
def arch(lod):
    m=M();c=0 if lod else 1;n=11
    for i in range(n):
        a=(i+.5)/n*math.pi;r=2.35
        for s in(-1,1):block(m,(s*2.45,-3.9+math.sin(a)*(r+.38),-3+3+math.cos(a)*(r+.38)),(1.0,.78,.72),c,.06,.03,.5,mt=rot('x',-a+math.pi/2))
    for s in(-1,1):
        for y in range(4):
            for q in np.arange(-2.6,2.7,.87):
                yy=-1.5-y*.72
                if math.hypot(yy+3.9,q)>2.95:block(m,(s*2.4,yy,q),(.9,.7,.85),c,.05,.03,.4)
    for s in(-1,1):# soffit
        pass
    A=np.linspace(0,math.pi,13);m.add([(x,-3.9+math.sin(a)*2.38,math.cos(a)*2.38)for a in A for x in(-2.4,2.4)],[t for i in range(12)for t in((i*2,i*2+1,i*2+3),(i*2,i*2+3,i*2+2))],.3,.4)
    y=-4.;i=0
    while y>-27:
        h=.85;o=(i%2)*.4
        for z in(-3,3):
            for s in(-1,1):
                for q in((-.0,1.1),):block(m,(s*(2.0+o*.35),y-h/2,z),(1.95+o*.7,h-.03,1.3),c,.07,.04,.5)
            block(m,(0,y-h/2,z),(2.2,h-.03,1.24),c,.06,.04,.3)
        y-=h;i+=1
    for z in(-3,3):block(m,(0,-15.6,z),(5.2,22.6,1.0),0,tint=.2,seed=1)# solid core, no light between the courses
    return m
for l,nm in((0,'arch'),(1,'archL')):P.put(nm,finish(arch(l),20 if l else 28,2.2,mossy=lambda v,n,ao:sm(.5,.2,ao)*.5+sm(-9,-24,v[:,1])*.7*sm(-.2,.3,fbm(v*.4,3))+sm(.25,.6,fbm(v*.4,9))*.5))
# landing platform where the road turns (9 m square)
m=M()
for i in range(7):
    for j in range(7):block(m,((i-3)*1.29,-.21+R.normal(0,.012),(j-3)*1.29),(1.25,.42,1.25),3,.05,.014,.4,skip=(3,))
A=lambda r:[(math.cos(a)*r,.0,math.sin(a)*r)for a in np.linspace(0,math.tau,41)]
m.add([(x,-.07,z)for x,z in((-4.5,-4.5),(4.5,-4.5),(4.5,4.5),(-4.5,4.5))],[(0,2,1),(0,3,2)],.9)
for i in range(4):
    for j in range(4):
        if 0 in(i%3,j%3):block(m,((i-1.5)*2.26,-1.1,(j-1.5)*2.26),(2.24,1.3,2.24),1,.1,.06,.7);
for k in range(30):
    y=-2.2-k*.9
    if y<-27:break
    for i in range(4):
        for a in(0,1):
            for s in(-1,1):p=[(i-1.5)*1.9,y,s*3.4];p=p if a else[p[2],y,p[0]];block(m,p,(1.86,.87,1.)if a else(1.,.87,1.86),0,.07,.04,.5)
P.put('plaza',finish(m,36,1.5,mossy=damp()))
# walls either side: coursed masonry with windows and ragged tops (inner face at x=-3.5)
def wall(top,win,seed,rel=0,lod=0):
    m=M();y=-.4;i=0;under=[(-9,9)]
    while y<6.2:
        h=R.uniform(.46,.62);z=-T/2-(i%2)*.4;row=[]
        while z<T/2:
            w=R.uniform(.8,1.5);a=max(z,-T/2);b=min(z+w,T/2);q=(a+b)/2
            sup=sum(max(0,min(b,d)-max(a,c))for c,d in under)
            if b-a>.15 and y+h*.5<top(q)and not win(q,y+h/2)and(sup>.55*(b-a)or(win(0,2)and y>3)):row.append((a,b));block(m,(-3.95+R.normal(0,.018),y+h/2,q),(.9,h-.025,b-a-.025),0 if lod else 3,.045,.022,.6,skip=()if a>-3 and b<3 else())
            z+=w
        y+=h;i+=1;under=row
    return m
nw=lambda z,y:False;ww=lambda z,y:abs(z)<.85 and 1.1<y<3.1
tops=[lambda z:3.3+1.1*math.sin(z*.9+1)+.4*math.sin(z*3),lambda z:4.8+.4*math.sin(z*2),lambda z:1.9+1.5*math.sin(z*.8-1.4),lambda z:1.1+.5*math.sin(z*2.3)]
def roots(m,n,seed,x=-3.42,h=4,drop=1):
    g=np.random.default_rng(seed)
    for i in range(n):
        z=g.uniform(-2.8,2.8);p=[(x-.5,h+g.uniform(-.3,.4),z)];y=h;z0=z
        while y>.1:y-=g.uniform(.5,.9);z0+=g.normal(0,.28);p.append((x+.05+g.uniform(0,.07),max(y,-.05),z0))
        p.append((x+g.uniform(.3,.6),-.03,z0+g.normal(0,.5)));r=g.uniform(.035,.12);s=spline(p,34);tube(m,s,np.linspace(r,r*.35,34),7,BARK,.25,g.uniform(.2,.8),.2,seed+i)
for i,(t,w)in enumerate(zip(tops,(nw,ww,nw,nw))):
    m=wall(t,w,i)
    if i==1:
        block(m,(-3.9,3.3,0),(1.12,.38,2.5),3,.06,.02,.4);block(m,(-3.86,1.,0),(1.1,.2,2.2),3,.05,.02,.4)
        for s in(-1,1):block(m,(-3.9,2.1,s*1.02),(1.05,2.,.26),3,.05,.02,.4)
    if i in(0,1):roots(m,8,20+i,h=3.2 if i==0 else 4.6)
    P.put(f'wall{i}',finish(m,40,1.4,mossy=damp(.6,.9)))
for i,(t,v)in enumerate(zip(tops,(nw,ww,nw,nw))):P.put(f'wallL{i}',finish(wall(t,v,i,lod=1),16,1.4,mossy=damp(.6,.9)))
# carved frieze wall: an original ember-and-ripple relief
def relief(q,h):
    y,z=q[:,1],q[:,2];o=np.zeros(len(q));front=sm(.3,.42,q[:,0])
    r=np.hypot(y-.1,z);a=np.arctan2(z,y-.1);o+=.055*sm(-.25,.25,np.sin(r*13-1.2))*sm(1.5,1.4,r)*sm(.3,.36,r);o+=.13*sm(.30,.18,np.hypot((y-.1)*.72-.02,z*1.25)+.05*np.abs(z))
    o+=.05*sm(.1,.5,np.cos(a*16))*sm(1.42,1.48,r)*sm(1.82,1.74,r);o-=.06*sm(.05,.02,np.abs(np.abs(y)-1.87));zz=(z+3)%1.5-.75;o+=.05*sm(1.5,1.7,np.abs(z))*sm(-.1,.2,np.sin(np.hypot(zz,y*1.)*17))*sm(1.75,1.7,np.abs(y));return o*front
m=M();block(m,(-3.95,2.1,0),(.9,4.1,5.96),(2,64,92),.06,.02,1.2,rel=relief,seed=4,tint=.6)
for i in range(4):block(m,(-3.9,4.4,(i-1.5)*1.5),(1.2,.5,1.46),3,.06,.03,.8);block(m,(-3.85,-.05,(i-1.5)*1.5),(1.15,.45,1.46),3,.06,.03,.6)
P.put('frieze',finish(m,40,.7,mossy=damp(.7,.6),pw=1.3))
# columns
def col(m,h,at=(0,0,0),mt=None,cap=True,r=.42,cut=None):
    p=[(r*1.5,0),(r*1.5,.2),(r*1.28,.24),(r*1.36,.34),(r*1.12,.42)]
    ys=np.arange(.45,h-.1,.09);p2=[(r*(1.04-.12*(y/h))*(1-.05*sm(.05,.0,abs((y-.45)%1.35-.03))),y)for y in ys]+([(r*k,h-.12)for k in(.8,.62,.45,.3,.15)]if cut else[]);q=M();lathe(q,p,44,seed=2,rough=.012);lathe(q,p2,66,flute=22,fd=.10,rough=.018,cut=cut,seed=5)
    if cap:lathe(q,[(r*.95,h-.12),(r*1.02,h-.04),(r*.98,h),(r*1.35,h+.18),(r*1.5,h+.34),(r*1.42,h+.4)],44,rough=.012,seed=6);block(q,(0,h+.52,0),(r*3.3,.26,r*3.3),4,.04,.012,.5)
    m.join(q,mt,at);return m
P.put('column',finish(col(M(),4.6),40,.9,mossy=damp(.55,.7)))
def brk(p):
    lim=2.1+.35*np.sin(p[:,0]*5+1)+.45*p[:,2]+.2*vn(p*5,3);q=p.copy();q[:,1]=np.minimum(q[:,1],lim);return q
m=col(M(),3.2,cap=False,cut=brk)
for i in range(6):a=R.random()*6;block(m,(math.cos(a)*.85,.13,math.sin(a)*.8),R.uniform(.2,.42,3),2,.06,.03,1.2,mt=rot('y',a))
P.put('colbroke',finish(m,40,.9,mossy=damp(.55,.9)))
# ceremonial gate over the road
m=M()
for s in(-1,1):
    for i in range(6):block(m,(s*3.75,.45+i*.92,0),(1.15-.05*(i%2),.9,1.5-.06*(i%2)),4,.07,.025,.5)
    block(m,(s*3.7,5.7,0),(1.5,.35,1.9),5,.06,.02,.5)
n=13
for i in range(n):a=(i+.5)/n*math.pi;block(m,(math.cos(a)*3.55,5.85+math.sin(a)*2.0,0),(.92,.86,1.3+.3*(i==6)),4,.06,.025,.5,mt=rot('z',math.atan2(math.sin(a)*1.75,math.cos(a))-math.pi/2+0))
def rg(q,h):r=np.hypot(q[:,0],q[:,1]);return .06*sm(-.2,.2,np.sin(r*19))*sm(.72,.68,r)*(np.abs(q[:,2])>.1)
block(m,(0,8.75,0),(1.7,1.6,1.),(34,34,3),.12,.02,.5,rel=rg);roots(m,1,3)
for i in range(9):
    x=R.uniform(-3.2,3.2);y=5.7+2*math.sqrt(max(0,1-(x/3.6)**2))-.1;L=R.uniform(.5,1.5);z=R.uniform(-.7,.7);tube(m,spline([(x,y+.2,z),(x+.03,y-L*.5,z+.05),(x-.03,y-L,z)],10),np.linspace(.03,.008,10),5,BARK,.3)
P.put('gate',finish(m,40,1.4,mossy=damp(.55,.8)))
# obstacles --------------------------------------------------
m=M();col(m,6.,mt=rot('z',math.pi/2)@rot('y',.4),at=(3.05,.40,0),cap=False,r=.40)
for i in range(16):block(m,(R.uniform(-2.9,2.9),.08,R.choice([-1,1])*R.uniform(.4,.75)),R.uniform(.12,.36,3),2,.05,.02,1,mt=rot('y',R.random()*3))
P.put('log',finish(m,44,.9,mossy=damp(.6,.9)))# jump over
m=M()
for s in(-1,1):
    for i in range(3):block(m,(s*3.05,.36+i*.70,0),(.72,.69,.8),4,.06,.025,.7)
def ln(q,h):return .035*sm(-.2,.2,np.sin(q[:,0]*8.4))*sm(.05,.25,.42-np.abs(q[:,1]))*(np.abs(q[:,2])>.2)
block(m,(0,2.02,0),(6.9,.92,.78),(70,10,5),.07,.03,1.,rel=ln,mt=rot('z',.02));block(m,(0,2.68,0),(5.6,.4,.95),(12,2,3),.06,.03,1)
g=np.random.default_rng(9)
for i in range(40):x=g.uniform(-2.7,2.7);L=g.uniform(.1,.42);z=g.choice([-1,1])*g.uniform(.25,.45);tube(m,spline([(x,2.9,z*.6),(x+.02,2.5,z*1.12),(x+g.normal(0,.06),1.6-0*L,z*1.1),(x+g.normal(0,.08),1.55-L,z)],14),np.linspace(g.uniform(.02,.05),.007,14),5,BARK,.35,g.random())
P.put('beam',finish(m,44,1.1,mossy=damp(.6,.9)))# slide under
m=M()# toppled shrine: one lane, dodge
for i in range(3):block(m,(0,.36+i*.70,0),(1.35-.12*i,.69,1.15-.1*i),(8,5,8),.08,.03,.9,mt=rot('y',R.normal(0,.1)))
def dome(p):return p
lathe(m,[(.5,2.05),(.56,2.15),(.55,2.35),(.44,2.6),(.26,2.78),(.12,2.86),(.13,2.95),(.05,3.1)],36,rough=.02)
for i in range(9):a=R.random()*6;block(m,(math.cos(a)*.78,.12,math.sin(a)*.72),R.uniform(.14,.36,3),2,.05,.02,1,mt=rot('y',a))
P.put('shrine',finish(m,44,1.,mossy=damp(.6,.9)))
m=M()# fire bowl on a plinth: one lane, dodge or leap
lathe(m,[(.46,0),(.46,.12),(.36,.16),(.28,.4),(.27,.62),(.36,.70),(.36,.76)],40,rough=.012);lathe(m,[(.2,.76),(.42,.84),(.60,.98),(.66,1.12),(.68,1.14),(.62,1.13),(.54,1.03),(.1,.98)],48,rough=.004,mat=BRONZE,flute=16,fd=.03,tint=.5)
for i in range(22):a=R.random()*6;r=R.uniform(0,.42);block(m,(math.cos(a)*r,1.04+R.uniform(0,.08),math.sin(a)*r),R.uniform(.08,.18,3),1,.03,.02,1,mat=GLOW,mt=rot('y',a))
P.put('bowl',finish(m,40,.8,mossy=lambda v,n,ao:sm(.5,.2,ao)*sm(.4,.0,v[:,1])))
m=M()# low rubble: one lane, jump
for i in range(24):x=R.normal(0,.36);z=R.normal(0,.28);s=R.uniform(.2,.5,3);block(m,(x,.14+.34*math.exp(-(x*x+z*z)*5)*R.random(),z),s,3,.06,.03,1.2,mt=rot('y',R.random()*3)@rot('x',R.normal(0,.4)))
P.put('rubble',finish(m,44,.8,mossy=damp(.6,.8)))
# trees ------------------------------------------------------
def tree(seed,H,r0,butt):
    g=np.random.default_rng(seed);m=M();n=60;sg=54;y=np.linspace(0,1,n)**1.4*H;lx=np.cumsum(g.normal(0,.03,n))*1.4;lz=np.cumsum(g.normal(0,.03,n))*1.4;A=np.linspace(0,math.tau,sg+1);nb=5;ph=g.random()*6;V=[]
    for i in range(n):
        f=y[i]/H;b=butt*np.exp(-y[i]/(r0*2.2));r=r0*(1-.6*f)*(1+.05*np.sin(A*7+f*9))+r0*b*np.maximum(0,np.cos((A*nb+ph)/1)+.05)**1.6
        V.append(np.stack([np.cos(A)*r+lx[i],np.full(sg+1,y[i]-1.),np.sin(A)*r+lz[i]],-1))
    v=np.concatenate(V);v=v+nz(v*(1,0,1))*(.16*r0*fbm(v*(2/r0*.4,.35,2/r0*.4),seed,4))[:,None];v[sg::sg+1]=v[0::sg+1];m.add(v,grid(n-1,sg,False),.25,.5,BARK)
    tips=[];
    for i in range(9):
        k=int(n*(.62+.37*i/8));a=i*2.4+g.random();L=H*g.uniform(.24,.38)*(1.15-.4*i/8);p=np.array([lx[k-1],y[k-1]-1,lz[k-1]]);d=np.array([math.cos(a),g.uniform(.25,.6),math.sin(a)]);q=spline([p,p+d*L*.4+(0,-.05*L,0),p+d*L*(.9,1.05,.9)],16);tube(m,q,np.linspace(r0*.30,r0*.07,16),9,BARK,.2,.5,.12,seed+i);tips.append(q[-1].round(2).tolist());tips.append(q[9].round(2).tolist())
        for s in(-1,1):b=q[8];e=b+np.array([math.cos(a+s*.9),.35,math.sin(a+s*.9)])*L*.45;tube(m,spline([b,(b+e)/2+(0,.1*L,0),e],8),np.linspace(r0*.12,r0*.04,8),6);tips.append(e.round(2).tolist())
    for i in range(12):a=g.random()*6.28;h=H*g.uniform(.3,.6);r=r0*1.0;z=[(math.cos(a+j*.35)*r*(1+1.4*math.exp(-t*H/(r0*2.2))*(t<.2)),h*(1-j/6)-1,math.sin(a+j*.35)*r*(1+1.4*math.exp(-t*H/(r0*2.2))*(t<.2)))for j,t in enumerate(np.linspace(.6,0,7))];tube(m,spline(z,26),np.linspace(.05,.11,26)*r0*1.3,6,BARK,.35,.7)
    return m,tips
TIPS={}
for i,(H,r,b)in enumerate(((17,.8,1.7),(24,1.0,2.2),(12,.5,1.2))):
    m,t=tree(40+i,H,r,b);TIPS[f'tree{i}']=t;P.put(f'tree{i}',finish(m,24,2.5,mossy=lambda v,n,ao:sm(.5,.2,ao)*.5+sm(0,.5,fbm(v*.5,4))*.6*sm(9,2,v[:,1])))
# distance: karst cliffs and towers
def cliff(seed,H,r,n=125,s=112):
    # limestone tower: joints, ledges, overhangs and fluted faces
    m=M();A=np.linspace(0,math.tau,s+1);Y=np.linspace(0,1,n);V=[]
    for y in Y:q=r*(1.10-.28*y-.85*sm(.88,1.02,y));V.append(np.stack([np.cos(A)*q,np.full(s+1,y*H),np.sin(A)*q*.8],-1))
    v=np.concatenate(V);k=v/r;o=nz(v*(1,0,1));a=fbm(k*(1.5,.45,1.5),seed,4);jo=1-np.abs(fbm(k*(4.5,.55,4.5)+9,seed+1,4))*3.2;b=v[:,1]/r*4.6+1.6*fbm(k*(1.2,.5,1.2),seed);fr=b-np.floor(b);led=sm(0,.18,fr)*(1-fr)**.7;fine=fbm(k*(16,7,16),seed+3,4)
    v=v+o*(r*(.46*a+.16*jo+.045*led*(.4+1.2*np.abs(a)*2)+.10*fine+.05*fbm(k*(34,13,34),seed+7,3)))[:,None]*sm(1.05,.84,v[:,1]/H)[:,None];v[:,1]+=r*.28*fbm(k*3,seed+4,4)*sm(.6,1,v[:,1]/H);v[s::s+1]=v[0::s+1];m.add(v,grid(n-1,s,False),0,.5);return m
for i,(H,r)in enumerate(((78,17),(105,24),(52,20))):P.put(f'cliff{i}',finish(cliff(60+i,H,r),12,7,mossy=lambda v,n,ao:sm(.12,.5,n[:,1]+.35*fbm(v*.12,5))+sm(.05,.45,fbm(v*(.09,.03,.09),8))*.75))
P.put('islet',finish(cliff(63,52,20,64,64),12,7,mossy=lambda v,n,ao:sm(.12,.5,n[:,1]+.35*fbm(v*.12,5))+sm(-.1,.4,fbm(v*(.09,.03,.09),8))*.9))
def tower(tiers,r,h,seed):
    m=M();p=[];y=0
    for t in range(tiers):
        p+=[(r*1.12,y),(r*1.12,y+.35),(r,y+.4),(r*.985,y+h*.5),(r*.97,y+h-.5),(r*1.05,y+h-.4),(r*1.22,y+h-.2),(r*1.24,y+h)];y+=h;r*=.80;h*=.86
    p+=[(r*1.1,y),(r*1.15,y+r*.5),(r*.95,y+r*1.1),(r*.5,y+r*1.7),(r*.16,y+r*2),(r*.14,y+r*2.6),(r*.03,y+r*3.2)]
    lathe(m,p,72,rough=.09,seed=seed,flute=12,fd=.09);y=0;return m
P.put('tower0',finish(tower(5,4.2,7,3),20,4,mossy=damp(.6,1.)));P.put('tower1',finish(tower(3,5.5,8,4),20,4,mossy=damp(.6,1.)))
json.dump(TIPS,open(HERE+'/../src/tips.json','w'));P.save('world')
