// Relie les médicaments aux maladies : un usage officiel (rubrique 4.1) doit citer la maladie, dans une phrase que « x » n'écarte pas.
import {MAL} from '../site/src/textes.js';
export const maux=l=>Object.keys(MAL).filter(k=>l.some(x=>MAL[k].v.test(x)&&!/pas indiqu/i.test(x)&&!MAL[k].x?.test(x)));
// ni les produits qui servent à un examen, ni l'homéopathie
export const horsListe=(m,u)=>/^V0[489]/.test(m.atc||'')||/hom[ée]opath/i.test(m.s+' '+u.join(' '));
// pour chaque maladie : les substances par ordre alphabétique, puis leurs marques, [n° de la marque, n° de la boîte dont le document cite la maladie]
export function listes(marques,usages){const L={},noms={};const cle=m=>m.atc&&!m.g?m.atc:m.s;
 for(const m of marques){const n=noms[cle(m)]??={};n[m.s]=(n[m.s]||0)+1}
 const nom=c=>Object.entries(noms[c]).sort((a,b)=>b[1]-a[1]||a[0].length-b[0].length)[0][0];
 marques.forEach((m,i)=>{const vus=new Set;m.p.forEach((p,j)=>{const u=usages(p.cis);if(!horsListe(m,u))for(const k of maux(u))if(!vus.has(k)){vus.add(k);((L[k]??={})[nom(cle(m))]??=[]).push([i,j])}})});
 for(const k in L)L[k]=Object.entries(L[k]).sort((a,b)=>a[0].localeCompare(b[0],'fr')).map(([s,l])=>[s,l.sort((a,b)=>marques[a[0]].n.localeCompare(marques[b[0]].n,'fr'))]);
 return L}
