// Muscles du haut du corps de la femme : ceux de l'homme, qui suivent les os déjà ajustés (outils/tronc.mjs et outils/haut.mjs).
// Chaque point est déplacé comme les os les plus proches de lui (moindres carrés locaux), puis ramené sous la peau s'il en sort.
import {boite,grandir,souder} from './emballer.mjs';import {morceaux} from './tronc.mjs';
const PAS=.012,PRES=.007,RAIDE=.018,ECHELLE=.9;
// couples de points [homme, femme] : un par petit cube de chaque os
export function couples(H,os,F){
 const C=[],prendre=(P,Q)=>{const vu=new Set();for(let i=0;i<P.length;i+=3){const k=[0,1,2].map(j=>Math.floor(P[i+j]/PAS)).join();if(vu.has(k))continue;vu.add(k);C.push(P[i],P[i+1],P[i+2],Q[i],Q[i+1],Q[i+2])}};
 for(const G of os)for(const k in G){if(!k.startsWith('os/'))continue;const h=new Map(morceaux(H[k]).map(m=>[m.nom.fr+m.nom.en,m]));for(const m of G[k]){const a=h.get(m.nom.fr+m.nom.en);if(!a||a.P.length!=m.P.length)throw Error('os sans équivalent : '+m.nom.fr);prendre(a.P,m.P)}}
 // bassin : la femme a le sien ; on passe d'une boîte à l'autre
 const a=grandir(boite(),H['os/bassin'].p),b=grandir(boite(),F['os/bassin'].p),P=H['os/bassin'].p;prendre(P,P.map((v,i)=>b.mn[i%3]+(v-a.mn[i%3])/(a.mx[i%3]-a.mn[i%3])*(b.mx[i%3]-b.mn[i%3])));
 return Float64Array.from(C)}
const inverse=m=>{const[a,b,c,d,e,f,g,h,i]=m,A=e*i-f*h,B=f*g-d*i,C=d*h-e*g,D=a*A+b*B+c*C;return[A,c*h-b*i,b*f-c*e,B,a*i-c*g,c*d-a*f,C,b*g-a*h,a*e-b*d].map(v=>v/D)};
// déplacement calculé aux grille d'une grille de 5 mm, puis fondu entre les huit grille voisins : dix fois plus rapide que point par point
const GRILLE=.005;
export function suivre(C,P){const n=C.length/6,W=new Float64Array(n),grille=new Map();
 const noeud=(X,Y,Z)=>{const cle=(X+512)*1048576+(Y+512)*1024+Z+512,deja=grille.get(cle);if(deja)return deja;const x=X*GRILLE,y=Y*GRILLE,z=Z*GRILLE;let s=0;const p=[0,0,0],q=[0,0,0];
  for(let k=0,o=0;k<n;k++,o+=6){const d=(C[o]-x)**2+(C[o+1]-y)**2+(C[o+2]-z)**2+PRES*PRES,w=W[k]=1/(d*d);s+=w;for(let j=0;j<3;j++){p[j]+=w*C[o+j];q[j]+=w*C[o+3+j]}}
  for(let j=0;j<3;j++){p[j]/=s;q[j]/=s}const r=s*RAIDE*RAIDE,A=[r,0,0,0,r,0,0,0,r],B=[r*ECHELLE,0,0,0,r*ECHELLE,0,0,0,r*ECHELLE];
  for(let k=0,o=0;k<n;k++,o+=6){const w=W[k];if(w<s*1e-6)continue;const a=C[o]-p[0],b=C[o+1]-p[1],c=C[o+2]-p[2];for(let j=0;j<3;j++){const u=w*(C[o+j]-p[j]),v=w*(C[o+3+j]-q[j]);A[3*j]+=u*a;A[3*j+1]+=u*b;A[3*j+2]+=u*c;B[3*j]+=v*a;B[3*j+1]+=v*b;B[3*j+2]+=v*c}}
  const I=inverse(A),M=[];for(let j=0;j<3;j++)for(let k=0;k<3;k++)M.push(B[3*j]*I[k]+B[3*j+1]*I[3+k]+B[3*j+2]*I[6+k]);const r0=[0,1,2].map(j=>q[j]-M[3*j]*p[0]-M[3*j+1]*p[1]-M[3*j+2]*p[2]),t=[M[0],M[1],M[2],r0[0],M[3],M[4],M[5],r0[1],M[6],M[7],M[8],r0[2]];grille.set(cle,t);return t};
 const Q=new Array(P.length).fill(0);for(let i=0;i<P.length;i+=3){const x=P[i],y=P[i+1],z=P[i+2],X=Math.floor(x/GRILLE),Y=Math.floor(y/GRILLE),Z=Math.floor(z/GRILLE),u=x/GRILLE-X,v=y/GRILLE-Y,w=z/GRILLE-Z;
  for(let a=0;a<2;a++)for(let b=0;b<2;b++)for(let c=0;c<2;c++){const m=noeud(X+a,Y+b,Z+c),k=(a?u:1-u)*(b?v:1-v)*(c?w:1-w);for(let j=0;j<3;j++)Q[i+j]+=k*(m[4*j]*x+m[4*j+1]*y+m[4*j+2]*z+m[4*j+3])}}
 return Q}
// distance signée à la peau (négative dedans), et direction vers l'extérieur
export function dehors(peau){const{P,I}=souder(peau.p,peau.i),N=new Float64Array(P.length);for(let i=0;i<I.length;i+=3){const[a,b,c]=[I[i]*3,I[i+1]*3,I[i+2]*3],u=[0,1,2].map(j=>P[b+j]-P[a+j]),v=[0,1,2].map(j=>P[c+j]-P[a+j]),x=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];for(const s of[a,b,c])for(let j=0;j<3;j++)N[s+j]+=x[j]}
 const T=.012,g=new Map(),cle=(x,y,z)=>(x+512)*1048576+(y+512)*1024+z+512;for(let i=0;i<P.length;i+=3){const l=Math.hypot(N[i],N[i+1],N[i+2])||1;for(let j=0;j<3;j++)N[i+j]/=l;const k=cle(...[0,1,2].map(j=>Math.floor(P[i+j]/T)));(g.get(k)||g.set(k,[]).get(k)).push(i)}
 return(x,y,z)=>{const c=[x,y,z].map(v=>Math.floor(v/T));let m=1,s=-1;for(let r=0;r<4;r++){if(s>=0&&m<((r-1)*T)**2)break;for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++)for(let e=-r;e<=r;e++){if(Math.max(Math.abs(a),Math.abs(b),Math.abs(e))!=r)continue;const l=g.get(cle(c[0]+a,c[1]+b,c[2]+e));if(l)for(const i of l){const d=(P[i]-x)**2+(P[i+1]-y)**2+(P[i+2]-z)**2;if(d<m){m=d;s=i}}}}
  return s<0?null:[(x-P[s])*N[s]+(y-P[s+1])*N[s+1]+(z-P[s+2])*N[s+2],N[s],N[s+1],N[s+2]]}}
const MARGE=.003;
// sens = 1 : garder dedans (la peau) ; sens = -1 : garder dehors (un organe)
export function rentrer(P,I,sonde,sens=1){const n=P.length/3;let touche=0;for(let tour=0;tour<3;tour++){const D=new Float64Array(P.length);let k=0;for(let i=0;i<n;i++){const s=sonde(P[3*i],P[3*i+1],P[3*i+2]);if(s&&s[0]*sens>-MARGE){k++;for(let j=0;j<3;j++)D[3*i+j]=-s[1+j]*(s[0]+sens*MARGE)}}if(!tour)touche=k;if(!k)break;
  // le recul est étalé sur les voisins, sans jamais être réduit là où il est nécessaire
  let E=D;for(let t=0;t<12;t++){const A=new Float64Array(P.length),W=new Uint16Array(n);for(let i=0;i<I.length;i+=3)for(let e=0;e<3;e++){const a=I[i+e],b=I[i+(e+1)%3];for(let j=0;j<3;j++){A[3*a+j]+=E[3*b+j];A[3*b+j]+=E[3*a+j]}W[a]++;W[b]++}const Z=new Float64Array(P.length);for(let i=0;i<n;i++){const w=W[i]||1,l=Math.hypot(D[3*i],D[3*i+1],D[3*i+2]),m=[0,1,2].map(j=>.4*E[3*i+j]+.6*A[3*i+j]/w),h=Math.hypot(...m);for(let j=0;j<3;j++)Z[3*i+j]=h>=l?m[j]:D[3*i+j]}E=Z}
  for(let i=0;i<P.length;i++)P[i]+=E[i]}return touche/n}
export const GROUPES=/^muscles\/(trapeze|deltoide|omoplate|coiffe|tendons_coiffe|dos|dentele|nuque|cou_avant|sterno|peaucier|pectoraux|intercostaux|diaphragme|oblique|linea|biceps_bras|brachial|triceps|avantbras_flechisseurs|avantbras_extenseurs|main)$/;
// paroi du ventre : elle avance, en un bombé doux, partout où un organe de la femme passerait devant
const MAILLE=.008,RAYON=.075,DEVANT=.003;
export function bomber(parois,organes){const cle=(x,y)=>(Math.round(x/MAILLE)+512)*1024+Math.round(y/MAILLE)+512,haut=new Map(),bas=new Map(),besoin=[];
 for(const P of parois)for(let i=0;i<P.length;i+=3)if(P[i+2]>0){const k=cle(P[i],P[i+1]);haut.set(k,Math.max(haut.get(k)??-9,P[i+2]))}
 for(const P of parois)for(let i=0;i<P.length;i+=3){const k=cle(P[i],P[i+1]);if(P[i+2]>0&&haut.get(k)-P[i+2]<.02)bas.set(k,Math.min(bas.get(k)??9,P[i+2]))}
 const O=new Map();for(const P of organes)for(let i=0;i<P.length;i+=3)if(P[i+2]>0){const k=cle(P[i],P[i+1]);if(bas.has(k))O.set(k,Math.max(O.get(k)??-9,P[i+2]))}
 for(const[k,z]of O){const d=z+DEVANT-bas.get(k);if(d>0)besoin.push([((k>>10)-512)*MAILLE,((k&1023)-512)*MAILLE,d])}
 const avance=(x,y)=>{let m=0;for(const[a,b,d]of besoin){const e=Math.max(0,Math.hypot(x-a,y-b)-MAILLE)/RAYON;if(e<1){const v=d*(1-e*e)**2;if(v>m)m=v}}return m};
 for(const P of parois){const memo=new Map();for(let i=0;i<P.length;i+=3){const f=Math.min(1,Math.max(0,P[i+2]/.03));if(!f)continue;
  // moyenne sur quatre nœuds voisins, pour une surface sans arête
  const u=P[i]/.004,v=P[i+1]/.004,X=Math.floor(u),Y=Math.floor(v);let s=0;for(let a=0;a<2;a++)for(let b=0;b<2;b++){const k=(X+a+1024)*4096+Y+b+1024;let w=memo.get(k);if(w==null)memo.set(k,w=avance((X+a)*.004,(Y+b)*.004));s+=w*(a?u-X:1-u+X)*(b?v-Y:1-v+Y)}
  P[i+2]+=s*f*f*(3-2*f)}}
 return besoin.reduce((m,b)=>Math.max(m,b[2]),0)}
const PAROI=['muscles/oblique','muscles/linea'],VENTRE=/^(digestif|foie|reins|rate|vaisseaux|coeur)\//;
export function musclesHaut(MU,H,F,os){const C=couples(H,os,F),sonde=dehors(F['peau/peau']),R={};
 for(const k in MU){if(!GROUPES.test(k))continue;const g=MU[k],{P,I,src}=souder(g.p,g.i,g.q),Q=suivre(C,P),organes=k=='muscles/diaphragme'?['foie/foie','digestif/estomac','rate/rate']:[];for(let t=0;t<2;t++)for(const o of organes)rentrer(Q,I,dehors(F[o]),-1);R[k]={p:Q,i:Array.from(I),t:src.map(s=>g.t[s]),q:src.map(s=>g.q[s]),noms:g.noms}}
 const parois=PAROI.filter(k=>R[k]).map(k=>R[k].p);if(parois.length)console.log('paroi du ventre avancée de',(bomber(parois,Object.keys(F).filter(k=>VENTRE.test(k)).map(k=>F[k].p))*1000).toFixed(0),'mm au plus');
 for(const k in R)console.log(k,R[k].p.length/3,'points, ramenés sous la peau :',(rentrer(R[k].p,R[k].i,sonde)*100).toFixed(1)+' %');
 return R}
