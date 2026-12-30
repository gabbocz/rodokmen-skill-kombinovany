"""SOUROZENCI: tvar a nemožné vztahy, žijící se neexportují, projekt bez pole se staví jako dřív.
Spuštění: python -I -X utf8 -m pytest tests/osoby_data/test_sourozenci.py -q"""
import datetime, importlib.util, json, os, shutil, subprocess, sys

import pytest

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen")
TOOLS = os.path.join(SKILL, "tools")
sys.path.insert(0, TOOLS)
_spec = importlib.util.spec_from_file_location("osoby_data", os.path.join(TOOLS, "osoby_data.py"))
od = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(od)
LETOS = datetime.date.today().year
PY = [sys.executable, "-I", "-X", "utf8"]

P = {2: dict(n="Josef Novák", y="* 1860", f=["* 1860", "† 1930"]), 3: dict(n="Anna Malá", y="* 1862", f=["* 1862", "† 1900"])}


def s(**k):
    return dict(dict(n="Marie Nováková", sex="F", rodice=[2, 3], vazba="doc", nar="1890", um="1950"), **k)


@pytest.mark.parametrize("zaznam, chyba", [
    (s(), None),
    (s(n="", um=None, mrtve=True), None),
    (s(barva="x"), "neznámé pole"),
    (s(vazba=None), "chybí vazba"),
    (s(rodice=[2, 9]), "neexistuje"),
    (s(rodice=[None, "kdo"]), "neexistuje"),
    (s(rodice=[None, None]), "aspoň jeden"),
    (s(polorody=True), "polorody"),
    (s(rodice=[2, None], polorody=True), None),
    (s(r=["nic"]), "neexistující zápis"),
    (s(nar="1905"), "po smrti matky"),
    (s(nar="1870"), "ani 12 let"),
])
def test_kontrola_of_one_record(zaznam, chyba):
    out = od.sourozenci_chyby({"a": zaznam}, P, {}, set())
    assert (not out) if chyba is None else any(chyba in x for x in out), out


def test_a_cycle_is_reported():
    out = od.sourozenci_chyby({"a": s(rodice=["b", None]), "b": s(rodice=["a", None])}, P, {}, set())
    assert any("předkem" in x for x in out)


def test_living_and_children_of_the_living_are_left_out():
    young = f"{LETOS - 40}"
    data = {
        "zemrel": s(),
        "zije": s(nar=young, um=None),
        "dite_zijiciho": s(rodice=["zije", None], nar=young, um=young),
        "bez_roku_davny": s(nar="", um=None),
        "bez_roku_mlady_rod": s(rodice=["zije", None], nar="", um=None),
        "po_roce": s(nar="po 1890", um=None, rodice=[2, 3]),
        "text_zije": s(um=None, t="Žijící."),
    }
    assert set(od.sourozenci_verejni(data, P, {})) == {"zemrel", "bez_roku_davny", "po_roce"}


def projekt(tmp_path, extra):
    p = tmp_path / "p"
    r = subprocess.run(PY + [os.path.join(TOOLS, "novy_projekt.py"), str(p), "--ukazka"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    with open(p / "data" / "osoby.py", "a", encoding="utf-8") as f:
        f.write("\n" + extra + "\n")
    r = subprocess.run(PY + [str(p / "tools" / "export_web.py")], capture_output=True, text=True, encoding="utf-8", cwd=p)
    assert r.returncode == 0, r.stdout + r.stderr
    return p


def site(p):
    return json.loads((p / "web" / "src" / "data" / "site.json").read_text(encoding="utf-8"))


@pytest.mark.skipif(not shutil.which("magick") and not shutil.which("convert"), reason="bez ImageMagick")
def test_export_of_a_project_without_the_field_and_with_a_living_sibling(tmp_path):
    old = site(projekt(tmp_path / "a", "del SOUROZENCI"))
    assert "kin" not in old
    new = projekt(tmp_path / "b", f'SOUROZENCI["tajny"] = dict(n="Tajný Novák", sex="M", rodice=[2, 3], vazba="fam", nar="{LETOS - 30}")')
    assert "Tajný" not in (new / "web" / "src" / "data" / "site.json").read_text(encoding="utf-8")
    assert {"anna-1920", "zdenek"} <= {x["id"] for x in site(new)["kin"]}
    r = subprocess.run(PY + [str(new / "tools" / "ged_export.py"), "--bez-obrazku", "--vystup", str(new / "t.ged")],
                       capture_output=True, text=True, encoding="utf-8", cwd=new)
    assert r.returncode == 0, r.stdout + r.stderr
    ged = (new / "t.ged").read_text(encoding="utf-8-sig")
    assert "Tajný" not in ged and "1 NAME Anna /Nováková/" in ged


@pytest.mark.parametrize("nar, rok", [("1925", 1925), ("asi 1925", 1935), ("okolo 1925", 1935), ("cca 1925", 1935),
                                      ("1920–25", 1925), ("1920-1925", 1925), ("po 1925", None)])
def test_latest_possible_birth_year(nar, rok):
    assert od.sourozenec_rok(dict(nar=nar)) == rok
