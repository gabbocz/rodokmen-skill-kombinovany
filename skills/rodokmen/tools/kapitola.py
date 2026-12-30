#!/usr/bin/env python3
"""Kapitola rodu pro knihu 210 × 260 mm: mapa přes dvojstranu, příběh, „Vypráví se / Píše se“ a jeden člověk naplno.

Volá ji kniha.py. Každá strana nese jeden velký obraz a jednu myšlenku; co v datech není, to se vynechá.
"""
import html
import os
import re

E = html.escape
W, H = 210, 260
PAS = 128   # mm, výška mapy nad jménem rodu
VNITRNI, VNEJSI, NAHORE, DOLE = 26, 22, 24, 28

T = {
    "cs": dict(vypravi="Vypráví se",
               pise=dict(N="Píše se v matrice", O="Píše se v matrice", Z="Píše se v matrice", S="Píše se ve sčítání lidu"),
               pise_jinak="Píše se v listinách"),
    "sk": dict(vypravi="Rozpráva sa",
               pise=dict(N="Píše sa v matrike", O="Píše sa v matrike", Z="Píše sa v matrike", S="Píše sa v sčítaní ľudu"),
               pise_jinak="Píše sa v listinách"),
}


def osoby_zapisu(kn, r):
    return {n for n in kn.osoby if r in kn.d["P"][n].get("r", [])}


def dvojice(K, kn, vz, clenove):
    """Vzpomínka a zápis, které mluví o týchž lidech. U manželů má přednost svatba; úmrtí vedle vzpomínky nikdy."""
    nej = None
    for v in vz:
        lide = {kn.kanon(o) for o in v.get("osoby", []) if isinstance(o, int)}
        for r in sorted({r for n in lide & clenove for r in K.zaznamy_osoby(kn, n)}):
            if r in kn.kp_zapisy or kn.d["Z"][r].get("druh") == "Z" or not os.path.exists(os.path.join(K.ROOT, "vyrezy", r + ".jpg")) or any(K.zije(kn.d["P"][n]) for n in lide & kn.mnoz):
                continue
            v_zap = osoby_zapisu(kn, r)
            shoda = len(lide & v_zap) / len(lide | v_zap)
            if shoda < .5:
                continue
            body = shoda + (.5 if len(lide) == 2 and kn.d["Z"][r].get("druh") == "O" else 0)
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


def hlas_k_fotce(kn, foto, vz):
    """Vzpomínka, která má s fotkou společné slovo (podkova, podkovávání), jinak kterákoli o tomtéž člověku."""
    if not foto:
        return None
    kmeny = lambda x: {w[:5] for w in re.findall(r"\w{5,}", x.casefold())}
    o_nem = [v for v in vz if set(foto["osoby"]) & set(v.get("osoby", []))]
    return max(o_nem, key=lambda v: len(kmeny(v["text"]) & kmeny(foto.get("popis") or "")), default=None)


def popisek(kn, dok):
    return f'<p class="kp-pop">{E(kn.L.preloz(dok["popis"]))}</p>' if dok.get("popis") else ""


def umisti_mapu(zaklad, pomer, pol):
    """Velikost a posun mapy, aby byl dům vidět: vlevo kdekoli, vpravo jen v pásu nad jménem, nikdy v hřbetu."""
    volba = zaklad, zaklad / pomer, (2 * W - zaklad) / 2, (H - zaklad / pomer) / 2, ["", ""]
    if not pol:
        return volba
    for zvetseni in (1, 1.06, 1.12, 1.18, 1.24):
        sirka = zaklad * zvetseni
        vyska = sirka / pomer
        for cx, cy in ((W * .5, H * .5), (W * 1.5, PAS * .6), (W * .8, H * .5), (W * 1.2, PAS * .6)):
            px = min(0, max(2 * W - sirka, cx - pol[0] * sirka))
            py = min(0, max(H - vyska, cy - pol[1] * vyska))
            x, y = px + pol[0] * sirka, py + pol[1] * vyska
            if 14 < x < W - 14 and 14 < y < H - 14 or W + 14 < x < 2 * W - 14 and 14 < y < PAS - 12:
                s = int(x >= W)
                kruh = ["", ""]
                kruh[s] = f'<div class="kp-kruh" style="left:{x - s * W:.1f}mm;top:{y:.1f}mm"></div>'
                return sirka, vyska, px, py, kruh
    return volba


def otvirak(K, kn, k, nazev, dum, lead, co):
    """Dvojstrana s mapou a jménem rodu; bez mapy jedna strana, na které je místo ní kresba řemesla."""
    mapa = K.stara_mapa_rodu(kn, k)
    zacatek = K.zacni(kn, f"r{k}")
    uvod = f'<p class="kp-uvod">{E(K.typo(K.kontext_rodu(kn, k)))}</p>' + (f'<p class="kp-lead">{K.inline(K.typo(lead), kn)}</p>' if lead else "")
    linie = f'<div class="kp-linie">{K.prouzek(kn, kn.kanon(k))}</div>'
    if not mapa:
        return (f'{zacatek}<section class="kp-plna kp-titul kp-bez">{K.kotva(f"r{k}")}{K.kresby.vineta(co, "var(--rod)")}'
                f'<div class="kp-jmeno"><h1>{E(nazev)}</h1>{uvod}</div>{linie}</section>')
    rel = K.priprav(kn, mapa["src"], "stara_" + mapa["slug"] + ".jpg", sirka=3000, uprava=K.TON_MAPY)
    pomer = mapa["meta"]["w"] / mapa["meta"]["h"]
    zaklad = max(2 * W, H * pomer)
    pol = K.poloha_v_mape(mapa, dum.get("lat"), dum.get("lon")) if dum and dum.get("obec") == mapa["obec"] else None
    sirka, vyska, px, py, kruh = umisti_mapu(zaklad, pomer, pol)
    def pul(s):
        return (f'background-image:url(\'{rel}\');background-size:{sirka:.1f}mm {vyska:.1f}mm;'
                f'background-position:{px - s * W:.1f}mm {py:.1f}mm')
    pop = E(K.typo(kn.t["stara_popis"].format(obec=mapa["obec"])))
    return (f'{zacatek}<section class="kp-plna kp-mapa" style="{pul(0)}">{K.kotva(f"r{k}")}{kruh[0]}</section>'
            f'<section class="kp-plna kp-titul"><div class="kp-pas" style="{pul(1)}">{kruh[1]}</div>'
            f'<div class="kp-jmeno"><p class="kp-pop">{pop}</p><h1>{E(nazev)}</h1>{uvod}</div>{linie}</section>')


def text_rodu(K, kn, k):
    """(příběh rodu, krátká věta pod jménem): vlastní text knihy, příběh z data/, jinak text z LINES."""
    vlastni = os.path.join(K.TEXTY, "rody", f"{k}.md")
    soubor, tx = next(((f, tx) for f, m, tx in kn.d["PRIBEHY"] if str(k) in re.findall(r"\d+", m.get("rod", ""))), ("", ""))
    if os.path.exists(vlastni):   # text knihy nahrazuje příběh, ne že by vyšly oba
        tx = K.cti_md(vlastni)[1]
    if tx:
        kn.pouzite_pribehy.add(soubor)
        return tx, ""
    L = kn.d["LINES"].get(k, ())
    return "", L[1] if len(L) > 1 else ""


def delka(zdroj):
    """Kolik místa text zabere: znaky bez odkazů, nadpis jako dva řádky."""
    return len(re.sub(r"\]\([^)]*\)", "", zdroj)) + 130 * zdroj.count("## ")


def pribeh(K, kn, zdroj, styl=""):
    velke = " nejvetsi" if delka(zdroj) < 1500 else " velke" if delka(zdroj) < 2700 else ""
    return f'<section class="kp-text kp-pribeh{velke}"{styl}>{K.iniciala(K.md(kn.fmt(zdroj), kn))}</section>'


def fotka_strana(K, kn, foto, vzp):
    rel = K.priprav(kn, K.zdroj_obrazku(foto["img"]), "kp_" + foto["img"] + ".jpg")
    return (f'<section class="kp-plna kp-foto"><img src="{rel}" alt=""><div>{popisek(kn, foto)}'
            f'{K.vzpominka(kn, vzp) if vzp else ""}</div></section>')


def dum_strana(K, kn, dum, mapa):
    """Dům jako kulatá lupa nad starou mapou obce. Větší zvětšení mapa z 19. století neunese."""
    pol = K.poloha_v_mape(mapa, dum.get("lat"), dum.get("lon")) if dum and mapa and dum.get("obec") == mapa["obec"] else None
    if not pol or not K.MAGICK or not dum.get("kontext"):
        return ""
    pul = 520 / mapa["meta"]["w"] / 2, 520 / mapa["meta"]["h"] / 2
    x, y = (min(1 - q, max(q, v)) for v, q in zip(pol, pul))
    rel = K.priprav(kn, mapa["src"], f"lupa_{K.slug(str(dum['id']))}.jpg", crop=(x - pul[0], y - pul[1], x + pul[0], y + pul[1]),
                    uprava=["-filter", "Lanczos", "-resize", "350%", *K.TON_MAPY])
    kx, ky = ((v - c + q) / (2 * q) * 100 for v, c, q in zip(pol, (x, y), pul))
    nad = (dum.get("stav_text") or kn.t["dum_h"]).split(":")[0]
    pop = kn.t["dum_popis"].format(obec=dum.get("obec", ""), cp=dum.get("cp", ""))
    return (f'<section class="kp-plna kp-dum"><div class="kp-lupa"><img src="{rel}" alt="">'
            f'<div class="kp-kruh" style="left:{kx:.1f}%;top:{ky:.1f}%"></div></div><div class="kp-dum-t"><p class="kp-pop">{E(K.typo(pop))}</p>'
            f'<h2>{E(nad)}</h2><p>{K.inline(K.jmena_v_textu(kn, dum.get("kontext", "")).strip(), kn)}</p></div></section>')


def kresba_strana(K, kn, co, barva):
    return f'<section class="kp-plna kp-kreslena">{K.kresby.vineta(co, barva)}</section>' if co else ""


def vypravi(K, kn, v, kresba, strana=""):
    txt = K.inline(re.sub(r"\{(\d+)@?\}", r"[[\1]]", v["text"]), kn)
    txt = f"„{txt}“" if v.get("doslova") else txt
    vel = "kratke" if len(v["text"]) < 190 else "dlouhe" if len(v["text"]) > 420 else ""
    return (f'<section class="kp-plna kp-vypravi {strana}"><div class="kick">{E(T[kn.L.j]["vypravi"])}</div>'
            f'<blockquote class="{vel}"><p>{txt}</p><footer>{E(K.kdo_vypravi(kn, v) or "")}</footer></blockquote>{kresba}</section>')


def pise(K, kn, r):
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
    return (f'<section class="kp-plna kp-pise"><div class="kick">{E(t["pise"].get(z.get("druh"), t["pise_jinak"]))}</div>'
            f'<div class="kp-zapis"><img src="{rel}" alt="">{svorka}</div>'
            f'<div class="kp-cteni">{cteni}<p class="kp-pop">{E(K.pramen_obrazku(kn, r))}</p></div></section>')


def listina_strana(K, kn, dok):
    rel = K.priprav(kn, K.zdroj_obrazku(dok["img"]), "kp_" + dok["img"] + ".jpg", sirka=2400)
    return f'<section class="kp-plna kp-listina"><img src="{rel}" alt="">{popisek(kn, dok)}</section>'


def dvojice_text(K, kn, dite):
    if dite in kn.kp_pary or kn.rel_gen(dite) < 2:   # rodiče a prarodiče mají část I
        return ""
    kn.kp_pary.add(dite)
    par = [kn.kanon(x) for x in (2 * dite, 2 * dite + 1) if kn.kanon(x) in kn.mnoz]
    zp = K.zivot_paru(kn, dite) if par else None
    if not zp or not zp["vety"]:
        return ""
    bio = [kn.d["BIO"][x] for x in par if kn.d["BIO"].get(x)]
    vety = [v for _, v in zp["vety"]]
    if bio and len(bio) == len(zp["par"]):   # životopisy říkají totéž líp než věty z údajů
        vety = bio
    elif sum(map(len, vety)) > 900:
        vety = [v for v in vety if v not in bio]
    return f'<div class="kp-rodice">{zp["hlava"]}<p>{K.inline(" ".join(vety), kn)}</p>{zp["prouzky"] and "<div class=kp-pisma>" + zp["prouzky"] + "</div>"}</div>'


def vejde_se(casti, strana, stredni=1.2):
    """Texty, které se na stranu vejdou, a třída menšího písma, když je jich víc. První zůstane vždy."""
    delky = [len(re.sub(r"<[^>]+>", "", x)) + 160 + 260 * ('class="pj"' in x) for x in casti]
    while len(casti) > 1 and sum(delky) > strana * 1.42:
        casti, delky = casti[:-1], delky[:-1]
    plno = sum(delky) / strana
    return "".join(casti), " mensi" if plno > stredni else " stredni" if plno > 1 else ""


def clovek(K, kn, n, h, styl=""):
    """S životopisem jeden člověk naplno a jeho rodiče, bez něj první dvojice rodu a její předchůdci."""
    bio = kn.d["BIO"].get(n)
    if bio and n // 2 >= kn.ego:   # jeho manželství je v životopise
        kn.kp_pary.add(n // 2)
    if not bio:
        texty, mensi = vejde_se([x for x in (dvojice_text(K, kn, y) for y in (h // 2, h, 2 * h)) if x][:2], 1550)
        return texty and f'<section class="kp-text kp-clovek kp-dvojice{mensi}"{styl}>{texty}</section>'
    p = kn.d["P"][n]
    text = "".join(f'<p{"" if j else " class=prvni"}>{K.inline(x, kn)}</p>' for j, x in enumerate(re.split(r"\n\s*\n", bio)))
    text, mensi = vejde_se([K.prouzek_jmena(kn, n) + text, *[x for x in [dvojice_text(K, kn, n)] if x]], 1750, 1.1)
    return (f'<section class="kp-text kp-clovek{mensi}"{styl}>{K.kotva("o%d" % n)}<div class="kick">{E(K.vztah_tvuj(kn, n))}</div>'
            f'<h2>{E(K.bez_otazniku(p["n"]))}</h2><p class="kp-roky">{E(kn.roky(n))}</p>{text}</section>')


def kapitola(K, kn, k):
    """Dvojstrany podle toho, co o rodu je. Začíná vlevo; kde by dlouhý text dvojstrany posunul, srovná je sestav."""
    h, barva = kn.kanon(k), kn.barva_rodu.get(k, "#16233F")
    lin = K.muzska_linie(kn, h)
    clenove = {x for x in kn.osoby if x == h or K.v_strome(x, h)}
    nazev = K.nazev_rodu(kn, k)
    styl = K.pata(kn, nazev)
    dum = K.dum_rodu(kn, k, clenove)
    n = hlavni_clovek(K, kn, lin) or h
    dok = listina(K, kn, n)
    vz = kn.vzp_rod.get(k, [])
    v, r = dvojice(K, kn, vz, clenove)
    kn.kp_zapisy.add(r)
    foto = fotka_rodu(K, kn, lin, dok)
    volne = [x for x in vz if x is not v]
    k_fotce = hlas_k_fotce(kn, foto, [x for x in volne if len(x.get("text", "")) <= 260])
    co = K.kresby.dalsi(K.remeslo_rodu(kn, lin), kn.kresby) or "vetev"   # druhý kovářský rod dostane podkovu
    kn.kresby.add(co)

    zdroj, lead = text_rodu(K, kn, k)
    strany = [otvirak(K, kn, k, nazev, dum, lead, co)]
    bez_mapy = "kp-bez" in strany[0]
    samotna = not v and next((x for x in volne if x is not k_fotce), None)
    vpravo = [x for x in (foto and fotka_strana(K, kn, foto, k_fotce), samotna and vypravi(K, kn, samotna, "", "vpravo")) if x]
    vlevo = [x for x in (dok and listina_strana(K, kn, dok), dum_strana(K, kn, dum, K.stara_mapa_rodu(kn, k))) if x]
    kn.vzp_zbyle += [x for x in volne if x is not k_fotce and x is not samotna]
    zivot = clovek(K, kn, n, h, styl)
    if zdroj:
        strany.append(pribeh(K, kn, zdroj, styl))
        if delka(zdroj) <= 3300 and not bez_mapy:
            if vpravo:
                strany.append(vpravo.pop(0))
            elif not vlevo and zivot:
                strany.append(zivot)
                zivot = ""
            else:
                strany.append(kresba_strana(K, kn, co, barva))
        strany.append(None)
    elif bez_mapy:
        strany += [zivot or "", None]
        zivot = ""
    if v:
        strany += [vypravi(K, kn, v, ""), pise(K, kn, r)]
    if vpravo and zivot and not vlevo:   # není čím začít vlevo: vzpomínka nebo fotka proti životům
        strany += [vpravo.pop(0).replace("kp-vypravi vpravo", "kp-vypravi"), zivot]
        zivot = ""
    if vpravo and vlevo:
        strany += [vlevo.pop(0), vpravo.pop(0)]
    if zivot:
        strany += [vlevo.pop(0) if vlevo else kresba_strana(K, kn, co, barva), zivot]
    zbyva = [x for x in vlevo + vpravo if x]
    if len(zbyva) % 2 and "kp-kreslena" not in "".join(x or "" for x in strany):   # poslední dvojstrana nezůstane napůl prázdná
        zbyva.append(kresba_strana(K, kn, co, barva))
    strany += zbyva
    if None in strany and any(strany[strany.index(None) + 1:]):   # po dlouhém příběhu začne další dvojstrana zase vlevo
        j = strany.index(None)
        strany[j] = K.zacni(kn, f"s{k}")
        dalsi = next(x for x in range(j + 1, len(strany)) if strany[x])
        strany[dalsi] = re.sub(r"(<section[^>]*>)", lambda m: m.group(1) + K.kotva(f"s{k}"), strany[dalsi], count=1)
    strany = [x for x in strany if x]
    if len(strany) == 1 and bez_mapy and not lead:   # jen jméno: samostatná strana, a když neznáme nikoho dalšího, ani ta
        if len(lin) == 1:
            return ""
        del kn.parita[f"r{k}"]
    if not bez_mapy and "kp-kreslena" not in "".join(strany):   # řemeslo rodu jednou: samo na straně, nebo pod vyprávěním
        strany = [x.replace("</blockquote></section>", f'</blockquote><div class="kp-kresba">{K.kresby.vineta(co, barva)}</div></section>')
                  for x in strany]
    return f'<div style="--rod:{barva}">{"".join(strany)}</div>'


CSS = f"""
.kp-plna {{ page: plna; position: relative; width: {W}mm; height: {H - .1}mm; overflow: hidden; break-before: page; background-repeat: no-repeat; }}
.kp-text {{ break-before: page; font-size: 11.5pt; line-height: 17.5pt; --lh: 17.5pt; }}
.kp-pop {{ font: 400 8pt/11.5pt KSans, sans-serif; color: var(--mut); text-indent: 0; margin: 0; hyphens: none; }}
.kp-kruh {{ position: absolute; width: 13mm; height: 13mm; margin: -6.5mm 0 0 -6.5mm; border: 1.6pt solid #8E2C2C; border-radius: 50%; }}
.kp-titul .kp-pas {{ position: absolute; inset: 0 0 auto 0; height: {PAS}mm; background-repeat: no-repeat; }}
.kp-jmeno {{ position: absolute; left: {VNITRNI}mm; right: {VNEJSI}mm; top: 132mm; }}
.kp-jmeno h1 {{ font: 300 60pt/1 KText, serif; letter-spacing: -.015em; color: var(--rod); margin: 21mm 0 8mm -.8mm; }}
.kp-uvod {{ font: 400 14pt/21pt KText, serif; text-indent: 0; max-width: 138mm; hyphens: none; }}
.kp-pribeh h3 {{ font: 400 17pt/22pt KText, serif; color: var(--rod); margin: 7mm 0 2mm; }}
.kp-pribeh h3:first-child {{ margin-top: 0; }}
.kp-pribeh.nejvetsi {{ font-size: 14pt; line-height: 22pt; --lh: 22pt; }}
.kp-pribeh.velke {{ font-size: 12.5pt; line-height: 19.5pt; --lh: 19.5pt; }}
.kp-foto img {{ display: block; width: 100%; max-height: 165mm; object-fit: cover; }}
.kp-foto > div {{ margin: 3mm {VNEJSI}mm 0 {VNITRNI}mm; }}
.kp-foto .vzpominka {{ margin: 17mm 0 0; padding: 0; border: 0; }}
.kp-foto .vzpominka p {{ font: italic 300 21pt/31pt KText, serif; hyphens: none; }}
.kp-linie {{ position: absolute; left: {VNITRNI}mm; right: {VNEJSI}mm; bottom: 16mm; }}
.kp-linie .linie-pr {{ margin: 0; width: auto; }}
.kp-kresba {{ position: absolute; left: {VNEJSI}mm; bottom: {DOLE - 4}mm; }}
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
.kp-listina img {{ position: absolute; left: {VNEJSI - 6}mm; right: {VNITRNI - 6}mm; width: {W - VNEJSI - VNITRNI + 12}mm; max-height: 172mm; object-fit: contain; top: 48%; transform: translateY(-54%); }}
.kp-listina .kp-pop {{ position: absolute; left: {VNEJSI}mm; right: {VNITRNI + 30}mm; bottom: {DOLE - 4}mm; font: italic 300 14pt/21pt KText, serif; color: #E9E2D0; }}
.kp-clovek {{ font-size: 12pt; line-height: 18.5pt; --lh: 18.5pt; }}
.kp-dvojice .kp-rodice:first-child {{ margin-top: 0; padding-top: 0; border: 0; }}
.kp-dvojice {{ font-size: 13pt; line-height: 20pt; --lh: 20pt; }}
.kp-clovek.mensi {{ font-size: 11pt; line-height: 16.5pt; --lh: 16.5pt; }}
.kp-dvojice.stredni {{ font-size: 12pt; line-height: 18.5pt; --lh: 18.5pt; }} .kp-clovek.stredni:not(.kp-dvojice) {{ font-size: 11.5pt; line-height: 17.5pt; }}
.kp-dvojice .ziv-jm {{ font-size: 24pt; line-height: 29pt; }}
.kp-dvojice .kp-rodice + .kp-rodice .ziv-jm {{ font-size: 18pt; line-height: 23pt; }}
.kp-dum {{ background: #F4ECDA; }}
.kp-lupa {{ position: absolute; left: 50%; top: 32mm; width: 124mm; height: 124mm; margin-left: -62mm; border-radius: 50%; overflow: hidden; box-shadow: 0 0 0 .8pt #B0893C, 0 0 0 2.4mm #F4ECDA, 0 0 0 2.7mm #B0893C; }}
.kp-lupa img {{ display: block; width: 100%; height: 100%; object-fit: cover; }}
.kp-dum-t {{ position: absolute; top: 168mm; left: {VNEJSI + 8}mm; right: {VNITRNI + 8}mm; text-align: center; }}
.kp-dum-t h2 {{ font: 300 30pt/1.1 KText, serif; color: var(--rod); margin: 6mm 0 4mm; }}
.kp-dum-t h2 + p {{ font: 400 14pt/21pt KText, serif; hyphens: none; }}
.kp-bez .vineta {{ position: absolute; left: {VNEJSI - 4}mm; top: 38mm; width: 130mm; height: auto; }}
.kp-lead {{ font: italic 400 12pt/18pt KText, serif; color: var(--mut); text-indent: 0; max-width: 138mm; margin-top: 4mm; hyphens: none; }}
.kp-pisma {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; margin-top: 4mm; }} .kp-clovek > .pj {{ width: 90mm; margin-bottom: 5mm; }}
.kp-dve .kp-jedna {{ position: absolute; left: 50%; width: 84mm; margin: 0 0 0 -42mm; top: 20mm; }} .kp-dve .kp-jedna + .kp-jedna {{ top: 136mm; }}
.kp-dve {{ background: #16233F; }} .kp-dve img {{ height: 92mm; width: 100%; object-fit: cover; object-position: center 25%; }} .kp-dve figcaption {{ color: #E9E2D0; }}
.kp-kreslena {{ background: #F4ECDA; }}
.kp-kreslena svg {{ position: absolute; left: 50%; top: 46%; width: 120mm; height: auto; transform: translate(-50%, -50%); }}
.kp-vypravi.vpravo .kick, .kp-vypravi.vpravo blockquote, .kp-vypravi.vpravo .kp-kresba {{ left: {VNITRNI}mm; }}
.kp-vypravi.vpravo blockquote {{ right: {VNEJSI}mm; }}
.kp-clovek h2 {{ font: 300 38pt/1.05 KText, serif; margin: 2mm 0 1mm -.4mm; }}
.kp-roky {{ font: 400 12pt/18pt KText, serif; color: var(--rod); text-indent: 0; margin: 0 0 8mm; }}
.kp-rodice {{ margin-top: 10mm; padding-top: 6mm; border-top: .5pt solid var(--zlato); break-inside: avoid; }}
.kp-rodice .ziv-jm {{ margin: 1mm 0 2mm; }}
"""
