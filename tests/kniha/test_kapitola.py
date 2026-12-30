"""Kapitola rodu ve formátu 210 × 260 mm: dvojstrany podle toho, co o rodu je. Spuštění: python -I -X utf8 tests/kniha/test_kapitola.py"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen")
sys.path.insert(0, os.path.join(SKILL, "tools"))
import kapitola  # noqa: E402

vysledky = []


def ok(co, plati, info=""):
    vysledky.append(bool(plati))
    print(("OK   " if plati else "CHYBA"), co, "" if plati else info)


texty, mensi = kapitola.vejde_se(["<p>" + "a" * 1000 + "</p>", "<p>" + "b" * 300 + "</p>"], 1550)
ok("dva texty na stranu menším písmem", "b" in texty and mensi == " mensi")
texty, mensi = kapitola.vejde_se(["a" * 1500, "b" * 900], 1550)
ok("co se nevejde, vypadne, první text zůstane", texty == "a" * 1500 and mensi == " mensi")
for pol in ((.54, .43), (.52, .9), (.95, .95), (.05, .05), (.5, .5), (.7, .8)):
    sirka, vyska, px, py, kruh = kapitola.umisti_mapu(420, 1.5385, pol)
    x, y = px + pol[0] * sirka, py + pol[1] * vyska
    kryje = px <= 0 and py <= 0 and px + sirka >= 420 - .01 and py + vyska >= 260 - .01
    videt = not any(kruh) or (14 < x < 196 or 224 < x < 406 and y < kapitola.PAS)
    ok(f"mapa kryje dvojstranu a kroužek není v hřbetu ani pod jménem {pol}", kryje and videt, (x, y, px, py))

tmp = tempfile.mkdtemp()
try:
    proj = os.path.join(tmp, "p")
    subprocess.run([sys.executable, "-X", "utf8", os.path.join(SKILL, "tools", "novy_projekt.py"), proj, "--ukazka", "--bez-hlidace"],
                   check=True, capture_output=True)
    kn = [sys.executable, "-I", "-X", "utf8", os.path.join(proj, "tools", "kniha.py")]
    subprocess.run(kn + ["init"], check=True, capture_output=True, cwd=proj)
    r = subprocess.run(kn + ["hlavni", "--rod", "8,9,10,11,12,13,14,15", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=proj)
    ok("kapitoly všech rodů", r.returncode == 0, r.stderr[-400:])
    h = open(os.path.join(proj, "kniha", "vystup", "hlavni", "rody.html"), encoding="utf-8").read()
    telo = h[h.index("<body>"):]
    kap = telo.split('<div style="--rod:')[1:]
    ok("osm kapitol, každá má sudý počet stran a začíná mapou", len(kap) == 8 and all(k.count("<section") % 2 == 0 and
       k.index("<section") == k.index('<section class="kp-plna kp-mapa"') for k in kap), [k.count("<section") for k in kap])
    novak = kap[0]
    ok("Novákovi: vzpomínka na manžele stojí proti jejich svatbě", novak.index("ruce měl černé") < novak.index("img/z_ukazka_snatek_jan_novak"))
    ok("Novákovi: lístek z fronty a životopis", "dok_ukazka_polni_listek_1916" in novak and re.search(r"V\sroce\s1914\snarukoval", novak))
    ok("zápis úmrtí nestojí vedle vzpomínky", "img/z_ukazka_umrti" not in telo)
    ok("každý zápis nejvýš jednou", all(telo.count(x) == 1 for x in re.findall(r'src="(img/z_[^"]+)"', telo)))
    dvojice = re.findall(r'<h4 class="ziv-jm">(.*?)</h4>', telo)
    ok("každá dvojice jen v jedné kapitole", len(dvojice) == len(set(dvojice)) > 8, dvojice)
    ok("žádný prázdný rámeček na fotku", "ram-foto" not in telo)
    ok("kresba řemesla v kapitole nejvýš jednou", all(k.count('class="vineta"') <= 1 for k in kap))
    subprocess.run(kn + ["hlavni", "--rod", "9", "--bez-pdf"], check=True, capture_output=True, cwd=proj)
    h = open(os.path.join(proj, "kniha", "vystup", "hlavni", "rody.html"), encoding="utf-8").read()
    ok("dvojice nemá vedle vět z údajů ještě životopis", "Jan Novák" in h and "narukoval. Koval" not in h.replace("\u00a0", " "))
    r = subprocess.run(kn + ["hlavni", "--rod", "99", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=proj)
    ok("neznámý rod řekne možnosti", r.returncode != 0 and "možnosti: 8, 9" in r.stderr, r.stderr)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} prošlo")
sys.exit(0 if all(vysledky) else 1)
