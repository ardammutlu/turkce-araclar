"""Sayıları Türkçe yazıya çevirme."""

import re
from decimal import ROUND_HALF_UP, Decimal

from .harf import kucuk_harf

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


def ondalik_yazi(sayi) -> str:
    """'3,5' -> 'üç virgül beş', '0,05' -> 'sıfır virgül sıfır beş'.

    Metinde Türkçe yazım okunur (1.250,5). Metnin sonundaki sıfırlar korunur: '2,50' ->
    'iki virgül elli'. Kesri olmayan sayı sayi_yazi gibi yazılır.
    """
    deger = _tutar(sayi)
    if not deger.is_finite():
        raise ValueError(f"sayı okunamadı: {sayi!r}")
    tam, _, kesir = format(abs(deger), "f").partition(".")
    if isinstance(sayi, float):
        kesir = kesir.rstrip("0")  # 3.0 -> üç
    yazi = sayi_yazi(int(tam))
    if kesir:
        sifirlar = len(kesir) - len(kesir.lstrip("0"))
        parcalar = ["sıfır"] * sifirlar
        if sifirlar < len(kesir):
            parcalar.append(sayi_yazi(int(kesir)))
        yazi += " virgül " + " ".join(parcalar)
    return f"eksi {yazi}" if deger < 0 else yazi


def ondalik_oku(metin: str) -> Decimal:
    """'üç virgül sıfır beş' -> Decimal('3.05'). ondalik_yazi'nin tersi."""
    if not isinstance(metin, str):
        raise TypeError(f"metin bekleniyordu: {metin!r}")
    tam, virgul, kesir = kucuk_harf(metin).strip().partition("virgül")
    eksi = tam.startswith("eksi")
    basamaklar = str(sayi_oku(tam.removeprefix("eksi")))
    if virgul:
        kalan = kesir.strip()
        if not kalan:
            raise ValueError(f"virgülden sonra sayı yok: {metin!r}")
        basamaklar += "."
        while kalan.startswith("sıfır"):
            basamaklar, kalan = basamaklar + "0", kalan.removeprefix("sıfır").lstrip()
        if kalan:
            sayi = sayi_oku(kalan)
            if sayi < 0:
                raise ValueError(f"sözcük sırası yanlış: {metin!r}")
            basamaklar += str(sayi)
    if basamaklar.startswith("-"):
        raise ValueError(f"sözcük sırası yanlış: {metin!r}")
    deger = Decimal(basamaklar)
    if eksi and not deger:
        raise ValueError(f"'eksi sıfır' denmez: {metin!r}")
    return -deger if eksi else deger


_SOZCUKLER = {"yüz": 100, "sıfır": 0, "eksi": -1}
_SOZCUKLER.update({s: i for i, s in enumerate(_BIRLER) if s})
_SOZCUKLER.update({s: i * 10 for i, s in enumerate(_ONLAR) if s})
_SOZCUKLER.update({s: 1000 ** i for i, s in enumerate(_BASAMAKLAR) if s})


def _parcala(metin: str) -> list:
    """Boşluklu ya da bitişik yazıyı sözcüklere ayırır: 'binikiyüz' -> ['bin', 'iki', 'yüz']."""
    sozcukler = []
    for parca in kucuk_harf(metin).split():
        while parca:
            aday = max((s for s in _SOZCUKLER if parca.startswith(s)), key=len, default=None)
            if aday is None:
                raise ValueError(f"sayı sözcüğü değil: {parca!r}")
            sozcukler.append(aday)
            parca = parca[len(aday):]
    return sozcukler


def _uclu_oku(sozcukler: list, metin: str) -> int:
    """['iki', 'yüz', 'otuz', 'dört'] -> 234; sayi_yazi'nin yazdığı sıra dışındakileri reddeder."""
    deger, i = 0, 0
    if sozcukler[:1] == ["yüz"]:
        deger, i = 100, 1
    elif sozcukler[1:2] == ["yüz"] and sozcukler[0] in _BIRLER:
        if sozcukler[0] == "bir":
            raise ValueError(f"'bir yüz' denmez, 'yüz' yazılır: {metin!r}")
        deger, i = _SOZCUKLER[sozcukler[0]] * 100, 2
    if i < len(sozcukler) and sozcukler[i] in _ONLAR:
        deger, i = deger + _SOZCUKLER[sozcukler[i]], i + 1
    if i < len(sozcukler) and sozcukler[i] in _BIRLER:
        deger, i = deger + _SOZCUKLER[sozcukler[i]], i + 1
    if i != len(sozcukler):
        raise ValueError(f"sözcük sırası yanlış: {metin!r}")
    return deger


def sayi_oku(metin: str) -> int:
    """'bin iki yüz otuz dört' -> 1234. sayi_yazi'nin tersi; bitişik yazıyı da okur."""
    if not isinstance(metin, str):
        raise TypeError(f"metin bekleniyordu: {metin!r}")
    sozcukler = _parcala(metin)
    isaret = 1
    if sozcukler[:1] == ["eksi"]:
        isaret, sozcukler = -1, sozcukler[1:]
    if not sozcukler:
        raise ValueError(f"sayı yok: {metin!r}")
    if sozcukler == ["sıfır"]:
        if isaret < 0:
            raise ValueError(f"'eksi sıfır' denmez: {metin!r}")
        return 0
    if "sıfır" in sozcukler or "eksi" in sozcukler:
        raise ValueError(f"sözcük sırası yanlış: {metin!r}")
    toplam, grup, son_basamak = 0, [], None
    for sozcuk in sozcukler + [None]:
        basamak = _SOZCUKLER[sozcuk] if sozcuk else 1
        if sozcuk is not None and basamak < 1000:
            grup.append(sozcuk)
            continue
        if son_basamak is not None and basamak >= son_basamak:
            raise ValueError(f"basamaklar büyükten küçüğe sıralanmalı: {metin!r}")
        deger = _uclu_oku(grup, metin)
        if basamak == 1000 and grup == ["bir"]:
            raise ValueError(f"'bir bin' denmez, 'bin' yazılır: {metin!r}")
        if not deger:
            if basamak == 1000:
                deger = 1  # "bin" tek başına bin demektir
            elif basamak > 1:
                raise ValueError(f"'{sozcuk}' önünde sayı olmalı: {metin!r}")
        toplam += deger * basamak
        grup, son_basamak = [], basamak
    return isaret * toplam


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


def ulestirme_sayi(sayi: int) -> str:
    """3 -> 'üçer', 6 -> 'altışar', 150 -> 'yüz ellişer' (birer, ikişer...).

    Bin, milyon gibi bir basamakla biten sayıda eki basamağın önündeki sayı alır:
    2000 -> 'ikişer bin', 5_000_000 -> 'beşer milyon'. Bin tek başına 'biner' olur.
    """
    sayi = _tam_sayi(sayi)
    if sayi < 1:
        raise ValueError("üleştirme sayısı en az bir olmalı")
    sozcukler = sayi_yazi(sayi).split()
    yer = len(sozcukler) - 1
    if yer and sozcukler[yer] in _BASAMAKLAR and sozcukler[yer - 1] not in _BASAMAKLAR:
        yer -= 1
    yazi = sozcukler[yer]
    if yazi == "dört":
        yazi = "dörd"  # dört -> dörder
    son_unlu = next(h for h in reversed(yazi) if h in _UNLULER)
    ek = "ar" if son_unlu in "aıou" else "er"
    sozcukler[yer] = yazi + ("ş" if yazi[-1] in _UNLULER else "") + ek
    return " ".join(sozcukler)


def sira_oku(metin: str) -> int:
    """'dördüncü' -> 4, 'yüz yirminci' -> 120. sira_sayi'nin tersi; bitişik yazıyı da okur."""
    if not isinstance(metin, str):
        raise TypeError(f"metin bekleniyordu: {metin!r}")
    yazi = kucuk_harf(metin).strip()
    if len(yazi) < 4 or yazi[-3:-1] != "nc" or yazi[-1] not in "ıiuü":
        raise ValueError(f"sıra sayısı değil: {metin!r}")
    govde = yazi[:-3]
    # 'altı-ncı' ünlüyle biter; 'bir-inci', 'dörd-üncü' araya dar ünlü alır.
    adaylar = [govde, govde[:-1], govde[:-2] + "t" if govde.endswith("dü") else None]
    for aday in filter(None, adaylar):
        try:
            sayi = sayi_oku(aday)
        except ValueError:
            continue
        if sayi >= 0 and sira_sayi(sayi).replace(" ", "") == yazi.replace(" ", ""):
            return sayi
    raise ValueError(f"sıra sayısı okunamadı: {metin!r}")


_BINLIK = re.compile(r"[+-]?\d{1,3}(?:\.\d{3})+(?:,\d+)?")


def _tutar(tutar) -> Decimal:
    """Tutarı Decimal'e çevirir; metinlerde Türkçe yazımı (1.250,50) da tanır."""
    if isinstance(tutar, bool):
        raise TypeError("tutar sayı olmalı")
    metin = str(tutar).strip()
    if isinstance(tutar, str):
        if _BINLIK.fullmatch(metin):  # 1.250 -> 1250: üçlü gruplarda nokta binlik ayırır
            metin = metin.replace(".", "")
        if re.fullmatch(r"[+-]?\d+,\d+", metin):
            metin = metin.replace(",", ".")
        if not re.fullmatch(r"[+-]?(\d+(\.\d*)?|\.\d+)", metin):
            raise ValueError(f"tutar okunamadı: {tutar!r}")
    return Decimal(metin)


def sayi_bicimle(sayi, basamak: int | None = None) -> str:
    """1234567.5 -> '1.234.567,5': binlikleri noktayla, kesri virgülle ayırır.

    basamak virgülden sonraki hane sayısıdır (yarısı yukarı yuvarlanır); verilmezse kesir
    olduğu gibi kalır. Metin verilirse Türkçe yazım da okunur: '1250,5' -> '1.250,5'.
    """
    deger = _tutar(sayi)
    if not deger.is_finite():
        raise ValueError(f"sayı okunamadı: {sayi!r}")
    if basamak is None:
        tam, _, kesir = format(abs(deger), "f").partition(".")
        if isinstance(sayi, float):
            kesir = kesir.rstrip("0")  # 3.0 -> 3
    else:
        if isinstance(basamak, bool) or not isinstance(basamak, int) or basamak < 0:
            raise ValueError(f"basamak sıfır ya da artı bir tam sayı olmalı: {basamak!r}")
        # quantize büyük sayılarda Decimal'in 28 hanelik sınırına takılır; tam sayıyla yuvarlanır.
        pay, payda = abs(deger).as_integer_ratio()
        birim = (2 * pay * 10 ** basamak + payda) // (2 * payda)
        haneler = str(birim).zfill(basamak + 1)
        ayrim = len(haneler) - basamak
        tam, kesir = haneler[:ayrim], haneler[ayrim:]
    yazi = f"{int(tam):,}".replace(",", ".") + (f",{kesir}" if kesir else "")
    return f"-{yazi}" if deger < 0 and yazi.strip("0,") else yazi


def para_yazi(tutar, bitisik: bool = False) -> str:
    """1250.5 -> 'bin iki yüz elli lira elli kuruş'. Kuruş yarısı yukarı yuvarlanır.

    Metin verilirse Türkçe yazım da okunur: '1.250,50', '12,5', '1.250' (bin iki yüz elli).
    """
    deger = _tutar(tutar).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    lira, kurus = divmod(int(abs(deger) * 100), 100)
    parcalar = ["eksi"] if deger < 0 else []
    if lira or not kurus:
        parcalar += [sayi_yazi(lira, bitisik), "lira"]
    if kurus:
        parcalar += [sayi_yazi(kurus, bitisik), "kuruş"]
    return " ".join(parcalar)


_PARA = re.compile(r"(eksi\s+)?(?:(\S.*?)\s*lira)?\s*(?:(\S.*?)\s*kuruş)?")


def para_oku(metin: str) -> Decimal:
    """'bin iki yüz elli lira elli kuruş' -> Decimal('1250.50'). para_yazi'nin tersi."""
    if not isinstance(metin, str):
        raise TypeError(f"metin bekleniyordu: {metin!r}")
    m = _PARA.fullmatch(kucuk_harf(metin).strip())
    if not m or not (m[2] or m[3]):
        raise ValueError(f"tutar okunamadı: {metin!r}")
    lira, kurus = (sayi_oku(parca) if parca else 0 for parca in (m[2], m[3]))
    if lira < 0 or not 0 <= kurus < 100:
        raise ValueError(f"tutar okunamadı: {metin!r}")
    toplam = Decimal(lira * 100 + kurus).scaleb(-2)
    if m[1] and not toplam:
        raise ValueError(f"'eksi sıfır' denmez: {metin!r}")
    return -toplam if m[1] else toplam
