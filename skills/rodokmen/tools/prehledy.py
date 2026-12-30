#!/usr/bin/env python3
"""Přehledové strany tištěné knihy (tools/kniha.py): řemesla rodiny s kresbami a životy předků jako čáry vedle sebe.
Žijící v nich nejsou nikdy. Sám nic nespouští.
"""
import html
import re

import sazba

E = html.escape
OSTATNI = "vetev"   # povolání bez vlastní kresby
RADKU, NEJVIC = 5, 44   # jmen u jednoho řemesla, čar na straně


def barva_osoby(kn, n):
    """Barva rodu, ze kterého člověk je; u dítěte dvou rodů ta po otci."""
    hlavy = {kn.kanon(k): b for k, b in kn.barva_rodu.items()}
    for krok in (lambda x: x // 2, lambda x: 2 * x):
        x = n
        while kn.ego < x < 1 << 40:
            if kn.kanon(x) in hlavy:
                return hlavy[kn.kanon(x)]
            x = krok(x)
    return "#16233F"


def podle_kresby(K, skupiny):
    """{kresba: ([povolání], [osoby])}: sedláci a chalupníci mají jednu společnou."""
    out = {}
    for co, lide in skupiny:
        nazvy, kdo = out.setdefault(K.kresby.druh([co]), ([], []))
        nazvy.append(co)
        kdo += [n for n in lide if n not in kdo]
    return out


def _spoj(kn, xs):
    return kn.t["a"].join([", ".join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


def _nadpis(kn, nazvy):
    """„Sedláci a chalupníci“; „panský myslivec“ jde mezi myslivce, povolání bez známého množného čísla zůstane samo."""
    mn = kn.t["remesla_mn"]
    x = _spoj(kn, list(dict.fromkeys(mn.get(n) or mn.get(n.split()[-1], n) for n in nazvy))[:3])
    return sazba.typo(x[:1].upper() + x[1:])


def _lide(K, kn, lide, radku=RADKU):
    P = kn.d["P"]
    lide = sorted(lide, key=lambda n: (K.rok_nar(P[n]) or K.rok_umr(P[n]) or 9999, n))
    vypsat = lide if len(lide) <= radku + 1 else lide[:radku]
    radky = [f'<li>{E(K.bez_otazniku(P[n]["n"]))}<span>{E(K.typo(kn.roky(n)))}</span></li>' for n in vypsat]
    if len(vypsat) < len(lide):
        radky.append(f'<li class="pr-vic">{E(kn.t["st_vic"].format(n=len(lide) - len(vypsat)))}</li>')
    return f'<ul>{"".join(radky)}</ul>'


def remesla(K, kn, skupiny):
    """Dvojstrana: vlevo řemeslo, které se drželo nejdéle, vpravo ostatní."""
    t, P = kn.t, kn.d["P"]
    druhy = podle_kresby(K, skupiny)
    ostatni = druhy.pop(OSTATNI, ([], []))
    if len({n for _, ns in skupiny for n in ns}) < 3 or not druhy:
        return ""
    rada = {k: K.opakuje.retez(ns, kn.kanon) for k, (_, ns) in druhy.items()}
    hl = max(druhy, key=lambda k: (len(rada[k]) if len(rada[k]) > 2 else 0, len(druhy[k][1])))
    nazvy, lide = druhy.pop(hl)
    ret = rada[hl] if len(rada[hl]) > 2 else []
    if ret:
        pocet = t["op_pokoleni"].get(len(ret), t["cislovky"].get(len(ret), str(len(ret))))
        vyrok = t["op_prace_rada_mn"].format(x=_nadpis(kn, nazvy), n=pocet)
        if kn.L.j == "sk" and len(ret) > 4:
            vyrok = vyrok.replace("pokolenia", "pokolení")
        kdo = '<ol class="pr-rada">' + "".join(f'<li><b>{E(K.krestni(P[n]["n"]))}</b>{E(str(K.rok_nar(P[n]) or ""))}</li>' for n in ret) + "</ol>"
        dalsi = [n for n in lide if n not in ret]
        if dalsi:
            tvar = t["pr_stejne"][2 if len(dalsi) > 1 else 0 if K.muz_osoba(kn, dalsi[0]) else 1]
            kdo += f'<p>{E(K.typo(tvar.format(x=_spoj(kn, [K.bez_otazniku(P[n]["n"]) for n in dalsi[:6]]))))}</p>'
    else:
        vyrok, kdo = _nadpis(kn, nazvy) + ".", _lide(K, kn, lide)
    vlevo = (f'<section class="kp-plna pr-hlavni" style="--rod:{barva_osoby(kn, (ret or sorted(lide))[0])}">{K.kotva("k-remesla")}'
             f'<h2>{E(t["op_h"]["prace"])}</h2>{K.kresby.vineta(hl, "var(--rod)")}<div class="pr-vyrok"><p class="pr-veta">{E(K.typo(vyrok))}</p>{kdo}</div></section>')
    if not druhy and not ostatni[0]:
        return vlevo
    pole = "".join(f'<div class="pr-pole" style="--rod:{barva_osoby(kn, sorted(ns)[0])}">{K.kresby.vineta(k, "var(--rod)")}'
                   f'<h3>{E(_nadpis(kn, nz))}</h3>{_lide(K, kn, ns, 4 if len(druhy) > 4 else RADKU)}</div>' for k, (nz, ns) in sorted(druhy.items(), key=lambda x: -len(x[1][1]))[:9])
    zbytek = [f"{co} {K.bez_otazniku(P[n]['n'])}" for co, ns in skupiny if co in ostatni[0] for n in ns[:1]]
    dal = f'<p class="pr-dal">{E(K.typo(t["pr_dal"].format(x=_spoj(kn, zbytek[:8]))))}</p>' if zbytek else ""
    return K.zacni(kn, "k-remesla") + vlevo + f'<section class="kapitola pr-ostatni{" pr-husta" if len(druhy) > 4 else ""}"{K.pata(kn, t["casti"][2])}><div class="pr-mrizka">{pole}</div>{dal}</section>'


def cary(K, kn, vyska):
    """SVG v mm: každý předek se známým rokem narození i smrti je čára, od nejstaršího. `vyska` v mm."""
    P = kn.d["P"]
    lide = [(K.rok_nar(P[n]), K.rok_umr(P[n]), n) for n in kn.osoby if not K.zije(P[n]) and K.stav(P[n]) != "unk"]
    lide = [x for x in lide if x[0] and x[1] and 0 < x[1] - x[0] <= 110]
    lide = sorted(sorted(lide, key=lambda x: (kn.rel_gen(x[2]), x[0]))[:NEJVIC])
    if len(lide) < 8:
        return ""
    W, NAD = 162, 7
    r0, r1 = min(x[0] for x in lide) // 50 * 50, -(-max(x[1] for x in lide) // 10) * 10
    krok = min(4.6, vyska / len(lide))
    X = lambda r: (r - r0) / (r1 - r0) * W
    v = NAD + len(lide) * krok + 2
    pis = min(2.75, krok * .84)
    o = [f'<svg viewBox="0 0 {W} {v:.1f}" xmlns="http://www.w3.org/2000/svg" class="cary">']
    for r in range(r0, r1 + 1, 50):
        kot = "start" if r == r0 else "end" if X(r) > W - 4 else "middle"
        o.append(f'<path d="M{X(r):.2f},{NAD - 2}V{v:.1f}" stroke="#DCCFAE" stroke-width=".2"/><text x="{X(r):.2f}" y="{NAD - 3.6}" text-anchor="{kot}" class="ca-rok">{r}</text>')
    for i, (a, b, n) in enumerate(lide):
        y = NAD + (i + .5) * krok
        jm, stari = K.bez_otazniku(P[n]["n"]), b - a
        sir = len(jm) * pis * .52 + (6 if stari >= 80 else 0)
        vpravo = X(b) + 1.6 + sir < W
        vek = f'<tspan dx="1.2" class="ca-vek">{stari}</tspan>' if stari >= 80 else ""
        o.append(f'<path d="M{X(a):.2f},{y:.2f}H{X(b):.2f}" stroke="{barva_osoby(kn, n)}" stroke-width="{1.5 if stari >= 80 else .9}" stroke-linecap="round"/>'
                 f'<text x="{X(b) + 1.6 if vpravo else X(a) - 1.6:.2f}" y="{y + pis * .33:.2f}" text-anchor="{"start" if vpravo else "end"}" class="ca-jm" '
                 f'style="font-size:{pis:.2f}px">{E(jm)}{vek}</text>')
    return "".join(o) + "</svg>"


def zivoty(K, kn, vety):
    """Strana „Životy vedle sebe“: čáry a pod nimi odstavce o vysokém věku a o příčinách smrti."""
    t = kn.t
    casti = [k for k in ("vek", "priciny") if k in vety]
    znaku = max((len(re.sub(r"<[^>]+>", "", vety[k][0])) for k in casti), default=0)
    svg = cary(K, kn, 150 - (22 + znaku / (44 if len(casti) > 1 else 72) * 6.5 if casti else 0))
    if not svg and not casti:
        return ""
    sloupce = "".join(f'<div class="op-t"><h3 class="op-h">{E(t["op_h"][k])}</h3><p>{vety[k][0]}</p></div>' for k in casti)
    return (f'<section class="kapitola zivoty"{K.pata(kn, t["casti"][2])}>{K.otvirak(kn, "k-zivoty", "", t["k_zivoty"], t["zivoty_lead"] if svg else "")}'
            f'{svg}<div class="op-dva{" op-jeden" if len(casti) == 1 else ""}">{sloupce}</div></section>')


CSS = """
.pr-hlavni { background: #F4ECDA; }
.pr-hlavni h2 { position: absolute; left: 22mm; top: 24mm; margin: 0; font: 300 44pt/1 KText, serif; }
.pr-hlavni .vineta { position: absolute; left: 22mm; top: 72mm; width: 162mm; height: auto; }
.pr-vyrok { position: absolute; left: 22mm; right: 26mm; top: 168mm; }
.pr-veta { font: italic 300 23pt/31pt KText, serif; color: var(--rod); text-indent: 0; hyphens: none; }
.pr-vyrok p + p, .pr-vyrok ol + p { text-indent: 0; font-size: 10.5pt; line-height: 15pt; margin-top: 4mm; }
.pr-rada { list-style: none; display: flex; padding: 0; margin: 6mm 0 0; border-top: .6pt solid var(--rod); }
.pr-rada li { flex: 1; position: relative; padding-top: 3mm; margin: 0; font: 400 8pt/1.4 KSans, sans-serif; color: var(--mut); font-variant-numeric: lining-nums; }
.pr-rada li::before { content: ""; position: absolute; left: 0; top: -1.1mm; width: 2.2mm; height: 2.2mm; border-radius: 50%; background: var(--rod); }
.pr-rada b { display: block; font: 500 10.5pt/1.3 KText, serif; color: var(--ink); }
.pr-hlavni ul, .pr-pole ul { list-style: none; padding: 0; margin: 0; }
.pr-pole li, .pr-hlavni ul li { display: flex; justify-content: space-between; gap: 3mm; margin: 0; font-size: 10pt; line-height: 14.5pt; }
.pr-pole li span, .pr-hlavni ul li span { font: 400 8.5pt/14.5pt KSans, sans-serif; color: var(--mut); font-variant-numeric: lining-nums; white-space: nowrap; }
.pr-hlavni ul { margin-top: 5mm; } .pr-vic { color: var(--mut); font-style: italic; }
.pr-mrizka { display: grid; grid-template-columns: 1fr 1fr; gap: 9mm 14mm; }
.pr-pole { break-inside: avoid; } .pr-pole .vineta { height: 26mm; margin: 0 0 3mm -2mm; }
.pr-pole h3 { font: 400 15pt/19pt KText, serif; color: var(--rod); margin: 0 0 1.5mm; }
.pr-husta .pr-mrizka { grid-template-columns: 1fr 1fr 1fr; gap: 8mm 8mm; } .pr-husta .pr-pole .vineta { height: 18mm; margin-bottom: 1.5mm; }
.pr-husta .pr-pole h3 { font-size: 13pt; line-height: 16.5pt; } .pr-husta .pr-pole li { font-size: 9pt; line-height: 13pt; } .pr-husta .pr-pole li span { font-size: 7.5pt; line-height: 13pt; }
.pr-dal { text-indent: 0; margin-top: 9mm; padding-top: 4mm; border-top: .5pt solid var(--zlato); font-size: 11pt; line-height: 16pt; }
.zivoty .otvirak { margin-bottom: 5mm; }
.cary { display: block; width: 100%; margin-bottom: 7mm; }
.ca-rok { font: 400 2.8px KText, serif; fill: #8C6A2A; } .ca-jm { font-family: KSans, sans-serif; fill: #3A3E44; } .ca-vek { font-weight: 600; fill: #17191C; }
"""
