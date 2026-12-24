"""Accepte la dernière proposition : remplace les fiches du site sur l'ordinateur. Rien n'est mis en ligne.

    python -m pipeline.accepter

À lancer après avoir lu donnees/proposition/rapport.md. Il reste ensuite à relire `git diff`, à enregistrer et à publier.
"""
import shutil
import sys

from pipeline import chemins as C

if __name__ == "__main__":
    if not (C.PROPOSITION / "rapport.md").exists():
        sys.exit("Aucune proposition : lancer d'abord « python -m pipeline.lancer ».")
    shutil.rmtree(C.PUBLIE)
    shutil.copytree(C.PROPOSITION / "med", C.PUBLIE)
    shutil.rmtree(C.MARQUES)
    shutil.copytree(C.PROPOSITION / "marques", C.MARQUES)
    for nom in ("lot.json", "empreintes.json"):
        shutil.copy(C.PROPOSITION / nom, C.EXTRACTION / nom)
    shutil.rmtree(C.PROPOSITION)
    print(len(list(C.MARQUES.glob("[0-9]*.json"))), "boîtes et", len(list(C.PUBLIE.glob("[0-9]*.json"))), "fiches en place sur l'ordinateur. Rien n'est en ligne.")
