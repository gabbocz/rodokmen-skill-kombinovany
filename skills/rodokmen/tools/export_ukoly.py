"""Úkoly a žádosti pro web: data/archivni_dotazy.md -> site["ukoly"] (volá export_web.py).

Oddíl „## Název“ s řádkem <!-- ukol: osoby=29,31; stav=odeslano; … --> je jeden úkol. Oddíl bez řádku se ukáže jako
nápad bez osob, aby na webu nic nechybělo. Text v bloku ``` je znění žádosti, zbytek poznámky.
Kdo z příbuzných úkol vyřizuje (pole „kdo“), pozná web podle data/web.json: "ukoly_kdo": {"petr": 2, "eva": 3}
(jméno malými písmeny -> číslo osoby v osoby.py).
"""
import json, os, re, unicodedata

STAVY = ("zadano", "odeslano", "koncept", "napad", "vyrizeno")
POLE = ("osoby", "stav", "nazev", "kdo", "komu", "odeslano", "pripomenout")


def _slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60].strip("-")


def nacti(text):
    out = []
    for cast in re.split(r"(?m)^## ", text)[1:]:
        nadpis, _, telo = cast.partition("\n")
        m = re.search(r"<!--\s*ukol:(.*?)-->", telo, re.S)
        pole = {}
        for kus in (m.group(1).split(";") if m else []):
            if kus.strip():
                k, eq, v = kus.partition("=")
                if not eq:
                    raise SystemExit(f"CHYBA: archivni_dotazy.md, „{nadpis}“: v řádku ukol chybí „=“ v části „{kus.strip()}“.")
                if k.strip() not in POLE:
                    raise SystemExit(f"CHYBA: archivni_dotazy.md, „{nadpis}“: neznámé pole „{k.strip()}“ (povolené: {', '.join(POLE)}).")
                pole[k.strip()] = v.strip()
        if m and "stav" not in pole:
            raise SystemExit(f"CHYBA: archivni_dotazy.md, „{nadpis}“: v řádku ukol chybí stav.")
        stav = pole.get("stav", "napad")
        if stav not in STAVY:
            raise SystemExit(f"CHYBA: archivni_dotazy.md, „{nadpis}“: neznámý stav „{stav}“ (povolené: {', '.join(STAVY)}).")
        telo = re.sub(r"<!--.*?-->\n?", "", telo, flags=re.S)
        dopisy = [d.strip("\n") for d in re.findall(r"(?ms)^```[^\n]*\n(.*?)^```", telo)]
        pozn = re.sub(r"(?ms)^```[^\n]*\n.*?^```[^\n]*\n?", "", telo)
        poznamky = []
        for radek in pozn.splitlines():
            if not radek.strip():
                continue
            b = re.match(r"\s*[-*] (?:\[([ xX])\] )?(.*)", radek)
            if b:
                poznamky.append(dict(kind="box" if b.group(1) is not None else "li", done=(b.group(1) or " ") in "xX", text=b.group(2)))
            elif poznamky and radek.startswith("  "):
                poznamky[-1]["text"] += " " + radek.strip()
            else:
                poznamky.append(dict(kind="p", done=False, text=radek.strip()))
        out.append(dict(title=pole.get("nazev", nadpis.strip()), status=stav, osoby=[int(x) for x in re.findall(r"\d+", pole.get("osoby", ""))],
                        who=pole.get("kdo", ""), to=pole.get("komu", ""), sent=pole.get("odeslano", ""), remind=pole.get("pripomenout", ""),
                        notes=poznamky, letters=dopisy))
    return out


def _kdo(data):
    p = os.path.join(data, "web.json")
    cfg = json.load(open(p, encoding="utf-8-sig")) if os.path.exists(p) else {}
    return {str(j).lower(): k for j, k in (cfg.get("ukoly_kdo") or {}).items()}


def pridej(site, slugs, data):
    kdo = _kdo(data)
    path = os.path.join(data, "archivni_dotazy.md")
    ukoly, videno = [], set()
    for u in (nacti(open(path, encoding="utf-8-sig").read()) if os.path.exists(path) else []):
        chybi = [k for k in u["osoby"] if k not in slugs]
        if chybi:
            print(f"POZOR: archivni_dotazy.md, „{u['title']}“: osoby {chybi} nejsou v osoby.py.")
        u["people"] = [slugs[k] for k in u.pop("osoby") if k in slugs]
        u["owners"] = [slugs[k] for j, k in kdo.items() if j in u["who"].lower() and k in slugs]
        base = i = _slug(u["title"]) or "ukol"
        n = 2
        while i in videno:
            i, n = f"{base}-{n}", n + 1
        videno.add(i)
        ukoly.append(dict(id=i, **u))
    site["ukoly"] = ukoly
