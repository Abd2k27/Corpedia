// Compresse les corps (corps/*.bin) avec Draco pour le site : même forme, mêmes noms, environ deux fois moins lourd.
// Chaque point est arrondi à 0,04 mm au plus ; le résultat est gardé dans node_modules/.cache tant que le corps ne change pas.
import fs from 'fs';import path from 'path';import {createRequire} from 'module';import {createHash} from 'crypto';import {fileURLToPath} from 'url';import {MeshoptDecoder as D} from 'meshoptimizer';
const R=path.join(path.dirname(fileURLToPath(import.meta.url)),'..'),DRACO=path.join(R,'node_modules/three/examples/jsm/libs/draco/gltf'),PAS=4e-5;
// Draco est écrit pour l'ancien format de Node : on en garde une copie .cjs. Il se présente comme une promesse sans fin, d'où le « then » retiré
const CACHE=path.join(R,'node_modules/.cache/corpedia'),charger=f=>{fs.mkdirSync(CACHE,{recursive:true});const c=path.join(CACHE,f.replace('.js','.cjs'));fs.copyFileSync(path.join(DRACO,f),c);return new Promise(ok=>createRequire(import.meta.url)(c)().then(m=>{delete m.then;ok([m])}))};
export async function compacter(l){await D.ready;const b=fs.readFileSync(path.join(R,'corps',l+'.bin')),cle=createHash('sha1').update(b).update(fs.readFileSync(fileURLToPath(import.meta.url))).digest('hex'),f=path.join(CACHE,l+'-'+cle+'.json');
 if(fs.existsSync(f))return JSON.parse(fs.readFileSync(f,'utf8'));
 const[e]=await charger('draco_encoder.js'),n=b.readUInt32LE(0),o=4+n,S=[];
 for(const m of JSON.parse(b.subarray(4,o))){const v=new Uint8Array(m.n*12),x=new Uint8Array(m.i*4);D.decodeVertexBuffer(v,m.n,12,b.subarray(o+m.v[0],o+m.v[0]+m.v[1]));D.decodeIndexBuffer(x,m.i,4,b.subarray(o+m.x[0],o+m.x[0]+m.x[1]));
  const d=new DataView(v.buffer),P=new Float32Array(m.n*3),N=new Float32Array(m.n*3),A=new Uint8Array(m.n),Q=new Uint16Array(m.n);for(let i=0;i<m.n;i++){for(let j=0;j<3;j++){P[3*i+j]=m.mn[j]+d.getUint16(i*12+2*j,true)/65535*(m.mx[j]-m.mn[j]);N[3*i+j]=d.getInt8(i*12+8+j)/127}A[i]=v[i*12+6]>>2;Q[i]=v[i*12+11]|v[i*12+7]<<8}
  const B=new e.MeshBuilder,M=new e.Mesh,E=new e.Encoder,s=new e.DracoInt8Array;B.AddFacesToMesh(M,m.i/3,new Uint32Array(x.buffer));B.AddFloatAttributeToMesh(M,e.POSITION,m.n,3,P);B.AddFloatAttributeToMesh(M,e.NORMAL,m.n,3,N);B.AddUInt8Attribute(M,e.GENERIC,m.n,1,A);B.AddUInt16Attribute(M,e.GENERIC,m.n,1,Q);
  E.SetSpeedOptions(3,3);E.SetEncodingMethod(e.MESH_EDGEBREAKER_ENCODING);E.SetAttributeQuantization(e.POSITION,Math.max(12,Math.min(16,Math.ceil(Math.log2(Math.max(...[0,1,2].map(j=>m.mx[j]-m.mn[j]))/PAS)))));E.SetAttributeQuantization(e.NORMAL,8);
  const t=E.EncodeMeshToDracoBuffer(M,s);if(!t)throw Error('compression impossible : '+l+' '+m.k);const u=Buffer.alloc(t);for(let i=0;i<t;i++)u[i]=s.GetValue(i);S.push([{k:m.k,q:m.q},u.toString('base64')]);for(const y of[s,E,M,B])e.destroy(y)}
 for(const y of fs.readdirSync(CACHE))if(y.startsWith(l+'-'))fs.rmSync(path.join(CACHE,y));fs.writeFileSync(f,JSON.stringify(S));return S}
// le lecteur, donné tel quel au navigateur : Draco et sa version rapide, puis site/src/lecteur.js
export const lecteur=()=>fs.readFileSync(path.join(DRACO,'draco_wasm_wrapper.js'),'utf8')+`;var DRACO_WASM="${fs.readFileSync(path.join(DRACO,'draco_decoder.wasm')).toString('base64')}";`+fs.readFileSync(path.join(R,'site/src/lecteur.js'),'utf8');
