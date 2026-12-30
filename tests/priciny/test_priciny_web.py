"""Příčiny úmrtí pro web: koho se týkají, co se nepustí a co zmizí z textu. Všechno vymyšlené, bez sítě.
Spuštění: python -I -X utf8 -m pytest tests/priciny -q"""
import copy, os, sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools"))
import priciny_web  # noqa: E402
from priciny_data import POJMY  # noqa: E402

ZAPNUTO = {"priciny_umrti": True}


def clovek(rok=1850, text="", zapis=None, q="exact", **k):
    e = dict(type="death", date=dict(q=q, y=rok), raw=f"† {rok} " + text, text=text)
    if zapis:
        e["record"] = zapis
    return {**dict(slug="a", name="Pavel Novák", gen=5, st="doc", living=False, events=[e]), **k}


def zapis(orig, druh="Z", klic="u1", nazev="Úmrtí Pavla Nováka"):
    return [dict(klic=klic, druh=druh, nazev=nazev)], {klic: dict(orig=orig)}


def pusť(p, zaznamy=(), prepisy=None, pole=None, cfg=ZAPNUTO):
    site = dict(people=dict(a=copy.deepcopy(p)))
    n, nejiste = priciny_web.dopln(site, cfg, list(zaznamy), prepisy or {}, pole or {})
    site["nejiste"] = nejiste
    return site, n, site["people"]["a"]


def test_vypnuto_nemeni_nic():
    p = clovek(text="Lhota, na choleru")
    for cfg in ({}, {"priciny_umrti": False}, {"priciny_umrti": "ano"}):
        site, n, po = pusť(p, cfg=cfg)
        assert (n, po) == (0, p)


def test_slovo_ze_zapisu():
    site, n, p = pusť(clovek(zapis="u1"), *zapis("[Krankheit] Lungensucht"))
    assert n == 1
    assert p["cause"] == dict(id="tbc", group="plice", name=dict(cs="souchotiny", sk="suchoty", en="consumption"), y=1850, written="Lungensucht", record="u1")


def test_oznaceni_na_snimku_ma_prednost():
    pole = dict(u1=dict(fields=[dict(id="pricina", orig=[["Keuch"], "husten"], boxes=[[0, 0, 1, 1]])]))
    assert pusť(clovek(zapis="u1"), *zapis("[Krankheit] Lungensucht"), pole)[2]["cause"]["written"] == "Keuch husten"


def test_pricina_z_faktu_nema_slovo_matriky_a_neopakuje_se():
    _, _, p = pusť(clovek(text="Lhota čp. 5, příčina: cholera, 30 let"))
    assert p["cause"]["id"] == "cholera" and "written" not in p["cause"] and "record" not in p["cause"]
    assert p["events"][0]["text"] == "Lhota čp. 5, 30 let"
    assert pusť(clovek(text="příčina: cholera, 30 let"))[2]["events"][0]["text"] == "30 let"
    p = clovek(text="příčina: cholera")
    p["events"][0]["notes"] = ["cholera, 30 let", "pohřeb 24. 9."]
    assert pusť(p)[2]["events"][0]["notes"] == ["30 let", "pohřeb 24. 9."]


@pytest.mark.parametrize("rok", [1750, 1925, 1951, 2020])
def test_kazdy_zemrely_bez_ohledu_na_rok(rok):
    assert pusť(clovek(rok, "příčina: cholera"))[2]["cause"]["y"] == rok


@pytest.mark.parametrize("zmena", [dict(living=True), dict(events=[])])
def test_zijici_nic(zmena):
    assert "cause" not in pusť(clovek(text="příčina: cholera", **zmena))[2]


def test_rok_jen_kdyz_je_znamy():
    for q in ("after", "before"):
        assert "y" not in pusť(clovek(text="příčina: cholera", q=q))[2]["cause"]
    p = clovek(1882, "příčina: cholera")      # „† před 1887“ a vedle něj přesné datum
    p["events"].insert(0, dict(type="death", date=dict(q="before", y=1887), raw="† před 1887", text=""))
    assert pusť(p)[2]["cause"]["y"] == 1882


def test_druha_pricina_se_neztrati():
    text = "příčina: zápal plic a cholera, 30 let"
    p = pusť(clovek(text=text))[2]
    assert p["cause"]["id"] == "zapal_plic" and p["events"][0]["text"] == text


@pytest.mark.parametrize("slovo", ["Lungen…sucht (?)", "Blablabla"])
def test_nejiste_a_nezname_ne(slovo):
    site, _, p = pusť(clovek(zapis="u1"), *zapis("[Krankheit] " + slovo))
    assert "cause" not in p and site["nejiste"] == [f"Pavel Novák: {slovo}"] and slovo in priciny_web.vypis(0, site["nejiste"])[1]


@pytest.mark.parametrize("slovo, pojem", [("Selbstmord", "sebevrazda"), ("Syphilis", "syfilis"), ("Wahnsinn", "dusevni"), ("Cholera", "cholera")])
def test_zadna_pricina_se_neskryva(slovo, pojem):
    assert pusť(clovek(zapis="u1"), *zapis("[Krankheit] " + slovo))[2]["cause"]["id"] == pojem


@pytest.mark.parametrize("text", ["příčina: asi rakovina", "příčina: prý sebevražda", "příčina: nebyl to tyfus", "manžel zemřel na tyfus",
                                  "příčina: tyfus (asi)", "příčina: patrně tyfus", "příčina: tyfus (?)", "Lhota, prý, příčina: tyfus", "prý, příčina: tyfus"])
def test_domnenka_a_cizi_pricina_jen_do_vypisu(text):
    site, _, p = pusť(clovek(text=text))
    assert "cause" not in p and p["events"][0]["text"] == text and len(site["nejiste"]) == 1


def test_zapis_o_nekom_jinem():
    cizi = zapis("[Krankheit] Scharlach", nazev="Úmrtí Anny, dcery Pavla Nováka")
    site, _, p = pusť(clovek(zapis="u1"), *cizi)
    assert "cause" not in p and "o někom jiném" in site["nejiste"][0]
    p = pusť(clovek(text="příčina: tyfus", zapis="u1"), *cizi)[2]
    assert p["cause"]["id"] == "tyfus" and "record" not in p["cause"]


def test_pricina_z_faktu_ma_prednost_pred_zapisem():
    site, _, p = pusť(clovek(text="příčina: tyfus", zapis="u1"), *zapis("[Krankheit] Cholera"))
    assert p["cause"]["id"] == "tyfus" and "written" not in p["cause"] and "„Cholera“" in site["nejiste"][0]
    p = pusť(clovek(text="příčina: cholera", zapis="u1"), *zapis("[Krankheit] Cholera"))[2]
    assert p["cause"]["written"] == "Cholera" and p["cause"]["record"] == "u1"


@pytest.mark.parametrize("text, zbude", [("příčina: tyfus, pohřben ve Vrchu, hrob č. 12", "pohřben ve Vrchu, hrob č. 12"),
                                         ("Lhota (příčina: tyfus, pohřben 3. 5.)", "Lhota (pohřben 3. 5.)"), ("Lhota (příčina: tyfus)", "Lhota"),
                                         ("domkář, 50 let, příčina: tyfus", "domkář, 50 let"),
                                         ("příčina: tyfus 30 let", "30 let"), ("příčina: tyfus. Pohřben ve Vrchu, hrob č. 12", "Pohřben ve Vrchu, hrob č. 12"),
                                         ("příčina: tyfus – pohřben ve Vrchu", "pohřben ve Vrchu")])
def test_zbytek_faktu_se_neztrati(text, zbude):
    assert pusť(clovek(text=text))[2]["events"][0]["text"] == zbude


def test_priblizny_rok_neni_pochybnost_o_pricine():
    p = clovek(text="příčina: tyfus")
    p["events"][0]["raw"] = "† asi 1850 Lhota, příčina: tyfus"
    assert pusť(p)[2]["cause"]["id"] == "tyfus"


def test_poznamka_o_stejne_nemoci_jineho_zustane():
    p = clovek(text="příčina: tyfus")
    p["events"][0]["notes"] = ["týden po dceři, která zemřela na tyfus", "domkář, na tyfus, 50 let"]
    assert pusť(p)[2]["events"][0]["notes"] == ["týden po dceři, která zemřela na tyfus", "domkář, 50 let"]


@pytest.mark.parametrize("nazev, jeho", [("Úmrtí Jana Hory", True), ("Úmrtí rolníka Jana Hory", True), ("Úmrtí a pohřeb Jana Hory", True), ("Zápis o úmrtí Jana Hory", True),
                                         ("Zemřel Jan Hora", True), ("Úmrtí dítěte Jana Hory", False), ("Úmrtí Jakuba Hory", False), ("Úmrtí Jaroslava Hory", False),
                                         ("Úmrtí Anny, dcery Jana Hory", False), ("", False)])
def test_jen_vlastni_zapis(nazev, jeho):
    p = pusť(clovek(zapis="u1", name="Jan Hora"), *zapis("[Krankheit] Cholera", nazev=nazev))[2]
    assert ("cause" in p) is jeho


@pytest.mark.parametrize("jmeno, druhy_pad, ne", [("Pavel", "Pavla", "Pavly"), ("František", "Františka", "Františky"), ("Eva", "Evy", "Evžena"), ("Marie", "Marie", "Mariany"),
                                                  ("Jiří", "Jiřího", "Jindřicha"), ("Ignác", "Ignáce", "Ignácie"), ("Barbora", "Barbory", "Bartoloměje"), ("Karel", "Karla", "Karoliny")])
def test_sklonena_jmena(jmeno, druhy_pad, ne):
    assert priciny_web._je_jmeno(jmeno, druhy_pad) and not priciny_web._je_jmeno(jmeno, ne)


@pytest.mark.parametrize("shrnuti, jiste", [("Zemřel na tyfus.", True), ("Zemřel asi 1920 na tyfus.", True), ("Zemřel na tyfus (?).", False), ("Prý zemřel 3. 5. 1920 na tyfus.", False),
                                            ("Snad kovář. Zemřel na tyfus.", True), ("Pavel, příčina: tyfus (?)", False)])
def test_pochybnost_v_souhrnu(shrnuti, jiste):
    z = [dict(klic="u1", druh="Z", nazev="Úmrtí Pavla Nováka", shrnuti=shrnuti)]
    site, _, p = pusť(clovek(zapis="u1"), z)
    assert ("cause" in p) is jiste and bool(site["nejiste"]) is not jiste


def test_krest_neni_zapis_umrti():
    assert "cause" not in pusť(clovek(zapis="u1"), *zapis("[Krankheit] Cholera", druh="N"))[2]


def test_nazvy_sedi_na_slovnik():
    assert set(priciny_web.NAZVY) == {x["id"] for x in POJMY}, "každá příčina ve slovníku potřebuje název pro web"
    assert all(len(v) == 4 and all(v) for v in priciny_web.NAZVY.values())
