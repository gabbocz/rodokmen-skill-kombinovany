#!/usr/bin/env python3
"""Veřejná ukázka webu: vymyšlená rodina Novákových, bez přihlášení, otevřená vyhledávačům.

  python -I -X utf8 ukazka-web/postav.py <pracovní složka> <adresa webu>
      např. postav.py C:/tmp/ukazka https://ukazka.example.cz
Založí v prázdné složce projekt s ukázkou, sestaví web a upraví hotové stránky ve web/dist: pruh s odkazem na skill, názvy pro
vyhledávače, canonical, sitemap.xml, robots.txt. Nic nikam neposílá. Nasazení: ukazka-web/README.md.

Šablona rodinného webu vyhledávače zakazuje a tenhle skript to v ní nemění. Bere jen data ukázky ze skillu, do složky,
kde už něco je, nesáhne: rodinný web se odtud otevřít nedá.
Do vyhledávačů jdou české a slovenské stránky. Příběhy ukázky nemají anglický překlad, anglické stránky jsou proto napůl české.
"""
import html, json, os, re, shutil, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GITHUB = "https://github.com/lunashirley/rodokmen-matrika"
JAZYKY = ("cs", "sk", "en")
PRUH = {
    "cs": ("Ukázka s vymyšlenou rodinou.", "Web o té vaší postaví Po předcích, skill pro Claude Code.", "Zobrazit na GitHubu"),
    "sk": ("Ukážka s vymyslenou rodinou.", "Web o tej vašej postaví Po předcích, skill pre Claude Code.", "Zobraziť na GitHube"),
    "en": ("A demo with an invented family.", "Po předcích, a skill for Claude Code, builds one about yours.", "View on GitHub"),
}
PRIPONA = {"cs": "ukázka s vymyšlenou rodinou", "sk": "ukážka s vymyslenou rodinou", "en": "demo with an invented family"}
UVOD = {
    "/": ("Rodokmen s pomocí AI: ukázka rodinného webu z matrik | Po předcích",
          "Takhle vypadá rodokmen, který z českých a slovenských matrik sestaví Claude: strom předků, mapa, příběhy a u každého údaje "
          "původní zápis. Rodina na ukázce je vymyšlená."),
    "/sk/": ("Rodokmeň s pomocou AI: ukážka rodinného webu z matrík | Po předcích",
             "Takto vyzerá rodokmeň, ktorý z českých a slovenských matrík zostaví Claude: strom predkov, mapa, príbehy a pri každom údaji "
             "pôvodný zápis. Rodina na ukážke je vymyslená."),
}
NEPOSILA = {"cs": "V ukázce se nic neodesílá", "sk": "V ukážke sa nič neodosiela", "en": "Nothing is sent from the demo"}
STYL = """
.uk{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:2px var(--sp-4);padding:9px var(--gutter);
  background:var(--accent);color:var(--on-accent);font:400 var(--fs-small)/1.4 var(--font-sans);text-align:center}
.uk p{margin:0;max-width:none}
.uk strong{font-weight:600}
.uk a{color:var(--on-scrim-link);font-weight:600;text-underline-offset:3px;white-space:nowrap;padding:3px 0}
.uk a:hover{color:var(--on-accent)}
.uk a:focus-visible{outline:2px solid var(--on-scrim-link);outline-offset:3px}
.dop-send[disabled]{background:none;color:var(--ink-3);border:1px solid currentColor;cursor:default}
@media (max-width:767.98px){.uk{justify-content:space-between;text-align:left}.uk .uk-vic{display:none}}
@media print{.uk{display:none}}
"""
MIMO = re.compile(r"^/(?:en/|(?:sk/)?(?:strom/karta/|hledat/|doplnit/|404))")   # do vyhledávače nepatří


def spust(*prikaz, cwd):
    r = subprocess.run(prikaz, cwd=cwd, shell=os.name == "nt" and prikaz[0] == "npm")
    if r.returncode:
        sys.exit(f"Nepovedlo se: {' '.join(prikaz)}")


def jazyk(cesta):
    m = re.match(r"/(sk|en)/", cesta)
    return m[1] if m else "cs"


def uprav(stranka, cesta, adresa, existuje):
    """Hotová stránka rodinného webu → stránka veřejné ukázky."""
    j = jazyk(cesta)
    titul = re.search(r"<title>([^<]*)</title>", stranka)
    if not titul or "<header class=\"site-header\"" not in stranka:
        sys.exit(f"{cesta}: stránka má jiný tvar, než skript zná.")
    nazev = f"{titul[1].rpartition(' · ')[0] or titul[1]} · {PRIPONA[j]}"
    hlava = []
    if cesta in UVOD:
        nazev, popis = map(html.escape, UVOD[cesta])
        hlava.append(f'<meta name="description" content="{popis}">')
    hlava.insert(0, f"<title>{nazev}</title>")
    if MIMO.match(cesta):
        hlava.append('<meta name="robots" content="noindex">')
    else:
        hlava.append(f'<link rel="canonical" href="{adresa}{cesta}">')
        cs = cesta[3:] if j == "sk" else cesta
        if existuje(cs) and existuje("/sk" + cs):
            hlava += [f'<link rel="alternate" hreflang="{k}" href="{adresa}{c}">' for k, c in (("cs", cs), ("sk", "/sk" + cs))]
    hlava += ['<meta property="og:type" content="website">', f'<meta property="og:title" content="{nazev}">',
              f'<meta property="og:image" content="{adresa}/ukazka-nahled.jpg">', '<link rel="stylesheet" href="/ukazka.css">']
    stranka = re.sub(r'<meta name="robots"[^>]*>', "", stranka, count=1)
    stranka = stranka.replace(titul[0], "".join(hlava), 1)
    kratce, vic, odkaz = PRUH[j]
    pruh = (f'<aside class="uk" data-pagefind-ignore><p><strong>{kratce}</strong> <span class="uk-vic">{vic}</span></p>'
            f'<a href="{GITHUB}">{odkaz}</a></aside>')
    stranka = stranka.replace('<header class="site-header"', pruh + '<header class="site-header"', 1)
    stranka = re.sub(r'<li>\s*<a href="/odhlasit/"[^>]*>[^<]*</a>\s*</li>', "", stranka)
    stranka = re.sub(r'(<button class="btn dop-send" )type="submit"([^>]*>)[^<]*', rf'\1type="button" disabled\2{NEPOSILA[j]}', stranka)
    return stranka


def otevri(dist, adresa):
    """Upraví celé web/dist. Vrací adresy v sitemap.xml."""
    cesty = {}
    for slozka, _, soubory in os.walk(dist):
        for s in soubory:
            if s.endswith(".html"):
                rel = os.path.relpath(os.path.join(slozka, s), dist).replace(os.sep, "/")
                cesty["/" + (rel[:-10] if rel.endswith("index.html") else rel)] = os.path.join(slozka, s)
    if "/prihlaseni.html" in cesty:
        os.remove(cesty.pop("/prihlaseni.html"))
    for cesta, soubor in cesty.items():
        stranka = open(soubor, encoding="utf-8").read()
        if "<!doctype html" in stranka[:40].lower() and 'http-equiv="refresh"' not in stranka[:1500]:
            with open(soubor, "w", encoding="utf-8", newline="\n") as f:
                f.write(uprav(stranka, cesta, adresa, cesty.__contains__))
        elif not MIMO.match(cesta):
            cesty[cesta] = None   # přesměrování ze starých adres
    mapa = sorted(c for c, s in cesty.items() if s and not MIMO.match(c))

    def zapis(jmeno, text):
        os.makedirs(os.path.dirname(os.path.join(dist, jmeno)), exist_ok=True)
        with open(os.path.join(dist, jmeno), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    zapis("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{adresa}{html.escape(c)}</loc></url>\n" for c in mapa) + "</urlset>\n")
    zapis("robots.txt", "User-agent: *\n" + "".join(f"Disallow: {'' if j == 'cs' else '/' + j}/strom/karta/\n" for j in JAZYKY) + f"\nSitemap: {adresa}/sitemap.xml\n")
    zapis("ukazka.css", STYL.strip() + "\n")
    zapis("doplnit/cekaji.json", "[]\n")
    return mapa


def main(a):
    if len(a) != 2 or not re.fullmatch(r"https://[a-z0-9.-]+", a[1]):
        sys.exit(__doc__.strip())
    projekt, adresa = os.path.abspath(a[0]), a[1]
    if os.path.isdir(projekt) and os.listdir(projekt):
        sys.exit(f"{projekt} není prázdná složka. Ukázka se staví vždy od začátku a jen z vymyšlené rodiny ve skillu.")
    py = [sys.executable, "-I", "-X", "utf8"]
    spust(*py, os.path.join(REPO, "skills", "rodokmen", "tools", "novy_projekt.py"), projekt, "--ukazka", cwd=REPO)
    cesta = os.path.join(projekt, "data", "web.json")
    cfg = json.load(open(cesta, encoding="utf-8-sig"))
    cfg["prihlaseni"] = {"otevreny": True}
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    web = os.path.join(projekt, "web")
    spust("npm", "ci", "--no-audit", "--no-fund", cwd=web)
    spust("npm", "run", "data", cwd=web)   # i jména vyříznutá z rukopisu a klikací slova, samotný export je neudělá
    spust("npm", "run", "build", cwd=web)
    dist = os.path.join(web, "dist")
    mapa = otevri(dist, adresa)
    shutil.copyfile(os.path.join(REPO, "docs", "matrika", "banner.jpg"), os.path.join(dist, "ukazka-nahled.jpg"))
    print(f"\nHotovo: {dist}\nstránek pro vyhledávače: {len(mapa)}, adresa {adresa}")


if __name__ == "__main__":
    main(sys.argv[1:])
