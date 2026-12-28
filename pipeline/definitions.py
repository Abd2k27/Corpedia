"""La pipeline de Corpedia, vue par Dagster : du jeu officiel de l'ANSM à une proposition de mise à jour du site.

    jeu_officiel → documents_choisis → fiches_neuves → fiches_protegees → (contrôles) → proposition
                                                      fiches_marques  → (contrôles) ↗

Elle ne publie rien et ne touche pas au site : elle écrit dans donnees/proposition/. C'est `python -m pipeline.accepter`
qui remplace les fiches, quand quelqu'un a lu le compte rendu.
Elle ne télécharge rien non plus : elle lit les documents déjà présents sur l'ordinateur.
"""
import shutil
import subprocess
import sys

import dagster as dg

from extraction import jeu
from pipeline import chemins as C
from pipeline.comparer import comparer, meme_document, proteger, rapport, rapport_marques


def script(contexte, nom: str, *arguments) -> str:
    """Lance un script de extraction/ à part (ils lisent leurs réglages au démarrage) et rend ce qu'il a écrit."""
    r = subprocess.run([sys.executable, str(C.EXTRACTION / nom), str(C.EXCIPEDIA), *map(str, arguments)],
                       cwd=C.RACINE, capture_output=True, text=True)
    contexte.log.info(f"{nom}\n{r.stdout[-6000:]}")
    if r.returncode:
        raise dg.Failure(f"{nom} s'est arrêté : {r.stderr[-3000:]}")
    return r.stdout


@dg.asset(group_name="sources")
def jeu_officiel() -> dg.MaterializeResult:
    """Le jeu de l'ANSM le plus récent sur l'ordinateur (téléchargé par Excipedia ou par extraction/jeu.py)."""
    jeux = [p.parent.name for p in jeu.presents(C.EXCIPEDIA)]
    if not jeux:
        raise dg.Failure(f"Aucun jeu de l'ANSM dans {C.EXCIPEDIA}")
    # tout repart de zéro : une ancienne proposition ne doit pas pouvoir être acceptée par erreur
    for dossier in (C.TRAVAIL, C.PROPOSITION):
        shutil.rmtree(dossier, ignore_errors=True)
    C.TRAVAIL.mkdir(parents=True)
    C.ecrire(C.TRAVAIL / "jeu.json", jeux[-1])
    return dg.MaterializeResult(metadata={"jeu": jeux[-1], "date": jeux[-1][:10], "jeux présents": len(jeux)})


@dg.asset(deps=[jeu_officiel], group_name="lecture")
def documents_choisis(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    """Pour chaque substance de substances.txt, les documents officiels qui se lisent le mieux."""
    texte = script(context, "lot.py", C.TRAVAIL)
    lot = C.lire(C.TRAVAIL / "lot.json")
    return dg.MaterializeResult(metadata={
        "substances": len(lot), "documents": sum(len(m["candidats"]) for m in lot),
        "non retenues": dg.MetadataValue.md("\n".join(f"- {x}" for x in texte.splitlines() if x.startswith(("--", "AUCUN"))) or "aucune")})


@dg.asset(deps=[documents_choisis], group_name="lecture")
def fiches_neuves(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    """Une fiche par médicament, refaite à neuf à partir de son document : effets, usages, composition."""
    texte = script(context, "fiches.py", C.TRAVAIL)
    (C.TRAVAIL / "journal-fiches.txt").write_text(texte, encoding="utf-8")
    f = C.fiches(C.TRAVAIL / "med")
    return dg.MaterializeResult(metadata={"fiches": len(f), "effets": sum(len(x["effets"]) for x in f.values()),
                                          "journal": dg.MetadataValue.md(f"```\n{texte[:8000]}\n```")})


@dg.asset(deps=[fiches_neuves], group_name="lecture")
def fiches_protegees(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    """Les fiches neuves, sauf celles corrigées à la main dont le document a changé : là, l'ancienne fiche est gardée."""
    neuves, publiees = C.fiches(C.TRAVAIL / "med"), C.fiches(C.PUBLIE)
    C.ecrire(C.TRAVAIL / "cis.json", sorted({*neuves, *publiees, *C.ecrites_main()}))
    script(context, "empreintes.py", C.TRAVAIL / "empreintes.json", C.TRAVAIL / "cis.json")
    f, gardees = proteger(neuves, publiees, C.corrigees(), C.lire(C.EMPREINTES), C.lire(C.TRAVAIL / "empreintes.json"))
    for c in set(neuves) - set(f):
        (C.TRAVAIL / "med" / f"{c}.json").unlink()
    for c in gardees:
        shutil.copy(C.PUBLIE / f"{c}.json", C.TRAVAIL / "med")
    index = sorted(({k: x[k] for k in ("cis", "n", "d", "s", "pour")} for x in f.values()), key=lambda x: x["n"])
    C.ecrire(C.TRAVAIL / "med" / "index.json", index, separators=(",", ":"))
    C.ecrire(C.TRAVAIL / "gardees.json", gardees, indent=1)
    return dg.MaterializeResult(metadata={"fiches": len(f), "gardées, à revoir": len(gardees),
                                          "lesquelles": ", ".join(g["nom"] for g in gardees.values()) or "aucune"})


@dg.asset(deps=[fiches_protegees], group_name="lecture")
def fiches_marques(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    """Une fiche par boîte vendue, rangée par marque, chacune tirée de son propre document."""
    texte = script(context, "marques.py", C.TRAVAIL / "marques")
    # une boîte corrigée à la main dont le document a changé garde sa page publiée, comme sa fiche
    for c in C.lire(C.TRAVAIL / "gardees.json"):
        if (C.MARQUES / f"{c}.json").exists():
            shutil.copy(C.MARQUES / f"{c}.json", C.TRAVAIL / "marques")
    f = C.fiches(C.TRAVAIL / "marques")
    return dg.MaterializeResult(metadata={"boîtes": len(f), "sans lecture": sum(1 for x in f.values() if x.get("vide")), "bilan": texte.splitlines()[-1]})


# --- contrôles : une erreur bloque la proposition, un avertissement est écrit et laisse passer -----------------------


@dg.asset_check(asset=fiches_protegees, blocking=True)
def corrections_appliquees() -> dg.AssetCheckResult:
    """Chaque correction faite à la main trouve encore ce qu'elle corrige."""
    gardees = C.lire(C.TRAVAIL / "gardees.json")
    l = [x for x in (C.TRAVAIL / "journal-fiches.txt").read_text(encoding="utf-8").splitlines()
         if "sans objet :" in x and x.split("sans objet :")[1].split()[0] not in gardees]
    return dg.AssetCheckResult(passed=not l, metadata={"sans objet": "\n".join(l) or "aucune"})


@dg.asset_check(asset=fiches_marques, blocking=True)  # après les marques : plusieurs de ces boîtes n'ont de fiche que là
def listes_a_la_main(context: dg.AssetCheckExecutionContext) -> dg.AssetCheckResult:
    """Les effets relevés à la main sont tous dans la fiche, et chacun de leurs mots est dans le document officiel."""
    script(context, "verifier_main.py", C.TRAVAIL)
    r = C.lire(C.TRAVAIL / "verifier_main.json")
    faux = {c: x for c, x in r.items() if x["mots_absents"] or x["manquants"]}
    return dg.AssetCheckResult(passed=not faux, metadata={"listes contrôlées": len(r), "problèmes": dg.MetadataValue.json(faux)})


@dg.asset_check(asset=fiches_protegees, blocking=True)
def pdf_contre_html(context: dg.AssetCheckExecutionContext) -> dg.AssetCheckResult:
    """Même substance, PDF de l'EMA et document de l'ANSM : les effets communs ont la même fréquence."""
    m = [x for x in script(context, "croiser.py").splitlines() if x.startswith("communs")][-1].split()
    communs, pareils = int(m[1]), int(m[-1])
    return dg.AssetCheckResult(passed=communs > 1000 and communs == pareils, metadata={"effets communs": communs, "même fréquence": pareils})


@dg.asset_check(asset=fiches_protegees)
def second_lecteur(context: dg.AssetCheckExecutionContext) -> dg.AssetCheckResult:
    """Un second programme relit les documents de l'ANSM. Ses désaccords nouveaux sont à regarder à la main."""
    script(context, "verifier.py", C.TRAVAIL)
    r = C.lire(C.TRAVAIL / "verifier.json")
    connus = {tuple(x) for x in C.lire(C.ECARTS_CONNUS)}
    nouveaux = [x for x in r["ecarts"] if tuple(x[:3]) not in connus]
    return dg.AssetCheckResult(passed=not nouveaux, severity=dg.AssetCheckSeverity.WARN, metadata={
        "effets en accord": r["accord"], "désaccords déjà connus": len(r["ecarts"]) - len(nouveaux), "désaccords nouveaux": len(nouveaux),
        "à regarder": dg.MetadataValue.json(nouveaux), "fiches EMA non relues ici": r["ema"]})


@dg.asset_check(asset=fiches_protegees)
def aucune_fiche_perdue() -> dg.AssetCheckResult:
    """Chaque médicament du site a encore sa fiche."""
    avant, apres = C.fiches(C.PUBLIE), C.fiches(C.TRAVAIL / "med")
    l = [f"{avant[c]['n']} ({c})" for c in avant if c not in apres]
    return dg.AssetCheckResult(passed=not l, severity=dg.AssetCheckSeverity.WARN, metadata={"disparues": ", ".join(l) or "aucune"})


@dg.asset_check(asset=fiches_marques, blocking=True)
def marques_completes() -> dg.AssetCheckResult:
    """Beaucoup de pages perdues ou devenues illisibles d'un coup : c'est la lecture qui a un problème, pas les médicaments."""
    lues = [{c for c, f in C.fiches(d).items() if not f.get("vide")} for d in (C.MARQUES, C.TRAVAIL / "marques")]
    perdues = lues[0] - lues[1]
    return dg.AssetCheckResult(passed=len(perdues) <= 0.05 * len(lues[0]), metadata={"lues avant": len(lues[0]), "lues maintenant": len(lues[1]), "perdues": len(perdues)})


@dg.asset_check(asset=fiches_marques)
def second_lecteur_marques(context: dg.AssetCheckExecutionContext) -> dg.AssetCheckResult:
    """Le second lecteur relit les seules pages de marques qui changent : deux fréquences différentes sont à regarder."""
    avant, apres = C.fiches(C.MARQUES), C.fiches(C.TRAVAIL / "marques")
    a_lire = C.TRAVAIL / "marques-changees" / "med"
    shutil.rmtree(a_lire.parent, ignore_errors=True)
    a_lire.mkdir(parents=True)
    for c, f in apres.items():
        if not f.get("vide") and f["effets"] != avant.get(c, {}).get("effets"):
            shutil.copy(C.TRAVAIL / "marques" / f"{c}.json", a_lire)
    n = len(list(a_lire.iterdir()))
    if not n:
        return dg.AssetCheckResult(passed=True, metadata={"pages relues": 0})
    script(context, "verifier.py", a_lire.parent)
    r = C.lire(a_lire.parent / "verifier.json")
    # le second lecteur ne sait pas dire « fréquence inconnue » : seuls deux chiffres différents comptent
    ecarts = [x for x in r["ecarts"] if x[2] != 5 and any(t != "None" for t in x[3])]
    return dg.AssetCheckResult(passed=not ecarts, severity=dg.AssetCheckSeverity.WARN, metadata={
        "pages relues": n, "effets en accord": r["accord"], "désaccords": len(ecarts), "à regarder": dg.MetadataValue.json(ecarts[:40])})


@dg.asset(deps=[fiches_protegees, fiches_marques], group_name="proposition")
def proposition(context: dg.AssetExecutionContext) -> dg.MaterializeResult:
    """Ce qui changerait sur le site, avec un compte rendu à lire. Rien n'est publié."""
    avant, apres, gardees = C.fiches(C.PUBLIE), C.fiches(C.TRAVAIL / "med"), C.lire(C.TRAVAIL / "gardees.json")
    vieilles, neuves, main = C.lire(C.EMPREINTES), C.lire(C.TRAVAIL / "empreintes.json"), C.ecrites_main()
    a_relire = {c: nom for c, nom in main.items() if not meme_document(vieilles.get(c), neuves.get(c))}
    ecart = comparer(avant, apres)
    texte = rapport(C.lire(C.TRAVAIL / "jeu.json"), avant, apres, ecart, gardees, a_relire)
    marques = rapport_marques(C.fiches(C.MARQUES), C.fiches(C.TRAVAIL / "marques"), C.lire(C.MARQUES / "index.json"), C.lire(C.TRAVAIL / "marques" / "index.json"))
    if marques:
        texte = texte.replace("**Rien ne change** par rapport au site.", "Ces fiches ne changent pas.") + marques
    shutil.rmtree(C.PROPOSITION, ignore_errors=True)
    shutil.copytree(C.TRAVAIL / "med", C.PROPOSITION / "med")
    shutil.copytree(C.TRAVAIL / "marques", C.PROPOSITION / "marques")
    shutil.copy(C.TRAVAIL / "lot.json", C.PROPOSITION)
    # une fiche non revue garde son ancienne empreinte : elle sera signalée à chaque passage, jusqu'à sa relecture
    C.ecrire(C.PROPOSITION / "empreintes.json",
             {c: vieilles.get(c) if c in gardees or c in a_relire else neuves[c] for c in sorted({*apres, *main})}, indent=0)
    (C.PROPOSITION / "rapport.md").write_text(texte, encoding="utf-8")
    context.log.info(texte)
    return dg.MaterializeResult(metadata={
        "fiches changées": len(ecart["changees"]), "nouvelles": len(ecart["nouvelles"]), "disparues": len(ecart["disparues"]),
        "à revoir à la main": len(gardees) + len(a_relire), "compte rendu": dg.MetadataValue.md(texte)})


defs = dg.Definitions(
    assets=[jeu_officiel, documents_choisis, fiches_neuves, fiches_protegees, fiches_marques, proposition],
    asset_checks=[corrections_appliquees, listes_a_la_main, pdf_contre_html, second_lecteur, aucune_fiche_perdue,
                  marques_completes, second_lecteur_marques],
    jobs=[dg.define_asset_job("tout", selection=dg.AssetSelection.all(),
                              description="Refait toutes les fiches, les contrôle et prépare une proposition. Ne publie rien.")])
