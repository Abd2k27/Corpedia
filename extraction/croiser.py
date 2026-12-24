# Contrôle de la lecture des PDF. Même substance, deux documents rédigés pareil : PDF de l'EMA (marque) contre HTML de l'ANSM (générique)
# usage : python extraction/croiser.py ../Excipedia
import lot as L,extraire as X,ema,mots
from multiprocessing import Pool
from collections import defaultdict
code={l['code']:l['libelle_abr'] for l in L.lire('atc')};at=defaultdict(list)
for l in L.lire('specialite_atc'): at[code.get(l['code_atc'])].append(l['cis'])
SUBSTANCES='N05AH03 N05AX12 N06AX21 N03AX14 G04BE08 G04BE03 B01AC04 N02BF02 B01AF01 C09CA04 A10BH01 C01EB17 B01AE07 B01AF02 R06AX27 N05AH04 C09CA07 N06DA02 N06DX01 M05BA06 L01EA01'.split()
def eff(c):
    k,_=X.lire(c,L.docs);d=defaultdict(set)
    for e in k.e: d[mots.N(mots.propre(e['effet']))]|={e['frequence'],*(e.get('selon') or [])}
    return d
def un(a):
    E=[c for c in at[a] if c in ema.index() and c not in L.docs][:3];A=[c for c in at[a] if c in L.docs and X.dispo(c) and L.bon(L.note(c))][:8]
    best=None;tailles=[]
    for c in E:
        try: x=eff(c)
        except Exception as e: continue
        for g in A:
            y=eff(g);tailles.append(len(y));com=set(x)&set(y);
            if best is None or len(com)>best[0]: best=(len(com),sum(bool(x[t]&y[t]) for t in com),len(x),len(y),ema.index()[c][0][:26],g,[(t,x[t],y[t]) for t in com if not x[t]&y[t]][:5])
    # un document beaucoup plus court que les autres de la même substance : une colonne a pu être perdue
    return a,best and (*best,'TROP COURT : '+str(tailles) if best[2]<.75*max(tailles) else '')
if __name__=='__main__':
    n=m=0
    with Pool() as p:
        for a,b in p.imap(un,SUBSTANCES):
            if not b or b[0]!=b[1] or b[-1]: print(a,b)
            if b: n+=b[0];m+=b[1]
    print('communs',n,'même fréquence',m)
