"""Počítání řádků výzkumného deníku s číselným i textovým ID (BA-1, STR-10) a hlášení opakovaných ID."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills" / "rodokmen" / "tools"))
from kontrola import bez_vytezeno, research_log_stats  # noqa: E402


def zapis(obsah):
    tmp = tempfile.TemporaryDirectory()
    cesta = Path(tmp.name) / "research_log.md"
    cesta.write_text(obsah, encoding="utf-8")
    return tmp, str(cesta)


class DenikTests(unittest.TestCase):
    def test_pocita_ciselna_i_textova_id(self):
        tmp, cesta = zapis("\n".join(("| # | datum | zdroj |", "|---|---|---|", "| 1 | d | z |", "| BA-1 | d | z |",
                                      "| KA-1 | d | z |", "| STR-10 | d | z |")))
        with tmp:
            self.assertEqual(research_log_stats(cesta), (4, []))

    def test_opakovana_id_bez_ohledu_na_velikost_pismen(self):
        tmp, cesta = zapis("| BA-1 | a |\n| ba-1 | b |\n| 2 | c |\n| 2 | d |")
        with tmp:
            self.assertEqual(research_log_stats(cesta), (4, ["2", "BA-1"]))

    def test_chybejici_denik_ma_nula_radku(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(research_log_stats(str(Path(tmp) / "missing.md")), (0, []))

    def test_denik_s_bom_se_precte(self):
        tmp = tempfile.TemporaryDirectory()
        cesta = Path(tmp.name) / "research_log.md"
        cesta.write_bytes(b"\xef\xbb\xbf| 1 | d | z |\n| 2 | d | z |\n")
        with tmp:
            self.assertEqual(research_log_stats(str(cesta)), (2, []))


class VytezenoTests(unittest.TestCase):
    def radek(self, datum="2027-01-05", zdroj="xov1, sn. 12", rozsah="1820", vysledek="NALEZENO"):
        return [x.strip() for x in f"| 7 | {datum} | {zdroj} | {rozsah} | Novák | {vysledek} | — |".split("|")]

    def test_radek_ze_snimku_bez_vytezeno(self):
        for zmena in ({}, {"datum": "5. 1. 2027"}, {"zdroj": "Fr II 1", "rozsah": "snímky 12–15"}, {"zdroj": "FS obr. 240"}, {"zdroj": "xov1, snímek č. 12"},
                      {"vysledek": "NALEZENO. Vytěženo:"}):
            self.assertEqual(bez_vytezeno([self.radek(**zmena)]), ["7"], zmena)

    def test_co_vytezeno_nepotrebuje(self):
        for zmena in ({"vysledek": "NALEZENO. Vytěženo: nic dalšího"}, {"vysledek": "Vytěženo: Jan Novák * 1821 s. 12"}, {"datum": "2026-12-31"}, {"datum": "24. 12."}, {"datum": "?"},
                      {"vysledek": "**Vytěženo:** nic dalšího"}, {"vysledek": "**Vytěženo**: nic dalšího"}, {"vysledek": "Vytěženo: „Novák“ s. 3"},
                      {"zdroj": "bez sítě: uložený snímek xov1, sn. 12"}, {"zdroj": "PM Genealogie", "rozsah": "1800–1820"}):
            self.assertEqual(bez_vytezeno([self.radek(**zmena)]), [], zmena)


if __name__ == "__main__":
    unittest.main()
