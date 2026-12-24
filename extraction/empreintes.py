# Empreinte du document officiel de chaque médicament : elle change dès que le document change.
# Usage : python extraction/empreintes.py <dossier Excipedia> <fichier de sortie> <fichier json : liste de cis>
# ANSM : l'empreinte annoncée par le jeu officiel, si ce document est bien celui que l'on lit. EMA : date et empreinte du PDF sur le disque. Rien si le document n'existe plus.
import sys,json,hashlib
import extraire as X,lot as L,ema
def empreinte(c):
    if c in L.docs:
        if not X.dispo(c): return None
        s=L.docs[c]['sha256'][:16];return 'ansm '+s if X.fichier(c,L.docs).stem==s else 'ansm, version annoncée pas encore téléchargée '+s
    if c in ema.index(): f=ema.index()[c][2];return f'ema {f.stem} '+hashlib.sha256(f.read_bytes()).hexdigest()[:16]
if __name__=='__main__': json.dump({c:empreinte(c) for c in sorted(json.load(open(sys.argv[3])))},open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
