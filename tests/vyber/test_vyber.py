"""Výběr testů podle změněných souborů (run_all.py --zmeny).
Spuštění: python -I -X utf8 -m pytest tests/vyber/test_vyber.py -q"""
import importlib.util, os

import pytest

spec = importlib.util.spec_from_file_location("run_all", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "run_all.py"))
run_all = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_all)
TOOLS = "skills/rodokmen/tools/"


@pytest.mark.parametrize("zmena, text, ano", [
    (TOOLS + "mista.py", 'spust(d, "mista.py")', True),
    (TOOLS + "mista.py", "import json, mista", True),
    (TOOLS + "mista.py", 'modul("mista")', True),
    (TOOLS + "mista.py", "# dvě mista na snímku", False),
    (TOOLS + "zapis.py", 'spust(d, "pole_zapis.py")', False),
    ("skills/rodokmen/template/ukazka/dokumenty.json", 'zaloz(d, "--ukazka")', True),
    ("skills/rodokmen/template/ukazka/dokumenty.json", "zaloz(d)", False),
    ("tests/a/test_x.py", "", True),
    ("tests/a/test_jiny.py", "", False),
    ("tests/a/pomocny.json", "", True),
    ("tests/run_all.py", "", False),
    ("docs/film.webp", "", False),
    ("CLAUDE.md", 'd / "CLAUDE.md"', False),
    ("skills/rodokmen/template/CLAUDE.md", 'd / "CLAUDE.md"', True),
])
def test_tyka_se(zmena, text, ano):
    assert run_all.tyka_se(zmena, "tests/a/test_x.py", text) is ano
