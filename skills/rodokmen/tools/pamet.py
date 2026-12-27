#!/usr/bin/env python3
"""Paměť far a knih společná všem rodokmenům na počítači: kam ves v které době patřila a co je na kterém snímku knihy.

Plní se sama z toho, co projekt stejně zapisuje (svazky.json, zaznamy.json, body ze `sdileni.py bod`), a sama se ukazuje:
`sdileni.py najdi` a `sdileni.py kniha` ji vypíšou první a bez sítě, `precteno.py` k svazku, `folio.py <svazek> 20r` z ní
bere dvojice snímek=folio. Ručně sem patří jen to, co se z dat poznat nedá.

Použití (z kořene projektu):
  pamet.py obec <ves> [rok] [N|O|Z] [okres=…]
                                         -> fary vsi podle let, známé knihy a odhad snímku pro rok
  pamet.py kniha <svazek | url | klíč>   -> co víme o knize
  pamet.py zapis obec <ves> okres=… fara=… [od=1700] [do=1784] [archiv=…] [jak=katalog|snímek|literatura|web] [zdroj=…]
                 [jine=Oberdorf]         -> kam ves patřila; víc far v jedné době je v pořádku, hledá se pak v obou.
                                            Okres je povinný: vsí téhož jména bývá víc
  pamet.py zapis kniha <svazek | url> [rejstrik="v knize, sn. 210–230"] [chybi="úmrtí 1790–1792"] [tip=…] [pismo=…]
                 [jazyk=…] [razeni="po vsích"] [fara=…] [obce="Lhota, Rovná"]
  pamet.py nauc                          -> převezme knihy a snímky z tohoto projektu (jinak to dělá sdileni.py)
  pamet.py smaz obec <ves> [fara] | smaz kniha <svazek | url | klíč> [snímek]
  pamet.py stav                          -> kde paměť je a co v ní je

Co přišlo z projektu, drží se odděleně podle projektu: oprava nebo smazání v jeho datech se tak propíše i sem.
Složka ~/.rodokmen_pamet, jinou nastaví proměnná RODOKMEN_PAMET, hodnota „ne“ paměť vypne. Nikam se neposílá.
Jména předků sem nepatří: text, ve kterém nástroj pozná osobu z projektu, odmítne. Jinou osobu nepozná, tu nepiš.
"""
import contextlib, datetime, hashlib, json, os, re, shutil, sys, time, uuid
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data, sdileni  # noqa: E402
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SLOZKA = os.environ.get("RODOKMEN_PAMET") or os.path.join(os.path.expanduser("~"), ".rodokmen_pamet")
VYPNUTO = SLOZKA.strip().lower() == "ne"
DRUHY = {"N": "křty", "O": "sňatky", "Z": "úmrtí"}
JAK = ("snímek", "katalog", "literatura", "web")
TEXTY = ("rejstrik", "pismo", "jazyk", "razeni", "fara", "nazev", "archiv")
SEZNAMY = {"chybi": "chybi", "tip": "tipy", "obce": "obce"}
FARA = re.compile(r"(?:farní úřad|farnost|fara|far\. úřad|lokálie|kuracie)\s+([A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][^,;()\d]*)")
NEJVIC_KNIH = 12   # víc jich ve výpisu vsi nepomůže, jen stojí tokeny


class Poskozena(Exception):
    pass


# ---------- soubory ----------

def nacti(co):
    if VYPNUTO:
        return {}
    cesta = os.path.join(SLOZKA, co + ".json")
    try:
        d = _znovu(lambda: json.load(open(cesta, encoding="utf-8-sig")))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        raise Poskozena(f"Paměť {cesta} nejde přečíst ({e}). Oprav ji nebo vrať předchozí stav ze souboru {co}.json.bak.")
    if not isinstance(d, dict):
        raise Poskozena(f"Paměť {cesta} má jiný tvar, než čekám. Předchozí stav je v {co}.json.bak.")
    return d


@contextlib.contextmanager
def zmena(co):
    """Načte soubor paměti, nechá ho změnit a uloží ho celý naráz. Současně zapisuje jen jeden proces na počítači."""
    if VYPNUTO:
        yield {}
        return
    if not os.path.isdir(SLOZKA):
        os.makedirs(SLOZKA, exist_ok=True)
        print(f"Nová složka mimo projekt: {SLOZKA}\nŘekni uživateli jednou větou: ukládá se sem, ve které faře a knize se která "
              "ves zapisovala, aby to další rodokmen na tomto počítači nehledal znovu. Jména předků v ní nejsou.", file=sys.stderr)
    cesta = os.path.join(SLOZKA, co + ".json")
    zamek = cesta + ".zamek"
    for pokus in range(100):
        try:
            os.mkdir(zamek)
            break
        except OSError:
            if not os.path.isdir(SLOZKA) or pokus == 99:
                raise
            with contextlib.suppress(OSError):
                if time.time() - os.path.getmtime(zamek) > 60:   # zbyl po přerušeném zápisu
                    os.rmdir(zamek)
            time.sleep(0.05)
    try:
        d = nacti(co)
        pred = json.dumps(d, ensure_ascii=False, sort_keys=True)
        yield d
        if json.dumps(d, ensure_ascii=False, sort_keys=True) != pred:
            tmp = cesta + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True)
                f.write("\n")
            if os.path.exists(cesta):
                shutil.copyfile(cesta, cesta + ".bak")   # kopie, ne přesun: paměť nesmí ani na chvíli chybět
            _znovu(lambda: os.replace(tmp, cesta))
    finally:
        with contextlib.suppress(OSError):
            os.rmdir(zamek)


def _znovu(funkce):
    for pokus in range(40):
        try:
            return funkce()
        except PermissionError:   # Windows: soubor má právě otevřený jiný proces
            if pokus == 39:
                raise
            time.sleep(0.05)


# ---------- co je která kniha a co do paměti nesmí ----------

def klic_knihy(url):
    """Stejná kniha má stejný klíč ve všech projektech; None, když adresa žádnou určitou knihu neukazuje."""
    if re.search(r"portafontium\.eu/iipimage/\d", url or ""):   # dům ze sčítání, ne kniha
        return None
    k = sdileni.kniha_z_url(url)
    if k:
        return f"{k[1]}_{sdileni.id_indexu(k)}"
    m = re.match(r"https?://(?:www\.)?([^/?#]+)([^#]*)", url or "")
    if not m:
        return None
    if m[1] == "zayt.org" and (z := re.search(r"/collections/([\w-]+)/([\w-]+)", m[2])):
        return f"zayt_{z[1]}_{z[2]}"
    xid = re.search(r"[?&]xid=([^&]+)", m[2])
    zbytek = xid[1] if xid else m[2].strip("/")   # jen úvodní stránka portálu knihu neurčuje
    return f"{m[1]}_{zbytek}" if zbytek else None


def najdi_klic(text):
    """Klíč v svazky.json, adresa nebo klíč paměti -> (klíč paměti, svazek z projektu nebo None)."""
    s = sdileni.svazky().get(text)
    if s:
        return klic_knihy(s.get("url")), s
    return (klic_knihy(text) if "://" in text else text), None


RODINA = {"rodina", "rodiny", "rodu", "rod", "syn", "syna", "dcera", "dcery", "manzelka", "vdova", "vdovec", "krest", "svatba", "umrti"}


def _kmen(slovo):
    """Začátek jména společný jeho tvarům: Karel → kar, Dvořáková → dvorak, Nový → nov."""
    s = sdileni.norm(slovo)
    for kon in ("ova", "ek", "ec", "el", "a", "e", "i", "o", "y"):
        if s.endswith(kon) and len(s) - len(kon) >= 3:
            return s[:-len(kon)]
    return s


def _jmena():
    """[(kmeny křestních jmen, kmen příjmení)] všech osob projektu."""
    cesta = os.path.join(sdileni.DATA, "osoby.py")
    if not os.path.exists(cesta):
        return []
    ns = osoby_data.soubor(cesta)
    out = set()
    for o in [*ns.get("P", {}).values(), *ns.get("SIDE", [])]:
        n = re.sub(r"\([^)]*\)", " ", str(o.get("n", ""))) if isinstance(o, dict) else ""
        slova = [w for w in re.findall(r"[^\W\d_]{3,}", n) if w[0].isupper()]
        if len(slova) > 1:
            out.add((tuple(_kmen(w) for w in slova[:-1]), _kmen(slova[-1])))
    return sorted(out)


def ma_jmeno(text, jmena):
    """Je v textu osoba z projektu? V obou pořadích, skloňovaná, s iniciálou („J. Novák“) i „rodina Nováků“."""
    slova = re.findall(r"[a-z]+", sdileni.norm(str(text)))
    tvar = lambda w, kmen: w.startswith(kmen) and len(w) <= len(kmen) + 4
    for krestni, prijmeni in jmena:
        for i, w in enumerate(slova):
            if tvar(w, prijmeni):
                okoli = slova[max(0, i - 2):i] + slova[i + 1:i + 3]
                if any(tvar(x, k) or (len(x) == 1 and k[0] == x) for x in okoli for k in krestni) or (i and slova[i - 1] in RODINA):
                    return True
    return False


# ---------- plnění ----------

def projekt_id():
    """Značka projektu v paměti. Přejmenovaná složka si ji nechá, kopie projektu dostane vlastní."""
    tady = os.path.realpath(sdileni.ROOT)
    cesta = os.path.join(tady, "pracovni", "pamet_id")
    try:
        znacka, kde = open(cesta, encoding="utf-8").read().splitlines()[:2]
    except (OSError, ValueError):
        znacka = kde = ""
    if kde == tady:
        return znacka
    if not znacka or os.path.isdir(kde):
        znacka = uuid.uuid4().hex[:8]
    try:
        os.makedirs(os.path.dirname(cesta), exist_ok=True)
        with open(cesta, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"{znacka}\n{tady}\n")
    except OSError:
        return hashlib.sha256(tady.encode()).hexdigest()[:8]
    return znacka


def _bod_klic(b):
    return tuple(str(b.get(k)) for k in ("scan", "type", "year", "year_to", "page", "place", "letters"))


def pridej_body(karta, body):
    mam = {_bod_klic(b) for b in karta.get("body", [])}
    for b in body:
        if _bod_klic(b) not in mam:
            mam.add(_bod_klic(b))
            karta.setdefault("body", []).append(b)
    if karta.get("body"):
        karta["body"].sort(key=lambda b: (b["scan"], b.get("year") or 0))


def obce_svazku(popis):
    bez_zavorek = re.sub(r"\([^)]*(?:\)|$)|\[[^\]]*(?:\]|$)", "", str(popis or ""))   # „Kolinec (Kolinetz) [okres Klatovy]“
    casti = [x.strip() for x in re.split(r"[,;]", bez_zavorek)]
    return [x for x in casti if re.fullmatch(r"[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][^\d():„“]{1,38}", x) and len(x.split()) <= 5]


def roky_svazku(s):
    """Roky podle druhů; i z názvu „N, I-N Lhota 1784–1815“ nebo „N/O/Z Lhota 1719–1768“ (tam celý rozsah pro každý druh)."""
    presne = sdileni.rozsah_svazku(s)
    m = re.match(r"((?:I-?)?[NOZ](?:\s*[,/+]\s*(?:I-?)?[NOZ])*)\s", s.get("svazek") or "")
    let = re.search(r"(?<!\d)(1\d{3})\s*[–-]\s*((?:1|20)\d{2,3})(?!\d)", s.get("svazek") or "")
    if presne or not m or not let:
        return presne
    return {d: f"{let[1]}–{let[2]}" for d in re.findall(r"(?<![I-])[NOZ]", m[1])}


def z_projektu():
    """{klíč knihy: karta} z dat projektu, beze jmen."""
    vzory, karty, klice = _jmena(), {}, {}
    for i, s in sdileni.svazky().items():
        k = klic_knihy(s.get("url")) if isinstance(s, dict) else None
        if not k:
            continue
        klice[i] = k
        nazev = s.get("svazek") or ""
        fara = FARA.search(nazev)
        karta = {"url": s["url"], "nazev": nazev, "archiv": s.get("archiv") or "", "fara": s.get("fara") or (fara[1].strip() if fara else ""),
                 "roky": roky_svazku(s), "obce": obce_svazku(s.get("popis"))}
        krestni = {k for kk, _ in vzory for k in kk}
        karta["obce"] = [o for o in karta["obce"] if not ma_jmeno(o, vzory) and _kmen(o) not in krestni]
        karty[k] = {p: h for p, h in karta.items() if h and not (isinstance(h, str) and p != "url" and ma_jmeno(h, vzory))}
    cesta = os.path.join(sdileni.DATA, "zaznamy.json")
    zaznamy = json.load(open(cesta, encoding="utf-8-sig")) if os.path.exists(cesta) else []
    for z in zaznamy:
        k = klice.get(z.get("svazek"))
        scan = re.match(r"\d+", sdileni.cislo_snimku(z.get("snimek"))[0])
        if not k or not scan or z.get("druh") not in DRUHY:
            continue
        b = {"scan": int(scan.group()), "type": z["druh"], "year": sdileni.rok_z(z.get("datum"))}
        list_ = re.fullmatch(r"(?:fol\.|str\.|p\.)?\s*\d+\s*[rv]?", str(z.get("folio") or "").strip())
        if list_:
            b["page"] = list_.group()
        if b["year"] or list_:
            pridej_body(karty[k], [{p: h for p, h in b.items() if h}])
    return karty


def slij(zaznam):
    """Jedna karta z toho, co o knize řekly projekty a co je zapsané ručně (to platí před projekty, novější před starším)."""
    out = {}
    for c in [*sorted(zaznam.get("projekty", {}).values(), key=lambda c: c.get("kdy", "")), zaznam.get("rucne", {})]:
        pridej_body(out, c.get("body", []))
        for p, h in c.items():
            if isinstance(h, list) and p != "body":
                out[p] = out.get(p, []) + [x for x in h if x not in out.get(p, [])]
            elif isinstance(h, dict):
                out[p] = {**out.get(p, {}), **h}
            elif p not in ("body", "kdy"):
                out[p] = h
    return out


def knihy():
    return {k: slij(z) for k, z in nacti("knihy").items()}


def nauc():
    """Převezme knihy projektu, i opravy a smazání. Vrací (knih, nových nebo změněných)."""
    karty = z_projektu()
    if VYPNUTO or not karty:
        return len(karty), 0
    me, zmen, ted = projekt_id(), 0, datetime.datetime.now().isoformat(timespec="seconds")
    with zmena("knihy") as d:
        for k in [k for k, z in d.items() if me in z.get("projekty", {}) and k not in karty]:
            del d[k]["projekty"][me]
            if not d[k]["projekty"] and not d[k].get("rucne"):
                del d[k]
        for k, nova in karty.items():
            projekty = d.setdefault(k, {}).setdefault("projekty", {})
            if {p: h for p, h in projekty.get(me, {}).items() if p != "kdy"} != nova:
                projekty[me] = {**nova, "kdy": ted}
                zmen += 1
    return len(karty), zmen


def tise(funkce, *a):
    """Paměť je pomůcka: když nejde (plný disk, sandbox, poškozený soubor), nástroj, který ji volá, běží dál."""
    try:
        return funkce(*a)
    except Exception as e:
        print(f"paměť far a knih přeskočena: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def bod(svazek, b):
    """Orientační bod ze `sdileni.py bod`."""
    k, s = najdi_klic(svazek)
    if not k or VYPNUTO or not (s or "://" in svazek):
        return
    jmena = _jmena()
    b = {p: h for p, h in b.items() if p != "svazek" and not (isinstance(h, str) and ma_jmeno(h, jmena))}
    with zmena("knihy") as d:
        pridej_body(d.setdefault(k, {}).setdefault("rucne", {"url": s["url"] if s else svazek}), [b])


# ---------- čtení ----------

def popis_roku(roky):
    return ", ".join(f"{DRUHY.get(d, d)} {r}" for d, r in sorted(roky.items(), key=lambda x: "NOZ".find(x[0])))


def odhady_roku(karta, rok, druh=None, ves=None):
    """[(druh, snímek nebo None, jak / proč ne)], každý druh zvlášť. V knize po vsích roky neběží popořadě a mezi body se počítat nedá."""
    body = [b for b in karta.get("body", []) if b.get("year") and not str(b.get("type")).startswith("i")
            and (not druh or b.get("type") in (druh, None))]
    vlastni = [b for b in body if ves and sdileni.norm(b.get("place") or "") == sdileni.norm(ves)]
    if re.search(r"\b(vsi|ves|vesnic|obc|mist)", sdileni.norm(karta.get("razeni", ""))) and body and not vlastni:
        return [(druh, None, "je po vsích a známé snímky nemají u sebe tuhle ves")]
    jinde = sorted({b["place"] for b in body if b.get("place")}) if ves and not vlastni else []
    pozor = f"; snímky jsou z obcí {', '.join(jinde)}, v knize po vsích to neplatí" if jinde else ""
    skupiny, out = {}, []
    for b in vlastni or body:
        skupiny.setdefault(b.get("type"), []).append(b)
    for typ, sk in sorted(skupiny.items(), key=lambda x: "NOZ".find(x[0] or "?")):
        roky = [b["year"] for b in sorted(sk, key=lambda b: (b["scan"], b["year"]))]
        o = sdileni.odhad(sk, rok)
        if o and (roky == sorted(roky) or o[1] == "přímo z bodu"):
            out.append((typ, o[0], o[1] + pozor))
        elif o:
            out.append((typ, None, "roky v ní neběží popořadě (nejspíš je po vsích nebo má víc oddílů)"))
    return out


def radky_karty(k, karta, rok=None, druh=None, ves=None, vse=False, strucne=False):
    if strucne:
        return [f"{karta.get('nazev') or k}  ({k}, známých snímků {len(karta.get('body', []))})"]
    out = [f"{karta.get('nazev') or k}" + (f" [{popis_roku(karta['roky'])}]" if karta.get("roky") else "")
           + (f", {karta['archiv']}" if karta.get("archiv") else "") + f"  ({k})"]
    if karta.get("url"):
        out.append(f"  {karta['url']}")
    if rok:
        for typ, sn, jak in odhady_roku(karta, rok, druh, ves):
            co = f"{rok}" + (f", {DRUHY[typ]}" if typ in DRUHY else "")
            out.append(f"  → {co}: začni na sn. {sn} ({jak})" if sn else f"  {co}: odhad snímku nejde, {jak}")
    for p, popis in (("rejstrik", "rejstřík"), ("razeni", "řazení"), ("pismo", "písmo"), ("jazyk", "jazyk")):
        if karta.get(p):
            out.append(f"  {popis}: {karta[p]}")
    for p, popis in (("chybi", "chybí"), ("tipy", "tip")):
        out += [f"  {popis}: {x}" for x in karta.get(p, [])]
    body = karta.get("body", [])
    if vse:
        for b in body:
            co = [b.get("type"), b.get("year") and str(b["year"]) + (f"–{b['year_to']}" if b.get("year_to") else ""), b.get("place"), b.get("page"),
                  b.get("letters") and f"rejstřík {b['letters']}", b.get("months"), b.get("note")]
            out.append(f"  sn. {b['scan']}: " + " ".join(str(x) for x in co if x))
    elif body:
        out.append(f"  známé snímky: {len(body)} (sn. {body[0]['scan']}–{body[-1]['scan']}; pamet.py kniha {k})")
    return out


def rozsah_roku(karta):
    r = [int(x) for h in karta.get("roky", {}).values() for x in re.findall(r"\d{4}", h)]
    r = r or [b["year"] for b in karta.get("body", []) if b.get("year")]
    return (min(r), max(r)) if r else None


def pokryva(karta, rok, druh):
    roky = karta.get("roky") or {}
    if druh and roky and druh not in roky:
        return False
    if not rok:
        return True
    if druh in roky:
        r = [int(x) for x in re.findall(r"\d{4}", roky[druh])]
        return min(r) <= rok <= max(r)
    r = rozsah_roku(karta)
    return not r or not roky or r[0] <= rok <= r[1]   # z pouhých bodů knihu nevylučovat


def v_nazvu(ves, nazev):
    """Je obec v názvu knihy jako samostatné jméno? („Lhota“ ne v „Horní Lhota“ ani v „Lhota nad Labem“)"""
    slova = re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*|[^\w\s]|\d+", nazev)
    n = len(ves.split())
    velke = lambda w: len(w) > 2 and w[0].isupper() and not w.isupper()
    for i in range(len(slova) - n + 1):
        if sdileni.norm(" ".join(slova[i:i + n])) == ves and not (i and velke(slova[i - 1])) \
                and not (i + n < len(slova) and (velke(slova[i + n]) or slova[i + n] in ("u", "nad", "pod", "na", "v"))):
            return True
    return False


def obec(ves, rok=None, druh=None, okres=None):
    """Řádky o vsi; prázdný seznam = paměť ji nezná. Vsi téhož jména v různých okresech se nemíchají."""
    n = sdileni.norm
    jmena_vsi = lambda z: {n(x) for x in (z["ves"], *z.get("jine", []))}
    vsi = [z for _, z in sorted(nacti("obce").items()) if n(ves) in jmena_vsi(z) and (not okres or n(okres) == n(z["okres"]))]
    out, fary = [], []
    for z in vsi:
        out.append(f"{z['ves']}, okres {z['okres']}" + (f" (také {', '.join(z['jine'])})" if z.get("jine") else ""))
        obdobi = sorted(z.get("obdobi", []), key=lambda o: (o.get("od") or 0, o.get("do") or 9999))
        for o in obdobi:
            zdroj = "; ".join(x for x in (o.get("jak"), o.get("zdroj")) if x)
            out.append(f"  {o.get('od', '?')}–{o.get('do', '?')} fara {o['fara']}" + (f", {o['archiv']}" if o.get("archiv") else "")
                       + (f"  [{zdroj}]" if zdroj else ""))
        for i, a in enumerate(obdobi):
            for b in obdobi[i + 1:]:
                od, do = max(a.get("od") or 0, b.get("od") or 0), min(a.get("do") or 9999, b.get("do") or 9999)
                if n(a["fara"]) != n(b["fara"]) and od <= do and (not rok or od <= rok <= do):
                    out.append(f"  Hledej v obou: {a['fara']} i {b['fara']} ({od or '?'}–{do if do < 9999 else '?'})")
        fary.append({n(o["fara"]) for o in obdobi if not rok or (o.get("od") or 0) <= rok <= (o.get("do") or 9999)})
    if len(vsi) > 1:
        out.insert(0, f"Pozor, vsí jména {ves} je v paměti víc. Vyber podle okresu (okres=…).")
    jmena = set().union({n(ves)}, *map(jmena_vsi, vsi))
    vybrane, vedle = [], 0
    for k, karta in sorted(knihy().items(), key=lambda x: (rozsah_roku(x[1]) or (9999, 0), x[0])):
        mista = {n(x) for x in karta.get("obce", [])} | {n(b["place"]) for b in karta.get("body", []) if b.get("place")}
        jeji = n(karta.get("fara", "")) in set().union(*fary)
        if not (jeji or mista & jmena or n(karta.get("fara", "")) == n(ves) or any(v_nazvu(j, karta.get("nazev", "")) for j in jmena)):
            continue
        if pokryva(karta, rok, druh):
            vybrane.append((jeji, k, karta))
        else:
            vedle += 1
    for jeji in (True, False):
        cast = [(k, karta) for j, k, karta in vybrane if j == jeji]
        if not cast:
            continue
        if not jeji:
            ruzne = {n(karta["fara"]) for _, karta in cast if karta.get("fara")}
            out.append("Knihy, kde je ves toho jména" + (" (ověř podle fary, že je to tvoje ves):" if vsi or len(ruzne) > 1 else ":"))
        elif len(vsi) > 1:
            out.append("Knihy těchto far:")
        for k, karta in cast[:NEJVIC_KNIH]:
            out += ["  " + x for x in radky_karty(k, karta, rok, druh, ves, strucne=not rok)]
        if len(cast) > NEJVIC_KNIH:
            out.append(f"  (a dalších {len(cast) - NEJVIC_KNIH}; výběr zúží rok a druh zápisů)")
    if vedle:
        out.append(f"(další knihy vsi v paměti: {vedle}, pro jiné roky nebo druh zápisů)")
    return [f"Paměť z dřívějšího čtení, {ves}:"] + out if out else []


# ---------- ruční zápis ----------

def pole(argumenty, zna):
    out = {}
    for a in argumenty:
        k, rovna, v = a.partition("=")
        if not rovna or k not in zna or not v.strip():
            sys.exit(f"Nerozumím „{a}“. Piš pole=hodnota, pole: {', '.join(zna)}.")
        out[k] = v.strip()
    if ma_jmeno(" | ".join(out.values()), _jmena()):
        sys.exit("V textu je jméno osoby z rodokmenu. Paměť je společná všem projektům, patří do ní jen fary a knihy. Nic jsem nezapsal.")
    return out


def zapis_obec(ves, argumenty):
    p = pole(argumenty, ("okres", "fara", "od", "do", "archiv", "jak", "zdroj", "jine"))
    okres = p.pop("okres", None)
    if not okres:
        sys.exit("Chybí okres=…: vsí téhož jména bývá víc a bez okresu by se v paměti slily.")
    jine = [x.strip() for x in p.pop("jine", "").split(",") if x.strip()]
    for k in ("od", "do"):
        if k in p:
            if not re.fullmatch(r"1[4-9]\d\d|20\d\d", p[k]):
                sys.exit(f"„{k}“ má být rok, ne „{p[k]}“.")
            p[k] = int(p[k])
    if p.get("od", 0) > p.get("do", 9999):
        sys.exit("„od“ je později než „do“.")
    if p.get("jak", JAK[0]) not in JAK:
        sys.exit(f"„jak“ má být jedno z: {', '.join(JAK)}.")
    if not jine and "fara" not in p or (p and "fara" not in p):
        sys.exit("Chybí fara=… (nebo jen jine=… pro jiný název vsi).")
    with zmena("obce") as d:
        n = sdileni.norm
        z = next((z for z in d.values() if n(z["okres"]) == n(okres) and n(ves) in [n(x) for x in (z["ves"], *z.get("jine", []))]), None)
        if z is None:
            z = d[f"{ves}, okres {okres}"] = {"ves": ves, "okres": okres}
        if jine:
            z["jine"] = sorted(set(z.get("jine", [])) | set(jine))
        if p:
            obdobi = z.setdefault("obdobi", [])
            stejne = next((o for o in obdobi if sdileni.norm(o["fara"]) == sdileni.norm(p["fara"]) and navazuje(o, p)), None)
            if stejne:   # doplnění téhož období; oddělená období téže fary zůstanou zvlášť, mezi nimi mohla ves patřit jinam
                roky = {k: f(o[k] for o in (stejne, p) if k in o) for k, f in (("od", min), ("do", max)) if k in stejne or k in p}
                stejne.update({**p, **roky})
            else:
                obdobi.append(p)
    print("\n".join(obec(ves, okres=okres)) or "Paměť je vypnutá (RODOKMEN_PAMET=ne).")


def navazuje(a, b):
    return (a.get("od") or 0) <= (b.get("do") or 9999) + 1 and (b.get("od") or 0) <= (a.get("do") or 9999) + 1


def zapis_kniha(text, argumenty):
    k, s = najdi_klic(text)
    p = pole(argumenty, (*TEXTY, *SEZNAMY))
    if not k:
        sys.exit("Svazek nemá v data/svazky.json adresu knihy, podle které by se poznala v jiném projektu.")
    with zmena("knihy") as d:
        if not s and "://" not in text and k not in d:
            sys.exit(f"Knihu „{text}“ neznám. Zadej klíč z data/svazky.json nebo adresu knihy.")
        karta = d.setdefault(k, {}).setdefault("rucne", {})
        if "://" in text or s:
            karta["url"] = s["url"] if s else text
        for pole_, h in p.items():
            if pole_ in SEZNAMY:
                cil = karta.setdefault(SEZNAMY[pole_], [])
                cil += [x for x in ([y.strip() for y in h.split(",")] if pole_ == "obce" else [h]) if x and x not in cil]
            else:
                karta[pole_] = h
    kniha(k)


def karta(text, vse=True):
    """Řádky o knize; prázdný seznam = paměť ji nezná."""
    k, _ = najdi_klic(text)
    znama = knihy().get(k)
    return radky_karty(k, znama, vse=vse) if znama else []


def kniha(text):
    radky = karta(text)
    print("\n".join(radky) if radky else f"O knize {text} v paměti nic není.")
    return 0 if radky else 1


def dvojice(text, pagina=False):
    """[(snímek, "12r")] ke knize, pro folio.py."""
    k, _ = najdi_klic(text)
    out = []
    for b in knihy().get(k, {}).get("body", []):
        strana = str(b.get("page") or "")
        m = re.search(r"(\d+)\s*([rv]?)\s*$", strana)
        if m and pagina == (not m[2] and bool(re.match(r"\s*(str|p)", strana))):
            out.append((b["scan"], m[1] + m[2]))
    return out


def smaz(co, text, navic=None):
    vic = f"„{navic}“ u „{text}“" if navic else f"„{text}“"
    with zmena("obce" if co == "obec" else "knihy") as d:
        pred = json.dumps(d)
        if co == "obec":
            ves, _, okres = (x.strip() for x in text.partition(", okres "))
            stejne = [k for k, z in d.items() if sdileni.norm(z["ves"]) == sdileni.norm(ves) and (not okres or sdileni.norm(z["okres"]) == sdileni.norm(okres))]
            if len(stejne) > 1:
                sys.exit("Vsí toho jména je v paměti víc, napiš celé: " + " | ".join(stejne))
            for k in stejne:
                if navic is None:
                    del d[k]
                else:
                    d[k]["obdobi"] = [o for o in d[k].get("obdobi", []) if sdileni.norm(o["fara"]) != sdileni.norm(navic)]
        elif (k := najdi_klic(text)[0]) in d:
            if navic is None:
                del d[k]
            else:
                for c in [*d[k].get("projekty", {}).values(), d[k].get("rucne", {})]:
                    if "body" in c:
                        c["body"] = [b for b in c["body"] if str(b["scan"]) != navic]
        if json.dumps(d) == pred:
            sys.exit(f"{vic} v paměti není.")
    print("smazáno (předchozí stav je v souboru .bak)" + ("; co je v datech projektu, oprav i tam, jinak se to vrátí" if co == "kniha" else ""))


def main(a):
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    if a[0] == "stav" and len(a) == 1:
        if VYPNUTO:
            print("Paměť je vypnutá (RODOKMEN_PAMET=ne).")
            return 0
        znam = knihy()
        print(f"{SLOZKA}\nvsí s farou: {len(nacti('obce'))}, knih: {len(znam)}, známých snímků: {sum(len(k.get('body', [])) for k in znam.values())}")
        return 0
    if a[0] == "nauc" and len(a) == 1:
        knih, zmen = nauc()
        print(f"knih v projektu: {knih}, nových nebo doplněných v paměti: {zmen}")
        return 0
    if a[0] == "obec" and 2 <= len(a) <= 5 and all(re.fullmatch(r"\d{4}|[NOZ]|okres=.+", x) for x in a[2:]):
        rok = next((int(x) for x in a[2:] if re.fullmatch(r"\d{4}", x)), None)
        druh = next((x for x in a[2:] if x in DRUHY), None)
        radky = obec(a[1], rok, druh, next((x[6:] for x in a[2:] if x.startswith("okres=")), None))
        print("\n".join(radky) if radky else f"O obci {a[1]} v paměti nic není. Kam patřila, zjisti podle portaly.md a zapiš (pamet.py zapis obec).")
        return 0 if radky else 1
    if a[0] == "kniha" and len(a) == 2:
        return kniha(a[1])
    if a[0] == "zapis" and len(a) > 3 and a[1] in ("obec", "kniha"):
        (zapis_obec if a[1] == "obec" else zapis_kniha)(a[2], a[3:])
        return 0
    if a[0] == "smaz" and len(a) in (3, 4) and a[1] in ("obec", "kniha"):
        smaz(*a[1:])
        return 0
    sys.exit(__doc__.strip())


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (KeyError, TypeError, AttributeError) as e:
        sys.exit(f"Paměť v {SLOZKA} má jiný tvar, než čekám ({type(e).__name__}: {e}). Předchozí stav je v souborech .bak.")
    except (Poskozena, OSError) as e:
        sys.exit(f"{e}" if isinstance(e, Poskozena) else f"Do paměti {SLOZKA} nejde zapsat nebo číst ({e}). "
                 "Jinou složku nastaví proměnná RODOKMEN_PAMET.")
