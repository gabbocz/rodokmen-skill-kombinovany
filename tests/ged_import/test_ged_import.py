"""ged_import.py: kořen stromu podle ID (@I2@) při shodných jménech a žijící lidé v kostře z --osoby."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GED_IMPORT = Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools" / "ged_import.py"


class KorenPodleIdTests(unittest.TestCase):
    def test_vybere_osobu_se_shodnym_jmenem_podle_gedcom_id(self):
        gedcom = """0 HEAD
1 CHAR UTF-8
0 @I1@ INDI
1 NAME Same /Name/
1 BIRT
2 DATE 1 JAN 1900
0 @I2@ INDI
1 NAME Same /Name/
1 BIRT
2 DATE 1 JAN 1950
0 TRLR
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tree.ged"
            path.write_text(gedcom, encoding="utf-8")
            vysledek = subprocess.run([sys.executable, "-I", str(GED_IMPORT), str(path), "@I2@"],
                                      check=True, capture_output=True, text=True, encoding="utf-8")
        self.assertIn("1 | Same Name | * 1950", vysledek.stdout)
        self.assertNotIn("* 1900", vysledek.stdout)


STROM = """0 HEAD
1 CHAR UTF-8
0 @I1@ INDI
1 NAME Petr /Vzor/
1 BIRT
2 DATE 5 JAN 1980
2 PLAC Holice
1 OCCU učitel
1 NOTE rozvedený
1 FAMC @F1@
0 @I2@ INDI
1 NAME Jan /Vzor/
1 OCCU řidič
1 FAMC @F2@
0 @I3@ INDI
1 NAME Eva /Malá/
1 BIRT
2 DATE 1951
1 DEAT Y
1 OCCU švadlena
0 @I4@ INDI
1 NAME Karel /Vzor/
1 CHR
2 DATE 1880
1 DEAT
2 DATE AFT 1920
1 OCCU kovář
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I3@
1 CHIL @I1@
0 @F2@ FAM
1 HUSB @I4@
1 CHIL @I2@
0 TRLR
"""


class ZijiciTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "strom.ged"
            path.write_text(STROM, encoding="utf-8")
            spust = [sys.executable, "-I", "-X", "utf8", str(GED_IMPORT), str(path), "@I1@"]
            cls.kostra = subprocess.run([*spust, "--osoby"], check=True, capture_output=True, text=True, encoding="utf-8")
            cls.vypis = subprocess.run(spust, check=True, capture_output=True, text=True, encoding="utf-8").stdout
        ns = {}
        exec(cls.kostra.stdout, ns)
        cls.P = ns["P"]

    def test_zijici_ma_v_kostre_jen_jmeno_a_rok(self):
        p = self.P[1]
        self.assertEqual((p["n"], p["y"], p["f"]), ("Petr Vzor", "* 1980", []))
        self.assertEqual(p["note"], "Žijící – údaje jen základní.")
        self.assertNotIn("rozvedený", self.kostra.stdout)

    def test_bez_data_narozeni_se_vek_odhadne_podle_ditete(self):
        self.assertEqual(self.P[2]["f"], [])
        self.assertIn("Žijící", self.P[2]["note"])

    def test_zemreli_si_udaje_nechaji(self):
        self.assertEqual((self.P[3]["y"], self.P[3]["f"]), ("1951–?", ["* 1951", "švadlena"]))
        self.assertEqual(self.P[4]["y"], "1880–po 1920")   # rok křtu, a „po 1920“ není rok úmrtí
        self.assertIn("kovář", self.P[4]["f"])
        self.assertNotIn("note", self.P[4])

    def test_nic_se_neztrati_mlcky(self):
        self.assertIn("1 Petr Vzor, 2 Jan Vzor", self.kostra.stderr)
        self.assertIn("rozvedený", self.vypis)


class CiziStromTests(unittest.TestCase):
    """Stav mh dostane jen ten, kdo má zdroje a všechny jsou cizí stromy. Popisky jsou vymyšlené podle známých portálů."""
    SDILENE = """0 @S1@ SOUR
1 TITL Kosinovi Web Site
1 PUBL MyHeritage.com family tree
0 @S2@ SOUR
1 TITL Česko, matriky 1600–1910
1 PUBL MyHeritage
"""
    PRIPADY = [
        ("", "fam"),
        ("1 SOUR @S1@\n2 DATA\n3 TEXT Birth: 1735, Skuteč", "mh"),
        ("1 BIRT\n2 DATE 1735\n2 SOUR @S1@\n1 SOUR @S2@", "fam"),
        ("1 SOUR @S2@", "fam"),
        ("1 SOUR Smart Matching", "mh"),
        ("1 SOUR Geni World Family Tree\n1 SOUR WikiTree", "mh"),
        ("1 SOUR FamilySearch Family Tree", "mh"),
        ("1 SOUR Strom na FamilySearch", "mh"),
        ("1 SOUR FamilySearch, Czech Republic, Church Books", "fam"),
        ("1 SOUR FamilySearch", "fam"),
        ("1 SOUR Ancestry Family Trees", "mh"),
        ("1 SOUR www.myheritage.cz", "mh"),
        ("1 SOUR Rodinný strom, kreslil děda Karel", "fam"),
        ("1 SOUR Oddací list", "fam"),
    ]

    def test_stav_podle_zdroju(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i, (zdroj, ceka) in enumerate(self.PRIPADY):
                with self.subTest(zdroj):
                    path = Path(tmp) / f"strom{i}.ged"
                    path.write_text("0 HEAD\n1 SOUR MYHERITAGE\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Vít /Vzor/\n1 DEAT\n2 DATE 1801\n"
                                    + (zdroj + "\n" if zdroj else "") + self.SDILENE + "0 TRLR\n", encoding="utf-8")
                    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GED_IMPORT), str(path), "@I1@", "--osoby"],
                                       check=True, capture_output=True, text=True, encoding="utf-8")
                    self.assertIn(f"st='{ceka}'", r.stdout)
                    self.assertEqual("1 Vít Vzor" in r.stderr, ceka == "mh")


if __name__ == "__main__":
    unittest.main()
