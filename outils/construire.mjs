// Fabrique le site prêt à publier dans dist/
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';import {build} from 'esbuild';
const R=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),D=path.join(R,'dist'),MORCEAUX={homme:8,femme:6,muscles:2};
fs.rmSync(D,{recursive:true,force:true});fs.mkdirSync(path.join(D,'corps'),{recursive:true});
// le corps 3D est découpé en morceaux .js : ils se chargent partout, avec une vraie progression
for(const[l,n]of Object.entries(MORCEAUX)){const b=fs.readFileSync(path.join(R,'corps',l+'.bin')),t=Math.ceil(b.length/n/3)*3;
 for(let i=0;i<n;i++)fs.writeFileSync(path.join(D,'corps',l+'-'+i+'.js'),`((window.CORPS??={}).${l}??=[])[${i}]="${b.subarray(i*t,(i+1)*t).toString('base64')}"`)}
await build({entryPoints:[path.join(R,'site/src/app.js')],bundle:true,format:'iife',minify:true,define:{__MORCEAUX__:JSON.stringify(MORCEAUX)},outfile:path.join(D,'app.js'),logLevel:'warning'});
fs.copyFileSync(path.join(R,'site/index.html'),path.join(D,'index.html'));
console.log('site construit dans dist/');
