import unittest

from pipeline.comparer import comparer, rapport
from pipeline.passage import a_signaler, date_du_jeu, empreinte, ticket

RAPPORT = "# Proposition de mise à jour\n\nJeu officiel : `2026-12-14_x`. 118 fiches automatiques.\n\n## Fiches qui changent (1)\n"


class Passage(unittest.TestCase):
    def test_la_meme_proposition_d_un_autre_jeu_est_reconnue(self):
        self.assertEqual(empreinte(RAPPORT), empreinte(RAPPORT.replace("12-14_x", "12-28_y")))
        self.assertNotEqual(empreinte(RAPPORT), empreinte(RAPPORT + "- ajouté : Toux"))

    def test_date(self):
        self.assertEqual([date_du_jeu("2026-12-14_x"), date_du_jeu("2027-02-01_y")], ["14 décembre 2026", "1er février 2027"])

    def test_ticket(self):
        t = ticket(RAPPORT, [{"nom": "c", "ok": True, "detail": {}}], [], "a/b", True)
        self.assertIn("a/b/compare/main...proposition-fiches", t)
        self.assertIn("Fiches qui changent", t)
        self.assertNotIn("Avertissements", t)
        self.assertNotIn("compare", ticket(RAPPORT, [], [], "a/b", False))

    def test_ticket_avertissement_echec_mention_et_longueur(self):
        c = [{"nom": "second_lecteur", "ok": False, "detail": {"à regarder": ["x"], "vide": 0}}]
        t = ticket(RAPPORT + "@quelqu_un\n" + "- ligne\n" * 20000, c, [["NOM", "url", "404"]], "a/b", True)
        self.assertIn("second_lecteur", t)
        self.assertNotIn("vide", "\n".join(a_signaler(c)))
        self.assertIn("NOM : 404", t)
        self.assertNotIn("@quelqu_un", t)
        self.assertLess(len(t), 65000)
        self.assertIn("coupé", t)


class Composition(unittest.TestCase):
    def test_le_rapport_dit_quels_excipients_changent(self):
        a, b = ({"n": "A", "effets": [], "ex": [["Noyau", noms]]} for noms in (["Talc", "Cire blanche cire"], ["Talc", "Cire blanche"]))
        t = rapport("j", {"1": a}, {"1": b}, comparer({"1": a}, {"1": b}), {}, {})
        self.assertIn("modifié : composition\n  - retiré : Cire blanche cire\n  - ajouté : Cire blanche\n", t)


if __name__ == "__main__":
    unittest.main()
