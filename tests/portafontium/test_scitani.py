"""Sčítání lidu v portafontium.py na zkrácených uložených stránkách portálu (scitani_*.html); na archiv nechodí."""
import json
import os
import sys

import pytest

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "..", "..", "skills", "rodokmen", "tools"))
_argv, sys.argv = sys.argv, ["portafontium.py", "x"]   # bez argumentů modul vypíše nápovědu a skončí
import portafontium as pf  # noqa: E402

sys.argv = _argv

STRANKY = {"/contents/census": "scitani_prehled.html",
           "/census/soap-kt/1880/okres-planice": "scitani_planice_1880.html",
           "/census/soap-kt/1921/okres-planice": "scitani_planice_1921.html",
           "/iipimage/34427048": "scitani_dum_34427048.html",
           "/iipimage/34427062": "scitani_dum_34427062.html"}


@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path):
    adresy = []

    def get(url, binary=False):
        adresy.append(url)
        if url not in STRANKY:
            return "<html></html>"
        with open(os.path.join(TU, STRANKY[url]), encoding="utf-8") as f:
            return f.read()

    monkeypatch.setattr(pf, "get", get)
    monkeypatch.setattr(pf, "CACHE", str(tmp_path / "cache"))
    monkeypatch.setattr(pf, "ROOT", str(tmp_path))
    (tmp_path / "data").mkdir()
    return adresy


def test_overview_lists_years_per_district():
    okresy = {(a, o): r for a, o, r in pf.scitani_prehled()}
    assert okresy[("soap-kt", "okres-planice")] == [1880, 1890, 1900, 1910, 1921]
    assert okresy[("soap-do", "okres-domazlice")][0] == 1857


def test_search_finds_hamlet_under_other_village(offline, capsys):
    pf.scitani("Neprochovy", "Plánice")
    out = capsys.readouterr().out
    assert "1921 | Neprochovy (Neprachow, Neprachov) | 38 domů | 34427048 | planice" in out
    assert "| 31 domů | 34439398 |" in out
    assert "1890, 1900, 1910" in out
    assert all(u == "/contents/census" or "okres-planice" in u for u in offline)


def test_summary_only_village_and_no_german_duplicates():
    obce = pf.scitani_okres("soap-kt", 1880, "okres-planice")
    assert ("Ústaleč", 0, "34441350") in obce
    assert len([o for o in obce if "Neprochovy" in o[0]]) == 1


def test_house_numbers_and_other_years(capsys):
    pf.domy("34427048")
    out = capsys.readouterr().out
    cisla = [r.split(" |")[0] for r in out.splitlines() if r.startswith("čp. ")]
    assert cisla[:5] == ["čp. 1", "čp. 1a", "čp. 1b", "čp. 1c", "čp. 2"]
    assert len(cisla) == 38
    assert "Tentýž dům (čp. 1) v jiných letech: 1890 -> " in out


def test_house_reads_like_a_book(tmp_path):
    assert pf.scan("34427062", 2)[3] == "/iipimage/34427062/soap-kt_01159_census-1921-neprochovy-cp012_0020"
    pf.svazek("34427062")
    with open(tmp_path / "data" / "svazky.json", encoding="utf-8") as f:
        sv = json.load(f)["pf_34427062"]
    assert sv["archiv"] == "SOkA Klatovy – sčítací operáty"
    assert sv["svazek"] == "Sčítání lidu 1921 Neprochovy (Neprachow, Neprachov), čp. 12"
    assert sv["url"] == "https://www.portafontium.eu/iipimage/34427062"


def test_scan_name_with_revision_suffix(monkeypatch):
    path = "register/soap-pn/x/x_2450-n!1919.jp2"
    link = "/iipimage/1/x_2450-n"
    monkeypatch.setattr(pf, "get", lambda url, binary=False: f'<a href="{link}"><img data-iip-path="{path}"></a>')
    assert pf.scan("x-1", 1)[2:] == (path, link)


def test_village_listing_points_to_parish_lists(capsys):
    pf.vypis_obec([("dolni-bela-17", ["SOA", "Dolní Bělá 17", "Bučí", "1800-1850 *", ""])])
    assert "portafontium.py fara dolni-bela" in capsys.readouterr().out


def test_village_surviving_only_in_older_years_is_found(monkeypatch, capsys):
    monkeypatch.setattr(pf, "scitani_prehled", lambda: [("soap-kt", "okres-planice", [1880, 1921])])
    monkeypatch.setattr(pf, "scitani_okres", lambda a, rok, o: [("Lhota", 5, "77")] if rok == 1880 else [("Jinde", 3, "78")])
    pf.scitani("Lhota")
    assert "1880 | Lhota | 5 domů | 77 | planice" in capsys.readouterr().out


def test_register_years_come_from_parish_list(monkeypatch):
    radky = [("bela-04", ["Lhota (Elhoten)", "1784-1812 *, *i, oo, +", "Lit: C"]), ("bela-29", ["Lhota", "1872-1915 *i,ooi,+i"])]
    monkeypatch.setattr(pf, "fara", lambda s: radky if s == "bela" else [])
    assert pf.roky_z_katalogu("bela-04") == {"N": "1784–1812", "O": "1784–1812", "Z": "1784–1812"}
    assert pf.roky_z_katalogu("bela-29") == {} == pf.roky_z_katalogu("jinde-1")
