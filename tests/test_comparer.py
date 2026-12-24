"""python -m unittest discover tests"""
import unittest

from pipeline.comparer import ce_qui_change, comparer, meme_document, proteger, rapport, rapport_marques


def fiche(nom, atc, *effets, **autres):
    return {"n": nom, "atc": atc, "effets": [list(e) for e in effets], **autres}


NAUSEES, TOUX = ("digestif", 1, "Nausées", "Nausées"), ("poumons", 3, "Toux", "Toux")


class Protection(unittest.TestCase):
    publiees = {"1": fiche("A", "X1", NAUSEES), "2": fiche("B", "X2", NAUSEES)}

    def test_document_inchange_la_fiche_neuve_passe(self):
        neuves = {"1": fiche("A", "X1", TOUX), "2": self.publiees["2"]}
        f, g = proteger(neuves, self.publiees, {"1"}, {"1": "a"}, {"1": "a"})
        self.assertEqual((f, g), (neuves, {}))

    def test_corrigee_et_document_change_l_ancienne_reste(self):
        f, g = proteger({"1": fiche("A", "X1", TOUX), "2": self.publiees["2"]}, self.publiees, {"1"}, {"1": "a"}, {"1": "b"})
        self.assertEqual(f, self.publiees)
        self.assertEqual(list(g), ["1"])

    def test_pdf_de_l_ema_redate_sans_changement(self):
        n = {"1": fiche("A", "X1", TOUX)}
        for maintenant, gardee in (("ema 2026-12-21 aa", False), ("ema 2026-12-21 bb", True)):
            self.assertEqual("1" in proteger(n, self.publiees, {"1"}, {"1": "ema 2026-03-12 aa"}, {"1": maintenant})[1], gardee)

    def test_seules_les_rubriques_utilisees_comptent(self):
        avant = "ansm aa ; usages 1 ; effets 2 ; composition 3"
        self.assertTrue(meme_document(avant, "ansm bb ; usages 1 ; effets 2 ; composition 3"))
        self.assertFalse(meme_document(avant, "ansm bb ; usages 1 ; effets 9 ; composition 3"))
        self.assertEqual(ce_qui_change(avant, "ansm bb ; usages 1 ; effets 9 ; composition 3"), "a changé : effets")

    def test_rubriques_introuvables_tout_le_document_compte(self):
        avant = "ansm aa ; usages 1 ; effets 2 ; composition 3"
        self.assertFalse(meme_document(avant, "ansm bb"))
        self.assertTrue(meme_document(avant, "ansm aa"))
        self.assertFalse(meme_document(avant, "ansm, version annoncée pas encore téléchargée bb"))
        self.assertFalse(meme_document(None, None))

    def test_document_disparu_ou_jamais_note(self):
        for avant, maintenant in (({"1": "a"}, {}), ({}, {"1": "a"})):
            self.assertIn("1", proteger({}, self.publiees, {"1"}, avant, maintenant)[1])

    def test_pas_de_doublon_quand_un_autre_medicament_prend_la_place(self):
        f, _ = proteger({"9": fiche("Z", "X1", TOUX), "2": self.publiees["2"]}, self.publiees, {"1"}, {"1": "a"}, {"1": "b"})
        self.assertEqual(sorted(f), ["1", "2"])


class Comparaison(unittest.TestCase):
    def test_tout_changement_est_vu(self):
        avant = {"1": fiche("A", "X1", NAUSEES, TOUX, pour="Toux"), "2": fiche("B", "X2")}
        apres = {"1": fiche("A", "X1", ("digestif", 0, "Nausées", "Nausées"), ("peau", 2, "Rougeur", "Érythème"), pour="Rhume"), "3": fiche("C", "X3")}
        e = comparer(avant, apres)
        self.assertEqual((e["nouvelles"], e["disparues"]), (["3"], ["2"]))
        self.assertEqual(set(e["changees"]["1"]), {"ajoutes", "retires", "frequence", "champs"})
        texte = rapport("jeu", avant, apres, e, {}, {})
        for t in ("ajouté : Érythème (« Rougeur »), peu fréquent", "retiré : Toux", "Nausées, fréquent → très fréquent", "usage en bref", "**B**", "**C**"):
            self.assertIn(t, texte)

    def test_rien_ne_change(self):
        f = {"1": fiche("A", "X1", NAUSEES)}
        self.assertIn("Rien ne change", rapport("jeu", f, f, comparer(f, f), {}, {}))


class Marques(unittest.TestCase):
    A = {"1": {"effets": [["peau", 1, "Boutons", "Rash"]]}, "2": {"effets": [["peau", 1, "Boutons", "Rash"]]}, "3": {"effets": [], "vide": 1}}
    I = [{"n": "X", "p": [{"cis": c, "f": "Gélule", "dose": "1 g"} for c in "123"]}]

    def test_rien(self):
        self.assertEqual(rapport_marques(self.A, self.A, self.I, self.I), "")

    def test_les_memes_changements_sont_groupes(self):
        neuf = {"effets": [["peau", 3, "Boutons", "Rash"]]}
        t = rapport_marques(self.A, {"1": neuf, "2": neuf, "3": neuf}, self.I, self.I)
        self.assertEqual(t.count("fréquence : Rash, fréquent → rare"), 1)
        self.assertIn("(1) et 1 autre boîte", t)
        self.assertIn("Documents enfin lus (1)", t)

    def test_illisible_et_disparue(self):
        t = rapport_marques(self.A, {"1": {"effets": [], "vide": 1}, "3": self.A["3"]}, self.I, self.I)
        self.assertIn("devenus illisibles", t)
        self.assertIn("plus vendues (1)", t)


if __name__ == "__main__":
    unittest.main()
