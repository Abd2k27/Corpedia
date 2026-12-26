"""Titres, fréquences et mots coupés tels que les documents officiels les écrivent. Sans Excipedia, ces tests sont sautés."""
import json
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "extraction"))
sys.argv = [sys.argv[0], str(RACINE.parent / "Excipedia")]
try:
    import extraire as X
    import marques
except (Exception, SystemExit) as e:  # sur GitHub, les données arrivent après les tests
    X = None
    raison = f"{type(e).__name__} : {e}"


@unittest.skipIf(X is None, "données d'Excipedia absentes")
class Lecture(unittest.TestCase):
    def test_une_frequence_ecrite_seule(self):
        for texte, attendu in {
            "Très rare, y compris cas isolés": "tres rare",
            "T rès fréquent": "tres frequent",
            "EI fréquents": "frequent",
            "Terme préférentiel MedDRA Fréquence indéterminée": "indeterminee",
            "Fréquence : indéterminée": "indeterminee",
            "céphalées fréquentes chez l’enfant": None,
        }.items():
            self.assertEqual(X.seule(texte), attendu, texte)

    def test_un_titre_mal_ecrit_garde_son_organe(self):
        for titre, attendu in {
            "Affections du systéme nerveux": "nerfs",
            "Affections congénitales, familiales et génétiques": "congenital",
            "Troubles sanguins et du système lymphatique": "sang",
            "Affections endocri-niennes": "hormones",
        }.items():
            self.assertEqual(X.organe(titre), attendu, titre)

    def test_mot_coupe_en_fin_de_ligne(self):
        self.assertEqual(X.sans_coupure("agranulocy-tose"), "agranulocytose")
        for voulu in ("post-opératoire", "pharyngo-laryngée"):
            self.assertEqual(X.sans_coupure(voulu), voulu)

    def test_case_sans_effet(self):
        for texte, vide in {"Sans objet": True, "> 5 × LSN": True, "Toux": False}.items():
            self.assertEqual(bool(marques.VIDE.match(X.norm(texte))), vide, texte)

    def test_le_nom_du_medicament_ne_suit_pas_chaque_effet(self):
        def noms(suffixe):
            f = {"n": "COSOPT", "s": "dorzolamide, timolol", "effets": [["yeux", 1, f"Gêne {i}{suffixe}", f"Gêne {i}{suffixe}"] for i in range(12)]}
            marques.sans_nom(f)
            return {tuple(e[2:4]) for e in f["effets"]}
        self.assertIn(("Gêne 1", "Gêne 1"), noms(" (Cosopt)"))
        self.assertIn(("Gêne 1", "Gêne 1"), noms(" (dorzolamide/timolol (formulation sans conservateur))"))
        for garde in (" (adultes)", " (Maléate de timolol, collyre)"):
            self.assertIn((f"Gêne 1{garde}",) * 2, noms(garde))

    def test_tiret_invisible(self):
        self.assertEqual(X.sans_coupure("somno\u00adlence, aminotransfé\u00ad rase, gamma\u00ad GT"), "somnolence, aminotransférase, gamma GT")

    def test_indications_sans_le_debut_du_document(self):
        self.assertEqual(marques.F.depuis_4_1(["1. DÉNOMINATION DU MÉDICAMENT", "Comprimé rose. 4.1 Indications thérapeutiques Traitement de l’hypertension.", "Chez l’adulte."]),
                         ["Traitement de l’hypertension.", "Chez l’adulte."])
        self.assertEqual(marques.F.depuis_4_1(["Traitement de l’asthme."]), ["Traitement de l’asthme."])


class LecturesALaMain(unittest.TestCase):
    def test_chaque_lecture_est_complete(self):
        frequences = {"tres frequent", "frequent", "peu frequent", "rare", "tres rare", "indeterminee"}
        for nom, l in json.loads((RACINE / "extraction" / "lectures.json").read_text()).items():
            if not isinstance(l, dict) or "effets" not in l:
                continue
            self.assertTrue(l["textes"], nom)
            for organe, frequence, effet in l["effets"]:
                self.assertIn(frequence, frequences, nom)
                self.assertTrue(effet.strip() and len(effet) <= 330, nom)


if __name__ == "__main__":
    unittest.main()
