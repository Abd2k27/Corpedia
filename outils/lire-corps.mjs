// Relit un corps allégé (corps/*.bin) : clé → {P: points, I: triangles, Q: numéro du morceau, noms}
import fs from 'fs';import {MeshoptDecoder as D} from 'meshoptimizer';await D.ready;
export function lireCorps(fichier){const b=fs.readFileSync(fichier),n=b.readUInt32LE(0),base=4+n,R={};
 for(const m of JSON.parse(b.subarray(4,4+n))){const v=new Uint8Array(m.n*12),x=new Uint8Array(m.i*4);D.decodeVertexBuffer(v,m.n,12,b.subarray(base+m.v[0],base+m.v[0]+m.v[1]));D.decodeIndexBuffer(x,m.i,4,b.subarray(base+m.x[0],base+m.x[0]+m.x[1]));
  const d=new DataView(v.buffer),P=new Float32Array(m.n*3),Q=new Uint16Array(m.n);for(let i=0;i<m.n;i++){for(let j=0;j<3;j++)P[3*i+j]=m.mn[j]+d.getUint16(i*12+2*j,true)/65535*(m.mx[j]-m.mn[j]);Q[i]=v[i*12+11]+(m.k.startsWith('muscles/')?0:v[i*12+7]<<8)}
  R[m.k]={P,I:new Uint32Array(x.buffer),Q,noms:m.q}}return R}
