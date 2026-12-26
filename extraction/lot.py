# Choisit, pour chaque substance de substances.txt, le document officiel qui se lit le mieux.
# Usage : python extraction/lot.py <dossier Excipedia> [dossier de sortie]   → lot.json, dans extraction/ par défaut (jusqu'à 15 documents par substance, le meilleur d'abord)
import csv,json,sys
from pathlib import Path
from collections import defaultdict
from multiprocessing import Pool
import extraire as X
lire=lambda n:csv.DictReader(open(X.E/n/'data.csv'))
docs={d['cis']:d for d in lire('document') if d['type']=='rcp'}
def note(c):
    """(cis, effets, organes, part avec fréquence, mots perdus, phrases de côté)"""
    try:
        k,src=X.lire(c,docs)
        perdus=[w for w in X.controle(k,src) if w not in('etre','peut','terme','prefere')]
        k.e=[e for e in k.e if not e.get('cas')];n=len(k.e) # la liste elle-même doit être assez bien lue, sans les effets repris dans les phrases
        perdus+=[t for _,t in k.cote if t.startswith(('[rangée','[fréquences amb')) and len(t)>30] # texte d'un tableau que l'on n'a pas su ranger
        return c,n,len({e['organe'] for e in k.e}),sum(e['frequence'] is not None for e in k.e)/n if n else 0,len(perdus),len(k.cote)
    except Exception: return c,0,0,0,99,99
MAIN={c for c,q in json.load(open(X.S/'corrections.json')).items() if c[0]!='_' and 'effets' in q} # lus à la main
bon=lambda x:x[0] in MAIN or x[1]>=5 and x[2]>=3 and x[3]>=.95 and x[4]<=3
if __name__=='__main__':
    # tous les médicaments vendus dont un document est là : ANSM d'abord, sinon EMA
    import telecharger,ema
    code={l['code']:l['libelle_abr'] for l in lire('atc')};sp={c:x['denomination'] for c,x in telecharger.vendus().items()};atc=defaultdict(set)
    for l in lire('specialite_atc'):
        c=l['cis']
        if c in sp and (X.dispo(c) if c in docs else c in ema.index()): atc[code.get(l['code_atc'])].add(c)
    role={l['cis']:l['role'] for l in lire('specialite_groupe_generique')}
    vises=[l.split('#')[0].split() for l in open(X.S/'substances.txt') if l.split('#')[0].strip()]
    cand={a:sorted(atc[a]) for a,*_ in vises}
    with Pool() as p: notes={x[0]:x for x in p.map(note,sorted({c for l in cand.values() for c in l}),chunksize=3)}
    choix=[]
    for a,*nom in vises:
        impose=[x[1:] for x in nom if x[0]=='='];nom=[x for x in nom if x[0]!='=']
        l=[notes[c] for c in cand[a]]
        # d'abord ce qui se lit bien, puis la marque d'origine, puis un comprimé ou une gélule, puis le moins de phrases de côté
        l.sort(key=lambda x:(x[0] not in impose,not bon(x),role.get(x[0])!='REFERENCE',not any(m in sp[x[0]].lower() for m in('comprimé','gélule')),x[5],x[0]))
        if not l: print('AUCUN',a,*nom);continue
        x=l[0];print('ok ' if bon(x) else '-- ',a,' '.join(nom).ljust(22),f'{sum(map(bon,l))}/{len(l)}'.ljust(8),x[0],sp[x[0]][:56].ljust(57),x[1:])
        b=[x for x in l if bon(x)][:15]
        if b: choix.append({'atc':a,'substance':' '.join(nom),'candidats':[[x[0],sp[x[0]]] for x in b]})
    json.dump(choix,open((Path(sys.argv[2]) if len(sys.argv)>2 else X.S)/'lot.json','w'),ensure_ascii=False,indent=1);print(len(choix),'retenus sur',len(vises))
