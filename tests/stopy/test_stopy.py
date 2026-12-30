"""Stopy v datech projektu (tools/stopy.py): opakující se kmotři a svědci, kdo se vystřídal v domě. Vymyšlená rodina."""
import json, os, shutil, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")

P = {2: dict(n="Karel Dubina", y="1850–1900", f=["* 3. 5. 1850 Lhota čp. 12"], r=["k1"]),
     3: dict(n="Anna Horáková", y="1855–1910", f=[], r=["s1"]),
     4: dict(n="Josef Dubina ml.", y="1820–1890", f=["bydlel ve Lhotě čp. 12 (1848)"], r=["k2"]),
     9: dict(n="Marie Vlčková", y="1795–1860", f=[], r=["s2"])}
ZAZNAMY = [
    dict(klic="k1", druh="N", datum="3. 5. 1850", nazev="Křest Karla", shrnuti="Lhota čp. 12. Kmotři: Tomáš Vlček (?), rolník ve Velké Lhotě, a Rozálie Malá. Křtil Jan Kněz."),
    dict(klic="k2", druh="N", datum="1820", nazev="Křest Josefa", shrnuti="Kmotr Tomáš Vlček, sedlák čp. 7, a jeho žena Eva; svědkem i Jan Kněz."),
    dict(klic="s1", druh="O", datum="1876", nazev="Sňatek", shrnuti="Svědkové: Rosalie Malá, Petr Sám."),
    dict(klic="s2", druh="O", datum="1818", nazev="Sňatek Marie", shrnuti="Nevěsta z domu Lhota čp. 12, dcera sedláka. Oddával Jan Kněz."),
]


@pytest.fixture
def stopy(tmp_path):
    shutil.copytree(TOOLS, tmp_path / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / "data").mkdir()

    def spust(*a, osoby=P, zaznamy=ZAZNAMY):
        (tmp_path / "data" / "osoby.py").write_text(f"P = {osoby!r}\nSIDE = []\n", encoding="utf-8")
        (tmp_path / "data" / "zaznamy.json").write_text(json.dumps(zaznamy, ensure_ascii=False), encoding="utf-8")
        (tmp_path / "data" / "mista.json").write_text(json.dumps({"Lhota": {"re": "Lhot", "lat": 49, "lon": 15}}), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(tmp_path / "tools" / "stopy.py"), *a],
                           capture_output=True, text=True, encoding="utf-8", cwd=tmp_path)
        assert "Traceback" not in r.stderr, r.stderr
        return r
    return spust


def test_opakovany_kmotr_a_mozny_pribuzny(stopy):
    out = stopy("kmotri").stdout
    assert "Tomáš Vlček: 2×\n  příbuzný? Marie Vlčková (č. 9)\n  1820 N Křest Josefa" in out
    assert "Rozálie Malá: 2×" in out or "Rosalie Malá: 2×" in out       # Rozálie = Rosalie
    assert "Velké Lhotě" not in out and "Petr Sám" not in out         # obec není kmotr, jednou nestačí
    assert "Jan Kněz" not in out                                      # křtící a oddávající nejsou kmotři
    assert "Malá" not in stopy("kmotri", "Vlček").stdout


def test_dum_podle_let(stopy):
    out = stopy("domy").stdout
    assert out.startswith("Lhota čp. 12: 1818–1850, 4×, Vlčková → Dubina")
    detail = stopy("domy", "lhota", "12").stdout
    assert detail.index("1818 Sňatek Marie") < detail.index("1848 Josef Dubina") < detail.index("1850 ")


def test_co_chybi_domu(stopy, tmp_path):
    out = stopy("domy", "--chybi").stdout
    assert out.startswith("Lhota čp. 12 (3 předci): není v domy.json; chybí majitelé, stará mapa, osud domu, text (kontext), fotka")
    assert "Dějiny domu" in out
    hotovo = dict(id="lhota-12", obec="Lhota", cp=12, kontext="Statek.", mapa=dict(obrazek="x.jpg", georef={"body": []}), udalosti=[dict(rok=1866, co="shořel")],
                  majitele=dict(rada=[dict(rok=1820, kdo="Josef Dubina")]))
    (tmp_path / "data" / "domy.json").write_text(json.dumps({"domy": [hotovo]}), encoding="utf-8")
    assert "chybí fotka" in stopy("domy", "--chybi", "lhota").stdout
    (tmp_path / "data" / "dokumenty.json").write_text(json.dumps([dict(img="d", domy=["lhota-12"])]), encoding="utf-8")
    assert "nic nechybí" in stopy("domy", "--chybi").stdout


def test_nic_se_neopakuje_a_spatne_pouziti(stopy):
    assert "se neopakuje" in stopy("kmotri", zaznamy=[]).stdout
    assert "žádném domě" in stopy("domy", "Jinde").stdout
    assert stopy("domy", "Lhota", "dvanáct").returncode == 1 and stopy().returncode == 1
