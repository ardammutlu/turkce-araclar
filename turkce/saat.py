"""Saatleri Türkçe yazıya çevirme."""

import re
from datetime import datetime, time

from .ek import ek
from .sayi import sayi_yazi


def _soyle(s: int, d: int) -> str:
    """Saatin günlük konuşmadaki söylenişi (12 saatlik): 14:45 -> 'üçe çeyrek var'."""
    saat = sayi_yazi(s % 12 or 12)
    if d == 0:
        return saat
    if d == 30:
        return "yarım" if s % 12 == 0 else f"{saat} buçuk"
    dakika = "çeyrek" if d in (15, 45) else sayi_yazi(min(d, 60 - d))
    if d < 30:
        return f"{ek(saat, 'i', kesme=False)} {dakika} geçiyor"
    sonraki = sayi_yazi((s + 1) % 12 or 12)
    return f"{ek(sonraki, 'e', kesme=False)} {dakika} var"


def saat_yazi(saat, konusma: bool = False) -> str:
    """'14:30' -> 'on dört otuz', '09:05' -> 'dokuz sıfır beş', '07:00' -> 'yedi'.

    konusma=True günlük konuşmadaki gibi söyler: 'iki buçuk', 'dokuzu beş geçiyor',
    'üçe çeyrek var'. Bu söyleyiş 12 saatliktir, sabahı akşamdan ayırmaz.
    saat 'SS:DD' biçiminde bir metin, datetime.time ya da datetime olabilir.
    """
    if isinstance(saat, (time, datetime)):
        s, d = saat.hour, saat.minute
    elif isinstance(saat, str) and (m := re.fullmatch(r"\s*(\d{1,2})[:.](\d{2})\s*", saat)):
        s, d = int(m.group(1)), int(m.group(2))
    else:
        raise ValueError(f"saat 'SS:DD' biçiminde olmalı: {saat!r}")
    if not (0 <= s <= 23 and 0 <= d <= 59):
        raise ValueError(f"geçersiz saat: {saat!r}")
    if konusma:
        return _soyle(s, d)
    parcalar = [sayi_yazi(s)]
    if d:
        parcalar += ["sıfır", sayi_yazi(d)] if d < 10 else [sayi_yazi(d)]
    return " ".join(parcalar)
