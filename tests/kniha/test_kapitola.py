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
ok("dva texty na stranu o stupeň menším písmem", "b" in texty and mensi == " stredni")
texty, mensi = kapitola.vejde_se(["a" * 1500, "b" * 900], 1550)
ok("co se nevejde, vypadne, první text zůstane", texty == "a" * 1500 and mensi == " stredni")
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
    r = subprocess.run(kn + ["hlavni", "--bez-pdf"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=proj)
    ok("kapitoly všech rodů", r.returncode == 0, r.stderr[-400:])
    h = open(os.path.join(proj, "kniha", "vystup", "hlavni", "kniha.html"), encoding="utf-8").read()
    telo = h[h.rindex('<div style="--rod:', 0, h.index("QQr8QQ")):h.index("<!--k-remesla-->")]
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
    ok("dvojice s životopisem nemá vedle něj ještě věty z údajů", not re.search(r"Když\sse", novak[novak.index("QQo8QQ"):novak.index("QQo16QQ")]))
    # rod bez staré mapy: jméno a příběh na jedné dvojstraně
    shutil.rmtree(os.path.join(proj, "kniha", "podklady", "stara"))
    subprocess.run(kn + ["hlavni", "--bez-pdf"], check=True, capture_output=True, cwd=proj)
    h = open(os.path.join(proj, "kniha", "vystup", "hlavni", "kniha.html"), encoding="utf-8").read()
    ok("bez mapy: jméno s kresbou a hned příběh", h.count("kp-titul kp-bez") == 8 and "kp-mapa\"" not in h[h.index("<body>"):]
       and re.search(r'kp-titul kp-bez">(?:(?!<section).)*</section><section class="kp-text kp-pribeh', h, re.S))
    kniha = type("K", (), dict(parita={"a": 0, "b": 0, "c": 1}))()
    import kniha as kniha_mod  # noqa: E402
    ok("strana navíc jen tam, kde kapitola nevychází na svou stranu", kniha_mod.srovnej(kniha, dict(a=5, b=9, c=15), set()) == {"a", "c"}
       and kniha_mod.srovnej(kniha, dict(a=6, b=10, c=17), {"a", "c"}) == {"a", "c"}, kniha_mod.srovnej(kniha, dict(a=5, b=9, c=15), set()))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} prošlo")
sys.exit(0 if all(vysledky) else 1)
