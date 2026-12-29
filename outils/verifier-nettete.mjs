// Essaie le réglage de la netteté sur des appareils simulés : coût fixe + coût par pixel (en ms), écran en Hz
import {nettete} from '../site/src/nettete.js';
const essai=({fixe,pixel,hz=60,max=1.6,s=90,change})=>{const n=nettete(max),v=1000/hz;let t=0,k=0,bouge=0,fin=0,nf=0,reste=0;const vus=[];while(t<s*1000){const q=change?change(t/1000):1,c=fixe+pixel*q*n.valeur**2;reste=Math.max(0,reste+c-v*Math.max(1,Math.ceil((reste+c)/v-1e-9)));const d=v*Math.max(1,Math.ceil(c/v-1e-9))+(k%97==0?60:0);t+=d;k++;if(t>(s-20)*1000){fin+=d;nf++}const r=n.image(d/1000);if(r!=null){bouge++;vus.push([Math.round(t/1000),r])}}return{fin:n.valeur,ips:Math.round(1000*nf/fin),bouge,vus}};
const f=[],voir=(nom,o,ok)=>{const r=essai(o);if(!ok(r))f.push(nom+' : '+JSON.stringify(r));return nom+' '+r.fin+' à '+r.ips+' i/s'};
const L=[voir('rapide',{fixe:3,pixel:2},r=>r.fin==1.6&&!r.bouge),
 voir('120 Hz',{fixe:2,pixel:1.5,hz:120},r=>r.fin==1.6&&!r.bouge),
 voir('un peu lent',{fixe:4,pixel:6},r=>r.fin<1.6&&r.ips>=44&&r.bouge<14),
 voir('téléphone lent',{fixe:6,pixel:9,max:1.5},r=>r.fin<=1.1&&r.ips>=44&&r.bouge<14),
 voir('très lent',{fixe:12,pixel:14},r=>r.fin<=1.2&&r.bouge<14),
 voir('économie d’énergie',{fixe:3,pixel:2,hz:30,max:1.5},r=>r.fin==1.5&&r.bouge<=4),
 voir('lent un moment',{fixe:4,pixel:4,s:120,change:t=>t<25?2.6:1},r=>r.fin==1.6&&r.bouge<12),
 voir('écran simple',{fixe:20,pixel:20,max:1},r=>r.fin==1&&!r.bouge)];
const n=nettete(1.6);for(let i=0;i<500;i++)if(n.image(.4)!=null)f.push('page cachée : la netteté ne doit pas bouger');
if(f.length){console.error(f.join('\n'));process.exit(1)}console.log('netteté : '+L.join(', '));
