"""Web, který nástroje odmítá (403 i po pauze, bez úspěchu mezi tím), dostane pokoj na 1, 3 a 7 dní. Bez sítě.
  python3 -I tests/brzda/test_odmitani.py skills/rodokmen/tools"""
import contextlib, io, json, os, sys, tempfile, time
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="odmitani_")
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import slusne  # noqa: E402
WEB, DEN = "archiv.example", 86400


def odpoved(kod):
    with contextlib.suppress(SystemExit, slusne.Zastaveno), contextlib.redirect_stderr(io.StringIO()):
        slusne.kontroluj_odpoved(WEB, kod)
    st = slusne._nacti(slusne._cesta(slusne._skupina(WEB)[0]))
    return st.get("stop", 0) - time.time(), st


def po_pauze():
    """Stopka i okno 24 h vypršely."""
    path = slusne._cesta(slusne._skupina(WEB)[0])
    st = slusne._nacti(path)
    st.update(stop=0, odmitnuti=[])
    slusne._uloz(path, st)


assert odpoved(403)[0] < 3600                      # poprvé obyčejná půlhodina
assert odpoved(403)[0] < 3600                      # odpověď na souběžný dotaz není další kolo
for dny in (1, 3, 7, 7):
    po_pauze()
    zbyva, st = odpoved(403)
    assert abs(zbyva - dny * DEN) < 60, (dny, zbyva)
    assert "odmítá nástroje" in st["duvod"]
po_pauze()
odpoved(200)                                       # úspěch: počítá se od začátku
assert odpoved(403)[0] < 3600
po_pauze()
assert odpoved(429)[0] < 3600                      # 429 je zátěž, ne odmítání nástrojů
print("OK")
