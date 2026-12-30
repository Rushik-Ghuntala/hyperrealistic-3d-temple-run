# Moving hazards and the pieces that give each world its own ground.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=Pack();g=np.random.default_rng(4)
damp=lambda a=.6,b=.8:(lambda v,n,ao:sm(.5,.2,ao)*a+sm(.1,.6,fbm(v*.9,5))*b*sm(-.1,.7,n[:,1]))
# great bell, hung from y=0
m=M();y0=-3.75;pr=[(.60,0),(.655,.02),(.65,.07),(.60,.14),(.545,.26),(.50,.42),(.475,.60),(.455,.66),(.46,.69),(.445,.72),(.42,.86),(.385,.98),(.30,1.08),(.17,1.13),(.09,1.15)]
lathe(m,[(r,y+y0)for r,y in spline([(a,b)for a,b in pr],70)],64,rough=.004,mat=BRONZE,caps=False);lathe(m,[(r*.93,y+y0+.01)for r,y in spline(pr,40)][::-1],48,rough=.004,mat=BRONZE,caps=False)
for a in np.linspace(0,math.tau,17)[:-1]:block(m,(math.cos(a)*.515,y0+.40,math.sin(a)*.515),(.05,.16,.035),2,.012,.002,0,mat=BRONZE,mt=None)
tube(m,[(math.cos(a)*.10,y0+1.25+math.sin(a)*.13,0)for a in np.linspace(0,math.tau,20)],.035,10,BRONZE,0,.5,.02);tube(m,[(0,y0+1.0,0),(0,y0+.4,.02),(0,y0+.05,0)],.03,8,BRONZE,0);lathe(m,[(.05,-.12),(.11,-.06),(.12,.0),(.08,.09),(.03,.12)],20,(0,y0+.02,0),rough=.004,mat=BRONZE)
for i in range(13):
    c=y0+1.40+i*.185;tube(m,[(math.cos(a)*(.055 if i%2 else 0),c+math.sin(a)*.125,math.cos(a)*(0 if i%2 else .055))for a in np.linspace(0,math.tau,15)],.021,7,BRONZE,0,.5,.02)
P.put('bell',finish(m,40,.7))
m=M()# its timber gallows
for s in(-1,1):
    block(m,(s*3.35,.25,0),(.9,.6,.9),4,.07,.03,.5,.3);tube(m,[(s*3.35,-.2,0),(s*3.33,1.6,.03),(s*3.30,3.4,-.02),(s*3.28,5.0,0)],(.21,.19,.18,.17),18,BARK,.2,.5,.10);tube(m,[(s*3.3,3.3,0),(s*2.3,4.35,0)],.10,12,BARK,.1,.5,.1)
    for y in(3.95,4.75):tube(m,[(s*3.29+math.cos(a)*.205,y,math.sin(a)*.205)for a in np.linspace(0,math.tau,18)],.035,8,LEATHER if 0 else BRONZE,0)
tube(m,[(-3.9,4.42,0),(-1.5,4.50,.03),(1.4,4.48,-.02),(3.9,4.40,0)],(.17,.20,.20,.16),18,BARK,.35,.5,.10);tube(m,[(math.cos(a)*.0,4.48+math.sin(a)*.24,math.cos(a)*.24)for a in np.linspace(0,math.tau,18)],.05,8,BRONZE,0)
P.put('gallow',finish(m,40,1.2,mossy=damp()))
# runaway millstone, axle along x
def mill(p):
    a=np.arctan2(p[:,2],p[:,0]);r=np.hypot(p[:,0],p[:,2]);k=np.exp(-((np.mod(a*8/math.tau+r*.5,1)-.5)/.10)**2)*sm(.2,.3,r)*sm(.80,.72,r);q=p.copy();q[:,1]-=np.sign(p[:,1])*k*.03;q[:,[0,2]]*=(1-.035*sm(.1,.5,fbm(p*5,8)))[:,None];return q
m=M();pr=[(.17,-.22),(.19,-.235)]+[(r,-.235)for r in np.linspace(.22,.74,22)]+[(.80,-.20),(.83,-.12),(.835,0),(.83,.12),(.80,.20)]+[(r,.235)for r in np.linspace(.74,.22,22)]+[(.19,.235),(.17,.22),(.165,0),(.17,-.22)]
lathe(m,pr,120,mt=rot('z',math.pi/2),rough=.012,cut=mill,caps=False,tint=.6);P.put('mill',finish(m,40,.6,mossy=damp(.3,.4)))
# fire vent: burst paving around a glowing throat
m=M()
for i in range(15):a=i*math.tau/15;r=g.uniform(.50,.72);block(m,(math.cos(a)*r,.05+g.uniform(0,.07),math.sin(a)*r),(g.uniform(.2,.34),.22,g.uniform(.16,.26)),3,.03,.02,.8,0,mt=rot('y',-a+g.normal()*.3)@rot('z',g.uniform(.2,.6)))
v=[(0,.03,0)]+[(math.cos(a)*.5,.06,math.sin(a)*.5)for a in np.linspace(0,math.tau,25)];m.add(v,[(0,i+1,i)for i in range(1,25)],0,.5,GLOW);P.put('vent',finish(m,36,.6))
# luminous marsh caps
for k in(0,1):
    m=M()
    for i in range(7 if k==0 else 5):
        a=i*2.4;r=.10+.11*math.sqrt(i)*(1+k);h=g.uniform(.25,.75)*(1+.4*k);x,z=math.cos(a)*r,math.sin(a)*r;c=g.uniform(.10,.2)*(1+.5*k);tx,tz=g.normal()*.06,g.normal()*.06
        tube(m,spline([(x,-.05,z),(x+tx*.4,h*.5,z+tz*.4),(x+tx,h,z+tz)],8),np.linspace(.035,.018,8)*(1+k*.5),8,BARK,.0,.9,.1);lathe(m,[(c*.25,-.01),(c*.8,-.02),(c,-.035),(c*.96,.0),(c*.75,c*.38),(c*.4,c*.56),(.004,c*.6)],20,(x+tx,h,z+tz),rough=.008,mat=GLOW,caps=False)
    P.put(f'shroom{k}',finish(m,28,.5))
# basalt organ pipes
m=M()
for i in range(26):
    a=i*2.4;r=.42*math.sqrt(i);h=max(.5,4.6-r*1.25+g.normal()*.55);A=np.arange(7)*math.tau/6+.26;q=.40;x,z=math.cos(a)*r,math.sin(a)*r;ys=np.r_[-3,np.sort(g.uniform(-2,h-.2,4)),h-.05,h];V=[]
    for j,y in enumerate(ys):w=q*(.90 if j==len(ys)-1 else 1);V.append(np.stack([x+np.cos(A)*w+g.normal()*.012,np.full(7,y),z+np.sin(A)*w+g.normal()*.012],1));V[-1][-1]=V[-1][0]
    v=np.concatenate(V+[[[x,h+.02,z]]]);f=np.concatenate([grid(len(ys)-1,6,True),[((len(ys)-1)*7+j+1,(len(ys)-1)*7+j,len(v)-1)for j in range(6)]]);v=v[f.ravel()];f=np.arange(len(v)).reshape(-1,3);m.add(v+np.tile((0,1e-3*i,0),(len(v),1)),f,0,g.uniform(.05,.3),STONE)
P.put('basalt',finish(m,36,1.2,weld=1e-7))
# snow-pass cairn with a small bell
m=M();y=0
for i in range(8):w=.55-.055*i;h=g.uniform(.12,.2);block(m,(g.normal()*.03,y+h/2,g.normal()*.03),(w,h,w*g.uniform(.8,1)),4,.07,.03,.7,.1,mt=rot('y',g.uniform(0,3)));y+=h*.93
tube(m,[(0,y-.1,0),(.02,y+.5,0),(.25,y+.62,0),(.3,y+.55,0)],.025,8,BARK,0);lathe(m,[(.10,0),(.105,.02),(.08,.08),(.07,.13),(.03,.17)],24,(.3,y+.34,0),rough=.002,mat=BRONZE);P.put('cairn',finish(m,36,.7,mossy=damp()))
P.save('more')
