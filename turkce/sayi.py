"""Sayıları Türkçe yazıya çevirme."""

from decimal import ROUND_HALF_UP, Decimal

_BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
_ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
_BASAMAKLAR = ["", "bin", "milyon", "milyar", "trilyon", "katrilyon", "kentilyon"]
_UNLULER = "aeıioöuü"
_DAR = {"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}


def _tam_sayi(sayi) -> int:
    if isinstance(sayi, bool) or not isinstance(sayi, int):
        raise TypeError(f"tam sayı bekleniyordu: {sayi!r}")
    return sayi


def _uclu(n: int) -> list:
    yuz, kalan = divmod(n, 100)
    on, bir = divmod(kalan, 10)
    sozcukler = []
    if yuz:
        if yuz > 1:
            sozcukler.append(_BIRLER[yuz])
        sozcukler.append("yüz")
    if on:
        sozcukler.append(_ONLAR[on])
    if bir:
        sozcukler.append(_BIRLER[bir])
    return sozcukler


def sayi_yazi(sayi: int, bitisik: bool = False) -> str:
    """1234 -> 'bin iki yüz otuz dört'. bitisik=True ile çeklerdeki gibi boşluksuz yazar."""
    sayi = _tam_sayi(sayi)
    if sayi == 0:
        return "sıfır"
    if abs(sayi) >= 1000 ** len(_BASAMAKLAR):
        raise ValueError("sayı çok büyük")
    sozcukler = ["eksi"] if sayi < 0 else []
    kalan = abs(sayi)
    gruplar = []
    while kalan:
        kalan, grup = divmod(kalan, 1000)
        gruplar.append(grup)
    for basamak in range(len(gruplar) - 1, -1, -1):
        grup = gruplar[basamak]
        if not grup:
            continue
        if not (basamak == 1 and grup == 1):  # "bir bin" denmez
            sozcukler += _uclu(grup)
        if basamak:
            sozcukler.append(_BASAMAKLAR[basamak])
    return ("" if bitisik else " ").join(sozcukler)


def sira_sayi(sayi: int) -> str:
    """3 -> 'üçüncü', 40 -> 'kırkıncı'."""
    sayi = _tam_sayi(sayi)
    if sayi < 0:
        raise ValueError("sıra sayısı eksi olamaz")
    yazi = sayi_yazi(sayi)
    if yazi.endswith("dört"):
        yazi = yazi[:-1] + "d"  # dört -> dördüncü
    son_unlu = next(h for h in reversed(yazi) if h in _UNLULER)
    dar = _DAR[son_unlu]
    if yazi[-1] in _UNLULER:
        return yazi + "nc" + dar
    return yazi + dar + "nc" + dar


def para_yazi(tutar, bitisik: bool = False) -> str:
    """1250.5 -> 'bin iki yüz elli lira elli kuruş'. Kuruş yarısı yukarı yuvarlanır."""
    if isinstance(tutar, bool):
        raise TypeError("tutar sayı olmalı")
    deger = Decimal(str(tutar)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    lira, kurus = divmod(int(abs(deger) * 100), 100)
    parcalar = ["eksi"] if deger < 0 else []
    if lira or not kurus:
        parcalar += [sayi_yazi(lira, bitisik), "lira"]
    if kurus:
        parcalar += [sayi_yazi(kurus, bitisik), "kuruş"]
    return " ".join(parcalar)
