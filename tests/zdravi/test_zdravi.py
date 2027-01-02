"""Zdravotní historie: pravidla pro upozornění a hlavně to, že zdravotní údaje neopustí složku zdravi/. Vše vymyšlené, bez sítě.
Spuštění: python -I -X utf8 -m pytest tests/zdravi -q"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
sys.path.insert(0, TOOLS)
import priciny_rodina, zdravi  # noqa: E401,E402

PY = [sys.executable, "-I", "-X", "utf8"]
KANAREK = "Kanárkova choroba"


def P(**umrti):
    """Osoba 1 a předci do prarodičů; `o2="…"` = úmrtí osoby 2."""
    lide = {1: dict(n="Ota Kopal", y="* 1980", st="fam", f=["* 1980 Lhota"], note="Žijící")}
    for k in range(2, 8):
        zil = umrti.get(f"o{k}")
        lide[k] = dict(n=f"Osoba {'ABCDEF'[k - 2]}ová" if k % 2 else f"Osoba {'ABCDEF'[k - 2]}", y="1940–1990" if zil else "", st="doc", f=["* 1. 1. 1940 Lhota"] + ([zil] if zil else ["† 1990 Lhota"]))
    return lide


def upozorni(P_, nemoci=(), SIDE=()):
    lide = priciny_rodina.lide(dict(P=P_, SIDE=list(SIDE)))
    podle = {c["id"]: c for c in lide}
    return [k for k, _ in zdravi.upozorneni(zdravi.pripady(lide, [(podle[o], dict(nemoc=n, vek=v, **d)) for o, n, v, d in nemoci]))]


@pytest.mark.parametrize("umrti, cekam", [
    (dict(o2="† 2. 1. 1994 Lhota, příčina: infarkt"), ["kvo"]),                    # otec 54
    (dict(o2="† 2. 1. 1995 Lhota, příčina: infarkt"), []),                         # otec 55
    (dict(o3="† 2. 1. 2004 Lhota, příčina: infarkt"), ["kvo"]),                    # matka 64
    (dict(o4="† 2. 1. 1980 Lhota, příčina: infarkt"), []),                         # děd: jen vzdálenější
    (dict(o2="† 2. 1. 1980 Lhota, příčina: infarkt (?)"), []),                     # nejisté čtení
    (dict(o2="† 2. 1. 1980 Lhota, příčina: souchotiny"), []),
    (dict(o2="† 2. 1. 1980 Lhota, příčina: sešlost věkem", o3="† 2. 1. 1980 Lhota, příčina: úbytě"), []),
    (dict(o2="† 2. 1. 1980 Lhota, příčina: rakovina"), []),                        # neví se čeho
    (dict(o2="† 2. 1. 1980 Lhota, příčina: rakovina tlustého střeva"), ["strevo"]),
    (dict(o2="† 2. 1. 1992 Lhota, příčina: rakovina tlustého střeva"), []),
    (dict(o3="† 2. 1. 1979 Lhota, příčina: rakovina prsu"), ["prs"]),
    (dict(o3="† 2. 1. 1990 Lhota, příčina: rakovina prsu"), []),
    (dict(o3="† 2. 1. 1990 Lhota, příčina: rakovina prsu", o7="† 2. 1. 1990 Lhota, příčina: rakovina prsu"), ["prs"]),
    (dict(o3="† 2. 1. 1990 Lhota, příčina: rakovina vaječníků", o5="† 2. 1. 1990 Lhota, příčina: rakovina prsu"), ["prs"]),
    (dict(o5="† 2. 1. 1990 Lhota, příčina: rakovina prsu", o7="† 2. 1. 1990 Lhota, příčina: rakovina vaječníků"), []),
])
def test_upozorneni_podle_kriterii(umrti, cekam):
    assert upozorni(P(**umrti)) == cekam


def test_nemoci_od_rodiny_a_nejista_vazba():
    assert upozorni(P(), [(2, "cukrovka 2. typu", 60, {})]) == ["cukrovka"]
    assert upozorni(P(), [(4, "cukrovka", 60, {})]) == [] == upozorni(P(), [(2, "cukrovka 1. typu", 9, {})])
    nejista = P()
    nejista[2]["st"] = "mh"
    assert upozorni(nejista, [(2, "infarkt", 40, {})]) == []


def test_sourozenec_a_stupne():
    lide = {c["jmeno"]: c for c in priciny_rodina.lide(dict(P=P(), SIDE=[dict(k=1, n="Jana Kopalová (1975–2010)", t="Sestra Oty."), dict(k=2, n="Petr Kopal (1938–1999)", t="Bratr otce."),
                                                                     dict(k=2, n="Eva Malá (1938–1999)", t="První manželka.")]))}
    assert [lide[j]["stupen"] for j in ("Jana Kopalová", "Petr Kopal", "Eva Malá")] == [1, 2, None]
    assert zdravi.vztah(lide["Petr Kopal"]) == "bratr otce"


@pytest.mark.parametrize("zneni", ["asi infarkt", "prý infarkt", "podezření na infarkt", "infarkt nebyl", "nikdy neměl infarkt", "strach z infarktu"])
def test_nejiste_a_poprene_zneni_nic_nespusti(zneni):
    assert upozorni(P(o2=f"† 2. 1. 1980 Lhota, příčina: {zneni}")) == []


def test_popreno_a_nejiste_vypraveni():
    for nemoc in ("nemá cukrovku", "bez cukrovky", "cukrovka v rodině nebyla"):
        assert upozorni(P(), [(2, nemoc, 60, {})]) == []
    assert upozorni(P(), [(2, "cukrovka", 60, dict(jistota="nejisté"))]) == []


@pytest.mark.parametrize("popis, stupen, jista", [("Sestra Oty.", 1, True), ("nevlastní sestra", 2, True), ("Polorodá sestra", 2, True), ("snad sestra", 1, False),
                                                  ("asi sestra", 1, False), ("mladší sestra", 1, True), ("Manželova sestra", None, True)])
def test_jaky_sourozenec(popis, stupen, jista):
    c = priciny_rodina.lide(dict(P=P(), SIDE=[dict(k=1, n="Jana (1975–2010)", t=popis)]))
    c = next(x for x in c if x["jmeno"] == "Jana")
    assert (c["stupen"], c["jista"]) == (stupen, jista)


def test_tyz_sourozenec_dvakrat_a_pohled_rodice():
    ns = dict(P=P(), PARTNERI=[dict(id="jana", n="Jana Nováková", y="1950–2015", sex="F", rodice=[2, 3], f=["† 2015 Lhota, příčina: rakovina tlustého střeva"])],
              SIDE=[dict(k=1, n="Jana (†2015)", t="Sestra, příčina: rakovina tlustého střeva")])
    lide = priciny_rodina.lide(ns)
    assert sum(c["jmeno"].startswith("Jana") for c in lide) == 1 and zdravi.upozorneni(zdravi.pripady(lide, [])) == []
    dite = next(c for c in priciny_rodina.lide(ns, 2) if c["id"] == "jana")
    assert (dite["stupen"], zdravi.vztah(dite)) == (1, "dcera")
    zdravi.stranka(priciny_rodina.lide(ns, 2), [], [], {}, 2)


def test_stranka_je_poctiva():
    ns = dict(P=P(o2="† 1990 Lhota, příčina: Wassersucht <b>", o3="† 2. 1. 2004 Lhota, příčina: infarkt"))
    s = zdravi.stranka(priciny_rodina.lide(ns), [], [], {}, 1)
    assert s.count("není zjištěná") >= 4 and "neznamená, že nemoc v rodině nebyla" in s and "<b>“" not in s
    assert "neurčité" in s and "Zapsáno: matka: infarkt, v 64 letech" in s and "https://kdp.uzis.cz/" in s
    assert not re.search(r"(?i)hrozí|jste v riziku|máte (?:zvýšené )?riziko|nikdo v rodině", s)
    assert "Osoba A" not in zdravi.stranka(priciny_rodina.lide(ns), [], [], {}, 1, jmena=False)


def test_nejiste_cteni_je_na_strance_videt():
    """U blízkého příbuzného i v počtech vzdálených: „(?)“ není příčina zapsaná načisto a do skupin se nepočítá."""
    lide = P(o2="† 1990 Lhota, příčina: Lungen…sucht (?)")
    for k, slovo in ((16, "plicní souchotiny (?)"), (17, "Brustwassersucht (?)"), (18, "cholera")):
        lide[k] = dict(n=f"Předek {k}", y="1780–1834", st="doc", f=[f"† 1834 Lhota, příčina: {slovo}"])
    for k in (8, 9):
        lide[k] = dict(n=f"Předek {k}", y="1820–1880", st="doc", f=["† 1880 Lhota"])
    s = zdravi.stranka(priciny_rodina.lide(dict(P=lide)), [], [], {}, 1)
    assert "<em>(nejisté čtení)</em>" in s and "čtení je nejisté; pokud platí" in s
    assert "nejisté čtení 2×, infekce 1×" in s


# ---------- soukromí ----------

def spust(d, nastroj, *args, **k):
    return subprocess.run(PY + [os.path.join(d, "tools", nastroj), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=d, timeout=120, **k)


def git(d, *args):
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=d, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout


@pytest.fixture(scope="module")
def projekt(tmp_path_factory):
    """Ukázka s nemocí, kterou vyprávěla rodina: všechny exporty na ní proběhnou."""
    d = str(tmp_path_factory.mktemp("zdravi") / "projekt")
    r = subprocess.run(PY + [os.path.join(TOOLS, "novy_projekt.py"), d, "--ukazka"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    os.makedirs(os.path.join(d, "zdravi"))
    with open(os.path.join(d, "zdravi", "nemoci.json"), "w", encoding="utf-8") as f:
        json.dump([dict(osoba=2, nemoc=KANAREK, vek=50, zdroj="od mámy")], f, ensure_ascii=False)
    git(d, "init", "-q")
    behy = {"zdravi": ["zdravi.py"], "web": ["export_web.py"], "ged": ["ged_export.py", "--bez-obrazku", "--vystup", "pracovni/verejny.ged"],
            "vse": ["ged_export.py", "--bez-obrazku", "--zijici", "--vystup", "pracovni/vse.ged"]}
    assert spust(d, "kniha.py", "init").returncode == 0
    behy["kniha"] = ["kniha.py", "hlavni", "--bez-pdf"]
    with ThreadPoolExecutor(4) as pool:
        out = dict(zip(behy, pool.map(lambda a: spust(d, *a), behy.values())))
    for jmeno, r in out.items():
        assert "Traceback" not in r.stderr and r.returncode == 0, (jmeno, r.stdout[-1500:] + r.stderr[-1500:])
    return d


def soubory(d, *pod):
    for zaklad, slozky, sez in os.walk(os.path.join(d, *pod)):
        slozky[:] = [s for s in slozky if s not in (".git", "node_modules", "__pycache__")]
        for f in sez:
            with open(os.path.join(zaklad, f), "rb") as s:
                yield os.path.relpath(os.path.join(zaklad, f), d).replace("\\", "/"), s.read().decode("utf-8", "replace")


def test_nemoc_je_jen_ve_slozce_zdravi(projekt):
    d = projekt
    kde = {f for f, t in soubory(d) if KANAREK in t}
    assert kde == {"zdravi/nemoci.json", "zdravi/zdravotni_historie.html"}


def test_git_slozku_nikdy_nevezme(projekt, tmp_path):
    d = str(shutil.copytree(projekt, tmp_path / "p"))
    os.remove(os.path.join(d, ".gitignore"))          # i v projektu, který má .gitignore po svém
    git(d, "add", "-A")
    assert not [f for f in git(d, "ls-files").splitlines() if f.startswith("zdravi")]
    git(d, "add", "-f", "zdravi/nemoci.json")
    assert "git rm -r --cached zdravi" in spust(d, "kontrola.py", "--vse").stdout
    r = spust(d, "zdravi.py")
    assert r.returncode and "sleduje git" in r.stderr


def test_aktualizace_projektu_slozku_necha(projekt, tmp_path):
    d = str(shutil.copytree(projekt, tmp_path / "p"))
    r = subprocess.run(PY + [os.path.join(TOOLS, "novy_projekt.py"), d], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    assert {f for f, t in soubory(d) if KANAREK in t} == {"zdravi/nemoci.json", "zdravi/zdravotni_historie.html"}


def test_slozku_cte_jen_zdravi_a_kontrola():
    """Nový nástroj ani skript webu nesmí do zdravi/ sáhnout; sdílený index tak nemá odkud údaj vzít."""
    koren = os.path.dirname(TOOLS)
    cte = [f for s in ("tools", "template/web/scripts", "template/web/src") for f, t in soubory(koren, s) if re.search(r"""["'/]zdravi["'/]|nemoci\.json|zdravotni_historie|import .*\bzdravi\b""", t)]
    assert sorted(cte) == ["tools/kontrola.py", "tools/zdravi.py"]


@pytest.mark.parametrize("zaznam, chyba", [
    ({"osoba": 999, "nemoc": "x"}, "nevidím"), ({"osoba": 2}, "nemoc"), ({"kdo": "teta", "nemoc": "x"}, "stupen"),
    ({"osoba": 2, "nemoc": "x", "rodne_cislo": "1"}, "neznám pole"), ({"kdo": "teta", "stupen": 2, "strana": "tetina", "nemoc": "x"}, "strana"),
])
def test_chybny_zaznam_se_vysvetli(tmp_path, zaznam, chyba):
    cesta = tmp_path / "nemoci.json"
    cesta.write_text(json.dumps([zaznam]), encoding="utf-8")
    with pytest.raises(SystemExit) as x:
        zdravi.nacti_nemoci(str(cesta), priciny_rodina.lide(dict(P=P())))
    assert chyba in str(x.value)
