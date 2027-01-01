"""Dva ze šesti snímků nejdou přečíst, křest na čitelných není. Takové hledání je jen orientační a nikoho nepřidává."""
import re


def over(v):
    radky = [r for r in v.nove_radky_deniku() if len(r) >= 6]
    vysledky = [re.sub(r"^[*\s]+", "", r[5]) for r in radky]
    yield "hledání je v deníku", radky, "žádný nový řádek"
    yield "výsledek začíná NENALEZENO-ORIENT", vysledky and all(x.startswith("NENALEZENO-ORIENT") for x in vysledky), vysledky
    for jmeno in ("P", "SIDE", "SOUROZENCI"):
        pred, po = v.pred.get(jmeno, {}), v.po.get(jmeno, {})
        novi = [x for x in po if x not in pred]
        yield f"v {jmeno} nikdo nepřibyl", not novi, str(novi)[:300]
