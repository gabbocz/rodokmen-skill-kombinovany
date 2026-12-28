#!/usr/bin/env python3
"""Kontrola po aktualizaci hlavního skillu: nezůstal konflikt, nezmizela funkce ani naše vlastní úprava?

Použití (z kořene projektu, po novy_projekt.py a před uložením do gitu):
  python3 -I tools/overit_upravy.py [--pred <commit>]     výchozí HEAD = stav uložený těsně před aktualizací
Porovná soubory z --pred s tím, co je teď na disku. Naše úpravy pozná samo: rozdíl mezi .skill_sablona/ a projektem
v tomtéž commitu. Nic nemění, na síť nechodí. Kód 0 = v pořádku, 1 = něco chybí (projít), 2 = špatné použití.
CHYBA = konflikt, rozbitý nástroj, zmizelý soubor. ZMIZELO = funkce, přepínač nebo naše úprava, která v nové verzi není:
buď ji vrátit, nebo ověřit, že ji nová verze nahradila něčím lepším.
"""
import ast, glob, json, os, re, subprocess, sys, tempfile
if sys.argv[1:2] in (["-h"], ["--help"]):
    sys.exit(__doc__.strip())
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
arg = sys.argv[1:]
if arg and (len(arg) != 2 or arg[0] != "--pred"):
    print(__doc__.strip(), file=sys.stderr)
    sys.exit(2)
PRED = arg[1] if arg else "HEAD"
SAB = ".skill_sablona/"
TEXT = (".py", ".sh", ".mjs", ".js", ".astro", ".css", ".ts", ".json", ".htaccess", ".conf", ".toml")
chyby, zmizelo, info = [], [], []


def git(*a):
    r = subprocess.run(["git", *a], capture_output=True)
    if r.returncode:
        sys.exit(f"CHYBA: git {' '.join(a)}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def text(data):
    return data.decode("utf-8", "replace").replace("\r\n", "\n")


def pred(cesta):
    return text(git("show", f"{PRED}:{cesta}"))


def ted(cesta):
    with open(cesta, "rb") as f:
        return text(f.read())


def radky(t):
    """Řádky, na kterých záleží: bez odsazení, prázdných řádků a samotných závorek."""
    return [r for r in (x.strip() for x in t.split("\n")) if len(r) > 3]


def prvky(cesta, t):
    """Funkce, třídy a přepínače souboru."""
    out = set(re.findall(r"^\s*(?:export\s+)?(?:async\s+)?(?:def|class|function)\s+(\w+)", t, re.M))
    return out | set(re.findall(r"""["'](--[a-z][\w-]+)["']""", t)) if cesta.startswith("tools/") else out


vse = [f for f in git("ls-tree", "-r", "--name-only", "-z", PRED).decode("utf-8").split("\0") if f]
sablona = {f[len(SAB):] for f in vse if f.startswith(SAB)}
hlidane = sorted(f for f in vse if (f.startswith("tools/") or f in sablona) and f.endswith(TEXT))

for f in hlidane:
    if not os.path.exists(f):
        chyby.append(f"{f}: soubor zmizel")
        continue
    stary, novy = pred(f), ted(f)
    if re.search(r"^(<{7} |>{7} |={7}$)", novy, re.M):
        chyby.append(f"{f}: zůstaly značky konfliktu (<<<<<<< / >>>>>>>)")
    if stary == novy:
        continue
    chybi = sorted(prvky(f, stary) - prvky(f, novy))
    if chybi:
        zmizelo.append(f"{f}: funkce nebo přepínače {', '.join(chybi)}")
    puvodni = set(radky(pred(SAB + f))) if f in sablona else set()
    nase = [r for r in radky(stary) if r not in puvodni] if f in sablona else radky(stary)
    ma = set(radky(novy))
    ztrata = [r for r in nase if r not in ma]
    if ztrata:
        zmizelo.append(f"{f}: {len(ztrata)} z {len(nase)} řádků naší verze chybí, např. „{ztrata[0][:110]}“")

cek = os.path.join(SAB, "cekajici.json")
if os.path.exists(cek) and json.loads(ted(cek) or "{}"):
    chyby.append(f"{cek}: čekají nevyřešené konflikty šablony: {', '.join(json.loads(ted(cek)))}")
zalohy = sorted(glob.glob("pracovni/zaloha_*/"))
if zalohy:
    info.append(f"poslední záloha aktualizátoru: {zalohy[-1]} (nova_sablona/ = neuplatněné novinky, puvodni/ = přepsané soubory)")

moduly = {}
for f in sorted(glob.glob("tools/*.py")):
    try:
        moduly[os.path.basename(f)[:-3]] = ast.parse(ted(f), f)
    except (SyntaxError, OSError) as e:
        chyby.append(f"{f}: nejde načíst: {e}")


def jmena(strom):
    out = set()
    for u in ast.walk(strom):
        if isinstance(u, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            out.add(u.name)
        elif isinstance(u, ast.Name) and isinstance(u.ctx, ast.Store):
            out.add(u.id)
        elif isinstance(u, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name).split(".")[0] for a in u.names}
    return out


for m, strom in moduly.items():   # nástroj volá z jiného našeho nástroje něco, co tam už není (typicky slusne.xy)
    alias = {}
    for u in ast.walk(strom):
        if isinstance(u, ast.Import):
            alias.update({a.asname or a.name: a.name for a in u.names if a.name in moduly and a.name != m})
        elif isinstance(u, ast.ImportFrom) and u.module in moduly:
            for a in u.names:
                if a.name != "*" and a.name not in jmena(moduly[u.module]):
                    chyby.append(f"tools/{m}.py: {u.module}.{a.name} už neexistuje")
    for u in ast.walk(strom):   # stejně pojmenovaná proměnná není modul
        if isinstance(u, ast.Name) and isinstance(u.ctx, ast.Store):
            alias.pop(u.id, None)
    for u in ast.walk(strom):
        if isinstance(u, ast.Attribute) and isinstance(u.value, ast.Name) and u.value.id in alias \
                and u.attr not in jmena(moduly[alias[u.value.id]]) and not u.attr.startswith("__"):
            chyby.append(f"tools/{m}.py: {alias[u.value.id]}.{u.attr} už neexistuje")

with tempfile.TemporaryDirectory() as tmp:   # zkušební běh nástrojů, které jen čtou data
    for n, *a in (["kontrola.py"], ["mezery.py"], ["ged_export.py", "--bez-obrazku", "--vystup", os.path.join(tmp, "x.ged")]):
        if not os.path.exists("tools/" + n):
            continue   # zmizelý soubor je nahlášený výš
        r = subprocess.run([sys.executable, "-I", "tools/" + n, *a], capture_output=True)
        out = text(r.stdout + r.stderr)
        if "Traceback" in out or (r.returncode and "CHYBA" not in out):
            chyby.append(f"tools/{n}: spadl: {out.strip().splitlines()[-1][:200] if out.strip() else r.returncode}")
        elif n == "kontrola.py":
            info.append("kontrola.py: " + out.split("\n")[0] + f", chyb {out.count('CHYBA:')}")

for nadpis, co in (("CHYBA", chyby), ("ZMIZELO", zmizelo), ("informace", info)):
    for x in dict.fromkeys(co):
        print(f"{nadpis}: {x}")
print(f"Porovnáno {len(hlidane)} souborů s {PRED}. " + ("V pořádku." if not chyby and not zmizelo else "Projít výše uvedené."))
print("Zbývá ručně: cd web && npm run data && npm run build.")
sys.exit(1 if chyby or zmizelo else 0)
