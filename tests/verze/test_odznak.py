"""Číslo verze musí být stejné ve VERZE, plugin.json, README, CHANGELOG i na odznaku a odznaky README musí být v repozitáři."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def cti(cesta):
    return (ROOT / cesta).read_text(encoding="utf-8")


VERZE = cti("skills/rodokmen/VERZE").strip()


def test_version_matches_everywhere():
    assert json.loads(cti(".claude-plugin/plugin.json"))["version"] == VERZE
    assert re.search(r"Aktuální verze: (\S+)", cti("README.md")).group(1) == VERZE
    nadpisy = re.findall(r"^## (\S+)", cti("CHANGELOG.md"), re.M)
    assert nadpisy[nadpisy[0] == "Připravuje"] == VERZE   # nahoře smí být rozepsaná verze „Připravuje se“


def test_version_badge_is_current():
    cisla = re.findall(r"v(\d+\.\d+\.\d+)", cti("docs/odznaky/verze.svg"))
    assert cisla == [VERZE] * 5, f"docs/odznaky/verze.svg ukazuje {sorted(set(cisla))}, vydává se {VERZE}"


def test_readme_badges_are_local():
    readme = cti("README.md")
    assert "img.shields.io" not in readme
    odznaky = re.findall(r'src="(docs/odznaky/[^"]+)"', readme)
    assert len(odznaky) == 4
    assert all((ROOT / o).is_file() for o in odznaky)
