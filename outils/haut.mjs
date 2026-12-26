// Tête, épaules, bras et mains de la femme : os de l'homme, adaptés à ses repères (cerveau, yeux, nez, peau des bras et des doigts).
// Comme pour outils/tronc.mjs, ce ne sont pas des os de femme : le site doit le dire.
import {boite,grandir} from './emballer.mjs';import {morceaux} from './tronc.mjs';
const add=(a,b,k=1)=>a.map((v,j)=>v+b[j]*k),sub=(a,b)=>a.map((v,j)=>v-b[j]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],nor=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)},vec=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dist=(a,b)=>Math.hypot(...sub(a,b));
const change=(P,f)=>{const Q=new Array(P.length);for(let i=0;i<P.length;i+=3){const q=f([P[i],P[i+1],P[i+2]]);Q[i]=q[0];Q[i+1]=q[1];Q[i+2]=q[2]}return Q};
const moyenne=(P,ok)=>{const s=[0,0,0];let n=0;for(let i=0;i<P.length;i+=3){const p=[P[i],P[i+1],P[i+2]];if(ok(p)){for(let j=0;j<3;j++)s[j]+=p[j];n++}}return s.map(v=>v/n)};
// plus petite rotation qui amène u sur U
const tourne=(u,U)=>{const c=dot(u,U),k=vec(u,U);return v=>{const w=vec(k,v),d=dot(k,v)/(1+c);return[0,1,2].map(j=>c*v[j]+w[j]+k[j]*d)}};
// os long : le segment a→b devient A→B ; R0 = rotation déjà donnée par l'os d'avant ; gros = épaisseur
const segment=(a,b,A,B,gros,R0=v=>v)=>{const u=nor(sub(b,a)),U=nor(sub(B,A)),k=dist(A,B)/dist(a,b),r=tourne(R0(u),U);return p=>{const v=sub(p,a),t=dot(v,u),w=r(R0(v.map((x,j)=>(x-t*u[j])*gros)));return[0,1,2].map(j=>A[j]+U[j]*t*k+w[j])}};
// déplacement de base B, corrigé en douceur pour que chaque repère [homme, femme] tombe juste
const ecarts=(R,B)=>{const phi=(a,b)=>Math.sqrt(dist(a,b)**2+.02**2),n=R.length,M=R.map(r=>[...R.map(q=>phi(r[0],q[0])),...sub(r[1],B(r[0]))]);
 for(let i=0;i<n;i++){let p=i;for(let k=i;k<n;k++)if(Math.abs(M[k][i])>Math.abs(M[p][i]))p=k;[M[i],M[p]]=[M[p],M[i]];for(let k=0;k<n;k++)if(k!=i){const q=M[k][i]/M[i][i];for(let j=i;j<n+3;j++)M[k][j]-=q*M[i][j]}}
 const W=M.map((l,i)=>[0,1,2].map(j=>l[n+j]/l[i]));return p=>{const q=B(p);for(let i=0;i<n;i++){const k=phi(p,R[i][0]);for(let j=0;j<3;j++)q[j]+=k*W[i][j]}return q}};
const SERRE=.006,X0=-.0065; // milieu du visage de la femme

// — tête : le crâne suit le cerveau, puis le visage est avancé et remonté jusqu'aux yeux, au nez et au menton de la femme —
export function tete(H,F){
 const cv=G=>{const b=boite();for(const k in G)if(/^cerveau\/(frontal|parietal|temporal|occipital|cervelet)$/.test(k))grandir(b,G[k].p);return b},h=cv(H),f=cv(F),
  B=p=>p.map((v,j)=>f.mn[j]+(v-h.mn[j])/(h.mx[j]-h.mn[j])*(f.mx[j]-f.mn[j])),oeil=(G,s,x)=>{const b=boite(),P=G['yeux/sclere'].p;for(let i=0;i<P.length;i+=3)if((P[i]-x)*s>0)grandir(b,[P[i],P[i+1],P[i+2]]);return[0,1,2].map(j=>(b.mn[j]+b.mx[j])/2)};
 const serre=p=>{const q=B(p);return add(q,nor(sub(q,[X0,.67,-.005])),-SERRE)}; // la boîte du cerveau, à peine resserrée pour rester sous la peau
 const R=[[[0,.7495,.07],[X0,.6095,.0715]],[[0,.79,.085],[X0,.654,.088]],[[0,.738,.07],[X0,.597,.0715]],[[0,.715,.088],[X0,.573,.097]],[[0,.682,.076],[X0,.5435,.087]],[[0,.742,-.03],[-.0095,.589,-.013]]];
 for(const s of[1,-1]){R.push([oeil(H,s,0),oeil(F,s,X0)],[[s*.055,.71,0],[X0+s*.0515,.568,.017]],[[s*.066,.77,.045],[X0+s*.062,.634,.06]]);
  for(const p of[[s*.074,.82,-.03],[s*.06,.80,-.08],[s*.07,.80,.02],[s*.05,.755,-.075]])R.push([p,serre(p)])}
 for(const p of[[0,.9,-.02],[0,.89,-.07],[0,.84,-.117],[0,.765,-.09]])R.push([p,serre(p)]);
 // front : à 6 ou 7 mm sous la peau de la femme, comme chez l'homme
 for(const[p,z]of[[[0,.87,.06],.0095],[[0,.84,.078],.012],[[.045,.86,.055],.007],[[-.045,.86,.055],.007],[[.04,.835,.07],.010],[[-.04,.835,.07],.010]]){const q=B(p);R.push([p,[q[0],q[1],q[2]+z]])}
 const g=ecarts(R,B);
 return Object.fromEntries(['os/crane','os/machoire','os/dents','digestif/langue'].map(k=>[k,morceaux(H[k]).map(m=>({...m,P:change(m.P,g)}))]))}

// — bras — repères lus sur la peau de la femme : milieu du coude et du poignet, bas de la paume, travers de la main, bouts des doigts (du pouce au petit doigt)
const PEAU={left:{coude:[.2465,.175,-.018],poignet:[.349,.004,.010],paume:[.423,-.094,.044],travers:[.69,.64,.32],doigts:[[.457,-.048,.076],[.474,-.129,.060],[.448,-.165,.057],[.417,-.177,.051],[.382,-.157,.047]]},
 right:{coude:[-.2565,.178,-.018],poignet:[-.3565,.0065,.0115],paume:[-.434,-.088,.042],travers:[-.70,.64,.28],doigts:[[-.473,-.049,.073],[-.485,-.130,.058],[-.461,-.165,.058],[-.431,-.175,.052],[-.398,-.158,.047]]}};
const HOMME={poignet:[.2735,.0305,.0185],paume:[.294,-.087,.064],travers:[.96,.24,.09]},DOIGTS=['thumb','index','middle','ring','little'];
// largeur de la main par rapport à celle de l'homme, selon la distance au poignet : le poignet est plus fin, les doigts non
const TRAVERS=[[-.02,.72],[.018,.68],[.036,.74],[.054,.83],[.072,.9],[.1,.94]],PLAT=.8,lire=(T,x)=>{if(x<=T[0][0])return T[0][1];for(let i=1;i<T.length;i++)if(x<=T[i][0])return T[i-1][1]+(T[i][1]-T[i-1][1])*(x-T[i-1][0])/(T[i][0]-T[i-1][0]);return T.at(-1)[1]};
const EPAULE=.9,GROS=.86,MAIN=.92;
export function bras(H,F,cage){
 const R={'os/scapula':[],'os/clavicule':[],'os/bras':[],'os/avantbras':[],'os/main':[]},tous=Object.keys(R).flatMap(k=>morceaux(H[k]).map(m=>({...m,k}))),peau=F['peau/peau'].p;
 for(const[cote,s]of[['left',1],['right',-1]]){const L=PEAU[cote],os=tous.filter(m=>m.nom.en.toLowerCase().includes(cote)),un=x=>{const m=os.filter(m=>x.test(m.nom.en));if(m.length!=1)throw Error(cote+' '+x+' : '+m.length+' os');return m[0]},pose=(m,f)=>R[m.k].push({nom:m.nom,I:m.I,P:change(m.P,f)}),mir=v=>[v[0]*s,v[1],v[2]];
  // omoplate : posée sur les côtes, un peu plus petite
  const om=un(/scapula/i),b=grandir(boite(),om.P),c=[0,1,2].map(j=>(b.mn[j]+b.mx[j])/2),C=cage(...c);C[0]=X0+(C[0]-X0)*.93+s*.007;C[2]-=.008;const fo=p=>p.map((v,j)=>C[j]+(v-c[j])*EPAULE);pose(om,fo);
  // clavicule : du sternum à l'omoplate
  const cl=un(/clavicle/i),cb=grandir(boite(),cl.P),x0=s>0?cb.mn[0]:-cb.mx[0],x1=s>0?cb.mx[0]:-cb.mn[0],a=moyenne(cl.P,p=>p[0]*s<x0+.012),z=moyenne(cl.P,p=>p[0]*s>x1-.012);pose(cl,segment(a,z,[-.010+s*.027,.437,.021],fo(z),.88));
  // humérus : la tête reste dans l'omoplate
  const hu=un(/humerus/i),hb=grandir(boite(),hu.P),ep=moyenne(hu.P,p=>p[1]>hb.mx[1]-.035),co=moyenne(hu.P,p=>p[1]<hb.mn[1]+.022);pose(hu,segment(ep,co,fo(ep),L.coude,.8));
  const po=mir(HOMME.poignet);for(const x of[/radius/i,/ulna/i])pose(un(x),segment(co,po,L.coude,L.poignet,GROS));
  // paume : d'un bloc
  const rep=(d,t)=>{const e=nor(d),n=nor(vec(e,t)),q=vec(n,e);return[e,q,n]},A=rep(sub(mir(HOMME.paume),po),mir(HOMME.travers)),Z=rep(sub(L.paume,L.poignet),L.travers),rot=v=>{const q=A.map(e=>dot(e,v));return[0,1,2].map(j=>Z[0][j]*q[0]+Z[1][j]*q[1]+Z[2][j]*q[2])},pa=p=>{const v=sub(p,po),t=dot(v,A[0]),c=dot(v,A[1])*lire(TRAVERS,t),h=dot(v,A[2])*PLAT;return[0,1,2].map(j=>L.poignet[j]+Z[0][j]*t+Z[1][j]*c+Z[2][j]*h)};
  const mains=os.filter(m=>m.k=='os/main');
  for(const m of mains)if(!/phalanx|first metacarpal/i.test(m.nom.en))pose(m,pa);
  DOIGTS.forEach((d,i)=>{const ph=[!i&&/first metacarpal/i,...['Proximal','Middle','Distal'].map(x=>RegExp('^'+x+'.*'+d))].map(x=>x&&mains.find(m=>x.test(m.nom.en))).filter(Boolean);if(ph.length!=3)throw Error('doigt '+d);
   // articulations de l'homme : les deux bouts de chaque phalange
   const J=[],e0=nor(sub(moyenne(ph.at(-1).P,()=>1),moyenne(ph[0].P,()=>1)));ph.forEach((m,x)=>{const t=[];for(let k=0;k<m.P.length;k+=3)t.push(dot([m.P[k],m.P[k+1],m.P[k+2]],e0));const lo=Math.min(...t),hi=Math.max(...t);if(!x)J.push(moyenne(m.P,p=>dot(p,e0)<lo+(hi-lo)*.15));J.push(moyenne(m.P,p=>dot(p,e0)>hi-(hi-lo)*.15))});
   // celles de la femme : de la paume au bout du doigt, puis recentrées dans la peau
   const K=J.map(pa),bout=add(L.doigts[i],nor(sub(L.doigts[i],K[0])),-.009),r=tourne(nor(sub(K.at(-1),K[0])),nor(sub(bout,K[0]))),q=dist(bout,K[0])/dist(K.at(-1),K[0]),N=K.map((p,x)=>x==K.length-1?bout:add(K[0],r(sub(p,K[0])),q));
   for(let t=0;t<6;t++)for(let x=1;x<N.length-1;x++){const e=nor(sub(N[x+1],N[x-1])),bb=boite();let n=0;for(let k=0;k<peau.length;k+=3){const v=[peau[k]-N[x][0],peau[k+1]-N[x][1],peau[k+2]-N[x][2]];if(Math.abs(dot(v,e))<.005&&Math.hypot(...v)<(i?.0135:.0165)){grandir(bb,[peau[k],peau[k+1],peau[k+2]]);n++}}if(n>7){const m=[0,1,2].map(j=>(bb.mn[j]+bb.mx[j])/2),v=sub(m,N[x]),l=dot(v,e);N[x]=add(N[x],add(v,e,-l),.6)}}
   ph.forEach((m,x)=>pose(m,segment(J[x],J[x+1],N[x],N[x+1],MAIN*.92,rot)))})}
 return R}

// — petites pièces : chacune suit l'organe auquel elle est attachée —
const VESICULE={fond:[-.068,.130,.060],col:[-.047,.157,.024],haut:[-.030,.181,.016],bas:[-.044,.141,-.008]};
export function petites(H,F){
 const R={'foie/vesicule':[],'reins/surrenales':[],'yeux/muscles':[]},cote=(G,k,s,x=0)=>{const b=boite(),P=G[k].p;for(let i=0;i<P.length;i+=3)if((P[i]-x)*s>0)grandir(b,[P[i],P[i+1],P[i+2]]);return b},mil=b=>b.mn.map((v,j)=>(v+b.mx[j])/2),passe=(a,b)=>p=>p.map((v,j)=>b.mn[j]+(v-a.mn[j])/(a.mx[j]-a.mn[j])*(b.mx[j]-b.mn[j]));
 // muscles des yeux : ils suivent chaque œil
 for(const m of morceaux(H['yeux/muscles'])){const s=Math.sign(mil(grandir(boite(),m.P))[0]);R['yeux/muscles'].push({...m,P:change(m.P,passe(cote(H,'yeux/sclere',s),cote(F,'yeux/sclere',s,X0)))})}
 // surrénales : sur chaque rein, sans les étirer
 for(const m of morceaux(H['reins/surrenales'])){const c=mil(grandir(boite(),m.P)),s=Math.sign(c[0]),C=passe(cote(H,'reins/capsule',s),cote(F,'reins/capsule',s))(c).map((v,j)=>v+(s>0?[-.005,0,.002]:[.007,-.009,-.006])[j]); // un peu écartées de la rate et du foie
  R['reins/surrenales'].push({...m,P:change(m.P,p=>p.map((v,j)=>C[j]+(v-c[j])*.92))})}
 // vésicule : sous le foie ; ses conduits descendent jusqu'au duodénum
 const V=morceaux(H['foie/vesicule']),un=x=>V.find(m=>x.test(m.nom.en)).P,bout=(P,j,s)=>{const b=grandir(boite(),P);return moyenne(P,p=>s>0?p[j]>b.mx[j]-.007:p[j]<b.mn[j]+.007)},g=un(/gallbladder/i),c=un(/hepatic duct/i),L=[[bout(g,2,1),VESICULE.fond],[bout(g,2,-1),VESICULE.col],[bout(c,1,1),VESICULE.haut],[bout(c,1,-1),VESICULE.bas]],o=L[1],f=ecarts(L,p=>p.map((v,j)=>o[1][j]+(v-o[0][j])*.82));
 for(const m of V)R['foie/vesicule'].push({...m,P:change(m.P,f)});return R}
