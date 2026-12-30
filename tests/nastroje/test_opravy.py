"""Pravidla, která se už jednou rozbila: chránění žijících v GEDCOM, čtení cizího GEDCOM, fronty sdílení, texty knihy.
Spuštění: python -I -X utf8 -m pytest tests/nastroje/test_opravy.py -q"""
import datetime, importlib.util, json, os, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
sys.path.insert(0, TOOLS)
LETOS = datetime.date.today().year


def modul(jmeno):
    spec = importlib.util.spec_from_file_location(jmeno, os.path.join(TOOLS, jmeno + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ge, gi, kn, pr = (modul(m) for m in ("ged_export", "ged_import", "kniha", "precteno"))


@pytest.mark.parametrize("n, t, predek, chraneny", [
    (f"Hana (* {LETOS - 70})", "", None, True),
    ("Hana", f"* 3. 5. {LETOS - 70} Holice, otec zemřel {LETOS - 60}", None, True),
    ("Hana", "žije v Brně", 1800, True),
    ("Hana", "provdaná v Brně", LETOS - 120, True),       # sestra předka bez roku: dítě bývá až o 45 let mladší
    ("Hana", "provdaná v Brně", LETOS - 200, False),
    ("Josef (1865–1920)", "", None, False),
    (f"Josef (* {LETOS - 100}, † {LETOS - 20})", "", None, False),       # zemřelí jdou celí, i nedávní
    ("Hana", f"sestra, * 3. 4. {LETOS - 90} Holice, † {LETOS - 10}", None, False),
    (f"Hana (* {LETOS - 56}, provd. {LETOS - 31})", "", None, True),     # druhý rok není úmrtí, křížek patří jinému
    ("Hana", f"* {LETOS - 71}, provdaná za Jiřího Kose † {LETOS - 16}", None, True),
    ("Hana", f"* {LETOS - 71}, žije v Brně, dědeček † {LETOS - 36}", None, True),
])
def test_side_relative_protection(n, t, predek, chraneny):
    assert ge.side_protected(n, LETOS, t, predek) is chraneny


def test_last_seen_year_is_not_a_death():
    assert ge.is_protected(dict(n="X", y=f"{LETOS - 80}–po {LETOS - 36}", f=[]), [], LETOS)
    p = dict(n="X", y=f"* {LETOS - 80}", f=[f"† po {LETOS - 36}"])      # křížek = zemřel, i když se neví kdy
    ev = ge.parse_fact(p["f"][0], {})
    assert not ge.is_protected(p, [e for e in [ev] if isinstance(e, dict)], LETOS)


@pytest.mark.parametrize("fakt, znacka", [("* (křest) 14. 2. 1861 Holice", "CHR"), ("† (pohřeb) 2. 3. 1920 Holice", "BURI"),
                                          ("* 14. 2. 1861 Holice", "BIRT")])
def test_christening_date_stays_a_christening(fakt, znacka):
    mista = type("Mista", (), {"find": staticmethod(lambda text: (None, None, text))})
    assert ge.parse_fact(fakt, mista)["gtag"] == znacka


def test_mixed_case_gedcom_months():
    assert gi.cz_date("5 Jan 1960") == "5. 1. 1960"
    assert gi.cz_date("abt 1850") == "asi 1850"


def test_frame_number_with_page_note():
    assert pr.stejny("57 (str. 62)", "57")
    assert not pr.stejny("57 (str. 62)", "62")


@pytest.mark.parametrize("jmeno, zena, tvar", [("Zdeněk", False, "Zdeňka"), ("Luděk", False, "Luďka"), ("Marcel", False, "Marcela"),
                                               ("Pavel", False, "Pavla"), ("Marek", False, "Marka"), ("Soňa", True, "Soni"), ("Máša", True, "Máši")])
def test_genitive_of_first_names(jmeno, zena, tvar):
    assert kn.genitiv(jmeno, zena) == tvar


def test_age_at_event_uses_month_when_known():
    assert kn.vek_pri(dict(y="1920–1990", f=["* 3. 12. 1920 Holice"]), 1945) == (24, True)
    assert kn.vek_pri(dict(y="1920–1990", f=["* 3. 1. 1920 Holice"]), 1945) == (25, True)
    assert kn.vek_pri(dict(y="1920–1990", f=["* 1920 Holice"]), 1945) == (25, False)


def test_ftb_export_does_not_overwrite(tmp_path):
    cil = tmp_path / "strom.ged"
    cil.write_text("původní", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "ftb_export.py"), "neni.ftb", str(cil), "Jan Novák", "1900"],
                       capture_output=True, text=True, encoding="utf-8", cwd=tmp_path)
    assert r.returncode != 0 and "--prepsat" in r.stderr and cil.read_text(encoding="utf-8") == "původní"


def test_unsent_rows_stay_in_the_queue(tmp_path, monkeypatch):
    s = modul("sdileni")
    monkeypatch.setattr(s, "NAVRH", str(tmp_path))
    monkeypatch.setattr(s, "FRONTA", str(tmp_path / "body.jsonl"))
    f = tmp_path / "zapisy.jsonl"
    f.write_text("".join(json.dumps({"klic": k}) + "\n" for k in "ab"), encoding="utf-8")
    s.uklid_fronty({}, "zapisy", ["a"])
    assert [json.loads(l)["klic"] for l in f.read_text(encoding="utf-8").splitlines()] == ["b"]
    s.uklid_fronty({}, "zapisy", ["b"])
    assert not f.exists()


def test_birth_parents_win_over_adoptive(capsys):
    rod = lambda i, h: {"_id": i, "_type": "FAM", "_sub": [dict(tag="HUSB", val=h, _sub=[])]}
    muz = lambda i, n: {"_id": i, "_type": "INDI", "_sub": [dict(tag="NAME", val=n, _sub=[])]}
    dite = muz("@I1@", "Jan /Test/")
    famc = lambda f, pedi: dict(tag="FAMC", val=f, _sub=[dict(tag="PEDI", val=pedi, _sub=[])] if pedi else [])
    recs = {"@I1@": dite, "@I2@": muz("@I2@", "Adoptivní /Otec/"), "@I3@": muz("@I3@", "Vlastní /Otec/"),
            "@F1@": rod("@F1@", "@I2@"), "@F2@": rod("@F2@", "@I3@")}
    dite["_sub"] += [famc("@F1@", "adopted"), famc("@F2@", "birth")]
    assert gi.parents(dite, recs)[0]["_id"] == "@I3@"
    assert "2 páry rodičů" in capsys.readouterr().err
    dite["_sub"].pop()
    dite.pop("_hlaseno")
    assert gi.parents(dite, recs)[0]["_id"] == "@I2@"
    assert "adoptivní" in capsys.readouterr().err


def test_undated_living_start_person_stays_basic(tmp_path):
    ged = tmp_path / "s.ged"
    ged.write_text("0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Petr /Test/\n1 OCCU programátor\n0 TRLR\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "ged_import.py"), str(ged), "@I1@", "--osoby"],
                       capture_output=True, text=True, encoding="utf-8")
    assert "programátor" not in r.stdout and "Žijící" in r.stdout


def test_text_o_zemrelem_bez_vet_o_zijicich():
    ex = ge.Export()
    ex.everyone, ex.SIDE, ex.ZIJICI, ex.SAME = [1, 2, 3], [], [dict(n="Ondra Pozdní", y=str(LETOS - 5))], {}
    ex.SOUROZENCI = {"zdenka": dict(n="Zdenka Mladá", sex="F", rodice=[2, 1], nar=str(LETOS - 50))}
    ex.P = {1: dict(n="Marie Testíková"), 2: dict(n="Karel Testík"), 3: dict(n="Josef Testík")}
    ex.info = {1: dict(protected=True, birth=LETOS - 80), 2: dict(protected=False, birth=LETOS - 85), 3: dict(protected=False, birth=1850)}
    for veta in ("vdova Marie Testíková, bytem Brno 7, má rakovinu", "Vnuk Ondra Pozdní má epilepsii.", "Zanechal vdovu Zdenu.", "Manželka Hedvika má cukrovku.", "Dcera Zdenka Mladá má astma."):
        assert ex.bez_zivych("Karel Testík", veta, True) == "", veta
    for veta in ("Zemřel na rakovinu, pohřben v Holicích.", "Syn Josefa Testíka, vyučil se truhlářem.", "Bratr zemřel na tyfus."):
        assert ex.bez_zivych("Karel Testík", veta, True) == veta
    assert ex.bez_zivych("Karel Testík", "Byl kovář ve Lhotě. Vnuk Ondra Pozdní má jeho hodinky. Zemřel doma.", True) == "Byl kovář ve Lhotě. Zemřel doma."
    assert len(ex.vynechane) == 6 and "hodinky" in ex.vynechane[-1]
