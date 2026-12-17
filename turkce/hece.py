"""Türkçe sözcükleri hecelere ayırma."""

from .harf import kucuk_harf

UNLULER = "aeıioöuüâîû"
# Alıntı sözcüklerde birlikte sonraki heceye geçen ünsüz öbekleri: e-lek-trik, kon-trol.
# "kl", "pl" gibi öbekler eklenmez: Türkçe sözcükleri bozar (Türk-ler, Kırk-la-re-li).
OBEKLER = frozenset({"br", "dr", "fr", "gr", "kr", "pr", "tr"})


def hecele(sozcuk: str) -> list:
    """'kalem' -> ['ka', 'lem'], 'Türkiye' -> ['Tür', 'ki', 'ye'].

    Her hecede bir ünlü bulunur. İki ünlü arasındaki ünsüzlerden yalnızca sonuncusu
    sonraki heceye geçer: el-ma, türk-çe. Sözcük başındaki ünsüz öbekleri ilk hecede
    kalır: tra-fik. Üç ünsüzün son ikisi 'tr', 'pr' gibi bir öbekse ikisi birden
    geçer: e-lek-trik. Ünlüsü olmayan girdi tek parça döner.
    """
    kucuk = kucuk_harf(sozcuk)
    if len(kucuk) != len(sozcuk):  # harf sayısı değişen nadir karakterler için
        kucuk = "".join(kucuk_harf(h)[:1] or h for h in sozcuk)
    unluler = [i for i, h in enumerate(kucuk) if h in UNLULER]
    if not unluler:
        return [sozcuk] if sozcuk else []
    sinirlar = [0]
    for once, sonra in zip(unluler, unluler[1:]):
        unsuz = sonra - once - 1
        if unsuz == 0:
            sinirlar.append(sonra)
        elif unsuz >= 3 and kucuk[sonra - 2:sonra] in OBEKLER:
            sinirlar.append(sonra - 2)
        else:
            sinirlar.append(sonra - 1)
    sinirlar.append(len(sozcuk))
    return [sozcuk[a:b] for a, b in zip(sinirlar, sinirlar[1:])]
