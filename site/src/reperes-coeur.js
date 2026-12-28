// Repères du cœur et des vaisseaux, relevés sur chaque corps : zone privée de sang [x, y, z, rayon], place du caillot,
// et trajet d'un caillot qui part du mollet, remonte les veines, traverse le cœur et se bloque dans une artère du poumon.
export const ZONES={homme:{coeur:[.056,.442,.07,.042],cerveau:[.055,.84,0,.052],poumon:[-.085,.35,-.02,.1],tout:[0,0,0,9]},femme:{coeur:[.08,.31,.04,.045],cerveau:[.05,.685,.01,.048],poumon:[-.08,.32,-.04,.085],tout:[0,0,0,9]}};
export const TRAJETS={
 homme:{coeur:[[.048,.473,.063]],cerveau:[[.047,.819,-.015]],poumon:[[.08,-.56,-.045],[.093,-.448,-.037],[.078,-.322,-.018],[.056,-.217,.008],[.04,.001,.048],[.048,.049,.013],[.019,.123,-.022],[-.009,.182,.017],[-.016,.343,.016],[-.018,.451,.027],[.026,.45,.055],[.018,.515,.015],[-.01,.522,-.009],[-.05,.5,-.02]]},
 femme:{coeur:[[.066,.345,.032]],cerveau:[[.042,.665,0]],poumon:[[.125,-.58,-.05],[.115,-.483,-.039],[.109,-.398,-.008],[.113,-.337,.011],[.118,-.164,-.008],[.08,-.094,-.007],[.044,-.013,-.018],[-.001,.037,-.011],[-.023,.158,-.02],[-.016,.263,-.038],[-.01,.32,0],[.035,.32,.025],[.012,.379,.003],[-.03,.372,-.025],[-.05,.36,-.03]]}};
// position le long d'un trajet, de 0 à 1, à vitesse régulière
export function surTrajet(l,k){if(l.length==1)return l[0];const d=l.slice(1).map((p,i)=>Math.hypot(...p.map((v,j)=>v-l[i][j])));let r=Math.min(1,Math.max(0,k))*d.reduce((a,b)=>a+b);for(let i=0;i<d.length;i++){if(r<=d[i]||i==d.length-1){const q=Math.min(1,r/d[i]);return l[i].map((v,j)=>v+(l[i+1][j]-v)*q)}r-=d[i]}}
