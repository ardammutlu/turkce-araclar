"""Saatleri ve süreleri Türkçe yazıya çevirme, Türkçe söylenmiş saati okuma."""

import re
from datetime import datetime, time, timedelta
from functools import lru_cache

from .ek import ek
from .harf import kucuk_harf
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


_BIRIMLER = (("gün", 86400), ("saat", 3600), ("dakika", 60), ("saniye", 1))


def sure_yazi(sure, uzun: bool = False, en_fazla: int | None = None) -> str:
    """Süreyi yazar: timedelta(hours=2, minutes=15) ya da 8100 (saniye) -> '2 saat 15 dakika'.

    Sıfır olan birimler atlanır, saniyenin kesri atılır. uzun=True sayıları da yazıyla yazar:
    'iki saat on beş dakika'. en_fazla en büyük kaç birimin yazılacağını sınırlar; kalanı
    yuvarlanmaz, atılır: en_fazla=1 ile '2 saat'.
    """
    if isinstance(sure, timedelta):
        saniye = sure // timedelta(seconds=1)
    elif isinstance(sure, int) and not isinstance(sure, bool):
        saniye = sure
    else:
        raise TypeError(f"timedelta ya da tam sayı saniye bekleniyordu: {sure!r}")
    if saniye < 0:
        raise ValueError(f"süre eksi olamaz: {sure!r}")
    if en_fazla is not None and en_fazla < 1:
        raise ValueError(f"en az bir birim yazılmalı: {en_fazla!r}")
    parcalar = []
    for ad, uzunluk in _BIRIMLER:
        adet, saniye = divmod(saniye, uzunluk)
        if adet:
            parcalar.append(f"{sayi_yazi(adet) if uzun else adet} {ad}")
    if not parcalar:
        return "sıfır saniye" if uzun else "0 saniye"
    return " ".join(parcalar[:en_fazla])


@lru_cache(maxsize=1)
def _soylenisler() -> dict:
    """saat_yazi'nin üretebildiği her söyleniş -> saat. Okuma bu yüzden yazmanın tam tersidir."""
    # Konuşmadaki saat 1-12 arasıdır: "yarım" 12:30, "bire beş var" 12:55.
    konusma = {_soyle(s, d): time(s, d) for s in range(1, 13) for d in range(60)}
    return konusma | {saat_yazi(time(s, d)): time(s, d) for s in range(24) for d in range(60)}


def saat_oku(metin: str, ogleden_sonra: bool = False) -> time:
    """'on dört otuz' -> time(14, 30), 'üçe çeyrek var' -> time(2, 45). saat_yazi'nin tersi.

    'geçe' ve 'kala' biçimlerini, baştaki 'saat' sözcüğünü ve rakamla yazılmışı ('14:30')
    da okur. Konuşmadaki söyleyiş sabahı akşamdan ayırmaz; ogleden_sonra=True, 12'den
    küçük saatleri öğleden sonraya taşır: 'üçe çeyrek var' -> time(14, 45).
    """
    if not isinstance(metin, str):
        raise TypeError(f"metin bekleniyordu: {metin!r}")
    sozcukler = kucuk_harf(metin).split()
    if sozcukler[:1] == ["saat"]:
        sozcukler = sozcukler[1:]
    if sozcukler:
        sozcukler[-1] = {"geçe": "geçiyor", "kala": "var"}.get(sozcukler[-1], sozcukler[-1])
    yazi = " ".join(sozcukler)
    if re.fullmatch(r"[0-9]{1,2}[:.][0-9]{2}", yazi):
        yazi = saat_yazi(yazi)
    saat = _soylenisler().get(yazi)
    if saat is None:
        raise ValueError(f"saat okunamadı: {metin!r}")
    if ogleden_sonra and saat.hour < 12:
        saat = saat.replace(hour=saat.hour + 12)
    return saat
