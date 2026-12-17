"""Saatleri Türkçe yazıya çevirme."""

import re
from datetime import datetime, time

from .sayi import sayi_yazi


def saat_yazi(saat) -> str:
    """'14:30' -> 'on dört otuz', '09:05' -> 'dokuz sıfır beş', '07:00' -> 'yedi'.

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
    parcalar = [sayi_yazi(s)]
    if d:
        parcalar += ["sıfır", sayi_yazi(d)] if d < 10 else [sayi_yazi(d)]
    return " ".join(parcalar)
