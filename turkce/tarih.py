"""Tarihleri Türkçe yazıya çevirme."""

from datetime import date

from .harf import kucuk_harf
from .sayi import sayi_yazi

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
