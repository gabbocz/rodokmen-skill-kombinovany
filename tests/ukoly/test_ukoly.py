"""Testy export_ukoly.py (stránka Úkoly a žádosti): čtení data/archivni_dotazy.md. Bez internetu, vymyšlená rodina."""
import importlib.util, json, tempfile, unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools"
spec = importlib.util.spec_from_file_location("export_ukoly", TOOLS / "export_ukoly.py")
eu = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eu)

TEXT = """# Prameny mimo online matriky

Úvodní věta.

## Oddací list Novákových
<!-- ukol: osoby=4,5; stav=koncept; kdo=Petr; komu=matriční úřad Holice -->
- [x] zjistit obec
- [ ] poslat žádost
```
Dobrý den, prosím o výpis.
```

## Kronika obce
Leží v archivu.
"""


class UkolyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_task_line_notes_and_letter(self):
        a, b = eu.nacti(TEXT)
        self.assertEqual((a["title"], a["status"], a["osoby"], a["to"]), ("Oddací list Novákových", "koncept", [4, 5], "matriční úřad Holice"))
        self.assertEqual([(n["kind"], n["done"]) for n in a["notes"]], [("box", True), ("box", False)])
        self.assertEqual(a["letters"], ["Dobrý den, prosím o výpis."])
        self.assertEqual((b["status"], b["osoby"]), ("napad", []))   # oddíl bez řádku ukol je nápad

    def test_export_links_people_and_owner(self):
        (self.data / "archivni_dotazy.md").write_text(TEXT, encoding="utf-8")
        (self.data / "web.json").write_text(json.dumps({"ukoly_kdo": {"Petr": 2}}), encoding="utf-8")
        site = {}
        eu.pridej(site, {2: "petr", 4: "jan-novak-1890", 5: "anna-1892"}, str(self.data))
        self.assertEqual(site["ukoly"][0]["people"], ["jan-novak-1890", "anna-1892"])
        self.assertEqual(site["ukoly"][0]["owners"], ["petr"])
        self.assertEqual(site["ukoly"][0]["id"], "oddaci-list-novakovych")

    def test_missing_file_gives_no_tasks(self):
        site = {}
        eu.pridej(site, {}, str(self.data))
        self.assertEqual(site["ukoly"], [])

    def test_bad_task_line_stops(self):
        for radek in ("osoby=1", "stav=hotovo", "stav=napad; barva=modra", "stav=napad; kdo"):
            with self.subTest(radek), self.assertRaises(SystemExit):
                eu.nacti(f"## X\n<!-- ukol: {radek} -->\n")


if __name__ == "__main__":
    unittest.main()
