// The endless road: straights joined by turning platforms, dressed with ruins, trees and cliffs.
import {THREE,GEO,T,G} from './lib.js';import {leafMat} from './lib.js';import TIPS from './tips.json';import {WORLDS} from './worlds.js';import {coinSet} from './high.js';import {TILES,LEAD,TAIL,HANG,ropeY,ropeGeo} from './rope.js';
export const TL=6,LANE=1.7;const V=THREE.Vector3;
let seed=7;export const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};export const setSeed=s=>seed=s>>>0;
const rr=(a,b)=>a+(b-a)*rnd(),pick=a=>a[rnd()*a.length|0];
/* leaf clusters */
const card=(o,x,y,z,w,h,ry,rx,uv,sway=1,rz=0,bend=0)=>{const n=bend?4:1,e=new THREE.Euler(rx,ry,rz,'YXZ'),v=new V(),nn=new V(),b=o.p.length/3;for(let i=0;i<=n;i++)for(const s of[-.5,.5]){const t=i/n;v.set(s*w,t*h*(1-.15*bend*t),bend*h*t*t*.5).applyEuler(e);o.p.push(x+v.x,y+v.y,z+v.z);nn.set(0,.35,1).applyEuler(e);const c=o.c;if(c){nn.set(x+v.x-c[0],(y+v.y-c[1])*1.2+.3,z+v.z-c[2]).normalize()}o.n.push(nn.x,nn.y,nn.z);o.u.push(uv[0]+(s+.5)*uv[2],uv[1]+t*uv[2]);o.w.push(t*sway,o.sh?o.sh(x+v.x,y+v.y,z+v.z):.45+.55*t)}for(let i=0;i<n;i++){const a=b+i*2;o.i.push(a,a+1,a+3,a,a+3,a+2)}};
const nu=(o={})=>({p:[],n:[],u:[],w:[],i:[],...o}),geo=o=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(o.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(o.n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(o.u,2));g.setAttribute('aW',new THREE.Float32BufferAttribute(o.w,2));g.setIndex(o.i);return g};
const LC=(c,r)=>[c*.25+.003,(3-r)*.25+.002,.244],JC=(c,r)=>[c*.5+.004,(1-r)*.5+.003,.492];
function plants(){const g={};
 for(let k=0;k<2;k++){const o=nu({c:[0,0,0],sh:(x,y,z)=>Math.min(1,.25+Math.hypot(x,y*1.2,z)*.34+y*.12)});for(let i=0;i<52;i++){const a=i*2.4,u=1-2*(i+.5)/52,r=Math.sqrt(1-u*u),R=rr(.7,1.75);card(o,Math.cos(a)*r*R,u*R*.62-.4,Math.sin(a)*r*R,rr(1.3,1.9),rr(1.3,1.9),Math.atan2(Math.cos(a),Math.sin(a))+rr(-.7,.7),rr(-.2,1.2),k?pick([LC(1,0),LC(2,0)]):pick([LC(0,0),LC(1,0),LC(2,3)]),1,rr(-.5,.5))}g['can'+k]=[o,'leaf',.9]}
 let o=nu();for(let i=0;i<7;i++){const a=i*.9+rr(0,.5);card(o,Math.sin(a)*.1,0,Math.cos(a)*.1,1.25,1.25,a,.35+rr(0,.35),LC(1,1),.8,0,.3)}g.fern=[o,'leaf',1];
 o=nu();for(let i=0;i<5;i++)card(o,rr(-.3,.3),-.04,rr(-.25,.25),.8,.75,rr(0,6),rr(0,.25),pick([LC(2,1),LC(2,1),LC(3,1)]),.8);g.grass=[o,'leaf',1];
 o=nu();for(let i=0;i<5;i++)card(o,rr(-.2,.2),0,rr(-.2,.2),1.25,1.25,i*1.3,.3+rr(0,.3),LC(1,3),.8,0,.2);g.broad=[o,'leaf',1];
 o=nu({sh:()=>.85});for(let i=0;i<7;i++)card(o,.02+rr(0,.10),-rr(0,.5),(i-3)*.42,1.15,-rr(1.3,2.7),Math.PI/2+rr(-.2,.2),0,LC(0,1),.45);g.ivy=[o,'leaf',.8];
 o=nu();for(let i=0;i<15;i++){const a=i*2.4,l=i/15;card(o,Math.sin(a)*.08,0,Math.cos(a)*.08,1.5,rr(2.8,3.4),a,.5+l*1.0,JC(0,0),.7,0,.75)}g.palm=[o,'jun',1.6];
 o=nu();for(let i=0;i<8;i++){const a=i*2.4;card(o,Math.sin(a)*.08,0,Math.cos(a)*.08,1.6,rr(1.9,2.6),a,.25+i*.08,JC(1,0),.7,0,.55)}g.banana=[o,'jun',1.3];
 o=nu();for(let i=0;i<4;i++)card(o,rr(-.2,.2),-.03,rr(-.2,.2),1.6,1.6,i*1.57+rr(0,.5),.2,JC(1,1),.7);g.helico=[o,'jun',1];
 o=nu();for(let i=0;i<4;i++)card(o,0,-.03,0,1.7,1.7,i*1.57+rr(0,.5),.35,JC(0,1),.7);g.monst=[o,'jun',1];return g}
const GR=[1,1,.12,.35,1];
const OB={log:{kind:'jump',h:.62},beam:{kind:'slide'},shrine:{kind:'dodge'},bowl:{kind:'dodge'},rubble:{kind:'low',h:.42},gap:{kind:'gap'},holeA:{kind:'hole'},holeB:{kind:'hole'},bell:{kind:'dodge'},mill:{kind:'dodge'},vent:{kind:'dodge'}};
/* sculpted for close range (art/obst.py); name_ is the light version for further off */
const OBK=['log','beam','shrine','bowl','rubble','bell','gallow','mill','vent','lip','lipA','lipB'],NEAR=new Set(OBK);
export const LEGS=4;// straights per land
export class Course{constructor(scene,mat){this.scene=scene;this.pools={};this.mat=mat;const P=plants(),ms={};for(const k in P){const[o,a,s]=P[k];GEO[k]=geo(o);ms[a+s]??=leafMat(a,s);this.pool(k,ms[a+s],/can/.test(k)?700:260,/can|palm|banana/.test(k))}
  const cap={roadM:80,wallL0:60,wallL1:60,wallL2:60,wallL3:60,roadL0:60,roadL1:60,archL:110,wall0:60,wall1:60,wall2:60,wall3:60,column:70,cliff0:60,cliff1:60,cliff2:60,islet:120,tree0:30,tree1:30,tree2:30,shroom0:160,shroom1:160,basalt:90,cairn:40,hroadM:80,hroadL0:60,hroadL1:60,egate:1,crag0:50,crag1:50,crag2:50,jars:40,sill:30};for(const k of['road0','road1','road2','road3','roadL0','roadL1','roadM','wallL0','wallL1','wallL2','wallL3','gap','holeA','holeB','arch','archL','plaza','wall0','wall1','wall2','wall3','frieze','column','colbroke','gate','log','beam','shrine','bowl','rubble','tree0','tree1','tree2','cliff0','cliff1','cliff2','islet','tower0','tower1','bell','gallow','mill','vent','shroom0','shroom1','basalt','cairn','hroad0','hroad1','hroad2','hroad3','hroadL0','hroadL1','hroadM','hgap','hholeA','hholeB','egate','larch','larchb','beacon','gatehouse','crag0','crag1','crag2','sill','jars'])this.pool(k,mat.env,cap[k]||24,!/cliff|tower|islet/.test(k));
  for(const k of['hall0','hall1','hall2','hallL0','hallL1','hallL2','skygate','skygateL','citadel0','citadel1']){const a=GEO[k].attributes.aC.array;for(let i=0;i<a.length;i+=4)if(a[i+3]/40+.5>=5)a[i+1]=255}
  for(const[k,n]of[['hall0',14],['hall1',14],['hall2',14],['hallL0',40],['hallL1',40],['hallL2',40],['colossus',4],['colossusL',12],['skygate',2],['skygateL',5],['pylon',8],['chains',8],['citadel0',12],['citadel1',12]])this.pool(k,mat.env,n,!/citadel/.test(k));
  // the mortar bed was laid in squares and stuck out past the broken paving: trim it back under the stones
  for(const k of['gap','holeA','holeB','hgap','hholeA','hholeB']){const g=GEO[k];if(!g||g.trim_)continue;g.trim_=1;const p=g.attributes.position,X=g.index.array,co=g.attributes.aC.array,hi=k[0]=='h'&&k!='holeA'&&k!='holeB',o=[],lim=k.endsWith('A')?.88:-.86,v=new V();for(let i=0;i<X.length;i+=3){let flat=1,out=0;for(let j=0;j<3;j++){v.fromBufferAttribute(p,X[i+j]);if(hi?co[X[i+j]*4+1]<240||co[X[i+j]*4+2]!=102:Math.abs(v.y+.075)>.004)flat=0;if(k.endsWith('gap')?Math.abs(v.z)<1.76:v.x<lim&&(!hi||Math.abs(v.z)<2.75))out=1}if(!(flat&&out))o.push(X[i],X[i+1],X[i+2])}g.setIndex(o);
   // stones that hung in the air just short of the edge go back against it
   if(!k.endsWith('gap'))for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);if(p.getY(i)<-.12&&Math.abs(z)>1.9)p.setZ(i,z+Math.sign(z)*.42*Math.min(1,Math.max(0,(lim-.35-x)/.3)))}}
  for(const k of OBK){for(const q of[k,k+'_']){if(!this.pools[q])this.pool(q,mat.obs,k=='bowl'?90:50,1);this.pools[q].material=mat.obs;this.pools[q].renderOrder=q==k?-5:-4}}// drawn first: the road they hide is never shaded
  this.pool('rope',ropeGeo(),6,1);this.pool('gantry',mat.env,12,1);this.pool('hend',mat.env,12,1);this.pool('trolley',mat.env,6,1);
  const cs=coinSet();this.coin=cs.mesh;this.glint=cs.f;this.pops=[];scene.add(cs.mesh,cs.f);
  const fg=new THREE.PlaneGeometry(1,1);this.fire=new THREE.InstancedMesh(fg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{t:G.t,W:G.W},vertexShader:'varying vec2 v;varying float s,kH;void main(){v=uv;vec3 c=instanceMatrix[3].xyz;s=fract(dot(floor(c*4.+.5),vec3(.137,.211,.173)))*19.;vec3 r=vec3(viewMatrix[0][0],0.,viewMatrix[2][0]);r=normalize(r);float k=length(instanceMatrix[1].xyz);kH=k;vec3 p=c+(r*position.x*.9*(k>1.45?.85:1.)+vec3(0.,position.y+.38,0.))*k;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',fragmentShader:`uniform float t;uniform vec3 W[24];varying vec2 v;varying float s,kH;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
   // tongues that tear loose and thin out: a clear root, a bright heart, red ragged tips
   void main(){vec2 p=v;float y=p.y,jet=smoothstep(1.45,1.7,kH),T=t*mix(1.,1.45,jet),q1=n(vec2(p.x*2.6+s,y*2.4-T*2.5)),q2=n(vec2(p.x*6.5-s,y*5.5-T*4.6));p.x+=((q1-.5)*.62+(q2-.5)*.24)*smoothstep(0.,.75,y);
   float w=(.055+.27*pow(max(0.,1.-y),.65))*smoothstep(-.02,.14,y),d=abs(p.x-.5)/w,l=n(vec2(p.x*10.+s,y*4.2-T*5.2))*.55+n(vec2(p.x*24.-s,y*9.-T*8.5))*.45,H=(1.-d)*1.15+l*1.05-.50-y*.95;
   float a=smoothstep(.0,.30,H)*smoothstep(1.,.8,y)*mix(.45,1.,smoothstep(.0,.16,y)),e=clamp(H*1.05,0.,1.);vec3 c=mix(W[21]*.55,W[21]*1.5+W[22]*.18,smoothstep(.08,.42,e));c=mix(c,W[22]*vec3(.86,1.02,1.2),smoothstep(.40,.95,e));gl_FragColor=vec4(c*a*mix(.80,.50,jet),a);}`}),64);this.fire.frustumCulled=false;this.fire.renderOrder=8;scene.add(this.fire);this.reset()}
 pool(k,m,cap,cast){const i=new THREE.InstancedMesh(GEO[k],m,cap);i.count=0;i.frustumCulled=false;i.castShadow=cast;i.renderOrder=/^(road|wall)/.test(k)?-3:/^(hall[012]|skygate$|arch|gate)/.test(k)?-2:/^(hallL|skygateL|coloss)/.test(k)?-1:/^(cliff|tower|citadel|crag|islet)/.test(k)?2:0;i.receiveShadow=true;i.instanceMatrix.setUsage(THREE.DynamicDrawUsage);i.onBeforeShadow=()=>{i.userData.all=i.count;i.count=i.userData.near||0};i.onAfterShadow=()=>{i.count=i.userData.all};this.scene.add(i);this.pools[k]=i}
 /* the order of lands for this run, starting with the chosen one */
 reset(w0=0){this.order=[w0,...[4,0,1,2,3,4,0,1,2,3].slice((w0+1)%5+1,(w0+1)%5+5)];this.segs=[];this.n=0;this.far=[];this.last=null;for(let i=0;i<4;i++)this.grow()}
 frame(s){const th=-s.h*Math.PI/2;s.th=th;s.f=new V(-Math.sin(th),0,-Math.cos(th));s.r=new V(Math.cos(th),0,-Math.sin(th));return s}
 pos(s,x,y,d,out=new V()){return out.set(s.o.x+s.r.x*x+s.f.x*d,y,s.o.z+s.r.z*x+s.f.z*d)}
 put(s,k,x,y,d,ry=0,sc=1,sy=sc){const p=this.pos(s,x,y,d),m=new THREE.Matrix4().compose(p,new THREE.Quaternion().setFromAxisAngle(new V(0,1,0),s.th+ry),new V(sc,sy,sc)),e={k,m,p,d};s.items.push(e);return e}
 grow(){const i=this.n++,p=this.segs.at(-1),first=!p;const h=first?0:p.nh,w=this.order[(i/LEGS|0)%5],rope=w==4&&(i==1||i>1&&i%LEGS&&!p.rope&&rnd()<.5),n=first?15:rope?TILES+8+(rnd()*3|0):9+(rnd()*7|0),L=n*TL+9,s=this.frame({i,h,n,L,items:[],obs:[],seeds:[],fires:[],o:first?new V(0,0,0):this.pos(p,0,0,p.L)});s.w=w;s.mov=[];if(rope){const j=4,a=4.5+TL*j,b=a+TL*TILES;s.rope={t:'rope',d:a-1,a,b,d0:a-LEAD,d1:b+TAIL,j,hd:a-1.2}}s.nh=h?0:pick([-1,1]);s.dir=s.nh-h;/* +1 right, -1 left */
  s.bio=s.w==4?3:first?0:pick([0,1,2].filter(b=>b!==p.bio));this.dress(s,first);this.segs.push(s);
  this.far=this.far.filter(c=>!this.hits(s,c));if(i>=1)this.horizon(this.segs.at(-2));if(i==1)this.horizon(this.segs[0]);return s}
 hits(s,c){const x=c.p.x-s.o.x,z=c.p.z-s.o.z,a=x*s.r.x+z*s.r.z,b=x*s.f.x+z*s.f.z,q=c.r+7;return Math.abs(a)<q&&b>-q&&b<s.L+q}
 horizon(s){const hi=s.w==4,Y=hi?-46:-24;for(const sd of[-1,1])for(let d=-10;d<s.L+40;d+=hi?rr(34,60):rr(20,34)){const k=pick(hi?['cliff0','cliff0','cliff2']:['cliff0','cliff1','cliff2','cliff2']),sc=hi?rr(.5,.82):rr(.62,1.15),r=(k=='cliff1'?24:18)*sc*1.15,x=sd*(r+(hi?rr(38,150):rr(16,95))),c={k,p:this.pos(s,x,Y,d),r,sc,ry:rnd()*6,i:s.i};if(this.segs.some(q=>this.hits(q,c)))continue;c.e=this.put({...s,items:[]},k,x,Y,d,c.ry,sc);c.e.far=1;this.far.push(c);
    const H=J_[k]*sc+Y;for(let j=0;j<5;j++){const a=rnd()*6.28,q=r*.5*Math.sqrt(rnd());if(rnd()>WORLDS[s.w].trees*1.1)continue;c.sub??=[];const e=this.put({...s,items:[]},'can'+(j&1),x+Math.cos(a)*q,H-rr(0,2.5),d+Math.sin(a)*q,a,rr(2,3.4));e.far=1;c.sub.push(e)}}
  for(let q=0;q<(hi?3:2);q++){const sd=pick([-1,1]),k=pick(['citadel0','citadel1']),sc=rr(.7,1.15),c={k,r:36*sc,i:s.i},x=sd*rr(85,230),d=rr(-20,s.L+120),y=hi?rr(-46,-34):-24;c.p=this.pos(s,x,y,d);if(this.segs.some(z=>this.hits(z,c)))continue;c.e=this.put({...s,items:[]},k,x,y,d,rnd()*6,sc);c.e.far=1;this.far.push(c)}
  if(rnd()<(hi?.35:.75)){const sd=pick([-1,1]),c={k:pick(['tower0','tower1']),r:9,i:s.i};const x=sd*rr(24,60),d=rr(20,s.L),ty=hi?-26:-14;c.p=this.pos(s,x,ty,d);if(!this.segs.some(q=>this.hits(q,c))){c.e=this.put({...s,items:[]},c.k,x,ty,d,0,rr(1,1.35));c.e.far=1;this.far.push(c)}}}
 dress(s,first){this.grand(s,first);const W=WORLDS[s.w],B=s.bio,hard=Math.min(1,s.i/9);this.put(s,'plaza',0,0,0);let cur=0,run=0;s.mark=first?0:1;if(s.w==4&&first)this.gate(s);
  let cd=first?5:1,lastK='',walls=[pick(['wall0','wall1']),pick(['wall0','wall1'])];const fl=[];
  for(let j=0;j<s.n;j++){const d=4.5+TL*(j+.5);const hi=s.w==4;let k='road'+(rnd()*4|0),ry=pick([0,Math.PI]),ob=null;const rp=s.rope;if(rp&&j>=rp.j&&j<rp.j+TILES){if(j==rp.j)this.slide(s,rp,cur);cur=0;run=0;cd=1;continue}const calm=rp&&(j==rp.j-1||j==rp.j-2||j==rp.j+TILES||j==rp.j+TILES+1);
   if(cd<=0&&!calm&&j<s.n-1){const c=['log','beam','lane','gap','hole','low','bell','mill','vent'];const T=s.i<1?0:.35+hard*.65;let w=[1,1,1.15,B==1?.35:.9,B==0?.8:.25,.7,(s.w==3?1.5:.35)*T,(s.w==0?.9:.45)*T,(s.w==2?2.2:s.w==1?.4:0)*T];if(lastK)w[c.indexOf(lastK)]*=.3;let q=rnd()*w.reduce((a,b)=>a+b),z=0;while((q-=w[z])>0)z++;ob=lastK=c[z];cd=(rnd()<.35+hard*.45?1:2)+(first?1:0)}else cd--;
   if(ob=='gap'){k='gap';s.obs.push({d,t:'gap',a:d-1.75,b:d+1.75})}
   if(ob=='hole'){const two=rnd()<.5,m=pick([1,-1]);k=two?'holeA':'holeB';ry=m>0?0:Math.PI;s.obs.push({d,t:'hole',a:d-2.45,b:d+2.45,ok:x=>two?x*m>.55:x*m>-1.15,lanes:[-1,0,1].filter(l=>two?l*m>0:l*m>-1)})}
   if(ob=='log'||ob=='beam'){this.put(s,ob,0,0,d,pick([0,Math.PI])+rr(-.05,.05));s.obs.push({d,t:ob,...OB[ob]})}
   if(ob=='lane'||ob=='low'){let ls=[-1,0,1].sort(()=>rnd()-.5).slice(0,rnd()<.35+hard*.45?2:1);for(const l of ls){const o=ob=='low'?'rubble':pick(['shrine','bowl']);this.put(s,o,l*LANE,0,d,rnd()*6);s.obs.push({d,t:o,x:l*LANE,...OB[o]});if(o=='bowl')this.torch(s,l*LANE,d)}}
   if(ob=='bell'){const l=pick([-1,0,1]);this.put(s,'gallow',0,0,d);s.mov.push({k:'bell',d,l});s.obs.push({d,t:'bell',x:l*LANE,kind:'dodge'})}
   if(ob=='mill'){const l=pick([-1,0,1]);s.mov.push({k:'mill',d,l,a:rnd()*6});s.obs.push({d,t:'mill',x:l*LANE,kind:'dodge'})}
   if(ob=='vent'){for(const l of[-1,0,1].sort(()=>rnd()-.5).slice(0,rnd()<.4+hard*.3?2:1)){this.put(s,'vent',l*LANE,0,d,rnd()*6);s.mov.push({k:'jet',d,l,a:rnd()*6});s.obs.push({d,t:'vent',x:l*LANE,kind:'dodge'})}}
   if(ob=='gap'||ob=='hole')this.put(s,'lip'+(k=='gap'?'':k[4]),0,0,d,ry);s.last=ob;fl.push(ob);if(hi)k='h'+k;this.put(s,k,0,0,d,ry).road=k;const ar=this.put(s,'arch',0,0,d);ar.arch=1;
   // dressing
   const solid=ob!='gap'&&ob!='hole';
   if(hi)this.high(s,first,j,d,solid,ob,calm);
   for(const sd of[-1,1]){if(hi)continue;const o=sd<0?0:Math.PI;
    if(B==1&&solid){if(rnd()<.2)walls[(sd+1)/2]=pick(['wall0','wall1','frieze','wall0']);const w=walls[(sd+1)/2];if(j%5!=4)this.put(s,w,0,0,d,o);else if(rnd()<.7)this.put(s,pick(['column','colbroke']),sd*3.5,.0,d,rnd()*6);if(w!='frieze'&&rnd()<.55&&j%5!=4)this.put(s,'ivy',sd*3.44,rr(3.2,4.4),d+rr(-1,1),o,rr(.9,1.3))}
    if(B==2&&solid&&rnd()<.5)this.put(s,pick(['wall2','wall3','wall3']),0,0,d,o);
    if(B==0&&j%2==0&&rnd()<.62)this.put(s,rnd()<.6?'column':'colbroke',sd*3.75,-.15,d+rr(-.3,.3),rnd()*6);
    const g=B==2?5:B==1?2:2;for(let q=0;q<g;q++)if(solid&&rnd()<.72*GR[s.w]){if(s.w==1&&rnd()<.5){this.put(s,pick(['shroom0','shroom1']),sd*rr(2.95,3.6),0,d+rr(-2.8,2.8),rnd()*6,rr(.6,1.25));continue}this.put(s,pick(s.w==3?['grass','fern']:B==1?['fern','grass','grass']:['fern','fern','grass','broad','grass','monst','helico']),sd*rr(2.95,3.5),rnd()<.5?-.05:.1,d+rr(-2.8,2.8),rnd()*6,rr(.55,1.15))}
    if(s.w==2&&!s.busy(d,sd,3)&&rnd()<.55)this.put(s,'basalt',sd*rr(5.2,8.5),rr(-4.5,-1.2),d+rr(-3,3),rnd()*6,rr(.75,1.5));if(s.w==3&&solid&&rnd()<.16&&B!=1)this.put(s,'cairn',sd*3.35,.05,d+rr(-2,2),rnd()*6,rr(.8,1.1));
    if(B==2&&s.w<2&&!s.busy(d,sd,2)&&rnd()<.6)this.put(s,pick(['palm','banana','banana']),sd*rr(4.2,5.6),rr(-1.6,-.4),d+rr(-2,2),rnd()*6,rr(.9,1.35));
    if(!s.busy(d,sd,3)&&rnd()<(B==2?.42:B==0?.16:.2)*(.35+.65*W.trees)){const k=pick(['tree0','tree1','tree2']),x=sd*rr(6.4,10.5),y=rr(-5,-2),z=d+rr(-2,2),a=rnd()*6.28,c=rr(.8,1.15);this.put(s,k,x,y,z,a,c);this.put(s,'islet',x+sd*1.6,-24,z,a,.17*rr(.95,1.2),(24+y+1.5)/52);const ca=Math.cos(a),sa=Math.sin(a);for(const t of TIPS[k])if(rnd()<W.trees*1.15)this.put(s,pick(['can0','can1']),x+(t[0]*ca+t[2]*sa)*c,y+t[1]*c+.3,z-(-t[0]*sa+t[2]*ca)*c,rnd()*6,rr(.85,1.4)*(k=='tree2'?.75:1.1));for(let q=0;q<(s.w<2?4:0);q++){const b=rnd()*6;this.put(s,pick(s.w==1?['shroom0','shroom1','fern']:['fern','broad','banana','monst']),x+Math.cos(b)*rr(1.4,2.6),y+.1,z+Math.sin(b)*rr(1.4,2.6),b,rr(1,1.7))}}}
   if(B==1&&solid&&j%5==4&&!(s.gate_&&Math.abs(d-s.gate_)<9))this.put(s,'gate',0,0,d);
   // seeds: lines that show the safe way
   if(!first||j>0){const N=5,put=(x,q,y,big)=>s.seeds.push({x,d:d+(q-2)*1.2,y,big}),near=L=>L.reduce((a,b)=>Math.abs(b-cur)<Math.abs(a-cur)?b:a);
    if(ob=='log'||ob=='gap'){const big=rnd()<.16;for(let q=0;q<N;q++)put(cur*LANE,q,1.0+1.25*(1-(q-2)**2/5),big&&q==2);run=1}
    else if(ob&&ob!='beam'){const L=ob=='hole'?s.obs.at(-1).lanes:[-1,0,1].filter(l=>!s.obs.some(o=>o.d==d&&o.x==l*LANE));cur=near(L);for(let q=0;q<N;q++)put(cur*LANE,q,.95);run=1}
    else if(!ob&&(first&&j<4||rnd()<(run?.62:.34))){const to=rnd()<.5?cur:Math.max(-1,Math.min(1,cur+pick([-1,1]))),a=cur;for(let q=0;q<N;q++){const z=q/(N-1),k=z*z*(3-2*z);put((a+(to-a)*k)*LANE,q,.95)}cur=to;run=1}else run=0;
    if(s.i>0&&!ob&&rnd()<(this.luck||.05))s.seeds.push({x:pick([-1,0,1])*LANE,d,y:1,pw:pick(['ward','pull'])})}
  }
  // the turning platform at the end: wall ahead, fire beside the way out
  const e=s.L;this.put(s,'frieze',0,0,e+.9,Math.PI*1.5);this.put(s,'frieze',0,0,e+.9,Math.PI*1.5).skip=1;const sd=s.dir;this.put(s,'wall0',-sd*.9,0,e,sd>0?0:Math.PI);for(const q of[-1,1]){this.put(s,'bowl',sd*3.7,0,e+q*3.7,0);this.torch(s,sd*3.7,e+q*3.7)}this.put(s,'column',-sd*3.9,0,e+3.9);this.put(s,'fern',-sd*3.3,0,e+2.6,1,1.2);this.put(s,'broad',-sd*3.2,0,e-2.4,2,1);
  for(let q=0;q<7*GR[s.w];q++){const a=rnd()*6.28;this.put(s,pick(s.w==1?['shroom0','shroom1','fern','grass']:['fern','grass','broad','helico']),Math.cos(a)*4.3,0,e+Math.sin(a)*4.3,a,rr(.6,1))}s.items=s.items.filter(i=>!i.skip)}
 torch(s,x,d,y=1.05,k=1){s.fires.push({p:this.pos(s,x,y,d),d,k})}
 /* ---- the High Causeway ---- */
 gate(s){this.put(s,'egate',0,0,-2.9);this.put(s,'sill',0,.045,3.2);for(const q of[-1,1]){this.put(s,'bowl',q*3.75,0,-1.1);this.torch(s,q*3.75,-1.1);this.put(s,'jars',q*3.7,0,.9,q*1.3,1.1);for(let i=0;i<9;i++)this.put(s,pick(['grass','grass','fern','broad']),q*rr(3.4,4.4),0,rr(-2,4.2),rnd()*6,rr(.5,.95));this.put(s,'crag'+(q>0?2:0),q*16,-14,-9,q*2,1.35);this.rock(s,q*13.5,-6,4.2+q,1.1,1)}
  this.put(s,'cliff2',2,-38,-46,1,1.05)}
 rock(s,x,y,d,sc=1,tree){const k=pick([0,1,2]),H=[19,15,24][k]*sc,a=rnd()*6;this.put(s,'crag'+k,x,y-H,d,a,sc);for(let i=0;i<3;i++)this.put(s,pick(['fern','grass','broad']),x+rr(-1.4,1.4)*sc,y-.5*sc,d+rr(-1.4,1.4)*sc,rnd()*6,rr(.8,1.4));
  if(tree){const t=pick(['tree2','tree2','tree0']),c=rr(.62,.9),b=rnd()*6.28,ca=Math.cos(b),sa=Math.sin(b),ty=y-.9*sc;this.put(s,t,x,ty,d,b,c);for(const q of TIPS[t])if(rnd()<.95)this.put(s,pick(['can0','can1']),x+(q[0]*ca+q[2]*sa)*c,ty+q[1]*c+.3,d-(-q[0]*sa+q[2]*ca)*c,rnd()*6,rr(.75,1.15)*(t=='tree2'?.8:1.05)*c*1.2)}}
 /* the giant works: city fronts shoulder to shoulder, sky gates over the road, colossi, chain bridges and far citadels */
 grand(s,first){const hi=s.w==4,L=s.L,big=(k,x,y,d,ry,sc=1,sy)=>{const e=this.put(s,k,x,y,d,ry,sc,sy);e.big=k[0]=='h'?1:2;return e},rp=s.rope,Z=s.gz=[];// taken stretches: [from, to, side]
  const free=(a,b,sd)=>!Z.some(z=>a<z[1]&&b>z[0]&&(!sd||!z[2]||z[2]==sd)),coal=(x,y,d,k)=>this.torch(s,x,d,y,k);
  const colo=(d,x,y=-13)=>{for(const q of[-1,1]){big('colossus',q*x,y,d,(q<0?0:Math.PI)+q*.35,1.12);coal(q*(x-5.6),y+18.3,d+1.9*0,3.2);Z.push([d-8,d+8,q])}};
  if(rp)colo((rp.a+rp.b)/2-4,17,-15);
  else if(first){colo(68,15.5)}
  else if(rnd()<.55){const d=rr(34,L-30);if(rnd()<.55)colo(d,hi?14.5:15);else{big('skygate',0,0,d,0);Z.push([d-6.5,d+6.5,0]);s.gate_=d}}
  if(hi&&!rp){const d=first?33:s.gate_?0:rr(18,26);if(d&&d+34<L-12&&free(d-3,d+33)){this.put(s,'pylon',0,0,d);this.put(s,'chains',0,0,d);for(const q of[-1,1])coal(q*5.35,24,d,1.7);Z.push([d-3,d+33,0]);s.pyl=[d-3,d+33]}}
  if(first&&!hi){big('skygate',0,0,40,0);Z.push([33,47,0]);s.gate_=40}
  // the city runs in blocks, with open gaps where the sun comes through
  const p=hi?.42:[.80,.62,.74,.62][s.w];for(const sd of[-1,1]){let run=rnd()<p?1:0;for(let d=hi&&first?48:17;d<L-14;d+=12){if(rnd()<.36)run=rnd()<p?1:0;if(!run||!free(d-6.2,d+6.2,sd)||rp&&d>rp.a-9&&d<rp.b+9)continue;const x=(hi?8.6:7.6)+pick([0,0,.5,1.1]),k=pick(['hall0','hall1','hall2','hall0','hall1']),y=rr(-2.2,1.2);big(k,sd*x,y,d,sd<0?0:Math.PI);Z.push([d-6,d+6,sd])}}
  s.busy=(d,sd,m=1)=>!free(d-m,d+m,sd)}
 /* a stretch with no road at all: only a rope from one frame to the other */
 slide(s,o,cur){s.obs.push(o);const r=this.put(s,'rope',0,0,o.d0);r.far=1;this.pos(s,0,0,(o.a+o.b)/2,r.p);this.put(s,'gantry',0,0,o.d0);this.put(s,'gantry',0,0,o.d1,Math.PI);this.put(s,'hend',0,0,o.a);this.put(s,'hend',0,0,o.b,Math.PI);
  for(let d=o.a+5;d<o.b-3;d+=rr(6,10)){const q=pick([-1,1]);this.rock(s,q*rr(9,16),rr(-9,-2),d,rr(.8,1.25),rnd()<.75);if(rnd()<.6)this.rock(s,-q*rr(11,22),rr(-13,-5),d+rr(-2,2),rr(.8,1.2),rnd()<.5)}this.rock(s,pick([-1,1])*rr(4,6),-9.4,(o.a+o.b)/2+rr(-6,6),1,0);
  // coins swing from side to side along the ride
  let l=0,n=0,w=pick([-1,1]);for(let d=o.a+2;d<o.b-2;d+=1.35,n++){const z=n%7/6,t=n%14<7?w:(n/14|0)%2?0:-w;if(n%7==0)s.sl0=l;l=s.sl0+(t-s.sl0)*Math.min(1,z*1.6);s.seeds.push({x:l*LANE,d,y:ropeY(o,d)-HANG+.95+.28*l*l,big:n==(((o.b-o.a)/2.7)|0),hang:1})}}
 high(s,first,j,d,solid,ob,calm){const free=j-(s.mark??0);let L=null;
  if(first)L={1:'beacon',4:'larch',7:'rocks',10:'gatehouse',13:'larchb'}[j];else if(solid&&!calm&&free>=3&&j<s.n-1){L=pick(['beacon','larch','larchb','gatehouse','rocks','beacon'].filter(k=>k!=this.last));s.mark=j}
  if(L=='rocks'&&(s.busy(d,-1,7)||s.busy(d,1,7)))L=null;if((L=='gatehouse'||L=='larch'||L=='larchb'||L=='beacon')&&(s.gate_&&Math.abs(d-s.gate_)<10||s.pyl&&d>s.pyl[0]-3&&d<s.pyl[1]+2||L!='beacon'&&(s.busy(d,-1,2)||s.busy(d,1,2))&&L=='gatehouse'))L=null;if(L)this.last=L;const flat=!ob&&solid;
  if(L=='beacon'){for(const q of[-1,1]){this.put(s,'beacon',q*4.45,0,d);this.torch(s,q*4.45,d,7.55,1.15)}if(flat)this.put(s,'sill',0,.045,d)}
  else if(L=='larch'||L=='larchb'){this.put(s,L,0,0,d,L=='larchb'?pick([0,Math.PI]):0);if(flat)this.put(s,'sill',0,.045,d)}
  else if(L=='gatehouse'){this.put(s,L,0,0,d,pick([0,Math.PI]));if(flat)this.put(s,'sill',0,.045,d)}
  else if(L=='rocks')for(const q of[-1,1])this.rock(s,q*rr(9,10.5),rr(-1.2,1.6),d,rr(1,1.25),1);
  for(const q of[-1,1]){if(L!='rocks'&&L!='gatehouse'&&!(calm&&rnd()<.6)&&rnd()<.30)s.busy(d,q,6)||this.rock(s,q*rr(11,20),rr(-7,0),d+rr(-2,2),rr(.8,1.35),rnd()<.7);
   if(solid){for(let i=0;i<8;i++)if(rnd()<.72)this.put(s,pick(['grass','grass','grass','grass','fern']),q*rr(2.5,2.98),-.02,d+rr(-2.9,2.9),rnd()*6,rr(.38,.82));if(rnd()<.35)this.put(s,pick(['fern','broad']),q*rr(3.5,3.7),-.35,d+rr(-2.8,2.8),rnd()*6,rr(.6,1));if(!ob&&rnd()<.16)this.put(s,'jars',q*2.72,.02,d+rr(-2.4,2.4),rnd()*6,rr(.6,.8))}}}
 trim(k){while(this.segs[0].i<k-1){const g=this.segs.shift();this.far=this.far.filter(c=>c.i>=g.i)}while(this.segs.at(-1).i<k+3)this.grow()}
 /* fill the instance pools with what the camera can see */
 fill(cam,dir,cur){const c={},v=new V(),M=this.pools;let pass=1;for(const k in M)c[k]=0;const add=(e,near)=>{if(pass&&e.far)return;v.copy(e.p).sub(cam);const D=v.length();if(pass?D>48:D<=48&&!e.far)return;const b=v.x*dir.x+v.z*dir.z;if(b<-(e.far?30:16)&&D>16||D>(e.far?330:190))return;if(b<D*.45&&D>34)return;let k=e.k;if(e.big&&D>(e.big==2?58:34))k=k.replace(/^(hall|colossus|skygate)/,'$1L');if(e.road&&D>17){const i=k.indexOf('road');if(i>=0)k=k.slice(0,i+4)+(D>52?'M':'L'+(k.charCodeAt(i+4)&1))}if(D>19&&NEAR.has(k))k+='_';if(D>40&&k.startsWith('wall'))k='wallL'+k[4];if(e.arch&&(D>27||near))k='archL';if(/fern|grass|broad|monst|helico/.test(k)&&D>75)return;const m=M[k];if(c[k]<m.instanceMatrix.count){m.setMatrixAt(c[k]++,e.m)}};
  for(const s of this.segs)for(const e of s.items)add(e,s.i==cur);for(const k in M)M[k].userData.near=c[k];pass=0;for(const s of this.segs)for(const e of s.items)add(e,s.i==cur);for(const f of this.far){add(f.e);if(f.sub)for(const e of f.sub)add(e)}for(const k in M){if(/^(bell|mill)_?$|^trolley$/.test(k))continue;M[k].count=c[k];M[k].instanceMatrix.needsUpdate=true}
  let n=0;const m=new THREE.Matrix4();for(const s of this.segs)for(const f of s.fires)if(n<40&&f.p.distanceTo(cam)<120){m.makeScale(1.15,1.25*(f.k||1),1);m.setPosition(f.p.x,f.p.y,f.p.z);this.fire.setMatrixAt(n++,m)}this.fires=n;this.fire.count=n;this.fire.instanceMatrix.needsUpdate=true}
 /* moving hazards: where they are depends on how far away you are, so they always arrive honestly */
 fillMoving(Q,t,emit){const M=this.pools,c={bell:0,mill:0,bell_:0,mill_:0},m=new THREE.Matrix4(),e=new THREE.Euler(),q=new THREE.Quaternion(),p=new V(),one=new V(1,1,1);let n=this.fires||0;
  for(const s of this.segs){if(s.i<Q.seg.i||s.i>Q.seg.i+1)continue;for(const o of s.mov){const at=s.i==Q.seg.i?o.d-Q.d:o.d+Q.seg.L-Q.d;if(at<-12||at>95)continue;const far=Math.max(0,at-2);
   if(o.k=='bell'){const g=Math.asin(o.l*LANE/3.35),k=1-Math.exp(-far*.045),a=g*Math.cos(far*.17)+(o.l?0:.52*Math.sin(far*.17))*k;this.pos(s,0,4.46,o.d,p);q.setFromEuler(e.set(0,s.th,a,'YXZ'));if(at<0)q.setFromEuler(e.set(0,s.th,g+at*.05*(o.l||1),'YXZ'));m.compose(p,q,one);const K=at>19?'bell_':'bell';if(c[K]<24)M[K].setMatrixAt(c[K]++,m)}
   else if(o.k=='mill'){const z=at*.55;this.pos(s,o.l*LANE,.83,o.d+(s.i==Q.seg.i?z:Math.min(z,s.L-o.d-6)),p);q.setFromEuler(e.set(z/.83+o.a,s.th+.06*Math.sin(at*.3)*Math.min(1,far*.1),0,'YXZ'));m.compose(p,q,one);const K=at*1.55>19?'mill_':'mill';if(c[K]<24)M[K].setMatrixAt(c[K]++,m);if(at<45&&Math.random()<.5)emit(p.x,p.y-.75,p.z)}
   else{const w=at<Math.max(16,Q.v*1.25)?1:.25+.2*Math.sin(t*5+o.a);for(let i=0;i<3&&n<60;i++){this.pos(s,o.l*LANE+(i-1)*.22,.1+(i==1?.2:0),o.d+(i-1)*.12,p);const H=(1.5+1.7*w*(i==1?1.25:.8));m.makeScale(1,H,1);m.setPosition(p);this.fire.setMatrixAt(n++,m)}}}}
  let tn=0;for(const s of this.segs){const o=s.rope;if(!o||tn>5)continue;if(Q.rope==o&&this.held)m.copy(this.held);else{this.pos(s,0,ropeY(o,o.hd),o.hd,p);const sw=o.hd<o.a?.05*Math.sin(t*1.7):(o.sw=(o.sw||0)*.985)*Math.sin(t*4);m.compose(p,q.setFromEuler(e.set(0,s.th,sw,'YXZ')),one)}M.trolley.setMatrixAt(tn++,m)}M.trolley.count=M.trolley.userData.near=tn;M.trolley.instanceMatrix.needsUpdate=true;
  this.fire.count=n;this.fire.instanceMatrix.needsUpdate=true;for(const k in c){M[k].count=M[k].userData.near=c[k];M[k].instanceMatrix.needsUpdate=true}}
 /* coins turn a little out of step, so a glint runs down every line; a taken coin leaps, spins and shrinks away */
 fillCoins(cam,t,dt,P){let n=0,k=0;const m=new THREE.Matrix4(),q=new THREE.Quaternion(),p=new V(),sc=new V(),up=new V(0,1,0),C=this.coin,F=this.glint,gold=this.cA??=new THREE.Color(1.12,1.04,.86),rose=this.cB??=new THREE.Color(1.5,.62,.42),tone=this.cC??=new THREE.Color(),lean=this.qL??=new THREE.Quaternion(),fw=this.vF??=new V(0,0,1);let near=0;const spark=(x,y,z,s,kind,l)=>{if(k<160){m.makeScale(s,kind,l);m.setPosition(x,y,z);F.setMatrixAt(k++,m)}};
  for(const s of this.segs)for(const e of s.seeds){if(e.pw)continue;let z=e.big?1.08:.70,a=t*2.5-e.d*.32+(e.big?1:0);
   if(e.got){e.gt=(e.gt||0)+dt/.36;if(e.gt>=1)continue;const g=e.gt;e.at??=p.copy(e.fx||this.pos(s,e.x,e.y,e.d)).sub(P).clone();p.copy(P).addScaledVector(e.at,1-g);p.y+=g*(2.6-g*.9);z*=1.12-g*g*.95;a+=g*14}
   else if(e.fx)p.copy(e.fx);else this.pos(s,e.x,e.y+.05*Math.sin(t*2.6-e.d*.5),e.d,p);
   const D=p.distanceTo(cam);if(n>=420||D>95||e.hang&&!e.got&&D<3)continue;q.setFromAxisAngle(up,s.th+a).multiply(lean.setFromAxisAngle(fw,.13*Math.sin(e.d*2.7+e.x)));const v_=(e.d*7.31+e.x*3.7)%1;tone.copy(e.big?rose:gold).multiplyScalar(.90+.16*Math.abs(v_));tone.b*=1-.14*Math.abs(v_);C.setColorAt(n,tone);if(D<24)near=n+1;C.setMatrixAt(n++,m.compose(p,q,sc.setScalar(z)));
   const f=Math.cos(a*2+.9);if(f>.93&&D<60)spark(p.x+.12*z,p.y+.15*z,p.z,(.5+D*.022)*z,0,(f-.93)/.07)}
  this.pops=this.pops.filter(o=>(o.l-=dt/.34)>0);for(const o of this.pops)spark(P.x+o.x,P.y+o.y,P.z+o.z,o.s,1,o.l);
  C.count=n;C.userData.near=near;C.instanceMatrix.needsUpdate=true;C.instanceColor.needsUpdate=true;F.count=k;F.instanceMatrix.needsUpdate=true}}
const J_={cliff0:78,cliff1:105,cliff2:52};
