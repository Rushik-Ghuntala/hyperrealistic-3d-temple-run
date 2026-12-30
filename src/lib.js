// Shared: mesh unpacking, textures, light, fog and the surface shader every sculpted piece uses.
import * as THREE from 'three';
import J from '../.cache/meshes.json';import {streams,expand} from './pack.js';import BIN from '../.cache/meshes.bin';
import t0 from './tex/stone.webp';import t1 from './tex/stonen.webp';import t2 from './tex/moss.webp';import t3 from './tex/mossn.webp';import t4 from './tex/bark.webp';import t5 from './tex/barkn.webp';import t6 from './tex/cloth.webp';import t7 from './tex/clothn.webp';import t8 from './tex/leather.webp';import t9 from './tex/leathern.webp';import a0 from './tex/leaf.webp';import a1 from './tex/leafn.webp';import a2 from './tex/jun.webp';import a3 from './tex/junn.webp';
export {THREE,J};
export const SUN=new THREE.Vector3(.50,.40,-.77).normalize();
export const G={t:{value:0},cT:{value:null},sunD:{value:SUN},sunC:{value:new THREE.Color(1,.74,.46).multiplyScalar(5.6)},fogK:{value:1},ember:{value:1},flick:{value:1},flut:{value:0},W:{value:Array.from({length:24},()=>new THREE.Vector3())}};
export const DYE={};// each runner's own cloth, skin and hair colours
const WRK=`float wrk(vec2 p){p+=.9*vec2(vn(p*.7+3.),vn(p*.7+9.));float a=1.-abs(vn(p)*2.-1.),b=1.-abs(vn(p*2.3+5.)*2.-1.);return a*a*.68+b*b*.32;}`;
export const HS={hS:{value:null},hM:{value:new THREE.Matrix4()}};// the runner's own fine shadow map
export const EYES={value:new THREE.Vector3()};
const dye=k=>DYE[k]??={value:Array.from({length:12},()=>new THREE.Vector3(.2,.2,.2))};
export const T={},GEO={};
const tex=(u,srgb,rep=true,an=8)=>new Promise((ok,no)=>new THREE.TextureLoader().load(u,t=>{if(rep)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=an;if(srgb)t.colorSpace=THREE.SRGBColorSpace;ok(t)},0,no));
export async function load(){
 const L=[['stone',t0,1],['stoneN',t1],['moss',t2,1],['mossN',t3],['bark',t4,1],['barkN',t5],['cloth',t6,1],['clothN',t7],['leather',t8,1],['leatherN',t9],['leaf',a0,1,0],['leafN',a1,0,0],['jun',a2,1,0],['junN',a3,0,0]];
 const [ab]=await Promise.all([new Response(new Blob([BIN]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),...L.map(async([n,u,s,r])=>T[n]=await tex(u,s,r!==0))]);
 for(const k in J)for(const q of streams(J[k]))expand(ab,q);
 for(const k in J){const e=J[k],g=new THREE.BufferGeometry(),n=e.n,q=new Uint16Array(ab,e.o+e.p,n*4),p=new Float32Array(n*3);for(let i=0;i<n;i++)for(let c=0;c<3;c++)p[i*3+c]=q[i*4+c]/65535*e.sc[c]+e.lo[c];
  g.setAttribute('position',new THREE.BufferAttribute(p,3));const nq=new Int8Array(ab,e.o+e.q,n*4),nn=new Int8Array(n*3);for(let i=0;i<n;i++)for(let c=0;c<3;c++)nn[i*3+c]=nq[i*4+c];g.setAttribute('normal',new THREE.BufferAttribute(nn,3,true));g.setAttribute('aC',new THREE.BufferAttribute(new Uint8Array(ab.slice(e.o+e.c,e.o+e.c+n*4)),4,true));
  g.setIndex(new THREE.BufferAttribute(e.big?new Uint32Array(ab.slice(e.o+e.x,e.o+e.x+e.i*4)):new Uint16Array(ab.slice(e.o+e.x,e.o+e.x+e.i*2)),1));
  if(e.w!==undefined){const w=new Uint8Array(ab,e.o+e.w,n*8),si=new Uint8Array(n*4),sw=new Uint8Array(n*4);for(let i=0;i<n;i++)for(let c=0;c<4;c++){si[i*4+c]=w[i*8+c];sw[i*4+c]=w[i*8+4+c]}g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4,true))}
  g.computeBoundingSphere();GEO[k]=g}
}
export const NOISE=/*glsl*/`
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.03+7.)*.27+vn(p*4.1+3.)*.15+vn(p*8.3)*.08;}
float ign(vec2 p){return fract(52.98*fract(dot(p,vec2(.0671,.00584))));}`;
export const AIR=/*glsl*/`uniform vec3 sunD,sunC,W[24];uniform float t,fogK;
vec3 airC(vec3 d){float m=max(dot(d,sunD),0.);vec3 h=mix(W[0],W[1],pow(m,2.)*.8+.12);h=mix(h,W[2],smoothstep(.02,.6,d.y));return h*.80+W[3]*(pow(m,7.)*.34+pow(m,40.)*.5);}
float airT(vec3 c,vec3 p){vec3 d=p-c;float L=length(d);float a=.0017*fogK;float k=.13;float dy=d.y;float ha=exp(-k*(c.y+7.));float I=abs(dy)>.01?(1.-exp(-k*dy))/(k*dy):1.;float o=a*L+.0105*fogK*ha*L*I;o=max(0.,o-.035);return exp(-o);}
vec3 fogIt(vec3 col,vec3 c,vec3 p){float T=airT(c,p);vec3 d=normalize(p-c);d.y=max(d.y,-.02);return col*T+airC(d)*(1.-T);}`;
const U0={t:G.t,sunD:G.sunD,sunC:G.sunC,fogK:G.fogK,ember:G.ember,flick:G.flick,flut:G.flut,W:G.W};
const LP=THREE.ShaderChunk.lights_physical_pars_fragment;
export function patch(m,{local=0,hero=0,foliage=0,frag='',vert='',uni={},key=''}){
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U0,HS,uni);
  s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\nuniform float t;varying vec3 vW,vP,vN;${local?'varying vec3 vX,vY,vZ;':''}${foliage?'':'attribute vec4 aC;varying vec4 vC;'}\n${vert&&vert.h||''}`)
  .replace('#include <begin_vertex>',`#include <begin_vertex>\n${foliage?'':'vC=aC;'}vP=position;vN=normal;${vert&&vert.b||''}`)
  .replace('#include <project_vertex>',`#include <project_vertex>\n{vec4 q=vec4(transformed,1.);mat3 mm=mat3(modelMatrix);\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;mm=mm*mat3(instanceMatrix);\n#endif\nq=modelMatrix*q;vW=q.xyz;${local?`mat3 r=mat3(viewMatrix)*mm;\n#ifdef USE_SKINNING\nr=r*mat3(bindMatrixInverse*skinMatrix*bindMatrix);\n#endif\nvX=r[0];vY=r[1];vZ=r[2];`:`vP=vW;vN=mm*vN;`}}${vert&&vert.e||''}`);
  let f=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vW,vP,vN;${local?'varying vec3 vX,vY,vZ;':''}${foliage?'varying float vS;':'varying vec4 vC;'}uniform sampler2D hS;uniform mat4 hM;uniform float ember,flick;uniform sampler2D sA,sAn,sB,sBn,sM,sMn;${hero?'uniform vec3 uD[12],eyeU;float gSk=0.,gHr=0.;vec3 gT=vec3(0.,1.,0.),gHc=vec3(0.);'+DOTS:''}\n${NOISE}${hero?WRK:''}${AIR}`)
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>\nfloat sAO=1.;\n${frag}`)
  .replace('#include <aomap_fragment>',`${hero?'if(gHr>0.)reflectedLight.indirectSpecular*=.22;':''}reflectedLight.indirectDiffuse*=sAO;reflectedLight.indirectSpecular*=sAO*sAO;reflectedLight.directDiffuse*=mix(1.,sAO,.45);reflectedLight.directSpecular*=mix(1.,sAO,.8);${foliage?'reflectedLight.directSpecular*=0.;reflectedLight.indirectSpecular*=.35;':''}`)
  .replace('#include <fog_fragment>','gl_FragColor.rgb=fogIt(gl_FragColor.rgb,cameraPosition,vW);');
  if(foliage)f=f.replace('#include <lights_physical_pars_fragment>',LP.replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );','float dn_=dot(geometryNormal,directLight.direction);float dotNL=saturate(dn_*.8+.2)+.75*saturate(-dn_*.8+.25)*(1.+1.6*pow(saturate(dot(-geometryViewDir,directLight.direction)),4.));'));
  {// the runner casts from a fine map of their own, on themself and on the ground
   f=f.replace('#include <lights_fragment_begin>',THREE.ShaderChunk.lights_fragment_begin.replace('vDirectionalShadowCoord[ i ] ) : 1.0;','vDirectionalShadowCoord[ i ] )*heroSh() : 1.0;')).replace('void main() {',`float heroSh(){vec2 cq=vW.xz-sunD.xz/max(sunD.y,.2)*vW.y;float cs=mix(1.,.58,smoothstep(.58,.76,vn(cq*.021+t*.018)*.72+vn(cq*.067+t*.03)*.28));vec4 q=hM*vec4(vW,1.);if(any(lessThan(q.xyz,vec3(.005)))||any(greaterThan(q.xy,vec2(.995)))||q.z>4.)return cs;float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283,s=0.;for(int i=0;i<14;i++){float a=j+float(i)*2.4,r=sqrt((float(i)+.5)/14.);s+=step(min(q.z,.9999)-${hero?'.0010-.0011*r':'.0030'},texture2D(hS,q.xy+vec2(cos(a),sin(a))*r*${hero?'.0034':'(.0022+.018*clamp(q.z-.62,0.,1.))'}).x);}return s/14.*cs;}\nvoid main() {`)}
  if(hero)f=f.replace('#include <lights_physical_pars_fragment>',LP.replace('vec3 irradiance = dotNL * directLight.color;',`vec3 irradiance=dotNL*directLight.color;
   if(gSk>0.){float dn=dot(geometryNormal,directLight.direction);vec3 w=vec3(.34,.13,.075),s=saturate((dn+w)/(1.+w));s=s*s*(1.6-.6*s);reflectedLight.directDiffuse+=(s-dotNL)*gSk*directLight.color*BRDF_Lambert(material.diffuseColor);}
   if(gHr>0.){vec3 H=normalize(directLight.direction+geometryViewDir);float dn=dot(geometryNormal,directLight.direction),wr=saturate(dn*.7+.3),th=dot(gT,H)+.06,t2=dot(gT,H)-.12;float bk=pow(saturate(dot(-geometryViewDir,directLight.direction)),6.)*saturate(1.-abs(dot(geometryNormal,geometryViewDir)));reflectedLight.directDiffuse+=(wr*.9-dotNL*.25)*directLight.color*BRDF_Lambert(material.diffuseColor);reflectedLight.directSpecular+=directLight.color*wr*(pow(sqrt(max(0.,1.-th*th)),110.)*.020+pow(sqrt(max(0.,1.-t2*t2)),26.)*gHc*.55)*gHr+directLight.color*bk*gHc*1.6;irradiance*=.25;}`));
  s.fragmentShader=f};
 m.customProgramCacheKey=()=>key+local+hero+foliage;return m}
const BI=/*glsl*/`
 vec3 P=vP*SC,Nn=normalize(vN),an=abs(Nn);
 // two-plane projection: no seams, no stretching
 int ma=an.x>an.y&&an.x>an.z?0:an.y>an.z?1:2,mi=an.x<=an.y&&an.x<=an.z?0:an.y<=an.z?1:2,me=3-ma-mi;
 vec2 w2=clamp((vec2(an[ma],an[me])-.52)/.48,0.,1.);w2=pow(w2,vec2(3.))+vec2(1e-4,0.);w2/=w2.x+w2.y;
 vec2 ua=ma==0?P.zy:ma==1?P.xz:P.xy,ub=me==0?P.zy:me==1?P.xz:P.xy;vec3 Pdx=dFdx(P),Pdy=dFdy(P);
 vec2 uax=ma==0?Pdx.zy:ma==1?Pdx.xz:Pdx.xy,uay=ma==0?Pdy.zy:ma==1?Pdy.xz:Pdy.xy,ubx=me==0?Pdx.zy:me==1?Pdx.xz:Pdx.xy,uby=me==0?Pdy.zy:me==1?Pdy.xz:Pdy.xy;
 #define ax3(k,v) ((k)==0?vec3(0.,(v).y,(v).x):(k)==1?vec3((v).x,0.,(v).y):vec3((v).x,(v).y,0.))
 #define SMP(c,n,s) {C=textureGrad(c,ua*s,uax*s,uay*s).rgb*w2.x;vec3 q=textureGrad(n,ua*s,uax*s,uay*s).rgb;S=ax3(ma,q.xy*2.-1.)*w2.x;rg=q.z*w2.x;if(w2.y>.02){C+=textureGrad(c,ub*s,ubx*s,uby*s).rgb*w2.y;q=textureGrad(n,ub*s,ubx*s,uby*s).rgb;S+=ax3(me,q.xy*2.-1.)*w2.y;rg+=q.z*w2.y;}else{C/=w2.x;}}
 vec3 C,S;float rg=.8;int id=int(vC.a*6.375+.5);sAO=vC.r;float te=vC.b;`;
const ENVF=(loc)=>/*glsl*/`{
 #define SC .42
 ${BI}
 vec3 wn=${loc?'normalize(inverseTransformDirection(normal,viewMatrix))':'Nn'};
 if(id==1){SMP(sB,sBn,.9)C*=.72;rg=.88;S*=1.1;}
 else{SMP(sA,sAn,1.)
  C*=mix(vec3(.66,.67,.68),vec3(1.12,1.0,.86),te)*(.72+.5*fb(vP.xz*.23+vP.y*.31));
  float ne=smoothstep(12.,3.5,length(vW-cameraPosition));if(ne>.01){vec3 q=textureGrad(sAn,ua*5.3+.37,uax*5.3,uay*5.3).rgb;S+=ax3(ma,q.xy*2.-1.)*.55*ne;C*=1.+(q.z-.8)*1.1*ne;}
  float str=fb(vec2((vP.x+vP.z)*1.3,vP.y*.16));C*=mix(1.,.45+.55*smoothstep(.36,.62,str),1.-an.y);C*=W[14];}
 float far=smoothstep(70.,20.,length(vW-cameraPosition));
 if(id==0&&W[17].x+W[17].z<.5&&far>.35){vec2 lp=ua*9.5;float l0=vn(lp*.31+3.)*.55;if(l0>.17){l0+=vn(lp)*.30+vn(lp*3.7)*.15;float li=smoothstep(.62,.66,l0),rim=smoothstep(.62,.64,l0)*smoothstep(.70,.65,l0);C=mix(C,mix(vec3(.30,.31,.24),vec3(.42,.30,.10),step(.72,vn(lp*.12+9.)))*(.55+.7*vn(lp*7.))*mix(1.,W[14].z,.6),li*(.42+.3*rim)*smoothstep(.35,.8,far));rg=mix(rg,.95,li*.7);}}
 if(id<2){
  float mo=vC.g,nz_=fb(vP.xz*2.1+vP.y*1.7);mo=smoothstep(.36,.62,mo*.95+(nz_-.5)*.75-(rg-.8)*.8);
  if(mo>.01){vec2 mu=(an.y>.5?vP.xz:an.x>an.z?vP.zy:vP.xy)*.75;vec3 mc=texture2D(sM,mu).rgb,mn=texture2D(sMn,mu).rgb;vec3 velvet=mix(W[12],W[13],fb(vP.xz*3.+vP.y*2.));mc=mix(velvet*(.55+1.2*vn(vP.xz*60.+vP.y*41.)*far+.3*(1.-far)),mc*1.05,smoothstep(.62,.8,an.y)*.6*step(float(id),.5)*step(.14,W[13].y)*(1.-W[17].x)*(1.-W[17].y));C=mix(C,mc,mo);S=mix(S,ax3(an.y>.5?1:an.x>an.z?0:2,mn.xy*2.-1.)*.9,mo);rg=mix(rg,.95,mo);if(W[17].y>0.){vec2 gp=ua*62.,gi=floor(gp);float gh=h21(gi),gd=length(fract(gp)-.5-(vec2(h21(gi+7.),h21(gi+19.))-.5)*.5),cl=smoothstep(.46,.72,fb(ua*6.5));totalEmissiveRadiance+=W[22]*mo*cl*(.018*far+smoothstep(26.,9.,length(vW-cameraPosition))*smoothstep(.05+.22*gh*gh,.0,gd)*step(.45,gh)*1.5*(.55+.45*sin(t*1.3+gh*40.)));}}
  // damp stone and standing puddles
  float up=smoothstep(.86,.985,wn.y),wet=fb(vW.xz*.31+4.),pu=W[20].z*(1.-W[17].x)*smoothstep(.50,.60,wet+(1.-sAO)*.10-(S.x+S.z)*.12)*up*(1.-mo*.75);
  float da=smoothstep(.30,.62,fb(vW.xz*.12+vW.y*.2+9.));C*=1.-.33*da-.30*pu;rg=mix(rg*(1.-.38*da),.045,pu);S*=1.-pu*.95;
  C*=mix(.55,1.,smoothstep(.1,.75,sAO));
  if(W[17].x>0.){float fl=fb(vP.xz*1.3+vP.y*.7),sn=smoothstep(.40,.70,wn.y+(fl-.5)*.9-(rg-.8)*.3)*smoothstep(.12,.55,sAO+fl*.35);C=mix(C,vec3(.72,.77,.85)*(.86+.2*vn(vP.xz*31.)),sn);S*=1.-.75*sn;rg=mix(rg,.62,sn);float nr=smoothstep(16.,4.,length(vW-cameraPosition))*sn;if(nr>.01){vec2 u=vP.xz;
   #define SNH(q) (vn((q)*5.)*.055+vn((q)*17.)*.016+vn((q)*61.)*.004)
   float s0=SNH(u);S-=vec3(SNH(u+vec2(.012,0.))-s0,0.,SNH(u+vec2(0.,.012))-s0)/.012*.55*nr;C*=1.-.10*nr*vn(u*140.);vec2 ci=floor(u*210.);float ch=h21(ci);if(ch>.978){S+=(vec3(h21(ci+3.),.5,h21(ci+9.))-.5)*2.2*nr;rg=mix(rg,.16,nr);}}}
  if(W[17].z>0.){C*=.75+.5*fb(vP.xz*4.);rg=mix(rg,.32,smoothstep(.5,.75,fb(vP.xz*.6+7.)));
   // cooling crust: angular cracks, white-hot only at the bottom, charred along the lips; fire shows in the joints
   float ho=smoothstep(.50,.70,fb(ua*.55+3.))*smoothstep(48.,16.,length(vW-cameraPosition)),br=.6+.4*sin(t*.9+vP.x*.7+vP.z*.5)*vn(ua*3.+t*.2);if(ho>.01&&far>0.){vec2 cp=ua*2.3+.62*(vec2(vn(ua*8.),vn(ua*8.+7.))-.5)+.10*(vec2(vn(ua*31.),vn(ua*31.+5.))-.5),ci=floor(cp),cf=fract(cp);float f1=9.,f2=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=vec2(h21(ci+g),h21(ci+g+31.));float d=length(g+o-cf);if(d<f1){f2=f1;f1=d;}else f2=min(f2,d);}
    float cr=f2-f1,bk=smoothstep(.38,.62,vn(ua*4.7+21.)*.65+vn(ua*13.)*.35),wd=.006+.050*ho*bk*vn(ua*11.+2.),hot=smoothstep(wd,wd*.15,cr)*ho*bk,ra=exp(-cr*15.)*ho*bk;C*=mix(1.,.30,exp(-cr*9.)*ho);totalEmissiveRadiance+=(mix(vec3(.75,.055,.005),vec3(3.6,.62,.055),hot*hot)*hot+vec3(.30,.022,.002)*ra)*far*br;}
   totalEmissiveRadiance+=vec3(1.5,.20,.018)*smoothstep(.34,.10,sAO)*smoothstep(.42,.6,fb(ua*.8+11.))*far*br*up;}
 }
 if(id==4){C=mix(vec3(.62,.40,.17),vec3(.10,.28,.22),smoothstep(.45,.68,fb(vP.xy*9.+vP.z*7.)+(1.-sAO)*.3))*(.6+.5*C.r);rg=.42;metalnessFactor=.92;S*=.35;}
 if(id==5){float c=fb(vP.xz*7.+vP.y*6.),e=smoothstep(.36,.62,c+.12*sin(t*2.+vP.z*3.+vW.x));C=vec3(.02);totalEmissiveRadiance=mix(COALS,e)*mix(.35,1.,e)*(1.6*flick)*ember;rg=.9;sAO=1.;
  if(vC.g>.5){float q=h21(floor(vW.xz*.31+.5)+floor(vW.y*.23)),l=.55+.45*vn(vP.zy*1.7+vP.x);totalEmissiveRadiance=mix(vec3(3.4,1.35,.34),vec3(4.6,2.5,.95),q)*l*(q<.22?.30:.45+.5*q)*(.93+.07*flick);C=vec3(.05,.045,.04);rg=.12;}}
 diffuseColor.rgb=C;roughnessFactor=clamp(rg,.04,1.);vec3 n2=S*NK;
 ${loc?'normal=normalize(normal+(vX*n2.x+vY*n2.y+vZ*n2.z)/length(vX));':'normal=normalize(normal+mat3(viewMatrix)*n2);'}
}`.replace('COALS',loc?'vec3(.9,.10,.012),vec3(4.4,1.15,.16)':'W[21],W[22]');
// The obstacles, made to be seen from a metre away: stone worn pale along its edges, oak, iron, aged bronze, live coals
const OBSF=(()=>{const F=ENVF(1).replace(/NK/g,'1.05'),cut=(s,a,b)=>{if(s.split(a).length!=2)throw Error('obstacle shader: '+a);return s.replace(a,()=>b)};
 let f=cut(cut(F,'if(id==0&&W[17].x+W[17].z<.5&&far>.35)','if(false)'),'vec3(1.12,1.0,.86),te)','vec3(1.12,1.0,.86),.2+.6*vn(vP.xz*.8+vP.y*.5+3.))');
 f=cut(f,'C*=W[14];}',`C*=W[14];
  // knocked edges and fresh breaks show the pale, grainy inside of the stone; dirt stays in what is cut deep
  float nr_=smoothstep(11.,6.,length(vW-cameraPosition)),gn=nr_>0.?mix(.5,vn(ua*170.),nr_):.5,fr=smoothstep(.27,.66,te+(vn(ua*31.)-.5)*.34+(vn(ua*8.)-.5)*.26);C*=mix(.62,1.,smoothstep(.25,.8,sAO));C=mix(C,(C*.40+vec3(.47,.41,.32)*W[14])*(.72+.5*gn),fr);if(nr_>0.)S+=(vec3(gn,vn(ua*190.+5.),1.-gn)-.5)*(.22+.5*fr)*nr_;rg=mix(rg,.93,fr);}`);
 f=cut(f,' else{SMP(sA,sAn,1.)',` else if(id==2){// squared oak: grain, checks, end rings, silvered where the weather gets at it
  vec3 p=te>.5?vP.yxz:vP;float al=te>.5?an.x:an.y,sh=fb(vec2((p.x-p.z)*2.3,p.y*.45));
  #define OAK(q) (vn(vec2((q)*34.+sh*7.,p.y*1.3))*.45+vn(vec2((q)*105.,p.y*3.1+sh*3.))*.35+vn(vec2((q)*260.,p.y*9.))*.2-.9*smoothstep(.030,.0,abs(vn(vec2((q)*11.+sh*3.,p.y*.8+5.))-.5))*smoothstep(.42,.6,vn(vec2((q)*3.,p.y*.5+2.))))
  float u=p.x+p.z,h0=OAK(u),dh=OAK(u+.0025)-h0;C=mix(vec3(.070,.041,.022),vec3(.31,.205,.120),clamp(h0,0.,1.))*(.75+.5*sh);
  if(al>.7){float r=length(p.xz+.03*vec2(vn(p.xz*9.),vn(p.zx*9.)));h0=.5+.5*sin(r*330.+sh*5.);dh=0.;C=mix(vec3(.10,.062,.036),vec3(.27,.18,.11),h0)*(.7+.5*vn(p.xz*60.));}
  C=mix(C,vec3(dot(C,vec3(.38)))*vec3(1.06,1.03,.97)+.025,smoothstep(.2,.75,sh+wn.y*.4)*.65);S=(te>.5?vec3(0.,1.,1.):vec3(1.,0.,1.))*-dh*2.6;rg=.86-.1*h0;}
 else{SMP(sA,sAn,1.)`);
 f=cut(f,' if(id<2){',' if(id<4){');f=cut(f,'if(W[17].z>0.){','if(W[17].z>0.&&id!=2){');
 const a=f.indexOf(' if(id==4)'),b=f.indexOf(' diffuseColor.rgb=C');
 return f.slice(0,a)+`
 if(id==3){float r=length(vP.xz),n=fb(ua*19.);C=C*.20+vec3(.004);C=mix(C,vec3(.20,.185,.17),smoothstep(.55,.8,n+wn.y*.12)*.55*smoothstep(.45,.9,r));float ck=smoothstep(.030,.0,abs(vn(ua*13.+vn(ua*40.)*.25)-.5));totalEmissiveRadiance+=W[21]*(smoothstep(.55,.12,sAO)*.9+ck*.9)*smoothstep(.80,.42,r+n*.2)*(.8+.2*sin(t*2.3+r*9.));rg=.9;}
 if(id==4){// cast bronze: brown skin, bright where hands and weather rub it, green running down from every ledge
  float n=fb(ua*17.),st=fb(vec2((vP.x-vP.z)*15.+vP.y*.4,vP.y*1.5+3.)),pol=smoothstep(.34,.80,te+(n-.5)*.45),vg=smoothstep(.50,.74,st*.72+(1.-sAO)*.50+n*.18-te*.25);
  C=mix(vec3(.30,.168,.075),vec3(.83,.50,.205),pol)*(.75+.5*n);vec3 gr=mix(vec3(.060,.150,.115),vec3(.23,.42,.33),vn(ua*63.)*.6+n*.4);C=mix(C,gr,vg*.86);metalnessFactor=mix(.96,.08,vg);rg=mix(mix(.50,.24,pol)+(vn(ua*90.)-.5)*.16,.88,vg);S=(vec3(vn(ua*60.),vn(ua*66.+3.),vn(ua*71.+8.))-.5)*(.16+.5*vg)+(vec3(vn(ua*13.),vn(ua*14.+3.),vn(ua*15.+8.))-.5)*.14;C*=mix(.45,1.,smoothstep(.1,.7,sAO));}
 if(id==6){// hammered iron: black scale going to rust
  float n=fb(ua*15.+2.),ru=smoothstep(.36,.62,n+(1.-sAO)*.25-te*.22);C=mix(vec3(.085,.080,.078),mix(vec3(.13,.043,.016),vec3(.36,.145,.045),vn(ua*52.)),ru*.88);C=mix(C,vec3(.42,.40,.38),smoothstep(.55,.95,te)*(1.-ru)*.7);metalnessFactor=mix(.85,.12,ru);rg=mix(.46,.90,ru);S=(vec3(vn(ua*36.),vn(ua*38.+3.),vn(ua*41.+8.))-.5)*(.35+.4*ru);C*=mix(.4,1.,smoothstep(.1,.7,sAO));}
 if(id==5){// coals: black crust, grey ash on top, heat in the cracks and between the lumps
  float n=fb(ua*21.+vec2(0.,t*.05)),ck=smoothstep(.055,.0,abs(vn(ua*30.+n)-.5)),br=.78+.22*sin(t*2.1+vP.x*23.+vP.z*17.)*flick,hot=clamp(smoothstep(.72,.16,sAO)*1.1+ck*.55+smoothstep(.52,.75,n)*.55*te+(te>.8?.55*smoothstep(.55,.0,length(vP.xz)):0.)-.12,0.,1.)*br,ash=smoothstep(.42,.72,n+wn.y*.22-hot*.5);
  C=mix(vec3(.012,.011,.011),vec3(.30,.285,.27),ash*.75);totalEmissiveRadiance=mix(W[21]*.55,W[21]*1.3+W[22]*.55,hot*hot)*hot*1.9*ember;S=(vec3(vn(ua*44.),vn(ua*47.+3.),vn(ua*49.+8.))-.5)*.8;rg=.93;sAO=mix(sAO,1.,.5);}
`+f.slice(b)})();
// The Undermason: stone hide, wrinkled joints lit from inside, horn, wet black eyes, a throat of fire
const BEASTF=/*glsl*/`{
 #define SC .75
 ${BI}
 float ds=length(vW-cameraPosition),ne=smoothstep(9.,2.5,ds),bt=dot(vW.xz,vec2(1.1,.8)),pu=.62+.38*sin(t*2.6+bt*1.3)*sin(t*1.1-bt*.6),w0=fb(vP.xz*4.+vP.y*3.+7.),w1=vn(vP.xy*11.+vP.z*9.)*.6+vn(vP.xy*25.+vP.z*21.)*.4;
 vec3 Vw=normalize(vViewPosition);
 if(id==0){SMP(sA,sAn,1.25)
  float lu=dot(C,vec3(.35,.5,.15)),cav=smoothstep(.75,.25,sAO),wr=smoothstep(.80,1.,sAO)*smoothstep(.38,.62,w1+(rg-.8)*.6);
  if(ne>.01){vec3 q=textureGrad(sAn,ua*5.1+.3,uax*5.1,uay*5.1).rgb;S+=ax3(ma,q.xy*2.-1.)*.65*ne;lu*=1.+(q.z-.8)*1.2*ne;float gl=vn(vec2(vP.z*95.+w0*9.,vP.x*9.)),pit=smoothstep(.70,.86,vn(ua*130.));lu*=(.90+.20*gl)*(1.-.45*pit*ne);S+=vec3(0.,0.,gl-.5)*.22*ne;}
  // old stone gone dark and dense, paler where it rubs, umber where it is young
  C=mix(vec3(.62,.60,.60),vec3(.80,.56,.36),smoothstep(.42,.68,w0))*lu*mix(.52,.30,smoothstep(.3,.75,vn(vP.xz*2.2+3.)))*mix(vec3(1.),W[14],.5);C=mix(C,vec3(.50,.45,.38)*(lu*1.1+.1),wr*.40);C*=1.-.55*cav;
  rg=clamp(mix(.44,.78,smoothstep(.3,.7,w1))-.10*wr+.12*cav,.3,.95);S*=.85;
  float ht=smoothstep(.62,1.,te),so=smoothstep(.50,.66,te);C*=1.-.72*so;
  float mo=smoothstep(.40,.66,vC.g*.95+(w1-.5)*.7)*(1.-W[17].z)*(1.-W[17].x);if(mo>.01){vec3 ve=mix(W[12],W[13],w0)*(.5+1.1*vn(ua*190.));C=mix(C,ve,mo*.85);rg=mix(rg,.95,mo);S*=1.-.4*mo;}
  // fine cracks that let the ember through, never as an even net
  float ho=ds<9.?smoothstep(.57,.72,fb(ua*2.1+5.))*smoothstep(9.,6.5,ds):0.,cr=9.;if(ho>.01&&so<.9){vec2 cp=ua*9.+.24*(vec2(vn(ua*19.),vn(ua*19.+7.))-.5)+.14*(vec2(vn(ua*70.),vn(ua*70.+7.))-.5),ci=floor(cp),cf=fract(cp);float f1=9.,f2=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=vec2(h21(ci+g),h21(ci+g+31.));float d=length(g+o-cf);if(d<f1){f2=f1;f1=d;}else f2=min(f2,d);}cr=(f2-f1);float bk=smoothstep(.40,.62,vn(ua*13.+21.));C*=mix(1.,.35,exp(-cr*16.)*ho);totalEmissiveRadiance+=vec3(2.0,.25,.02)*smoothstep(.012+.030*bk*vn(ua*31.),.0,cr)*ho*bk*pu;}
  float em=ht>0.?ht*(.35+.9*smoothstep(.35,.7,vn(vP.xz*7.+t*.12)*.6+vn(vP.xz*17.)*.4)):0.;totalEmissiveRadiance+=(mix(vec3(.55,.035,.003),vec3(4.2,.80,.075),em*em)*em+vec3(.10,.008,.001)*so)*pu*ember;
  if(W[17].x>0.){float sn=smoothstep(.62,.9,normalize(cross(dFdx(vW),dFdy(vW))).y*sign(1.)+(w1-.5)*.8)*(1.-so);C=mix(C,vec3(.70,.75,.84),sn*.75);rg=mix(rg,.7,sn);}
 }else if(id==1){// skin between the plates: folded, damp, thin enough for the fire to show
  SMP(sB,sBn,3.)float fo=fb(vec2(vP.z*15.+w0*5.,atan(vP.y,vP.x)*3.)),fi=vn(vec2(vP.z*85.+w1*12.,vP.x*30.+vP.y*30.));C=mix(vec3(.040,.018,.014),vec3(.135,.052,.034),fo)*(.65+.6*fi);S=S*.5+vec3(0.,0.,fi-.5)*.55*ne+(vec3(vn(ua*60.),vn(ua*60.+9.),vn(ua*60.+5.))-.5)*.5*ne;rg=mix(.30,.58,fi);
  float th=pow(1.-saturate(dot(Vw,normal)),2.);totalEmissiveRadiance+=vec3(.62,.052,.005)*(smoothstep(.40,.72,fo)*.8+.25*th)*smoothstep(.10,.55,sAO)*pu*ember*step(te,.75);C*=mix(.35,1.,smoothstep(.05,.5,sAO));
 }else if(id==2){// horn: banded, scratched, black glass at the points
  float bd=vn(vec2(length(vP)*70.,w1*3.)),sc_=vn(vec2(dot(vP,vec3(37.,29.,31.)),length(vP)*7.));C=mix(mix(vec3(.23,.145,.080),vec3(.10,.050,.028),bd),vec3(.0085,.0070,.0070),smoothstep(.25,.75,te+(w1-.5)*.35));rg=mix(.50,.17,smoothstep(.2,.8,te))+.16*sc_*w1;{SMP(sA,sAn,3.)float q=dot(C,vec3(.33))*1.5;C=vec3(q);S*=.45*(1.-.7*te);vec3 hc=mix(mix(vec3(.23,.145,.080),vec3(.085,.042,.024),bd),vec3(.0085,.0070,.0070),smoothstep(.25,.75,te+(w1-.5)*.35));C=hc*mix(.55+q*.9,1.,te);}S+=(vec3(bd,sc_,vn(ua*50.))-.5)*.30*(1.-.6*te);
  float th=pow(1.-saturate(dot(Vw,normal)),3.);C+=vec3(.10,.028,.006)*th*(1.-te);
 }else if(id==3){// eye: a wet black dome, the ember far down inside it
  float nv=saturate(dot(Vw,normal)),fac=vn(vP.xy*420.+vP.z*300.);C=vec3(.006,.004,.004);rg=.045;S=vec3(0.);sAO=mix(.6,1.,sAO);vec3 in_=mix(vec3(.55,.030,.002),vec3(5.,1.15,.12),pow(nv,40.));totalEmissiveRadiance+=in_*(pow(nv,13.)*.8)*(.7+.3*fac)*(.80+.20*sin(t*3.1+vP.x*9.));
 }else{// throat
  C=vec3(.02);rg=.8;S=vec3(0.);float dp=smoothstep(-1.05*.72,-.55*.72,vP.z),e=fb(vP.xy*13.+vec2(vP.z*9.-t*1.4,t*.3));totalEmissiveRadiance=mix(vec3(.55,.045,.004),vec3(5.2,1.35,.17),smoothstep(.25,.75,e*.75+dp*.40))*(.30+.85*dp)*(.85+.15*flick)*ember*mix(.5,1.,sAO);sAO=.6;
 }
 diffuseColor.rgb=C;roughnessFactor=clamp(rg,.04,1.);normal=normalize(normal+(vX*S.x+vY*S.y+vZ*S.z)/length(vX));sAO=mix(.10,1.,smoothstep(.0,.85,sAO));
}`;
const HEROF=/*glsl*/`{
 #define SC 1.
 ${BI}
 float wear=fb(vP.xy*9.+vP.z*5.),dirt=smoothstep(.62,.02,vP.y)*(.45+.6*wear);
 vec3 dye=te<.25?uD[0]:te<.5?uD[1]:te<.75?uD[2]:te<.96?uD[3]:uD[4];
 float hem=vC.g;
 vec2 thr=ua*3600.;float tw=max(length(dFdx(thr)),length(dFdy(thr))),wv=smoothstep(2.6,.7,tw);
 if(id==2){SMP(sA,sAn,9.)float fade=smoothstep(.45,.95,vC.r);C=dye*mix(1.,C.r*2.1,.5)*(.80+.16*wear+.22*fade);float tl=sin(thr.x+thr.y*.5)*.5+.5,tq=sin(thr.y*1.5-thr.x*.5)*.5+.5;C*=1.+wv*(mix(tl,tq,.5)-.5)*.32;S+=ax3(ma,vec2(cos(thr.x+thr.y*.5),cos(thr.y*1.5-thr.x*.5)))*wv*.09;C*=1.-.30*smoothstep(.15,.5,hem)+.25*smoothstep(.5,.66,hem);{vec2 q=ua*vec2(24.,10.);q=mat2(.94,.34,-.34,.94)*q;float w0=wrk(q),e=.0016;vec2 g=vec2(wrk(q+mat2(.94,.34,-.34,.94)*vec2(24.*e,0.)),wrk(q+mat2(.94,.34,-.34,.94)*vec2(0.,10.*e)))-w0;S-=ax3(ma,g/e)*.0030;C*=.86+.26*w0;}S*=.8;rg=clamp(rg,.72,1.);
  float fz=pow(1.-saturate(dot(normalize(vViewPosition),normal)),3.);C+=(dye*.9+.012)*fz*.9;}
 else if(id==3){SMP(sB,sBn,12.)C*=mix(vec3(.050,.030,.019),vec3(.30,.165,.082),te)*(.82+.4*wear);float rub=smoothstep(.72,1.,vC.r)*smoothstep(.35,.75,wear);C=mix(C,C*1.7+vec3(.030,.017,.009),rub*.6);S*=.5;rg=clamp(rg+.06-.20*wear-.10*rub,.30,.85);}
 else{SMP(sB,sBn,4.)}
 if(id==4){C=mix(vec3(.62,.40,.17),vec3(.12,.09,.06),smoothstep(.4,.8,wear));rg=.36;metalnessFactor=1.;S*=.25;}
 if(id==5){float e=fb(vP.xy*60.+t*vec2(.3,-1.6));C=vec3(0.);totalEmissiveRadiance=mix(vec3(5.,1.0,.12),vec3(16.,7.,1.8),e)*flick*ember;sAO=1.;}
 if(id==6){S*=0.;vec3 Vw=normalize(vViewPosition);float nv=saturate(dot(Vw,normal)),kd=vC.a*6.375;float px=sqrt(length(dFdx(vP))*length(dFdy(vP)));dirt=0.;
  if(kd>6.09){// hair: the same soft light model whether it lies in locks, shells or a braid
   float al=1.,s=.5,l=te;gHr=1.;
   if(kd>6.31){vec3 d=normalize(vP-vec3(0.,1.655,0.));vec3 p=d*118.;p+=.30*vec3(sin(l*7.+d.x*90.),cos(l*6.+d.y*80.),sin(l*5.+d.z*70.))*l;vec3 c=floor(p),f=fract(p)-.5;float h1=hs2(c.xy+c.z*7.3),h2=hs2(c.yz+c.x*3.1+4.),h3=hs2(c.zx+c.y*5.7+9.);float r=length(f-(vec3(h1,h2,h3)-.5)*.5),th=mix(.46,.17,l),fd=smoothstep(.35,1.1,px*1300.);al=step(r,th)*step(h2*.92,hem*1.25)*step(l,.45+.6*h3);al=mix(al,step(l*.8+h1*.35,hem),fd);s=.25+.55*h1+.25*l;sAO*=mix(.35,1.,l);gT=normalize(mix(vX+vY*(h1-.5),normal,.35));}
   else{float a=hem,wob=vn(vP.xy*95.+vP.z*60.);vec3 px1=dFdx(vViewPosition),py1=dFdy(vViewPosition);float lx=dFdx(l),ly=dFdy(l),ax1=dFdx(a),ay1=dFdy(a);gT=normalize((px1*ay1-py1*ax1)*sign(lx*ay1-ly*ax1+1e-12)+1e-7);
    float x=kd>6.2?a*13.+wob*1.6:a*38.+sin(l*40.+a*6.283)*.5,aw=fwidth(x),i=floor(x),f=fract(x),h=hs2(vec2(i,3.)),h2=hs2(vec2(i,7.)),fine=smoothstep(1.1,.35,aw);s=mix(.55,.30+.62*h,fine)+.10*wob;float rd=1.-abs(f*2.-1.);S=vec3(0.);normal=normalize(normal+cross(gT,normal)*(f-.5)*.9*fine);s*=mix(1.,.62+.5*rd,fine);
    if(kd>6.2){float ed=min(a,1.-a)*2.;al=step(h2*.55*fine,ed+.10)*step(l,.80+.28*h)*step((1.-ed)*.07+h*.11,l+.012)*step(.10*fine,rd);s*=mix(.62,1.,smoothstep(0.,.16,l));gHr=mix(.10,1.,smoothstep(.02,.34,l));}}
   if(al<.5)discard;C=uD[7]*(.42+1.25*s);C=mix(C,C*vec3(1.25,1.08,.92),l*.5);C=mix(vec3(dot(C,vec3(.3,.6,.1))),C,.74);gHc=C;rg=.62;}
  else if(te<.3){// the eye: a clear bulge over a sunken iris, drawn exactly rather than by the mesh
   float sd=sign(vP.x),r0=.0121;vec2 ec=vec2(sd*uD[11].x,1.6565),g=vec2(-sd*.030+eyeU.x,-.02+eyeU.y),q=(vP.xy-ec)/r0-g;float r1=length(q);vec2 vl=vec2(dot(Vw,vX),dot(Vw,vY))/length(vX);vec2 qi=q-vl*.13*smoothstep(.52,.25,r1);float rr=length(qi),aa=max(fwidth(rr),.004);vec2 u=qi/max(rr,1e-4);
   float f1=vn(u*7.+3.)*.5+vn(u*19.+rr*3.)*.32+vn(u*41.+rr*5.)*.18,col=smoothstep(.19,.27,rr+.05*(f1-.5));vec3 ir=mix(uD[9]*vec3(1.7,1.25,.75)+vec3(.012,.006,0.),uD[9]*1.35,col)*(.42+1.25*f1);ir*=mix(1.,.28,smoothstep(.36,.475,rr));ir*=.75+.55*smoothstep(.1,-.5,u.y*rr*2.);
   float pu=.165;ir=mix(vec3(.0012),ir,smoothstep(pu-aa,pu+aa+.015,rr));
   vec2 e=(vP.xy-ec)/vec2(.0135,.0045);float cor=smoothstep(.45,1.05,abs(e.x)),vv=abs(vn(vP.xy*vec2(900.,2100.)+vn(vP.yx*700.)*3.)-.5),ve=smoothstep(.055,.0,vv)*cor;vec3 sc=mix(vec3(.44,.385,.345),vec3(.40,.22,.18),cor*.5);sc=mix(sc,vec3(.42,.10,.075),ve*.42);
   C=mix(ir,sc,smoothstep(.455-aa,.50+aa,rr));float lidh=uD[11].y*pow(max(0.,1.-e.x*e.x),.8),dy=vP.y-ec.y;C*=mix(.38,1.,smoothstep(lidh+.0004,lidh-.0026,dy))*mix(.72,1.,smoothstep(-uD[11].z*1.05,-uD[11].z*.35,dy));
   rg=mix(.035,.10,smoothstep(.5,.7,r1));sAO=sAO*.55+.45;normal=normalize(normal-(vX*q.x+vY*q.y)/length(vX)*.22*smoothstep(.62,.45,r1));
   float ld=mix(lidh+.001,-uD[11].z*.9,eyeU.z);if(dy>ld&&eyeU.z>.02){C=mix(uD[5],uD[6],.4)*.82*mix(.25,1.,smoothstep(0.,.0006,dy-ld));rg=.5;gSk=1.;}}
  else{gSk=1.;float nr1=smoothstep(.0011,.00022,px),nr2=smoothstep(.0030,.0007,px);vec3 pq=vP*vec3(1.,.8,1.);
   float a1=n3(pq*2900.),a2=n3(pq*1250.+9.),mt=n3(vP*42.)*.6+n3(vP*105.+4.)*.4,ff=n3(vP*vec3(1500.,260.,1500.)),pr=smoothstep(.62,.22,a1)*(.5+.5*a2);float hr=smoothstep(.86,.50,te);hr=smoothstep(.36,.80,hr*1.12+(ff-.5)*.75*(1.-abs(hr*2.-1.)));
   vec2 fp=vec2(abs(vP.x),vP.y);C=mix(uD[5],uD[6],.22+.56*mt);
   // blood under the skin: cheeks, nose tip, ears, eyelids; cooler round the mouth and under the eyes
   float ck=exp(-dot((fp-vec2(.043,1.630))/vec2(.021,.017),(fp-vec2(.043,1.630))/vec2(.021,.017)))+.9*exp(-dot((fp-vec2(0.,1.613))/vec2(.012,.011),(fp-vec2(0.,1.613))/vec2(.012,.011)))+.7*smoothstep(.070,.082,fp.x)*smoothstep(1.60,1.62,vP.y)+.35*exp(-pow((fp.x-uD[11].x)/.016,2.)-pow((vP.y-1.664)/.006,2.));C*=mix(vec3(1.),vec3(1.20,.80,.74),saturate(ck*(.55+.6*mt))*.5);
   float un=exp(-pow((fp.x-.029)/.013,2.)-pow((vP.y-1.6455)/.0050,2.));C*=mix(vec3(1.),vec3(.80,.77,.86),un*(.55+.35*uD[8].z));C*=mix(vec3(1.),vec3(1.06,1.0,.86),.5*smoothstep(1.68,1.72,vP.y));C*=1.-.09*pr*nr1;C*=.975+.05*mix(.5,a2,nr2);
   float fk=dot3(vP*300.),f2=dot3(vP*470.+9.),fz2=exp(-pow(vP.x/.058,2.)-pow((vP.y-1.632)/.026,2.))+.22*smoothstep(1.67,1.70,vP.y);C=mix(C,C*vec3(.62,.42,.30),(uD[8].y+.10)*fz2*saturate(fk*.95+f2*.6)*(.55+.6*mt));
   float ag=uD[8].z,sp=smoothstep(.62,.74,n3(vP*150.+3.)*.6+n3(vP*60.+8.)*.4);C=mix(C,C*vec3(.78,.62,.50),ag*.42*sp);
   float lp=smoothstep(.06,.40,vC.g),ns=smoothstep(.62,.92,vC.g);float cr=n3(vec3(vP.x*1700.,vP.y*240.,vP.z*400.));C=mix(C,uD[10]*(.86+.20*cr),lp*.80);C=mix(C,C*vec3(.14,.07,.06),ns);
   rg=mix(.56,.40,saturate(exp(-pow(vP.x/.020,2.))*smoothstep(1.585,1.62,vP.y)+.5*ck))+.10*mt+.12*pr*nr1-.05*uD[8].x;rg=mix(rg,.36+.16*cr,lp*(1.-ns));
   S=(vec3(n3(pq*2900.+31.),a1,n3(pq*2900.+57.))-.5)*.20*nr1+(vec3(n3(pq*1250.+3.),a2,n3(pq*1250.+17.))-.5)*.085*nr2;S=mix(S,vec3(cr-.5,0.,0.)*.26*nr2,lp);
   if(hr>.02){vec3 hc=uD[7]*(.42+1.05*ff);hc=mix(vec3(dot(hc,vec3(.3,.6,.1))),hc,.74);C=mix(C,hc,hr*.985);S=mix(S,vec3(ff-.5,0.,0.)*.5,hr);rg=mix(rg,.66,hr);if(hr>.5){gHr=.12;gSk=0.;gHc=hc;gT=normalize(vY-normal*dot(vY,normal)+1e-5);}else gSk*=1.-hr*1.6;}}}
 if(!gl_FrontFacing)sAO*=.45;
 C=mix(C,vec3(.13,.095,.06),dirt*.55);diffuseColor.rgb=C;roughnessFactor=rg;normal=normalize(normal+(vX*S.x+vY*S.y+vZ*S.z)*.85);sAO=mix(.22,1.,smoothstep(.0,.8,sAO));
}`;
const DOTS=`float hs2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
float h31_(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31_(i),h31_(i+vec3(1,0,0)),f.x),mix(h31_(i+vec3(0,1,0)),h31_(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31_(i+vec3(0,0,1)),h31_(i+vec3(1,0,1)),f.x),mix(h31_(i+vec3(0,1,1)),h31_(i+1.),f.x),f.y),f.z);}
float dot3(vec3 p){vec3 i=floor(p),f=fract(p)-.5;float a=h31_(i),b=h31_(i+17.),c=h31_(i+41.);return step(.50,a)*smoothstep(.14+.18*b,.05,length(f-(vec3(b,c,fract(a*7.))-.5)*.4));}
float dots(vec2 p){vec2 c=floor(p),f=fract(p)-.5;float a=hs2(c),b=hs2(c+17.3),r=.13+.24*b*b;return step(.44,hs2(c+5.1))*smoothstep(r,r*.35,length((f-(vec2(a,b)-.5)*.66)*vec2(1.,1.15)));}
`;
export function mats(who='hero'){
 const u=(a,b,c,d)=>({sA:{value:T[a]},sAn:{value:T[a+'N']},sB:{value:T[b]},sBn:{value:T[b+'N']},sM:{value:T.moss},sMn:{value:T.mossN}});
 const mk=o=>new THREE.MeshStandardMaterial({color:16777215,roughness:1,metalness:0,envMapIntensity:1,...o});
 const env=patch(mk(),{frag:ENVF(0).replace(/NK/g,'1.05'),uni:u('stone','bark'),key:'env'}),obs=patch(mk(),{local:1,frag:OBSF,uni:u('stone','bark'),key:'obs'}),beast=patch(mk(),{local:1,frag:BEASTF,uni:u('stone','leather'),key:'beast'}),FL={h:'uniform float flut;',b:'transformed+=normal*(sin(t*27.+position.x*19.+position.y*31.)+.6*sin(t*43.+position.z*37.-position.x*23.))*aC.g*step(aC.a,.9)*.010*flut;'},hu={...u('cloth','leather'),uD:dye(who),eyeU:EYES},HF='#define UDYE\n'+HEROF,fab=patch(mk({side:THREE.DoubleSide}),{local:1,hero:1,frag:HF,uni:hu,key:'fab',vert:{h:'attribute vec3 aR,aT,aU;',b:'vP=aR;vN=vec3(0.,0.,1.);',e:'\nvX=mat3(viewMatrix)*aT;vY=mat3(viewMatrix)*aU;vZ=mat3(viewMatrix)*normal;'}}),hero=patch(mk(),{local:1,hero:1,vert:FL,frag:HF,uni:hu,key:'hero'});
 return{env,obs,beast,hero,fab}}
/* leaf cards: alpha from the atlas, light glowing through, wind */
export function leafMat(a,sway=1){const m=new THREE.MeshStandardMaterial({map:T[a],alphaTest:.42,alphaToCoverage:true,side:THREE.DoubleSide,roughness:.55,metalness:0});
 return patch(m,{foliage:1,key:a+sway,uni:{sA:{value:T[a+'N']},sAn:{value:null},sB:{value:null},sBn:{value:null},sM:{value:null},sMn:{value:null}},vert:{h:'attribute vec2 aW;varying float vS;',b:`vS=aW.y;\n#ifdef USE_INSTANCING\nvec3 ip=instanceMatrix[3].xyz;\n#else\nvec3 ip=vec3(0.);\n#endif\nfloat wa=t*1.7+dot(ip+position,vec3(.35,.2,.3));transformed+=vec3(sin(wa)+.4*sin(wa*2.7+position.x*3.),.35*sin(wa*1.4+1.),cos(wa*.83)+.3*sin(wa*3.1+position.y*3.))*aW.x*${(.06*sway).toFixed(3)};`},
 frag:`{vec3 n=texture2D(sA,vMapUv).rgb;float fd=gl_FrontFacing?1.:-1.;vec2 dx=dFdx(vMapUv),dy=dFdy(vMapUv);vec3 px=dFdx(vViewPosition),py=dFdy(vViewPosition);vec3 U_=normalize(px*dy.y-py*dx.y+1e-9)*sign(dx.x*dy.y-dx.y*dy.x);normal=normalize(normal+U_*(n.x*2.-1.)*-.5);sAO=mix(.32,1.,vS);float hu=saturate(vn(vW.xz*.4)*1.3-.15);diffuseColor.rgb*=mix(W[15],W[16],hu)*.95*mix(.6,1.,vS);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.74,.80,.88),W[17].x*smoothstep(.34,.66,(vn(vW.xz*7.+vW.y*5.)*.6+vn(vW.xz*31.-vW.y*23.)*.4)*.62+vS*.38));totalEmissiveRadiance+=W[22]*W[17].y*.045*smoothstep(26.,9.,length(vW-cameraPosition))*smoothstep(.72,.95,vn(vW.xy*17.+vW.z*13.));roughnessFactor=.7;}`})}
