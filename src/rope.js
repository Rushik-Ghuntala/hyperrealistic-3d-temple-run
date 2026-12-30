// The rope slide: its curve, the twisted rope itself and the numbers the ride shares with the course.
import {THREE,GEO,patch} from './lib.js';
export const TILES=7,LEAD=4.5,TAIL=4.5,GRIP=.41,HANG=2.55;// tiles of missing road, rope before and after them, bar below rope, feet below rope
const LEN=TILES*6+LEAD+TAIL,TOP=6.0,SAG=6.7;
export const ropeY=(o,d)=>{const u=Math.min(1,Math.max(0,(d-o.d0)/LEN));return TOP-.07-SAG*4*u*(1-u)};
export function ropeGeo(){const n=760,S=12,p=[],nn=[],c=[],ix=[],o={d0:0};for(let i=0;i<=n;i++){const d=i/n*LEN,y=ropeY(o,d),e=.01,sl=(ropeY(o,Math.min(LEN,d+e))-ropeY(o,Math.max(0,d-e)))/(Math.min(LEN,d+e)-Math.max(0,d-e)),k=1/Math.hypot(1,sl);for(let j=0;j<=S;j++){const a=j/S*Math.PI*2,st=Math.abs(Math.cos((a-d*13)*1.5)),r=.034+.016*st,x=Math.cos(a),q=Math.sin(a);p.push(x*r,y+q*r*k,-d+q*r*sl*k);nn.push(x,q*k,q*sl*k);c.push(80+175*st,0,150,40)}}
 for(let i=0;i<n;i++)for(let j=0;j<S;j++){const a=i*(S+1)+j,b=a+S+1;ix.push(a,b,a+1,b,b+1,a+1)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nn,3));g.setAttribute('aC',new THREE.BufferAttribute(new Uint8Array(c),4,true));g.setIndex(ix);GEO.rope=g;
 return patch(new THREE.MeshStandardMaterial({color:0xffffff,roughness:.95,side:THREE.DoubleSide}),{frag:'{diffuseColor.rgb=vec3(.46,.31,.15)*(.55+.75*vn(vP.xz*120.+vP.y*90.))*vC.r;}',key:'rope'})}
