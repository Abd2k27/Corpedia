# Contrôle croisé : relit la rubrique 4.8 avec un second lecteur, écrit à part, et compare la fréquence de chaque effet de site/med/.
# Usage : python extraction/verifier.py <dossier Excipedia> [dossier] : avec un dossier, relit son med/ et y écrit verifier.json (sans les fiches de gardees.json).
# Quand une même case donne plusieurs fréquences, ce lecteur peut se tromper : regarder la source.
# lecture indépendante des tableaux : grille avec fusions ; fréquence = colonne (titre) ou ligne ou dernier titre ; sinon texte à plat
import sys,json,re,glob;
import fiches as Fi,mots
from html.parser import HTMLParser
FQ=[('tres frequent',0),('peu frequent',2),('tres rare',4),('indeterminee',5),('inconnu',5),('indetermine',5),('ne peut etre estimee',5),('frequent',1),('rare',3)]
def fr(t):
    t=mots.N(t).replace('frequemment','frequent').replace('rarement','rare').replace('inconnue','inconnu');t=re.sub(r'\(.*?\)','',t)[:140];s={v for k,v in FQ if re.search(r'(?<![a-z])'+k.replace(' ','s? '),t)}
    if 0 in s or 2 in s:s-={1}
    if 4 in s:s-={3}
    return s
class T(HTMLParser):
    def __init__(s):super().__init__(convert_charrefs=True);s.ev=[];s.st=[];s.txt=''
    def fl(s):
        if s.txt.strip() and not s.st:s.ev.append(('l',s.txt.strip()))
        if not s.st:s.txt=''
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='table':s.fl();s.st.append([]);
        elif t=='tr' and s.st:s.st[-1].append([])
        elif t in('td','th') and s.st and s.st[-1]:s.st[-1][-1].append([int(a.get('colspan') or 1),int(a.get('rowspan') or 1),''])
        elif t in('p','br','li','div'):s.handle_data(' ') if s.st else s.fl()
    def handle_endtag(s,t):
        if t=='table' and s.st:
            x=s.st.pop()
            if not s.st:s.ev.append(('t',x))
        elif t=='p' and not s.st:s.fl()
    def handle_data(s,d):
        if s.st:
            if s.st[-1] and s.st[-1][-1]:s.st[-1][-1][-1][2]+=d
        else:s.txt+=d
def grille(t):
    g={};R=len(t)
    for i,r in enumerate(t):
        j=0
        for c,l,x in r:
            while (i,j) in g:j+=1
            for a in range(l):
                for b in range(c):g[i+a,j+b]=(x,a==0 and b==0)
            j+=c
    return g,R,max([k[1] for k in g],default=-1)+1
Z=lambda t:re.sub(r'[^a-z]','',mots.N(t))
def occ(html):
    p=T();p.feed(html);p.fl();out=[];cur=None
    for k,x in p.ev:
        if k=='l':
            f=fr(x) if len(x)<160 else set()
            m=re.match(r'\W*(tr[eè]s fr[eé]quents?|fr[eé]quents?|peu fr[eé]quents?|rares?|tr[eè]s rares?|fr[eé]quence ind[eé]termin[eé]e|ind[eé]termin[eé]e?s?|inconnue?|fr[eé]quemment|tr[eè]s fr[eé]quemment|peu fr[eé]quemment|tr[eè]s rarement|rarement)',x,re.I)
            if m:f=fr(m[0])
            if len(f)==1:cur=min(f)
            out.append((x,cur));continue
        g,R,C=grille(x);col={};lig=None
        for i in range(R):
            cel=[g.get((i,j),('',0)) for j in range(C)];fs=[fr(c[0]) if len(c[0])<170 else set() for c in cel]
            un=[j for j in range(C) if len(fs[j])==1]
            if len({min(fs[j]) for j in un})>=2:col={j:min(fs[j]) for j in un};lig=None;continue
            r=None
            for j in un:
                if Z(cel[j][0]).startswith(('tres','peu','freq','rare','ind','incon')):r=min(fs[j]);
            if r is not None:lig=r
            for j in range(C):
                if cel[j][1]:out.append((cel[j][0],col.get(j,r if r is not None else lig if lig is not None else cur)))
    return [(Z(a),b) for a,b in out]
if __name__=='__main__':
    G=B=E=0;S=Fi.Path(sys.argv[2]) if len(sys.argv)>2 else None;ecarts=[];absents=[]
    garde=json.load(open(S/'gardees.json')) if S and (S/'gardees.json').exists() else {}
    for p in sorted(glob.glob(str(S/'med' if S else 'site/med')+'/[0-9]*.json')):
        f=json.load(open(p));
        if f['cis'] in garde: continue # ancienne fiche gardée : son document a changé
        if 'src' in f: E+=1;continue # PDF de l'EMA : voir croiser.py
        h=Fi.X.c1(Fi.page(f['cis']));i=h.find('name="RcpEffetsIndesirables"');j=h.find('name="RcpSurdosage"',i);O=occ(h[h.find('</p>',i)+4:h.rfind('<p',i,j)])
        g=b=0;ex=[];nt=[]
        for o,q,s,off,*selon in f["effets"]:
            r={v for t,v in O if Z(off) in t}
            if not r:nt.append(off[:60]);absents.append([f['cis'],off]);continue
            if q in r:g+=1
            else:b+=1;ex.append((off[:45],q,sorted(map(str,r))));ecarts.append([f['cis'],off,q,sorted(map(str,r))])
        G+=g;B+=b
        if b or nt:print(f['n'],f['cis'],'accord',g,'écart',b,ex[:6],'INTROUVABLE' if nt else '',nt[:6])
    print('TOTAL accord',G,'écart',B,'| fiches EMA non relues ici',E)
    if S: json.dump({'accord':G,'ecarts':ecarts,'introuvables':absents,'ema':E},open(S/'verifier.json','w'),ensure_ascii=False,indent=1)
