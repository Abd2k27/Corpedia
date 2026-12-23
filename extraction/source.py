# Affiche le texte source. Usage : python extraction/source.py <dossier Excipedia> <cis>...
import sys,csv
import extraire as X
docs={d['cis']:d for d in csv.DictReader(open(X.E/'document/data.csv')) if d['type']=='rcp'}
for c in sys.argv[2:]:
    k,o=X.lire(c,docs);print('\n=====',c)
    for g,x in o:
        if g=='l': print('l',x[:110])
        else:
            for r in x: print('  ',' || '.join(' / '.join(q['l'])[:230] for q in r))
