#!/usr/bin/env python3
"""Kolik místa projekt zabírá: doklady, pracovní soubory, sestavený web, a jak daleko je web od limitu hostingu.
Jen čte, nic nemaže a nic neposílá.

Použití (z kořene projektu):
  misto.py          -> přehled; z pracovních souborů jen větší položky, které data nejmenují
  misto.py --vse    -> všechny položky v pracovni/, i citované

Položka v pracovni/, kterou jmenuje deník, jiný soubor v data/ nebo .md v kořeni projektu (cestou, názvem nebo svazkem),
je důkaz: nech ji. Nejmenovaná není sama o sobě odpad (rozepsané kolo, předání). Než cokoli smažeš, podívej se dovnitř, řekni uživateli, co to je,
a počkej na souhlas; pak radši koš než mazání natrvalo.
"""
import collections, fnmatch, json, os, re, sys, unicodedata
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import cache  # noqa: E402
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MB = 1024 ** 2
VETSI = 10 * MB
WEB_SOUBORU, WEB_SOUBOR = 20000, 25 * MB   # Cloudflare Workers zdarma: souborů na web, velikost jednoho (ověřeno 12/2026)
ZNOVU = [("web/dist", "npm run build"), ("web/public/img", "npm run data"), ("web/public/zdroje", "npm run data"),
         ("web/node_modules", "npm install"), ("web/.astro", "npm run build"), ("web/.wrangler", "založí se samo"),
         ("kniha/podklady", "stáhnou se znovu")]
OBRAZKY = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".jp2", ".gif", ".pdf")
JUNCTION = 0xA0000003   # os.walk by na Windows prošel i spojení do cizí složky


def soubory(koren):
    """(relativní cesta s „/“, velikost) všech souborů, bez odkazů a spojení do jiných složek."""
    fronta = [koren]
    while fronta:
        try:
            polozky = list(os.scandir(fronta.pop()))
        except OSError:
            continue
        for e in polozky:
            try:
                st = e.stat(follow_symlinks=False)
                if e.is_symlink() or getattr(st, "st_reparse_tag", 0) == JUNCTION:
                    continue
                if e.is_dir(follow_symlinks=False):
                    fronta.append(e.path)
                else:
                    yield os.path.relpath(e.path, koren).replace(os.sep, "/"), st.st_size
            except OSError:
                continue


def text(b):
    mb = b / MB
    return f"{mb / 1024:.1f} GB".replace(".", ",") if mb >= 1000 else f"{mb:.0f} MB" if mb >= 1 else "do 1 MB"


def nacti(jmeno, jinak):
    try:
        with open(os.path.join(ROOT, "data", jmeno), encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):   # rozepsaný soubor přehled nezastaví, chybu ohlásí kontrola.py
        return jinak
    return data if isinstance(data, type(jinak)) else jinak


def norm(s):
    return unicodedata.normalize("NFC", re.sub(r"\\+", "/", s)).casefold()


class Citace:
    """Co z pracovni/ jmenují data: cestou, samotným názvem, hvězdičkou, nebo id svazku („mza_1234, sn. 16“ v deníku).
    V pochybnosti platí, že citované je: vynechat důkaz z nabídky ke smazání nic nestojí, opačná chyba ano."""

    def __init__(self):
        texty = []
        for koren, cesty in ((os.path.join(ROOT, "data"), None), (ROOT, [f for f in os.listdir(ROOT) if f.endswith(".md")])):
            for c in cesty if cesty is not None else [c for c, _ in soubory(koren) if c.endswith((".md", ".py", ".json"))]:
                with open(os.path.join(koren, c), encoding="utf-8-sig", errors="replace") as f:
                    t = f.read()
                texty += [norm(t), norm(re.sub(r"\\[nrt]", " ", t))]   # „\\nscan01.png“ v JSON je nový řádek a název
        self.text = "\n".join(texty)
        slova = {w.strip(".") for w in re.findall(r"[\w.-]+", self.text)}
        self.slova = slova | {os.path.splitext(w)[0] for w in slova}
        self.vzory = {v.split("/")[0] for v in re.findall(r"pracovni/([^\s`„“\"'|,;]*\*[^\s`„“\"'|,;]*)", self.text)}
        svazky = [re.escape(norm(s)) for s in nacti("svazky.json", {}) if len(s) > 3]
        self.svazek = re.compile(rf"(?<![^\W_])(?:{'|'.join(svazky)})(?!\d)") if svazky else None

    def nazev(self, jmeno):
        jmeno = norm(jmeno)
        kmen = os.path.splitext(jmeno)[0]
        for w in (jmeno, kmen, re.sub(r"[_-]\d+[a-z]?$", "", kmen)):
            if len(w) > 3 and not w.isdigit() and (w in self.slova or re.search(r"[^\w.-]", w) and w in self.text):
                return True
        return False

    def cesta(self, c):
        """Jmenují data tenhle soubor? U souborů uvnitř složek jen obrázky a PDF: „index.html“ nic nedokazuje."""
        return bool(self.svazek and self.svazek.search(norm(c))) or c.lower().endswith(OBRAZKY) and self.nazev(c.rsplit("/", 1)[-1])

    def polozka(self, jmeno, cesty):
        return (self.nazev(jmeno) or f"pracovni/{norm(jmeno)}" in self.text or any(fnmatch.fnmatch(norm(jmeno), v) for v in self.vzory)
                or any(self.cesta(c) for c in cesty))


def radek(b, co, dodatek=""):
    return f"  {text(b):>8}  {co}" + (f"  ({dodatek})" if dodatek else "")


def prehled(vse=False):
    vsechny = list(soubory(ROOT))
    slozky, pracovni, uvnitr, kde = collections.Counter(), collections.Counter(), collections.defaultdict(list), {}
    profily, stare_weby = collections.Counter(), collections.Counter()
    for c, b in vsechny:
        cast = c.split("/")
        slozky[cast[0] if len(cast) > 1 else "."] += b
        if cast[0] == "pracovni" and len(cast) > 1:
            pracovni[cast[1]] += b
            uvnitr[cast[1]].append(c[len("pracovni/"):])
    mista_profilu = {c.rsplit("/", 1)[0] for c, _ in vsechny if c.endswith("/Local State")}
    weby = {c.rsplit("/", 1)[0] for c, _ in vsechny if c.endswith("/404.html")} - {"web/dist"}
    weby = {w for w in weby if any(c.startswith(w + "/_astro/") for c, _ in vsechny)}
    for c, b in vsechny:
        for m in mista_profilu:
            if c.startswith(m + "/"):
                profily[m] += b
        for w in weby:
            if c.startswith(w + "/"):
                stare_weby[w] += b
        for cesta, _ in ZNOVU:
            if c.startswith(cesta + "/"):
                kde[cesta] = kde.get(cesta, 0) + b

    citace, n = Citace(), len(nacti("zaznamy.json", []))
    for zbytky in (profily, stare_weby):   # do složky zkušebního prohlížeče se mohly uložit i snímky
        for m in list(zbytky):
            d = m[len("pracovni/"):] if m.startswith("pracovni/") else ""
            if (norm(m) in citace.text or any(citace.cesta(c) for c, _ in vsechny if c.startswith(m + "/"))
                    or d in uvnitr and citace.polozka(d, uvnitr[d])):
                del zbytky[m]
    doklady = slozky["zdroje"] + slozky["vyrezy"]
    na_zapis = f"{n} zápisů, 1000 zápisů by zabralo asi {text(doklady / n * 1000)}" if n else ""
    out = [f"Projekt zabírá {text(sum(b for _, b in vsechny))}", radek(doklady, "doklady: zdroje/ a vyrezy/", na_zapis)]
    popis = {"dokumenty": "rodinné dokumenty a fotky", "pracovni": "pracovní soubory, na web nejdou", ".git": "historie projektu",
             "web": "web i se sestavením", "kniha": "tištěná kniha"}
    out += [radek(b, f"{d}/" if d != "." else "soubory v kořeni", popis.get(d, "")) for d, b in slozky.most_common()
            if d not in ("zdroje", "vyrezy") and b >= MB]

    if kde:
        out += ["", "Jde vytvořit znovu (smazat má smysl, jen když místo chybí):"]
        out += [radek(kde[c], c, jak) for c, jak in ZNOVU if kde.get(c, 0) >= MB]
    if profily or stare_weby:
        out += ["", "Zbytky po zkoušení webu (podívej se dovnitř a zeptej se, než je odstraníš):"]
        out += [radek(b, c, "profil zkušebního prohlížeče") for c, b in profily.most_common()]
        out += [radek(b, c, "starší sestavení webu") for c, b in stare_weby.most_common()]

    if pracovni:
        necit = {d: b for d, b in pracovni.items() if not citace.polozka(d, uvnitr[d])}
        out += ["", f"pracovni/: {text(sum(pracovni.values()) - sum(necit.values()))} jmenují data (nech), {text(sum(necit.values()))} ne"
                + ("" if vse else "; z toho větší:")]
        out += [radek(b, d, "" if d in necit else "citováno, nech") for d, b in pracovni.most_common() if vse or d in necit and b >= VETSI]
        out += [] if vse else [f"  a menší; všechno ukáže --vse (položek: {len(pracovni)})"]

    web = [(c, b) for c, b in vsechny if c.startswith("web/dist/")]
    if web:
        out += ["", f"Sestavený web: {len(web)} souborů, {100 * len(web) / WEB_SOUBORU:.0f} % limitu Cloudflare zdarma ({WEB_SOUBORU})"]
        out += [f"  POZOR: {c} má {text(b)}, Cloudflare bere nejvýš 25 MB na soubor" for c, b in web if b > WEB_SOUBOR]
    uloz = sum(b for _, b in soubory(cache.KOREN)) if os.path.isdir(cache.KOREN) else 0
    out += ["", f"Mimo projekt: mezipaměť snímků pro všechny rodokmeny {text(uloz)}, nejvýš {text(cache.LIMIT)}, maže se sama"]
    return out


def main(a):
    if a and a != ["--vse"]:
        if a[0] in ("-h", "--help"):
            print(__doc__.strip())
            return
        sys.exit(f"Neznám „{a[0]}“.\n\n{__doc__.strip()}")
    print("\n".join(prehled(vse=bool(a))))


if __name__ == "__main__":
    main(sys.argv[1:])
