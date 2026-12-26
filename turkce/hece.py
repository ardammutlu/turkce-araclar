"""Türkçe sözcükleri hecelere ayırma."""

from .harf import birlestir, kucuk_harf

UNLULER = "aeıioöuüâîû"
# Alıntı sözcüklerde birlikte sonraki heceye geçen ünsüz öbekleri: e-lek-trik, kon-trol.
# "kl", "pl" gibi öbekler eklenmez: Türkçe sözcükleri bozar (Türk-ler, Kırk-la-re-li).
OBEKLER = frozenset({"br", "dr", "fr", "gr", "kr", "pr", "tr"})


# Kesme işareti okunmaz, heceyi bölmez: Van'ın -> Va-n'ın.
KESMELER = "'’"


def hecele(sozcuk: str) -> list:
    """'kalem' -> ['ka', 'lem'], 'Türkiye' -> ['Tür', 'ki', 'ye'].

    Her hecede bir ünlü bulunur. İki ünlü arasındaki ünsüzlerden yalnızca sonuncusu
    sonraki heceye geçer: el-ma, türk-çe. Sözcük başındaki ünsüz öbekleri ilk hecede
    kalır: tra-fik. Üç ünsüzün son ikisi 'tr', 'pr' gibi bir öbekse ikisi birden
    geçer: e-lek-trik. Kesme işareti ünsüz sayılmaz: Muş'un -> Mu-ş'un. Ünlüsü olmayan girdi tek parça döner.
    """
    sozcuk = birlestir(sozcuk)
    kucuk = kucuk_harf(sozcuk)
    if len(kucuk) != len(sozcuk):  # harf sayısı değişen nadir karakterler için
        kucuk = "".join(kucuk_harf(h)[:1] or h for h in sozcuk)
    unluler = [i for i, h in enumerate(kucuk) if h in UNLULER]
    if not unluler:
        return [sozcuk] if sozcuk else []
    sinirlar = [0]
    for once, sonra in zip(unluler, unluler[1:]):
        ara = range(once + 1, sonra)
        # Tire gibi bir işaret sözcüğü böler; hece ondan sonra başlar.
        bolen = [i for i in ara if not kucuk[i].isalpha() and kucuk[i] not in KESMELER]
        unsuzler = [i for i in ara if kucuk[i].isalpha()]
        if bolen:
            sinirlar.append(bolen[-1] + 1)
        elif not unsuzler:
            sinirlar.append(sonra)
        elif len(unsuzler) >= 3 and kucuk[sonra - 2:sonra] in OBEKLER:
            sinirlar.append(sonra - 2)
        else:
            sinirlar.append(unsuzler[-1])
    sinirlar.append(len(sozcuk))
    return [sozcuk[a:b] for a, b in zip(sinirlar, sinirlar[1:])]
