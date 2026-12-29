// Lit les morceaux du corps compressés avec Draco. Tourne en arrière-plan (Worker), ou dans la page si ce n'est pas possible.
(()=>{const octets=b=>{const t=atob(b),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return u};let pret;
const module=()=>pret??=new Promise(ok=>DracoDecoderModule({wasmBinary:octets(DRACO_WASM).buffer,onModuleLoaded:d=>ok([d])}));
self.lirePiece=async(k,b)=>{const[D]=await module(),u=octets(b),d=new D.Decoder,M=new D.Mesh,e=d.DecodeArrayToMesh(u,u.length,M);if(!e.ok()||!M.ptr)throw Error('pièce illisible : '+k);
 const n=M.num_points(),i=M.num_faces()*3,mu=k.startsWith('muscles/'),prendre=(id,c,type,T,tas)=>{const o=n*c*T.BYTES_PER_ELEMENT,p=D._malloc(o);d.GetAttributeDataArrayForAllPoints(M,d.GetAttributeByUniqueId(M,id),type,o,p);const r=new T(D[tas].buffer,p,n*c).slice();D._free(p);return r};
 const P=prendre(0,3,D.DT_FLOAT32,Float32Array,'HEAPF32'),F=prendre(1,3,D.DT_FLOAT32,Float32Array,'HEAPF32'),A=prendre(2,1,D.DT_UINT8,Uint8Array,'HEAPU8'),U=prendre(3,1,D.DT_UINT16,Uint16Array,'HEAPU16'),N=new Int8Array(n*3),Q=new Uint8Array(n);
 for(let j=0;j<N.length;j++)N[j]=Math.round(F[j]*127);for(let j=0;j<n;j++){A[j]=A[j]<<2|A[j]>>4;if(mu){Q[j]=U[j]>>8;U[j]&=255}}
 const p=D._malloc(i*4);d.GetTrianglesUInt32Array(M,i*4,p);const I=new Uint32Array(D.HEAPU32.buffer,p,i).slice();D._free(p);D.destroy(M);D.destroy(d);return{P,N,A,Q,U,I}};
if(typeof document=='undefined')onmessage=async({data:[no,k,b]})=>{try{const g=await lirePiece(k,b);postMessage([no,g],Object.values(g).map(x=>x.buffer))}catch(x){postMessage([no,null,String(x)])}}})();
