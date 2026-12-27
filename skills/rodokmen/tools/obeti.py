#!/usr/bin/env python3
"""Osudy za 2. světové války: jeden dotaz do databází obětí a vězňů (holocaust.cz, Mauthausen, odkaz do Arolsen Archives).

Použití (z kořene projektu):
  obeti.py kdo                               -> bez sítě: koho z rodokmenu má smysl hledat (úmrtí 1938–1946 nebo neznámé)
  obeti.py hledej <příjmení> [jméno] [rok narození]
       holocaust.cz  – Židé deportovaní z českých zemí, vězni Terezína, Romové a Sintové z Letů; jen oběti, ne přeživší
       Mauthausen    – zemřelí v Mauthausenu a pobočkách
       Arolsen       – vězni, nuceně nasazení a vysídlení: jen odkaz, hledá a podmínky potvrzuje uživatel v prohlížeči
       Ženy zadávej s příjmením v ženském tvaru (Neumannová), v Mauthausenu zkus i místní tvar (Nowak).
  obeti.py detail <odkaz z holocaust.cz>     -> poslední bydliště, transporty, osud, dokumenty
  obeti.py podminky                          -> podmínky vstupu holocaust.cz; ukaž je uživateli celé a zeptej se, jestli souhlasí
  obeti.py podminky ano                      -> zapíše jeho souhlas na 30 dní. Jen po jeho výslovném „ano“, nikdy za něj.
Shoda jména není ztotožnění: ověř datum a místo narození. Žijící lidi nehledej. Na web jen po dohodě s rodinou (soukromi.md).
"""
import datetime, hashlib, html, http.cookiejar, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data, sdileni, slusne  # noqa: E402 – brzda
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HOLOCAUST = "https://www.holocaust.cz/databaze-obeti/"
MAUTHAUSEN = "https://raumdernamen.mauthausen-memorial.org/"
AROLSEN = "https://collections.arolsen-archives.org/en/search?s="
PODMINKY = """Podmínky vstupu do databáze (holocaust.cz)

Databáze obětí nacistického pronásledování obsahuje jména a osudy Židů deportovaných z českých zemí a vězňů terezínského ghetta z dalších evropských zemí a dále základní informace o Romech, Sintech a dalších osobách, které zemřely jako vězni v takzvaném „Cikánském táboře I“ v Letech u Písku.

Upozorňujeme, že databáze obsahuje citlivé osobní údaje a jejím účelem je důstojné vzpomínání s respektem vůči pozůstalým. Vstupem do databáze uživatel potvrzuje, že se seznámil s informacemi o jejím obsahu a je si plně vědom své osobní odpovědnosti za nakládání s materiály a informacemi, které v ní nalezne."""
SOUHLAS = os.path.join(os.path.dirname(sdileni.CACHE), "rodokmen_souhlasy", "holocaust_cz.json")
PLATNOST = 30 * 24 * 3600
BEZ_SOUHLASU = 4
STRAN = 3
VALKA = (1938, 1946)
_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))   # další strany drží session


def get(url, data=None):
    pozadavek = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers={"User-Agent": slusne.UA})
    with _op.open(pozadavek, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ")).strip()


def radky(s):
    return [t for x in re.split(r"<br\s*/?>", s) if (t := text(x))]


# ---------- souhlas s podmínkami ----------

def otisk():
    return hashlib.sha256(PODMINKY.encode()).hexdigest()


def ma_souhlas():
    try:
        with open(SOUHLAS, encoding="utf-8") as f:
            d = json.load(f)
        return d["otisk"] == otisk() and 0 <= time.time() - d["cas"] < PLATNOST
    except (OSError, ValueError, KeyError, TypeError):
        return False


def podminky(ano):
    if not ano:
        print(f"{PODMINKY}\n\n{HOLOCAUST}\n\nSouhlas {'je zapsaný' if ma_souhlas() else 'zatím zapsaný není'}.")
        return 0
    os.makedirs(os.path.dirname(SOUHLAS), exist_ok=True)
    with open(SOUHLAS, "w", encoding="utf-8") as f:
        json.dump({"otisk": otisk(), "cas": time.time()}, f)
    print("Souhlas uživatele zapsán na 30 dní.")
    return 0


# ---------- databáze ----------

def holocaust(prijmeni, jmeno, rok):
    strana = get(HOLOCAUST, {"searchFirstname": jmeno, "searchSurname": prijmeni, "searchPlaceLast": "", "searchPlaceBirth": "",
                             "searchDateBirthDay": "0", "searchDateBirthMonth": "0", "searchDateBirthYear": rok or "", "searchTransport": "",
                             "searchSubmit": "Vyhledat v databázi"})
    pocet = re.search(r"Celkem nalezeno: ([\d\s\xa0]+)", strana)
    if not pocet:
        return None, 0
    out = []
    for n in range(STRAN):
        for blok in re.findall(r'<div class="victims-wrapper">(.*?)</div>', strana, re.S):
            m = re.search(r'<p>\s*<a href="([^"]+)">(.*?)</a>(.*?)</p>', blok, re.S)
            if m:
                out.append(" | ".join([text(m[2]), *radky(m[3]), m[1]]))
        dalsi = re.search(r'<a href="(https://www\.holocaust\.cz/databaze-obeti/strana/\d+/)">další</a>', strana)
        if not dalsi or n == STRAN - 1:
            break
        strana = get(dalsi[1])
    return out, int(re.sub(r"\D", "", pocet[1]) or 0)


def mauthausen(prijmeni, jmeno, rok):
    dotaz, out, videno, pocet = urllib.parse.quote(f"{jmeno} {prijmeni}".strip()), [], set(), None
    for n in range(1, STRAN + 1):
        strana = get(f"{MAUTHAUSEN}?txtFullSearch={dotaz}&L=0&id=5&page={n}&count=20")
        if "searchResult-headline" not in strana and pocet is None and "txtFullSearch" not in strana:
            return None, 0
        pocet = pocet if pocet is not None else int(re.sub(r"\D", "", (re.search(r"([\d.]+) Personen", strana) or ["", "0"])[1]) or 0)
        osoby = [o for o in re.findall(r'<div class="entry">.*?<h1><a href="([^"]+)">(.*?)</a></h1>\s*(?:<p class="subtext">(.*?)</p>)?', strana, re.S)
                 if o[0] not in videno]
        if not osoby:
            break
        for odkaz, kdo, zbytek in osoby:
            videno.add(odkaz)
            let = re.search(r'<span class="years">\s*(\d{4})', kdo)
            if rok and let and abs(int(let[1]) - rok) > 1:   # portál rok v dotazu nezná
                continue
            udaje = [u.replace("Geboren", "narozen").replace("Gestorben", "zemřel") for u in radky(zbytek)]
            out.append(" | ".join([text(kdo), *udaje, html.unescape(odkaz)]))
    return out, pocet or len(videno)


def vypis(nazev, vysledek, adresa, rok):
    nalezene, pocet = vysledek
    if nalezene is None:
        print(f"\n== {nazev}: odpověď vypadá jinak, než nástroj zná. Hledej v prohlížeči: {adresa}")
        return
    print(f"\n== {nazev}: {pocet} jmenovců" + (f", z toho kolem roku {rok}: {len(nalezene)}" if rok else ""))
    if nalezene:
        print("\n".join(nalezene))
    if pocet > STRAN * 20:
        print(f"… prošly se první {STRAN} strany, přidej křestní jméno nebo rok")


def hledej(prijmeni, jmeno="", rok=None):
    souhlas = ma_souhlas()
    zdroje = [("Mauthausen", mauthausen, MAUTHAUSEN)]
    if souhlas:
        zdroje.insert(0, ("holocaust.cz", holocaust, HOLOCAUST))
    for nazev, funkce, adresa in zdroje:
        try:
            vypis(nazev, funkce(prijmeni, jmeno, rok), adresa, rok)
        except OSError as e:
            print(f"\n== {nazev}: neodpovídá ({e}). Zkus to později: {adresa}")
    print(f"\n== Arolsen Archives, otevře uživatel: {AROLSEN}{urllib.parse.quote(' '.join(str(x) for x in (prijmeni, jmeno, rok) if x))}")
    if souhlas:
        return 0
    print("\nholocaust.cz jsem vynechal: vstup je podmíněný souhlasem uživatele. Ukaž mu celé znění (obeti.py podminky) a zeptej se. "
          "Jen když sám odpoví „ano“, spusť obeti.py podminky ano a hledání zopakuj.", file=sys.stderr)
    return BEZ_SOUHLASU


def detail(odkaz):
    if not re.fullmatch(re.escape(HOLOCAUST) + r"obet/[\w-]+/?", odkaz):
        sys.exit(f"Čekám odkaz {HOLOCAUST}obet/… z výpisu „hledej“.")
    if not ma_souhlas():
        print("Nejdřív souhlas uživatele: obeti.py podminky", file=sys.stderr)
        return BEZ_SOUHLASU
    strana = get(odkaz)
    kdo, udaje = re.search(r"<h1>(.*?)</h1>", strana, re.S), re.search(r'<div class="wrapper">.*?<p>(.*?)</p>', strana, re.S)
    if not kdo or not udaje:
        sys.exit(f"Stránka vypadá jinak, než nástroj zná. Otevři ji v prohlížeči: {odkaz}")
    print("\n  ".join([text(kdo[1]), *radky(udaje[1])]))
    for adresa, nazev in re.findall(r'<div class="victim-documents">\s*<a href="([^"]+)">.*?<span>(.*?)</span>', strana, re.S):
        print(f"  dokument: {text(nazev)} | {adresa}")
    print(f"Cituj: Databáze obětí holocaustu, Institut Terezínské iniciativy, {odkaz}")
    return 0


# ---------- koho hledat ----------

def kandidati(P, SIDE, SAME):
    """[(kdo, narození, proč)]: narození 1860–1945, úmrtí ve válce nebo neznámé; žijící a neznámí vynechaní."""
    osoby_data.doplnit_odhady(P, SAME)
    lide = [(str(k), p, osoby_data.rok_narozeni(p), osoby_data._rok_umrti(p), osoby_data.zije(p))
            for k, p in sorted(P.items(), key=lambda x: str(x[0]).zfill(9)) if k not in SAME and not osoby_data.zastupny(p) and p.get("st") != "unk"]
    for x in SIDE:
        t = f"{x.get('n', '')} {x.get('t', '')}"
        umrti = re.search(r"†\s*(?:asi\s+|po\s+|před\s+)?(?:\d{1,2}\.\s*){0,2}(\d{4})", t) or re.search(r"\d{4}\s*[–-]\s*(\d{4})", str(x.get("n", "")))
        lide.append((f"příbuzný {x.get('k', '')}", x, osoby_data.rok_side(x), int(umrti[1]) if umrti else ("†" in t or None),
                     osoby_data.side_zije(x, P, SAME)))
    out = []
    for kdo, p, nar, umrti, zije in lide:
        if zije or not nar or not 1860 <= nar <= 1945:
            continue
        if umrti is None or umrti is True:
            out.append((kdo, p.get("n", ""), nar, "rok úmrtí neznáme"))
        elif VALKA[0] <= umrti <= VALKA[1]:
            out.append((kdo, p.get("n", ""), nar, f"úmrtí {umrti}"))
    return out


def kdo():
    ns = osoby_data.soubor(os.path.join(sdileni.DATA, "osoby.py"))
    seznam = kandidati(ns.get("P", {}), ns.get("SIDE", []), ns.get("SAME", {}))
    for cislo, jmeno, nar, proc in seznam:
        print(f"{cislo}: {jmeno}, * {nar}, {proc}")
    print(f"\nCelkem {len(seznam)}. Neznamená to, že byly obětí: jen se v databázích vyplatí podívat. Začni těmi, "
          "o kterých rodina mluví jako o vězněných, nasazených nebo zmizelých." if seznam else "Nikdo: úmrtí z let 1938–1946 ani neznámé u narozených 1860–1945 tu není.")
    return 0


def main(a):
    if a == ["kdo"]:
        return kdo()
    if a[:1] == ["hledej"] and 2 <= len(a) <= 4 and a[1].strip():
        rok = next((int(x) for x in a[2:] if re.fullmatch(r"\d{4}", x)), None)
        if rok and rok > datetime.date.today().year:
            sys.exit("Rok narození je v budoucnosti.")
        return hledej(a[1].strip(), next((x for x in a[2:] if not x.isdigit()), ""), rok)
    if a[:1] == ["detail"] and len(a) == 2:
        return detail(a[1])
    if a in (["podminky"], ["podminky", "ano"]):
        return podminky(len(a) == 2)
    sys.exit(__doc__.strip())


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except OSError as e:
        sys.exit(f"Web neodpovídá ({e}). Zkus to později.")
