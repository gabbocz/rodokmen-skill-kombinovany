"""Hlas u vzpomínky (vzpominky.json, pole „zvuk“): nahrávka v zvuk/, na webu vždy vedle psaného textu.

Délka se čte ze souboru samotného (bez ffmpeg), protože přehrávač na webu nic nestahuje, dokud se nestiskne tlačítko.
Soubor, ze kterého délku přečíst nejde, se za mp3 ani m4a nepovažuje a na web nejde.
"""
import os
import struct

LIMIT = 10 * 1024 * 1024
PRIPONY = (".mp3", ".m4a")
KBPS = {1: (32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),     # MPEG 1, vrstva III
        2: (8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}         # MPEG 2 a 2.5
HZ = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}


def _mp3(data):
    i = 0
    if data[:3] == b"ID3" and len(data) > 10:
        i = 10 + (data[6] << 21 | data[7] << 14 | data[8] << 7 | data[9])
    sekundy, ramce = 0.0, 0
    while i + 4 <= len(data):
        h = struct.unpack(">I", data[i:i + 4])[0]
        verze, vrstva, br, sr = h >> 19 & 3, h >> 17 & 3, h >> 12 & 15, h >> 10 & 3
        if h >> 21 != 0x7FF or verze == 1 or vrstva != 1 or br in (0, 15) or sr == 3:
            i += 1
            continue
        hz, vzorky = HZ[verze][sr], 1152 if verze == 3 else 576
        delka = vzorky // 8 * KBPS[1 if verze == 3 else 2][br - 1] * 1000 // hz + (h >> 9 & 1)
        sekundy += vzorky / hz
        ramce += 1
        i += delka
    return sekundy if ramce >= 3 else None


def _m4a(data):
    if data[4:8] != b"ftyp":
        return None
    i = data.find(b"mvhd")
    if i < 0:
        return None
    try:
        if data[i + 4] == 1:
            meritko, trvani = struct.unpack(">IQ", data[i + 24:i + 36])
        else:
            meritko, trvani = struct.unpack(">II", data[i + 16:i + 24])
    except (struct.error, IndexError):
        return None
    return trvani / meritko if meritko and trvani else None


def over(slozka, jmeno):
    """(délka v sekundách, None), nebo (None, proč nahrávka na web nejde)."""
    if not isinstance(jmeno, str) or not jmeno or jmeno != os.path.basename(jmeno.replace("\\", "/")):
        return None, "zvuk musí být jen jméno souboru ze složky zvuk/"
    pripona = os.path.splitext(jmeno)[1].lower()
    if pripona not in PRIPONY:
        return None, f"zvuk/{jmeno}: web umí jen mp3 a m4a"
    cesta = os.path.join(slozka, jmeno)
    if not os.path.isfile(cesta):
        return None, f"zvuk/{jmeno}: soubor chybí"
    if os.path.getsize(cesta) > LIMIT:
        return None, f"zvuk/{jmeno}: má přes 10 MB, zkrať nebo víc zkomprimuj"
    with open(cesta, "rb") as f:
        data = f.read()
    sekundy = (_mp3 if pripona == ".mp3" else _m4a)(data)
    if sekundy is None:
        return None, f"zvuk/{jmeno}: obsah není {pripona[1:]}"
    return max(1, round(sekundy)), None
