// Assemble et allège les deux corps → corps/homme.bin, corps/muscles.bin, corps/femme.bin
import fs from 'fs';import * as T from 'three';import {ici,boite,grandir,corps,ajouter,glb,obj,miroir,caler,arrondir,nettoyer,emballer,detailler} from './emballer.mjs';import {hubmap,bp3d} from './pieces.mjs';import {nomFr,redresser,origine} from './noms.mjs';import {denver} from './denver.mjs';import {affiner} from './silhouette.mjs';import {thyroide} from './thyroide.mjs';import {gencive} from './gencives.mjs';import {coiffe} from './coiffe.mjs';import {oreille,pavillon} from './oreille.mjs';import {tronc} from './tronc.mjs';import {tete,bras,petites} from './haut.mjs';import {musclesHaut} from './muscles-femme.mjs';
// un lot (homme, muscles, femme) en argument : on ne refait que celui-là ; `npm run corps` lance les trois en parallèle
const LOT=process.argv[2],faire=(l,G,part)=>{if(LOT&&LOT!=l)return;emballer(G,part,ici('../corps/'+l+'.bin'));detailler(G,ici('../corps/fins/'+l))};
const B=ici('../corps/bp3d/'),SC=1.06;
export function tube(pts,rs,n=90,seg=16){const c=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p)),false,'centripetal'),f=c.computeFrenetFrames(n,false),P=[],I=[];for(let i=0;i<=n;i++){const p=c.getPoint(i/n),x=i/n*(rs.length-1),a=Math.min(rs.length-2,Math.floor(x)),u=x-a,r=rs[a]*(1-u)+rs[a+1]*u;for(let j=0;j<seg;j++){const t=j/seg*Math.PI*2,A=f.normals[i],D=f.binormals[i];P.push(p.x+r*(Math.cos(t)*A.x+Math.sin(t)*D.x),p.y+r*(Math.cos(t)*A.y+Math.sin(t)*D.y),p.z+r*(Math.cos(t)*A.z+Math.sin(t)*D.z))}}
 for(let i=0;i<n;i++)for(let j=0;j<seg;j++){const a=i*seg+j,b=i*seg+(j+1)%seg;I.push(a,b,a+seg,a+seg,b,b+seg)}for(const[k,s]of[[0,1],[n,-1]]){const o=P.length/3,p=c.getPoint(k/n);P.push(p.x,p.y,p.z);for(let j=0;j<seg;j++){const a=k*seg+j,b=k*seg+(j+1)%seg;s>0?I.push(o,b,a):I.push(o,a,b)}}return[P,I]}
// — HOMME : BodyParts3D, avec les organes détaillés de HuBMAP recalés dessus —
const cat={};for(const l of fs.readFileSync(B+'isa_element_parts.txt','utf8').split('\n').slice(1)){const p=l.split('\t');if(p[2])(cat[p[2].trim()]??=new Set()).add(p[1].toLowerCase())}
// part de tendon de chaque point : les bouts minces des muscles longs
function tendons(P,reel){
  const b=grandir(boite(),P),d=[0,1,2].map(j=>b.mx[j]-b.mn[j]),s=[...d].sort((x,y)=>x-y),a=d.indexOf(s[2]);let t=null;if(s[2]>.12&&s[2]>s[1]*2.2&&!/oblique|serratus|intercost|pectoral|latiss/.test(reel)){t=[];const L=50,lg=new Float32Array(L+1),lo=new Float32Array(L+1).fill(9),hi=new Float32Array(L+1).fill(-9),lo2=new Float32Array(L+1).fill(9),hi2=new Float32Array(L+1).fill(-9),e=[0,1,2].filter(j=>j!=a);for(let i=0;i<P.length;i+=3){const q=Math.round((P[i+a]-b.mn[a])/d[a]*L);lo[q]=Math.min(lo[q],P[i+e[0]]);hi[q]=Math.max(hi[q],P[i+e[0]]);lo2[q]=Math.min(lo2[q],P[i+e[1]]);hi2[q]=Math.max(hi2[q],P[i+e[1]])}
   for(let q=0;q<=L;q++)lg[q]=Math.max(0,(hi[q]-lo[q])*(hi2[q]-lo2[q]));const mx=[...lg].sort((x,y)=>x-y)[Math.floor(L*.85)];for(let i=0;i<P.length;i+=3){const u=(P[i+a]-b.mn[a])/d[a],q=Math.round(u*L),g=(lg[Math.max(0,q-1)]+lg[q]+lg[Math.min(L,q+1)])/3/mx,x=Math.max(0,Math.min(1,(.34-g)/.22));t.push(Math.abs(u-.5)>.22?x*x*(3-2*x):0)}}
  if(/calcaneal tendon|iliotibial/.test(reel.toLowerCase()))t=new Array(P.length/3).fill(1);
  return t}
const inconnus=new Set(),nomme=(n,cote)=>{const r=nomFr(n,cote);if(!r.ok)inconnus.add(n);return{fr:r.fr,en:n.replace(/_/g,' ')}},juste=(k,n)=>{const m=redresser(k,n),r=nomme(m);return m==n?r:{...r,en:origine(r.en)}},MODELE={fr:'',en:''};const H=corps(),MU=corps(),bt={},vers=P=>{const Q=new Float32Array(P.length);for(let i=0;i<P.length;i+=3){Q[i]=P[i]/1000*SC;Q[i+1]=(P[i+2]-781)/1000*SC;Q[i+2]=-(P[i+1]+100)/1000*SC}return Q};
const REP=[['cerveau',/gyrus$|occipital lobe$|superior parietal lobule$|gyrus of/],['coeur',/^wall of/],['foie',/^hepatovenous segment/],['rein_g',/^left kidney$/],['rein_d',/^right kidney$/],['oeil_g',/^left sclera$/],['oeil_d',/^right sclera$/],['rate',/^spleen$/],['vessie',/^urinary bladder$/],['prostate',/^prostate$/],['trachee',/^trachea$/],['larynx',/^(thyroid|cricoid) cartilage$|^epiglottis$/],['cotes',/(second|third|fourth|fifth|sixth|seventh|eighth|ninth) rib$/],['cote1',/first rib$/],['diaphragme',/^diaphragm$/],['canal',/^central canal of spinal cord$/],['bronches',/bronchial tree$/]];
const bilan={},pts={};
for(const f of fs.readdirSync(B+'obj')){const id=f.slice(0,-4),ch=B+'obj/'+f,nom=(fs.readFileSync(ch,'utf8').slice(0,900).match(/English name : *(.*)/)?.[1]||'').trim(),c=cat[id]||new Set();
 const reel=nom||[...c].find(x=>/intercostal muscle$/.test(x)&&x!='intercostal muscle')||'';const k=bp3d(reel,c),rp=REP.filter(r=>r[1].test(reel.toLowerCase()));if(!k&&!rp.length)continue;
 let{P,I}=obj(ch);if(k?.startsWith('muscles/'))({P,I}=nettoyer(P.map(x=>x/1000),I)),P=P.map(x=>x*1000);if(k?.startsWith('digestif/'))({P,I}=arrondir(P,I,P.length<2400?2:1));P=vers(P);for(const r of rp){grandir(bt[r[0]]??=boite(),P);}if(/^intervertebral disk/i.test(reel)){const b=grandir(boite(),P);(pts.disques??=[]).push([0,1,2].map(j=>(b.mn[j]+b.mx[j])/2))}if(!k)continue;(bilan[k]??=[]).push(reel);
 if(k.startsWith('muscles/')){// tendons : les bouts des muscles longs
  const c=k=='muscles/omoplate'&&coiffe(P,I,reel);if(c){ajouter(MU,'muscles/coiffe',c.muscle.P,c.muscle.I,null,nomme(reel));ajouter(MU,'muscles/tendons_coiffe',c.tendon.P,c.tendon.I,new Array(c.tendon.P.length/3).fill(1),c.nom);continue}
  const t=tendons(P,reel);ajouter(MU,k,P,I,t,juste(k,reel))}
 else ajouter(H,k,P,I,null,juste(k,reel))}
for(const k of Object.keys(bilan).sort())console.log(k,bilan[k].length,[...new Set(bilan[k])].slice(0,3).join(', '));
// poumons : place disponible dans la cage thoracique
const ct=bt.cotes;bt.poumons={mn:[ct.mn[0]+.012,bt.diaphragme.mn[1]+.052,ct.mn[2]+.014],mx:[ct.mx[0]-.012,bt.cote1.mx[1]+.004,ct.mx[2]-.02]};
const HD=ici('../corps/glb-homme'),src=[];await glb(HD,()=>true,(f,n,P,I)=>{const k=hubmap(f,n);if(k)src.push([f,k,P,I,n])});
const bs=(rx,rf)=>{const b=boite();for(const[f,k,P]of src)if(rx.test(k)&&(!rf||rf.test(f)))grandir(b,P);return b};
const CAL={cerveau:caler(bs(/cerveau\/(frontal|parietal|temporal|occipital)/),bt.cerveau),coeur:caler(bs(/coeur\/(left|right|heart)/),bt.coeur),poumons:caler(bs(/poumons\/(sup|moy|inf)/),bt.poumons),foie:caler(bs(/foie\/foie/),bt.foie),rein_g:caler(bs(/capsule/,/kidney-l/),bt.rein_g),rein_d:caler(bs(/capsule/,/kidney-r/),bt.rein_d),rate:caler(bs(/rate/),bt.rate),vessie:caler(bs(/vessie/),bt.vessie),prostate:caler(bs(/reproduction\/prostate/),bt.prostate),trachee:caler(bs(/trachee/),bt.trachee),larynx:caler(bs(/larynx/),bt.larynx)};
// l'œil droit de BodyParts3D contient des points égarés : on prend le miroir du gauche
{const g=bt.oeil_g;bt.oeil_d={mn:[-g.mx[0],g.mn[1],g.mn[2]],mx:[-g.mn[0],g.mx[1],g.mx[2]]}}
const oe=bs(/sclere/);for(const[f,k,P,I,n]of src){const o=k.split('/')[0];let c=null;
 if(/cerveau|coeur|foie|rate/.test(o))c=CAL[o];else if(o=='poumons')c=/trach/.test(k)||/anneaux/.test(k)?CAL.trachee:/larynx/.test(k)?CAL.larynx:CAL.poumons;else if(/kidney-l/.test(f))c=CAL.rein_g;else if(/kidney-r/.test(f))c=CAL.rein_d;else if(k=='reins/vessie')c=CAL.vessie;else if(k=='reproduction/prostate')c=CAL.prostate;else if(/coronaires\/(coron|art_p|veine_p)/.test(k))c=CAL.coeur;
 else if(o=='yeux'){ajouter(H,k,caler(oe,bt.oeil_d)(P),I,null,nomme(n));const[Q,J]=miroir(P,I),m={mn:[-oe.mx[0],oe.mn[1],oe.mn[2]],mx:[-oe.mn[0],oe.mx[1],oe.mx[2]]};ajouter(H,k,caler(m,bt.oeil_g)(Q),J,null,nomme(n.replace(/_R$/,'_L')));continue}if(c)ajouter(H,k,c(P),I,null,juste(k,n))}
{// moelle : dans le canal, juste derrière les disques entre vertèbres
 const t=H['cerveau/tronc'].p,bb=grandir(boite(),t);let c=[0,0,0],m=0;for(let i=0;i<t.length;i+=3)if(t[i+1]<bb.mn[1]+.006){c=c.map((v,j)=>v+t[i+j]);m++}const bas=c.map(v=>v/m);
 const d=pts.disques.sort((x,y)=>y[1]-x[1]).filter(q=>q[1]<bas[1]-.03).map((q,i)=>[0,q[1],q[2]-(i<6?.019:i<17?.024:.029)]).slice(0,19);ajouter(H,'moelle/moelle',...tube([[bas[0],bas[1]+.006,bas[2]],...d],[.0075,.0065,.006,.006,.0055,.0052,.0055,.006,.0045,.002],200,22),null,{fr:'Moelle épinière',en:''})}
const part=(k,n)=>{const o=k.split('/')[0];return({'peau/peau':95e3,'digestif/colon':45e3,'digestif/ileon':34e3,'digestif/jejunum':34e3,'os/disques':12e3,'os/cotes':48e3,'moelle/moelle':24e3,'reins/ureteres':9e3,'cerveau/blanche':.75,'poumons/bronches':.2,'poumons/trachee':.35,'poumons/anneaux':.3,'digestif/pancreas':.4,'digestif/gencives':.16,'vaisseaux/arteres':95e3,'vaisseaux/veines':95e3,'vaisseaux/porte':14e3})[k]??({cerveau:.4,coeur:.42,vaisseaux:.4,coronaires:.45,reins:.42,poumons:.9,foie:.8,digestif:.7,yeux:.1,reproduction:.6,os:.45,moelle:.6,rate:.8,muscles:.17,seins:.12,oreilles:.3})[o]??.6};
// — nez et thyroïde —
const THY={fr:'Thyroïde',en:''},voie=G=>['poumons/larynx','poumons/trachee','poumons/anneaux'].map(k=>G[k].p),obst=G=>['vaisseaux/arteres','vaisseaux/veines','digestif/oesophage'].map(k=>G[k].p),NEZ=['nez/cartilages','nez/cornets'];
// place le nez : milieu, hauteur du bout et avancée en mètres, puis étirement
const nez=(P,de,vers,e)=>P.map((x,i)=>vers[i%3]+(x-de[i%3])*e[i%3]),BOUT=[-.0005,.7495,.115],NEZH=Object.fromEntries(NEZ.map(k=>[k,{...H[k],p:[...H[k].p]}]));
H['nez/cartilages'].p=nez(NEZH['nez/cartilages'].p,BOUT,[-.0005,.7505,.1088],[.92,.95,.95]);
if(!LOT||LOT=='homme')ajouter(H,'thyroide/glande',...thyroide({voie:voie(H),obstacles:obst(H),yLobes:.631,yIsthme:.621}),null,THY);
const gencives=G=>{for(const haut of[true,false])ajouter(G,'digestif/gencives',...gencive(G['os/dents'],G[haut?'os/crane':'os/machoire'],haut),null,{fr:'Gencive du '+(haut?'haut':'bas'),en:''})};
if(!LOT||LOT=='homme')gencives(H);
// oreilles : le pavillon de l'homme est une pièce à part de BodyParts3D, percée à l'entrée du conduit
if(!LOT||LOT=='homme'){const{P,I}=obj(B+'obj/FJ2811.obj'),Q=vers(P);for(const s of[-1,1]){const J=[];for(let i=0;i<I.length;i+=3)if(Q[3*I[i]]*s>0)J.push(I[i],I[i+1],I[i+2]);ajouter(H,'oreilles/pavillon',Q,J,null,{fr:'Pavillon, côté '+(s<0?'droit':'gauche'),en:'external ear'})}
 // la peau de l'homme n'a pas d'oreilles : elle les reçoit aussi
 ajouter(H,'peau/peau',Q,I,null,H['peau/peau'].noms[0]);
 oreille(ajouter,H,{entree:[.0705,.767,-.0165]})}
faire('homme',H,part);faire('muscles',MU,(k,n)=>Math.min(1,Math.max(.12,4500/n)));if(LOT&&!/femme$|musclesf/.test(LOT))process.exit();

// — FEMME : HuBMAP ; estomac de BodyParts3D ajusté, œsophage et vaisseaux des membres modelés —
const F=corps(),MF=corps(),DY=-.115,DZ=.055,depl=P=>P.map((x,i)=>i%3==1?x+DY:i%3==2?x+DZ:x);
const garde=[];await glb(ici('../corps/glb-femme'),()=>true,(f,n,P,I)=>{const k=hubmap(f,n);if(!k)return;P=depl(P);if(k=='os/jambes'||/^articular_cart/.test(n))return garde.push([n,P]);if(/^meniscus/.test(n))return garde.push([n,P,I]);ajouter(F,k,P,I,null,juste(k,n));if(k.startsWith('yeux/')){/* le visage est centré sur x = -6,5 mm, pas sur 0 */const[Q,J]=miroir(P,I);ajouter(F,k,Q.map((x,i)=>i%3?x:x-.013),J,null,nomme(n.replace(/_R$/,'_L')))}});
{// jambes de Denver ; les ménisques de HuBMAP sont ajustés au plateau du nouveau tibia
 const haut=P=>{const y=grandir(boite(),P).mx[1]-.03,b=boite();for(let i=0;i<P.length;i+=3)if(P[i+1]>y)grandir(b,[P[i],P[i+1],P[i+2]]);return b},T={};
 for(const{k,P,I,en}of denver()){const Q=depl(P);if(k.startsWith('muscles/'))ajouter(MF,k,Q,I,tendons(Q,en),nomme(en));else ajouter(F,k,Q,I,null,nomme(en));if(/ tibia$/.test(en)&&!/cartilage/.test(en))T[en[0]]=Q}
 for(const[n,P,I]of garde)if(I){const c=n.slice(-1);ajouter(F,'os/cartilage',caler(haut(garde.find(g=>g[0]=='tibia_'+c)[1]),haut(T[c]))(P),I,null,nomme(n))}}
{const u=(G,l)=>{const b=boite();for(const k of l)grandir(b,G[k].p);return b},L=['foie/foie','rate/rate','digestif/pancreas'];const e=caler(u(H,L),u(F,L))(H['digestif/estomac'].p);ajouter(F,'digestif/estomac',e,H['digestif/estomac'].i,null,nomme('Stomach'));
 const E=grandir(boite(),e),la=grandir(boite(),F['poumons/larynx'].p),tr=grandir(boite(),F['poumons/trachee'].p),x0=(la.mn[0]+la.mx[0])/2;let hx=0,hz=0,m=0;for(let i=0;i<e.length;i+=3)if(e[i+1]>E.mx[1]-.05&&e[i]<E.mn[0]+(E.mx[0]-E.mn[0])*.62){hx+=e[i];hz+=e[i+2];m++}
 ajouter(F,'digestif/oesophage',...tube([[x0,la.mn[1]+.004,la.mn[2]+.004],[x0+.002,(la.mn[1]+tr.mn[1])/2,tr.mn[2]+.003],[x0+.004,tr.mn[1]-.02,tr.mn[2]],[x0+.009,E.mx[1]+.035,tr.mn[2]+.001],[hx/m,E.mx[1]-.034,hz/m]],[.007,.0065,.007,.0075,.009],100,20),null,{fr:'Œsophage',en:''});
 for(const k of NEZ)F[k]={...NEZH[k],p:nez(NEZH[k].p,BOUT,[-.0065,.6095,.1165],[1,1.15,k=='nez/cartilages'?.88:1]),q:[...NEZH[k].q]};
 if(!LOT||LOT=='femme')ajouter(F,'thyroide/glande',...thyroide({voie:voie(F),obstacles:obst(F),yLobes:.479,yIsthme:.469,taille:.94}),null,THY);
 // membres : au centre des os des jambes et des bras
 const tr2=(P,a,c,ok)=>{const b=boite();for(let i=0;i<P.length;i+=3)if(Math.abs(P[i+a]-c)<.008&&ok(P,i))grandir(b,[P[i],P[i+1],P[i+2]]);return[0,1,2].map(j=>(b.mn[j]+b.mx[j])/2)};const J=[...F['os/femur'].p,...F['os/tibia'].p],Q=F['peau/peau'].p,bj=grandir(boite(),J),bp=grandir(boite(),Q);
 for(const s of[1,-1]){const ja=[[s*.045,bj.mx[1]+.02,.0]],br=[[s*.07,.40,-.015],[s*.12,.395,-.03]];for(let i=1;i<9;i++){const y=bj.mx[1]-(bj.mx[1]-bj.mn[1])*i/8.4,c=tr2(J,1,y,(P,k)=>P[k]*s>0);ja.push([c[0]-s*.014,y,c[2]-(i>3?.022:-.012)])}
  for(let i=0;i<8;i++){const x=.225+(bp.mx[0]*.93-.225)*i/7,c=tr2(Q,0,s*x,(P,k)=>P[k+1]>-.12);if(c.every(v=>Math.abs(v)<2))br.push([s*x,c[1],c[2]])}console.log('femme',s,'bras',br.map(q=>q.map(v=>v.toFixed(2)).join()).join(' | '));
  // les vaisseaux du bras passent à côté des os, vers l'intérieur et l'avant
  for(let i=2;i<br.length;i++){const e=i>br.length-4?.5:1;br[i]=[br[i][0]-s*.0125*e,br[i][1]-.007*e,br[i][2]+.012*e]}
  const d=(l,x,z)=>l.map(q=>[q[0]+s*x,q[1],q[2]+z]);ajouter(F,'vaisseaux/membres_a',...tube(d(ja,0,.004),[.005,.0045,.004,.003,.002],110,10),null,{fr:'Artère de la jambe, côté '+(s>0?'gauche':'droit'),en:''});ajouter(F,'vaisseaux/membres_v',...tube(d(ja,.011,-.005),[.0055,.005,.0045,.0034,.0022],110,10),null,{fr:'Veine de la jambe, côté '+(s>0?'gauche':'droit'),en:''});ajouter(F,'vaisseaux/membres_a',...tube(d(br,0,.004),[.0044,.004,.0032,.002],90,10),null,{fr:'Artère du bras, côté '+(s>0?'gauche':'droit'),en:''});ajouter(F,'vaisseaux/membres_v',...tube(d(br,.004,-.006),[.0048,.0043,.0034,.002],90,10),null,{fr:'Veine du bras, côté '+(s>0?'gauche':'droit'),en:''})}}
const JAMBES={'os/femur':18e3,'os/tibia':16e3,'os/pied':26e3,'os/rotule':3e3,'os/cartilage':16e3,'os/ligaments':6e3};
if(!LOT||/femme|musclesf/.test(LOT))F['peau/peau']=affiner(F['peau/peau'],[...Object.entries(F).filter(e=>e[0]!='peau/peau'),...Object.entries(MF)].map(e=>e[1].p));
// os du tronc, de la tête et des bras, et petites pièces : après la silhouette, pour ne pas la changer
if(!LOT||/femme|musclesf/.test(LOT)){const t=tronc(H,F),os=[t.os,tete(H,F),bras(H,F,t.cage),petites(H,F)];
 // muscles du haut du corps : ils suivent ces os
 if(LOT!='femme')Object.assign(MF,musclesHaut(MU,H,F,os));
 for(const G of os)for(const k in G)for(const m of G[k])ajouter(F,k,m.P,m.I,null,m.nom)}
faire('musclesf',MF,(k,n)=>Math.min(1,Math.max(.12,4500/n)));
if(!LOT||LOT=='femme'){gencives(F);pavillon(ajouter,F,{x0:-.0065,c:[.631,-.006],r:[.031,.0205],incl:.12});oreille(ajouter,F,{entree:[.0665,.621,.003],x0:-.0065})}
faire('femme',F,(k,n)=>JAMBES[k]||(/^vaisseaux\/(arteres|veines|porte)$/.test(k)?.42:part(k,n)));
if(inconnus.size)console.log('noms à traduire :',[...inconnus]);
