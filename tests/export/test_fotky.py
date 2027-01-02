"""Portrét je fotka jediného člověka: společná s žijícím jím není, výřez tváře se pozná podle jen_portret."""
import json, pathlib, shutil, subprocess, sys

SKILL = pathlib.Path(__file__).resolve().parents[2] / "skills" / "rodokmen"


def py(*a):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", *map(str, a)], capture_output=True, text=True, encoding="utf-8")


def test_spolecna_fotka_s_zijicim_neni_portret(tmp_path):
    projekt = tmp_path / "p"
    assert py(SKILL / "tools" / "novy_projekt.py", projekt, "--ukazka").returncode == 0
    sys.path.insert(0, str(SKILL / "tools"))
    try:
        import osoby_data
        zijici = osoby_data.soubor(str(projekt / "data" / "osoby.py"))["ZIJICI"][0]["id"]
    finally:
        sys.path.pop(0)
    data = projekt / "data" / "dokumenty.json"
    docs = json.loads(data.read_text(encoding="utf-8"))
    for img, osoby, dalsi in (("foto_spolu", [4, zijici], {}), ("foto_sam", [zijici], {}), ("foto_portret_sam", [4], {"jen_portret": True})):
        shutil.copy(projekt / "vyrezy" / f"{docs[0]['img']}.jpg", projekt / "vyrezy" / f"{img}.jpg")
        docs.append({"img": img, "popis": "Zkouška.", "osoby": osoby, **dalsi})
    data.write_text(json.dumps(docs, ensure_ascii=False), encoding="utf-8")
    r = py(projekt / "tools" / "export_web.py")
    assert r.returncode == 0, r.stdout + r.stderr
    ven = {d["img"]: d for d in json.loads((projekt / "web" / "src" / "data" / "site.json").read_text(encoding="utf-8"))["docs"]}
    assert "alone" not in ven["foto_spolu"] and len(ven["foto_spolu"]["people"]) == 1
    assert ven["foto_sam"]["alone"] and "face" not in ven["foto_sam"]
    assert ven["foto_portret_sam"]["alone"] and ven["foto_portret_sam"]["face"]
