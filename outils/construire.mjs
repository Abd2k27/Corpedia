// Fabrique le site prêt à publier dans dist/
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';import {build} from 'esbuild';
const R=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),D=path.join(R,'dist'),MORCEAUX={homme:8,femme:6,muscles:2};
fs.rmSync(D,{recursive:true,force:true});fs.mkdirSync(path.join(D,'corps'),{recursive:true});
// le corps 3D est découpé en morceaux .js : ils se chargent partout, avec une vraie progression
for(const[l,n]of Object.entries(MORCEAUX)){const b=fs.readFileSync(path.join(R,'corps',l+'.bin')),t=Math.ceil(b.length/n/3)*3;
 for(let i=0;i<n;i++)fs.writeFileSync(path.join(D,'corps',l+'-'+i+'.js'),`((window.CORPS??={}).${l}??=[])[${i}]="${b.subarray(i*t,(i+1)*t).toString('base64')}"`)}
// versions détaillées : un fichier par groupe, et la liste de leurs triangles
const FINS={};fs.mkdirSync(path.join(D,'fins'));for(const l of Object.keys(MORCEAUX))for(const f of fs.readdirSync(path.join(R,'corps/fins',l))){const b=fs.readFileSync(path.join(R,'corps/fins',l,f)),[m]=JSON.parse(b.subarray(4,4+b.readUInt32LE(0))),c=l+'-'+f.slice(0,-4);FINS[l+'/'+m.k]=Math.round(m.i/3);fs.writeFileSync(path.join(D,'fins',c+'.js'),`(window.FINS??={})["${l}/${m.k}"]="${b.toString('base64')}"`)}
await build({entryPoints:[path.join(R,'site/src/app.js')],bundle:true,format:'iife',minify:true,define:{__MORCEAUX__:JSON.stringify(MORCEAUX),__FINS__:JSON.stringify(JSON.stringify(FINS))},outfile:path.join(D,'app.js'),logLevel:'warning'});
fs.copyFileSync(path.join(R,'site/index.html'),path.join(D,'index.html'));
console.log('site construit dans dist/');
