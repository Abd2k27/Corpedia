// Vérifie les liens entre maladies et marques sur des cas connus : à lancer après un changement de « v » ou « x » dans textes.js
import fs from 'fs';import {listes} from './maux.mjs';
const lire=f=>JSON.parse(fs.readFileSync(new URL('../site/marques/'+f,import.meta.url))),M=lire('index.json'),L=listes(M,c=>lire(c+'.json').usages||[]);
const a=(k,n)=>(L[k]||[]).some(([,l])=>l.some(([i])=>M[i].n==n)),OUI={parkinson:['MODOPAR','AZILECT'],goutte:['ZYLORIC'],glaucome:['DIAMOX'],diabete:['JANUVIA','GALVUS','HUMALOG'],rhinite:['BILASKA'],alzheimer:['EBIXA'],avc:['PLAVIX'],tension:['COVERSYL'],anemie:['TARDYFERON','VENOFER'],calculs:['ZYLORIC','SPASFON'],dmla:['LUCENTIS','EYLEA']},
 NON={goutte:['VIRLIX','ZYRTEC'],fibrillation:['STRIADYNE'],alzheimer:['NOOTROPYL','DATSCAN'],cholesterol:['WEGOVY','MOUNJARO'],diabete:['MINIRIN','WEGOVY'],tension:['TRACLEER','ADEMPAS'],avc:['LIVIAL'],prostate:['LOVENOX'],depression:['NARCAN'],reflux:['JORVEZA'],anemie:['ARANESP','BINOCRIT','RETACRIT','CEREZYME','EXJADE'],calculs:['URSOLVAN','PHOSPHONEUROS']};
const f=[];for(const k in OUI)for(const n of OUI[k]){if(!M.some(m=>m.n==n))f.push(n+' introuvable');else if(!a(k,n))f.push(`${n} manque dans ${k}`)}
for(const k in NON)for(const n of NON[k])if(a(k,n))f.push(`${n} ne doit pas être dans ${k}`);
for(const k in L)if(L[k].flatMap(x=>x[1]).length>900)f.push(k+' : liste anormalement longue');
if(f.length){console.error(f.join('\n'));process.exit(1)}console.log(Object.keys(L).length+' maladies reliées, cas connus justes');
