"""Co hledat dál (tools/dalsi.py): pořadí cílů, okna let, tvary jmen a dotazy do indexů. Vymyšlená rodina."""
import copy, datetime, json, os, re, shutil, subprocess, sys, urllib.parse

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")

P = {1: dict(n="Eva Dubinová", y="* 1985", st="fam", sex="F", f=[], note="Žijící – údaje jen základní."),
     2: dict(n="Karel Dubina", y="1890–1960", st="doc", f=["* 3. 5. 1890 Lhota čp. 12", "× 1915 Lhota, Anna Vaňková"], r=["n2"]),
     3: dict(n="Anna Vaňková", y="1894–1970", st="doc", f=["* 1. 2. 1894 Lhota"], r=["n3"]),
     4: dict(n="Josef Dubina", y="", st="prob", f=["sedlák ve Lhotě čp. 12 (1888)"], note="Psáno „Dubinna“ (?)."),
     5: dict(n="Marie Horecká", y="1868–1920", st="doc", f=["* 1868 Lhota", "× 1889 Lhota, Josef Dubina"], r=["n5", "o5"]),
     6: dict(n="Václav Vaněk", y="", st="doc", f=[], r=["n3"]),
     7: dict(n="matka neuvedena", y="", st="unk", f=[]),
     8: dict(n="Matěj Dubina", y="", st="doc", f=[], r=[]),
     9: dict(n="Rozina Malá", y="", st="doc", f=[]),
     10: dict(n="Jiří Horecký", y="", st="doc", f=[], r=["n5"])}
ZAZNAMY = [dict(klic="n2", druh="N", datum="3. 5. 1890", svazek="a"), dict(klic="n3", druh="N", datum="1. 2. 1894", svazek="a"),
           dict(klic="n5", druh="N", datum="1868", svazek="a"), dict(klic="o5", druh="O", datum="1889", svazek="a")]
PREPISY = {"n5": {"orig": "[Otec] Georg Horetzky, Bauer; [Matka] Maria Wihanek"}}
DENIK = ("| # | datum | zdroj | rozsah | hledáno | výsledek | citace |\n|---|---|---|---|---|---|---|\n"
         "| 1 | 2026-12-01 | N Lhota, sn. 4 | 1860–1870 | křest 4 Josefa | NENALEZENO-DOKLAD: nic | — |\n"
         "| 2 | 2026-12-02 | N Lhota, sn. 10 | 4. 10. 1868 | 10 | NALEZENO: otec | — |\n"
         "| 3 | 2026-12-03 | O Lhota | 1850 | Matěj Dubina | STOPA: kmotr | — |\n")


def projekt(tmp_path, osoby=P, same=None, side=(), archiv="Zemský archiv v Opavě"):
    if not (tmp_path / "tools").exists():
        shutil.copytree(TOOLS, tmp_path / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        (tmp_path / "data").mkdir()
    zapis = lambda jm, x: (tmp_path / "data" / jm).write_text(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False), encoding="utf-8")
    zapis("osoby.py", f"P = {osoby!r}\nSIDE = {list(side)!r}\nSAME = {same or {}!r}\n")
    zapis("zaznamy.json", ZAZNAMY)
    zapis("prepisy.json", PREPISY)
    zapis("svazky.json", {"a": {"archiv": archiv, "svazek": "N Lhota"}})
    zapis("mista.json", {"Lhota": {"re": "Lhot", "lat": 49, "lon": 15}})
    zapis("research_log.md", DENIK)


def spust(tmp_path, *a):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(tmp_path / "tools" / "dalsi.py"), *a],
                       capture_output=True, text=True, encoding="utf-8", cwd=tmp_path)
    assert "Traceback" not in r.stderr, r.stderr
    return r


@pytest.fixture
def d(tmp_path):
    projekt(tmp_path)
    return tmp_path


def test_nejista_vazba_je_prvni_a_nad_ni_se_nehleda(d):
    out = spust(d).stdout
    slabe, konce = out.split("Kde strom končí")
    assert "1 nejistých vazeb, stojí na nich 3 " in slabe          # 4 a nad ním 8 a 9
    assert "1. 4 Josef Dubina [prob]: padlo by s ním i 2 předků" in slabe
    assert "8 Matěj" not in konce and "9 Rozina" not in konce and "Dalším 2 předkům" in konce
    assert "1. 5 Marie Horecká (1868–1920) [doc]: chybí matka" in konce and "2. 6 Václav Vaněk" in konce and "10 Jiří Horecký" in konce
    assert "Karel Dubina (1890–1960) [doc]: chybí" not in out        # má oba rodiče
    assert "7 matka neuvedena" not in out and "Eva" not in out       # zástupná a žijící osoba nejsou cíl


def test_udaj_rodiny_bez_zapisu_je_slaba_vazba(tmp_path):
    """Jen u mrtvých narozených před víc než 100 lety; domácí doklad v „r“ vazbu drží."""
    letos = datetime.date.today().year
    osoby = {1: P[1], 2: dict(n="Karel Dubina", y=f"{letos - 95}–{letos - 20}", st="fam", f=[]), 3: dict(n="Anna Vaňková", y=f"* {letos - 90}", st="fam", f=[]),
             4: dict(n="Josef Dubina", y=f"{letos - 130}–{letos - 60}", st="fam", f=[]), 5: dict(n="Marie Horecká", y=f"{letos - 125}–{letos - 50}", st="fam", f=[], r=["n5"]),
             8: dict(n="Matěj Dubina", y="", st="doc", f=[]), 10: dict(n="Jiří Horecký", y="", st="doc", f=[])}
    projekt(tmp_path, osoby)
    slabe, konce = spust(tmp_path).stdout.split("Kde strom končí")
    assert "1 nejistých vazeb, stojí na nich 2 " in slabe and "1. 4 Josef Dubina" in slabe
    assert "předků bez zapsaného rodiče" in konce and "10 Jiří Horecký" in konce and "8 Matěj" not in konce


def test_krestni_jmena_do_indexu():
    """Jméno jde do indexu v podobě, kterou píší německé a latinské zápisy; co sedí po odstranění háčků, v tabulce není."""
    ceka = {"Anežka": "Agnes", "Ludmila": "Ludmilla", "Lidmila": "Ludmilla", "Vincenc": "Vincenz", "Zuzana": "Susanna", "Petr": "Peter",
            "Jindřich": "Heinrich", "Bedřich": "Friedrich", "Vilém": "Wilhelm", "Michal": "Michael", "Řehoř": "Gregor", "Cecílie": "Cäcilia",
            "Jan Nepomuk": "Johann", "Anna": "Anna", "Martin": "Martin", "Veronika": "Veronika", "Magdaléna": "Magdalena",
            "Karolína": "Karolina", "Uršula": "Ursula", "Marina": "Marina", "Augustin": "Augustin"}
    kod = "import json, sys; sys.path.insert(0, sys.argv[1]); import dalsi; print(json.dumps({j: dalsi.krestni_uredne(j) for j in sys.argv[2:]}))"
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", kod, TOOLS, *ceka], capture_output=True, text=True, encoding="utf-8", check=True)
    assert json.loads(r.stdout) == ceka


def test_vetev_a_pocet(d):
    out = spust(d, "--vetev", "3").stdout
    assert "Václav Vaněk" in out and "Josef Dubina" not in out
    assert "(a dalších 2; --pocet N)" in spust(d, "--pocet", "1").stdout


def test_pevna_cesta_pres_same_staci(tmp_path):
    """Předek, ke kterému vede i pevná cesta, není zmrazený nejistou vazbou na té druhé."""
    osoby = copy.deepcopy(P)
    osoby[12] = dict(n="Matěj Dubina", y="", st="doc", f=[])
    projekt(tmp_path, osoby, same={12: 8})
    konce = spust(tmp_path).stdout.split("Kde strom končí")[1]
    assert "8 Matěj Dubina" in konce


def test_okna_let_a_uz_precteny_zapis(d):
    out = spust(d, "4").stdout
    kroky = out.split("v tomto pořadí:")[1].split("Příjmení")[0]
    assert "křest dítěte 2" not in kroky                              # n2 je jeho vlastní křest
    assert "1. sňatek dítěte 2 Karel Dubina 1915 (datum znáš, zápis v datech není)" in kroky
    assert re.search(r"křest 1839–1873 \(podle sňatku a dítěte \(2\) a řemesla\)", kroky)  # otec 16–65 let, sedlák už 1888
    assert "sňatek 1889" not in out                                   # o5 cituje jeho žena


def test_zapis_ditete_neni_zapis_rodice(d):
    """Václav cituje jen křest dcery: jeho vlastní křest a sňatek se dál hledají."""
    kroky = spust(d, "6").stdout
    assert "sňatek 1859–1909" in kroky and "křest 1829–1878" in kroky


def test_tvary_jmena_a_odkazy(d):
    out = spust(d, "10").stdout
    assert "Příjmení v zápisech rodiny: Horetzky" in out and "Wihanek" not in out.split("Dřívější")[0]
    assert "f.collectionId=1804263&q.givenName=Georg&q.surname=Horetzky" in out and "pmgenealogie" not in out
    assert "Dubinna" in spust(d, "4").stdout


@pytest.mark.parametrize("muz, zena, zapsano, muzi, zeny", [
    ("Josef Nováček", "Marie Nováčková", "syn Jana Nováčka", "Nováček", "Nováček"),                       # pohyblivé e
    ("Josef Němec", "Marie Němcová", "syn Jana Němce", "Němec", "Němec"),
    ("Josef Svoboda", "Marie Svobodová", "syn Jana Svobody, Svobodu", "Svoboda", "Svoboda"),
    ("Josef Dvořák", "Marie Dvořáková", "Anna Dvořáková, vdova", "Dvořák", "Dvořák"),                     # žena v zápisu muže
    ("Josef Pokorný", "Marie Pokorná", "syn Jana Pokorného a Anny Pokorné", "Pokorný", "Pokorný"),
    ("Josef Nováček", "Marie Nováčková", "Nowaczka, Nowaczka, Jan Nowaczek", "Nowaczek", "Nowaczek"),     # skloněný je i starý pravopis
    ("Josef Nováček", "Marie Nováčková", "syn Jana Nowaczka", "Nowaczek", "Nowaczek"),
    ("Josef Růžička", "Marie Růžičková", "Ružiczky, Ružiczka", "Ružiczka", "Ružiczka"),
    ("Josef Malina", "Marie Malinová", "Jan k Malině, Maline", "Malina", "Malina"),
    ("Josef Kučera", "Marie Kučerová", "Joseph Kučera", "Kučera", "Kučera"),                              # psáno jako dnes, ne odhad Kuczera
    ("Josef Šulc", "Marie Šulcová", "Johann Schulze", "Schulze", "Schulze"),                              # německé -e není pád
    ("Josef Beneš", "Marie Benešová", "Johann Beneſch", "Benesch", "Benesch"),
    ("Josef Kryštof", "Marie Kryštofová", "Jan Kryštof, syn Jana Kryštofa", "Kryštof", "Kryštof")])        # příjmení je i křestní jméno
def test_do_indexu_jde_prvni_pad(tmp_path, muz, zena, zapsano, muzi, zeny):
    """V českých zápisech stojí otec ve 2. pádě („syn Jana Nováčka“); index vede příjmení v 1. pádě."""
    projekt(tmp_path, {4: dict(n=muz, y="1840–1900", st="doc", f=[], r=["n2"]), 9: dict(n=zena, y="1840–1900", st="doc", f=[], r=["n2"]),
                       18: dict(n=muz, y="", st="doc", f=[])})
    (tmp_path / "data" / "prepisy.json").write_text(json.dumps({"n2": {"orig": zapsano}}), encoding="utf-8")
    for k, ceka in (("4", muzi), ("9", zeny)):
        dotazy = [l for l in spust(tmp_path, k).stdout.splitlines() if "familysearch" in l and "pod příjmením" not in l]
        assert dotazy and {urllib.parse.parse_qs(l.split("?", 1)[1])["q.surname"][0] for l in dotazy} == {ceka}


@pytest.mark.parametrize("zena, zapsano, ceka", [
    ("Marie Růžičková", "Tochter des Ružiczka", "Ružiczka"), ("Marie Svobodová", "dcera Jana Svobody, Svoboda", "Svoboda"),
    ("Marie Kubátová", "dcera Jana Kubáta, Kubát", "Kubát"), ("Marie Nováčková", "dcera Jana Nováčka", "Nováč*k*"),
    ("Marie Svobodová", "dcera Jana Svobody", "Svobod*")])
def test_zena_bez_muze_v_datech(tmp_path, zena, zapsano, ceka):
    """Mužský tvar data neznají: -a může být 1. pád (Svoboda) i 2. (Kubáta), hvězdička najde obojí."""
    projekt(tmp_path, {9: dict(n=zena, y="1840–1900", st="doc", f=[], r=["n2"])})
    (tmp_path / "data" / "prepisy.json").write_text(json.dumps({"n2": {"orig": zapsano}}), encoding="utf-8")
    dotazy = [l for l in spust(tmp_path, "9").stdout.splitlines() if "familysearch" in l]
    assert dotazy and {urllib.parse.parse_qs(l.split("?", 1)[1])["q.surname"][0] for l in dotazy} == {ceka}


def test_krest_se_hleda_i_podle_rodicu(d):
    out = spust(d, "4").stdout                                          # křest dítěte 2 už je přečtený, hledá se křest 4, rodiče 8 a 9
    krest = next(l for l in out.splitlines() if "FamilySearch (" in l and "birthLikeDate" in l)
    assert "q.fatherGivenName=Mathias" in krest and "q.motherGivenName=Rosina" in krest
    deti = next(l for l in out.splitlines() if "všechny děti těch rodičů" in l)
    assert "q.givenName" not in deti and "q.surname" in deti
    rok = lambda l: [int(x) for x in re.findall(r"birthLikeDate\.(?:from|to)=(\d+)", l)]
    assert rok(deti)[0] < rok(krest)[0] and rok(deti)[1] > rok(krest)[1]
    assert "všechny děti" not in spust(d, "10").stdout                  # jeho rodiče data neznají


def test_snatek_podle_partnera_a_deti_otce(d):
    """Bez typu zápisu vrací index u sňatku křty dětí; děti otce se hledají bez jména matky, ať je vidět i jiná manželka."""
    odkaz = lambda osoba, co: next((l for l in spust(d, osoba).stdout.splitlines() if co in l and "familysearch" in l), "")
    snatek = odkaz("8", "marriageLikeDate")
    assert "q.givenName=Mathias&q.surname=Dubina" in snatek and "f.recordType=1" in snatek and "q.spouseGivenName=Rosina" in snatek
    assert "recordType" not in odkaz("8", "birthLikeDate") and "spouse" not in odkaz("8", "birthLikeDate")
    muz, zena = odkaz("8", "děti otce"), odkaz("9", "děti otce")
    for l in (muz, zena):                                               # z karty muže i ženy tentýž otec
        assert "q.surname=Dubina&q.fatherGivenName=Mathias" in l and "motherGivenName" not in l and "q.givenName" not in l
    assert "q.givenName=Rosina" in odkaz("9", "marriageLikeDate") and "q.spouseGivenName=Mathias" in odkaz("9", "marriageLikeDate")
    assert "děti otce" not in spust(d, "4").stdout                      # sňatek dítěte 2 je zapsaný rokem
    assert "spouseGivenName" not in odkaz("6", "marriageLikeDate")      # 7 „matka neuvedena“ jméno nemá


def test_umrti_jen_mezi_pohrby_a_hlavni_osoba(d, tmp_path):
    """Bez typu vrací index u úmrtí samé křty; „hlavní osoba“ u sňatku by skryla nevěsty."""
    osoby = copy.deepcopy(P)
    osoby[8]["y"] = "1800–1867"
    projekt(tmp_path, osoby)
    radky = [l for k in ("8", "9", "4") for l in spust(tmp_path, k).stdout.splitlines() if "familysearch" in l]
    umrti, snatky = [l for l in radky if "deathLikeDate" in l], [l for l in radky if "marriageLikeDate" in l]
    ostatni = [l for l in radky if "birthLikeDate" in l]
    assert umrti and snatky and any("děti" in l for l in ostatni)
    assert all("f.recordType=2" in l and "q.isPrincipal=true" in l for l in umrti)
    assert all("isPrincipal" not in l and "f.recordType=1" in l for l in snatky)
    assert all("q.isPrincipal=true" in l and "recordType" not in l for l in ostatni)


def test_vdana_zena_je_mezi_pohrby_pod_prijmenim_muze(tmp_path):
    umrti = lambda k: [l.strip() for l in spust(tmp_path, k).stdout.splitlines() if "deathLikeDate" in l or "/Death?" in l]
    osoby = copy.deepcopy(P)
    osoby[9]["y"] = "1805–1870"
    projekt(tmp_path, osoby)
    muz, rodne = umrti("9")
    assert "pod příjmením muže" in muz and "q.givenName=Rosina&q.surname=Dubina" in muz
    assert "pod rodným" in rodne and "q.surname=Maly" in rodne
    projekt(tmp_path, osoby, archiv="Moravský zemský archiv v Brně – Sbírka matrik")
    muz, rodne = umrti("9")
    assert "SearchString=Dubin%25" in muz and "SearchString2=Rozina" in muz and "SearchString=Mal%25" in rodne
    for manzel in ("otec neuveden", "?", "Matěj N.", "N. N.", "neznámý otec"):
        osoby[8] = dict(n=manzel, y="", st="unk", f=[])
        projekt(tmp_path, osoby)
        assert len(umrti("9")) == 1 and "q.surname=Maly" in umrti("9")[0]
    osoby[9]["y"], osoby[8] = "1940–2010", dict(n="Matěj Dubina", y="* 1938", st="doc", f=[], note="Žijící")
    projekt(tmp_path, osoby)
    assert all("Dubina" not in l for l in umrti("9"))


def test_zijici_a_neznama_jmena_nejdou_do_dotazu(tmp_path):
    osoby = copy.deepcopy(P)
    osoby[4] = dict(n="Josef Dubina", y="* 1935", st="doc", f=[], note="Žijící")
    osoby[5] = dict(n="Marie Horecká", y="1937–2015", st="doc", f=[])
    projekt(tmp_path, osoby)
    out = spust(tmp_path, "5").stdout
    assert "marriageLikeDate" in out and "Joseph" not in out and "děti otce" not in out
    osoby[4] = dict(n="Josef Dubina", y="1935–2010", st="doc", f=[])       # zemřel, děti ale můžou žít
    projekt(tmp_path, osoby)
    assert "děti otce" not in spust(tmp_path, "4").stdout
    for jmeno in ("N. Malá", "? Malá", "Malíková", "neznámá", "N. N."):
        osoby = copy.deepcopy(P)
        osoby[9]["n"] = jmeno
        projekt(tmp_path, osoby)
        assert "spouseGivenName" not in spust(tmp_path, "8").stdout, jmeno


@pytest.mark.parametrize("snatky, s_partnerem", [
    ([], True), (["× před 1860 Lhota, Rozina Malá"], True), (["× před 1860 Lhota, Anna Horká"], False),
    (["× před 1850 Lhota, Anna Horká", "× před 1860 Lhota, Rozina Malá"], False)])
def test_partner_nesmi_zakryt_jiny_snatek(tmp_path, snatky, s_partnerem):
    osoby = copy.deepcopy(P)
    osoby[8]["f"] = snatky
    projekt(tmp_path, osoby)
    snatek = next(l for l in spust(tmp_path, "8").stdout.splitlines() if "marriageLikeDate" in l)
    assert ("q.spouseGivenName=Rosina" in snatek) is s_partnerem and "f.recordType=1" in snatek


def test_index_podle_archivu(tmp_path):
    projekt(tmp_path, archiv="Moravský zemský archiv v Brně – Sbírka matrik")
    out = spust(tmp_path, "6").stdout
    assert "https://pmgenealogie.cz/Marriage?SearchString=Van%C4%9Bk%25" in out and "familysearch" not in out
    projekt(tmp_path, archiv="Štátny archív v Žiline")
    assert "f.collectionId=1554443" in spust(tmp_path, "6").stdout


def test_denik_jen_podle_sloupce_hledano(d):
    assert "1× v deníku, naposledy č. 1 (2026-12-01, NENALEZENO-DOKLAD)" in spust(d, "4").stdout
    assert "1× v deníku, naposledy č. 2 (" in spust(d, "10").stdout    # ne datum 4. 10. ani snímek 10
    assert "naposledy č. 3 (2026-12-03, STOPA)" in spust(d, "8").stdout


def test_jmenovci_jen_soucasnici(tmp_path):
    side = [dict(k=8, n="Josef Dubina (1850–1910)", t="Bratr."), dict(k=8, n="Josef Dubina (1700–1760)", t="Dávný."),
            dict(k=2, n="Josef Dubina (* 1990)", t="Žijící.")]
    projekt(tmp_path, side=side)
    out = spust(tmp_path, "4").stdout
    assert "Josef Dubina (1850–1910) (u předka 8)" in out and "1700" not in out and "1990" not in out


def test_zijici_s_nejistym_stavem_neni_cil(tmp_path):
    osoby = copy.deepcopy(P)
    osoby[3] = dict(n="Anna Vaňková", y="* 1968", st="mh", f=[])
    osoby[6]["y"] = "1935–1999"                                        # jinak by po dceři mohl žít i on
    projekt(tmp_path, osoby)
    out = spust(tmp_path).stdout
    assert "Anna Vaňková" not in out and "6 Václav Vaněk" in out


def test_prijmeni_zeny_podle_otce_a_ne_krestni_jmeno(tmp_path):
    osoby = copy.deepcopy(P)
    osoby[10] = dict(n="Jiří Král", y="", st="doc", f=[], r=["n5"])
    projekt(tmp_path, osoby)
    (tmp_path / "data" / "prepisy.json").write_text(json.dumps({"n5": {"orig": "Vater Karl, Karl Kral, manž. Královi, Jiříku Králu"}}), encoding="utf-8")
    sys.path.insert(0, str(tmp_path / "tools"))
    try:
        import dalsi
        pr = dalsi.Projekt()
        pr.S = dalsi.Strom({"P": osoby})
        assert dalsi.muzsky(pr.S, 3) == "Vaněk"
        assert dalsi.psano(pr.S, 10, pr.prepisy) == ["Kral"]
        bez_otce = dalsi.Strom({"P": {2: P[2], 3: P[3], 5: dict(n="Eva Němcová", y="", st="doc", f=[])}})
        assert dalsi.muzsky(bez_otce, 3) == "Vaň*k*" and dalsi.muzsky(bez_otce, 5) == "Něm*c*"
        cizi = dalsi.Strom({"P": {2: dict(n="Jan Mužík", y="", st="doc", f=[]), 5: dict(n="Eva Mašková", y="", st="doc", f=[]),
                                  6: dict(n="Petr Němec", y="", st="doc", f=[]), 9: dict(n="Ida Němcová", y="", st="doc", f=[])}})
        assert dalsi.muzsky(cizi, 5) == "Maš*k*" and dalsi.muzsky(cizi, 9) == "Němec"
        assert "SearchString=Va%C5%88%25" in dalsi.odkaz_pm(bez_otce, 3, "N", (1890, 1895), "Lhota")
    finally:
        sys.path.pop(0)


@pytest.mark.parametrize("hledano, koho", [
    ("snímek 4", set()), ("sn. 3, 4, 5", set()), ("č. 4", set()), ("3 roky", set()), ("4. 5. 1868", set()), ("čp. 4", set()),
    ("rodiče 4/5", {4, 5}), ("rodiče (4 × 5)", {4, 5}), ("křest Marie Horecké (5)", {5}), ("4, 5, 6", {4, 5, 6}),
    ("rodiče 8, 9.", {8, 9}), ("sňatek osoby 5. Nic.", {5}), ("5. května 1868", set()), ("4. generace", set()), ("Anna Vaňkovánek", set())])
def test_denik_cisla(d, hledano, koho):
    sys.path.insert(0, str(d / "tools"))
    try:
        import dalsi
        radek = ["", "9", "2026-12-01", "N Lhota", "", hledano, "NENALEZENO", ""]
        assert {k for k in range(2, 11) if dalsi.denik(k, P[k]["n"], [radek])} == koho
    finally:
        sys.path.pop(0)


def test_remeslo_dokazuje_dospelost_jen_vlastnim_rokem(d):
    sys.path.insert(0, str(d / "tools"))
    try:
        import dalsi
        rok = lambda *f: dalsi.prvni_zminka({"f": list(f)})
        assert rok("sedlák v Lhotě čp. 7 (1860), grunt rod drží od 1654") == 1860 and rok("1869 hospodář v čp. 16") == 1869
        assert rok("syn sedláka (1850)") is None and rok("sedlák, grunt od 1654") is None and rok("kovář (1863, 1867)") == 1863
    finally:
        sys.path.pop(0)


def test_vetev_pres_same(tmp_path):
    osoby = copy.deepcopy(P)
    osoby[16] = dict(n="Tomáš Dubina", y="", st="doc", f=[])
    osoby[4]["st"] = "doc"
    projekt(tmp_path, osoby, same={12: 8})
    assert "16 Tomáš Dubina" in spust(tmp_path, "--vetev", "3").stdout


def test_snatek_zapsany_jen_u_partnera(tmp_path):
    """Sňatek 5 × 4 je u ženy i se zápisem: u muže se podruhé nehledá."""
    osoby = copy.deepcopy(P)
    osoby[4]["st"] = "doc"
    osoby[4]["r"] = ["o5"]
    projekt(tmp_path, osoby)
    assert "sňatek" not in spust(tmp_path, "5").stdout.split("v tomto pořadí:")[1].split("Příjmení")[0]
    out = spust(tmp_path, "8").stdout + "\n".join(spust(tmp_path, "4").stdout.split("v tomto pořadí:")[1:]).split("Příjmení")[0]
    assert "sňatek 1889" not in out


def test_snatek_vdovy_s_jinym_neni_jeho(tmp_path):
    projekt(tmp_path)
    sys.path.insert(0, str(tmp_path / "tools"))
    try:
        import dalsi
        lide = {4: dict(n="Jan Dubina", y="* 1880", st="doc", f=["* 1880 Lhota"]), 8: dict(n="Matěj Dubina", y="† 1898", st="doc", f=["† 1898 Lhota"]),
                9: dict(n="Anna Horká", y="", st="doc", f=["× 1900 Lhota, Karel Jiný, vdova"], r=["o1"])}
        zaznamy = {"o1": {"druh": "O", "datum": "1900"}}
        S = dalsi.Strom({"P": lide})
        assert dalsi.snatky_osoby(S, 8) == [] and not dalsi.ma_zapis(S, 8, "O", zaznamy)
        lide[9]["f"] = ["× 1879 Lhota, Matěj Dubina"]
        zaznamy["o1"]["datum"] = "1879"
        S = dalsi.Strom({"P": lide})
        assert dalsi.snatky_osoby(S, 8) and dalsi.ma_zapis(S, 8, "O", zaznamy)
    finally:
        sys.path.pop(0)


def test_spatne_pouziti_a_zijici(d):
    assert "může žít" in spust(d, "1").stderr
    for a in (["99"], ["7"], ["--vetev"], ["--vetev", "99"], ["cokoli"]):
        assert spust(d, *a).returncode == 1
    assert "Co hledat dál" in spust(d, "--help").stdout


def test_rozsah_2_pary_leta_a_prohledano(d):
    osoby = copy.deepcopy(P)
    osoby[4].update(st="doc", y="1860–1899", f=["* 1860 Lhota", "† 1899 Lhota"])
    projekt(d, osoby)
    data = d / "data" / "osoby.py"
    zaklad = data.read_text(encoding="utf-8")
    out = spust(d, "--sourozenci").stdout
    assert "4 Josef Dubina + 5 Marie Horecká: křty 1889–1900" in out      # od sňatku do roku po smrti otce
    assert "2 Karel Dubina + 3" not in out                                 # děti žijícího páru se nehledají
    kin = 'SOUROZENCI = {"jan": dict(n="Jan Dubina", sex="M", rodice=[4, 5], vazba="doc", nar="1892", um="1950")}\n'
    data.write_text(zaklad + kin + 'PROHLEDANO = {(4, 5): "1889–1893, 1895"}\n', encoding="utf-8")
    out = spust(d, "--sourozenci").stdout
    assert "křty 1894, 1896–1900" in out and "sourozenců zatím 1" in out
    data.write_text(zaklad + kin + 'PROHLEDANO = {(4, 5): "1880–1910"}\n', encoding="utf-8")
    out = spust(d, "--sourozenci").stdout
    assert "4 Josef Dubina + 5" not in out and "Prošlých párů: 1" in out


def test_rozsah_2_nehleda_nad_nejistou_vazbou(d):
    out = spust(d, "--sourozenci").stdout
    assert "8 Matěj Dubina" not in out and "4 Josef Dubina" not in out and "vede nejistá vazba" in out


def test_rozsah_3_jen_dospeli_bez_deti(d):
    data = d / "data" / "osoby.py"
    zaklad = data.read_text(encoding="utf-8")
    kin = ('dict(n="{}", sex="M", rodice=[4, 5], vazba="doc", nar="{}", um="{}")')
    lide = {"jan": ("Jan", "1892", "1950"), "vit": ("Vít", "1893", "1895"), "ota": ("Ota", "1895", "1960"), "ivo": ("Ivo", "1897", "1970")}
    radek = "SOUROZENCI = {" + ", ".join(f'"{i}": {kin.format(*x)}' for i, x in lide.items()) \
        + ', "eva": dict(n="Eva", sex="F", rodice=["ota", None], vazba="doc", nar="1920", um="1990")}\n'
    data.write_text(zaklad + radek + 'PROHLEDANO = {("ivo", None): "1920–1930"}\n', encoding="utf-8")
    out = spust(d, "--deti-sourozencu").stdout
    assert "jan Jan: sňatek 1908–1942" in out and "Sourozenců k prohledání: 1. S dětmi nebo prošlých: 2" in out
    assert "vit" not in out                                                # zemřel jako dítě


def s_knihou(d, **svazky):
    (d / "data" / "svazky.json").write_text(json.dumps({i: {"archiv": "A", "svazek": s} for i, s in svazky.items()}, ensure_ascii=False), encoding="utf-8")


def test_kniha_ukaze_vsechny_cile_a_rody(d):
    s_knihou(d, k1="N, I-N Lhota 1840–1870, sign. Z IX 9 (fara Jinde)")
    out = spust(d, "--kniha", "k1").stdout
    assert "(N 1840–1870; Lhota): " in out
    assert "4 Josef Dubina: křest" in out and "naposledy č. 1 (2026-12-01, NENALEZENO-DOKLAD)" in out
    assert "5 Marie Horecká" not in out                                   # vlastní křest 1868 už cituje
    assert "8 Matěj" not in out and "9 Rozina" not in out                 # stojí nad nejistou vazbou
    assert "zapiš každý jejich řádek: " in out and "Dubina" in out.split("jejich řádek: ")[1] and "Horecký" in out.split("jejich řádek: ")[1]
    assert "Eva" not in out


def test_kniha_ktera_v_projektu_neni(d):
    out = spust(d, "--kniha", "O Lhota 1800–VII 1900", "--pocet", "1").stdout
    assert "(O 1800–1900; Lhota): " in out and "sňatek" in out and "křest 1" not in out and "--pocet N)" in out


@pytest.mark.parametrize("nazev, chybi", [("N Lhota od roku 1840", "chybí léta"), ("N Jinde 1840–1870", "není žádná obec"),
                                          ("N Jinde 1840–1870 (fara Lhota)", "není žádná obec")])
def test_kniha_rekne_co_v_nazvu_chybi(d, nazev, chybi):
    assert chybi in spust(d, "--kniha", nazev).stdout


@pytest.mark.parametrize("svazek, ceka", [
    ({"svazek": "Matrika zemřelých Lhota 1784–1900"}, {"Z": [[1784, 1900]]}),
    ({"svazek": "Oddaní Lhota 1784–1900, sign. N 5"}, {"O": [[1784, 1900]]}),
    ({"svazek": "NOZ Lhota 1784–1835"}, {"N": [[1784, 1835]], "O": [[1784, 1835]], "Z": [[1784, 1835]]}),
    ({"svazek": "N/O/Z Lhota 1784–1835"}, {"N": [[1784, 1835]], "O": [[1784, 1835]], "Z": [[1784, 1835]]}),
    ({"svazek": "Matriční kniha N Lhota 1784–1835"}, {"N": [[1784, 1835]]}),
    ({"svazek": "Lhota 1784–1835 N"}, {"N": [[1784, 1835]]}),
    ({"svazek": "N Lhota 1784–1800, O 1801–1850, Z 1801–1900"}, {"N": [[1784, 1800]], "O": [[1801, 1850]], "Z": [[1801, 1900]]}),
    ({"svazek": "N 1784–1800 Lhota; O 1801–1850; Z 1801–1900"}, {"N": [[1784, 1800]], "O": [[1801, 1850]], "Z": [[1801, 1900]]}),
    ({"svazek": "N Lhota 1784–1835 fara Jinde"}, {"N": [[1784, 1835]]}),
    ({"svazek": "N Lhota 1784–1835 (farnost Jinde)"}, {"N": [[1784, 1835]]}),
    ({"svazek": "N Lhota 1784–1800, 1820–1830, kniha 12 (fara Jinde; index O 1700–1900 = kniha 13)"}, {"N": [[1784, 1800], [1820, 1830]]}),
    ({"svazek": "Kniha z Lhoty", "roky": {"Z": "1840–1850"}}, {"Z": [[1840, 1850]]}),
    ({"svazek": "Gruntovní kniha Lhota 1740–1861"}, {})])
def test_druh_a_leta_knihy_z_nazvu(svazek, ceka):
    kod = ("import json, sys; sys.path.insert(0, sys.argv[1]); import dalsi; "
           "d, _, o = dalsi.popis_knihy(json.loads(sys.argv[2]), dalsi.Places({'Lhota': {'re': 'Lhot', 'lat': 1}, 'Jinde': {'lat': 1}})); print(json.dumps([d, o]))")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", kod, TOOLS, json.dumps(svazek)], capture_output=True, text=True, encoding="utf-8", check=True)
    assert json.loads(r.stdout) == [ceka, ["Lhota"]]


def test_kniha_bez_druhu_netvrdi_ze_nikdo(d):
    out = spust(d, "--kniha", "Gruntovní kniha Lhota 1740–1900").stdout
    assert "není druh knihy" in out and "nikoho" not in out and "Rody odtud" in out


def test_kniha_mimo_dobu_rodiny_a_bez_popisu(d):
    out = spust(d, "--kniha", "N Lhota 1600–1650").stdout
    assert "nikoho konkrétního" in out and "Rody odtud" not in out
    assert spust(d, "--kniha").returncode != 0


def test_rody_bez_hvezdicky_a_bez_neznamych(tmp_path):
    osoby = {**P, 9: dict(n="Rozina Jelínková", y="", st="doc", f=["* 1830 Lhota"]), 11: dict(n="Marie neznámá", y="", st="doc", f=["* 1835 Lhota"])}
    projekt(tmp_path, osoby)
    rody = spust(tmp_path, "--kniha", "N Lhota 1820–1870").stdout.split("jejich řádek: ")[1]
    assert "Jelín" in rody and "*" not in rody and "nezn" not in rody
