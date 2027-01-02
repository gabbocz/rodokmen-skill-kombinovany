"""Spustí všechny testy repozitáře jedním příkazem a vypíše řádek OK/FAIL na soubor a souhrn.

Z kořene repozitáře:  python -I -X utf8 tests/run_all.py [část cesty …]
Bez argumentů jde o všechny; argumenty vyberou soubory, jejichž cesta je obsahuje. Kód 1, když některý test selže.
`--zmeny <commit>` pustí jen testy, kterých se týkají změny od toho commitu (tak je pouští GitHub po každém pushi).
Soubory běží souběžně, nejdelší první; RODOKMEN_TESTY=1 je pustí po jednom.
Přeskočí se jen to, co nejde spustit (bez Dockeru zkouška brány na skutečném serveru, bez ImageMagick 7 rámečky), vypsáno v souhrnu.
"""
import glob, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-I", "-X", "utf8"]
SLUSNE = "skills/rodokmen/tools/slusne.py"
WEB = "skills/rodokmen/template/web/"
# Skripty se svým argumentem; přes obal slusne.py jdou ty, které samy volají curl (tests/brzda/README.md).
SKRIPTY = {
    "tests/aktualizace/test_aktualizace.py": ["skills/rodokmen"],
    "tests/anno/test_ztraty.py": ["skills/rodokmen/tools"],
    "tests/brzda/test_brzda.py": [SLUSNE, "tests/brzda/test_brzda.py", SLUSNE],
    "tests/brzda/test_hlidac.py": [SLUSNE, "tests/brzda/test_hlidac.py", "skills/rodokmen"],
    "tests/brzda/test_mezipamet.py": [SLUSNE, "tests/brzda/test_mezipamet.py", "skills/rodokmen/tools"],
    "tests/brzda/test_curl.py": [SLUSNE],
    "tests/brzda/test_odmitani.py": ["skills/rodokmen/tools"],
    "tests/brzda/test_prohlizec.py": ["skills/rodokmen/tools"],
    "tests/brzda/test_hook_windows.py": ["skills/rodokmen"],
    "tests/folio/test_folio.py": ["skills/rodokmen/tools"],
    "tests/gedcom/test_ged_export.py": [],
    "tests/gedcom/test_ged_vazba.py": [],
    "tests/kniha/test_kapitola.py": [],
    "tests/kniha/test_kniha.py": [],
    "tests/ahmp_odkaz/test_ahmp_odkaz.py": [],
    "tests/aron/test_aron_link.py": [],
    "tests/drobne/test_drobne.py": [],
    "tests/ebadatelna/test_ebadatelna.py": [],
    "tests/ged_import/test_ged_import.py": [],
    "tests/kontrola/test_cisla.py": ["skills/rodokmen/tools/kontrola.py"],
    "tests/kontrola/test_denik.py": [],
    "tests/kontrola/test_pohlavi.py": ["skills/rodokmen/tools/kontrola.py"],
    "tests/kontrola/test_retez.py": ["skills/rodokmen/tools/kontrola.py"],
    "tests/kramerius/test_kramerius.py": [],
    "tests/mapa/test_mapa.py": [],
    "tests/mapa/test_sloupce.py": ["skills/rodokmen/tools"],
    "tests/mista/test_mista.py": [],
    "tests/portafontium/test_amtsbuch.py": ["skills/rodokmen/tools"],
    "tests/portafontium/test_obec.py": ["skills/rodokmen/tools"],
    "tests/roky/test_roky.py": [],
    "tests/sdileni/test_sdileni.py": [],
    "tests/verze/test_verze.py": ["skills/rodokmen"],
    "tests/vyrez/test_kontrast.py": ["skills/rodokmen/tools"],
    "tests/hroby_sk/test_hroby_sk.py": [],
    "tests/narp/test_narp.py": [],
    "tests/nazvy/test_nazvy.py": [],
    "tests/ukoly/test_ukoly.py": [],
    "tests/valecne_hroby/test_valecne_hroby.py": [],
    "tests/zesil_snimek/test_zesil_snimek.py": [],
    "tests/web/test_apache.py": ["skills/rodokmen"],
    "tests/web/test_nginx.py": ["skills/rodokmen"],
    "tests/web/test_overit.py": ["skills/rodokmen"],
    "tests/web/test_ramecky.py": [],
}
POTREBUJE_DOCKER = {"tests/web/test_apache.py", "tests/web/test_nginx.py"}   # bez něj proběhnou jen kontroly souborů
POTREBUJE_MAGICK = {"tests/web/test_ramecky.py"}
DLOUHE = ["tests/brzda/test_brzda.py", "tests/brzda/test_jine_nastroje.py", "tests/gedcom/test_ged_export.py", "tests/nastroje/test_obnova.py",
          "tests/kniha/test_kniha.py", "tests/brzda/test_hlidac.py", "tests/brzda/test_curl.py"]   # pustit první
# Vše mimo tabulku jsou pytest soubory.


def spust(f):
    if f in SKRIPTY:
        args = SKRIPTY[f]
        cmd = PY + ([f] + args if len(args) < 2 or args[0] != SLUSNE else args)
    else:
        cmd = PY + ["-m", "pytest", "-q", "-p", "no:cacheprovider", f]
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return f, r, time.time() - t


def tyka_se(zmena, test, text):
    """Týká se změna souboru `zmena` testu? `text` je obsah testu i s argumenty z tabulky SKRIPTY."""
    jmeno, pripona = os.path.splitext(os.path.basename(zmena))
    if zmena.startswith("tests/"):   # test sám, nebo pomocný soubor vedle něj
        return zmena == test or (not jmeno.startswith("test_") and os.path.dirname(zmena) == os.path.dirname(test)
                                 and zmena.count("/") > 1)
    if zmena in ("CLAUDE.md", ".gitignore"):   # testy zkouší stejně pojmenované soubory šablony, ne tyhle
        return False
    if zmena.startswith("skills/rodokmen/template/ukazka/") and "--ukazka" in text:
        return True
    if re.search(rf"(?<![\w.-]){re.escape(jmeno + pripona)}(?!\w)", text):
        return True
    return pripona == ".py" and bool(re.search(rf"^\s*(?:import|from)\s[^\n]*\b{jmeno}\b|[\"']{jmeno}[\"']", text, re.M))


def podle_zmen(commit, testy):
    """(testy v Pythonu, testy webu), kterých se týkají soubory změněné od commitu."""
    zmeny = subprocess.run(["git", "-c", "core.quotepath=off", "diff", "--name-only", commit, "HEAD"], cwd=ROOT, check=True,
                           capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    texty = {f: open(os.path.join(ROOT, f), encoding="utf-8").read() + "\n" + "\n".join(SKRIPTY.get(f, [])) for f in testy}
    web = set()
    for z in zmeny:
        if z.startswith(WEB + "brana/"):
            web.add("brana/worker.test.mjs")
        elif z.startswith(WEB) and z.endswith(".ts"):
            t = z if z.endswith(".test.ts") else z[:-3] + ".test.ts"
            if os.path.exists(os.path.join(ROOT, t)):
                web.add(t[len(WEB):])
    vybrane = [f for f in testy if any(tyka_se(z, f, texty[f]) for z in zmeny)]
    print(f"změněných souborů: {len(zmeny)}, testů k nim: {len(vybrane)} z {len(testy)}, testů webu: {len(web)}")
    return vybrane, sorted(web)


def testy_webu(web):
    """Testy webu čtou i data a sestavené stránky, které v šabloně nejsou: pusť je v dočasném ukázkovém projektu."""
    with tempfile.TemporaryDirectory(prefix="testy_webu_") as tmp:
        projekt = os.path.join(tmp, "ukazka")
        slozka, npm = os.path.join(projekt, "web"), shutil.which("npm") or "npm"
        kroky = [(PY + [os.path.join(ROOT, "skills", "rodokmen", "tools", "novy_projekt.py"), projekt, "--ukazka"], ROOT)]
        if any(not f.startswith("brana/") for f in web):   # bráně stačí Node
            kroky += [([npm, "ci", "--prefer-offline", "--no-audit", "--no-fund"], slozka), ([npm, "run", "data"], slozka), ([npm, "run", "build"], slozka)]
        for prikaz, kde in kroky + [(["node", "--test", *web], slozka)]:
            r = subprocess.run(prikaz, cwd=kde, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode:
                return r
        return r


def main():
    vyber, web = sys.argv[1:], []
    if vyber[:1] == ["--zmeny"]:
        vsechny = sorted({os.path.relpath(f, ROOT).replace(os.sep, "/") for f in glob.glob(os.path.join(ROOT, "tests", "*", "test_*.py"))})
        vyber, web = podle_zmen(vyber[1], vsechny)
        if not vyber and not web:
            print("Změny se žádného testu netýkají.")
            return
        mam = lambda f: f in vyber
    else:
        mam = lambda f: not vyber or any(v in f for v in vyber)
    pytest = sorted(os.path.relpath(f, ROOT).replace(os.sep, "/")
                    for f in glob.glob(os.path.join(ROOT, "tests", "*", "test_*.py")))
    pytest = [f for f in pytest if f not in SKRIPTY and mam(f)]
    nezname = [f for f in SKRIPTY if not os.path.exists(os.path.join(ROOT, f))]
    vysledky, preskoceno = [], []
    os.environ["RODOKMEN_PAMET"] = "ne"   # testy nesmí psát do paměti uživatele (~/.rodokmen_pamet)
    docker = shutil.which("docker") is not None
    fronta = []
    for f in sorted(SKRIPTY) + pytest:
        if not mam(f):
            continue
        if f in POTREBUJE_DOCKER and not docker:
            preskoceno.append(f"{f} (jen část, chybí Docker)")
        if f in POTREBUJE_MAGICK and not shutil.which("magick"):
            preskoceno.append(f"{f} (chybí ImageMagick 7)")
        elif f not in nezname:
            fronta.append(f)
    fronta.sort(key=lambda f: DLOUHE.index(f) if f in DLOUHE else len(DLOUHE))
    soubezne = int(os.environ.get("RODOKMEN_TESTY") or min(8, max(1, (os.cpu_count() or 2) // 2)))
    with ThreadPoolExecutor(soubezne) as ex:
        for h in as_completed([ex.submit(spust, f) for f in fronta]):
            f, r, trvalo = h.result()
            ok = r.returncode == 0
            vysledky.append((f, ok))
            print(f"{'OK  ' if ok else 'FAIL'} {f} ({trvalo:.0f} s)", flush=True)
            if not ok:
                print("\n".join("     " + l for l in (r.stdout + r.stderr).strip().splitlines()[-15:]), flush=True)
    if web:
        r = testy_webu(web)
        vysledky.append(("testy webu", r.returncode == 0))
        print(f"{'OK  ' if r.returncode == 0 else 'FAIL'} testy webu: {', '.join(web)}")
        if r.returncode:
            print("\n".join("     " + l for l in (r.stdout + r.stderr).strip().splitlines()[-40:]))
    for f in nezname:
        vysledky.append((f, False))
        print(f"FAIL {f} (soubor neexistuje)")
    selhalo = [f for f, ok in vysledky if not ok]
    print(f"\n== {len(vysledky) - len(selhalo)} z {len(vysledky)} souborů v pořádku"
          + (f", selhalo: {', '.join(selhalo)}" if selhalo else "")
          + (f", přeskočeno: {', '.join(preskoceno)}" if preskoceno else ""))
    sys.exit(1 if selhalo else 0)


if __name__ == "__main__":
    main()
