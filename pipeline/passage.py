"""Le passage automatique : y a-t-il du nouveau à l'ANSM ou à l'EMA, et cela change-t-il des fiches ? Ne publie rien.

    python -m pipeline.passage          # télécharge ce qui a changé, lance la pipeline, prépare le ticket à lire
    python -m pipeline.passage fini     # après l'envoi du ticket : retient ce qui a été vu

Lancé par .github/workflows/fiches.yml. Sur GitHub, il met aussi les fiches proposées en place, dans une branche à part.
Sur un ordinateur, il s'arrête au compte rendu : c'est `python -m pipeline.accepter` qui remplace les fiches.
"""
import hashlib
import os
import subprocess
import sys

from pipeline import chemins as C

DONNEES = C.RACINE / "donnees"
VU, EN_COURS, TICKET = DONNEES / "passage.json", DONNEES / "passage-en-cours.json", DONNEES / "ticket.md"
JEU, TICKET_JEU = DONNEES / "jeu.json", DONNEES / "ticket-jeu.md"
ECHECS_MAX = 0.01  # au-delà, on s'arrête : le prochain passage reprendra où celui-ci s'est arrêté
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
BRANCHE = "proposition-fiches"


def empreinte(rapport: str) -> str:
    """Identifie une proposition, sans la ligne qui donne la date du jeu : la même ne doit pas être envoyée deux fois."""
    return hashlib.sha256("\n".join(x for x in rapport.splitlines() if not x.startswith("Jeu officiel")).encode()).hexdigest()


def date_du_jeu(jeu: str) -> str:
    a, m, j = jeu[:10].split("-")
    return f"{'1er' if j == '01' else int(j)} {MOIS[int(m) - 1]} {a}"


def jeu_introuvable(date: str) -> str:
    """Le texte du ticket ouvert une seule fois quand l'ANSM ne publie plus son jeu."""
    return f"""Le jeu « ANSM Open Data » est introuvable sur data.gouv.fr.

- **Le site** n'est pas touché.
- **Les passages continuent** avec le dernier jeu connu, celui du {date}. Les documents de l'EMA sont toujours vérifiés.
- **Ce qui manque** : les nouveautés de l'ANSM depuis le {date} (nouveaux médicaments, arrêts, documents modifiés).

Si le jeu revient à la même adresse, le passage suivant le reprend et ferme ce ticket. Sinon, il faudra une autre source,
par exemple les [fichiers de la base publique des médicaments](https://base-donnees-publique.medicaments.gouv.fr/telechargement).

Si tu fermes ce ticket, il ne se rouvrira pas pour le même jeu.
"""


def a_signaler(controles: list) -> list[str]:
    """Les avertissements des contrôles, à lire avec la proposition."""
    l = []
    for c in controles:
        if not c["ok"]:
            l += [f"- **{c['nom']}**"] + [f"  - {k} : `{str(v)[:1500].replace('`', chr(39))}`" for k, v in c["detail"].items() if v]
    return l


def ticket(rapport: str, controles: list, echecs: list, depot: str, fichiers: bool, jeu_absent: str = "") -> str:
    """Le texte du ticket. NUMERO est remplacé par le numéro du ticket une fois celui-ci ouvert."""
    l = []
    if fichiers:
        lien = f"https://github.com/{depot}/compare/main...{BRANCHE}?quick_pull=1&title=Fiches%20%C3%A0%20jour&body=Closes%20%23NUMERO"
        l += ["**Pour accepter**, après lecture :", "",
              f"1. [ouvrir la demande de fusion]({lien}), puis « Create pull request » ;",
              "2. « Merge pull request ». Le site se met alors à jour tout seul.", "",
              "**Pour refuser**, fermer ce ticket. La même proposition ne reviendra pas, sauf si autre chose change.", ""]
    else:
        l += ["Aucune fiche n'est remplacée. Les fiches ci-dessous sont à revoir à la main.", ""]
    if jeu_absent:
        l += [f"**Attention** : le jeu de l'ANSM est introuvable sur data.gouv.fr. Cette proposition se sert de celui du {jeu_absent}.", ""]
    alertes = a_signaler(controles)
    if alertes:
        l += ["## Avertissements des contrôles", "", *alertes, ""]
    if echecs:
        l += [f"## Documents pas encore téléchargés ({len(echecs)})", "", "Ils seront redemandés au prochain passage.", ""]
        l += [f"- {nom} : {raison}" for nom, _, raison in echecs[:30]] + [""]
    texte = "\n".join(l) + "\n" + rapport.replace("# Proposition de mise à jour\n", "", 1)
    texte = texte.replace("@", "@\u200b")  # ne prévient personne par erreur
    if len(texte) > 60000:  # GitHub refuse au-delà de 65 536 caractères
        texte = texte[:60000].rsplit("\n", 1)[0] + "\n\n**Compte rendu coupé, car trop long.** La suite se lit dans les fichiers modifiés de la demande de fusion.\n"
    return texte


def dire(**valeurs) -> None:
    """Donne le résultat aux étapes suivantes de GitHub, et l'affiche."""
    lignes = "".join(f"{k}={v}\n" for k, v in valeurs.items())
    print(lignes, end="")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(lignes)


def lancer(*commande) -> None:
    r = subprocess.run([sys.executable, *map(str, commande)], cwd=C.RACINE)
    if r.returncode:
        sys.exit(f"Arrêt : {commande[0]} a échoué. Rien n'est proposé.")


def passage() -> None:
    sur_github = os.environ.get("GITHUB_ACTIONS") == "true"
    EN_COURS.unlink(missing_ok=True)
    lancer(C.EXTRACTION / "jeu.py", C.EXCIPEDIA)
    etat = C.lire(JEU)
    date, jeu_absent = date_du_jeu(etat["version"]), etat["absent"]
    dire(jeu_absent=str(jeu_absent).lower(), jeu_date=date)
    if jeu_absent:
        TICKET_JEU.write_text(jeu_introuvable(date), encoding="utf-8")
        if sur_github:
            print(f"::warning::Jeu de l'ANSM introuvable sur data.gouv.fr : on continue avec celui du {date}.", flush=True)
    lancer(C.EXTRACTION / "utiles.py", C.EXCIPEDIA, *(["menage"] if sur_github else []))
    u, vu = C.lire(DONNEES / "utiles.json"), C.lire(VU, {"signature": None, "rapport": None})
    if len(u["echecs"]) > ECHECS_MAX * u["documents"]:
        sys.exit(f"Arrêt : {len(u['echecs'])} documents sur {u['documents']} n'ont pas pu être téléchargés. Rien n'est proposé.")
    if u["signature"] == vu["signature"]:
        return dire(nouveau="false", proposer="false")

    lancer("-m", "pipeline.lancer")
    rapport = (C.PROPOSITION / "rapport.md").read_text(encoding="utf-8")
    controles, jeu = C.lire(C.TRAVAIL / "controles.json"), C.lire(C.TRAVAIL / "jeu.json")
    e = empreinte(rapport)
    C.ecrire(EN_COURS, {"signature": u["signature"], "rapport": e})
    proposer = "**Rien ne change**" not in rapport and e != vu["rapport"]
    fichiers = False
    if sur_github and proposer:
        lancer("-m", "pipeline.accepter")
        modifies = subprocess.run(["git", "status", "--porcelain", "--", "site/med", "site/marques", "extraction"], cwd=C.RACINE,
                                  capture_output=True, text=True, check=True).stdout
        fichiers = "site/" in modifies
    TICKET.write_text(ticket(rapport, controles, u["echecs"], os.environ.get("GITHUB_REPOSITORY", "Abd2k27/Corpedia"), fichiers,
                             date if jeu_absent else ""), encoding="utf-8")
    dire(nouveau="true", proposer=str(proposer).lower(), fichiers=str(fichiers).lower(),
         titre=f"Fiches à mettre à jour (jeu ANSM du {date_du_jeu(jeu)})")


if __name__ == "__main__":
    if sys.argv[1:] == ["fini"]:
        EN_COURS.replace(VU)
    else:
        passage()
