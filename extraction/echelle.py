# Mesure l'extraction sur tous les RCP. Usage : python extraction/echelle.py <dossier Excipedia>
import sys,csv,json,random
from collections import Counter
from multiprocessing import Pool
import extraire as X
docs={d['cis']:d for d in csv.DictReader(open(X.E/'document/data.csv')) if d['type']=='rcp'}
noms={s['cis']:s['denomination'] for s in csv.DictReader(open(X.E/'specialite/data.csv'))}
def un(c):
    try:
        k,src=X.lire(c,docs); n=len(k.e); f=sum(e['frequence'] is not None for e in k.e)
        return c,n,len({e['organe'] for e in k.e}),f,len([w for w in X.controle(k,src) if w not in('etre','peut','terme','prefere')]),len(k.cote)
    except Exception as e: return c,-1,0,0,0,repr(e)[:80]
if __name__=='__main__':
    ids=[p.name for p in (X.R/'data/brut/rcp').iterdir() if p.name in docs and any(p.glob('*.html'))]
    with Pool() as p: r=p.map(un,ids,chunksize=50)
    print('documents',len(r)); ok=[x for x in r if x[1]>=0]
    print('erreurs',len(r)-len(ok),Counter(x[5] for x in r if x[1]<0).most_common(4))
    N=len(r)
    cl=Counter()
    for c,n,o,f,p,_ in ok:
        cl['zero' if n==0 else 'bon: >=3 organes et >=80% avec frequence' if o>=3 and f/n>=.8 else 'partiel']+=1
        cl['pertes >3 mots']+=p>3; 
    for k,v in cl.items(): print(k,v,f'{v/N:.1%}')
    random.seed(4)
    for nom,t in(('zero',lambda x:x[1]==0),('partiel',lambda x:x[1]>0 and not(x[2]>=3 and x[3]/x[1]>=.8)),('pertes',lambda x:x[4]>3)):
        l=[x for x in ok if t(x)]; print('--',nom,[(x[0],noms[x[0]][:38],x[1:5]) for x in random.sample(l,min(9,len(l)))])
    json.dump(r,open(X.S/'echelle.json','w'))
