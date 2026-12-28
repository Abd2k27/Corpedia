"""Les nombres de la page « Corpedia en chiffres », recomptés ici d'une autre façon que dans outils/chiffres.mjs."""
import json
import re
import shutil
import struct
import subprocess
import unittest
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent


@unittest.skipIf(shutil.which("node") is None or not (R / "node_modules").exists(), "node absent")
class Chiffres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = json.loads(subprocess.run(["node", "outils/chiffres.mjs"], cwd=R, capture_output=True, text=True, check=True).stdout)
        cls.index = json.loads((R / "site/marques/index.json").read_text())
        cls.fiches = {f.stem: json.loads(f.read_text()) for f in (R / "site/marques").glob("*.json") if f.stem != "index"}

    def test_medicaments(self):
        n, f = self.n, self.fiches.values()
        self.assertEqual({p["cis"] for m in self.index for p in m["p"]}, set(self.fiches))  # une fiche par boîte, ni plus ni moins
        self.assertEqual((n["marques"], n["boites"]), (len(self.index), len(self.fiches)))
        self.assertEqual(n["substances"], len({m["s"] for m in self.index}))
        self.assertEqual(n["noms"], len({m["n"] for m in self.index}))
        self.assertEqual(sum(v for _, v in n["etats"]), n["boites"])
        e = dict(n["etats"])
        self.assertEqual(e["effets"], sum(bool(x["effets"]) for x in f))
        self.assertEqual(e["nu"], sum("nu" in x for x in f))
        self.assertEqual(n["sources"]["ansm"] + n["sources"]["ema"] + e["nu"], n["boites"])
        self.assertEqual(n["signaler"], sum(x["note"] != [] or "aussi" in x for x in f))

    def test_effets(self):
        n = self.n
        fr, zo = Counter(), Counter()
        for x in self.fiches.values():
            for zone, q, *_ in x["effets"]:
                fr[q] += 1
                zo[zone] += 1
        self.assertEqual([v for _, v in n["frequences"]], [fr[i] for i in range(6)])
        self.assertEqual(sorted(v for _, v in n["zones"]), sorted(zo.values()))
        self.assertEqual(n["effets"], sum(fr.values()))
        self.assertEqual(n["effets"], sum(v for _, v in n["zones"]))

    def test_maladies(self):
        n, t = self.n, (R / "site/src/textes.js").read_text()
        debut = t.index("export const MAL=")
        self.assertEqual(n["maladies"], len(re.findall(r"^\w+:\{fam:'", t[debut:], re.M)))
        self.assertEqual(sum(v for _, v in n["familles"]), n["maladies"])
        pages = {p for l in re.findall(r"src:\[(\[.*?\])\]", t) for p in re.findall(r"\['[^']*','([^']*)'\]", l)}
        self.assertEqual(n["ameli"], len(pages))

    def test_pieces(self):
        for sexe, lots in (("homme", ("homme", "muscles")), ("femme", ("femme", "musclesf"))):
            total = 0
            for lot in lots:
                b = (R / f"corps/{lot}.bin").read_bytes()
                total += sum(len(m["q"]) for m in json.loads(b[4:4 + struct.unpack("<I", b[:4])[0]]) if m["k"] != "peau/peau")
            self.assertEqual(self.n[sexe], total)
        self.assertEqual(self.n["homme"], sum(x[1] for x in self.n["pieces"]))
        self.assertEqual(self.n["femme"], sum(x[2] for x in self.n["pieces"]))
