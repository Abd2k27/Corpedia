"""Où sont les choses. Rien ici n'est publié : la pipeline n'écrit que dans donnees/, hors de GitHub."""
import json
import os
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
EXCIPEDIA = Path(os.environ.get("EXCIPEDIA", RACINE.parent / "Excipedia")).resolve()
EXTRACTION = RACINE / "extraction"
PUBLIE = RACINE / "site" / "med"                   # les fiches du site
MARQUES = RACINE / "site" / "marques"               # une fiche par boîte vendue, et leur liste par marque
EMPREINTES = EXTRACTION / "empreintes.json"        # le document officiel sur lequel repose chaque fiche publiée
ECARTS_CONNUS = EXTRACTION / "ecarts-connus.json"  # désaccords entre les deux lecteurs, déjà acceptés
TRAVAIL = RACINE / "donnees" / "travail"           # fiches refaites à neuf
PROPOSITION = RACINE / "donnees" / "proposition"   # ce que l'on propose de publier, une fois tous les contrôles passés


def lire(chemin: Path, defaut=None):
    if defaut is not None and not chemin.exists():
        return defaut
    return json.loads(chemin.read_text(encoding="utf-8"))


def ecrire(chemin: Path, contenu, **options) -> None:
    chemin.write_text(json.dumps(contenu, ensure_ascii=False, **options), encoding="utf-8")


def fiches(dossier: Path) -> dict[str, dict]:
    """{cis: fiche} d'un dossier med/."""
    return {p.stem: lire(p) for p in sorted(dossier.glob("[0-9]*.json"))}


def corrigees() -> set[str]:
    """Médicaments dont la fiche a été corrigée à la main."""
    return {c for c in lire(EXTRACTION / "corrections.json") if c[0] != "_"}


def ecrites_main() -> dict[str, str]:
    """{cis: nom} des fiches entièrement écrites à la main (site/src/medicaments.js)."""
    return {f["cis"]: nom for nom, f in lire(RACINE / "site/src/effets.json").items()}
