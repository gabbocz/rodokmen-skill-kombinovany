#!/usr/bin/env python3
"""Encyklopedie dějin města Brna (encyklopedie.brna.cz): lidé s bydlišti, povoláním a hrobem, ulice, domy, spolky a školy.

Použití (z kořene projektu):
  brno.py hledej "<text>"     -> typ | název | úryvek | odkaz (nejvýš asi 30 hesel; mnoho slov naráz nenajde nic, uber)
  brno.py heslo <odkaz>       -> text hesla
Jsou v ní lidé, kteří se do dějin města něčím zapsali, ne všichni obyvatelé. Heslo je literatura, ne doklad: adresa a hrob
vedou k matrice. Cituj: Encyklopedie dějin města Brna, název hesla, odkaz.
"""
import html, json, re, sys, urllib.parse, urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

WEB = "https://encyklopedie.brna.cz/home-mmb/"
ZMENA = f"Web odpověděl jinak, než nástroj zná. Hledej v prohlížeči: {WEB}"


def get(dotaz):
    with urllib.request.urlopen(urllib.request.Request(f"{WEB}?{dotaz}", headers={"User-Agent": slusne.UA}), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def text(s):
    s = re.sub(r"\(\(([^|)]*)\|?[^)]*\)\)|\[\[([^\]]*)\]\]", lambda m: m[1] or m[2] or "", s)   # značky odkazů ((Heslo|text))
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ")).strip()


def hledej(co):
    try:
        h = json.loads(get(urllib.parse.urlencode({"q": co, "json": "search-v2"})))["html"]["search-results"]
    except (ValueError, KeyError, TypeError):
        sys.exit(ZMENA)
    hesla = re.findall(r'<a href="\?acc=profil-([a-z-]+)&(?:amp;)?load=(\d+)[^"]*" title="[^"]*">(.*?)</a>\s*<p>(.*?)</p>', h, re.S)
    for typ, cislo, nazev, popis in hesla:
        print(f"{typ} | {text(nazev)} | {text(popis)[:200]} | {WEB}?acc=profil-{typ}&load={cislo}")
    celkem = re.search(r"nalezeno (\d+)", h)
    if not celkem:
        sys.exit(ZMENA)
    if int(celkem[1]) > len(hesla):
        print(f"… celkem {celkem[1]}, přidej slovo (ulice, povolání, křestní jméno)" if hesla else ZMENA)
    elif not hesla:
        print("Nic. Zkus méně slov nebo jiný tvar jména.")
    return 0 if hesla else 1


def heslo(odkaz):
    m = re.fullmatch(re.escape(WEB) + r"\?(acc=profil-[a-z-]+&load=\d+)", odkaz)
    if not m:
        sys.exit("Čekám odkaz z výpisu „hledej“.")
    strana = get(m[1])
    nazev = re.search(r"<title>(.*?)</title>", strana, re.S)
    telo = text(re.sub(r"<script.*?</script>|<style.*?</style>", " ", strana, flags=re.S))
    telo = telo.rsplit(" Vyhledat ", 1)[-1]   # vlastní heslo začíná za formulářem hledání
    konce = [i for k in (" Facebook", " Přidat komentář", " Další projekty") if (i := telo.find(k, 200)) > 0]
    print(f"{text(nazev[1]) if nazev else ''}\n{telo[:min([*konce, 6000])]}\n{odkaz}")
    return 0


def main(a):
    if len(a) == 2 and a[0] == "hledej" and a[1].strip():
        return hledej(a[1].strip())
    if len(a) == 2 and a[0] == "heslo":
        return heslo(a[1])
    sys.exit(__doc__.strip())


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except OSError as e:
        sys.exit(f"encyklopedie.brna.cz neodpovídá ({e}). Zkus to později.")
