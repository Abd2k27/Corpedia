// Silhouette plus mince et sportive : rapproche la peau de ce qu'il y a dessous, sans jamais toucher aux organes, aux os ni aux muscles.
import {souder} from './emballer.mjs';
// retrait maximal en millimètres selon la hauteur (mètres) ; rien sur la tête et les pieds
const TRONC=[[.68,0],[.62,3],[.55,7],[.46,11],[.36,10],[.28,12],[.2,17],[.12,24],[.05,30],[-.04,28],[-.13,26],[-.22,21],[-.32,17],[-.42,11],[-.5,8],[-.6,9],[-.7,5],[-.78,0]];
// (sur les côtés de la taille, le retrait est réduit de plus de moitié : on amincit sans creuser la taille)
// bras : selon la distance au milieu du corps ; rien sur les mains
const BRAS=[[.2,13],[.28,12],[.34,6],[.385,0]];
// ventre : retrait en plus, seulement devant
const VENTRE=26;
const lire=(T,v)=>{const s=T[0][0]<T[1][0]?1:-1;if((v-T[0][0])*s<=0)return T[0][1];for(let i=1;i<T.length;i++)if((v-T[i][0])*s<=0){const u=(v-T[i-1][0])/(T[i][0]-T[i-1][0]);return T[i-1][1]+(T[i][1]-T[i-1][1])*u*u*(3-2*u)}return T.at(-1)[1]};
export function affiner(peau,dedans,MARGE=.006){
 const{P,I}=souder(peau.p,peau.i),n=P.length/3,N=new Float64Array(n*3),vo=Array.from({length:n},()=>new Set());
 for(let i=0;i<I.length;i+=3){const[a,b,c]=[I[i]*3,I[i+1]*3,I[i+2]*3],u=[0,1,2].map(j=>P[b+j]-P[a+j]),v=[0,1,2].map(j=>P[c+j]-P[a+j]),x=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];for(const s of[a,b,c])for(let j=0;j<3;j++)N[s+j]+=x[j];for(const[p,q]of[[a,b],[b,c],[c,a]]){vo[p/3].add(q/3);vo[q/3].add(p/3)}}
 const V=vo.map(s=>[...s]),lisse=(A,d,f)=>{for(let k=0;k<f;k++){const B=Float64Array.from(A);for(let i=0;i<n;i++){const l=V[i];if(!l.length)continue;for(let j=0;j<d;j++){let s=0;for(const o of l)s+=B[o*d+j];A[i*d+j]=.4*B[i*d+j]+.6*s/l.length}}}return A};
 const unite=()=>{for(let i=0;i<n;i++){const l=Math.hypot(N[3*i],N[3*i+1],N[3*i+2])||1;for(let j=0;j<3;j++)N[3*i+j]/=l}};unite();lisse(N,3,12);unite();
 // distance à la pièce intérieure la plus proche, jusqu'à 5 cm
 const C=.01,g=new Map(),cle=(x,y,z)=>(x+512)*1048576+(y+512)*1024+z+512;for(const Q of dedans)for(let i=0;i<Q.length;i+=3){const k=cle(...[0,1,2].map(j=>Math.floor(Q[i+j]/C)));let l=g.get(k);if(!l)g.set(k,l=[]);l.push(Q[i],Q[i+1],Q[i+2])}
 const dist=(x,y,z)=>{const c=[x,y,z].map(v=>Math.floor(v/C));let m=.0025;for(let r=0;r<=5;r++){if(r&&m<((r-1)*C)**2)break;for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++)for(let e=-r;e<=r;e++){if(Math.max(Math.abs(a),Math.abs(b),Math.abs(e))!=r)continue;const l=g.get(cle(c[0]+a,c[1]+b,c[2]+e));if(l)for(let i=0;i<l.length;i+=3)m=Math.min(m,(l[i]-x)**2+(l[i+1]-y)**2+(l[i+2]-z)**2)}}return Math.sqrt(m)};
 const li=new Float64Array(n),R=new Float64Array(n);for(let i=0;i<n;i++){const[x,y,z]=[P[3*i],P[3*i+1],P[3*i+2]],bras=Math.abs(x)>.2&&y>-.2,w=(bras?Math.min(lire(BRAS,Math.abs(x)),13):lire(TRONC,y)*(1-.6*Math.abs(N[3*i])*Math.exp(-(((y-.14)/.1)**2)))+VENTRE*Math.max(0,N[3*i+2])**2*Math.exp(-(((y-.1)/.1)**2)))/1000;li[i]=w?Math.max(0,dist(x,y,z)-MARGE):0;R[i]=Math.min(w,li[i])}
 // retrait progressif : chaque point suit le plus petit retrait permis à 3 cm autour, puis on lisse, pour ne pas dessiner les os sous la peau
 for(let k=0;k<5;k++){const B=Float64Array.from(R);for(let i=0;i<n;i++)for(const o of V[i])if(B[o]<R[i])R[i]=B[o]}
 lisse(R,1,70);
 let mx=0,so=0;const S=new Float32Array(P);for(let i=0;i<n;i++){const r=Math.min(R[i],li[i]+MARGE*.5*(li[i]>0));mx=Math.max(mx,r);so+=r;for(let j=0;j<3;j++)S[3*i+j]-=N[3*i+j]*r}
 console.log('silhouette : retrait moyen',(so/n*1000).toFixed(1),'mm, au plus',(mx*1000).toFixed(1),'mm');
 return{...peau,p:Array.from(S),i:Array.from(I),t:new Array(n).fill(0),q:new Array(n).fill(0)}}
