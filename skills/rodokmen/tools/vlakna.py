#!/usr/bin/env python3
"""Tkanina rodu pro tištěnou knihu (tools/kniha.py): vlákno každého prapraprarodiče se s druhými splétá pokolení po
pokolení, až je z nich jedno lano, které končí u čtenáře. Koho neznáme, toho vlákno chybí. Sám nic nespouští.
"""
import html, math

HOR, DOL = 82.0, 262.0
SIRKA, STRED = 164.0, 105.0
SPOJE = {4: (86, 108), 3: (131, 156), 2: (178, 204), 1: (221, 250)}   # kde se dvojice pokolení g sejde v jedno
JMENA = {3: 119.5, 2: 167, 1: 213.5}
STOUPANI = 13.0
PAPIR = "#F6F2EA"


def svetla(barva, k=.42):
    """Odstín téže barvy smíchaný s bílou."""
    return "#" + "".join(f"{round(int(barva[i:i + 2], 16) * (1 - k) + 255 * k):02X}" for i in (1, 3, 5))


def sloupec(misto, g):
    """x místa v rodokmenu (1 = čtenář, 2n otec, 2n+1 matka) v pokolení g."""
    return STRED - SIRKA / 2 + (misto - (1 << g) + .5) * SIRKA / (1 << g)


def _hladce(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def konce(znama):
    """Místa, kde vlákna začínají: známí bez známých rodičů (nejvýš 4. pokolení)."""
    return sorted(m for m in znama if m > 1 and not (m < 16 and (2 * m in znama or 2 * m + 1 in znama)))


def tkanina(lide, barvy, ty):
    """`lide` = {místo: (jméno, příjmení, roky)} pro místa 2 až 31, `barvy` = osm barev rodů. Málo lidí = nic."""
    zac = konce(lide)
    if len(zac) < 6:
        return ""
    pramen = lambda m: [z for z in zac if z >> max(0, z.bit_length() - m.bit_length()) == m]
    barva = {}
    for z in zac:
        g = z.bit_length() - 1
        zakl = barvy[((z >> (g - 3)) if g >= 3 else z << (3 - g)) - 8]
        barva[z] = svetla(zakl) if g == 4 and z % 2 else zakl

    def poloha(z, m, y):
        """(střed lana, poloměr, fáze) vlákna z v laně osoby m."""
        v = pramen(m)
        return sloupec(m, m.bit_length() - 1), .8 * (len(v) - 1) ** .62 if len(v) > 1 else 0, 2 * math.pi * v.index(z) / len(v)

    kusy = []
    for z in zac:
        g0, osa = z.bit_length() - 1, []
        y = HOR if g0 == 4 else JMENA[g0]
        while y <= DOL + .01:
            m = z
            while m > 1 and y > SPOJE[m.bit_length() - 1][1]:
                m >>= 1
            x, r, f = poloha(z, m, y)
            if m > 1 and y > SPOJE[m.bit_length() - 1][0]:
                a, b = SPOJE[m.bit_length() - 1]
                t = _hladce((y - a) / (b - a))
                x2, r2, f2 = poloha(z, m >> 1, y)
                x, r, f = x + (x2 - x) * t, r + (r2 - r) * t, f + (f2 - f) * t
            uhel = f + 2 * math.pi * y / STOUPANI
            osa.append((x, y, r * math.sin(uhel), math.cos(uhel)))
            y += .6
        body = []
        for i, (x, y, vych, hl) in enumerate(osa):   # výchylka kolmo k lanu, jinak by se na šikmých místech zploštilo
            (xa, ya), (xb, yb) = osa[max(i - 1, 0)][:2], osa[min(i + 1, len(osa) - 1)][:2]
            d = math.hypot(xb - xa, yb - ya) or 1
            body.append((x + vych * (yb - ya) / d, y - vych * (xb - xa) / d, hl))
        for i in range(0, len(body) - 1, 2):
            cast = body[i:i + 4]
            kusy.append((round(cast[len(cast) // 2][2], 2), barva[z], "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y, _ in cast)))
    o = ['<svg viewBox="0 0 210 297" xmlns="http://www.w3.org/2000/svg" class="tkanina" fill="none" stroke-linecap="butt">']
    for _, b, d in sorted(kusy):
        o.append(f'<path d="{d}" stroke="{PAPIR}" stroke-width="1.95"/><path d="{d}" stroke="{b}" stroke-width="1.4"/>')
    for m, (jm, prij, roky) in sorted(lide.items()):
        g = m.bit_length() - 1
        x = sloupec(m, g)
        if g == 4:
            o.append(f'<circle cx="{x:.2f}" cy="{HOR}" r="1.1" fill="{barva[m]}"/>'
                     f'<g transform="translate({x + 1:.2f} {HOR - 3.4}) rotate(-90)"><text class="tk-j4">{html.escape(jm + " " + prij)}</text>'
                     f'<text y="3.1" class="tk-r">{html.escape(roky)}</text></g>')
            continue
        fs = {3: 3.05, 2: 4.3, 1: 5.4}[g]
        radky = [(jm, fs, "tk-j"), (prij, fs, "tk-j")] + ([(roky, 2.4, "tk-r")] if roky else [])
        s = min(max(len(jm), len(prij)) * fs * .54 + 2, SIRKA / (1 << g) - .4)
        v = 2 * fs * 1.12 + (3.4 if roky else 0) + 1.6
        y = JMENA[g] - v / 2
        o.append(f'<rect x="{x - s / 2:.2f}" y="{y:.2f}" width="{s:.2f}" height="{v:.2f}" fill="{PAPIR}"/>')
        y += .4
        for t, f, tr in radky:
            y += f * 1.12 if tr == "tk-j" else 3.3
            uzsi = f' textLength="{s - 1:.2f}" lengthAdjust="spacingAndGlyphs"' if tr == "tk-j" and len(t) * f * .54 > s - 1 else ""
            o.append(f'<text x="{x:.2f}" y="{y - .5:.2f}" text-anchor="middle" class="{tr}" style="font-size:{f}px"{uzsi}>{html.escape(t)}</text>')
    o.append(f'<circle cx="{STRED}" cy="{DOL + 6}" r="8" fill="#B0893C"/><text x="{STRED}" y="{DOL + 7.6}" text-anchor="middle" class="tk-ty">{html.escape(ty)}</text></svg>')
    return "".join(o)
