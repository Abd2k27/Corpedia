# Contrôle des listes écrites à la main (corrections.json, « effets »), avec les mots du document officiel.
# Usage : python extraction/verifier_main.py <dossier Excipedia> [dossier] : avec un dossier, lit ses fiches (med/, sinon marques/) et y écrit verifier_main.json (sans les fiches de gardees.json)
# 1) chaque mot écrit doit être dans la rubrique 4.8 ; 2) fréquences comparées à celles de la lecture automatique ; 3) mots du document absents de la liste, à regarder.
import re,sys,json,lot as L,extraire as X,fiches as Fi,mots
W=lambda t:set(re.findall('[a-z]{4,}',mots.N(t)))
if __name__=='__main__':
    S=Fi.Path(sys.argv[2]) if len(sys.argv)>2 else None;bilan={};garde=json.load(open(S/'gardees.json')) if S and (S/'gardees.json').exists() else {}
    for c in sorted(L.MAIN-set(garde)):
        k,src=X.lire(c,L.docs);q=Fi.COR[c]['effets'];doc=W(' '.join(x if g=='l' else ' '.join(l for r in x for z in r for l in z['l']) for g,x in src)) # le texte et les tableaux
        inconnus=[(e,sorted(W(e)-doc)) for _,_,e in q if W(e)-doc]
        auto={(e['organe'],mots.N(mots.propre(e['effet']))):e['frequence'] for e in k.e};com=[(o,e,f,auto[o,mots.N(e)]) for o,f,e in q if (o,mots.N(e)) in auto]
        print(c,len(q),'effets | mots absents du document :',inconnus,'| mêmes effets que la lecture automatique',len(com),'écarts',[x for x in com if x[2]!=(x[3] or 'indeterminee')])
        ecrit=W(' '.join(e for *_,e in q));print('   lus par la machine et pas à la main :',[e['effet'][:70] for e in k.e if len(W(e['effet'])-ecrit)>=max(1,len(W(e['effet']))/2)])
        # la page d'une marque peut suivre une lecture plus récente (lectures.json), contrôlée par marques.py
        B=S or X.S.parent/'site';f=next(q for q in(B/'med'/f'{c}.json',B/'marques'/f'{c}.json') if q.exists());f=json.load(open(f));vu={mots.N(e[3]) for e in f['effets']}
        manque=[e for *_,e in q if mots.N(mots.propre(e)) not in vu];print('   écrits à la main mais pas dans la fiche :',manque)
        bilan[c]={'effets':len(q),'mots_absents':inconnus,'manquants':manque}
    if S: json.dump(bilan,open(S/'verifier_main.json','w'),ensure_ascii=False,indent=1)
