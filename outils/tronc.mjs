// Colonne, disques, côtes et cartilages de la femme : ceux de l'homme, adaptés à ses propres repères
// (moelle épinière, aorte, sacrum, sternum). Ce ne sont pas des os de femme : le site doit le dire.
import {boite,grandir} from './emballer.mjs';
// milieu des vertèbres de la femme : hauteur, avancée et côté, en mètres
const AXE=[[.009,-.033,-.008],[.043,-.024,-.007],[.073,-.026,-.006],[.108,-.034,-.005],[.142,-.044,-.004],[.172,-.053,-.004],[.203,-.0605,-.004],[.24,-.0625,-.004],[.28,-.064,-.0055],[.32,-.0645,-.006],[.36,-.061,-.006],[.40,-.053,-.0065],[.44,-.0405,-.0065],[.47,-.029,-.007],[.50,-.0145,-.0075],[.54,-.0005,-.0085],[.58,-.0015,-.010]];
const EY=.958,LARGE=.88;                      // hauteur ; largeur et profondeur des vertèbres
const EPINE=.024;                             // au-delà, vers l'arrière, les pointes des vertèbres sont raccourcies pour rester sous la peau
const COTE=.98,HAUT=.14,MONTE=.016;           // largeur de la cage ; élargie en haut autour des poumons, et relevée devant jusqu'au haut du sternum
const doux=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
const lire=(T,y,c)=>{if(y<=T[0][0])return T[0][c]+(y-T[0][0])*(T[1][c]-T[0][c])/(T[1][0]-T[0][0]);let i=1;while(i<T.length-1&&y>T[i][0])i++;const n=T.length-1,a=T[i-1],b=T[i],h=b[0]-a[0],u=(y-a[0])/h,pente=k=>{const p=T[Math.max(0,k-1)],q=T[Math.min(n,k+1)];return(q[c]-p[c])/(q[0]-p[0])};
 if(u>1)return b[c]+(y-b[0])*pente(i);return a[c]*(1+2*u)*(1-u)**2+pente(i-1)*h*u*(1-u)**2+b[c]*u*u*(3-2*u)+pente(i)*h*u*u*(u-1)};
// une entrée par os : {nom, P, I}
export const morceaux=g=>{const M=g.noms.map(n=>({nom:{fr:n[0],en:n[1]},P:[],I:[]})),re=new Int32Array(g.q.length);for(let i=0;i<g.q.length;i++){const m=M[g.q[i]];re[i]=m.P.length/3;m.P.push(g.p[3*i],g.p[3*i+1],g.p[3*i+2])}for(let i=0;i<g.i.length;i+=3)M[g.q[g.i[i]]].I.push(re[g.i[i]],re[g.i[i+1]],re[g.i[i+2]]);return M.filter(m=>m.I.length)};
const milieu=P=>{const b=grandir(boite(),P);return[0,1,2].map(j=>(b.mn[j]+b.mx[j])/2)};
// avancée moyenne du sternum, par hauteur
const profil=P=>{const b=grandir(boite(),P),T=[];for(let y=b.mn[1]+.006;y<b.mx[1];y+=.012){let s=0,n=0;for(let i=0;i<P.length;i+=3)if(Math.abs(P[i+1]-y)<.008){s+=P[i+2];n++}if(n)T.push([y,s/n])}return T};
export function tronc(H,F){
 const D=morceaux(H['os/disques']).map(m=>({...m,c:milieu(m.P)})).sort((a,b)=>b.c[1]-a.c[1]),V=morceaux(H['os/colonne']).map(m=>({...m,c:milieu(m.P)})).sort((a,b)=>b.c[1]-a.c[1]);
 if(D.length!=23||V.length!=24)throw Error(`colonne : ${V.length} vertèbres et ${D.length} disques au lieu de 24 et 23`);
 const hy=y=>AXE[0][0]+(y-D[22].c[1])*EY,axeF=y=>[lire(AXE,y,2),y,lire(AXE,y,1)],AH=[...D].reverse().map(d=>[d.c[1],d.c[2]]);
 // atlas : pas de disque au-dessus, on prolonge le cou
 AH.push([D[0].c[1]+.027,D[0].c[2]-.0015]);const axeH=y=>[0,y,lire(AH,y,1)];
 // déplacement d'un bloc : milieu et inclinaison de la colonne à cette hauteur
 const bloc=(y0,y1)=>{const a=axeH(y0),b=axeH(y1),A=axeF(hy(y0)),B=axeF(hy(y1)),m=a.map((v,j)=>(v+b[j])/2),M=A.map((v,j)=>(v+B[j])/2),t0=Math.atan2(b[2]-a[2],b[1]-a[1]),t1=Math.atan2(B[2]-A[2],B[1]-A[1]),r=Math.atan2(B[0]-A[0],B[1]-A[1]),L=Math.hypot(B[1]-A[1],B[2]-A[2])/Math.hypot(b[1]-a[1],b[2]-a[2]),c0=Math.cos(t0),s0=Math.sin(t0),c1=Math.cos(t1),s1=Math.sin(t1);
  return(x,y,z)=>{const dy=y-m[1],dz=z-m[2],u=(dy*c0+dz*s0)*L,w0=(dz*c0-dy*s0)*LARGE,w=w0<-EPINE?-EPINE+(w0+EPINE)*.78:w0,X=(x-m[0])*LARGE;return[M[0]+X+u*r,M[1]+u*c1-w*s1,M[2]+w*c1+u*s1]}};
 const autour=v=>v==0?bloc(D[0].c[1]+.022,D[0].c[1]+.034):v==1?bloc(D[0].c[1],D[0].c[1]+.026):bloc(D[v-1].c[1],D[v-2].c[1]);
 const change=(P,f)=>{const Q=new Array(P.length);for(let i=0;i<P.length;i+=3){const q=f(P[i],P[i+1],P[i+2]);Q[i]=q[0];Q[i+1]=q[1];Q[i+2]=q[2]}return Q};
 // cage : même hauteur ; en profondeur, le sternum de l'homme tombe sur celui de la femme
 const SF=profil(F['os/sternum'].p),SH=profil([...H['os/sternum'].p]),lin=(T,y)=>{if(y<=T[0][0])return T[0][1];for(let i=1;i<T.length;i++)if(y<=T[i][0])return T[i-1][1]+(T[i][1]-T[i-1][1])*(y-T[i-1][0])/(T[i][0]-T[i-1][0]);const n=T.length-1;return T[n][1]+(y-T[n][0])*(T[n][1]-T[n-3][1])/(T[n][0]-T[n-3][0])};
 const cage=(x,y,z)=>{const Y=hy(y),c=axeH(y),C=axeF(Y),d=z-c[2],dh=lin(SH,y)-c[2],df=lin(SF,Y)-C[2],k=(.98*dh-df)*(dh+.05)/(dh*dh);const h=doux(.34,.45,Y),ar=.88+.1*doux(.19,.28,Y);return[C[0]+x*(COTE+HAUT*h),Y+MONTE*doux(.35,.42,Y)*doux(0,.8,d/dh),C[2]+(d<0?ar*d:.98*d-k*d*d/(d+.05))]};
 const R={'os/colonne':V.map((m,v)=>({...m,P:change(m.P,autour(v))})),'os/disques':D.map((m,i)=>({...m,P:change(m.P,i==22?bloc(m.c[1]-.004,m.c[1]+.02):bloc(m.c[1]-.012,m.c[1]+.012))})),'os/cotes':[],'os/cartilages':[]};
 const rang=n=>['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth'].findIndex(x=>n.toLowerCase().includes(x+' '));
 for(const m of morceaux(H['os/cotes'])){const r=rang(m.nom.en);if(r<0)throw Error('côte inconnue : '+m.nom.en);const A=autour(7+r);
  // la tête suit sa vertèbre, le reste suit la cage
  R['os/cotes'].push({...m,P:change(m.P,(x,y,z)=>{const w=doux(.02,.085,Math.abs(x)),a=A(x,y,z),b=cage(x,y,z);return a.map((v,j)=>v*(1-w)+b[j]*w)})})}
 for(const m of morceaux(H['os/cartilages']))R['os/cartilages'].push({...m,P:change(m.P,cage)});
 return{os:R,cage}}
