"""Společná paměť far a knih (tools/pamet.py): plní se z dat projektu, slouží jinému projektu, neobsahuje jména předků."""
import json, os, shutil, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
KNIHA = "https://www.mza.cz/actapublica/matrika/detail/10034"
PO_VSICH = "https://www.portafontium.eu/register/soap-pn/lhota-02"


@pytest.fixture
def svet(tmp_path):
    """Dva projekty (a, b) a jedna paměť; vrací spust(projekt, nástroj, argumenty…)."""
    env = {**os.environ, "RODOKMEN_PAMET": str(tmp_path / "pamet"), "LOCALAPPDATA": str(tmp_path / "cache"), "HOME": str(tmp_path)}
    for p in "ab":
        (tmp_path / p / "data").mkdir(parents=True)
        (tmp_path / p / "data" / "osoby.py").write_text('P = {1: dict(n="Karel Smyšlený", y="* 1950", f=[], st="fam")}\nSIDE = []\n', encoding="utf-8")

    def data(p, jmeno, obsah):
        (tmp_path / p / "data" / jmeno).write_text(json.dumps(obsah, ensure_ascii=False), encoding="utf-8")

    def spust(p, nastroj, *a):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, nastroj), *a], cwd=tmp_path / p,
                           env=env, capture_output=True, text=True, encoding="utf-8")
        assert "Traceback" not in r.stderr, r.stderr
        return r
    data("a", "svazky.json", {
        "kniha1": {"archiv": "MZA Brno", "svazek": "N Horní Lhota 1784–1850 (farní úřad Rovná)", "popis": "Horní Lhota, Rovná", "url": KNIHA},
        "po_vsich": {"archiv": "SOA Plzeň", "svazek": "N 1700–1750", "popis": "Lhota", "url": PO_VSICH},
        "ukazka": {"archiv": "SOA Zámrsk", "svazek": "N Holice 1880–1900", "popis": "Holice", "url": "https://aron.vychodoceskearchivy.cz/"}})
    data("a", "zaznamy.json", [
        {"klic": "k1", "svazek": "kniha1", "snimek": 10, "druh": "N", "datum": "3. 5. 1790", "nazev": "Křest Karla Smyšleného", "folio": "fol. 5r"},
        {"klic": "k2", "svazek": "kniha1", "snimek": "30 (vpravo)", "druh": "N", "datum": "1810", "nazev": "Křest", "folio": "fol. 15r"},
        {"klic": "k3", "svazek": "po_vsich", "snimek": 5, "druh": "N", "datum": "1740"},
        {"klic": "k4", "svazek": "po_vsich", "snimek": 50, "druh": "N", "datum": "1701"},
        {"klic": "k5", "svazek": "po_vsich", "snimek": 90, "druh": "N", "datum": "1745"}])
    svet = spust
    svet.data, svet.cesta = data, tmp_path
    return svet


def test_druhy_projekt_vi_co_cetl_prvni(svet):
    assert svet("a", "pamet.py", "nauc").returncode == 0
    r = svet("b", "pamet.py", "obec", "horni lhota", "1800")
    assert r.returncode == 0 and "Horní Lhota 1784–1850" in r.stdout and "začni na sn. 20" in r.stdout
    assert "Horní Lhota" not in svet("b", "pamet.py", "obec", "Lhota").stdout   # jiná ves s podobným jménem


def test_pamet_nema_jmena_ani_vymysleny_svazek(svet):
    svet("a", "pamet.py", "nauc")
    obsah = (svet.cesta / "pamet" / "knihy.json").read_text(encoding="utf-8")
    assert "Smyšlen" not in obsah and "Holice" not in obsah and len(json.loads(obsah)) == 2


def test_u_knihy_po_vsich_snimek_neodhaduje(svet):
    svet("a", "pamet.py", "nauc")
    r = svet("a", "pamet.py", "obec", "Lhota", "1720").stdout
    assert "neběží popořadě" in r and "začni" not in r


def test_oprava_v_projektu_se_propise(svet):
    svet("a", "pamet.py", "nauc")
    svet.data("a", "zaznamy.json", [{"klic": "k1", "svazek": "kniha1", "snimek": 12, "druh": "N", "datum": "1790"}])
    svet("a", "pamet.py", "nauc")
    r = svet("b", "pamet.py", "kniha", KNIHA).stdout
    assert "sn. 12: N 1790" in r and "sn. 10:" not in r and "sn. 30:" not in r
    svet.data("a", "svazky.json", {"kniha1": {"svazek": "N Dolní Lhota 1784–1840", "fara": "Křivá", "popis": "Dolní Lhota", "url": KNIHA}})
    (svet.cesta / "a").rename(svet.cesta / "prejmenovany")
    svet("prejmenovany", "pamet.py", "nauc")
    r = svet("b", "pamet.py", "obec", "Horní Lhota").stdout + svet("b", "pamet.py", "stav").stdout
    assert "Horní Lhota 1784" not in r and "knih: 1," in r   # opravený název i kniha, kterou projekt už nemá


def test_kopie_projektu_nesmaze_knihy_puvodniho(svet):
    svet("a", "pamet.py", "nauc")
    shutil.copytree(svet.cesta / "a", svet.cesta / "c")
    svet.data("c", "svazky.json", {"x": {"svazek": "N Jinde 1800–1850", "url": KNIHA + "9"}})
    svet("c", "pamet.py", "nauc")
    assert "knih: 3," in svet("b", "pamet.py", "stav").stdout


def test_fary_podle_obdobi_a_prekryv(svet):
    z = ("zapis", "obec", "Horní Lhota", "okres=Tábor")
    svet("a", "pamet.py", *z, "fara=Stará Fara", "od=1700", "do=1784", "jak=katalog", "jine=Oberdorf")
    svet("a", "pamet.py", *z, "fara=Rovná", "od=1780", "do=1850", "jak=katalog")
    svet("a", "pamet.py", *z, "fara=Stará Fara", "od=1870", "do=1900")
    r = svet("b", "pamet.py", "obec", "oberdorf").stdout
    assert "1700–1784 fara Stará Fara" in r and "1870–1900 fara Stará Fara" in r   # mezera zůstane vidět
    assert "Hledej v obou: Stará Fara i Rovná (1780–1784)" in r
    assert "Hledej v obou" not in svet("b", "pamet.py", "obec", "Horní Lhota", "1820").stdout


def test_vsi_tehoz_jmena_se_neslevaji(svet):
    svet("a", "pamet.py", "zapis", "obec", "Lhota", "okres=Klatovy", "fara=Nepomuk", "od=1700", "do=1900")
    svet("b", "pamet.py", "zapis", "obec", "Lhota", "okres=Tábor", "fara=Chýnov", "od=1700", "do=1900")
    svet.data("a", "svazky.json", {"n": {"svazek": "N 1784–1815", "fara": "Nepomuk", "popis": "Lhota (Elhoten), Rovná", "url": KNIHA}})
    svet("a", "pamet.py", "nauc")
    r = svet("a", "pamet.py", "obec", "Lhota", "1800").stdout
    assert "Hledej v obou" not in r and "je v paměti víc" in r
    r = svet("a", "pamet.py", "obec", "Lhota", "1800", "okres=Tábor").stdout
    assert "Nepomuk" not in r.split("Knihy")[0] and "ověř podle fary" in r
    assert svet("a", "pamet.py", "zapis", "obec", "Lhota", "fara=X").returncode == 1


def test_odhad_podle_druhu_a_po_vsich(svet):
    zaznam = lambda i, sn, druh, rok: {"klic": i, "svazek": "k", "snimek": sn, "druh": druh, "datum": rok}
    svet.data("a", "svazky.json", {"k": {"svazek": "NOZ 1800–1830", "popis": "Rovná", "url": KNIHA}})
    svet.data("a", "zaznamy.json", [zaznam("a", 10, "N", "1800"), zaznam("b", 40, "N", "1830"), zaznam("c", 200, "Z", "1800"), zaznam("d", 230, "Z", "1830")])
    svet("a", "pamet.py", "nauc")
    r = svet("b", "pamet.py", "obec", "Rovná", "1815").stdout
    assert "1815, křty: začni na sn. 25" in r and "1815, úmrtí: začni na sn. 215" in r
    svet("a", "sdileni.py", "bod", "k", "10", "druh=N", "rok=1800", "ves=Lhota")
    assert "snímky jsou z obcí Lhota" in svet("b", "pamet.py", "obec", "Rovná", "1815").stdout
    svet("b", "pamet.py", "zapis", "kniha", KNIHA, "razeni=po vsích")
    r = svet("b", "pamet.py", "obec", "Rovná", "1815").stdout
    assert "začni" not in r and "po vsích" in r


@pytest.mark.parametrize("veta, je", [
    ("Smyšlený Karel, čp. 5", True), ("K. Smyšlený zapsán", True), ("syn Smyšleného Karla", True), ("rodina Smyšlených", True),
    ("Karlovice Smyšlenické Domky", False), ("chybí 1790 až 1792", False), ("Karlova Ves", False)])
def test_pojistka_na_jmena(svet, veta, je):
    assert svet("a", "pamet.py", "zapis", "kniha", "kniha1", f"tip={veta}").returncode == int(je)


def test_neznamy_klic_a_dum_ze_scitani_do_pameti_nejdou(svet):
    svet("a", "sdileni.py", "bod", "N1", "5", "rok=1790")
    svet.data("a", "svazky.json", {"d": {"svazek": "Sčítání lidu 1921 Lhota, čp. 1", "url": "https://www.portafontium.eu/iipimage/34427048"}})
    assert "knih v projektu: 0" in svet("a", "pamet.py", "nauc").stdout and "knih: 0" in svet("b", "pamet.py", "stav").stdout


def test_vypis_vsi_ma_strop(svet):
    svet.data("a", "svazky.json", {f"k{i}": {"svazek": f"N Lhota {i}", "url": f"{KNIHA}{i}"} for i in range(30)})
    svet("a", "pamet.py", "nauc")
    r = svet("b", "pamet.py", "obec", "Lhota").stdout
    assert "dalších 18" in r and len(r.splitlines()) < 20


@pytest.mark.parametrize("text", ["tip=viz křest Karla Smyšleného", "chybi=Karel Smyšlený chybí"])
def test_jmeno_z_rodokmenu_odmitne(svet, text):
    r = svet("a", "pamet.py", "zapis", "kniha", "kniha1", text)
    assert r.returncode == 1 and "jméno osoby" in r.stderr and not (svet.cesta / "pamet" / "knihy.json").exists()


@pytest.mark.parametrize("spatne", [["fara=X", "od=17"], ["fara=X", "od=1800", "do=1700"], ["od=1700"], ["nesmysl"], ["fara=X", "jak=asi"]])
def test_spatny_zapis_nic_neulozi(svet, spatne):
    assert svet("a", "pamet.py", "zapis", "obec", "Lhota", "okres=Tábor", *spatne).returncode == 1
    assert not (svet.cesta / "pamet" / "obce.json").exists()


def test_poskozena_pamet_nepadne_a_neprepise_se(svet):
    svet("a", "pamet.py", "nauc")
    f = svet.cesta / "pamet" / "knihy.json"
    f.write_text("{", encoding="utf-8")
    assert svet("a", "pamet.py", "obec", "Lhota").returncode == 1
    r = svet("a", "precteno.py", "kniha1")
    (svet.cesta / "pamet" / "obce.json").write_text('{"Lhota": {"obdobi": [{"od": 1700}]}}', encoding="utf-8")
    assert "jiný tvar" in svet("a", "pamet.py", "obec", "Lhota").stderr
    assert "přeskočena" in svet("a", "sdileni.py", "prehled").stderr and r.returncode in (0, 1) and f.read_text(encoding="utf-8") == "{"


def test_bod_a_folio(svet):
    svet("a", "sdileni.py", "bod", "kniha1", "50", "strana=fol. 25r")
    assert "50=25r" in svet("b", "folio.py", KNIHA, "20r").stdout
    svet("a", "pamet.py", "nauc")
    r = svet("b", "folio.py", KNIHA, "20r").stdout
    assert "10=5r, 30=15r, 50=25r" in r and "snímek ≈ 40" in r


def test_bod_z_archivu_mimo_mapu_nejde_do_fronty(svet):
    svet.data("a", "svazky.json", {"z": {"svazek": "N Lhota 1784–1815", "url": "https://zayt.org/collections/a/n-1"}})
    assert "do paměti" in svet("a", "sdileni.py", "bod", "z", "5", "rok=1790").stdout
    assert not (svet.cesta / "a" / "pracovni" / "sdileni").exists() and "sn. 5: 1790" in svet("b", "pamet.py", "kniha", "https://zayt.org/collections/a/n-1").stdout


def test_roky_z_nazvu_vic_druhu(svet):
    svet.data("a", "svazky.json", {"k": {"svazek": "N, I-N Lhota 1784–1815, sign. 2", "url": KNIHA}})
    svet("a", "pamet.py", "nauc")
    assert "Lhota 1784" in svet("b", "pamet.py", "obec", "Lhota", "1800", "N").stdout
    assert "Lhota 1784" not in svet("b", "pamet.py", "obec", "Lhota", "1900").stdout
    assert "Lhota 1784" not in svet("b", "pamet.py", "obec", "Lhota", "1800", "Z").stdout


def test_smazat(svet):
    svet("a", "pamet.py", "nauc")
    assert svet("a", "pamet.py", "smaz", "kniha", "kniha1", "10").returncode == 0
    assert "sn. 10:" not in svet("a", "pamet.py", "kniha", "kniha1").stdout
    assert svet("a", "pamet.py", "smaz", "kniha", "kniha1").returncode == 0
    assert svet("a", "pamet.py", "kniha", "kniha1").returncode == 1


def test_soubezne_zapisy_se_neztrati(svet):
    env = {**os.environ, "RODOKMEN_PAMET": str(svet.cesta / "pamet")}
    p = [subprocess.Popen([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "pamet.py"), "zapis", "obec", f"Ves {i}", "okres=Tábor", "fara=X"],
                          cwd=svet.cesta / "a", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(8)]
    assert [x.wait() for x in p] == [0] * 8
    assert len(json.loads((svet.cesta / "pamet" / "obce.json").read_text(encoding="utf-8"))) == 8
