import {creer,souplesse} from './scene.js';import EFF from './effets.json';import {D} from './medicaments.js';import INDEX from '../med/index.json';import MARQUES from '../marques/index.json';import R from '#resume';import MAUX from '#maux';import FREQ from '#frequents';
import {PRECIS,F,Z,AUTRE,P,ORGANE,OUVRABLE} from './donnees.js';import {ORG,MAL,FAMILLES,AIDE,DIT,SERT,liees} from './textes.js';
const $=i=>document.getElementById(i),h=(t,p={},...k)=>{const e=document.createElement(t);for(const x in p)x=='on'?e.addEventListener('click',p[x]):x=='style'||!(x in e)?e.setAttribute(x,p[x]):e[x]=p[x];e.append(...k.flat().filter(x=>x!=null&&x!==''));return e};
const pl=(n,s,p)=>n+' '+(n>1?p:s),BLEU='#1d63c4',calme=matchMedia('(prefers-reduced-motion: reduce)').matches,etroit=()=>innerWidth<900;
const simple=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/œ/g,'oe').replace(/æ/g,'ae').replace(/[^a-z0-9]+/g,' ').trim(),mots=t=>simple(t).split(' ').filter(Boolean);
const PAGES={accueil:'Corpedia',medicaments:'Médicaments',corps:'Le corps',maladies:'Maladies',guide:'Guide',apropos:'Qui sommes-nous'};
// « signaler une erreur » : on garde la page d'où l'on vient, pour préparer le message
let depuis=null;const signaler=()=>h('p',{className:'petit doux',style:'margin-top:10px'},h('a',{href:'#apropos/signaler'},'Signaler une erreur sur cette page'));
function aPropos(){const u=depuis?location.href.split(/[?#]/)[0]+'#'+depuis.h:'';$('sdepuis').textContent=depuis?'Page concernée : '+depuis.t+'.':'';const titre='Erreur'+(depuis?' : '+depuis.t:''),corps=(depuis?'Page : '+depuis.t+'\n'+u+'\n\n':'')+'Ce qui est écrit :\n\nCe qui serait juste, et la source si vous l’avez :\n\n',lien=o=>Object.entries(o).map(([k,v])=>k+'='+encodeURIComponent(v)).join('&');$('smail').href='mailto:wahab.dossou@epitech.eu?'+lien({subject:'Corpedia – '+titre,body:corps.replace(/\n/g,'\r\n')});$('sgit').href='https://github.com/Abd2k27/Corpedia/issues/new?'+lien({title:titre,body:corps+'(Ce message sera public : n’écrivez rien sur votre santé.)'})}
// état : la page, puis ce que chaque page montre. piece : {k, pid (null = tout le groupe), ctx (true = dans le corps)}
let S=null,page='accueil',etape=0,med='63458349',question='effets',zone=null,niveau=2,sexe='homme',organe='coeur',couche='organes',piece=null,mal='tension',plein=false,pts=[];
const zn=k=>({...Z[k],...(sexe=='femme'?Z[k].femme:null)});
const precis=(k,l)=>{const p=PRECIS[k],g=p&&(l||[]).filter(e=>p[1].test(e[2]+' '+e[3]));return g?.length?[p[0],g]:null};
// « Asthme et BPCO » → « asthme et BPCO » : seule la première lettre baisse, pas les sigles
const bas=t=>/^\p{Lu}\p{Lu}/u.test(t)?t:t[0].toLowerCase()+t.slice(1);
const nomGroupe=q=>P[q.k]||P[q.p]||q.p,nomPiece=q=>q.nom||nomGroupe(q);

// --- fiches : la liste est connue tout de suite, le contenu arrive au choix ---
for(const x of INDEX)D[x.cis]={...x,auto:1};
// une marque, ses boîtes : chacune garde les informations de son propre document
for(const m of MARQUES)for(const p of m.p)D[p.cis]={n:m.n,d:p.f+' '+p.dose,s:m.s,pour:p.pour||m.pour,auto:1,marque:m,boite:p};
// les huit fiches écrites à la main sont des boîtes comme les autres : #medicaments/amlor mène à la même page que son numéro
const ALIAS={};for(const k in EFF){const c=EFF[k].cis,{marque,boite}=D[c];ALIAS[k]=c;D[c]={...D[k],marque,boite}}
for(const k in ALIAS)EFF[ALIAS[k]]=EFF[k];
const charger=async k=>{if(EFF[k])return;const r=await fetch((D[k].marque?'marques/':'med/')+k+'.json');if(!r.ok)throw Error(r.status);const f=await r.json(),z={};for(const o of f.zones)z[o]=null;Object.assign(D[k],{actif:f.actif,ex:f.ex,note:f.note.flatMap(x=>[x,'']),corps:f.corps,sans:f.sans,usages:f.usages,soin:{z}});EFF[k]=f};
const ailleurs=e=>AUTRE[sexe].test(e[2]);
// on ouvre sur « Les plus courants », sauf si le document donne si peu de fréquences que cette liste tromperait
const courants=()=>{const l=EFF[med].effets.filter(e=>!ailleurs(e)),n=l.filter(e=>e[1]<=2).length;return n&&l.filter(e=>e[1]==5).length<=2*n};
const parZone=(max=niveau)=>{const m={};for(const e of EFF[med].effets)if(e[1]<=max&&!ailleurs(e))(m[e[0]]??=[]).push(e);return m};
const haut=l=>Math.min(...l.map(e=>e[1]));
// rien ne s'allume sur le corps que le médicament ne concerne pas
const soin=()=>D[med].corps&&D[med].corps!=sexe?{}:D[med].soin.z;

// --- la scène suit la page ---
const organesDe=k=>[...(zn(k).o||[]),...(question=='effets'?[precis(k,parZone()[k])?.[0]]:[]).filter(Boolean)];
const entier=()=>page=='medicaments'&&!(zone&&Z[zone].a)||page=='maladies'||page=='corps'&&!organe&&!piece;
const detail=()=>page=='corps'?!!(organe||piece||couche=='muscles'||couche=='os'):page=='medicaments'&&!!zone;
function cadrer(){if(!S)return;const s=$('scene'),W=s.clientWidth,H=s.clientHeight;let dx=0,dy=0;if(!etroit()){if(page=='accueil')dx=[0,-W*.13,W*.13,-W*.13][etape];else dx=page=='guide'?0:Math.min(40,W*.03);if(etape||page!='accueil')dy=-H*.045}else if(page=='accueil')dy=etape?H*.14:-H*.03;S.taille(W,H,dx,dy)}
function scene(){pts=[];$('points').replaceChildren();if(!S)return;
 if(page=='corps'&&piece)return S.etat({organes:{},reperes:{},fond:.9,solo:piece.ctx?'ctx':'seul'});
 const e={organes:{},reperes:{},fond:.55,couche:'organes'},vx=o=>/vaiss|coron/.test(o);
 const effets=m=>{const t={};for(const k in m){const q=haut(m[k]),z=zn(k);for(const o of z.o||[])t[o]=Math.min(t[o]??9,q);const px=precis(k,m[k]);if(px)t[px[0]]=Math.min(t[px[0]]??9,haut(px[1]));if(z.rep)e.reperes[z.rep]=F[q].c;if(z.peau)e.peau={c:F[q].c,f:.28};if(z.a)pts.push([k,F[q].c])}for(const o in t)e.organes[o]={c:F[t[o]].c,f:vx(o)?.6:.85};const ch=Object.values(m).flat().find(x=>/chevilles/i.test(x[3]));if(ch)e.reperes.chevilles=F[ch[1]].c};
 const montre=(z,l,c,f)=>{e.foyer=l;e.organes={};for(const o of l)e.organes[o]={c:c||BLEU,f:c?(/yeux|muscles|os|thorax|crane/.test(o)?.05:f):0};if(l.includes('yeux'))e.cache=['cerveau','moelle']};
 if(page=='accueil'){if(!etape)e.fond=0;if(etape==1)effets(parZone(1));if(etape==2)montre(null,['coeur']);if(etape==3)e.organes.poumons={c:BLEU,f:.7}}
 if(page=='medicaments'){if(question=='effets')effets(parZone());else if(question=='soin')for(const k in soin()){const z=zn(k);for(const o of z.o||[])e.organes[o]={c:BLEU,f:.65,flux:vx(o)?1:0};if(z.rep)e.reperes[z.rep]=BLEU;if(z.a)pts.push([k,BLEU])}else e.fond=0;
  if(zone&&Z[zone].a){const z=zn(zone),l=parZone(5)[zone],c=question=='soin'?BLEU:F[haut(parZone()[zone]||l||[[0,5]])].c;pts=[];montre(z,organesDe(zone),c,.2);e.foyerId=z.rep||(zone=='muscles'?'chevilles':null);e.peau=null;if(z.peau){e.peauSeule=1;e.peau={c,f:.5}}}}
 if(page=='corps'){if(organe)montre(null,ORG[organe].o||zn(ORG[organe].z).o);else{e.fond=0;e.couche=couche}}
 if(page=='maladies')for(const o of MAL[mal].o){if(o=='peau'){e.fond=.93;e.peauE=.24;e.peau={c:BLEU,f:.8}}else e.organes[o]={c:BLEU,f:.7,flux:vx(o)?1:0,p:MAL[mal].p}}
 S.etat(e);S.ouvrir(page=='accueil'&&etape==2?.55:0);points()}
function camera(ms){$('pied').hidden=!entier()||page=='maladies'&&!!MAL[mal].vue||page=='corps'&&/muscles|os/.test(couche);$('loupe').querySelector('[data-z="0"]').className=$('pied').hidden?'':'large';$('pied').textContent=plein?'Voir de près':'Corps entier';if(!S)return;
 const vm=page=='maladies'&&MAL[mal].vue,z=page=='medicaments'?zone&&Z[zone].a&&zn(zone):page=='corps'&&organe?zn(ORG[organe].z):null;
 if(page=='corps'&&piece)S.viserSolo(piece.ctx,ms);else if(page=='accueil'&&etape==2)S.viser(['coeur'],{m:2.3,az:.35});
 else if(z)S.viser(z.v||page=='corps'&&ORG[organe].o||(zone?organesDe(zone):z.o)||[],{boite:z.boite,m:(page=='corps'&&ORG[organe].m||z.m||1.5)*1.13,az:z.az});
 else if(Array.isArray(vm))S.viser([vm[0]],{boite:vm[0] instanceof RegExp?vm[0]:null,m:vm[1],az:.2});else S.vue(page!='accueil'&&plein||vm=='pied'||page=='corps'&&/muscles|os/.test(couche)?'pied':'buste',ms??1500)}
function points(){const b=$('points');pts=pts.map(([k,c])=>{const p=S.ancre(zn(k).a);if(!p)return null;const e=h('button',{type:'button',style:'--c:'+c,'data-k':k,on:()=>{if(page=='accueil'){question='effets';zone=k;aller('medicaments')}else choisirZone(k)}},h('i'),h('span',{},Z[k].n));b.append(e);return{p,e}}).filter(Boolean)}
function placer(){for(const{p,e}of pts){if(!e)continue;const[x,y]=S.ecran(p);e.style.transform=`translate(${x}px,${y}px)`}}
const vu=k=>{for(const e of $('points').children)e.classList.toggle('vu',e.dataset.k==k)};
// corps de la femme et muscles : les fichiers arrivent à la demande
let attente=0;const lotMuscles=(c=sexe)=>c=='femme'?'musclesf':'muscles',dire=t=>{$('info').textContent=t;$('info').hidden=!t};
async function avec(lots,suite){const n=++attente;let fini=false;try{if(S)for(const l of lots.filter(Boolean)){setTimeout(()=>{if(!fini&&n==attente)dire(l=='femme'?'Le corps de la femme se prépare':'Les muscles se préparent')},250);await S.plus(l)}fini=true;if(n==attente){dire('');suite()}}catch(e){fini=true;console.error(e);if(n==attente)dire('Le chargement a échoué. Vérifiez la connexion, puis réessayez.')}}
const changerSexe=k=>avec([k=='femme'&&'femme',(couche=='muscles'&&page=='corps'||zone=='muscles')&&lotMuscles(k)],()=>{lacher();sexe=k;S?.choisir(k);rendre()});

// --- briques ---
const groupe=(id,l,val,f)=>{const e=typeof id=='string'?$(id):id;e.replaceChildren(...l.map(([k,t,s])=>{const b=h('button',{type:'button',on:()=>{f(k);if(!b.isConnected)[...document.querySelectorAll('[data-c]')].find(x=>x.dataset.c==b.dataset.c&&x.offsetParent)?.focus({preventScroll:true})},'data-c':t},t,s?h('small',{},s):null);b.setAttribute('aria-pressed',k===val);return b}));return e};
const rang=(nom,l,val,f)=>groupe(h('div',{className:'rang',role:'group','aria-label':nom}),l,val,f);
const retour=(t,f)=>h('button',{type:'button',className:'retour',on:f},'← '+t);
const ligne=(c,t,s,on)=>h('button',{type:'button',style:'--c:'+c,on},c?h('i'):null,h('span',{},h('b',{},t),s?h('small',{},s):null));
const curseur=(t,f)=>{const i=h('input',{type:'range',min:0,max:100,value:0});i.oninput=()=>f(i.value/100);return h('label',{className:'ouvrir'},t,i)};
const niv=(t,...k)=>h('div',{className:'niv'},h('h3',{},t),...k);
const cent=f=>h('div',{className:'cent',style:'--c:'+f.c,role:'img','aria-label':f.t},Array.from({length:100},(_,i)=>h('i',{className:i<f.a?'o':i<f.b?'p':''})));
// un point par personne : 100, 1 000 ou 10 000
function nuage(f){const c=document.createElement('canvas'),n=f.sur,co=n==100?25:n==1000?50:125,W=520,p=W/co,H=Math.ceil(p*n/co),k=2;c.width=W*k;c.height=H*k;c.className='pts';c.setAttribute('role','img');c.setAttribute('aria-label',f.t);const x=c.getContext('2d');x.scale(k,k);for(let j=0;j<n;j++){const q=j<f.a?2:j<f.b?1:0;x.fillStyle=q?f.c:'#cfdbe8';x.globalAlpha=q==1&&f.a?.5:1;x.beginPath();x.arc((j%co+.5)*p,((j/co|0)+.5)*p,p*.36*(q&&n==10000?1.8:1),0,7);x.fill()}return c}
const versMed=(k,q)=>{question=q;zone=null;aller('medicaments/'+k)};

// --- page Médicaments ---
function choisirZone(k){const suite=()=>{zone=k;rendre();const c=$('cm');c.scrollTop=0;if(etroit())scrollTo({top:0,behavior:calme?'auto':'smooth'});(c.querySelector('.retour')||c).focus({preventScroll:true})};k=='muscles'&&S&&!S.a('muscles')?avec([lotMuscles()],suite):suite()}
const officiel=()=>EFF[med].src||`https://base-donnees-publique.medicaments.gouv.fr/medicament/${EFF[med].cis}/extrait`;
const source=()=>{const m=D[med],f=EFF[med];return h('p',{className:'petit doux source'},(m.auto?(f.main?'Effets relevés à la main dans le document officiel ':'Fiche lue automatiquement dans le document officiel '):'Fiche écrite à la main d’après le document officiel ')+(f.src?'de l’Agence européenne des médicaments (EMA)':'de l’ANSM')+(f.main?', pas encore relus':', pas encore relue')+' par un pharmacien. '+(question=='effets'&&m.sans?'Les explications et les tableaux d’études n’y sont pas repris. ':''),h('a',{href:officiel(),target:'_blank',rel:'noopener'},'Lire le document complet'))};
const garde=()=>h('p',{className:'garde'},'Un effet possible n’est pas un effet certain. N’arrêtez jamais un traitement sans l’avis d’un médecin ou d’un pharmacien.');
const autresPhrases=l=>l.length?h('details',{},h('summary',{},'Autres phrases du document'),l.map(x=>h('p',{className:'petit'},x[1]))):null;
// regarder l'organe de la zone : l'ouvrir ici, ou aller le voir sur la page « Le corps »
function regarder(){const o=zn(zone).o;if(!S||!o)return null;const g=Object.keys(ORG).find(k=>[ORG[k].z,...(ORG[k].zs||[])].includes(zone));return h('div',{className:'niv'},o.some(x=>OUVRABLE.includes(x))?curseur('Regarder à l’intérieur',S.ouvrir):null,g?h('button',{type:'button',className:'retour',style:'margin:0',on:()=>aller('corps/'+g)},'Explorer cet organe →'):null)}
// le choix de la boîte : la forme, puis la dose. Les organes suivent, car chaque boîte a son document
function boites(m){const e=$('boite'),s=e.querySelector('select');e.hidden=!m.marque;if(!m.marque)return;
 s.replaceChildren(...m.marque.p.map(p=>h('option',{value:p.cis},p.f+(p.dose&&', '+p.dose.replace(/ /g,'\u00a0')))));s.value=med;s.onchange=()=>aller('medicaments/'+s.value)}
const autresMarques=m=>{const l=m.marque&&MARQUES.filter(x=>x.atc==m.marque.atc&&x!=m.marque&&(!x.g||x.s==m.marque.s));return l?.length?h('details',{},h('summary',{},pl(l.length,'autre marque','autres marques')+' avec la même substance'),h('p',{className:'petit doux'},'Chaque laboratoire écrit son propre document. Une liste plus longue ne veut pas dire un médicament plus dangereux.'),h('div',{className:'liste'},l.map(x=>ligne('',x.n,x.labo,()=>{zone=null;aller('medicaments/'+x.p[0].cis)})))):null};
const lienDoc=t=>h('p',{style:'margin-top:16px'},h('a',{className:'btn',style:'padding:5px 22px',href:officiel(),target:'_blank',rel:'noopener'},t));
// un document que l'on ne sait pas ranger par organe : ses mots à lui, sinon un lien. Jamais les effets d'une autre marque
const sansLecture=()=>{const{nu,dit,aucun}=EFF[med],[t,p]=nu?['Document introuvable','Nous n’avons pas trouvé le document détaillé de ce médicament dans la base officielle. Plutôt que d’afficher les effets d’une autre marque, nous vous renvoyons vers sa page officielle.']:aucun?['Aucun effet cité','Le document officiel ne cite aucun effet indésirable pour ce médicament. Cela ne prouve pas qu’il n’en a jamais.']:dit?['Ce que dit le document','Nous n’avons pas pu ranger ces effets par organe de façon sûre. Voici le texte officiel, mot pour mot.']:['Lecture impossible pour l’instant','Le document officiel de ce médicament n’a pas pu être lu de façon sûre. Plutôt que d’afficher les effets d’une autre marque, nous vous renvoyons vers le document.'];
 return[h('h2',{},t),h('p',{className:dit?'doux':''},p),dit?h('div',{className:'cite'},dit.map(x=>h('p',{},x))):null,lienDoc(nu?'Voir sa page officielle':'Lire le document officiel')].filter(Boolean)};
function medicament(){const m=D[med],c=$('cm'),autre=m.corps&&m.corps!=sexe;$('p-medicaments').classList.toggle('pres',!!zone);$('nom').textContent=m.n;$('dose').textContent=m.marque?`${m.s} · laboratoire ${m.marque.labo}`:m.d+' · '+m.s;boites(m);
 groupe('questions',[['soin','À quoi il sert ?','En bleu, les zones du corps visées.'],['effets','Que peut-il provoquer ?','Touchez un point pour voir les effets.'],['compo','Que contient-il ?','La substance qui soigne, et le reste.']],question,k=>{question=k;zone=null;rendre();$('cm').scrollTop=0});
 const fin=[source(),signaler(),autresMarques(m)].filter(Boolean);
 if(EFF[med].vide&&question!='soin')return c.replaceChildren(...[...sansLecture(),autresMarques(m)].filter(Boolean));
 if(question=='soin')return c.replaceChildren(...quoiSoigne(m,autre),...fin);
 if(question=='compo')return c.replaceChildren(...composition(m),...fin);
 const tout=parZone(5),z=parZone(),f=rang('Quels effets afficher',[[2,'Les plus courants'],[5,'Tous']],niveau,k=>{niveau=k;rendre()});
 if(zone){const l=z[zone]||[],reste=(tout[zone]||[]).length-l.length,autres=EFF[med].effets.filter(e=>e[0]==zone&&ailleurs(e)).length;
  c.replaceChildren(retour('Tout le corps',()=>choisirZone(null)),h('h2',{},Z[zone].n),f,...[l.length?null:h('p',{className:'doux'},'Aucun effet courant dans cette zone.'),
   ...F.map((q,i)=>{const g=l.filter(e=>e[1]==i);return g.length?h('div',{className:'niv',style:'--c:'+q.c},h('h3',{},h('i'),q.n),h('p',{className:'petit doux'},q.t[0].toUpperCase()+q.t.slice(1)),q.sur==100?cent(q):null,h('ul',{},g.map(e=>h('li',{},h('b',{},e[2]),simple(e[2])!=simple(e[3])?h('small',{},e[3]):null,e[4]?h('small',{},'Le document indique, selon les cas : '+e[4].map(i=>F[i].n.toLowerCase()).join(', ').replace(/, ([^,]*)$/,' ou $1')+'.'):null)))):null}),
   reste>0?h('p',{className:'petit doux',style:'margin-top:16px'},pl(reste,'autre effet, plus rare ou sans chiffre, n’est pas affiché','autres effets, plus rares ou sans chiffre, ne sont pas affichés')+'. Certains peuvent être graves : touchez « Tous ».'):null,
   autres?h('p',{className:'petit doux',style:'margin-top:12px'},pl(autres,'autre effet ne concerne','autres effets ne concernent')+` que les ${sexe=='femme'?'hommes':'femmes'}.`):null,
   zone=='muscles'?h('p',{className:'petit doux',style:'margin-top:12px'},'Les muscles sont ouverts d’un côté pour laisser voir les os.'+(sexe=='femme'?'':'')):null,
   autresPhrases(EFF[med].cote.filter(x=>x[0]==zone)),regarder(),garde(),source(),signaler()].filter(Boolean));return}
 const ks=Object.keys(z).sort((a,b)=>haut(z[a])-haut(z[b])||z[b].length-z[a].length),n=ks.reduce((s,k)=>s+z[k].length,0),t=Object.values(tout).flat().length,inconnu=t&&Object.values(tout).flat().every(e=>e[1]==5),L=l=>h('div',{className:'liste'},l.map(k=>{const b=ligne(F[haut(z[k])].c,Z[k].n,pl(z[k].length,'effet','effets')+' · '+F[haut(z[k])].n.toLowerCase(),()=>choisirZone(k));b.onmouseenter=b.onfocus=()=>vu(k);b.onmouseleave=b.onblur=()=>vu(null);return b}));
 c.replaceChildren(...[h('h2',{},n?pl(n,'effet possible','effets possibles'):'Aucun effet courant'),h('p',{className:'doux'},niveau<5&&t>n?`Et ${pl(t-n,'autre, plus rare ou sans chiffre','autres, plus rares ou sans chiffre')}. Certains peuvent être graves.`:inconnu?'Le document ne dit pas s’ils sont fréquents ou rares.':!courants()&&t>3?'Pour beaucoup d’entre eux, le document ne dit pas s’ils sont fréquents ou rares.':'Du plus courant au plus rare.'),f,L(ks),m.auto?autresPhrases(EFF[med].cote.filter(x=>!x[0]||!tout[x[0]])):null,garde(),...fin].filter(Boolean))}
function quoiSoigne(m,autre){const z=m.soin.z,puces=l=>h('ul',{className:'puces'},l.map(x=>h('li',{},x))),d=zone&&z[zone];
 if(zone)return[retour('Tout le corps',()=>choisirZone(null)),h('h2',{},Z[zone].n),...(d?[h('p',{style:'font-weight:500'},d[0]+'.'),h('p',{},d[1]),niv('Utilisé pour',puces(d[2]))]:[niv('Selon le document officiel',puces(m.usages))]),regarder()].filter(Boolean);
 const ks=Object.keys(soin());
 return[h('h2',{},m.pour),m.soin.phrase?h('p',{},m.soin.phrase):null,autre?h('p',{className:'doux'},`Ce médicament concerne le corps ${m.corps=='homme'?'de l’homme':'de la femme'}.`):!ks.some(k=>Z[k].a)?h('p',{className:'doux'},'Rien ne s’allume : cet usage ne vise pas un seul organe.'):null,h('div',{className:'liste'},ks.map(k=>ligne(BLEU,Z[k].n,z[k]?.[0],()=>choisirZone(k)))),niv(m.auto?'Selon le document officiel':'Utilisé pour',puces(m.usages||[...new Set([...Object.values(z).flatMap(x=>x[2]),...(m.soin.autres||[])])]))].filter(Boolean)}
function composition(m){const n=m.note||[],a=m.actif;return[h('h2',{},'Ce qui soigne'),...(Array.isArray(a[0])?a:[a]).flatMap(([nom,dose])=>[h('p',{},h('b',{style:'font-weight:500'},nom)),h('p',{className:'doux'},dose)]),niv('Le reste',!m.ex.length?null:h('p',{className:'petit doux'},'Ces ingrédients donnent la forme, la tenue ou le goût.'+(n.length?' En jaune : ceux à signaler si vous y êtes sensible.':''))),m.ex.length?null:h('p',{},EFF[med].pur?'Rien d’autre : le document officiel ne cite aucun ingrédient ajouté.':'La liste des ingrédients n’a pas pu être lue. Elle figure dans le document officiel, à la rubrique 6.1.'),...m.ex.map(([t,l])=>h('div',{style:'margin-top:14px'},m.ex.length>1||t?h('p',{className:'petit doux'},t):null,h('ul',{className:'puces'},l.map(x=>{const i=n.indexOf(x);return h('li',{},i>=0?h('mark',{},x):x,i>=0&&n[i+1]?h('small',{className:'doux'},' '+n[i+1]):null)})))),EFF[med].horsex?null:h('p',{style:'margin-top:16px'},h('a',{href:'https://abd2k27.github.io/Excipedia/?med='+EFF[med].cis,target:'_blank',rel:'noopener'},'Comparer ses génériques sur Excipedia'))].filter(Boolean)}

// --- page Le corps ---
function lacher(){if(piece){piece=null;S.isoler(null)}}
function montrer(k,pid){piece={k,pid,ctx:piece?.ctx||false};S.isoler(piece);$('bulle').hidden=true;rendre();$('co').scrollTop=0;if(etroit())scrollTo({top:0,behavior:calme?'auto':'smooth'});$('onom').focus({preventScroll:true})}
function fermer(){lacher();rendre();$('onom').focus({preventScroll:true})}
const pieces=l=>{const m=new Map();for(const x of S.catalogue())if(l.includes(x.o))m.set(x.k,[...(m.get(x.k)||[]),x]);return[...m.entries()].sort((a,b)=>nomGroupe(a[1][0]).localeCompare(nomGroupe(b[1][0]),'fr'))};
function chercherPiece(){const i=h('input',{type:'search',placeholder:'Fémur, biceps, valve mitrale…',autocomplete:'off','aria-label':'Chercher une pièce du corps'}),l=h('div',{className:'liste'}),n=h('p',{className:'petit doux',role:'status'},`${S.catalogue().length} pièces à explorer.`);
 i.oninput=()=>{const q=mots(i.value);l.replaceChildren();n.textContent='';if(simple(i.value).length<2)return;const t=S.catalogue().filter(x=>{const m=' '+simple(x.nom+' '+nomGroupe(x)+' '+x.en);return q.every(w=>m.includes(' '+w))}).map(x=>{const n=' '+simple(x.nom);return[n.startsWith(' '+q.join(' '))?0:n.includes(' '+q.join(' '))?1:q.every(w=>n.includes(' '+w))?2:3,x]}).sort((a,b)=>a[0]-b[0]||a[1].nom.length-b[1].nom.length||a[1].nom.localeCompare(b[1].nom,'fr')).map(x=>x[1]);
  l.append(...t.slice(0,8).map(x=>ligne('',x.nom,ORGANE[x.o]+(nomGroupe(x)!=x.nom?' · '+nomGroupe(x):''),()=>montrer(x.k,x.pid))));n.textContent=t.length?t.length>8?`${t.length} pièces trouvées, les 8 plus proches sont affichées.`:pl(t.length,'pièce trouvée','pièces trouvées')+'.':'Aucune pièce de ce nom sur ce corps.'};return[i,n,l]}
const COUCHES={organes:['Organes','Touchez un organe pour vous en approcher.'],muscles:['Muscles','Touchez un muscle pour le voir seul.'],os:['Squelette','Touchez un os pour le voir seul.'],peau:['Peau','Le corps vu de l’extérieur.']};
const ameli=src=>src.map(([t,u],i)=>[i?', ':'',h('a',{href:'https://www.ameli.fr/assure/sante'+(u[0]=='/'?u:'/themes/'+u),target:'_blank',rel:'noopener'},t)]).flat();
const nb=n=>n.toLocaleString('fr-FR'),marquesDe=k=>new Set((MAUX[k]||[]).flatMap(x=>x[1].map(y=>y[0]))).size;
const sesMaladies=l=>{const m=liees(l);return m.length?[h('h2',{},m.length>1?'Maladies liées':'Maladie liée'),h('p',{className:'doux'},'Touchez un nom pour comprendre la maladie et voir ses médicaments.'),h('div',{className:'liste',style:'margin-bottom:28px'},m.map(k=>{const n=marquesDe(k);return ligne(BLEU,MAL[k].c,n?pl(n,'marque','marques').replace(/^\d+/,x=>nb(+x)):'Aucun médicament relié',()=>aller('maladies/'+k))}))]:[]};
function leCorps(){const o=$('outils'),c=$('co');$('osource').hidden=!organe||!!piece;$('osource').replaceChildren(...organe&&!piece?['Résumé écrit à partir des pages de l’Assurance maladie (ameli.fr), pas encore relu par un médecin : ',...ameli(ORG[organe].src),' · ',h('a',{href:'#apropos/signaler'},'Signaler une erreur')]:[]);groupe('organes',[['tout','Tout le corps'],...Object.keys(ORG).map(k=>[k,ORG[k].c||ORG[k].n.replace(/^(Les|Le|La) /,'').replace(/^./,x=>x.toUpperCase())])],organe||'tout',k=>aller('corps/'+k));$('organes').hidden=!!piece;
 if(piece)return unePiece(o,c);
 if(!organe){$('onom').textContent='Tout le corps';$('orole').textContent=COUCHES[couche][1];$('osavoir').textContent=couche=='muscles'?sexe=='femme'?'Au-dessus du bassin, les muscles viennent du modèle d’homme, ajustés à ce corps : ils montrent où se trouve chaque muscle, mais pas sa forme exacte chez une femme. Il en manque quelques-uns, dont le grand dorsal et ceux du visage et des pieds.':'Il manque quelques muscles, dont ceux du visage et les abdominaux du milieu.':couche=='os'&&sexe=='femme'?'Au-dessus du bassin, presque tous les os viennent du modèle d’homme, ajustés à ce corps : ils montrent où se trouve chaque os, mais pas sa forme exacte chez une femme.':'';
  o.replaceChildren(rang('Quelle couche',Object.keys(COUCHES).map(k=>[k,COUCHES[k][0]]),couche,k=>avec([k=='muscles'&&lotMuscles()],()=>{couche=k;rendre()})));
  return c.replaceChildren(...sesMaladies({os:['os'],peau:['peau']}[couche]||[]),h('h2',{},'Chercher une pièce'),...(S?chercherPiece():[h('p',{className:'doux'},'Disponible quand le corps est chargé.')]))}
 const g=ORG[organe],zs=g.zs||[g.z],l=g.o||zn(g.z).o;$('onom').textContent=g.n;$('orole').textContent=g.r;$('osavoir').textContent=g.s+(g.note?' '+g.note:'');
 o.replaceChildren(...S&&l.some(x=>OUVRABLE.includes(x))?[curseur('Regarder à l’intérieur',S.ouvrir)]:[]);
 const n=g.mal?0:new Set(zs.flatMap(z=>FREQ.zones[z]||[])).size,p=S?pieces(l):[];
 c.replaceChildren(...sesMaladies(l),...[...(n?[h('h2',{},'Effets indésirables'),h('p',{className:'doux'},`Sur ${nb(FREQ.total)} substances ou associations, ${nb(n)} peuvent provoquer un effet fréquent dans cette zone, d’après leurs documents officiels.`)]:[]),
  p.length?h('details',{},h('summary',{},'Voir ses parties, une par une'),h('div',{className:'liste',style:'margin-top:0'},p.map(([k,x])=>ligne('',nomGroupe(x[0]),x.length>1?x.length+' pièces':null,()=>montrer(k,x.length>1?null:x[0].pid))))):null].filter(Boolean))}
function unePiece(o,c){const tous=S.catalogue().filter(x=>x.k==piece.k).sort((a,b)=>a.nom.localeCompare(b.nom,'fr',{numeric:true})),x=tous.find(q=>q.pid==piece.pid)||tous[0],seul=piece.pid!=null,g=nomGroupe(x);let t;
 $('onom').textContent=seul?x.nom:g;$('orole').textContent=ORGANE[x.o]+(seul?g!=x.nom?' · '+g:'':' · '+pl(tous.length,'pièce','pièces'));$('osavoir').textContent=souplesse(x.k,x.o)>.2?'Appuyez dessus : elle s’enfonce. C’est un effet visuel.':'';
 o.replaceChildren(...[retour(organe?ORG[organe].n:'Tout le corps',fermer),rang('Comment la voir',[[false,'À part'],[true,'Dans le corps']],piece.ctx,k=>{piece.ctx=k;rendre()}),curseur(seul?'Ouvrir la pièce':'Ouvrir le groupe',S.ouvrir),!seul&&tous.length>1?curseur('Écarter les pièces',v=>{S.ecarter(v);clearTimeout(t);t=setTimeout(()=>piece&&S.viserSolo(piece.ctx,500),180)}):null].filter(Boolean));
 c.replaceChildren(...[h('h2',{},tous.length>1?g:'Cette pièce'),tous.length>1?null:h('p',{className:'doux'},'Elle est en un seul morceau.'),seul&&x.en?h('p',{className:'petit doux'},'Nom dans l’atlas d’origine : ',h('i',{lang:'en'},x.en)):null,tous.length>1?h('div',{className:'liste'},seul?ligne('',`Voir les ${tous.length} pièces ensemble`,null,()=>montrer(piece.k,null)):null,tous.filter(q=>!seul||q.pid!=x.pid).map(q=>{const b=ligne('',q.nom,null,()=>montrer(q.k,q.pid));b.onmouseenter=()=>S.survol(q.k,q.pid);b.onmouseleave=()=>S.survol(null);return b})):null].filter(Boolean))}

// --- pages Maladies et Guide ---
// toutes les marques dont un usage officiel cite la maladie, rangées par substance et par ordre alphabétique : jamais un classement
function traitements(k){const L=MAUX[k]||[],n=L.reduce((a,x)=>a+x[1].length,0),marque=(s,[i,j])=>{const m=MARQUES[i];return ligne(s?BLEU:'',s||m.n,s?m.n:null,()=>versMed(m.p[j].cis,'soin'))};
 if(!n)return niv('Ses médicaments',h('p',{className:'petit doux'},'Aucun n’est encore relié à cette page. Cela ne veut pas dire qu’il n’en existe pas : seul un médecin choisit le traitement.'));
 const liste=()=>h('div',{className:'liste'},L.map(([s,l])=>{if(l.length==1)return marque(s,l[0]);const d=h('details',{className:'subst'},h('summary',{},h('span',{},h('b',{},s),h('small',{},l.length+' marques'))));d.ontoggle=()=>{if(d.open&&!d.children[1])d.append(h('div',{className:'liste'},l.map(x=>marque('',x))))};return d}));
 return niv(pl(n,'marque la cite','marques la citent'),h('p',{className:'petit doux'},`Un usage écrit dans leur document officiel cite cette maladie. ${L.length>1?`Elles sont rangées par substance, dans l’ordre alphabétique : ce n’est pas un classement. `:''}Certaines servent à la prévenir, à soulager ses signes ou à éviter ses suites. Seul un médecin choisit le traitement.`),
  L.length>12?h('details',{},h('summary',{},`Voir les ${L.length} substances`),liste()):liste())}
function maladie(){const g=MAL[mal];$('mnom').textContent=g.n;$('mres').textContent=g.r;$('mfam').textContent=FAMILLES.find(f=>f[0]==g.fam)[1];
 $('cd').replaceChildren(...(g.u&&g.urgence?[h('p',{className:'garde',style:'margin:0 0 18px'},g.u)]:[]),h('ol',{className:'etapes',style:'list-style:none;margin:0;padding:0'},g.e.map((x,i)=>h('li',{},h('b',{'aria-hidden':'true'},String(i+1)),h('div',{},h('h3',{},x[0]),h('p',{className:'doux'},x[1]))))),...(g.u&&!g.urgence?[h('p',{className:'garde'},g.u)]:[]),...(g.note?[h('p',{className:'petit doux',style:'margin-top:14px'},g.note)]:[]),traitements(mal),h('p',{className:'petit doux source'},'Résumé écrit à partir des pages de l’Assurance maladie (ameli.fr), pas encore relu par un médecin. ',ameli(g.src)),signaler())}
let fq=1;function guide(){groupe('niveaux',F.map((f,i)=>[i,f.n]),fq,k=>{fq=k;guide()});$('dit').textContent=DIT[fq];$('cent').replaceChildren(F[fq].sur?nuage(F[fq]):h('p',{className:'doux',style:'font-size:20px'},'Pas de chiffre, donc pas d’image.'));
 if(!$('sert').childElementCount)$('sert').append(...SERT.map(([a,b,c,q])=>h('div',{className:'sert'},h('h3',{},a),h('p',{className:'doux'},b),h('a',{className:'btn vide',href:'#'+c,'aria-label':'Essayer : '+a,on:()=>{if(q)question=q;zone=null}},'Essayer'))))}

// --- navigation : #page ou #page/choix, pour que le bouton retour du navigateur marche ---
const RENDU={medicaments:medicament,corps:leCorps,maladies:maladie,guide,apropos:aPropos};
function rendre(ms){for(const e of document.querySelectorAll('.sexe'))groupe(e,[['homme','Homme'],['femme','Femme']],sexe,changerSexe);RENDU[page]?.();cadrer();scene();camera(ms)}
const aller=a=>{if(location.hash=='#'+a)route();else location.hash=a};
let tour=0;async function route(premier){const n=++tour;let[p,id]=location.hash.slice(1).split('/');if(!PAGES[p])p='accueil';id=ALIAS[id]||id;
 if(p=='medicaments'&&id&&D[id]&&(id!=med||!EFF[id])){try{await charger(id)}catch(e){console.error(e);if(n==tour)dire('Cette fiche n’a pas pu être chargée. Vérifiez la connexion, puis réessayez.');if(premier!==true)return;id=null}if(n!=tour)return;if(id){med=id;if(zone&&!(question=='soin'?soin():parZone(5))[zone])zone=null;niveau=courants()?2:5}}
 dire('');attente++;lacher();if(p=='corps'&&id)organe=id=='tout'?null:ORG[id]?id:organe;if(p=='maladies'&&MAL[id])mal=id;const sx=p=='maladies'&&MAL[mal].sx;if(sx&&sx!=sexe&&S)setTimeout(()=>page=='maladies'&&MAL[mal].sx==sx&&changerSexe(sx));
 if(p=='apropos'&&page!=p&&premier!==true)depuis=/medicaments|corps|maladies/.test(page)?{t:page=='corps'?organe?ORG[organe].n:'Le corps':page=='maladies'?MAL[mal].n:D[med].n,h:page+'/'+(page=='corps'?organe||'tout':page=='maladies'?mal:med)}:null;
 const change=p!=page||premier===true;page=p;etape=0;document.body.classList.remove(...Object.keys(PAGES));document.body.classList.add(p);if(p=='apropos')document.body.classList.add('guide');for(const s of document.querySelectorAll('main>section'))s.classList.toggle('la',s.id=='p-'+p);for(const a of document.querySelectorAll('nav a'))a.hash=='#'+p?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current');
 document.title=p=='accueil'?'Corpedia':(p=='medicaments'?D[med].n:p=='maladies'?MAL[mal].c:PAGES[p])+' · Corpedia';$('geant').hidden=p!='accueil';$('geant').style.opacity=1;$('bulle').hidden=true;
 rendre();if(change||etroit())scrollTo(0,0);for(const c of document.querySelectorAll('.carte'))c.scrollTop=0;if(change&&premier!==true)$('p-'+p).querySelector('h1[tabindex]')?.focus({preventScroll:true});if(p=='apropos'&&id=='signaler')$('signaler').scrollIntoView()}
addEventListener('hashchange',()=>route());
addEventListener('scroll',()=>{if(page!='accueil')return;const e=$('p-accueil').querySelector('.ecran').offsetHeight,n=Math.min(3,Math.round(scrollY/e));$('geant').style.opacity=scrollY>e*.35?0:1;if(n!=etape){etape=n;cadrer();scene();camera()}},{passive:true});

// recherche d'un médicament ou d'une maladie : la liste entière s'ouvre au clic, puis se réduit
// chaque liste : [groupe, nom, précision, texte où chercher, ce que fait le choix]
const SYN={'Liquide à boire':'sirop suspension solution buvable','Poudre à dissoudre':'sachet','Comprimé à dissoudre':'effervescent','Comprimé à fondre':'orodispersible lyophilisat','Perfusion':'injectable'},texte=p=>simple(p.f+' '+(SYN[p.f.split(' (')[0]]||'')+' '+p.dose+' '+p.dose.replace(' ','')+' '+(p.dose=='1 g'?'1000 mg 1000mg':''));
// « doliprane sirop » ouvre la boîte qui ressemble le plus à ce qui a été tapé
const boiteDe=(m,q)=>m.p.map(p=>{const t=' '+texte(p);return[q.filter(w=>t.includes(' '+w)).length,p]}).reduce((a,b)=>b[0]>a[0]?b:a)[1];
// sans rien taper : un médicament connu par substance. Dès les premières lettres : toutes les marques
const CONNUS=new Set(R.map(x=>ALIAS[x.k]||x.k)),PLUS=60,VEDETTES=new Set('DONORMYL,SPASFON,GAVISCON,SMECTA,ATARAX,BIAFINE,STREPSILS,NICORETTE,LEXOMIL,DEBRIDAT,ZOVIRAX,LAMALINE,TARDYFERON,TOPLEXIL,UVEDOSE,CELESTENE,VOGALENE,MAXILASE,EXOMUC,THERALENE,ZYMAD,OPTILOVA,FORLAX,BETADINE,DAFLON'.split(','));
const LISTES={med:[...MARQUES.map(m=>['',m.n,m.s+' · '+bas(m.pour),[m.n,m.s,m.pour,m.labo,...m.p.map(texte)].join(' '),q=>versMed(boiteDe(m,q).cis,'effets'),,m.p.find(p=>CONNUS.has(p.cis))||VEDETTES.has(m.n)&&m.p.find(p=>!p.vide)])].sort((a,b)=>a[1].localeCompare(b[1],'fr')),
 mal:FAMILLES.flatMap(([f,t])=>Object.keys(MAL).filter(k=>MAL[k].fam==f).sort((a,b)=>MAL[a].c.localeCompare(MAL[b].c,'fr')).map(k=>[t,MAL[k].c,'',[k,MAL[k].n,MAL[k].c,t,...MAL[k].o.map(o=>ORGANE[o])].join(' '),()=>aller('maladies/'+k),k]))};
for(const l of Object.values(LISTES))for(const x of l)x[3]=' '+simple(x[3]);
// « donormly » : une ou deux lettres de travers. On propose les noms les plus proches, sans choisir à la place de la personne
const ecart=(a,b,max)=>{if(Math.abs(a.length-b.length)>max)return 9;let u=[],v=[...Array(b.length+1).keys()];for(let i=1;i<=a.length;i++){const w=[i];let bas=i;for(let j=1;j<=b.length;j++){w[j]=Math.min(v[j]+1,w[j-1]+1,v[j-1]+(a[i-1]!=b[j-1]));if(i>1&&j>1&&a[i-1]==b[j-2]&&a[i-2]==b[j-1])w[j]=Math.min(w[j],u[j-2]+1);bas=Math.min(bas,w[j])}if(bas>max)return 9;u=v;v=w}return v[b.length]};
const proches=q=>{const w=q[0]||'',max=w.length<4?0:w.length<7?1:2;if(!max)return[];return LISTES.med.map(x=>[ecart(w,x[7]??=simple(x[1]).split(' ')[0],max),x]).filter(x=>x[0]<=max).sort((a,b)=>a[0]-b[0]).slice(0,12).map(x=>x[1])};
for(const c of document.querySelectorAll('[data-champ]')){const i=c.querySelector('input'),l=c.querySelector('ul'),fermerListe=()=>{l.hidden=true},maj=()=>{const q=mots(i.value),enMed=c.dataset.champ=='med',r=LISTES[c.dataset.champ].filter(x=>q.length?q.every(w=>x[3].includes(' '+w)):!enMed||x[6]);if(q.length&&enMed){const rg=x=>(' '+simple(x[1])).startsWith(' '+q[0])?0:1;r.sort((a,b)=>rg(a)-rg(b))}let faute=false;if(enMed&&q.length&&!r.length){r.push(...proches(q));faute=r.length>0}l.hidden=false;l.scrollTop=0;const trop=enMed?r.splice(PLUS*(q.length?1:9)).length:0,mot=faute?'Rien d’exactement pareil. Peut-être :':enMed&&r.length?(q.length?trop&&`Et ${pl(trop,'autre','autres')}. Ajoutez une lettre, une dose ou un laboratoire.`:`Tapez un nom : ${MARQUES.length.toLocaleString('fr-FR')} marques sont dans la liste. En voici quelques-unes.`):'',note=mot?[h('li',{className:'rien',role:'status'},mot)]:[];l.replaceChildren(...(q.length&&!faute?[]:note),...(r.length?r.flatMap((x,j)=>[x[0]&&x[0]!=r[j-1]?.[0]?h('li',{className:'theme'},x[0]):null,h('li',{},h('button',{type:'button',...(x[5]&&x[5]==mal?{'aria-current':'true'}:{}),on:()=>{i.value='';fermerListe();x[4](q.length?q:x[6]?mots(texte(x[6])):q)}},h('span',{},x[1]),x[2]?h('small',{},x[2]):null))]).filter(Boolean):[h('li',{className:'rien',role:'status'},'Rien de ce nom pour l’instant.')]),...(q.length&&!faute?note:[]))};
 // sur téléphone, la liste s'arrête au-dessus du clavier et du bandeau : on peut toujours atteindre la dernière ligne
 const v=visualViewport,tenir=()=>{if(l.hidden)return;l.style.maxHeight=etroit()&&page!='accueil'?Math.max(130,Math.min(300,Math.min(v.offsetTop+v.height,$('essai').getBoundingClientRect().top)-l.getBoundingClientRect().top-10))+'px':''};
 for(const n of['resize','scroll'])v.addEventListener(n,tenir);addEventListener('scroll',tenir,{passive:true});
 l.addEventListener('touchmove',()=>{if(document.activeElement==i)i.blur()},{passive:true}); // parcourir la liste range le clavier : elle retrouve toute sa hauteur
 i.oninput=()=>{maj();tenir()};
 // sur téléphone, le champ monte en haut de l'écran : la liste reste visible au-dessus du clavier
 i.onclick=()=>{maj();tenir();if(etroit()&&page!='accueil')setTimeout(()=>scrollTo({top:scrollY+c.getBoundingClientRect().top-118,behavior:calme?'auto':'smooth'}),320)};c.onkeydown=e=>{const b=[i,...l.querySelectorAll('button')],n=b.indexOf(document.activeElement);if(e.key=='Escape'&&!l.hidden){e.stopPropagation();fermerListe();i.focus()}if(e.key=='Enter'&&document.activeElement==i){e.preventDefault();if(l.hidden)maj();else if(i.value.trim())b[1]?.click()}if(/^Arrow(Up|Down)$/.test(e.key)){e.preventDefault();if(l.hidden)return maj();b[Math.max(0,Math.min(b.length-1,n+(e.key=='ArrowDown'?1:-1)))].focus()}};
 addEventListener('pointerdown',e=>{if(!c.contains(e.target))fermerListe()});c.addEventListener('focusout',e=>{if(e.relatedTarget&&!c.contains(e.relatedTarget))fermerListe()})}
$('aider').onclick=()=>{$('adl').replaceChildren(...AIDE[page].flatMap(([a,b])=>[h('dt',{},a),h('dd',{},b)]));$('aide').showModal()};$('aide').onclick=e=>{if(e.target==$('aide'))$('aide').close()};
for(const b of document.querySelectorAll('[data-z]'))b.onclick=()=>+b.dataset.z?S?.loupe(+b.dataset.z):S?.recadrer();
$('pied').onclick=()=>{plein=!plein;camera(900)};
addEventListener('keydown',e=>{if(e.key!='Escape'||$('aide').open||e.target.type=='search')return;if(page=='corps'&&piece)fermer();else if(page=='medicaments'&&zone)choisirZone(null)});

route(true);
creer($('toile'),{calme,petit:innerWidth<700,progres:(a,b)=>{$('barre').style.width=Math.min(100,a/b*100)+'%'}}).then(s=>{S=window.__S=s;if(page=='maladies'&&MAL[mal].sx=='femme')changerSexe('femme');rendre(2200);// on compare les tailles : la barre de Safari peut bouger pendant le chargement, avant le premier appel
 const mesure=()=>$('scene').clientWidth+'x'+$('scene').clientHeight;let vue=mesure();new ResizeObserver(()=>{if(mesure()==vue)return;vue=mesure();cadrer();camera(1)}).observe($('scene'));S.lancer(placer);document.body.classList.add('pret');setTimeout(()=>s.plus('muscles').catch(()=>{}),2500);
 // survol : le nom de l'organe ou de la pièce ; clic : s'en approcher
 const t=$('toile'),b=$('bulle');let d=null,file=0;const sous=e=>{const r=t.getBoundingClientRect();return S.pointer(e.clientX-r.left,e.clientY-r.top)};
 t.onpointermove=e=>{if(e.pointerType=='touch'||file)return;file=requestAnimationFrame(()=>{file=0;if(e.buttons)return b.hidden=true;const q=sous(e);b.hidden=!q;t.style.cursor=q?'pointer':'grab';S.survol(q?(detail()?q.k:q.o):null,detail()?q?.pid:null);if(q){b.textContent=detail()?nomPiece(q):nomGroupe(q);b.style.transform=`translate(${Math.min(e.clientX+14,innerWidth-230)}px,${e.clientY+16}px)`}})};t.onpointerleave=()=>{b.hidden=true;S.survol(null)};
 t.onpointerdown=e=>{d=[e.clientX,e.clientY]};t.onpointerup=e=>{if(!d||S.tenu()||Math.hypot(e.clientX-d[0],e.clientY-d[1])>6)return;const q=sous(e);if(!q)return;
  if(page=='corps'){if(detail()){if(!piece||piece.pid==null)montrer(q.k,q.pid);return}const g=Object.keys(ORG).find(k=>(ORG[k].o||zn(ORG[k].z).o).includes(q.o));g?aller('corps/'+g):montrer(q.k,null);return}
  if(page=='medicaments'&&!zone&&question!='compo'){const src=question=='soin'?soin():parZone(),k=Object.keys(src).filter(k=>zn(k).o?.includes(q.o)).sort((a,b)=>(a=='nerfs')-(b=='nerfs')).pop();if(k)choisirZone(k)}}
}).catch(e=>{console.error(e);document.body.classList.add('sans3d');$('att').textContent='La vue 3D ne s’affiche pas sur cet appareil. Tous les textes restent lisibles.'});
