"""Lance la pipeline, ou ouvre son tableau de bord.

    python -m pipeline.lancer        # un passage complet, puis le compte rendu
    python -m pipeline.lancer voir   # le tableau de bord de Dagster : http://127.0.0.1:3000
"""
import importlib.util
import os
import sys

from pipeline.chemins import PROPOSITION, RACINE, TRAVAIL, ecrire

if __name__ == "__main__":
    maison = RACINE / "donnees" / "dagster"
    maison.mkdir(parents=True, exist_ok=True)
    # l'historique reste sur l'ordinateur, et Dagster n'envoie pas de statistiques d'usage
    (maison / "dagster.yaml").write_text("telemetry:\n  enabled: false\n", encoding="utf-8")
    os.environ["DAGSTER_HOME"] = str(maison)
    os.chdir(RACINE)
    if sys.argv[1:] == ["voir"]:
        if not importlib.util.find_spec("dagster_webserver"):
            sys.exit("Le tableau de bord n'est pas installé : .venv/bin/pip install -r extraction/requirements.txt")
        os.execv(sys.executable, [sys.executable, "-m", "dagster", "dev", "-m", "pipeline.definitions", "-h", "127.0.0.1", "-p", "3000"])

    import dagster as dg

    from pipeline.definitions import defs

    r = defs.resolve_job_def("tout").execute_in_process(instance=dg.DagsterInstance.get(), raise_on_error=False)
    print("\nContrôles")
    controles = r.get_asset_check_evaluations()
    if TRAVAIL.exists():  # pour le compte rendu du passage automatique
        ecrire(TRAVAIL / "controles.json", [
            {"nom": e.check_name, "ok": e.passed, "bloquant": e.severity == dg.AssetCheckSeverity.ERROR,
             "detail": {k: v.value for k, v in e.metadata.items()}} for e in controles], indent=1, default=str)
    for e in controles:
        print(" ", "ok      " if e.passed else "ERREUR  " if e.severity == dg.AssetCheckSeverity.ERROR else "À VOIR  ", e.check_name)
    if not r.success:
        sys.exit("\nLa pipeline s'est arrêtée : aucune proposition n'a été préparée.")
    print("\n" + (PROPOSITION / "rapport.md").read_text(encoding="utf-8"))
