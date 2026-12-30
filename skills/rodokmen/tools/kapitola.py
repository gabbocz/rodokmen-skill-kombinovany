#!/usr/bin/env python3
"""Kapitola rodu pro knihu 210 × 260 mm: mapa přes dvojstranu, příběh, „Vypráví se / Píše se“ a jeden člověk naplno.

Volá ji kniha.py (--rod <číslo>). Každá strana nese jeden velký obraz a jednu myšlenku; co v datech není, to se vynechá.
"""
import html
import os
import re

E = html.escape
W, H = 210, 260
VNITRNI, VNEJSI, NAHORE, DOLE = 26, 22, 24, 28

T = {
    "cs": dict(vypravi="Vypráví se", rodice="Rodiče",
               pise=dict(N="Píše se v matrice", O="Píše se v matrice", Z="Píše se v matrice", S="Píše se ve sčítání lidu"),
               pise_jinak="Píše se v listinách"),
    "sk": dict(vypravi="Rozpráva sa", rodice="Rodičia",
               pise=dict(N="Píše sa v matrike", O="Píše sa v matrike", Z="Píše sa v matrike", S="Píše sa v sčítaní ľudu"),
               pise_jinak="Píše sa v listinách"),
}


def osoby_zapisu(kn, r):
    return {n for n in kn.osoby if r in kn.d["P"][n].get("r", [])}


def dvojice(K, kn, vz, clenove):
    """Vzpomínka a zápis, které mluví o týchž lidech. U manželů má přednost svatba."""
    nej = None
    for v in vz:
        lide = {kn.kanon(o) for o in v.get("osoby", []) if isinstance(o, int)}
        for r in sorted({r for n in lide & clenove for r in K.zaznamy_osoby(kn, n)}):
            if not os.path.exists(os.path.join(K.ROOT, "vyrezy", r + ".jpg")) or any(K.zije(kn.d["P"][n]) for n in lide & kn.mnoz):
                continue
            v_zap = osoby_zapisu(kn, r)
            body = len(lide & v_zap) / len(lide | v_zap) + (.5 if len(lide) == 2 and kn.d["Z"][r].get("druh") == "O" else 0)
            if nej is None or body > nej[0]:
                nej = (body, v, r)
    return nej[1:] if nej else (None, None)


def hlavni_clovek(K, kn, lin):
    """Kdo je z rodu doložený nejlíp: životopis, listiny, zápisy a počet údajů."""
    def body(n):
        listiny = sum(n in x.get("osoby", []) for x in kn.d["DOK"])
        return (n in kn.d["BIO"]) * 20 + listiny * 3 + len(K.zaznamy_osoby(kn, n)) * 2 + len(kn.d["P"][n].get("f", []))
    mrtvi = [n for n in lin if not K.zije(kn.d["P"][n]) and K.stav(kn.d["P"][n]) != "unk"]
    return max(mrtvi, key=body) if mrtvi else None


def listina(K, kn, n):
    """Psaní nebo doklad toho člověka, nejosobnější první; fotka jen když listina není."""
    def poradi(x):
        jm = str(x["img"]).casefold()
        return 0 if re.search(r"list|dopis|psan|denik|pohled", jm) and "vyucni" not in jm else 1 if jm.startswith("dok") else 2
    kand = [x for x in kn.d["DOK"] if n in x.get("osoby", []) and not x.get("jen_portret") and K.zdroj_obrazku(x["img"])]
    return min(kand, key=poradi) if kand else None


def fotka_rodu(K, kn, lin, krome):
    return next((x for n in lin for x in kn.d["DOK"] if n in x.get("osoby", []) and str(x["img"]).startswith("foto")
                 and not x.get("jen_portret") and x is not krome and not K.zije(kn.d["P"][n])
                 and len(x["osoby"]) == 1 and K.zdroj_obrazku(x["img"])), None)


def popisek(kn, dok):
    return f'<p class="kp-pop">{E(kn.L.preloz(dok.get("popis", "")))}</p>'


def otvirak(K, kn, k, i, nazev, dum):
    mapa = K.stara_mapa_rodu(kn, k)
    if not mapa:
        return ""
    rel = K.priprav(kn, mapa["src"], "stara_" + mapa["slug"] + ".jpg", sirka=3000, uprava=K.TON_MAPY)
    pomer = mapa["meta"]["w"] / mapa["meta"]["h"]
    sirka = max(2 * W, H * pomer)
    vyska = sirka / pomer
    posun = -(vyska - H) / 2
    pol = K.poloha_v_mape(mapa, dum.get("lat"), dum.get("lon")) if dum and dum.get("obec") == mapa["obec"] else None
    kruh = ["", ""]
    if pol:
        x, y = pol[0] * sirka, pol[1] * vyska + posun
        s = int(x >= W)
        kruh[s] = f'<div class="kp-kruh" style="left:{x - s * W:.1f}mm;top:{y:.1f}mm"></div>'
    def pul(s):
        return (f'background-image:url(\'{rel}\');background-size:{sirka:.1f}mm {vyska:.1f}mm;'
                f'background-position:{-s * W}mm {posun:.1f}mm')
    pop = E(K.typo(kn.t["stara_popis"].format(obec=mapa["obec"])))
    return (f'<section class="kp-plna kp-mapa" style="{pul(0)}">{kruh[0]}</section>'
            f'<section class="kp-plna kp-titul"><div class="kp-pas" style="{pul(1)}">{kruh[1]}</div>'
            f'<div class="kp-jmeno"><p class="kp-pop">{pop}</p><h1>{E(nazev)}</h1>'
            f'<p class="kp-uvod">{E(K.typo(K.kontext_rodu(kn, k)))}</p></div></section>')


def pribeh(K, kn, k, foto):
    vlastni = os.path.join(K.TEXTY, "rody", f"{k}.md")
    zdroj = K.cti_md(vlastni)[1] if os.path.exists(vlastni) else next(
        (tx for _, m, tx in kn.d["PRIBEHY"] if str(k) in re.findall(r"\d+", m.get("rod", ""))), "")
    if not zdroj:
        return ""
    fig = ""
    if foto:
        rel = K.priprav(kn, K.zdroj_obrazku(foto["img"]), "kp_" + foto["img"] + ".jpg")
        fig = f'<figure class="kp-foto"><img src="{rel}" alt="">{popisek(kn, foto)}</figure>'
    return f'<section class="kp-text kp-pribeh">{K.iniciala(K.md(kn.fmt(zdroj), kn))}{fig}</section>'


def vypravi_pise(K, kn, v, r):
    t = T[kn.L.j]
    z = kn.d["Z"][r]
    rel = K.priprav(kn, os.path.join(K.ROOT, "vyrezy", r + ".jpg"), "z_" + r + ".jpg", sirka=2400)
    boxy = kn.d["ZVYR"].get(r, {}).get("boxes") or []
    svorka = ""
    if boxy:
        y0, y1 = min(b[1] for b in boxy), max(b[3] for b in boxy)
        svorka = f'<div class="kp-svorka" style="top:{y0 * 100:.1f}%;height:{(y1 - y0) * 100:.1f}%"></div>'
    orig = K.jload(os.path.join(K.ROOT, "data", "prepisy.json"), {}).get(r, {}).get("orig", "")
    radky = re.findall(r"^\[([^\]]+)\]\s*(.+)$", orig, re.M)
    cteni = ("<dl>" + "".join(f"<dt>{E(a)}</dt><dd>{K.inline(b, kn)}</dd>" for a, b in radky) + "</dl>" if radky
             else f'<p>{K.inline(kn.L.cisti(kn.L.preloz(z.get("shrnuti", ""))), kn)}</p>')
    txt = K.inline(re.sub(r"\{(\d+)@?\}", r"[[\1]]", v["text"]), kn)
    delka = "kratke" if len(v["text"]) < 190 else "dlouhe" if len(v["text"]) > 420 else ""
    return (f'<section class="kp-plna kp-vypravi"><div class="kick">{E(t["vypravi"])}</div>'
            f'<blockquote class="{delka}"><p>{txt}</p><footer>{E(K.kdo_vypravi(kn, v) or "")}</footer></blockquote></section>'
            f'<section class="kp-plna kp-pise"><div class="kick">{E(t["pise"].get(z.get("druh"), t["pise_jinak"]))}</div>'
            f'<div class="kp-zapis"><img src="{rel}" alt="">{svorka}</div>'
            f'<div class="kp-cteni">{cteni}<p class="kp-pop">{E(K.pramen_obrazku(kn, r))}</p></div></section>')


def clovek(K, kn, n, dok):
    p = kn.d["P"][n]
    bio = kn.d["BIO"].get(n)
    text = "".join(f"<p>{K.inline(x, kn)}</p>" for x in re.split(r"\n\s*\n", bio)) if bio else f"<p>{E(K.typo(K.zivot_vety(kn, n)))}</p>"
    vlevo = ""
    if dok:
        rel = K.priprav(kn, K.zdroj_obrazku(dok["img"]), "kp_" + dok["img"] + ".jpg", sirka=2400)
        vlevo = f'<section class="kp-plna kp-listina"><img src="{rel}" alt="">{popisek(kn, dok)}</section>'
    rodice = ""
    if any(x in kn.mnoz for x in (2 * n, 2 * n + 1)):
        zp = K.zivot_paru(kn, n)
        if zp["vety"]:
            rodice = f'<div class="kp-rodice">{zp["hlava"]}<p>{K.inline(" ".join(v for _, v in zp["vety"]), kn)}</p></div>'
    return (f'{vlevo}<section class="kp-text kp-clovek"><div class="kick">{E(K.vztah_tvuj(kn, n))}</div>'
            f'<h2>{E(K.bez_otazniku(p["n"]))}</h2><p class="kp-roky">{E(kn.roky(n))}</p>{text}{rodice}</section>')


def kapitola(K, kn, k, i):
    h = kn.kanon(k)
    lin = K.muzska_linie(kn, h)
    clenove = {x for x in kn.osoby if x == h or K.v_strome(x, h)}
    n = hlavni_clovek(K, kn, lin)
    dok = listina(K, kn, n) if n else None
    v, r = dvojice(K, kn, kn.vzp_rod.get(k, []), clenove)
    casti = [otvirak(K, kn, k, i, K.nazev_rodu(kn, k), K.dum_rodu(kn, k, clenove)),
             pribeh(K, kn, k, fotka_rodu(K, kn, lin, dok)),
             vypravi_pise(K, kn, v, r) if v else "",
             clovek(K, kn, n, dok) if n else ""]
    return f'<div style="--rod:{kn.barva_rodu.get(k, "#16233F")}">{"".join(casti)}</div>'


CSS = f"""
@page kp {{ size: {W}mm {H}mm; margin: {NAHORE}mm {VNEJSI}mm {DOLE}mm {VNITRNI}mm; }}
@page kp:left {{ margin: {NAHORE}mm {VNITRNI}mm {DOLE}mm {VNEJSI}mm; }}
@page kpp {{ size: {W}mm {H}mm; margin: 0; @bottom-left-corner {{ content: none; }} @bottom-right-corner {{ content: none; }} }}
.kp-plna {{ page: kpp; position: relative; width: {W}mm; height: {H - .1}mm; overflow: hidden; break-before: page; background-repeat: no-repeat; }}
.kp-text {{ page: kp; break-before: page; font-size: 11.5pt; line-height: 17.5pt; --lh: 17.5pt; }}
.kp-pop {{ font: 400 8pt/11.5pt KSans, sans-serif; color: var(--mut); text-indent: 0; margin: 0; hyphens: none; }}
.kp-kruh {{ position: absolute; width: 13mm; height: 13mm; margin: -6.5mm 0 0 -6.5mm; border: 1.6pt solid #8E2C2C; border-radius: 50%; }}
.kp-titul .kp-pas {{ position: absolute; inset: 0 0 auto 0; height: 128mm; background-repeat: no-repeat; }}
.kp-jmeno {{ position: absolute; left: {VNITRNI}mm; right: {VNEJSI}mm; top: 132mm; }}
.kp-jmeno h1 {{ font: 300 60pt/1 KText, serif; letter-spacing: -.015em; color: var(--rod); margin: 21mm 0 8mm -.8mm; }}
.kp-uvod {{ font: 400 14pt/21pt KText, serif; text-indent: 0; max-width: 138mm; hyphens: none; }}
.kp-pribeh h3 {{ font: 400 17pt/22pt KText, serif; color: var(--rod); margin: 7mm 0 2mm; }}
.kp-pribeh h3:first-child {{ margin-top: 0; }}
.kp-foto {{ margin: 9mm 0 0; break-inside: avoid; }}
.kp-foto img {{ display: block; width: 100%; }}
.kp-foto .kp-pop {{ margin-top: 2.5mm; }}
.kp-vypravi {{ background: #F4ECDA; }}
.kp-vypravi .kick {{ position: absolute; top: {NAHORE}mm; left: {VNEJSI}mm; }}
.kp-vypravi blockquote {{ position: absolute; left: {VNEJSI}mm; right: {VNITRNI}mm; top: 62mm; margin: 0; padding: 0; border: 0; }}
.kp-vypravi blockquote p {{ font: italic 300 25pt/36pt KText, serif; color: #23272C; text-indent: 0; hyphens: none; }}
.kp-vypravi .kratke p {{ font-size: 29pt; line-height: 41pt; }}
.kp-vypravi .dlouhe p {{ font-size: 18pt; line-height: 27pt; }}
.kp-vypravi footer {{ font: 400 9pt/14pt KSans, sans-serif; color: var(--zlato-t); margin-top: 9mm; }}
.kp-pise .kick {{ position: absolute; top: {NAHORE}mm; left: {VNITRNI}mm; }}
.kp-zapis {{ position: absolute; top: 38mm; left: 0; width: {W}mm; }}
.kp-zapis img {{ display: block; width: 100%; }}
.kp-svorka {{ position: absolute; left: 4mm; width: 2.4mm; border: solid #B0893C; border-width: 1.6pt 0 1.6pt 1.6pt; }}
.kp-cteni {{ position: absolute; top: 180mm; left: {VNITRNI}mm; right: {VNEJSI}mm; }}
.kp-cteni dl {{ display: grid; grid-template-columns: 24mm 1fr; gap: 1.4mm 4mm; margin: 0 0 7mm; font: 400 10pt/14.5pt KSans, sans-serif; }}
.kp-cteni dt {{ color: var(--mut); }} .kp-cteni dd {{ margin: 0; }}
.kp-listina {{ background: #16233F; }}
.kp-listina img {{ position: absolute; left: {VNEJSI - 6}mm; right: {VNITRNI - 6}mm; width: {W - VNEJSI - VNITRNI + 12}mm; max-height: 190mm; object-fit: contain; top: 50%; transform: translateY(-54%); }}
.kp-listina .kp-pop {{ position: absolute; left: {VNEJSI}mm; right: {VNITRNI + 30}mm; bottom: {DOLE - 6}mm; color: #C9CFDA; }}
.kp-clovek h2 {{ font: 300 38pt/1.05 KText, serif; margin: 2mm 0 1mm -.4mm; }}
.kp-roky {{ font: 400 12pt/18pt KText, serif; color: var(--rod); text-indent: 0; margin: 0 0 8mm; }}
.kp-rodice {{ margin-top: 10mm; padding-top: 6mm; border-top: .5pt solid var(--zlato); break-inside: avoid; }}
.kp-rodice .ziv-jm {{ margin: 1mm 0 2mm; }}
"""
