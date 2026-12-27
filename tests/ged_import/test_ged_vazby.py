"""ged_import.py: vazby a data, které některé programy zapisují jinak (FAM.CHIL bez FAMC, _FREL/_MREL, BAPM, @#DJULIAN@).
Spuštění: python -I -X utf8 -m pytest tests/ged_import/test_ged_vazby.py -q"""
import os, subprocess, sys

IMPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "rodokmen", "tools", "ged_import.py")


def run(tmp_path, ged):
    f = tmp_path / "s.ged"
    f.write_text("0 HEAD\n1 CHAR UTF-8\n" + ged + "0 TRLR\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", IMPORT, str(f), "@I1@"], capture_output=True, text=True,
                       encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout, r.stderr


def indi(i, jmeno, dalsi=""):
    return f"0 @I{i}@ INDI\n1 NAME {jmeno}\n{dalsi}"


def test_child_listed_only_in_family_keeps_ancestors(tmp_path):
    out, _ = run(tmp_path, indi(1, "Ego /Dub/") + indi(2, "Otec /Dub/") + "0 @F1@ FAM\n1 HUSB @I2@\n1 CHIL @I1@\n")
    assert "2 | Otec Dub" in out


def test_ftm_step_father_gives_way_to_the_natural_one(tmp_path):
    ged = (indi(1, "Ego /Dub/", "1 FAMC @F1@\n1 FAMC @F2@\n") + indi(2, "Nevlastni /Buk/") + indi(3, "Matka /Dubova/")
           + indi(4, "Pravy /Dub/")
           + "0 @F1@ FAM\n1 HUSB @I2@\n1 WIFE @I3@\n1 CHIL @I1@\n2 _FREL Step\n2 _MREL Natural\n"
           + "0 @F2@ FAM\n1 HUSB @I4@\n1 CHIL @I1@\n")
    out, _ = run(tmp_path, ged)
    assert "2 | Pravy Dub" in out and "3 | Matka Dubova" in out and "Nevlastni" not in out


def test_only_adoptive_father_is_announced(tmp_path):
    ged = (indi(1, "Ego /Dub/") + indi(2, "Adoptivni /Buk/")
           + "0 @F1@ FAM\n1 HUSB @I2@\n1 CHIL @I1@\n2 _FREL Adopted\n")
    _, err = run(tmp_path, ged)
    assert "jen adoptivní nebo pěstounské rodiče" in err


def test_baptism_and_raw_calendar_dates_are_readable(tmp_path):
    out, _ = run(tmp_path, indi(1, "Ego /Dub/", "1 BAPM\n2 DATE @#DJULIAN@ 5 JAN 1700\n"
                                "1 DEAT\n2 DATE INT 1760 (po žních)\n"
                                "1 BURI\n2 DATE FROM @#DGREGORIAN@ 1760 TO 1761\n"))
    assert "* (křest) 5. 1. 1700" in out and "† asi 1760" in out and "† (pohřeb) od 1760 do 1761" in out
    assert "@#" not in out and "FROM" not in out
