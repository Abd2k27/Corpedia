"""Le jeu de l'ANSM n'est plus publié : on garde le dernier connu. Toute autre erreur doit arrêter le passage."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "extraction"))
import jeu
from pipeline.passage import jeu_introuvable, ticket


class Reponse:
    def __init__(self, code):
        self.code = code

    def telecharger(self, url):
        if self.code == 200:
            return b'{"resources": []}'
        r = requests.Response()
        r.status_code = self.code
        raise requests.HTTPError(response=r)


class Jeu(unittest.TestCase):
    def test_introuvable_ou_en_panne(self):
        self.assertEqual(jeu.annonce(Reponse(200), "u"), {"resources": []})
        for code in (404, 410):
            self.assertIsNone(jeu.annonce(Reponse(code), "u"))
        for code in (403, 429, 500, 503):
            with self.assertRaises(requests.HTTPError):
                jeu.annonce(Reponse(code), "u")

    def test_garde_le_plus_recent(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(jeu, "D", Path(d)):
            with self.assertRaises(SystemExit):  # aucun jeu gardé : on ne continue pas à vide
                jeu.noter(Path(d) / "R", True)
            for v in ("2026-12-02_a", "2026-12-14_b"):
                (Path(d) / "ansm" / v / "extrait").mkdir(parents=True)
            jeu.noter(Path(d) / "R", True)
            self.assertEqual(json.loads((Path(d) / "jeu.json").read_text()), {"version": "2026-12-14_b", "absent": True})

    def test_signale(self):
        self.assertIn("14 décembre 2026", jeu_introuvable("14 décembre 2026"))
        self.assertIn("introuvable", ticket("x", [], [], "a/b", True, "14 décembre 2026"))
        self.assertNotIn("introuvable", ticket("x", [], [], "a/b", True))


if __name__ == "__main__":
    unittest.main()
