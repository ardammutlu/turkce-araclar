"""Özel adlara, sayılara ve kısaltmalara ünlü uyumuna uygun hal eki getirme."""

import re

from .harf import kucuk_harf
from .sayi import sayi_yazi

UNLULER = "aeıioöuü"
KALIN = "aıou"
SERT = "fstkçşhp"  # fıstıkçı şahap
_INCELT = {"a": "e", "ı": "i", "o": "ö", "u": "ü"}
_DAR = {"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}

HARF_ADLARI = {
    "a": "a", "b": "be", "c": "ce", "ç": "çe", "d": "de", "e": "e", "f": "fe",
    "g": "ge", "ğ": "yumuşak ge", "h": "he", "ı": "ı", "i": "i", "j": "je",
    "k": "ke", "l": "le", "m": "me", "n": "ne", "o": "o", "ö": "ö", "p": "pe",
    "q": "kü", "r": "re", "s": "se", "ş": "şe", "t": "te", "u": "u", "ü": "ü",
    "v": "ve", "w": "dabılyu", "x": "iks", "y": "ye", "z": "ze",
}

# Son ünlüsü kalın olduğu halde ince ek alan sözcükler (Kemal'e, saate, rolü).
INCE_ISTISNALAR = frozenset({
    "alkol", "bilal", "celal", "cemal", "festival", "gol", "hal", "hayal",
    "hilal", "ideal", "kabul", "kemal", "kontrol", "meşgul", "nihal",
    "petrol", "protokol", "rol", "saat", "sembol", "usul",
})

EKLER = {
    "bulunma": ("de", "da", "te", "ta"),
    "ayrılma": ("den", "dan", "ten", "tan"),
    "yönelme": ("e", "a", "ye", "ya"),
    "belirtme": ("i", "ı", "u", "ü", "yi", "yı", "yu", "yü"),
    "ilgi": ("in", "ın", "un", "ün", "nin", "nın", "nun", "nün"),
    "vasıta": ("le", "la", "yle", "yla", "ile"),
    "çoğul": ("ler", "lar"),
    "sıra": ("inci", "ıncı", "uncu", "üncü", "nci", "ncı", "ncu", "ncü"),
}
_EK_ADI = {yazilis: ad for ad, yazilislar in EKLER.items() for yazilis in (ad, *yazilislar)}
_SAYI = re.compile(r"^-?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?$")


def okunus(sozcuk: str, kisaltma: bool | None = None) -> str:
    """Ekin uyacağı okunuşu verir: '2023' -> 'yirmi üç', 'TDK' -> 'ke'.

    kisaltma None ise büyük harfli ve ünlüsüz yazılış (TBMM, CHP) harf harf okunur.
    """
    sozcuk = sozcuk.strip()
    m = _SAYI.match(sozcuk)
    if m:
        tam, kesir = m.groups()
        return sayi_yazi(int(kesir) if kesir else int(tam.replace(".", "")))
    harfler = [h for h in kucuk_harf(sozcuk) if h.isalpha()]
    if not harfler:
        raise ValueError(f"okunamayan sözcük: {sozcuk!r}")
    if kisaltma is None:
        kisaltma = sozcuk.isupper() and (len(harfler) == 1 or not any(h in UNLULER for h in harfler))
    if kisaltma:
        return HARF_ADLARI.get(harfler[-1], harfler[-1])
    return "".join(harfler)


def ek(sozcuk: str, tur: str, kisaltma: bool | None = None, kesme: bool = True) -> str:
    """Sözcüğe hal ekini getirir: ek('İstanbul', 'de') -> "İstanbul'da".

    tur bir ekin yazılışı ('de', 'e', 'i', 'in', 'den', 'le', 'ler') ya da adıdır
    ('bulunma', 'yönelme' ...). 'inci' ya da 'sıra', rakamla sıra sayısı yazar
    (15'inci). Özel adlar, sayılar ve kısaltmalar içindir: cins
    adlardaki ünsüz yumuşaması (kitap -> kitabı) yapılmaz.
    """
    ad = _EK_ADI.get(kucuk_harf(tur).strip())
    if ad is None:
        raise ValueError(f"bilinmeyen ek: {tur!r}")
    okunan = okunus(sozcuk, kisaltma)
    unlu = next((h for h in reversed(okunan) if h in UNLULER), "e")
    son_sozcuk = kucuk_harf(sozcuk).split()[-1] if sozcuk.split() else ""
    if son_sozcuk in INCE_ISTISNALAR:
        unlu = _INCELT.get(unlu, unlu)
    genis = "a" if unlu in KALIN else "e"
    dar = _DAR[unlu]
    unluyle_biter = okunan[-1] in UNLULER
    d = "t" if okunan[-1] in SERT else "d"
    kaynastirma = {"yönelme": "y", "belirtme": "y", "vasıta": "y", "ilgi": "n"}.get(ad, "")
    ekler = {
        "bulunma": d + genis,
        "ayrılma": d + genis + "n",
        "yönelme": genis,
        "belirtme": dar,
        "ilgi": dar + "n",
        "vasıta": "l" + genis,
        "çoğul": "l" + genis + "r",
        "sıra": ("" if unluyle_biter else dar) + "nc" + dar,  # 2'nci, 3'üncü
    }
    son_ek = (kaynastirma if unluyle_biter else "") + ekler[ad]
    return sozcuk.strip() + ("'" if kesme else "") + son_ek
