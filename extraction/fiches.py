# Fabrique une fiche par médicament de lot.json : site/med/<cis>.json, et la liste site/med/index.json.
# Usage : python extraction/fiches.py <dossier Excipedia>
# Une fiche qui ne passe pas les contrôles n'est pas écrite : on essaie le document suivant de la même substance.
import json,re,shutil,duckdb
from html import unescape
from collections import Counter,defaultdict
import lot as L,extraire as X,mots
from excipedia.parsing import html_en_lignes
F=['tres frequent','frequent','peu frequent','rare','tres rare','indeterminee']
FORMULE=re.compile(r"^(?:ce medicament est indique|.{0,60}indique[es]* (?:dans|chez|pour|en)\b.{0,40}|indications?)\s*:?$")
def page(c): return X.decoder_rcp(max((X.R/'data/brut/rcp'/c).glob('*.html')).read_bytes())[0]
def section(p,a,b):
    i=p.find(f'name="{a}"');j=p.find(f'name="{b}"',i)
    if i<0 or j<0: return []
    i=p.find('</p>',i)+4;j=p.rfind('<p',i,j)
    return [X.c1(l).strip() for l in html_en_lignes(p[i:j]) if re.search('[a-zA-Z]{3}',l)]
def usages(p):
    r=[]
    for l in section(p,'RcpIndicTherap','RcpPosoAdmin'):
        if re.search(r'(?:&lt;|<)|^Sans objet',l) or re.match(r'(?:elles? (?:procede|tien)|il convient de tenir compte|une attention particuliere)',X.norm(l)): continue
        l=re.sub(r'^\s*[·•oº\-–*]\s+','',l);r.append(l[0].upper()+l[1:])
    return r
def meme(substance,act):
    """la substance annoncée par le code ATC est bien celle, et la seule, de la composition officielle"""
    t=[mots.N(a) for a,_ in act];r=[mots.N(w)[:6] for w in re.findall(r"[\w-]{6,}",substance)]
    return all(any(w in x for x in t) for w in r) and len(set(t))==len(substance.split(' et '))
def dose(l,nom):
    """entre substance et fraction active, celle dont la dose est écrite dans le nom ; sinon la substance, si elle a une dose"""
    val=lambda x:re.sub(r',0+$|(?<=,\d)0+$','',re.sub(r'\s','',re.match(r'[\d\s,]*',x[1])[0])) if x else '';noms={re.sub(r',0+$|(?<=,\d)0+$','',re.sub(r'\s','',q)) for q in re.findall(r'\d[\d\s]*(?:,\d+)?',nom)}
    r=[]
    for a,f in l:
        x=next((x for x in(a,f) if x and val(x) and val(x) in noms),None) or (a if a and a[1] else f or a);r.append([x[0],re.sub(r'(\d),0+(?= )',r'\1',x[1])])
    return r
def usage_atc(a,t):
    k=max((k for k in t if a.startswith(k)),key=len);return t[k]
def fiche(m,D,U,ex,act,notoires):
    act={m['cis']:dose(act[m['cis']],m['nom'])};c=m['cis'];k,src=X.lire(c,L.docs);err=[]
    vus=set();eff=[];cote=[[o,mots.propre(x)] for o,x in k.cote if o];sans=sum(o is None for o,_ in k.cote);simples=0
    p=X.c1(page(c));a=p.find('name="RcpEffetsIndesirables"');brut=re.sub(r'[^a-z0-9]','',mots.N(unescape(re.sub(r'<[^>]+>','',p[a:p.find('name="RcpSurdosage"',a)]))))
    lus=[]
    for e in k.e:
        l=mots.decoller(e['effet'],brut,lambda x:D.simple(mots.propre(x)))
        if l is None: cote.append([e['organe'],mots.propre(e['effet'])]);continue
        if len(l)>1: print('décollé',m['nom'][:22],l)
        lus+=[{**e,'effet':x} for x in l]
    for e in lus:
        t=mots.propre(e['effet'])
        if mots.rejeter(t):
            if t: cote.append([e['organe'],t])
            continue
        if e['frequence'] is None: cote.append([e['organe'],t]);continue
        cle=(e['organe'],mots.N(t))
        if cle in vus: continue
        vus.add(cle);s=D.simple(t);simples+=bool(s);T=t[0].upper()+t[1:]
        eff.append([e['organe'],F.index(e['frequence']),s or T,T])
    eff.sort(key=lambda x:x[1]);u=usages(page(c))
    if len(eff)<5 or len({e[0] for e in eff})<3: err.append('trop peu d’effets lus')
    if len(cote)>.35*len(eff): err.append(f'{len(cote)} phrases non rangées pour {len(eff)} effets')
    if not u: err.append('indications introuvables')
    if not act[c]: err.append('substance active introuvable')
    elif not meme(m['substance'],act[c]): err.append('autre substance : '+', '.join(a for a,_ in act[c]))
    if not ex[c]: err.append('excipients introuvables')
    d=re.match(r'(.+?)[ ,]+(\d[\d\s,./]*(?:mg|g|microgrammes?|ml|%|UI)?\b.*)$',m['nom']);z,pour,corps=usage_atc(m['atc'],U)
    parts=defaultdict(list)
    for partie,lib,trace in ex[c]:
        lib=lib[0].upper()+lib[1:]
        if lib not in parts[partie or 'Composition']: parts[partie or 'Composition'].append(lib)
    # excipients à effet notoire déclarés par l'ANSM
    note=sorted({l for v in parts.values() for l in v if mots.N(l) in map(mots.N,notoires[c])})
    return err,{'cis':c,'atc':m['atc'],'n':(d[1] if d else m['nom']).strip(' ,'),'d':d[2] if d else '','s':m['substance'],'pour':pour,'zones':[x for x in z.split(',') if x],**({'corps':corps} if corps else {}),
      'usages':u,'actif':act[c],'ex':[[k,v] for k,v in parts.items()],'note':note,'effets':eff,'cote':cote,'sans':sans,'simples':simples}
if __name__=='__main__':
    lot=json.load(open(X.S/'lot.json'));D=mots.Dico();cis={c for m in lot for c,_ in m['candidats']}
    U={a:(z,p,h) for a,z,p,h in(((l.rstrip('\n')+'|').split('|')[:4] for l in open(X.S/'usages.txt') if l[0]!='#'))}
    ex=defaultdict(list);act=defaultdict(list)
    for c,p,l,t in duckdb.execute(f"select cis,partie,libelle,trace from '{X.R}/data/publication/excipients.parquet' order by cis,ordre").fetchall():
        if c in cis: ex[c].append((p,l,t))
    notoires=defaultdict(list)
    for c,l in duckdb.execute(f"select cis,libelles from '{X.R}/data/publication/presences.parquet' where declare_ansm").fetchall():
        if c in cis and l: notoires[c]+=re.split(r'\s*[;|]\s*',l) if isinstance(l,str) else l
    comp=defaultdict(dict)
    for l in L.lire('composant'):
        if l['cis'] in cis: comp[l['cis'],l['numero_element'],l['ordre']].setdefault(l['nature'],[l['substance'][0].upper()+l['substance'][1:],l['dosage']])
    # la dose du nom (75 mg) est celle de la substance ou celle de sa fraction active : voir dose()
    for (c,*_),d in comp.items():
        a,f=d.get('Substance active'),d.get('Fraction active')
        if a or f: act[c].append((a,f))
    S=X.S.parent/'site/med';shutil.rmtree(S,ignore_errors=True);S.mkdir();index=[];ecart=[];refus=[];n=simp=0
    for m in lot:
        for c,nom in m['candidats']:
            err,f=fiche({**m,'cis':c,'nom':nom},D,U,ex,act,notoires)
            if not err: break
            refus.append((nom,err))
        if err: ecart.append((m['substance'],len(m['candidats']),refus[-1]));continue
        n+=len(f['effets']);simp+=f.pop('simples')
        json.dump(f,open(S/(f['cis']+'.json'),'w'),ensure_ascii=False,separators=(',',':'))
        index.append({k:f[k] for k in('cis','n','d','s','pour')})
    index.sort(key=lambda x:x['n']);json.dump(index,open(S/'index.json','w'),ensure_ascii=False,separators=(',',':'))
    print(len(index),'fiches écrites,',n,'effets, dont',f'{simp/n:.0%}','en mots simples');print('écartées :');[print(' ',*e) for e in ecart]
    print(len(refus),'documents refusés par les contrôles :');[print('  ',r[0][:60],r[1]) for r in refus[:40]]
