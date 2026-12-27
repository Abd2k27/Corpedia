# Lit la rubrique 4.8 des RCP : organe, fréquence, effet. Ce qui n'est pas compris est mis « de côté », jamais deviné.
# Usage : python extraction/extraire.py <dossier Excipedia> [v]
import csv,sys,re,json,unicodedata
from html.parser import HTMLParser
from pathlib import Path
R=Path(sys.argv[1]);S=Path(__file__).parent;sys.path.insert(0,str(R))
from excipedia.parsing import decoder_rcp
import jeu
E=jeu.dernier(R) # le jeu officiel le plus récent
def norm(t):
    t=unicodedata.normalize('NFD',t.lower().replace('œ','oe').replace('’',"'").replace('˂','<').replace('˃','>'));return ' '.join(''.join(c for c in t if not unicodedata.combining(c)).replace('‑','-').split())
def c1(t): return re.sub('[\x80-\x9f]',lambda m:m.group().encode('latin1').decode('cp1252','ignore'),t)
P=r"(?:affections?|troubles?|effets?|reactions?|anomalies|manifestations|systeme|atteintes?)\b[^:.]{0,25}?"
ORG=[('grossesse',r'gravid|puerper|perinatal'),('congenital',r'congenita(?:l|ux)'),('infections',r'^infections?\b'),('tumeurs',r'^neoplasmes?\b|^tumeurs?.*(?:benign|malign)|^tumeurs?$'),
('sang',r'systeme sanguin|hematolog|circulation sanguine|^(?:affections?|troubles?) du sang|sanguines? et lymph|systeme lymphatique'),('immunite',r'immunitaire|^reactions? d\'hypersensib|^hypersensibilite$'),('hormones',r'endocrin'),
('metabolisme',r'metabolisme|nutrition'),('psychisme',r'psychiatri|psychique'),('nerfs',r'systeme nerveux|neurolog'),('yeux',r'oculaire|visuel|ophtalm|troubles? de la vue|des yeux'),
('oreilles',r"oreille|auditi|auriculaires? et|labyrinth"),('coeur',r'cardiaque|cardio'),('vaisseaux',r'vasculaire'),('poumons',r'respiratoire|thoracique'),
('digestif',r'gastro|digesti'),('foie',r'hepat'),('peau',r'peau|cutane|dermatolog'),('muscles',r'muscul|squelett'),('reins',r'\brein|renal|renaux|urinaire'),
('reproduction',r'reproduct|\bsein'),('general',r'generaux|generales?\b|site d\'admin'),('examens',r'^investigations?|^explorations?|^examens?|biologiques'),('blessures',r'^lesions?,? |^blessures?,|^actes medicaux|^circonstances sociales')]
TITRE3={'enquetes':'examens','parametres biologiques':'examens','affections de la vision':'yeux','troubles sanguin et du systeme lymphatique':'sang',"trouble de l'etat general et reaction au site d'application":'general','modifications des parametres biologiques':'examens',"troubles de l'appareil genital":'reproduction','au plan biologique':'examens','procedures medicales et chirurgicales':'blessures','neoplasmes benins':'tumeurs','anomalie de la peau et du tissu sous-cutane':'peau'}
# colonne « Classe d'organe » écrite en un mot (Alevetabs) : seulement dans un tableau qui l'annonce
COURT=[(r'systeme immunitaire','immunite'),(r'sang','sang'),(r'psychiatrique','psychisme'),(r'nerveux','nerfs'),(r'yeux','yeux'),(r'oreille et labyrinthe','oreilles'),(r'cardiaque','coeur'),(r'vasculaire','vaisseaux'),(r'respiratoire','poumons'),(r'gastro-intestinale?','digestif'),(r'hepatobiliaires?','foie'),(r'tissue? cutanee?s et sous-cutanee?s','peau'),(r'renal et urinaire','reins'),(r'congenital','congenital'),(r'reproduction','reproduction'),(r'investigation','examens')]
def court(t): return next((o for r,o in COURT if re.fullmatch(r,norm(t).strip(' .:'))),None)
# première colonne d'un tableau dont l'en-tête donne les fréquences : « Psychiatrie », « Cœur », « Système Nerveux Central »
COLONNE1=[(r'manifestations neuro','nerfs'),(r'manifestations respiratoires','poumons'),(r'manifestations cutanees','peau'),(r'manifestations vasculaires','vaisseaux'),(r'maladies et symptomes du systeme immunitaire','immunite'),(r'anomalies des examens paracliniques','examens'),(r'au niveau oculaire','yeux'),(r'reactions cutanees et des tissus','peau'),(r'psychi|troubles mentaux','psychisme'),(r'uro-genital','reins'),(r'bilan biologique','examens'),(r'manifestations generales','general'),(r'traumatisme','blessures'),(r'voie gastro','digestif'),(r'injections et infestations','infections'),(r'(?:systeme )?nerveux|neurolog','nerfs'),(r'(?:systeme |appareil )?(?:cardio|cardiaque)|coeur$','coeur'),(r'(?:systeme |appareil )?(?:gastro|digesti)','digestif'),(r'(?:systeme |appareil )?(?:renal|urinaire)|reins?$','reins'),
 (r'(?:etat )?general$|generaux$','general'),(r'systeme immunitaire|immunologi','immunite'),(r'(?:systeme |appareil )?auditif|oreilles?\b','oreilles'),(r'(?:systeme |appareil )?respiratoire','poumons'),(r'(?:systeme |appareil )?(?:cutane|dermato)|peau\b','peau'),(r'(?:systeme |appareil )?(?:musculo|osteo)|muscles?$','muscles'),
 (r'(?:systeme )?(?:hemato|sang)','sang'),(r'(?:systeme |appareil )?hepat|foie$','foie'),(r'(?:systeme )?vasculaire|vaisseaux$','vaisseaux'),(r'yeux$|oculaires?\b|vision$','yeux'),(r'metaboli','metabolisme'),(r'(?:systeme )?endocrin','hormones'),(r'(?:systeme |appareil )?(?:genital|reproduc)','reproduction')]
def colonne1(t):
    n=re.sub(r'\s*-\s*','-',norm(t).strip(' .:*'))
    return organe(t) or (next((o for r,o in COLONNE1 if re.match(r,n)),None) if len(n)<75 else None)
def organe(l):
    n=re.sub('^a ffections','affections',norm(l).strip(' :.*·-–')) # « A ffections » (Trazimera)
    n=re.sub(r'^affectations? (?=du|de|hema|card|psy|resp|gastro|ocul|vasc|hepa|endo|musc)','affections ',n);n=re.sub(r'(?<=hemato)-(?=logique)|(?<=gastro)-(?=intest)','',n).replace('nerveu ','nerveux ');n=re.sub('nerveu$','nerveux',n).replace('occulaire','oculaire') # « Affectations du système immunitaire », « Troubles occulaires »
    n=re.sub(r'\bs[iy]s?[ty]\w{0,2}eme\b','systeme',n);n=re.sub(r'(?<=systeme )(?:neveux|nervex|nerveaux|nerveuse?)\b','nerveux',n);n=n.replace('psychriatri','psychiatri').replace('pyschiatri','psychiatri') # « Affections du sytème nerveux »
    if TITRE3.get(n): return TITRE3[n]
    if len(n)>125 or ':' in n or l.strip().endswith(';'): return None
    if not re.match(r"(?:affections?|troubles?|problemes?|effets?|infections?( et infestations?)?$|infections? (?:et|and)|tumeurs?|neoplasmes? (?:benin|malin)|investigations?|explorations?|examens?|lesions?|blessures?, |circonstances sociales$|actes medicaux|hypersensibilite$|anomalies? (?:du|des)|grossesse|(?:dermatologiques?|respiratoires?|generales?|hepatiques?|hematologiques?)$)",n): return None
    if re.search(r'effets indesirables|fréquen',n): return None
    for k,r in ORG:
        if re.search(r,n): return k
    if re.search(r'\w-\w',n): return organe(n.replace('-','')) # « Affections endocri-niennes » : mot coupé en fin de ligne
FQ=[('tres frequent',r'tres (?:frequent(?:e|s|es)?|frequemment)'),('peu frequent',r'peu ?(?:frequent(?:e|s|es)?|frequemment)'),('frequent',r'(?:frequent(?:e|s|es)?|frequemment)'),('tres rare',r'tres rare(?:s|ment)?'),('rare',r'rare(?:s|ment)?'),
('indeterminee',r'(?:de )?(?:frequence )?(?:indeterminee?s?|inconnue?s?|ne pouvant etre determinee|non determinee?s?|non connue?s?)(?: frequence)?')]
PAR=r"\s*(?:\((?:[^()]|\([^()]*\))*\)|\(\s*[≥≤<>][^()a-z]*(?:a|et)?[^()a-z]*$|[≥<>][^:a-z]*(?:a|et|jusqu'a)?[^:a-z]*)?"
TITRE2=[(r"general$",'general'),(r"systeme hemato",'sang'),(r"systeme cutane",'peau'),(r"systeme respiratoire",'poumons'),(r"systeme nerveux",'nerfs'),(r"systeme endocrin",'hormones'),(r"vision$",'yeux')]
def titre2(t): return organe(t) or next((o for r,o in TITRE2 if re.match(r,norm(t).strip(' .:·-'))),None)
def freq(l,debut=True):
    """(fréquence, reste) si la ligne commence par une fréquence suivie de « : » ou seule."""
    l=re.sub(r"(?<=[A-Za-zé][ts])\s?\d{1,2}(?:\s*,\s*\d{1,2})*\s*$",'',l) # appels de note : « Fréquent1, 3, 5 »
    n=norm(l)
    for k,r in FQ:
        m=re.match(r'[·\-–*\s]*'+r+r"(?:\s*[*†‡]+(?=\s*(?::|$)))?"+PAR+r"\s*(?:[:–]|-\s|$)",n)
        if m:
            i=l.find(':'); 
            reste='' if m.end()>=len(n) else re.split(r'[:–]|\s-\s',l,maxsplit=1)[-1] if '(' not in n[:m.end()] else l[len(l)-len(n)+m.end():] if len(l)==len(n) else l[m.end():]
            return k,reste.strip()
# « Fréquent constipation, nausées » : deux-points oublié. La fréquence a sa majuscule et n'est pas le début d'une phrase (« Rares cas de… »)
COLLE=re.compile(r"(?:[·•\-–]\s*)?((?:Très |Peu )?(?:[Ff]réquente?s?|[Rr]ares?)|Fréquence indéterminée|Indéterminée?)\s+(?!cas\b|cependant|mais\b|et\b|ou\b|chez\b|avec\b|dans\b|lors\b|à\b|épisodes?\b|réactions?\b|que\b|sous\b)(?=[a-zéèàœA-ZÉŒ]{4})")
ORDRE=['tres frequent','frequent','peu frequent','rare','tres rare','indeterminee']
DOUBLE=re.compile(r'\W*tres rares?\s*(?:,|/|ou\b|et\b|\(|-|\s)*(?:de )?(?:frequence )?indeterminee?s?\W*$')
def plusieurs(t):
    """« Peu fréquent/rare », « Rare / Très rare (expérience…) » : les fréquences d'un même titre de colonne, la plus haute d'abord"""
    n=re.sub(r'\([^()]*\)?','',norm(t)).strip(' .:*#')
    m=re.fullmatch(r"((?:tres |peu )?(?:frequent|rare)e?s?)\s*(?:/|,|\bou\b|\bet\b|\s)\s*((?:tres |peu )?(?:frequent|rare)e?s?)",n)
    return sorted({freq(x)[0] for x in m.groups()},key=ORDRE.index) if m else []
def seule(t):
    """la fréquence, si la case ne contient que ça ; « Très rare, fréquence indéterminée » compte comme indéterminée, pour ne pas rassurer à tort"""
    if DOUBLE.match(norm(t)): return 'indeterminee'
    t=re.sub(r'(?i)^(?:EI|(?:effets indésirables|(?:fréquence des )?termes? préférentiels?(?: meddra)?|fréquence)\s*[:–-]?)\s+(?=(?:très |peu )?(?:fréquent|rare)s?|(?:fréquence )?indéterminée)','',t.strip()) # « EI peu fréquents », « Terme préférentiel MedDRA Fréquence indéterminée »
    t=re.sub(r'(?i),?\s*y compris (?:les )?cas isolés','',t);t=re.sub(r'^T rès ','Très ',t).replace('intéderminée','indéterminée') # « Très rares, y compris cas isolés (< 1/10.000) »
    t=re.sub(r'(?i)^((?:fréquence )?indéterminée?)\s*(?:[a-z*]|:|après (?:la )?(?:mise sur le marché|commercialisation))?\s*(?:\((?:ne |voir )[^()]*\)?)?$',r'\1',t) # « Fréquence indéterminée a (ne peut pas être estimée…) », « Indéterminé (voir rubrique 4.4) »
    t=re.sub(r"^\W*(?:effets|év[ée]nements) ind[ée]sirables (?=(?:tr[èe]s |peu )?(?:fr[ée]quent|rare)|de fr)",'',t.strip(),flags=re.I) # « Effets indésirables peu fréquents (> 1/1000, < 1/100) »
    if len(m:=plusieurs(t))>1: return m[0]
    t=re.sub(r'(?i)\bde\s+(?=[≥<])','',t);t=re.sub(r'(?i)^fréquence\s+(?=(?:très |peu )?(?:fréquent|rare))','',t.strip());t=re.sub(r'(?i)\s*/?\s*cas isolés(?=\s*(?:\(|$))','',t);t=re.sub(r'(?i)\s*,?\s+(?:y compris|incluant)\s.*isolée?s\W*$','',t)
    n=norm(t)
    if re.search(r'\(?frequence (?:indeterminee|inconnue)\)?$',n) and re.match('experience|depuis|apres|pharmaco',n): return 'indeterminee'
    if re.match(r'(?:de )?frequence indeterminee \((?:ne |frequence )[^()]*$',n): return 'indeterminee'
    t=re.sub(r'(?i)\s+(?:sévère et/ou mettant en jeu|y compris cas isolés).*$','',re.sub(r',(?=\s*y compris cas)','',t)) # capécitabine, tamsulosine
    if not freq(t) or freq(t)[1]: t=re.sub(r"(?<=[a-zé])\s*:?\s*[^A-Za-zé]*\d\s*/\s*\d[^A-Za-zé]*(?:à[^A-Za-zé]*)?$",'',t) # signe ≥ illisible
    t=re.sub(r"(?<=\))[a-z]$|\s+tous grades$",'',t,flags=re.I);t=re.sub(r'^Fréqence','Fréquence',t)
    f=freq(re.sub(r'\s*[*†‡§#¹²³°]+\s*$|(?<=[a-zé])\d{1,2}$','',t.strip()));return f[0] if f and not f[1] else None
STOP=re.compile(r'declaration des effets indesirables')
HORS=re.compile(r"^(population pediatrique|description (?:de|d'|des)|autres? populations?|populations? particuli|chez l'enfant|enfants?\b.{0,40}$|informations? (?:compl|suppl)|sujets? ages|effets? de classe)")
COUPEE=re.compile(r'(?:frequence|tres|peu)$');FIN_FREQ=re.compile(r'(?:indeterminee?|frequente?s?|rares?)\W*$')
def coupee(a,b):
    """« Peu / fréquent », « Fréquence / indéterminée » ; mais « Fréquence / Fréquent » est un titre de colonne suivi de sa première case"""
    a,b=norm(a),norm(b);return bool(COUPEE.match(a) and FIN_FREQ.match(b)) and (a=='frequence')==b.startswith('indeterminee')
# « Diarrhée Rare : augmentation de l'amylasémie », « apathieFréquence indéterminée : … » : la majuscule et les deux-points ouvrent une autre fréquence
MILIEU=re.compile(r"(?<=[a-zéèàœ)\]*.,;\d])\s*(?<!Très)(?<!Très )(?<!Peu)(?<!Peu )(?=(?:(?:Très |Peu )(?:fréquent|rare)e?s?|Fréquente?s?|Rares?|(?:De f|F)réquence indéterminée|Indéterminée)\s*(?:\([^()]*\)\s*)?:\s*\S)")
def recoller(l):
    """case de tableau : « Fréquence / indéterminée » écrit sur deux lignes ne fait qu'un ; « …appétit. Fréquent : … » en fait deux"""
    o=[]
    for x in l:
        if o and COUPEE.match(norm(o[-1])) and FIN_FREQ.match(norm(x)): o[-1]+=' '+x
        else: o+=[z for y in re.split(r'(?<=[a-zé)]\.)\s+(?=(?:(?:Très |Peu )?(?:[Ff]réquent|[Rr]are)s?|Fréquence indéterminée|Indéterminée)\s*:)',x) for z in MILIEU.split(y) if z.strip()]
    return o
class P1(HTMLParser):
    BL={'p','li','br','div','h1','h2','h3','h4','h5','h6','ul','ol'}
    def __init__(s): super().__init__(convert_charrefs=True); s.out=[];s.buf='';s.t=[]
    def flush(s):
        x=' '.join(s.buf.split());s.buf=''
        if not x: return
        if s.t and s.t[-1]['cell'] is not None: s.t[-1]['cell']['l'].append(x)
        elif s.t: pass
        else: s.out+=[('l',y) for y in MILIEU.split(x) if y.strip()]
    def handle_starttag(s,g,a):
        a=dict(a)
        if g in s.BL: s.flush()
        elif g=='table': s.flush(); s.t.append({'rows':[],'cell':None})
        elif g=='tr' and s.t: s.flush(); s.t[-1]['cell']=None; s.t[-1]['rows'].append([])
        elif g in('td','th') and s.t:
            s.flush(); n=lambda k:int(a.get(k) or 1) if str(a.get(k) or 1).isdigit() else 1
            c={'l':[],'r':n('rowspan'),'c':n('colspan')}; s.t[-1]['cell']=c
            if not s.t[-1]['rows']: s.t[-1]['rows'].append([])
            s.t[-1]['rows'][-1].append(c)
    def handle_endtag(s,g):
        if g in s.BL or g in('td','th'): s.flush()
        if g in('td','th') and s.t:
            if s.t[-1]['cell']: s.t[-1]['cell']['l']=recoller(s.t[-1]['cell']['l'])
            s.t[-1]['cell']=None
        if g=='table' and s.t:
            s.flush(); t=s.t.pop()
            if s.t: # tableau imbriqué : ses lignes vont dans la cellule
                pass
            s.out.append(('t',t['rows']))
    def handle_data(s,d): s.buf+=d
def grille(rows):
    g={};H=len(rows)
    for i,r in enumerate(rows):
        j=0
        for c in r:
            while (i,j) in g: j+=1
            for a in range(c['r']):
                for b in range(c['c']):
                    if i+a<H: g[(i+a,j+b)]=(c,a==0 and b==0)
            j+=c['c']
    W=max((j for _,j in g),default=-1)+1
    return [[g.get((i,j),({'l':[],'r':1,'c':1},False)) for j in range(W)] for i in range(H)]
# « Somnolence Sensation vertigineuse » : la majuscule au milieu d'un texte commence un autre effet, sauf un nom propre ou un nom de maladie écrit tout en majuscules
COLLES=re.compile(r"(?<=[a-zéèû)])(?<!\b[Dd]e)(?<!\b[Dd]u)(?<!\b[Ll]e)(?<!\b[Ll]a)(?<!\b[Dd]es)(?<!\bet)(?<!\bou)(?<!\bpar)(?<!\bavec)(?<![Gg]amma)(?<!\bau)(?<!\btype)(?<!yndrome)(?<!aladie)(?<!\bdit)\s+(?!Stevens|Johnson|Lyell|Quincke|Raynaud|Kounis|Parkinson|Hodgkin|Crohn|Cushing|Barr|Kaposi|Merkel|Henoch|Sch|Exanth|Aig|G[ée]n[ée]ralis|[EÉ]ryth[ée]mateu|[EÉ]pidermique|Toxique|Enzymes|Glutamyl|Neurol|M[ée]dic|Normalized|International|Respirat|Indésir|[EÉ]osino|Symptômes|Systémiques|Trans(?:f|am)|Globuline|Amino|Repos|Sans\b|Tubulo|Hépatocell|Musculaire|Ventriculaire|Ischémique|Sérotonin|Malin|Neuropathique|Steven|Cutané|Bulleu|Tox|Aigu|Chroni|Polymorphe|Tumoral|Organe|Classe|Centra|Sévère|Virus)(?=[A-ZÉŒ][a-zéèàœ]{4,})")
def couper(t):
    if COLLES.search(t) and len(t)<400 and not VERBE.search(norm(re.sub(r'\([^)]*\)','',t))): # jamais dans une phrase rédigée
        d=0;m=''
        for i,ch in enumerate(t): # hors parenthèses seulement
            d+=(ch=='(')-(ch==')');m+=' ' if d>0 else ch
        for q in reversed(list(COLLES.finditer(m))): t=t[:q.start()]+', '+t[q.end():]
    r=[];b='';d=0
    for ch in t:
        if ch=='(':d+=1
        if ch==')':d=max(0,d-1)
        if ch in ',;·•' and d==0: r.append(b);b=''
        else:b+=ch
    r.append(b)
    r=[re.sub(r'(?<=[a-zé)])\s+o$','',x).strip(' .:*-–\u00a0') for x in r if re.search('[a-z]{3}',norm(x))]
    o=[]
    for x in r: # « du poignet », « incluant… » : suite de l'effet précédent
        if o and re.match(r"(?:du|de la|des|de l'|d'|et|ou|incluant|notamment|principalement|parfois|dont|y compris|telles?|tels?)\b",norm(x)): o[-1]+=', '+x
        else: o.append(x)
    return o
VERBE=re.compile(r"\b(?:ont ete|a ete|peut|peuvent|sont|est|etaient|etait|doit|doivent|surviennent|survient|disparaiss\w+|necessit\w+|observe\w*|rapporte\w*|voir rubriques?.*\bet\b.*\bvoir|il s'agit|incluent|chez les patients|comme avec|en cas de|ces|cette)\b")
def lignes(c):
    o=[];L=c[0]['l'];pop=None
    if any(POP.match(l) for l in L): # « (Enfants) / Leucémie » : la population vaut pour les lignes qui suivent
        for l in L:
            if m:=POP.match(l): pop=m[1].lower()
            else: o.append(f"{l.rstrip(' ,;')} ({pop})" if pop else l)
        return o
    for l in L:
        if o and coupee(o[-1],l): o[-1]+=' '+l # « Peu / Fréquent » : sans cela, l'effet passait pour fréquent
        elif o and re.match('[a-zéèàœ]',l) and seule(o[-1]) and len(l)>3: o.append(l) # « Fréquent / faiblesse musculaire » : la fréquence est seule sur sa ligne
        elif o and re.match('[a-zéèàœ(]',l) and not (freq(l) and freq(l)[1]): o[-1]+=' '+l # « peu fréquent : syncope » n'est pas la suite de la ligne d'avant
        else: o.append(l)
    return o
# une consigne n'est pas un effet : « Leur survenue impose l'arrêt immédiat… »
CONSIGNE=re.compile(r"\bimpos\w+ l'arret|(?:doit|doivent|devra|pourra|peut) etre (?:definitivement )?(?:reintroduit|arrete)")
PROSE=re.compile(VERBE.pattern.replace('chez les patients|',''))
# phrase rédigée malgré les apparences : elle commence par un article ou parle de fréquence
REDIGE=re.compile(r"^\W*(?:l[ea]s?|l'|ce|ceci|cela|ces|il|elle|lors|dans|une?|exceptionnellement|chez)\b|frequence|justifie|susceptible|devront|inclut\b|semble")
NOTE=re.compile(r"^\W*(?:[a-z] )?(?:(?:le|les) termes? )?inclut\b|\btermes?\b.*\binclu(?:t|ent)\b|^\W*(?:l['’ ]|la |le |les |« ?).{3,120}\binclu(?:t|ent)\b")
CHIFFRE=re.compile(r"\W*(?:\d[\d\s.,]*(?:\(\W*[\d\s.,]+%?\W*\)|%)?|(?:<|>|≤|≥)\s*[\d.,]+\s*%?|\(\W*[\d.,]+\s*%?\W*\)|-|–|—|ne|na|nr)\W*$")
def cf_seule(g,tx): return any(norm(tx(c)).startswith('frequence') for c in g[0])
def sans_chiffres(g,tx):
    """« Peu fréquent | Rhinite | 3 (0,9 %) | 3 (1,2 %) » : la fréquence est écrite en mots, les colonnes de chiffres (dont celle du placebo) ne servent pas. Sans ce mot, on n'y touche pas."""
    L=len(g[0]);ote=[]
    for j in range(L):
        v=[norm(tx(r[j])) for r in g if tx(r[j]) and r[j][0]['c']<L-1 and not any(r[k][0] is r[j][0] for k in range(L) if k!=j and k not in ote and k<j)]
        ch=[x for x in v if CHIFFRE.match(x) and re.search(r'\d',x)]
        if len(ch)>=3 and len(ch)+sum(bool(CHIFFRE.match(x) or freq(x)) for x in v if x not in ch)>=len(v)-3 and len(ch)>=.6*len(v) and not any(seule(tx(r[j])) for r in g[:3] if not organe(tx(r[0]))): ote.append(j)
    reste=[j for j in range(L) if j not in ote]
    if not ote or len(reste)<2: return g
    mots=sum(any(r[j][1] and (seule(tx(r[j])) or freq(tx(r[j]))) for j in reste) for r in g)
    if mots<3: return g
    n=[]
    for i,r in enumerate(g):
        vus=set();l=[]
        for j in reste:
            c,p=r[j];deb=any(r[k][0] is c and r[k][1] for k in range(L));l.append(({**c,'c':sum(r[k][0] is c for k in reste)},deb and id(c) not in vus));vus.add(id(c))
        if any(r[j][1] and 'indeterminee' in norm(tx(r[j])) for j in ote): # « Très rare | Rhabdomyolyse | fréquence indéterminée » : le document se contredit, on ne rassure pas à tort
            l=[({**c,'l':['Fréquence indéterminée']},d) if d and c['r']==1 and seule(' '.join(c['l'])) in('rare','tres rare') else (c,d) for c,d in l]
        n.append(l)
    return n
POP=re.compile(r"\(\s*((?:adultes?|enfants?|adolescents?|nourrissons?|nouveau-nés?)(?:(?:,| et| ou)* (?:adultes?|enfants?|adolescents?|nourrissons?))*)\s*\)\W*$",re.I)
def condition(q):
    m=re.search(r"\(([^()\d≥<>][^()≥<>]*[a-zé]{4}[^()≥<>]*)\)",q)
    return f' ({m[1].strip()})' if m and re.match('enfant|adult|adolesc|nourr|nouveau|chez|patient|femme|homme|prema',norm(m[1])) else ''
def paires(fl,el,s):
    """une fréquence par ligne, un effet par ligne, dans le même ordre ; « Fréquent (enfants de moins de 2 ans) » garde sa condition"""
    for q,l in zip(fl,el):
        m=re.search(r"\(([^()\d≥<>][^()≥<>]*[a-zé]{4}[^()≥<>]*)\)",q);d=len(s.e);s.f=freq(q)[0] if freq(q) else seule(q);s.effets(l)
        if m and not re.search('estim|determin|donnee',norm(m[1])):
            for e in s.e[d:]: e['effet']+=f' ({m[1].strip()})'
RENVOI=re.compile(r"\W*(?:[a-z\d] )?(?:voir (?:egalement |aussi )?(?:la |les )?rubriques?|abreviations?\b|base(?:e?s)? sur|pour l.{3,40} voir ci|classes? de systemes?(?: d'organes?)?\W*$|frequence et effets? ind|frequence\W*$|termes? prefer\w*\W*$)")
SOUS=[(r"cutanee?s?|de la peau",'peau'),(r"renales?",'reins'),(r"hepatiques?",'foie'),(r"hematologiques?|sanguine?s?(?: et (?:du systeme )?lymphatiques?)?",'sang'),
 (r"(?:de l'|du )?(?:appareil locomoteur|muscles? squelettiques?)|musculaires?|musculo-?squelettiques?",'muscles'),(r"allergiques?|immuno-?allergiques?|immunologiques?|d'hypersensibilite|de sensibilisation|du systeme immunitaire",'immunite'),
 (r"digesti(?:f|ve)s?|gastro-?intestinale?s?",'digestif'),(r"oculaires?|de l'oeil|de la vision",'yeux'),(r"cardio-?vasculaires?|cardiaques?",'coeur'),(r"neurologiques?",'nerfs'),(r"psych(?:iatr)?iques?",'psychisme'),
 (r"thyroidiennes?|endocriniennes?",'hormones'),(r"metaboliques?",'metabolisme'),(r"sexuel(?:le)?s?",'reproduction'),(r"respiratoires?",'poumons')]
FERME=re.compile(r"usages? (?:locale?|systemique)|administration locale|effets (?:systemiques|neurovegetatifs)|autres effets (?:systemiques.*|secondaires|indesirables?)|troubles sensoriels|manifestations genito-urinaires|liee?s? (?:au|a la|a l'|aux) ?[a-z' -]{3,40}|effets indesirables lies (?:au|a la|a l'|aux) ?[a-z' -]{3,40}")
def sous_titre(l):
    """« Manifestations cutanées : », « USAGE LOCAL » : (organe, vrai) ; un sous-titre sans organe ferme le précédent, on ne range plus la suite dedans"""
    y=l.strip(' ·-•–\t*');n=re.sub(r'[\s*]+$','',norm(y));deux=n.endswith(':');n=n.rstrip(' :*')
    if len(n)>75 or not(deux or y.isupper()): return None
    if m:=re.fullmatch(r"(?:troubles?|manifestations?|atteintes?|effets?(?: indesirables)?|reactions?|affections?|muscles? squelettiques?)(?: (.+))?",n):
        q=m[1] or n
        for r,o in SOUS:
            if re.fullmatch(r,q): return o,True
    return (None,True) if FERME.fullmatch(n) else None
class M:
    def __init__(s): s.o=None;s.f=None;s.hors=False;s.desc=False;s.fin=False;s.titres=[];s.e=[];s.cas=[];s.cote=[];s.fg=None;s.ent=None;s.large=False;s.suite=None;s.apres=False;s.enl=0;s.plusieurs=True;s.extra=0;s.muet=False;s.tab=0;s.pdf=False
    def effets(s,t,f=None):
        f=f or s.f
        if RENVOI.match(norm(t)): s.cote.append((None,t));return # note sous le tableau
        if s.pdf: t=re.sub(r'(?:\s+\d[\d ]*\s*\([<\d., %]+\))+\s*$','',t) # « Anémie 918 (61,2) 617 (41,1) »
        # « Affections de la peau : lupus » dans la case des effets : le titre n'est pas un effet
        m=re.match(r"((?:Affections|Troubles) (?:du|de la|de l['’]|des) [^:,(]{4,80}?)\s*:\s*(?=\w)",t)
        if m and organe(m[1]):
            o,s.o=s.o,organe(m[1]);s.titres.append(m[1]);s.effets(t[m.end():],f);s.o=o;return
        # phrases : on garde la première si elle énumère, les phrases rédigées vont de côté
        for rang,ph in enumerate(re.split(r'(?<=[a-zé)*§])\.\s+(?=[A-ZÉŒ])|(?<=[*§])\.\s+',t)):
            m=re.match(r"\W*(?:de |quelques )?(très )?rares cas (?:de |d['’])(?=\w)",ph,re.I);ff=f
            entier=ph
            if m: ff='tres rare' if m[1] else 'rare';ph=ph[m.end():] # la fréquence est dans la phrase
            sans=re.sub(r'\([^()]*(?:\([^()]*\)[^()]*)*\)','',ph)
            m=re.match(r'(.*?)\s*[:–-]\s*([^:]*)$',ph)
            if m and freq(m.group(2).strip(' .')): ff=freq(m.group(2).strip(' .'))[0]; ph=m.group(1); sans=ph
            if NOTE.search(norm(sans)): s.cote.append((s.o,entier));continue # « Le terme inclut… » : note sous le tableau
            if CONSIGNE.search(norm(ph)):
                m=re.match(r"(.{4,}?[a-zé)])\s+(?=(?:Leur|La|Cette) survenue impos)",ph) # point oublié entre l'effet et la consigne
                s.cote.append((s.o,ph[m.end():] if m else entier));s.cas.append((s.o,None if rang or s.apres else f,entier))
                if not m: continue
                ph=sans=m[1]
            # « bronchospasme (des cas ont été identifiés…) » : l'effet est gardé, la longue parenthèse va de côté
            tenu=ff and not REDIGE.search(norm(sans))
            if tenu and len(max(couper(ph) or [''],key=len))>170 and 70>=len(max(couper(sans) or [''],key=len)) and not VERBE.search(norm(sans)): s.cote.append((s.o,entier));ph=sans
            # « acidose chez les patients présentant… » derrière une fréquence écrite : c'est un effet, avec sa condition
            if (PROSE if tenu and (re.match(r'\W*[a-zéèàœ]',ph) or len(ph)<120) else VERBE).search(norm(sans)) or len(max(couper(ph) or [''],key=len))>170: s.cote.append((s.o,entier));s.cas.append((s.o,None if rang or s.apres else f,entier)); continue
            for x in couper(ph):
                if re.match(r'(?:effets indesirables|categories? de frequence)\b|(?:tres |peu )?frequente?s? (?:dans|chez)\b',norm(x)): s.cote.append((s.o,x))
                elif not ff and (m:=re.match(r'(.{4,}?)\s*\(([^()]*)\)$',x)) and seule(m[2]): s.e.append({'organe':s.o,'frequence':seule(m[2]),'effet':m[1]})
                else: s.e.append({'organe':s.o,'frequence':ff,'effet':x,**({'large':1} if s.large and not ff else {})})
    def ligne(s,l):
        if s.fin: return
        s.suite=None
        l=re.sub(r'^o\s+(?=[^\W\d])','',l.strip()); n=norm(l) # « o » est une puce : aucun mot français ne s'écrit ainsi
        if not re.search('[a-z]{3}',n): return
        if STOP.search(n) and len(n)<90: s.fin=True;return
        if re.match(r'>?\s*4\.8',n): s.titres.append(l);return
        # après la liste, « Description de certains effets » ne contient que des explications, même sous des titres d'organe
        if s.e and re.match(r"[·\- ]*description (?:de|d'|des)",n): s.desc=s.hors=True
        if HORS.match(n.strip('·- ')) : s.hors=True; s.o=s.f=None; s.cote.append((None,l)); return
        if s.desc: s.cote.append((None,l));return
        # le résumé en phrases s'arrête ici : ce qu'il citait sans fréquence n'est pas la liste
        if re.match(r"[·\- ]*(?:liste (?:tabulee|des)|tableau (?:recapitulatif|des|resum|repertoriant))[^.]*(?:indesirables?|securite|tolerance)\W*$",n):
            s.cote+=[(None,e['effet']) for e in s.e if e['frequence'] is None];s.e=[e for e in s.e if e['frequence']];s.o=s.f=None;s.hors=False;s.cote.append((None,l));return
        o=organe(l) or ('immunite' if re.match(r"[· ]*reactions? d'hypersensibilite[ .:]*$",n) else None)
        if o: s.titres.append(l);s.o=o;s.f=s.fg;s.hors=False;return
        if re.match(r"[·\-\s]*(autres|pharmacodependance|lies? (?:au|a la|aux)\b.*|donnees (?:d'etudes|post).*)$",n):
            s.titres.append(l)
            if not n.startswith('donnees'): s.o=s.f=None
            return
        if s.hors: s.cote.append((None,l)); return
        if not s.tab and (m:=sous_titre(l)): s.titres.append(l);s.o=m[0];s.f=s.fg;return
        if re.match(r"[·\-\s]*etat depressif a l'arret du traitement",n): s.f=s.fg # corticoïdes : ce tiret vient après « rarement : … », sans fréquence à lui
        f=freq(l)
        if not f and s.o and (m:=COLLE.match(l)) and not VERBE.search(norm(l)): f=freq(m[1])[0],l[m.end():]
        if f:
            if s.o is None: 
                # fréquence d'abord, organe ensuite, ou définition des fréquences
                if f[1]: s.cote.append((None,l))
                else: s.f=f[0]
                return
            s.f=f[0];s.enl=s.o if f[1] else 0
            if f[1]:
                # plusieurs fréquences sur la même ligne
                s.effets(f[1])
            return
        m=re.match(r"([^:]{4,120}?)\s*:\s*(.+)",l)
        if m and (titre2(m[1]) if s.fg else organe(m.group(1))):
            s.titres.append(m.group(1)); s.o=titre2(m[1]); s.f=s.fg; s.hors=False
            g=freq(m.group(2))
            if g: s.f=g[0];s.enl=s.o; s.effets(g[1])
            else: s.effets(m.group(2))
            return
        if s.o is None: s.cote.append((None,l)); return
        s.apres=s.enl==s.o;s.effets(l);s.apres=False
    def table(s,rows):
        if s.fin: return
        g=grille(rows)
        if not g: return
        tx=lambda c:' '.join(c[0]['l'])
        g0=g;g=sans_chiffres(g,tx)
        if g is not g0: s.titres+=[tx(c) for q in g0[:3] for c in q if c[1] and not any(c[0]['l'] is d[0]['l'] for w in g for d in w)]
        # « Tableau 1 : effets observés dans les essais contre placebo » sur toute la largeur : un titre, pas une colonne
        while len(g)>2 and len(g[0])>1 and not any(c[1] and tx(c) for c in g[0][1:]) and re.match(r'tableau \d|effets? indesirables?|evenements? ind',norm(tx(g[0][0]))) and not seule(tx(g[0][0])): s.cote.append((None,tx(g[0][0])));g=g[1:]
        if any('placebo' in norm(tx(c)) for r in g[:3] for c in r): s.cote+=[(None,'[tableau comparé au placebo] '+' | '.join(tx(c) for c in r)) for r in g];s.o=s.f=None;return
        # en-tête sur plusieurs rangées, parfois répété à chaque page : « Fréquent | Peu fréquent | … »
        def morceau(c): return not tx(c).strip() or re.fullmatch(r'(?:tres|peu|frequente?s?|rares?|frequence|indeterminee?s?|inconnue?|\W|x)*(?:\([^)]*\))?\W*',norm(tx(c))) or re.fullmatch(r'\(?[≥≤<>\d][^a-z]*(?:a|et)?[^a-z]*',norm(tx(c))) or re.match(r'classes?\b|systemes? |systeme$|organes?$|\(?meddra\)?$|effets? indesirable',norm(tx(c))) and not organe(tx(c))
        i=0;h=[]
        while i<len(g):
            j=i
            while j<len(g) and all(morceau(c) for c in g[j]): j+=1
            if j-i>=2:
                col={}
                for q in range(len(g[0])):
                    t=[];
                    for r in g[i:j]:
                        # les libellés (« Effets indésirables », « Fréquence » au-dessus de plusieurs colonnes) ne comptent pas
                        if tx(r[q]) and r[q][1] and not re.match(r'classes?\b|systemes? |systeme$|organes?$|\(?meddra\)?$|effets? indesirable',norm(tx(r[q]))) and not(r[q][0]['c']>1 and not seule(tx(r[q]))): t.append(tx(r[q]))
                    col[q]=seule(' '.join(t)) if t else None
                if len({x for x in col.values() if x})>=3: h.append((i,j,col))
            i=max(j,i+1)
        if h and h[0][0]<=1:
            i,j,col=h[0];W=len(g[0]);vide=lambda:({'l':[],'r':1,'c':1},False);NOM={'tres frequent':'Très fréquent','frequent':'Fréquent','peu frequent':'Peu fréquent','rare':'Rare','tres rare':'Très rare','indeterminee':'Fréquence indéterminée'}
            if all(x[2]==col for x in h): 
                e=[({'l':[next((tx(r[q]) for r in g[i:j] if DOUBLE.match(norm(tx(r[q])))),NOM[col[q]])] if col[q] else [],'r':1,'c':1},True) for q in range(W)];hors={k for a,b,_ in h for k in range(a,b)};g=[e]+[r for k,r in enumerate(g) if k not in hors]
        ent=None
        for i,r in enumerate(g[:3]):
            fs={j:seule(tx(c)) for j,c in enumerate(r) if tx(c) and seule(tx(c))}
            if len(set(fs.values()))>=2 and not(r[0][1] and organe(tx(r[0]))) and not(len(r)>2 and any(c[1] and organe(tx(c)) for q in g[:i] for c in q[:1])): ent=(i,fs);break
            # « Classe de systèmes d'organes | Fréquence indéterminée » : une seule colonne d'effets
            if (i==0 or i==1 and not r[0][1]) and len(r)==2 and list(fs)==[1] and re.match(r'\W*(?:classes?|systemes?|classification|soc)\b',norm(tx(r[0]))) and not organe(tx(r[0])): ent=(i,fs);break
        if ent: s.ent=(len(g[0]),ent[1]);s.titres+=[tx(c) for q in g[:ent[0]+1] for c in q if c[1] and len(tx(c))<160]
        elif s.ent and len(g[0])==s.ent[0]>3 and organe(tx(g[0][0])) and not any(seule(tx(c)) for r in g for c in r): ent=(-1,s.ent[1]) # la suite du même tableau, après un changement de page
        # après « Description de certains effets », un autre usage a sa propre liste : organes et fréquences, comme la première
        org=sum(bool(r[0][1] and organe(tx(r[0]))) for r in g);nf=len(ent[1]) if ent else sum(any(c[1] and (seule(l) or freq(l)) for c in r for l in c[0]['l'][:1]) for r in g)
        liste=org>=2 and nf>=2
        if s.desc and liste and s.plusieurs: s.extra+=1;s.desc=None;s.titres+=[tx(c) for r in g[:ent[0]+1 if ent else 1] for c in r if c[1]]
        elif s.desc: s.cote+=[(None,'[tableau hors du tableau principal] '+' | '.join(tx(c) for c in r)) for r in g];return
        if s.tab>=8 and not org and not nf and not s.ent and not any(organe(l) for r in g for c in r[:2] for l in [tx(c),*c[0]['l'][:2],' '.join(c[0]['l'][:2])]): s.cote+=[(None,'[tableau hors du tableau principal] '+' | '.join(tx(c) for c in r)) for r in g];return
        s.hors=False;avant=len(s.e)
        if s.suite and not ent and seule(tx(g[0][0])) and s.o is None: s.o=s.suite # le tableau continue après un changement de page
        if ent:
            i,fs=ent;qual=i>=0 and min(fs)==2 and re.match('formul',norm(tx(g[i][1])));deux={j:(['tres rare','indeterminee'] if DOUBLE.match(norm(tx(c))) else plusieurs(tx(c))) for j,c in enumerate(g[i]) if i>=0 and (DOUBLE.match(norm(tx(c))) or len(plusieurs(tx(c)))>1)}
            for r in g[i+1:]:
                if re.match(r'\s*[*§†]',tx(r[0])): s.cote.append((None,tx(r[0]))); continue
                if sum(c[1] and bool(seule(tx(c))) for c in r)>=2 and all(morceau(c) for c in r): continue
                if s.o is None and s.suite and not tx(r[0]): s.o=s.suite
                if re.fullmatch(r'\W*\d{1,2}\W*',tx(r[0])): s.cote.append((None,' '.join(dict.fromkeys(tx(c) for c in r if c[1] and tx(c)))));continue # notes numérotées
                if qual and r[0][1] and organe(tx(r[0])): s.titres.append(tx(r[0]));s.o=organe(tx(r[0]))
                if qual and s.o and tx(r[1]):
                    s.titres.append(tx(r[1]))
                    for j,c in enumerate(r[2:],2):
                        if j in fs and c[1] and tx(c):
                            s.f=fs[j];d=len(s.e)
                            for l in lignes(c): s.effets(l)
                            for e in s.e[d:]: e['effet']+=f' ({tx(r[1])})'
                    continue
                if 0 in fs and r[0][1] and organe(tx(r[0])): s.titres.append(tx(r[0])); s.o=organe(tx(r[0])); continue
                croix=[j for j in fs if re.fullmatch(r'\W*[x✓✔●•√]\W*\d?',tx(r[j]).strip().lower()) or CHIFFRE.match(norm(tx(r[j]))) and re.search(r'\d',tx(r[j]))]
                c0=r[0]
                if croix and 0 not in fs and min(fs)==2: # « organe | effet | 48 (4,4) sous la fréquence »
                    if c0[1] and organe(tx(c0)): s.titres.append(tx(c0));s.o=organe(tx(c0))
                    c0=r[1]
                if croix and 0 not in fs and c0[1] and tx(c0) and s.o and not organe(tx(c0)): # case cochée sous la fréquence
                    v=sorted({fs[j] for j in croix},key=ORDRE.index);s.f=v[0];d=len(s.e)
                    for l in lignes(c0): s.effets(l)
                    if len(v)>1:
                        for e in s.e[d:]: e['selon']=v
                    continue
                for j,c in enumerate(r):
                    sous={fs[x] for x in range(j,j+c[0]['c']) if x in fs} # fréquence(s) au-dessus de cette case
                    if len(sous)>1 and c[1] and c[0]['l'] and not organe(tx(c)): s.cote.append((s.o,('' if CONSIGNE.search(norm(tx(c))) or c[0]['c']>=len(r) else '[fréquences ambiguës] ')+tx(c)));continue
                    if len(sous)==1 and (j in fs or c[1]):
                        if c[1] and c[0]['l'] and s.o:
                            s.f=min(sous)
                            d=len(s.e)
                            for l in lignes(c): s.effets(l)
                            if k:=[x for x in range(j,j+c[0]['c']) if x in deux]:
                                for e in s.e[d:]: e['selon']=deux[k[0]]
                    elif c[1] and re.search('[a-z]{3}',norm(tx(c))):
                        o=(colonne1(tx(c)) or len(c[0]['l'])>1 and organe(c[0]['l'][0])) if j==0 else organe(tx(c))
                        if o: s.titres.append(tx(c)); s.o=o
                        elif j==0 and s.o and re.match('[a-zéèà]',tx(c)) and len(tx(c))<50 and not c[0]['c']>1: s.titres.append(tx(c)) # « système lymphatique » : fin du titre, à la page suivante
                        else: s.cote.append((None,'[rangée non reconnue] '+tx(c))); s.o=None
        else:
            cf=[j for j,c in enumerate(g[0]) if norm(tx(c)).startswith('frequence') and 'classe' not in norm(tx(c)) and not re.match(r'frequences?\s*:\s*effet',norm(tx(c)))]
            if cf and sum(any(freq(l) and freq(l)[1] or i and seule(r[cf[0]][0]['l'][i-1]) and not seule(l) and not freq(l) for i,l in enumerate(r[cf[0]][0]['l'])) for r in g[1:] if r[cf[0]][1])>.5*sum(r[cf[0]][1] and bool(tx(r[cf[0]])) for r in g[1:]): cf=[]
            deb=0;entete=0
            if any(re.search(r'classe|systeme organe|effets? indesirable',norm(tx(c))) for c in g[0]):
                deb=1;s.titres+=[tx(c) for c in g[0]];q=[tx(c) for c in g[0] if re.search(r'\bn ?= ?\d',norm(tx(c)))]
                if q: s.cote.append((None,'[groupes étudiés] '+' | '.join(q)))
            for r in g[deb:]:
                cel=[c for c in r]
                if re.match(r'\s*voir rubriques? \d',norm(tx(cel[0]))) and len(cel[0][0]['l'])>2 and all(not c[1] or not tx(c) for c in cel[1:]): s.cote+=[(None,l) for l in cel[0][0]['l']];continue # notes numérotées sous le tableau
                if re.match(r'\s*[*§†‡║]',tx(cel[0])) and all(not c[1] or not tx(c) for c in cel[1:]): s.cote.append((None,tx(cel[0])));continue # note sous le tableau
                if any(c[0].get('amb') for c in cel): s.cote.append((None,'[fréquences ambiguës] '+' | '.join(tx(c) for c in cel)));s.o=s.f=None;continue
                a=[(j,c) for j,c in enumerate(cel) if c[1] and len(c[0]['l'])>1 and all(freq(l) and not freq(l)[1] for l in c[0]['l'])]
                if a:
                    j,c=a[0]; suite=cel[j+1] if j+1<len(cel) else None
                    for x in cel[:j]:
                        if x[1] and organe(tx(x)): s.titres.append(tx(x)); s.o=organe(tx(x))
                    if len(a)==2 and a[1][0]==j+1 and j and a[1][0]==len(cel)-1 and cel[j-1][1]: # « par perfusion | par patient » : la plus haute, et on le dit
                        fa,fb=c[0]['l'],a[1][1][0]['l'];av=cel[j-1];el=next((x for x in (av[0]['l'],lignes(av)) if len(x)==len(fa)==len(fb)),None)
                        if el and s.o:
                            if not entete: entete=1;s.cote.append((None,'[usages] '+' | '.join(tx(c) for c in g[0])))
                            for x,y,l in zip(fa,fb,el):
                                v=sorted({freq(x)[0],freq(y)[0]},key=ORDRE.index);s.f=v[0];d=len(s.e);s.effets(l)
                                if len(v)>1:
                                    for e in s.e[d:]: e['selon']=v
                        else: s.cote.append((s.o,'[fréquences ambiguës] '+' | '.join(tx(c) for c in cel)))
                        continue
                    if not suite and j:
                        av=cel[j-1];fl=c[0]['l'];brut=av[0]['l'];tete=organe(brut[0]) if len(brut)>1 else None
                        if tete and av[1]: s.titres.append(brut[0]);s.o=tete;brut=brut[1:]
                        el=next((x for x in (brut,lignes(({'l':brut},True))) if len(x)==len(fl)),None)
                        if av[1] and s.o and el: paires(fl,el,s)
                        elif av[1] and s.o and len({freq(q)[0] for q in fl})==1 and not any('(' in q for q in fl):
                            s.f=freq(fl[0])[0]
                            for l in lignes(({'l':brut},True)): s.effets(l)
                        elif av[1]: s.cote.append((s.o,'[fréquences ambiguës] '+tx(av)))
                        continue
                    el=suite and (suite[0]['l'] if len(suite[0]['l'])==len(c[0]['l']) else lignes(suite)) # lignes coupées au milieu d'un effet : on les recolle avant de compter
                    if el and len(el)==len(c[0]['l']) and s.o:
                        paires(c[0]['l'],el,s)
                    elif suite: s.cote.append((s.o,'[fréquences ambiguës] '+tx(suite)))
                    continue
                pleines=[c for c in cel if c[1] and tx(c)]
                if len(pleines)==1 and len(pleines[0][0]['l'])>2:
                    ls=lignes(pleines[0]);q=[k for k,l in enumerate(ls) if seule(l)]
                    if q and q[-1]<len(ls)-1 and all(b-a>1 for a,b in zip(q,q[1:])) and (any(organe(l) for l in ls[:q[0]]) or s.o or s.suite and q[0]==0):
                        if s.o is None and q[0]==0: s.o=s.suite
                        for l in ls: s.ligne(l)
                        continue
                if cf and len(cel)>2 and len(pleines)==1 and len(s.e)-avant>=8 and not organe(tx(pleines[0])) and pleines[0][0]['c']>=len(cel)-1: s.cote+=[(None,l) for l in lignes(pleines[0])];continue
                c0=cel[0];fl=c0[0]['l'][1:]
                if c0[1] and len(fl)>1 and organe(c0[0]['l'][0]) and all(seule(l) for l in fl) and len(cel)==2 and cel[1][1] and not s.pdf and len(cel[1][0]['l'])==len(fl): # un paragraphe par fréquence, dans le même ordre
                    s.titres.append(c0[0]['l'][0]);s.o=organe(c0[0]['l'][0]);paires(fl,cel[1][0]['l'],s);continue
                if c0[1] and len(c0[0]['l'])>2 and organe(c0[0]['l'][0]) and sum(bool(seule(l)) for l in c0[0]['l'])>1: # une seule fréquence sûre, sinon on ne tranche pas
                    s.titres.append(c0[0]['l'][0]);s.cote.append((organe(c0[0]['l'][0]),'[fréquences ambiguës] '+' | '.join(tx(c) for c in cel)));s.o=s.f=None;continue
                if c0[1] and len(c0[0]['l'])>2 and sum(bool(seule(l)) for l in c0[0]['l'])>1 and any(organe(l) for l in c0[0]['l']):
                    s.titres+=[l for l in c0[0]['l'] if organe(l)];s.cote.append((s.o,'[fréquences ambiguës] '+' | '.join(tx(c) for c in cel)));s.o=organe([l for l in c0[0]['l'] if organe(l)][-1]);s.f=None;continue
                if c0[1] and len(c0[0]['l'])>1 and organe(c0[0]['l'][0]) and seule(c0[0]['l'][-1]):
                    s.titres.append(c0[0]['l'][0]); s.o=organe(c0[0]['l'][0]); s.f=freq(c0[0]['l'][-1])[0]
                    for x in cel[1:]:
                        if x[1]:
                            for l in lignes(x): s.effets(l)
                    continue
                # une fréquence par usage ou par étude (« Fréquent | Peu fréquent* ») : on garde la plus haute, et on le dit
                pf=[seule(tx(c)) if j and tx(c).strip(' -–—*') else None for j,c in enumerate(r)];n0=next((j for j,x in enumerate(pf) if x),0)
                tiret=any(c[1] and re.fullmatch(r'\s*[-–—]\s*',tx(c)) for c in r[n0:]) # « Rare | - | - » : un seul usage concerné
                # « effet | fréquence » : l'effet et sa fréquence sont sur la même rangée, même sans titre de colonne
                paire=any(c[1] and tx(c) and not organe(tx(c)) for c in r[:n0])
                if n0 and sum(x is not None for x in pf)>=(1 if tiret or paire else 2) and all(x or not c[1] or not tx(c).strip(' -–—*') or re.match(r'\W*(?:sans objet|non applicable|non rapporte)',norm(tx(c))) for x,c in list(zip(pf,r))[n0:]):
                    v=sorted({x for x in pf if x},key=ORDRE.index)
                    if deb and not entete and len(v)>1: entete=1;s.cote.append((None,'[usages] '+' | '.join(tx(c) for c in g[0])))
                    if c1:=[tx(c) for c in r[n0:] if c[1] and re.search(r'\([^()\d≥<>]*[a-zé]{4}',tx(c)) and not re.search('estim|détermin|donnée',tx(c))]: s.cote.append((s.o,' : '.join([tx(r[n0-1]),*c1])))
                    for c in r[:n0]:
                        if c[1] and organe(tx(c)): s.titres.append(tx(c));s.o=organe(tx(c))
                        elif c[1] and tx(c):
                            s.f=v[0]
                            for l in lignes(c):
                                d=len(s.e)
                                if s.o: s.effets(l)
                                else: s.cote.append((None,l))
                                if len(v)>1:
                                    for e in s.e[d:]: e['selon']=v
                    s.f=None;continue
                if cf and cf[0]>0 and cf[0]==len(r)-1:
                    fl=r[cf[0]][0]['l'];el=lignes(r[cf[0]-1])
                    if len(fl)>1 and all(seule(q) for q in fl) and r[cf[0]][1]:
                        for j,c in enumerate(r[:-1]):
                            if c[1] and organe(tx(c)): s.titres.append(tx(c));s.o=organe(tx(c))
                        if len(fl)==len(el) and s.o:
                            paires(fl,el,s)
                        else: s.cote.append((s.o,'[fréquences ambiguës] '+tx(r[cf[0]-1])))
                        continue
                    f=tx(r[cf[0]]); 
                    for j,c in enumerate(r[:-1]):
                        if not c[1]: continue
                        o=organe(tx(c)) if j==0 else None
                        if o: s.titres.append(tx(c));s.o=o;s.f=None
                        else:
                            q=freq(f); s.f=q[0] if q else None
                            for l in lignes(c): (s.effets(l) if s.o else s.cote.append((None,l)))
                    continue
                cond=next((condition(tx(c)) for c in cel if seule(tx(c)) and condition(tx(c))),'');d0=len(s.e)
                for j,c in enumerate(cel):
                    if c[1]:
                        if j==0 and deb and court(tx(c)): s.titres.append(tx(c));s.o=court(tx(c));s.f=None;continue
                        if j==0 and re.match(r'(?:et )?(?:du )?tissus? sous.cutane\W*$',norm(tx(c))): s.titres.append(tx(c));continue # titre coupé en deux rangées
                        if (j==0 or j==1 and not tx(cel[0]) or j==1 and not cel[0][1]) and organe(tx(c)): s.titres.append(tx(c)); s.o=organe(tx(c)); s.f=seule(tx(cel[0])) if j==1 and tx(cel[0]) else None; continue
                        if j>0 and s.o:
                            for l in lignes(c):
                                q=freq(l) or (seule(l) and (seule(l),''))
                                if q:
                                    s.f=q[0]
                                    if q[1]: s.effets(q[1])
                                else: s.effets(l)
                            continue
                        for l in lignes(c): s.ligne(l)
                    elif tx(c) and freq(tx(c)) and not freq(tx(c))[1]: s.f=freq(tx(c))[0]
                for e in s.e[d0:] if cond else []: e['effet']+=cond
        mots=[seule(l) for r in g for c in r if c[1] for l in c[0]['l'] if seule(l)];neufs=s.e[avant:]
        if set(mots)=={'indeterminee'} and cf_seule(g,tx) or not mots and len(g[0])<=2 and not s.muet and not any(MOTF.search(norm(tx(c))) for r in g for c in r):
            for e in neufs:
                if e['frequence'] is None: e['frequence']='indeterminee';e['tu']=1
        s.suite=s.o;s.o=s.f=None
        if s.desc is None: s.desc=s.hors=True # après ce tableau, les explications reprennent
TITRES=[('RcpIndicTherap',r'4\.1\.?\s*I\s*ndications'),('RcpPosoAdmin',r'4\.2\.?\s*P\s*osologie'),('RcpEffetsIndesirables',r'4\.8\.?\s*E\s*ffets\s+ind'),('RcpSurdosage',r'4\.9\.?\s*S\s*urdosage')] # la première lettre peut être seule dans sa balise : « P<span>osologie »
def page(cis,docs):
    t=c1(decoder_rcp(fichier(cis,docs).read_bytes())[0])
    for a,r in TITRES:
        if re.search(f'name="?{a}"?[ >]',t): continue
        m=re.search(r'<p[^>]*>\s*(?:<[^>]+>\s*)*'+r.replace(r'\s*',r'(?:\s|&nbsp;|<[^>]+>)*').replace(r'\s+',r'(?:\s|&nbsp;|<[^>]+>)+'),t)
        if m: t=t[:m.start()]+re.sub(r'(<p[^>]*>)',rf'\1<a name="{a}"></a>',t[m.start():],count=1)
    return t
N=S.parent/'donnees/rcp'
def dispo(cis): return (R/'data/brut/rcp'/cis).is_dir() or any((N/cis).glob('*.html'))
def fichier(cis,docs):
    """le document téléchargé par Excipedia, sinon par telecharger.py ; la version annoncée par l'ANSM si on l'a"""
    l=[f for p in(R/'data/brut/rcp'/cis,N/cis) for f in sorted(p.glob('*.html'))]
    return next((f for f in l if cis in docs and f.stem==docs[cis]['sha256'][:16]),l[-1])
TOUTES=re.compile(r"frequences? (?:des effets indesirables |de ces effets |de survenue )?(?:ne peut|ne peuvent|n'est pas|est inconnue|sont inconnues|est indeterminee|sont referencees comme indeterminees)")
COLONNE=re.compile(r"(?:classe de systemes? d'organes ?/ ?terme prefer\w+|ei de (?:tous grades|grades? \d ?- ?\d))$")
PDF=[False] # le document lu vient d'un PDF : une ligne n'y est pas un paragraphe
def lire_blocs(o,plusieurs=True,sec=False):
    k=M();k.sec=sec;k.pdf=bool(o) and len(o[0])>2 or PDF[0];k.plusieurs=plusieurs;o=[(g,y) for g,x in o for y in (re.split(r' o (?=(?:Très |Peu )?(?:[Ff]réquent|[Rr]are)|Fréquence)',x) if g=='l' else [x])]
    # « Fréquents : » puis « Affections cardiaques : … » : la fréquence vaut pour tous les organes qui suivent
    seul=lambda i:o[i][0]=='l' and freq(o[i][1]) and not freq(o[i][1])[1]
    tete=lambda i:i<len(o) and o[i][0]=='l' and (titre2(o[i][1]) or (m:=re.match(r"([^:]{4,120}?)\s*:\s*.",o[i][1])) and titre2(m[1]))
    dabord={i for i in range(len(o)) if seul(i) and tete(i+1)};dabord=dabord if len({freq(o[i][1])[0] for i in dabord})>=3 else set()
    for i,(g,x) in enumerate(o):
        if i in dabord: k.fg=freq(x)[0];k.o=k.f=None;k.hors=False;continue
        # la liste reprend après la description : un organe pas encore vu, suivi d'une fréquence
        if g=='l' and k.desc and not k.fin and organe(x) and i+1<len(o) and o[i+1][0]=='l' and freq(o[i+1][1]) and organe(x) not in {e['organe'] for e in k.e}: k.desc=k.hors=False
        k.large=g=='t' and max((sum(c['c'] for c in r) for r in x),default=0)>2;k.muet=any(a=='l' and MOTF.search(norm(b)) and not re.search('indeterminee|inconnue|ne peu|estim|spontan|commercialis|pharmacovig|evaluer',norm(b)) for a,b in o[max(0,i-2):i]);av=len(k.e);k.ligne(x) if g=='l' else k.table(x)
        if g=='t': k.tab+=sum(e['frequence'] is not None for e in k.e[av:])
        else:
            for e in k.e[av:]: e['texte']=1
    faux=[e for e in k.e if e['frequence'] is None and re.match(r'frequence (?:globale|des evenements|tous)|ctcae',norm(e['effet']))];k.titres+=[e['effet'] for e in faux];k.e=[e for e in k.e if e not in faux]
    # titres de colonnes répétés à chaque page (Imnovid) : ni des effets, ni des phrases à montrer
    k.titres+=[e['effet'] for e in k.e if COLONNE.match(norm(e['effet']))]+[c for _,c in k.cote if COLONNE.match(norm(c))]
    k.e=[e for e in k.e if not COLONNE.match(norm(e['effet']))];k.cote=[c for c in k.cote if not COLONNE.match(norm(c[1]))]
    if len(k.e)>=8 and k.tab>=8:
        apres=[e for e in k.e if e.get('texte') and e['frequence'] is None]
        if k.sec and len(apres)>.05*len(k.e): k.e=[e for e in k.e if e not in apres];k.cote+=[(e['organe'],e['effet']) for e in apres]
    for e in k.e: e.pop('texte',None)
    if k.e and all(e['frequence'] is None for e in k.e) and any(g=='l' and TOUTES.search(norm(x)) for g,x in o[:6]):
        for e in k.e: e['frequence']='indeterminee'
    sans_frequence(k,o)
    return k
MOTF=re.compile(r"\bfrequen(?:t|ce)|\bfrequemm|\brare|exceptionnel|\bisole|\bhabituel|\bparfois|occasionnel|sporadique|quelques cas|%")
def sans_frequence(k,o):
    """le document cite l'effet sous son organe sans dire sa fréquence : on écrit « indéterminée ». Pas si l'effet, ou une phrase qui annonce la liste, en parle"""
    # quelques effets isolés sans fréquence dans un document qui la donne partout ailleurs : mal rangés, on ne tranche pas
    # colonnes sans titre, ou fréquences écrites seules sur leur ligne : le document donne la fréquence, c'est la lecture qui l'a perdue
    if any(e.get('large') for e in k.e) or len({freq(x)[0] for g,x in o if g=='l' and freq(x) and not freq(x)[1] and not re.search('[≥³<>≤]',x)})>=2: return
    if k.fg or not k.e or sum(e['frequence'] is None or 'tu' in e for e in k.e)<.3*len(k.e): return
    for g,x in o:
        if g=='l' and x.strip().endswith(':') and MOTF.search(norm(x)) and not re.search(r'[≥³<>/]|definie?s|selon|classe|frequences? (?:indeterminee|inconnue)|convention',norm(x)) and not freq(x): return
    for e in k.e:
        if e['frequence'] is None and not MOTF.search(norm(e['effet'])): e['frequence']='indeterminee';e['tu']=1
def detachees(o):
    """« T rès fréquent », « C ontractures » : la première lettre détachée du mot, dans un document où cela se répète"""
    if len(re.findall(r'\b(?:T rès|F réquent|P eu fréq)',json.dumps(o,ensure_ascii=False)))<2: return o
    def g(x): return re.sub(r'\b([B-KM-XZÉ]) (?=[a-zéèêô]{3})',r'\1',x) if isinstance(x,str) else type(x)(map(g,x)) if isinstance(x,(list,tuple)) else {k:g(v) for k,v in x.items()} if isinstance(x,dict) else x
    return g(o)
def ge(o):
    """« ³ 1/100 » : le signe ≥ d'une police de symboles"""
    if isinstance(o,str): return re.sub(r'\bF réquen','Fréquen',re.sub(r'³(?=\s*1\s*/)','≥',o))
    return type(o)(map(ge,o)) if isinstance(o,(list,tuple)) else {k:ge(v) for k,v in o.items()} if isinstance(o,dict) else o
def sure(k,o):
    """même exigence que lot.bon : assez d'effets et d'organes, presque tous avec leur fréquence, presque aucun mot perdu"""
    n=len(k.e);perdus=[w for w in controle(k,o) if w not in('etre','peut','terme','prefere')]+[t for _,t in k.cote if t.startswith(('[rangée','[fréquences amb')) and len(t)>30]
    return n>=5 and len({e['organe'] for e in k.e})>=3 and sum(e['frequence'] is not None for e in k.e)>=.95*n and len(perdus)<=3
def couper_fin(o):
    for i,(g,x,*_) in enumerate(o):
        if g!='t': continue
        for j,w in enumerate(x):
            if any(STOP.search(norm(l)) and len(l)<90 for c in w for l in c['l']) and j: del o[i+1:];x[j:]=[];return o
    return o
PCT=re.compile(r'\s*\((?:(?:G ?\d(?:[-/]\d)?|sévères?)\s*:\s*)?[<≤]? ?\d+(?:[.,]\d+)? ?%\)')
def propres(k):
    """le nom de l'effet, sans les puces, les pourcentages ni la fréquence restés collés"""
    for e in k.e:
        t=PCT.sub('',re.sub(r'(?:\s+\d[\d ]*\s*\([<\d.,\s%]+\)){2,}',' ',e['effet'])).strip();t=re.sub(r'^(?:(?:o\s+|[+−]\s*)(?=[A-Za-zÀ-ÿœŒ]{3})|\$\s*)','',t);t=re.sub(r'\$$','',t)
        t=re.sub(r'(?<=[a-zé)]) (?:indéterminée|Peu fréquent)$','',t);t=re.sub(r'atio n\b','ation',t);t=re.sub(r'(?<=[a-zé]) indéterminée (?=de phase|rubriques)',' ',t);t=re.sub(r'^[Aa]insi que (?:la formation de |des |de )?|\s+à une fréquence$','',t)
        t=re.sub(r'(?<=[a-zé]) médiastinales$','',t) # fin du nom de l'organe
        if not re.search('site|point|lieu|voie|réaction|condition',t): t=re.sub(r"(?<=[a-zé]) d[’']administration$",'',t)
        m=re.match(r'(.{4,}?)\s*\((rares?|très rares?)\)$',t)
        if m and (e['frequence'] is None or e['frequence'] in('rare','tres rare')): t=m[1];e['frequence']='tres rare' if m[2][0]=='t' else 'rare';e.pop('deux',None)
        if re.search('[a-zA-Z]{3}',t) and t!=e['effet']: k.titres.append(e['effet']);e['effet']=re.sub(' +',' ',t) # les mots retirés ont été lus, pas perdus
    for a,b in list(zip(k.e,k.e[1:])): # « hémophilie / A acquise », « un sous-type / HLA… », « purpura… / (PTT) » : la suite du nom précédent
        if a['organe']==b['organe'] and re.match(r'A acquise|HLA DR|\((?!SOC)[A-Z]{2,5}\)$',b['effet']): a['effet']+=' '+b['effet'];b['effet']='';b['suite']=1
    k.e=[e for e in k.e if not e.get('suite')]
    x=lambda e:norm(e['effet'])
    jet=[e for e in k.e if re.match(r"\W*(?:termes? prefer|(?:tres |peu )?frequent \(frequence|d.organes meddra|le tableau \d|voir egalement rubrique|pour l.hypocalcemie|tous les patients presentant une anomalie de lab|pour plus d.information|affections gastro-?i? ?ntestinales\W*$|affections (?:gastro-?intestinales|du metabolisme et de la nutrition)\W*$)",x(e))]
    tous={(e['organe'],x(e)) for e in k.e}
    jet+=[e for e in k.e if re.match(r"les |la |le |l['’]",x(e)) and (e['organe'],re.sub(r"^(?:les |la |le |l['’])",'',x(e))) in tous] # « les vomissements (fréquents) » du résumé, déjà dans le tableau
    k.cote+=[(None,e['effet']) for e in jet];k.e=[e for e in k.e if e not in jet];return k
MOTS=re.compile(r"(?<=[a-zéèô).]) (?=(?:Très fréquent|Fréquent|Peu fréquent|Très rare|Rare|Fréquence indéterminée) [A-ZÉŒ][a-zéè])")
def etages(o):
    """PDF : « Fréquent Anémie Peu fréquent Leucopénie » écrit sur une seule ligne"""
    r=[]
    for b in o:
        if b[0]=='l' and r and r[-1][0]=='l' and re.match('Fréquence indéterminée',r[-1][1]) and (m:=re.match(r'indéterminée\W* (?=[a-zé])',b[1])): # le mot « indéterminée », descendu d'une ligne dans sa colonne
            r[-1]=('l',r[-1][1]+' '+b[1][m.end():],*r[-1][2:]);continue
        if b[0]=='l' and MOTS.search(b[1]) and re.match(r'(?:Très |Peu )?[Ff]réquent|(?:Très )?[Rr]are|Fréquence ind',b[1]): r+=[(b[0],x,*b[2:]) for x in MOTS.split(b[1])]
        else:
            if b[0]=='t': # « d’administration Peu fréquent » : la fin du nom de l'organe devant la fréquence
                for w in b[1]:
                    for c in w:
                        for i,l in enumerate(c['l']):
                            if i and (m:=re.match(r"((?:d[’']administration|médiastinales|sous-cutané|systémiques|lymphatique|nutrition|urinaires)) ((?:Très |Peu )?(?:[Ff]réquent|[Rr]are)|Fréquence indéterminée)$",l)): c['l'][0]+=' '+m[1];c['l'][i]=m[2]
            r.append(b)
    return r
def lire_tout(o): return propres(lire_tout0(o))
def lire_tout0(o):
    """les tableaux des autres usages, sauf s'ils se lisent assez mal pour faire douter de tout le document"""
    k=lire_blocs(couper_fin(o))
    if k.extra and not sure(k,o):
        a=lire_blocs(couper_fin(o),False)
        if sure(a,o): return a
    if sum(e['frequence'] is None for e in k.e)>.15*len(k.e): # les phrases autour d'un tableau complet ne sont pas la liste
        a=lire_blocs(o,True,True)
        if sure(a,o): return a
    return k
DIT=r"(?:(?:ont|a) ((?:(?:egalement|aussi|tres|rarement|frequemment|peu|exceptionnellement|occasionnellement|parfois) )*)(?:ete (?:(?:egalement|aussi|tres|rarement|frequemment|peu|exceptionnellement|occasionnellement|parfois) )*(?:rapporte|observe|decrit|signale|notifie|constate)e?s?)|(?:est|sont) (?:egalement )?(?:survenue?s?|apparue?s?)|(?:peut|peuvent) (?:egalement |parfois |rarement )*(?:survenir|apparaitre|etre observee?s?))"
AVANT=r"^\W*(?:(tres rarement|rarement),? )?(?:(?:dans (?:quelques|de rares|de tres rares|certains) cas(?: isoles)?|comme avec [^,]*|(?:depuis|apres) (?:la |sa )?(?:commercialisation|mise sur le marche)),? )?"
CAS=re.compile(AVANT+r"(?:(?:des|de|d'|quelques|l'existence de) ?)?((?:tres )?rares |exceptionnels )?cas (?:isoles |sporadiques )?(?:de |d'|des )(.+?),? "+DIT+r"\b(.*)$")
UNE=re.compile(AVANT+r"(?:(?:une?|des|de la|du|les?|la) |l')()((?!cas\b|autres?\b|effets? (?:indesirable|suivant)|evenements?\b|plupart|majorite|risque|taux|patients?|frequence|syndromes? de sevrage|symptomes?|reactions? suivante).+?),? "+DIT+r"\b(.*)$")
DOUTE=re.compile(r"\bmais\b|toutefois|cependant|bien qu|causalite|relation (?:avec|de cause|causale)|incertain|pas (?:ete|etabli)|\baucune?\b|surdos|intoxication|sevrage|arret|placebo|sans que|\bni\b|\bsi\b|depass|autres? (?:medicament|produit|substance|antibio)|temoin|animal|\brats?\b|souris|\bmeres?\b|\d ?%|compar|contre-indi|meme classe|\bclasse therapeutique")
FIN=re.compile(r",? (?:ces cas etaient |le plus souvent |generalement )?(?:reversibles?|regressi\w+|regressant|disparaissant) (?:a|apres) l'arret.*$|,? ou peu a?pres son arret.*$") # l'effet cesse à l'arrêt : il est bien lié au traitement
SUITE=re.compile(r",? (?:pouvant|necessitant|parfois|dont|avec|surtout|generalement|habituellement|notamment|en particulier|principalement|y compris|incluant|entrainant|conduisant|d'evolution|d'issue|chez|lors|sous|pendant|apres|associee?s? a|consecuti\w+ a|caracterisee?s? par|dose-dependante?s?|severes?|graves?|transitoires?|reversibles?|isolee?s?|mortel\w*|fatal\w*)\b.*$")
TETE=re.compile(r"^(?:y compris |ainsi que |notamment |principalement )?(?:(tres rarement|rarement) )?(?:(?:de |des |d')?((?:tres )?rares )?cas (?:isoles )?)?(?:de la |de |d'|des |du |une? |la |l')?(?:effets? [a-z-]+(?: sur [^,]*)? tels? (?:que )?(?:des |de |d'|une? )?|effets? [a-z-]+(?: sur [^,]*)? tel(?:le)?s (?:que )?(?:des |de |d'|une? )?)?")
def cle(t): return ' '.join(re.findall('[a-z0-9]+',re.sub(r'\([^()]*\)',' ',norm(t).replace('œ','oe'))))
def un(t): return re.sub(r'(?<=[a-z]{3})[sx]\b','',cle(t)) # singulier et pluriel : le même effet
VAGUE={'dece','mort','grave','augmentation','diminution','reaction','decoloration','elevation','complication','atteinte','anomalie','aggravation','exacerbation','symptome','trouble','lesion','infection','inflammation','modification','perforation'}
_voc={}
def vocabulaire():
    if not _voc:
        for a,b in json.loads((S/'vocabulaire.json').read_text()).items(): _voc[un(a)]=sorted(set(b)|set(_voc.get(un(a),[])))
    return _voc
def cas(k):
    """« Des cas d'hépatite ont été rapportés » : l'effet rejoint l'organe du titre, ou celui sous lequel les autres documents le rangent tous (vocabulaire.json). La phrase reste montrée telle quelle ; un nom inconnu ou un lien mis en doute n'est pas repris."""
    if not k.cas: return k
    vocabulaire()
    deja={un(e['effet']) for e in k.e}
    for o,f,t in k.cas:
        n=re.sub(r'\s+',' ',re.sub(r'\([^()]*\)','',norm(t))).strip(' .;,*');n=FIN.sub('',n)
        m=o and (CAS.match(n) or UNE.match(n))
        if not m or DOUTE.search(n) or VERBE.search(m[3]) or len(m[3])>200: continue
        dit=n[:m.start(3)]+' '+(m[1] or '')+' '+(m[2] or '')+' '+n[m.end(3):m.end(3)+70]
        g='tres rare' if re.search(r'tres rare',dit) else 'rare' if re.search(r'\brare',dit) else 'frequent' if re.search(r'(?<!peu )(?<!plus )(?<!moins )\bfrequemment',dit) else None
        q=re.sub(r"((?:hypersensibilite|allergiques?|anaphyla\w+|\bsyndrome)\b[^,]*?),? (?:incluant|pouvant inclure|dont|avec|de type|a type de|y compris|comprenant)\b.*$",r'\1',m[3]) # les signes d'une allergie ne sont pas des effets à part
        for x in re.split(r",? et(?:/ou)? |, |/| ou ",q):
            h=TETE.match(x.strip());y=x.strip()[h.end():];y=next((y for y in (y,SUITE.sub('',y)) if un(y) in _voc),None)
            if y is None or un(y) in VAGUE or any(re.search(rf'\b{re.escape(un(y))}\b',d) for d in deja): continue
            v=_voc[un(y)];z=o if o in v or v==['examens'] else v[0] if len(v)==1 else None
            mot=z and mot_du_document(y,t)
            if mot: deja.add(un(y));s=(h[1] or '')+(h[2] or '');k.e.append({'organe':z,'frequence':('tres rare' if 'tres' in s else 'rare') if s else g or z==o and f or 'indeterminee','effet':mot,'cas':t})
    return k
def mot_du_document(y,t):
    """le même mot, avec ses accents et ses majuscules, tel que la phrase l'écrit"""
    b=re.sub(r'\s+',' ',re.sub(r'\([^()]*\)','',t.replace('’',"'")));p=[(norm(c) or (' ' if c==' ' else ''),i) for i,c in enumerate(b)];n=''.join(q for q,_ in p);m=re.search(rf'\b{re.escape(y)}\b',n)
    if not m: return None
    i=m.start()
    z=[j for q,j in p for _ in q];return b[z[i]:z[i+len(y)-1]+1]
COUPE=re.compile(r'(?<![A-Za-zÀ-ÿœ-])[A-Za-zÀ-ÿœ]{2,}(?:-[a-zà-ÿœ]{2,})+(?![A-Za-zÀ-ÿœ-])')
PREFIXE=re.compile(r'[a-zé]{2,8}o|post|anti|ultra|bi|pré|rachi|hyper|hypo|sous|non|intra|inter|extra|per|péri|poly|multi|semi') # « post-prandiale », « leuco-encéphalopathie » : tiret voulu
def sans_coupure(t):
    """« Agranulocy-tose », « psy-chiatri-ques » : tiret de fin de ligne resté dans le document ; recollé si le mot entier existe et qu'un des morceaux n'en est pas un"""
    from pdf import lexique
    l=lexique()
    def f(m):
        p=m[0].split('-');e=''.join(p);return e if e.lower() in l and any(x.lower() not in l for x in p) and not (len(p)==2 and PREFIXE.fullmatch(p[0].lower())) else m[0]
    return COUPE.sub(f,re.sub(r'(?<=[a-zà-ÿ])(?:\u00ad|&shy;|&#173;) (?=[a-zà-ÿ]{3})|\u00ad|&shy;|&#173;','',t)) # le tiret invisible n'est jamais voulu
def lire(cis,docs):
    if cis not in docs: # pas de document ANSM : celui de l'EMA
        import ema
        PDF[0]=True;o=etages(ge(detachees(ema.blocs(cis,'4.8'))));return cas(lire_tout(o)),o
    PDF[0]=False;t=page(cis,docs)
    m=re.search(r'name="?RcpEffetsIndesirables"?[^>]*>(.*?)<a[^>]*name="?RcpSurdosage',t,re.S)
    a=P1();a.feed(re.sub(r'<sup\b[^>]*>\s*(?:<[^>]+>\s*)*[a-z0-9*§†(),\s]{1,4}\s*(?:<[^>]+>\s*)*</sup>','',sans_coupure(m.group(1)),flags=re.I));a.flush();a.out=ge(a.out)
    # « Déclaration des effets indésirables suspectés » termine la rubrique ; mis en tête par erreur (Brevibloc, Cortisedermyl), il cachait tout ce qui suit
    for i,(g,x) in enumerate(a.out[:2]):
        if g=='l' and STOP.search(norm(x)) and len(x)<90 and len(m.group(1))>4000 and len(a.out)>i+4: del a.out[i];break
    k=cas(lire_tout(a.out))
    return k,a.out
LEGENDE=re.compile(r'\W*(?:tres |peu )?(?:frequent|rare)s?\W*[(≥≤<>][^a-z]*\d.*$|\W*(?:de )?frequences? (?:indeterminee|inconnue)\W*\(') # la légende des fréquences ne contient pas d'effet
def controle(k,src):
    from collections import Counter
    IGN='connue?s?$|freque|indeterm|determinee?$|inconnu|rare(?:s|ment)?$|tres$|classe|effet|indesir|syste|organe|estim|donnee|dispon|partir|tableau|placebo|base$|meddra|terminolog|prefer|classification|etudes|cliniq|post|commerc'
    m=lambda x:Counter(w for w in re.findall('[a-z]{4,}',norm(x)) if not re.match(IGN,w))
    dit=m(' '.join([e['effet'] for e in k.e]+k.titres+[c for _,c in k.cote])); src_=Counter()
    for g,x in src:
        ls=[x] if g=='l' else [l for w in x for c in w for l in c['l']]
        if g=='l' and STOP.search(norm(x)) and len(x)<90: break
        for l in ls: src_+=Counter() if seule(l) or LEGENDE.match(norm(l)) else m(l)
    return sorted((src_-dit).elements())
if __name__=='__main__':
    sp=list(csv.DictReader(open(E/'specialite/data.csv')))
    docs={d['cis']:d for d in csv.DictReader(open(E/'document/data.csv')) if d['type']=='rcp'}
    sel=json.load(open(S/'selection.json'))[:15]
    for w in ['PARACETAMOL [A-Z ]+ 1000 mg|PARACETAMOL [A-Z ]+ 1 g|PARACETAMOL [A-Z ]+ 500|KETOPROFENE','VENTOLINE 2,5','MINIDRIL','BISOPROLOL .*5 mg, comp','SERTRALINE.*50']:
        c=[s for s in sp if re.match(w,s['denomination']) and s['cis'] in docs and (R/'data/brut/rcp'/s['cis']).exists()]
        if c: sel.append([c[0]['cis'],c[0]['denomination']])
    res=[]
    for cis,n in sel:
        k,src=lire(cis,docs); res.append({'cis':cis,'nom':n,'effets':k.e,'cote':k.cote,'fin':k.fin})
        print(f"\n## {cis} {n[:48]} | effets {len(k.e)} organes {len({e['organe'] for e in k.e})} de côté {len(k.cote)} fin {k.fin}")
        perdus=controle(k,src)
        res[-1]['perdus']=perdus; print('   PERDUS',len(perdus),perdus[:6]) if perdus else None
        gr={}
        for e in k.e: gr.setdefault((e['organe'],e['frequence']),[]).append(e['effet'][:60])
        if len(sys.argv)>2:
            for (o,f),v in gr.items(): print(f"  {o}/{f}: "+' | '.join(v)[:330])
            for o,c in k.cote: print('   ~',o,c[:130])
    json.dump(res,open(S/'resultats.json','w'),ensure_ascii=False,indent=1)
