// Vérifie que chaque pièce « gauche » est bien du côté gauche du corps (x positif) par rapport à sa jumelle « droite »
import {lireCorps} from './lire-corps.mjs';
let nb=0,pb=0;for(const f of ['homme','femme','muscles','musclesf']){const R=lireCorps(new URL('../corps/'+f+'.bin',import.meta.url));
 for(const k in R){const r=R[k],s={},paires={};for(let i=0;i<r.Q.length;i++){const a=s[r.Q[i]]??=[0,0];a[0]+=r.P[3*i];a[1]++}
  for(const q in s){const n=r.noms?.[q]?.[0]||'',m=n.match(/(, côté)? (gauches?|droite?s?)$/);if(m)(paires[n.slice(0,m.index)]??={})[m[2][0]]=s[q][0]/s[q][1]}
  for(const n in paires){const{g,d}=paires[n];if(g==null||d==null)continue;nb++;if(g<=d){pb++;console.log(f,k,n+' : côtés inversés')}}}}
console.log(nb,'paires gauche et droite comparées,',pb,'inversées');if(pb)process.exitCode=1;
