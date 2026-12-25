# Documents de l'EMA (PDF) : trouve celui d'un médicament français, et en rend les rubriques. Le résultat est gardé dans donnees/blocs/.
import re,json,csv,os,unicodedata
from functools import lru_cache
import telecharger as T,pdf
VERSION=9 # à augmenter quand pdf.py change
RUBRIQUES={'4.1':(r'4\.1\.?\s+Indications',r'4\.2\.?\s+Posologie'),'4.8':(r'4\.8\.?\s+Effets ind[ée]sirables',r'4\.9\.?\s+Surdosage')}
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
@lru_cache(maxsize=64)
def numero(cis):
    """le RCP de cette boîte dans le PDF. Si son nom y est écrit autrement, n'importe lequel convient quand tous ceux de la marque donnent les mêmes effets."""
    nom,_,f=index()[cis];n=pdf.quel_rcp(f,nom)
    if n is not None: return n
    marque=re.sub(r'\W.*','',nom.lower())[:5];q=[i for i,x in enumerate(pdf.rcps_du_pdf(pdf.texte(f))) if x['texte_61'] and any(marque in y for y in x['noms'])]
    if not q: return None
    # à trois lettres près (fautes de frappe, nom du produit), et les mêmes mots de fréquence dans le même ordre
    t=[re.sub('[^a-z0-9]','',''.join(c for c in unicodedata.normalize('NFD',json.dumps(du_rcp(f,i,'4.8'),ensure_ascii=False).lower()) if not unicodedata.combining(c))) for i in q]
    frequences=lambda x:re.findall('tresfrequent|peufrequent|frequent|tresrare|rare|indetermine|inconnue',x)
    return q[0] if all(len(x)>50 and abs(len(x)-len(t[0]))<=3 and frequences(x)==frequences(t[0]) for x in t) else None
def blocs(cis,r):
    f=index()[cis][2];n=numero(cis)
    if n is None: raise ValueError('RCP non rattaché')
    return du_rcp(f,n,r)
def du_rcp(f,n,r):
    c=T.D/'blocs'/f'{f.parent.name}-{f.stem}-{n}-{r}-v{VERSION}.json'
    if c.exists(): return [tuple(x) for x in json.load(open(c))]
    o=pdf.rubrique(f,n,*RUBRIQUES[r]);c.parent.mkdir(parents=True,exist_ok=True)
    q=c.with_suffix(f'.{os.getpid()}.tmp');json.dump(o,open(q,'w'),ensure_ascii=False);q.rename(c);return o
def excipients(cis):
    nom,_,f=index()[cis]
    c=T.D/'blocs'/f'{f.parent.name}-{f.stem}-{cis}-6.1-v{VERSION}.json'
    if c.exists(): return json.load(open(c))
    t=pdf.excipients(f,nom);c.parent.mkdir(parents=True,exist_ok=True);q=c.with_suffix('.tmp');json.dump(t,open(q,'w'),ensure_ascii=False);q.rename(c);return t
