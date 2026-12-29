// Endroits du corps où une maladie de peau dessine ses taches. Chaque endroit est une ou plusieurs boules [x, y, z, rayon],
// placées d'après les os, le nez, les yeux et les dents de chaque corps : elles suivent donc l'homme comme la femme.
export function zonesPeau(boite,peau){
 const o=boite(/^yeux\/cornee/),n=boite(/^nez\/cartilages/),m=boite(/^os\/machoire/),d=boite(/^os\/dents/),c=boite(/^os\/clavicule/),b=boite(/^os\/bassin/),a=boite(/^os\/avantbras/),r=boite(/^os\/rotule/),t=boite(/^os\/tibia/),f=boite(/^os\/femur/),h=boite(/^os\/main/),p=boite(/^os\/pied/),l=boite(/^poumons\/(inf|sup)/);
 const mi=(u,v)=>(u+v)/2,deux=(x,y,z,q)=>[[x,y,z,q],[-x,y,z,q]],ox=o.max.x-.007,oy=mi(o.min.y,o.max.y),oz=o.max.z,ny=mi(n.min.y,n.max.y),by=mi(d.min.y,d.max.y),bz=d.max.z+.006,gx=mi(r.max.x,r.max.x-.044),gy=mi(r.min.y,r.max.y),px=p.max.x-.055,hx=mi(h.max.x,h.max.x-.12);
 return{
  nez:[[0,ny,n.max.z-.008,.027],[0,ny+.018,oz+.02,.022]],joues:deux(ox+.006,ny+.002,oz-.002,.038),front:[[0,oy+.045,oz+.008,.042]],menton:[[0,m.min.y+.01,m.max.z+.006,.026]],
  bouche:[[0,by,bz,.034]],paupiere:[[o.min.x+.005,o.max.y+.004,oz+.003,.008]],levre:[[.017,by-.004,bz-.002,.013]],tete:[[0,peau.max.y-.02,mi(peau.min.z,peau.max.z)-.02,.09]],
  cou:[[0,c.max.y+.035,-.02,.075]],nuque:[[.022,c.max.y+.05,-.1,.022]],thorax:[[0,l.max.y-.13,.11,.12]],dos:[[0,l.max.y-.1,-.15,.13]],reins:[[0,b.max.y-.02,b.min.z-.02,.09]],
  coudes:deux(a.max.x-.055,a.max.y-.012,-.02,.062),poignets:deux(a.max.x-.012,a.min.y+.004,mi(h.min.z,h.max.z)-.03,.045),mains:deux(hx,mi(h.min.y,h.max.y),mi(h.min.z,h.max.z),.095),doigts:deux(hx,h.min.y+.045,mi(h.min.z,h.max.z),.07),doigtsentiers:deux(hx,h.min.y+.012,mi(h.min.z,h.max.z),.1),
  cuisses:deux(f.max.x-.115,b.min.y-.09,.01,.07),genoux:deux(gx,gy,0,.075),chevilles:deux(t.max.x-.035,t.min.y+.025,-.02,.055),jambes:deux(t.max.x-.045,mi(t.min.y,t.max.y),0,.17),jambe:[[t.max.x-.045,mi(t.min.y,t.max.y)-.03,0,.14]],orteils:deux(px,p.min.y+.025,p.max.z-.03,.05),corps:[[0,0,0,9]]}}
