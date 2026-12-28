"""Compare des fiches entre elles, et protège celles qui ont été corrigées à la main. Aucune dépendance à Dagster."""
FREQUENCES = ["très fréquent", "fréquent", "peu fréquent", "rare", "très rare", "fréquence inconnue"]
CHAMPS = {"n": "nom", "d": "dose", "s": "substance", "pour": "usage en bref", "zones": "zones visées", "corps": "corps concerné",
          "usages": "indications", "actif": "substance active", "ex": "composition", "note": "excipients à signaler", "aussi": "autres substances signalées par le document",
          "cote": "phrases mises de côté", "src": "adresse du document"}


def rubriques(empreinte: str | None) -> dict[str, str]:
    """« ansm 12ab ; usages 34cd ; effets 56ef ; composition 78ab » → {"usages": "34cd", …}. Vide si elles ne sont pas notées."""
    return dict(x.split(" ", 1) for x in (empreinte or "").split(" ; ")[1:])


def meme_document(a: str | None, b: str | None) -> bool:
    """Rien n'a changé dans ce que la fiche utilise : usages, effets, composition. Le reste du document ne compte pas.

    Si les rubriques ne sont pas notées des deux côtés, c'est le document entier qui compte, sauf la date de l'EMA,
    qui change parfois sans que le PDF change.
    """
    if not a or not b:
        return False
    if rubriques(a) and rubriques(b):
        return rubriques(a) == rubriques(b)
    a, b = (x.split(" ; ")[0] for x in (a, b))
    return a.split()[-1] == b.split()[-1] if a.startswith("ema ") and b.startswith("ema ") else a == b


def ce_qui_change(a: str | None, b: str | None) -> str:
    if not b:
        return "document introuvable"
    x, y = rubriques(a), rubriques(b)
    return "a changé : " + ", ".join(k for k in y if x.get(k) != y[k]) if x and y else "a changé, rubrique inconnue"


def proteger(neuves: dict, publiees: dict, corrigees: set, avant: dict, maintenant: dict) -> tuple[dict, dict]:
    """(fiches, gardées). Une fiche corrigée à la main dont le document a changé garde sa version publiée.

    La correction a été faite document sous les yeux : sur un autre texte, elle peut être fausse.
    L'ancienne fiche remplace aussi celle qu'un autre médicament de la même substance aurait prise à sa place.
    """
    gardees = {c: {"nom": publiees[c]["n"], "avant": avant.get(c), "maintenant": maintenant.get(c)}
               for c in sorted(corrigees & set(publiees)) if not meme_document(avant.get(c), maintenant.get(c))}
    substances = {publiees[c]["atc"] for c in gardees}
    fiches = {c: f for c, f in neuves.items() if f["atc"] not in substances}
    return fiches | {c: publiees[c] for c in gardees}, gardees


def frequences(effet: list) -> list[int]:
    return effet[4] if len(effet) > 4 else [effet[1]]


def differences(avant: dict, apres: dict) -> dict:
    """Ce qui change d'une version d'une fiche à l'autre : effets ajoutés, retirés, de fréquence changée, autres champs."""
    a, b = ({(e[0], e[3]): e for e in f["effets"]} for f in (avant, apres))
    r = {"ajoutes": [b[k] for k in b if k not in a], "retires": [a[k] for k in a if k not in b],
         "frequence": [(a[k], b[k]) for k in a if k in b and frequences(a[k]) != frequences(b[k])],
         "mots": [(a[k], b[k]) for k in a if k in b and a[k][2] != b[k][2]],
         "champs": sorted(k for k in (set(avant) | set(apres)) - {"effets"} if avant.get(k) != apres.get(k))}
    x, y = ([nom for _, noms in f.get("ex") or [] for nom in noms] for f in (avant, apres))
    r["excipients"] = [("retiré", n) for n in x if n not in y] + [("ajouté", n) for n in y if n not in x]
    return {k: v for k, v in r.items() if v}


def comparer(avant: dict, apres: dict) -> dict:
    return {"nouvelles": sorted(set(apres) - set(avant)), "disparues": sorted(set(avant) - set(apres)),
            "changees": {c: d for c in sorted(set(avant) & set(apres)) if (d := differences(avant[c], apres[c]))}}


def rapport(jeu: str, avant: dict, apres: dict, ecart: dict, gardees: dict, a_relire: dict) -> str:
    """Le compte rendu à lire avant d'accepter la proposition."""
    freq = lambda e: " ou ".join(FREQUENCES[i] for i in frequences(e))
    effet = lambda e: e[3] if e[2] == e[3] else f"{e[3]} (« {e[2]} »)"
    l = ["# Proposition de mise à jour", "", f"Jeu officiel : `{jeu}`. {len(apres)} fiches automatiques.", ""]
    if not (ecart["nouvelles"] or ecart["disparues"] or ecart["changees"] or gardees or a_relire):
        return "\n".join(l + ["**Rien ne change** par rapport au site.", ""])
    if gardees:
        l += ["## À revoir : fiches corrigées à la main", "",
              "Leur document officiel a changé dans une rubrique que la fiche utilise. L'ancienne fiche reste en place tant que la correction n'a pas été refaite.", ""]
        l += [f"- **{g['nom']}** ({c}) : {ce_qui_change(g['avant'], g['maintenant'])}. Nouvelle empreinte : `{g['maintenant']}`" for c, g in gardees.items()] + [""]
    if a_relire:
        l += ["## À revoir : fiches écrites à la main", "", "Leur document officiel a changé dans une rubrique que la fiche utilise. La pipeline ne touche pas à ces fiches.", ""]
        l += [f"- **{nom}** ({c})" for c, nom in a_relire.items()] + [""]
    if ecart["disparues"]:
        l += ["## Fiches qui disparaissent", ""] + [f"- **{avant[c]['n']}** ({c})" for c in ecart["disparues"]] + [""]
    if ecart["nouvelles"]:
        l += ["## Nouvelles fiches", ""] + [f"- **{apres[c]['n']}** ({c}) : {len(apres[c]['effets'])} effets" for c in ecart["nouvelles"]] + [""]
    if ecart["changees"]:
        l += [f"## Fiches qui changent ({len(ecart['changees'])})", ""]
    for c, d in ecart["changees"].items():
        l += [f"### {apres[c]['n']} ({c})", ""]
        l += [f"- ajouté : {effet(e)}, {freq(e)}, zone {e[0]}" for e in d.get("ajoutes", [])]
        l += [f"- retiré : {effet(e)}, {freq(e)}, zone {e[0]}" for e in d.get("retires", [])]
        l += [f"- fréquence : {effet(b)}, {freq(a)} → {freq(b)}" for a, b in d.get("frequence", [])]
        l += [f"- mots simples : {b[3]}, « {a[2]} » → « {b[2]} »" for a, b in d.get("mots", [])]
        l += [f"- modifié : {CHAMPS.get(k, k)}" for k in d.get("champs", [])]
        l += [f"  - {quoi} : {nom}" for quoi, nom in d.get("excipients", [])] + [""]
    return "\n".join(l)


def resume(d: dict) -> list[str]:
    """Les changements d'une boîte, en peu de lignes."""
    freq = lambda e: " ou ".join(FREQUENCES[i] for i in frequences(e))
    return ([f"ajouté : {e[3]}, {freq(e)}" for e in d.get("ajoutes", [])] + [f"retiré : {e[3]}, {freq(e)}" for e in d.get("retires", [])]
            + [f"fréquence : {b[3]}, {freq(a)} → {freq(b)}" for a, b in d.get("frequence", [])]
            + [f"mots simples : {b[3]}, « {a[2]} » → « {b[2]} »" for a, b in d.get("mots", [])]
            + [f"modifié : {CHAMPS.get(k, k)}" for k in d.get("champs", []) if k not in ("vide", "sans")])


def rapport_marques(avant: dict, apres: dict, index_avant: list, index_apres: list, detail: int = 12) -> str:
    """Ce qui change dans les pages des marques. Les boîtes qui changent de la même façon ne font qu'une ligne. Vide si rien ne change."""
    noms = {p["cis"]: f"{m['n']}, {p['f']} {p['dose']}".strip() for i in (index_avant, index_apres) for m in i for p in m["p"]}
    ecart, l = comparer(avant, apres), []
    muettes = [c for c in ecart["changees"] if apres[c].get("vide") and not avant[c].get("vide")]
    lisibles = [c for c in ecart["changees"] if avant[c].get("vide") and not apres[c].get("vide")]
    for titre, liste in (("Nouvelles boîtes", ecart["nouvelles"]), ("Boîtes qui ne sont plus vendues", ecart["disparues"]),
                         ("Documents devenus illisibles : la page renvoie au document officiel", muettes), ("Documents enfin lus", lisibles)):
        if liste:
            l += [f"### {titre} ({len(liste)})", ""] + [f"- {noms.get(c, c)} ({c})" for c in liste[:40]]
            l += [f"- et {len(liste) - 40} autres"] * (len(liste) > 40) + [""]
    groupes = {}
    for c, d in ecart["changees"].items():
        if c not in muettes and c not in lisibles:
            groupes.setdefault(tuple(resume(d)) or ("modifié : classement",), []).append(c)
    if groupes:
        l += [f"### Boîtes dont la page change ({sum(map(len, groupes.values()))})", ""]
    for lignes, boites in sorted(groupes.items(), key=lambda x: -len(x[1])):
        l += [f"- **{noms.get(boites[0], boites[0])}** ({boites[0]})" + ({1: "", 2: " et 1 autre boîte"}.get(len(boites), f" et {len(boites) - 1} autres boîtes"))]
        l += [f"  - {x}" for x in lignes[:detail]] + [f"  - et {len(lignes) - detail} autres changements"] * (len(lignes) > detail)
    if not l and index_avant != index_apres:
        l = ["- La liste des marques change : un nom, une dose ou un laboratoire.", ""]
    return "\n".join(["", "## Pages des marques", "", *l, ""]) if l else ""
