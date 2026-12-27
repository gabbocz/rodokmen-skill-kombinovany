"""Veřejná ukázka: každá stránka přizná, že je ukázka, a rodinný web zůstává vyhledávačům zavřený."""
import importlib.util, json, os, re
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WEB = os.path.join(ROOT, "skills", "rodokmen", "template", "web")
spec = importlib.util.spec_from_file_location("postav", os.path.join(ROOT, "ukazka-web", "postav.py"))
postav = importlib.util.module_from_spec(spec)
spec.loader.exec_module(postav)
A = "https://ukazka.example.cz"


def stranka(titul, telo=""):
    return (f'<!DOCTYPE html><html><head><meta name="robots" content="noindex, nofollow, noarchive"><title>{titul}</title></head><body>'
            f'<header class="site-header" data-x></header><ul><li><a href="/odhlasit/" data-y>Odhlásit</a></li></ul>{telo}</body></html>')


@pytest.fixture
def dist(tmp_path):
    for cesta, text in {
        "index.html": stranka("Rodokmen Novákových"),
        "osoba/jan/index.html": stranka("Jan Novák · Rodokmen Novákových"),
        "en/index.html": stranka("Rodokmen Novákových"),
        "sk/osoba/jan/index.html": stranka("Jan Novák · Rodokmen Novákových"),
        "doplnit/index.html": stranka("Doplnit · Rodokmen Novákových",
                                      '<button class="btn dop-send" type="submit" data-sending="Odesílám">Odeslat</button>'),
        "404.html": stranka("Nenalezeno · Rodokmen Novákových"),
        "strom/karta/jan/index.html": "<div>úryvek</div>",
        "stara/index.html": '<!doctype html><meta http-equiv="refresh" content="0;url=/">',
        "prihlaseni.html": stranka("Přihlášení"),
        "robots.txt": "User-agent: *\nDisallow: /\n",
    }.items():
        p = tmp_path / cesta
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    postav.otevri(str(tmp_path), A)
    return lambda c: (tmp_path / c).read_text(encoding="utf-8")


def test_strip_and_title_say_demo_on_every_page(dist):
    for c in ("index.html", "osoba/jan/index.html", "en/index.html", "sk/osoba/jan/index.html", "doplnit/index.html", "404.html"):
        t = dist(c)
        assert t.count('class="uk"') == 1 and postav.GITHUB in t and "odhlasit" not in t, c
    assert "<title>Jan Novák · ukázka s vymyšlenou rodinou</title>" in dist("osoba/jan/index.html")
    assert "invented family" in dist("en/index.html")


def test_only_czech_and_slovak_content_pages_are_indexable(dist):
    for c, adresa in (("index.html", "/"), ("osoba/jan/index.html", "/osoba/jan/"), ("sk/osoba/jan/index.html", "/sk/osoba/jan/")):
        assert "noindex" not in dist(c) and f'<link rel="canonical" href="{A}{adresa}">' in dist(c)
    for c in ("en/index.html", "doplnit/index.html", "404.html"):
        assert dist(c).count("noindex") == 1 and "canonical" not in dist(c)
    assert re.findall("<loc>(.*?)</loc>", dist("sitemap.xml")) == [f"{A}/", f"{A}/osoba/jan/", f"{A}/sk/osoba/jan/"]
    for c in ("osoba/jan/index.html", "sk/osoba/jan/index.html"):
        assert f'hreflang="cs" href="{A}/osoba/jan/"' in dist(c) and f'hreflang="sk" href="{A}/sk/osoba/jan/"' in dist(c)
    assert "hreflang" not in dist("index.html")   # slovenská verze v tomhle webu není
    robots = dist("robots.txt")
    assert "Disallow: /\n" not in robots and f"Sitemap: {A}/sitemap.xml" in robots


def test_form_sends_nothing_and_login_is_gone(dist, tmp_path):
    t = dist("doplnit/index.html")
    assert 'type="submit"' not in t and "disabled" in t and "nic neodesílá" in t
    assert json.loads(dist("doplnit/cekaji.json")) == []
    assert not (tmp_path / "prihlaseni.html").exists()


def test_refuses_a_folder_with_anything_in_it(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "osoby.py").write_text("P = {}", encoding="utf-8")
    with pytest.raises(SystemExit, match="není prázdná"):
        postav.main([str(tmp_path), A])
    assert [p.name for p in tmp_path.iterdir()] == ["data"]


def test_unknown_page_shape_stops():
    with pytest.raises(SystemExit):
        postav.uprav("<!doctype html><title>X</title>", "/x/", A, set().__contains__)


def test_family_template_stays_closed_to_search_engines():
    base = open(os.path.join(WEB, "src", "layouts", "Base.astro"), encoding="utf-8").read()
    assert re.search(r'name="robots" content="noindex', base)
    form = open(os.path.join(WEB, "src", "views", "DoplnitView.astro"), encoding="utf-8").read()
    assert '<button class="btn dop-send" type="submit"' in form   # jinak by ukázka nechala odesílání zapnuté
