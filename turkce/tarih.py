"""Tarihleri Türkçe yazıya çevirme ve Türkçe yazılmış tarihi okuma."""

import re
from datetime import date

from .harf import kucuk_harf
from .sayi import sayi_oku, sayi_yazi

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
         "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def tarih_yazi(tarih: date, uzun: bool = False, gun_adi: bool = True) -> str:
    """date(2026, 12, 16) -> '16 Aralık 2026 Çarşamba'.

    uzun=True ile sayılar da yazıya çevrilir: 'on altı aralık iki bin yirmi altı çarşamba'.
    """
    if not isinstance(tarih, date):
        raise TypeError(f"date bekleniyordu: {tarih!r}")
    ay = AYLAR[tarih.month - 1]
    parcalar = [str(tarih.day), ay, str(tarih.year)]
    if uzun:
        parcalar = [sayi_yazi(tarih.day), kucuk_harf(ay), sayi_yazi(tarih.year)]
    if gun_adi:
        gun = GUNLER[tarih.weekday()]
        parcalar.append(kucuk_harf(gun) if uzun else gun)
    return " ".join(parcalar)


def tarih_araligi(baslangic: date, bitis: date) -> str:
    """İki tarihin arasını ortak ay ve yılı yinelemeden yazar: '13-20 Aralık 2026'.

    Aylar farklıysa '30 Kasım - 2 Aralık 2026', yıllar farklıysa '30 Aralık 2026 - 2 Ocak 2027'.
    """
    son = tarih_yazi(bitis, gun_adi=False)
    ilk = tarih_yazi(baslangic, gun_adi=False)
    a, b = [(t.year, t.month, t.day) for t in (baslangic, bitis)]  # date ile datetime karşılaştırılamaz
    if a > b:
        raise ValueError(f"başlangıç bitişten sonra: {ilk} - {son}")
    if a == b:
        return son
    if a[:2] == b[:2]:
        return f"{baslangic.day}-{son}"
    if a[0] == b[0]:
        ilk = ilk.rsplit(" ", 1)[0]
    return f"{ilk} - {son}"


_AY_SIRASI = {kucuk_harf(ay): i for i, ay in enumerate(AYLAR, 1)}
_GUN_SIRASI = {kucuk_harf(gun): i for i, gun in enumerate(GUNLER)}


def _sayi(sozcukler: list) -> int:
    metin = " ".join(sozcukler)
    return int(metin) if re.fullmatch(r"[0-9]+", metin) else sayi_oku(metin)


def tarih_oku(metin: str) -> date:
    """'16 Aralık 2026 Çarşamba' -> date(2026, 12, 16). tarih_yazi'nin tersi.

    Sayıları yazıyla yazılmış tarihi ('on altı aralık iki bin yirmi altı') ve rakamla
    gün-ay-yıl ('16.12.2026', '16/12/2026') ya da yıl-ay-gün ('2026-12-16') sırasını da
    okur. Gün adı verilmişse tarihle tutması gerekir.
    """
    if not isinstance(metin, str):
        raise TypeError(f"metin bekleniyordu: {metin!r}")
    sozcukler = kucuk_harf(metin).split()
    gun_adi = _GUN_SIRASI.get(sozcukler[-1]) if sozcukler else None
    if gun_adi is not None:
        sozcukler.pop()
    ay_yeri = next((i for i, s in enumerate(sozcukler) if s in _AY_SIRASI), None)
    if ay_yeri is not None:
        try:
            gun, yil = _sayi(sozcukler[:ay_yeri]), _sayi(sozcukler[ay_yeri + 1:])
        except ValueError:
            raise ValueError(f"tarih okunamadı: {metin!r}") from None
        ay = _AY_SIRASI[sozcukler[ay_yeri]]
    else:
        yazi = " ".join(sozcukler)
        if m := re.fullmatch(r"([0-9]{1,2})([./-])([0-9]{1,2})\2([0-9]{4})", yazi):
            gun, ay, yil = int(m[1]), int(m[3]), int(m[4])
        elif m := re.fullmatch(r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})", yazi):
            yil, ay, gun = int(m[1]), int(m[2]), int(m[3])
        else:
            raise ValueError(f"tarih okunamadı: {metin!r}")
    try:
        tarih = date(yil, ay, gun)
    except (ValueError, OverflowError):
        raise ValueError(f"takvimde böyle bir gün yok: {metin!r}") from None
    if gun_adi is not None and tarih.weekday() != gun_adi:
        raise ValueError(f"{tarih_yazi(tarih, gun_adi=False)} {GUNLER[tarih.weekday()]} günüdür: {metin!r}")
    return tarih
