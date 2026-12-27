// Oreilles : l'intérieur vient d'OpenEar (oreille ZETA, une vraie oreille droite, en millimètres), posé à l'entrée du conduit de chaque corps ;
// la gauche est son reflet. Le pavillon de l'homme vient de BodyParts3D, celui de la femme est découpé dans sa propre peau.
// Repères d'OpenEar : x vers l'avant, y vers le bas, z vers le milieu de la tête. Place à montrer à un professionnel.
import fs from 'fs';import {ici,miroir} from './emballer.mjs';
const lire=f=>{const b=fs.readFileSync(ici('../corps/openear/ZETA/'+f+'.ply')),e=b.indexOf('end_header')+11,h=b.subarray(0,e).toString('latin1'),n=x=>+h.match(RegExp(x+' (\\d+)'))[1],P=[],I=[];let o=e;
 const pas=(h.split('element face')[0].match(/property float/g)||[]).length*4;for(let i=n('vertex');i--;o+=pas)P.push(b.readFloatLE(o),b.readFloatLE(o+4),b.readFloatLE(o+8));for(let i=n('face');i--;o+=13){if(b[o]!=3)throw Error(f+' : face à '+b[o]+' côtés');I.push(b.readUInt32LE(o+1),b.readUInt32LE(o+5),b.readUInt32LE(o+9))}return{P,I}};
const ENTREE=[28.3,23.6,14.2]; // milieu de l'entrée du conduit
const NOMS={conduit:['external_auditory_canal','Conduit de l’oreille'],tympan:['tympanic_membrane','Tympan'],marteau:['malleus','Marteau'],enclume:['incus','Enclume'],etrier:['stapes','Étrier'],nerf:['cochleovestibular_nerve','Nerf de l’audition et de l’équilibre']};
// l'oreille interne est d'un seul tenant : la limite entre la cochlée et le vestibule est choisie à l'œil
const COCHLEE=p=>p[1]>18.6&&(p[0]-20.8)+.45*(p[2]-35.2)>0;
const trier=({P,I})=>{const a=[],b=[];for(let i=0;i<I.length;i+=3){const c=[0,1,2].map(j=>(P[3*I[i]+j]+P[3*I[i+1]+j]+P[3*I[i+2]+j])/3);(COCHLEE(c)?a:b).push(I[i],I[i+1],I[i+2])}return[a,b]};
export function oreille(ajouter,G,{entree,x0=0}){
 const pose=(k,{P,I},fr,en)=>{const Q=[];for(let i=0;i<P.length;i+=3)Q.push(-entree[0]+(P[i+2]-ENTREE[2])/1000,entree[1]-(P[i+1]-ENTREE[1])/1000,entree[2]+(P[i]-ENTREE[0])/1000);
  const[M,J]=miroir(Q,I);ajouter(G,'oreilles/'+k,Q.map((x,i)=>i%3?x:x+x0),I,null,{fr:fr+', côté droit',en});ajouter(G,'oreilles/'+k,Array.from(M,(x,i)=>i%3?x:x+x0),J,null,{fr:fr+', côté gauche',en})};
 for(const k in NOMS)pose(/marteau|enclume|etrier/.test(k)?'osselets':k,lire(NOMS[k][0]),NOMS[k][1],NOMS[k][0].replace(/_/g,' '));
 const v=lire('scala_vestibuli'),t=lire('scala_tympani'),[c,e]=trier(v);pose('cochlee',{P:v.P,I:c},'Cochlée','cochlea');pose('cochlee',t,'Cochlée','cochlea');pose('equilibre',{P:v.P,I:e},'Canaux de l’équilibre','vestibule and semicircular canals')}
// ne garde que le plus grand morceau d'un seul tenant (Q : triangles à la suite)
const plusGrand=Q=>{const ids=new Map(),pere=[],r=x=>{while(pere[x]!=x)x=pere[x]=pere[pere[x]];return x},V=[];for(let i=0;i<Q.length;i+=3){const c=[0,1,2].map(j=>Math.round(Q[i+j]*1e5)).join();let n=ids.get(c);if(n===undefined){ids.set(c,n=pere.length);pere.push(n)}V.push(n)}
 for(let i=0;i<V.length;i+=3){pere[r(V[i])]=r(V[i+1]);pere[r(V[i+1])]=r(V[i+2])}const m={};for(let i=0;i<V.length;i+=3)m[r(V[i])]=(m[r(V[i])]||0)+1;const g=+Object.keys(m).sort((a,b)=>m[b]-m[a])[0];console.log('pavillon : morceaux',Object.values(m).sort((a,b)=>b-a).join(' '));
 return[Q,V.map((_,i)=>i).filter(i=>r(V[i-i%3])==g)]};
// le pavillon découpé dans la peau : ce qui est dans une ellipse vue de côté, avec un bord net
export function pavillon(ajouter,G,{x0,c:[cy,cz],r:[ry,rz],incl}){const{p:P,i:I}=G['peau/peau'],co=Math.cos(incl),si=Math.sin(incl);
 for(const s of[-1,1]){const Q=[],f=v=>{const y=v[1]-cy,z=v[2]-cz;return 1-Math.hypot((y*co+z*si)/ry,(z*co-y*si)/rz)};
  for(let i=0;i<I.length;i+=3){const t=[0,1,2].map(e=>[0,1,2].map(j=>P[3*I[i+e]+j]));if(t.some(v=>(v[0]-x0)*s<.045))continue;const d=t.map(f);let l=[];for(let e=0;e<3;e++){const a=t[e],b=t[(e+1)%3],u=d[e],w=d[(e+1)%3];if(u>=0)l.push(a);if(u>=0!=w>=0){const k=u/(u-w);l.push(a.map((x,j)=>x+k*(b[j]-x)))}}for(let e=2;e<l.length;e++)Q.push(...l[0],...l[e-1],...l[e])}
  ajouter(G,'oreilles/pavillon',...plusGrand(Q),null,{fr:'Pavillon, côté '+(s<0?'droit':'gauche'),en:'external ear'})}}
