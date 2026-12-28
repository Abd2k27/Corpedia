// Les nombres de la page « Corpedia en chiffres » : tous comptés dans les fichiers du site, à chaque construction. Aucun n'est écrit à la main.
// node outils/chiffres.mjs : les affiche ; tests/test_chiffres.py les recompte autrement.
import fs from 'fs';import {listes} from './maux.mjs';import {ORG,MAL,FAMILLES} from '../site/src/textes.js';import {Z,F,ORGANE} from '../site/src/donnees.js';
const R=new URL('../',import.meta.url),lire=f=>JSON.parse(fs.readFileSync(new URL(f,R),'utf8'));
// la base officielle dont viennent les marques et les boîtes : à changer quand extraction/marques.py est relancé sur une base plus récente
export const BASE='2026-12-14';
const compter=l=>{const m=new Map();for(const x of l)m.set(x,(m.get(x)||0)+1);return m};
// l'état d'une boîte, dans le même ordre que la page du médicament (app.js, sansLecture)
export const etat=f=>f.effets.length?'effets':f.nu?'nu':f.aucun?'aucun':f.dit?'dit':'illisible';
// pièces à explorer : celles des organes et des muscles, sans la peau
const pieces=lots=>{const n=new Map();for(const l of lots){const b=fs.readFileSync(new URL(`corps/${l}.bin`,R));for(const m of JSON.parse(b.subarray(4,4+b.readUInt32LE(0)))){const o=m.k.split('/')[0];if(o!='peau')n.set(ORGANE[o],(n.get(ORGANE[o])||0)+m.q.length)}}return n};
export function chiffres(marques=lire('site/marques/index.json'),fiche=c=>lire(`site/marques/${c}.json`),maux){
 const boites=marques.flatMap(m=>m.p.map(p=>p.cis)),fs_=boites.map(fiche),e=compter(fs_.map(etat)),effets=fs_.flatMap(f=>f.effets),fr=compter(effets.map(x=>x[1])),zo=compter(effets.map(x=>x[0]));
 maux??=listes(marques,c=>fiche(c).usages||[]);const reliees=k=>new Set((maux[k]||[]).flatMap(x=>x[1].map(y=>y[0]))),cles=Object.keys(MAL),H=pieces(['homme','muscles']),W=pieces(['femme','musclesf']),som=m=>[...m.values()].reduce((a,b)=>a+b,0);
 return{base:BASE,marques:marques.length,noms:new Set(marques.map(m=>m.n)).size,boites:boites.length,substances:new Set(marques.map(m=>m.s)).size,
  etats:['effets','dit','aucun','nu','illisible'].map(k=>[k,e.get(k)||0]),
  sources:{ema:fs_.filter(f=>f.src&&!f.nu).length,ansm:fs_.filter(f=>!f.src&&!f.nu).length},signaler:fs_.filter(f=>f.note.length||f.aussi).length,
  effets:effets.length,frequences:F.map((f,i)=>[f.n,fr.get(i)||0]),zones:[...zo].map(([z,n])=>[Z[z].n,n]).sort((a,b)=>b[1]-a[1]),
  maladies:cles.length,familles:FAMILLES.map(([f,n])=>[n,cles.filter(k=>MAL[k].fam==f).length]),avecMarque:cles.filter(k=>reliees(k).size).length,marquesReliees:new Set(cles.flatMap(k=>[...reliees(k)])).size,
  ameli:new Set([...Object.values(MAL),...Object.values(ORG)].flatMap(x=>x.src.map(s=>s[1]))).size,organes:Object.keys(ORG).length,
  homme:som(H),femme:som(W),pieces:[...new Set([...H.keys(),...W.keys()])].map(o=>[o,H.get(o)||0,W.get(o)||0]).sort((a,b)=>b[1]+b[2]-a[1]-a[2])}}
if(process.argv[1]&&fs.realpathSync(process.argv[1])==fs.realpathSync(new URL(import.meta.url)))console.log(JSON.stringify(chiffres()));
