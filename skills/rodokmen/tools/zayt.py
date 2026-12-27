#!/usr/bin/env python3
"""Židovské matriky, jejich opisy u katolických farářů a familiantské knihy na zayt.org (kopie z Národního archivu).

Použití (z kořene projektu):
  zayt.py hledej "<obec>" [rok]      -> knihy ze všech tří sbírek: kniha | název | sídlo | snímků
  zayt.py info <kniha>               -> obce, roky, počet snímků a odkaz do Národního archivu
  zayt.py snimek <kniha> <snímek> <vystup.jpg> [x0,y0,x1,y1] [nahled]
                                     -> snímek, nebo jen výřez ve zlomcích stránky; „nahled“ = poloviční rozlišení
  zayt.py svazek <kniha>             -> zapíše knihu do data/svazky.json
  <kniha> = co vypíše „hledej“ (jewish-registers-1784-1949/n-1403), nebo adresa z prohlížeče
Víc snímků vedle sebe, třeba jména familiantů: mapa_knihy.py zayt <kniha> <od> <do> 1 --vedle --vyrez 0.13,0.13,0.28,0.45
Web vede dobrovolník: stahuj jen snímky, které čteš, ne celé knihy.
"""
import concurrent.futures as futures, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import cache, sdileni, slusne  # noqa: E402 – brzda
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

WEB = "https://zayt.org"
SBIRKY = {1: "Židovské matriky 1784–1949", 2: "Opisy vedené katolickými faráři 1780–1911", 8: "Familiantské knihy 1811–1848 (jen Čechy)"}
NAJEDNOU = 40


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": slusne.UA}), timeout=60) as r:
        return r.read()


def soubor(url):
    """Část knih leží na serveru ve složce partial/."""
    try:
        return get(url)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        return get(url.replace("files.zayt.org/", "files.zayt.org/partial/", 1))


def rozsahy(b):
    """{"N": "1788–1798"} z „{[1788,1799)}“ (konec je první rok po knize); mezery zůstanou vidět."""
    out = {}
    for d in "NOZ":
        useky = re.findall(r"\[(\d{4}),(\d{4})\)", str(b.get(f"date_ranges_{d.lower()}") or ""))
        if useky:
            out[d] = ", ".join(f"{a}–{int(z) - 1}" if int(z) - 1 > int(a) else a for a, z in useky)
    return out


def dotaz(text, sbirka):
    q = {"query": {"searchTerm": text, "hasFilters": False}, "collectionID": sbirka, "range": [0, NAJEDNOU - 1]}
    return json.loads(get(f"{WEB}/api/books?q=" + urllib.parse.quote(json.dumps(q, ensure_ascii=False, separators=(",", ":")))))


def hledej(obec, rok=None):
    celkem = 0
    for cislo, popis in SBIRKY.items():
        d = dotaz(obec, cislo)
        if not d["books"] and sdileni.norm(obec) != obec.lower():   # názvy familiantských knih najde web jen bez diakritiky
            d = dotaz(sdileni.norm(obec), cislo)
        knihy = []
        for b in d["books"]:
            roky = [int(x) for h in rozsahy(b).values() for x in re.findall(r"\d{4}", h)]
            if not rok or not roky or min(roky) <= rok <= max(roky):   # kniha bez uvedených let se nevylučuje
                knihy.append(b)
        print(f"== {popis}: {d['count']}" + (f", z toho pro rok {rok}: {len(knihy)}" if rok else ""))
        for b in knihy:
            print(f"{b['full_slug']} | {b['title']} | {b['place']} | {b['num_pages']} sn.")
        if d["count"] > len(d["books"]):
            print(f"… to je jen prvních {len(d['books'])}, zpřesni obec")
        celkem += len(knihy)
    if not celkem:
        print("Nic. Kniha je vedená pod sídlem náboženské obce nebo fary: zkus větší sousední obec nebo jen začátek názvu.")
    return 0 if celkem else 1


def kniha(text):
    m = re.fullmatch(r"(?:https://(?:www\.)?zayt\.org)?/?(?:collections/)?([a-z0-9-]+/[a-z0-9-]+)/?(?:\?.*)?", text)
    if not m:
        sys.exit(f"„{text}“ není kniha ze zayt.org. Zadej, co vypíše „zayt.py hledej“.")
    adresa = f"{WEB}/collections/{m[1]}"
    try:
        h = get(adresa).decode("utf-8")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            sys.exit(f"Kniha {m[1]} na zayt.org není.")
        raise

    def udaj(klic):
        n = re.search(rf'[{{,]"?{re.escape(klic)}"?:("(?:[^"\\]|\\.)*")', h)
        return json.loads(n[1]) if n else ""
    obce = re.search(r'alternate_places:(\[[^\]]*\])', h)
    k = {"id": m[1], "adresa": adresa, "nazev": udaj("title"), "sidlo": udaj("place"), "obce": json.loads(obce[1]) if obce else [],
         "archiv": udaj("vademecum_permalink"), "fond": udaj("Název fondu"),
         "roky": rozsahy({f"date_ranges_{d}": udaj(f"date_ranges_{d}") for d in "noz"}),
         "snimky": {int(n): (u.rstrip("/"), int(o or 0)) for n, u, o in
                    re.findall(r'page_number:(\d+),url:"(https://files\.zayt\.org/[\w/.-]+)"(?:,rotation:(\d+))?', h)}}
    if not k["snimky"]:
        sys.exit(f"Stránka knihy vypadá jinak, než nástroj zná. Otevři ji v prohlížeči: {adresa}")
    return k


def info(text):
    k = kniha(text)
    print(f"{k['nazev']}\nsídlo: {k['sidlo']}\nobce: {'; '.join(k['obce'])}\n"
          f"roky: {', '.join(f'{d} {r}' for d, r in k['roky'].items()) or 'neuvedené'}\nsnímků: {len(k['snimky'])}\n"
          f"{k['adresa']}\nNárodní archiv: {k['archiv'] or 'bez odkazu'} ({k['fond']})")
    return 0


def pred_otocenim(vyrez, otoceni):
    """Výřez zadaný na otočeném snímku, jak ho čtenář vidí, přepočtený na uložený."""
    x0, y0, x1, y1 = vyrez
    return {90: (y0, 1 - x1, y1, 1 - x0), 180: (1 - x1, 1 - y1, 1 - x0, 1 - y0), 270: (1 - y1, x0, 1 - y0, x1)}.get(otoceni % 360, vyrez)


def snimek(text, n, out, vyrez=(0, 0, 1, 1), nahled=False):
    M = cache._magick()
    if not M:
        sys.exit("Chybí ImageMagick (reference/instalace.md).")
    if not os.path.isdir(os.path.dirname(os.path.abspath(out))):
        sys.exit(f"Složka pro {out} neexistuje.")
    k = kniha(text)
    if n not in k["snimky"]:
        sys.exit(f"Snímek {n} v knize není, má {min(k['snimky'])}–{max(k['snimky'])}.")
    zaklad, otoceni = k["snimky"][n]
    x = soubor(zaklad + "/ImageProperties.xml").decode()
    W, H, T = (int(re.search(rf'{p}="(\d+)"', x)[1]) for p in ("WIDTH", "HEIGHT", "TILESIZE"))
    urovne = cache.urovne(W, H, T)
    L = max(0, len(urovne) - (2 if nahled else 1))
    w, h = urovne[L]
    pred = sum(-(-a // T) * -(-b // T) for a, b in urovne[:L])
    x0, y0, x1, y1 = (round(a * b) for a, b in zip(pred_otocenim(vyrez, otoceni), (w, h, w, h)))
    nx = -(-w // T)
    with tempfile.TemporaryDirectory(prefix="rodokmen_zayt_") as tmp:
        def dlazdice(xy):
            x, y = xy
            f = os.path.join(tmp, f"{x}-{y}.jpg")
            with open(f, "wb") as fh:
                fh.write(soubor(f"{zaklad}/TileGroup{(pred + y * nx + x) // 256}/{L}-{x}-{y}.jpg"))
            return [f, "-geometry", f"{x * T - x0:+d}{y * T - y0:+d}", "-composite"]
        mrizka = [(x, y) for y in range(y0 // T, (y1 - 1) // T + 1) for x in range(x0 // T, (x1 - 1) // T + 1)]
        with futures.ThreadPoolExecutor(4) as ex:   # tempo hlídá brzda
            kousky = list(ex.map(dlazdice, mrizka))
        args = [M, "-size", f"{x1 - x0}x{y1 - y0}", "xc:white", *(a for k_ in kousky for a in k_)]
        args += (["-rotate", str(otoceni)] if otoceni else []) + ["-quality", "90", os.path.abspath(out)]
        r = subprocess.run(args, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"ImageMagick snímek nesložil: {r.stderr.strip()[-200:]}")
    print(f"{out}\nodkaz: {k['adresa']}?p={n}")
    return 0


def svazek(text):
    k = kniha(text)
    klic = "zayt_" + k["id"].split("/")[1]
    s = {"archiv": f"Národní archiv – {k['fond'] or 'židovské matriky'}", "portal": "zayt.org",
         "svazek": f"{k['nazev']}, {k['sidlo']}", "popis": "; ".join(o.split(",")[0] for o in k["obce"]), "url": k["adresa"]}
    if k["roky"] and all("," not in r for r in k["roky"].values()):
        s["roky"] = k["roky"]
    if klic in sdileni.svazky() and sdileni.svazky()[klic].get("url") != k["adresa"]:
        klic = "zayt_" + k["id"].replace("/", "_")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "zapis.py"),
                        "svazky", klic, "-", "--sloucit"], input=json.dumps(s, ensure_ascii=False), text=True, encoding="utf-8")
    if not r.returncode:
        print(f"klíč svazku: {klic}\nPůvodní kniha: {k['archiv']}")
    return r.returncode


def main(a):
    if len(a) in (2, 3) and a[0] == "hledej" and a[1].strip() and (len(a) == 2 or re.fullmatch(r"\d{4}", a[2])):
        return hledej(a[1].strip(), int(a[2]) if len(a) == 3 else None)
    if len(a) == 2 and a[0] in ("info", "svazek"):
        return (info if a[0] == "info" else svazek)(a[1])
    if a[:1] == ["snimek"]:
        nahled = "nahled" in a
        a = [x for x in a if x != "nahled"]
        if len(a) in (4, 5) and a[2].isdigit():
            v = (0, 0, 1, 1)
            if len(a) == 5:
                try:
                    v = tuple(float(x) for x in a[4].split(","))
                    assert len(v) == 4 and 0 <= v[0] < v[2] <= 1 and 0 <= v[1] < v[3] <= 1
                except (ValueError, AssertionError):
                    sys.exit("Výřez zadej jako zlomky stránky x0,y0,x1,y1, třeba 0.1,0.1,0.5,0.4.")
            return snimek(a[1], int(a[2]), a[3], v, nahled)
    sys.exit(__doc__.strip())


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except urllib.error.HTTPError as e:
        sys.exit(f"zayt.org odpověděl HTTP {e.code} ({e.url[:120]}).")
    except urllib.error.URLError as e:
        sys.exit(f"zayt.org neodpovídá ({e.reason}). Zkus to později.")
