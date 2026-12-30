"""Hlas u vzpomínky (zvuk.py, export a kontrola): jaká nahrávka na web jde a jaká ne.
Spuštění: python -I -X utf8 -m pytest tests/export/test_zvuk.py -q"""
import importlib.util, os, shutil, struct, subprocess, sys

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools")
spec = importlib.util.spec_from_file_location("zvuk", os.path.join(TOOLS, "zvuk.py"))
zvuk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zvuk)


def mp3(ramcu):
    """Ticho: rámce MPEG 1 vrstvy III, 128 kb/s, 44,1 kHz."""
    return (b"\xff\xfb\x90\x00" + bytes(413)) * ramcu


def m4a(sekundy):
    mvhd = b"mvhd" + bytes(12) + struct.pack(">II", 1000, sekundy * 1000)
    return b"\x00\x00\x00\x18ftypM4A " + bytes(12) + b"moov" + mvhd


def test_length_is_read_from_the_file(tmp_path):
    (tmp_path / "a.mp3").write_bytes(b"ID3\x04\x00\x00\x00\x00\x00\x0a" + bytes(10) + mp3(383))   # 383 × 1152 / 44100 = 10 s
    (tmp_path / "b.M4A").write_bytes(m4a(72))
    assert zvuk.over(str(tmp_path), "a.mp3") == (10, None)
    assert zvuk.over(str(tmp_path), "b.M4A") == (72, None)


@pytest.mark.parametrize("jmeno,obsah,proc", [
    ("chybi.mp3", None, "soubor chybí"),
    ("hlas.wav", b"RIFF", "jen mp3 a m4a"),
    ("hlas.mp3", b"to neni zvuk" * 100, "obsah není mp3"),
    ("hlas.m4a", mp3(10), "obsah není m4a"),
    ("velky.mp3", mp3(zvuk.LIMIT // 417 + 1), "přes 10 MB"),
    ("../data/osoby.py", None, "jen jméno souboru"),
], ids=["missing", "wrong-type", "not-audio", "wrong-content", "too-big", "path"])
def test_refused(tmp_path, jmeno, obsah, proc):
    if obsah:
        (tmp_path / jmeno).write_bytes(obsah)
    sekundy, duvod = zvuk.over(str(tmp_path), jmeno)
    assert sekundy is None and proc in duvod


def test_kontrola_reports_bad_clip_and_clip_without_text(tmp_path):
    shutil.copytree(TOOLS, tmp_path / "tools")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "osoby.py").write_text("P = {1: dict(n='Karel Smyšlený', y='* 1950', f=[], r=[], st='fam')}\n", encoding="utf-8")
    (tmp_path / "data" / "vzpominky.json").write_text(
        '{"vzpominky": [{"id": "a", "osoby": [1], "vypravi": 1, "kdy": "2026-01-01", "text": "", "zvuk": "a.mp3"}]}', encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(tmp_path / "tools" / "kontrola.py")],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 1
    assert "zvuk/a.mp3: soubor chybí" in r.stdout and "nahrávka bez psaného textu" in r.stdout
