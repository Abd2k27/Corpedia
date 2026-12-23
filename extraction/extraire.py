# Lit la rubrique 4.8 des RCP : organe, fréquence, effet. Ce qui n'est pas compris est mis « de côté », jamais deviné.
# Usage : python extraction/extraire.py <dossier Excipedia> [v]
import csv,sys,re,json,unicodedata
from html.parser import HTMLParser
from pathlib import Path
R=Path(sys.argv[1]);S=Path(__file__).parent;sys.path.insert(0,str(R))
from excipedia.parsing import decoder_rcp
E=R/'data/brut/ansm/2026-12-02_49790f11/extrait'
def norm(t):
    t=unicodedata.normalize('NFD',t.lower().replace('œ','oe').replace('’',"'"));return ' '.join(''.join(c for c in t if not unicodedata.combining(c)).replace('‑','-').split())
def c1(t): return re.sub('[\x80-\x9f]',lambda m:m.group().encode('latin1').decode('cp1252','ignore'),t)
P=r"(?:affections?|troubles?|effets?|reactions?|anomalies|manifestations|systeme|atteintes?)\b[^:.]{0,25}?"
ORG=[('grossesse',r'gravid|puerper|perinatal'),('congenital',r'congenital'),('infections',r'^infections?\b'),('tumeurs',r'^tumeurs?.*(?:benign|malign)|^tumeurs?$'),
('sang',r'hematolog|circulation sanguine|^affections? du sang|sanguines? et lymph'),('immunite',r'immunitaire|^reactions? d\'hypersensib|^hypersensibilite$'),('hormones',r'endocrin'),
('metabolisme',r'metabolisme|nutrition'),('psychisme',r'psychiatri|psychique'),('nerfs',r'systeme nerveux|neurolog'),('yeux',r'oculaire|visuel|ophtalm|troubles? de la vue|des yeux'),
('oreilles',r"oreille|auditi"),('coeur',r'cardiaque|cardio'),('vaisseaux',r'vasculaire'),('poumons',r'respiratoire|thoracique'),
('digestif',r'gastro|digesti'),('foie',r'hepat'),('peau',r'peau|cutane|dermatolog'),('muscles',r'muscul|squelett'),('reins',r'\brein|renal|renaux|urinaire'),
('reproduction',r'reproduct|\bsein'),('general',r'generaux|generales?\b|site d\'admin'),('examens',r'^investigations?|^explorations?|^examens?|biologiques'),('blessures',r'^lesions?,? |^actes medicaux')]
def organe(l):
    n=norm(l).strip(' :.*·-–')
    if len(n)>125 or ':' in n or l.strip().endswith(';'): return None
    if not re.match(r"(?:affections?|troubles?|effets?|infections?( et infestations?)?$|infections? et|tumeurs?|investigations?|explorations?|examens?|lesions?|actes medicaux|hypersensibilite$|anomalies? (?:du|des)|grossesse|(?:dermatologiques?|respiratoires?|generales?|hepatiques?|hematologiques?)$)",n): return None
    if re.search(r'effets indesirables|fréquen',n): return None
    for k,r in ORG:
        if re.search(r,n): return k
FQ=[('tres frequent',r'tres frequent(?:e|s|es)?(?:ment)?'),('peu frequent',r'peu frequent(?:e|s|es)?(?:ment)?'),('frequent',r'frequent(?:e|s|es)?(?:ment)?'),('tres rare',r'tres rare(?:s|ment)?'),('rare',r'rare(?:s|ment)?'),
('indeterminee',r'(?:de )?(?:frequence )?(?:indeterminee?s?|inconnue)(?: frequence)?')]
PAR=r"\s*(?:\((?:[^()]|\([^()]*\))*\)|[≥<>][^:a-z]*(?:a|et)?[^:a-z]*)?"
def freq(l,debut=True):
    """(fréquence, reste) si la ligne commence par une fréquence suivie de « : » ou seule."""
    n=norm(l)
    for k,r in FQ:
        m=re.match(r'[·\-–*\s]*'+r+PAR+r"\s*(?:[:–]|-\s|$)",n)
        if m:
            i=l.find(':'); 
            reste='' if m.end()>=len(n) else re.split(r'[:–]|\s-\s',l,maxsplit=1)[-1] if '(' not in n[:m.end()] else l[len(l)-len(n)+m.end():] if len(l)==len(n) else l[m.end():]
            return k,reste.strip()
STOP=re.compile(r'declaration des effets indesirables')
HORS=re.compile(r"^(population pediatrique|description (?:de|d'|des)|autres? populations?|populations? particuli|chez l'enfant|enfants?\b.{0,40}$|informations? (?:compl|suppl)|sujets? ages|effets? de classe)")
class P1(HTMLParser):
    BL={'p','li','br','div','h1','h2','h3','h4','h5','h6','ul','ol'}
    def __init__(s): super().__init__(convert_charrefs=True); s.out=[];s.buf='';s.t=[]
    def flush(s):
        x=' '.join(s.buf.split());s.buf=''
        if not x: return
        if s.t and s.t[-1]['cell'] is not None: s.t[-1]['cell']['l'].append(x)
        elif s.t: pass
        else: s.out.append(('l',x))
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
        if g in('td','th') and s.t: s.t[-1]['cell']=None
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
def couper(t):
    r=[];b='';d=0
    for ch in t:
        if ch=='(':d+=1
        if ch==')':d=max(0,d-1)
        if ch in ',;·•' and d==0: r.append(b);b=''
        else:b+=ch
    r.append(b)
    r=[x.strip(' .:*-–\u00a0') for x in r if re.search('[a-z]{3}',norm(x))]
    o=[]
    for x in r: # « du poignet », « incluant… » : suite de l'effet précédent
        if o and re.match(r"(?:du|de la|des|de l'|d'|et|ou|incluant|notamment|principalement|parfois|dont|y compris|telles?|tels?)\b",norm(x)): o[-1]+=', '+x
        else: o.append(x)
    return o
VERBE=re.compile(r"\b(?:ont ete|a ete|peut|peuvent|sont|est|etaient|etait|doit|doivent|surviennent|survient|disparaiss\w+|necessit\w+|observe\w*|rapporte\w*|voir rubriques?.*\bet\b.*\bvoir|il s'agit|incluent|chez les patients|comme avec|en cas de|ces|cette)\b")
def lignes(c):
    o=[]
    for l in c[0]['l']:
        if o and re.match('[a-zéèàœ(]',l): o[-1]+=' '+l
        else: o.append(l)
    return o
class M:
    def __init__(s): s.o=None;s.f=None;s.hors=False;s.fin=False;s.titres=[];s.e=[];s.cote=[];s.vu=0;s.src=''
    def effets(s,t,f=None):
        f=f or s.f
        # phrases : on garde la première si elle énumère, les phrases rédigées vont de côté
        for ph in re.split(r'(?<=[a-zé)*§])\.\s+(?=[A-ZÉŒ])|(?<=[*§])\.\s+',t):
            sans=re.sub(r'\([^()]*(?:\([^()]*\)[^()]*)*\)','',ph)
            m=re.match(r'(.*?)\s*[:–-]\s*([^:]*)$',ph); ff=f
            if m and freq(m.group(2).strip(' .')): ff=freq(m.group(2).strip(' .'))[0]; ph=m.group(1); sans=ph
            if VERBE.search(norm(sans)) or len(max(couper(ph) or [''],key=len))>170: s.cote.append((s.o,ph)); continue
            for x in couper(ph): s.e.append({'organe':s.o,'frequence':ff,'effet':x})
    def ligne(s,l):
        if s.fin: return
        l=l.strip(); n=norm(l)
        if not re.search('[a-z]{3}',n): return
        if STOP.search(n) and len(n)<90: s.fin=True;return
        if re.match(r'>?\s*4\.8',n): return
        if HORS.match(n.strip('·- ')) : s.hors=True; s.o=s.f=None; s.cote.append((None,l)); return
        o=organe(l) or ('immunite' if re.match(r"[· ]*reactions? d'hypersensibilite[ .:]*$",n) else None)
        if o: s.titres.append(l);s.o=o;s.f=None;s.hors=False;return
        if re.match(r"[·\-\s]*(autres|pharmacodependance|lies? (?:au|a la|aux)\b.*|donnees (?:d'etudes|post).*)$",n):
            s.titres.append(l)
            if not n.startswith('donnees'): s.o=s.f=None
            return
        if s.hors: s.cote.append((None,l)); return
        f=freq(l)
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
        if m and organe(m.group(1)):
            s.titres.append(m.group(1)); s.o=organe(m.group(1)); s.f=None; s.hors=False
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
        if any('placebo' in norm(tx(c)) for r in g[:3] for c in r): s.cote+=[(None,'[tableau comparé au placebo] '+' | '.join(tx(c) for c in r)) for r in g];s.o=s.f=None;return
        ent=None
        for i,r in enumerate(g[:3]):
            fs={j:freq(tx(c)+' ')[0] for j,c in enumerate(r) if tx(c) and freq(tx(c)) and not freq(tx(c))[1]}
            if len(set(fs.values()))>=2: ent=(i,fs);break
        s.hors=False
        if ent:
            i,fs=ent
            for r in g[i+1:]:
                if re.match(r'\s*[*§†]',tx(r[0])): s.cote.append((None,tx(r[0]))); continue
                if 0 in fs and r[0][1] and organe(tx(r[0])): s.titres.append(tx(r[0])); s.o=organe(tx(r[0])); continue
                for j,c in enumerate(r):
                    if j in fs:
                        if c[1] and c[0]['l'] and s.o:
                            s.f=fs[j]
                            for l in lignes(c): s.effets(l)
                    elif c[1] and tx(c):
                        o=organe(tx(c))
                        if o: s.titres.append(tx(c)); s.o=o
                        else: s.cote.append((None,'[rangée non reconnue] '+tx(c))); s.o=None
        else:
            cf=[j for j,c in enumerate(g[0]) if norm(tx(c)).startswith('frequence') and 'classe' not in norm(tx(c))]
            deb=0
            if any(re.search(r'classe|systeme organe|effets? indesirable',norm(tx(c))) for c in g[0]): deb=1
            for r in g[deb:]:
                cel=[c for c in r]
                a=[(j,c) for j,c in enumerate(cel) if c[1] and len(c[0]['l'])>1 and all(freq(l) and not freq(l)[1] for l in c[0]['l'])]
                if a:
                    j,c=a[0]; suite=cel[j+1] if j+1<len(cel) else None
                    for x in cel[:j]:
                        if x[1] and organe(tx(x)): s.titres.append(tx(x)); s.o=organe(tx(x))
                    if suite and len(suite[0]['l'])==len(c[0]['l']) and s.o:
                        for q,l in zip(c[0]['l'],suite[0]['l']): s.f=freq(q)[0]; s.effets(l)
                    elif suite: s.cote.append((s.o,'[fréquences ambiguës] '+tx(suite)))
                    continue
                c0=cel[0]
                if c0[1] and len(c0[0]['l'])>1 and organe(c0[0]['l'][0]) and freq(c0[0]['l'][-1]):
                    s.titres.append(c0[0]['l'][0]); s.o=organe(c0[0]['l'][0]); s.f=freq(c0[0]['l'][-1])[0]
                    for x in cel[1:]:
                        if x[1]:
                            for l in lignes(x): s.effets(l)
                    continue
                if cf and cf[0]>0 and cf[0]==len(r)-1:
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
                        if j==0 and organe(tx(c)): s.titres.append(tx(c)); s.o=organe(tx(c)); s.f=None; continue
                        if j>0 and s.o:
                            for l in lignes(c):
                                q=freq(l)
                                if q:
                                    s.f=q[0]
                                    if q[1]: s.effets(q[1])
                                else: s.effets(l)
                            continue
                        for l in lignes(c): s.ligne(l)
                    elif tx(c) and freq(tx(c)) and not freq(tx(c))[1]: s.f=freq(tx(c))[0]
        s.o=s.f=None
def lire(cis,docs):
    p=R/'data/brut/rcp'/cis;f=p/(docs[cis]['sha256'][:16]+'.html')
    if not f.exists(): f=sorted(p.glob('*.html'))[-1]
    t=c1(decoder_rcp(f.read_bytes())[0])
    m=re.search(r'name="?RcpEffetsIndesirables"?[^>]*>(.*?)<a[^>]*name="?RcpSurdosage',t,re.S)
    a=P1();a.feed(re.sub(r'<sup\b[^>]*>\s*(?:<[^>]+>\s*)*[a-z0-9*§†(),\s]{1,4}\s*(?:<[^>]+>\s*)*</sup>','',m.group(1),flags=re.I));a.flush();k=M()
    for g,x in a.out: k.ligne(x) if g=='l' else k.table(x)
    return k,a.out
def controle(k,src):
    from collections import Counter
    IGN='frequen|indeterm|inconnu|rares?$|tres$|classe|effet|indesir|syste|organe|estim|donnee|dispon|partir|tableau|placebo|base$|etudes|cliniq|post|commerc'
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
