#!/usr/bin/env python3
"""Příčiny úmrtí pro web: kapitola Nemoci v U nás v rodině a řádek u osoby. Volá ho export_web.py, sám nic nespouští.

Zapíná se ve web.json: "priciny_umrti": true. Příčinu dostane každý zemřelý předek, u kterého je čtení jisté a slovník slovo
zná. Podle druhu příčiny ani podle roku se nevynechává nic; koho export vynechal kvůli čtení, to vypíše. Žijící příčinu
nedostanou nikdy. Web ukáže, co dostane, a nic neodvozuje.
"""
import re, unicodedata
import priciny

# id pojmu ve slovníku -> skupina pro větu kapitoly a název: česky, slovensky, anglicky
NAZVY = {
    "tbc": ("plice", "souchotiny", "suchoty", "consumption"), "tbc_jasna": ("plice", "tuberkulóza", "tuberkulóza", "tuberculosis"),
    "zapal_plic": ("plice", "zápal plic", "zápal pľúc", "pneumonia"), "pohrudnice": ("plice", "zánět pohrudnice", "zápal pohrudnice", "pleurisy"),
    "pichani": ("plice", "píchání v boku", "pichanie v boku", "a stitch in the side"), "kasel": ("plice", "kašel", "kašeľ", "a cough"),
    "dusnost": ("plice", "dušnost", "dýchavičnosť", "shortness of breath"), "katar": ("plice", "katar", "katar", "catarrh"),
    "prudusky": ("plice", "zánět průdušek", "zápal priedušiek", "bronchitis"), "lungenlahmung": ("plice", "ochrnutí plic", "ochrnutie pľúc", "paralysis of the lungs"),
    "plicni_vada": ("plice", "nemoc plic", "choroba pľúc", "lung disease"), "rozedma": ("plice", "rozedma plic", "rozdutie pľúc", "emphysema"),
    "chrleni": ("plice", "chrlení krve", "chrlenie krvi", "coughing up blood"), "steckfluss": ("plice", "zahlenění", "zahlienenie", "choking phlegm"),
    "nestovice": ("nakaza", "neštovice", "kiahne", "smallpox"), "plane_nestovice": ("nakaza", "plané neštovice", "ovčie kiahne", "chickenpox"),
    "spalnicky": ("nakaza", "spalničky", "osýpky", "measles"), "spala": ("nakaza", "spála", "šarlach", "scarlet fever"),
    "zaskrt": ("nakaza", "záškrt", "záškrt", "diphtheria"), "angina": ("nakaza", "zánět hrdla", "zápal hrdla", "a throat infection"),
    "cerny_kasel": ("nakaza", "černý kašel", "čierny kašeľ", "whooping cough"), "tyfus": ("nakaza", "tyfus", "týfus", "typhus"),
    "hlavnicka": ("nakaza", "hlavnička", "hlavnička", "typhoid fever"), "horka_nemoc": ("nakaza", "horká nemoc", "horúčka", "a high fever"),
    "horecka": ("nakaza", "horečka", "horúčka", "fever"), "malarie": ("nakaza", "střídavá zimnice", "striedavá zimnica", "intermittent fever"),
    "cholera": ("nakaza", "cholera", "cholera", "cholera"), "brechruhr": ("nakaza", "průjem se zvracením", "hnačka s vracaním", "vomiting and diarrhoea"),
    "uplavice": ("nakaza", "úplavice", "úplavica", "dysentery"), "prujem": ("nakaza", "průjem", "hnačka", "diarrhoea"),
    "chripka": ("nakaza", "chřipka", "chrípka", "influenza"), "ruze": ("nakaza", "růže", "ruža", "erysipelas"),
    "sepse": ("nakaza", "otrava krve", "otrava krvi", "blood poisoning"), "tetanus": ("nakaza", "tetanus", "tetanus", "tetanus"),
    "vzteklina": ("nakaza", "vzteklina", "besnota", "rabies"), "mor": ("nakaza", "mor", "mor", "plague"),
    "meningitida": ("nakaza", "zánět mozku", "zápal mozgu", "inflammation of the brain"),
    "mrtvice": ("mrtvice", "mrtvice", "mŕtvica", "a stroke"), "mozkova_mrtvice": ("mrtvice", "mozková mrtvice", "mozgová mŕtvica", "a stroke"),
    "srdecni_mrtvice": ("srdce", "srdeční mrtvice", "srdcová mŕtvica", "heart failure"), "kornateni": ("srdce", "kornatění tepen", "kôrnatenie tepien", "hardening of the arteries"),
    "srdecni_vada": ("srdce", "srdeční vada", "srdcová chyba", "a heart defect"), "srdce": ("srdce", "nemoc srdce", "choroba srdca", "heart disease"),
    "srdce_zanet": ("srdce", "zánět srdce", "zápal srdca", "inflammation of the heart"), "infarkt": ("srdce", "infarkt", "infarkt", "a heart attack"),
    "vodnatelnost": ("jine", "vodnatelnost", "vodnateľnosť", "dropsy"), "vodnatelnost_hrudi": ("jine", "voda na hrudníku", "voda na hrudníku", "dropsy of the chest"),
    "snet": ("jine", "sněť", "sneť", "gangrene"), "vnitrni_snet": ("jine", "vnitřní sněť", "vnútorná sneť", "internal gangrene"),
    "rakovina": ("nador", "rakovina", "rakovina", "cancer"), "rakovina_prsu": ("nador", "rakovina prsu", "rakovina prsníka", "breast cancer"),
    "rakovina_zaludku": ("nador", "rakovina žaludku", "rakovina žalúdka", "stomach cancer"), "rakovina_strev": ("nador", "rakovina střev", "rakovina čriev", "bowel cancer"),
    "rakovina_jater": ("nador", "rakovina jater", "rakovina pečene", "liver cancer"),
    "strevni_zanet": ("jine", "zánět střev", "zápal čriev", "inflammation of the bowels"), "slepe_strevo": ("jine", "slepé střevo", "slepé črevo", "appendicitis"),
    "pobrisnice": ("jine", "zánět pobřišnice", "zápal pobrušnice", "peritonitis"), "vred_zaludku": ("jine", "žaludeční vřed", "žalúdočný vred", "a stomach ulcer"),
    "zauzleni": ("jine", "kýla", "prietrž", "a hernia"), "kolika": ("jine", "kolika", "kolika", "colic"), "zloutenka": ("jine", "žloutenka", "žltačka", "jaundice"),
    "jatra": ("jine", "nemoc jater", "choroba pečene", "liver disease"), "zlucnik": ("jine", "žlučové kameny", "žlčové kamene", "gallstones"),
    "zaludek": ("jine", "nemoc žaludku", "choroba žalúdka", "a stomach illness"), "ledviny": ("jine", "nemoc ledvin", "choroba obličiek", "kidney disease"),
    "padoucnice": ("jine", "padoucnice", "padúcnica", "epilepsy"), "krece": ("jine", "křeče", "kŕče", "convulsions"),
    "mozek_ochrnuti": ("mrtvice", "ochrnutí", "ochrnutie", "paralysis"), "cukrovka": ("jine", "cukrovka", "cukrovka", "diabetes"),
    "porod": ("porod", "porod", "pôrod", "childbirth"), "omladnice": ("porod", "horečka omladnic", "horúčka šestonedieľok", "childbed fever"),
    "stari": ("stari", "stáří", "staroba", "old age"), "vysileni": ("stari", "sešlost", "zoslabnutosť", "exhaustion"),
    "slabost": ("jine", "slabost", "slabosť", "weakness"), "ubyte": ("jine", "úbytě", "úbyte", "wasting"),
    "utonuti": ("uraz", "utonutí", "utopenie", "drowning"), "uraz": ("uraz", "úraz", "úraz", "an accident"),
    "skrofle": ("nakaza", "krtice", "krtice", "scrofula"), "zardenky": ("nakaza", "zarděnky", "rubeola", "rubella"),
    "frizl": ("nakaza", "horečka s vyrážkou", "horúčka s vyrážkou", "a fever with a rash"), "vyrazka": ("jine", "vyrážka", "vyrážka", "a rash"),
    "nakaza": ("nakaza", "nakažlivá nemoc", "nákazlivá choroba", "a contagious disease"), "syfilis": ("nakaza", "syfilis", "syfilis", "syphilis"),
    "snet_slezinna": ("nakaza", "sněť slezinná", "sneť slezinná", "anthrax"), "blouzneni": ("nakaza", "horečka s blouzněním", "horúčka s blúznením", "a fever with delirium"),
    "priusnice": ("nakaza", "příušnice", "mumps", "mumps"), "detska_obrna": ("nakaza", "dětská obrna", "detská obrna", "polio"),
    "brustbraune": ("srdce", "tíseň na prsou", "tieseň na hrudi", "tightness of the chest"), "angina_pectoris": ("srdce", "angina pectoris", "angina pectoris", "angina pectoris"),
    "bolest_srdce": ("srdce", "bolest u srdce", "bolesť pri srdci", "pain at the heart"), "embolie": ("srdce", "embolie", "embólia", "an embolism"),
    "vydut": ("srdce", "prasklá tepna", "prasknutá tepna", "a burst artery"),
    "rakovina_vajecniku": ("nador", "rakovina vaječníků", "rakovina vaječníkov", "ovarian cancer"), "rakovina_delohy": ("nador", "rakovina dělohy", "rakovina maternice", "cancer of the womb"),
    "rakovina_plic": ("nador", "rakovina plic", "rakovina pľúc", "lung cancer"), "rakovina_prostaty": ("nador", "rakovina prostaty", "rakovina prostaty", "prostate cancer"),
    "rakovina_slinivky": ("nador", "rakovina slinivky", "rakovina pankreasu", "pancreatic cancer"), "leukemie": ("nador", "leukémie", "leukémia", "leukaemia"),
    "nadory_mozku": ("nador", "nádor mozku", "nádor mozgu", "a brain tumour"), "otok": ("jine", "otok nebo nádor", "opuch alebo nádor", "a swelling"),
    "usta": ("jine", "vředy v ústech", "vredy v ústach", "mouth ulcers"), "cervi": ("jine", "červi", "červy", "worms"),
    "mocove": ("jine", "nemoc močových cest", "choroba močových ciest", "a urinary disease"), "mozek_voda": ("jine", "voda na mozku", "voda na mozgu", "water on the brain"),
    "mozek": ("jine", "nemoc mozku", "choroba mozgu", "a disease of the brain"), "demence": ("jine", "demence", "demencia", "dementia"),
    "parkinson": ("jine", "Parkinsonova nemoc", "Parkinsonova choroba", "Parkinson's disease"), "dusevni": ("jine", "duševní nemoc", "duševná choroba", "mental illness"),
    "dna": ("jine", "dna", "dna", "gout"), "krivice": ("jine", "křivice", "krivica", "rickets"), "kurdeje": ("jine", "kurděje", "skorbut", "scurvy"),
    "chudokrevnost": ("jine", "chudokrevnost", "chudokrvnosť", "anaemia"), "vole": ("jine", "vole", "struma", "goitre"),
    "krvaceni": ("jine", "vykrvácení", "vykrvácanie", "loss of blood"), "potrat": ("porod", "potrat", "potrat", "a miscarriage"),
    "deloha": ("jine", "nemoc dělohy", "choroba maternice", "a disease of the womb"), "psotnik": ("jine", "psotník", "psotník", "infant convulsions"),
    "bred": ("jine", "břed", "vred", "an ulcer"), "zuby": ("jine", "růst zubů", "rast zubov", "teething"),
    "slabost_vrozena": ("jine", "vrozená slabost", "vrodená slabosť", "weakness from birth"), "nedonosene": ("jine", "předčasné narození", "predčasné narodenie", "premature birth"),
    "mrtve_narozene": ("jine", "narození bez života", "narodenie bez života", "stillbirth"), "po_narozeni": ("jine", "smrt hned po narození", "smrť hneď po narodení", "death soon after birth"),
    "detska_nemoc": ("jine", "dětská nemoc", "detská choroba", "a childhood illness"), "uduseni": ("uraz", "udušení", "udusenie", "suffocation"),
    "otrava": ("jine", "otrava", "otrava", "poisoning"), "sebevrazda": ("jine", "sebevražda", "samovražda", "suicide"),
    "nasili": ("jine", "násilná smrt", "násilná smrť", "a violent death"), "hlad": ("jine", "hlad", "hlad", "hunger"),
    "apostem": ("jine", "hnisavý vřed", "hnisavý vred", "an abscess"), "zanet": ("jine", "zánět", "zápal", "an inflammation"),
    "nahla_smrt": ("jine", "náhlá smrt", "náhla smrť", "sudden death"), "obycejna": ("jine", "obyčejná smrt", "obyčajná smrť", "an ordinary death"),
    "neduh": ("jine", "vleklá nemoc", "zdĺhavá choroba", "a long illness"), "bolest": ("jine", "bolest", "bolesť", "pain"),
}


_KONEC = re.compile(r"[,;)]|\((?!\s*\?)|\s+[–-]\s|\.(?:\s|$)|\s+(?=\d)")     # kde za „příčina: tyfus“ začíná něco jiného
_CIZI = re.compile(r"(?i)\b(?:dcer|syn|manžel|bratr|sestr|matk|otec|otce|otci|dít|dět|žen[aoy]|muž|vdov|kter|jeho\b|její\b)")


def _cista(text, pojem):
    """Text události bez příčiny, kterou web tiskne sám. Zmizí jen příčina; je-li v něm i jiná nebo cizí, zůstane celý."""
    if {x["id"] for x in priciny.vyloz(text)["pojmy"]} != {pojem}:
        return text
    m = priciny.OZNACENA.search(text)
    if m:
        zbytek = text[m.end():]
        konec = _KONEC.search(zbytek)
        t = text[:m.start()] + (re.sub(r"^\.|^\s+[–-]\s", ",", zbytek[konec.start():]) if konec else "")
        t = re.sub(r"([,;(])(?:\s*[,;])+", r"\1", re.sub(r"\(\s*\)", "", t))
        t = re.sub(r"\(\s*[,;]?\s*", "(", re.sub(r"[\s,;]+\)", ")", t))
    elif _CIZI.search(text):
        return text
    else:       # „domkář, 50 let, na tyfus“: jen úsek, který říká příčinu a nic víc
        useky = re.split(r"([,;])", text)
        t = "".join(u for u in useky if "(" in u or len(u.split()) > 5 or not priciny.vyloz(u)["pojmy"])
        t = re.sub(r"([,;])(?:\s*[,;])+", r"\1", t)
    return re.sub(r"\s{2,}", " ", re.sub(r"^[\s,;.]+|[\s,;]+$", "", t))


def _z_oznaceni(pole):
    """Slovo příčiny označené na snímku (pole `pricina` v pole_zapisu.json): nejpřesnější, vybral ho člověk nebo Claude nad snímkem."""
    for f in (pole or {}).get("fields") or []:
        if f.get("id") == "pricina":
            return " ".join(o[0] if isinstance(o, list) else str(o) for o in f.get("orig") or [])
    return ""


def _holy(slovo):
    return "".join(c for c in unicodedata.normalize("NFD", slovo.lower()) if c.isalpha())


def _je_jmeno(jmeno, slovo):
    """Je `slovo` z názvu zápisu křestní jméno `jmeno`, i skloněné? Jan sedí na Jana, ne na Jakuba; František ne na Františky."""
    a, b = _holy(jmeno), _holy(slovo)
    zena = a[-1:] in ("a", "e")
    kmeny = {a[:-1] if a[-1:] in "aeiouy" else a, re.sub(r"(?<=.{2})e(?=[lkc]$)", "", a), re.sub(r"i[ei]$", "", a)}
    return a == b or any(len(k) > 1 and b.startswith(k) and b[len(k):] in (("y", "e", "i", "ie", "u", "ou") if zena else ("a", "e", "u", "i", "ovi", "em", "iho"))
                         for k in kmeny)


def _je_o_nem(p, zaznam):
    """Je zápis o úmrtí té osoby? V `r` bývá i úmrtí dítěte nebo partnera; rozhodne první jméno v názvu („Úmrtí Jana Goly“)."""
    slova = [w for w in re.findall(r"\w+", zaznam.get("nazev") or "") if w.lower() not in ("úmrtí", "pohřeb", "smrt", "skon", "zemřel", "zemřela", "zápis")]
    i = next((i for i, w in enumerate(slova) if w[0].isupper()), len(slova))
    if i == len(slova) or any(re.match(r"dít|dět|syn|dcer|manžel|chot|otc|matk|brat|sest|novoroz", w) for w in slova[:i]):
        return False
    return any(_je_jmeno(x, slova[i]) for x in re.findall(r"\w{2,}", f"{p.get('given') or ''} {(p.get('name') or '').split(' ')[0]}"))


def _ze_zapisu(klic, zaznam, prepis, pole):
    """(znění, klíč zápisu, když je to jeho vlastní slovo) ze zápisu o úmrtí."""
    if (zneni := _z_oznaceni(pole)):
        return zneni, klic
    zneni, odkud = priciny.pricina_zapisu(zaznam, prepis)
    if not zneni and (m := priciny._SLOUPEC.search((prepis or {}).get("orig") or "")):
        zneni = m[1].strip()          # slovo ze sloupce, které slovník nezná: aspoň do výpisu
    return zneni, klic if odkud == "přepis" else ""


def _pochybnost_faktu(fakt, zneni):
    """„prý, příčina: tyfus“ a „příčina: tyfus (asi)“; „† asi 1850 …“ pochybuje jen o roku."""
    m = priciny.OZNACENA.search(fakt)
    usek = re.split(r"[,;(]", fakt[:m.start()].rstrip(" ,;:(–-"))[-1]
    konec = fakt.find(zneni, m.end()) + len(zneni)
    return priciny.pochybnost(usek, len(usek), len(usek)) or priciny.pochybnost(fakt[m.end():], 0, konec - m.end())


def najdi(p, zaznamy, prepisy, pole):
    """(příčina pro osobu ze site.json nebo None, co má uživatel vědět). Platí „příčina: …“ z faktu, pak zápis o jejím
    úmrtí; příčinu, kterou nikdo neoznačil, jen ohlásí, protože může patřit někomu jinému („manžel zemřel na tyfus“)."""
    udalosti = [e for e in p.get("events", []) if e.get("type") in ("death", "burial")]
    if p.get("living") or not udalosti:
        return None, ""
    data = [d for e in udalosti if e["type"] == "death" and (d := e.get("date") or {}).get("q") in ("exact", "approx") and not d.get("uncertain")]
    rok = max((d["y"] for d in data if d.get("y")), default=None)    # vedle „† před 10/1887“ může stát i přesné datum
    fakta = [e.get("raw") or "" for e in udalosti]
    klic = next((e["record"] for e in udalosti if e.get("record") and zaznamy.get(e["record"], {}).get("druh") == "Z"), None)
    zneni = next((x + _pochybnost_faktu(f, x) for f in fakta if (x := priciny.pricina_faktu(f))), "")
    v_zapisu, slovo = _ze_zapisu(klic, zaznamy[klic], prepisy.get(klic), pole.get(klic)) if klic else ("", "")
    cizi = bool(v_zapisu) and not _je_o_nem(p, zaznamy[klic])
    if not zneni and cizi:
        return None, f"{v_zapisu} (zápis {klic} je podle názvu o někom jiném)"
    if not zneni and not v_zapisu:
        navrh = next((x for f in fakta if (x := priciny.neoznacena(f))), "")
        return None, f"{navrh} (je-li to jeho příčina, označ ji ve faktu „příčina: …“)" if navrh else ""

    def cti(text):
        v = priciny.vyloz(text, rok)
        return v if v["stav"] == "znam" and not (v["nejiste_cteni"] or v["priblizne"] or priciny.NETVRDI.search(text)) else None
    v, z = cti(zneni or v_zapisu), None if cizi else cti(v_zapisu)
    if not v:
        return None, zneni or v_zapisu
    pojem = v["pojmy"][0]["id"]       # u víc příčin první: tu zapsali jako hlavní
    stejna = bool(z) and pojem in {x["id"] for x in z["pojmy"]}
    skupina, cs, sk, en = NAZVY[pojem]
    return dict(id=pojem, group=skupina, name=dict(cs=cs, sk=sk, en=en), **(dict(y=rok) if rok else {}),
                **(dict(written=z["zneni"], record=slovo) if stejna and slovo else {})), (
        f"{zneni}, ale v zápisu {klic} stojí „{v_zapisu}“ (na webu je příčina z faktu)" if z and not stejna else "")


def dopln(site, cfg, zaznamy, prepisy, pole):
    """Přidá lidem v site.json `cause`. Vypnuto = nezmění nic. Vrací (počet příčin, [„jméno: co ověřit“])."""
    if cfg.get("priciny_umrti") is not True:
        return 0, []
    n, nejiste, zaznamy = 0, [], {z["klic"]: z for z in zaznamy}
    for p in site["people"].values():
        pricina, overit = najdi(p, zaznamy, prepisy, pole)
        nejiste += [f"{p.get('name') or p.get('slug')}: {overit}"] if overit else []
        if not pricina:
            continue
        p["cause"], n = pricina, n + 1
        for e in p["events"]:
            if e["type"] in ("death", "burial"):
                if e.get("text"):
                    e["text"] = _cista(e["text"], pricina["id"])
                if e.get("notes"):
                    e["notes"] = [t for x in e["notes"] if (t := _cista(x, pricina["id"]))]
        if (p.get("death") or {}).get("note"):
            p["death"]["note"] = _cista(p["death"]["note"], pricina["id"])
    return n, nejiste


def vypis(n, nejiste):
    """Řádky do výpisu exportu."""
    return ([f"Příčiny úmrtí na webu (priciny_umrti ve web.json): {n}, i u nedávno zemřelých"] if n else []) + (
        ["Příčiny k ověření; nejisté čtení, domněnka a slovo mimo slovník na web nejdou:"] + ["  - " + x for x in nejiste] if nejiste else [])
