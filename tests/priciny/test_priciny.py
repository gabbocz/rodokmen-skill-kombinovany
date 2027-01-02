"""Slovník příčin smrti, příčina ve faktu a v zápisu, a kde se na chybějící ptát. Všechno vymyšlené, bez sítě.
Spuštění: python -I -X utf8 -m pytest tests/priciny -q"""
import datetime, os, re, sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools"))
import priciny, priciny_rodina  # noqa: E401,E402
from priciny_data import POJMY, SKUPINY, ZDROJE  # noqa: E402

DNES = datetime.date(2026, 12, 30)


@pytest.mark.parametrize("zneni, pojem, jistota", [
    ("Altersschwäche", "stari", "neurcite"), ("sešlost věkem", "stari", "neurcite"), ("Wiekem sessla", "stari", "neurcite"),
    ("Abzehrung", "ubyte", "neurcite"), ("an der Abzährung", "ubyte", "neurcite"), ("na oubytě", "ubyte", "neurcite"),
    ("Fraisen", "psotnik", "neurcite"), ("Freÿß", "psotnik", "neurcite"), ("pssotnjk", "psotnik", "neurcite"), ("božec", "psotnik", "neurcite"),
    ("Wassersucht", "vodnatelnost", "neurcite"), ("wodnatelnost", "vodnatelnost", "neurcite"), ("vízkór", "vodnatelnost", "neurcite"),
    ("Brust Wasser Sucht", "vodnatelnost_hrudi", "neurcite"),
    ("Lungensucht", "tbc", "nejspis"), ("an der Lungen Sucht", "tbc", "nejspis"), ("sauchotiny", "tbc", "nejspis"), ("tüdővész", "tbc", "nejspis"),
    ("Lungenentzündung", "zapal_plic", "jasne"), ("zápaľ pľúc", "zapal_plic", "jasne"), ("Pneumonia", "zapal_plic", "jasne"),
    ("Keuchhusten", "cerny_kasel", "jasne"), ("zádušný kašel", "cerny_kasel", "jasne"),
    ("Schlagfluß", "mrtvice", "nejspis"), ("ranění mrtvicí", "mrtvice", "nejspis"), ("Herzschlag", "srdecni_mrtvice", "nejspis"),
    ("Blattern", "nestovice", "jasne"), ("himlő", "nestovice", "jasne"), ("Dysenteria", "uplavice", "jasne"), ("vérhas", "uplavice", "jasne"),
    ("Entkräftung", "vysileni", "neurcite"), ("Steckfluß", "steckfluss", "neurcite"), ("in puerperio", "porod", "jasne"),
    ("Bruchschaden", "zauzleni", "nejspis"), ("Bruch", "zauzleni", "nejspis"), ("Leibschaden", "zauzleni", "nejspis"),
    ("Krebs", "rakovina", "nejspis"), ("Magenkrebs", "rakovina_zaludku", "nejspis"), ("utonul", "utonuti", "jasne"), ("Todt geboren", "mrtve_narozene", "jasne"),
])
def test_vyklad(zneni, pojem, jistota):
    v = priciny.vyloz(zneni, 1850)
    assert (v["pojmy"][0]["id"], v["jistota"], v["zneni"]) == (pojem, jistota, zneni)


def test_stejne_slovo_dnes_a_drive():
    assert priciny.vyloz("rakovina", 1830)["jistota"] == "nejspis"
    assert priciny.vyloz("rakovina", 1980)["jistota"] == "jasne" == priciny.vyloz("mrtvice", od_rodiny=True)["jistota"]
    assert priciny.vyloz("sešlost věkem", 1980)["jistota"] == "neurcite"


def test_neurcite_slovo_vzdy_rika_co_skryva():
    for p in POJMY:
        assert p["skupina"] in SKUPINY and set(p["zdroj"]) <= set(ZDROJE), p["id"]
        assert p["jistota"] == "jasne" or p["skryva"] or p["id"] == "vole", p["id"]
        assert not p["klic"] or p["skupina"] in ("srdce", "nador", "latky"), p["id"]      # infekce a nejasné upozornění nespustí
        assert not (p["klic"] and p["dnes"] == "neurcite"), p["id"]
    text = priciny.text_vykladu(priciny.vyloz("Wassersucht", 1850))
    assert "za slovem může být" in text and "srdce" in text


def test_bez_zdroje_je_receno(capsys):
    priciny.main(["břed"])
    assert "bez zdroje" in capsys.readouterr().out


@pytest.mark.parametrize("zneni, stav", [("detto", "totez"), ("dto", "totez"), ("neuvedeno", "nevime"), ("", "nevime"), ("Schreibzeug", "neznam"),
                                         ("Pohřbil Karel Vomáčka, hrobař ve Lhotě", "neznam")])
def test_co_neni_pricina(zneni, stav):
    assert priciny.vyloz(zneni)["stav"] == stav


def test_nejiste_cteni_a_podobne_slovo():
    for zneni in ("Cholera (?)", "Lungen…sucht (?)", "Chol[…]era"):
        v = priciny.vyloz(zneni, 1850)
        assert v["nejiste_cteni"] and (v["jistota"] or "neurcite") == "neurcite" and priciny.text_vykladu(v).startswith(("čtení je nejisté", "slovník ho nezná")), zneni
    v = priciny.vyloz("Keuchhnsten")
    assert v["priblizne"] and v["jistota"] != "jasne" and "ověř čtení" in priciny.text_vykladu(v)


@pytest.mark.parametrize("fakt, znacena, bez_znacky", [
    ("† 1990 Lhota, příčina: infarkt", "infarkt", ""),
    ("† 1990 Lhota (příčina: infarkt), 78 let", "infarkt", ""),
    ("† 1990 Lhota, příčina: sněť (?), 78 let", "sněť (?)", ""),
    ("† 1990 Lhota (zánět plic, 78 let)", "", "zánět plic"),
    ("† 1990 Lhota na rakovinu, 70 let", "", "rakovinu"),
    ("† 1990 Lhota čp. 5, 70 let", "", ""),
    ("† 1990 Krč čp. 5, 70 let", "", ""),
    ("† 1990 Stará Hora (podle náhrobku)", "", ""),
])
def test_pricina_ve_faktu(fakt, znacena, bez_znacky):
    assert (priciny.pricina_faktu(fakt), priciny.neoznacena(fakt)) == (znacena, bez_znacky)


@pytest.mark.parametrize("orig, shrnuti, zneni", [
    ("[Datum] 3. 2. [Jméno] Jan Kopal [Nemoc] Lungensucht, Dr. Malý", "", "Lungensucht"),
    ("Johann Kopal | Häusler | 60 Jahr | an der Entkräftung", "", "an der Entkräftung"),
    ("", "Jan Kopal, domkář, zemřel 3. 2. 1850 ve věku 60 let na choleru", "choleru"),
    ("", "Jan Kopal, domkář, zemřel 3. 2. 1850 ve věku 60 let", ""),
    ("[Sterbregister Lhota, 1867]\n22. 24. Septemb. | 57 | Johann Kopal | 30 [Jahre] | Cholera | Coop.", "", "Cholera"),
    ("3. 7ber | Johann Kopal | 30 | Septbr. 5 | Typhus", "", "Typhus"),
    ("[Záhlaví] Sterbezeit | Haus No | Alter | Krankheit\n17/19 | 176 | Anna Wittwe | 83 | Brustwassersucht (?)", "", "Brustwassersucht (?)"),
    ("Sterbezeit | Religion | Geschlecht | Lebensjahre | Todesart\n17 | kath. | weibl. | 83 | nečitelné", "", ""),
    ("17 | Anna | Alter | 83 | Jahre", "", ""),
    ("[Nemoc] zánět plic, lis. 33", "", "zánět plic"), ("Jan Kopal | Nephritis chronica. Ohledací list č. 5", "", "Nephritis chronica"),
])
def test_pricina_v_zapisu(orig, shrnuti, zneni):
    assert priciny.pricina_zapisu({"shrnuti": shrnuti}, {"orig": orig})[0] == zneni


def clovek(den=None, rok=None, **dalsi):
    return dict(dict(typ="predek", id=4, stupen=2, zena=False, jmeno="Jan Kopal", nar=((1920, 3, 4), 1920), umr=(den, rok or den[0]), fakt="", text="", r=[], pricina=""), **dalsi)


@pytest.mark.parametrize("kdy, zeme, kde, slovo", [
    ((1772, 5, 1), "cz", "kniha", "před rokem 1784"), ((1850, 5, 1), "cz", "kniha", "web"), ((1949, 5, 1), "cz", "kniha", "matriční úřad"),
    ((1950, 1, 1), "cz", "kniha", "matriční úřad"), ((1951, 1, 1), "cz", "urad", "komukoli"),
    ((1996, 12, 29), "cz", "urad", "komukoli"), ((1996, 12, 31), "cz", "urad", "členům rodiny"),
    ((2001, 5, 30), "cz", "urad", "členům rodiny"), ((2001, 6, 30), "cz", "urad", "den zápisu"), ((2001, 7, 1), "cz", "rodina", "372/2011"), (2001, "cz", "nejiste", "30. 6. 2001"),
    ((2020, 1, 1), "?", "rodina", "372/2011"),
    ((1994, 12, 31), "sk", "urad", "nahlédnout"), ((1995, 1, 1), "sk", "rodina", "nemáme ověřené"), ((1980, 1, 1), "jinde", "neznamo", "neví"),
])
def test_kam_podle_doby(kdy, zeme, kde, slovo):
    c = clovek(rok=kdy) if isinstance(kdy, int) else clovek(kdy)
    vysledek, text = priciny_rodina.kam(c, zeme, DNES)
    assert vysledek == kde and slovo in text


def test_zadost():
    t = priciny_rodina.zadost(clovek((1998, 2, 3)), "cz", "Lhota", DNES)
    assert "doslovný výpis" in t and "§ 25 odst. 1 písm. a)" in t and "vnuk / vnučka" in t and "3. 2. 1998, Lhota" in t and "příčinou smrti" in t
    assert "§ 25b" in priciny_rodina.zadost(clovek((1990, 2, 3)), "cz", "Lhota", DNES)


def test_zapis_jineho_cloveka_se_nepripise():
    zaz = {"z": dict(klic="z", druh="Z", datum="3. 2. 1850", shrnuti="Anna, manželka Jana Kopala, zemřela na choleru"),
           "s": dict(klic="s", druh="Z", datum="1850", shrnuti="Anna, manželka Jana Kopala, zemřela na choleru")}
    c = lambda **k: clovek(rok=1850, r=["z", "s"], **k)   # noqa: E731
    assert not priciny_rodina.v_datech(c(), zaz, {})
    assert not priciny_rodina.v_datech(clovek((1850, 9, 9), r=["z"]), zaz, {})
    assert priciny_rodina.v_datech(clovek((1850, 2, 3), r=["z"], jmeno="Anna Malá"), zaz, {}) == [("choleru", "souhrn zápisu z")]


def test_prazdny_sloupec_neni_pricina():
    assert priciny.pricina_zapisu({}, {"orig": "Jméno | Jan Kopal\nPříčina smrti | —"})[0] == ""


@pytest.mark.parametrize("slovo", "ženich ženicha žena příjmení příjmením getauft před předtím předchozího Catharina Katharina Frant September sepsaný Dorota Dorf Gemeinde Dušek těchto dní dne "
                         "Schuster jeho přehledu křtícího Kilián Lehmann Koch času příčina příčinou svědek kmotr Holice hospodář podruh".split())
def test_bezne_slovo_zapisu_neni_nemoc(slovo):
    assert priciny.vyloz(slovo)["stav"] == "neznam" or priciny.vyloz(slovo)["priblizne"], slovo
