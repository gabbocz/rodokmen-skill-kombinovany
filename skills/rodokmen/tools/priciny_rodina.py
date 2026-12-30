"""Kdo z rodiny má zapsanou příčinu úmrtí, komu chybí a kde se na ni ptát. Čtou ho dalsi.py (--priciny, --zadost) a zdravi.py.

Pravidla podle doby (Česko), ověřeno v textu zákonů ve znění k 1. 1. 2025:
  1. 1. 1950 – 30. 6. 2001  kniha úmrtí má sloupec „příčina smrti“ (268/1949 Sb. § 12 písm. e). Doslovný výpis nese všechno,
                             co v knize stojí (301/2000 Sb. § 24 odst. 2); úmrtní list příčinu nemá (§ 31).
  od 1. 7. 2001             kniha příčinu nemá (301/2000 Sb. § 21). Osoby blízké mají právo na zdravotnickou dokumentaci
                             zemřelého (372/2011 Sb. § 33 odst. 4).
  Kdo smí žádat: rodina (§ 25 odst. 1 a 7, výčet § 8a odst. 6), 30 let po zápisu kdokoli (§ 25b). Kniha jde do archivu
  75 let po posledním zápisu (§ 23). Rozhoduje den zápisu, ne úmrtí.
Slovensko: 154/1994 Z. z. § 15 příčinu v knize nemá, účinný od 1. 1. 1995; do té doby platil 268/1949. Doslovný výpis jen
  úřadům (§ 18 odst. 5), rodina smí do knihy nahlédnout a psát si poznámky (§ 18 odst. 1; znění k 1. 1. 2023).
Před rokem 1784: ve sdíleném indexu matrik má příčinu z let 1750–1783 nejvýš každé desáté úmrtí, z let 1790–1870 asi 70–90 %.
"""
import datetime, re, unicodedata
import osoby_data
import priciny

SLOUPEC_OD, SLOUPEC_DO = (1950, 1, 1), (2001, 6, 30)
SK_DO = (1994, 12, 31)
VEREJNE_LET, ARCHIV_LET = 30, 75
ZEME = re.compile(r"(?i)\b(německo|deutschland|germany|rakousko|österreich|austria|polsko|polska|poland|maďarsko|magyarország|hungary|ukrajina|rusko|usa|spojené státy|"
                  r"united states|francie|france|itálie|italia|chorvatsko|hrvatska|srbsko|rumunsko|slovinsko|kanada|canada|argentina|velká británie|"
                  r"united kingdom|england|švýcarsko|schweiz|belgie|nizozemsko|austrálie|australia|izrael|litva|lotyšsko|estonsko|bělorusko)\b")
_SOUROZENEC = re.compile(r"(?i)^\W*((?:\w+\s+){0,2}?)(bratr|sestra|sourozenec|brat|dvojče)\b")
_NEVLASTNI = re.compile(r"(?i)nevlast|polorod|pokrevn|napůl")
_SNAD = re.compile(r"(?i)\b(snad|asi|možn|nejsp|prý|pravděp|údajn|zřejm|domněl)|\?")
_CIZI = re.compile(r"(?i)manžel|snach|švagr|zeť|tchán|tchyn|nevlastní (?:otec|matka)")


def _datum(iv):
    """((r, m, d) jisté datum nebo None, rok nebo None) z intervalu osoby_data."""
    if not iv or iv[0][0] < 0 or iv[1][0] > 9000:
        return None, None
    return (iv[0] if iv[0] == iv[1] else None), (iv[0][0] if iv[0][0] == iv[1][0] else None)


def vztah(gen, zena):
    """Předek o `gen` generací výš."""
    if gen == 0:
        return "osoba, pro kterou je přehled"
    z = ["otec", "děd", "praděd"] if not zena else ["matka", "babička", "prababička"]
    return z[gen - 1] if gen <= 3 else f"{'praprababička' if zena else 'prapraděd'}" if gen == 4 else f"předek v {gen}. generaci"


def _sourozenec(rel, zena):
    jm, gen = [("bratr", "sestra"), ("strýc", "teta"), ("prastrýc", "prateta")], rel.bit_length() - 1
    return jm[gen][zena] if gen < 3 else ("sestra " if zena else "bratr ") + (f"předka v {gen}. generaci" if gen > 3 else "prababičky" if rel % 2 else "praděda")


def strana(rel):
    """Čtvrtina rodiny, kam předek s číslem `rel` (vůči osobě přehledu) patří: 4–7; rodiče 2–3; osoba sama 1."""
    while rel > 7:
        rel //= 2
    return rel


def vuci(k, koren):
    """Číslo předka k vůči osobě `koren` (ta = 1), nebo None, když to její předek není."""
    posun = k.bit_length() - koren.bit_length()
    return None if posun < 0 or k >> posun != koren else (1 << posun) | (k & ((1 << posun) - 1))


def _y(text):
    """(rok narození, rok úmrtí) ze jména bočního příbuzného „Jan Novák (1865–1920)“, „(†)“, „(* 1870)“."""
    z = " ".join(re.findall(r"\(([^)]*)\)", text)) or text
    m = re.search(r"†\D{0,12}(?:\d{1,2}\.\s*){0,2}(1[5-9]\d\d|20\d\d)", z) or re.search(r"[–-]\s*(?:\w+\s+|\d{1,2}\.\s*){0,2}(1[5-9]\d\d|20\d\d)\s*$", z.strip())
    return int(m[1]) if m else None


def _tyz(a, b):
    """Jeden člověk zapsaný dvakrát: stejné místo ve stromu, křestní jméno a aspoň jeden rok, druhý si neodporuje."""
    roky = [(a["nar"][1], b["nar"][1]), (a["umr"][1], b["umr"][1])]
    jm = [_bez(c["jmeno"].split(" ")[0])[:4] for c in (a, b)]
    return a["rel"] == b["rel"] and jm[0] == jm[1] and any(x and x == y for x, y in roky) and not any(x and y and x != y for x, y in roky)


def lide(ns, koren=1):
    """Zemřelí i žijící pokrevní příbuzní osoby `koren`, které data znají: předci, boční příbuzní (SIDE) a PARTNERI.
    Každý jednou, i když stojí ve stromu dvakrát. `stupen` = stupeň příbuznosti (1 rodiče a sourozenci, 2 prarodiče,
    strýcové a tety…), None = nepokrevní nebo vztah z dat nejde poznat."""
    P = {k: v for k, v in ns.get("P", {}).items() if isinstance(k, int) and k > 0}
    SAME = {a: b for a, b in ns.get("SAME", {}).items() if isinstance(a, int) and isinstance(b, int)}
    osoby_data.doplnit_odhady(P, SAME)

    def kanon(k):
        videno = set()
        while k in SAME and k not in videno:
            videno.add(k)
            k = SAME[k]
        return k
    def jista(k):
        return k.bit_length() <= koren.bit_length() or P.get(kanon(k), {}).get("st", "unk") in ("doc", "fam") and jista(k // 2)
    kde = {}
    for k in sorted({*P, *SAME}):
        if (rel := vuci(k, koren)) is not None:
            kde.setdefault(kanon(k), []).append(rel)
    out = []
    for k, rels in kde.items():
        p = P.get(k)
        cisla = [(koren << (r.bit_length() - 1)) | (r & ((1 << (r.bit_length() - 1)) - 1)) for r in rels]
        if not p or osoby_data.zastupny(p):
            continue
        nar, umr, _ = osoby_data._data_osoby(p)
        rel = min(rels)
        gen = rel.bit_length() - 1
        f_umrti = next((f for f in osoby_data._fakta(p) if f.startswith("†")), "")
        out.append(dict(typ="predek", id=k, k=k, rel=rel, rels=rels, gen=gen, stupen=gen, zena=bool(k % 2) if k > 1 else p.get("sex") == "F",
                        vztah=vztah(gen, k % 2 if k > 1 else p.get("sex") == "F"), jmeno=re.split(r"\s*[*†(]", p.get("n", ""))[0], y=p.get("y") or "", st=p.get("st", "unk"),
                        nar=_datum(nar), umr=_datum(umr) if umr else (None, osoby_data._rok_umrti(p)), fakt=f_umrti,
                        pricina=next((x for f in osoby_data._fakta(p) if (x := priciny.pricina_faktu(f))), ""),
                        text=" ".join(osoby_data._fakta(p)), r=p.get("r", []), zije=osoby_data.zije(p), jista=any(map(jista, cisla))))
    P_id = {id(c) for c in out}
    for typ, sez in (("partner", ns.get("PARTNERI", [])), ("side", ns.get("SIDE", []))):
        for i, x in enumerate(sez if isinstance(sez, list) else []):
            if not isinstance(x, dict) or not x.get("n"):
                continue
            t = str(x.get("t", ""))
            fakta = [f for f in x.get("f", []) if isinstance(f, str)]
            if typ == "partner":
                rod = next((kanon(r) for r in x.get("rodice", []) if isinstance(r, int) and kanon(r) in kde), None)
                rel = min(kde[rod]) // 2 or 1 if rod else None      # sourozenec předka o generaci níž
                dite = rod is not None and min(kde[rod]) == 1       # rodič je sám `koren`: jeho dítě
                if rod is None and not (x.get("partner") in P and vuci(x["partner"], koren) is not None):
                    continue
                sour, zena, popis = rod is not None, x.get("sex") == "F", t.split(".")[0]
                pul = sour and not dite and (len({r for r in x["rodice"] if isinstance(r, int)}) < 2 or bool(_NEVLASTNI.search(popis)))
            else:
                k = kanon(x.get("k")) if isinstance(x.get("k"), int) else None
                if k not in kde:
                    continue
                rel, m = min(kde[k]), _SOUROZENEC.match(t) or _SOUROZENEC.match(str(x["n"]))
                m = None if m and _CIZI.search(m[1]) else m
                sour, zena, dite, popis = bool(m), bool(m and m[2].lower() == "sestra"), False, m[0] if m else ""
                pul = bool(m and _NEVLASTNI.search(m[1]))
            gen = rel.bit_length() - 1 if rel else None
            jm = re.split(r"\s*[(*†,]", str(x["n"]))[0].strip()
            p = dict(n=x["n"], y=x.get("y") or "", f=fakta)
            nar, umr, _ = osoby_data._data_osoby(p)
            rok_u = osoby_data._rok_umrti(p) if fakta or x.get("y") else _y(str(x["n"]))
            rok_n = osoby_data.rok_narozeni(p) if typ == "partner" else osoby_data.rok_side(x)
            rok_n = None if rok_n == rok_u else rok_n        # „Jana (†2015)“: rok_side bere první rok
            f_umrti = next((f for f in fakta if f.startswith("†")), "")
            m = priciny.OZNACENA.search(t)
            pric = next((y for f in fakta if (y := priciny.pricina_faktu(f))), "") or (priciny.pricina_faktu("† " + t[m.start():]) if m else "")
            clovek = dict(typ=typ, id=x.get("id") or f"{x.get('k')} {jm}", k=x.get("k"), rel=rel, rels=[rel] if rel else [], gen=gen,
                          stupen=1 if dite else gen + 1 + pul if sour else None, zena=zena,
                          dite=dite, vztah=("dcera" if zena else "syn") if dite else ("nevlastní " if pul else "") + _sourozenec(rel, zena) if sour else "další příbuzný" if typ == "side" else "partner předka",
                          jmeno=jm, y=x.get("y") or (f"{rok_n or ''}–{rok_u or ''}" if rok_n or rok_u else ""), st="", nar=_datum(nar) if nar else (None, rok_n),
                          umr=_datum(umr) if umr and _datum(umr)[1] else (None, rok_u), fakt=f_umrti, pricina=pric, text=t + " " + " ".join(fakta), r=x.get("r", []),
                          zije=osoby_data.side_zije(x, P, SAME) if typ == "side" else False,
                          jista=not _SNAD.search(popis) and (rel is None or jista((koren << gen) | (rel & ((1 << gen) - 1)))))
            tyz = next((c for c in out if id(c) not in P_id and _tyz(c, clovek)), None)     # týž sourozenec v PARTNERI i v SIDE
            if tyz:
                tyz["pricina"] = tyz["pricina"] or pric
                tyz["r"] = list(dict.fromkeys([*tyz["r"], *clovek["r"]]))
                continue
            out.append(clovek)
    return sorted(out, key=lambda c: (c["stupen"] if c["stupen"] is not None else (c["gen"] or 0) + 1, c["rel"] or 1, c["typ"] != "predek", c["jmeno"]))


def vek(c):
    """Věk při úmrtí v letech, nebo None. Jen z let zapsaných u osoby; o rok se může lišit, když chybí den."""
    (n, rn), (u, ru) = c["nar"], c["umr"]
    if n and u:
        return u[0] - n[0] - ((u[1], u[2]) < (n[1], n[2]))
    return ru - rn if rn and ru else None


# ---------- kde se ptát ----------

def stat(c, mista, data_mist):
    """„cz“, „sk“, „jinde“ podle obce úmrtí; „?“ = obec z faktu není v mista.json."""
    m = mista.find(re.sub(r"\([^)]*\)", " ", re.sub(priciny.OZNACENA.pattern + ".*", "", c["fakt"]))) if c["fakt"] else None
    if not m:
        return "?", ""
    jmeno = next((n for n, slug in mista.by_name.items() if slug == m[2]), "")
    d = data_mist.get(jmeno) or {}
    popis = f"{d.get('dotaz', '')} {d.get('osm', '')}"
    if re.search(r"(?i)slovens|slovakia", popis):
        return "sk", jmeno
    return ("jinde" if ZEME.search(popis) and not re.search(r"(?i)česk|czech", popis) else "cz"), jmeno


def kam(c, zeme, dnes=None):
    """(kde, jak) pro jedno úmrtí. kde: kniha | urad | rodina | nejiste | neznamo"""
    dnes = dnes or datetime.date.today()
    den, rok = c["umr"]
    od, do = (den, den) if den else ((rok, 1, 1), (rok, 12, 31))
    if zeme == "jinde":
        return "neznamo", "úmrtí mimo Česko a Slovensko: co tamní matrika zapisovala a kdo smí žádat, nástroj neví"
    if zeme == "sk":
        if od > SK_DO:
            return "rodina", "slovenská kniha úmrtí příčinu od 1. 1. 1995 nemá; zeptej se rodiny. Zda ji sdělí lékař nebo nemocnice, nemáme ověřené"
        if rok >= 1950:
            return "urad", ("slovenský matričný úrad: do konce roku 1994 se příčina zapisovala, ale doslovný výpis vydává jen úřadům; rodina smí do knihy nahlédnout "
                            "a opsat si ji (154/1994 Z. z. § 18; ověřeno ve znění k 1. 1. 2023, před cestou si zavolej)")
    if rok <= dnes.year - ARCHIV_LET - 1:
        text = "kniha zemřelých na webu archivu" + (" (kde slovenské knihy jsou, viz slovensko.md)" if zeme == "sk" else "")
        if rok < 1784:
            text += "; před rokem 1784 v ní příčina většinou není"
        elif rok > dnes.year - 115 and zeme != "sk":
            text += ", a když tam ještě není, matriční úřad (do archivu jde až 75 let po posledním zápisu)"
        return "kniha", text
    if zeme == "sk":
        return "urad", "slovenský matričný úrad: rodina smí do knihy nahlédnout (154/1994 Z. z. § 18)"
    if od > SLOUPEC_DO:
        return "rodina", "matrika ji od 1. 7. 2001 nezapisuje: rodina, nebo zdravotnická dokumentace, na kterou mají právo osoby blízké (372/2011 Sb. § 33 odst. 4)"
    kdokoli = do < (dnes.year - VEREJNE_LET, dnes.month, dnes.day)
    text = "matriční úřad v místě úmrtí, doslovný výpis z knihy úmrtí: " + ("vydá ho komukoli, od zápisu uplynulo 30 let" if kdokoli else
                                                                      "vydá ho členům rodiny (manžel, partner, rodiče, děti, sourozenci, prarodiče, vnuci, pravnuci), ostatním až 30 let po zápisu")
    if do > SLOUPEC_DO:
        return "nejiste", text + ". Příčinu má jen zápis pořízený do 30. 6. 2001; je-li pozdější, zeptej se rodiny nebo lékaře"
    if den and den > (2001, 5, 31):
        text += ". Pozor, rozhoduje den zápisu: červencový zápis už příčinu nemá"
    return "urad", text


# ---------- příčina, která už v datech je, jen ne ve faktu ----------

def _bez(s):
    return "".join(x for x in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(x))


def _zapis_osoby(c, z):
    """Patří zápis o úmrtí téhle osobě? U citovaných zápisů rozhoduje datum nebo rok úmrtí."""
    if z.get("druh") != "Z":
        return ""
    m = re.search(r"(?:(\d{1,2})\.\s*(\d{1,2})\.\s*)?(1[5-9]\d\d|20\d\d)", str(z.get("datum") or ""))
    (den, rok), jmeno = c["umr"], _bez(c["jmeno"].split(" ")[0])
    if not m:
        return ""
    if den and m[1] and abs((datetime.date(*den) - datetime.date(int(m[3]), int(m[2]), int(m[1]))).days) <= 4:
        return "datum"
    if rok and rok == int(m[3]) and not (den and m[1]) and jmeno and (jmeno[:4] in _bez(str(z.get("klic", "")))
                                                               or re.search(rf"zemrela?\s+(?:\w+\s+)?{re.escape(jmeno[:4])}", _bez(z.get("shrnuti") or ""))):
        return "rok a jméno"
    return ""


def v_datech(c, zaznamy, prepisy):
    """[(znění, odkud)]: příčina ve faktu bez „příčina:“ nebo v přepisu či souhrnu zápisu, který osoba cituje."""
    if c["pricina"]:
        return []
    out = []
    if (u := priciny.neoznacena(c["fakt"])):
        out.append((u, "ve faktu úmrtí, jen bez „příčina:“"))
    for r in c["r"]:
        z = zaznamy.get(r) or {}
        try:
            podle = _zapis_osoby(c, z)
        except ValueError:      # 31. 2. a podobné v datu zápisu hlásí kontrola.py
            continue
        if podle:
            zneni, odkud = priciny.pricina_zapisu(z, prepisy.get(r))
            if zneni:
                out.append((zneni, f"{odkud} zápisu {r}"))
    if c["typ"] == "side" and not out and (m := priciny._NA.search(c["text"])) and (u := priciny.ve_vete(" na " + c["text"][m.end():m.end() + 80])):
        out.append((u, "v poznámce u příbuzného"))
    return out


# ---------- žádost ----------

def _den(d):
    return f"{d[2]}. {d[1]}. {d[0]}"


def zadost(c, zeme, obec, dnes=None):
    """Text žádosti o doslovný výpis; odesílá ho uživatel. [V závorkách] zůstává, co data nevědí."""
    dnes = dnes or datetime.date.today()
    (nar, rok_n), (umr, rok_u) = c["nar"], c["umr"]
    kdokoli = (umr or (rok_u, 12, 31)) < (dnes.year - VEREJNE_LET, dnes.month, dnes.day)
    zemrel = "zemřela" if c["zena"] else "zemřel"
    narozen = "narozena" if c["zena"] else "narozen"
    kdo = {1: "dítě", 2: "vnuk / vnučka", 3: "pravnuk / pravnučka"}.get(c["stupen"]) if c["typ"] == "predek" else None
    proc = ("Od zápisu úmrtí uplynulo 30 let, žádám podle § 25b odst. 1 zákona č. 301/2000 Sb." if kdokoli else
            "Žádám jako člen rodiny podle § 25 odst. 1 písm. a) a odst. 7 zákona č. 301/2000 Sb. Vztah k zemřelé osobě: "
            + (f"{kdo} [nech, co platí]" if kdo else "[doplň]") + ". Příbuznost dokládám [rodné, případně oddací listy].")
    return "\n".join([
        f"Matriční úřad {obec or '[obec, kde osoba zemřela]'}", "",
        "Žádost o doslovný výpis z knihy úmrtí", "",
        f"Žádám o doslovný výpis z knihy úmrtí (může být i kopií zápisu) pro tuto osobu:",
        f"jméno a příjmení: {c['jmeno']}" + (" [doplň příjmení v době úmrtí]" if c["zena"] else ""),
        f"{narozen}: {_den(nar) if nar else rok_n or '[doplň, víš-li]'}",
        f"{zemrel}: {_den(umr) if umr else str(rok_u) + ' [den doplň, víš-li]'}, {obec or '[obec]'}", "",
        proc,
        "Prosím o výpis se všemi údaji zapsanými v knize (§ 24 odst. 2), tedy i s příčinou smrti ze sloupce, který matriky vedly podle § 12 písm. e) zákona č. 268/1949 Sb." if rok_u >= 1950 else
        "Prosím o výpis se všemi údaji zapsanými v knize (§ 24 odst. 2), tedy i s příčinou smrti, je-li v zápisu uvedena.", "",
        "Jméno, datum narození a adresa žadatele: [doplň]", "Datum a podpis: [doplň]"])
