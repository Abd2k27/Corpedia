// Fabrique le site prêt à publier dans dist/
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';import {build} from 'esbuild';
const R=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),D=path.join(R,'dist'),MORCEAUX=8;
fs.rmSync(D,{recursive:true,force:true});fs.mkdirSync(path.join(D,'corps'),{recursive:true});
// le corps 3D est découpé en morceaux .js : ils se chargent partout, avec une vraie progression
const b=fs.readFileSync(path.join(R,'corps/corps.bin')),t=Math.ceil(b.length/MORCEAUX/3)*3;
for(let i=0;i<MORCEAUX;i++)fs.writeFileSync(path.join(D,'corps',i+'.js'),`(window.CORPS??=[])[${i}]="${b.subarray(i*t,(i+1)*t).toString('base64')}"`);
await build({entryPoints:[path.join(R,'site/src/app.js')],bundle:true,format:'iife',minify:true,define:{__MORCEAUX__:String(MORCEAUX)},outfile:path.join(D,'app.js'),logLevel:'warning'});
fs.copyFileSync(path.join(R,'site/index.html'),path.join(D,'index.html'));
console.log('site construit dans dist/');
