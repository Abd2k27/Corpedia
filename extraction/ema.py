# Documents de l'EMA (PDF) : trouve celui d'un médicament français, et en rend les rubriques. Le résultat est gardé dans donnees/blocs/.
import re,json,csv,os,unicodedata
from functools import lru_cache
import telecharger as T,pdf
VERSION=11 # à augmenter quand pdf.py change
# les titres tels qu'ils sont vraiment écrits : « Indication thérapeutique », « 4.1 » seul (Zebinix), « Effets indisérables » (Ifirmasta), « Surdose » (Tavlesse), « 4,9 » (Fylrevy)
RUBRIQUES={'4.1':(r'4\.1\.?(?:\s+Indications?|[^\S\n]*$)',r'4\.2\.?\s+Posologie'),'4.8':(r'4\.8\.?\s+Effets ind[ée]?[a-zé]*s\b',r'4[.,]9\.?\s+Surdos(?:age|e)')}
@lru_cache
def index():
    """{cis: (nom, url, fichier)} des médicaments vendus sans document ANSM, dont le PDF est sur le disque"""
    rcp={d['cis'] for d in T.lire('document') if d['type']=='rcp'};r={}
    fr=T.rcp_fr_par_code(json.load(open(T.index_ema())))
    for c,s in T.vendus().items():
        if c in rcp or s['code_ema'] not in fr: continue
        l=[f for d in(T.R/'data/brut/ema/rcp',T.D/'ema') for f in(d/s['code_ema'].replace('/','-')).glob('*.pdf')]
        if l: r[c]=(s['denomination'],fr[s['code_ema']]['url'],max(l,key=lambda f:f.name))
    return r
FORMES=('stylo','seringue','flacon','cartouche','unidose','comprime','granul','poudre','gelule','buvable')
sans_accents=lambda t:''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c))
def nombres(t):
    """les doses écrites dans un nom : « 2 000 UI (20 mg) dans 0,2 mL » et « 2000 ui 20 mg /0.2 ml » donnent les mêmes"""
    return frozenset(re.findall(r'\d+(?:\.\d+)?',re.sub(r'(?<=\d)[\s\u202f\xa0](?=\d{3}\b)','',t.replace(',','.'))))
# Deux parties du même PDF portent le même nom : l'emballage de la boîte (base officielle) dit laquelle est la sienne. Le n° ne vaut que si la phrase est toujours écrite dans cette partie, et dans elle seule.
EMBALLAGE={'65881230':'fourni en unidose de 0,3 mL','63568112':'stylo unidose prérempli de 0,4 ml contient 40 mg','64844542':'seringue unidose préremplie de 0,4 ml contient 40 mg',
 **{c:'compteur de doses' for c in('60975252','65795468','69898227')}}
def par_emballage(cis,f):
    t=pdf.texte(f).split('\nANNEXE II',1)[0];l=[i for i,x in enumerate(pdf.DEBUT_RCP.split(t)[1:]) if EMBALLAGE[cis] in ' '.join(x.split())]
    return l[0] if len(l)==1 else None
@lru_cache(maxsize=64)
def numero(cis):
    """le RCP de cette boîte dans le PDF. Si son nom y est écrit autrement, n'importe lequel convient quand tous ceux de la marque donnent les mêmes effets."""
    nom,_,f=index()[cis]
    if cis in EMBALLAGE: return par_emballage(cis,f)
    n=pdf.quel_rcp(f,nom)
    if n is not None: return n
    R=pdf.rcps_du_pdf(pdf.texte(f));a=nombres(nom);q=[i for i,x in enumerate(R) if x['texte_61'] and a and any(a<=nombres(y) for y in x['noms'])]
    if len(q)>1: # mêmes doses : la forme les départage
        m=[sum(any(w in y for y in R[i]['noms']) for w in FORMES if w in sans_accents(nom)) for i in q];q=[i for i,x in zip(q,m) if x==max(m)]
    if len(q)==1: return q[0]
    marque=re.sub(r'\W.*','',nom.lower())[:5];q=[i for i,x in enumerate(pdf.rcps_du_pdf(pdf.texte(f))) if x['texte_61'] and any(marque in y for y in x['noms'])]
    if not q: return None
    # à trois lettres près (fautes de frappe, nom du produit), et les mêmes mots de fréquence dans le même ordre
    t=[re.sub('[^a-z0-9]','',''.join(c for c in unicodedata.normalize('NFD',json.dumps(du_rcp(f,i,'4.8'),ensure_ascii=False).lower()) if not unicodedata.combining(c))) for i in q]
    frequences=lambda x:re.findall('tresfrequent|peufrequent|frequent|tresrare|rare|indetermine|inconnue',x)
    return q[0] if all(len(x)>50 and abs(len(x)-len(t[0]))<=3 and frequences(x)==frequences(t[0]) for x in t) else None
def blocs(cis,r):
    f=index()[cis][2];n=numero(cis)
    if n is None: raise ValueError('RCP non rattaché')
    return recoller_titres(du_rcp(f,n,r))
def recoller_titres(o):
    """« Affections du système » | « immunitaire » sur deux rangées (Imraldi) : le titre d'organe est recollé, et ses effets avec"""
    vide=lambda q:not ''.join(q['l']).strip()
    for g,t in o:
        if g!='t': continue
        for a,b in zip(t,t[1:]):
            if len(a)==len(b)>2 and re.search(r'Affections du système$',' '.join(a[0]['l'])) and re.match(r'(?:immunitaire|nerveux)\W*$',' '.join(b[0]['l'])) and vide(b[1]):
                for q,w in zip(a,b): q['l']=q['l']+w['l'] # tout l'ajout suit la fréquence écrite sur la première rangée
                b[:]=[]
        t[:]=[w for w in t if w]
    return o
def douteux(o):
    """il ne reste que les apostrophes d'une police mal lue, ou une rangée d'un tableau n'a pas toutes ses cases"""
    for g,t in o:
        if g=='l':
            if '’ ’ ’' in t: return True
            continue
        large=max((sum(q['c'] for q in w) for w in t),default=0);suite=[]
        for w in t:
            if sum(q['c'] for q in w)+sum(c for _,c in suite)<large: return True
            suite=[(r-1,c) for r,c in suite if r>1]+[(q['r']-1,q['c']) for q in w if q['r']>1]
    return False
def version(f):
    """les documents relus sans leurs fonds blancs (pdf.FONDS), ou par colonnes (pdf.COLONNES), ont leur propre copie"""
    return f'{VERSION}f' if f.parent.name in pdf.FONDS else f'{VERSION}c' if f.parent.name in pdf.COLONNES else str(VERSION)
def du_rcp(f,n,r):
    c=T.D/'blocs'/f'{f.parent.name}-{f.stem}-{n}-{r}-v{version(f)}.json'
    if c.exists():
        o=[tuple(x) for x in json.load(open(c))]
        if o and not douteux(o): return o
        # lu par une ancienne version de pdf.py, avec du texte perdu : on relit, une seule fois
        c=c.with_name(c.name.replace(f'-v{version(f)}.',f'-v{version(f)}b.'))
        if c.exists(): return [tuple(x) for x in json.load(open(c))]
    o=pdf.rubrique(f,n,*RUBRIQUES[r]);c.parent.mkdir(parents=True,exist_ok=True)
    q=c.with_suffix(f'.{os.getpid()}.tmp');json.dump(o,open(q,'w'),ensure_ascii=False);q.rename(c);return o
def excipients(cis):
    nom,_,f=index()[cis]
    c=T.D/'blocs'/f'{f.parent.name}-{f.stem}-{cis}-6.1-v{version(f)}.json'
    if c.exists(): return json.load(open(c))
    t=pdf.excipients(f,nom);c.parent.mkdir(parents=True,exist_ok=True);q=c.with_suffix('.tmp');json.dump(t,open(q,'w'),ensure_ascii=False);q.rename(c);return t
