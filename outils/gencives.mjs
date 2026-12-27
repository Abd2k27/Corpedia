// Gencives modelées : aucun des atlas utilisés ne les contient. Une bande d'environ un millimètre d'épaisseur suit les dents et l'os
// de chaque corps, avec un bord en vague autour du collet des dents ; la place des dents reste creuse. À montrer à un dentiste.
import {nettoyer} from './emballer.mjs';
const H=.0005,RAYON=.0045,lisse=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
// part de la couronne (la partie visible) dans la longueur de la dent, et hauteur de la pointe de gencive entre deux dents
const DENT=n=>/ncisive/.test(n)?[.40,.0034]:/anine/.test(n)?[.38,.0032]:/prémol/.test(n)?[.36,.0026]:[.36,.002];
const semer=(P,I,pas,f)=>{for(let i=0;i<I.length;i+=3){const[a,b,c]=[0,1,2].map(e=>[0,1,2].map(j=>P[3*I[i+e]+j])),l=Math.max(...[[a,b],[b,c],[c,a]].map(([p,q])=>Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]))),n=Math.max(1,Math.ceil(l/pas));for(let u=0;u<=n;u++)for(let v=0;u+v<=n;v++)f([0,1,2].map(j=>a[j]+(b[j]-a[j])*u/n+(c[j]-a[j])*v/n))}};
export function gencive(dents,os,haut){
 const s=haut?1:-1; // sens de la racine
 // une dent : son morceau, son collet et son milieu
 const T=dents.noms.map((nom,q)=>({nom:nom[0],q})).filter(t=>t.nom.includes(haut?'supérieure':'inférieure')).map(t=>{const I=[];for(let i=0;i<dents.i.length;i+=3)if(dents.q[dents.i[i]]==t.q)I.push(dents.i[i],dents.i[i+1],dents.i[i+2]);
  const b=[9,9,9,-9,-9,-9];for(const v of I)for(let j=0;j<3;j++){b[j]=Math.min(b[j],dents.p[3*v+j]);b[j+3]=Math.max(b[j+3],dents.p[3*v+j])}const[part,pointe]=DENT(t.nom),y=haut?b[1]+part*(b[4]-b[1]):b[4]-part*(b[4]-b[1]);
  const c=[9,9,-9,-9];for(const v of I)if(Math.abs(dents.p[3*v+1]-y)<.0025){const x=dents.p[3*v],z=dents.p[3*v+2];c[0]=Math.min(c[0],x);c[1]=Math.min(c[1],z);c[2]=Math.max(c[2],x);c[3]=Math.max(c[3],z)}return{...t,I,b,y,pointe,x:(c[0]+c[2])/2,z:(c[1]+c[3])/2}});
 // rangées d'une molaire à l'autre
 const m=T.reduce((a,t)=>a+t.x,0)/T.length,zf=Math.min(...T.map(t=>t.z))-.01;T.sort((a,b)=>Math.atan2(a.x-m,a.z-zf)-Math.atan2(b.x-m,b.z-zf));
 let L=0;T.forEach((t,i)=>{if(i)L+=Math.hypot(t.x-T[i-1].x,t.z-T[i-1].z);t.s=L});const lim=[T[0].s-(T[1].s-T[0].s)/2];for(let i=1;i<T.length;i++)lim.push((T[i-1].s+T[i].s)/2);lim.push(L+(L-T.at(-2).s)/2);
 const arc=(x,z)=>{let best=[9,0];for(let i=1;i<T.length;i++){const a=T[i-1],b=T[i],dx=b.x-a.x,dz=b.z-a.z,l=dx*dx+dz*dz;let u=((x-a.x)*dx+(z-a.z)*dz)/l;u=Math.max(i==1?-2:0,Math.min(i==T.length-1?3:1,u));const d=Math.hypot(x-a.x-u*dx,z-a.z-u*dz);if(d<best[0])best=[d,a.s+u*(b.s-a.s)]}return best};
 // hauteur du bord : au collet devant la dent, plus près du bout entre deux dents
 const vague=q=>{q=Math.max(lim[0],Math.min(lim.at(-1),q));let i=0;while(i<T.length-1&&q>lim[i+1])i++;const t=T[i],u=2*(q-lim[i])/(lim[i+1]-lim[i])-1,v=T[u<0?Math.max(0,i-1):Math.min(T.length-1,i+1)],e=Math.abs(u),k=.5*e*e,p=(t.pointe*(1-k)+v.pointe*k)*(i==0&&u<0||i==T.length-1&&u>0?.3:1);return t.y*(1-k)+v.y*k-s*p*Math.pow(e,2.4)};
 // l'os qui monte entre les dents reste couvert : le bord passe au moins un millimètre au-delà, sans saut
 const PQ=.0005,q0=lim[0],nq=Math.ceil((lim.at(-1)-q0)/PQ)+1,crete=new Float64Array(nq).fill(-9);semer(os.p,os.i.length>3e5?os.i.filter((_,i)=>{const v=3*os.i[i-i%3];return Math.abs(os.p[v+1]-T[0].y)<.03&&os.p[v+2]>T[0].z-.03}):os.i,.0008,p=>{const[e,q]=arc(p[0],p[2]),k=Math.round((q-q0)/PQ);if(e<.005&&k>=0&&k<nq)crete[k]=Math.max(crete[k],-s*p[1])});
 const doux=(A,r)=>A.map((_,k)=>{let a=0,w=0;for(let e=-3*r;e<=3*r;e++){const v=A[Math.max(0,Math.min(nq-1,k+e))],g=Math.exp(-e*e/(2*r*r));a+=g*v;w+=g}return a/w});
 const ligne=Array.from({length:nq},(_,k)=>-s*vague(q0+k*PQ)),leve=doux(ligne.map((v,k)=>Math.max(0,Math.min(.0035,Math.max(...[-2,-1,0,1,2].map(e=>crete[Math.max(0,Math.min(nq-1,k+e))]))+.0013-v))),2),final=ligne.map((v,k)=>v+leve[k]),fond=doux(final,14);
 const lire=(A,q)=>{const x=Math.max(0,Math.min(nq-1.001,(q-q0)/PQ)),k=Math.floor(x);return -s*(A[k]*(1-x+k)+A[k+1]*(x-k))};
 const g=[9,9,9,-9,-9,-9];for(const t of T)for(let j=0;j<3;j++){g[j]=Math.min(g[j],t.b[j]);g[j+3]=Math.max(g[j+3],t.b[j+3])}const o=[g[0]-.008,g[1]-.005,g[2]-.009],n=[0,1,2].map(j=>Math.ceil((g[j+3]-g[j]+[.016,.01,.015][j])/H)),id=(i,j,k)=>i+n[0]*(j+n[1]*k),N=n[0]*n[1]*n[2];
 const D1=new Float32Array(N).fill(RAYON),D2=new Float32Array(N).fill(RAYON),DO=new Float32Array(N).fill(RAYON),dedans=new Uint8Array(N);
 const poser=(p,A)=>{const c=p.map((v,j)=>(v-o[j])/H),r=RAYON/H;for(let k=Math.max(0,Math.ceil(c[2]-r));k<=Math.min(n[2]-1,c[2]+r);k++)for(let j=Math.max(0,Math.ceil(c[1]-r));j<=Math.min(n[1]-1,c[1]+r);j++){const w=r*r-(k-c[2])**2-(j-c[1])**2;if(w<0)continue;const e=Math.sqrt(w);for(let i=Math.max(0,Math.ceil(c[0]-e));i<=Math.min(n[0]-1,c[0]+e);i++){const q=id(i,j,k),d=Math.sqrt((i-c[0])**2+(j-c[1])**2+(k-c[2])**2)*H;if(d<A[q])A[q]=d}}};
 for(const t of T){const A=new Float32Array(N).fill(RAYON),vus=new Set();semer(dents.p,t.I,.0005,p=>{const c=p.map(v=>Math.round(v/.0003)).join();if(!vus.has(c)){vus.add(c);poser(p,A)}});
  // intérieur de la dent : on compte les faces traversées le long de z
  const X=new Map();for(let e=0;e<t.I.length;e+=3){const[a,b,c]=[0,1,2].map(q=>[0,1,2].map(j=>(dents.p[3*t.I[e+q]+j]-o[j])/H-[.0137,.0171,0][j])),det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(Math.abs(det)<1e-12)continue;for(let j=Math.ceil(Math.min(a[1],b[1],c[1]));j<=Math.max(a[1],b[1],c[1]);j++)for(let i=Math.ceil(Math.min(a[0],b[0],c[0]));i<=Math.max(a[0],b[0],c[0]);i++){const u=((i-a[0])*(c[1]-a[1])-(c[0]-a[0])*(j-a[1]))/det,v=((b[0]-a[0])*(j-a[1])-(i-a[0])*(b[1]-a[1]))/det;if(u<0||v<0||u+v>1)continue;const h=i+n[0]*j;(X.get(h)||X.set(h,[]).get(h)).push(a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]))}}
  for(const[h,l]of X){l.sort((a,b)=>a-b);for(let e=0;e+1<l.length;e+=2)for(let k=Math.max(0,Math.ceil(l[e]));k<=Math.min(n[2]-1,l[e+1]);k++)dedans[h+n[0]*n[1]*k]=1}
  for(let q=0;q<N;q++){const d=A[q];if(d<D1[q]){D2[q]=D1[q];D1[q]=d}else if(d<D2[q])D2[q]=d}}
 {const vus=new Set(),I=[];for(let i=0;i<os.i.length;i+=3){const v=3*os.i[i];if([0,1,2].every(j=>os.p[v+j]>o[j]-.01&&os.p[v+j]<o[j]+n[j]*H+.01))I.push(os.i[i],os.i[i+1],os.i[i+2])}semer(os.p,I,.0006,p=>{const c=p.map(v=>Math.round(v/.0004)).join();if(!vus.has(c)){vus.add(c);poser(p,DO)}})}
 // champ : négatif dans la gencive
 const F=new Float32Array(N).fill(.004);for(let k=0;k<n[2];k++)for(let i=0;i<n[0];i++){const x=o[0]+i*H,z=o[2]+k*H,[ecart,q]=arc(x,z);if(ecart>.013)continue;const y0=lire(final,q),yf=lire(fond,q),bout=Math.min(q-lim[0],lim.at(-1)-q)+.003;for(let j=0;j<n[1];j++){const e=id(i,j,k),prof=s*(o[1]+j*H-y0),creux=s*(o[1]+j*H-yf);if(prof<-.004||prof>.014)continue;
  const a=dedans[e]?-D1[e]:D1[e],b=D2[e],K=.0045,h=Math.max(K-Math.abs(a-b),0)/K,dt=Math.min(a,b)-h*h*K/4,ko=.002,d0=DO[e],h2=Math.max(ko-Math.abs(dt-d0),0)/ko,d=Math.min(dt,d0)-h2*h2*ko/4;
  const ep=.0014*lisse(-.0004,.0014,prof)*(1-lisse(.0055,.0105,creux))*lisse(-.001,.003,bout)*(1-lisse(.008,.0125,ecart))-.0002;F[e]=Math.max(d-ep,-prof*.8,(creux-.0105)*.8,-bout*.8)}}
 // lissage du champ, puis la place des dents est rendue creuse
 const flou=A=>{for(const[w,m]of[[1,n[0]],[n[0],n[1]],[n[0]*n[1],n[2]]]){const B=A.slice();for(let q=w;q<N-w;q++)A[q]=(B[q-w]+2*B[q]+B[q+w])/4}};flou(F);flou(F);
 for(let q=0;q<N;q++)if(F[q]<.003)F[q]=Math.max(F[q],dedans[q]?D1[q]-.00035:-D1[q]-.00035);
 // maillage par « surface nets »
 const S=new Int32Array(N).fill(-1),P=[],I=[];for(let k=0;k<n[2]-1;k++)for(let j=0;j<n[1]-1;j++)for(let i=0;i<n[0]-1;i++){let v=[0,0,0],m=0;for(let e=0;e<12;e++){const ax=e>>2,A=[i,j,k];A[(ax+1)%3]+=e&1;A[(ax+2)%3]+=e>>1&1;const B=[...A];B[ax]++;const p=F[id(...A)],q=F[id(...B)];if(p<0!=q<0){const u=p/(p-q);for(let c=0;c<3;c++)v[c]+=A[c]+(c==ax?u:0);m++}}if(m){S[id(i,j,k)]=P.length/3;P.push(...v.map((x,c)=>o[c]+x/m*H))}}
 for(let k=1;k<n[2]-1;k++)for(let j=1;j<n[1]-1;j++)for(let i=1;i<n[0]-1;i++)for(let ax=0;ax<3;ax++){const B=[i,j,k];B[ax]++;const p=F[id(i,j,k)]<0,q=F[id(...B)]<0;if(p==q)continue;const a=(ax+1)%3,b=(ax+2)%3,v=(x,y)=>{const A=[i,j,k];A[a]-=x;A[b]-=y;return S[id(...A)]},l=[v(0,0),v(1,0),v(1,1),v(0,1)];if(!p)l.reverse();I.push(l[0],l[1],l[2],l[0],l[2],l[3])}
 const M=nettoyer(P,I),Q=M.P,J=M.I;for(const l of[.5,-.52,.5,-.52,.5,-.52]){const A=new Float64Array(Q.length),W=new Uint16Array(Q.length/3);for(let i=0;i<J.length;i+=3)for(let e=0;e<3;e++){const a=J[i+e],b=J[i+(e+1)%3];for(let c=0;c<3;c++){A[3*a+c]+=Q[3*b+c];A[3*b+c]+=Q[3*a+c]}W[a]++;W[b]++}for(let i=0;i<W.length;i++)for(let c=0;c<3;c++)Q[3*i+c]+=l*(A[3*i+c]/W[i]-Q[3*i+c])}
 console.log('gencive',haut?'du haut':'du bas',T.length,'dents, arcade',(L*1000).toFixed(0),'mm,',J.length/3,'triangles');return[Q,J]}
