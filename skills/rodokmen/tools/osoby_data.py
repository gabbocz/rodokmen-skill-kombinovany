"""Čte data/osoby.py jako data: soubor smí jen skládat hodnoty, nikdy nic spustit.

osoby.py je zapsaný v Pythonu a vkládá se do něj i text od rodiny a z cizích stromů. Kdyby se s ním dovnitř dostal kód,
nástroje by ho dřív spustily. Tady se každý řádek nejdřív porovná se seznamem povolených tvarů a jiný soubor se odmítne
s číslem řádku. Povolené: přiřazení (P = {…}, P[8] = dict(…), SIDE += […]), texty, čísla, seznamy, slovníky, dict(…)
a úpravy hotových seznamů a slovníků (.append, .extend, .insert, .update, .setdefault, del P[8]).

  import osoby_data; ns = osoby_data.nacti(text)   nebo   osoby_data.soubor(cesta)

Jsou tu i pravidla nad těmito daty, která musí mít všechny nástroje stejná: kdo může žít (reference/soukromi.md)
a nemožná nebo nepravděpodobná data (reference/matriky.md).
"""
import ast, datetime, re

UPRAVY = {"append", "extend", "insert", "update", "setdefault"}
HODNOTY = (ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.Set, ast.Subscript, ast.Starred, ast.keyword,
           ast.Load, ast.Store, ast.Del, ast.Add, ast.BitOr, ast.USub)


class NeniData(ValueError):
    pass


def _odmitni(uzel, jmeno):
    raise NeniData(f"{jmeno}, řádek {getattr(uzel, 'lineno', '?')}: tohle nejsou data, ale kód, a nespustí se. "
                   "Povolené jsou jen texty, čísla, seznamy, slovníky a dict(…). Nevíš, kde se řádek vzal? Ukáže to git diff.")


def _hodnota(uzel, jmeno):
    if isinstance(uzel, ast.Call):
        if not (isinstance(uzel.func, ast.Name) and uzel.func.id == "dict"):
            _odmitni(uzel, jmeno)
        deti = [*uzel.args, *uzel.keywords]
    elif isinstance(uzel, ast.Name):
        if uzel.id.startswith("__"):
            _odmitni(uzel, jmeno)
        return
    elif isinstance(uzel, (ast.BinOp, ast.UnaryOp, *HODNOTY)):
        deti = list(ast.iter_child_nodes(uzel))
    else:
        _odmitni(uzel, jmeno)
    for d in deti:
        # znaménka a kontext (ast.Add, ast.Load…) nemají řádek: ohlásí se výraz, ve kterém stojí
        if not hasattr(d, "lineno") and not isinstance(d, HODNOTY):
            _odmitni(uzel, jmeno)
        _hodnota(d, jmeno)


def _cil(uzel, jmeno):
    if isinstance(uzel, ast.Name) and uzel.id == "dict" or not isinstance(uzel, (ast.Name, ast.Subscript)):
        _odmitni(uzel, jmeno)
    _hodnota(uzel, jmeno)


def _prikaz(uzel, jmeno):
    if isinstance(uzel, ast.Assign):
        for t in uzel.targets:
            _cil(t, jmeno)
        _hodnota(uzel.value, jmeno)
    elif isinstance(uzel, ast.AugAssign) and isinstance(uzel.op, (ast.Add, ast.BitOr)):
        _cil(uzel.target, jmeno)
        _hodnota(uzel.value, jmeno)
    elif isinstance(uzel, ast.Delete):
        for t in uzel.targets:
            _cil(t, jmeno)
    elif isinstance(uzel, ast.Expr) and isinstance(uzel.value, ast.Constant):
        pass   # úvodní popis souboru
    elif isinstance(uzel, ast.Expr) and isinstance(uzel.value, ast.Call) and isinstance(uzel.value.func, ast.Attribute) \
            and uzel.value.func.attr in UPRAVY:
        _cil(uzel.value.func.value, jmeno)
        for d in [*uzel.value.args, *uzel.value.keywords]:
            _hodnota(d, jmeno)
    else:
        _odmitni(uzel, jmeno)


def nacti(zdroj, jmeno="data/osoby.py"):
    """Proměnné ze zdrojového textu (str nebo bytes). Vyhodí NeniData, když v něm je cokoli jiného než data."""
    strom = ast.parse(zdroj.lstrip("\ufeff") if isinstance(zdroj, str) else zdroj, jmeno)
    for uzel in strom.body:
        _prikaz(uzel, jmeno)
    ns = {"__builtins__": {"dict": dict}}
    exec(compile(strom, jmeno, "exec"), ns)
    del ns["__builtins__"]
    return ns


def soubor(cesta):
    with open(cesta, encoding="utf-8-sig") as f:
        return nacti(f.read())


# ---------------------------------------------------------------- kdo může žít

ZIVY_LET = 100   # bez úmrtí a narozen v posledních 100 letech = může žít
ROK = r"\b(1[5-9]\d\d|20\d\d)\b"
SMRT = re.compile(r"(?i)\s*(†|pohř)")
DUM = re.compile(r"(?<!\w)č(?:\s?p)?\.\s*(?:p\.\s*)?\d+(?:/(?:\d+|[IVXL]+))?")   # „čp. 1720“ není rok
RODIC_LET = 15   # odhad narození z potomků: rodič mohl být takhle mladý, a tak může ještě žít


def _fakta(p):
    return [f.strip() for f in p.get("f", []) if isinstance(f, str)]


def _letos():
    return datetime.date.today().year


def rok_narozeni(p):
    """Rok narození z vlastních údajů: z „y“, jinak z faktu * nebo křtu. None = neuvedený."""
    hlava = (p.get("y") or "").partition("–")[0]
    texty = ([] if hlava.strip().startswith("†") else [hlava]) \
        + [DUM.sub("", re.sub(r"\((?!křest)[^)]*\)", "", f)) for f in _fakta(p) if re.match(r"(?i)\*|křest|pokřt", f)]
    for t in texty:
        m = re.search(ROK, t)
        if m:
            return int(m.group(1))
    return None


def nejpozdeji_narozen(p):
    """Poslední rok, kdy se osoba mohla narodit („* 1924–1928“, „1924 nebo 1928“): u toho, kdo může žít, rozhoduje on."""
    y = (p.get("y") or "").strip()
    roky = re.findall(ROK, "" if y.startswith("†") else y if y.startswith("*") and "†" not in y else re.split("[–-]", y)[0])
    for f in _fakta(p):
        if re.match(r"(?i)\*|křest|pokřt", f):
            f = DUM.sub("", re.sub(r"\((?!křest)[^)]*\)", "", f))
            roky += re.findall(ROK, f.partition(",")[0]) or re.findall(ROK, f)
    return max(map(int, roky), default=None)


def _rok_umrti(p):
    y = p.get("y") or ""
    texty = [y[y.index("†"):] if "†" in y else y.partition("–")[2]] + [f for f in _fakta(p) if SMRT.match(f)]
    for t in texty:
        m = re.search(ROK, t)
        if m:
            return int(m.group(1))
    return None


def zije(p):
    """Může žít: poznámka „Žijící“, nebo bez úmrtí a narozen (uvedeně, či podle doplnit_odhady) v posledních 100 letech."""
    y = p.get("y") or ""
    if re.search(r"Žij[íú]c", (p.get("note") or "") + " " + y):
        return True
    rozmezi = y.strip().startswith("*")   # „* 1950–1955“ = narození mezi roky, ne úmrtí
    otevreny = re.search(r"\d{4}\s*[–-]\s*$", y)   # „1960–“
    if "†" in y or not otevreny and (not rozmezi and ("–" in y or "-" in y.strip("* ")) or any(SMRT.match(f) for f in _fakta(p))):
        return False
    rok = nejpozdeji_narozen(p) or p.get("_odhad")
    return bool(rok) and rok > _letos() - ZIVY_LET


def doplnit_odhady(P, SAME):
    """Komu chybí rok narození, doplní v paměti opatrný odhad „_odhad“: ze sňatku, z nejbližšího potomka (RODIC_LET
    na generaci) nebo z partnera; v linii bez jediného roku mohou žít všichni až po praprarodiče."""
    def rok(k):
        p = P.get(SAME.get(k, k)) or {}
        umrti = _rok_umrti(p)
        return rok_narozeni(p) or (umrti - 60 if umrti else None)

    for k, p in P.items():
        if not isinstance(k, int) or k < 1 or k in SAME or rok_narozeni(p) or zastupny(p):
            continue
        satky = [int(x) for f in _fakta(p) if f.startswith("×") for x in re.findall(ROK, f)]
        sloty = [k] + [a for a, c in SAME.items() if c == k and isinstance(a, int)]
        odhad = min(satky) - 18 if satky else None
        for g in range(1, max(s.bit_length() for s in sloty)):
            if odhad:
                break
            roky = [r - RODIC_LET * g for s in sloty if s >> g and (r := rok(s >> g))]
            odhad = max(roky) if roky else None
        if not odhad:
            odhad = next((r for s in sloty if s > 1 and (r := rok(s ^ 1))), None) or (_letos() - 20 * (k.bit_length() - 1) if k < 32 else None)
        if odhad:
            p["_odhad"] = odhad


def zastupny(p):
    n = p.get("n", "")
    return n in ("", "?") or n.startswith(("otec neuveden", "matka neuvedena"))


_DATUM = r"(?:asi\s+|kolem\s+|po\s+|před\s+|†\s*)?(?:\d{1,2}\.\s*){0,2}(\d{4})(?:/\d{2,4})?"
_ZIVOT = re.compile(rf"\s*(\*?)\s*{_DATUM}\s*[–-]\s*{_DATUM}\s*")


def _zemrel_ve_jmene(n):
    """„(†)“, „(1930–?)“ nebo celý život v závorce „(1865–1920)“. Jiný rozsah („studoval 1968–1972“) úmrtí nedokládá
    a „* 1950–1955“ je narození mezi roky."""
    if re.search(r"†|\d\s*[–-]\s*\?", n):
        return True
    m = next((m for z in re.findall(r"\(([^)]*)\)", n) + [re.sub(r"^[^\d,;(*]+", "", n)] if (m := _ZIVOT.fullmatch(z))), None)
    return bool(m) and (not m.group(1) or int(m.group(3)) - int(m.group(2)) > 15)


def rok_side(x):
    """Rok narození bočního příbuzného: ze jména (přednostně za *), jinak z „* rok“ na začátku popisu. Hvězdička dál
    v popisu patří někomu jinému."""
    n, hvezda = str(x.get("n", "")), r"\*\s*(?:asi\s+|kolem\s+)?(?:\d{1,2}\.\s*){0,2}(1[5-9]\d\d|20\d\d)"
    m = re.search(hvezda, n) or re.search(ROK, n) or re.match(r"\s*" + hvezda, str(x.get("t", "")))
    return int(m.group(1)) if m else None


def side_zije(x, P, SAME=None):
    """Příbuzný ze SIDE, který může žít; při pochybnosti ano. Rozhoduje jméno („Hana (* 1952)“, zemřelý bez roku
    „Hana (†)“) a „* rok“ nebo „Žijící“ na začátku popisu; ostatní roky v popisu bývají o rodičích či manželovi. Bez roku
    podle „žije“, jinak podle předka, u kterého je zapsaný (dítě bývá až o 45 let mladší)."""
    n, t, letos = str(x.get("n", "")), str(x.get("t", "")), _letos()
    if _zemrel_ve_jmene(n):
        return False
    if re.search(r"(?i)\bžij", n) or re.match(r"(?i)\W*žij[íú]c", t):
        return True
    rok = rok_side(x)
    if rok:
        return rok > letos - ZIVY_LET
    if re.search(r"(?i)\bžije\b|\bžij[íú]c", t):
        return True
    k = x.get("k", 0)
    predek = (P or {}).get((SAME or {}).get(k, k), {})
    umrti = _rok_umrti(predek)
    nar = rok_narozeni(predek) or (umrti - 60 if umrti else None) or predek.get("_odhad")
    return nar > letos - 145 if nar else k.bit_length() < 6


# ---------------------------------------------------------------- nemožná a nepravděpodobná data

_NIKDY, _VZDY = (-9999, 1, 1), (9999, 12, 31)


def _interval(text):
    """Datum na začátku textu jako (nejdřív, nejpozději), jinak None. „asi“ a nejisté čtení ±10 let."""
    from export_struktura import parse_date
    datum, zbytek = parse_date(text)
    if not datum:
        return None
    y, y2, m, d = datum["y"], datum.get("y2") or datum["y"], datum.get("m"), datum.get("d")
    do = re.match(r"\s*[–-]\s*(\d{4})", zbytek)
    y2 = int(do.group(1)) if do else y2
    vule = 10 if datum["q"] == "approx" or datum.get("uncertain") or re.match(r"\s*(\?|nebo\b)", zbytek) else 0
    lo, hi = (y - vule, m or 1, d or 1), (y2 + vule, m or 12, d or 31)
    return (_NIKDY if datum["q"] == "before" else lo), (_VZDY if datum["q"] == "after" else hi)


def _data_osoby(p):
    """(narození, úmrtí, [sňatky]) z faktů; když fakt s datem chybí, křest a pohřeb, pak „y“."""
    from export_struktura import parse_years_field
    d = dict(birth=[], baptism=[], death=[], burial=[], marriage=[])
    for f in _fakta(p):
        m = re.match(r"(?i)(?:([*†×])\s*(\(křest\)|\(pohřeb\)|a křest\b|\(\d\.\))?|(pokřtěna?|křest|pohřbena?|pohřeb)\b)\s*", f)
        if not m:
            continue
        znak, doplnek, slovo = m.group(1), (m.group(2) or "").lower(), (m.group(3) or "").lower()
        if slovo:
            druh = "burial" if slovo.startswith("poh") else "baptism"
        else:
            druh = {"*": "baptism" if doplnek == "(křest)" else "birth",
                    "†": "burial" if doplnek == "(pohřeb)" else "death", "×": "marriage"}[znak]
        iv = _interval(f[m.end():])
        if iv:
            d[druh].append(iv)

    def obal(ivs):
        return (min(i[0] for i in ivs), max(i[1] for i in ivs)) if ivs else None

    nar, umr = obal(d["birth"]), obal(d["death"])
    if not nar and d["baptism"]:
        lo, hi = obal(d["baptism"])
        nar = (lo[0] - 1, lo[1], lo[2]), hi
    if not umr and d["burial"]:
        lo, hi = obal(d["burial"])
        umr = (lo[0] - 1, lo[1], lo[2]), hi
    y = (p.get("y") or "").strip()
    yn, yu = parse_years_field(y)

    def z_y(datum):
        return _interval({"approx": "asi ", "before": "před ", "after": "po "}.get(datum["q"], "")
                         + str(datum["y"]) + ("" if not datum.get("y2") else f"/{datum['y2']}")) if datum else None

    if not nar and yn:
        nar = z_y(yn)
        do = re.match(r"\*[^–]*–\s*(\d{4})", y)   # „* 1652–1657“ = narození mezi roky
        if nar and do and "†" not in y:
            nar = nar[0], max(nar[1], (int(do.group(1)), 12, 31))
    return nar, umr or z_y(yu), d["marriage"]


def _let(od, do):
    return do[0] - od[0] - (do[1:] < od[1:])


def nesrovnalosti(P, SAME):
    """[(nemožné, číslo, {dotčená čísla}, text)]. Hlásí jen to, co platí pro každý den, který data připouštějí."""
    lide = {k: p for k, p in P.items() if isinstance(k, int) and k not in SAME and not zastupny(p)}
    data = {k: _data_osoby(p) for k, p in lide.items()}
    out, videno = [], set()

    def hlas(nemozne, k, dotceni, text):
        out.append((nemozne, k, dotceni, f"osoba {k} ({lide[k].get('n')}): {text}"))

    for k, (nar, umr, satky) in data.items():
        if nar and umr:
            if umr[1] < nar[0]:
                hlas(True, k, {k}, "úmrtí je dřív než narození")
            elif _let(nar[1], umr[0]) > 100:
                hlas(False, k, {k}, f"věk při úmrtí je aspoň {_let(nar[1], umr[0])} let")
        for s in satky:
            if nar and s[1] < nar[0]:
                hlas(True, k, {k}, "sňatek je dřív než vlastní narození")
            elif nar and _let(nar[0], s[1]) < 15:
                hlas(False, k, {k}, f"sňatek nejvýš v {_let(nar[0], s[1])} letech")
            if umr and s[0] > umr[1]:
                hlas(True, k, {k}, "sňatek je po vlastním úmrtí")
    sloty = sorted(k for k in {*P, *SAME} if isinstance(k, int) and k > 0)
    for slot in sloty:
        dite = SAME.get(slot, slot)
        for rod in (2 * slot, 2 * slot + 1):
            r = SAME.get(rod, rod)
            if dite not in data or r not in data or (dite, r) in videno or dite == r:
                continue
            videno.add((dite, r))
            matka, narozeni = rod % 2 == 1, data[dite][0]
            if not narozeni:
                continue
            nar, umr, _ = data[r]
            kdo = f"{'matka' if matka else 'otec'} {r} ({lide[r].get('n')})"
            if nar and nar[0] >= narozeni[1]:
                hlas(True, dite, {dite, r}, f"{kdo} není starší než dítě")
            elif nar and _let(nar[0], narozeni[1]) < 15:
                hlas(False, dite, {dite, r}, f"{kdo}: při narození dítěte nejvýš {_let(nar[0], narozeni[1])} let")
            elif nar and _let(nar[1], narozeni[0]) > (50 if matka else 75):
                hlas(False, dite, {dite, r}, f"{kdo}: při narození dítěte aspoň {_let(nar[1], narozeni[0])} let")
            if umr:
                y, m, d = umr[1]
                if not matka:   # pohrobek: otec smí zemřít až 10 měsíců před narozením
                    y, m = y + (m + 9) // 12, (m + 9) % 12 + 1
                if (y, m, d) < narozeni[0]:
                    hlas(True, dite, {dite, r}, f"{kdo} v době narození dítěte už nežil{'a' if matka else ''}")
    return out


def kruhy(P, SAME):
    """Cesty „dítě → rodič → … → totéž dítě“, které vzniknou i z několika aliasů SAME dohromady."""
    def kanon(k):
        videno = set()
        while k in SAME and k not in videno:
            videno.add(k)
            k = SAME[k]
        return k

    rodice = {}
    for slot in sorted(k for k in {*P, *SAME} if isinstance(k, int) and k > 0):
        for r in (2 * slot, 2 * slot + 1):
            if r in P or r in SAME:
                rodice.setdefault(kanon(slot), []).append(kanon(r))
    hotovo, out = set(), []
    for start in list(rodice):
        if start in hotovo:
            continue
        cesta, zasobnik = [start], [iter(rodice[start])]
        while zasobnik:
            dalsi = next(zasobnik[-1], None)
            if dalsi is None:
                hotovo.add(cesta.pop())
                zasobnik.pop()
            elif dalsi in cesta:
                out.append(cesta[cesta.index(dalsi):] + [dalsi])
            elif dalsi not in hotovo:
                cesta.append(dalsi)
                zasobnik.append(iter(rodice.get(dalsi, [])))
    return out
