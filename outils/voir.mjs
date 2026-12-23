// Liste les pièces et les dimensions des modèles d'un dossier : node outils/voir.mjs corps/glb-femme
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import fs from 'fs';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS),D=process.argv[2];
for(const f of fs.readdirSync(D).filter(f=>f.endsWith('.glb'))){const d=await io.read(D+'/'+f),mn=[9,9,9],mx=[-9,-9,-9],l=[];let T=0;
 for(const n of d.getRoot().listNodes()){const me=n.getMesh();if(!me)continue;let t=0;for(const p of me.listPrimitives()){const a=p.getAttribute('POSITION'),m=n.getWorldMatrix();t+=(p.getIndices()?.getCount()||a.getCount())/3;for(const v of [a.getMin([]),a.getMax([])]){const q=[0,1,2].map(i=>m[i]*v[0]+m[4+i]*v[1]+m[8+i]*v[2]+m[12+i]);q.forEach((x,i)=>{mn[i]=Math.min(mn[i],x);mx[i]=Math.max(mx[i],x)})}}T+=t;l.push(n.getName().replace(/VH_F_|VH_M_|Allen_/,''))}
 console.log(f,Math.round(T/1000)+'k',mn.map(x=>x.toFixed(2)).join(),'→',mx.map(x=>x.toFixed(2)).join(),'|',l.length,l.slice(0,16).join(' '))}
