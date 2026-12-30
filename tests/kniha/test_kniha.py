"""Testy tištěné knihy: tools/sazba.py (typografie) a tools/kniha.py nad ukázkovou rodinou (jen HTML, bez prohlížeče).

Z kořene repozitáře:
  python3 -I tests/kniha/test_kniha.py
  (Windows: python -I -X utf8 tests/kniha/test_kniha.py)
Založí dočasný projekt s ukázkovými daty (novy_projekt.py --ukazka), knihu sestaví s --bez-pdf a kontroluje HTML.
"""
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILL = os.path.join(REPO, "skills", "rodokmen")
NBSP = "\u00a0"
vysledky = []


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


spec = importlib.util.spec_from_file_location("sazba", os.path.join(SKILL, "tools", "sazba.py"))
sazba = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sazba)

ok("předložka v", sazba.typo("bydlel v Holicích") == f"bydlel v{NBSP}Holicích")
ok("dvě předložky za sebou", sazba.typo("a v lese") == f"a{NBSP}v{NBSP}lese")
ok("datum", sazba.typo("14. 2. 1890") == f"14.{NBSP}2.{NBSP}1890")
ok("čp.", sazba.typo("čp. 112") == f"čp.{NBSP}112")
ok("rozsah let", sazba.typo("1850-1910") == "1850–1910")
ok("rozsah let s pomlčkou", sazba.typo("1850 - 1910") == f"1850{NBSP}– 1910")
ok("pomlčka ve větě zůstane", sazba.typo("kovář - a mlynář") == f"kovář{NBSP}– a{NBSP}mlynář")
ok("pomlčka ve větě na čárku", sazba.typo("kovář - a mlynář", carky=True) == f"kovář, a{NBSP}mlynář")
ok("uvozovky", sazba.typo('řekl "dost"') == "řekl „dost“")
ok("symbol narození", sazba.typo("* 1890 Holice") == f"*{NBSP}1890 Holice")
ok("inline kurzíva, ne hvězdička narození", sazba.inline("*Liber natorum*, * 1890") == f"<em>Liber natorum</em>, *{NBSP}1890")

spec = importlib.util.spec_from_file_location("kniha", os.path.join(SKILL, "tools", "kniha.py"))
kniha_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kniha_mod)
slova = ("rok", "roky", "let")
ok("skloňování let", [kniha_mod.sklon(n, slova) for n in (1, 3, 5, 12, 21, 22, 34, 112)] ==
   ["rok", "roky", "let", "let", "let", "roky", "roky", "let"])
jmena = ["Řehoř", "Rada", "Šimek", "Sedlák", "Chalupa", "Hora", "Cibulka", "Čech", "Žák", "Zeman", "Ábel"]
ok("české řazení (č, ch, ř, š, ž)", sorted(jmena, key=kniha_mod.sazba_klic) ==
   ["Ábel", "Cibulka", "Čech", "Hora", "Chalupa", "Rada", "Řehoř", "Sedlák", "Šimek", "Zeman", "Žák"])
ok("písmeno rejstříku Ch", kniha_mod.pismeno_abecedy("Chalupa") == "Ch" and kniha_mod.pismeno_abecedy("Ábel") == "A")
K_ = kniha_mod

# Život ve větách
Z_ = kniha_mod.zivot
OBCE = {"Holice": {"lat": 50.0, "lon": 16.0, "v": "v Holicích"}, "Býšť": {"lat": 50.1, "lon": 15.9}}
zivot = lambda f, muz=True, j="cs", **k: Z_.vety(f, muz, OBCE, j, **k)
ok("narození a křest", zivot(["* asi 1720 Býšť čp. 5", "pokřtěn 3. 4. 1720 Holice"]) == ["Narodil se asi v roce 1720 v obci Býšť čp. 5.", "Pokřtěn byl 3. dubna 1720 v Holicích."])
ok("úmrtí s věkem a příčinou", zivot(["* 5. 3. 1800 Holice", "† 4. 3. 1850 Holice, příčina: tyfus"], False)[1] == "Zemřela 4. března 1850 v Holicích ve věku 49 let. Příčina smrti: tyfus.")
ok("neurčité datum úmrtí", zivot(["† před 10/1787 Holice"]) == ["Zemřel před 10/1787 v Holicích."])
ok("povolání první a další", zivot(["kovář", "domkář (1748)"]) == ["Živil se jako kovář.", "V zápisech stojí i jako domkář (1748)."])
ok("rok a sloveso, trpný rod, cizí tvar", zivot(["1907 vyučil se u otce", "1911 odveden k pluku", "1920 člen rady", "vojenská služba: útvar 2100"]) ==
   ["Vojenská služba: útvar 2100.", "V roce 1907 se vyučil u otce.", "V roce 1911 byl odveden k pluku.", "V roce 1920: člen rady."])
ok("svatba u páru se u osoby neopakuje, druhá ano", zivot(["× 1800 Holice, Anna Malá", "× 1810 Holice, Eva Nová"], bez_svatby=1800) == ["Oženil se v roce 1810 v Holicích, nevěsta Eva Nová."])
ok("společná svatba jen z téhož roku", Z_.spolecna_svatba(["× 1800 Holice"], ["× 5. 6. 1800 Holice"], OBCE, "cs") == ("Vzali se 5. června 1800 v Holicích.", 1800)
   and Z_.spolecna_svatba(["× 1800 Holice"], ["× 1810 Holice"], OBCE, "cs") == ("", None))

# Co se u nás opakuje: výpočet nad smyšlenými lidmi
O_ = kniha_mod.opakuje
stejne = lambda n: n
ok("řada rodič → dítě je nejdelší a od nejstaršího", O_.retez([4, 8, 16, 5, 10, 3], stejne) == [16, 8, 4])
ok("řada bez návaznosti a kruh v datech", O_.retez([4, 5, 6], stejne) == [] and len(O_.retez([4, 8], lambda n: {16: 4}.get(n, n))) == 2)
ok("nejčastější smí být jeden nebo dva", O_.vedouci([("Jan", [1, 2, 3]), ("Josef", [4, 5, 6]), ("Karel", [7])]) == ["Jan", "Josef"]
   and O_.vedouci([("Jan", [1, 2])]) == [])
den = lambda y, m=None, d=None, q="exact": dict(y=y, q=q, **(dict(m=m, d=d) if m else {}))
ok("věk: den před osmdesátinami je 79", O_.vek(den(1800, 5, 2), den(1880, 5, 1)) == (79, True))
ok("věk jen z roků je o rok nejistý, z odhadu žádný", O_.pokolik(O_.vek(den(1800), den(1880))) == 79 and O_.vek(den(1800, q="approx"), den(1890)) is None)
ok("povolání z faktu", O_._povolani("rychtář a sedlák v Uhersku") == ["rychtář", "sedlák"] and O_._povolani("dcera kováře Jakuba") == [])
smrt = ["zápal plic", "zápal plic", "tyfus", "mrtvice", "stáří", "sebevražda", "cholera"]
lide = {n: dict(n=f"{'Jan' if n % 2 == 0 else 'Anna'} Malý", y="1800–1885", st="doc",
                f=["* 2. 5. 1800 Lhota", "† 3. 5. 1885 Lhota" + (f", příčina: {smrt[n - 8]}" if 8 <= n < 15 else "")]) for n in range(4, 32)}
lide[3] = dict(n="Anna Živá", y="* 1960", st="doc", f=["* 1960 Lhota", "příčina: tyfus"])
tm = O_.spocitej(sorted(lide), lide, {"Lhota": {"lat": 50.0, "lon": 15.0}}, {}, {}, {}, stejne)
ok("témata: jen ta, na která jsou údaje", set(tm) == {"jmena", "mista", "vek", "priciny"}, set(tm))
ok("příčiny úmrtí se nevynechávají", [(x, len(ns)) for x, ns in tm["priciny"]["sk"]][0] == ("zápal plic", 2)
   and "sebevražda" in {x for x, _ in tm["priciny"]["sk"]} and tm["priciny"]["znamych"] == 7)
ok("žijící se nepočítají", all(3 not in ns for x in ("muzi", "zeny") for _, ns in tm["jmena"][x]) and 3 not in tm["vek"]["veky"])
ok("málo dat: žádná kapitola", O_.spocitej([4, 5, 6], lide, {"Lhota": {"lat": 50.0, "lon": 15.0}}, {}, {}, {}, stejne) == {})


class Kn:   # malá náhrada za Kniha: jen to, co čtou testované funkce
    def __init__(self, dok, zijici=()):
        self.d = {"P": {n: {"n": f"Osoba {n}", "y": "* 1990" if n in zijici else "1890–1950", "f": []} for n in (4, 5, 6, 7)}, "DOK": dok}
        self.mnoz = set(self.d["P"])

    def kanon(self, n):
        return n


# Soubory pro knihaře: blok bez desek a předsádek, spadávka 3 mm, text jen jednou
try:
    import pymupdf
except ImportError:
    pymupdf = None
if pymupdf:
    with tempfile.TemporaryDirectory() as td:
        mm = 72 / 25.4
        cela = pymupdf.open()
        for i in range(8):
            strana = cela.new_page(width=210 * mm, height=260 * mm)
            strana.draw_rect(pymupdf.Rect(0, 0, 210 * mm, 259.9 * mm), color=None, fill=(.1, .1, .3))
            strana.insert_text((100, 300), f"strana {i + 1}", color=(1, 1, 1))
        cela.save(os.path.join(td, "k.pdf"))
        K_.knihar.vyrob(os.path.join(td, "k.pdf"), os.path.join(td, "t"), "Odkud pocházíme", "", None, os.path.join(SKILL, "template", "kniha", "pisma"))
        with pymupdf.open(os.path.join(td, "t", "blok.pdf")) as d, pymupdf.open(os.path.join(td, "t", "predsadky.pdf")) as v, pymupdf.open(os.path.join(td, "t", "razba.pdf")) as raz:
            r = d[0].trimbox
            ok("blok: bez desek a předsádek, ořez 210 × 260", len(d) == 4 and [round(x / mm) for x in (r.x0, r.y0, r.width, r.height)] == [3, 3, 210, 260], r)
            ok("blok: text v textu jen jednou", d[0].get_text().count("strana 3") == 1, d[0].get_text())
            px = d[0].get_pixmap()
            ok("blok: barva jde až na kraj spadávky", all(px.pixel(x, y)[2] < 120 for x in (1, px.width // 2, px.width - 2) for y in (1, px.height // 2, px.height - 2)))
            ok("předsádka přes dvě strany, kresba a název k ražbě", len(raz[0].get_drawings()) > 20 and round(v[0].trimbox.width / mm) == 420 and "Odkud pocházíme" in raz[0].get_text() and len(raz) == 2)
        ok("poptávka má počet stran a žádné jméno z rodiny", "blok 4 stran" in open(os.path.join(td, "t", "poptavka.txt"), encoding="utf-8").read())

puvodni, K_.zdroj_obrazku = K_.zdroj_obrazku, lambda m: None if "chybi" in m else m
DOK = [{"img": "foto_hrob_novakovi", "osoby": [4, 5]}, {"img": "foto_oslava", "osoby": [4, 5, 6]}, {"img": "foto_svatba", "osoby": [5, 4]},
       {"img": "foto_v_dilne", "osoby": [4]}, {"img": "Portrét_dedy", "osoby": [4]}, {"img": "krestni_list", "osoby": [4]},
       {"img": "foto_chybi", "osoby": [6]}, {"img": "foto_x", "popis": "Dům čp. 5", "osoby": [6]}]
img = lambda kn, os_: [x["img"] for x in K_.podoby(kn, os_)]
ok("společná fotka: právě ti dva, bez hrobu", img(Kn(DOK), [4, 5]) == ["foto_svatba"], img(Kn(DOK), [4, 5]))
ok("portrét má přednost, doklad není podoba", img(Kn(DOK), [4]) == ["Portrét_dedy", "foto_v_dilne"], img(Kn(DOK), [4]))
jina = [{"img": "foto_marie_domeckova", "popis": "Marie před domem. Rodinný doklad, archiv rodiny", "osoby": [4]},
        {"img": "foto_hřbitov", "osoby": [4]}, {"img": "foto_domu", "osoby": [4]}, {"img": "foto_y", "popis": "Hrob dědy", "osoby": [4]}, {}]
ok("příjmení a slovo v popisku fotku nevyřadí, hřbitov a dům ano", img(Kn(jina), [4]) == ["foto_marie_domeckova"], img(Kn(jina), [4]))
bez_dat = Kn(DOK)
bez_dat.d["P"][4]["y"] = ""
ok("osoba bez jediného data může žít: bez fotky", img(bez_dat, [4]) == [])
ok("hvězdička z markdownu bez lomítka", K_.inline(r"Jan (\* 1986), *kurzíva*, \*1990", None) == f"Jan (*{NBSP}1986), <em>kurzíva</em>, *1990",
   K_.inline(r"Jan (\* 1986), *kurzíva*, \*1990", None))
pribuzni = lambda t: [m.group(1) for m in K_.PRIBUZNI.finditer(t)]
ok("příbuzenská slova", len(pribuzni("Dědeček Jan, pradědečka, babička, děda, tátou, maminky, starý otec, prastarej mamy, mamince, maminčin, mamičce, mamku")) == 12,
   pribuzni("Dědeček Jan, pradědečka, babička, děda, tátou, maminky, starý otec, prastarej mamy, mamince, maminčin, mamičce, mamku"))
ok("jiná slova nejsou příbuzní", pribuzni("dědina, dědic, porodní bába, máme, mám, otec Jana, dedina, starý mlýn, matrika, tatarka") == [])
ok("jméno jen „?“", K_.krestni("?") == "")
ok("chybějící soubor a snímek domu se nepoužijí", img(Kn(DOK), [6]) == [])
ok("žijící bez fotky", img(Kn(DOK, zijici=(5,)), [4, 5]) == [] and img(Kn(DOK, zijici=(4,)), [4]) == [])
K_.zdroj_obrazku = puvodni
ok("iniciála jen u prvního odstavce", K_.iniciala("<h3>A</h3><p>Jan</p><p>Eva</p>") == '<h3>A</h3><p class="prvni inic">Jan</p><p>Eva</p>')
ok("otevřený rozsah = žije", kniha_mod.zije({"y": "1960–"}) and not kniha_mod.zije({"y": "1890–1944"}))

tmp = tempfile.mkdtemp(prefix="kniha_test_")
try:
    proj = os.path.join(tmp, "projekt")
    r = subprocess.run([sys.executable, "-I", os.path.join(SKILL, "tools", "novy_projekt.py"), proj, "--ukazka"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok("ukázkový projekt založen", r.returncode == 0, r.stdout[-400:] + r.stderr[-400:])
    ok("písma knihy v projektu", os.path.exists(os.path.join(proj, "kniha", "pisma", "Newsreader-Regular.ttf")))
    ok("kniha.py a sazba.py v tools/", all(os.path.exists(os.path.join(proj, "tools", f)) for f in ("kniha.py", "sazba.py")))
    kniha = [sys.executable, "-I", "-X", "utf8", os.path.join(proj, "tools", "kniha.py")]
    r = subprocess.run(kniha + ["init"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=proj)
    ok("init", r.returncode == 0 and os.path.exists(os.path.join(proj, "kniha", "varianty.json")), r.stderr[-400:])
    p = os.path.join(proj, "kniha", "varianty.json")
    konf = json.load(open(p, encoding="utf-8"))
    konf["varianty"]["hlavni"].update(jmeno="Petr Novák", genitiv="Petra", rod="m", podnazev="Novákovi a Kučerovi")
    konf["varianty"]["sk"] = dict(konf["varianty"]["hlavni"], jazyk="sk")
    json.dump(konf, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    r = subprocess.run(kniha + ["hlavni", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=proj)
    ok("sestavení HTML", r.returncode == 0, r.stdout[-600:] + r.stderr[-600:])
    h = open(os.path.join(proj, "kniha", "vystup", "hlavni", "kniha.html"), encoding="utf-8").read()
    for k in ("c-1", "k-nejblizsi", "p2", "p3", "k-strom", "k-tkanina", "c-2", "r8", "r15", "k-remesla", "k-opakuje", "k-zivoty", "c-3", "k-mapa",
              "k-doba", "k-prilohy", "k-seznam", "c-4", "x-otazky", "x-pribeh"):
        ok(f"kapitola {k}", h.count(f"QQ{k}QQ") == 1)
    ok("pořadí: rody, řemesla, kraj, rejstřík a na konec strany pro čtenáře",
       h.index("QQc-1QQ") < h.index("QQc-2QQ") < h.index("QQr15QQ") < h.index("QQk-remeslaQQ") < h.index("QQc-3QQ") < h.index("QQk-prilohyQQ") < h.index("QQc-4QQ"))
    ok("formát 210 × 260 mm, nic z A4", "size: 210mm 260mm" in h and "297" not in h[h.index("CSS") if "CSS" in h else 0:h.index("<body>")])
    rod8 = h[h.index("QQr8QQ"):h.index("QQr9QQ")]
    ok("příběh s rod: 8 je v kapitole Nováků a jinde už ne", len(re.findall(r"Kovář\sJakub\sa\sdům", h)) == 1)
    ok("kontext rodu: vztah ke čtenáři", re.search(r"Tohle\sje\srod\stvého\spradědečka\sJana,\statínka\stvého\sdědečka\sFrantiška", rod8))
    ok("kapitola rodu bez kódů archivu, snímků a řady majitelů", "SOA" not in rod8 and "Jejich" not in rod8 and "snímek" not in re.sub(r"Ukázkový.snímek", "", rod8))
    rem = h[h.index("QQk-remeslaQQ"):h.index("QQk-opakujeQQ")]
    ok("řemesla: nejdelší řada velká, ostatní s kresbou a lidmi", re.search(r"Kováři\sbyli\sv\srodině\sosm\spokolení", rem) and rem.count("<li><b>") == 8
       and rem.count('class="pr-pole"') >= 6 and rem.count('class="vineta"') == rem.count('class="pr-pole"') + 1)
    ok("řemesla: vzácná povolání větou, bez žijících", re.search(r"Byli\stu\si:.*rychtář", rem) and "Josef Novák" not in rem)
    zv = h[h.index("QQk-zivotyQQ"):h.index("QQc-3QQ")]
    ok("životy vedle sebe: čára na člověka, žijící nikde", 8 <= zv.count('class="ca-jm"') <= 44 and "Eva Dvořáková" not in zv and "Josef Novák" not in zv)
    opak = h[h.index("QQk-opakujeQQ"):h.index("QQk-zivotyQQ")]
    ok("co se opakuje: jména a rodiště, jeden vějíř", opak.count('class="op-svg"') == 1 and opak.count('class="op-t"') == 2 and re.search(r'<b class="op-b0">Jan</b>', opak))
    ok("žádný rok žijících v přehledech", not re.search(r"19(52|55|80)", re.sub(r"<svg.*?</svg>", "", opak, flags=re.S) + rem + re.sub(r"<path[^>]*>", "", zv)))
    ok("rodinné jméno Novákovi, bez Po meči a V číslech", "Novákovi" in h and "Po meči" not in h and "V číslech" not in h)
    ok("každý rod má vlastní výřez staré mapy", len(set(re.findall(r"img/stara_([\w-]+)\.jpg", h))) == 8)
    ok("mapa s reliéfem a nejvzdálenější dvojicí", '<image href="img/relief.jpg"' in h and re.search(r"Nejdál\sto\sk\ssobě\směli.*?\d+\skilometr", h))
    ok("časová osa", h.count('class="osa-u') >= 5)
    nejbl = h[h.index("QQk-nejblizsiQQ"):h.index("QQk-stromQQ")]
    ok("žijící rodiče v části I jen jménem", "Josef Novák" in nejbl and "1952" not in nejbl and "1955" not in nejbl)
    ok("statická písma z kniha/pisma (ne variabilní: Type3 v PDF)", "Newsreader-Regular.ttf" in h and "font-variation-settings" not in h)
    ok("zápis z kapitoly rodu se v rodinných listech neopakuje", all(h.count(x) == 1 for x in re.findall(r"img/z_[\w-]+\.jpg", h)))
    ok("prameny po archivech", h.count('class="pr-arch"') >= 1 and h.count("SOA Zámrsk") == 1)
    ok("společná fotka u rodičů i obou párů prarodičů, nikde prázdný rámeček", nejbl.count("kp-plna kp-listina") == 2 and "foto_ukazka_rodice" in nejbl
       and "ram-foto" not in h)
    ok("popisek fotky se ve zdrojích neopakuje", h.count("neznámí novomanželé") == 2, h.count("neznámí novomanželé"))
    ok("rodiče: kolikrát v knize vyprávějí", re.search(r"V.téhle.knize.vypráví.\w+krát", nejbl))
    strany_stromu = re.findall(r'<section class="strana mapa-str strom-str.*?</section>', h, re.S)
    ok("rodokmen: tátova a mámina strana", len(strany_stromu) == 2 and "František Novák" in strany_stromu[0] and "Karel Dvořák" in strany_stromu[1]
       and "Karel Dvořák" not in strany_stromu[0])
    velikosti = [float(x) / 0.3528 for x in re.findall(r'class="st-j"[^>]*font-size:([\d.]+)px', "".join(strany_stromu))]
    ok("rodokmen: jména předků aspoň 6 b.", len(velikosti) > 80 and min(velikosti) >= 6, velikosti and min(velikosti))
    ok("rodokmen: sourozenci podle věku, nejistý s otazníkem", re.search(r">Václav\s\(\?\)\sasi\s1914–1978<.*>Anna\s1920–1922<.*>Josef\s1923–1998<", strany_stromu[0], re.S))
    ok("rodokmen: žijící jen jménem", "Josef Novák" in strany_stromu[0] and "1952" not in strany_stromu[0] and "1955" not in strany_stromu[1])
    import kresby, vlakna, zivot as Zv
    ok("viněta podle povolání, jinak větev", [kresby.druh(x) for x in (["podkovář"], ["mlynář"], ["tkáč"], ["úředník", "sedlák"], ["úředník"], [])] == ["kovadlina", "mlyn", "clunek", "klasy", "vetev", "vetev"]
       and all("<" in kresby.vineta(k, "#16233F") for k in kresby.KRESBY))
    ok("viněta se neopakuje", [kresby.dalsi("klasy", p_) for p_ in ((), ("klasy",), ("klasy", "srp"))] == ["klasy", "srp", None])
    L_ = {m_: ("Jan", "Novák", "1850–1900") for m_ in range(2, 32)}
    B_ = ["#16233F"] * 8
    ridka = {m_: v_ for m_, v_ in L_.items() if m_ not in (9, 16, 17, 18, 19, 23, 26, 27, 30, 31)}
    ok("tkanina s mezerami; z hrstky předků nic", vlakna.tkanina(ridka, B_, "ty").count("Novák") == len(ridka) and vlakna.tkanina({2: L_[2], 3: L_[3], 4: L_[4], 5: L_[5]}, B_, "ty") == "")
    C_ = lambda j_, m, *f: Zv.Clovek(j_, m, list(f))
    ok("vyprávění bez dat nic netvrdí", Zv.vypraveni(C_("Jan", True, "* 1860"), C_("Eva", False, "† 1901, příčina: tyfus"), None, {}) [-1:] == [("", "Jako příčina její smrti je zapsáno: tyfus.")],
       Zv.vypraveni(C_("Jan", True, "* 1860"), C_("Eva", False, "† 1901, příčina: tyfus"), None, {}))
    kn_ = type("K", (), dict(d=dict(SOUR={"a": dict(n="Ema", rodice=[16, None], nar="1899"), "b": dict(n="Jan", rodice=[None, 17], nar="1890")}), kanon=staticmethod(lambda n: n)))()
    ok("sourozenci i po jednom rodiči", [x["n"] for x in K_.sourozenci(kn_, 8)] == ["Jan", "Ema"] and K_.sourozenci(kn_, 9) == [])
    ok("zápatí s názvem rodu", re.search(r'@page pata\d+ \{ @bottom-right \{ content: "Novákovi"', h) and "page:pata" in rod8)
    ok("obálka bez fotky má kresbu vějíře", 'class="ob-kresba"' in h)
    otazky = h[h.index("QQx-otazkyQQ"):h.index("QQx-pribehQQ")]
    n_ot = otazky.count('class="otazka"')
    ok("zeptej se: nejvýš tři otázky", 2 <= n_ot <= 3, n_ot)
    ok("otázka s věkem předka", re.search(r"tehdy měla?\s(asi\s)?\d+\s(let|roky)", otazky))
    ok("tvar podle čtenáře (rod m)", re.search(r"jednou\schtěl\spředat", h) and "chtěl(a)" not in h)
    ok("tvůj příběh: jedna věta a dvě strany řádků", h[h.index("QQx-pribehQQ"):].count('class="ps-q"') == 1 and h[h.index("QQx-pribehQQ"):].count('class="lin"') > 36)
    ok("žijící bez faktů", "1980 Pardubice" not in h)
    ns = {}
    exec(open(os.path.join(proj, "data", "osoby.py"), encoding="utf-8").read(), ns)
    zijici = [x["n"] for x in ns["P"].values() if kniha_mod.zije(x)]
    vety = re.findall(r"[^.?]*se\svzali[^.?]*", otazky)
    ok("svatba v otázce větou", re.search(r"se\svzali\sv\sroce\s\d{4}\sv\s\w+\.", otazky))
    ok("svatby jen zemřelých", zijici and not any(z in v for z in zijici for v in vety), vety)
    ok("rejstřík jmen", "QQk-seznamQQ" in h and 'class="lr rj"' in h)
    rody_, rejst = h[h.index("QQr8QQ"):h.index("<!--k-remesla-->")], h[h.index("QQk-seznamQQ"):h.index("QQk-prameneQQ")]
    ok("bez žargonu (Ukázka) z faktů", "(Ukázka" not in rejst)
    ok("tkanina: jedna, se všemi 30 předky", h.count('class="tkanina"') == 1 and len(re.findall(r'class="tk-j4"', h)) == 16 and h.count('class="tk-ty"') == 1)
    ok("společná smrt jednou větou", re.search(r"Zemřeli\sv\sjednom\sroce,\sFrantiška\sv\sbřeznu\sa\sJosef\sv\skvětnu", rody_) and len(re.findall(r"Zemřeli\sv\sjednom", rody_)) == 1)
    ok("život dvojice: vzdálenost, věk a roky spolu", re.search(r"Josef\spřišel\sna\ssvět\sv\sroce\s1865.*?kilometr.*?Prožili\sspolu\s\d+\slet", rody_, re.S))
    ok("značky a čísla předků jsou jen v rejstříku", 'class="zn' not in rody_ and 'class="legenda' in rejst)
    ok("každý předek má kotvu právě jednou: kdo má svou stranu, ten na ní, jinak v rejstříku", all(h.count(f"QQo{n}QQ") == 1 for n in (2, 5, 8, 31, 32, 1024))
       and "QQo8QQ" in rody_ and "QQo1024QQ" in rejst)
    if K_.MAGICK:
        ok("proužek rukopisu s jménem předka", re.search(r'src="img/p_8_ukazka_snatek', rody_) and "img/p_16_ukazka_scitani" in rody_)
    ok("pevná mezera v textu", NBSP in h)
    r = subprocess.run(kniha + ["sk", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=proj)
    hs = open(os.path.join(proj, "kniha", "vystup", "sk", "kniha.html"), encoding="utf-8").read()
    ok("slovenská varianta", r.returncode == 0 and "Teraz je rad na tebe" in hs and "Opýtaj sa" in hs, r.stderr[-400:])

    # malý strom bez nastavení, příběhů a map
    maly = os.path.join(tmp, "maly")
    subprocess.run([sys.executable, "-I", os.path.join(SKILL, "tools", "novy_projekt.py"), maly], capture_output=True)
    lide = {1: ("Petra Malá", "* 1990"), 2: ("Jan Malý", "* 1960"), 3: ("Eva Tichá", "* 1962"), 4: ("Josef Malý", "1930–1999"),
            5: ("Marie Dlouhá", "1933–2005"), 6: ("Karel Tichý", "1935–2001"), 7: ("Anna Krátká", "1938–2010")}
    osoby = {n: dict(n=j, y=y, st="fam", f=["vojenská služba: útvar 21"] if n == 4 else [], r=[], note="", sex="FM"[n % 2 == 0])
             for n, (j, y) in lide.items()}
    open(os.path.join(maly, "data", "osoby.py"), "w", encoding="utf-8").write(
        f"P = {osoby!r}\nSAME = {{}}\nLINES = {{}}\nSIDE = []\nISSUES = []\n")
    kniha = [sys.executable, "-I", "-X", "utf8", os.path.join(maly, "tools", "kniha.py")]
    subprocess.run(kniha + ["init"], capture_output=True, cwd=maly)
    r = subprocess.run(kniha + ["vse", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=maly)
    hm = open(os.path.join(maly, "kniha", "vystup", "hlavni", "kniha.html"), encoding="utf-8").read()
    hm = hm[hm.index("<body>"):]
    ok("malý strom: prarodiče bez dalších předků nemají vlastní kapitolu rodu", "kp-titul" not in hm and "QQc-2QQ" not in hm and "Marie Dlouhá" in hm)
    ok("bez nastavení: 2. pád z dat na obálce", "Předkové Petry" in hm)
    ok("bez nastavení: běh řekne, co chybí", all(x in r.stdout for x in ("jmeno:", "genitiv:", "Marie Dlouhá", "kniha_podklady.py")), r.stdout)
    ok("popis s dvojtečkou není řemeslo", "Vojenská služba: útvar" in hm.replace(NBSP, " ") and "Byl vojenská" not in hm.replace(NBSP, " "))
    # předek dvakrát (alias mimo P), fotka bez popisku, otec bez fotky a bez poznámky
    osoby[2].update(y="1960–2015")
    del osoby[6]
    open(os.path.join(maly, "data", "osoby.py"), "w", encoding="utf-8").write(
        f"P = {osoby!r}\nSAME = {{6: 4}}\nLINES = {{}}\nSIDE = []\nISSUES = []\n")
    shutil.copyfile(os.path.join(SKILL, "template", "ukazka_vyrezy", "foto_ukazka_svatba.jpg"), os.path.join(maly, "vyrezy", "foto_a.jpg"))
    json.dump([{"img": "foto_a", "popis": None, "osoby": [4, 5]}], open(os.path.join(maly, "data", "dokumenty.json"), "w", encoding="utf-8"))
    r = subprocess.run(kniha + ["vse", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=maly)
    ok("alias ve vějíři a fotka bez popisku", r.returncode == 0, r.stderr[-300:])
    ok("zemřelý rodič bez fotky je ve výpisu", "Jan Malý" in r.stdout, r.stdout)
    # kniha pro otce: texty psané z pohledu osoby č. 1
    osoby[8] = dict(osoby[4], n="Josef Malý starší", y="1900–1970")
    osoby[10] = dict(osoby[4], n="Karel Dlouhý", y="1902–1980")
    open(os.path.join(maly, "data", "osoby.py"), "w", encoding="utf-8").write(
        f"P = {osoby!r}\nSAME = {{}}\nLINES = {{8: ('Malí', 'Dědeček Josef byl kovář.'), 10: ('Dlouzí', 'V matrice „dědeček dítěte“.')}}\nSIDE = []\nISSUES = []\n")
    vp = os.path.join(maly, "kniha", "varianty.json")
    konf = json.load(open(vp, encoding="utf-8"))
    konf["varianty"]["otec"] = {"ego": 2}
    json.dump(konf, open(vp, "w", encoding="utf-8"))
    for f, tx in (("kniha/texty/zivotopisy_a.json", '{"4": "Děda Josef byl kovář."}'),
                  ("data/pribeh_a.md", "---\ntitle: Dílna\nlead: Jak babička přišla\n---\nText.\n"),
                  ("data/pribeh_mamin.md", "---\ntitle: Mlýn\nrod: 7\n---\nDědeček mlel.\n")):
        open(os.path.join(maly, f), "w", encoding="utf-8").write(tx)
    r = subprocess.run(kniha + ["vse", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=maly)
    prvni, otec = r.stdout.split("\notec: ", 1)
    ho = open(os.path.join(maly, "kniha", "vystup", "otec", "kniha.html"), encoding="utf-8").read()
    ok("kniha pro otce: společná fotka jeho rodičů", "foto_a" in ho and "Marie Dlouhá" not in otec.split("dokumenty.json")[-1].split("\n")[0])
    ok("příběh máminy rodiny není v knize pro otce", "Mlýn" not in ho and "Dílna" in ho and "pribeh_mamin" not in otec
       and "Mlýn" in open(os.path.join(maly, "kniha", "vystup", "hlavni", "kniha.html"), encoding="utf-8").read())
    ok("kniha pro otce hlásí „dědečka“ v LINES, citaci ne", "LINES 8 („Dědeček“)" in otec and "LINES 10" not in otec
       and "životopis 4 („Děda“)" in otec and "pribeh_a.md („babička“)" in otec and "z pohledu" not in prvni, r.stdout + r.stderr[-300:])
    dp = os.path.join(maly, "data", "dokumenty.json")
    fotky = json.load(open(dp, encoding="utf-8"))
    osoby[3].update(y="* 1990", f=[], note="Žijící.")
    open(os.path.join(maly, "data", "osoby.py"), "w", encoding="utf-8").write(
        f"P = {osoby!r}\nSAME = {{}}\nLINES = {{}}\nSIDE = []\nISSUES = []\n")
    shutil.copyfile(os.path.join(maly, "vyrezy", "foto_a.jpg"), os.path.join(maly, "vyrezy", "foto_ziva.jpg"))
    videt = []
    for souhlas in ({}, {"do_knihy": "ano"}, {"do_knihy": True}):
        json.dump(fotky + [{"img": "foto_ziva", "popis": "Marie", "osoby": [3], **souhlas}], open(dp, "w", encoding="utf-8"))
        subprocess.run(kniha + ["hlavni", "--bez-pdf"], capture_output=True, cwd=maly)
        videt.append("foto_ziva" in open(os.path.join(maly, "kniha", "vystup", "hlavni", "kniha.html"), encoding="utf-8").read())
    ok("fotka žijícího jen s výslovným do_knihy: true", videt == [False, False, True], videt)
    ok("malý strom nemá kapitolu Co se u nás opakuje", "k-opakuje" not in ho)
    ok("malý strom: rodokmen bez větviček a bez prázdných pokolení", 'class="st-c st-v"' not in hm and hm.count('strom-str ') >= 1)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} prošlo")
sys.exit(0 if all(vysledky) else 1)
