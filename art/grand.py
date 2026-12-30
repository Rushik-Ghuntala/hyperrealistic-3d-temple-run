# The giant works: temple-city fronts, robed colossi, sky gates, chain-bridge pylons and far citadels.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=Pack();g=np.random.default_rng(77)
damp=lambda a=.5,up=.5:(lambda v,n,ao:sm(.62,.22,ao)*a*sm(.25,.6,fbm(v*.16+5,3,3)+.5)+sm(.05,.5,fbm(v*.35+3,8,4)+(n[:,1]-.6)*.25)*sm(.3,.85,n[:,1])*up)
# ---- city fronts. The face looks toward +x, 12 m long along z, sunk deep below the road.
BACK=1# FACES index of -x is found below
def wallrow(m,y,h,lo,hole,x=0,W=6.,L=1.7,lod=0,odd=0,dep=.9,j=.035):
    z=-W-(odd%2)*L*.5
    while z<W-.05:
        w=L*g.uniform(.72,1.25);a=max(z,-W);b=min(z+w,W);z+=w
        if W-b<.35:b=W;z=W
        if b-a<.12:continue
        for c,d in cutz(a,b,hole(y+h/2)):
            if d-c>.12:block(m,(x-dep/2+g.normal(0,.022),y+h/2,(c+d)/2),(dep,h-.03,d-c-.03),0 if lod else 1,.05,.03,.7,skip=(SK,))
def cutz(a,b,hs):
    o=[(a,b)]
    for p,q in hs:
        n=[]
        for c,d in o:
            if q<=c or p>=d:n.append((c,d));continue
            if p>c:n.append((c,p))
            if q<d:n.append((q,d))
        o=n
    return o
SK=[i for i,f in enumerate(FACES)if f[0]==0 and f[3]==-1][0]
def quad(m,x,y0,y1,z0,z1,mat=STONE,tint=.05,n=1):
    Y=np.linspace(y0,y1,n+1);Z=np.linspace(z0,z1,n+1);v=[(x,y,z)for y in Y for z in Z];f=grid(n,n);v=np.array(v,float);t=v[f[0]]
    if np.cross(t[1]-t[0],t[2]-t[0])[0]<0:f=f[:,::-1]
    m.add(v,f,0,tint,mat)
def recess(m,x,y0,y1,z0,z1,d):# four dark reveals behind an opening
    c=((y0+y1)/2,(z0+z1)/2);block(m,(x-d/2-.4,y0-.2,c[1]),(d,.4,z1-z0+.8),0,tint=.3);block(m,(x-d/2-.4,y1+.2,c[1]),(d,.4,z1-z0+.8),0,tint=.2)
    for z,s in((z0,-1),(z1,1)):block(m,(x-d/2-.4,c[0],z+s*.2),(d,y1-y0+.4,.4),0,tint=.3)
def archring(m,x,z,y,r,lod,t=.62,dep=1.25,n=11):
    for i in range(n):a=(i+.5)/n*math.pi;block(m,(x,y+math.sin(a)*(r+t/2),z+math.cos(a)*(r+t/2)),(dep,(r+t/2)*math.pi/n-.02,t),0 if lod else 1,.05,.02,.4,mt=rot('x',-a),skip=())
def fig(m,x,y,z,s):# a small robed keeper standing in a niche
    pr=[(.62,0),(.60,.3),(.50,1.2),(.46,1.9),(.52,2.5),(.50,2.75),(.24,2.95),(.22,3.02),(.31,3.2),(.33,3.42),(.24,3.65),(.05,3.75)];q=M();lathe(q,spline([(a,b,0)for a,b in pr],26)[:,:2]*s,22,flute=9,fd=.22,rough=.02,seed=int(z*7)%90);m.join(q,None,(x,y,z))
    for k in(-1,1):tube(m,spline([(x+.1,y+2.5*s,z+k*.50*s),(x+.35*s,y+1.8*s,z+k*.55*s),(x+.62*s,y+1.95*s,z+k*.08*s)],8),np.linspace(.2,.13,8)*s,8,STONE,0,.6,.05)
def relf(q,h):return .055*sm(-.25,.25,np.sin(np.hypot(((q[:,2]+50*1.5)%1.5)-.75,q[:,1]*1.1)*24))*sm(h[1]*.92,h[1]*.75,np.abs(q[:,1]))*(q[:,0]>0)
def hall(kind,lod):
    global g;g=np.random.default_rng(100+kind);m=M();W=6.
    bays=[-4,0,4]if kind!=1 else[-3,3];ar=1.35 if kind!=1 else 1.95;sp=3.1 if kind!=1 else 4.2
    top={0:19.6,1:23.,2:15.6}[kind]
    def gr(y):# ground arcade
        o=[]
        for b in bays:
            if y<-1.:continue
            r=ar+.62;e=r if y>sp else ar
            if y<sp:o.append((b-ar,b+ar))
            elif y<sp+r:q=math.sqrt(max(0,r*r-(y-sp)**2));o.append((b-q,b+q))
        return o
    f1=9.2 if kind!=1 else 11.;wn=[-4.6,-1.6,1.6,4.6]if kind==0 else[-4,0,4]if kind==2 else[-4.4,-1.5,1.5,4.4]
    def up(y):
        o=[]
        for z in wn:
            if f1<y<f1+3.4:o.append((z-.68,z+.68))
            if kind!=2 and f1+6.2<y<f1+8.6:o.append((z-.55,z+.55))
        return o
    y=-1.;i=0
    while y<top-.3:
        h=g.uniform(.72,.92);h=min(h,top-y);wallrow(m,y,h,0,lambda q:gr(q)+up(q),lod=lod or y>12,odd=i);y+=h;i+=1
    y=-27.;i=0
    while y<-1.05:h=1.3;wallrow(m,y,h,0,lambda q:[],x=.55-.0*i,L=2.6,lod=1,odd=i,dep=1.6);y+=h;i+=1
    for z in([-6,-2,2,6]if kind!=1 else[-6,0,6]):# buttresses run down into the deep
        for k in range(14):block(m,(1.0+.05*k,-2.2-k*1.8,z*.93),(1.6,1.75,1.5),0,.06,.04,.6)
        if not lod or 1:
            H=(f1-1.2)
            for k in range(int(H/1.1)):block(m,(.32,-.6+k*1.1,z*.93),(1.1,1.07,1.05),0 if lod else 1,.06,.03,.6)
            block(m,(.42,H+.1,z*.93),(1.5,.45,1.5),0 if lod else 2,.05,.02,.4)
    for b in bays:# arcade
        archring(m,-.1,b,sp,ar,lod);recess(m,0,-1.,sp+ar,b-ar,b+ar,3.4)
        quad(m,-3.6,-1,sp+ar+.3,b-ar-.4,b+ar+.4,n=1);
        quad(m,-3.5,.7,2.6,b-.55,b+.55,GLOW,.5)
        if not lod:
            for q in(-.3,0,.3):block(m,(-3.4,1.65,b+q),(.1,2.0,.07),0,mat=BRONZE)
            for s in(-1,1):block(m,(-3.35,1.6,b+s*.7),(.35,2.4,.3),1,.04,.02,.4)
            block(m,(-3.35,2.9,b),(.4,.35,1.8),1,.04,.02,.4);block(m,(-.4,-.8,b),(1.7,.35,2*ar+.4),2,.05,.02,.6)
    for z in wn:# lit windows behind bronze lattice
        for y0,y1,hw in((f1,f1+3.4,.68),)+(((f1+6.2,f1+8.6,.55),)if kind!=2 else()):
            recess(m,0,y0,y1,z-hw,z+hw,.9)
            if(int(z*3)+int(y0))%5:quad(m,-1.0,y0,y1,z-hw,z+hw,GLOW,.5)
            else:quad(m,-1.2,y0-.2,y1+.2,z-hw-.2,z+hw+.2)
            if lod:continue
            for k in(-1,0,1):block(m,(-.72,(y0+y1)/2,z+k*hw*.5),(.09,y1-y0,.07),0,mat=BRONZE)
            for k in range(1,4):block(m,(-.72,y0+(y1-y0)*k/4,z),(.09,.07,2*hw),0,mat=BRONZE)
            for s in(-1,1):block(m,(.12,(y0+y1)/2,z+s*(hw+.18)),(.5,y1-y0+.1,.32),(1,3,1),.04,.015,.3)
            block(m,(.22,y1+.26,z),(.75,.42,2*hw+1.0),(1,1,3),.05,.02,.4);block(m,(.30,y0-.2,z),(.9,.3,2*hw+.9),(1,1,3),.05,.02,.5)
    def cornice(y,k=1.,rel=1):
        n=6
        for q in range(n):block(m,(.25*k,y,(q+.5-n/2)*2),(1.7*k,.55,1.98),0 if lod else 1,.06,.025,.7);block(m,(.05*k,y-.52,(q+.5-n/2)*2),(1.3*k,.42,1.98),0 if lod else 1,.05,.02,.5)
        if not lod:
            for q in range(18):block(m,(.72*k,y-.44,(q-8.5)*.66),(.4,.34,.3),0,tint=.6)
    cornice(f1-1.1);cornice(top)
    if not lod:
        for q in range(4):block(m,(.05,f1+4.9,(q-1.5)*3),(.7,1.25,2.96),(1,12,30),.05,.015,.3,rel=relf,skip=(SK,))
    else:
        for q in range(4):block(m,(.05,f1+4.9,(q-1.5)*3),(.7,1.25,2.96),0)
    if kind==0:
        for q in range(4):# stepped crown
            w=5.4-q*1.15;y=top+.9+q*1.25
            for r in range(max(2,int(w))):
                z=(r+.5-max(2,int(w))/2)*2*w/max(2,int(w));block(m,(-.9-q*.55,y,z),(1.9,1.22,2*w/max(2,int(w))-.03),0 if lod else 1,.07,.03,.9)
        lathe(m,[(.9,0),(.8,.5),(.45,.7),(.7,1.3),(.9,1.9),(.6,2.4),(.12,2.9),(.05,4.2)],20 if not lod else 10,(-2.6,top+5.3,0),mat=BRONZE,rough=.01)
    if kind==1:# twin round turrets under copper
        for s in(-1,1):
            lathe(m,[(1.9,-6),(1.9,-.4),(2.25,-.2),(2.3,.3),(1.85,.45),(1.8,5.0),(2.2,5.3),(2.3,5.8)],28 if not lod else 12,(-1.0,top+.5,s*3.9),rough=.05,flute=14,fd=.10,seed=5+s)
            lathe(m,[(2.5,0),(2.35,.4),(1.7,1.5),(1.1,3.0),(.6,4.6),(.2,5.8),(.10,6.1),(.18,6.4),(.03,7.6)],26 if not lod else 10,(-1.0,top+6.2,s*3.9),mat=BRONZE,rough=.02,flute=13,fd=.16)
            for k in range(5):
                a=(k-2)*.62;c=np.array((-1.0+math.cos(a)*1.86,top+3.2,s*3.9+math.sin(a)*1.86));block(m,c,(.16,2.1,.62),0,mat=GLOW,mt=rot('y',-a))
        for q in range(4):block(m,(-.4,top+.95,(q-1.5)*1.1),(.8,1.1,.7),0 if lod else 1,.06,.03,.8)
    if kind==2:# broken: the upper wall has fallen, one side still climbs
        y=top;i=0
        while y<27:
            h=.86;k=(y-top)/11;wallrow(m,y+.28,h,0,lambda q:[(-9,-6+12*(k**.75)+g.normal(0,.35))]+([(3.6,5.0)]if 18.5<q<22 else[]),lod=lod,odd=i,dep=1.5);y+=h;i+=1
        for z in(-4,0,):fig(m,-.55,top+.3,z,1.25)
        if not lod:
            for _ in range(16):block(m,(g.uniform(-.8,.6),top+.45,g.uniform(-6,1)),g.uniform(.4,1.,3),1,.07,.04,1.2,mt=rot('y',g.random()*3)@rot('x',g.normal(0,.3)))
            for s in(-1,1):block(m,(-1.5,20.2,4.3+s*.85),(.6,3.6,.3),0)
    elif not lod:
        for z in((-3.1,3.1)if kind==0 else(0,)):fig(m,.45,f1-.8,z,1.05)
    block(m,(-5.3,-4+top/2,0),(3.2,top+16,11.8),0,tint=.1,skip=(SK,))# mass behind
    if not lod:
        for i in range(30):z=g.uniform(-6,6);y0=g.choice([f1-.8,top+.3,f1-.8]);L=g.uniform(1.5,5.5);tube(m,spline([(.4,y0,z),(1.12,y0-.1,z),(1.05,y0-L*.5,z+g.normal(0,.12)),(.75,y0-L,z+g.normal(0,.2))],9),np.linspace(g.uniform(.03,.07),.012,9),4,BARK,.75,g.random())
    return m
for k in range(3):
    P.put(f'hall{k}',finish(hall(k,0),22,2.6,mossy=damp(.6,1.)));P.put(f'hallL{k}',finish(hall(k,1),12,2.6,mossy=damp(.6,1.)))
# ---- colossus: a robed keeper of the ember, built of coursed stone. Faces +x.
def colossus(lod):
    m=M();s,n=(150,150)if not lod else(48,44);ks=spline([(5.6,-1,0),(5.3,2,0),(4.6,7,0),(4.1,12,0),(4.15,16,0),(4.55,19,0),(4.5,20.8,0),(3.6,22.3,0),(2.2,23.2,0),(1.7,23.8,0)],n);A=np.linspace(0,math.tau,s+1)
    r,y=ks[:,0],ks[:,1];a,I=np.meshgrid(A,np.arange(n),indexing='ij');R_=r[I];Y=y[I];q=np.stack([np.cos(a)*2,np.sin(a)*2,Y*.10],-1).reshape(-1,3);wob=fbm(q*.8,4,3).reshape(a.shape)
    low=sm(20,4,Y);fold=np.sin(a*13+wob*5+Y*.05);R_=R_*(1+.075*fold*low+.05*np.abs(np.sin(a*7+wob*4+1))*low+.02*np.sin(a*22+Y*.6)*sm(22,14,Y))
    row=np.floor(Y/1.55);jy=np.abs(Y/1.55-np.round(Y/1.55))*1.55;ja=(a*R_/2.6+row*.5)%1;ja=np.minimum(ja,1-ja)*2.6;R_=R_-.10*sm(.10,.03,np.minimum(jy,ja))-.0*Y
    v=np.stack([np.cos(a)*R_*.80,Y,np.sin(a)*R_*1.0],-1).reshape(-1,3);v+=nz(v*(1,0,1))*(.16*fbm(v*.55,7,4)-.35*sm(.22,.42,fbm(v*.28+9,3,3)))[:,None];v[-(n):]=v[:n];m.add(v,grid(s,n-1,True),0,.55)
    # hood with a hollow, and the smooth mask inside it
    s2,n2=(90,70)if not lod else(30,24);U,T=np.meshgrid(np.linspace(0,math.tau,s2+1),np.linspace(.02,math.pi-.02,n2),indexing='ij');d=np.stack([np.sin(T)*np.cos(U),np.cos(T),np.sin(T)*np.sin(U)],-1).reshape(-1,3);k=np.where(d[:,1]>0,1+.28*d[:,1]**2,1)
    op=sm(.62,.86,d[:,0]+.10*np.minimum(0,d[:,1]+.2));h=d*np.stack([2.45*np.ones(len(d)),2.75*k,2.15*np.ones(len(d))],1);h[:,0]-=op*2.6;h[:,0]-=.55*sm(.1,1,d[:,1]);h+=d*(.10*np.sin(U.ravel()*9+d[:,1]*5)*(1-op)+.10*fbm(h*.7,3,4))[:,None];m.add(h+(0.2,25.3,0),grid(s2,n2-1),0,.5)
    b=d.copy();yy=b[:,1];zz=b[:,2];f=b*(1.35,1.75,1.12);fr=sm(.1,.7,b[:,0]);f[:,0]+=fr*(.42*np.exp(-(zz/.13)**2)*sm(-.32,-.16,yy)*sm(.35,.0,yy)+.16*np.exp(-((yy-.22)/.09)**2)*sm(.75,.3,np.abs(zz))-.24*np.exp(-((np.abs(zz)-.34)/.17)**2-((yy-.06)/.10)**2)+.10*np.exp(-((yy+.50)/.05)**2)*sm(.35,.1,np.abs(zz))-.05*np.exp(-((yy+.43)/.03)**2)*sm(.35,.2,np.abs(zz)));m.add(f+(.55,25.0,0),grid(s2,n2-1),0,.75)
    for k in(-1,1):# sleeves and hands
        c=spline([(.0,21.2,k*3.1),(.5,19.2,k*4.7),(1.6,15.6,k*4.9),(3.3,14.4,k*3.4),(4.6,14.9,k*1.9)],26 if not lod else 9);rr=np.interp(np.linspace(0,1,len(c)),[0,.2,.55,.85,1],[1.3,1.55,1.45,1.65,1.75]);tube(m,c,rr,40 if not lod else 10,STONE,0,.5,.10,seed=5+k)
        for q in range(4):
            p=np.array((4.7+.0*q,14.9,k*1.6));tube(m,spline([p+(-.4+q*.36,-.2,k*.2),p+(-.2+q*.42,-.55,-k*.5),p+(-.1+q*.42,-.35,-k*1.15),p+(0+q*.40,.15,-k*1.35)],8),.24,8 if not lod else 5,STONE,0,.6,.05)
    lathe(m,[(.35,-1.4),(.9,-1.1),(.5,-.8),(1.1,-.45),(1.95,.2),(2.2,.75),(2.05,.8),(1.7,.45),(.1,.3)],40 if not lod else 14,(5.3,15.6,0),mat=BRONZE,rough=.01)
    for _ in range(26 if not lod else 7):a=g.random()*6.3;q=g.uniform(0,1.6);block(m,(5.3+math.cos(a)*q,16.05+g.uniform(0,.3),math.sin(a)*q),g.uniform(.4,.75,3)*(1 if not lod else 2),1 if not lod else 0,.05,.03,1,mat=GLOW,mt=rot('y',a))
    for y,w,h in((-1.6,12.4,1.3),(-3.2,13.4,1.9)):
        for i in range(5):
            for z in(-1,1):block(m,(z*(w*.42),y,(i-2)*w/5),(w*.17,h-.04,w/5-.04),0 if lod else 2,.10,.04,.9)
            for x in(-1,0,1):block(m,(x*w/5,y,(1 if i>2 else -1)*(w*.42)if i in(1,3)else 0),(w/5-.04,h-.04,w*.17 if i in(1,3)else w*.8),0 if lod else 2,.10,.04,.9)
    for i in range(14):
        for x in(-1,1):
            for z in(-1,0,1):block(m,(x*3.6,-5.4-i*2.1,z*4.8),(6.6+.1*i,2.06,4.7),0,.1,.05,.6)
    return m
P.put('colossus',finish(colossus(0),24,3.2,mossy=damp(.45,1.)));P.put('colossusL',finish(colossus(1),12,3.2,mossy=damp(.45,1.)))
# ---- sky gate: two pylons and a pointed vault over the road, 9 m deep
def skygate(lod):
    global g;g=np.random.default_rng(9);m=M();c1=0 if lod else 1;D=9.
    for s in(-1,1):
        y=-1.;i=0
        while y<31:
            h=1.4;k=max(0,y)/31;x0=4.35;x1=10.4-2.2*k;zf=D/2+.35-.9*k;n=4;c1=0 if lod or y>13 else 1
            for q in range(n):
                w=(x1-x0)/n;xx=s*(x0+(q+.5)*w)
                for f in(1,-1):block(m,(xx+(i%2)*.12,y+h/2,f*(zf-.6)),(w-.03,h-.03,1.3),c1,.06,.03,.7)
            for q in range(4):block(m,(s*(x0+.55),y+h/2,(q-1.5)*(zf*2-2.4)/4),(1.2,h-.03,(zf*2-2.4)/4-.03),0 if lod or y>9 else 1,.06,.03,.6);block(m,(s*(x1-.55),y+h/2,(q-1.5)*(zf*2-2.4)/4),(1.2,h-.03,(zf*2-2.4)/4-.03),0,.06,.03,.6)
            y+=h;i+=1
        block(m,(s*7.2,14,0),(4.2,32,6.6),0,tint=.1)
        for i in range(15):block(m,(s*7.6,-2-i*1.9,0),(8+.1*i,1.86,D+1.4),0,.1,.05,.6)
        for y,k in((7.8,1.),(17.5,.9),(30.8,.85)):
            for q in range(6):block(m,(s*(4.1+(q+.5)*1.15),y,0),(1.12,.6,D+1.9*k),0 if lod else(1,1,6),.07,.03,.6)
        for f in(1,-1):# tall lit slots, relief panels
            for y in(10,20):
                block(m,(s*7.2,y+2.6,f*(D/2+.05)),(1.1,5.4,.5),0,mat=GLOW)
                for q in(-1,1):block(m,(s*7.2+q*.78,y+2.6,f*(D/2+.12)),(.5,6.,.9),0 if lod else(1,4,1),.05,.02,.4)
                if not lod:
                    for q in range(4):block(m,(s*7.2,y+.7+q*1.25,f*(D/2+.36)),(1.2,.12,.10),0,mat=BRONZE)
                    block(m,(s*7.2,y+2.6,f*(D/2+.36)),(.10,5.4,.10),0,mat=BRONZE)
            if not lod:block(m,(s*7.2,4.4,f*(D/2+.15)),(3.6,4.4,.8),(34,40,2),.08,.02,.3,rel=lambda q,h:.09*sm(-.2,.2,np.sin(np.hypot(q[:,0],q[:,1])*13))*sm(1.7,1.6,np.hypot(q[:,0],q[:,1])))
        for y,r in((32.2,3.2),(34.3,2.5),(36.2,1.7)):block(m,(s*7.0,y,0),(r*1.7,1.9,r*2.3),c1*2,.10,.04,.9)
        lathe(m,[(1.1,0),(1.0,.5),(.5,.8),(.8,1.6),(.95,2.4),(.5,3.1),(.1,3.6),(.05,5.4)],24 if not lod else 10,(s*7.0,37.1,0),mat=BRONZE,rough=.01)
    c1=0 if lod else 1
    # pointed vault: two arcs leaning together
    R0=8.0;ce=R0-4.35;N=13;am=math.acos(ce/R0)
    for zz in range(5):
        for s in(-1,1):
            for i in range(N):
                a=(i+.5)/N*am;x=-ce+math.cos(a)*(R0+.5);y=11.2+math.sin(a)*(R0+.5)*1.15
                block(m,(s*x,y,(zz-2)*1.95),(1.15,(R0*am/N)*1.15,1.9 if zz not in(0,4)else 2.2),c1,.07,.03,.5,mt=rot('z',s*a))
    for s in(-1,1):
        for f in(1,-1):
            for i in range(9):# spandrels up to the lintel
                for j in range(4):
                    x=.55+j*1.1;y=12.+i*1.15;t=-ce
                    if math.hypot(x+ce,(y-11.2)/1.15)<R0+1.35:continue
                    block(m,(s*x,y,f*(D/2-.5)),(1.07,1.12,1.2),c1,.06,.03,.6)
    for q in range(8):block(m,((q-3.5)*1.15,22.6,0),(1.12,1.3,D+1.2),0 if lod else(1,1,5),.08,.03,.7);block(m,((q-3.5)*1.15,24.,0),(1.12,1.2,D-.4),c1,.08,.03,.8)
    for q in range(5):block(m,((q-2)*1.6,25.3,0),(.95,1.4,D*.5),c1,.08,.03,1.)
    lathe(m,[(.12,2.2),(.3,2.),(.9,1.5),(1.25,1.1),(1.3,.95)],28,(0,13.4,0),mat=BRONZE,rough=.006);lathe(m,[(.95,-.05),(1.2,.05),(1.25,.2),(1.05,.25)],28,(0,13.4,0),mat=BRONZE,rough=.006);lathe(m,[(.5,.2),(.8,.5),(.82,.8),(.5,1.2)],20,(0,13.4,0),mat=GLOW)
    for a in np.arange(8)*math.tau/8:tube(m,[(math.cos(a)*r,13.4+y,math.sin(a)*r)for r,y in((1.15,.1),(1.24,.6),(1.2,1.1))],.06,5,BRONZE,0,.5,.01)
    for i in range(14 if not lod else 5):y=15.6+i*(.42 if not lod else 1.1);tube(m,[(math.cos(t)*(.12 if i%2 else 0),y+math.sin(t)*.28,math.cos(t)*(0 if i%2 else .12))for t in np.linspace(0,math.tau,9)],.045,4,BRONZE,0,.5,.01)
    return m
P.put('skygate',finish(skygate(0),22,3.,mossy=damp(.5,1.)));P.put('skygateL',finish(skygate(1),12,3.,mossy=damp(.5,1.)))
# ---- chain bridge: a pylon pair astride the road, and the great chains that sweep down to the parapet 30 m on
m=M();g=np.random.default_rng(4)
for s in(-1,1):
    y=-1.;i=0
    while y<21:
        h=1.05;w=2.3-.035*y;block(m,(s*5.35,y+h/2,0),(w,h-.025,w*1.25),(2,1,2)if i%5 else(3,2,3),.07,.03,.7)
        if i%5==4:block(m,(s*5.35,y+h/2,0),(w+.22,.34,w*1.25+.22),1,.04,.01,0,mat=BRONZE)
        y+=h;i+=1
    for i in range(15):block(m,(s*5.4,-2-i*1.9,0),(3+.06*i,1.86,3.8+.06*i),0,.1,.05,.6)
    block(m,(s*5.35,y+.35,0),(2.9,.7,3.6),3,.08,.03,.6);block(m,(s*5.35,y+1.1,0),(1.7,1.,3.),2,.08,.03,.5,mat=BRONZE)
    lathe(m,[(.55,0),(.8,.4),(1.0,1.),(.9,1.05),(.6,.7),(.05,.6)],26,(s*5.35,y+1.6,0),mat=BRONZE,rough=.006)
    for _ in range(12):a=g.random()*6.3;q=g.uniform(0,.7);block(m,(s*5.35+math.cos(a)*q,y+2.3+g.uniform(0,.15),math.sin(a)*q),g.uniform(.2,.38,3),1,.04,.02,1,mat=GLOW,mt=rot('y',a))
for yy in(9.6,18.4):
    for i in range(9):x=(i-4)*1.0;block(m,(x,yy+.9*math.cos(x/4.6*1.45),0),(1.03,1.0,1.7),2,.06,.03,.6,mt=rot('z',-math.sin(x/4.6*1.45)*.28))
P.put('pylon',finish(m,24,2.4,mossy=damp(.5,.8)))
m=M();SP_=30.
def cat(t):return np.array((5.35-.95*t,21.7-20.2*(1-(1-t)**2.1),-SP_*t))
for s in(-1,1):
    n=34;ts=np.linspace(0,1,n+1)
    for i in range(n):
        a,b=cat(ts[i]),cat(ts[i+1]);d=b-a;L=np.linalg.norm(d);d/=L;c=(a+b)/2;x=np.array((1.,0,0));x-=d*(x@d);x/=np.linalg.norm(x);u=np.cross(d,x);w=x if i%2 else u
        tube(m,[(c+d*math.cos(t)*L*.62+w*math.sin(t)*.27)*(s,1,1)for t in np.linspace(0,math.tau,15)],.085,6,BRONZE,0,.4,.02)
    for k in range(1,10):
        c=cat(k/10);
        if c[1]-1.2<.6:continue
        p=[(s*c[0],y,c[2])for y in np.linspace(c[1]-.2,1.15,6)];tube(m,p,.035,5,BRONZE,0,.3,.02);block(m,(s*c[0],c[1]-.15,c[2]),(.22,.34,.22),0,mat=BRONZE)
        if k%3==0:# lamps hung on the long rods
            y=min(4.2,c[1]-1);lathe(m,[(.03,.5),(.2,.36),(.24,.3)],12,(s*c[0],y,c[2]),mat=BRONZE);lathe(m,[(.12,0),(.17,.12),(.13,.3)],10,(s*c[0],y,c[2]),mat=GLOW)
P.put('chains',finish(m,14,.8))
# ---- far citadels, 120 m of terraces and towers with lit windows
def citadel(seed,H,wd):
    global g;g=np.random.default_rng(seed);m=M()
    def tw(x,z,r,y0,y1,roof):
        n=max(8,int(r*3.2));pr=[];y=y0
        while y<y1:pr+=[(r*1.0,y),(r*.985,y+5.),(r*1.07,y+5.5),(r*1.07,y+6.1)];y+=6.4;r*=.955
        lathe(m,pr,28,(x,0,z),flute=14,fd=.10,rough=.06,seed=int(x)%50+3)
        if roof:lathe(m,[(r*1.25,0),(r*1.1,r*.5),(r*.7,r*1.7),(r*.3,r*3.1),(r*.08,r*4.2),(.05,r*5.4)],18,(x,y,z),mat=BRONZE,rough=.03)
        else:
            for k in range(8):a=k/8*math.tau;block(m,(x+math.cos(a)*r,y+.6,z+math.sin(a)*r),(r*.35,1.6,r*.45),0,mt=rot('y',-a))
        for k in range(int((y1-y0)*r*.16)):
            a=g.random()*math.tau;yy=g.uniform(y0+(y1-y0)*.25,y1-2);rr=r*(1.02+.0*yy)*(1+.045*(y-yy)/6.4);block(m,(x+math.cos(a)*rr*.99,yy,z+math.sin(a)*rr*.99),(.35,1.7,.8),0,mat=GLOW,mt=rot('y',-a))
    for t in range(4):# terraces
        w=wd*(1-.2*t);h=H*.12;y=t*h;n=int(w/3.2)
        for f in range(4):
            for i in range(n):p=rot('y',f*math.pi/2)@np.array(((i+.5-n/2)*w/n,y+h/2,w/2*.92));block(m,p,(w/n*.94,h*.98,3.),0,mt=rot('y',f*math.pi/2));q=rot('y',f*math.pi/2)@np.array(((i+.5-n/2)*w/n,y+h*.55,w/2*.92+1.52));i%2 and block(m,q,(w/n*.28,h*.42,.2),0,mat=GLOW,mt=rot('y',f*math.pi/2))
            block(m,rot('y',f*math.pi/2)@np.array((0,y+h,w/2*.92)),(w+1.4,.9,4.2),0,mt=rot('y',f*math.pi/2))
        block(m,(0,y+h/2,0),(w*.9,h,w*.9),0,tint=.2)
    tw(0,0,wd*.17,H*.4,H,1)
    for k in range(6):a=k/6*math.tau+.4;tw(math.cos(a)*wd*.30,math.sin(a)*wd*.30,wd*g.uniform(.06,.09),H*.3,H*g.uniform(.5,.82),k%3)
    for k in range(4):a=k/4*math.tau+math.pi/4;tw(math.cos(a)*wd*.62,math.sin(a)*wd*.62,wd*.075,-H*.05,H*g.uniform(.3,.48),k%2)
    return m
P.put('citadel0',finish(citadel(3,112,44),14,7,mossy=damp(.4,.9)));P.put('citadel1',finish(citadel(8,86,54),14,7,mossy=damp(.4,.9)))
P.save('grand')
