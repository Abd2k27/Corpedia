// Relie les médicaments aux maladies : un usage officiel (rubrique 4.1) doit citer la maladie, dans une phrase que « x » n'écarte pas.
import {MAL} from '../site/src/textes.js';
export const maux=l=>Object.keys(MAL).filter(k=>l.some(x=>MAL[k].v.test(x)&&!/pas indiqu/i.test(x)&&!MAL[k].x?.test(x)));
// ni les produits qui servent à un examen, ni l'homéopathie
export const horsListe=(m,u)=>/^V0[489]/.test(m.atc||'')||/hom[ée]opath/i.test(m.s+' '+u.join(' '));
// pour chaque maladie : les substances par ordre alphabétique, puis leurs marques, [n° de la marque, n° de la boîte dont le document cite la maladie]
// une substance (ou une association) compte une fois, quel que soit le nombre de marques
const cle=m=>m.atc&&!m.g?m.atc:m.s;
// pour chaque zone du corps : les substances dont un document officiel donne un effet fréquent ou très fréquent ; total : celles dont les effets sont lus
export function frequents(marques,fiche){const Z={},tout=new Set;
 for(const m of marques)for(const p of m.p){const f=fiche(p.cis);if(!f.effets?.length||horsListe(m,f.usages||[]))continue;tout.add(cle(m));for(const[z,q]of f.effets)if(q<=1)(Z[z]??=new Set).add(cle(m))}
 const n=[...tout],no=new Map(n.map((x,i)=>[x,i]));return{total:n.length,zones:Object.fromEntries(Object.entries(Z).map(([z,s])=>[z,[...s].map(x=>no.get(x))]))}}
export function listes(marques,usages){const L={},noms={};
 for(const m of marques){const n=noms[cle(m)]??={};n[m.s]=(n[m.s]||0)+1}
 const nom=c=>Object.entries(noms[c]).sort((a,b)=>b[1]-a[1]||a[0].length-b[0].length)[0][0];
 marques.forEach((m,i)=>{const vus=new Set;m.p.forEach((p,j)=>{const u=usages(p.cis);if(!horsListe(m,u))for(const k of maux(u))if(!vus.has(k)){vus.add(k);((L[k]??={})[nom(cle(m))]??=[]).push([i,j])}})});
 for(const k in L)L[k]=Object.entries(L[k]).sort((a,b)=>a[0].localeCompare(b[0],'fr')).map(([s,l])=>[s,l.sort((a,b)=>marques[a[0]].n.localeCompare(marques[b[0]].n,'fr'))]);
 return L}
