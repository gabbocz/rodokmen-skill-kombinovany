#!/usr/bin/env python3
"""Porovná GEDCOM exportovaný z MyHeritage (po potvrzení shod) s naší databází. Jen místní soubory, žádná síť.

Použití (z kořene projektu):
  python3 -I tools/porovnej_mh.py <soubor.ged> [--vystup pracovni/mh_porovnani.md] [--max-vzdalenost 3]
  --max-vzdalenost N  ve výpisu nových osob jen ty do N kroků od našich osob (výchozí 3); vzdálenější jsou
                      jen v souhrnu podle příjmení (část 2b). U velkých souborů (stovky osob) nechat 3.
  Část 3b „Doplňující údaje u našich osob“: co má MyHeritage u našich osob navíc (přesné datum, místo,
  úmrtí, pohřeb, povolání, bydliště, poznámky). Poznámky bývají i naše vlastní, nahrané dříve zpět do MyHeritage.

Co vypíše (Markdown):
  1. KONFLIKTY      – osoba je u nás i v MyHeritage, ale údaje se bijí (datum, místo).
  2. NOVÉ           – osoby jen z MyHeritage, seřazené podle toho, jak levně jdou ověřit
                      (A = zdroj cituje matriku/ARON, B = sčítání nebo záznam, C = cizí strom bez zdroje).
                      U každé: napojení na naši osobu, zdroj, co ověřit.
  3. PODEZŘELÉ      – nesmysly uvnitř MyHeritage (rodič příliš mladý/starý, jeden muž ve dvou rodinách,
                      stejný člověk s různým narozením, dítě před sňatkem rodičů).
  4. SHODY          – kolik osob sedí beze změny (jen počet).
Nic nezapisuje do data/. Výsledek je podklad, ne doklad: vše z MyHeritage zůstává stav „mh“.
"""
import json, re, sys, os, unicodedata, difflib, datetime
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data  # noqa: E402 – čte osoby.py jen jako data

MESICE = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def bez_diakritiky(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def norm_jmeno(s):
    s = bez_diakritiky(s).lower()
    s = re.sub(r"[^a-z ]", " ", s)
    s = s.replace("ff", "f").replace("cz", "c").replace("w", "v").replace("y", "i")
    toks = []
    for t in s.split():
        for kon in ("ova", "ska", "cka", "a"):
            if len(t) > 4 and t.endswith(kon):
                t = t[: -len(kon)]
                break
        t = re.sub(r"(sky|cky)$", lambda m: m.group(1)[0:1], t)
        toks.append(t)
    return " ".join(toks)


def parse_datum(txt):
    """-> (rok, měsíc, den, přesné?) z 'ABT 1828', '6 JAN 1869', '1869', '6. 1. 1869', 'asi 1772–1774'."""
    if not txt:
        return None
    t = txt.strip()
    m = re.search(r"(\d{1,2})\s+([A-Z]{3})\s+(\d{4})", t.upper())
    if m and m.group(2) in MESICE:
        return (int(m.group(3)), MESICE[m.group(2)], int(m.group(1)), True)
    m = re.search(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})", t)
    if m:
        return (int(m.group(3)), int(m.group(2)), int(m.group(1)), True)
    m = re.search(r"(\d{4})", t)
    if m:
        return (int(m.group(1)), None, None, False)
    return None


def datum_str(d):
    if not d:
        return "?"
    return f"{d[2]}. {d[1]}. {d[0]}" if d[3] else str(d[0])


# ---------- GEDCOM ----------
def nacti_ged(path):
    txt = open(path, encoding="utf-8-sig", errors="replace").read().replace("\r", "").split("\n")
    bloky, cur = [], None
    for l in txt:
        if l.startswith("0 "):
            cur = [l]
            bloky.append(cur)
        elif cur is not None:
            cur.append(l)
    ind, fam, sour = {}, {}, {}
    for b in bloky:
        p = b[0].split()
        if len(p) < 3:
            continue
        xid, typ = p[1].strip("@"), p[2]
        if typ == "SOUR":
            sour[xid] = {"titl": next((l[7:] for l in b if l.startswith("1 TITL")), ""),
                         "auth": next((l[7:] for l in b if l.startswith("1 AUTH")), "")}
        elif typ == "FAM":
            fam[xid] = {"husb": [], "wife": [], "chil": [], "marr": None, "marr_pl": ""}
            ev = None
            for l in b[1:]:
                if l.startswith("1 HUSB"): fam[xid]["husb"].append(l.split()[2].strip("@"))
                elif l.startswith("1 WIFE"): fam[xid]["wife"].append(l.split()[2].strip("@"))
                elif l.startswith("1 CHIL"): fam[xid]["chil"].append(l.split()[2].strip("@"))
                elif l.startswith("1 MARR"): ev = "m"
                elif l.startswith("1 "): ev = None
                elif ev == "m" and l.startswith("2 DATE"): fam[xid]["marr"] = parse_datum(l[7:])
                elif ev == "m" and l.startswith("2 PLAC"): fam[xid]["marr_pl"] = l[7:]
        elif typ == "INDI":
            o = {"id": xid, "jmeno": "", "pohlavi": "", "ud": {}, "famc": [], "fams": [], "zdroje": [], "smart": False, "raw": b,
                 "occu": [], "resi": [], "notes": 0}
            ev = None
            for l in b[1:]:
                if l.startswith("1 OCCU"):
                    o["occu"].append(l[7:].strip()); ev = None; continue
                if l.startswith("1 RESI"):
                    o["resi"].append({"d": None, "pl": l[7:].strip()}); ev = "RESI"; continue
                if l.startswith("1 NOTE"):
                    o["notes"] += 1; o.setdefault("nt", []).append(l[7:].strip()); ev = "NOTE"; continue
                if ev == "NOTE" and (l.startswith("2 CONT") or l.startswith("2 CONC")) and o.get("nt"):
                    o["nt"][-1] += (" " if l.startswith("2 CONT") else "") + l[7:]; continue
                if ev == "RESI" and l.startswith("2 DATE") and o["resi"]:
                    o["resi"][-1]["d"] = parse_datum(l[7:]); continue
                if ev == "RESI" and l.startswith("2 PLAC") and o["resi"]:
                    o["resi"][-1]["pl"] = l[7:].strip(); continue
                if l.startswith("1 NAME") and not o["jmeno"]:
                    o["jmeno"] = re.sub(r"\s+", " ", l[7:].replace("/", " ")).strip()
                elif l.startswith("1 SEX"): o["pohlavi"] = l[6:7]
                elif l.startswith("1 FAMC"): o["famc"].append(l.split()[2].strip("@"))
                elif l.startswith("1 FAMS"): o["fams"].append(l.split()[2].strip("@"))
                elif l.startswith("1 SOUR"): o["zdroje"].append({"id": l.split()[2].strip("@"), "page": ""})
                elif re.match(r"1 (BIRT|DEAT|CHR|BAPM|BURI)", l):
                    ev = l.split()[1]
                    o["ud"].setdefault(ev, {"d": None, "pl": ""})
                elif l.startswith("1 "):
                    ev = None
                elif ev and l.startswith("2 DATE"): o["ud"][ev]["d"] = parse_datum(l[7:])
                elif ev and l.startswith("2 PLAC"): o["ud"][ev]["pl"] = l[7:]
                elif l.startswith("2 PAGE") and o["zdroje"]: o["zdroje"][-1]["page"] = l[7:]
                if "Smart Match" in l: o["smart"] = True
            ind[xid] = o
    return ind, fam, sour


# ---------- naše data ----------
def nacti_nase(koren):
    ns = osoby_data.soubor(os.path.join(koren, "data", "osoby.py"))
    out = []
    for k, p in ns["P"].items():
        out.append(mapuj(p["n"], p.get("f", []), p.get("y", ""), f"osoba {k}", p.get("st", "")))
    for s in ns.get("SIDE", []):
        out.append(mapuj(s["n"], [], "", f"boční příbuzný u {s['k']}", "side", s.get("t", "")))
    return out


def mapuj(jmeno, fakta, y, kde, st, text=""):
    jm = re.sub(r"\(.*?\)", "", jmeno).strip()
    nar = mst = umr = None
    npl = ""
    for f in fakta:
        f = f.strip()
        if f.startswith("*") and not nar:
            nar = parse_datum(f[1:])
            m = re.sub(r"\(.*?\)", "", f)
            m = re.sub(r"^\*\s*(asi\s*)?[\d. –-]*", "", m).strip(" ,")
            npl = m if re.search(r"[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][a-záčďéěíňóřšťúůýž]{3,}", m) else ""
        elif f.startswith("†") and not umr:
            umr = parse_datum(f[1:])
    if not nar:
        m = re.search(r"\*\s*([\d. ]*\d{4})", (jmeno + " " + text)) or re.search(r"\((?:\*\s*)?(\d{4})", jmeno)
        if m: nar = parse_datum(m.group(1))
    if not nar and y:
        m = re.match(r"\D*(\d{4})", y)
        if m: nar = (int(m.group(1)), None, None, False)
    # rodné příjmení z „provd.“
    varianty = [jm]
    m = re.match(r"(.+?),?\s+provd\.\s+(\S+)", jm)
    if m: varianty = [m.group(1), m.group(1).split()[0] + " " + m.group(2)]
    return {"jmeno": jm, "varianty": varianty, "norm": [norm_jmeno(v) for v in varianty], "nar": nar, "umr": umr,
            "npl": npl, "kde": kde, "st": st}


def shoda(o, nase):
    """Vrátí (skóre, záznam) nejlepší shody osoby z MH s naší osobou."""
    n = norm_jmeno(o["jmeno"])
    nar = (o["ud"].get("BIRT") or o["ud"].get("CHR") or o["ud"].get("BAPM") or {}).get("d")
    best = (0, None)
    for z in nase:
        s = max(difflib.SequenceMatcher(None, n, zn).ratio() for zn in z["norm"])
        if s < 0.82:
            continue
        if nar and z["nar"]:
            if abs(nar[0] - z["nar"][0]) > 1:
                s -= 0.5
            elif nar[3] and z["nar"][3] and nar[:3] == z["nar"][:3]:
                s += 0.3
        elif nar or z["nar"]:
            s -= 0.1
        if s > best[0]:
            best = (s, z)
    if best[0] < 0.82 and nar:
        kr = norm_jmeno(o["jmeno"]).split()[0] if o["jmeno"].strip() else ""
        for z in nase:
            if not z["nar"] or z["nar"][0] != nar[0]:
                continue
            zk = z["norm"][0].split()[0] if z["norm"][0] else ""
            if kr and kr == zk and (not nar[3] or not z["nar"][3] or nar[:3] == z["nar"][:3]):
                pl = (o["ud"].get("BIRT") or {}).get("pl", "")
                if not (pl and z["npl"]) or mist_shoda(pl, z["npl"]):
                    return (0.83, z)
    return best


def zdroj_trida(o, sour):
    typy = []
    for z in o["zdroje"]:
        s = sour.get(z["id"], {})
        t = (s.get("titl", "") + " " + z["page"]).lower()
        if re.search(r"matrik|aron|archiv|poř\.č|sign\.", t): typy.append(("A", s.get("titl", "")))
        elif re.search(r"sčítání|census|záznam|record", t): typy.append(("B", s.get("titl", "")))
        else:
            typy.append(("C", (s.get("titl", "") or "?") + (f" ({s['auth']})" if s.get("auth") else "")))
    if not typy:
        return "C", ["bez zdroje" + (" (Smart Match)" if o["smart"] else "")]
    pri = min(t for t, _ in typy)
    return pri, [x for _, x in typy]


# Německé a starší názvy obcí, např. {"trautenau": "trutnov"}, malými písmeny bez diakritiky: data/aliasy_obci.json.
ALIASY = json.load(open("data/aliasy_obci.json", encoding="utf-8")) if os.path.exists("data/aliasy_obci.json") else {}


def mist_shoda(a, b):
    a, b = bez_diakritiky(a).lower(), bez_diakritiky(b).lower()
    for k, v in ALIASY.items():
        a, b = a.replace(k, v), b.replace(k, v)
    ta = {t for t in re.findall(r"[a-z]{4,}", a)}
    tb = {t for t in re.findall(r"[a-z]{4,}", b)}
    return bool(ta & tb) if ta and tb else True


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); sys.exit(1)
    vystup = None
    if "--vystup" in sys.argv:
        vystup = sys.argv[sys.argv.index("--vystup") + 1]
        args = [a for a in args if a != vystup]
    koren = os.getcwd()
    ind, fam, sour = nacti_ged(args[0])
    nase = nacti_nase(koren)

    shody, konflikty, nove = {}, [], []
    for o in ind.values():
        if re.search(r"žijící|chráněn|private", o["jmeno"], re.I) or not o["jmeno"].strip(" N"):
            continue
        s, z = shoda(o, nase)
        if z and s >= 0.82:
            shody[o["id"]] = z
            if (o["ud"].get("BIRT") or {}).get("d") and z["nar"]:
                a, b = o["ud"]["BIRT"]["d"], z["nar"]
                if a[0] != b[0] or (a[3] and b[3] and a[:3] != b[:3]):
                    konflikty.append((o, z, f"narození: MH {datum_str(a)} × naše {datum_str(b)}"))
                elif o["ud"]["BIRT"]["pl"] and z["npl"] and not mist_shoda(o["ud"]["BIRT"]["pl"], z["npl"]):
                    konflikty.append((o, z, f"místo narození: MH „{o['ud']['BIRT']['pl']}“ × naše „{z['npl']}“"))
            du = (o["ud"].get("DEAT") or {}).get("d")
            if du and z["umr"] and du[0] != z["umr"][0]:
                konflikty.append((o, z, f"úmrtí: MH {datum_str(du)} × naše {datum_str(z['umr'])}"))
        else:
            nove.append(o)

    # napojení nových osob na naše přes rodiny
    def napoj(o):
        v = []
        for fid in o["famc"]:
            f = fam.get(fid, {})
            for r in f.get("husb", []) + f.get("wife", []):
                if r in shody: v.append(f"dítě osoby {shody[r]['jmeno']} ({shody[r]['kde']})")
            for r in f.get("chil", []):
                if r in shody and r != o["id"]: v.append(f"sourozenec osoby {shody[r]['jmeno']} ({shody[r]['kde']})")
        for fid in o["fams"]:
            f = fam.get(fid, {})
            for r in f.get("husb", []) + f.get("wife", []):
                if r in shody and r != o["id"]: v.append(f"manžel(ka) osoby {shody[r]['jmeno']} ({shody[r]['kde']})")
            for r in f.get("chil", []):
                if r in shody: v.append(f"rodič osoby {shody[r]['jmeno']} ({shody[r]['kde']})")
        return sorted(set(v))

    # větve: souvislé skupiny osob spojené rodinami (rodič, dítě, partner) napříč celým souborem
    rodic = {k: k for k in ind}
    def najdi(x):
        while rodic[x] != x:
            rodic[x] = rodic[rodic[x]]
            x = rodic[x]
        return x
    for f in fam.values():
        cl = [r for r in f["husb"] + f["wife"] + f["chil"] if r in ind]
        for r in cl[1:]:
            rodic[najdi(r)] = najdi(cl[0])
    vetve = {}
    for k in ind:
        vetve.setdefault(najdi(k), []).append(k)
    nove_id = {o["id"] for o in nove}
    vetev_cislo, vetve_nove = {}, []
    for kor, cl in sorted(vetve.items(), key=lambda x: -len(x[1])):
        n_nove = [k for k in cl if k in nove_id]
        if not n_nove:
            continue
        n_nase = [k for k in cl if k in shody]
        vetve_nove.append((len(vetve_nove) + 1, cl, n_nove, n_nase))
        for k in n_nove:
            vetev_cislo[k] = len(vetve_nove)

    # podezřelé
    podezrele = []
    for fid, f in fam.items():
        for r in f["husb"] + f["wife"]:
            if r not in ind: continue
            rn = (ind[r]["ud"].get("BIRT") or {}).get("d")
            for c in f["chil"]:
                if c not in ind: continue
                cn = (ind[c]["ud"].get("BIRT") or {}).get("d")
                if rn and cn:
                    vek = cn[0] - rn[0]
                    zena = ind[r]["pohlavi"] == "F" or r in f["wife"]
                    if vek < 15 or vek > (50 if zena else 70):
                        podezrele.append(f"{ind[r]['jmeno']} (* {rn[0]}) a dítě {ind[c]['jmeno']} (* {cn[0]}): věk rodiče při porodu {vek}")
                if f.get("marr") and cn and cn[0] < f["marr"][0] - 1:
                    podezrele.append(f"{ind[c]['jmeno']} (* {cn[0]}) narozen(a) před sňatkem rodičů ({f['marr'][0]}) – možná nemanželské, ověřit")
    # jeden muž ve více rodinách s dětmi, rozpětí > 30 let
    muzi = {}
    for fid, f in fam.items():
        for h in f["husb"]:
            muzi.setdefault(h, []).append(fid)
    for h, fids in muzi.items():
        roky = [(ind[c]["ud"].get("BIRT") or {}).get("d") for fid in fids for c in fam[fid]["chil"] if c in ind]
        roky = [d[0] for d in roky if d]
        if len(fids) > 1 and roky and max(roky) - min(roky) > 30 and h in ind:
            podezrele.append(f"{ind[h]['jmeno']} je manžel ve {len(fids)} rodinách, děti od {min(roky)} do {max(roky)} (rozpětí {max(roky)-min(roky)} let) – spletené rodiny?")
    # stejný člověk s různým narozením
    dup = {}
    for o in ind.values():
        du = (o["ud"].get("DEAT") or {}).get("d")
        if du and du[3]:
            dup.setdefault((norm_jmeno(o["jmeno"]), du[:3]), []).append(o)
    for (n, du), lst in dup.items():
        nar = {(o["ud"].get("BIRT") or {}).get("d") and o["ud"]["BIRT"]["d"][0] for o in lst}
        if len(lst) > 1 and len(nar) > 1:
            podezrele.append(f"{lst[0]['jmeno']}: {len(lst)}× stejné úmrtí {du[2]}. {du[1]}. {du[0]}, ale různá narození ({', '.join(sorted(str(x) for x in nar))}) – nejspíš jedna osoba")

    # vzdálenost nových osob od našich (po rodinných vazbách v souboru), potřeba už pro výpis A/B/C
    sous = {k: set() for k in ind}
    for f in fam.values():
        cl = [r for r in f["husb"] + f["wife"] + f["chil"] if r in ind]
        for r1 in cl:
            for r2 in cl:
                if r1 != r2:
                    sous[r1].add(r2)
    dist, pred, fronta = {}, {}, []
    for k in shody:
        dist[k] = 0; fronta.append(k)
    for k in fronta:
        for q in sorted(sous[k]):
            if q not in dist:
                dist[q] = dist[k] + 1; pred[q] = k; fronta.append(q)
    maxv = 3
    if "--max-vzdalenost" in sys.argv:
        maxv = int(sys.argv[sys.argv.index("--max-vzdalenost") + 1])

    # doplňující údaje u našich osob: co má MyHeritage navíc (vždy jen vodítko)
    doplnky = []
    for oid, z in shody.items():
        o = ind[oid]
        pol = []
        b = (o["ud"].get("BIRT") or o["ud"].get("CHR") or o["ud"].get("BAPM") or {})
        bd, bp = b.get("d"), b.get("pl", "")
        if bd and bd[3] and (not z["nar"] or not z["nar"][3]):
            pol.append(f"přesné narození {datum_str(bd)}" + (f" ({bp})" if bp else "") + f" – u nás {datum_str(z['nar']) if z['nar'] else 'bez data'}")
        if bp and not z["npl"]:
            pol.append(f"místo narození „{bp}“ – u nás chybí")
        u = o["ud"].get("DEAT") or {}
        if u.get("d") and not z["umr"]:
            pol.append(f"úmrtí {datum_str(u['d'])}" + (f" ({u.get('pl','')})" if u.get("pl") else "") + " – u nás chybí")
        elif u.get("pl") and not z["umr"]:
            pol.append(f"místo úmrtí „{u['pl']}“")
        bu = o["ud"].get("BURI") or {}
        if bu.get("pl") or bu.get("d"):
            pol.append(f"pohřben {datum_str(bu.get('d'))} {bu.get('pl','')}".strip())
        if o["occu"]:
            pol.append("povolání: " + "; ".join(sorted(set(o["occu"]))))
        if o["resi"]:
            pol.append("bydliště: " + "; ".join(sorted({(datum_str(r['d']) + " " if r['d'] else "") + r["pl"] for r in o["resi"] if r["pl"]})[:4]))
        for t in o.get("nt", [])[:3]:
            t = re.sub(r"\s+", " ", t).strip()
            if t:
                pol.append("poznámka: „" + t[:170] + ("…" if len(t) > 170 else "") + "“")
        if o["notes"] > 3:
            pol.append(f"+ {o['notes'] - 3} dalších poznámek (id {o['id']})")
        if pol:
            doplnky.append((z, o, pol))

    # ---------- výstup ----------
    L = []
    L.append(f"# Porovnání GEDCOM z MyHeritage s naší databází\n")
    L.append(f"Soubor: `{os.path.basename(args[0])}` · {datetime.date.today().isoformat()} · osob v souboru {len(ind)}, "
             f"u nás {len(nase)} záznamů. Vše z MyHeritage zůstává stav `mh` (vodítko), nic se nezapisuje do `data/`.\n")
    L.append(f"## Souhrn\n- Sedí s naší databází: **{len(shody)}**\n- Konflikty: **{len(konflikty)}**\n- Nové osoby: **{len(nove)}**\n- Podezřelé: **{len(set(podezrele))}**\n")
    L.append("## 1. Konflikty (ověřit na snímku, než cokoli změníme)\n")
    for o, z, c in konflikty:
        L.append(f"- **{o['jmeno']}** ↔ {z['jmeno']} ({z['kde']}, stav {z['st']}): {c}")
    if not konflikty: L.append("- žádné")
    L.append("\n## 2. Nové osoby podle ceny ověření\n")
    popis = {"A": "A – zdroj cituje matriku (ARON apod.): otevřít uvedenou knihu a přečíst jeden snímek",
             "B": "B – sčítání lidu nebo záznam: dobrá stopa, ověřit v matrice",
             "C": "C – cizí strom bez zdroje: nejslabší, ověřovat až naposled"}
    skup = {"A": [], "B": [], "C": []}
    for o in nove:
        p, zd = zdroj_trida(o, sour)
        skup[p].append((o, zd))
    L.append(f"Ve výpisu jsou jen nové osoby do {maxv} kroků od našich (přepínač `--max-vzdalenost N`); vzdálenější jsou jen v souhrnu podle příjmení v části 2b.\n")
    for p in "ABC":
        viditelne = [x for x in skup[p] if dist.get(x[0]["id"], 99) <= maxv]
        L.append(f"### {popis[p]} (zobrazeno {len(viditelne)} z {len(skup[p])})\n")
        for o, zd in sorted(viditelne, key=lambda x: (dist.get(x[0]["id"], 99), x[0]["jmeno"])):
            b = (o["ud"].get("BIRT") or o["ud"].get("CHR") or {})
            u = o["ud"].get("DEAT") or {}
            L.append(f"- **{o['jmeno']}** * {datum_str(b.get('d'))} {b.get('pl','')}" + (f" † {datum_str(u.get('d'))} {u.get('pl','')}" if u else "")
                     + f"  \n  napojení: {'; '.join(napoj(o)) or 'žádné přímé napojení na naše osoby (větev %d, viz část 2b)' % vetev_cislo[o['id']]}  \n  zdroj: {'; '.join(sorted(set(zd)))}")
        L.append("")
    L.append("### 2b. Vzdálenost nových osob od našich (kroky po rodinných vazbách v souboru)\n")
    L.append("Každá nová osoba má uvedeno, kolik vazeb (rodič, dítě, partner) ji dělí od nejbližší naší ověřené osoby a přes koho cesta vede. "
             "Cesta přes anonymní „Žijící osobu“ nebo přes osobu, kterou nemáme ověřenou, je slabá. Podobná příjmení (Jaro × Jaroš) jsou jen upozornění, ne důkaz.\n")
    sous = {k: set() for k in ind}
    for f in fam.values():
        cl = [r for r in f["husb"] + f["wife"] + f["chil"] if r in ind]
        for r1 in cl:
            for r2 in cl:
                if r1 != r2:
                    sous[r1].add(r2)
    dist, pred, fronta = {}, {}, []
    for k in shody:
        dist[k] = 0; fronta.append(k)
    for k in fronta:
        for q in sorted(sous[k]):
            if q not in dist:
                dist[q] = dist[k] + 1; pred[q] = k; fronta.append(q)
    def cesta(k):
        c = []
        while k in pred:
            k = pred[k]
            c.append(ind[k]["jmeno"].strip() + (" (naše)" if k in shody else ""))
        return " → ".join(c)
    skupiny = {}
    for o in nove:
        t = norm_jmeno(o["jmeno"]).split()
        skupiny.setdefault(t[-1] if t else "?", []).append(o)
    for pr, lst in sorted(skupiny.items(), key=lambda x: (min(dist.get(o["id"], 99) for o in x[1]), x[0])):
        dd = [dist.get(o["id"], 99) for o in lst]
        nej = min(lst, key=lambda o: dist.get(o["id"], 99))
        L.append(f"- **{pr}** ({len(lst)} nových osob): nejbližší {min(dd) if min(dd) < 99 else 'nenapojeno'} kr.; "
                 f"např. {nej['jmeno'].strip()} ← {cesta(nej['id']) or 'bez cesty'}")
    L.append("")
    L.append("## 3. Tipy: shodné osoby, u kterých MyHeritage cituje matriku nebo kolekci\n")
    tipy = 0
    for oid, z in shody.items():
        o = ind[oid]
        p, zd = zdroj_trida(o, sour)
        if p in "AB":
            tipy += 1
            L.append(f"- **{o['jmeno']}** (naše {z['kde']}, stav {z['st']}): {'; '.join(sorted(set(zd)))}")
    if not tipy: L.append("- žádné")
    L.append("\n## 3b. Doplňující údaje u našich osob (co má MyHeritage navíc; jen vodítko, ověřit)\n")
    L.append("Jen to, co u nás chybí nebo je méně přesné. Údaje mohou patřit jmenovci, proto vždy zkontrolovat s tím, co o osobě víme.\n")
    for z, o, pol in sorted(doplnky, key=lambda x: x[0]["kde"]):
        L.append(f"- **{z['jmeno']}** ({z['kde']}, stav {z['st']}): " + "; ".join(pol))
    if not doplnky: L.append("- žádné")
    L.append("\n## 4. Podezřelé údaje uvnitř MyHeritage\n")
    for x in sorted(set(podezrele)): L.append(f"- {x}")
    if not podezrele: L.append("- žádné")
    txt = "\n".join(L) + "\n"
    if vystup:
        open(vystup, "w", encoding="utf-8").write(txt)
        print(f"Zapsáno: {vystup}  (shody {len(shody)}, konflikty {len(konflikty)}, nové {len(nove)}, podezřelé {len(set(podezrele))})")
    else:
        print(txt)


if __name__ == "__main__":
    main()
