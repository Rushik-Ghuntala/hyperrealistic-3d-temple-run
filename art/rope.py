# The rope slide: timber frames that hold the rope, the running handle, and the broken ends of the road.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
P=Pack();g=np.random.default_rng(31)
damp=lambda a=.55,up=.5:(lambda v,n,ao:sm(.62,.25,ao)*a+sm(.0,.5,fbm(v*.55+3,8,4)+(n[:,1]-.6)*.25)*sm(.2,.8,n[:,1])*up)
ring=lambda c,r,ax,n=22:[np.array(c)+(np.array((math.cos(a)*r,math.sin(a)*r,0))if ax=='z' else np.array((0,math.sin(a)*r,math.cos(a)*r))if ax=='x' else np.array((math.cos(a)*r,0,math.sin(a)*r)))for a in np.linspace(0,math.tau,n)]
# frame: rope leaves the wheel at (0,6,0)
m=M()
for s in(-1,1):
    for i in range(4):block(m,(s*3.22,.30+i*.56,0),(1.0-.05*i,.55,1.25-.08*i),3,.06,.025,.7,mt=rot('y',g.normal(0,.03)))
    tube(m,spline([(s*3.22,1.9,0),(s*3.18,3.6,.02),(s*3.10,5.4,-.02),(s*3.06,6.75,0)],16),np.linspace(.21,.17,16),18,BARK,.05,.7,.10,seed=3+s)
    tube(m,spline([(s*3.12,4.6,0),(s*2.3,5.7,0),(s*1.7,6.2,0)],10),.095,12,BARK,.05,.6,.10)
    tube(m,spline([(s*3.18,2.5,0),(s*3.2,1.3,.95),(s*3.22,.15,1.6)],10),.10,12,BARK,.05,.6,.10)
    for y in(2.6,4.55,6.1):
        for k in range(3):tube(m,ring((s*(3.19-.02*y),y+k*.055,0),.215-.008*y,'y'),.030,6,LEATHER if 0 else BARK,0,1.,.05)
    block(m,(s*3.06,6.86,0),(.44,.12,.44),2,.03,.01,.2,mat=BRONZE)
tube(m,[(-3.75,6.32,0),(-1.4,6.40,.02),(1.4,6.41,-.02),(3.75,6.30,0)],(.17,.20,.20,.16),18,BARK,.05,.7,.10)
for x in(-.55,.55):tube(m,ring((x,6.40,0),.225,'x'),.05,8,BRONZE,0,.5,.02)
for s in(-1,1):block(m,(s*.13,6.08,0),(.05,.62,.26),3,.02,.006,.1,mat=BRONZE)
lathe(m,[(.05,-.09),(.24,-.09),(.26,-.05),(.19,-.02),(.19,.02),(.26,.05),(.24,.09),(.05,.09)],36,(0,5.93,0),rot('z',math.pi/2),mat=BRONZE,rough=.002)
for k in range(9):tube(m,ring((-1.35+k*.085,6.40,0),.245+.02*(k%2),'x'),.043,7,BARK,0,1.,.05)
tube(m,spline([(-1.3,6.3,.24),(-1.32,5.2,.28),(-1.25,4.3,.24),(-1.3,3.9,.26)],14),.04,7,BARK,0,1.,.05)
P.put('gantry',finish(m,40,1.2,mossy=lambda v,n,ao:damp(.5,.6)(v,n,ao)*sm(2.6,1.6,v[:,1])))
# running handle, the rope passes through y=0 along z, hands take the bar at y=-.40
m=M()
for z in(-.13,.13):lathe(m,[(.02,-.035),(.085,-.035),(.095,-.022),(.062,-.006),(.062,.006),(.095,.022),(.085,.035),(.02,.035)],26,(0,.105,z),rot('z',math.pi/2),mat=BRONZE,rough=.001)
for s in(-1,1):
    sq=np.diag([1.,.62,1.])
    lathe(m,[(.003,-.010),(.19,-.010),(.215,-.006),(.222,0),(.215,.006),(.19,.010),(.003,.010)],40,(s*.055,.035,0),sq@rot('z',math.pi/2),mat=BRONZE,rough=.001)
    lathe(m,[(.003,-.012),(.035,-.010),(.040,0),(.035,.010),(.003,.012)],18,(s*.066,.03,0),rot('z',math.pi/2),mat=BRONZE,rough=.001)
for z in(-.13,.13):tube(m,[(-.08,.105,z),(.08,.105,z)],.016,8,BRONZE,0,.5,.01)
block(m,(0,-.09,0),(.13,.05,.20),2,.015,.003,.1,mat=BRONZE)
for s in(-1,1):tube(m,spline([(s*.03,-.10,0),(s*.12,-.24,0),(s*.20,-.36,0),(s*.215,-.41,0)],10),.017,7,BARK,0,1.,.05)
tube(m,[(-.40,-.40,0),(-.2,-.405,0),(.2,-.405,0),(.40,-.40,0)],(.021,.024,.024,.021),14,BARK,0,.8,.04)
for s in(-1,1):
    lathe(m,[(.004,-.025),(.03,-.02),(.034,0),(.03,.02),(.004,.025)],14,(s*.41,-.40,0),rot('z',math.pi/2),mat=BRONZE,rough=.001)
    for k in range(4):tube(m,ring((s*(.195+k*.014),-.403,0),.030,'x',12),.009,5,BARK,0,1.,.02)
P.put('trolley',finish(m,40,.25))
# broken end of the road: the edge is at z=0, open air towards -z
m=M()
for i in range(30):x=g.uniform(-2.9,2.9);block(m,(x,g.uniform(-.24,-.10)-.0*i,g.uniform(-.55,.12)*(1-.3*abs(x)/3)),(g.uniform(.5,.95),g.uniform(.2,.3),g.uniform(.45,.85)),2,.06,.03,1,mt=rot('y',g.random()*3)@rot('x',g.normal(-.06,.10)))
for i in range(44):y=g.uniform(-1.9,-.4);x=g.uniform(-3.1,3.1);block(m,(x,y,g.uniform(-.5,.15)*(1+y*.35)),g.uniform(.4,.95,3),2,.09,.05,1,mt=rot('y',g.random()*3)@rot('x',g.normal(0,.3)))
for r in range(9):
    y=-1.75-r*.46;w=2.55-.03*r;x=-w-(.25 if r%2 else 0)
    while x<w:
        L=g.uniform(.6,1.15);block(m,(x+L/2,y,.22+g.normal(0,.07)),(L-.03,.44,.8),2,.05,.03,1,mt=rot('y',g.normal(0,.05))@rot('x',g.normal(0,.03)));x+=L
for s in(-1,1):block(m,(s*3.25,.18,.1),(.6,.55,.6),3,.08,.05,1.3,mt=rot('y',.4*s)@rot('z',.15))
for i in range(12):
    x=g.uniform(-3,3);L=g.uniform(.8,2.6);tube(m,spline([(x,-.1,.1),(x,-.35,-.5),(x+g.normal(0,.1),-.4-L*.5,-.58),(x+g.normal(0,.2),-.4-L,-.5)],12),np.linspace(g.uniform(.02,.045),.007,12),5,BARK,.4,g.random())
P.put('hend',finish(m,40,1.3,mossy=damp(.6,.7)))
P.save('rope')
