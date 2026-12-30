// Lossless reshuffle of mesh streams so gzip can squeeze them: vertices are put in the order the
// triangles first use them, each value becomes its difference from the one a record earlier (sign
// folded into the low bit), indices count back from the newest vertex, bytes stored plane by plane.
const views={1:Uint8Array,2:Uint16Array,4:Uint32Array},at=(ab,o,n,z)=>new views[z](ab,o,n);
export function streams(e){const o=e.o,n=e.n,L=[[o+e.p,n,4,2],[o+e.q,n,4,1],[o+e.c,n,4,1],[o+e.x,e.i,1,e.big?4:2,1]];if(e.w!==undefined)L.push([o+e.w,n,8,1]);return L}
/* same mesh, vertices renumbered by first use */
export function reorder(ab,e){const X=at(ab,e.o+e.x,e.i,e.big?4:2),m=new Int32Array(e.n).fill(-1),old=[];for(let i=0;i<e.i;i++){const v=X[i];if(m[v]<0){m[v]=old.length;old.push(v)}X[i]=m[v]}for(let v=0;v<e.n;v++)if(m[v]<0)old.push(v);
 for(const[o,n,c,z,ix]of streams(e)){if(ix)continue;const b=c*z,s=new Uint8Array(ab.slice(o,o+n*b)),d=new Uint8Array(ab,o,n*b);old.forEach((v,i)=>d.set(s.subarray(v*b,v*b+b),i*b))}return old}
export function squeeze(ab,[off,n,c,z,ix]){const N=n*c,v=at(ab,off,N,z),b=z*8,m=2**b,h=m/2,out=new Uint8Array(N*z);for(let k=0;k<c;k++){let pr=0;for(let i=0;i<n;i++){const x=v[i*c+k];let d;if(ix){d=pr-x;if(!d)pr++}else{d=(x-pr+m)%m;pr=x;d=d<h?d*2:(m-d)*2-1}for(let y=0;y<z;y++)out[(k*z+y)*n+i]=Math.floor(d/2**(8*y))&255}}new Uint8Array(ab,off,N*z).set(out)}
export function expand(ab,[off,n,c,z,ix]){const N=n*c,s=new Uint8Array(ab.slice(off,off+N*z)),v=at(ab,off,N,z);for(let k=0;k<c;k++){let pr=0;for(let i=0;i<n;i++){let d=0;for(let y=z-1;y>=0;y--)d=(d<<8|s[(k*z+y)*n+i])>>>0;if(ix){v[i]=pr-d;if(!d)pr++}else{d=d&1?-(d>>>1)-1:d>>>1;v[i*c+k]=pr=pr+d}}}}
