# Contrôle des listes écrites à la main (corrections.json, « effets »), avec les mots du document officiel.
# Usage : python extraction/verifier_main.py <dossier Excipedia>
# 1) chaque mot écrit doit être dans la rubrique 4.8 ; 2) fréquences comparées à celles de la lecture automatique ; 3) mots du document absents de la liste, à regarder.
import re,json,lot as L,extraire as X,fiches as Fi,mots
W=lambda t:set(re.findall('[a-z]{4,}',mots.N(t)))
if __name__=='__main__':
    for c in sorted(L.MAIN):
        k,src=X.lire(c,L.docs);q=Fi.COR[c]['effets'];doc=W(' '.join(x for g,x in src if g=='l'))
        inconnus=[(e,sorted(W(e)-doc)) for _,_,e in q if W(e)-doc]
        auto={(e['organe'],mots.N(mots.propre(e['effet']))):e['frequence'] for e in k.e};com=[(o,e,f,auto[o,mots.N(e)]) for o,f,e in q if (o,mots.N(e)) in auto]
        print(c,len(q),'effets | mots absents du document :',inconnus,'| mêmes effets que la lecture automatique',len(com),'écarts',[x for x in com if x[2]!=(x[3] or 'indeterminee')])
        ecrit=W(' '.join(e for *_,e in q));print('   lus par la machine et pas à la main :',[e['effet'][:70] for e in k.e if len(W(e['effet'])-ecrit)>=max(1,len(W(e['effet']))/2)])
        f=json.load(open(X.S.parent/f'site/med/{c}.json'));vu={mots.N(e[3]) for e in f['effets']}
        print('   écrits à la main mais pas dans la fiche :',[e for *_,e in q if mots.N(mots.propre(e)) not in vu])
