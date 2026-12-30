#!/usr/bin/env python3
"""Rodinná zdravotní historie pro lékaře: jedna až dvě stránky k vytištění. Nic neposílá, nic nečte ze sítě.

Použití (z kořene projektu):
  zdravi.py [--pro <číslo osoby>] [--bez-jmen]   -> zdravi/zdravotni_historie.html (v prohlížeči Tisk → Uložit jako PDF)

Příčiny úmrtí bere jen z faktů „† …, příčina: …“ v data/osoby.py. Nemoci, se kterými příbuzní žili, z jediného souboru
zdravi/nemoci.json (první spuštění ho založí):
  [{"osoba": 5, "nemoc": "cukrovka 2. typu", "vek": 52, "zdroj": "od mámy"},
   {"kdo": "matčina sestra Eva", "strana": "matka", "stupen": 2, "pohlavi": "F", "nemoc": "rakovina prsu", "vek": 47,
    "zdroj": "od tety", "jistota": "nejisté"}]
„osoba“ = číslo předka, id z PARTNERI nebo „<číslo předka> <jméno>“ ze SIDE, jak ho vypíše dalsi.py --priciny. Kdo v datech
není, má „kdo“ a „stupen“ (1 rodiče, sourozenci, děti; 2 prarodiče, strýcové, tety, polorodí sourozenci; 3 dál).
Věk = kdy nemoc začala.

Složka zdravi/ je jen v tomhle počítači: git ji přeskočí a nečte ji žádný export. Stránka nic nediagnostikuje: říká, co je
zapsané, a co by podle citovaného doporučení mohlo zajímat lékaře.
"""
import datetime, html, json, os, re, subprocess, sys
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import osoby_data  # noqa: E402
import priciny, priciny_rodina  # noqa: E401,E402
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLOZKA = os.path.join(ROOT, "zdravi")
POLE = {"osoba", "kdo", "strana", "stupen", "pohlavi", "nemoc", "vek", "zdroj", "jistota"}
NEJISTA = re.compile(r"(?i)nejist|asi|snad|slyš|možná|nejsp")
CLOUD = re.compile(r"(?i)onedrive|dropbox|google ?drive|my drive|můj disk|icloud|mega")
e = html.escape

DOPORUCENI = {
    "kvo": ("srdce a cévy", "Srdeční nebo cévní příhoda u rodiče, sourozence nebo dítěte, u muže před 55. a u ženy před 65. rokem, patří podle českého doporučeného "
            "postupu do posouzení kardiovaskulárního rizika.",
            "ÚZIS, Klinické doporučené postupy: Aktivní prevence manifestace kardiovaskulárních chorob (převzato z ESC 2016)",
            "https://kdp.uzis.cz/res/guideline/26-aktivni-prevence-manifestace-kardiovaskularnich-chorob-u-asymptomatickych-vysoce-rizikovych-osob-souhrn.pdf"),
    "strevo": ("střeva", "Rakovina střeva nebo konečníku u jednoho rodiče, sourozence či dítěte před 50. rokem, nebo u dvou v kterémkoli věku, je podle České "
               "gastroenterologické společnosti důvod probrat dřívější kolonoskopii.",
               "Česká gastroenterologická společnost, Dispenzarizace: heredita", "https://www.cgs-cls.cz/dispenzarizace/heredita/"),
    "prs": ("prsa a vaječníky", "Takový výskyt rakoviny prsu, případně vaječníků, v blízké rodině je podle britského doporučení NICE důvod k návštěvě "
            "specializované poradny. České kritérium jsme neověřovali.",
            "NICE CG164, Familial breast cancer, bod 1.3.3", "https://www.nice.org.uk/guidance/cg164/chapter/recommendations"),
    "cukrovka": ("cukrovka", "S cukrovkou v rodině doporučuje Česká diabetologická společnost kontrolu krevního cukru jednou za rok.",
                 "Česká diabetologická společnost, Doporučený postup péče o diabetes mellitus 2. typu (2011)",
                 "https://www.diab.cz/wp-content/uploads/dokumenty/dm2_2011.pdf"),
}


def konec(zprava):
    sys.exit("CHYBA: " + zprava)


# ---------- vstup ----------

def priprav_slozku():
    """Vlastní .gitignore, aby složka do gitu nešla ani v projektu, který ho má jinak; už sledovanou odmítne."""
    os.makedirs(SLOZKA, exist_ok=True)
    with open(os.path.join(SLOZKA, ".gitignore"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Zdravotní údaje rodiny: do gitu nikdy.\n*\n")
    try:
        r = subprocess.run(["git", "ls-files", "zdravi"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=20)
        if r.returncode == 0 and r.stdout.strip():
            konec("složku zdravi/ sleduje git. Vyřaď ji: git rm -r --cached zdravi, změnu zapiš commitem a zvaž, že ve starších commitech údaje zůstaly.")
    except (OSError, subprocess.TimeoutExpired):
        pass
    if CLOUD.search(ROOT):
        print("POZOR: projekt leží ve složce, která se nejspíš nahrává do cloudu. Zdravotní údaje půjdou s ní.")
    cesta = os.path.join(SLOZKA, "nemoci.json")
    if not os.path.exists(cesta):
        with open(cesta, "w", encoding="utf-8", newline="\n") as f:
            f.write("[]\n")
        print("Založil jsem zdravi/nemoci.json (prázdný). Nemoci od rodiny piš tam, tvar je v nápovědě: zdravi.py --help")
    return cesta


def _vek(x):
    m = re.search(r"\d{1,3}", str(x if x is not None else ""))
    return int(m[0]) if m and int(m[0]) <= 120 else None


def nacti_nemoci(cesta, lide):
    """[(člověk, záznam)]; člověk mimo data vznikne z „kdo“ a „stupen“."""
    try:
        with open(cesta, encoding="utf-8-sig") as f:
            sez = json.load(f)
    except ValueError as x:
        konec(f"zdravi/nemoci.json není platný JSON ({x}).")
    if not isinstance(sez, list) or not all(isinstance(z, dict) for z in sez):
        konec("zdravi/nemoci.json má být seznam záznamů [{…}, {…}].")
    podle, novi, out = {}, {}, []
    for c in lide:
        for klic in {str(c["id"]), f"{c['id']} {c['nar'][1]}", f"{c['id']} {c['umr'][1]}"}:
            podle.setdefault(klic, []).append(c)
    for i, z in enumerate(sez, 1):
        if set(z) - POLE:
            konec(f"nemoci.json, záznam {i}: neznám pole {', '.join(sorted(set(z) - POLE))}.")
        if not str(z.get("nemoc") or "").strip():
            konec(f"nemoci.json, záznam {i}: chybí „nemoc“.")
        if "osoba" in z:
            kdo = podle.get(str(z["osoba"]).strip(), [])
            if len(kdo) != 1:
                konec(f"nemoci.json, záznam {i}: osobu {z['osoba']!r} " + ("data mají víckrát, přidej za jméno rok narození nebo úmrtí." if kdo else
                      "mezi pokrevními příbuznými v datech nevidím. Kdo v nich není, zapiš přes „kdo“ a „stupen“."))
            out.append((kdo[0], z))
        else:
            if not z.get("kdo") or z.get("stupen") not in (1, 2, 3):
                konec(f"nemoci.json, záznam {i}: bez „osoba“ je potřeba „kdo“ a „stupen“ 1, 2 nebo 3.")
            strana = {"otec": 2, "matka": 3, "": 1}.get(str(z.get("strana") or "").lower())
            if strana is None:
                konec(f"nemoci.json, záznam {i}: „strana“ je „otec“, „matka“, nebo nic.")
            klic = (z["kdo"], strana, z["stupen"])
            novi.setdefault(klic, dict(typ="rodina", id=z["kdo"], rel=strana, rels=[strana], gen=None, stupen=z["stupen"], zena=str(z.get("pohlavi") or "").upper() == "F",
                                       muz=str(z.get("pohlavi") or "").upper() == "M", vztah=z["kdo"], jmeno="", y="", nar=(None, None), umr=(None, None), fakt="", pricina="",
                                       text="", r=[], zije=None, jista=True))
            out.append((novi[klic], z))
    return out, list(novi.values())


# ---------- na co se zeptat ----------

def pripady(lide, nemoci):
    """{klíč: [dict(c, vek, zneni, obe)]} jen z určitých pojmů; nejisté čtení, vyprávění ani vazba ve stromu se nepočítá."""
    out = {}

    def pridej(c, zneni, vek, od_rodiny, rok=None):
        if priciny.NETVRDI.search(zneni):
            return
        v = priciny.vyloz(zneni, rok, od_rodiny)
        if v["priblizne"] or v["nejiste_cteni"] or any(p["skupina"] == "uraz" for p in v["pojmy"]) or not c["stupen"] or not c["jista"]:
            return
        for p in v["pojmy"]:
            if not p["klic"] or p["jistota"] != "jasne" or p["klic"] == "cukrovka" and re.search(r"(?i)\b(1|i|prvního)\.? ?typu|dětská|juvenil|těhoten", zneni):
                continue
            stare = next((x for x in out.setdefault(p["klic"], []) if x["c"] is c), None)
            if stare:
                stare["vek"] = min((x for x in (stare["vek"], vek) if x is not None), default=None)
            else:
                out[p["klic"]].append(dict(c=c, vek=vek, zneni=zneni, obe=bool(re.search(r"(?i)oboustran|obou prs", zneni))))
    for c in lide:
        if c["pricina"]:
            pridej(c, c["pricina"], priciny_rodina.vek(c), False, c["umr"][1])
    for c, z in nemoci:
        if not NEJISTA.search(str(z.get("jistota") or "")):
            pridej(c, str(z["nemoc"]), _vek(z.get("vek")), True)
    return out


def upozorneni(pr):
    """[(klíč, případy)]: jen podle kritérií v DOPORUCENI. Vzdálený příbuzný sám nic nespustí."""
    def st(x, *s):
        return x["c"]["stupen"] in s

    def do(x, vek):
        return x["vek"] is not None and x["vek"] < vek

    def muz(c):
        return c.get("muz", not c["zena"]) if c["typ"] == "rodina" else not c["zena"]
    out = []
    kvo = [x for x in pr.get("kvo", []) if st(x, 1) and (do(x, 55) if muz(x["c"]) else do(x, 65) if x["c"]["zena"] else do(x, 55))]
    if kvo:
        out.append(("kvo", kvo))
    strevo = [x for x in pr.get("strevo", []) if st(x, 1)]
    if len(strevo) >= 2 or any(do(x, 50) for x in strevo):
        out.append(("strevo", strevo))
    prs, vaj = [x for x in pr.get("prs", []) if st(x, 1, 2)], [x for x in pr.get("vajecnik", []) if st(x, 1, 2)]
    prvni = [x for x in prs if st(x, 1)]
    if (any(do(x, 40) and x["c"]["zena"] or muz(x["c"]) or x["obe"] and do(x, 50) for x in prvni) or prvni and len(prs) >= 2 or len(prs) >= 3
            or prs and vaj and any(st(x, 1) for x in prs + vaj)):
        out.append(("prs", prs + vaj))
    cukr = [x for x in pr.get("cukrovka", []) if st(x, 1)]
    if cukr:
        out.append(("cukrovka", cukr))
    return out


# ---------- stránka ----------

RODIC = {2: "otec", 3: "matka", 4: "otcův otec", 5: "otcova matka", 6: "matčin otec", 7: "matčina matka"}
KOHO = {2: "otce", 3: "matky", 4: "otcova otce", 5: "otcovy matky", 6: "matčina otce", 7: "matčiny matky"}


def vztah(c):
    """Vztah řečený tak, aby bylo poznat, z které větve je: „matka otcova otce“, „matčin bratr“."""
    rel, z = c["rel"], c["zena"]
    if c["typ"] == "rodina" or c.get("dite") or c["stupen"] is None or c["stupen"] > 3:
        return c["vztah"]
    if c["typ"] == "predek":
        return RODIC.get(rel) or ("matka " if z else "otec ") + KOHO[rel // 2]
    pul = "nevlastní " if c["vztah"].startswith("nevlastní") else ""
    return pul + (("sestra" if z else "bratr") + ("" if rel == 1 else " " + KOHO[rel]))


def _roky(c):
    return re.sub(r"\s*–\s*", "–", c["y"]).strip()


def _zdroj_priciny(c, zaznamy):
    m = re.search(r"\(([^()]*[^()?\s][^()]*)\)\s*$", c["fakt"])
    if m and not priciny.vyloz(m[1])["pojmy"]:
        return m[1]
    if any((z := zaznamy.get(r) or {}).get("druh") == "Z" and str(c["umr"][1]) in str(z.get("datum")) for r in c["r"]):
        return "zápis o úmrtí"
    return "zdroj neuveden"


def bunka_priciny(c):
    if c["zije"]:
        return '<span class="tise">žije</span>'
    if c["typ"] == "rodina":
        return '<span class="tise">nevíme</span>'
    if not c["pricina"]:
        return '<span class="chybi">není zjištěná</span>'
    v = priciny.vyloz(c["pricina"], c["umr"][1])
    if v["stav"] != "znam":
        return f"„{e(c['pricina'])}“ <small>{'slovník toto slovo nezná' if v['stav'] == 'neznam' else e(priciny.text_vykladu(v))}</small>"
    stejne = len(v["pojmy"]) == 1 and v["jistota"] == "jasne" and priciny.srovnej(c["pricina"]) == priciny.srovnej(re.sub(r"\(.*", "", v["pojmy"][0]["vyznam"]))
    znacka = "" if v["jistota"] == "jasne" else f' <em>({"nejisté čtení" if v["nejiste_cteni"] else priciny.JISTOTA[v["jistota"]]})</em>'
    return f"„{e(c['pricina'])}“" + ("" if stejne else f"{znacka} <small>{e(priciny.text_vykladu(v))}</small>")


def radek(c, nem, jmena, zaznamy):
    n = "<br>".join(e(str(z["nemoc"])) + (f", od {e(str(z['vek']))} let" if z.get("vek") else ", věk nevíme") + (" <em>(nejisté)</em>" if NEJISTA.search(str(z.get("jistota") or "")) else "")
                    for z in nem) or '<span class="tise">nic zapsáno</span>'
    zdr = list(dict.fromkeys(([_zdroj_priciny(c, zaznamy)] if c["pricina"] else []) + [str(z.get("zdroj") or "zdroj neuveden") for z in nem]))
    v = priciny_rodina.vek(c)
    kdo = f"<b>{e(vztah(c))}</b>" + ("" if c["jista"] else " <em>(vazba ve stromu nejistá)</em>") + (f"<br>{e(c['jmeno'])}" if jmena and c["jmeno"] else "") + (f' <small class="r">{e(_roky(c))}</small>' if _roky(c) else "")
    return f"<tr><td>{kdo}</td><td>{'' if v is None else v}</td><td>{bunka_priciny(c)}</td><td>{n}</td><td><small>{e('; '.join(zdr))}</small></td></tr>"


CSS = """@page{size:A4;margin:14mm}*{box-sizing:border-box}body{font:10pt/1.35 "Segoe UI",Calibri,Arial,sans-serif;color:#1b1b1b;max-width:186mm;margin:8mm auto;padding:0 4mm}
h1{font-size:17pt;margin:0 0 1mm}h2{font-size:11.5pt;margin:5mm 0 1.5mm;break-after:avoid}p{margin:0 0 2mm}table{width:100%;border-collapse:collapse;table-layout:fixed}
th{text-align:left;font-size:8.5pt;border-bottom:1.2pt solid #333;padding:1mm 1.5mm}td{vertical-align:top;border-bottom:.5pt solid #bbb;padding:1.2mm 1.5mm;overflow-wrap:break-word}
tr{break-inside:avoid}thead{display:table-header-group}col.a{width:25%}col.b{width:9%}col.c{width:32%}col.d{width:20%}col.e{width:14%}small{font-size:8.5pt;color:#444}.r{white-space:nowrap}
.chybi{font-style:italic}.tise{color:#555}.pozn{border:1pt solid #333;padding:2.5mm 3mm;margin:3mm 0;break-inside:avoid}.pozn ul{margin:0;padding-left:5mm}.pozn li{margin-bottom:1.5mm}
footer{margin-top:5mm;font-size:8.5pt;color:#444}a{color:inherit}@media print{body{margin:0;padding:0;max-width:none}}"""


def pripad_vetou(x):
    c = x["c"]
    kdo = vztah(c)
    vek = f"v {x['vek']} {'roce' if x['vek'] == 1 else 'letech'}" if x["vek"] is not None else "věk nevíme"
    return f"{kdo}: {x['zneni']}, {vek}"


def stranka(lide, novi, nemoci, zaznamy, koren, jmena=True, dnes=None):
    dnes = dnes or datetime.date.today()
    podle = {}
    for c, z in nemoci:
        podle.setdefault(id(c), []).append(z)
    ja = next((c for c in lide if c["gen"] == 0 and c["typ"] == "predek"), None)
    blizci = [c for c in lide if c["stupen"] in (1, 2, 3) and c is not ja] + novi
    mrtvi = [c for c in blizci if c["zije"] is False]
    zname = [c for c in mrtvi if c["pricina"]]
    out = [f"<h1>Zdravotní historie rodiny</h1><p>" + (f"Pro osobu: <b>{e(ja['jmeno'])}</b>. " if ja and jmena else "") + f"Sestaveno {dnes.day}. {dnes.month}. {dnes.year} z rodokmenu a z vyprávění rodiny.</p>",
           f"<p><b>Co víme:</b> z {len(mrtvi)} zemřelých příbuzných do třetího stupně je příčina úmrtí zapsaná u {len(zname)}, u {len(mrtvi) - len(zname)} zjištěná není. "
           f"Nemoci, se kterými žili, jsou zapsané u {len({id(c) for c, _ in nemoci if c is not ja})} příbuzných. „Není zjištěná“ a „nic zapsáno“ neznamená, že nemoc v rodině nebyla.</p>"]
    if ja and podle.get(id(ja)):
        out.append("<p><b>Vlastní nemoci:</b> " + "; ".join(e(str(z["nemoc"])) + (f" (od {e(str(z['vek']))} let)" if z.get("vek") else "") for z in podle[id(ja)]) + "</p>")
    upoz = upozorneni(pripady([c for c in lide if c is not ja], [x for x in nemoci if x[0] is not ja]))
    out.append('<div class="pozn"><h2 style="margin-top:0">Co probrat s lékařem</h2>')
    if upoz:
        out.append("<ul>" + "".join(f"<li><b>{e(DOPORUCENI[k][0][0].upper() + DOPORUCENI[k][0][1:])}.</b> Zapsáno: {e('; '.join(map(pripad_vetou, sez)))}. {e(DOPORUCENI[k][1])} "
                                    f"<small>Zdroj: <a href=\"{e(DOPORUCENI[k][3])}\">{e(DOPORUCENI[k][2])}</a>.</small></li>" for k, sez in upoz)
                   + "</ul><p>Co z toho plyne, posoudí lékař.</p></div>")
    elif not zname and not nemoci:
        out.append(f"<p>Zatím není z čeho vybírat: příčinu úmrtí nemá zapsanou nikdo z blízkých příbuzných a nemoci za života také ne. "
                   "Prázdné místo v tabulce doplň s rodinou.</p></div>")
    else:
        out.append("<p>Zapsané údaje nesplňují žádné ze čtyř doporučení, se kterými je přehled porovnává (srdce a cévy, střeva, prsa a vaječníky, cukrovka). "
                   f"Vypovídá to jen o tom, co je zapsané{': u ' + str(len(mrtvi) - len(zname)) + ' z ' + str(len(mrtvi)) + ' zemřelých příčina chybí' if len(mrtvi) > len(zname) else ''}.</p></div>")
    hlava = '<table><colgroup><col class="a"><col class="b"><col class="c"><col class="d"><col class="e"></colgroup><thead><tr><th>Kdo</th><th>Věk při úmrtí</th><th>Příčina úmrtí</th><th>Nemoci za života</th><th>Odkud to víme</th></tr></thead><tbody>'
    blok = {"Rodiče, sourozenci a další z prvního stupně": lambda c: c["stupen"] == 1,
            "Ze strany otce": lambda c: c["stupen"] > 1 and bin(c["rel"])[2:4] == "10",
            "Ze strany matky": lambda c: c["stupen"] > 1 and bin(c["rel"])[2:4] == "11",
            "Strana neuvedena": lambda c: c["stupen"] > 1 and c["rel"] == 1}
    for nadpis, kam in blok.items():
        lidi = sorted((c for c in blizci if kam(c)), key=lambda c: (c["stupen"], c["typ"] not in ("predek",), c["rel"]))
        skryti = [c for c in lidi if c["stupen"] == 3 and c["typ"] == "side" and not c["pricina"] and id(c) not in podle]
        lidi = [c for c in lidi if not any(c is s for s in skryti)]
        if lidi or skryti:
            out.append(f"<h2>{nadpis}</h2>" + (hlava + "".join(radek(c, podle.get(id(c), []), jmena, zaznamy) for c in lidi) + "</tbody></table>" if lidi else "")
                       + (f"<p><small>A {len(skryti)}× sourozenec prarodičů, u kterého není zjištěná příčina úmrtí ani zapsaná nemoc.</small></p>" if skryti else ""))
    dal = [c for c in lide if c["stupen"] and c["stupen"] > 3 and not c["zije"]]
    if dal:
        skup, n = {}, 0
        for c in dal:
            if c["pricina"]:
                n += 1
                if priciny.vyloz(c["pricina"])["nejiste_cteni"]:
                    skup["nejisté čtení"] = skup.get("nejisté čtení", 0) + 1
                    continue
                for g in {p["skupina"] for p in priciny.vyloz(c["pricina"], c["umr"][1])["pojmy"]} or {"nejasne"}:
                    skup[g] = skup.get(g, 0) + 1
        out.append(f"<h2>Vzdálenější příbuzní</h2><p>Příčina úmrtí je zapsaná u {n} z {len(dal)}" + (": " + ", ".join(f"{e(priciny.SKUPINY.get(g, g))} {x}×" for g, x in sorted(skup.items(), key=lambda y: -y[1])) if skup else "")
                   + ". Do části pro lékaře nevstupují.</p>")
    nevime = sum(c["stupen"] is None for c in lide)
    out.append("<footer><p>Příčina v uvozovkách je původní znění. Výklad starých slov popisuje, co se jimi většinou myslelo; „nejspíš“ a „neurčité“ se na dnešní nemoc převést nedá. "
               + (f"U {nevime} lidí z rodokmenu je zapsaný jiný než pokrevní, nebo nejasný vztah, v přehledu nejsou. " if nevime else "")
               + "Přehled není lékařský nález. Obsahuje zdravotní údaje příbuzných: dej ho jen tomu, komu patří.</p></footer>")
    return ("<!DOCTYPE html>\n<html lang=\"cs\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width\"><meta name=\"robots\" content=\"noindex\">"
            f"<title>Zdravotní historie rodiny</title><style>{CSS}</style></head><body>\n" + "\n".join(out) + "\n</body></html>\n")


def main(a):
    if a and a[0] in ("-h", "--help"):
        print(__doc__.strip())
        return
    koren, jmena, it = 1, True, iter(a)
    for x in it:
        if x == "--bez-jmen":
            jmena = False
        elif x == "--pro" and (h := next(it, "")).isdigit() and int(h):
            koren = int(h)
        else:
            sys.exit(f"Neznám „{x}“, nebo za ním chybí číslo.\n\n{__doc__.strip()}")
    ns = osoby_data.soubor(os.path.join(ROOT, "data", "osoby.py"))
    if koren not in ns.get("P", {}):
        konec(f"osoba {koren} v data/osoby.py není.")
    cesta = priprav_slozku()
    lide = priciny_rodina.lide(ns, koren)
    nemoci, novi = nacti_nemoci(cesta, lide)

    def data(jmeno, jinak):
        p = os.path.join(ROOT, "data", jmeno)
        if not os.path.exists(p):
            return jinak
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    zaznamy = {z.get("klic"): z for z in data("zaznamy.json", [])}
    vystup = os.path.join(SLOZKA, "zdravotni_historie.html")
    with open(vystup, "w", encoding="utf-8", newline="\n") as f:
        f.write(stranka(lide, novi, nemoci, zaznamy, koren, jmena))
    print(f"Hotovo: {vystup}\nOtevři v prohlížeči a dej Tisk → Uložit jako PDF. Soubor nikam nenahrávej.")
    prepisy = data("prepisy.json", {})
    dalsi = sum(bool(priciny_rodina.v_datech(c, zaznamy, prepisy)) for c in lide if not c["zije"] and c["stupen"])
    if dalsi:
        print(f"Dalších {dalsi} příčin už v datech je, ale ne ve faktu úmrtí, na stránce proto chybí: dalsi.py --priciny")


if __name__ == "__main__":
    main(sys.argv[1:])
