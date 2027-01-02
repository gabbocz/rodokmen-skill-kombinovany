#!/usr/bin/env python3
"""Co se v rodině opakuje: jména, povolání, rodiště, vysoký věk a příčiny úmrtí předků. Počítá pro tištěnou knihu
(tools/kniha.py) to, co web ukazuje v Rodokmenu a v U nás v rodině; prahy a pravidla drž stejné jako
web/src/lib/unas-core.ts. Sám nic nespouští.
"""
import re, unicodedata
import export_struktura, priciny_web
from osoby_data import zije

MIN = dict(jmena=20, prace=12, mista=12, vek=8, priciny=6, temat=3)   # méně údajů = téma vypadne; méně témat = celá kapitola


def klic_jmena(jm):
    """Jedno jméno v různých zápisech: Mariana a Marianna, Josef a Jozef."""
    s = "".join(c for c in unicodedata.normalize("NFD", jm) if not unicodedata.combining(c)).lower()
    return re.sub(r"(.)\1", r"\1", s).replace("s", "z")


def skupiny(polozky):
    """[(klíč, popisek, osoba)] → [(popisek, [osoby])] od nejčastější; popisek je nejčastější podoba."""
    podle = {}
    for klic, popisek, n in polozky:
        e = podle.setdefault(klic, ({}, []))
        e[0][popisek] = e[0].get(popisek, 0) + 1
        if n not in e[1]:
            e[1].append(n)
    return sorted(((max(p, key=p.get), sorted(ns)) for p, ns in podle.values()), key=lambda x: (-len(x[1]), min(x[1])))


def vedouci(sk):
    """Popisky, o kterých věta smí říct, že jsou nejčastější: jeden, nebo dva se stejným počtem (aspoň 3). Jinak nic."""
    nej = [p for p, ns in sk if len(ns) == len(sk[0][1])] if sk else []
    return nej if nej and len(sk[0][1]) >= 3 and len(nej) <= 2 else []


def retez(lide, kanon):
    """Nejdelší řada rodič → dítě uvnitř skupiny, od nejstaršího; [] když nikdo nenavazuje."""
    lide, pamet = set(lide), {}

    def nahoru(n, cesta=()):
        if n not in pamet:
            dal = [nahoru(r, (*cesta, n)) for r in (kanon(2 * n), kanon(2 * n + 1)) if r in lide and r not in cesta and r != n]
            pamet[n] = [n] + max(dal, key=len, default=[])
        return pamet[n]
    nej = max((nahoru(n) for n in sorted(lide)), key=len, default=[])
    return nej[::-1] if len(nej) > 1 else []


def vek(narozen, umrti):
    """(věk, přesně) při úmrtí z dat událostí; jen z roků je věk o rok nejistý. None, když některé datum není jisté."""
    if not narozen or not umrti or any(d.get("q") != "exact" or d.get("uncertain") for d in (narozen, umrti)):
        return None
    let = umrti["y"] - narozen["y"]
    if all(d.get("m") and d.get("d") for d in (narozen, umrti)):
        return let - ((umrti["m"], umrti["d"]) < (narozen["m"], narozen["d"])), True
    return let, False


def pokolik(v):
    """Věk, kterého se člověk dožil určitě: z pouhých roků o jeden méně."""
    return v[0] if v[1] else v[0] - 1


REMESLO = re.compile(r"(?:ec|[aáe]ř|[aá]r|ník|tel)$")   # „panský myslivec“, který export nemá mezi povoláními


def _povolani(text):
    """„rychtář a sedlák v Uhersku, později…“ → [rychtář, sedlák]; věta místo povolání → []."""
    if re.search(r"\b(syn|dcera|dcéra|otec|vdov\w+|žena)\b", text):
        return []
    cast = [x.strip() for x in re.split(r"\s+a\s+", re.split(r"[,;(]|\s(?:v|ve|vo|na|u|z|ze|zo)\s", text)[0])]
    return [x for x in cast if re.fullmatch(r"[^\W\d_A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][^\W\d_]*(?: [^\W\d_]+)?", x) and len(x) > 3]


def spocitej(osoby, P, mista, zaznamy, prepisy, pole, kanon, jazyk="cs", preloz=lambda t: t, remesla=False):
    """Témata nad předky `osoby`. Žijící se nepočítají nikdy. Vrací slovník jen s tématy, na která je dost údajů.
    S `remesla` přidá všechna povolání včetně jediných a hranici počtu témat nechá na volajícím."""
    obce = export_struktura.Places(mista)
    jm, prace, rodiste, veky, pric = {"M": [], "F": []}, [], [], {}, []
    s_povolanim = set()
    for n in osoby:
        p = P[n]
        if zije(p) or p.get("st") == "unk":
            continue
        muz = p["sex"].upper().startswith("M") if p.get("sex") else n % 2 == 0
        prvni = (export_struktura.parse_name(p["n"]).get("given") or "").split(" ")[0]
        if re.match(r"[^\W\d_]{2}", prvni) and prvni[0].isupper():
            jm["M" if muz else "F"].append((klic_jmena(prvni), prvni, n))
        ud = [export_struktura.parse_fact(f, obce) for f in p.get("f", []) if f.strip()]
        for e in ud:
            if e["type"] != "occupation" and not (e["type"] == "other" and e["raw"].strip()[0].islower() and not re.search(r"\d", e["raw"])):
                continue
            for x in _povolani(preloz(e["raw"]).strip()):
                if e["type"] == "occupation" or REMESLO.search(x):
                    prace.append((x.lower(), x, n))
                    s_povolanim.add(n)
        nar = next((e for e in ud if e["type"] == "birth"), {})
        umr = next((e for e in ud if e["type"] == "death" and e.get("date")), {})
        obec = next((o for o in mista if export_struktura.slugify(o) == nar.get("place")), None)
        if obec:
            rodiste.append((obec, obec, n))
        if (v := vek(nar.get("date"), umr.get("date"))) and 0 < v[0] <= 110:
            veky[n] = v
        z = next((r for r in p.get("r") or [] if zaznamy.get(r, {}).get("druh") == "Z"), None)
        for e in ud:
            if z and e["type"] in ("death", "burial"):
                e["record"] = z
        pr, _ = priciny_web.najdi(dict(events=ud, living=False, name=p["n"]), zaznamy, prepisy, pole)
        if pr:
            pric.append((pr["id"], pr["name"][jazyk], n, pr["group"]))
    out = {}
    if len(jm["M"]) + len(jm["F"]) >= MIN["jmena"]:
        muzi, zeny = ([x for x in skupiny(jm[k]) if len(x[1]) > 1] for k in "MF")
        if muzi and zeny:
            out["jmena"] = dict(muzi=muzi, zeny=zeny)
    if len(s_povolanim) >= MIN["prace"] and (sk := [x for x in skupiny(prace) if len(x[1]) > 1]):
        out["prace"] = dict(sk=sk)
    if len(rodiste) >= MIN["mista"] and (sk := [x for x in skupiny(rodiste) if len(x[1]) > 1]):
        out["mista"] = dict(sk=sk)
    stari = sorted((n for n, v in veky.items() if pokolik(v) >= 80), key=lambda n: (-pokolik(veky[n]), n))
    if len(veky) >= MIN["vek"] and len(stari) > 1:
        out["vek"] = dict(lide=stari, veky=veky)
    if len(pric) >= MIN["priciny"]:
        sk = skupiny([x[:3] for x in pric])
        druhy = skupiny([(g, g, n) for *_, n, g in pric])
        nej = vedouci(druhy)
        jasna = len(nej) == 1 and len(druhy[0][1]) >= .3 * len(pric)
        out["priciny"] = dict(sk=sk, znamych=len(pric), skupina=nej[0] if jasna else None, lide=druhy[0][1] if jasna else [])
    if remesla:
        return dict(out, remesla=skupiny(prace))
    return out if len(out) >= MIN["temat"] else {}
