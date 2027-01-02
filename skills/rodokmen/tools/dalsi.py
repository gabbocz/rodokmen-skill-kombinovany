#!/usr/bin/env python3
"""Co hledat dál: které nejisté vazby posílit první, kde strom končí, a ke každému cíli léta, zápisy, tvary jména a index,
kterého se zeptat dřív, než se otevře kniha. Bez sítě, nic nemění.

Použití (z kořene projektu):
  dalsi.py [--vetev <číslo>] [--pocet N]  -> pořadí cílů; --vetev = jen předci téhle osoby (3 = matčina strana)
  dalsi.py <číslo osoby>                  -> karta cíle: okna let, co který zápis rozhodne, jmenovci, tvary jména,
                                             co už se hledalo, hotové dotazy do indexů
  dalsi.py --sourozenci [--vetev <číslo>] [--pocet N]       -> rozsah 2: u kterých párů hledat další děti a v kterých letech
  dalsi.py --deti-sourozencu [--vetev <číslo>] [--pocet N]  -> rozsah 3: u kterých sourozenců předků hledat sňatek a děti
  dalsi.py --priciny [--vetev <číslo>] [--pocet N]  -> komu ze zemřelých chybí příčina úmrtí a kde ji zjistit
  dalsi.py --kniha <id svazku nebo „N Obec 1784–1835“> [--pocet N]  -> co z té knihy ještě chceme a které naše rody v ní jsou
  dalsi.py --zadost <číslo osoby>         -> text žádosti matričnímu úřadu o výpis s příčinou; pošle ho uživatel

Pořadí: 1. nejisté vazby (prob, mh a fam bez zápisu, narodil-li se před víc než 100 lety) podle toho, kolik zapsaných předků
na nich stojí; předky nad nimi nehledej, dokud vazba nedrží. 2. předci, kterým chybí rodič, od nejbližší generace. Okna let jsou odhad z dat (matka 15–48 let,
otec 16–65 let), ne doklad. Zásah v indexu je vodítko: zápis přečti na snímku, do té doby „prob“ (metodika.md).
"""
import collections, datetime, json, os, re, shlex, sys, urllib.parse
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data  # noqa: E402
import priciny, priciny_rodina  # noqa: E401,E402
import sdileni  # noqa: E402
from export_struktura import Places, _stem_given, _stem_surname, parse_name  # noqa: E402
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POCET = 10
MATKA, OTEC = (15, 48), (16, 65)   # věk rodiče při narození dítěte
DRUH = {"N": "křest", "O": "sňatek", "Z": "úmrtí"}
SLOVENSKO = ("statny archiv", "slovensky")
SBIRKA_CZ, SBIRKA_SK = 1804263, 1554443   # sbírky matrik na FamilySearch
KMEN_BEZ_E = re.compile(r"[^aeiouyáéíóúůý][kc]$")   # Vaňk-ová, Němc-ová: v mužském tvaru přibude e
REMESLO = re.compile(r"(?i)sedl|pasek|podruh|domk|chalup|zahradn|výměnk|hospod|mistr|kovář|mlyn|voják")
# Úřední podoby křestních jmen v německých a latinských zápisech, jak je vedou indexy. Chybí jen jména, která po odstranění
# háčků a čárek sedí sama (Anna, Martin, Veronika, Magdaléna, Uršula, Tobiáš).
KRESTNI = {
    "Aloisie": "Aloisia", "Alžběta": "Elisabeth", "Amálie": "Amalia", "Ambrož": "Ambros", "Anděla": "Angela", "Anežka": "Agnes",
    "Antonín": "Anton", "Apolena": "Apollonia", "Apolonie": "Apollonia", "Arnošt": "Ernst", "Barbora": "Barbara",
    "Bartoloměj": "Bartholomäus", "Bedřich": "Friedrich", "Bernard": "Bernhard", "Blažej": "Blasius", "Bohumil": "Gottlieb",
    "Bohumír": "Gottfried", "Brigita": "Brigitta", "Cecílie": "Cäcilia", "Dorota": "Dorothea", "Eliška": "Elisabeth",
    "Emílie": "Emilia", "Ester": "Esther", "Eufemie": "Euphemia", "Eufrozina": "Euphrosina", "Evžen": "Eugen",
    "Filip": "Philipp", "Filomena": "Philomena", "František": "Franz", "Františka": "Franziska", "Gertruda": "Gertrud",
    "Havel": "Gallus", "Hedvika": "Hedwig", "Hynek": "Ignaz", "Ignác": "Ignaz", "Izidor": "Isidor", "Jakub": "Jakob",
    "Jan": "Johann", "Jáchym": "Joachim", "Jeroným": "Hieronymus", "Jiljí": "Aegidius", "Jindřich": "Heinrich",
    "Jindřiška": "Henriette", "Jiří": "Georg", "Johana": "Johanna", "Josef": "Joseph", "Josefa": "Josepha",
    "Josefina": "Josephina", "Josefína": "Josephina", "Jozef": "Joseph", "Judita": "Judith", "Julie": "Julia",
    "Justýna": "Justina", "Karel": "Karl", "Kašpar": "Kaspar", "Kateřina": "Katharina", "Kazimír": "Kasimir",
    "Klement": "Klemens", "Kliment": "Klemens", "Kristián": "Christian", "Kristina": "Christina", "Kristýna": "Christina",
    "Kryštof": "Christoph", "Kunhuta": "Kunigunde", "Ladislav": "Ladislaus", "Leonard": "Leonhard", "Lidmila": "Ludmilla",
    "Linhart": "Leonhard", "Lucie": "Lucia", "Ludmila": "Ludmilla", "Ludvík": "Ludwig", "Lukáš": "Lukas",
    "Majdaléna": "Magdalena", "Mandaléna": "Magdalena", "Marek": "Markus", "Mariana": "Marianna", "Marie": "Maria",
    "Markéta": "Margaretha", "Markyta": "Margaretha", "Marta": "Martha", "Maryna": "Marina", "Matěj": "Mathias",
    "Matouš": "Matthäus", "Matyáš": "Mathias", "Matylda": "Mathilde", "Maxmilián": "Maximilian", "Melichar": "Melchior",
    "Michal": "Michael", "Mikuláš": "Nikolaus", "Mořic": "Moritz", "Natálie": "Natalia", "Oldřich": "Ulrich",
    "Ondřej": "Andreas", "Otýlie": "Ottilia", "Pavel": "Paul", "Petr": "Peter", "Petronila": "Petronilla", "Rosalie": "Rosalia",
    "Rozálie": "Rosalia", "Rozina": "Rosina", "Řehoř": "Gregor", "Sibyla": "Sibylla", "Sofie": "Sophia",
    "Stanislav": "Stanislaus", "Šebestián": "Sebastian", "Šimon": "Simon", "Školastika": "Scholastica", "Štěpán": "Stephan",
    "Tadeáš": "Thaddäus", "Tekla": "Thekla", "Teodor": "Theodor", "Tereza": "Theresia", "Terezie": "Theresia",
    "Tomáš": "Thomas", "Valburga": "Walburga", "Valentýn": "Valentin", "Vavřinec": "Laurenz", "Václav": "Wenzel",
    "Vendelín": "Wendelin", "Viktorie": "Viktoria", "Vilemína": "Wilhelmina", "Vilém": "Wilhelm", "Vincenc": "Vincenz",
    "Vít": "Veit", "Vladislav": "Ladislaus", "Vojtěch": "Adalbert", "Voršila": "Ursula", "Zikmund": "Sigmund",
    "Zuzana": "Susanna", "Žofie": "Sophia"}
NEMECKY = [("ch", "ch"), ("ou", "au"), ("č", "cz"), ("š", "sch"), ("ž", "z"), ("ř", "rz"), ("v", "w"), ("ě", "ie"),
           ("ů", "u"), ("ň", "n"), ("ď", "d"), ("ť", "t")]


# ---------- strom ----------

class Strom:
    def __init__(self, ns):
        self.P = {k: v for k, v in ns.get("P", {}).items() if isinstance(k, int) and k > 0}
        self.SAME = {a: b for a, b in ns.get("SAME", {}).items() if isinstance(a, int) and isinstance(b, int)}
        self.SIDE = [s for s in ns.get("SIDE", []) if isinstance(s, dict)]
        osoby_data.doplnit_odhady(self.P, self.SAME)
        self._koren = {}

    def kanon(self, k):
        videno = set()
        while k in self.SAME and k not in videno:
            videno.add(k)
            k = self.SAME[k]
        return k

    def mista_ve_stromu(self, k):
        """Čísla, pod kterými osoba ve stromu stojí (i přes SAME)."""
        return [k] + [a for a in self.SAME if self.kanon(a) == k and a != k]

    def deti(self, k):
        return [d for d in dict.fromkeys(self.kanon(s // 2) for s in self.mista_ve_stromu(k) if s > 1) if d in self.P]

    def lide(self):
        return [k for k in sorted(self.P) if self.kanon(k) == k and not osoby_data.zastupny(self.P[k])]

    def koren(self, k, cesta=()):
        """Nejnižší nejistá osoba na cestě od osoby 1 ke k (i k sama); None = cesta drží. Stačí jedna pevná cesta."""
        if k in self._koren:
            return self._koren[k]
        if k in cesta:   # kruh v SAME hlásí kontrola.py
            return k
        pod = None
        for d in self.deti(k):
            pod = self.koren(d, cesta + (k,))
            if pod is None:
                break
        if pod is None and k > 1 and osoby_data.nejista(self.P[k]) and not osoby_data.zije(self.P[k]):
            pod = k
        if not cesta:
            self._koren[k] = pod
        return pod

    def chybi_rodic(self, k):
        """Čísla rodičů, o kterých data nic neříkají. Zástupné „otec neuveden“ je odpověď zápisu, ne mezera."""
        mista = self.mista_ve_stromu(k)
        return [2 * k + i for i in (0, 1) if not any(2 * s + i in self.P or 2 * s + i in self.SAME for s in mista)]

    def vetev(self, v):
        """Osoba v a všichni její předci, i přes SAME."""
        out, fronta = set(), [self.kanon(v)]
        while fronta:
            k = fronta.pop()
            if k in self.P and k not in out:
                out.add(k)
                fronta += [self.kanon(2 * s + i) for s in self.mista_ve_stromu(k) for i in (0, 1)]
        return out

    def partner(self, k):
        return next((x for s in self.mista_ve_stromu(k) if s > 1 and (x := self.kanon(s ^ 1)) in self.P), None)


# ---------- okna let ----------

def roky(iv):
    """(od, do) v letech z intervalu osoby_data; otevřený konec = None."""
    if not iv:
        return None
    od, do = iv[0][0], iv[1][0]
    return (od if od > 0 else None, do if do < 9999 else None)


def zapsane(p):
    nar, umr, snatky = osoby_data._data_osoby(p)
    return roky(nar), roky(umr), sorted((r for r in map(roky, snatky) if r and r[0]), key=lambda r: r[0])


def prvni_zminka(p):
    """Rok, kdy ho data poprvé vedou při řemesle: tehdy už byl dospělý. Jen rok na začátku faktu („1869 hospodář“) nebo
    sám v závorce („sedlák (1833)“); rok uvnitř věty bývá o gruntu nebo o otci."""
    out = []
    for f in p.get("f", []):
        if f[:1] in "*†×" or re.search(r"(?i)\b(syn|dcer|dítě|kmot|svěd)", f) or not REMESLO.search(f):
            continue
        m = re.match(r"(1[5-9]\d\d)\b", f) or re.search(r"\((1[5-9]\d\d)(?:,\s*1[5-9]\d\d)*\)", f)
        if m:
            out.append(int(m[1]))
    return min(out, default=None)


def prunik(a, b):
    od = max((x for x in (a[0], b[0]) if x is not None), default=None)
    do = min((x for x in (a[1], b[1]) if x is not None), default=None)
    return None if od is not None and do is not None and od > do else (od, do)


def partner_ze_snatku(S, k):
    """Partner ze stromu, jehož jediný sňatek jmenuje osobu k (bývá zapsaný jen u jednoho z nich). Vdova se mohla vdát jinam."""
    x = S.partner(k)
    if not x or len(zapsane(S.P[x])[2]) != 1:
        return None
    fakt = sdileni.hnorm(next((f for f in S.P[x].get("f", []) if f.startswith("×")), ""))
    znak = sdileni.hnorm(kmen(prijmeni(S.P[k].get("n"))))[:4]
    return x if len(znak) >= 3 and re.search(rf"\b{re.escape(znak)}", fakt) else None


def snatky_osoby(S, k):
    """Vlastní sňatky, jinak ten, který má u sebe partner."""
    vlastni = zapsane(S.P[k])[2]
    x = None if vlastni else partner_ze_snatku(S, k)
    return vlastni or (zapsane(S.P[x])[2] if x else [])


def okno_narozeni(S, k, cesta=()):
    """((od, do), podle čeho)"""
    p = S.P[k]
    nar, umr, _ = zapsane(p)
    snatky = snatky_osoby(S, k)
    if nar and None not in nar:
        return nar, "zapsané narození"
    okno, podle = nar or (None, None), []
    if snatky:
        m = snatky[0]
        if (n := prunik(okno, (m[0] - 50, m[1] and m[1] - 15))):
            okno = n
            podle.append("sňatku")
    od, do = MATKA if (p.get("sex") == "F" if k == 1 else k % 2) else OTEC
    for d in S.deti(k):
        if d in cesta:
            continue
        o, _ = okno_narozeni(S, d, cesta + (k,))
        if (n := prunik(okno, (o[0] and o[0] - do, o[1] and o[1] - od))) and any(o):
            okno = n
            podle.append(f"dítěte ({d})")
    if (dospely := prvni_zminka(p)) and (n := prunik(okno, (None, dospely - 15))):
        okno = n
        podle.append("řemesla")
    if umr and umr[1] and (n := prunik(okno, ((umr[0] or umr[1]) - 100, umr[1]))):
        okno = n
        podle.append("úmrtí")
    return okno, "podle " + " a ".join(podle) if podle else "není z čeho odhadnout"


def okno_snatku(S, k):
    snatky = snatky_osoby(S, k)
    if snatky:
        return (snatky[0][0], snatky[-1][1]), "zapsaný sňatek"
    deti = [okno_narozeni(S, d)[0] for d in S.deti(k)]
    deti = [o for o in deti if any(o)]
    nar = okno_narozeni(S, k)[0]
    okno = (nar[0] and nar[0] + 16, nar[1] and nar[1] + 50)
    for o in deti:
        okno = prunik(okno, (o[0] and o[0] - 35, o[1] and o[1] + 15)) or okno   # i pozdější sňatek s legitimací
    return okno, "většinou před narozením dítěte" if deti else "podle věku"


def okno_umrti(S, k):
    umr = zapsane(S.P[k])[1]
    if umr and None not in umr:
        return umr, "zapsané úmrtí"
    nar = okno_narozeni(S, k)[0]
    okno = umr or (None, None)
    okno = prunik(okno, (nar[0] and nar[0] + 16, nar[1] and nar[1] + 95)) or okno
    for d in S.deti(k):
        o = okno_narozeni(S, d)[0]
        okno = prunik(okno, (o[0] and o[0] - (k % 2 == 0), None)) or okno   # otec mohl zemřít před porodem
    return okno, "po narození dítěte"


OKNA = {"N": okno_narozeni, "O": okno_snatku, "Z": okno_umrti}


def text_okna(okno):
    od, do = okno
    if od and do:
        return str(od) if od == do else f"{od}–{do}"
    return f"po {od}" if od else f"před {do}" if do else "léta neznáme"


# ---------- co hledat ----------

def ma_zapis(S, k, druh, zaznamy):
    """Cituje osoba vlastní křest, sňatek nebo úmrtí? Zápisy dětí poznáš podle roku; bez vlastního data to nejde říct."""
    nar, umr, _ = zapsane(S.P[k])
    okna = {"N": [nar], "O": snatky_osoby(S, k), "Z": [umr]}[druh]
    x = partner_ze_snatku(S, k) if druh == "O" else None
    for r in [*S.P[k].get("r", []), *(S.P[x].get("r", []) if x else [])]:
        z = zaznamy.get(r) or {}
        rok = sdileni.rok_z(z.get("datum")) if z.get("druh") == druh else None
        if rok and any(o and None not in o and o[1] - o[0] <= 21 and o[0] - 1 <= int(rok) <= o[1] + 1 for o in okna):
            return True
    return False


def kroky(S, k, zaznamy):
    """[(číslo osoby, druh, proč)] od zápisu, který rozhodne nejvíc."""
    out = []

    def pridej(kdo, druh, proc):
        if not ma_zapis(S, kdo, druh, zaznamy):
            out.append((kdo, druh, proc))

    if osoby_data.nejista(S.P[k]):
        for d in S.deti(k):
            if not osoby_data.zije(S.P[d]):
                pridej(d, "N", "jmenuje rodiče, vazbu potvrdí nebo vyvrátí")
                pridej(d, "O", "jmenuje otce a původ")
        pridej(k, "O", "ukáže partnera, věk a dům, vyloučí jmenovce")
        pridej(k, "N", "dá rodiče a věk")
        pridej(k, "Z", "věk, dům a vdova nebo vdovec odliší jmenovce")
        return out
    pozdni = (okno_umrti(S, k)[0][0] or 0) >= 1850
    if pozdni:
        pridej(k, "Z", "zhruba od 1870 uvádí i rodiče a datum narození")
    pridej(k, "O", "jmenuje otce a původ, věk zúží křest")
    pridej(k, "N", "jmenuje rodiče")
    if not pozdni:
        pridej(k, "Z", "věk zúží křest")
    return out


def obce(S, k, mista):
    """Obce z vlastních faktů, jinak z faktů dětí: ([jména], podle koho)."""
    jmena = {slug: n for n, slug in mista.by_name.items()}

    def z_faktu(x):
        nalez = [mista.find(re.sub(r"\([^)]*\)", " ", f)) for f in S.P[x].get("f", [])]
        return list(dict.fromkeys(jmena[n[2]] for n in nalez if n))[:3]
    vlastni = z_faktu(k)
    if vlastni:
        return vlastni, ""
    for d in S.deti(k):
        if (o := z_faktu(d)):
            return o, f"podle dítěte ({d})"
    return [], ""


def archivy(S, k, zaznamy, svazky):
    """Archivy knih, ze kterých jsou zápisy osoby a nejbližších potomků."""
    videno, patro = set(), [k]
    while patro:
        arch = []
        for x in patro:
            for r in S.P[x].get("r", []):
                a = (svazky.get((zaznamy.get(r) or {}).get("svazek")) or {}).get("archiv") or ""
                a = re.split(r"\s+[–-]\s+|,", a)[0].strip()
                if a and a not in arch:
                    arch.append(a)
        if arch:
            return arch
        videno |= set(patro)
        patro = [d for x in patro for d in S.deti(x) if d not in videno]
    return []


# ---------- jména ----------

def zvuk(slovo):
    """Souhlásková kostra, stejná pro český i německý zápis téhož příjmení (Cibulka = Czibulka, Dušek = Duschek)."""
    s = sdileni.hnorm(slovo)
    for co, cim in (("tsch", "S"), ("sch", "S"), ("ch", "X"), ("tz", "S"), ("cz", "S"), ("ts", "S"), ("ck", "SK"), ("rz", "R"),
                    ("sz", "S"), ("th", "T"), ("ph", "V")):
        s = s.replace(co, cim)
    s = re.sub(r"[aeiouyj]", "", s).translate(str.maketrans("czsgkqbpdtvwfxhlmnr", "SSSKKKPPTTVVVXHLMNR"))
    return re.sub(r"(.)\1+", r"\1", s)


def kmen(prijmeni):
    s = sdileni.kmen(prijmeni)
    return s[:-2] if s.endswith("in") and len(s) >= 6 else s


def prijmeni(n):
    c = parse_name(re.sub(r"[*†].*", "", n or ""))
    return c.get("birthSurname") or c.get("surname") or ""


def krestni_jmena(S):
    if not hasattr(S, "_krestni"):
        jm = {w for p in S.P.values() for w in (parse_name(p.get("n", "")).get("given") or "").split()}
        S._krestni = {sdileni.hnorm(w) for w in [*KRESTNI, *KRESTNI.values(), "Carl", "Joseph", "Johan", "Jacob", *jm]}
    return S._krestni


def bez_koncovky(slovo):
    """Bez pádové koncovky a pohyblivého e, ať jde poznat stejné psaní v různých pádech: Vaněk i Vaňka → vank."""
    s = re.sub(r"(?:ov(?:á|é|ou|i|ých)|ého|ému|ých|ým|ou|em|ům|[aáeéěiíouůyý])$", "", slovo.lower().replace("*", ""))
    return re.sub(r"[eě](?=[^\Waeiouyáéěíóúůý]$)", "", s).translate(str.maketrans("ňďť", "ndt"))


def prvni_pad(slovo, muz, jiste=True):
    """Je slovo 1. pád mužského příjmení? Otec stojí v českém zápisu ve 2. pádě („syn Jana Nováčka“). Rozhoduje zakončení
    dnešního tvaru `muz`; jiste=False: data ho neznají a -a může být obojí (Svoboda, Kubáta)."""
    s, m = slovo.lower(), muz.lower().replace("*", "")
    if s == m:
        return True
    if re.search(r"ov(?:á|é|ou|i|ých)$", s):
        return False
    if m[-1:] in "eěuů":
        return True
    if m[-1:] in "yýií":
        return not re.search(r"(?:[aáéuů]|ou|[eé](?:ho|mu)|[iíyý](?:m|ch))$", s)
    if re.search(r"[eě]$", s):   # Němce je pád, Schulze (Šulc) ne
        return not m.endswith("ec") and bez_koncovky(s) != bez_koncovky(m)
    if m[-1:] == "a" or not jiste:
        return not re.search(r"(?:[iíuůyý]|ou)$", s)
    return not re.search(r"(?:[aáiíuůyý]|ou|ům)$" if m.endswith("m") else r"(?:[aáiíuůyý]|ou|ům|em)$", s)


def zapsane_tvary(S, k, prepisy):
    """Counter všech podob příjmení ze zápisů rodiny, i skloněných a v dnešním pravopisu."""
    jm = prijmeni(S.P[k].get("n"))
    cil, zacatek = zvuk(kmen(jm)), samohlaska(jm)
    krestni = krestni_jmena(S)
    if sdileni.hnorm(muzsky(S, k)) in krestni:   # Jan Kryštof: příjmení je samo křestní jméno
        krestni = ()
    out = collections.Counter()
    if len(cil) < 2:
        return out
    texty = re.findall(r"„([^“]*)“", S.P[k].get("note") or "")
    for x in [k, *S.deti(k)]:
        texty += [(prepisy.get(r) or {}).get("orig") or "" for r in S.P[x].get("r", [])]
    for t in texty:
        for w in re.findall(r"[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽÄÖÜ][^\W\d_]{3,}", t.replace("ſ", "s")):
            if zvuk(kmen(w)) == cil and samohlaska(w) == zacatek and sdileni.hnorm(w) not in krestni:
                out[w] += 1
    return out


def psano(S, k, prepisy):
    """Jiné zápisy příjmení, které už v zápisech rodiny stojí; dnešní pravopis v jiném pádě (Nováčka) mezi ně nepatří."""
    jm, muz = prijmeni(S.P[k].get("n")), muzsky(S, k)
    return [w for w, _ in zapsane_tvary(S, k, prepisy).most_common() if w.lower() != jm.lower() and not re.search(r"ov(?:i|é|ých|ou)$", w)
            and (bez_koncovky(w) != bez_koncovky(muz) or prvni_pad(w, muz, zna_muzsky(S, k)))][:6]


def samohlaska(slovo):
    """Počáteční samohláska; kostra ze souhlásek ji nevidí (Oliva × Uliva)."""
    return (m[0] if (m := re.match(r"[aeiou]", sdileni.hnorm(slovo))) else "")


def muzsky(S, k):
    """Příjmení v mužském tvaru: u ženy podle otce nebo jiného muže téhož jména v datech (Vaňková → Vaněk), jinak kmen;
    „*“ stojí tam, kde ho určit nejde (Vaň*k*)."""
    jm = prijmeni(S.P[k].get("n"))
    if not jm.lower().endswith("ová"):
        return re.sub(r"á$", "ý", jm)
    otcove = [x for s in S.mista_ve_stromu(k) if (x := S.kanon(2 * s)) in S.P]
    for x in otcove:
        m = prijmeni(S.P[x].get("n"))
        if m and not m.lower().endswith("ová") and zvuk(kmen(m)) == zvuk(kmen(jm)) and samohlaska(m) == samohlaska(jm):
            return m
    s = jm[:-3]
    mozne = {s, s + "a", s + "o", s + "ý", s[:-1] + "e" + s[-1:]}
    if s[-2:-1] in ("ň", "ď", "ť"):                                          # Vaňková → Vaněk
        mozne.add(s[:-2] + {"ň": "n", "ď": "d", "ť": "t"}[s[-2]] + "ě" + s[-1])
    for x in S.lide():
        if x % 2 == 0 and (m := prijmeni(S.P[x].get("n"))) in mozne:
            return m
    return f"{s[:-1]}*{s[-1]}*" if KMEN_BEZ_E.search(s) else s


def zna_muzsky(S, k):
    """Je tvar z muzsky() opravdu z dat, ne odhad z ženského příjmení?"""
    return not prijmeni(S.P[k].get("n")).lower().endswith("ová") \
        or any(x % 2 == 0 and prijmeni(S.P[x].get("n")) == muzsky(S, k) for x in S.lide())


def nemecky(jm):
    s = jm.lower()
    for co, cim in NEMECKY:
        s = s.replace(co, cim)
    s = sdileni.norm(s)
    return s[:1].upper() + s[1:]


def krestni_uredne(jmeno):
    prvni = (jmeno or "").replace("(?)", "").split()
    return KRESTNI.get(prvni[0], sdileni.norm(prvni[0]).capitalize()) if prvni else ""


def jmenovci(S, k):
    """Lidé stejného jména v datech, kteří mohli žít ve stejné době."""
    c = parse_name(S.P[k].get("n", ""))
    if not c.get("given") or not c.get("surname"):
        return []
    ja = _stem_given(c["given"]), _stem_surname(c["surname"])
    okno = okno_narozeni(S, k)[0]

    def soucasnik(o):
        return not any(okno) or not any(o) or prunik((okno[0] and okno[0] - 25, okno[1] and okno[1] + 25), o)

    out = []
    for x in S.lide():
        d = parse_name(S.P[x].get("n", ""))
        if x != k and d.get("given") and d.get("surname") and (_stem_given(d["given"]), _stem_surname(d["surname"])) == ja \
                and soucasnik(okno_narozeni(S, x)[0]):
            out.append(f"{x} {S.P[x]['n']}" + (f" ({S.P[x]['y']})" if S.P[x].get("y") else ""))
    for s in S.SIDE:
        d = parse_name(re.sub(r"\([^)]*\d[^)]*\)|[*†].*", "", s.get("n", "")))
        r = osoby_data.rok_side(s)
        if d.get("given") and d.get("surname") and (_stem_given(d["given"]), _stem_surname(d["surname"])) == ja \
                and not osoby_data.side_zije(s, S.P, S.SAME) and soucasnik((r, r) if r else (None, None)):
            out.append(f"{s['n']} (u předka {s.get('k')})")
    return out


# ---------- deník ----------

NENI_OSOBA = re.compile(
    r"(?i)\b(?:sn|sk|fol|str|pag|č|čp|kn|inv|list\w*|sním\w*|rok\w*|zápis\w*|deník\w*|dům|dom\w*)\b\.?\s*(?:č\.\s*)?≈?\s*\d+[rv]?"
    r"(?:\s*(?:,|–|-|/|\ba\b|\baž\b)\s*\d+[rv]?\b)*"             # sn. 3, 4, 5
    r"|\b\d+\s+(?:let\w*|rok\w*|měsíc\w*|dn[íůy]\w*|snímk\w*|zápis\w*|dotaz\w*|osob\w*|knih\w*)"
    r"|\b\d{1,2}\.\s*(?:\d{1,2}|[IVX]+)\.(?:\s*1[5-9]\d\d)?|\b\d{1,2}\.(?=\s*1[5-9]\d\d|\s+(?-i:[a-záčďéěíňóřšťúůýž]))"
    r"|\b1[5-9]\d\d\b")                                                    # datum; tečka na konci věty číslo osoby nechá


def denik(k, jmeno, radky):
    """[(id, datum, štítek)] řádků, které podle sloupce „hledáno“ hledaly tuhle osobu."""
    cislo = re.compile(rf"(?<![\w./–-]){k}(?![\w/–-])")
    cele = re.sub(r"\s*\([^)]*\)", "", jmeno or "").strip()
    jmenem = re.compile(rf"(?<!\w){re.escape(cele)}(?!\w)") if " " in cele else None
    out = []
    for r in radky:
        hledano = re.sub(r"\b(\d+)/(\d+)\b", lambda m: f"{m[1]} {m[2]}" if int(m[2]) == int(m[1]) + 1 and int(m[1]) % 2 == 0 else " ", r[5])
        if cislo.search(NENI_OSOBA.sub(" ", hledano)) or jmenem and jmenem.search(r[5]):
            m = re.search(r"NENALEZENO(?:-DOKLAD|-ORIENT)?|(?<!NE)NALEZENO|STOPA", r[6])
            out.append((r[1], r[2], m[0] if m else ""))
    return out


def nacti_denik():
    p = os.path.join(ROOT, "data", "research_log.md")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8-sig") as f:
        radky = [[b.strip() for b in l.split("|")] for l in f if l.startswith("|")]
    return [r for r in radky if len(r) >= 8 and re.search(r"\d", r[1])]


def text_deniku(nalez, vse=False):
    if not nalez:
        return "v deníku zatím nic"
    posl = nalez[-6:] if vse else nalez[-1:]
    return (f"{len(nalez)}× v deníku, naposledy "
            + "; ".join(f"č. {i} ({d}{', ' + s if s else ''})" for i, d, s in posl))


# ---------- indexy ----------

def indexy(arch):
    """Jmenné indexy, které mají z daného archivu víc než pár knih (portaly.md)."""
    a = sdileni.norm(" ".join(arch))
    fs = not a or any(x in a for x in ("opav", "trebo", "litomer", "zamrsk", "vychodoces", *SLOVENSKO))
    pm = not a or any(x in a for x in ("mza", "brn", "moravsky zemsky", "praha", "praze", "zamrsk", "vychodoces"))
    return (["FamilySearch"] if fs else []) + (["PM Genealogie"] if pm else [])


def siroce(okno):
    """Rok křtu bývá v indexu o rok vedle a data ze stromů taky."""
    return okno[0] and okno[0] - 2, okno[1] and okno[1] + 2


def krestni_osoby(S, x):
    """Křestní jméno do dotazu; prázdné u žijících (ven nesmí) a kde ho data neznají („N. Nováková“, „neznámá“)."""
    if not x or osoby_data.zastupny(S.P[x]) or osoby_data.zije(S.P[x]):
        return ""
    prvni = ((parse_name(S.P[x].get("n", "")).get("given") or "").split() or [""])[0]
    if len(prvni) < 2 or not prvni.isalpha() or prvni.endswith("ová") or prvni.lower().startswith("nezn"):
        return ""
    return krestni_uredne(prvni)


def partner_do_dotazu(S, k):
    """Partner jen tam, kde nemůže zakrýt sňatek s někým jiným: víc sňatků nebo sňatek bez jeho příjmení = hledat bez něj."""
    partneri = {x for s in S.mista_ve_stromu(k) if s > 1 and (x := S.kanon(s ^ 1)) in S.P}
    snatky = [sdileni.hnorm(f) for f in S.P[k].get("f", []) if f.startswith("×")]
    if len(partneri) != 1 or len(snatky) > 1:
        return None
    x = partneri.pop()
    znak = sdileni.hnorm(kmen(prijmeni(S.P[x].get("n"))))[:4]
    return x if not snatky or len(znak) >= 3 and re.search(rf"\b{re.escape(znak)}", snatky[0]) else None


def bez_zijicich(do):
    """Horní rok narození pro dotaz na děti: mladší mohou žít."""
    mez = datetime.date.today().year - osoby_data.ZIVY_LET
    return min(do, mez) if do else mez


def rodice_krestni(S, k):
    """Úřední křestní jména rodičů, pokud je data znají. V indexu vytáhnou hledaný křest před otce stejného příjmení bez let."""
    out = {}
    for i, klic in ((0, "q.fatherGivenName"), (1, "q.motherGivenName")):
        x = next((x for s in S.mista_ve_stromu(k) if (x := S.kanon(2 * s + i)) in S.P and not osoby_data.zastupny(S.P[x])), None)
        if (jm := krestni_osoby(S, x)):
            out[klic] = jm
    return out


def odkaz_fs(S, k, druh, okno, jm, sbirka=SBIRKA_CZ, sourozenci=False):
    """Dotaz do indexu. sourozenci=True: všechny děti rodičů osoby k, bez jejího křestního jména."""
    c = parse_name(S.P[k].get("n", ""))
    q = {"count": 20, "f.collectionId": sbirka, "q.givenName": "" if sourozenci else krestni_uredne(c.get("given")), "q.surname": jm}
    if druh == "N":
        q.update(rodice_krestni(S, k))
    if druh == "O":   # bez typu index vrátí místo sňatků křty dětí a roky nebere v úvahu
        q.update({"f.recordType": 1, "q.spouseGivenName": krestni_osoby(S, partner_do_dotazu(S, k))})
    else:   # jen hlavní osoba zápisu, ne otcové a vdovci bez let; u sňatku ne, nevěsty by zmizely
        q["q.isPrincipal"] = "true"
    if druh == "Z":   # bez typu index vrátí samé křty
        q["f.recordType"] = 2
    okno = (okno[0] and okno[0] - 20, bez_zijicich(okno[1] and okno[1] + 20)) if sourozenci else siroce(okno)
    udalost = {"N": "birthLikeDate", "O": "marriageLikeDate", "Z": "deathLikeDate"}[druh]
    if okno[0]:
        q[f"q.{udalost}.from"] = okno[0]
    if okno[1]:
        q[f"q.{udalost}.to"] = okno[1]
    return "https://www.familysearch.org/en/search/record/results?" + urllib.parse.urlencode({a: b for a, b in q.items() if b})


def odkaz_deti_otce(S, k, okno, prepisy, sbirka):
    """Děti muže z páru s kteroukoli ženou: první zúží rok sňatku a jiná matka ukáže další manželství."""
    otec = S.partner(k) if k % 2 else k
    jmeno, jm = krestni_osoby(S, otec), otec and tvar_do_indexu(S, otec, prepisy)
    do = bez_zijicich(okno[1] and okno[1] + 25)
    if not jmeno or not jm or (okno[0] or 0) > do:
        return ""
    q = {"count": 20, "f.collectionId": sbirka, "q.surname": jm, "q.fatherGivenName": jmeno, "q.isPrincipal": "true",
         "q.birthLikeDate.from": okno[0], "q.birthLikeDate.to": do}
    return "https://www.familysearch.org/en/search/record/results?" + urllib.parse.urlencode({a: b for a, b in q.items() if b})


def tvar_do_indexu(S, k, prepisy):
    """Příjmení do dotazu, vždy v 1. pádě: jiný zápis z rodiny, dnešní tvar, když ho zápisy píšou (i skloněný), jinak německý odhad."""
    jm, muz, jiste = prijmeni(S.P[k].get("n")), muzsky(S, k), zna_muzsky(S, k)
    tvary = [w for w, _ in zapsane_tvary(S, k, prepisy).most_common()]
    dnesni = [w for w in tvary if bez_koncovky(w) == bez_koncovky(muz)]
    jiste = jiste or any(prvni_pad(w, muz) for w in dnesni)   # vedle Kubáta stojí i Kubát
    for w in tvary:
        if w.lower() != jm.lower() and not w.endswith("in") and prvni_pad(w, muz, jiste) \
                and not ("*" in muz and w in dnesni and w.endswith("a")):   # Nováč*k* najde Nováčka i Nováček
            return w
    return (muz if jiste or "*" in muz else muz + "*") if dnesni else nemecky(muz)


def pod_jmenem(S, k, druh):
    """[(popisek, čí příjmení)] do dotazu: vdaná žena je mezi pohřby nejčastěji pod příjmením muže, někdy pod rodným."""
    muz = S.partner(k) if druh == "Z" and k % 2 else None
    jm = S.P[muz].get("n", "") if muz else ""
    if len(re.sub(r"\W", "", prijmeni(jm))) < 2 or "nezn" in jm.lower() or osoby_data.zastupny(S.P[muz]) or osoby_data.zije(S.P[muz]):
        return [("", k)]
    return [(", pod příjmením muže", muz), (", pod rodným příjmením", k)]


def odkaz_pm(S, k, druh, okno, obec, ci=None):
    """ci = čí příjmení hledat, když to není vlastní."""
    c = parse_name(S.P[k].get("n", ""))
    okno = siroce(okno)
    jm = prijmeni(S.P[ci or k].get("n"))
    zaklad = re.sub(r"(ová|á|ý|a)$", "", jm)
    if zaklad != jm and KMEN_BEZ_E.search(zaklad):   # Vaň% najde Vaňkovou i Vaňka
        zaklad = zaklad[:-1]
    pole = [("SearchString", zaklad + "%"), ("SearchString2", (c.get("given") or "").split(" ")[0]),
            ("SearchString3", obec), ("SearchString4", okno[0]), ("SearchString5", okno[1]), ("IsChecked", "true")]
    stranka = {"N": "Birth", "O": "Marriage", "Z": "Death"}[druh]
    return f"https://pmgenealogie.cz/{stranka}?" + urllib.parse.urlencode({a: b for a, b in pole if b})


# ---------- sourozenci předků ----------

def useky(text):
    """Projité ročníky z PROHLEDANO: „1860–1885, 1890“ -> množina let."""
    out = set()
    for od, do in re.findall(r"(1[5-9]\d\d)(?:\s*[-–]\s*(1[5-9]\d\d))?", str(text or "")):
        out.update(range(int(od), int(do or od) + 1))
    return out


def rozsahy(leta):
    """{1886, 1887, 1890} -> „1886–1887, 1890“"""
    casti = []
    for r in sorted(leta):
        if casti and r == casti[-1][1] + 1:
            casti[-1][1] = r
        else:
            casti.append([r, r])
    return ", ".join(str(a) if a == b else f"{a}–{b}" for a, b in casti)


def rodice_osoby(S, k):
    """(otec, matka) ze stromu, i přes SAME; koho data neznají, je None."""
    return tuple(next((x for s in S.mista_ve_stromu(k) if (x := S.kanon(2 * s + i)) in S.P and not osoby_data.zastupny(S.P[x])), None)
                 for i in (0, 1))


def leta_deti(S, k):
    """Roky, kdy se rodičům osoby k mohly narodit další děti: podle věku matky, sňatku, úmrtí rodičů a narození k."""
    okno = okno_narozeni(S, k)[0]
    if None in okno:
        return set()
    otec, matka = rodice_osoby(S, k)
    leta = (okno[0] - (MATKA[1] - MATKA[0]), okno[1] + MATKA[1] - MATKA[0])
    meze = []
    if matka:
        nar, umr, snatky = okno_narozeni(S, matka)[0], zapsane(S.P[matka])[1], snatky_osoby(S, matka)
        meze += [(nar[0] and nar[0] + MATKA[0], nar[1] and nar[1] + MATKA[1]), (None, umr and umr[1])]
        if len(snatky) == 1 and snatky[0][0] <= okno[0]:
            meze.append((snatky[0][0], None))
    if otec and (umr := zapsane(S.P[otec])[1]):
        meze.append((None, umr[1] and umr[1] + 1))
    for m in meze:
        leta = prunik(leta, m) or leta
    return set(range(leta[0], bez_zijicich(leta[1]) + 1))


ROZSAH = r"(1[5-9]\d\d)\s*[–-]\s*(?:[IVX]+\.?\s+)?(1[5-9]\d\d)"
DRUH_KNIHY = {"N": r"narozen|křt", "O": r"oddan|oddav|sňat", "Z": r"zemřel|úmrt|pohřb"}


def popis_knihy(s, mista):
    """({druh: [(od, do)]}, [(od, do)], obce) svazku podle pole `roky`, jinak podle názvu: „N, I-N Lhota 1784–1835, sign. X 1“,
    „Oddaní Lhota 1784–1800“ i „N Lhota 1784–1800, O 1801–1850“. Druh platí pro nejbližší další rozsah."""
    nazev = str(s.get("svazek") or "")
    jadro = re.split(r"\bsign\.|\binv\.|\bkniha\s+(?=\d|[IVX]+\b)|;\s*(?i:index|rejstř)|FamilySearch", re.sub(r"\([^)]*\)", " ", nazev))[0]   # dál bývají roky rejstříku
    druhy, rozsahy_knihy, ceka, posledni = collections.defaultdict(list), [], [], []
    for m in re.finditer(rf"{ROZSAH}|(?<![\w.])(?:I-)?([NOZ]{{1,3}})(?![\w.])|(?i:({'|'.join(DRUH_KNIHY.values())}))", jadro):
        if m[1]:
            iv = int(m[1]), int(m[2])
            rozsahy_knihy.append(iv)
            posledni, ceka = ceka or posledni, []
            for d in posledni:
                druhy[d].append(iv)
        else:
            nove = m[3] or next(d for d, vzor in DRUH_KNIHY.items() if re.search(vzor, m[4].lower()))
            ceka += [d for d in nove if d not in ceka]
    for d in ceka if rozsahy_knihy else []:   # „Lhota 1784–1835 N“
        if d not in druhy:
            druhy[d] = rozsahy_knihy[-1:]
    if isinstance(s.get("roky"), dict):
        z_katalogu = {d: [(int(r[0]), int(r[-1]))] for d, t in s["roky"].items() if d in DRUH_KNIHY and (r := re.findall(r"1[5-9]\d\d", str(t)))}
        druhy, rozsahy_knihy = z_katalogu or druhy, [iv for x in z_katalogu.values() for iv in x] or rozsahy_knihy
    jmena = {slug: n for n, slug in mista.by_name.items()}
    casti = [re.split(r"(?i)\b(?:far[ay]\b|farn\w+|sbor)", c)[0]   # sídlo fary není obec knihy
             for c in re.split(r"[,;()]|\s+a\s+", f"{nazev},{s.get('popis') or ''}")]
    return dict(druhy), rozsahy_knihy, list(dict.fromkeys(jmena[n[2]] for n in map(mista.find, casti) if n))


# ---------- výpis ----------

class Projekt:
    def __init__(self):
        def data(jmeno, jinak):
            cesta = os.path.join(ROOT, "data", jmeno)
            if not os.path.exists(cesta):
                return jinak
            with open(cesta, encoding="utf-8-sig") as f:
                return json.load(f)
        self.ns = osoby_data.soubor(os.path.join(ROOT, "data", "osoby.py"))
        self.S = Strom(self.ns)
        self.zaznamy = {z.get("klic"): z for z in data("zaznamy.json", [])}
        self.svazky, self.prepisy = data("svazky.json", {}), data("prepisy.json", {})
        self.data_mist = data("mista.json", {})
        self.mista, self.denik = Places(self.data_mist), nacti_denik()

    def hledano(self, k):
        return denik(k, self.S.P[k].get("n"), self.denik)

    def popis(self, k):
        p = self.S.P[k]
        return f"{k} {p.get('n')}" + (f" ({p['y']})" if p.get("y") else "") + f" [{p.get('st', 'unk')}]"

    def kde(self, k):
        o, podle = obce(self.S, k, self.mista)
        return ", ".join(o) + (f" {podle}" if podle else "") if o else "obec v datech není"

    def krok(self, k, kdo, druh, proc=""):
        okno, podle = OKNA[druh](self.S, kdo)
        if podle.startswith("zapsan"):
            podle = "datum znáš, zápis v datech není" if okno[0] == okno[1] else "zapsané roky"
        koho = "" if kdo == k else f" dítěte {kdo} {self.S.P[kdo].get('n')}"
        return f"{DRUH[druh]}{koho} {text_okna(okno)} ({podle})" + (f": {proc}" if proc else "")

    def radky_cile(self, k, uvod):
        kr = kroky(self.S, k, self.zaznamy)
        idx = indexy(archivy(self.S, k, self.zaznamy, self.svazky))
        return [f"{self.popis(k)}: {uvod}",
                "   hledej: " + ("; ".join(self.krok(k, *x[:2]) for x in kr[:2]) if kr else "křty a sňatky sourozenců (vlastní zápisy už máš)"),
                f"   kde: {self.kde(k)}; nejdřív {', '.join([*idx, 'index matrik'])}",
                f"   {text_deniku(self.hledano(k))}"]

    def prehled(self, vetev=None, pocet=POCET):
        S = self.S
        koreny, konce, zmrazeno = collections.defaultdict(list), [], 0
        jen = None if vetev is None else S.vetev(vetev)
        for k in S.lide():
            if (jen is not None and k not in jen) or osoby_data.zije(S.P[k]):
                continue
            koren = S.koren(k)
            if koren and not osoby_data.zastupny(S.P[koren]):
                koreny[koren].append(k)
            chybi = S.chybi_rodic(k)
            if chybi and koren:
                zmrazeno += 1
            elif chybi:
                konce.append((k, chybi))
        out = []
        if koreny:
            poradi = sorted(koreny, key=lambda k: (-len(koreny[k]), k))
            out.append(f"Nejdřív posílit: {len(poradi)} nejistých vazeb, stojí na nich {sum(map(len, koreny.values()))} zapsaných předků")
            for i, k in enumerate(poradi[:pocet], 1):
                nad = [x for x in koreny[k] if x != k]
                r = self.radky_cile(k, f"padlo by s ním i {len(nad)} předků nad ním" if nad else "nad ním zatím nikdo")
                out += [f"{i}. {r[0]}", *r[1:]]
            out += [f"   (a dalších {len(poradi) - pocet}; --pocet N)"] * (len(poradi) > pocet)
        if konce:
            sirka = lambda k: (lambda o: o[1] - o[0] if None not in o else 999)(okno_narozeni(S, k)[0])   # noqa: E731
            konce.sort(key=lambda x: (min(s.bit_length() for s in S.mista_ve_stromu(x[0])), sirka(x[0]), x[0]))
            out += [""] * bool(out) + [f"Kde strom končí: {len(konce)} předků bez zapsaného rodiče, od nejbližší generace"]
            for i, (k, chybi) in enumerate(konce[:pocet], 1):
                r = self.radky_cile(k, "chybí " + " a ".join("otec" if c % 2 == 0 else "matka" for c in chybi))
                out += [f"{i}. {r[0]}", *r[1:]]
            out += [f"   (a dalších {len(konce) - pocet}; --pocet N)"] * (len(konce) > pocet)
        if zmrazeno:
            out += ["", f"Dalším {zmrazeno} předkům chybí rodič, ale vede k nim nejistá vazba. Počkej s nimi, až bude držet."]
        return out + ["", "Karta cíle s dotazy: dalsi.py <číslo>"] if out else ["Žádný cíl: všichni zapsaní předci mají rodiče a pevnou vazbu."]

    def kniha(self, co, pocet=POCET):
        """Koho z rodiny v jedné knize ještě hledáme a kterých rodů si v ní všímat, ať se neotvírá pro každého zvlášť."""
        S, s = self.S, self.svazky.get(co) or {"svazek": co}
        druhy, leta, obce_knihy = popis_knihy(s, self.mista)
        if not leta or not obce_knihy:
            return ["Co z knihy ještě chceme, nejde určit: v názvu svazku " + " a ".join(
                ["chybí léta (1784–1835)"] * (not leta) + ["není žádná obec z data/mista.json"] * (not obce_knihy)) + "."]
        v_knize = lambda o, kdy: bool(o[0] and o[1] and any(prunik(o, iv) for iv in kdy))   # noqa: E731
        cile, rody = [], collections.Counter()
        for k in S.lide():
            if osoby_data.zije(S.P[k]) or not set(obce(S, k, self.mista)[0]) & set(obce_knihy):
                continue
            rod = prijmeni(S.P[k].get("n"))
            if rod and not rod.lower().startswith("nezn") and v_knize((okno_narozeni(S, k)[0][0], okno_umrti(S, k)[0][1]), leta):
                muz = muzsky(S, k)
                rody[muz if muz and "*" not in muz else rod] += 1   # s hvězdičkou je tvar jen do indexu
            if (S.koren(k) or k) != k:   # nad nejistou vazbou se nehledá
                continue
            nutne = osoby_data.nejista(S.P[k]) or bool(S.chybi_rodic(k))
            for druh in druhy:
                okno = OKNA[druh](S, k)[0]
                if v_knize(okno, druhy[druh]) and not ma_zapis(S, k, druh, self.zaznamy):
                    cile.append((not nutne, okno[1] - okno[0], k, druh))
        obsah = ", ".join(f"{d} {'+'.join(f'{a}–{b}' for a, b in iv)}" for d, iv in druhy.items()) or "+".join(f"{a}–{b}" for a, b in leta)
        out = [f"Co z knihy ještě chceme ({obsah}; {', '.join(obce_knihy)}): "
               + (str(len(cile) or "nikoho konkrétního") if druhy else "nejde určit, v názvu svazku není druh knihy (N, O, Z)")]
        for _, _, k, druh in sorted(cile)[:pocet]:
            drive = self.hledano(k)
            out.append(f"   {k} {S.P[k].get('n')}: {self.krok(k, k, druh)}" + (f"; {text_deniku(drive)}" if drive else ""))
        out += [f"   (a dalších {len(cile) - pocet}; dalsi.py --kniha … --pocet N)"] * (len(cile) > pocet)
        if rody:
            out.append("Rody odtud, zapiš každý jejich řádek: " + ", ".join(r for r, _ in rody.most_common()))
        return out

    def pribuzni(self):
        """SOUROZENCI, jejich rodiče a prošlé roky z PROHLEDANO, vše pod hlavními čísly předků."""
        kin = {i: x for i, x in self.ns.get("SOUROZENCI", {}).items() if isinstance(x, dict)}
        par = lambda p: tuple(self.S.kanon(r) if isinstance(r, int) else r for r in p)   # noqa: E731
        return kin, {i: par(x.get("rodice") or (None, None)) for i, x in kin.items()}, \
            {par(p): useky(t) for p, t in self.ns.get("PROHLEDANO", {}).items() if isinstance(p, tuple)}

    def sourozenci(self, vetev=None, pocet=POCET):
        """Rozsah 2: páry, kterým se mohly narodit další děti, od nejbližší generace. Nad nejistou vazbou se nehledá."""
        S, jen = self.S, None if vetev is None else self.S.vetev(vetev)
        _, rodice, proslo = self.pribuzni()
        cile, hotovo, zmrazeno, bez_let, videno = [], 0, 0, 0, set()
        for k in S.lide():
            par = rodice_osoby(S, k)
            if par in videno or par == (None, None) or (jen is not None and k not in jen):
                continue
            videno.add(par)
            if any(x and S.koren(x) for x in par):
                zmrazeno += 1
                continue
            leta = leta_deti(S, k)
            if not leta:   # mladší děti mohou žít, nebo u dítěte nejde odhadnout narození
                bez_let += None in okno_narozeni(S, k)[0]
            elif (zbyva := leta - proslo.get(par, set())):
                cile.append((k, par, zbyva, sum(r == par for r in rodice.values())))
            else:
                hotovo += 1
        out = [f"Rozsah 2, sourozenci předků. Párů k prohledání: {len(cile)}, dohromady nejvýš {sum(len(c[2]) for c in cile)} ročníků křtů. Prošlých párů: {hotovo}."]
        for i, (k, par, zbyva, zname) in enumerate(cile[:pocet], 1):
            arch = archivy(S, k, self.zaznamy, self.svazky)
            out += [f"{i}. " + " + ".join(f"{x} {S.P[x].get('n')}" for x in par if x) + f": křty {rozsahy(zbyva)}",
                    f"   ve stromu: {k} {S.P[k].get('n')}, sourozenců zatím {zname}",
                    f"   kde: {self.kde(k)}; nejdřív {', '.join([*indexy(arch), 'index matrik'])}"]
            if "FamilySearch" in indexy(arch) and len(rodice_krestni(S, k)) == 2:
                sbirka = SBIRKA_SK if any(x in sdileni.norm(" ".join(arch)) for x in SLOVENSKO) else SBIRKA_CZ
                out.append("   všechny děti páru: " + odkaz_fs(S, k, "N", (min(zbyva) + 20, max(zbyva) - 20), tvar_do_indexu(S, k, self.prepisy), sbirka, sourozenci=True))
        out += [f"   (a dalších {len(cile) - pocet}; --pocet N)"] * (len(cile) > pocet)
        if zmrazeno:
            out += ["", f"K dalším párům ({zmrazeno}) vede nejistá vazba. Nejdřív posil tu (dalsi.py)."]
        if bez_let:
            out += ["", f"U párů bez odhadu let ({bez_let}) nejdřív najdi křest nebo sňatek předka."]
        return out + ["", "Děti a jejich úmrtí zapiš do SOUROZENCI, prošlé ročníky do PROHLEDANO, i když v nich nikdo nebyl (data.md)."]

    def deti_sourozencu(self, vetev=None, pocet=POCET):
        """Rozsah 3: sourozenci předků, kteří se mohli dožít dospělosti a děti u sebe zatím nemají."""
        kin, rodice, proslo = self.pribuzni()
        jen = None if vetev is None else self.S.vetev(vetev)
        hotovi = {r for p in [*proslo, *rodice.values()] for r in p if isinstance(r, str)}
        cile, hotovo, bez_let = [], 0, 0
        for i, x in kin.items():
            predci = [r for r in rodice[i] if isinstance(r, int) and r in self.S.P]
            if not predci or not x.get("n") or (jen is not None and not jen & set(predci)) or osoby_data.sourozenec_zije(x, kin, self.S.P, self.S.SAME):
                continue
            nar, um = osoby_data.sourozenec_rok(x), max(useky(x.get("um")), default=None)
            if i in hotovi:
                hotovo += 1
            elif not nar:
                bez_let += 1
            elif not um or um >= nar + 16:
                cile.append((min(r.bit_length() for r in predci), nar, i, x, um, predci))
        cile.sort(key=lambda c: c[:3])
        out = [f"Rozsah 3, děti sourozenců. Sourozenců k prohledání: {len(cile)}. S dětmi nebo prošlých: {hotovo}."]
        for n, (_, nar, i, x, um, predci) in enumerate(cile[:pocet], 1):
            do = min(nar + 50, um or 9999, datetime.date.today().year - 75)   # mladší sňatky ještě nejsou v archivu
            out += [f"{n}. {i} {x.get('n')}: " + (f"sňatek {nar + 16}–{do}, potom křty dětí" if do >= nar + 16 else "sňatek ještě není v archivu, zeptej se rodiny"),
                    "   rodiče: " + " + ".join(f"{r} {self.S.P[r].get('n')}" for r in predci)
                    + (f"; † {x['um']}" if x.get("um") else "; úmrtí neznáme, nejdřív vyluč, že nezemřel jako dítě")]
        out += [f"   (a dalších {len(cile) - pocet}; --pocet N)"] * (len(cile) > pocet)
        if bez_let:
            out += ["", f"Sourozenců bez roku narození: {bez_let}. Nejdřív najdi jejich křest."]
        return out + ["", "Děti zapiš do SOUROZENCI s id sourozence mezi rodiči. Koho jsi prošel bez nálezu, zapiš do PROHLEDANO pod jeho id (data.md)."]

    def priciny(self, vetev=None, pocet=POCET):
        """Příčiny, které v datech už jsou, ale ne ve faktu, a pak úmrtí bez příčiny od nejbližších příbuzných."""
        mrtvi = [c for c in priciny_rodina.lide(self.ns, vetev or 1) if not c["zije"] and c["umr"][1]]
        ma = [c for c in mrtvi if c["pricina"]]
        nalez = [(c, n) for c in mrtvi if (n := priciny_rodina.v_datech(c, self.zaznamy, self.prepisy))]
        videno = {id(c) for c, _ in nalez}
        chybi = [c for c in mrtvi if not c["pricina"] and id(c) not in videno]
        popis = lambda c: f"{c['id']}{'' if c['typ'] == 'side' else ' ' + c['jmeno']} († {c['umr'][1]}), {c['vztah']}"   # noqa: E731
        out = [f"Zemřelých se známým rokem úmrtí: {len(mrtvi)}. Příčinu ve faktu má {len(ma)}, v zápisech nebo bez označení ji má dalších {len(nalez)}, chybí u {len(chybi)}."]
        if nalez:
            out += ["", "Už ji máš, jen není ve faktu úmrtí: ověř v zápisu a dopiš do osoby.py „příčina: …“ v původním znění"]
            for c, n in nalez:
                out += [popis(c)] + [f"   „{z}“ ({odkud}) → {priciny.text_vykladu(priciny.vyloz(z, c['umr'][1]))}" for z, odkud in n]
        skupiny = collections.defaultdict(list)
        for c in chybi:
            zeme, _ = priciny_rodina.stat(c, self.mista, self.data_mist)
            kde, jak = priciny_rodina.kam(c, zeme)
            skupiny[kde].append((c, jak + (" (obec úmrtí v datech není, platí pro Česko)" if zeme == "?" and kde != "kniha" else "")))
        for kde, nadpis in (("rodina", "Zeptej se rodiny nebo lékaře"), ("nejiste", "Rok 2001: rozhoduje den zápisu"), ("urad", "Matriční úřad"),
                            ("kniha", "Matrika na webu"), ("neznamo", "Mimo Česko a Slovensko")):
            if (sk := skupiny[kde]):
                out += ["", f"{nadpis}: {len(sk)}"]
                podle = collections.defaultdict(list)
                for c, jak in sk[:pocet]:
                    podle[jak].append(c)
                for jak, lidi in podle.items():
                    out += [f"  {jak}:"] + [f"    {popis(c)}" + (" – zápis už cituješ, na snímku se podívej na příčinu" if self.cituje_umrti(c) else "") for c in lidi]
                out += [f"    (a dalších {len(sk) - pocet}; --pocet N)"] * (len(sk) > pocet)
        return out + (["", "Text žádosti úřadu: dalsi.py --zadost <číslo osoby>"] if skupiny["urad"] or skupiny["nejiste"] else [])

    def cituje_umrti(self, c):
        return any((z := self.zaznamy.get(r) or {}).get("druh") == "Z" and str(c["umr"][1]) in str(z.get("datum")) for r in c["r"])

    def zadost(self, k):
        c = next((c for c in priciny_rodina.lide(self.ns) if c["typ"] == "predek" and c["id"] == k), None)
        if not c or c["zije"] or not c["umr"][1]:
            sys.exit(f"Osoba {k} nemá v datech rok úmrtí, žádost nejde sestavit.")
        zeme, obec = priciny_rodina.stat(c, self.mista, self.data_mist)
        kde, jak = priciny_rodina.kam(c, zeme)
        if zeme == "sk" or kde not in ("urad", "nejiste") and not (kde == "kniha" and c["umr"][1] > datetime.date.today().year - 115):
            sys.exit(f"{c['jmeno']} († {c['umr'][1]}): žádost o výpis tu nepomůže. {jak[0].upper()}{jak[1:]}.")
        return [priciny_rodina.zadost(c, zeme, obec), "", "---", f"Kam: {jak}.",
                "Žádá-li za tebe někdo jiný, plná moc musí mít úředně ověřený podpis (§ 25 odst. 8). Poplatek a způsob podání řekne úřad."]

    def karta(self, k):
        S = self.S
        p = S.P[k]
        out = [self.popis(k)]
        koren, chybi = S.koren(k), S.chybi_rodic(k)
        if koren and koren != k:
            out.append(f"POZOR: vede k němu nejistá vazba přes {self.popis(koren)}. Nejdřív posil tu (dalsi.py {koren}).")
        elif koren:
            nad = [x for x in S.lide() if x != k and S.koren(x) == k]
            out.append("Nejistá vazba. " + (f"Stojí na ní i: {', '.join(map(str, nad[:15]))}{' …' if len(nad) > 15 else ''}." if nad else "Nad ní zatím nikdo není."))
        if chybi:
            out.append("Chybí " + " a ".join("otec" if c % 2 == 0 else "matka" for c in chybi) + ".")
        out += [f"Obec: {self.kde(k)}", "", "Co hledat, v tomto pořadí:"]
        kr = kroky(S, k, self.zaznamy)
        out += [f"  {i}. {self.krok(k, *x)}" for i, x in enumerate(kr, 1)] \
            or ["  vlastní křest, sňatek i úmrtí už máš: zkus křty a sňatky sourozenců a zápisy dětí"]
        jm, pis = muzsky(S, k), psano(S, k, self.prepisy)
        if jm:
            out += ["", f"Příjmení v zápisech rodiny: {', '.join(pis)}" if pis else "", f"Německý zápis (odhad): {krestni_uredne(parse_name(p['n']).get('given'))} {nemecky(jm)}"
                    + ("; zkus i B místo W" if nemecky(jm)[:1] == "W" else "; zkus i W místo B" if nemecky(jm)[:1] == "B" else "")]
        jini = jmenovci(S, k)
        out += ["", "Jmenovci v datech: " + "; ".join(jini) if jini else "",
                "Než zapíšeš shodu, vyluč ostatní téhož jména ve farnosti (data/kandidati.md)."]
        out += ["", "Dřívější hledání: " + text_deniku(self.hledano(k), vse=True)]
        arch = archivy(S, k, self.zaznamy, self.svazky)
        idx = indexy(arch)
        sbirka = SBIRKA_SK if any(x in sdileni.norm(" ".join(arch)) for x in SLOVENSKO) else SBIRKA_CZ
        out += ["", "Dotazy, než otevřeš knihu" + (f" ({', '.join(arch)})" if arch else "") + ":", f"  python3 -I tools/sdileni.py shody {k}"]
        ves = (obce(S, k, self.mista)[0] or [""])[0]
        for i, (kdo, druh, _) in enumerate(kr[:3], 1):
            okno = OKNA[druh](S, kdo)[0]
            out.append(f"  {i}. {DRUH[druh]} {kdo} {S.P[kdo].get('n')}")
            if "FamilySearch" in idx:
                tvar = tvar_do_indexu(S, kdo, self.prepisy)
                out += [f"     FamilySearch (přihlášený prohlížeč{popis}): " + odkaz_fs(S, kdo, druh, okno, tvar_do_indexu(S, ci, self.prepisy), sbirka)
                        for popis, ci in pod_jmenem(S, kdo, druh)]
                if druh == "Z" and "opav" in sdileni.norm(" ".join(arch)):
                    out.append("     (pohřby odtud v indexu často chybí, viz portaly.md: prázdno nic neznamená, jdi do knihy)")
                if druh == "N" and len(rodice_krestni(S, kdo)) == 2 and (okno[0] or 0) - 20 <= bez_zijicich(None):
                    out.append("     všechny děti těch rodičů: " + odkaz_fs(S, kdo, druh, okno, tvar, sbirka, sourozenci=True))
                if druh == "O" and (okno[0] is None or okno[0] != okno[1]) and (deti := odkaz_deti_otce(S, kdo, okno, self.prepisy, sbirka)):
                    out.append("     děti otce s kteroukoli ženou (první zúží rok sňatku): " + deti)
            if "PM Genealogie" in idx:
                out += [f"     PM Genealogie{popis}: " + odkaz_pm(S, kdo, druh, okno, ves, ci) for popis, ci in pod_jmenem(S, kdo, druh)]
            if ves and all(okno) and okno[1] - okno[0] <= 40:
                out.append(f"     kniha: python3 -I tools/sdileni.py najdi {shlex.quote(ves)} {sum(okno) // 2} {druh}")
        out.append("Zásah je vodítko, ne doklad; prázdný výsledek je NENALEZENO-ORIENT. Obojí zapiš do deníku.")
        return [x for i, x in enumerate(out) if x or (i and out[i - 1])]


def main(a):
    if not a or a[0] not in ("-h", "--help"):
        pr, vetev, pocet, kdo, rezim, kniha = Projekt(), None, POCET, None, None, None
        it = iter(a)
        for x in it:
            if x in ("--vetev", "--pocet"):
                h = next(it, "")
                if not h.isdigit() or not int(h):
                    sys.exit(f"{x} potřebuje číslo.\n\n{__doc__.strip()}")
                vetev, pocet = (int(h), pocet) if x == "--vetev" else (vetev, int(h))
            elif x == "--kniha":
                kniha = next(it, "").strip()
                if not kniha or kniha.startswith("--"):
                    sys.exit(f"--kniha potřebuje id svazku nebo popis knihy.\n\n{__doc__.strip()}")
            elif x in ("--priciny", "--zadost", "--sourozenci", "--deti-sourozencu"):
                rezim = x
            elif x.isdigit():
                kdo = int(x)
            else:
                sys.exit(f"Neznám „{x}“.\n\n{__doc__.strip()}")
        if kniha:
            print("\n".join(pr.kniha(kniha, pocet)))
            return
        if kdo is None:
            if vetev is not None and vetev not in pr.S.P:
                sys.exit(f"Osoba {vetev} v data/osoby.py není.")
            if rezim == "--zadost":
                sys.exit(f"--zadost potřebuje číslo osoby.\n\n{__doc__.strip()}")
            print("\n".join({None: pr.prehled, "--priciny": pr.priciny, "--sourozenci": pr.sourozenci,
                             "--deti-sourozencu": pr.deti_sourozencu}[rezim](vetev, pocet)))
            return
        k = pr.S.kanon(kdo)
        if k not in pr.S.P or osoby_data.zastupny(pr.S.P[k]):
            sys.exit(f"Osoba {kdo} v data/osoby.py není" + (" (jen zástupný záznam)." if k in pr.S.P else "."))
        if rezim == "--zadost":
            print("\n".join(pr.zadost(k)))
            return
        if osoby_data.zije(pr.S.P[k]):
            sys.exit(f"Osoba {k} může žít: v indexech a archivech ji nehledej, zeptej se rodiny.")
        print("\n".join(pr.karta(k)))
        return
    print(__doc__.strip())


if __name__ == "__main__":
    main(sys.argv[1:])
