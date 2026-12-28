"""Les ingrédients à signaler : seulement ceux que le document de la boîte déclare « à effet notoire »."""
import json
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "extraction"))
import notoires


def signaler(lignes, noms, nom="", r44=(), actifs=(), r61=()):
    phrases, _ = notoires.declaration(lignes, r44, nom)
    return notoires.signaler(phrases, noms, actifs, notoires.contenus(r61, noms))[0]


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
                                  "éthanol": "Alcool polyvinylique",
                                  "glycérol": "Monostéarate de glycérol", "sodium": "Chlorure de sodium", "sulfites": "Laurilsulfate de sodium", "lécithine de tournesol": "Huile de soja"}.items():
            self.assertEqual(signaler([f"Excipient à effet notoire : {ecrit}."], [ingredient]), [], ecrit)

    def test_rien_sans_declaration(self):
        self.assertEqual(signaler(["Pour un comprimé.", "Pour la liste complète des excipients, voir rubrique 6.1."], ["Lactose monohydraté"]), [])
        self.assertEqual(signaler(["Excipient à effet notoire : aspartam.", "Les patients intolérants au lactose ne doivent pas le prendre."], ["Lactose", "Aspartam"]), ["Aspartam"])

    def test_deux_lactoses(self):
        noms = ["Lactose monohydraté", "Lactose anhydre"]
        self.assertEqual(signaler(["Excipient à effet notoire : 56 mg de lactose anhydre."], noms), sorted(noms)) # avec ou sans eau, c'est du lactose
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

    def test_mise_en_garde_en_rubrique_4_4(self):
        noms = ["Alcool benzylique", "Lactose monohydraté", "Talc"]
        for phrase, attendu in {"Ce médicament contient de l’alcool benzylique qui peut provoquer des réactions allergiques.": ["Alcool benzylique"],
                                "En raison de la présence de lactose, ce médicament est contre-indiqué en cas de galactosémie.": ["Lactose monohydraté"],
                                "Ce médicament ne contient pas de lactose.": [], "Eviter les autres médicaments contenant du lactose.": [],
                                "De nombreuses spécialités contenant divers excipients tels que du lactose ont été associées à ce risque.": [],
                                "Les patients intolérants au lactose ne doivent pas prendre ce médicament.": []}.items():
            self.assertEqual(signaler([], noms, "PRODUIT 5 mg, comprimé", r44=[phrase]), attendu, phrase)

    def test_parentheses_de_la_rubrique_6_1(self):
        r61 = ["Microgranules neutres (saccharose et amidon de maïs), arôme cerise (alcoolat obtenu par distillation), Opadry blanc (hypromellose, lactose monohydraté), talc."]
        noms = ["Microgranules neutres", "Arôme cerise", "Opadry blanc", "Talc"]
        for ecrit, attendu in {"saccharose": "Microgranules neutres", "éthanol": "Arôme cerise", "lactose": "Opadry blanc"}.items():
            self.assertEqual(signaler([f"Excipient à effet notoire : {ecrit}."], noms, r61=r61), [attendu], ecrit)

    def test_familles(self):
        for ecrit, noms, attendu in [("sulfites", ["Métabisulfite de sodium", "Laurilsulfate de sodium"], ["Métabisulfite de sodium"]),
                                     ("parahydroxybenzoates (de propyle E216 et de butyle)", ["Parahydroxybenzoate de butyle", "Parahydroxybenzoate de propyle"], ["Parahydroxybenzoate de butyle", "Parahydroxybenzoate de propyle"]),
                                     ("colorant azoïque (0,20 mg)", ["Laque aluminique jaune orangé S", "Oxyde de fer jaune"], ["Laque aluminique jaune orangé S"]),
                                     ("sodium", ["Chlorure de sodium"], [])]:
            self.assertEqual(signaler([f"Excipient à effet notoire : {ecrit}."], noms), attendu, ecrit)

    def test_soja_et_ricin(self):
        self.assertEqual(signaler(["Excipient à effet notoire : lécithine de soja."], ["Huile de soja", "Lécithine", "Talc"]), ["Huile de soja", "Lécithine"])
        self.assertEqual(signaler(["Excipient à effet notoire : huile de soja."], ["Huile de soja partiellement hydrogénée", "Huile de tournesol"]), ["Huile de soja partiellement hydrogénée"])
        self.assertEqual(signaler(["Excipient à effet notoire : huile de ricin hydrogénée."], ["Huile de ricin"]), ["Huile de ricin"])
        self.assertEqual(signaler(["Excipient à effet notoire : huile de ricin."], ["Huile de ricin", "Huile de ricin hydrogénée"]), ["Huile de ricin"])

    def test_fautes_de_frappe(self):
        for ecrit, ingredient in {"1,15 g d’alccol cetostéarylique": "Alcool cetostéarylique", "80 mg de lactose monohydraté": "Lacotse monohydraté",
                                  "964 mg d’hydoxypropylbetadex": "Hydroxypropylbetadex", "96 mg sorbitol parcomprimé": "Sorbitol"}.items():
            self.assertEqual(signaler([f"Excipient à effet notoire : {ecrit}."], [ingredient]), [ingredient], ecrit)

    def test_mots_de_mise_en_page(self):
        r2 = ["Excipient à effet notoire : chaque dose pour injection contient 2 mg de sorbitol."]
        self.assertEqual(signaler(r2, ["Eau pour injection", "Sorbitol", "20 mg gélules"]), ["Sorbitol"])

    def aussi(self, lignes, noms, r44=(), actifs=()):
        phrases, _ = notoires.declaration(lignes, r44, "")
        note, reste = notoires.signaler(phrases, noms, actifs)
        return notoires.aussi(phrases, reste, note, actifs)

    def test_aussi_ce_que_la_composition_ne_montre_pas(self):
        r2 = ["Excipients à effet notoire : aspartam (E951), source de phénylalanine, maltodextrine (source de glucose), sodium."]
        self.assertEqual(self.aussi(r2, ["Aspartam", "Maltodextrine"]), ["phénylalanine", "glucose"])

    def test_aussi_ne_repete_pas_un_surlignage(self):
        r2 = ["Excipients à effet notoire : lactose, huile de ricin."]
        self.assertEqual(self.aussi(r2, ["Lactose monohydraté", "Huile de ricin hydrogénée"]), [])

    def test_aussi_ne_lit_pas_ce_qui_parle_des_patients(self):
        r44 = ["Ce médicament contient du lactose : les patients présentant une intolérance au galactose ou une malabsorption du glucose ne doivent pas le prendre."]
        self.assertEqual(self.aussi([], ["Lactose monohydraté"], r44), [])

    def test_aussi_gluten(self):
        blé = "Excipients à effet notoire : amidon de blé (contenant du gluten)."
        self.assertEqual(self.aussi([blé], ["Amidon de blé"]), ["gluten"])
        peu = "Ce médicament contient une très faible teneur en gluten (provenant de l’amidon de blé)."
        self.assertEqual(self.aussi([blé], ["Amidon de blé"], [peu]), ["gluten en très faible quantité"])

    def test_aussi_jamais_la_substance_active(self):
        r2 = ["Excipients à effet notoire : glucose, lactose."]
        self.assertEqual(self.aussi(r2, ["Talc"], actifs=["Glucose monohydraté"]), ["lactose"])

    def test_aussi_glucose_du_mais(self):
        r44 = ["Ce médicament contient du glucose dérivé du maïs, qui peut provoquer des réactions allergiques."]
        self.assertEqual(self.aussi([], ["Eau pour préparations injectables"], r44, ["Glucose anhydre"]), ["glucose dérivé du maïs"])

    def test_aussi_dans_les_fiches(self):
        for f in (RACINE / "site/marques").glob("[0-9]*.json"):
            a = json.loads(f.read_text()).get("aussi")
            if a is not None:
                self.assertTrue(a and set(a) <= set(notoires.AUSSI.values()) | {"gluten en très faible quantité"}, f.name)


if __name__ == "__main__":
    unittest.main()
