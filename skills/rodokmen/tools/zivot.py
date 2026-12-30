#!/usr/bin/env python3
"""Život předka ve větách pro tištěnou knihu (tools/kniha.py): z faktů v data/osoby.py skládá „Narodil se 14. února 1890
v Holicích čp. 112.“ jako stránka předka na webu (web/src/lib/moments.ts). Nic nevynechá: co neumí říct větou, napíše
tak, jak to ve faktu stojí. Sám nic nespouští.
"""
import collections, re
import export_struktura as X
import opakuje, priciny, sazba

MESICE = {"cs": "ledna února března dubna května června července srpna září října listopadu prosince".split(),
          "sk": "januára februára marca apríla mája júna júla augusta septembra októbra novembra decembra".split()}
SLOVA = {
    "cs": dict(roce="v roce", pred="před rokem", pred_dnem="před", po="po roce", po_dni="po", asi="asi ", mezi="v letech {a} až {b}", obec="v obci",
               narozen="Narodil{a} se", krest="Pokřtěn{a} byl{a}", zemrel="Zemřel{a}", vek="ve věku {v} let", pohreb=("Pohřbili ho", "Pohřbili ji"),
               prace="Živil{a} se jako", prace2="V zápisech stojí i jako", byl="byl{a}", snatek=("Oženil se", "Vdala se"), partner=("nevěsta", "ženich"),
               vzali="Vzali se", pochazi="Pocházel{a}", zil="Žil{a}", bydliste="Bydliště: ", pricina="Příčina smrti: ", provd="Provdaná", poradi=" ({n}. sňatek)", tamtez="tamtéž", prezil=("ji přežil", "ho přežila"), nejiste="datum není jisté", cp="čp."),
    "sk": dict(roce="v roku", pred="pred rokom", pred_dnem="pred", po="po roku", po_dni="po", asi="asi ", mezi="v rokoch {a} až {b}", obec="v obci",
               narozen="Narodil{a} sa", krest="Pokrsten{y} bol{a}", zemrel="Zomrel{a}", vek="vo veku {v} rokov", pohreb=("Pochovali ho", "Pochovali ju"),
               prace="Živil{a} sa ako", prace2="V zápisoch stojí aj ako", byl="bol{a}", snatek=("Oženil sa", "Vydala sa"), partner=("nevesta", "ženích"),
               vzali="Zobrali sa", pochazi="Pochádzal{a}", zil="Žil{a}", bydliste="Bydlisko: ", pricina="Príčina smrti: ", provd="Vydatá", poradi=" ({n}. sobáš)", tamtez="tamtiež", prezil=("ju prežil", "ho prežila"), nejiste="dátum nie je istý", cp=f"č.{sazba.NBSP}d."),
}
_SLOVESO = re.compile(r"(?!\w*(?:tel|král|kráľ|manžel|sokol|orel)\b)\w+(?:l|la)\b")
_TRPNY = re.compile(r"(?!(?:člen|syn|jelen|kmen)\b)\w+(?:en|ena|[lv]án|[lv]ána|jat|jata|ený|ená|[lv]aný|[lv]aná)\b")


def kdy(d, j):
    """Datum do věty: „14. února 1890“, „v roce 1858“, „asi v roce 1720“, „před rokem 1785“."""
    s, q = SLOVA[j], d.get("q")
    if q == "range" and d.get("y2"):
        t = s["mezi"].format(a=d["y"], b=d["y2"])
    elif d.get("d") and d.get("m"):
        den = f'{d["d"]}. {MESICE[j][d["m"] - 1]} {d["y"]}'
        t = {"approx": s["asi"], "before": "", "after": ""}.get(q, "") + den
        if q in ("before", "after"):
            t = f'{s["pred_dnem" if q == "before" else "po_dni"]} {d["d"]}. {d["m"]}. {d["y"]}'
    else:
        rok = f'{d["m"]}/{d["y"]}' if d.get("m") else str(d["y"])
        t = f'{s["pred_dnem" if d.get("m") else "pred"]} {rok}' if q == "before" else f'{s["po_dni" if d.get("m") else "po"]} {rok}' if q == "after" else (s["asi"] if q == "approx" else "") + f'{s["roce"]} {rok}'
    return t + (f' ({s["nejiste"]})' if d.get("uncertain") else "")


def kde(e, mista, j):
    """„v Holicích čp. 112“; obec bez 6. pádu v mista.json je „v obci Holice“."""
    obec = next((o for o in mista if X.slugify(o) == e.get("place")), None)
    t = ""
    if obec:
        t = mista[obec].get("v") if isinstance(mista[obec], dict) and mista[obec].get("v") and j == "cs" else f'{SLOVA[j]["obec"]} {obec}'
    elif e.get("placeName"):
        t = f'{SLOVA[j]["obec"]} {e["placeName"]}'
    if t and e.get("placeUncertain"):
        t += " (?)"
    return t + (f' {SLOVA[j]["cp"]}{" " if j == "cs" else sazba.NBSP}{e["house"]}' if e.get("house") else "")


def _veta(*casti):
    t = re.sub(r"\s{2,}", " ", " ".join(c for c in casti if c)).strip().rstrip(".,; ")
    return t[:1].upper() + t[1:] + "." if t else ""


def _zbytek(e):
    """Co z faktu o narození nebo úmrtí nezapadlo do věty: text a poznámky ze závorek."""
    t = (", " + e["text"]) if e.get("text") else ""
    roky = [str(y) for y in e.get("years", [])]
    pozn = [*e.get("notes", []), *roky]
    return t + (f' ({"; ".join(pozn)})' if pozn else "")


def _ostatni(raw, muz, j):
    """Volný fakt jako věta; jinak přesně to, co v něm stojí."""
    s, a = SLOVA[j], "" if muz else "a"
    d, text = X.parse_date(raw)
    text = text.strip(" ,")
    if not text:
        return raw
    if d and d.get("q") in ("exact", "approx", "before", "after", "range"):
        uvod = kdy(d, j)
        if m := re.match(r"(\w+(?:l|la)) (se|si|sa) (.+)", text):
            return _veta(uvod, m[2], m[1], m[3])
        if _SLOVESO.match(text):
            return _veta(uvod, text)
        if _TRPNY.match(text):
            return _veta(uvod, s["byl"].format(a=a), text)
        return f"{uvod[:1].upper() + uvod[1:]}: {text.rstrip('.')}."
    if m := re.match(r"(?:provd|vyd)\.\s*(.+)", text):
        return _veta(s["provd"], m[1])
    if not text[0].islower() or _SLOVESO.match(text) or re.match(r"[^,.:]{3,40}:\s", text):
        return _veta(text)
    return _veta(s["byl"].format(a=a), text)


def svatby(fakty, mista):
    """[(událost, fakt)] všech sňatků."""
    obce = X.Places(mista)
    return [(X.parse_fact(f, obce), f) for f in fakty if f.strip()[:1] == "×"]


def spolecna_svatba(fakty_o, fakty_m, mista, j):
    """(„Vzali se 20. června 1919 v Holicích.“, rok) ze sňatku, který mají oba (nebo ho má jen jeden a druhý žádný)."""
    so, sm = svatby(fakty_o, mista), svatby(fakty_m, mista)
    for e, _ in so or sm:
        rok = (e.get("date") or {}).get("y")
        if rok and (not so or not sm or any((x.get("date") or {}).get("y") == rok for x, _ in sm)):
            druhy = next((x for x, _ in sm if (x.get("date") or {}).get("y") == rok), {})
            e = e if (e["date"].get("d") or not (druhy.get("date") or {}).get("d")) else druhy
            misto = kde(e, mista, j) or kde(druhy, mista, j)
            return _veta(SLOVA[j]["vzali"], kdy(e["date"], j), misto), rok
    return "", None


def vety(fakty, muz, mista, j="cs", bez_svatby=None):
    """Věty života v pořadí, jak šel. `bez_svatby` = rok sňatku, který už stojí u páru."""
    return [v for *_, v in udalosti(fakty, muz, mista, j, bez_svatby)]


def udalosti(fakty, muz, mista, j="cs", bez_svatby=None):
    """[((část života 0 narození, 1 život, 3 smrt; rok), pořadí faktu, věta)]"""
    s, a = SLOVA[j], "" if muz else "a"
    tvar = lambda k: s[k].format(a=a, y="ý" if muz else "á", v="{v}")
    obce = X.Places(mista)
    ud = [(X.parse_fact(re.sub(r"\bč\. d\.", "čp.", f), obce), f.strip()) for f in fakty if f.strip()]
    nar = next((e.get("date") for e, _ in ud if e["type"] == "birth"), None)
    out = []
    prvni = min((i for i, (e, _) in enumerate(ud) if e["type"] == "occupation" and not e.get("date")), key=lambda i: (min(ud[i][0].get("years") or [0]), i), default=None)
    for i, (e, raw) in enumerate(ud):
        d, typ = e.get("date"), e["type"]
        rok = (d or {}).get("y") or min(e.get("years") or [0]) or None
        if typ in ("birth", "baptism"):
            poradi = (0, 0 if typ == "birth" else 1)
            v = _veta(tvar("narozen" if typ == "birth" else "krest"), kdy(d, j) if d else "", kde(e, mista, j) + _zbytek(e))
        elif typ == "death":
            poradi = (3, 0)
            vek = opakuje.vek(nar, d)
            v = [_veta(tvar("zemrel"), kdy(d, j) if d else "", kde(e, mista, j), s["vek"].format(v=vek[0]) if vek and vek[1] and vek[0] >= 5 else "")]
            zb, pr = _zbytek(e), priciny.pricina_faktu(raw)
            if pr and priciny.OZNACENA.search(e.get("text", "")):
                zb = ", " + re.sub(r"[\s,;]+$", "", e["text"][:priciny.OZNACENA.search(e["text"]).start()]) + e["text"][priciny.OZNACENA.search(e["text"]).end():].replace(pr, "", 1)
                v.append(_veta(s["pricina"] + pr))
                zb = zb.strip(" ,;") and ", " + zb.strip(" ,;")
                if e.get("notes"):
                    zb += f' ({"; ".join(e["notes"])})'
            v[0] = v[0][:-1] + zb + "."
            v = " ".join(v)
        elif typ == "burial":
            poradi = (3, 1)
            v = _veta(s["pohreb"][0 if muz else 1], kdy(d, j) if d else "", kde(e, mista, j) + _zbytek(e))
        elif typ == "marriage":
            if rok and rok == bez_svatby:
                continue
            poradi = (1, rok or 9999)
            par = (e.get("partner") or {}).get("name")
            v = _veta(s["snatek"][0 if muz else 1], kdy(d, j) if d else "", kde(e, mista, j) + (f', {s["partner"][0 if muz else 1]} {par}' if par else "") + _zbytek(e) + (s["poradi"].format(n=e["nth"]) if e.get("nth", 1) > 1 else ""))
        elif typ == "occupation" and not d:
            poradi = (1, 0 if i == prvni else rok or 0)
            v = _veta(tvar("prace"), re.sub(r"\s*\((?:\d{4}[,;–\s]*)+\)", "", raw)) if i == prvni else _veta(s["prace2"], raw)
        elif typ == "origin" and re.match(r"(?:z|ze|zo)\s", raw):
            poradi, v = (1, 0), _veta(tvar("pochazi"), raw)
        elif typ == "residence" and not d and not raw[0].islower():
            poradi, v = (1, rok or 0), s["bydliste"] + raw.rstrip(".") + "."
        elif typ == "residence" and not d and re.match(r"(?:v|ve|vo)\s", raw):
            poradi, v = (1, rok or 0), _veta(tvar("zil"), raw)
        else:
            poradi, v = (1, rok or 0), _ostatni(raw, muz, j)
        out.append((poradi, i, v))
    return sorted(x for x in out if x[2])


Clovek = collections.namedtuple("Clovek", "jmeno muz fakty")
_CAS = re.compile(r"((?:(?:[Vv] (?:roce|roku|letech|rokoch)|[Pp]řed|[Pp]red|[Pp]o|[Aa]si|rokem|rokom|roce|roku|a|až|\d{1,2}\.|[^\W\d]+(?= \d{4})|\d{4}) )+)((?:se|si|sa) )?(?=[^\W\d])")


def _se_jmenem(veta, jmeno):
    """„Narodil se v roce 1893.“ → „Václav se narodil v roce 1893.“; „V roce 1914 narukoval.“ → „V roce 1914 Václav narukoval.“"""
    if m := re.match(r"(\w+(?:l|la)) (se|sa) ", veta):
        return f"{jmeno} {m[2]} {m[1].lower()} {veta[m.end():]}"
    if m := re.match(r"(Pokřtěna?|Pokrsten[ýá]) (byla?|bola?) ", veta):
        return f"{jmeno} {m[2]} {m[1].lower()} {veta[m.end():]}"
    if _SLOVESO.match(veta.lower()):
        return f"{jmeno} {veta[:1].lower()}{veta[1:]}"
    if m := _CAS.match(veta):
        return f"{m[0]}{jmeno} {veta[m.end():]}"
    return f"{jmeno}: {veta}"


def _odstavec(vety_, jmeno):
    """Věty jednoho člověka za sebou: jméno v první, narození a práce v jedné větě."""
    if not vety_:
        return []
    v = [_se_jmenem(vety_[0], jmeno), *vety_[1:]]
    if len(v) > 1 and re.match(r"(Narodil|Pokřt|Pokrst)", vety_[0]) and re.match(r"(Živila? (se jako|sa ako) |(Byla?|Bola?) \w+\.$)", v[1]):
        misto = re.search(r" (?:v|ve|vo) [^,]+(?=\.$)", v[1])   # kde se narodil, tam i pracoval: místo jednou
        if misto and misto[0] in v[0]:
            v[1] = v[1].replace(misto[0], "")
        v[:2] = [f"{v[0][:-1]} a {v[1][:1].lower()}{v[1][1:]}"]
    return v


def pribeh(lide, mista, j="cs"):
    """Život dvojice (nebo jednoho z ní) jako jedno vyprávění: on, ona, svatba, co přišlo potom, a kdo koho přežil."""
    sv, rok = spolecna_svatba(lide[0].fakty, lide[1].fakty, mista, j) if len(lide) == 2 else ("", None)
    ud = [udalosti(c.fakty, c.muz, mista, j, rok) for c in lide]
    out, konec = [], []
    for c, u in zip(lide, ud):
        out += _odstavec([v for (cast, r), _, v in u if cast == 0 or cast == 1 and not (rok and rok < r < 9999)], c.jmeno)
    if sv:
        out.append(sv)
    for c, u in zip(lide, ud):
        out += _odstavec([v for (cast, r), _, v in u if cast == 1 and rok and rok < r < 9999], c.jmeno)
    obce = X.Places(mista)
    for c, u in zip(lide, ud):
        smrt = [v for (cast, _), _, v in u if cast == 3]
        d = next((e["date"] for e in (X.parse_fact(f, obce) for f in c.fakty if f.strip()[:1] == "†") if e.get("date")), {})
        konec.append((d.get("y") or 9999, d.get("q") == "exact", c, smrt))
    minule = None
    konec.sort(key=lambda x: x[0])
    for i, (r, presne, c, smrt) in enumerate(konec):
        v = _odstavec(smrt, c.jmeno)
        o = r - konec[0][0]
        if v and i and presne and konec[0][1] and o >= 2 and (m := re.match(r"(Zemřela?|Zomrela?) ", smrt[0])):
            koho = SLOVA[j]["prezil"][0 if c.muz else 1]
            v[0] = f"{c.jmeno} {koho} o {o} {_let(o, j)} a {m[1].lower()} {smrt[0][m.end():]}"
        misto = v and re.search(r" (?:v|ve|vo) (?!rok|roc|věku|veku)[^\d,.]+?(?= čp\.| ve věku| vo veku|\.$|,)", v[0])
        if misto and misto[0] == minule:
            v[0] = v[0].replace(misto[0], " " + SLOVA[j]["tamtez"], 1)
        minule = misto and misto[0]
        out += v
    return out


def _let(n, j):
    return ("roky" if n < 5 else "let") if j == "cs" else ("roky" if n < 5 else "rokov")
