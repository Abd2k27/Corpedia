# Choisit, pour chaque substance de substances.txt, le document officiel qui se lit le mieux.
# Usage : python extraction/lot.py <dossier Excipedia>   → extraction/lot.json (jusqu'à 15 documents par substance, le meilleur d'abord)
import csv,json,duckdb
from collections import defaultdict
from multiprocessing import Pool
import extraire as X
lire=lambda n:csv.DictReader(open(X.E/n/'data.csv'))
docs={d['cis']:d for d in lire('document') if d['type']=='rcp'}
def note(c):
    """(cis, effets, organes, part avec fréquence, mots perdus, phrases de côté)"""
    try:
        k,src=X.lire(c,docs);n=len(k.e)
        perdus=[w for w in X.controle(k,src) if w not in('etre','peut','terme','prefere')]
        return c,n,len({e['organe'] for e in k.e}),sum(e['frequence'] is not None for e in k.e)/n if n else 0,len(perdus),len(k.cote)
    except Exception: return c,0,0,0,99,99
bon=lambda x:x[1]>=5 and x[2]>=3 and x[3]>=.95 and x[4]<=3
if __name__=='__main__':
    # médicaments disponibles, avec leur code ATC : la table publiée par Excipedia
    sp={};atc=defaultdict(set)
    for c,n,a in duckdb.execute(f"select cis,denomination,code_atc from '{X.R}/data/publication/medicaments.parquet' where source_composition='ansm'").fetchall(): sp[c]=n;atc[a].add(c)
    role={l['cis']:l['role'] for l in lire('specialite_groupe_generique')}
    vendu={l['cis'] for l in lire('presentation') if l['statut_commercialisation']=='COMMERCIALISEE' and l['statut']=='ACTIVE'}
    vises=[l.split('#')[0].split() for l in open(X.S/'substances.txt') if l.split('#')[0].strip()]
    cand={a:[c for c in atc[a] if c in vendu and (X.R/'data/brut/rcp'/c).is_dir()] for a,*_ in vises}
    with Pool() as p: notes={x[0]:x for x in p.map(note,sorted({c for l in cand.values() for c in l}),chunksize=10)}
    choix=[]
    for a,*nom in vises:
        l=[notes[c] for c in cand[a]]
        # d'abord ce qui se lit bien, puis la marque d'origine, puis un comprimé ou une gélule, puis le moins de phrases de côté
        l.sort(key=lambda x:(not bon(x),role.get(x[0])!='REFERENCE',not any(m in sp[x[0]].lower() for m in('comprimé','gélule')),x[5],x[0]))
        if not l: print('AUCUN',a,*nom);continue
        x=l[0];print('ok ' if bon(x) else '-- ',a,' '.join(nom).ljust(22),f'{sum(map(bon,l))}/{len(l)}'.ljust(8),x[0],sp[x[0]][:56].ljust(57),x[1:])
        b=[x for x in l if bon(x)][:15]
        if b: choix.append({'atc':a,'substance':' '.join(nom),'candidats':[[x[0],sp[x[0]]] for x in b]})
    json.dump(choix,open(X.S/'lot.json','w'),ensure_ascii=False,indent=1);print(len(choix),'retenus sur',len(vises))
