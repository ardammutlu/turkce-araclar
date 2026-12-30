"""T.C. kimlik numarası, vergi kimlik numarası, IBAN sağlama (checksum) ve telefon numarası denetimi."""

import re


def tckn_gecerli(numara) -> bool:
    """11 haneli T.C. kimlik numarasının son iki hanesinin kurala uyup uymadığını denetler.

    Yalnızca biçimi denetler; numaranın gerçekten birine ait olduğunu göstermez.
    """
    s = str(numara).strip()
    if not re.fullmatch(r"[1-9]\d{10}", s):
        return False
    h = [int(c) for c in s]
    onuncu = (sum(h[0:9:2]) * 7 - sum(h[1:8:2])) % 10
    return h[9] == onuncu and h[10] == sum(h[:10]) % 10


def vkn_gecerli(numara) -> bool:
    """10 haneli vergi kimlik numarasının son hanesinin kurala uyup uymadığını denetler.

    Yalnızca biçimi denetler; numaranın gerçekten bir mükellefe ait olduğunu göstermez.
    Başında sıfır olabildiği için numara metin olarak verilmelidir.
    """
    s = str(numara).strip()
    if not re.fullmatch(r"[0-9]{10}", s) or s == "0" * 10:
        return False
    toplam = 0
    for sira, hane in enumerate(s[:9]):
        kuvvet = 9 - sira
        ara = (int(hane) + kuvvet) % 10
        # 9'un 9'a bölümünden kalan 0 değil 9 sayılır.
        toplam += 9 if ara == 9 else ara * 2 ** kuvvet % 9
    return int(s[9]) == -toplam % 10


def _sade_iban(iban: str) -> str:
    return re.sub(r"\s+", "", str(iban)).upper()


def iban_gecerli(iban: str) -> bool:
    """IBAN'ı uzunluk ve mod-97 kuralıyla denetler. TR IBAN'ı 26 karakter olmalıdır."""
    s = _sade_iban(iban)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{11,30}", s):
        return False
    if s.startswith("TR") and not re.fullmatch(r"TR\d{24}", s):
        return False
    yeniden = s[4:] + s[:4]
    return int("".join(str(int(c, 36)) for c in yeniden)) % 97 == 1


def iban_bicimle(iban: str) -> str:
    """'TR330006100519786457841326' -> 'TR33 0006 1005 1978 6457 8413 26'."""
    s = _sade_iban(iban)
    return " ".join(s[i:i + 4] for i in range(0, len(s), 4))


def _sade_telefon(numara) -> str | None:
    """Numaranın başındaki 0, +90 ya da 0090 atılmış 10 hanesi; Türkiye numarası değilse None."""
    s = str(numara).strip()
    if not re.fullmatch(r"\+?[0-9 ()./-]+", s):
        return None
    m = re.fullmatch(r"(?:\+90|0090|90|0)?([2-58][0-9]{9})", re.sub(r"[^0-9+]", "", s))
    return m[1] if m else None


def telefon_gecerli(numara) -> bool:
    """Türkiye telefon numarasının biçimini denetler: '0532 123 45 67', '+90 (212) 123 45 67'.

    Yalnızca hane sayısına ve alan kodunun ilk hanesine bakar (2-4 sabit, 5 cep, 8 özel
    hizmet); hattın gerçekten kullanıldığını göstermez. 112 ve 444'lü kısa numaralar girmez.
    """
    return _sade_telefon(numara) is not None


def telefon_bicimle(numara, uluslararasi: bool = False) -> str:
    """'+905321234567' -> '0532 123 45 67', uluslararasi=True ile '+90 532 123 45 67'."""
    s = _sade_telefon(numara)
    if s is None:
        raise ValueError(f"Türkiye telefon numarası değil: {numara!r}")
    return f"{'+90 ' if uluslararasi else '0'}{s[:3]} {s[3:6]} {s[6:8]} {s[8:]}"
