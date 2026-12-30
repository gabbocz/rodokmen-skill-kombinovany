#!/usr/bin/env python3
"""Kresba života dvojice pro tištěnou knihu (tools/kniha.py): dvě vlákna, která se svatbou stočí v jedno, a zlaté vlákno
k dítěti, které vede ke čtenáři. Nese data a místa, aby je text nemusel opakovat. Sám nic nespouští.
"""
import html, math

W, H, STRED = 165.0, 50.0, 25.0
ZLATA = "#B0893C"
PERIODA, VLNA = 9.0, 1.35


def svetla(barva, k=.42):
    """Odstín téže barvy smíchaný s bílou."""
    return "#" + "".join(f"{round(int(barva[i:i + 2], 16) * (1 - k) + 255 * k):02X}" for i in (1, 3, 5))


def _cesta(body):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in body)


def _nit(d, barva, tl=1.15, obrys=True):
    """Vlákno: bílý okraj (překřížení), barva a jemné šikmé stehy, aby nebylo jen čarou."""
    return ((f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{tl + .9}"/>' if obrys else "")
            + f'<path d="{d}" fill="none" stroke="{barva}" stroke-width="{tl}" stroke-linecap="round"/>'
            + f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="{tl * .28:.2f}" stroke-dasharray="1.1 .9"/>')


def _hladce(x0, y0, x1, y1, n=24):
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * (1 - math.cos(math.pi * i / n)) / 2) for i in range(n + 1)]


def _popis(x, y, radky):
    """Dva řádky od `x`; u pravého kraje se posunou tak, aby se vešly."""
    radky = [r for r in radky if r]
    x = min(x, W - max(len(r) for r in radky) * 1.75)
    return "".join(f'<text x="{x:.1f}" y="{y + 3.7 * i:.1f}" class="vl-{"d" if i == 0 else "m"}">{html.escape(r)}</text>' for i, r in enumerate(radky))


def kresba(on, ona, svatba, dite, barvy):
    """`on`, `ona` = dict(nar=(rok, řádky), umr=(rok, řádky)), chybějící je None; `svatba` a `dite` = (rok, řádky) nebo None.
    Bez obou narození a úmrtí nebo bez roku, kdy se vlákna potkají, nic: neúplná kresba by tvrdila, co nevíme."""
    if not (on["nar"] and ona["nar"] and on["umr"] and ona["umr"]) or not (svatba or dite):
        return ""
    a, b = min(on["nar"][0], ona["nar"][0]), max(on["umr"][0], ona["umr"][0])
    potkali = svatba[0] if svatba else dite[0]
    prvni = min(on["umr"][0], ona["umr"][0])
    if not max(on["nar"][0], ona["nar"][0]) < potkali <= prvni or b - a < 20:
        return ""
    X = lambda rok: 2 + (rok - a) / (b - a) * (W - 4)
    xs, xk = X(potkali), max(X(prvni), X(potkali) + PERIODA / 2)
    pul = max(1, round((xk - xs) / (PERIODA / 2)))
    krok = (xk - xs) / pul                      # splétání končí vždy v překřížení
    vlna = lambda x, zn: STRED + zn * VLNA * math.sin(math.pi * (x - xs) / krok)
    cop = lambda x0, x1, zn: [(x0 + (x1 - x0) * i / max(8, int((x1 - x0) * 4)), vlna(x0 + (x1 - x0) * i / max(8, int((x1 - x0) * 4)), zn))
                              for i in range(max(8, int((x1 - x0) * 4)) + 1)]
    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" class="vlakna">']
    if dite:
        xd = min(max(X(dite[0]), xs), xk)
        o.append(_nit(_cesta(_hladce(xd, STRED, min(xd + 15, W - 34), 44.5)), ZLATA, .7, False))
        xe = min(xd + 15, W - 34)
        o.append(f'<circle cx="{xe:.2f}" cy="44.5" r="1.1" fill="{ZLATA}"/>' + _popis(xe + 2.6, 45.5, dite[1]))
    nit, konce = {}, []
    for kdo, zn, y0 in ((ona, 1, 37.0), (on, -1, 13.0)):
        barva = barvy[0 if zn < 0 else 1]
        xn, xu = X(kdo["nar"][0]), X(kdo["umr"][0])
        zatoc = max(xn, xs - 26)
        body = [(xn, y0)] + _hladce(zatoc, y0, xs, STRED) + cop(xs, xk, zn)
        yk = STRED
        if xu > xk + .5:                        # kdo žil déle, pokračuje sám na své straně
            yk = STRED + zn * 6.5 * min(1, (xu - xk) / 14)
            body += _hladce(xk, STRED, min(xk + 14, xu), yk) + [(xu, yk)]
        nit[zn] = barva
        o.append(_nit(_cesta(body), barva))
        konce.append((kdo, zn, xn, max(xu, xk) if xu <= xk + .5 else xu, y0, yk, barva))
    for k in range(0, pul + 1, 2):              # každé druhé překřížení má navrchu ona
        x0, x1 = max(xs, xs + (k - .45) * krok), min(xk, xs + (k + .45) * krok)
        if x1 > x0:
            o.append(_nit(_cesta(cop(x0, x1, 1)), nit[1]))
    if svatba:
        o.append(f'<circle cx="{xs:.2f}" cy="{STRED}" r="2.5" fill="#fff" stroke="{ZLATA}" stroke-width=".55"/>'
                 f'<circle cx="{xs:.2f}" cy="{STRED}" r=".9" fill="{ZLATA}"/>' + _popis(xs + 1.5, 15.6, svatba[1]))
    for kdo, zn, xn, xu, y0, yk, barva in konce:
        o.append(f'<circle cx="{xn:.2f}" cy="{y0}" r="1.3" fill="#fff" stroke="{barva}" stroke-width=".7"/>'
                 f'<circle cx="{xu:.2f}" cy="{yk:.2f}" r="1.3" fill="{barva}"/>')
        o.append(_popis(max(xn - 1.3, 0), 4.2 if zn < 0 else 42.6, kdo["nar"][1]))
        y = yk - 7.6 if zn < 0 else yk + (7.2 if yk == STRED else 5.6)
        x = xu - 1
        if zn < 0 and svatba and yk == STRED:   # úmrtí brzy po svatbě: popisek až za svatebním
            x, y = max(x, xs + 36), 15.6
        o.append(_popis(x, y, kdo["umr"][1]))
    return "".join(o) + "</svg>"
