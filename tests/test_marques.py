"""Le nom d'une boîte, coupé en marque, dose et forme ; et les lectures que l'on refuse. Sans Excipedia, ces tests sont sautés."""
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "extraction"))
sys.argv = [sys.argv[0], str(RACINE.parent / "Excipedia")]
try:
    import marques
except (Exception, SystemExit) as e:  # sur GitHub, les données arrivent après les tests : extraire.py s’arrête faute de jeu officiel
    marques = None
    raison = f"{type(e).__name__} : {e}"


@unittest.skipIf(marques is None, "données d'Excipedia absentes")
class Marques(unittest.TestCase):
    def test_decouper(self):
        for nom, attendu in {
            "DOLIPRANE ADULTES 1000 mg, suppositoire": ("DOLIPRANE", "1000 mg", "suppositoire", "adultes"),
            "MOUNJARO 5 mg/dose KwikPen solution injectable en stylo pré-rempli": ("MOUNJARO", "5 mg/dose KwikPen", "solution injectable en stylo pré-rempli", ""),
            "DICLOFENAC EG 50 mg,comprimé gastro-résistant": ("DICLOFENAC EG", "50 mg", "comprimé gastro-résistant", ""),
            "BIAFINE, émulsion pour application cutanée": ("BIAFINE", "", "émulsion pour application cutanée", ""),
        }.items():
            self.assertEqual(marques.decouper(nom), attendu)

    def test_formes(self):
        for forme, court in {"collyre en solution": "Collyre", "suspension buvable en sachet": "Liquide à boire",
                             "pommade ophtalmique": "Pommade pour les yeux", "gélule": "Gélule",
                             "solution pour application cutanée": "Liquide pour la peau", "solution pour perfusion": "Perfusion"}.items():
            self.assertEqual(marques.courte(forme), court, forme)

    def test_tableau_mal_suivi(self):
        f = {"effets": [["yeux", 1, "", "Système digestif"]], "cote": []}
        self.assertIn("mal suivi", marques.nettoyer(f))

    def test_frequence_prise_pour_un_effet(self):
        f = {"effets": [["examens", 5, "", "Fréquent (≥ 1/100 à < 1/10)"]], "cote": []}
        self.assertIn("mal suivi", marques.nettoyer(f))

    def test_signe_superieur(self):
        import extraire
        self.assertEqual(extraire.ge([("t", [[{"l": ["Fréquent", "³ 1/100 à < 1/10"]}]])]),
                         [("t", [[{"l": ["Fréquent", "≥ 1/100 à < 1/10"]}]])])
        self.assertEqual(extraire.ge("10 cellules/mm³"), "10 cellules/mm³")

    def test_rangee_incomplete(self):
        import ema
        case = lambda *l, r=1: {"l": list(l), "r": r, "c": 1}
        entier = [[case("Affections cardiaques", r=2), case("Fréquent"), case("Toux")], [case("Rare"), case("Rhume")]]
        self.assertFalse(ema.douteux([("t", entier)]))
        self.assertTrue(ema.douteux([("t", entier + [[case("Fréquent"), case("Nausées")]])]))

    def test_vrais_effets_gardes(self):
        f = {"effets": [["coeur", 1, "", "Fréquence cardiaque augmentée"], ["nerfs", 1, "", "Affection du nerf optique"]], "cote": []}
        self.assertIsNone(marques.nettoyer(f))
        self.assertEqual(len(f["effets"]), 2)

    def test_nombre(self):
        self.assertEqual([marques.nombre(x) for x in ("1.000.000", "2,5", "80", "")], [1000000, 2.5, 80, 0])


if __name__ == "__main__":
    unittest.main()
