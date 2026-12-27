"""zayt.py, obeti.py a brno.py bez sítě: rozbor odpovědí webů, souhlas s podmínkami, koho hledat. Osoby jsou vymyšlené."""
import json, os, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
sys.path.insert(0, TOOLS)
import brno, obeti, zayt  # noqa: E402


@pytest.fixture
def web(monkeypatch):
    """web(modul, odpovědi) nahradí stahování; vrací seznam dotazů."""
    def nahrad(modul, *odpovedi):
        dotazy = []

        def get(*a):
            dotazy.append(a)
            return odpovedi[min(len(dotazy), len(odpovedi)) - 1]
        monkeypatch.setattr(modul, "get", get)
        return dotazy
    return nahrad


# ---------- zayt.org ----------

def kniha(nazev, n="{}", snimku=10):
    return {"full_slug": "jewish-registers-1784-1949/" + nazev, "title": nazev, "place": "Lhota", "num_pages": snimku,
            "date_ranges_n": n, "date_ranges_o": "{}", "date_ranges_z": "{}"}


def test_zayt_roky_konci_dnem_pred_horni_mezi_a_mezera_zustane():
    assert zayt.rozsahy({"date_ranges_n": "{[1788,1799),[1810,1811)}", "date_ranges_o": "{}"}) == {"N": "1788–1798, 1810"}


def test_zayt_hledej_filtruje_rok_ale_knihu_bez_let_necha(web, capsys):
    web(zayt, json.dumps({"count": 3, "books": [kniha("stara", "{[1788,1799)}"), kniha("mlada", "{[1850,1860)}"), kniha("bez-let")]}))
    assert zayt.hledej("Lhota", 1790) == 0
    out = capsys.readouterr().out
    assert "/stara" in out and "/bez-let" in out and "/mlada" not in out


STRANKA = ('<script>data:{book:{title:"N 1788-1798",place:"Lhota, o. Rovná",alternate_places:["Lhota, o. Rovná","Horní Ves"],'
           'date_ranges_n:"{[1788,1799)}",date_ranges_o:"{}",date_ranges_z:"{}",vademecum_permalink:"https://vademecum.nacr.cz/x",'
           'vademecum_fields:{"Název fondu":"Matriky \\"židovských\\" obcí"}},'
           'pages:[{page_number:1,url:"https://files.zayt.org/a/p1/",rotation:0},{page_number:2,url:"https://files.zayt.org/a/p2/",rotation:90}]}</script>')


def test_zayt_stranka_knihy(web):
    web(zayt, STRANKA.encode())
    k = zayt.kniha("https://zayt.org/collections/jewish-registers-1784-1949/n-1?p=3")
    assert k["obce"] == ["Lhota, o. Rovná", "Horní Ves"] and k["roky"] == {"N": "1788–1798"} and k["fond"] == 'Matriky "židovských" obcí'
    assert k["snimky"] == {1: ("https://files.zayt.org/a/p1", 0), 2: ("https://files.zayt.org/a/p2", 90)}


@pytest.mark.parametrize("adresa", ["https://zly.example/collections/a/b", "../../x", "n-1403", "http://zayt.org/collections/a/b"])
def test_zayt_cizi_adresu_neotevre(web, adresa):
    dotazy = web(zayt, b"")
    with pytest.raises(SystemExit):
        zayt.kniha(adresa)
    assert not dotazy


def test_zayt_zmena_webu_se_ohlasi(web):
    web(zayt, b"<html>jinak</html>")
    with pytest.raises(SystemExit, match="vypadá jinak"):
        zayt.kniha("a/b")


# ---------- oběti ----------

VYPIS = ('<p>Celkem nalezeno: 1 234</p><div class="victims-wrapper"><p><a href="https://www.holocaust.cz/databaze-obeti/obet/1-anna/">'
         'Anna Smyšlená</a><br/> Narozena 05. 06. 1906.<br/> Terezín. <br/></p></div>'
         '<a href="https://www.holocaust.cz/databaze-obeti/strana/2/">další</a>')
MAUT = ('<h1 class="searchResult-headline">Personen</h1><a href="#aPersons">2 Personen</a>'
        '<div class="entry"><div><h1><a href="https://raumdernamen.mauthausen-memorial.org/?id=4&amp;p=1">Jan Smyšlený <span class="years">1905 - 1944</span></a></h1>'
        '<p class="subtext">Geboren 7.7.1905 in Lhota<br>Gestorben 25.7.1944 in Linz</p></div></div>'
        '<div class="entry"><div><h1><a href="https://raumdernamen.mauthausen-memorial.org/?id=4&amp;p=2">Jan Smyšlený <span class="years">1880 - 1944</span></a></h1></div></div>')


@pytest.fixture
def souhlas(monkeypatch, tmp_path):
    monkeypatch.setattr(obeti, "SOUHLAS", str(tmp_path / "s" / "souhlas.json"))
    return tmp_path / "s" / "souhlas.json"


def test_bez_souhlasu_se_holocaust_cz_nezepta(web, souhlas, capsys):
    dotazy = web(obeti, MAUT)
    assert obeti.main(["hledej", "Smyšlený", "Jan", "1905"]) == obeti.BEZ_SOUHLASU
    v = capsys.readouterr()
    assert all("mauthausen" in d[0] for d in dotazy) and "ukaž mu celé znění" in v.err.lower()
    assert "narozen 7.7.1905 in Lhota" in v.out and "1880" not in v.out and "arolsen-archives.org/en/search?s=Smy" in v.out
    assert obeti.main(["detail", obeti.HOLOCAUST + "obet/1-anna/"]) == obeti.BEZ_SOUHLASU


def test_zobrazeni_podminek_nic_nezapise(souhlas, capsys):
    obeti.main(["podminky"])
    assert "osobní odpovědnosti" in capsys.readouterr().out and not souhlas.exists() and not obeti.ma_souhlas()


def test_souhlas_plati_30_dni_a_jen_pro_toto_zneni(souhlas, monkeypatch):
    obeti.main(["podminky", "ano"])
    assert obeti.ma_souhlas()
    monkeypatch.setattr(obeti, "PODMINKY", "jiné")
    assert not obeti.ma_souhlas()
    monkeypatch.undo()
    monkeypatch.setattr(obeti, "SOUHLAS", str(souhlas))
    d = json.loads(souhlas.read_text(encoding="utf-8"))
    souhlas.write_text(json.dumps({**d, "cas": d["cas"] - obeti.PLATNOST - 1}), encoding="utf-8")
    assert not obeti.ma_souhlas()


def test_holocaust_cz_strany_a_pocet(web, souhlas):
    dotazy = web(obeti, VYPIS, VYPIS.replace("Anna", "Hana").replace("další", ""))
    osoby, pocet = obeti.holocaust("Smyšlená", "Anna", 1906)
    assert pocet == 1234 and [o.split(" | ")[0] for o in osoby] == ["Anna Smyšlená", "Hana Smyšlená"]
    assert dotazy[0][1]["searchDateBirthYear"] == 1906


def test_zmena_webu_neni_nikdo_nenalezen(web, souhlas, capsys):
    web(obeti, "<html>údržba</html>")
    assert obeti.holocaust("X", "", None) == (None, 0) and obeti.mauthausen("X", "", None) == (None, 0)
    obeti.hledej("X")
    assert "vypadá jinak" in capsys.readouterr().out


def test_koho_hledat():
    o = lambda n, y, *f: dict(n=n, y=y, f=list(f), st="fam")
    P = {1: o("Dítě Živé", "* 2015"), 2: o("Otec Živý", "* 1980"), 4: o("Děd Válečný", "1899–1943", "* 1899 Lhota", "† 1943"),
         5: o("Bába Poválečná", "1901–1980"), 8: o("Praděd Neznámý", "* 1870", "* 1870 Lhota"), 9: o("Prabába Dávná", "* 1840"), 10: o("?", "")}
    SIDE = [{"k": 8, "n": "Karel (1902–1944)", "t": "bratr"}, {"k": 4, "n": "Eva (* 1950)", "t": "dcera"}, {"k": 8, "n": "Jan (1902–1970)", "t": "bratr"}]
    kdo = [x[1] for x in obeti.kandidati(P, SIDE, {})]
    assert kdo == ["Děd Válečný", "Praděd Neznámý", "Karel (1902–1944)"]


def test_detail_jen_z_teto_databaze(web, souhlas):
    obeti.main(["podminky", "ano"])
    dotazy = web(obeti, "")
    for zlo in ("https://zly.example/databaze-obeti/obet/1/", obeti.HOLOCAUST + "obet/../../admin", "1"):
        with pytest.raises(SystemExit):
            obeti.detail(zlo)
    assert not dotazy


# ---------- Brno ----------

def vysledek(html):
    return json.dumps({"html": {"search-results": html}})


def test_brno(web, capsys):
    web(brno, vysledek('nalezeno 40 odkazů <a href="?acc=profil-osobnosti&load=15" title="x">Karel Smyšlený</a> <p>kovář, ((Lhota|ve Lhotě))</p>'))
    assert brno.hledej("kovář") == 0
    out = capsys.readouterr().out
    assert "osobnosti | Karel Smyšlený | kovář, Lhota |" in out and "celkem 40" in out
    web(brno, vysledek("nalezeno 0 odkazů"))
    assert brno.hledej("x") == 1
    web(brno, "<html>")
    with pytest.raises(SystemExit, match="jinak"):
        brno.hledej("x")
    with pytest.raises(SystemExit):
        brno.heslo("https://zly.example/?acc=profil-osobnosti&load=1")


def test_nastroje_maji_brzdu():
    for f in ("zayt", "obeti", "brno"):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, f + ".py")], capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 1 and "Použití" in r.stderr
        assert "slusne" in open(os.path.join(TOOLS, f + ".py"), encoding="utf-8").read()


@pytest.mark.parametrize("otoceni, ulozeny", [(0, (0, 0, .25, .5)), (90, (0, .75, .5, 1)), (180, (.75, .5, 1, 1)), (270, (.5, 0, 1, .25))])
def test_zayt_vyrez_plati_na_otocenem_snimku(otoceni, ulozeny):
    assert zayt.pred_otocenim((0, 0, .25, .5), otoceni) == ulozeny
