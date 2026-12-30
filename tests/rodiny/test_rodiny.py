"""Rodiny, na kterých skill nevyrostl: každá projde nástroji, které spouští uživatel, a zkontroluje se na ní to,
na čem by se právě u ní mohl nástroj splést. Projekt se zakládá jednou (novy_projekt.py) a kopíruje.

  python -I -X utf8 -m pytest -q tests/rodiny
"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import pytest

from rodiny_data import RODINY

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "skills", "rodokmen", "tools")
BEHY = {
    "kontrola": ["kontrola.py", "--vse"],
    "export_web": ["export_web.py"],
    "fan_chart": ["fan_chart.py", "pracovni/vejir.svg", "--web", "pracovni/odkazy.json"],
    "mezery": ["mezery.py"],
    "dalsi": ["dalsi.py"],
    "priciny": ["dalsi.py", "--priciny"],
    "zdravi": ["zdravi.py"],
    "napady": ["napady.py"],
    "ged": ["ged_export.py", "--bez-obrazku", "--vystup", "pracovni/verejny.ged"],
    "ged_zijici": ["ged_export.py", "--bez-obrazku", "--zijici", "--vystup", "pracovni/vse.ged"],
    "kniha_init": ["kniha.py", "init"],
    "kniha": ["kniha.py", "hlavni", "--bez-pdf"],
}


def spust(d, nastroj, *args):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(d, "tools", nastroj), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=d, timeout=120)


class Projekt:
    def __init__(self, d):
        self.d, self.behy = d, {}

    def cti(self, *cesta):
        with open(os.path.join(self.d, *cesta), encoding="utf-8-sig") as f:
            return f.read()

    def zapis(self, cesta, obsah):
        with open(os.path.join(self.d, *cesta.split("/")), "w", encoding="utf-8") as f:
            f.write(obsah if isinstance(obsah, str) else json.dumps(obsah, ensure_ascii=False))

    def vystup(self, beh):
        return self.behy[beh].stdout

    def ged(self, soubor="verejny"):
        return self.cti("pracovni", soubor + ".ged")

    def osoba(self, k, soubor="verejny"):
        return re.search(rf"0 @I{k}@ INDI\n(.*?)(?=\n0 )", self.ged(soubor), re.S)[1]

    def web(self):
        return json.loads(self.cti("web", "src", "data", "site.json"))


def priprav(p, data):
    if "ged" in data:
        p.zapis("dokumenty/strom.ged", data["ged"])
        r = spust(p.d, "ged_import.py", "dokumenty/strom.ged", data["koren"], "--osoby")
        assert r.returncode == 0, r.stdout + r.stderr
        p.behy["ged_import"] = r
        P = re.search(r"(?ms)^P = \{.*?^\}", r.stdout)[0]
        p.zapis("data/osoby.py", P + "\nLINES = {}\nSIDE = []\nSAME = {}\nISSUES = []\nHYPOTEZY = []\n")
    else:
        p.zapis("data/osoby.py", "".join(f"{n} = {data.get(n, prazdne)!r}\n" for n, prazdne in (
            ("P", {}), ("LINES", {}), ("SIDE", []), ("SAME", {}), ("ISSUES", []), ("HYPOTEZY", []))))
    for klic in ("mista", "zaznamy", "svazky"):
        if klic in data:
            p.zapis(f"data/{klic}.json", data[klic])
    if "web" in data:
        p.zapis("data/web.json", {**json.loads(p.cti("data", "web.json")), **data["web"]})
    p.zapis("pracovni/odkazy.json", {})


@pytest.fixture(scope="session")
def projekty(tmp_path_factory):
    vzor = str(tmp_path_factory.mktemp("vzor") / "projekt")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "novy_projekt.py"), vzor],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr

    def jedna(rodina):
        d = str(tmp_path_factory.getbasetemp() / rodina.__name__)
        shutil.copytree(vzor, d)
        p = Projekt(d)
        priprav(p, rodina())
        for jmeno, prikaz in BEHY.items():
            p.behy[jmeno] = spust(d, *prikaz)
        return rodina.__name__, p

    with ThreadPoolExecutor(8) as pool:
        return dict(pool.map(jedna, RODINY))


@pytest.mark.parametrize("beh", BEHY)
@pytest.mark.parametrize("rodina", [r.__name__ for r in RODINY])
def test_nastroj_dobehne(projekty, rodina, beh):
    r = projekty[rodina].behy[beh]
    assert r.returncode == 0 and "Traceback" not in r.stdout + r.stderr, (r.stdout + r.stderr)[-3000:]


@pytest.mark.parametrize("rodina", [r.__name__ for r in RODINY])
def test_priciny_a_zdravi(projekty, rodina):
    """Kdo nemá příčinu, je v přehledu jako nezjištěný; nikdo dvakrát a nic se nehlásí jako rodinný výskyt bez údajů."""
    p = projekty[rodina]
    stranka = p.cti("zdravi", "zdravotni_historie.html")
    assert "None" not in stranka and "None" not in p.vystup("priciny")
    assert "Zapsáno:" not in stranka
    lidi = [r for r in p.vystup("priciny").splitlines() if r.startswith("    ") and "†" in r]
    assert len(lidi) == len(set(lidi))


def jmena(ged):
    return re.findall(r"(?m)^1 NAME (.+)$", ged.split("0 @U1@ SUBM")[1].split("\n", 2)[2])


def test_tri_lide_bez_obce(projekty):
    p = projekty["tri_lide_bez_obce"]
    assert p.web()["places"] in ({}, []) and p.ged().count(" INDI\n") == 3


def test_neznamy_otec(projekty):
    p = projekty["neznamy_otec"]
    assert "@I4@" not in p.ged()
    assert re.search(r"0 @F\d+@ FAM\n1 WIFE @I5@\n1 CHIL @I2@", p.ged())


def test_bratranec_a_sestrenice(projekty):
    ged = projekty["bratranec_a_sestrenice"].ged()
    assert "@I12@" not in ged
    assert re.search(r"1 HUSB @I8@\n1 WIFE @I9@\n1 CHIL @I4@\n1 CHIL @I6@", ged)


def test_slovaci(projekty):
    p = projekty["slovaci"]
    assert "vypadá na" not in p.vystup("kontrola")
    ded = p.osoba(8)
    assert "1 NAME Ondrej /Kováč/" in ded and "Liptovský Mikuláš, Slovensko" in ded and "2 CAUS zápal pľúc" in ded


def test_zidovska_rodina(projekty):
    p = projekty["zidovska_rodina"]
    assert "vypadá na" not in p.vystup("kontrola")
    assert "Izákova)" not in p.vystup("mezery").split("Hranice")[0]
    predek = p.osoba(32)
    assert "1 NAME Abraham //" in predek and "2 SURN" not in predek
    assert "PAGE Narození Abrahama, syna Lvova" in predek


def test_prazaci(projekty):
    predek = projekty["prazaci"].osoba(4)
    assert predek.count("2 ADDR čp. 123/II") == 2 and "NOTE /II" not in predek and "2 PLAC Praha, Česko" in predek


def test_jen_od_rodiny(projekty):
    p = projekty["jen_od_rodiny"]
    assert "Původ údajů: údaj od rodiny" in p.osoba(8)
    assert "OBJE" not in p.ged()


def test_skoro_bez_roku(projekty):
    p = projekty["skoro_bez_roku"]
    assert jmena(p.ged())[:5] == ["Žijící osoba"] * 3 + ["Žijící osoba", "Florián /Hruška/"]
    assert "Matouš /Hruška/" in p.ged()


def test_dve_manzelstvi(projekty):
    p = projekty["dve_manzelstvi"]
    assert "Sňatek: 1886 Lhota, Františka Vacková" in p.osoba(8)
    assert "Příbuzný: Emilie Tomanová" in p.osoba(4)
    assert "Zora" not in p.ged() and "Zora" in p.ged("vse")


def test_male_dite(projekty):
    p = projekty["male_dite"]
    assert set(jmena(p.ged())) == {"Žijící osoba", "Ervín /Krejčí/"}
    assert "Matyáš /Krejčí/" in jmena(p.ged("vse"))
    assert "Matyáš" not in p.ged()


def test_jedna_dlouha_linie(projekty):
    p = projekty["jedna_dlouha_linie"]
    assert re.search(r"g14\b.*\b1/\d+", p.vystup("mezery")), p.vystup("mezery")
    assert p.ged().count(" INDI\n") == 14


def test_z_gedcomu(projekty):
    p = projekty["z_gedcomu"]
    ded = p.osoba(4)
    assert "1 NAME Hynek /Fiala/" in ded and "2 DATE BEF 1980" in ded and "1 OCCU truhlář" in ded
    assert "Gustav" not in p.ged()


def test_divna_jmena(projekty):
    p = projekty["divna_jmena"]
    assert not re.search(r"osoba 2 .*vypadá na", p.vystup("kontrola"))
    nar = jmena(p.ged())
    assert not any("(" in n or "?" in n for n in nar), nar
    assert "Anna Marie /Nováková/" in nar and "Josef /Novák/ ml." in nar
    assert "Novák (otec matky)" in p.vystup("mezery")


def test_slechta_a_cizina(projekty):
    predek = projekty["slechta_a_cizina"].osoba(4)
    assert "/Bartenstein/" in predek
    assert "Lvov, Lvovská oblast, Ukrajina" in predek and "Užhorod" in projekty["slechta_a_cizina"].ged()
