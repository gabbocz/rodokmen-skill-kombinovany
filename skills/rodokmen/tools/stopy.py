#!/usr/bin/env python3
"""Stopy v tom, co už máš: opakující se kmotři a svědci a kdo se vystřídal v domě. Bez sítě, než se otevře další kniha.

Použití (z kořene projektu):
  stopy.py kmotri [příjmení]   -> kdo je kmotrem nebo svědkem u víc zápisů a u kterých; „příbuzný?“ = stejné nebo podobné
                                  příjmení má někdo z rodokmenu
  stopy.py domy [obec [čp.]]   -> domy, o kterých mluví víc zpráv: roky a příjmení v pořadí, jak se v domě objevila (dřívější
                                  hospodář bývá tchán); s číslem domu vypíše všechny zprávy podle let
  stopy.py domy --chybi [obec] -> co ještě zjistit o domech rodiny (majitelé, mapa, osud domu, text, fotka), od domu,
                                  ve kterém žilo nejvíc předků; kde hledat: portaly.md → Dějiny domu

Čte `shrnuti` v data/zaznamy.json a fakta v data/osoby.py. Je to návod, kde hledat, ne doklad: kmotři bývali i ustálení
(učitel, kostelník, porodní bába) a dům mohl změnit majitele prodejem (metodika.md → Okruh rodiny a sousedů).
"""
import collections, json, os, re, sys
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data  # noqa: E402
from export_struktura import Places, _stem_given, _stem_surname, parse_name  # noqa: E402
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEJVIC = 25
V = "A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ"
M = "a-záčďéěíňóřšťúůýžľĺŕôäöüß"
VETA = re.compile(rf"(?<!\bčp)(?<!\bč)(?<!\broz)(?<!\bsv)(?<!\bst)(?<!\bml)[.](?=\s+[{V}„])")
JMENO = re.compile(rf"(?:\b(v|ve|z|ze|na|u|do|od|pod|nad)\s+)?\b([{V}][{M}]+(?:\s+[{V}][{M}]+)?)(?:\s+\(\?\))?\s+(?:roz\.\s+)?([{V}][{M}]+)\b")
DUM = re.compile(r"\bč(?:p)?\.\s*(\d+)(?:/(?:\d+|[IVXL]+)\b)?")


def nacti():
    ns = osoby_data.soubor(os.path.join(ROOT, "data", "osoby.py"))

    def data(jmeno, jinak):
        cesta = os.path.join(ROOT, "data", jmeno)
        return json.load(open(cesta, encoding="utf-8-sig")) if os.path.exists(cesta) else jinak
    return ns.get("P", {}), [s for s in ns.get("SIDE", []) if isinstance(s, dict)], data("zaznamy.json", []), data("mista.json", {})


def rok(text):
    m = re.search(osoby_data.ROK, osoby_data.DUM.sub("", str(text or "")))
    return int(m[1]) if m else None


def prijmeni(jmeno):
    return parse_name(re.sub(r"[(*†].*", "", jmeno)).get("surname") or ""


def kmen(jm):
    """Vlček i Vlčková, Novák i Nováková."""
    s = _stem_surname(jm)
    return s[:-1] if s.endswith("k") and len(s) > 3 else s


def koho(P, SIDE):
    """{klíč zápisu: [(číslo, jméno)]} – komu zápis patří."""
    out = collections.defaultdict(list)
    for k, p in P.items():
        for r in p.get("r", []):
            out[r].append((k, p.get("n", "")))
    for s in SIDE:
        for r in s.get("r", []):
            out[r].append((s.get("k"), s.get("n", "")))
    return out


def lide_kolem(shrnuti):
    """Jména kmotrů a svědků z vět, které o nich mluví; „ve Velké Lhotě“ jméno není."""
    for veta in VETA.split(shrnuti or ""):
        m = re.search(r"(?i)\b(kmot[rř]|svěd[ek]|svědc|družb)\w*", veta)
        if m:
            for predlozka, krestni, jm in JMENO.findall(veta[m.end():]):
                if not predlozka and not re.match(r"(?i)kmot|svěd|družb", krestni):
                    yield krestni, jm


def kmotri(P, SIDE, zaznamy, jen=None):
    patri, lide = koho(P, SIDE), {}
    for z in zaznamy:
        for krestni, jm in lide_kolem(z.get("shrnuti")):
            o = lide.setdefault((_stem_given(krestni).replace("z", "s"), kmen(jm)), dict(jmeno=f"{krestni} {jm}", zapisy={}))
            o["zapisy"][z["klic"]] = z
    v_rode = collections.defaultdict(list)
    for k, p in sorted(P.items()):
        if not osoby_data.zastupny(p) and prijmeni(p["n"]):
            v_rode[kmen(prijmeni(p["n"]))].append((k, p["n"]))
    vyber = [(kl, o) for kl, o in lide.items() if len(o["zapisy"]) > 1 and (not jen or kmen(jen) == kl[1])]
    # napřed ti, jejichž příjmení v rodokmenu je, ale u těchto zápisů ho nikdo nemá: nečekaná vazba
    def nove(kl, o):
        return kl[1] in v_rode and not any(kmen(prijmeni(n)) == kl[1] for r in o["zapisy"] for _, n in patri[r])
    vyber.sort(key=lambda x: (not nove(*x), -len(x[1]["zapisy"]), x[1]["jmeno"]))
    for kl, o in vyber[:NEJVIC]:
        print(f"{o['jmeno']}: {len(o['zapisy'])}×")
        if kl[1] in v_rode:
            print("  příbuzný? " + ", ".join(f"{n} (č. {k})" for k, n in v_rode[kl[1]][:4]))
        for r, z in sorted(o["zapisy"].items(), key=lambda x: rok(x[1].get("datum")) or 0):
            print(f"  {rok(z.get('datum')) or '?'} {z.get('druh', '?')} {z.get('nazev', r)}  ({r})")
    if len(vyber) > NEJVIC:
        print(f"(a dalších {len(vyber) - NEJVIC}; výběr zúží příjmení)")
    return len(vyber)


def zpravy_domu(P, SIDE, zaznamy, mista):
    """{(obec, čp.): {(rok, zdroj): (popis, lidé)}} ze zápisů a faktů."""
    patri, kde = koho(P, SIDE), Places({n: {"lat": 0, **e} for n, e in mista.items()})
    nazvy = {slug: n for n, slug in kde.by_name.items()}
    dum = collections.defaultdict(dict)

    def pridej(text, rok_, popis, zdroj, lidi):
        for cast in re.split(r"[;,]\s|\s(?:a|×)\s", text or ""):
            hit = kde.find(cast)
            m = DUM.search(cast, hit[1]) if hit else None
            if m and m.start() - hit[1] < 25:
                dum[nazvy[hit[2]], int(m[1])].setdefault((rok_ or 9999, str(zdroj)), (popis, lidi))

    for k, p in P.items():
        for f in p.get("f", []):
            if isinstance(f, str):
                pridej(f, rok(f), f"{p.get('n')} (č. {k}): {f}", k, [p.get("n", "")])
    for z in zaznamy:
        pridej(z.get("shrnuti"), rok(z.get("datum")), f"{z.get('nazev', z['klic'])}  ({z['klic']})", z["klic"], [n for _, n in patri[z["klic"]]])
    return dum


def domy(P, SIDE, zaznamy, mista, obec=None, cp=None):
    dum, vyber = zpravy_domu(P, SIDE, zaznamy, mista), []
    for (ves, c), zpravy in dum.items():
        if len(zpravy) < 2 or obec and ves.lower() != obec.lower() or cp and c != cp:
            continue
        rody = {}   # příjmení v pořadí, v jakém se v domě objevila
        for _, (_, lidi) in sorted(zpravy.items()):
            for jm in filter(None, map(prijmeni, lidi)):
                rody.setdefault(kmen(jm), jm)
        vyber.append((-len(rody), -len(zpravy), ves, c, list(rody.values()), sorted(zpravy.items())))
    for _, _, ves, c, rody, zpravy in sorted(vyber, key=lambda x: x[:4])[:NEJVIC]:
        roky = [r for (r, _), _ in zpravy if r < 9999]
        print(f"{ves} čp. {c}: " + (f"{roky[0]}–{roky[-1]}, " if roky else "") + f"{len(zpravy)}×, {' → '.join(rody)}")
        if cp:
            for (r, _), (popis, _) in zpravy:
                print(f"  {r if r < 9999 else '?'} {popis}")
    if len(vyber) > NEJVIC:
        print(f"(a dalších {len(vyber) - NEJVIC}; výběr zúží obec)")
    return len(vyber)


def chybi(P, SIDE, zaznamy, mista, obec=None):
    cesta = lambda n: os.path.join(ROOT, "data", n)   # noqa: E731
    nacti_json = lambda n, jinak: json.load(open(cesta(n), encoding="utf-8-sig")) if os.path.exists(cesta(n)) else jinak   # noqa: E731
    karty = {(h.get("obec"), str(h.get("cp"))): h for h in nacti_json("domy.json", {}).get("domy", [])}
    s_fotkou = {d for x in nacti_json("dokumenty.json", []) for d in x.get("domy", [])}
    dum = {(ves, str(c)): z for (ves, c), z in zpravy_domu(P, SIDE, zaznamy, mista).items()}
    vyber = []
    for klic in {*karty, *(k for k, z in dum.items() if len(z) > 1)}:
        ves, c = klic
        if obec and str(ves).lower() != obec.lower():
            continue
        h, lidi = karty.get(klic) or {}, {n for _, l in dum.get(klic, {}).values() for n in l if n}
        mapa = h.get("mapa") or {}
        ceho = [co for co, je in (("majitelé", (h.get("majitele") or {}).get("rada")), ("stará mapa", mapa.get("obrazek")),
                                  ("dnešní místo (georef)", mapa.get("georef") or not mapa.get("obrazek")), ("osud domu", h.get("udalosti")),
                                  ("text (kontext)", h.get("kontext")), ("fotka", h.get("id") in s_fotkou)) if not je]
        if ceho:
            vyber.append((-max(len(lidi), len(h.get("lidi") or [])), str(ves), c, bool(h), ceho))
    vyber.sort()
    for n, ves, c, ma, ceho in vyber[:NEJVIC]:
        print(f"{ves} čp. {c} ({-n} {'předek' if n == -1 else 'předci' if -5 < n < -1 else 'předků'}): " + ("" if ma else "není v domy.json; ") + "chybí " + ", ".join(ceho))
    if len(vyber) > NEJVIC:
        print(f"(a dalších {len(vyber) - NEJVIC}; výběr zúží obec)")
    if vyber:
        print("Kde hledat a v jakém pořadí: reference/portaly.md → Dějiny domu. Co neseženeš na webu, dej do data/archivni_dotazy.md.")
    return len(vyber)


def main(a):
    if a[:2] == ["domy", "--chybi"] and len(a) < 4:
        if not chybi(*nacti(), *a[2:]):
            print("U žádného domu nic nechybí, nebo o domech rodiny ještě nic nevíme.")
        return 0
    if not (a and (a[0] == "kmotri" and len(a) < 3 or a[0] == "domy" and len(a) < 4 and (len(a) < 3 or a[2].isdigit()))):
        sys.exit(__doc__.strip())
    P, SIDE, zaznamy, mista = nacti()
    if a[0] == "kmotri":
        if not kmotri(P, SIDE, zaznamy, *a[1:]):
            print("Žádný kmotr ani svědek se neopakuje. Piš je do shrnuti zápisu („Kmotři: Jan Novák, rolník, a …“), pak se najdou.")
    elif not domy(P, SIDE, zaznamy, mista, *a[1:2], *map(int, a[2:])):
        print("O žádném domě nemluví víc zpráv. Dům se pozná z „obec čp. N“; obec musí být v data/mista.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
