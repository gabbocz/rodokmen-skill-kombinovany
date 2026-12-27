"""Nemožná a nepravděpodobná data, žijící příbuzní a kruhy přes SAME: co hlásí kontrola a co smí na web.
Spuštění: python -I -X utf8 -m pytest tests/kontrola/test_data_a_zijici.py -q"""
import json, os, shutil, subprocess, sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")


def projekt(tmp_path, osoby, web=None, zaznamy=None):
    shutil.copytree(TOOLS, tmp_path / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "osoby.py").write_text(osoby, encoding="utf-8")
    if web:
        (tmp_path / "data" / "web.json").write_text(json.dumps(web), encoding="utf-8")
    if zaznamy:
        (tmp_path / "data" / "zaznamy.json").write_text(json.dumps(zaznamy), encoding="utf-8")
    return tmp_path


def spust(koren, nastroj, *args):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(koren / "tools" / nastroj), *args], cwd=koren,
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def radky(vystup, stitek):
    return "\n".join(l for l in vystup.splitlines() if l.startswith(stitek))


def osoba(n, *f, y=""):
    return f"dict(n={n!r}, y={y!r}, st='fam', f={list(f)!r}, r=[])"


def strom(**lide):
    return "P = {" + ",\n".join(f"{k[1:]}: {v}" for k, v in lide.items()) + "}\n"


def test_impossible_dates_are_errors(tmp_path):
    osoby = strom(
        p16=osoba("Adam Dub", "* 1800", "† 1790"),
        p17=osoba("Berta Dubová", "* 1800", "× 1795 Adam Dub"),
        p18=osoba("Cyril Lípa", "* 1800", "† 1830", "× 1840 Dana Lípová"),
        p20=osoba("Emil Buk", "* 1800"), p40=osoba("Filip Buk", "* 1810"),
        p21=osoba("Gita Buková"), p42=osoba("Hynek Jedle", y="1700–1800"),
        p43=osoba("Ida Jedlová", "† 1. 1. 1780"),
        p44=osoba("Jan Smrk", "† 1. 1. 1780"), p22=osoba("Karel Smrk", "* 1. 12. 1780"),
    ).replace("p21", "x")
    osoby += "P[21] = dict(n='Gita Buková', y='', st='fam', f=['* 1. 6. 1781'], r=[])\n"
    code, out = spust(projekt(tmp_path, osoby), "kontrola.py", "--vse")
    err = radky(out, "CHYBA")
    assert code == 1, out
    assert "osoba 16 (Adam Dub): úmrtí je dřív než narození" in err
    assert "osoba 17 (Berta Dubová): sňatek je dřív než vlastní narození" in err
    assert "osoba 18 (Cyril Lípa): sňatek je po vlastním úmrtí" in err
    assert "osoba 20 (Emil Buk): otec 40 (Filip Buk) není starší" in err
    assert "osoba 21 (Gita Buková): matka 43 (Ida Jedlová) v době narození dítěte už nežila" in err
    assert "osoba 22 (Karel Smrk): otec 44 (Jan Smrk) v době narození dítěte už nežil" in err


def test_unlikely_dates_warn_and_can_be_approved_but_impossible_cannot(tmp_path):
    osoby = strom(p8=osoba("Adam Dub", "* 1700", "† 1899"), p9=osoba("Berta Dubová", "* 1800", "× 1805 Adam Dub"),
                  p4=osoba("Cyril Dub", "* 1860"), p10=osoba("Emil Buk", "* 1800", "† 1790"))
    web = {"nezvykle_schvaleno": {"8": "ověřeno", "10": "prý ano"}}
    code, out = spust(projekt(tmp_path, osoby, web), "kontrola.py", "--vse")
    warn = radky(out, "upozornění")
    assert "osoba 9 (Berta Dubová): sňatek nejvýš v 5 letech" in warn
    assert "matka 9 (Berta Dubová): při narození dítěte aspoň 59 let" in warn
    assert "otec 8 (Adam Dub): při narození dítěte aspoň 159 let" in warn   # schvaluje se číslem z hlášení (4)
    assert "věk při úmrtí je aspoň" not in warn
    assert "osoba 10 (Emil Buk): úmrtí je dřív než narození" in radky(out, "CHYBA")


def test_estimates_and_year_only_dates_raise_no_false_alarm(tmp_path):
    osoby = strom(
        p4=osoba("Adam Dub", "* 1800", "† 1800"),                       # jen roky: narodil se a zemřel
        p5=osoba("Berta Dubová", "* asi 1800", "× 1815 Adam Dub"),      # odhad: mohlo jí být i patnáct
        p6=osoba("Cyril Lípa", "† před 1850", "× po 1830 Dana Lípová", y="mezi 1800 a 1810"),
        p7=osoba("Dana Lípová", "* asi 1790", "† 1. 6. 1892, 102 let"),  # nadsazený věk u odhadu
        p8=osoba("Emil Buk", "* 1770", "† 1. 4. 1800"), p9=osoba("Filoména Buková", "* 1775", "† 1801"),
    )
    code, out = spust(projekt(tmp_path, osoby), "kontrola.py", "--vse")
    assert "se stát nemohlo" not in out and "nezvyklé" not in out, out


def test_fun_facts_skip_flagged_values(tmp_path):
    osoby = strom(p4=osoba("Adam Dub", "* 1. 1. 1700", "† 1. 1. 1899"), p6=osoba("Cyril Lípa", "* 1. 1. 1800", "† 1. 1. 1890"))
    code, out = spust(projekt(tmp_path, osoby), "napady.py")
    assert "Cyril Lípa (6) se dožil(a) 90 let" in out, out
    assert "199 let" not in out


ZIJICI = """P = {1: dict(n='Ego', y='* 1989', st='fam', f=[], r=[], note='Žijící.'),
     2: dict(n='Otec Dub', y='1900–1970', st='fam', f=[], r=[])}
SIDE = [dict(k=2, n='Hana Malá (* 1952)', t='Bydlí v Lipové 5, rozvedená.', r=['hana']),
        dict(k=2, n='Petr Bezroku', t='Žije v cizině, tajnosti.'),
        dict(k=2, n='Ema Malá (* %d)', t='Chodí do školy U Tří lip.'),
        dict(k=2, n='Josef Dub (†)', t='Zahradník.')]
"""


def test_living_side_relatives_reach_the_web_only_as_name_and_year(tmp_path):
    rok = __import__("datetime").date.today().year - 8
    koren = projekt(tmp_path, ZIJICI % rok, zaznamy=[dict(klic="hana", druh="J", nazev="Doklad Hany", shrnuti="Hana tajně")])
    for d in ("web/src/data", "web/src/generated", "web/public"):
        (koren / d).mkdir(parents=True)
    code, out = spust(koren, "export_web.py")
    assert code == 0, out
    site = (koren / "web/src/data/site.json").read_text(encoding="utf-8")
    for tajne in ("Lipové", "Bezroku", "cizině", "Tří lip", "Ema Malá", "tajně"):
        assert tajne not in site
    side = next(p for p in json.loads(site)["people"].values() if p["k"] == 2)["side"]
    assert [(s["name"], s["text"]) for s in side] == [("Hana Malá (* 1952)", ""), ("Ema", ""), ("Josef Dub (†)", "Zahradník.")]
    code, out = spust(koren, "kontrola.py", "--vse")
    assert "boční příbuzný 'Hana Malá (* 1952)': narozen v posledních 100 letech" in radky(out, "CHYBA")
    assert "Petr Bezroku" in radky(out, "upozornění")
    assert "Josef Dub" not in radky(out, "CHYBA")


def test_living_is_recognised_from_facts_and_from_descendants(tmp_path):
    osoby = strom(p1=osoba("Ego Dub", "* 1989"), p2=osoba("Otec Dub", "* 1960 Praha"), p3=osoba("Matka Dubová"),
                  p32=osoba("Prapředek Dub"), p5=osoba("Babička Dubová", y="–?"))
    code, out = spust(projekt(tmp_path, osoby), "kontrola.py", "--vse")
    assert "osoba 2 (Otec Dub): narozena v posledních 100 letech" in radky(out, "CHYBA")
    assert "osoba 3 (Matka Dubová): bez roku narození" in radky(out, "upozornění")
    assert "osoba 32 (Prapředek Dub): bez roku" not in out
    assert "osoba 5 (Babička Dubová): bez roku" not in out


def test_loop_through_two_aliases_is_reported_and_gaps_follow_same(tmp_path):
    lide = {f"p{k}": osoba(f"Muž{k} Dub") for k in (1, 2, 4, 8, 16, 10)}
    koren = projekt(tmp_path, strom(**lide) + "SAME = {20: 8, 32: 10}\n")
    code, out = spust(koren, "kontrola.py")
    assert code == 1
    assert "kruh v rodokmenu" in out and "→ 16 (Muž16 Dub) → 10 (Muž10 Dub) → 8" in out, out
    assert spust(koren, "mezery.py")[0] == 0


def test_repeated_ancestor_is_not_a_gap(tmp_path):
    lide = {f"p{k}": osoba(f"Muž{k} Dub") for k in (1, 2, 3, 4, 6, 8, 9)}
    code, out = spust(projekt(tmp_path, strom(**lide) + "SAME = {12: 8, 13: 9}\n"), "mezery.py")
    assert "chybí    12" not in out and "osoby 6 " not in out, out
    assert next(l for l in out.splitlines() if l.startswith("g4")).split()[1:] == ["2/2", "0/2", "2/2", "0/2"]


def test_side_name_decides_who_may_be_living():
    import importlib.util
    spec = importlib.util.spec_from_file_location("osoby_data", os.path.join(TOOLS, "osoby_data.py"))
    o = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(o)
    zivi = [("Hana (* 1952)", ""), ("Hana (* 1952, provdaná 1975)", ""), ("Hana, provdaná 1920 (* 1952)", ""), ("Hana (* 1950–1955)", ""),
            ("Jan (* 1950, studoval 1968–1972)", ""), ("Jan (* 1950, v Brně 1975-1995)", ""), ("Josef", "Žijící."), ("Josef", "* 1950 Brno"),
            ("Marie", "Sestra otce, manželka Karla (* 1920)."), ("Marie", "Dcera, žije v USA.")]
    mrtvi = [("Hana (†)", ""), ("Hana (1940–?)", ""), ("Hana (1930–1990)", ""), ("Hana 1930–1990", ""), ("Hana (* 1930 – † 1990)", ""),
             ("Hana (* 1930 – asi 1990)", ""), ("Hana (* 1865)", ""), ("Josef (2. 5. 1930 – 3. 6. 2000)", ""), ("Josef (5. 1930 – 6. 2000)", ""),
             ("Josef (1930/31–2000)", ""), ("Josef (1865–1920)", "Jeho potomci žijí v Texasu."), ("Josef (1890)", "Vnuk žije ve Lhotě.")]
    P = {4: dict(n="Děd", y="* 1960"), 64: dict(n="Prapředek", y="1700–1760")}
    assert [x for x in zivi if not o.side_zije(dict(k=4, n=x[0], t=x[1]), P)] == []
    assert [x for x in mrtvi if o.side_zije(dict(k=4, n=x[0], t=x[1]), P)] == []
    assert not o.side_zije(dict(k=64, n="Josef", t="Jeho vnuci dodnes žijí ve Lhotě."), P)
    assert o.rok_side(dict(n="Hana, provdaná 1975 (* 1952)")) == 1952
