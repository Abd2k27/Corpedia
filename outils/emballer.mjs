// Boîte à outils : lire les modèles, les alléger, calculer l'ombrage des creux, tout ranger dans un fichier compact
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptSimplifier as S,MeshoptEncoder as E} from 'meshoptimizer';import fs from 'fs';
await S.ready;await E.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
export const ici=p=>new URL(p,import.meta.url).pathname.split('/').map(decodeURIComponent).join('/');
export const boite=()=>({mn:[9,9,9],mx:[-9,-9,-9]});
export const grandir=(b,P)=>{for(let i=0;i<P.length;i+=3)for(let j=0;j<3;j++){if(P[i+j]<b.mn[j])b.mn[j]=P[i+j];if(P[i+j]>b.mx[j])b.mx[j]=P[i+j]}return b};
// un « corps » : clé "organe/pièce" → sommets, triangles, part de tendon
export const corps=()=>({});
// nom : {fr,en} ; les morceaux de même nom forment une seule pièce
export function ajouter(G,k,P,I,tendon,nom={fr:'',en:''}){const g=G[k]??={p:[],i:[],t:[],q:[],noms:[]},o=g.p.length/3;let q=g.noms.findIndex(n=>n[0]==nom.fr);if(q<0)q=g.noms.push([nom.fr,nom.en])-1;for(let i=0;i<P.length/3;i++)g.q.push(q);for(const x of P)g.p.push(x);for(const x of I)g.i.push(o+x);for(let i=0;i<P.length/3;i++)g.t.push(tendon?tendon[i]:0)}
// modèles .glb d'un dossier : appelle f(nom du fichier, nom de la pièce, points, triangles)
export async function glb(dossier,garder,f){for(const n of fs.readdirSync(dossier).filter(x=>x.endsWith('.glb')&&garder(x))){const d=await io.read(dossier+'/'+n);
 for(const nd of d.getRoot().listNodes()){const me=nd.getMesh();if(!me)continue;const m=nd.getWorldMatrix();for(const pr of me.listPrimitives()){const a=pr.getAttribute('POSITION'),c=a.getCount(),P=new Float32Array(c*3),v=[0,0,0],ix=pr.getIndices();
  for(let i=0;i<c;i++){a.getElement(i,v);for(let j=0;j<3;j++)P[3*i+j]=m[j]*v[0]+m[4+j]*v[1]+m[8+j]*v[2]+m[12+j]}
  f(n,nd.getName().replace(/^VH_[MF]_|^Allen_/,''),P,ix?Uint32Array.from(ix.getArray()):Uint32Array.from({length:c},(_,i)=>i))}}}}
export function obj(chemin){const P=[],I=[];for(const l of fs.readFileSync(chemin,'utf8').split('\n')){if(l.startsWith('v ')){const v=l.split(/\s+/);P.push(+v[1],+v[2],+v[3])}else if(l.startsWith('f ')){const q=l.trim().split(/\s+/).slice(1).map(x=>parseInt(x)-1);for(let i=2;i<q.length;i++)I.push(q[0],q[i-1],q[i])}}return{P,I}}
export const miroir=(P,I)=>{const Q=Float32Array.from(P,(x,i)=>i%3?x:-x),J=Uint32Array.from(I);for(let i=0;i<J.length;i+=3){const t=J[i+1];J[i+1]=J[i+2];J[i+2]=t}return[Q,J]};
// déplace et étire pour passer d'une boîte à une autre
export const caler=(a,b)=>P=>{const Q=new Float32Array(P.length);for(let i=0;i<P.length;i++){const j=i%3;Q[i]=b.mn[j]+(P[i]-a.mn[j])/(a.mx[j]-a.mn[j])*(b.mx[j]-b.mn[j])}return Q};
export function souder(P,I,q0){const map=new Map(),rm=new Uint32Array(P.length/3),q=[];let n=0;const src=[];for(let i=0;i<P.length/3;i++){const h=Math.round(P[3*i]*2e5)+'_'+Math.round(P[3*i+1]*2e5)+'_'+Math.round(P[3*i+2]*2e5)+(q0?'_'+q0[i]:'');let j=map.get(h);if(j===undefined){j=n++;map.set(h,j);q.push(P[3*i],P[3*i+1],P[3*i+2]);src.push(i)}rm[i]=j}
 const J=[];for(let i=0;i<I.length;i+=3){const a=rm[I[i]],b=rm[I[i+1]],c=rm[I[i+2]];if(a!=b&&b!=c&&a!=c)J.push(a,b,c)}return{P:new Float32Array(q),I:new Uint32Array(J),src}}
// arrondit une forme trop anguleuse : triangles coupés en quatre, puis lissage sans perte de volume
export function arrondir(P0,I0,fois=1){let{P,I}=souder(P0,I0);P=Array.from(P);for(let f=0;f<fois;f++){const m=new Map(),J=[],mid=(a,b)=>{const k=a<b?a*4e6+b:b*4e6+a;let r=m.get(k);if(r===undefined){r=P.length/3;for(let j=0;j<3;j++)P.push((P[3*a+j]+P[3*b+j])/2);m.set(k,r)}return r};
  for(let i=0;i<I.length;i+=3){const[a,b,c]=[I[i],I[i+1],I[i+2]],x=mid(a,b),y=mid(b,c),z=mid(c,a);J.push(a,x,z,x,b,y,z,y,c,x,y,z)}I=J;
  for(const l of[.5,-.52,.5,-.52,.5,-.52]){const n=P.length/3,A=new Float64Array(P.length),W=new Uint16Array(n);for(let i=0;i<I.length;i+=3)for(let e=0;e<3;e++){const a=I[i+e],b=I[i+(e+1)%3];for(let j=0;j<3;j++){A[3*a+j]+=P[3*b+j];A[3*b+j]+=P[3*a+j]}W[a]++;W[b]++}for(let i=0;i<n;i++)if(W[i])for(let j=0;j<3;j++)P[3*i+j]+=l*(A[3*i+j]/W[i]-P[3*i+j])}}
 return{P,I}}
export function emballer(G,part,fichier){const out=[],meta=[];let off=0,tt=0;const put=b=>{const pad=(4-b.length%4)%4,o=off;out.push(Buffer.from(b),Buffer.alloc(pad));off+=b.length+pad;return[o,b.length]};
 for(const k of Object.keys(G).sort()){const g=G[k];let{P,I,src}=souder(g.p,g.i,g.q);const t0=I.length/3,t=part(k,t0),tgt=Math.floor(t>1?t:t0*t)*3;if(tgt<I.length)[I]=S.simplify(I,P,3,tgt,Math.min(.02,(/^(os|muscles)/.test(k)?.0009:.0014)/S.getScale(P,3)),[]);
  const nv=P.length/3,N=new Float32Array(P.length);for(let i=0;i<I.length;i+=3){const a=I[i]*3,b=I[i+1]*3,c=I[i+2]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const e of[a,b,c]){N[e]+=x;N[e+1]+=y;N[e+2]+=z}}
  for(let i=0;i<nv;i++){let l=Math.hypot(N[3*i],N[3*i+1],N[3*i+2]);if(!l){N[3*i+2]=l=1}for(let j=0;j<3;j++)N[3*i+j]/=l}
  let C=new Float32Array(nv);const D=new Float32Array(nv),ed=f=>{for(let i=0;i<I.length;i+=3){f(I[i],I[i+1]);f(I[i+1],I[i+2]);f(I[i+2],I[i])}};
  ed((a,b)=>{const d=[P[3*b]-P[3*a],P[3*b+1]-P[3*a+1],P[3*b+2]-P[3*a+2]],l=Math.hypot(...d)||1;C[a]+=(d[0]*N[3*a]+d[1]*N[3*a+1]+d[2]*N[3*a+2])/l;C[b]-=(d[0]*N[3*b]+d[1]*N[3*b+1]+d[2]*N[3*b+2])/l;D[a]++;D[b]++});
  for(let i=0;i<nv;i++)C[i]/=D[i]||1;for(let s=0;s<3;s++){const A=Float32Array.from(C),W=new Float32Array(nv).fill(1);ed((a,b)=>{A[a]+=C[b];A[b]+=C[a];W[a]++;W[b]++});for(let i=0;i<nv;i++)C[i]=A[i]/W[i]}
  const[ord,cnt]=E.reorderMesh(I,true,true),V=new Uint8Array(cnt*12),dv=new DataView(V.buffer),b=boite(),bon=i=>ord[i]!==undefined&&ord[i]!==0xffffffff;for(let i=0;i<nv;i++)if(bon(i))grandir(b,P.subarray(3*i,3*i+3));
  for(let i=0;i<nv;i++){if(!bon(i))continue;const e=ord[i];for(let j=0;j<3;j++){dv.setUint16(e*12+2*j,Math.round((P[3*i+j]-b.mn[j])/((b.mx[j]-b.mn[j])||1)*65535),true);dv.setInt8(e*12+8+j,Math.round(N[3*i+j]*127))}dv.setUint8(e*12+6,Math.max(0,Math.min(255,128+C[i]*420)));const q=g.q[src[i]];dv.setUint8(e*12+7,k.startsWith('muscles/')?Math.round((g.t[src[i]]||0)*255):q>>8);dv.setUint8(e*12+11,q&255)}
  const ev=E.encodeVertexBuffer(V,cnt,12),ei=E.encodeIndexBuffer(new Uint8Array(I.buffer,I.byteOffset,I.byteLength),I.length,4);meta.push({k,n:cnt,i:I.length,v:put(ev),x:put(ei),mn:b.mn,mx:b.mx,q:g.noms});tt+=I.length/3}
 const h=Buffer.from(JSON.stringify(meta)),p2=Buffer.alloc((4-h.length%4)%4,32),hl=Buffer.alloc(4);hl.writeUInt32LE(h.length+p2.length);fs.writeFileSync(fichier,Buffer.concat([hl,h,p2,...out]));console.log(fichier.split('/').pop(),meta.length,'pièces',Math.round(tt/1000)+'k triangles',(fs.statSync(fichier).size/1e6).toFixed(2),'Mo')}
