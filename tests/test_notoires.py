"""Les ingrédients à signaler : seulement ceux que le document de la boîte déclare « à effet notoire »."""
import json
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "extraction"))
import notoires


def signaler(lignes, noms, nom="", r44=(), actifs=()):
    phrases, _ = notoires.declaration(lignes, r44, nom)
    return notoires.signaler(phrases, noms, actifs)[0]


class Notoires(unittest.TestCase):
    def test_spasfon(self):
        r2 = ["Excipients à effet notoire : Chaque comprimé contient 23,77 mg d’amidon de blé, 140 mg de lactose monohydraté et 206,5 mg de saccharose.",
              "Pour la liste complète des excipients, voir rubrique 6.1."]
        noms = ["Lactose monohydraté", "Saccharose", "Amidon de blé", "Acide stéarique", "Talc", "Gélatine"]
        self.assertEqual(signaler(r2, noms), ["Amidon de blé", "Lactose monohydraté", "Saccharose"])

    def test_fiche_spasfon_du_site(self):
        f = json.loads((RACINE / "site/marques/68081368.json").read_text())
        self.assertEqual(f["note"], ["Amidon de blé", "Lactose monohydraté", "Saccharose"])

    def test_meme_substance_ecrite_autrement(self):
        for ecrit, ingredient in {"lactose": "Lactose monohydraté", "lactose (sous forme monohydratée)": "Monohydrate de lactose",
                                  "jaune orangé S (E110)": "Laque aluminique de jaune orangé S", "éthanol": "Alcool à 96 pour cent",
                                  "sorbitol (E420)": "Sorbitol liquide non cristallisable", "propylène glycol": "Propylèneglycol",
                                  "métabisulfite de sodium": "Disulfite de sodium", "lactose anhydre": "Lactose monohydraté"}.items():
            self.assertEqual(signaler([f"Excipient à effet notoire : {ecrit}."], [ingredient, "Talc"]), [ingredient], ecrit)

    def test_substances_voisines(self):
        for ecrit, ingredient in {"saccharose": "Stéarate de saccharose", "propylène glycol": "Monocaprylate de propylène glycol",
                                  "éthanol": "Alcool polyvinylique", "huile de ricin": "Huile de ricin hydrogénée",
                                  "glycérol": "Monostéarate de glycérol", "sodium": "Chlorure de sodium", "sulfites": "Métabisulfite de sodium"}.items():
            self.assertEqual(signaler([f"Excipient à effet notoire : {ecrit}."], [ingredient]), [], ecrit)

    def test_rien_sans_declaration(self):
        self.assertEqual(signaler(["Pour un comprimé.", "Pour la liste complète des excipients, voir rubrique 6.1."], ["Lactose monohydraté"]), [])
        self.assertEqual(signaler(["Excipient à effet notoire : aspartam.", "Les patients intolérants au lactose ne doivent pas le prendre."], ["Lactose", "Aspartam"]), ["Aspartam"])

    def test_deux_lactoses(self):
        noms = ["Lactose monohydraté", "Lactose anhydre"]
        self.assertEqual(signaler(["Excipient à effet notoire : 56 mg de lactose anhydre."], noms), ["Lactose anhydre"])
        self.assertEqual(signaler(["Excipient à effet notoire : lactose."], noms), sorted(noms))

    def test_chaque_dosage_a_sa_liste(self):
        r2 = ["Produit 5 mg, comprimés pelliculés", "Chaque comprimé contient 5 mg de substance.", "Excipient à effet notoire : tartrazine (E102).",
              "Produit 10 mg, comprimés pelliculés", "Chaque comprimé contient 10 mg de substance.", "Excipient à effet notoire : jaune orangé S (E110)."]
        noms = ["Tartrazine", "Jaune orangé S"]
        self.assertEqual(signaler(r2, noms, "PRODUIT 5 mg, comprimé pelliculé"), ["Tartrazine"])
        self.assertEqual(signaler(r2, noms, "PRODUIT 10 mg, comprimé pelliculé"), ["Jaune orangé S"])

    def test_declaration_en_rubrique_4_4(self):
        r44 = ["Excipients à effet notoire", "Ce médicament contient 0,4 mg de polysorbate 80 par dose.", "Les polysorbates peuvent provoquer des allergies."]
        self.assertEqual(signaler([], ["Polysorbate 80", "Saccharose"], r44=r44), ["Polysorbate 80"])

    def test_mots_de_mise_en_page(self):
        r2 = ["Excipient à effet notoire : chaque dose pour injection contient 2 mg de sorbitol."]
        self.assertEqual(signaler(r2, ["Eau pour injection", "Sorbitol", "20 mg gélules"]), ["Sorbitol"])


if __name__ == "__main__":
    unittest.main()
