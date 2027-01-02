"""Türkçeye uygun büyük/küçük harf, başlık, sıralama ve slug işlemleri."""

import re
import unicodedata

ALFABE = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"
_SIRA = {harf: i for i, harf in enumerate(ALFABE)}
_ASCII = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def birlestir(metin: str) -> str:
    """Harf ve işareti ayrı duran yazımı (s + ¸) tek karaktere (ş) çevirir.

    macOS dosya adları ve bazı PDF'ler Türkçe harfleri böyle verir; ekranda aynı görünür.
    """
    return unicodedata.normalize("NFC", metin)


def kucuk_harf(metin: str) -> str:
    """'I' harfini 'ı', 'İ' harfini 'i' yaparak küçültür."""
    return birlestir(metin).replace("I", "ı").replace("İ", "i").lower()


def buyuk_harf(metin: str) -> str:
    """'i' harfini 'İ', 'ı' harfini 'I' yaparak büyütür."""
    return birlestir(metin).replace("i", "İ").replace("ı", "I").upper()


def _bas_harfi_buyut(m: re.Match) -> str:
    sozcuk = kucuk_harf(m.group(0))
    for i, harf in enumerate(sozcuk):
        if harf.isalpha():
            return sozcuk[:i] + buyuk_harf(harf) + sozcuk[i + 1:]
    return sozcuk


# Kitap, film ve yazı adlarında küçük harfle yazılan bağlaçlar ve soru eki (TDK yazım kuralı).
KUCUK_KALANLAR = frozenset({
    "ve", "ile", "ya", "veya", "yahut", "ki", "da", "de", "mı", "mi", "mu", "mü",
})


def baslik(metin: str, baglac_kucuk: bool = False) -> str:
    """Her sözcüğün ilk harfini büyütür. Kesme işaretinden sonrası küçük kalır.

    baglac_kucuk=True kitap ve film adlarındaki kuralı uygular: ilk sözcük dışındaki
    bağlaçlar ve soru eki küçük kalır: 'suç ve ceza' -> 'Suç ve Ceza'.
    """
    ilk = True

    def degistir(m: re.Match) -> str:
        nonlocal ilk
        sozcuk = kucuk_harf(m.group(0))
        if not any(h.isalpha() for h in sozcuk):
            return sozcuk  # baştaki tire ya da sayı ilk sözcük sayılmaz
        kucuk_kalir = baglac_kucuk and not ilk and sozcuk.strip(".,;:!?…\"'’”()") in KUCUK_KALANLAR
        # Alt başlık yeni bir başlangıçtır: "Nutuk: Ve Sonrası".
        ilk = sozcuk.endswith((":", ".", "!", "?"))
        return sozcuk if kucuk_kalir else _bas_harfi_buyut(m)

    return re.sub(r"\S+", degistir, metin)


def _harf_sirasi(harf: str) -> tuple:
    if harf in _SIRA:
        return (1, _SIRA[harf], 0)
    taban = unicodedata.normalize("NFKD", harf)[0]
    if taban in _SIRA:
        return (1, _SIRA[taban], 1)
    return (0, ord(harf), 0)


def sira_anahtari(metin: str) -> tuple:
    """sorted(..., key=sira_anahtari) ile Türk alfabesine göre sıralar."""
    return (tuple(_harf_sirasi(h) for h in kucuk_harf(metin)), metin)


def sirala(ogeler, ters: bool = False) -> list:
    """Metinleri Türk alfabesi sırasına (c, ç, d ... ı, i ... s, ş ...) dizer."""
    return sorted(ogeler, key=sira_anahtari, reverse=ters)


def slug(metin: str, ayrac: str = "-") -> str:
    """Metni adres çubuğuna uygun hale getirir: 'Çok Güzel Şehir' -> 'cok-guzel-sehir'."""
    metin = kucuk_harf(metin).translate(_ASCII)
    metin = unicodedata.normalize("NFKD", metin)
    metin = "".join(h for h in metin if not unicodedata.combining(h))
    return re.sub(r"[^a-z0-9]+", ayrac, metin).strip(ayrac)
