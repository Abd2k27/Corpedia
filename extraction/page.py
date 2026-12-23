# Fabrique la page de relecture. Usage : python extraction/page.py
import json,sys,re
from pathlib import Path
S=Path(__file__).parent;r=json.load(open(S/'resultats.json'))
for m in r:
    m['url']=f"https://base-donnees-publique.medicaments.gouv.fr/medicament/{m['cis']}/extrait"
    m.pop('perdus',None); m.pop('fin',None)
    for e in m['effets']: e['effet']=re.sub(r'(?<=[a-zé)])\s*[*§†]+|(?<=[a-zé])\d$','',e['effet'])
ORG=dict(psychisme='Humeur et sommeil',nerfs='Cerveau et nerfs',yeux='Yeux',oreilles='Oreilles',coeur='Cœur',vaisseaux='Vaisseaux et tension',poumons='Nez, gorge et poumons',digestif='Ventre et digestion',foie='Foie et bile',reins='Reins et vessie',peau='Peau et cheveux',muscles='Muscles et os',reproduction='Organes sexuels et seins',sang='Sang',immunite='Allergies et défenses',hormones='Hormones',metabolisme='Sucre, sels et appétit',infections='Infections',tumeurs='Tumeurs',general='Corps entier',examens='Résultats d’analyses',blessures='Blessures et interventions',grossesse='Grossesse',congenital='Malformations')
H='''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Relecture : 20 médicaments par organe</title>
<style>:root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#fcfaf5;color:#485956;font:16px/1.5 "Avenir Next","Nunito Sans",system-ui,sans-serif}main{max-width:1000px;margin:auto;padding:32px 20px 80px}h1,h2,h3{color:#044340;line-height:1.2}h1{font-size:30px;margin:0 0 8px}h2{font-size:22px;margin:28px 0 4px}h3{font-size:16px;margin:0 0 8px}p{max-width:68ch}select{font:inherit;padding:10px 12px;border:1px solid #9db3aa;border-radius:10px;background:#fff;color:#044340;width:100%;max-width:520px}label{font-weight:600;color:#044340;display:block;margin:20px 0 6px}a{color:#044340}.g{columns:300px;column-gap:14px;margin-top:16px}.c{break-inside:avoid;background:#fff;border:1px solid #dde4de;border-radius:14px;padding:14px 16px;margin-bottom:14px}.f{margin:0 0 8px;font-size:15px}.f b{display:block;font-size:13px;color:#044340}.n{background:#f4e8a2;border-radius:14px;padding:14px 18px;margin-top:16px}.n h3{margin-top:4px}.n li{margin-bottom:8px;font-size:14px;overflow-wrap:anywhere}.n ul{padding-left:18px;margin:8px 0 0}</style>
<main><h1>Relecture : 20 médicaments, organe par organe</h1><p>Page de travail, pas une information médicale. Compare chaque liste avec le document officiel (rubrique 4.8). Le nom courant de chaque organe est une proposition ; les effets gardent les mots du document.</p>
<label for="s">Médicament</label><select id="s"></select><div id="v"></div></main>
<script>const D=__D__,O=__O__;const F=[['tres frequent','Très fréquent (au moins 1 personne sur 10)'],['frequent','Fréquent (1 à 10 sur 100)'],['peu frequent','Peu fréquent (1 à 10 sur 1 000)'],['rare','Rare (1 à 10 sur 10 000)'],['tres rare','Très rare (moins de 1 sur 10 000)'],['indeterminee','Fréquence indéterminée dans le document'],[null,'Fréquence non précisée']];
const s=document.getElementById('s'),v=document.getElementById('v'),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
D.forEach((m,i)=>s.append(new Option(m.nom,i)));
function show(){const m=D[s.value];v.replaceChildren(el('h2','',m.nom));const p=el('p','',m.effets.length+' effets rangés, '+m.cote.length+' passages mis de côté. ');const a=el('a','','Voir la fiche officielle');a.href=m.url;a.target='_blank';a.rel='noopener';p.append(a);v.append(p);
const g=el('div','g');for(const k in O){const es=m.effets.filter(e=>e.organe===k);if(!es.length)continue;const c=el('section','c');c.append(el('h3','',O[k]));for(const[f,l]of F){const x=es.filter(e=>e.frequence===f);if(!x.length)continue;const q=el('p','f');q.append(el('b','',l),x.map(e=>e.effet).join(' · '));c.append(q)}g.append(c)}v.append(g);
if(!m.effets.length)v.append(el('p','','Aucun effet rangé : ce document ne donne aucun titre d’organe.'));
if(m.cote.length){const n=el('section','n');n.append(el('h3','','Mis de côté : à lire par un humain'));const u=el('ul');m.cote.forEach(c=>u.append(el('li','',(c[0]?O[c[0]]+' : ':'')+c[1])));n.append(u);v.append(n)}}
s.onchange=show;show()</script></html>'''
(S/'relecture.html').write_text(H.replace('__D__',json.dumps(r,ensure_ascii=False).replace('</','<\\/')).replace('__O__',json.dumps(ORG,ensure_ascii=False)))
print({e['organe'] for m in r for e in m['effets']}-set(ORG))
