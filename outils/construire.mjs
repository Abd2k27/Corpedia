// Fabrique le site prêt à publier dans dist/
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';import {build} from 'esbuild';import {compacter,lecteur} from './compacter.mjs';
const R=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),D=path.join(R,'dist'),MORCEAUX={homme:6,femme:6,muscles:2,musclesf:2};
fs.rmSync(D,{recursive:true,force:true});fs.mkdirSync(path.join(D,'corps'),{recursive:true});
// le corps 3D est découpé en morceaux .js : ils se chargent partout, avec une vraie progression
for(const[l,n]of Object.entries(MORCEAUX)){const P=await compacter(l),part=P.reduce((a,p)=>a+p[1].length,0)/n,S=Array.from({length:n},()=>[]);let a=0;for(const p of P){S[Math.min(n-1,Math.floor((a+p[1].length/2)/part))].push(p);a+=p[1].length}
 S.forEach((s,i)=>fs.writeFileSync(path.join(D,'corps',l+'-'+i+'.js'),`((window.CORPS??={}).${l}??=[])[${i}]=${JSON.stringify(s)}`))}
fs.writeFileSync(path.join(D,'lecteur.js'),lecteur());
// versions détaillées : rangées par organe en paquets d'environ 1 Mo ; FINS donne le nombre de triangles et le paquet
const FINS={};fs.mkdirSync(path.join(D,'fins'));let paquet=[],poids=0,no=0,organe='';const fermer=()=>{if(paquet.length)fs.writeFileSync(path.join(D,'fins',no+++'.js'),'window.FINS??={};'+paquet.join(';'));paquet=[];poids=0};
for(const l of Object.keys(MORCEAUX))for(const f of fs.readdirSync(path.join(R,'corps/fins',l)).sort()){const b=fs.readFileSync(path.join(R,'corps/fins',l,f)),[m]=JSON.parse(b.subarray(4,4+b.readUInt32LE(0))),c=l+'/'+m.k,o=c.slice(0,c.lastIndexOf('/')),t=b.length*4/3;if(o!=organe||poids+t>13e5)fermer();organe=o;poids+=t;FINS[c]=[Math.round(m.i/3),no];paquet.push(`FINS["${c}"]="${b.toString('base64')}"`)}fermer();
// résumé de chaque médicament : zones soignées et, par zone, la fréquence du plus courant de ses effets
const lire=f=>JSON.parse(fs.readFileSync(path.join(R,f),'utf8')),EFF=lire('site/src/effets.json'),{D:MAIN}=await import(path.join(R,'site/src/medicaments.js')),haut=l=>{const r={};for(const[z,q]of l)r[z]=Math.min(r[z]??9,q);return r};
// un médicament est relié à une maladie si un de ses usages officiels la cite
const {maux,listes,frequents}=await import('./maux.mjs'),{chiffres}=await import('./chiffres.mjs'),MAUX=listes(lire('site/marques/index.json'),c=>lire(`site/marques/${c}.json`).usages||[]),FREQ=frequents(lire('site/marques/index.json'),c=>lire(`site/marques/${c}.json`));
const CHIFFRES=chiffres(lire('site/marques/index.json'),c=>lire(`site/marques/${c}.json`),MAUX);
const RESUME=[...Object.entries(MAIN).map(([k,m])=>({k,n:m.n,s:m.s,pour:m.pour,z:Object.keys(m.soin.z),e:haut(EFF[k].effets),m:maux([...Object.values(m.soin.z).flatMap(x=>x[2]),...(m.soin.autres||[])])})),...lire('site/med/index.json').map(x=>{const f=lire(`site/med/${x.cis}.json`);return{k:x.cis,n:x.n,s:x.s,pour:x.pour,z:f.zones,e:haut(f.effets),m:maux(f.usages)}})].sort((a,b)=>a.n.localeCompare(b.n,'fr'));
const resume={name:'resume',setup(b){b.onResolve({filter:/^#resume$/},()=>({path:'resume',namespace:'resume'}));b.onLoad({filter:/./,namespace:'resume'},()=>({contents:JSON.stringify(RESUME),loader:'json'}));b.onResolve({filter:/^#maux$/},()=>({path:'maux',namespace:'maux'}));b.onLoad({filter:/./,namespace:'maux'},()=>({contents:JSON.stringify(MAUX),loader:'json'}));b.onResolve({filter:/^#chiffres$/},()=>({path:'chiffres',namespace:'chiffres'}));b.onLoad({filter:/./,namespace:'chiffres'},()=>({contents:JSON.stringify(CHIFFRES),loader:'json'}));b.onResolve({filter:/^#frequents$/},()=>({path:'frequents',namespace:'frequents'}));b.onLoad({filter:/./,namespace:'frequents'},()=>({contents:JSON.stringify(FREQ),loader:'json'}))}};
await build({entryPoints:[path.join(R,'site/src/app.js')],bundle:true,format:'iife',minify:true,plugins:[resume],define:{__MORCEAUX__:JSON.stringify(MORCEAUX),__FINS__:JSON.stringify(JSON.stringify(FINS))},outfile:path.join(D,'app.js'),logLevel:'warning'});
fs.copyFileSync(path.join(R,'site/index.html'),path.join(D,'index.html'));
// une fiche par médicament, chargée quand on la choisit
for(const d of['med','marques'])fs.cpSync(path.join(R,'site',d),path.join(D,d),{recursive:true});
console.log('site construit dans dist/');
