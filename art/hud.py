# The screen furniture, sculpted and lit like everything else: ember gauge, score plate, coin. Rendered with a clear background.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
WHAT=os.environ.get('WHAT','gauge');OUTD=os.path.join(HERE,'out')
sc=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
def mat(name,base,rough,metal,b2=None,scale=6,bump=.25):
    mt=bpy.data.materials.new(name);mt.use_nodes=True;N=mt.node_tree;p=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED');L=N.links.new
    p.inputs['Metallic'].default_value=metal;tc=N.nodes.new('ShaderNodeTexCoord');no=N.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=9;L(tc.outputs['Object'],no.inputs['Vector'])
    geo=N.nodes.new('ShaderNodeNewGeometry');cr=N.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.44;cr.color_ramp.elements[1].position=.56;L(geo.outputs['Pointiness'],cr.inputs[0])
    mx=N.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*(b2 or base),1);mx.inputs[7].default_value=(*base,1);ad=N.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L(no.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.7;ad.inputs[2].default_value=-.25;a2=N.nodes.new('ShaderNodeMath');a2.operation='ADD';a2.use_clamp=True;L(ad.outputs[0],a2.inputs[0]);L(cr.outputs[0],a2.inputs[1]);L(a2.outputs[0],mx.inputs[0]);L(mx.outputs[2],p.inputs['Base Color'])
    rr=N.nodes.new('ShaderNodeMapRange');rr.inputs[3].default_value=rough+.2;rr.inputs[4].default_value=rough-.06;L(a2.outputs[0],rr.inputs[0]);L(rr.outputs[0],p.inputs['Roughness'])
    n2=N.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=scale*7;n2.inputs['Detail'].default_value=6;L(tc.outputs['Object'],n2.inputs['Vector']);bu=N.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.02;L(n2.outputs[0],bu.inputs['Height']);L(bu.outputs[0],p.inputs['Normal']);return mt
MT={STONE:mat('stone',(.20,.165,.125),.55,0,(.026,.021,.018),7,.6),BRONZE:mat('bronze',(.86,.52,.20),.26,1,(.13,.085,.04),6,.18),BARK:mat('iron',(.24,.21,.19),.38,.9,(.03,.026,.024),7,.3),LEATHER:mat('gold',(1.,.66,.20),.20,1,(.40,.20,.05),5,.08)}
em=bpy.data.materials.new('glow');em.use_nodes=True;pp=next(n for n in em.node_tree.nodes if n.type=='BSDF_PRINCIPLED');pp.inputs['Base Color'].default_value=(.30,.03,0,1);pp.inputs['Roughness'].default_value=.3;pp.inputs['Emission Color'].default_value=(1,.20,.02,1);pp.inputs['Emission Strength'].default_value=1.5;MT[GLOW]=em
def obj(m,smooth=True):
    v=np.concatenate(m.v);f=np.concatenate(m.f);c=np.concatenate(m.c)
    for k in np.unique(c[:,3]):
        q=c[f[:,0],3]==k;me=bpy.data.meshes.new('m');me.from_pydata(v.tolist(),[],f[q].tolist());me.validate();o=bpy.data.objects.new('m',me);sc.collection.objects.link(o);me.materials.append(MT[int(k)])
        bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-4);bpy.ops.mesh.normals_make_consistent();bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.shade_smooth();o.select_set(False)
ring=lambda c,r,n=72:[np.array(c)+(math.cos(a)*r,math.sin(a)*r,0)for a in np.linspace(0,math.tau,n)]
def shot(name,w,h,span,lights=1,spp=40):
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=span;co=bpy.data.objects.new('c',cam);co.location=(CX,CY,12);sc.collection.objects.link(co);sc.camera=co
    r=sc.render;r.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.cycles.device='CPU';r.threads_mode='FIXED';r.threads=4;r.film_transparent=True;r.resolution_x=w;r.resolution_y=h;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.42,.50,.62,1);bg.inputs[1].default_value=.35*lights
    if lights:
        for loc,e,s,col in(((-4,5,6),420,2.,(1,.86,.68)),((5,1,3),130,3.,(.55,.72,1)),((0,-6,4),70,3,(1,.6,.35)),((-1,3,9),120,6,(1,1,1))):
            l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;l.color=col;o=bpy.data.objects.new('l',l);o.location=loc;t=np.array((CX,CY,0))-np.array(loc);from mathutils import Vector;o.rotation_euler=Vector(t).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    r.filepath=f'{OUTD}/{name}.png';bpy.ops.render.render(write_still=True)
CX=CY=0
if WHAT in('gauge','gaugeon'):
    m=M()
    # medallion: rayed stone collar, bronze rings, open middle
    for i in range(22):a=(i+.5)/22*math.tau;block(m,(math.cos(a)*.93,math.sin(a)*.93,-.04),(.30,.235,.34),3,.05,.012,.5,mt=rot('z',a))
    tube(m,ring((0,0,.10),.76),.085,14,BRONZE,0,.5,.006);tube(m,ring((0,0,.16),.655),.040,12,LEATHER,0,.5,.004);tube(m,ring((0,0,.02),1.10),.045,10,BRONZE,0,.5,.006)
    for i in range(44):a=i/44*math.tau;q=M();lathe(q,[(.004,-.03),(.024,-.018),(.03,0),(.024,.018),(.004,.03)],10,mat=LEATHER,rough=0);m.join(q,None,(math.cos(a)*.765,math.sin(a)*.765,.195))
    # rails
    for s in(-1,1):
        for i in range(17):y=-1.06-i*.262;block(m,(s*.375,y,-.06),(.20,.25,.34),3,.035,.010,.5)
        tube(m,[(s*.262,y,.10)for y in np.linspace(-.95,-5.42,30)],.038,10,BRONZE,0,.5,.006);tube(m,[(s*.49,y,.04)for y in np.linspace(-.95,-5.42,30)],.026,8,BRONZE,0,.5,.006)
    for y in(-2.0,-3.1,-4.2):
        for s in(-1,1):block(m,(s*.375,y,.12),(.30,.09,.14),3,.02,.004,0,mat=BRONZE)
    a=np.linspace(math.pi,math.tau,18);tube(m,[(math.cos(t)*.262,-5.40+math.sin(t)*.262,.10)for t in a],.038,10,BRONZE,0,.5,.006)
    for i in range(9):t=math.pi*(1+(i+.5)/9);block(m,(math.cos(t)*.375,-5.42+math.sin(t)*.375,-.06),(.20,.16,.34),3,.03,.008,.4,mt=rot('z',t))
    lathe(m,[(.004,0),(.10,.02),(.13,.10),(.08,.2),(.02,.42),(.004,.5)],20,(0,-5.80,0),rot('x',math.pi),mat=BRONZE,rough=.002)
    # the Undermason, plate by plate, climbing the tube and clamping the ring in its jaws
    T=np.linspace(0,1,64);pts=[]
    for t in T:
        y=-5.75+t*4.95;amp=.34+.16*t;ph=t*math.tau*2.02+.6;pts.append((math.sin(ph)*amp*1.35,y,math.cos(ph)*.40+.12))
    pts=np.array(list(pts)+[(-.84,-.45,.30),(-.98,.05,.34),(-.94,.50,.38),(-.72,.88,.40),(-.38,1.10,.42)]);c=spline(pts,240);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];n=int(L[-1]/.165)
    for i in range(n):
        u=i/(n-1);at=np.array([np.interp(u*L[-1],L,c[:,k])for k in range(3)]);b=np.array([np.interp(min(L[-1],u*L[-1]+.04),L,c[:,k])for k in range(3)]);a_=np.array([np.interp(max(0,u*L[-1]-.04),L,c[:,k])for k in range(3)])
        if at[2]<.02 and abs(at[0])<.17 and at[1]<-.9:continue
        f=nz(b-a_);r=.085+.125*sm(0,.35,u);up=np.array((0,0,1.));out=np.array((at[0]*.5,0,1.));up=nz(out-f*(out@f));x=np.cross(up,f);q=M();S=np.array((1.28,.72,.80))
        U,V=np.meshgrid(np.linspace(0,math.tau,33),np.linspace(.001,math.pi-.001,18),indexing='ij');d=np.stack([np.sin(V)*np.cos(U),np.cos(V),np.sin(V)*np.sin(U)],-1).reshape(-1,3);d=np.sign(d)*np.abs(d)**.72;pp_=d*S;pp_[:,2]+=.16*np.exp(-(d[:,0]/.16)**2)*(d[:,2]>0)+.05*np.sin(d[:,0]*14)*(d[:,2]>0);pp_[:,1]-=.32*np.abs(d[:,0])**2
        B=np.stack([x,f,up],1);q.add(pp_@B.T*r,grid(32,17),0,.5,BARK if i%2 else STONE);m.join(q,None,at)
        for s in(-1,1):
            k=np.array((s*1.0,.1+.25*math.sin(i*1.3),-.05));P3=[k*1.05,k+(s*.75,.20,.25),k+(s*1.25,-.25,-.35)];tube(m,spline([at+(p@B.T)*r for p in P3],8),np.linspace(.030,.010,8)*(.6+.6*u),7,BRONZE,0,.5,.01)
    # head: brow plates, ember eyes, mandibles round the ring
    h=np.array((-.05,1.13,.46));q=M();U,V=np.meshgrid(np.linspace(0,math.tau,65),np.linspace(.001,math.pi-.001,40),indexing='ij');d=np.stack([np.cos(V),np.sin(V)*np.cos(U),np.sin(V)*np.sin(U)],-1).reshape(-1,3);v=np.sign(d)*np.abs(d)**.8*(.40,.30,.27);v[:,2]+=.07*np.exp(-(d[:,1]/.12)**2)*(d[:,2]>0)+.03*np.sin(d[:,0]*11)*(d[:,2]>0)*sm(.8,.2,np.abs(d[:,0]));q.add(v,grid(64,39),0,.5,STONE);m.join(q,rot('z',-.18),h)
    for s in(-1,1):
        e=h+rot('z',-.18)@np.array((.20,s*.14,.235));q=M();lathe(q,[(.003,-.045),(.04,-.03),(.052,0),(.04,.03),(.003,.045)],16,mat=GLOW,rough=0);m.join(q,rot('x',1.57),e);tube(m,ring(e+(0,0,.01),.062,20),.016,7,BRONZE,0,.5,0)
        tube(m,spline([h+(-.3,s*.2,.1),h+(-.30,s*.36,.12),h+(-.16,s*.50+.03,.06),h+(.02,s*.54+.06,0)],14),np.linspace(.05,.012,14),9,BRONZE,0,.5,.01)
        tube(m,spline([h+(.28,s*.10-.04,.10),h+(.52,s*.20-.10,.14),h+(.62,s*.12-.22,.10),h+(.56,s*.03-.32,.02)],16),np.linspace(.075,.014,16),12,BRONZE,0,.5,.01)
    obj(m);CX,CY=0,-2.32
    if WHAT=='gaugeon':
        MT[GLOW].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9
        def g_(x,y,sx,sy,e):
            l=bpy.data.lights.new('g','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=(1,.36,.07);o=bpy.data.objects.new('g',l);o.location=(x,y,-.12);o.rotation_euler=(math.pi,0,0);sc.collection.objects.link(o)
        g_(0,-3.3,.42,4.5,300);g_(0,0,1.1,1.1,160)
        for y in np.linspace(-5.3,-1,9):
            l=bpy.data.lights.new('p','POINT');l.energy=9;l.shadow_soft_size=.12;l.color=(1,.36,.07);o=bpy.data.objects.new('p',l);o.location=(0,y,.30);sc.collection.objects.link(o)
        for k in range(8):
            l=bpy.data.lights.new('p','POINT');l.energy=9;l.shadow_soft_size=.12;l.color=(1,.36,.07);o=bpy.data.objects.new('p',l);o.location=(math.cos(k*.785)*.45,math.sin(k*.785)*.45,.42);sc.collection.objects.link(o)
        shot('gaugeon',300,888,8.1,0)
    else:shot('gauge',300,888,8.1)
if WHAT=='plate':
    m=M();W,H=3.3,.74
    def sl(q,h):return -.07*sm(h[0]-.16,h[0]-.24,np.abs(q[:,0]))*sm(h[1]-.12,h[1]-.18,np.abs(q[:,1]))*(q[:,2]>0)
    block(m,(.15,0,0),(W,H,.22),(110,40,2),.06,.018,1.2,rel=sl)
    for y in(-1,1):tube(m,[(x,y*(H/2-.03),.12)for x in np.linspace(-1.35,1.75,40)],.030,9,BRONZE,0,.5,.008)
    tube(m,[(1.76,y,.12)for y in np.linspace(-.34,.34,12)],.030,9,BRONZE,0,.5,.008)
    for y in(-1,1):
        for x in(1.76,):q=M();lathe(q,[(.004,-.05),(.05,-.03),(.06,0),(.05,.03),(.004,.05)],14,mat=LEATHER,rough=0);m.join(q,rot('x',1.57),(x,y*.34,.14))
    # curled shell end with a live ember in it
    t=np.linspace(0,math.tau*1.9,120);tube(m,np.stack([-1.42+np.cos(t+.5)*(.47-.15*t/6),np.sin(t+.5)*(.47-.15*t/6),.14+.012*t],1),np.linspace(.085,.03,120),12,BRONZE,0,.5,.006)
    for i in range(12):a=i/12*math.tau;block(m,(-1.42+math.cos(a)*.50,math.sin(a)*.50,-.02),(.17,.23,.2),3,.03,.01,.4,mt=rot('z',a))
    q=M();U,V=np.meshgrid(np.linspace(0,math.tau,33),np.linspace(.001,math.pi-.001,18),indexing='ij');q.add((np.stack([np.sin(V)*np.cos(U),np.cos(V),np.sin(V)*np.sin(U)],-1)*.15).reshape(-1,3),grid(32,17),0,.5,GLOW);m.join(q,None,(-1.42,0,.12))
    obj(m);CX=-.05;shot('plate',620,192,3.95)
if WHAT=='coin':
    Z=int(os.environ.get('SIZE',128));N=420 if Z<200 else 1100;x,y=np.meshgrid(np.linspace(-1,1,N),np.linspace(-1,1,N),indexing='ij');r=np.hypot(x,y);a=np.arctan2(x,y);fl=lambda x,y:np.hypot(x*(1.45+1.9*np.maximum(0,y+.02)),(y-.04)*.92);st=lambda a,b,q:sm(a,b,q)if a<b else 1-sm(b,a,q)
    h=.55*st(.86,.90,r);k=((a/math.tau*44)%1)-.5;h+=.42*st(.030,.012,np.hypot(k*math.tau*.805/44,r-.805))+.30*st(.022,.008,np.abs(r-.735))+.34*st(.1,.62,np.cos(a*16))*st(.50,.53,r)*st(.70,.66,r-.03*np.cos(a*16))+.26*st(.024,.008,np.abs(r-.475))+.62*st(.33,.245,fl(x,y))-.5*st(.150,.105,fl(x*1.05,y+.055)*1.02)
    v=np.stack([x,y,h*.075],-1).reshape(-1,3);f=grid(N-1,N-1);f=f[(r.ravel()[f]<1).all(1)];m=M();m.add(v,f,0,.5,LEATHER);tube(m,ring((0,0,-.02),.985,120),.05,10,LEATHER,0,.5,0);q=M();q.add([(math.cos(t)*.15*(1 if 0 else 1),math.sin(t)*.2-.03,.055)for t in np.linspace(0,math.tau,40)]+[(0,-.03,.07)],[(i,i+1,40)for i in range(39)],0,.5,GLOW);q.v[0]*= (.72,.8,.0);q.v[0]+=(0,-.02,.012);m.join(q);obj(m);shot('coin'if Z<200 else'coin_big',Z,Z,2.12)
