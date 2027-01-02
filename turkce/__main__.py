"""Komut satırı: turkce <komut> ..."""

import argparse
import sys
from datetime import date

from . import (__version__, baslik, buyuk_harf, de_baglaci, ek, hecele, iban_bicimle, iban_gecerli,
               kucuk_harf, ondalik_oku, ondalik_yazi, para_oku, para_yazi, saat_oku, saat_yazi, sayi_bicimle, sayi_oku, sayi_yazi, sira_oku, sira_sayi, sirala, slug, soru_eki, sure_yazi,
               tarih_araligi, tarih_oku, tarih_yazi, tckn_gecerli, telefon_bicimle, ulestirme_sayi, vkn_gecerli)
from .tarih import AYLAR


def _metin(args) -> str:
    return " ".join(args.metin) if args.metin else sys.stdin.read().rstrip("\n")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="turkce", description="Türkçe metin araçları")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    alt = p.add_subparsers(dest="komut", required=True, metavar="komut")

    k = alt.add_parser("sayi", help="sayıyı yazıya çevirir: 1234 ya da 3,5")
    k.add_argument("sayi")
    k.add_argument("--bitisik", action="store_true", help="boşluksuz yaz")
    k = alt.add_parser("bicimle", help="sayıyı binlik ayraçla yazar: 1234567.5 -> 1.234.567,5")
    k.add_argument("sayi")
    k.add_argument("--basamak", type=int, help="virgülden sonraki hane sayısı")
    k = alt.add_parser("oku", help="yazıyla sayıyı rakama çevirir: bin iki yüz -> 1200, dördüncü -> 4, "
                                   "iki lira elli kuruş -> 2,50, 16 Aralık 2026 -> 2026-12-16, üçe çeyrek var -> 02:45")
    k.add_argument("metin", nargs="*", help="verilmezse girişten okunur")
    k = alt.add_parser("sira", help="sıra sayısı: 3 -> üçüncü")
    k.add_argument("sayi", type=int)
    k = alt.add_parser("ulestir", help="üleştirme sayısı: 3 -> üçer, 6 -> altışar")
    k.add_argument("sayi", type=int)
    k = alt.add_parser("para", help="tutarı yazıya çevirir")
    k.add_argument("tutar")
    k.add_argument("--bitisik", action="store_true")
    k = alt.add_parser("tarih", help="tarihi yazıya çevirir (2026-12-16 ya da 16.12.2026; verilmezse bugün)")
    k.add_argument("tarih", nargs="?", type=tarih_oku, default=None)
    k.add_argument("bitis", nargs="?", type=tarih_oku, default=None,
                   help="verilirse iki tarihin arası yazılır: 13-20 Aralık 2026")
    k.add_argument("--uzun", action="store_true", help="sayıları da yazıyla yaz")
    k = alt.add_parser("saat", help="saati yazıya çevirir: 14:30 -> on dört otuz")
    k.add_argument("saat")
    k.add_argument("--konusma", action="store_true",
                   help="günlük konuşmadaki gibi: 14:45 -> üçe çeyrek var")
    k = alt.add_parser("sure", help="saniyeyi süre olarak yazar: 8100 -> 2 saat 15 dakika")
    k.add_argument("saniye", type=int)
    k.add_argument("--uzun", action="store_true", help="sayıları da yazıyla yaz")
    k.add_argument("--en-fazla", type=int, metavar="N", help="en büyük N birimi yaz")
    k = alt.add_parser("hecele", help="sözcükleri hecelerine ayırır")
    k.add_argument("metin", nargs="*", help="verilmezse girişten okunur")
    k = alt.add_parser("ek", help="ek getirir: İstanbul de -> İstanbul'da")
    k.add_argument("sozcuk")
    k.add_argument("ek")
    grup = k.add_mutually_exclusive_group()
    grup.add_argument("--kisaltma", action="store_const", const=True, dest="kisaltma",
                      help="harf harf okunan kısaltma (ABD)")
    grup.add_argument("--sozcuk", action="store_const", const=False, dest="kisaltma",
                      help="sözcük gibi okunan kısaltma (NATO)")
    k.add_argument("--kesmesiz", action="store_true",
                   help="cins ad: kesme koymaz, ünsüzü yumuşatır (kitap i -> kitabı)")
    k.add_argument("--iyelikli", action="store_const", const=True,
                   help="iyelik ekiyle biten ad: araya n girer (kitabı e -> kitabına)")
    for ad, yardim in [("soru", "soru ekini ayrı yazar: hazır -> hazır mı"),
                       ("dahi", "de/da bağlacını ayrı yazar: Mehmet -> Mehmet de")]:
        k = alt.add_parser(ad, help=yardim)
        k.add_argument("metin", nargs="*", help="verilmezse girişten okunur")
    for ad, yardim in [("buyuk", "büyük harfe çevirir"), ("kucuk", "küçük harfe çevirir"),
                       ("baslik", "baş harfleri büyütür"), ("slug", "adrese uygun yapar")]:
        k = alt.add_parser(ad, help=yardim)
        k.add_argument("metin", nargs="*", help="verilmezse girişten okunur")
        if ad == "baslik":
            k.add_argument("--baglac-kucuk", action="store_true",
                           help="kitap adlarındaki gibi: suç ve ceza -> Suç ve Ceza")
    k = alt.add_parser("sirala", help="satırları Türk alfabesine göre sıralar")
    k.add_argument("dosya", nargs="?", type=argparse.FileType("r", encoding="utf-8"),
                   default=sys.stdin)
    k.add_argument("-r", "--ters", action="store_true")
    k = alt.add_parser("tckn", help="T.C. kimlik numarasını denetler")
    k.add_argument("numara")
    k = alt.add_parser("vkn", help="vergi kimlik numarasını denetler")
    k.add_argument("numara")
    k = alt.add_parser("iban", help="IBAN'ı denetler ve biçimler")
    k.add_argument("iban", nargs="+")

    k = alt.add_parser("telefon", help="Türkiye telefon numarasını denetler ve biçimler")
    k.add_argument("numara", nargs="+")
    k.add_argument("--uluslararasi", action="store_true", help="+90 ile yaz")

    a = p.parse_args(argv)
    try:
        if a.komut == "sayi":
            yazi = ondalik_yazi(a.sayi)
            print(yazi.replace(" ", "") if a.bitisik else yazi)
        elif a.komut == "bicimle":
            print(sayi_bicimle(a.sayi, a.basamak))
        elif a.komut == "oku":
            metin = _metin(a)
            kucuk = kucuk_harf(metin).rstrip()
            if kucuk.endswith(("lira", "kuruş")):
                print(str(para_oku(metin)).replace(".", ","))
            elif "virgül" in kucuk:
                print(str(ondalik_oku(metin)).replace(".", ","))
            elif any(kucuk_harf(ay) in kucuk.split() for ay in AYLAR):
                print(tarih_oku(metin).isoformat())
            elif kucuk.split()[:1] == ["saat"] or kucuk.endswith((" var", " geçiyor", " geçe", " kala")):
                print(saat_oku(metin).strftime("%H:%M"))
            else:
                print(sira_oku(metin) if kucuk[-3:-1] == "nc" else sayi_oku(metin))
        elif a.komut == "sira":
            print(sira_sayi(a.sayi))
        elif a.komut == "ulestir":
            print(ulestirme_sayi(a.sayi))
        elif a.komut == "para":
            print(para_yazi(a.tutar, a.bitisik))
        elif a.komut == "tarih":
            if a.bitis and a.uzun:
                raise ValueError("--uzun tarih aralığında kullanılamaz")
            print(tarih_araligi(a.tarih, a.bitis) if a.bitis else tarih_yazi(a.tarih or date.today(), uzun=a.uzun))
        elif a.komut == "saat":
            print(saat_yazi(a.saat, a.konusma))
        elif a.komut == "sure":
            print(sure_yazi(a.saniye, a.uzun, a.en_fazla))
        elif a.komut == "hecele":
            print(" ".join("-".join(hecele(s)) for s in _metin(a).split()))
        elif a.komut == "ek":
            print(ek(a.sozcuk, a.ek, a.kisaltma, kesme=not a.kesmesiz, iyelikli=a.iyelikli))
        elif a.komut in ("soru", "dahi"):
            print((soru_eki if a.komut == "soru" else de_baglaci)(_metin(a)))
        elif a.komut == "baslik":
            print(baslik(_metin(a), a.baglac_kucuk))
        elif a.komut in ("buyuk", "kucuk", "slug"):
            islem = {"buyuk": buyuk_harf, "kucuk": kucuk_harf, "slug": slug}
            print(islem[a.komut](_metin(a)))
        elif a.komut == "sirala":
            satirlar = [s.rstrip("\n") for s in a.dosya if s.strip()]
            print("\n".join(sirala(satirlar, a.ters)))
        elif a.komut in ("tckn", "vkn"):
            gecerli = (tckn_gecerli if a.komut == "tckn" else vkn_gecerli)(a.numara)
            print("geçerli" if gecerli else "geçersiz")
            return 0 if gecerli else 1
        elif a.komut == "iban":
            iban = "".join(a.iban)
            gecerli = iban_gecerli(iban)
            print(f"{iban_bicimle(iban)}: {'geçerli' if gecerli else 'geçersiz'}")
            return 0 if gecerli else 1
        elif a.komut == "telefon":
            print(telefon_bicimle(" ".join(a.numara), a.uluslararasi))
    except (ValueError, ArithmeticError) as hata:
        print(f"hata: {hata}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
