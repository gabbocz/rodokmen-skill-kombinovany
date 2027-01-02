#!/usr/bin/env python3
"""Tiskové soubory pro knihaře z hotového PDF knihy (volá tools/kniha.py): blok, předsádky, ražba a text poptávky.
Na okrajích je spadávka, čistý formát stojí v PDF jako TrimBox. Barvy jsou RGB, do CMYK je převádí tiskárna. Sám nic nespouští.
"""
import math
import os

W, H, SPAD = 210, 260, 3   # mm
MM = 72 / 25.4

POPTAVKA = """Předmět: Poptávka: rodinná kniha, šitá vazba V8, 1 ks

Dobrý den,

prosím o cenu a termín výroby rodinné knihy:

- formát {w} × {h} mm na výšku, blok {stran} stran, barevně
- vazba V8, blok šitý nití, rovný hřbet
- potah plátno, zlatá ražba: kresba a název na přední desce, název na hřbetu
- potištěné předsádky, kapitálek, stužka
- papír matný, asi 120 až 150 g, nechám si poradit
- počet 1 ks, prosím i o cenu za 3 a 5 ks

Podklady mám jako PDF se spadávkou {spad} mm, zvlášť blok, předsádky a ražbu. Barvy jsou RGB: převedete je do CMYK
a černý text na čistou černou sami? A umíte vzadu vlepit kapsu na skládaný rodokmen (A2 složené na A5)?

Děkuji
"""


def _obdelnik(pymupdf, x0, y0, x1, y1):
    return pymupdf.Rect(x0 * MM, y0 * MM, x1 * MM, y1 * MM)


def _strana(pymupdf, d, w, h):
    p = d.new_page(width=(w + 2 * SPAD) * MM, height=(h + 2 * SPAD) * MM)
    return p, _obdelnik(pymupdf, SPAD, SPAD, SPAD + w, SPAD + h)


def _orez(d, orez):
    for p in d:
        p.set_trimbox(orez)


def blok(pymupdf, kniha, cil):
    """Strany bez desek a předsádek. Do spadávky je roztažený jen půlmilimetrový proužek od kraje strany: text se nezdvojí
    a barva i mapa pokračují za ořez."""
    k = .5
    osy = lambda m: (((0, k), (0, SPAD)), ((0, m), (SPAD, SPAD + m)), ((m - k, m - .2), (SPAD + m - .2, m + 2 * SPAD)))
    d = pymupdf.open()
    for i in range(2, len(kniha) - 2):
        p, orez = _strana(pymupdf, d, W, H)
        for zx, cx in osy(W):
            for zy, cy in osy(H):
                p.show_pdf_page(_obdelnik(pymupdf, cx[0], cy[0], cx[1], cy[1]), kniha, i, keep_proportion=False,
                                clip=_obdelnik(pymupdf, zx[0], zy[0], zx[1], zy[1]))
    _orez(d, orez)
    d.save(cil, garbage=3, deflate=True)
    return len(d)


def predsadky(pymupdf, kniha, obrazek, cil):
    """Dvoustrana přes obě poloviny předsádky; stejná vpředu i vzadu."""
    d = pymupdf.open()
    p, orez = _strana(pymupdf, d, 2 * W, H)
    if obrazek:
        pix = pymupdf.Pixmap(obrazek)
        mira = max(p.rect.width / pix.width, p.rect.height / pix.height)
        w, h = pix.width * mira, pix.height * mira
        x, y = (p.rect.width - w) / 2, (p.rect.height - h) / 2
        p.insert_image(pymupdf.Rect(x, y, x + w, y + h), filename=obrazek)
    else:
        for x in (0, W + SPAD):
            p.show_pdf_page(_obdelnik(pymupdf, x, 0, x + W + SPAD, H + 2 * SPAD), kniha, 1, keep_proportion=False)
    _orez(d, orez)
    d.save(cil, garbage=3, deflate=True)


def _vejir(p, x, y, r, barva):
    """Vějíř pěti pokolení linkou 0,3 mm, tenčí by fólie nemusela udržet."""
    bod = lambda q, u: ((x + q * math.cos(u)) * MM, (y - q * math.sin(u)) * MM)
    kruh = lambda q: [bod(q, math.pi * i / 90) for i in range(91)]
    krok = r / 6
    p.draw_polyline(kruh(krok) + kruh(krok)[:1], color=barva, fill=barva, width=0.3 * MM)
    for g in range(1, 6):
        p.draw_polyline(kruh(krok * (g + 1)), color=barva, width=0.3 * MM)
        for i in range(1, 2 ** g):
            u = math.pi * i / 2 ** g
            p.draw_line(bod(krok * g, u), bod(krok * (g + 1), u), color=barva, width=0.3 * MM)
    p.draw_line(bod(r, math.pi), bod(r, 0), color=barva, width=0.3 * MM)


def razba(pymupdf, nazev, podnazev, pisma, cil):
    """Vějíř a název pro zlatou ražbu čistou černou: 1. strana přední deska, 2. strana hřbet (šířku určí knihař podle papíru)."""
    d = pymupdf.open()
    rezy = dict(rovne=os.path.join(pisma, "Newsreader-Light.ttf"), kurziva=os.path.join(pisma, "Newsreader-LightItalic.ttf"))
    if not all(map(os.path.exists, rezy.values())) or not nazev:
        return False
    sirka = lambda t, r, v: pymupdf.Font(fontfile=rezy[r]).text_length(t, v)
    cerna = (0, 0, 0, 1)
    p = d.new_page(width=W * MM, height=H * MM)
    vel = min(46, 46 * 166 * MM / sirka(nazev, "rovne", 46))
    _vejir(p, W / 2, 122, 78, cerna)
    p.insert_text((22 * MM, 172 * MM), nazev, fontsize=vel, fontname="rovne", fontfile=rezy["rovne"], color=cerna)
    if podnazev:
        v2 = min(16, 16 * 166 * MM / sirka(podnazev, "kurziva", 16))
        p.insert_text((22 * MM, 184 * MM), podnazev, fontsize=v2, fontname="kurziva", fontfile=rezy["kurziva"], color=cerna)
    p = d.new_page(width=H * MM, height=12 * MM)
    p.insert_text(((H * MM - sirka(nazev, "rovne", 16)) / 2, 8 * MM), nazev, fontsize=16, fontname="rovne", fontfile=rezy["rovne"], color=cerna)
    d.save(cil, garbage=3, deflate=True)
    return True


def vyrob(kniha_pdf, adresar, nazev, podnazev, obrazek, pisma):
    try:
        import pymupdf
    except ImportError:
        print("  Soubory pro knihaře nevznikly: chybí PyMuPDF (pip install pymupdf).")
        return
    os.makedirs(adresar, exist_ok=True)
    cesta = lambda x: os.path.join(adresar, x)
    with pymupdf.open(kniha_pdf) as kniha:
        stran = blok(pymupdf, kniha, cesta("blok.pdf"))
        predsadky(pymupdf, kniha, obrazek, cesta("predsadky.pdf"))
    razba(pymupdf, nazev, podnazev, pisma, cesta("razba.pdf"))
    open(cesta("poptavka.txt"), "w", encoding="utf-8").write(POPTAVKA.format(w=W, h=H, stran=stran, spad=SPAD))
    print(f"  → {adresar} (blok {stran} stran, předsádky, ražba a text poptávky pro knihaře)")
