#!/usr/bin/env python3
"""Co znamenala příčina smrti ze starého zápisu: dnešní význam, skupina, jak jistý výklad je a co se za slovem může skrývat.
Bez sítě, nic nemění. Slovník je v priciny_data.py.

Použití:
  priciny.py "an der Abzehrung" ["Schlagfluß" …]   -> výklad každého slova
  priciny.py --soubor slova.txt                     -> jedno slovo na řádek, na konci kolik jich slovník zná

Výklad není diagnóza. Původní znění nech v datech tak, jak stojí v zápisu (reference/data.md).
"""
import functools, os, re, sys, unicodedata
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # noqa: E402
from priciny_data import NEVIME, POJMY, SKUPINY, TOTEZ, ZDROJE  # noqa: E402
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

_NIC_NERIKA = {"neduh", "bolest", "zanet", "obycejna"}   # vedle určitější příčiny nic nepřidají
JISTOTA = {"jasne": "jasné", "nejspis": "nejspíš", "neurcite": "neurčité"}
PORADI = ("jasne", "nejspis", "neurcite")
OZNACENA = re.compile(r"(?i)\bp[řr][íi][čc]ina(?:\s+(?:smrti|úmrtí))?\s*:\s*")
NETVRDI = re.compile(r"(?i)\b(asi\b|snad|prý|patrně|možn|nejsp|pravděp|podezř|zřejm|nejist|zdá se|údajn|domněl|nebyl|neměl|nemá|nikdy|není|bez\b|ne\b|strach|obav|prevenc|vyloučen|místo|sklon)|\?")   # „asi“, „prý“, „nebyl to“: příčina to jistě není


# ---------- srovnání pravopisu ----------

_SKUPINY = (("sch", "S"), ("ch", "X"), ("tz", "z"), ("cz", "c"), ("th", "t"), ("ph", "f"), ("ck", "k"), ("d", "t"), ("ie", "e"),
            ("ei", "ai"), ("w", "v"), ("q", "k"))


@functools.lru_cache(maxsize=20000)
def srovnej(text):
    """Stejná kostra pro různý pravopis téhož slova: Freÿß = Fraiß, Wodnatelnost = vodnatelnost, Abzährung = Abzehrung."""
    s = text.lower().replace("ß", "ss").replace("ſ", "s").replace("β", "ss").replace("ä", "e").replace("æ", "e")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    s = s.replace("y", "i").replace("j", "i")
    for co, cim in _SKUPINY:
        s = s.replace(co, cim)
    s = re.sub(r"(?<=[aeiou])h(?=[lmnrt])", "", s)
    s = re.sub(r"[^a-zSX*|]+", " ", s)
    return re.sub(r"([a-z])\1+", r"\1", s).strip()


def _vzor(tvar):
    s = srovnej(tvar)
    zleva, zprava = s.startswith("*"), s.endswith("*")
    slova = [re.escape(w).replace(r"\*", r"[a-zSX]*") for w in s.strip("*").split()]
    if zprava:
        slova[-1] = re.sub("i$", "[ie]", slova[-1])      # epidemi* i pro „epidemie“, kde se „ie“ srovnalo na „e“
    return ((r"[a-zSX]*" if zleva else "") + r"\s?".join(slova) + (r"[a-zSX]*" if zprava else ""), len(s.replace("*", "")))


@functools.lru_cache(maxsize=1)
def _vzory():
    """Všechny tvary v jednom pořadí: delší (přesnější) dřív, aby „Brustwassersucht“ nenašla jen „Wassersucht“."""
    out = {}
    for i, p in enumerate(POJMY):
        for t in p["tvary"]:
            rx, delka = _vzor(t)
            if delka and rx not in out:
                out[rx] = (delka - t.startswith("*"), i)
    razeni = sorted(out.items(), key=lambda x: -x[1][0])
    return [(re.compile(rf"(?<![a-zSX]){rx}(?![a-zSX])"), i) for rx, (_, i) in razeni]


@functools.lru_cache(maxsize=1)
def _rychly():
    """Jeden velký výraz: většina textů nemá žádný zásah a nemusí projít všemi tvary."""
    return re.compile(r"(?<![a-zSX])(?:" + "|".join(rx.pattern[len(r"(?<![a-zSX])"):-len(r"(?![a-zSX])")] for rx, _ in _vzory()) + r")(?![a-zSX])")


@functools.lru_cache(maxsize=1)
def _zakladni():
    """Celé tvary pro přibližné hledání (překlep písaře nebo čtenáře)."""
    return sorted({(srovnej(t.strip("*")).replace(" ", ""), i) for i, p in enumerate(POJMY) for t in p["tvary"]
                   if len(srovnej(t.strip("*")).replace(" ", "")) >= 6})


def _seznam(tvary):
    return re.compile(r"^(?:" + "|".join(_vzor(t)[0] for t in tvary.split("|")) + r")(?![a-zSX])")


_TOTEZ, _NEVIME = _seznam(TOTEZ), _seznam(NEVIME)
_PREDLOZKA = re.compile(r"^(?:(?:" + "|".join(sorted({srovnej(w) for w in (
    "an am na in im ex od aus vor von vom zu po pro cum mit s der den dem die das einer einem einen ein nemoc příčina smrti Krankheit zemřel zemřela "
    "umřel umřela gestorben").split()}, key=len, reverse=True)) + r")\s+)+")


def _lev(a, b, mez):
    if abs(len(a) - len(b)) > mez:
        return mez + 1
    radek = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        novy = [i]
        for j, y in enumerate(b, 1):
            novy.append(min(radek[j] + 1, novy[-1] + 1, radek[j - 1] + (x != y)))
        if min(novy) > mez:
            return mez + 1
        radek = novy
    return radek[-1]


def _priblizne(s):
    """Nejbližší tvar do jedné chyby na šest písmen, jen když je jediný. Slovo i celý text bez mezer."""
    jadro = _PREDLOZKA.sub("", s)
    if len(jadro.split()) > 3:       # v delší větě je podobné slovo skoro vždy náhoda
        return None
    for slovo in dict.fromkeys([jadro.replace(" ", "")] + jadro.split()):
        if len(slovo) < 6 or len(slovo) > 30:
            continue
        mez = 1 if len(slovo) < 14 else 2
        nej = {}
        for t, i in _zakladni():
            if t[0] != slovo[0]:
                continue
            d = _lev(slovo, t, mez)
            if d > mez and 8 <= len(t) < len(slovo):     # „Keuchhnsten“: chyba uvnitř kmene, dál jen koncovka
                d = min(_lev(slovo[:n], t, 1) for n in (len(t), len(t) + 1))
                d = 9 if d > 1 else d
            if d <= mez:
                nej[i] = min(d, nej.get(i, 9))
        if nej:
            d = min(nej.values())
            kdo = [i for i, x in nej.items() if x == d]
            if len(kdo) == 1:
                return kdo[0]
    return None


# ---------- výklad ----------

def _najdi(s):
    """[(začátek, konec, pořadí pojmu)] bez překryvů, podle místa v textu."""
    if not _rychly().search(s) and not _rychly().search(_PREDLOZKA.sub("", s).replace(" ", "")):
        return []
    jadro = _PREDLOZKA.sub("", s)
    volne, out = list(s), []
    for rx, i in _vzory():
        for m in rx.finditer("".join(volne)):
            out.append((m.start(), m.end(), i))
            volne[m.start():m.end()] = "#" * (m.end() - m.start())
    # „Lungen Sucht“, „Brust Wasser“: rozdělená složenina má přednost, když celá sedí na delší tvar
    if 1 < len(jadro.split()) <= 3 and s.endswith(jadro):
        for rx, i in _vzory():
            if rx.fullmatch(jadro.replace(" ", "")):
                if not out or len(rx.pattern) > max(len(x.pattern) for x, j in _vzory() if j in {o[2] for o in out} and x.search(s)):
                    return [(len(s) - len(jadro), len(s), i)]
                break
    return sorted(out)


def vyloz(zneni, rok=None, od_rodiny=False):
    """Výklad příčiny: dict(zneni, pojmy=[pojem…], jistota, nejiste_cteni, priblizne, stav).
    stav: znam | totez | nevime | neznam. `rok` úmrtí a `od_rodiny` rozhodnou, zda slovo brát v dnešním významu."""
    zneni = (zneni or "").strip(" .,;„“\"")
    out = dict(zneni=zneni, pojmy=[], jistota=None, nejiste_cteni=bool(re.search(r"\(\?\)|\[\?\]|\?|…|\[\.\.", zneni)), priblizne=False, stav="neznam")
    s = srovnej(re.sub(r"\[[^\]]*kr\]|\(\?\)|\[\?\]", " ", zneni))
    if not s or re.fullmatch(r"[\W_]*", s):
        out["stav"] = "nevime"
        return out
    zasahy = _najdi(s)
    if not zasahy:
        jadro = _PREDLOZKA.sub("", s)
        if _TOTEZ.match(s) or _TOTEZ.match(jadro):
            out["stav"] = "totez"
            return out
        if _NEVIME.match(jadro):
            out["stav"] = "nevime"
            return out
        i = _priblizne(s)
        if i is None:
            return out
        zasahy, out["priblizne"] = [(0, 0, i)], True
    dnes = od_rodiny or bool(rok and rok >= 1950)
    videno = {}
    for _, _, i in zasahy:
        p = POJMY[i]
        videno.setdefault(p["id"], dict(p, jistota=p["dnes"] if dnes else p["jistota"]))
    pojmy = list(videno.values())
    pojmy = [p for p in pojmy if p["id"] not in _NIC_NERIKA] or pojmy
    out.update(pojmy=pojmy, stav="znam")
    out["jistota"] = max((p["jistota"] for p in pojmy), key=PORADI.index)
    if out["nejiste_cteni"]:
        out["jistota"] = "neurcite"
    if out["priblizne"] and out["jistota"] == "jasne":
        out["jistota"] = "nejspis"
    return out


def text_vykladu(v):
    """Jedna věta pro člověka; u neurčitých slov i to, co mohou skrývat."""
    if v["stav"] == "totez":
        return "totéž co u předchozího zápisu na stránce – podívej se výš"
    if v["stav"] == "nevime":
        return "příčina neuvedena"
    if v["stav"] == "neznam":
        return "slovník ho nezná"
    casti = []
    for p in v["pojmy"]:
        casti.append(p["vyznam"] + (f"; za slovem může být: {p['skryva']}" if p["skryva"] and p["jistota"] != "jasne" else ""))
    return ("čtení je nejisté; pokud platí: " if v["nejiste_cteni"] else "") + " + ".join(casti) + (" (podobné slovo, ověř čtení)" if v["priblizne"] else "")


# ---------- příčina v datech projektu ----------

def pricina_faktu(fakt):
    """Znění příčiny z faktu „† …, příčina: …“ (za čárkou nebo v závorce), jinak ''. Závorka uvnitř („sněť (?)“) k ní patří."""
    m = OZNACENA.search(fakt or "")
    if not m or not re.match(r"\s*†", fakt):
        return ""
    zbytek, hloubka = fakt[m.end():], 0
    for i, c in enumerate(zbytek):
        if c == "(":
            hloubka += 1
            if not re.match(r"\(\s*\?\s*\)", zbytek[i:]):   # poznámka ke zdroji už příčina není
                return zbytek[:i].strip(" ,;")
        elif c == ")":
            hloubka -= 1
            if hloubka < 0:
                return zbytek[:i].strip(" ,;")
        elif c == ";" or c == "," and hloubka == 0:
            return zbytek[:i].strip(" ,;")
    return zbytek.strip(" ,;")


_VEK = re.compile(r"(?i)\b(?:ve\s+)?(?:věku\s+)?\d+\s*(?:let|roků|roky|rok|měs\w*|dn[íůy]|týd\w*|hod\w*)\b|\bve\s+stáří\s+\d+")
_NEPRICINA = re.compile(r"(?i)\b(?:poznámk|náhrobek|náhrobk|sešit|výtisk|strom|opis|deník|pohřeb|pohřben|matri[kc]|podle|od rodiny|vdov|výměn|domkář|hrob|čp\.|fol\.|str\.|sn\.)")
_UKAZUJE = re.compile(r"(?i)(?:^|[\s,(])(?:na|an(?:\s+de[rnm])?|am|následkem|v důsledku|kvůli|zemřela?\s+(?:na)?|pro)\s+$")
_SLABE = {"bolest", "neduh", "obycejna", "nahla_smrt", "zuby", "cervi", "hlad", "slabost", "krvaceni", "po_narozeni", "stari", "porod", "mocove", "dna", "dusevni", "mor", "vole",
          "uduseni", "zanet", "bred", "deloha", "plicni_vada", "srdce", "uraz", "nasili", "horka_nemoc"}   # ve volném textu mívají jiný význam


def neoznacena(fakt):
    """Příčina, která ve faktu úmrtí stojí bez „příčina:“ („† 1867 Holice na choleru“, „(zánět plic, 78 let)“). Jen návrh."""
    m = _neoznacena(fakt)
    return fakt[m[0]:m[1]] if m else ""


def _neoznacena(fakt):
    """(začátek, konec) neoznačené příčiny ve faktu."""
    if not re.match(r"\s*†", fakt or "") or OZNACENA.search(fakt):
        return None
    for i, m in enumerate(re.finditer(r"[^,;()]+", fakt)):
        cast = _VEK.sub(lambda x: " " * len(x[0]), m[0])
        if _NEPRICINA.search(cast) and not re.search(r"\bna\s+\w", cast):
            continue
        u = ve_vete(cast)
        if not u:
            continue
        k = cast.find(u)
        pred = cast[:k]
        if u[0].isupper() and not _UKAZUJE.search(pred) and (i == 0 or re.search(r"[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][^\W\d_]*\s+$", pred)):
            continue                      # obec před první čárkou (Nešťovice, Krč) nebo příjmení (Karel Mrtvice)
        return m.start() + k, m.start() + k + len(u)
    return None


def ve_vete(text):
    """Nejkratší kus volného textu, ve kterém slovník poznal nemoc: „… zemřel na zánět plic ve věku …“ → „zánět plic“.
    Slova s běžným jiným významem (porod, stáří, hlad…) jen za „na“ nebo „an der“."""
    slova = list(re.finditer(r"[^\W\d_]+", text))
    for i in range(len(slova)):
        for j in range(min(len(slova), i + 4), i, -1):
            kus = text[slova[i].start():slova[j - 1].end()]
            if re.search(r"[.;\n|/\[\]]", kus):
                continue
            s = srovnej(kus)
            z = _najdi(s)
            if not z or z[0][0] != 0 or z[-1][1] != len(s):
                continue
            if any(POJMY[x[2]]["id"] in _SLABE for x in z) and not _UKAZUJE.search(text[:slova[i].start()]):
                continue
            return kus
    return ""


_SLOUPEC = re.compile(r"(?is)\[[^\]]*(?:nemoc|příčin|krankheit|todesart|todesursache|spůsob smrti|způsob smrti|morbus|a halál oka)[^\]]*\]\s*([^\[\n]+)")
_NA = re.compile(r"(?i)\b(?:zemřela?|zemřel\(a\)|skonala?|umřela?|úmrtí|smrt)\b(?:[^.;]|(?<=\d)\.){0,140}?\b(?:na|následkem|v důsledku)\s+")


# Názvy sloupců a data nejsou příčina: „Alter“ v záhlaví je věk, „24. Septemb.“ není sepse.
_NADPIS = re.compile(r"(?i)(?:krankheit|todes(?:art|ursache)|art des todes|krankheit u(?:nd|\.) todesart|lebens(?:jahre|alter|tage)|alter|jahre?|tage?|monate?|religion|"
                     r"geschlecht|männlich|weiblich|katholisch|nahmen?|namen? .*|haus.{0,12}|sterbe(?:zeit|tag|monat)|begraben|stand|charakter|příčina(?: smrti| úmrtí)?|nemoc(?: a .*)?|"
                     r"(?:z|s)působ smrti|druh smrti|stáří|věk|léta|náboženství|pohlaví|jméno.*|dům.*|číslo.*|morbus|aetas|annus|dies|a halál oka)")
_MESIC = re.compile(r"(?i)\d.*\b(?:jan|jän|feb|mär|mar|apr|mai|may|jun|jul|aug|sept?|okt|oct|nov|dez|dec|[789]b|xb|led|úno|bře|dub|kvě|červ|srp|zář|říj|list|pros)\w*|\b(?:septemb\w*|septb\w*|[789]ber|7bris)\b")


def _bez_uredniho(text):
    """Znění bez podpisu lékaře a čísla ohledacího listu."""
    return re.split(r"(?i)[.,;]?\s+(?:(?:MU)?Dr\b|l[ií]s(?:t|\.|\b)|ohl(?:ed|aš|\.)|úmrtní|cedul|č(?:ís)?\.|N(?:ro|[ro])\b)|\s/\s", text)[0].strip(" ,.;/|")


def pochybnost(text, zacatek, konec):
    """„ (?)“, když text o příčině na daném místě pochybuje: „prý zemřel 3. 5. na tyfus“, „tyfus (asi)“, „tyfus (?)“; jinak ''."""
    pred = re.split(r"(?<=[^\W\d_]{3}[.;])\s+(?=[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ„])|\n", text[:max(zacatek, 0)])[-1]
    pred = re.sub(r"(?i)\b(?:asi|možná|snad|nejspíš)\s+(?=[\d(]|v\s|na\s(?:jaře|podzim|přelomu))", "", pred)         # „asi 1850“ pochybuje o roku
    za = re.match(r"\s*,?\s*\(([^)]*)\)", text[konec:])
    return " (?)" if NETVRDI.search(pred) or za and (NETVRDI.search(za[1]) or not za[1].strip(" ?")) else ""


def pricina_zapisu(zaznam, prepis=None):
    """(znění, odkud) příčiny ze zápisu o úmrtí: sloupec přepisu, jinak známé slovo v přepisu, souhrnu a překladu."""
    prepis = prepis or {}
    orig, shrnuti, cs = prepis.get("orig") or "", zaznam.get("shrnuti") or "", prepis.get("cs") or ""
    for text, odkud in ((orig, "přepis"), (shrnuti, "souhrn"), (cs, "překlad")):
        if (m := OZNACENA.search(text)):
            zneni = re.split(r"[;.\n(]", text[m.end():])[0]
            return zneni.strip(" ,„“") + pochybnost(text, m.start(), m.end() + len(zneni)), odkud
    if (m := _SLOUPEC.search(orig)) and vyloz(m[1])["stav"] != "neznam":
        return _bez_uredniho(m[1]), "přepis"
    radky = [r for r in orig.split("\n") if not re.match(r"(?i)\s*\[(?:záhlaví|hlavička)", r) and sum(bool(_NADPIS.fullmatch(k.strip(" []:.…"))) for k in r.split("|")) < 2]
    kusy = [k for r in radky for k in re.split(r"\s*[|/–]\s*", r) if k and not _MESIC.search(k) and not _NADPIS.fullmatch(k.strip(" []:.…"))]
    for k in kusy:
        k = re.sub(r"\[[^\]]*\]", " ", k).strip()
        if k and len(k) < 60 and (v := vyloz(k))["stav"] == "znam" and not v["priblizne"] and ve_vete(" an der " + k):
            return _bez_uredniho(k), "přepis"
    for text, odkud in ((shrnuti, "souhrn"), (cs, "překlad")):
        for m in _NA.finditer(text):
            if (u := ve_vete(" na " + text[m.end():m.end() + 80])):
                i = text.find(u, m.end())
                return u + pochybnost(text, i, i + len(u)), odkud
    return "", ""


# ---------- výpis ----------

def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__.strip())
        return
    if a[0] == "--soubor":
        if len(a) < 2 or not os.path.exists(a[1]):
            sys.exit("--soubor potřebuje existující soubor.")
        with open(a[1], encoding="utf-8-sig") as f:
            slova = [l.strip() for l in f if l.strip()]
    else:
        slova = a
    zna = 0
    for w in slova:
        v = vyloz(w)
        zna += v["stav"] != "neznam"
        znacka = " + ".join(dict.fromkeys(SKUPINY[p["skupina"]] for p in v["pojmy"]))
        print(f"{w} → {text_vykladu(v)}" + (f" [{znacka}; {JISTOTA[v['jistota']]}]" if v["pojmy"] else ""))
        if a[0] != "--soubor":
            zdroje = list(dict.fromkeys(z for p in v["pojmy"] for z in p["zdroj"]))
            if v["pojmy"]:
                print("   zdroj: " + ("; ".join(ZDROJE[z][0] for z in zdroje) if zdroje else "bez zdroje, jen obvyklý výklad"))
    if len(slova) > 1:
        print(f"Slovník rozumí {zna} z {len(slova)}.")


if __name__ == "__main__":
    main(sys.argv[1:])
