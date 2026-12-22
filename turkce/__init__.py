"""Türkçe metin araçları: sayıyı yazıya çevirme, ek getirme, sıralama ve doğrulama."""

from .dogrula import iban_bicimle, iban_gecerli, tckn_gecerli
from .ek import ek, okunus
from .hece import hecele
from .harf import baslik, buyuk_harf, kucuk_harf, sira_anahtari, sirala, slug
from .sayi import para_oku, para_yazi, sayi_oku, sayi_yazi, sira_oku, sira_sayi
from .saat import saat_yazi
from .tarih import tarih_yazi

__version__ = "1.0.0"
__all__ = [
    "baslik", "buyuk_harf", "ek", "hecele", "iban_bicimle", "iban_gecerli", "kucuk_harf",
    "okunus", "para_oku", "para_yazi", "saat_yazi", "sayi_oku", "sayi_yazi", "sira_anahtari", "sira_oku", "sira_sayi", "sirala",
    "slug", "tarih_yazi", "tckn_gecerli",
]
