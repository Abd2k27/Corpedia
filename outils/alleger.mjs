// Allège les modèles 3D de l'atlas (corps/glb) en un seul fichier : corps/corps.bin
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptSimplifier as S,MeshoptEncoder as E} from 'meshoptimizer';import fs from 'fs';
const ici=p=>new URL(p,import.meta.url).pathname.split('/').map(decodeURIComponent).join('/');
await S.ready;await E.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
const G={};// clé "organe/pièce" → {pos:[],idx:[]}
const files=fs.readdirSync(ici('../corps/glb'));
function add(k,mesh,m,mir){const g=G[k]??={p:[],i:[]};for(const pr of mesh.listPrimitives()){const a=pr.getAttribute('POSITION'),n=a.getCount(),o=g.p.length/3,v=[0,0,0],ix=pr.getIndices();
 for(let i=0;i<n;i++){a.getElement(i,v);const[x,y,z]=v;let X=m[0]*x+m[4]*y+m[8]*z+m[12];g.p.push(mir?-X:X,m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14])}
 const c=ix?ix.getCount():n;for(let i=0;i<c;i+=3){const t=[0,1,2].map(j=>o+(ix?ix.getScalar(i+j):i+j));mir?g.i.push(t[0],t[2],t[1]):g.i.push(...t)}}}
const lobe=n=>{
 if(/olfactory|ventricle|aqueduct|central_canal|white_matter_of_fore/.test(n))return /white_matter/.test(n)?'blanche':/ventricle/.test(n)?'ventricules':null;
 if(/white_matter_of_hind|cerebell|vermi/.test(n))return /white|deep|peduncle|brachium/.test(n)?'tronc':'cervelet';
 if(/pons|pontine|medulla|olive|peduncle|colliculus|pretectal|substantia_nigra/.test(n))return'tronc';
 if(/hippocamp/.test(n)&&!/para/.test(n))return'hippocampe';if(/corpus_callosum/.test(n))return'calleux';
 if(/amygdal|nucleus_|nuclei|nuclear|caudate|putamen|pallidus|claustrum|thalam|HTH|septal|basal_fore|stria|pineal|zona|commissure|fornix|optic|_nucleus/.test(n)&&!/insular/.test(n))return'noyaux';
 if(/motor|frontal|frontomarginal|orbital|rectus|paracentral_lobule_rostral|rostral_gyrus|paracingulate|subcallosal/.test(n))return'frontal';
 if(/postcentral|parietal|supramarginal|angular|precuneus|paracentral_lobule_caudal/.test(n))return'parietal';
 if(/temporal|fusiform_gyrus_temp|planum|parahippo|ambiens|perirhinal|piriform|isthmus/.test(n)&&!/occipital_part/.test(n))return'temporal';
 if(/occipital|cuneus|lingual/.test(n))return'occipital';if(/cingulate/.test(n))return'cingulaire';if(/insula/.test(n))return'insula';return null};
const lung=n=>{if(/cartilage|hilum/.test(n))return null;if(/bronch(us|i)/.test(n)&&!/segment/.test(n))return'bronches';if(!/segment/.test(n))return null;
 if(/left/.test(n))return /lingula|_left_posterior_b|left_posterior_bronchopulmonary|left_anterior_bronchopulmonary|apical/.test(n)?'sup_g':'inf_g';
 if(/lateral_bronchopulmonary|medial_bronchopulmonary/.test(n)&&!/basal/.test(n))return'moy_d';return /basal|superior/.test(n)?'inf_d':'sup_d'};
const R=[
['m-skin',()=>'peau/peau'],['allen',n=>{const l=lobe(n);return l&&'cerveau/'+l}],['spinal-cord',()=>'moelle/moelle'],
['m-heart',n=>'coeur/'+(/valve/.test(n)?n:/papillary/.test(n)?'piliers':n)],
['m-lung',n=>{const l=lung(n);return l&&'poumons/'+l}],['main-bronchus',n=>/cartilage/.test(n)?null:'poumons/bronches'],['m-trachea',n=>/cartil/.test(n)?'poumons/anneaux':/carina/.test(n)?null:'poumons/trachee'],['larynx',()=>'poumons/larynx'],
['m-liver',n=>n=='liver_capsule'?'foie/foie':/falciform|round_lig/.test(n)?'foie/ligament':null],
['spleen',n=>'rate/rate'],['pancreas',()=>'digestif/pancreas'],
['small-intestine',n=>'digestif/'+(/duoden/.test(n)?'duodenum':/ile/.test(n)?'ileon':/jej/.test(n)?'jejunum':'x')],
['large-intestine',n=>'digestif/'+(/rectum/.test(n)?'rectum':/appendix/.test(n)?'appendice':/valve/.test(n)?'x':'colon')],
['kidney-',n=>'reins/'+(/capsule/.test(n)?'capsule':/cortex/.test(n)?'cortex':/column/.test(n)?'colonnes':/pyramid/.test(n)?'pyramides':/papilla/.test(n)?'papilles':'hile')],
['ureter',()=>'reins/ureteres'],['urinary-bladder',n=>/orifice|trigone/.test(n)?null:'reins/vessie'],
['prostate',n=>/duct|utricle|collic/.test(n)?null:'reproduction/'+(/deferens/.test(n)?'deferents':/seminal/.test(n)?'vesicules':'prostate')],
['pelvis',n=>/spongy/.test(n)?null:'os/bassin'],['knee',n=>/^(tibia|fibula|patella|femur)/.test(n)?'os/jambes':/cartilage|meniscus/.test(n)?'os/cartilage':null],
['eye-r',n=>({sclera_R:'yeux/sclere',cornea_R:'yeux/cornee',iris_R:'yeux/iris',lens_R:'yeux/cristallin',pupil_R:'yeux/pupille',retina_R:'yeux/retine'})[n]],
['vasculature',n=>/ophth|opth|retinal|ciliary/.test(n)?null:(k=>/coron|pulmon|aorte|cave/.test(k)?'coronaires/'+k:'vaisseaux/'+k)(/coronary|cardiac_vein|oblique_vein|posterior_vein|marginal_a|marginal_b|descending_artery|descending_branch|diagonal|right_marginal/.test(n)&&!/Drummond|aorta/.test(n)?'coronaires':/pulmonary_(artery|trunk)/.test(n)?'art_pulmonaire':/pulmonary_vein/.test(n)?'veine_pulmonaire':/aort/.test(n)?'aorte':/portal|splenic_vein|mesenteric_vein|colic_vein|sigmoid_vein/.test(n)?'porte':/cava/.test(n)?'cave':/vein|sinus/.test(n)?'veines':'arteres')]];
for(const f of files){const r=R.find(r=>f.includes(r[0]));if(!r)continue;const d=await io.read(ici('../corps/glb/'+f));for(const nd of d.getRoot().listNodes()){const me=nd.getMesh();if(!me)continue;const n=nd.getName().replace(/^VH_M_|^Allen_/,'');const k=r[1](n);if(!k||k.endsWith('/x'))continue;add(k,me,nd.getWorldMatrix());if(k.startsWith('yeux/'))add(k,me,nd.getWorldMatrix(),true)}}
const T={'peau/peau':150e3,cerveau:.45,coeur:.42,vaisseaux:.42,coronaires:.5,reins:.45,poumons:.9,'cerveau/blanche':.9,'poumons/bronches':.28,'poumons/trachee':.4,'poumons/anneaux':.35,'digestif/pancreas':.4,'reins/ureteres':.3,foie:.8,digestif:.9,yeux:.12,reproduction:.6,os:.55,moelle:.5,rate:.8};
const out=[],meta=[];let off=0;const put=b=>{const pad=(4-b.length%4)%4;const o=off;out.push(Buffer.from(b),Buffer.alloc(pad));off+=b.length+pad;return[o,b.length]};let tt=0;
for(const k of Object.keys(G).sort()){const g=G[k];let P=new Float32Array(g.p),I=new Uint32Array(g.i);
 // soudure par position
 const map=new Map(),rm=new Uint32Array(P.length/3);let q=[],n=0;for(let i=0;i<P.length/3;i++){const h=Math.round(P[3*i]*2e5)+'_'+Math.round(P[3*i+1]*2e5)+'_'+Math.round(P[3*i+2]*2e5);let j=map.get(h);if(j===undefined){j=n++;map.set(h,j);q.push(P[3*i],P[3*i+1],P[3*i+2])}rm[i]=j}
 P=new Float32Array(q);let I2=[];for(let i=0;i<I.length;i+=3){const a=rm[I[i]],b=rm[I[i+1]],c=rm[I[i+2]];if(a!=b&&b!=c&&a!=c)I2.push(a,b,c)}I=new Uint32Array(I2);
 const t0=I.length/3,o=k.split('/')[0],t=T[k]??T[o]??.6;let tgt=Math.floor(t>1?t:t0*t)*3;
 if(tgt<I.length)[I]=S.simplify(I,P,3,tgt,k=='peau/peau'?.004:.02,[]);
 const nv=P.length/3,N=new Float32Array(P.length);
 for(let i=0;i<I.length;i+=3){const[a,b,c]=[I[i]*3,I[i+1]*3,I[i+2]*3];const u=[0,1,2].map(j=>P[b+j]-P[a+j]),v=[0,1,2].map(j=>P[c+j]-P[a+j]);const x=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];for(const e of[a,b,c])for(let j=0;j<3;j++)N[e+j]+=x[j]}
 for(let i=0;i<nv;i++){let l=Math.hypot(N[3*i],N[3*i+1],N[3*i+2]);if(!l){N[3*i+2]=l=1}for(let j=0;j<3;j++)N[3*i+j]/=l}
 // creux : laplacien lissé
 let C=new Float32Array(nv),D=new Float32Array(nv);const ed=(f)=>{for(let i=0;i<I.length;i+=3)for(let j=0;j<3;j++)f(I[i+j],I[i+(j+1)%3])};
 ed((a,b)=>{const d=[0,1,2].map(j=>P[3*b+j]-P[3*a+j]),l=Math.hypot(...d)||1;C[a]+=(d[0]*N[3*a]+d[1]*N[3*a+1]+d[2]*N[3*a+2])/l;C[b]-=(d[0]*N[3*b]+d[1]*N[3*b+1]+d[2]*N[3*b+2])/l;D[a]++;D[b]++});
 for(let i=0;i<nv;i++)C[i]/=D[i]||1;for(let s=0;s<3;s++){const A=Float32Array.from(C);const W=new Float32Array(nv).fill(1);ed((a,b)=>{A[a]+=C[b];A[b]+=C[a];W[a]++;W[b]++});for(let i=0;i<nv;i++)C[i]=A[i]/W[i]}
 const [ord,cnt]=E.reorderMesh(I,true,true);const V=new Uint8Array(cnt*12),dv=new DataView(V.buffer);const mn=[9,9,9],mx=[-9,-9,-9];for(let i=0;i<nv;i++)if(ord[i]!==undefined&&ord[i]!==0xffffffff)for(let j=0;j<3;j++){mn[j]=Math.min(mn[j],P[3*i+j]);mx[j]=Math.max(mx[j],P[3*i+j])}
 for(let i=0;i<nv;i++){const e=ord[i];if(e===undefined||e===0xffffffff)continue;for(let j=0;j<3;j++){dv.setUint16(e*12+2*j,Math.round((P[3*i+j]-mn[j])/((mx[j]-mn[j])||1)*65535),true);dv.setInt8(e*12+8+j,Math.round(N[3*i+j]*127))}dv.setUint8(e*12+6,Math.max(0,Math.min(255,128+C[i]*420)))}
 const ev=E.encodeVertexBuffer(V,cnt,12),ei=E.encodeIndexBuffer(new Uint8Array(I.buffer,I.byteOffset,I.byteLength),I.length,4);
 meta.push({k,n:cnt,i:I.length,v:put(ev),x:put(ei),mn,mx});tt+=I.length/3;console.log(k,Math.round(t0/100)/10+'k →',Math.round(I.length/300)/10+'k',((ev.length+ei.length)/1024|0)+' ko')}
const h=Buffer.from(JSON.stringify(meta));const hl=Buffer.alloc(4);hl.writeUInt32LE(h.length);const p2=Buffer.alloc((4-h.length%4)%4,32);hl.writeUInt32LE(h.length+p2.length);
fs.writeFileSync(ici('../corps/corps.bin'),Buffer.concat([hl,h,p2,...out]));console.log('total',Math.round(tt/1000)+'k tri',fs.statSync(ici('../corps/corps.bin')).size/1e6,'Mo');
