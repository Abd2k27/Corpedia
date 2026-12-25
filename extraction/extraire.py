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
    t=unicodedata.normalize('NFD',t.lower().replace('œ','oe').replace('’',"'"));return ' '.join(''.join(c for c in t if not unicodedata.combining(c)).replace('‑','-').split())
def c1(t): return re.sub('[\x80-\x9f]',lambda m:m.group().encode('latin1').decode('cp1252','ignore'),t)
P=r"(?:affections?|troubles?|effets?|reactions?|anomalies|manifestations|systeme|atteintes?)\b[^:.]{0,25}?"
ORG=[('grossesse',r'gravid|puerper|perinatal'),('congenital',r'congenital'),('infections',r'^infections?\b'),('tumeurs',r'^tumeurs?.*(?:benign|malign)|^tumeurs?$'),
('sang',r'systeme sanguin|hematolog|circulation sanguine|^(?:affections?|troubles?) du sang|sanguines? et lymph'),('immunite',r'immunitaire|^reactions? d\'hypersensib|^hypersensibilite$'),('hormones',r'endocrin'),
('metabolisme',r'metabolisme|nutrition'),('psychisme',r'psychiatri|psychique'),('nerfs',r'systeme nerveux|neurolog'),('yeux',r'oculaire|visuel|ophtalm|troubles? de la vue|des yeux'),
('oreilles',r"oreille|auditi|auriculaires? et|labyrinth"),('coeur',r'cardiaque|cardio'),('vaisseaux',r'vasculaire'),('poumons',r'respiratoire|thoracique'),
('digestif',r'gastro|digesti'),('foie',r'hepat'),('peau',r'peau|cutane|dermatolog'),('muscles',r'muscul|squelett'),('reins',r'\brein|renal|renaux|urinaire'),
('reproduction',r'reproduct|\bsein'),('general',r'generaux|generales?\b|site d\'admin'),('examens',r'^investigations?|^explorations?|^examens?|biologiques'),('blessures',r'^lesions?,? |^actes medicaux')]
TITRE3={'enquetes':'examens',"trouble de l'etat general et reaction au site d'application":'general','modifications des parametres biologiques':'examens',"troubles de l'appareil genital":'reproduction','au plan biologique':'examens','procedures medicales et chirurgicales':'blessures','neoplasmes benins':'tumeurs','anomalie de la peau et du tissu sous-cutane':'peau'}
# colonne « Classe d'organe » écrite en un mot (Alevetabs) : seulement dans un tableau qui l'annonce
COURT=[(r'systeme immunitaire','immunite'),(r'sang','sang'),(r'psychiatrique','psychisme'),(r'nerveux','nerfs'),(r'yeux','yeux'),(r'oreille et labyrinthe','oreilles'),(r'cardiaque','coeur'),(r'vasculaire','vaisseaux'),(r'respiratoire','poumons'),(r'gastro-intestinale?','digestif'),(r'hepatobiliaires?','foie'),(r'tissue? cutanee?s et sous-cutanee?s','peau'),(r'renal et urinaire','reins'),(r'congenital','congenital'),(r'reproduction','reproduction'),(r'investigation','examens')]
def court(t): return next((o for r,o in COURT if re.fullmatch(r,norm(t).strip(' .:'))),None)
def organe(l):
    n=re.sub('^a ffections','affections',norm(l).strip(' :.*·-–')) # « A ffections » (Trazimera)
    n=re.sub(r'^affectations? (?=du|de)','affections ',n).replace('occulaire','oculaire') # « Affectations du système immunitaire », « Troubles occulaires »
    if TITRE3.get(n): return TITRE3[n]
    if len(n)>125 or ':' in n or l.strip().endswith(';'): return None
    if not re.match(r"(?:affections?|troubles?|problemes?|effets?|infections?( et infestations?)?$|infections? (?:et|and)|tumeurs?|investigations?|explorations?|examens?|lesions?|actes medicaux|hypersensibilite$|anomalies? (?:du|des)|grossesse|(?:dermatologiques?|respiratoires?|generales?|hepatiques?|hematologiques?)$)",n): return None
    if re.search(r'effets indesirables|fréquen',n): return None
    for k,r in ORG:
        if re.search(r,n): return k
FQ=[('tres frequent',r'tres (?:frequent(?:e|s|es)?|frequemment)'),('peu frequent',r'peu (?:frequent(?:e|s|es)?|frequemment)'),('frequent',r'(?:frequent(?:e|s|es)?|frequemment)'),('tres rare',r'tres rare(?:s|ment)?'),('rare',r'rare(?:s|ment)?'),
('indeterminee',r'(?:de )?(?:frequence )?(?:indeterminee?s?|inconnue?|non determinee?s?|non connue)(?: frequence)?')]
PAR=r"\s*(?:\((?:[^()]|\([^()]*\))*\)|\(\s*[≥≤<>][^()a-z]*(?:a|et)?[^()a-z]*$|[≥<>][^:a-z]*(?:a|et)?[^:a-z]*)?"
TITRE2=[(r"general$",'general'),(r"systeme hemato",'sang'),(r"systeme cutane",'peau'),(r"systeme respiratoire",'poumons'),(r"systeme nerveux",'nerfs'),(r"systeme endocrin",'hormones'),(r"vision$",'yeux')]
def titre2(t): return organe(t) or next((o for r,o in TITRE2 if re.match(r,norm(t).strip(' .:·-'))),None)
def freq(l,debut=True):
    """(fréquence, reste) si la ligne commence par une fréquence suivie de « : » ou seule."""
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
DOUBLE=re.compile(r'\W*tres rares?\s*(?:,|/|ou|et|\(|-)*\s*(?:de )?(?:frequence )?indeterminee?s?\W*$')
def seule(t):
    """la fréquence, si la case ne contient que ça ; « Très rare, fréquence indéterminée » compte comme indéterminée, pour ne pas rassurer à tort"""
    if DOUBLE.match(norm(t)): return 'indeterminee'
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
    o=[]
    for l in c[0]['l']:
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
class M:
    def __init__(s): s.o=None;s.f=None;s.hors=False;s.desc=False;s.fin=False;s.titres=[];s.e=[];s.cote=[];s.fg=None;s.ent=None;s.large=False;s.suite=None;s.plusieurs=True;s.extra=0
    def effets(s,t,f=None):
        f=f or s.f
        # « Affections de la peau : lupus » dans la case des effets : le titre n'est pas un effet
        m=re.match(r"((?:Affections|Troubles) (?:du|de la|de l['’]|des) [^:,(]{4,80}?)\s*:\s*(?=\w)",t)
        if m and organe(m[1]):
            o,s.o=s.o,organe(m[1]);s.titres.append(m[1]);s.effets(t[m.end():],f);s.o=o;return
        # phrases : on garde la première si elle énumère, les phrases rédigées vont de côté
        for ph in re.split(r'(?<=[a-zé)*§])\.\s+(?=[A-ZÉŒ])|(?<=[*§])\.\s+',t):
            m=re.match(r"\W*(?:de |quelques )?(très )?rares cas (?:de |d['’])(?=\w)",ph,re.I);ff=f
            entier=ph
            if m: ff='tres rare' if m[1] else 'rare';ph=ph[m.end():] # la fréquence est dans la phrase
            sans=re.sub(r'\([^()]*(?:\([^()]*\)[^()]*)*\)','',ph)
            m=re.match(r'(.*?)\s*[:–-]\s*([^:]*)$',ph)
            if m and freq(m.group(2).strip(' .')): ff=freq(m.group(2).strip(' .'))[0]; ph=m.group(1); sans=ph
            if NOTE.search(norm(sans)): s.cote.append((s.o,entier));continue # « Le terme inclut… » : note sous le tableau
            if CONSIGNE.search(norm(ph)):
                m=re.match(r"(.{4,}?[a-zé)])\s+(?=(?:Leur|La|Cette) survenue impos)",ph) # point oublié entre l'effet et la consigne
                s.cote.append((s.o,ph[m.end():] if m else entier))
                if not m: continue
                ph=sans=m[1]
            # « bronchospasme (des cas ont été identifiés…) » : l'effet est gardé, la longue parenthèse va de côté
            tenu=ff and not REDIGE.search(norm(sans))
            if tenu and len(max(couper(ph) or [''],key=len))>170 and 70>=len(max(couper(sans) or [''],key=len)) and not VERBE.search(norm(sans)): s.cote.append((s.o,entier));ph=sans
            # « acidose chez les patients présentant… » derrière une fréquence écrite : c'est un effet, avec sa condition
            if (PROSE if tenu and (re.match(r'\W*[a-zéèàœ]',ph) or len(ph)<120) else VERBE).search(norm(sans)) or len(max(couper(ph) or [''],key=len))>170: s.cote.append((s.o,entier)); continue
            for x in couper(ph):
                if re.match(r'(?:effets indesirables|categories? de frequence)\b|(?:tres |peu )?frequente?s? (?:dans|chez)\b',norm(x)): s.cote.append((s.o,x))
                else: s.e.append({'organe':s.o,'frequence':ff,'effet':x,**({'large':1} if s.large and not ff else {})})
    def ligne(s,l):
        if s.fin: return
        s.suite=None
        l=re.sub(r'^o\s+(?=[A-ZÉŒ])','',l.strip()); n=norm(l)
        if not re.search('[a-z]{3}',n): return
        if STOP.search(n) and len(n)<90: s.fin=True;return
        if re.match(r'>?\s*4\.8',n): return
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
        f=freq(l)
        if not f and s.o and (m:=COLLE.match(l)) and not VERBE.search(norm(l)): f=freq(m[1])[0],l[m.end():]
        if f:
            if s.o is None: 
                # fréquence d'abord, organe ensuite, ou définition des fréquences
                if f[1]: s.cote.append((None,l))
                else: s.f=f[0]
                return
            s.f=f[0]
            if f[1]:
                # plusieurs fréquences sur la même ligne
                s.effets(f[1])
            return
        m=re.match(r"([^:]{4,120}?)\s*:\s*(.+)",l)
        if m and (titre2(m[1]) if s.fg else organe(m.group(1))):
            s.titres.append(m.group(1)); s.o=titre2(m[1]); s.f=s.fg; s.hors=False
            g=freq(m.group(2))
            if g: s.f=g[0]; s.effets(g[1])
            else: s.effets(m.group(2))
            return
        if s.o is None: s.cote.append((None,l)); return
        s.effets(l)
    def table(s,rows):
        if s.fin: return
        g=grille(rows)
        if not g: return
        tx=lambda c:' '.join(c[0]['l'])
        # « Tableau 1 : effets observés dans les essais contre placebo » sur toute la largeur : un titre, pas une colonne
        while len(g)>2 and len(g[0])>1 and not any(c[1] and tx(c) for c in g[0][1:]) and re.match(r'tableau \d|effets? indesirables?|evenements? ind',norm(tx(g[0][0]))) and not seule(tx(g[0][0])): s.cote.append((None,tx(g[0][0])));g=g[1:]
        if any('placebo' in norm(tx(c)) for r in g[:3] for c in r): s.cote+=[(None,'[tableau comparé au placebo] '+' | '.join(tx(c) for c in r)) for r in g];s.o=s.f=None;return
        # en-tête sur plusieurs rangées, parfois répété à chaque page : « Fréquent | Peu fréquent | … »
        def morceau(c): return not tx(c).strip() or re.fullmatch(r'(?:tres|peu|frequente?s?|rares?|frequence|indeterminee?s?|inconnue?|\W|x)*(?:\([^)]*\))?\W*',norm(tx(c))) or re.match(r'classes?\b|systemes? |effets? indesirable',norm(tx(c))) and not organe(tx(c))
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
                        if tx(r[q]) and r[q][1] and not re.match(r'classes?\b|systemes? |effets? indesirable',norm(tx(r[q]))) and not(r[q][0]['c']>1 and not seule(tx(r[q]))): t.append(tx(r[q]))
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
            if len(set(fs.values()))>=2: ent=(i,fs);break
            # « Classe de systèmes d'organes | Fréquence indéterminée » : une seule colonne d'effets
            if i==0 and len(r)==2 and list(fs)==[1] and re.match(r'\W*(?:classes?|systemes?)\b',norm(tx(r[0]))) and not organe(tx(r[0])): ent=(i,fs);break
        if ent: s.ent=(len(g[0]),ent[1])
        elif s.ent and len(g[0])==s.ent[0]>3 and organe(tx(g[0][0])) and not any(seule(tx(c)) for r in g for c in r): ent=(-1,s.ent[1]) # la suite du même tableau, après un changement de page
        # après « Description de certains effets », un autre usage a sa propre liste : organes et fréquences, comme la première
        org=sum(bool(r[0][1] and organe(tx(r[0]))) for r in g);nf=len(ent[1]) if ent else sum(any(c[1] and (seule(l) or freq(l)) for c in r for l in c[0]['l'][:1]) for r in g)
        liste=org>=2 and nf>=2
        if s.desc and liste and s.plusieurs: s.extra+=1;s.desc=None;s.titres+=[tx(c) for r in g[:ent[0]+1 if ent else 1] for c in r if c[1]]
        elif s.desc: s.cote+=[(None,'[tableau hors du tableau principal] '+' | '.join(tx(c) for c in r)) for r in g];return
        s.hors=False
        if s.suite and not ent and seule(tx(g[0][0])) and s.o is None: s.o=s.suite # le tableau continue après un changement de page
        if ent:
            i,fs=ent;deux={j for j,c in enumerate(g[i]) if i>=0 and DOUBLE.match(norm(tx(c)))}
            for r in g[i+1:]:
                if re.match(r'\s*[*§†]',tx(r[0])): s.cote.append((None,tx(r[0]))); continue
                if 0 in fs and r[0][1] and organe(tx(r[0])): s.titres.append(tx(r[0])); s.o=organe(tx(r[0])); continue
                croix=[j for j in fs if re.fullmatch(r'\W*[x✓✔●•√]\W*\d?',tx(r[j]).strip().lower())]
                if croix and 0 not in fs and r[0][1] and tx(r[0]) and s.o: # case cochée sous la fréquence
                    v=sorted({fs[j] for j in croix},key=ORDRE.index);s.f=v[0];d=len(s.e)
                    for l in lignes(r[0]): s.effets(l)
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
                            if any(x in deux for x in range(j,j+c[0]['c'])):
                                for e in s.e[d:]: e['selon']=['tres rare','indeterminee']
                    elif c[1] and tx(c):
                        o=organe(tx(c))
                        if o: s.titres.append(tx(c)); s.o=o
                        else: s.cote.append((None,'[rangée non reconnue] '+tx(c))); s.o=None
        else:
            cf=[j for j,c in enumerate(g[0]) if norm(tx(c)).startswith('frequence') and 'classe' not in norm(tx(c)) and not re.match(r'frequences?\s*:\s*effet',norm(tx(c)))]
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
                    el=suite and (suite[0]['l'] if len(suite[0]['l'])==len(c[0]['l']) else lignes(suite)) # lignes coupées au milieu d'un effet : on les recolle avant de compter
                    if el and len(el)==len(c[0]['l']) and s.o:
                        for q,l in zip(c[0]['l'],el): s.f=freq(q)[0]; s.effets(l)
                    elif suite: s.cote.append((s.o,'[fréquences ambiguës] '+tx(suite)))
                    continue
                c0=cel[0]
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
                            for q,l in zip(fl,el): s.f=seule(q);s.effets(l)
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
                for j,c in enumerate(cel):
                    if c[1]:
                        if j==0 and deb and court(tx(c)): s.titres.append(tx(c));s.o=court(tx(c));s.f=None;continue
                        if j==0 and re.match(r'(?:et )?(?:du )?tissus? sous.cutane\W*$',norm(tx(c))): s.titres.append(tx(c));continue # titre coupé en deux rangées
                        if (j==0 or j==1 and not tx(cel[0]) or j==1 and not cel[0][1]) and organe(tx(c)): s.titres.append(tx(c)); s.o=organe(tx(c)); s.f=None; continue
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
        s.suite=s.o;s.o=s.f=None
        if s.desc is None: s.desc=s.hors=True # après ce tableau, les explications reprennent
TITRES=[('RcpIndicTherap',r'4\.1\.?\s*Indications'),('RcpPosoAdmin',r'4\.2\.?\s*Posologie'),('RcpEffetsIndesirables',r'4\.8\.?\s*Effets\s+ind'),('RcpSurdosage',r'4\.9\.?\s*Surdosage')]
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
def lire_blocs(o,plusieurs=True):
    k=M();k.plusieurs=plusieurs;o=[(g,y) for g,x in o for y in (re.split(r' o (?=(?:Très |Peu )?(?:[Ff]réquent|[Rr]are)|Fréquence)',x) if g=='l' else [x])]
    # « Fréquents : » puis « Affections cardiaques : … » : la fréquence vaut pour tous les organes qui suivent
    seul=lambda i:o[i][0]=='l' and freq(o[i][1]) and not freq(o[i][1])[1]
    tete=lambda i:i<len(o) and o[i][0]=='l' and (titre2(o[i][1]) or (m:=re.match(r"([^:]{4,120}?)\s*:\s*.",o[i][1])) and titre2(m[1]))
    dabord={i for i in range(len(o)) if seul(i) and tete(i+1)};dabord=dabord if len({freq(o[i][1])[0] for i in dabord})>=3 else set()
    for i,(g,x) in enumerate(o):
        if i in dabord: k.fg=freq(x)[0];k.o=k.f=None;k.hors=False;continue
        # la liste reprend après la description : un organe pas encore vu, suivi d'une fréquence
        if g=='l' and k.desc and not k.fin and organe(x) and i+1<len(o) and o[i+1][0]=='l' and freq(o[i+1][1]) and organe(x) not in {e['organe'] for e in k.e}: k.desc=k.hors=False
        k.large=g=='t' and max((sum(c['c'] for c in r) for r in x),default=0)>2;k.ligne(x) if g=='l' else k.table(x)
    # titres de colonnes répétés à chaque page (Imnovid) : ni des effets, ni des phrases à montrer
    k.titres+=[e['effet'] for e in k.e if COLONNE.match(norm(e['effet']))]+[c for _,c in k.cote if COLONNE.match(norm(c))]
    k.e=[e for e in k.e if not COLONNE.match(norm(e['effet']))];k.cote=[c for c in k.cote if not COLONNE.match(norm(c[1]))]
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
    if k.fg or not k.e or sum(e['frequence'] is None for e in k.e)<.3*len(k.e): return
    for g,x in o:
        if g=='l' and x.strip().endswith(':') and MOTF.search(norm(x)) and not re.search(r'[≥³<>/]|definie?s|selon|classe|frequences? (?:indeterminee|inconnue)|convention',norm(x)) and not freq(x): return
    for e in k.e:
        if e['frequence'] is None and not MOTF.search(norm(e['effet'])): e['frequence']='indeterminee';e['tu']=1
def ge(o):
    """« ³ 1/100 » : le signe ≥ d'une police de symboles"""
    if isinstance(o,str): return re.sub(r'³(?=\s*1\s*/)','≥',o)
    return type(o)(map(ge,o)) if isinstance(o,(list,tuple)) else {k:ge(v) for k,v in o.items()} if isinstance(o,dict) else o
def sure(k,o):
    """même exigence que lot.bon : assez d'effets et d'organes, presque tous avec leur fréquence, presque aucun mot perdu"""
    n=len(k.e);perdus=[w for w in controle(k,o) if w not in('etre','peut','terme','prefere')]+[t for _,t in k.cote if t.startswith(('[rangée','[fréquences amb')) and len(t)>30]
    return n>=5 and len({e['organe'] for e in k.e})>=3 and sum(e['frequence'] is not None for e in k.e)>=.95*n and len(perdus)<=3
def lire_tout(o):
    """les tableaux des autres usages, sauf s'ils se lisent assez mal pour faire douter de tout le document"""
    k=lire_blocs(o)
    if k.extra and not sure(k,o):
        a=lire_blocs(o,False)
        if sure(a,o): return a
    return k
def lire(cis,docs):
    if cis not in docs: # pas de document ANSM : celui de l'EMA
        import ema
        o=ema.blocs(cis,'4.8');return lire_tout(o),o
    t=page(cis,docs)
    m=re.search(r'name="?RcpEffetsIndesirables"?[^>]*>(.*?)<a[^>]*name="?RcpSurdosage',t,re.S)
    a=P1();a.feed(re.sub(r'<sup\b[^>]*>\s*(?:<[^>]+>\s*)*[a-z0-9*§†(),\s]{1,4}\s*(?:<[^>]+>\s*)*</sup>','',m.group(1),flags=re.I));a.flush();a.out=ge(a.out);k=lire_tout(a.out)
    return k,a.out
def controle(k,src):
    from collections import Counter
    IGN='freque|indeterm|determinee?$|inconnu|rare(?:s|ment)?$|tres$|classe|effet|indesir|syste|organe|estim|donnee|dispon|partir|tableau|placebo|base$|etudes|cliniq|post|commerc'
    m=lambda x:Counter(w for w in re.findall('[a-z]{4,}',norm(x)) if not re.match(IGN,w))
    dit=m(' '.join([e['effet'] for e in k.e]+k.titres+[c for _,c in k.cote])); src_=Counter()
    for g,x in src:
        ls=[x] if g=='l' else [l for w in x for c in w for l in c['l']]
        if g=='l' and STOP.search(norm(x)) and len(x)<90: break
        for l in ls: src_+=m(l)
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
