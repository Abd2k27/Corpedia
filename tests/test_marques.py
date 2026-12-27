"""Le nom d'une boîte, coupé en marque, dose et forme ; et les lectures que l'on refuse. Sans Excipedia, ces tests sont sautés."""
import re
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
    def test_toutes_les_substances(self):
        roles, val, sac = marques.F.roles, ["Valsartan", "25,7 mg"], ["Sacubitril", "24,3 mg"]
        self.assertEqual(roles([["Complexe", ""]], [val, sac]), [(None, val), (None, sac)])
        self.assertEqual(roles([["Oxyde de gadolinium", ""], ["DOTA", ""]], [["Acide gadotérique", "279 mg"]]), [(None, ["Acide gadotérique", "279 mg"])])
        self.assertEqual(roles([["Citrate de caféine", "25 mg"]], [["Caféine", "12,5 mg"], ["Acide citrique", "12,5 mg"]]), [(["Citrate de caféine", "25 mg"], ["Caféine", "12,5 mg"])])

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

    def test_a_boire_seulement_si_c_est_ecrit(self):
        for forme, court in {"solution moussante": "Liquide pour la peau", "solution pour injection": "Injection",
                             "poudre pour usage parentéral": "Injection", "lyophilisat pour usage parentéral": "Injection",
                             "lyophilisat oral": "Comprimé à fondre", "solutions pour colle": "Colle chirurgicale",
                             "suspension pour instillation endotrachéobronchique": "À verser dans la trachée",
                             "solution injectable en seringue préremplie (sous cutanée)": "Seringue à injecter",
                             "solution injectable à usage dentaire": "Injection", "suspension buvable ou rectale": "À boire ou en lavement",
                             "solution": "Solution", "poudre": "Poudre", "poudre orale en sachet": "Poudre à dissoudre",
                             "sirop": "Liquide à boire", "solution buvable en gouttes": "Gouttes à boire"}.items():
            self.assertEqual(marques.courte(forme), court, forme)

    def test_bouts_de_phrase(self):
        f = {"effets": [["sang", 5, "", "Le temps de prothrombine n’a pas été modifié"], ["general", 3, "", "Autres troubles"],
                        ["digestif", 1, "", "Autres troubles gastro-intestinaux"], ["digestif", 4, "", "Iléus (si les conseils n’ont pas été suivis)"],
                        ["immunite", 1, "", "Perfusion (incluant)"], ["general", 2, "Réactions au site", "Réactions au site"], ["general", 2, "Réactions au site, telles que", "Réactions au site, telles que"]], "cote": []}
        self.assertIsNone(marques.nettoyer(f))
        self.assertEqual([e[3] for e in f["effets"]], ["Autres troubles gastro-intestinaux", "Iléus (si les conseils n’ont pas été suivis)", "Réactions au site"])
        self.assertEqual(f["cote"], [["sang", "Le temps de prothrombine n’a pas été modifié"]])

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

    def test_raccorder(self):
        f = {"effets": [["peau", 5, "", "Syndrome de"], ["peau", 5, "", "Stevens-Johnson"], ["psychisme", 2, "", "Idées"],
                        ["psychisme", 2, "", "Comportements suicidaires"], ["foie", 1, "", "Augmentation de"], ["sang", 1, "", "Anémie"],
                        ["seins", 1, "", "Gynécomastie et"],
                        ["os", 0, "", "Déficit en vitamine D"], ["foie", 2, "", "Élévation des"], ["foie", 2, "", "Douleurs abdominales"],
                        ["examens", 1, "", "Perte de"], ["examens", 1, "", "Poids"]], "cote": [], "sans": 0}
        marques.F.raccorder(f, "syndrome de  Stevens-Johnson, idées/comportements suicidaires, augmentation de l’amylase, élévation des ¦ douleurs abdominales § perte de ¦ § ¦ poids")
        self.assertEqual([e[3] for e in f["effets"]], ["Syndrome de Stevens-Johnson", "Idées/comportements suicidaires", "Anémie", "Gynécomastie",
                                                          "Déficit en vitamine D", "Douleurs abdominales", "Perte de poids"])
        self.assertEqual(f["sans"], 2)

    def test_case_coupee_par_la_page(self):
        import pdf
        q = lambda *l, r=1: {"l": list(l), "r": r, "c": 1}
        p = [[q("Psychiatrie", r=1), q("Colère, idées"), q("Peu fréquent")]]
        x = [[q(r=2), q("suicidaires, pleurs"), q()], [q("Manie"), q("Rare")]]
        pdf.suite(p, x)
        self.assertEqual(p[0][1]["l"], ["Colère, idées", "suicidaires, pleurs"])
        self.assertEqual(x, [[q(), q("Manie"), q("Rare")]])
        p, x = [[q("Psychiatrie", r=2), q("Nervosité"), q("Fréquent")], [q("Colère, idées"), q("Peu fréquent")]], [[q(r=2), q("suicidaires"), q()], [q("Manie"), q("Rare")]]
        pdf.suite(p, x)
        self.assertEqual(p[1][0]["l"], ["Colère, idées", "suicidaires"])
        entier = [[q(), q("Pleurs"), q()]]
        pdf.suite(p, entier)
        self.assertEqual(len(entier), 1)

    def test_frequence_sur_deux_lignes(self):
        import extraire
        case = lambda *l: ({"l": list(l)}, True)
        self.assertEqual(extraire.lignes(case("Peu", "Fréquent")), ["Peu Fréquent"])
        self.assertEqual(extraire.lignes(case("Très", "rare")), ["Très rare"])
        self.assertEqual(extraire.lignes(case("Fréquent", "Peu")), ["Fréquent", "Peu"])
        self.assertEqual(extraire.lignes(case("Fréquence", "Fréquent")), ["Fréquence", "Fréquent"])
        self.assertEqual(extraire.lignes(case("Fréquence", "indéterminée")), ["Fréquence indéterminée"])
        self.assertEqual(extraire.organe("Infections and infestations"), "infections")

    def test_fond_blanc(self):
        import pdf
        o = {"object_type": "rect", "fill": True, "stroke": False}
        self.assertTrue(pdf.fond_blanc({**o, "non_stroking_color": (1.0,)}))
        self.assertTrue(pdf.fond_blanc({**o, "non_stroking_color": [1, 1, 1]}))
        self.assertFalse(pdf.fond_blanc({**o, "non_stroking_color": (0.0,)}))
        self.assertFalse(pdf.fond_blanc({**o, "stroke": True, "non_stroking_color": (1.0,)}))
        self.assertFalse(pdf.fond_blanc({"object_type": "char", "non_stroking_color": (1.0,)}))

    def test_notes_sous_le_tableau(self):
        import extraire
        note = lambda t: bool(extraire.NOTE.search(extraire.norm(t)))
        for t in ("Inclut les termes éruption cutanée maculopapuleuse", "« Anémie » inclut : anémie", "«Hypothyroïdie » inclut : hypothyroïdie", "L’ataxie inclut l’ataxie et la dysmétrie"):
            self.assertTrue(note(t), t)
        for t in ("Réactions d’hypersensibilité (incluant rash, urticaire)", "Infections urinaires", "Céphalée"):
            self.assertFalse(note(t), t)

    def test_effet_en_minuscule_sous_sa_frequence(self):
        import extraire
        case = lambda *l: ({"l": list(l)}, True)
        self.assertEqual(extraire.lignes(case("Fréquent", "faiblesse musculaire")), ["Fréquent", "faiblesse musculaire"])

    def test_tableau_en_colonnes(self):
        """deux fréquences d'un tableau sans traits ne se collent plus"""
        import pdf
        class Page:
            height = 800
            def __init__(s, mots):
                s.chars = [{"text": "x", "size": 11}]; s.mots = mots
            def filter(s, f): return s
            def extract_words(s, **k):
                return [{"text": t, "x0": x, "x1": x + 5 * len(t), "top": y, "bottom": y + 11} for x, y, t in s.mots]
        mots = [(70, 100, "Affections"), (123, 100, "cardiaques"), (240, 100, "Fréquent"), (330, 100, "palpitations"),
                (240, 114, "Peu"), (258, 114, "fréquent"), (330, 114, "bradycardie,"), (330, 128, "arythmie"),
                (70, 142, "Affections"), (123, 142, "vasculaires"), (240, 142, "Rare"), (330, 142, "hypotension")]
        haut, bas, lignes = pdf.en_colonnes(Page(mots), {})
        self.assertEqual(lignes, ["Affections cardiaques", "Fréquent : palpitations", "Peu fréquent : bradycardie, arythmie", "Affections vasculaires", "Rare : hypotension"])

    def test_plusieurs_tableaux(self):
        """un second tableau d'effets, après « Description… », est lu avec ses fréquences ; les explications qui suivent ne le sont pas"""
        import extraire
        c = lambda *t: [{"l": [x], "r": 1, "c": 1} for x in t]
        titre = lambda x: [{"l": [x], "r": 1, "c": 2}]
        tab = lambda a, b, d: ("t", [titre("Affections cardiaques"), c("Fréquent", a), titre("Affections vasculaires"), c("Rare", b), titre("Affections gastro-intestinales"), c("Peu fréquent", d)])
        o = [tab("Palpitations", "Hypotension", "Nausées"), ("l", "Description des effets indésirables sélectionnés"), ("l", "Association avec l'insuline"),
             tab("Tachycardie", "Vascularite", "Diarrhée"), ("l", "Affections cardiaques"), ("l", "Rare : explication")]
        k = extraire.lire_tout(o)
        self.assertEqual([(e["effet"], e["frequence"]) for e in k.e], [("Palpitations", "frequent"), ("Hypotension", "rare"), ("Nausées", "peu frequent"),
                         ("Tachycardie", "frequent"), ("Vascularite", "rare"), ("Diarrhée", "peu frequent")])

    def test_placebo_dans_le_titre(self):
        """« essais contre placebo » dans le titre du tableau n'en fait pas une comparaison au placebo"""
        import extraire
        c = lambda *t: [{"l": [x] if x else [], "r": 1, "c": 1} for x in t]
        rangs = [c("Affections cardiaques", "Fréquent", "syncope"), c("Affections vasculaires", "Rare", "hypotension")]
        k = extraire.M(); k.table([[{"l": ["Tableau 1 : effets observés dans les essais contre placebo"], "r": 1, "c": 3}]] + rangs)
        self.assertEqual([(e["effet"], e["frequence"]) for e in k.e], [("syncope", "frequent"), ("hypotension", "rare")])
        k = extraire.M(); k.table([c("Classe", "Fréquence", "Placebo")] + rangs)
        self.assertEqual(k.e, [])

    def test_deuxieme_frequence(self):
        """une autre fréquence au milieu d'une ligne ouvre un autre groupe, sans couper « Très fréquent »"""
        import extraire
        self.assertEqual(extraire.recoller(["Fréquent : diarrhée Rare : amylasémie"]), ["Fréquent : diarrhée", "Rare : amylasémie"])
        self.assertEqual(extraire.recoller(["Rare : apathieFréquence indéterminée : malaise"]), ["Rare : apathie", "Fréquence indéterminée : malaise"])
        self.assertEqual(extraire.recoller(["Très fréquent : toux"]), ["Très fréquent : toux"])

    def test_restes_de_phrase(self):
        import extraire, fiches
        reste = lambda t: bool(fiches.RESTE.search(extraire.norm(t)))
        for t in ("Dose-dépendante", "En général réversibles à l'arrêt du traitement", "A faibles doses", "Rash inclut rash"): self.assertTrue(reste(t), t)
        for t in ("Hypothermie dose-dépendante", "Parmi lesquelles bronchospasme", "À fortes doses : thrombopénie", "Augmentation de la fréquence cardiaque"): self.assertFalse(reste(t), t)

    def test_titres_de_frequence(self):
        """deux fréquences dans un même titre : la plus haute ; si l'une est indéterminée, on ne rassure pas"""
        import extraire
        for t, f in (("Peu fréquent/rare", "peu frequent"), ("Rare / Très rare (expérience post-commercialisation)", "rare"), ("Très rares, y compris cas isolés < 1/10.000", "tres rare"),
                     ("Très fréquent Tous grades", "tres frequent"), ("Effets indésirables peu fréquents (> 1/1000, < 1/100)", "peu frequent"), ("Diarrhée fréquente", None)):
            self.assertEqual(extraire.seule(t), f, t)

    def test_organe_de_la_premiere_colonne(self):
        import extraire
        self.assertEqual(extraire.colonne1("Psychiatrie"), "psychisme")
        self.assertIsNone(extraire.colonne1("Psychose"))
        self.assertIsNone(extraire.organe("Blessures"))

    def test_nombres_a_cote_des_frequences(self):
        """« Tous grades n (%) » à côté d'une colonne de fréquence : la fréquence écrite compte, pas les nombres"""
        import extraire
        c = lambda *t: [{"l": [x] if x else [], "r": 1, "c": 1} for x in t]
        k = extraire.M(); k.table([c("Classe de systèmes d'organes", "Fréquence", "Effets indésirables", "Tous grades n (%)"), c("Affections cardiaques", "Fréquent", "Palpitations", "12 (3)"),
                                   c("Affections vasculaires", "Rare", "Hypotension", "1 (< 1)"), c("Affections gastro-intestinales", "Peu fréquent", "Nausées", "4 (1)")])
        self.assertEqual([(e["organe"], e["effet"], e["frequence"]) for e in k.e], [("coeur", "Palpitations", "frequent"), ("vaisseaux", "Hypotension", "rare"), ("digestif", "Nausées", "peu frequent")])

    def test_contradiction_dans_la_rangee(self):
        """« Très rare | … | fréquence indéterminée » : indéterminée"""
        import extraire
        c = lambda *t: [{"l": [x] if x else [], "r": 1, "c": 1} for x in t]
        k = extraire.M(); k.table([c("Classe de systèmes d'organes", "Fréquence", "Effets indésirables", "Tous grades n (%)"), c("Affections cardiaques", "Fréquent", "Palpitations", "12 (3)"),
                                   c("Affections vasculaires", "Rare", "Anévrisme", "Fréquence indéterminée"), c("Affections gastro-intestinales", "Peu fréquent", "Nausées", "4 (1)"), c("Affections hépatobiliaires", "Fréquent", "Hépatite", "9 (2)")])
        self.assertEqual([e["frequence"] for e in k.e], ["frequent", "indeterminee", "peu frequent", "frequent"])

    def test_noms_propres(self):
        import extraire
        def nom(t, f="frequent"):
            k = extraire.M(); k.e = [{"organe": "sang", "effet": t, "frequence": f}]; extraire.propres(k)
            return (k.e[0]["effet"], k.e[0]["frequence"]) if k.e else None
        for t, a in (("Neutropénie (53,6 %) (G3/4 : 46,0 %)", "Neutropénie"), ("O thrombocytopénie", "O thrombocytopénie"), ("o thrombocytopénie", "thrombocytopénie"), ("+anémie", "anémie"), ("obésité", "obésité"), ("oedème", "oedème"),
                     ("Anémie 918 (61,2) 617 (41,1) 26 (1,7)", "Anémie"), ("Douleur au site d’administration", "Douleur au site d’administration"), ("Fièvre (> 39 °C)", "Fièvre (> 39 °C)")):
            self.assertEqual(nom(t)[0], a)
        self.assertEqual(nom("Vasospasme (très rare)", "rare"), ("Vasospasme", "tres rare"))
        self.assertIsNone(nom("Terme préférentiel"))

    def test_frequences_sur_une_ligne(self):
        import extraire
        self.assertEqual(extraire.etages([("l", "Très fréquent Hypophosphatémie Fréquent Augmentation de la créatinémie, hypocalcémie Peu fréquent Hypokaliémie")]),
                         [("l", "Très fréquent Hypophosphatémie"), ("l", "Fréquent Augmentation de la créatinémie, hypocalcémie"), ("l", "Peu fréquent Hypokaliémie")])
        phrase = [("l", "Les effets les plus fréquents sont les nausées. Rare Cas isolé")]
        self.assertEqual(extraire.etages(phrase), phrase)

    def test_sous_titres(self):
        """« Manifestations cutanées : » change d'organe ; « USAGE LOCAL » ferme l'organe d'avant ; aucun des deux n'est un effet"""
        import extraire
        k = extraire.M()
        for l in ("Troubles digestifs :", "Nausées", "Manifestations cutanées :", "Prurit", "Affections oculaires", "Cataracte", "USAGE LOCAL", "calcifications locales"): k.ligne(l)
        self.assertEqual([(e["organe"], e["effet"]) for e in k.e], [("digestif", "Nausées"), ("peau", "Prurit"), ("yeux", "Cataracte")])
        self.assertIsNone(extraire.sous_titre("Réaction anaphylactique"))
        self.assertIsNone(extraire.sous_titre("Troubles du sommeil :"))

    def test_puce_o_avant_une_frequence(self):
        import extraire
        k = extraire.M()
        for l in ("Affections psychiatriques", "o fréquemment : euphorie, insomnie", "o rarement : convulsions"): k.ligne(l)
        self.assertEqual([(e["effet"], e["frequence"]) for e in k.e], [("euphorie", "frequent"), ("insomnie", "frequent"), ("convulsions", "rare")])

    def test_phrases_des_cas(self):
        """« Des cas de X ont été rapportés » rejoint son organe ; un lien mis en doute, une autre classe ou un mot vague restent dans le texte"""
        import extraire
        def lu(*lignes):
            k = extraire.M()
            for l in lignes: k.ligne(l)
            return [(e["organe"], e["effet"], e["frequence"]) for e in extraire.cas(k).e]
        self.assertEqual(lu("Affections du système nerveux", "Des cas de convulsions ont été rapportés."), [("nerfs", "convulsions", "indeterminee")])
        self.assertEqual(lu("Affections gastro-intestinales", "De très rares cas de pancréatite ont été rapportés."), [("digestif", "pancréatite", "tres rare")])
        self.assertEqual(lu("Affections du système nerveux", "Dans de très rares cas, des convulsions ont été observées.")[0][2], "tres rare")
        # la fréquence de la liste ne vaut pas pour la phrase qui la suit ; un effet déjà lu n'est pas répété
        self.assertEqual(lu("Affections du système nerveux", "Rare : céphalées", "Des cas de convulsions et de céphalées ont été rapportés."),
                         [("nerfs", "céphalées", "rare"), ("nerfs", "convulsions", "indeterminee")])
        for doute in ("Des cas de convulsions ont été rapportés, mais aucune relation de causalité n'a été établie.",
                      "Des cas de convulsions ont été rapportés avec des antibiotiques de la même classe thérapeutique.",
                      "Des cas de convulsions ont été rapportés à l'arrêt du traitement.", "Une augmentation a été observée."):
            self.assertEqual(lu("Affections du système nerveux", doute), [])

    def test_lettre_de_renvoi(self):
        import fiches
        for t, attendu in {"Constipationf": "Constipation", "Constipation": "Constipation", "Fatigue": "Fatigue", "Urticaire éventuellement géante": "Urticaire éventuellement géante"}.items():
            self.assertEqual(fiches.sans_renvoi(t), attendu)

    def test_dose_dans_le_nom(self):
        """le document de la bonne dose, pas celui de la dose voisine"""
        import ema
        self.assertEqual(ema.nombres("STELARA 45 mg, solution"), ema.nombres("stelara 45 mg"))
        self.assertNotEqual(ema.nombres("STELARA 45 mg, solution"), ema.nombres("stelara 90 mg"))

    def test_titres_du_pdf_mal_ecrits(self):
        """les titres vus dans Zebinix, Ifirmasta, Tavlesse, Fylrevy, Hemangiol, Orphacol et Increlex"""
        import ema
        import pdf
        for rubrique, debut, fin in (("4.1", "4.1\n", "4.2 Posologie"), ("4.1", "4.1 Indication thérapeutique", "4.2. Posologie"), ("4.8", "4.8 Effets indisérables", "4,9 Surdosage"), ("4.8", "4.8 Effets indésirables", "4.9 Surdose")):
            a, b = ema.RUBRIQUES[rubrique]
            self.assertTrue(re.search(a, debut, re.M), debut)
            self.assertTrue(re.search(b, fin, re.M), fin)
        avant = pdf.pdf_en_texte
        try:
            for t in ("\n1 DÉNOMINATION DU MÉDICAMENT\nX 5 mg\n2 COMPOSITION QUALITATIVE", "\n1. DÉNOMIMATION DU MÉDICAMENT\nX\n2. COMPOSITION QUALITATIVE", "\n1. Dénomination du médicament\nX\n2. Composition qualitative et quantitative\n"):
                pdf.pdf_en_texte = lambda f, t=t: t
                self.assertTrue(pdf.DEBUT_RCP.search(pdf.texte.__wrapped__("x")), t)
        finally:
            pdf.pdf_en_texte = avant

    def test_titre_d_organe_sur_deux_rangees(self):
        """Imraldi : « Affections du système » puis « immunitaire » sur la rangée suivante"""
        import ema
        q = lambda t: {"l": [t], "r": 1, "c": 1}
        o = [("t", [[q("Affections du système"), q("Fréquent"), q("Hypersensibilité, allergies")], [q("immunitaire"), q(""), q("saisonnières")], [q("Affections du système"), q("Fréquent"), q("Céphalée")]])]
        l = ema.recoller_titres(o)[0][1]
        self.assertEqual([len(l), l[0][0]["l"], l[0][2]["l"]], [2, ["Affections du système", "immunitaire"], ["Hypersensibilité, allergies", "saisonnières"]])

    def test_rien_a_signaler(self):
        """« aucun effet connu » seulement si le document ne dit rien d'autre"""
        import marques as M
        for d in (["Sans objet"], ["Aucun connu."], ["Aux doses préconisées, aucun effet indésirable n’a été rapporté. Voir rubrique 4.9."], ["Aucun effet indésirable connu.", "En cas de survenue d'effets indésirables, consulter un professionnel de santé."]):
            self.assertTrue(M.rien(d), d)
        for d in (["Aucun effet indésirable n'a été rapporté. Le traitement avec de l'or peut provoquer des réactions d'hypersensibilité."], ["Aucun effet indésirable grave n'a été observé à ce jour."], ["Voir rubrique 4.9."], ["Sans objet", "Rarement : nausées"]):
            self.assertFalse(M.rien(d), d)

    def test_code_de_l_ema(self):
        """Duoplavin et Amgevita : la base officielle donne un autre code que l'EMA, ou aucun"""
        import telecharger as T
        fr = {"EMEA/H/C/000874": {}, "EMEA/H/C/004212": {}, "EMEA/H/C/000001": {}}
        for cis, code, attendu in (("61952274", "EMEA/H/C/001143", "EMEA/H/C/000874"), ("67755508", "", "EMEA/H/C/004212"), ("1", "EMEA/H/C/000001", "EMEA/H/C/000001"), ("2", "EMEA/H/C/999999", "EMEA/H/C/999999")):
            self.assertEqual(T.code_ema({"cis": cis, "code_ema": code}, fr), attendu)

    def test_lettre_seule_dans_sa_balise(self):
        """« 4.2. P<span>osologie » (Primacaine) : sans ce titre, les usages étaient perdus"""
        import extraire as X
        t = dict(X.TITRES)["RcpPosoAdmin"]
        self.assertTrue(re.search(t, "4.2. P osologie"))
        self.assertTrue(re.search(t, "4.2. Posologie"))

    def test_nombre(self):
        self.assertEqual([marques.nombre(x) for x in ("1.000.000", "2,5", "80", "")], [1000000, 2.5, 80, 0])


if __name__ == "__main__":
    unittest.main()
