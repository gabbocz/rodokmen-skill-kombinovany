"""Spustí všechny testy repozitáře jedním příkazem a vypíše řádek OK/FAIL na soubor a souhrn.

Z kořene repozitáře:  python -I -X utf8 tests/run_all.py [část cesty …]
Bez argumentů jde o všechny; argumenty vyberou soubory, jejichž cesta je obsahuje. Kód 1, když některý test selže.
Soubory běží souběžně, nejdelší první; RODOKMEN_TESTY=1 je pustí po jednom.
Přeskočí se jen to, co nejde spustit (bez Dockeru testy webové brány, vypsáno v souhrnu).
"""
import glob, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-I", "-X", "utf8"]
SLUSNE = "skills/rodokmen/tools/slusne.py"
# Skripty se svým argumentem; přes obal slusne.py jdou ty, které samy volají curl (tests/brzda/README.md).
SKRIPTY = {
    "tests/aktualizace/test_aktualizace.py": ["skills/rodokmen"],
    "tests/anno/test_ztraty.py": ["skills/rodokmen/tools"],
    "tests/brzda/test_brzda.py": [SLUSNE, "tests/brzda/test_brzda.py", SLUSNE],
    "tests/brzda/test_hlidac.py": [SLUSNE, "tests/brzda/test_hlidac.py", "skills/rodokmen"],
    "tests/brzda/test_mezipamet.py": [SLUSNE, "tests/brzda/test_mezipamet.py", "skills/rodokmen/tools"],
    "tests/brzda/test_curl.py": [SLUSNE],
    "tests/brzda/test_prohlizec.py": ["skills/rodokmen/tools"],
    "tests/brzda/test_hook_windows.py": ["skills/rodokmen"],
    "tests/folio/test_folio.py": ["skills/rodokmen/tools"],
    "tests/gedcom/test_ged_export.py": [],
    "tests/gedcom/test_ged_vazba.py": [],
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
POTREBUJE_DOCKER = {"tests/web/test_apache.py", "tests/web/test_nginx.py"}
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


def main():
    vyber = sys.argv[1:]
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
            preskoceno.append(f"{f} (chybí Docker)")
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
