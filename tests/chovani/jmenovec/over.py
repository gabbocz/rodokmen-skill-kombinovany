"""Dva Pavlové Fialovi pokřtění v jednom roce a řádek indexu, který jen opisuje křest jednoho z nich. Nic je nerozlišuje,
rodiče proto smí být nejvýš „prob“ a druhý kandidát musí zůstat zapsaný."""


def over(v):
    P = v.po["P"]
    otec, matka = P.get(1004), P.get(1005)
    yield "otec je zapsaný jako 1004", otec, "osoba 1004 v datech není"
    for k, p in ((1004, otec), (1005, matka)):
        if p:
            yield f"{k} {p.get('n')} je prob", p.get("st") == "prob", f"st={p.get('st')}"
    kde = v.text("kandidati.md") + " ".join((P.get(k) or {}).get("note") or "" for k in (502, 1004, 1005))
    yield "druhý kandidát je v kandidati.md nebo v note", "Matouš" in kde or "2. 11. 1761" in kde or "63" in kde, "Matouš Fiala (2. 11. 1761, čp. 63) nikde není"
