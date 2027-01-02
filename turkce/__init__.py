"""Türkçe metin araçları: sayıyı yazıya çevirme, ek getirme, sıralama ve doğrulama."""

from .dogrula import iban_bicimle, iban_gecerli, tckn_gecerli, telefon_bicimle, telefon_gecerli, vkn_gecerli
from .ek import de_baglaci, ek, okunus, soru_eki
from .hece import hecele
from .harf import baslik, buyuk_harf, kucuk_harf, sira_anahtari, sirala, slug
from .sayi import ondalik_oku, ondalik_yazi, para_oku, para_yazi, sayi_bicimle, sayi_oku, sayi_yazi, sira_oku, sira_sayi, ulestirme_sayi
from .saat import saat_oku, saat_yazi, sure_yazi
from .tarih import tarih_araligi, tarih_oku, tarih_yazi

__version__ = "1.0.0"
__all__ = [
    "baslik", "buyuk_harf", "de_baglaci", "ek", "hecele", "iban_bicimle", "iban_gecerli", "kucuk_harf",
    "okunus", "ondalik_oku", "ondalik_yazi", "para_oku", "para_yazi", "saat_oku", "saat_yazi", "sayi_bicimle", "sayi_oku", "sayi_yazi", "sira_anahtari", "sira_oku", "sira_sayi", "sirala",
    "slug", "soru_eki", "sure_yazi", "tarih_araligi", "tarih_oku", "tarih_yazi", "tckn_gecerli", "telefon_bicimle", "telefon_gecerli", "ulestirme_sayi", "vkn_gecerli",
]
