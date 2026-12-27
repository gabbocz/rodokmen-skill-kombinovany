"""Vymyšlené rodiny, které se liší od té, na níž skill vyrostl. Popis každé = co na ní bývá jinak."""


def os_(n, y="", st="doc", f=(), **dalsi):
    return dict(n=n, y=y, st=st, f=list(f), **dalsi)


def zijici(n, y, f=(), **dalsi):
    return os_(n, y, "fam", f, note="Žijící – údaje jen základní.", **dalsi)


def obec(lat, lon, rx, osm=""):
    return dict(lat=lat, lon=lon, re=rx, dotaz=rx, osm=osm)


PRAHA = {"Praha": obec(50.087, 14.421, "Pra[hz]", "Praha, Česko")}
LHOTA = {"Lhota": obec(50.0, 15.0, "Lhot", "Lhota, okres Kolín, Česko")}


def tri_lide_bez_obce():
    return dict(P={1: zijici("Ota Holub", "* 1988", ["* 1988"]),
                   2: zijici("Pavel Holub", "* 1960", ["* 1960"]),
                   3: zijici("Dana Sýkorová", "* 1962", ["kuchařka"])})


def neznamy_otec():
    return dict(mista=LHOTA, P={
        1: zijici("Vít Kopal", "* 1950", ["* 1950 Lhota"]),
        2: os_("Josef Kopal", "1921–1990", "doc", ["* 1921 Lhota", "† 1990 Lhota"]),
        3: os_("Marie Tichá", "1925–2001", "fam", ["* 1925 Lhota"]),
        4: os_("otec neuveden", "", "unk"),
        5: os_("Barbora Kopalová", "1899–1970", "doc", ["* 2. 4. 1899 Lhota", "† 1970 Lhota"])})


def bratranec_a_sestrenice():
    P = {1: zijici("Ivo Beran", "* 1975"),
         2: os_("Karel Beran", "1940–2010", "fam", ["* 1940 Lhota", "× 1970 Lhota, Jana Beranová"]),
         3: zijici("Jana Beranová", "* 1945"),
         4: os_("Jan Beran", "1910–1980", "doc", ["* 1910 Lhota"]),
         5: os_("Anna Malá", "1912–1985", "doc", ["* 1912 Lhota"]),
         6: os_("Josef Beran", "1915–1975", "doc", ["* 1915 Lhota"]),
         7: os_("Eva Dvořáková", "1918–1990", "doc", ["* 1918 Lhota"]),
         8: os_("Václav Beran", "1875–1940", "doc", ["* 1875 Lhota"]),
         9: os_("Rozálie Nová", "1880–1950", "doc", ["* 1880 Lhota"]),
         12: os_("Václav Beran", "1875–1940", "doc", ["TÁŽ OSOBA jako 8"]),
         13: os_("Rozálie Nová", "1880–1950", "doc", ["TÁŽ OSOBA jako 9"])}
    return dict(mista=LHOTA, P=P, SAME={12: 8, 13: 9})


def slovaci():
    return dict(mista={"Liptovský Mikuláš": obec(49.083, 19.612, "Liptovsk(?:ý|om) Mikuláš", "Liptovský Mikuláš, Slovensko"),
                       "Ružomberok": obec(49.078, 19.308, "Ružomb", "Ružomberok, Slovensko")},
                web={"jazyk": "sk", "jazyk_dat": "sk"},
                P={1: zijici("Ľubomír Kováč", "* 1970", ["* 1970 Ružomberok"]),
                   2: os_("Štefan Kováč", "1941–2015", "fam", ["* 1941 Ružomberok"]),
                   3: zijici("Žofia Hudecová", "* 1946"),
                   4: os_("Juraj Kováč", "1905–1972", "doc",
                          ["* 12. 3. 1905 Liptovský Mikuláš", "roľník", "† 1972 Ružomberok"]),
                   5: os_("Mária Šimková", "1909–1990", "doc", ["* 1909 Liptovský Mikuláš"]),
                   8: os_("Ondrej Kováč", "1870–1921", "doc",
                          ["* 1870 Liptovský Mikuláš", "× 1895 Liptovský Mikuláš, Zuzana Lacková",
                           "† 2. 1. 1921 Liptovský Mikuláš, príčina: zápal pľúc"]),
                   9: os_("Zuzana Lacková", "1874–1945", "doc", ["* 1874 Liptovský Mikuláš"])})


def zidovska_rodina():
    zapis = "Židovská matrika Kolín"
    return dict(mista={"Kolín": obec(50.028, 15.2, "Kolín", "Kolín, Česko")}, P={
        1: zijici("Hana Steinerová", "* 1978", sex="F"),
        2: zijici("Petr Steiner", "* 1940"),
        4: os_("Otto Steiner", "1912–1944", "doc", ["* 1912 Kolín", "† 1944"]),
        8: os_("Leopold Steiner", "1861–1930", "doc", ["* 1861 Kolín", "† 1930 Kolín"]),
        16: os_("Mojžíš Steiner", "1820–1890", "doc", ["* 1820 Kolín"]),
        32: os_("Abraham (syn Lvův)", "1770–1840", "doc", ["* 1770 Kolín", "× 1795 Kolín, Rachel (dcera Izákova)"],
                r=["N_kolin_1770"]),
        33: os_("Rachel (dcera Izákova)", "1775–1850", "doc", ["* 1775 Kolín"]),
        64: os_("Lev (syn Jakubův)", "asi 1740–1800", "prob")},
        zaznamy=[dict(klic="N_kolin_1770", druh="N", datum="1770", nazev="Narození Abrahama, syna Lvova",
                      shrnuti=zapis, svazek="hbf")],
        svazky={"hbf": dict(archiv="Národní archiv", svazek=zapis + " N 1765–1790", portal="Badatelna")})


def prazaci():
    return dict(mista=PRAHA, P={
        1: zijici("Jiří Vlček", "* 1968", ["* 1968 Praha"]),
        2: os_("Milan Vlček", "1938–2012", "doc", ["* 1938 Praha čp. 123/II", "† 2012 Praha"]),
        3: zijici("Alena Kubátová", "* 1943", ["* 1943 Praha čp. 7/III"]),
        4: os_("Bohumil Vlček", "1900–1961", "doc", ["* 5. 5. 1900 Praha čp. 123/II", "× 1930 Praha, Olga Jirsová",
                                                     "† 1961 Praha čp. 123/II"]),
        5: os_("Olga Jirsová", "1905–1977", "doc", ["* 1905 Praha-Podskalí čp. 381/II"])})


def jen_od_rodiny():
    return dict(P={1: zijici("Nina Pokorná", "* 1985", sex="F"),
                   2: zijici("Radek Pokorný", "* 1955", ["elektrikář"]),
                   3: zijici("Iva Zelená", "* 1958"),
                   4: os_("Zdeněk Pokorný", "1928–1999", "fam", ["zedník"]),
                   5: os_("Božena Pokorná", "1930–2008", "fam"),
                   8: os_("Alois Pokorný", "asi 1900–1970", "fam", ["sloužil na dráze"])})


def skoro_bez_roku():
    return dict(mista=LHOTA, P={
        1: os_("Šimon Hruška", "", "fam"),
        2: os_("Libor Hruška", "", "fam"),
        3: os_("Vlasta Jelínková", "", "fam"),
        4: os_("Antonín Hruška", "", "fam", ["z Lhoty"]),
        8: os_("Florián Hruška", "", "prob", ["† Lhota"]),
        16: os_("Kašpar Hruška", "", "prob"),
        32: os_("Matouš Hruška", "", "doc", ["× 1701 Lhota, Dorota"])})


def dve_manzelstvi():
    return dict(mista=LHOTA, P={
        1: zijici("Aleš Toman", "* 1972"),
        2: os_("Jaroslav Toman", "1945–2019", "fam"),
        4: os_("Ladislav Toman", "1915–1988", "doc", ["* 1915 Lhota"]),
        8: os_("František Toman", "1862–1935", "doc",
               ["* 1862 Lhota", "× 1886 Lhota, Františka Vacková", "× 1899 Lhota, Kristina Benešová", "† 1935 Lhota"]),
        9: os_("Kristina Benešová", "1878–1950", "doc", ["* 1878 Lhota"])},
        SIDE=[dict(k=4, n="Emilie Tomanová (1887–1920)", t="Nevlastní sestra z prvního manželství."),
              dict(k=2, n="Zora Tomanová (* 1976)", t="Žijící. Nevlastní sestra z druhého manželství.")])


def male_dite():
    return dict(mista=LHOTA, P={
        1: zijici("Matyáš Krejčí", "* 2022", ["* 2022 Lhota"]),
        2: zijici("Tomáš Krejčí", "* 1992", ["* 1992 Lhota"]),
        3: zijici("Lucie Hájková", "* 1993"),
        4: zijici("Roman Krejčí", "* 1966"),
        5: zijici("Irena Poláková", "* 1968"),
        6: zijici("Luboš Hájek", "* 1964"),
        7: zijici("Šárka Benová", "* 1967"),
        8: os_("Ervín Krejčí", "1938–2020", "fam", ["* 1938 Lhota", "† 2020 Lhota"])})


def jedna_dlouha_linie():
    P = {1: zijici("Adam Sedlák", "* 1990")}
    for g in range(1, 14):
        rok = 1990 - 30 * g
        P[2 ** g] = os_(f"{('Jan', 'Jiří', 'Václav')[g % 3]} Sedlák", f"{rok}–{rok + 60}", "doc", [f"* {rok} Lhota"])
    return dict(mista=LHOTA, P=P)


def divna_jmena():
    return dict(mista=LHOTA, P={
        1: os_("Ing. Robert Vzor", "1880–1950", "doc", ["* 1880 Lhota"]),
        2: os_("Vrba (křestní jméno nečteno)", "1850–1900", "prob", ["* 1850 Lhota"]),
        3: os_("Anna Marie (Marianna) Nováková (?)", "1855–1920", "prob", ["* 1855 Lhota"]),
        4: os_("MUDr. Jan Evangelista Vrba", "1820–1880", "doc", ["* 1820 Lhota"]),
        5: os_("?", "", "unk"),
        6: os_("Josef Novák ml.", "1825–1899", "doc", ["* 1825 Lhota"]),
        7: os_("Kateřina", "asi 1830–1890", "mh")})


def slechta_a_cizina():
    return dict(mista={
        "Vídeň": obec(48.208, 16.373, "Víd(?:eň|ni)|Wien", "Vídeň, Rakousko"),
        "Lvov": obec(49.84, 24.03, "Lvov", "Lvov, Lvovská oblast, Ukrajina"),
        "Užhorod": obec(48.62, 22.29, "Užhorod", "Užhorod, Zakarpatská oblast, Ukrajina")}, P={
        1: zijici("Filip Czernin-Morzin", "* 1965", ["* 1965 Vídeň"]),
        2: os_("Maxmilián Josef Antonín hrabě Czernin z Chudenic a Morzinu", "1931–1993", "fam", ["* 1931 Vídeň"]),
        3: zijici("Oksana Hryhorivna Ševčenko-Lysenková", "* 1938", ["* 1938 Lvov, Ukrajina"]),
        4: os_("Bedřich Vojtěch svobodný pán von und zu Bartenstein", "1890–1945", "doc",
               ["* 3. 9. 1890 Wien", "× 1925 Užhorod, Ilona Szabóová", "† 1945 Lvov"]),
        5: os_("Ilona Szabóová", "1901–1970", "doc", ["* 1901 Užhorod"])})


IMPORT_GED = """0 HEAD
1 CHAR UTF-8
0 @I1@ INDI
1 NAME Gustav /Fiala/
1 SEX M
1 BIRT
2 DATE 4 MAY 1979
2 PLAC Lhota, okres Kolín, Česko
1 FAMC @F1@
0 @I2@ INDI
1 NAME Oldřich /Fiala/
1 SEX M
1 BIRT
2 DATE ABT 1950
1 FAMS @F1@
1 FAMC @F2@
0 @I3@ INDI
1 NAME Věra /Fialová/
2 _MARNM Fialová
1 SEX F
1 FAMS @F1@
0 @I4@ INDI
1 NAME Hynek /Fiala/
1 SEX M
1 BIRT
2 DATE 1921
2 PLAC Lhota
1 DEAT
2 DATE BEF 1980
1 OCCU truhlář
1 FAMS @F2@
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I3@
1 CHIL @I1@
0 @F2@ FAM
1 HUSB @I4@
1 CHIL @I2@
0 TRLR
"""


def z_gedcomu():
    return dict(mista=LHOTA, ged=IMPORT_GED, koren="Gustav Fiala")


RODINY = [tri_lide_bez_obce, neznamy_otec, bratranec_a_sestrenice, slovaci, zidovska_rodina, prazaci, jen_od_rodiny,
          skoro_bez_roku, dve_manzelstvi, male_dite, jedna_dlouha_linie, z_gedcomu, divna_jmena, slechta_a_cizina]
