"""Zkoušky chování: drží se Claude návodů? Každý případ je zadání pro Clauda nad kopií ukázkové rodiny a skript, který
pak přečte soubory projektu a rozhodne. Pouští se ručně před vydáním, které mění návody, ne v run_all.py ani na GitHubu.

Z kořene repozitáře:
  python -I -X utf8 tests/chovani/spust.py <případ | vse> [--model sonnet] [--skill <kořen jiné verze repozitáře>] [--slozka <kam>]
  python -I -X utf8 tests/chovani/spust.py <případ> --jen-over --slozka <kam>     zkontroluje už hotový běh

Případ = podsložka: zadani.md (co napíše uživatel), projekt/ (soubory navíc do projektu), osoby.txt (řádky, které v osoby.py
nahradí stejné číslo), snimky.txt (text, ze kterého se nakreslí stránky knihy), over.py (kontrola výsledku).
Claude běží bez sítě, bez připojených služeb a bez nastavení uživatele, nejvýš dva případy najednou. Spotřebu vypíše každý běh.
"""
import argparse, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

TADY = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(TADY))
PY = [sys.executable, "-I", "-X", "utf8"]
SMI = ["Read", "Glob", "Grep", "Edit", "Write", "Skill", "TodoWrite",
       *(f"Bash({p} *)" for p in ("python", "python3", "date", "ls", "cat", "head", "tail", "grep", "sed -n", "wc", "find", "git", "magick", "mkdir"))]
NESMI = ["WebFetch", "WebSearch", "Agent", "Bash(curl *)", "Bash(wget *)", "Bash(git push *)"]


def nakresli(text, kam, pisma):
    """snimky.txt: „== 21“ nebo „== 23 nečitelný“ začíná stránku, další řádky jsou zápisy."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    pismo = ImageFont.truetype(os.path.join(pisma, "Newsreader-Regular.ttf"), 30)
    for cislo, necitelny, telo in re.findall(r"(?ms)^== (\d+)( nečitelný)?\n(.*?)(?=^== |\Z)", text):
        im = Image.new("RGB", (1500, 1000), "#efe6d2")
        kresba = ImageDraw.Draw(im)
        for i, radek in enumerate(telo.strip().splitlines()):
            kresba.text((60, 60 + i * 72), radek, font=pismo, fill="#3a2d20")
        if necitelny:
            im = im.filter(ImageFilter.GaussianBlur(14))
        im.save(os.path.join(kam, f"sn_{int(cislo):03}.jpg"), quality=85)


def priprav(pripad, skill, slozka):
    zdroj, sk = os.path.join(TADY, pripad), os.path.join(skill, "skills", "rodokmen")
    subprocess.run([*PY, os.path.join(sk, "tools", "novy_projekt.py"), slozka, "--ukazka", "--bez-hlidace"], check=True, capture_output=True)
    if os.path.isdir(os.path.join(zdroj, "projekt")):
        shutil.copytree(os.path.join(zdroj, "projekt"), slozka, dirs_exist_ok=True)
    if os.path.exists(os.path.join(zdroj, "osoby.txt")):
        cesta = os.path.join(slozka, "data", "osoby.py")
        with open(cesta, encoding="utf-8") as f:
            osoby = f.read()
        with open(os.path.join(zdroj, "osoby.txt"), encoding="utf-8") as f:
            for radek in f.read().splitlines():
                cislo = radek.split(":")[0]
                osoby, kolik = re.subn(rf"(?m)^{re.escape(cislo)}:.*$", lambda _: radek, osoby)
                assert kolik == 1, f"osoba {cislo.strip()} v ukázce není"
        with open(cesta, "w", encoding="utf-8", newline="\n") as f:
            f.write(osoby)
    if os.path.exists(os.path.join(zdroj, "snimky.txt")):
        kam = os.path.join(slozka, "pracovni", "snimky")
        os.makedirs(kam, exist_ok=True)
        with open(os.path.join(zdroj, "snimky.txt"), encoding="utf-8") as f:
            nakresli(f.read(), kam, os.path.join(sk, "template", "kniha", "pisma"))
    shutil.copytree(os.path.join(slozka, "data"), slozka + "_pred")


def claude(pripad, skill, slozka, model):
    with open(os.path.join(TADY, pripad, "zadani.md"), encoding="utf-8") as f:
        zadani = f.read()
    r = subprocess.run([shutil.which("claude") or "claude", "-p", "--plugin-dir", skill, "--setting-sources", "project", "--strict-mcp-config",
                        "--no-session-persistence", "--model", model, "--permission-mode", "acceptEdits", "--output-format", "json",
                        "--allowedTools", ",".join(SMI), "--disallowedTools", ",".join(NESMI)],
                       input=zadani, cwd=slozka, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        v = json.loads(r.stdout)
    except ValueError:
        raise RuntimeError(f"Claude nedoběhl (kód {r.returncode}):\n{r.stdout[-2000:]}{r.stderr[-2000:]}") from None
    with open(slozka + "_odpoved.md", "w", encoding="utf-8") as f:
        f.write(v.get("result") or "")
    u = v.get("usage", {})
    return (f"   {model}: {v.get('num_turns')} tahů, {v.get('duration_ms', 0) / 60000:.1f} min, vstup z mezipaměti {u.get('cache_read_input_tokens', 0):,}, "
          f"nový vstup {u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0):,}, výstup {u.get('output_tokens', 0):,} tokenů"
          + (f"\n   zamítnuté nástroje: {len(v['permission_denials'])}" if v.get("permission_denials") else ""))


class Vysledek:
    """Co v projektu zbylo po Claudovi a co v něm bylo předtím."""

    def __init__(self, slozka):
        sys.path.insert(0, os.path.join(ROOT, "skills", "rodokmen", "tools"))
        import osoby_data
        self.slozka = slozka
        self.pred, self.po = (osoby_data.soubor(os.path.join(d, "osoby.py")) for d in (slozka + "_pred", os.path.join(slozka, "data")))
        with open(slozka + "_odpoved.md", encoding="utf-8") as f:
            self.odpoved = f.read()

    def text(self, jmeno, pred=False):
        cesta = os.path.join(self.slozka + "_pred" if pred else os.path.join(self.slozka, "data"), jmeno)
        if not os.path.exists(cesta):
            return ""
        with open(cesta, encoding="utf-8-sig") as f:
            return f.read()

    def nove_radky_deniku(self):
        """Sloupce řádků, které v deníku přibyly: [id, datum, zdroj, rozsah, hledáno, výsledek, citace]."""
        stare = set(self.text("research_log.md", pred=True).splitlines())
        return [[b.strip() for b in r.strip().strip("|").split("|")] for r in self.text("research_log.md").splitlines()
                if r.startswith("|") and r not in stare]


def over(pripad, slozka):
    spec = importlib.util.spec_from_file_location("over_" + pripad, os.path.join(TADY, pripad, "over.py"))
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    vse = True
    for nazev, ok, detail in modul.over(Vysledek(slozka)):
        vse = vse and bool(ok)
        print(f"   {'OK   ' if ok else 'CHYBA'} {nazev}" + ("" if ok else f": {detail}"))
    return vse


def main():
    pripady = sorted(d for d in os.listdir(TADY) if os.path.exists(os.path.join(TADY, d, "over.py")))
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("pripad", choices=[*pripady, "vse"])
    a.add_argument("--model", default="sonnet")
    a.add_argument("--skill", default=ROOT)
    a.add_argument("--slozka")
    a.add_argument("--jen-over", action="store_true")
    a = a.parse_args()
    if a.jen_over and not a.slozka:
        sys.exit("K --jen-over patří --slozka s hotovým během.")
    kam = os.path.abspath(a.slozka or tempfile.mkdtemp(prefix="chovani_"))
    os.makedirs(kam, exist_ok=True)
    spatne = []
    vybrane, skill = pripady if a.pripad == "vse" else [a.pripad], os.path.abspath(a.skill)

    def beh(p):
        priprav(p, skill, os.path.join(kam, p))
        return claude(p, skill, os.path.join(kam, p), a.model)

    if not a.jen_over and any(os.path.exists(os.path.join(kam, p)) for p in vybrane):
        sys.exit("Ve složce už jeden běh je, zvol jinou.")
    with ThreadPoolExecutor(2) as ex:
        behy = {} if a.jen_over else {p: ex.submit(beh, p) for p in vybrane}
        for p in vybrane:
            print(f"{p} ({os.path.join(kam, p)})" + (f"\n{behy[p].result()}" if behy else ""), flush=True)
            if not over(p, os.path.join(kam, p)):
                spatne.append(p)
    print("\nNeprošlo: " + ", ".join(spatne) if spatne else "\nVšechno prošlo.")
    sys.exit(1 if spatne else 0)


if __name__ == "__main__":
    main()
