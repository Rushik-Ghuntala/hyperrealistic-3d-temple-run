// The High Causeway's sea of cloud and its birds, and the struck gold coins used in every land.
import {THREE,G,NOISE,AIR} from './lib.js';
const U=()=>({t:G.t,sunD:G.sunD,sunC:G.sunC,fogK:G.fogK,W:G.W});
/* a displaced sheet of billows, fine near the runner and coarse far away */
export function clouds(){const nr=150,ns=200,p=[],ix=[];for(let i=0;i<=nr;i++){const r=1.5+640*(i/nr)**2.4;for(let j=0;j<ns;j++){const a=j/ns*Math.PI*2;p.push(Math.cos(a)*r,0,Math.sin(a)*r)}}for(let i=0;i<nr;i++)for(let j=0;j<ns;j++){const a=i*ns+j,b=i*ns+(j+1)%ns;ix.push(a,b,a+ns,b,b+ns,a+ns)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);
 const C=`float bl(vec2 p){return abs(vn(p)*2.-1.);}
 float big(vec2 p){p+=t*vec2(.35,.12);return fb(p*.016)*15.+bl(p*.045+3.)*5.;}
 float mid(vec2 p){p+=t*vec2(.55,.18);return bl(p*.11+7.)*2.5+bl(p*.24)*1.25;}
 float fin(vec2 p){p+=t*vec2(.8,.3);return bl(p*.55)*.62+bl(p*1.2+5.)*.30+bl(p*2.6)*.13;}`;
 const m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:U(),side:THREE.DoubleSide,vertexShader:NOISE+'uniform float t;varying vec3 p;'+C+'void main(){vec4 q=modelMatrix*vec4(position,1.);float L=length(position.xz);q.y+=big(q.xz)+mid(q.xz)*smoothstep(260.,60.,L);p=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',
 fragmentShader:NOISE+AIR+C+/*glsl*/`varying vec3 p;float H(vec2 u,float k){return big(u)+mid(u)+fin(u)*k;}
 void main(){vec3 v=p-cameraPosition;float L=length(v);v/=L;float k=smoothstep(110.,15.,L),e=.35+L*.012;float h=H(p.xz,k);vec3 n=normalize(vec3(h-H(p.xz+vec2(e,0.),k),e*1.15,h-H(p.xz+vec2(0.,e),k)));
 float dl=dot(n,sunD),wr=smoothstep(-.55,.95,dl),hi=smoothstep(4.,17.,h),f=pow(max(dot(v,sunD),0.),5.);
 vec3 c=mix(W[10],W[11],wr*.72+.28*hi);c+=W[3]*f*(.25+.75*pow(1.-max(dot(-v,n),0.),2.))*.55;c*=.80+.26*hi;
 gl_FragColor=vec4(fogIt(c,cameraPosition,p),1.);}`}));m.frustumCulled=false;m.position.y=-25;return m}
/* birds: two triangles a wing, flapping in the vertex shader */
export function birds(){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([0,0,-.28,0,0,.22,.55,0,-.05, .55,0,-.05,0,0,.22,1.15,0,.22, 0,0,-.28,-.55,0,-.05,0,0,.22, -.55,0,-.05,-1.15,0,.22,0,0,.22, 0,.02,-.5,.07,0,.1,-.07,0,.1, -.07,0,.1,.07,0,.1,0,0,.5],3));
 const n=22,m=new THREE.InstancedMesh(g,new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:U(),vertexShader:'uniform float t;varying vec3 w;void main(){float s=instanceMatrix[3].x*3.1+instanceMatrix[3].z;vec3 q=position;float a=sin(t*(6.5+fract(s)*2.)+s)*smoothstep(-.5,.4,sin(t*.5+s));q.y+=abs(q.x)*(.15+a*.55)+max(abs(q.x)-.55,0.)*a*.5;vec4 p=modelMatrix*instanceMatrix*vec4(q,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',fragmentShader:NOISE+AIR+'varying vec3 w;void main(){gl_FragColor=vec4(fogIt(vec3(.05,.045,.05),cameraPosition,w),1.);}'}),n);m.frustumCulled=false;
 const o=new THREE.Object3D();m.fly=(P,f,t)=>{for(let i=0;i<n;i++){const k=i<14?0:1,j=k?i-14:i,a=t*(k?.05:-.035)+k*2,R=k?75:120;o.position.set(P.x+f.x*105+Math.cos(a)*R+((j*37)%11-5)*2.1,(k?13:24)+(j*13)%7*.9+Math.sin(t*.3+i)*1.2,P.z+f.z*105+Math.sin(a)*R+((j*23)%13-6)*1.8);o.rotation.set(0,-a+(k?Math.PI:0),0);o.scale.setScalar(1.25);o.updateMatrix();m.setMatrixAt(i,o.matrix)}m.instanceMatrix.needsUpdate=true};return m}
/* ---- coins: an ember inside ripples and rays, struck in relief on both sides ---- */
const st=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const flame=(x,y)=>Math.hypot(x*(1.45+1.9*Math.max(0,y+.02)),(y-.04)*.92);
function relief(x,y){const r=Math.hypot(x,y),a=Math.atan2(x,y);let h=.55*st(.86,.90,r)*st(1,.975,r);// rim
 const k=((a/(Math.PI*2)*44)%1+1)%1-.5;h+=.42*st(.030,.012,Math.hypot(k*2*Math.PI*.805/44,r-.805));// beads
 h+=.30*st(.022,.008,Math.abs(r-.735));h+=.34*st(.1,.62,Math.cos(a*16))*st(.50,.53,r)*st(.70,.66,r-.03*Math.cos(a*16));// rays
 h+=.26*st(.024,.008,Math.abs(r-.475));const f=flame(x,y);h+=.62*st(.33,.245,f);h-=.5*st(.150,.105,flame(x*1.05,y+.055)*1.02);return h}
const cell=x=>{const s=Math.sin(x*127.1)*43758.5;return s-Math.floor(s)};
export function coinSet(){const N=1024,h=new Float32Array(N*N),nm=new Uint8Array(N*N*4),al=new Uint8Array(N*N*4),em=new Uint8Array(N*N*4),rm=new Uint8Array(N*N*4);
 for(let j=0;j<N;j++)for(let i=0;i<N;i++)h[j*N+i]=Math.min(.72,relief((i+.5)/N*2-1,(j+.5)/N*2-1));
 // a life in purses and under boots: scratches, knocks on the rim, pits from the die
 let sd=9;const rn=()=>(sd=(sd*16807)%2147483647)/2147483647,mk=new Float32Array(N*N),dab=(x,y,r,k)=>{for(let b=Math.max(0,y-r|0);b<=Math.min(N-1,y+r);b++)for(let a=Math.max(0,x-r|0);a<=Math.min(N-1,x+r);a++){const q=1-((a-x)**2+(b-y)**2)/(r*r);if(q>0)h[b*N+a]-=k*q*q}};
 for(let i=0;i<230;i++){const L=20+260*rn()**3,a=rn()*6.283,b=(rn()-.5)*.012,k=.004+.016*rn()**3;let x=rn()*N,y=rn()*N,c=a;for(let j=0;j<L;j++){x+=Math.cos(c);y+=Math.sin(c);c+=b;const X=x|0,Y=y|0;if(X<1||Y<1||X>N-2||Y>N-2)break;const f=Math.sin(j/L*Math.PI)*k,q=Y*N+X;h[q]-=f;h[q+1]-=f*.5;h[q+N]-=f*.5;mk[q]=mk[q+1]=1}}
 for(let i=0;i<34;i++){const a=rn()*6.283,r=(.90+.09*rn())*N/2;dab(N/2+Math.cos(a)*r,N/2+Math.sin(a)*r,5+13*rn(),.10+.22*rn())}for(let i=0;i<260;i++)dab(rn()*N,rn()*N,1.5+4*rn()**2,.015+.04*rn());
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,at=(a,b)=>h[Math.min(N-1,Math.max(0,j+b))*N+Math.min(N-1,Math.max(0,i+a))];let dx=(at(1,0)-at(-1,0))*17,dy=(at(0,1)-at(0,-1))*17;dx+=(cell(q)-.5)*.07;dy+=(cell(q+.5)-.5)*.07;const l=Math.hypot(dx,dy,1);nm.set([127.5-dx/l*127.5,127.5-dy/l*127.5,127.5+127.5/l,255],q*4);
  // recesses hold a dark patina, high points are rubbed bright
  let s=0;for(const[a,b]of[[9,0],[-9,0],[0,9],[0,-9],[17,17],[-17,17],[17,-17],[-17,-17]])s+=at(a,b);const v=h[q]-s/8,c=st(-.17,.02,v),up=st(.0,.16,v),x=(i+.5)/N*2-1,y=(j+.5)/N*2-1,co=st(.150,.10,flame(x*1.05,y+.055)*1.02);
  al.set([70+185*c,30+170*c+10*up,10+88*c+30*up,255],q*4);rm.set([255,Math.min(255,(.60-.27*c-.13*up+.14*mk[q]+(cell(q+.3)-.5)*.05)*255),(.55+.45*c)*255,255],q*4);const e=co*(.75+.25*st(.12,.02,flame(x,y+.05)));em.set([26+229*e,17+100*e,4+12*e,255],q*4)}
 const T=(d,srgb)=>{const t=new THREE.DataTexture(d,N,N);t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;return t};
 const p=[],n=[],u=[],ix=[],S=56,R=.30,D=.036,ring=[[0,.8],[.45,.8],[.84,.72],[.90,1.12],[.965,1.12],[1,.80]];
 for(const s of[1,-1]){const b=p.length/3;for(const[r,z]of ring)for(let j=0;j<=S;j++){const a=j/S*Math.PI*2,x=Math.cos(a)*r,y=Math.sin(a)*r;p.push(x*R,y*R,s*z*D);const e=r==1?.6:0;n.push(x*e,y*e,s*(1-e*.4));u.push((x*s*.995+1)/2,(y*.995+1)/2)}for(let k=0;k<ring.length-1;k++)for(let j=0;j<S;j++){const a=b+k*(S+1)+j,c=a+S+1;s>0?ix.push(a,c,c+1,a,c+1,a+1):ix.push(a,c+1,c,a,a+1,c+1)}}
 {const b=p.length/3,Z=S*2;for(let j=0;j<=Z;j++){const a=j/Z*Math.PI*2,q=R*(j&1?1:.985);for(const s of[1,-1]){p.push(Math.cos(a)*q,Math.sin(a)*q,s*.80*D);n.push(Math.cos(a+(j&1?.3:-.3)),Math.sin(a+(j&1?.3:-.3)),0);u.push(.95,.5+s*.004)}}for(let j=0;j<Z;j++){const a=b+j*2;ix.push(a,a+1,a+3,a,a+3,a+2)}}// milled edge
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);
 const m=new THREE.MeshStandardMaterial({map:T(al,1),normalMap:T(nm),emissiveMap:T(em,1),emissive:0xffffff,emissiveIntensity:1.7,metalness:1,roughness:1,roughnessMap:T(rm),envMapIntensity:1.35});m.metalnessMap=m.roughnessMap;
 // the sky's bright edge, the dark road and the sun, mirrored sharply: what makes metal read as metal
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,{t:G.t,sunD:G.sunD,sunC:G.sunC,fogK:G.fogK,W:G.W});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wP;').replace('#include <project_vertex>','#include <project_vertex>\nwP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 wP;'+AIR).replace('#include <opaque_fragment>',`{vec3 r=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);float k=1.-roughnessFactor,b=smoothstep(-.05,.07,r.y)*mix(1.,.22,smoothstep(.10,.6,r.y)),fl=smoothstep(.05,-.5,r.y);outgoingLight+=diffuseColor.rgb*k*(airC(normalize(vec3(r.x,max(r.y,.02),r.z)))*b*.95+sunC*pow(max(dot(r,sunD),0.),90.)*1.2+vec3(.07,.04,.02)*fl);}\n#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'coin';
 const mesh=new THREE.InstancedMesh(g,m,420);mesh.frustumCulled=false;mesh.castShadow=true;mesh.onBeforeShadow=()=>{mesh.userData.all=mesh.count;mesh.count=mesh.userData.near||0};mesh.onAfterShadow=()=>{mesh.count=mesh.userData.all};mesh.setColorAt(0,new THREE.Color(1,1,1));mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
 // glints and pickup rings share one additive billboard: matrix diagonal = size, kind, life
 const f=new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1),new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:'varying vec2 v;varying float k,l;void main(){v=position.xy*2.;k=instanceMatrix[1].y;l=instanceMatrix[2].z;vec4 p=viewMatrix*vec4(instanceMatrix[3].xyz,1.);p.xyz+=normalize(-p.xyz)*.12;p.xy+=position.xy*instanceMatrix[0].x;gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec2 v;varying float k,l;void main(){float r=length(v);vec3 c;if(k<.5){float s=exp(-abs(v.x)*26.)*exp(-abs(v.y)*4.)+exp(-abs(v.y)*26.)*exp(-abs(v.x)*4.)+exp(-r*r*46.)*1.4;c=vec3(3.2,2.2,.95)*s*l*smoothstep(1.,.7,r);}else{float q=1.-l,w=.10*l+.02;c=(vec3(2.2,1.15,.3)*exp(-pow((r-.12-q*.78)/w,2.))*l*l+vec3(2.2,1.3,.45)*exp(-r*r*(10.+q*40.))*l*l*l)*smoothstep(1.,.85,r);}gl_FragColor=vec4(c,1.);}'}),160);f.frustumCulled=false;f.renderOrder=9;
 return{mesh,f,pops:[]}}
