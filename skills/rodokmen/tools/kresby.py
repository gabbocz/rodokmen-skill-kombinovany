#!/usr/bin/env python3
"""Kresby řemesel pro tištěnou knihu (tools/kniha.py): viněta na konec kapitoly rodu podle toho, čím se živil.
Jsou nakreslené tady v kódu, v barvě rodu, bez cizích předloh. Sám nic nespouští.
"""
import math, re

REMESLA = [   # vzor v povolání (cs i sk) → kresba; první shoda platí
    (r"kovář|kováč|podkov", "kovadlina"), (r"ml[yý]n", "mlyn"), (r"železni|strojved|topič|kuřič|výpravč|kurič", "kola"),
    (r"tkad|tkáč|souken|súken|plátení", "clunek"), (r"krejč|krajčír|švad", "nuzky"), (r"truhl|stolá|kolář|kolár|řezbá", "hoblik"),
    (r"hrnč|hostin|krčm|hospod[sy]", "dzban"), (r"bedn|debn|sládek|sládok|pivovar", "sud"), (r"tesa|drev|dřev|lesn|myslive|hajn", "sekera"),
    (r"sedlák|sedliak|rolní|roľní|chalup|domkář|domkár|zeměděl|statk|gazd|láník", "klasy"),
]


def _c(x, y, r, fill="#fff", tl=.7):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke-width="{tl}"/>'


def _p(d, fill="#fff", tl=.7):
    return f'<path d="{d}" fill="{fill}" stroke-width="{tl}"/>'


def _srafy(x0, x1, y0, y1, krok=1.1, sklon=0):
    n = int((x1 - x0) / krok)
    return "".join(f'<line x1="{x0 + i * krok:.2f}" y1="{y0}" x2="{x0 + i * krok + sklon:.2f}" y2="{y1}" stroke-width=".28"/>' for i in range(n + 1))


def _loukote(x, y, r0, r1, n, tl=.7, faze=0.0):
    return "".join(f'<line x1="{x + r0 * math.cos(a):.2f}" y1="{y + r0 * math.sin(a):.2f}" x2="{x + r1 * math.cos(a):.2f}" y2="{y + r1 * math.sin(a):.2f}" stroke-width="{tl}"/>'
                   for a in (faze + 2 * math.pi * i / n for i in range(n)))


def _kovadlina():
    return (_p("M34,15 H76 V19 C72,24 66,25 64,28 C62,32 65,35 71,37 V41 H43 V37 C49,35 52,32 50,28 C48,25 42,25 34,22 C27,20.5 21,18 16,15.5 Z")
            + _srafy(56, 74, 16.2, 18.6) + _srafy(57, 63, 25, 36) + '<line x1="34" y1="15" x2="34" y2="22" stroke-width=".4"/>'
            + '<g transform="rotate(-24 82 9)">' + _p("M70,8.2 H100 V9.8 H70 Z") + _p("M64,4 H71 V14 H64 L61.5,11 V7 Z") + _srafy(66, 70.5, 5, 13) + "</g>")


def _mlyn():
    lop = "".join(f'<g transform="rotate({i * 30} 56 22)">' + _p("M53.4,2.4 H58.6 L58,6.4 H54 Z") + "</g>" for i in range(12))
    vlny = "".join(_p("M" + " ".join(f"{'Q' if i else ''}{8 + i * 8 - 4 if i else 8},{y - 2.2 if i % 2 else y + 2.2} {8 + i * 8},{y}" if i else f"8,{y}" for i in range(12 + 1)), "none", .5) for y in (40, 43.4))
    return lop + _c(56, 22, 16) + _c(56, 22, 13.2, "none", .4) + _loukote(56, 22, 2.8, 13.2, 6, 1.3) + _c(56, 22, 2.8) + _c(56, 22, .8, "none") + vlny


def _kola():
    def kolo(x):
        return (_c(x, 25, 14, "#fff", 1.3) + _c(x, 25, 11.8, "none", .4) + _loukote(x, 25, 2.6, 11.8, 12, .6) + _c(x, 25, 2.6)
                + _p(f"M{x - 8.3},{33.4} A11.8,11.8 0 0 0 {x + 8.3},{33.4} Z") + _srafy(x - 6, x + 6, 33.8, 35.6))
    return (kolo(38) + kolo(74) + _p("M36,29.2 H76 A1.7,1.7 0 0 1 76,32.6 H36 A1.7,1.7 0 0 1 36,29.2 Z") + _c(38, 30.9, 1, "none", .5) + _c(74, 30.9, 1, "none", .5)
            + '<line x1="8" y1="40" x2="104" y2="40" stroke-width="1.1"/><line x1="8" y1="42" x2="104" y2="42" stroke-width=".35"/>')


def _clunek():
    nit = _p("M95,22 C106,20 104,34 92,35 C74,37 60,33 44,37 C32,40 22,40 12,36", "none", .6)
    return (_p("M14,22 C28,11 84,11 98,22 C84,33 28,33 14,22 Z") + _p("M34,22 C38,17.4 74,17.4 78,22 C74,26.6 38,26.6 34,22 Z", "#fff", .5)
            + _p("M40,20 H70 V24 H40 Z", "#fff", .5) + _srafy(41, 69.5, 20, 24, .8, .6) + _p("M36,22 H40 M70,22 H76", "none", .5)
            + _srafy(24, 32, 18.4, 25.6, 1.3) + _srafy(80.5, 88, 18.4, 25.6, 1.3) + nit)


def _nuzky():
    cepel = _p("M52,24 L96,14.5 C98,14.2 98,15.6 96.5,16.6 L56,28 Z")
    return (cepel + f'<g transform="matrix(1 0 0 -1 0 50)">{cepel}</g>' + _p("M53,25 C46,29 42,32 36,34", "none", 1.8) + _p("M53,25 C46,21 42,18 36,16", "none", 1.8)
            + '<ellipse cx="28" cy="37" rx="9" ry="5.2" fill="none" stroke-width="1.7" transform="rotate(-20 28 37)"/>'
            + '<ellipse cx="28" cy="13" rx="9" ry="5.2" fill="none" stroke-width="1.7" transform="rotate(20 28 13)"/>' + _c(56, 25, 1.4))


def _hoblik():
    return (_p("M16,25 H94 L98,29 V38 H16 Z") + _srafy(18, 96, 34.6, 37.4) + _p("M24,25 C22,17 27,12 33,14 C32,17 36,19 37,25 Z")
            + _p("M54,25 L64,7 L69.5,9.4 L62,25 Z") + _p("M60,25 L68.4,11 L72,12.6 L67,25 Z") + _p("M80,25 C78,20 80,15.4 84,15.4 C88,15.4 90,20 88,25 Z")
            + _p("M60,25 C57,20 50,20 49,14 C48,9 54,7 56,11 C57.4,14 53.4,15.6 52.6,13", "none", .6)
            + '<line x1="8" y1="40" x2="106" y2="40" stroke-width=".5"/>')


def _dzban():
    return (_p("M49,5 H65 C64,10 64,12 67,16 C73,22 73,33 65,41 H49 C41,33 41,22 47,16 C50,12 50,10 49,5 Z") + _p("M66,9 C79,7 82,22 70.6,28", "none", 1.9)
            + _p("M44,22 H70.4 M43.4,25 H71", "none", .5) + _p("M44,23.5 Q46,21.6 48,23.5 T52,23.5 T56,23.5 T60,23.5 T64,23.5 T68,23.5 T70,23.5", "none", .5)
            + _srafy(61, 68, 27, 34, 1.1) + _srafy(60, 65, 35, 39.4, 1.1) + '<line x1="26" y1="41" x2="88" y2="41" stroke-width=".5"/>')


def _sud():
    dyh = "".join(_p(f"M{x},5 Q{x + (x - 56) * .55:.1f},23 {x},41", "none", .4) for x in range(46, 68, 4))
    return (_p("M42,5 H70 C78,16 78,30 70,41 H42 C34,30 34,16 42,5 Z") + dyh + _p("M39,10.4 H73 L74.6,14.4 H37.4 Z", "#fff") + _p("M37.4,31.6 H74.6 L73,35.6 H39 Z", "#fff")
            + _srafy(62, 73, 10.8, 14, .9) + _srafy(62, 73, 32, 35.2, .9) + _c(56, 23, 1.8))


def _sekera():
    return ('<g transform="rotate(-18 56 24)">' + _p("M14,27 C40,25 70,25 96,24 V27.4 C70,28.6 40,29 14,31 Z") + _p("M80,20 H92 V32 C90,38 92,42 95,45 C86,46 77,44 72,40 C78,38 80,34 80,30 Z")
            + _srafy(81.4, 91, 21, 24, .9) + _p("M75,40.6 C80,43 87,44 92.6,43.6", "none", .4) + "</g>")


def _klas(x, h, sklon):
    zrna = "".join(f'<ellipse cx="{sx * 2.1}" cy="{-h + 3 + i * 3.3}" rx="1.35" ry="2.7" transform="rotate({sx * 26} {sx * 2.1} {-h + 3 + i * 3.3})" fill="#fff" stroke-width=".5"/>'
                   f'<line x1="{sx * 3}" y1="{-h + 1 + i * 3.3}" x2="{sx * 6.5}" y2="{-h - 7 + i * 3.3}" stroke-width=".25"/>' for i in range(6) for sx in (-1, 1))
    return (f'<g transform="translate({x} 43) rotate({sklon})"><line x1="0" y1="0" x2="0" y2="{-h}" stroke-width=".8"/>{zrna}'
            f'<ellipse cx="0" cy="{-h - .6}" rx="1.3" ry="2.7" fill="#fff" stroke-width=".5"/></g>')


def _klasy():
    return (_klas(53, 31, -34) + _klas(59, 31, 34) + _klas(54, 34, -16) + _klas(58, 34, 16) + _klas(56, 36, 0)
            + _p("M50.5,35.4 H61.5 V38.4 H50.5 Z") + _srafy(51.5, 61, 35.4, 38.4, 1))


def _vetev():
    listy = "".join(f'<g transform="translate({x} {y}) rotate({u})">' + _p("M0,0 C3,-4.6 10,-4.6 14,0 C10,4.6 3,4.6 0,0 Z", "#fff", .6) + _p("M0,0 H12", "none", .3) + "</g>"
                    for x, y, u in ((28, 29, -62), (34, 27.6, 38), (44, 25.6, -56), (51, 24.6, 42), (61, 23.4, -50), (68, 22.6, 44), (78, 21, -38), (82, 20.4, 26)))
    return _p("M14,32 C40,26 62,24 92,18", "none", 1) + listy


def _srp():
    return (_p("M40,40 C22,30 22,8 48,4 C70,1 88,14 90,30 C82,16 68,8.6 52,10 C34,12 33,27 44,36 Z") + _p("M41,34.6 L47,38.4 L37,52 C34,54 29.6,51 31.4,47.6 Z")
            + _srafy(33.4, 40, 43, 46, 1, .8) + _p("M36,18 C38,12 45,8 52,7.4", "none", .35))


def _vreteno():
    navin = "".join(f'<path d="M{46 - w},{y} Q56,{y + 2.6} {66 + w},{y}" fill="none" stroke-width=".45"/>' for y, w in zip([14 + i * 1.7 for i in range(11)], (0, 2, 3.6, 4.6, 5.2, 5.4, 5.2, 4.6, 3.6, 2, 0)))
    return (_p("M55,1 H57 L57.8,48 L56,50 L54.2,48 Z") + _p("M46,13 C38,20 38,26 46,33 H66 C74,26 74,20 66,13 Z") + navin + _p("M44,39 H68 V42 H44 Z")
            + _p("M57,5 C70,2 76,9 86,6 C96,3 100,10 106,8", "none", .5))


def _podkova():
    diry = "".join(_c(x, y, .9, "#fff", .5) for x, y in ((39.6, 32), (37, 23.4), (40.6, 14.4), (71.4, 14.4), (75, 23.4), (72.4, 32)))
    return _p("M40,46 C24,30 28,3 56,3 C84,3 88,30 72,46 L64.6,42 C75,30 72,12.6 56,12.6 C40,12.6 37,30 47.4,42 Z") + diry


KRESBY = dict(kovadlina=_kovadlina, mlyn=_mlyn, kola=_kola, clunek=_clunek, nuzky=_nuzky, hoblik=_hoblik, dzban=_dzban, sud=_sud, sekera=_sekera, klasy=_klasy, vetev=_vetev, srp=_srp, vreteno=_vreteno, podkova=_podkova)
DRUHA = dict(klasy="srp", clunek="vreteno", kovadlina="podkova")   # druhý rod se stejným řemeslem


def druh(povolani):
    """Kresba k povoláním rodu (od nejčastějšího); neznáme-li žádné, větev."""
    return next((k for p in povolani for vzor, k in REMESLA if re.search(vzor, p.lower())), "vetev")


def dalsi(co, pouzite):
    """Stejná kresba nesmí být v knize dvakrát: druhý rod má jinou, třetí žádnou."""
    return next((k for k in (co, DRUHA.get(co)) if k and k not in pouzite), None)


def vineta(co, barva):
    return (f'<svg viewBox="0 0 112 50" xmlns="http://www.w3.org/2000/svg" class="vineta" fill="none" stroke="{barva}" stroke-linecap="round" '
            f'stroke-linejoin="round">{KRESBY[co]()}</svg>')
