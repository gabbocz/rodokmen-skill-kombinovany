"""Kolik místa projekt zabírá (tools/misto.py): jen čte, důkazy pozná podle citace v data/."""
import json, os, shutil, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
MB = 1024 ** 2


def soubor(koren, cesta, velikost=0, text=None):
    p = koren / cesta
    p.parent.mkdir(parents=True, exist_ok=True)
    if text is not None:
        p.write_text(text, encoding="utf-8")
    else:
        with open(p, "wb") as f:
            f.truncate(velikost)


@pytest.fixture
def d(tmp_path):
    koren = tmp_path / "projekt"
    shutil.copytree(TOOLS, koren / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    soubor(koren, "data/zaznamy.json", text=json.dumps([{"klic": "a"}, {"klic": "b"}]))
    soubor(koren, "data/research_log.md", text="| 1 | … | `pracovni/kolo2/a.png`, `pracovni/list.jpg` |")
    soubor(koren, "zdroje/a.jpg", 3 * MB)
    soubor(koren, "vyrezy/a.jpg", 1 * MB)
    soubor(koren, "pracovni/kolo2/a.png", 12 * MB)
    soubor(koren, "pracovni/kolo21/b.png", 14 * MB)
    soubor(koren, "pracovni/list.jpg", 11 * MB)
    soubor(koren, "pracovni/drobne/c.png", 2 * MB)
    return koren


def spust(koren, *a):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(koren / "tools" / "misto.py"), *a], capture_output=True, text=True,
                       encoding="utf-8", cwd=koren, env={**os.environ, "RODOKMEN_SNIMKY": str(koren.parent / "mezipamet")})
    assert "Traceback" not in r.stderr, r.stderr
    return r


def test_doklady_a_citovane_pracovni(d):
    out = spust(d).stdout
    assert "4 MB  doklady" in out and "2 zápisů, 1000 zápisů by zabralo asi 2,0 GB" in out
    assert "pracovni/: 23 MB jmenují data (nech), 16 MB ne" in out
    necit = out.split("z toho větší:")[1]
    assert "14 MB  kolo21\n" in necit and "kolo2\n" not in necit and "list.jpg" not in necit and "drobne" not in necit
    vse = spust(d, "--vse").stdout
    assert "12 MB  kolo2  (citováno, nech)" in vse and "2 MB  drobne\n" in vse


@pytest.mark.parametrize("cesta, zminka", [
    ("mza_1234/16.png", "mza_1234, sn. 16"), ("mza_1234_16.png", "mza_1234, sn. 16"), ("sken/mza_1234_16.png", "nic"),   # id svazku jako precteno.py
    ("scan01.png", r"pracovni\\scan01.png"), ("scan01.png", r"pracovni\scan01.png"), ("kolo3/a.png", "pracovni/kolo*/nalezy.md"),
    ("velky.png", "Pracovni/Velky.PNG"), ("list2.jpg", "pracovni/list.jpg, list2.jpg"), ("můj sken.jpg", "pracovni/můj sken.jpg"),
    ("kolo7/fara_1788.png", "výřez fara_1788.png"), ("te\u030cs\u030ci\u0301n.png", "pracovni/těšín.png")])
def test_dukaz_neni_nikdy_necitovany(d, cesta, zminka):
    soubor(d, "data/svazky.json", text=json.dumps({"mza_1234": {}}))
    soubor(d, "data/research_log.md", text=f"| 1 | {zminka} |")
    soubor(d, "pracovni/" + cesta, 12 * MB)
    polozka = cesta.split("/")[0]
    out = spust(d, "--vse").stdout
    assert f"12 MB  {polozka}  (citováno, nech)" in out and "14 MB  kolo21\n" in out.replace("kolo21  (citováno, nech)", "kolo21")


def test_citovany_snimek_ve_slozce_prohlizece(d):
    soubor(d, "pracovni/kolo2/Local State", text="{}")          # deník cituje pracovni/kolo2/a.png
    assert "Zbytky" not in spust(d).stdout


@pytest.mark.parametrize("zminka", ["snímky ve složce kolo5/", "kolo5/nalezy.md", "pracovni/kolo*/nalezy.md"])
def test_citovana_slozka_neni_zbytek(d, zminka):
    soubor(d, "data/research_log.md", text=f"| 1 | {zminka} |")
    soubor(d, "pracovni/kolo5/Local State", text="{}")
    assert "pracovni/kolo5 " not in spust(d).stdout


def test_nazev_za_novym_radkem_v_json(d):
    soubor(d, "data/zaznamy.json", text=json.dumps([{"poznamka": "snimek:\nscan01.png"}]))
    soubor(d, "pracovni/scan01.png", 12 * MB)
    assert "12 MB  scan01.png  (citováno, nech)" in spust(d, "--vse").stdout


@pytest.mark.parametrize("jmeno, obsah", [("zaznamy.json", '[{"klic": '), ("zaznamy.json", "null"), ("svazky.json", "null"), ("svazky.json", "[{}]")])
def test_rozepsana_data_prehled_nezastavi(d, jmeno, obsah):
    soubor(d, f"data/{jmeno}", text=obsah)
    assert "4 MB  doklady" in spust(d).stdout


def test_zbytky_po_zkouseni_webu_a_limit(d):
    soubor(d, "web/dist/404.html", text="")
    soubor(d, "web/dist/_astro/a.js", 26 * MB)
    soubor(d, "web/dist-stary/404.html", text="")
    soubor(d, "web/dist-stary/_astro/a.js", 3 * MB)
    soubor(d, "pracovni/kolo21/edge/Local State", text="{}")
    soubor(d, "pracovni/kolo21/edge/Default/Cache/x", 5 * MB)
    out = spust(d).stdout
    zbytky = out.split("Zbytky po zkoušení webu")[1].split("pracovni/:")[0]
    assert "5 MB  pracovni/kolo21/edge  (profil zkušebního prohlížeče)" in zbytky
    assert "3 MB  web/dist-stary  (starší sestavení webu)" in zbytky and "web/dist " not in zbytky
    assert "26 MB  web/dist  (npm run build)" in out.split("Zbytky")[0]
    assert "Sestavený web: 2 souborů, 0 % limitu" in out and "POZOR: web/dist/_astro/a.js má 26 MB" in out


def test_nic_nemaze_a_nejde_pres_odkaz_ven(d, tmp_path):
    soubor(tmp_path, "cizi/velky.bin", 50 * MB)
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(d / "pracovni" / "ven"), str(tmp_path / "cizi")], check=True, capture_output=True)
    else:
        os.symlink(tmp_path / "cizi", d / "pracovni" / "ven")
    pred = sorted(str(p) for p in d.rglob("*") if "__pycache__" not in str(p))
    assert "50 MB" not in spust(d).stdout and "ven" not in spust(d, "--vse").stdout
    assert pred == sorted(str(p) for p in d.rglob("*") if "__pycache__" not in str(p))


def test_prazdny_projekt_a_spatny_prepinac(tmp_path):
    shutil.copytree(TOOLS, tmp_path / "p" / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    out = spust(tmp_path / "p").stdout
    assert "Projekt zabírá" in out and "pracovni/:" not in out and "Sestavený web" not in out
    assert spust(tmp_path / "p", "smaz").returncode == 1 and "nic nemaže" in spust(tmp_path / "p", "--help").stdout
