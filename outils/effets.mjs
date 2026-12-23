// Fabrique site/src/effets.json : effets extraits + traduction en mots simples (à relire par un pharmacien)
import fs from 'fs';
const ici=p=>new URL(p,import.meta.url).pathname.split('/').map(decodeURIComponent).join('/');
const res=JSON.parse(fs.readFileSync(ici('../extraction/resultats.json')));
const N=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/’/g,"'").trim();
const L=`leucocytopenie|Baisse des globules blancs
leucopenie|Baisse des globules blancs
thrombocytopenie|Baisse des plaquettes, qui aident le sang à coaguler
agranulocytose|Chute grave de certains globules blancs
pancytopenie|Baisse de toutes les cellules du sang
reaction allergique|Réaction allergique
reactions allergiques|Réactions allergiques
anaphylaxie|Réaction allergique grave
angio-oedeme et reaction/choc anaphylactique|Gonflement du visage et réaction allergique grave
reactions d'hypersensibilite telles que fievre|Réaction de type allergique, avec fièvre
hyperglycemie|Trop de sucre dans le sang
hypoglycemie|Pas assez de sucre dans le sang
hyponatremie|Manque de sodium dans le sang
anorexie|Perte d’appétit
prise de poids|Prise de poids
depression|Dépression
changement de l'humeur (y compris anxiete)|Changement d’humeur, anxiété
insomnie|Difficulté à dormir
confusion|Confusion
agitation|Agitation
agressivite|Agressivité
hallucinations|Hallucinations
cauchemars|Cauchemars
somnolence|Envie de dormir
sensation vertigineuse|Tête qui tourne
cephalee (en particulier au debut du traitement)|Mal de tête, surtout au début du traitement
cephalees|Maux de tête
etourdissements|Étourdissements
paresthesie|Fourmillements
paresthesies|Fourmillements
hypoesthesie|Sens du toucher diminué
troubles du gout|Goût modifié
dysgueusie|Goût modifié
tremblement|Tremblements
syncope|Évanouissement
hypertonie|Muscles trop tendus
neuropathie peripherique|Atteinte des nerfs des bras ou des jambes
trouble extrapyramidal|Mouvements anormaux, raideur
amnesie|Trous de mémoire
vertiges|Vertiges
myasthenie|Muscles qui se fatiguent anormalement vite
myasthenie oculaire|Faiblesse des muscles des yeux
trouble visuel (y compris, diplopie)|Vue troublée, vision double
vision trouble|Vue trouble
vision floue|Vue floue
troubles visuels|Troubles de la vue
acouphene|Bourdonnements d’oreille
acouphenes|Bourdonnements d’oreille
perte d'audition|Perte d’audition
palpitations|Cœur qui bat fort ou vite
arythmie (y compris bradycardie, tachycardie ventriculaire et fibrillation auriculaire)|Cœur qui bat trop lentement, trop vite ou irrégulièrement
infarctus du myocarde|Crise cardiaque
bouffee vasomotrice|Bouffées de chaleur, rougeur
hypotension|Tension trop basse
vascularite|Inflammation des vaisseaux
dyspnee|Essoufflement
toux|Toux
rhinite|Nez qui coule ou bouché
bronchospasme|Bronches qui se resserrent
nasopharyngite|Rhume, gorge irritée
douleur pharyngolaryngee|Mal de gorge
epistaxis|Saignement de nez
douleur abdominale|Mal au ventre
douleurs abdominales|Mal au ventre
douleurs abdominales hautes et basses|Mal au ventre
nausee|Envie de vomir
nausees|Envie de vomir
nausees/vomissements|Envie de vomir, vomissements
vomissement|Vomissements
vomissements|Vomissements
dyspepsie|Digestion difficile
troubles du transit (y compris diarrhee et constipation)|Diarrhée ou constipation
constipation|Constipation
diarrhee|Diarrhée
flatulence|Gaz
flatulences|Gaz
eructation|Rots
polypes des glandes fundiques (benins)|Petites excroissances bénignes dans l’estomac
secheresse buccale|Bouche sèche
stomatite|Inflammation de la bouche
candidose gastro-intestinale|Infection digestive par un champignon
colite microscopique|Inflammation du gros intestin
pancreatite|Inflammation du pancréas
gastrite|Inflammation de l’estomac
hyperplasie gingivale|Gencives qui gonflent
hepatite|Inflammation du foie
hepatite avec ou sans ictere|Inflammation du foie, avec ou sans jaunisse
ictere|Jaunisse
cholestase|Bile qui s’écoule mal
insuffisance hepatique|Foie qui ne fonctionne plus assez
elevation de l'enzyme hepatique|Analyses du foie perturbées
augmentation des enzymes hepatiques|Analyses du foie perturbées
anomalies des tests de la fonction hepatique|Analyses du foie anormales
alopecie|Chute de cheveux
purpura|Taches rouges ou violettes sur la peau
changement de coloration cutanee|Couleur de peau modifiée
hyperhidrose|Transpiration excessive
augmentation de la sudation|Transpiration plus forte
prurit|Démangeaisons
eruption cutanee|Boutons ou plaques
rash|Boutons ou plaques
dermatite|Peau irritée
exantheme|Rougeurs étendues
urticaire|Urticaire
photosensibilite|Peau plus sensible au soleil
angio-oedeme|Gonflement du visage ou de la gorge
oedeme de quincke|Gonflement brutal du visage ou de la gorge
oedeme angioneurotique|Gonflement brutal du visage ou de la gorge
erytheme polymorphe|Plaques rouges en forme de cible
dermite exfoliante|Peau qui pèle sur une grande surface
dermatose bulleuse dont erytheme polymorphe|Bulles ou plaques rouges sur la peau
syndrome de stevens-johnson|Réaction grave de la peau, avec bulles
syndrome de stevens-johnson (ssj)|Réaction grave de la peau, avec bulles
necrolyse epidermique toxique|Décollement grave de la peau
necrolyse epidermique toxique (net)|Décollement grave de la peau
syndrome de lyell et reaction lichenoide d'origine medicamenteuse|Décollement grave de la peau, plaques violacées
pustulose exanthematique aigue generalisee (peag)|Éruption soudaine de petits boutons à pus
reaction medicamenteuse avec eosinophilie et symptomes systemiques (dress)|Réaction grave au médicament : éruption, fièvre, organes touchés
lupus erythemateux cutane subaigu|Plaques rouges liées à une réaction immunitaire
oedeme des chevilles|Chevilles gonflées
crampes musculaires|Crampes
spasmes musculaires|Contractions des muscles
arthralgie|Douleurs des articulations
arthralgies|Douleurs des articulations
myalgie|Douleurs des muscles
myalgies|Douleurs des muscles
douleur dorsale|Mal de dos
douleur cervicale|Mal au cou
douleur des extremites|Douleur des mains ou des pieds
gonflement des articulations|Articulations gonflées
fatigue musculaire|Muscles fatigués
faiblesses musculaires|Muscles affaiblis
fracture de la hanche, du poignet ou des vertebres|Fracture de la hanche, du poignet ou d’une vertèbre
myopathie|Maladie des muscles
myosite|Inflammation des muscles
rhabdomyolyse|Destruction grave du muscle
rupture musculaire|Déchirure d’un muscle
tendinopathie, parfois compliquee d'une rupture|Tendon abîmé, parfois rompu
syndrome lupoide|Réaction qui ressemble à un lupus
myopathie necrosante a mediation auto-immune|Atteinte grave des muscles, d’origine immunitaire
trouble de la miction|Difficulté à uriner
nycturie|Se lever la nuit pour uriner
augmentation de la frequence urinaire|Uriner plus souvent
nephrite tubulo-interstitielle (avec evolution possible vers une insuffisance renale)|Inflammation des reins
impuissance|Troubles de l’érection
gynecomastie|Seins qui gonflent chez l’homme
oedeme|Gonflement dû à l’eau retenue
oedeme peripherique|Bras ou jambes gonflés
fatigue|Fatigue
asthenie|Manque de force
douleur thoracique|Douleur dans la poitrine
douleur|Douleur
malaise|Malaise
pyrexie|Fièvre
augmentation du poids|Prise de poids
diminution du poids|Perte de poids
augmentation du taux sanguin de la creatine phosphokinase|Signe de souffrance des muscles dans le sang
leucocyturie|Globules blancs dans les urines
diminution/carence en vitamine b12|Manque de vitamine B12
acidose lactique|Trop d’acide dans le sang, une urgence
perturbation du gout|Goût modifié
perte d'appetit|Perte d’appétit
erytheme|Rougeurs de la peau
bradycardie|Cœur qui bat trop lentement
aggravation de l'insuffisance cardiaque|Insuffisance cardiaque qui s’aggrave
troubles de la conduction auriculo-ventriculaire|Signal électrique du cœur ralenti ou bloqué
elevation des triglycerides|Plus de graisses dans le sang
elevation des enzymes hepatiques (alat, asat)|Signe de souffrance du foie dans le sang
secheresse lacrymale (a prendre en compte si le patient porte des lentilles)|Yeux secs, gênant avec des lentilles
conjonctivite|Œil rouge et irrité
troubles de l'audition|Troubles de l’audition
rhinite allergique|Nez qui coule ou bouché, comme une allergie
bronchospasme chez les patients souffrant d'asthme ou ayant des antecedents de troubles obstructifs des voies aeriennes|Bronches qui se resserrent, en cas d’asthme ou de bronches fragiles
reactions d'hypersensibilite (prurit, flush, rash et angioedeme)|Réaction allergique : démangeaisons, rougeurs, gonflement
psoriasis (provoque ou aggrave)|Psoriasis qui apparaît ou s’aggrave
rash psoriasiforme|Plaques qui ressemblent à du psoriasis
faiblesse musculaire|Muscles affaiblis
crampes|Crampes
sensation de froid ou d'engourdissement dans les extremites|Mains ou pieds froids ou engourdis
hypotension orthostatique|Tension qui chute quand on se lève
troubles de l'erection|Troubles de l’érection
troubles du sommeil|Troubles du sommeil
collapsus|Chute brutale de la tension
hypokaliemie|Manque de potassium dans le sang
hyperglycemies (a fortes doses)|Trop de sucre dans le sang, à fortes doses
tremblements|Tremblements
nervosite|Nervosité
tachycardie|Cœur qui bat trop vite
arythmies cardiaques (incluant fibrillation auriculaire, tachycardie supraventriculaire et extrasystoles)|Cœur qui bat irrégulièrement
ischemies myocardiques|Cœur mal alimenté en oxygène
vasodilatation peripherique|Vaisseaux des bras et des jambes élargis
bronchospasme paradoxal|Bronches qui se resserrent au lieu de s’ouvrir
toux (a la suite de l'inhalation)|Toux après l’inhalation
irritation de la bouche et de la gorge|Bouche et gorge irritées
troubles auditifs|Troubles de l’audition
surdite (pouvant etre irreversible)|Surdité, parfois définitive
reactions cutanees d'origine allergique ou non|Réactions de la peau, allergiques ou non
reactions parfois bulleuses|Réactions de la peau, parfois avec des cloques
pemphigoide bulleuse / pemphigoide de lever|Maladie de la peau avec de grosses cloques
photosensibilisation|Peau trop sensible au soleil
syndrome de lyell|Peau qui se décolle, une urgence
syndrome d'hypersensibilite medicamenteuse avec manifestations systemiques (syndrome de dress)|Réaction allergique grave qui touche la peau et des organes
syndrome d'hypersensibilite medicamenteuse (dress)|Réaction allergique grave qui touche la peau et des organes
reactions lichenoides|Petites plaques violacées qui démangent
diurese|Uriner davantage
nephropathie interstitielle|Atteinte des reins
nephrite interstitielle|Inflammation des reins
retention d'urine|Difficulté à vider la vessie
nephrocalcinose|Calcium déposé dans les reins, vu chez de grands prématurés
lithiases intrarenales|Calculs dans les reins, vus chez de grands prématurés
reactions anaphylactiques et/ou anaphylactoides|Réaction allergique grave
exacerbation ou activation d'un lupus erythemateux dissemine|Lupus qui apparaît ou s’aggrave
encephalopathie hepatique|Cerveau perturbé, quand le foie fonctionne déjà mal
evanouissements et pertes de conscience|Évanouissement
pancreatite aigue|Inflammation brutale du pancréas
hemoconcentration|Sang plus concentré
neutropenie|Baisse de certains globules blancs
hypereosinophilie|Hausse de certains globules blancs
aplasie medullaire|La moelle osseuse ne fabrique plus assez de sang
atteinte hepatique cholestatique|Foie atteint, bile qui s’écoule mal
augmentation des transaminases|Signe de souffrance du foie dans le sang
thrombose|Caillot dans un vaisseau
perturbation hydro-electrolytique|Eau et sels du corps déséquilibrés
deshydratation|Déshydratation
hypovolemie|Pas assez de sang en circulation
augmentation de la creatininemie|Créatinine en hausse, à surveiller pour les reins
augmentation des triglycerides|Plus de graisses dans le sang
augmentation du cholesterol|Plus de cholestérol dans le sang
augmentation de l'uricemie|Plus d’acide urique dans le sang
goutte|Crise de goutte
diminution de la tolerance glucidique|Sucre moins bien régulé
elevation de la glycemie|Trop de sucre dans le sang
perte de controle de la glycemie (en cas de diabete)|Diabète moins bien équilibré
augmentation de l'uree sanguine|Urée en hausse, à surveiller pour les reins
alcalose metabolique|Sang pas assez acide
syndrome pseudo-bartter|Sels du corps très déséquilibrés, après un mauvais usage ou un usage long
fievre|Fièvre
troubles du rythme severes, en particulier des torsades de pointes (en cas d'hypokaliemie)|Rythme du cœur gravement perturbé, si le potassium est trop bas
candidose cutaneo-muqueuse|Mycose de la peau, de la bouche ou des parties intimes
leucopenie reversible (y compris agranulocytose ou neutropenie severe)|Baisse des globules blancs, qui revient à la normale
anemie hemolytique reversible|Globules rouges détruits, retour à la normale ensuite
thrombocytopenie reversible|Baisse des plaquettes, retour à la normale ensuite
prolongation du temps de saignement et du temps de quick|Sang plus lent à coaguler
maladie serique|Réaction allergique retardée : fièvre, douleurs, boutons
vascularite d'hypersensibilite|Inflammation des vaisseaux, d’origine allergique
reaction de jarisch-herxheimer|Fièvre et frissons au début du traitement de certaines infections
hyperkinesie|Agitation du corps, mouvements excessifs
convulsions|Convulsions
meningite aseptique|Méningite sans microbe
syndrome de kounis|Douleur ou crise cardiaque déclenchée par une allergie
diarrhees|Diarrhée
colite associee aux antibiotiques (incluant colite pseudo-membraneuse et colite hemorragique)|Inflammation du gros intestin, avec forte diarrhée
langue noire chevelue|Langue noire d’aspect poilu
syndrome d'enterocolite induite par les medicaments|Vomissements répétés, d’origine allergique
ictere cholestatique|Jaunisse, bile qui s’écoule mal
augmentation moderee des asat et/ou des alat|Signe de souffrance du foie dans le sang
dermatite bulleuse et exfoliative|Peau qui pèle ou fait des cloques
dermatose a iga lineaire|Maladie de la peau avec des cloques
exantheme intertrigineux et de flexion symetrique lie au medicament (sdrife) (syndrome du babouin)|Rougeurs dans les plis et sur les fesses
cristallurie (incluant des lesions renales aigues)|Cristaux dans les urines, qui peuvent abîmer les reins`;
const g=Object.fromEntries(L.split('\n').map(l=>l.split('|')));
const F=['tres frequent','frequent','peu frequent','rare','tres rare','indeterminee'];
const propre=s=>s.replace(/\s*\(voir (?:la )?rubriques?[^)]*\)/g,'').replace(/, voir rubrique [\d.]+(?=\))/g,'').replace(/\*+/g,'').trim();
const cor=JSON.parse(fs.readFileSync(ici('../extraction/corrections.json')));
const M={'63458349':'amlor','60424338':'amoxicilline','61799519':'bisoprolol','65606743':'lasilix','63424425':'metformine','64103828':'mopral','69902323':'tahor','65376705':'ventoline'},out={};let manque=0;
for(const m of res){const k=M[m.cis];if(!k)continue;const c=cor[m.cis]||{},vu=new Set();
 const l=[...m.effets.flatMap(e=>{const r=c.remplace?.[e.effet];if(!r)return[e];vu.add(e.effet);return r.map(effet=>({...e,effet}))}),...(c.ajoute||[]).map(([organe,frequence,effet])=>({organe,frequence,effet}))];
 for(const x in c.remplace)if(!vu.has(x)){manque++;console.log('correction sans objet :',k,x)}
 out[k]={cis:m.cis,effets:l.map(e=>{const t=propre(e.effet),p=g[N(t)];if(!p||F.indexOf(e.frequence)<0){manque++;console.log('à traduire ou sans fréquence :',k,t,e.frequence)}return[e.organe,F.indexOf(e.frequence),p||t,t[0].toUpperCase()+t.slice(1)]}).sort((a,b)=>a[1]-b[1]),
 cote:m.cote.filter(x=>x[0]&&!c.retire_cote?.some(d=>x[1].startsWith(d))).map(x=>[x[0],propre(x[1])])};console.log(k,out[k].effets.length,'effets')}
fs.writeFileSync(ici('../site/src/effets.json'),JSON.stringify(out));
if(manque)process.exitCode=1;
