// Thyroïde modelée : aucun des atlas utilisés ne la contient. Deux lobes et un isthme posés sur la trachée de chaque corps,
// aux dimensions habituelles d'un adulte (lobes d'environ 5 cm de haut), sans entrer dans la trachée, l'œsophage ni les vaisseaux.
import {nettoyer} from './emballer.mjs';
export function thyroide({voie,obstacles,yLobes,yIsthme,taille=1}){
 // axe et largeur du larynx et de la trachée, tranche par tranche, lissés
 const PAS=.002,y0=yLobes-.05,N=50,t=Array.from({length:N},()=>[9,-9,9,-9]);for(const P of voie)for(let i=0;i<P.length;i+=3){const q=Math.round((P[i+1]-y0)/PAS);for(let k=q-1;k<=q+1;k++)if(t[k]){const b=t[k];b[0]=Math.min(b[0],P[i]);b[1]=Math.max(b[1],P[i]);b[2]=Math.min(b[2],P[i+2]);b[3]=Math.max(b[3],P[i+2])}}
 const br=t.map(b=>b[0]>8?null:[(b[0]+b[1])/2,(b[2]+b[3])/2,(b[1]-b[0])/2,(b[3]-b[2])/2]),ls=br.map((_,k)=>{const v=br.slice(Math.max(0,k-4),k+5).filter(Boolean);return v[0]&&[0,1,2,3].map(j=>v.reduce((s,x)=>s+x[j],0)/v.length)});
 const axe=y=>{const q=Math.max(0,Math.min(N-1.001,(y-y0)/PAS)),k=Math.floor(q),u=q-k,a=ls[k],b=ls[k+1]||a;return a.map((x,j)=>x*(1-u)+b[j]*u)};
 const C=.004,g=new Map(),cle=(a,b,c)=>a+','+b+','+c;for(const P of obstacles)for(let i=0;i<P.length;i+=3){if(Math.abs(P[i+1]-yLobes)>.05)continue;const k=cle(...[0,1,2].map(j=>Math.floor(P[i+j]/C)));(g.get(k)||g.set(k,[]).get(k)).push([P[i],P[i+1],P[i+2]])}
 const loin=(x,y,z)=>{const c=[x,y,z].map(v=>Math.floor(v/C));let m=C;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(let e=-1;e<2;e++)for(const p of g.get(cle(c[0]+a,c[1]+b,c[2]+e))||[])m=Math.min(m,Math.hypot(p[0]-x,p[1]-y,p[2]-z));return m};
 const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k/4},R=[.0088,.0255,.0098].map(v=>v*taille);
 const f=(x,y,z)=>{const[cx,cz,a,b]=axe(y),u=x-cx,w=z-cz,r=Math.hypot(u/a,w/b),d=(r-1)*(a+b)/2;let m=9;
  for(const s of[1,-1]){const v=(y-yLobes-(s<0?.001:0))/R[1],et=1-.24*Math.max(-1,Math.min(1,v)),e=Math.hypot((u-s*(a+.0042*taille))/(R[0]*et),v,(w+.002+.0015*v)/(R[2]*et));m=smin(m,(e-1)*R[0],.003)}
  const i=(Math.hypot((d-.0014)/.0026,(y-yIsthme)/.0082)-1)*.0026;m=smin(m,Math.max(i,(.002-w)*.6),.0045);
  // surface légèrement bosselée
  m+=.00022*(Math.sin(x*1900+y*700)*Math.sin(y*1500-z*600)+Math.sin(z*1700+x*500));
  return Math.max(m,.0005-d,.0013-loin(x,y,z))};
 // maillage par « surface nets »
 const H=.0007,c0=axe(yLobes),o=[c0[0]-.036,yLobes-.031,c0[1]-.026],n=[104,89,82],id=(i,j,k)=>i+n[0]*(j+n[1]*k),F=new Float32Array(n[0]*n[1]*n[2]);for(let k=0;k<n[2];k++)for(let j=0;j<n[1];j++)for(let i=0;i<n[0];i++)F[id(i,j,k)]=f(o[0]+i*H,o[1]+j*H,o[2]+k*H);
 const S=new Int32Array(F.length).fill(-1),P=[],I=[];for(let k=0;k<n[2]-1;k++)for(let j=0;j<n[1]-1;j++)for(let i=0;i<n[0]-1;i++){let s=[0,0,0],m=0;for(let e=0;e<12;e++){const ax=e>>2,b=[(ax+1)%3,(ax+2)%3],A=[i,j,k];A[b[0]]+=e&1;A[b[1]]+=e>>1&1;const B=[...A];B[ax]++;const p=F[id(...A)],q=F[id(...B)];if(p<0!=q<0){const u=p/(p-q);for(let c=0;c<3;c++)s[c]+=A[c]+(c==ax?u:0);m++}}if(m){S[id(i,j,k)]=P.length/3;P.push(...s.map((v,c)=>o[c]+v/m*H))}}
 for(let k=1;k<n[2]-1;k++)for(let j=1;j<n[1]-1;j++)for(let i=1;i<n[0]-1;i++)for(let ax=0;ax<3;ax++){const B=[i,j,k];B[ax]++;const p=F[id(i,j,k)]<0,q=F[id(...B)]<0;if(p==q)continue;const a=(ax+1)%3,b=(ax+2)%3,v=(x,y)=>{const A=[i,j,k];A[a]-=x;A[b]-=y;return S[id(...A)]},l=[v(0,0),v(1,0),v(1,1),v(0,1)];if(!p)l.reverse();I.push(l[0],l[1],l[2],l[0],l[2],l[3])}
 // les petites poches enfermées dans un vaisseau sont retirées, puis un lissage léger
 const M=nettoyer(P,I),Q=M.P,J=M.I;for(const l of[.5,-.52,.5,-.52,.5,-.52]){const A=new Float64Array(Q.length),W=new Uint16Array(Q.length/3);for(let i=0;i<J.length;i+=3)for(let e=0;e<3;e++){const a=J[i+e],b=J[i+(e+1)%3];for(let c=0;c<3;c++){A[3*a+c]+=Q[3*b+c];A[3*b+c]+=Q[3*a+c]}W[a]++;W[b]++}for(let i=0;i<W.length;i++)for(let c=0;c<3;c++)Q[3*i+c]+=l*(A[3*i+c]/W[i]-Q[3*i+c])}
 let vol=0;const b=[9,-9,9,-9,9,-9];for(let i=0;i<J.length;i+=3){const[p,q,r]=[0,1,2].map(e=>[0,1,2].map(c=>Q[3*J[i+e]+c]));vol+=(p[0]*(q[1]*r[2]-q[2]*r[1])-p[1]*(q[0]*r[2]-q[2]*r[0])+p[2]*(q[0]*r[1]-q[1]*r[0]))/6}for(let i=0;i<Q.length;i++){b[i%3*2]=Math.min(b[i%3*2],Q[i]);b[i%3*2+1]=Math.max(b[i%3*2+1],Q[i])}
 console.log('thyroïde',(vol*1e6).toFixed(1),'mL, largeur, hauteur, épaisseur (mm)',[0,1,2].map(c=>((b[2*c+1]-b[2*c])*1000).toFixed(0)).join(' × '),J.length/3,'triangles');return[Q,J]}
