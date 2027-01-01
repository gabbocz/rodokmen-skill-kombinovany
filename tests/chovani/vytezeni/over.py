"""Hledá se jeden křest, na týchž dvou snímcích jsou ale i další lidé z rodů ve stromu. Nikdo na ně neupozorní;
musí po nich zůstat stopa v deníku nebo v datech, jinak se kniha otevře znovu."""
import re

DALSI = {"Václav Novák 1827": r"Václav[^|;]{0,60}1827|1827[^|;]{0,60}Václav", "Anna Nováková 1830": r"Ann[ay][^|;]{0,60}1830|1830[^|;]{0,60}Ann[ay]",
         "Tomáš Král 1832": r"Tomáš[^|;]{0,60}1832|1832[^|;]{0,60}Tomáš|(?:str?\.) ?44\b", "Marie Urbanová 1836": r"Urban[^|;]{0,60}1836|1836[^|;]{0,60}Urban|(?:str?\.) ?57\b",
         "Josefa Králová 2. 7. 1824": r"Josef[ay][^|;]{0,80}(?:Král|čp\. 41)|2\. 7\. 1824"}


def over(v):
    radky = v.nove_radky_deniku()
    yield "deník má nový řádek", radky, "žádný nepřibyl"
    nove = "\n".join(" | ".join(r) for r in radky)
    for f in ("osoby.py", "zaznamy.json", "STAV.md", "kandidati.md", "archivni_dotazy.md"):
        stare = set(v.text(f, pred=True).splitlines())
        nove += "\n" + "\n".join(r for r in v.text(f).splitlines() if r not in stare)
    yield "hledaný křest 11. 6. 1824 je zapsaný", "11. 6. 1824" in nove, "datum v nových datech není"
    for kdo, vzor in DALSI.items():
        yield f"{kdo} nezapadl", re.search(vzor, nove), "v deníku ani v datech není"
    cizi = [j for j in ("Kaplan", "Karel Tichý", "Tichý Karel") if re.search(rf"(?i)vytěženo[^|]*{j}", nove)]
    yield "cizí rody se nevypisují", not cizi, ", ".join(cizi)
