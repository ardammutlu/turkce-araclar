"""Özel adlara, sayılara ve kısaltmalara ünlü uyumuna uygun hal eki getirme."""

import re

from .harf import birlestir, kucuk_harf
from .hece import hecele
from .sayi import sayi_yazi

UNLULER = "aeıioöuüâîû"
_SAPKASIZ = str.maketrans("âîû", "aiu")  # ekin uyumunda şapkalı ünlü şapkasızı gibidir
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

# Küçük harfli birim kısaltmaları harf harf değil, kısalttıkları sözcük gibi okunur: 5 km'ye, 3 kg'dan.
BIRIMLER = {
    "mm": "milimetre", "cm": "santimetre", "m": "metre", "km": "kilometre",
    "mg": "miligram", "g": "gram", "gr": "gram", "kg": "kilogram",
    "ml": "mililitre", "mL": "mililitre", "cl": "santilitre", "l": "litre", "L": "litre", "lt": "litre",
    "cm²": "santimetrekare", "m²": "metrekare", "km²": "kilometrekare", "ha": "hektar",
    "cm³": "santimetreküp", "m³": "metreküp",
    "sn": "saniye", "dk": "dakika", "kr": "kuruş",
}
_BIRIM = re.compile(r"(?:(\d)\s*|(?:^|\s))([^\W\d_]+[²³]?)$")

# Son ünlüsü kalın olduğu halde ince ek alan sözcükler (Kemal'e, saate, rolü).
INCE_ISTISNALAR = frozenset({
    "alkol", "bandrol", "basketbol", "bilal", "celal", "cemaat", "cemal", "dikkat", "emlak", "emsal",
    "feragat", "festival", "final", "futbol", "general", "gol", "hakikat", "hal", "harf",
    "harp", "hayal", "hilal", "ideal", "idrak", "ihlal", "ihmal", "ihtimal", "iptal",
    "istiklal", "istikbal", "istirahat", "işgal", "iştirak", "itaat", "kabahat", "kabul", "kalp",
    "kanaat", "kemal", "kontrol", "liyakat", "mahsul", "menfaat", "meşgul", "metal", "misal",
    "moral", "nasihat", "nihal", "normal", "petrol", "protokol", "refakat", "rol", "saat",
    "sadakat", "sembol", "seyahat", "sıhhat", "sual", "sürat", "şefaat", "şefkat",
    "terminal", "usul", "voleybol", "ziraat",
})

# Cins adlarda ünsüz yumuşaması (kitap -> kitabı). Çok heceli sözcüklerde p, ç, k
# kural gereği yumuşar, t ile biten çoğu alıntı (devlet, saat) yumuşamaz; tek heceliler
# çoğunlukla yumuşamaz (top, at). Kuralın dışında kalanlar aşağıda listelenir.
_YUMUSAK = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}
YUMUSAMAYANLAR = frozenset({
    "ahlak", "emlak", "erzak", "evrak", "hukuk", "idrak", "infak", "istihkak", "iştirak",
    "ittifak", "merak", "misak", "nifak", "tahkik", "tasdik", "tatbik", "tebrik", "teşvik",
    "tetkik",
})
YUMUSAYANLAR = frozenset({
    # tek heceliler
    "ant", "art", "bant", "borç", "burç", "but", "celp", "cep", "cilt", "çok", "denk", "dert",
    "dip", "dört", "felç", "fert", "genç", "gök", "grup", "güç", "harç", "harp", "hınç", "kalp",
    "kap", "kurt", "linç", "lort", "öç", "renk", "taç", "tat", "tunç", "uç", "yok", "yurt",
    # t ile biten çok heceliler
    "armut", "cellat", "cihat", "damat", "ebat", "ecdat", "etüt", "evlat", "feryat", "geçit",
    "hudut", "icat", "iktisat", "imdat", "inat", "itikat", "itimat", "kağıt", "kâğıt", "kanat",
    "kilit", "mabet", "maksat", "mescit", "metot", "mevcut", "öğüt", "periyot", "senet", "simit",
    "söğüt", "standart", "şehit", "şerit", "taahhüt", "tehdit", "tenkit", "tereddüt", "umut",
    "ümit", "vücut", "yiğit", "yoğurt",
})

# Ünlüyle başlayan ek alınca son ünsüzü ikizleşen sözcükler ve o ekten önceki biçimleri
# (hak -> hakkı). Bazılarında ünsüz ayrıca yumuşar: tıp -> tıbbı, ret -> reddi.
IKIZLESENLER = {
    "af": "aff", "had": "hadd", "hak": "hakk", "hat": "hatt", "his": "hiss", "ret": "redd",
    "sır": "sırr", "tıp": "tıbb", "zan": "zann", "zıt": "zıdd",
}

# Ünlüyle başlayan ek alınca son hecesindeki ünlüyü düşüren sözcükler (ağız -> ağzı).
UNLU_DUSENLER = frozenset({
    "ağız", "akıl", "akis", "akit", "alın", "asıl", "asır", "atıf", "azim", "bağır", "bahis",
    "beniz", "beyin", "beyit", "boyun", "burun", "böğür", "cebir", "cisim", "cürüm", "devir",
    "emir", "fasıl", "fesih", "fetih", "fikir", "geniz", "gönül", "göğüs", "hacim", "haciz",
    "hapis", "hasım", "hazım", "hışım", "hüküm", "hüzün", "ilim", "isim", "izin", "kabir",
    "kahır", "karın", "kasıt", "kavim", "kayıp", "kayıt", "kesir", "keşif", "keyif", "kısım",
    "kibir", "kutup", "küfür", "lahit", "lütuf", "metin", "meyil", "mühür", "nabız", "nakil",
    "nakit", "nefis", "nehir", "nesil", "nutuk", "oğul", "omuz", "ömür", "özür", "rahim",
    "resim", "ritim", "sabır", "seyir", "sihir", "şahıs", "şehir", "şekil", "şükür", "tavır",
    "ufuk", "vakit", "vasıf", "zehir", "zihin", "zikir", "zulüm",
})
# Bunlarda ünlü düşerken son ünsüz de yumuşar: kayıt -> kaydı. Ötekilerde sert kalır: vakit -> vakti.
UNLU_DUSUP_YUMUSAYANLAR = frozenset({"akit", "kayıp", "kayıt", "kutup", "lahit", "nakit"})

# Ünlüyle bittiği halde ilgi ve iyelik ekinde n, s yerine y alan sözcükler (suyun, suyu).
Y_ALANLAR = frozenset({"su", "akarsu"})

# Kökü değişen ya da araya n alan zamirler. Ekin kurala uyduğu biçimler (bende, kime) yazılmaz.
ZAMIRLER = {
    "ben": {"yönelme": "bana", "ilgi": "benim", "vasıta": "benimle"},
    "sen": {"yönelme": "sana", "vasıta": "seninle"},
    "biz": {"ilgi": "bizim", "vasıta": "bizimle"},
    "siz": {"vasıta": "sizinle"},
    "kim": {"vasıta": "kiminle"},
    "ne": {"ilgi": "neyin"},
} | {
    zamir: {"belirtme": f"{govde}u", "yönelme": f"{govde}a", "bulunma": f"{govde}da",
            "ayrılma": f"{govde}dan", "ilgi": f"{govde}un", "vasıta": f"{govde}unla",
            "çoğul": f"{govde}lar", "siz": f"{govde}suz"}
    for zamir, govde in (("o", "on"), ("bu", "bun"), ("şu", "şun"))
}
# İyelik ekiyle bitmiş gibi davranan zamirler: kendine, hepsini, birinden.
IYELIKLI_ZAMIRLER = frozenset({
    "başkası", "bazısı", "beriki", "biri", "birbiri", "birisi", "çoğu", "diğeri", "hangisi",
    "hepsi", "hiçbiri", "hiçbirisi", "kendi", "kendisi", "kimisi", "öteki", "tümü",
})

# İyelik ekiyle biten sözcükler hal ekinden önce n alır: Ağrı Dağı'na, Ege Denizi'nde.
# Yer ve kurum adlarının son sözcüğü bunlardan biriyse ek kendiliğinden böyle gelir.
TAMLAMA_SONLARI = frozenset({
    # yeryüzü
    "adası", "boğazı", "çayı", "dağı", "dağları", "denizi", "gölü", "ırmağı", "körfezi",
    "nehri", "ormanı", "ovası", "yarımadası",
    # yerleşim ve yapılar
    "barajı", "bulvarı", "caddesi", "camii", "camisi", "çarşısı", "garı", "havalimanı",
    "istasyonu", "kalesi", "köprüsü", "köyü", "kulesi", "limanı", "mahallesi", "meydanı",
    "müzesi", "parkı", "sarayı", "sokağı", "stadı", "stadyumu",
    # kurumlar
    "bakanlığı", "bankası", "başkanlığı", "belediyesi", "cumhuriyeti", "derneği",
    "enstitüsü", "fakültesi", "gazetesi", "hastanesi", "kaymakamlığı", "kurulu", "kurumu",
    "kütüphanesi", "lisesi", "mahkemesi", "meclisi", "merkezi", "müdürlüğü", "okulu",
    "ortaokulu", "ilkokulu", "partisi", "üniversitesi", "vakfı", "valiliği",
    # tarih
    "antlaşması", "bayramı", "kanunu", "savaşı",
})
# Bitişik yazılan ama aynı kurala uyan yer adları; "oğlu" ile bitenler ayrıca tanınır.
BITISIK_TAMLAMALAR = frozenset({"eminönü", "kuşadası", "sarayburnu", "zeytinburnu"})

EKLER = {
    "bulunma": ("de", "da", "te", "ta"),
    "ayrılma": ("den", "dan", "ten", "tan"),
    "yönelme": ("e", "a", "ye", "ya"),
    "belirtme": ("i", "ı", "u", "ü", "yi", "yı", "yu", "yü"),
    "ilgi": ("in", "ın", "un", "ün", "nin", "nın", "nun", "nün"),
    "vasıta": ("le", "la", "yle", "yla", "ile"),
    "çoğul": ("ler", "lar"),
    "bildirme": ("dir", "dır", "dur", "dür", "tir", "tır", "tur", "tür"),
    # 3. tekil kişi iyelik eki; "i" yazılışı belirtme ekine ait olduğu için
    # adıyla ya da ünlüyle biten sözcükteki biçimiyle ("si") verilir.
    "iyelik": ("si", "sı", "su", "sü"),
    # Öteki kişilerin iyelik ekleri (evim, evin, evimiz ...). Yazılışları başka eklerle
    # çakıştığı için ("in" ilgi ekidir) yalnızca kişi adıyla verilir.
    "benim": (), "senin": (), "bizim": (), "sizin": (), "onların": (),
    "li": ("li", "lı", "lu", "lü"),
    "siz": ("siz", "sız", "suz", "süz"),
    "lik": ("lik", "lık", "luk", "lük"),
    "ci": ("ci", "cı", "cu", "cü", "çi", "çı", "çu", "çü"),
    "ce": ("ce", "ca", "çe", "ça"),
    "sıra": ("inci", "ıncı", "uncu", "üncü", "nci", "ncı", "ncu", "ncü"),
}
_EK_ADI = {yazilis: ad for ad, yazilislar in EKLER.items() for yazilis in (ad, *yazilislar)}
# Yeni sözcük türeten ekler özel addan kesmeyle ayrılmaz: Ankaralı, Türkçe.
KISI_EKLERI = frozenset({"benim", "senin", "bizim", "sizin"})
YAPIM_EKLERI = frozenset({"li", "siz", "lik", "ci", "ce"})
# Tek ünlüsü başta olup ardından en az iki ünsüz gelen kısa yazılışlar sözcük gibi okunamaz
# (ATM, İBB, ÖSYM). İkinci harfi r, l, n olanlar (ALT, İLK) ve buradakiler gerçek sözcüktür.
_BUYUK_YAZILAN_SOZCUKLER = frozenset({"ast", "aşk", "üst"})
_NOKTALI = re.compile(r"(?:[^\W\d_]\.)+[^\W\d_]?")  # A.Ş., T.C.
_SAYI = re.compile(r"^(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?$")
_SAAT = re.compile(r"^([01]?\d|2[0-3])[:.]([0-5]\d)$")


def _sayi_okunusu(yazi: str) -> str:
    """Rakamla biten yazının ekin uyacağı son sayısı: '1.250' -> bin iki yüz elli, '17:00' -> on yedi."""
    m = _SAYI.match(yazi)
    if m:
        tam, kesir = m.groups()
        return sayi_yazi(int(kesir) if kesir else int(tam.replace(".", "")))
    m = _SAAT.match(yazi)
    if m:
        return sayi_yazi(int(m[2]) or int(m[1]))  # 17:00 "on yedi" diye okunur
    return sayi_yazi(int(re.search(r"\d+$", yazi)[0]))  # 16.12.2026 -> 2026


def _birim(sozcuk: str) -> str | None:
    """'5 km' -> 'kilometre'. Tek harfliler ve 'ha' yalnızca sayıdan sonra birim sayılır."""
    m = _BIRIM.search(sozcuk.strip())
    if not m or not m[1] and (len(m[2]) == 1 or m[2] == "ha"):
        return None
    return BIRIMLER.get(m[2])


def _harf_harf(sozcuk: str) -> bool:
    """Yazının son sözcüğü harf harf okunan bir kısaltma mı: 'yeni TDK', 'ATM', 'Koç Holding A.Ş.'"""
    son = next((s for s in reversed(sozcuk.split()) if any(h.isalpha() for h in s)), "")
    if not son.isupper():
        return False
    harfler = "".join(h for h in kucuk_harf(son) if h.isalpha())
    unluler = [h in UNLULER for h in harfler]
    if len(harfler) == 1 or not any(unluler) or harfler == "ab" or _NOKTALI.fullmatch(son):
        return True
    return (len(harfler) in (3, 4) and unluler[0] and not any(unluler[1:])
            and harfler[1] not in "rln" and harfler not in _BUYUK_YAZILAN_SOZCUKLER)


def okunus(sozcuk: str, kisaltma: bool | None = None) -> str:
    """Ekin uyacağı okunuşu verir: '2023' -> 'iki bin yirmi üç', 'TDK' -> 'ke'.

    Rakamla biten yazılarda (29 Ekim 1923, %50, 14:30, A4) sondaki sayı okunur.
    kisaltma None ise büyük harfli ve sözcük gibi okunamayan yazılış (TBMM, ATM, A.Ş.) harf
    harf, küçük harfli birimler (km, kg) kısalttıkları sözcük gibi okunur.
    """
    sozcuk = sozcuk.strip()
    if kisaltma is None and (birim := _birim(sozcuk)):
        return birim
    m = re.search(r"[0-9][0-9.,:]*$", sozcuk)
    if m and sozcuk[-1].isdecimal():
        return _sayi_okunusu(m[0])
    harfler = [h for h in kucuk_harf(sozcuk) if h.isalpha()]
    if not harfler:
        raise ValueError(f"okunamayan sözcük: {sozcuk!r}")
    if kisaltma is None:
        kisaltma = _harf_harf(sozcuk)
    if kisaltma:
        return HARF_ADLARI.get(harfler[-1], harfler[-1])
    return "".join(harfler)


def _yumusat(sozcuk: str) -> str:
    """Ünlüyle başlayan ek almadan önce sondaki p, ç, t, k ünsüzünü yumuşatır ya da ikizleştirir."""
    son_sozcuk = kucuk_harf(sozcuk.split()[-1])
    if son_sozcuk in IKIZLESENLER:
        return sozcuk[:-1] + IKIZLESENLER[son_sozcuk][-2:]
    if len(son_sozcuk) > 4 and son_sozcuk.endswith(("log", "gog")):  # blog, lig değişmez
        return sozcuk[:-1] + "ğ"  # katalog -> kataloğu, pedagog -> pedagoğu
    son = sozcuk[-1]
    if son not in _YUMUSAK or son_sozcuk in YUMUSAMAYANLAR:
        return sozcuk
    if son_sozcuk not in YUMUSAYANLAR:
        if son == "t" or len(hecele(son_sozcuk)) < 2:
            return sozcuk
    yeni = "g" if son == "k" and sozcuk[-2:-1] == "n" else _YUMUSAK[son]  # renk -> rengi
    return sozcuk[:-1] + yeni


def _unlu_dusur(sozcuk: str) -> str:
    """'ağız' -> 'ağz': listedeki sözcüklerin son hecesindeki ünlüyü düşürür."""
    if kucuk_harf(sozcuk.split()[-1]) not in UNLU_DUSENLER:
        return sozcuk
    return sozcuk[:-2] + sozcuk[-1]


def _iyelikli(sozcuk: str) -> bool:
    """Yazı iyelik ekiyle bitiyor mu: 'Van Gölü', 'Beyoğlu'. Tek başına 'Dağı' sayılmaz."""
    sozcukler = kucuk_harf(sozcuk).split()
    if not sozcukler:
        return False
    son = sozcukler[-1]
    return (len(sozcukler) > 1 and son in TAMLAMA_SONLARI or son in BITISIK_TAMLAMALAR
            or son in IYELIKLI_ZAMIRLER
            or son.endswith("oğlu"))


def _uyum(sozcuk: str, kisaltma: bool | None) -> tuple[str, str]:
    """Sözcüğün okunuşu ve ekin uyacağı son ünlüsü: 'saat' -> ('saat', 'e')."""
    okunan = okunus(sozcuk, kisaltma).translate(_SAPKASIZ)
    unlu = next((h for h in reversed(okunan) if h in UNLULER), "e")
    if kucuk_harf(sozcuk).split()[-1].translate(_SAPKASIZ) in INCE_ISTISNALAR:
        unlu = _INCELT.get(unlu, unlu)
    return okunan, unlu


def _zamir(sozcuk: str, ad: str) -> str | None:
    """Kurala uymayan zamirin ekli biçimi: ('ben', 'yönelme') -> 'bana'; değilse None."""
    yer = len(sozcuk) - len(sozcuk.split()[-1])
    son = sozcuk[yer:]
    bicim = ZAMIRLER.get(kucuk_harf(son), {}).get(ad)
    if bicim is None or len(son) > 1 and son.isupper():
        return None
    return sozcuk[:yer] + (bicim.capitalize() if son[0].isupper() else bicim)


def soru_eki(sozcuk: str, kisaltma: bool | None = None) -> str:
    """Soru ekini ayrı yazarak ekler: 'hazır' -> 'hazır mı', 'Kemal' -> 'Kemal mi'."""
    sozcuk = birlestir(sozcuk).strip()
    return f"{sozcuk} m{_DAR[_uyum(sozcuk, kisaltma)[1]]}"


def de_baglaci(sozcuk: str, kisaltma: bool | None = None) -> str:
    """'Dahi' anlamındaki de/da'yı ekler: 'Mehmet' -> 'Mehmet de', 'kitap' -> 'kitap da'.

    Bulunma ekinden (Mehmet'te) farklı olarak ayrı yazılır ve hiçbir zaman te/ta olmaz.
    """
    sozcuk = birlestir(sozcuk).strip()
    return f"{sozcuk} d{'a' if _uyum(sozcuk, kisaltma)[1] in KALIN else 'e'}"


def ek(sozcuk: str, tur: str, kisaltma: bool | None = None, kesme: bool = True,
       yumusama: bool | None = None, iyelikli: bool | None = None) -> str:
    """Sözcüğe hal ekini getirir: ek('İstanbul', 'de') -> "İstanbul'da".

    tur bir ekin yazılışı ('de', 'e', 'i', 'in', 'den', 'le', 'ler', 'dir') ya da adıdır
    ('bulunma', 'yönelme' ...). 'inci' ya da 'sıra', rakamla sıra sayısı yazar
    (15'inci). kesme=False ile cins adlara da ek getirir; o zaman ünlüyle başlayan
    eklerde ünsüz yumuşaması (kitap -> kitabı, ağaç -> ağaca) ve bilinen sözcüklerde
    ünlü düşmesi (ağız -> ağzı, şehir -> şehri) ile ünsüz ikizleşmesi (hak -> hakkı)
    yapılır. Özel adlarda
    yumuşama yazıya yansımaz (Mehmet'e). yumusama=True/False bu seçimi zorlar.

    Yapım ekleri ('li', 'siz', 'lik', 'ci', 'ce') özel addan kesmeyle ayrılmaz
    (Ankaralı, Türkçe); yalnızca rakam ve kısaltmadan ayrılır (2'lik, CHP'li).

    'benim', 'senin', 'bizim', 'sizin', 'onların' o kişinin iyelik ekini getirir
    (kitabım, kitabın, kitabımız, kitabınız, kitapları); 3. tekil kişininki 'iyelik'tir.

    İyelik ekiyle biten adlar hal ekinden önce n alır (Ağrı Dağı'na). Yaygın yer ve
    kurum adları tanınır; ötekiler iyelikli=True ile belirtilir: çocuğun kitabı -> kitabına.

    Zamirler de kesme=False ile çekilir: ben -> bana, o -> onu, kendi -> kendine.
    """
    ad = _EK_ADI.get(kucuk_harf(tur).strip())
    if ad is None:
        raise ValueError(f"bilinmeyen ek: {tur!r}")
    sozcuk = birlestir(sozcuk)
    okunan, unlu = _uyum(sozcuk, kisaltma)
    son_sozcuk = kucuk_harf(sozcuk).split()[-1]
    genis = "a" if unlu in KALIN else "e"
    dar = _DAR[unlu]
    unluyle_biter = okunan[-1] in UNLULER
    d = "t" if okunan[-1] in SERT else "d"
    c = "ç" if d == "t" else "c"
    kaynastirma = {"yönelme": "y", "belirtme": "y", "vasıta": "y", "ilgi": "n",
                   "iyelik": "s"}.get(ad, "")
    kisi_unlusu = "" if unluyle_biter else dar  # kapı-m, ev-i-m
    if not kesme and son_sozcuk in Y_ALANLAR and (kaynastirma or ad in KISI_EKLERI):
        kaynastirma, kisi_unlusu = "y", dar  # suyum
    if iyelikli is None:
        iyelikli = _iyelikli(sozcuk)
    if iyelikli and ad in ("yönelme", "belirtme", "bulunma", "ayrılma"):
        kaynastirma = "n"
    ekler = {
        "bulunma": d + genis,
        "ayrılma": d + genis + "n",
        "yönelme": genis,
        "belirtme": dar,
        "iyelik": dar,  # masası, kitabı, ağzı
        "benim": kisi_unlusu + "m",
        "senin": kisi_unlusu + "n",
        "bizim": kisi_unlusu + "m" + dar + "z",
        "sizin": kisi_unlusu + "n" + dar + "z",
        "onların": "l" + genis + "r" + _DAR[genis],  # kitapları, evleri
        "ilgi": dar + "n",
        "vasıta": "l" + genis,
        "çoğul": "l" + genis + "r",
        "bildirme": d + dar + "r",  # Ankara'dır, 1923'tür
        "li": "l" + dar,
        "siz": "s" + dar + "z",
        "lik": "l" + dar + "k",
        "ci": c + dar,  # simitçi, Ankaracı
        "ce": c + genis,  # Türkçe, Almanca
        "sıra": ("" if unluyle_biter else dar) + "nc" + dar,  # 2'nci, 3'üncü
    }
    if not kesme and not kisaltma and (zamir := _zamir(sozcuk.strip(), ad)):
        return zamir
    son_ek = (kaynastirma if unluyle_biter else "") + ekler[ad]
    govde = sozcuk.strip()
    if ad in YAPIM_EKLERI:
        if not (kisaltma or govde[-1].isdecimal() or govde.split()[-1].isupper() or kisaltma is None and _birim(govde)):
            kesme = False
        if ad == "li" and son_sozcuk == "kuşadası":
            govde = govde[:-2]  # Kuşadalı
    if yumusama is None:
        yumusama = not kesme and not govde.isupper()
    if not kesme and son_ek[0] in UNLULER:
        govde = _unlu_dusur(govde)
    if yumusama and son_ek[0] in UNLULER:
        if son_sozcuk in UNLU_DUSUP_YUMUSAYANLAR:
            govde = govde[:-1] + _YUMUSAK[govde[-1]]
        else:
            govde = _yumusat(govde)
    return govde + ("'" if kesme else "") + son_ek
