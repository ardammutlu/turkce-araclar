import contextlib
import doctest
import io
import pathlib
import re
import unicodedata
import unittest
from datetime import date, datetime, timedelta
from decimal import Decimal

import turkce as t
from turkce.__main__ import main

KOK = pathlib.Path(__file__).resolve().parent.parent


class SayiYazi(unittest.TestCase):
    def test_ornekler(self):
        beklenen = {
            0: "sıfır", 1: "bir", 10: "on", 11: "on bir", 100: "yüz", 101: "yüz bir",
            110: "yüz on", 999: "dokuz yüz doksan dokuz", 1000: "bin", 1001: "bin bir",
            1100: "bin yüz", 2000: "iki bin", 21_000: "yirmi bir bin",
            100_000: "yüz bin", 1_000_000: "bir milyon", 1_001_000: "bir milyon bin",
            1_000_000_000: "bir milyar", -5: "eksi beş",
            1234: "bin iki yüz otuz dört",
            2_147_483_647: "iki milyar yüz kırk yedi milyon dört yüz seksen üç bin altı yüz kırk yedi",
        }
        for sayi, yazi in beklenen.items():
            with self.subTest(sayi=sayi):
                self.assertEqual(t.sayi_yazi(sayi), yazi)

    def test_bitisik(self):
        self.assertEqual(t.sayi_yazi(1234, bitisik=True), "binikiyüzotuzdört")

    def test_hatalar(self):
        for yanlis in (1.5, "12", True, None):
            with self.subTest(yanlis=yanlis), self.assertRaises(TypeError):
                t.sayi_yazi(yanlis)
        with self.assertRaises(ValueError):
            t.sayi_yazi(10 ** 21)
        t.sayi_yazi(10 ** 21 - 1)

    def test_oku_gidis_donus(self):
        sayilar = list(range(-1100, 2101)) + [
            10_000, 100_000, 1_000_000, 1_001_000, 2_147_483_647, 10 ** 21 - 1, -(10 ** 18)]
        for sayi in sayilar:
            with self.subTest(sayi=sayi):
                self.assertEqual(t.sayi_oku(t.sayi_yazi(sayi)), sayi)
                self.assertEqual(t.sayi_oku(t.sayi_yazi(sayi, bitisik=True)), sayi)

    def test_oku_yazim(self):
        self.assertEqual(t.sayi_oku("  İKİ   MİLYON  "), 2_000_000)
        self.assertEqual(t.sayi_oku("Bin Dokuz Yüz Yirmi Üç"), 1923)
        self.assertEqual(t.sayi_oku("altmışaltı"), 66)
        self.assertEqual(t.sayi_oku("yüz bin"), 100_000)

    def test_oku_hatalar(self):
        for yanlis in ("", "eksi", "elma", "bir bin", "bir yüz", "bin bin", "bin milyon",
                       "on yüz", "iki iki", "on bir on", "milyon", "eksi sıfır",
                       "sıfır bir", "bir eksi", "yüz yüz", "beş yüz iki yüz"):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.sayi_oku(yanlis)
        with self.assertRaises(TypeError):
            t.sayi_oku(12)

    def test_sira_sayi(self):
        beklenen = {
            0: "sıfırıncı", 1: "birinci", 2: "ikinci", 3: "üçüncü", 4: "dördüncü",
            5: "beşinci", 6: "altıncı", 7: "yedinci", 8: "sekizinci", 9: "dokuzuncu",
            10: "onuncu", 20: "yirminci", 30: "otuzuncu", 40: "kırkıncı", 50: "ellinci",
            60: "altmışıncı", 70: "yetmişinci", 80: "sekseninci", 90: "doksanıncı",
            100: "yüzüncü", 1000: "bininci", 1_000_000: "bir milyonuncu",
            24: "yirmi dördüncü",
        }
        for sayi, yazi in beklenen.items():
            with self.subTest(sayi=sayi):
                self.assertEqual(t.sira_sayi(sayi), yazi)
        with self.assertRaises(ValueError):
            t.sira_sayi(-1)

    def test_sira_oku_gidis_donus(self):
        for n in [*range(0, 250), 1000, 1001, 2026, 4444, 1_000_000, 10**12 + 4]:
            with self.subTest(n=n):
                self.assertEqual(t.sira_oku(t.sira_sayi(n)), n)
        self.assertEqual(t.sira_oku("DÖRDÜNCÜ"), 4)
        self.assertEqual(t.sira_oku("yüzyirminci"), 120)
        for yanlis in ["dört", "birnci", "dördinci", "altıncü", "elma", ""]:
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.sira_oku(yanlis)

    def test_para(self):
        self.assertEqual(t.para_yazi(1250.5), "bin iki yüz elli lira elli kuruş")
        self.assertEqual(t.para_yazi("0.75"), "yetmiş beş kuruş")
        self.assertEqual(t.para_yazi(0), "sıfır lira")
        self.assertEqual(t.para_yazi(2), "iki lira")
        self.assertEqual(t.para_yazi(0.005), "bir kuruş")
        self.assertEqual(t.para_yazi(-3.1), "eksi üç lira on kuruş")
        self.assertEqual(t.para_yazi(19.99), "on dokuz lira doksan dokuz kuruş")

    def test_para_turkce_yazim(self):
        beklenen = {
            "1.250,50": "bin iki yüz elli lira elli kuruş", "1.250": "bin iki yüz elli lira",
            "1.000.000": "bir milyon lira", "12,5": "on iki lira elli kuruş",
            "-1.250,05": "eksi bin iki yüz elli lira beş kuruş",
            # nokta binlik ayırmıyorsa ondalıktır
            "12.50": "on iki lira elli kuruş", "1250.5": "bin iki yüz elli lira elli kuruş",
        }
        for tutar, yazi in beklenen.items():
            with self.subTest(tutar=tutar):
                self.assertEqual(t.para_yazi(tutar), yazi)
        self.assertEqual(t.para_yazi(1.25), "bir lira yirmi beş kuruş")  # sayıda nokta hep ondalık
        for yanlis in ("1,250.50", "1.25.000", "12,", "on lira", "", "nan"):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.para_yazi(yanlis)

    def test_para_oku_gidis_donus(self):
        for kurus in [*range(-250, 1200), 125_050, 100_000, 10 ** 11 + 1, 10 ** 20 + 99]:
            tutar = Decimal(kurus) / 100
            for bitisik in (False, True):
                with self.subTest(tutar=tutar, bitisik=bitisik):
                    self.assertEqual(t.para_oku(t.para_yazi(tutar, bitisik)), tutar)

    def test_para_oku_yazim(self):
        self.assertEqual(str(t.para_oku("İKİ LİRA ELLİ KURUŞ")), "2.50")
        self.assertEqual(str(t.para_oku("beş lira")), "5.00")
        for yanlis in ("", "lira", "kuruş", "beş", "elma lira", "yüz kuruş", "eksi sıfır lira",
                       "beş kuruş iki lira", "eksi eksi beş lira", "iki lira eksi beş kuruş",
                       "iki lira üç lira"):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.para_oku(yanlis)
        with self.assertRaises(TypeError):
            t.para_oku(5)


class Ek(unittest.TestCase):
    EKLER = ("de", "den", "e", "i", "in", "le", "ler")

    def kontrol(self, tablo, **secenek):
        for sozcuk, beklenen in tablo.items():
            for tur, sonuc in zip(self.EKLER, beklenen.split()):
                if sonuc == "-":
                    continue
                with self.subTest(sozcuk=sozcuk, tur=tur):
                    self.assertEqual(t.ek(sozcuk, tur, **secenek), f"{sozcuk}'{sonuc}")

    def test_ozel_adlar(self):
        self.kontrol({
            "İstanbul": "da dan a u un la lar",
            "Ankara": "da dan ya yı nın yla lar",
            "İzmir": "de den e i in le ler",
            "Kars": "ta tan a ı ın la lar",
            "Türkiye": "de den ye yi nin yle ler",
            "Mehmet": "te ten e i in le ler",
            "Ordu": "da dan ya yu nun yla lar",
            "Düzce": "de den ye yi nin yle ler",
            "Iğdır": "da dan a ı ın la lar",
            "Üsküdar": "da dan a ı ın la lar",
            "Göktürk": "te ten e ü ün le ler",
            "Bolu": "da dan ya yu nun yla lar",
            "Kemal": "de den e i in le ler",
            "Paris": "te ten e i in le ler",
        })

    def test_sayilar(self):
        self.kontrol({
            "0": "da dan a ı ın la lar",
            "1": "de den e i in le ler",
            "2": "de den ye yi nin yle ler",
            "3": "te ten e ü ün le ler",
            "4": "te ten e ü ün le ler",
            "5": "te ten e i in le ler",
            "6": "da dan ya yı nın yla lar",
            "7": "de den ye yi nin yle ler",
            "8": "de den e i in le ler",
            "9": "da dan a u un la lar",
            "10": "da dan a u un la lar",
            "40": "ta tan a ı ın la lar",
            "60": "ta tan a ı ın la lar",
            "70": "te ten e i in le ler",
            "100": "de den e ü ün le ler",
            "1000": "de den e i in le ler",
            "2023": "te ten e ü ün le ler",
            "2026": "da dan ya yı nın yla lar",
            "1.000.000": "da dan a u un la lar",
            "3,5": "te ten e i in le ler",
            "2,50": "de den ye yi nin yle ler",
        })

    def test_sayiyla_biten_yazilar(self):
        beklenen = {
            ("29 Ekim 1923", "de"): "29 Ekim 1923'te", ("16.12.2026", "den"): "16.12.2026'dan",
            ("%50", "si"): "%50'si", ("%40", "si"): "%40'ı", ("yüzde 6", "si"): "yüzde 6'sı",
            ("A4", "e"): "A4'e", ("F-16", "ler"): "F-16'lar", ("COVID-19", "in"): "COVID-19'un",
            ("14:30", "de"): "14:30'da", ("17:00", "de"): "17:00'de", ("09.05", "den"): "09.05'ten",
            ("00:00", "e"): "00:00'a", ("-3", "e"): "-3'e", ("1.250", "e"): "1.250'ye",
        }
        for (yazi, tur), sonuc in beklenen.items():
            with self.subTest(yazi=yazi, tur=tur):
                self.assertEqual(t.ek(yazi, tur), sonuc)

    def test_kisaltmalar(self):
        self.kontrol({
            "TBMM": "de den ye yi nin yle ler",
            "TDK": "de den ye yi nin yle ler",
            "CHP": "de den ye yi nin yle ler",
            "NATO": "da dan ya yu nun yla lar",
            "ODTÜ": "de den ye yü nün yle ler",
            "B": "de den ye yi nin yle ler",
        })
        self.assertEqual(t.ek("ABD", "e", kisaltma=True), "ABD'ye")
        self.assertEqual(t.ek("TBMM", "e", kisaltma=False), "TBMM'e")

    def test_unluyle_baslayan_kisaltmalar(self):
        for kisaltma, beklenen in {
            "ABD": "ABD'ye", "ATM": "ATM'ye", "AVM": "AVM'ye", "AKP": "AKP'ye", "ÖSYM": "ÖSYM'ye",
            "İBB": "İBB'ye", "IMF": "IMF'ye", "USB": "USB'ye", "EFT": "EFT'ye", "AB": "AB'ye",
            "A.Ş.": "A.Ş.'ye", "T.C.": "T.C.'ye",
            # büyük harfle yazılmış sözcükler ve sözcük gibi okunan kısaltmalar
            "ÜST": "ÜST'e", "ALT": "ALT'a", "İLK": "İLK'e", "KARS": "KARS'a", "AFAD": "AFAD'a",
            "İZMİR": "İZMİR'e", "YÖK": "YÖK'e", "ASLI": "ASLI'ya", "EV": "EV'e",
        }.items():
            with self.subTest(kisaltma=kisaltma):
                self.assertEqual(t.ek(kisaltma, "e"), beklenen)
        self.assertEqual(t.ek("ATM", "e", kisaltma=False), "ATM'a")

    def test_kisaltma_son_sozcukten_anlasilir(self):
        self.assertEqual(t.ek("yeni TDK", "de"), "yeni TDK'de")
        self.assertEqual(t.ek("Galatasaray SK", "e"), "Galatasaray SK'ye")
        self.assertEqual(t.ek("Örnek Gıda A.Ş.", "in"), "Örnek Gıda A.Ş.'nin")
        self.assertEqual(t.ek("eski CHP", "li"), "eski CHP'li")
        self.assertEqual(t.ek("TBMM Başkanı", "e", iyelikli=True), "TBMM Başkanı'na")
        self.assertEqual(t.soru_eki("bu bir ATM"), "bu bir ATM mi")

    def test_birimler_sozcuk_gibi_okunur(self):
        self.kontrol({
            "5 km": "de den ye yi nin yle ler",
            "20 cm": "de den ye yi nin yle ler",
            "3 kg": "da dan a ı ın la lar",
            "250 g": "da dan a ı ın la lar",
            "2 lt": "de den ye yi nin yle ler",
            "15 dk": "da dan ya yı nın yla lar",
            "120 m²": "de den ye yi nin yle ler",
            "4 m³": "te ten e ü ün le ler",
            "3,5 m": "de den ye yi nin yle ler",
            "100m": "de den ye yi nin yle ler",
            "km": "de den ye yi nin yle ler",
        })
        self.assertEqual([t.ek("5 kg", tur) for tur in ("lik", "li")], ["5 kg'lık", "5 kg'lı"])
        self.assertEqual((t.soru_eki("5 kg"), t.de_baglaci("5 kg")), ("5 kg mı", "5 kg da"))
        self.assertEqual(t.okunus("5 km"), "kilometre")
        # birim olmayanlar değişmez
        self.assertEqual(t.ek("10 TL", "e"), "10 TL'ye")
        self.assertEqual(t.ek("KM", "in"), "KM'nin")
        self.assertEqual(t.ek("5 km", "e", kisaltma=False), "5 km'e")
        self.assertEqual(t.ek("elma", "i"), "elma'yı")

    def test_ek_adlari_ve_yazilislari(self):
        for tur in ("bulunma", "da", "ta", "te", "DE"):
            self.assertEqual(t.ek("Rize", tur), "Rize'de")
        self.assertEqual(t.ek("Rize", "yönelme"), "Rize'ye")
        self.assertEqual(t.ek("Rize", "ile"), "Rize'yle")
        with self.assertRaises(ValueError):
            t.ek("Rize", "xyz")
        with self.assertRaises(ValueError):
            t.ek("...", "de")

    def test_bildirme(self):
        for sozcuk, beklenen in {
            "Ankara": "Ankara'dır", "İzmir": "İzmir'dir", "Ordu": "Ordu'dur", "Kars": "Kars'tır",
            "Ürgüp": "Ürgüp'tür", "Kemal": "Kemal'dir", "Ağrı Dağı": "Ağrı Dağı'dır",
            "2023": "2023'tür", "40": "40'tır", "14:30": "14:30'dur", "TBMM": "TBMM'dir",
        }.items():
            for tur in ("dir", "tür", "bildirme"):
                with self.subTest(sozcuk=sozcuk, tur=tur):
                    self.assertEqual(t.ek(sozcuk, tur), beklenen)
        # Ünsüzle başlayan ek: yumuşama, ünlü düşmesi ve ikizleşme olmaz.
        for sozcuk, beklenen in {"kitap": "kitaptır", "ağız": "ağızdır", "hak": "haktır",
                                 "saat": "saattir", "su": "sudur"}.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual(t.ek(sozcuk, "dir", kesme=False), beklenen)

    def test_yapim_ekleri(self):
        beklenenler = {
            "li": {"Ankara": "Ankaralı", "İstanbul": "İstanbullu", "Muş": "Muşlu", "Ürgüp": "Ürgüplü",
                   "Beyoğlu": "Beyoğlulu", "Kuşadası": "Kuşadalı", "saat": "saatli", "su": "sulu"},
            "siz": {"şeker": "şekersiz", "tuz": "tuzsuz", "süt": "sütsüz", "akıl": "akılsız"},
            "lik": {"kitap": "kitaplık", "göz": "gözlük", "Türk": "Türklük"},
            "ci": {"simit": "simitçi", "gazete": "gazeteci", "yol": "yolcu", "gözlük": "gözlükçü",
                   "futbol": "futbolcü"},
            "ce": {"Türk": "Türkçe", "Alman": "Almanca", "Rus": "Rusça", "İngiliz": "İngilizce"},
        }
        for tur, sozcukler in beklenenler.items():
            for sozcuk, beklenen in sozcukler.items():
                with self.subTest(sozcuk=sozcuk, tur=tur):
                    self.assertEqual(t.ek(sozcuk, tur), beklenen)
        self.assertEqual(t.ek("simit", "çı"), "simitçi")

    def test_yapim_eki_rakam_ve_kisaltmadan_ayrilir(self):
        self.assertEqual(t.ek("5", "li"), "5'li")
        self.assertEqual(t.ek("10", "lik"), "10'luk")
        self.assertEqual(t.ek("CHP", "li"), "CHP'li")
        self.assertEqual(t.ek("ABD", "li", kisaltma=True), "ABD'li")
        self.assertEqual(t.ek("5", "li", kesme=False), "5li")

    def test_rakamla_sira_sayisi(self):
        beklenen = {"1": "1'inci", "2": "2'nci", "3": "3'üncü", "4": "4'üncü", "5": "5'inci",
                    "6": "6'ncı", "9": "9'uncu", "10": "10'uncu", "20": "20'nci",
                    "40": "40'ıncı", "100": "100'üncü", "1000": "1000'inci", "15": "15'inci"}
        for sayi, yazi in beklenen.items():
            with self.subTest(sayi=sayi):
                self.assertEqual(t.ek(sayi, "inci"), yazi)
        self.assertEqual(t.ek("3", "sıra"), "3'üncü")
        self.assertEqual(t.ek("3", "ncı"), "3'üncü")

    def test_kesmesiz(self):
        self.assertEqual(t.ek("masa", "de", kesme=False), "masada")
        self.assertEqual(t.ek("saat", "e", kesme=False), "saate")

    def test_cins_adlarda_unsuz_yumusamasi(self):
        beklenen = {
            "kitap": "kitapta kitaba kitabı kitabın kitapla",
            "ağaç": "ağaçta ağaca ağacı ağacın ağaçla",
            "ekmek": "ekmekte ekmeğe ekmeği ekmeğin ekmekle",
            "çocuk": "çocukta çocuğa çocuğu çocuğun çocukla",
            "renk": "renkte renge rengi rengin renkle",
            "kanat": "kanatta kanada kanadı kanadın kanatla",
            "kap": "kapta kaba kabı kabın kapla",
            "dört": "dörtte dörde dördü dördün dörtle",
            "gök": "gökte göğe göğü göğün gökle",
            # yumuşamayanlar: tek heceliler, t ile biten alıntılar, istisnalar
            "top": "topta topa topu topun topla",
            "saç": "saçta saça saçı saçın saçla",
            "devlet": "devlette devlete devleti devletin devletle",
            "saat": "saatte saate saati saatin saatle",
            "hukuk": "hukukta hukuka hukuku hukukun hukukla",
            "masa": "masada masaya masayı masanın masayla",
        }
        for sozcuk, sonuclar in beklenen.items():
            for tur, sonuc in zip(("de", "e", "i", "in", "le"), sonuclar.split()):
                with self.subTest(sozcuk=sozcuk, tur=tur):
                    self.assertEqual(t.ek(sozcuk, tur, kesme=False), sonuc)
        self.assertEqual(t.ek("Ali'nin kitap", "i", kesme=False), "Ali'nin kitabı")

    def test_yumusama_listeleri(self):
        beklenen = {
            # tek heceli ama yumuşar
            "cep": "cebi", "grup": "grubu", "güç": "gücü", "burç": "burcu", "cilt": "cildi",
            "tat": "tadı", "bant": "bandı", "çok": "çoğu", "denk": "dengi",
            # t ile biter ama yumuşar
            "senet": "senedi", "vücut": "vücudu", "simit": "simidi", "standart": "standardı",
            "şerit": "şeridi", "metot": "metodu", "tehdit": "tehdidi", "evlat": "evladı",
            # çok heceli ama yumuşamaz
            "tasdik": "tasdiki", "teşvik": "teşviki", "emlak": "emlaki", "iştirak": "iştiraki",
            "erzak": "erzakı",
            # listeye benzeyen ama kurala uyanlar
            "süt": "sütü", "kart": "kartı", "suç": "suçu", "küp": "küpü", "bulut": "bulutu",
            "sepet": "sepeti", "plastik": "plastiği",
        }
        for sozcuk, sonuc in beklenen.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual(t.ek(sozcuk, "i", kesme=False), sonuc)

    def test_g_ile_bitenler(self):
        self.assertEqual([t.ek("katalog", tur, kesme=False) for tur in ("i", "e", "in", "de", "iyelik")],
                         ["kataloğu", "kataloğa", "kataloğun", "katalogda", "kataloğu"])
        self.assertEqual(t.ek("psikolog", "e", kesme=False), "psikoloğa")
        self.assertEqual(t.ek("pedagog", "i", kesme=False), "pedagoğu")
        for sozcuk, sonuc in {"blog": "blogu", "lig": "ligi", "miting": "mitingi", "morg": "morgu"}.items():
            self.assertEqual(t.ek(sozcuk, "i", kesme=False), sonuc)
        self.assertEqual(t.ek("Prolog", "i"), "Prolog'u")  # özel adda yazıya geçmez
        self.assertEqual(t.ek("katalog", "i", kesme=False, yumusama=False), "katalogu")

    def test_ince_ek_alan_alintilar(self):
        beklenen = {
            "kalp": "kalpte kalbe kalbi kalbin kalple",
            "harf": "harfte harfe harfi harfin harfle",
            "dikkat": "dikkatte dikkate dikkati dikkatin dikkatle",
            "seyahat": "seyahatte seyahate seyahati seyahatin seyahatle",
            "futbol": "futbolde futbole futbolü futbolün futbolle",
            "ihtimal": "ihtimalde ihtimale ihtimali ihtimalin ihtimalle",
            "idrak": "idrakte idrake idraki idrakin idrakle",
            # benzer bitişli ama kalın kalanlar
            "sanat": "sanatta sanata sanatı sanatın sanatla",
            "kanal": "kanalda kanala kanalı kanalın kanalla",
        }
        for sozcuk, sonuclar in beklenen.items():
            for tur, sonuc in zip(("de", "e", "i", "in", "le"), sonuclar.split()):
                with self.subTest(sozcuk=sozcuk, tur=tur):
                    self.assertEqual(t.ek(sozcuk, tur, kesme=False), sonuc)

    def test_cins_adlarda_unlu_dusmesi(self):
        beklenen = {
            "ağız": "ağızda ağza ağzı ağzın ağızla",
            "burun": "burunda burna burnu burnun burunla",
            "oğul": "oğulda oğla oğlu oğlun oğulla",
            "şehir": "şehirde şehre şehri şehrin şehirle",
            "isim": "isimde isme ismi ismin isimle",
            "göğüs": "göğüste göğse göğsü göğsün göğüsle",
            "vakit": "vakitte vakte vakti vaktin vakitle",
        }
        for sozcuk, sonuclar in beklenen.items():
            for tur, sonuc in zip(("de", "e", "i", "in", "le"), sonuclar.split()):
                with self.subTest(sozcuk=sozcuk, tur=tur):
                    self.assertEqual(t.ek(sozcuk, tur, kesme=False), sonuc)
        self.assertEqual(t.ek("Ömür", "e"), "Ömür'e")  # özel adda ünlü düşmez
        self.assertEqual(t.ek("kalem", "i", kesme=False), "kalemi")

    def test_cins_adlarda_unsuz_ikizlesmesi(self):
        beklenen = {
            "hak": "hakta hakka hakkı hakkın hakla",
            "his": "histe hisse hissi hissin hisle",
            "af": "afta affa affı affın afla",
            "tıp": "tıpta tıbba tıbbı tıbbın tıpla",
            "ret": "rette redde reddi reddin retle",
            "sır": "sırda sırra sırrı sırrın sırla",
        }
        for sozcuk, sonuclar in beklenen.items():
            for tur, sonuc in zip(("de", "e", "i", "in", "le"), sonuclar.split()):
                with self.subTest(sozcuk=sozcuk, tur=tur):
                    self.assertEqual(t.ek(sozcuk, tur, kesme=False), sonuc)
        self.assertEqual(t.ek("telif hak", "iyelik", kesme=False), "telif hakkı")
        self.assertEqual(t.ek("Hak", "e"), "Hak'a")  # kesmeli yazımda ünsüz değişmez
        self.assertEqual(t.ek("sır", "i", kesme=False, yumusama=False), "sırı")

    def test_sapkali_unluler(self):
        beklenen = {
            ("kâr", "i"): "kârı", ("rüzgâr", "i"): "rüzgârı", ("dükkân", "e"): "dükkâna",
            ("mekân", "de"): "mekânda", ("hâl", "i"): "hâli", ("istiklâl", "in"): "istiklâlin",
            ("millî", "ler"): "millîler", ("resmî", "e"): "resmîye",
        }
        for (sozcuk, tur), sonuc in beklenen.items():
            with self.subTest(sozcuk=sozcuk, tur=tur):
                self.assertEqual(t.ek(sozcuk, tur, kesme=False), sonuc)
        self.assertEqual(t.ek("Hakkâri", "e"), "Hakkâri'ye")
        self.assertEqual(t.ek("KÂR", "in"), "KÂR'ın")  # ünlüsüz kısaltma sanılmaz

    def test_iyelik(self):
        beklenen = {"masa": "masası", "kapı": "kapısı", "ütü": "ütüsü", "kalem": "kalemi",
                    "kitap": "kitabı", "çocuk": "çocuğu", "ağız": "ağzı", "renk": "rengi",
                    "saat": "saati", "top": "topu", "göz": "gözü"}
        for sozcuk, sonuc in beklenen.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual(t.ek(sozcuk, "iyelik", kesme=False), sonuc)
        for tur in ("si", "sı", "su", "sü", "iyelik"):
            self.assertEqual(t.ek("Ankara", tur), "Ankara'sı")
        self.assertEqual(t.ek("İzmir", "iyelik"), "İzmir'i")
        self.assertEqual(t.ek("Ankara", "i"), "Ankara'yı")  # "i" belirtme ekidir

    def test_kisi_iyelik_ekleri(self):
        beklenen = {
            "ev": "evim evin evimiz eviniz evleri",
            "araba": "arabam araban arabamız arabanız arabaları",
            "ütü": "ütüm ütün ütümüz ütünüz ütüleri",
            "kitap": "kitabım kitabın kitabımız kitabınız kitapları",
            "çocuk": "çocuğum çocuğun çocuğumuz çocuğunuz çocukları",
            "ağız": "ağzım ağzın ağzımız ağzınız ağızları",
            "hak": "hakkım hakkın hakkımız hakkınız hakları",
            "saat": "saatim saatin saatimiz saatiniz saatleri",
            "su": "suyum suyun suyumuz suyunuz suları",
        }
        kisiler = ("benim", "senin", "bizim", "sizin", "onların")
        for sozcuk, sonuclar in beklenen.items():
            for kisi, sonuc in zip(kisiler, sonuclar.split()):
                with self.subTest(sozcuk=sozcuk, kisi=kisi):
                    self.assertEqual(t.ek(sozcuk, kisi, kesme=False), sonuc)
        self.assertEqual([t.ek("İstanbul", kisi) for kisi in kisiler],
                         ["İstanbul'um", "İstanbul'un", "İstanbul'umuz", "İstanbul'unuz", "İstanbul'ları"])
        self.assertEqual(t.ek(t.ek("kitap", "benim", kesme=False), "e", kesme=False), "kitabıma")
        self.assertEqual(t.ek("Rize", "in"), "Rize'nin")  # "in" ilgi eki olarak kalır

    def test_iyelik_ekiyle_biten_adlar(self):
        self.kontrol({
            "Ağrı Dağı": "nda ndan na nı nın yla lar",
            "Van Gölü": "nde nden ne nü nün yle ler",
            "Ege Denizi": "nde nden ne ni nin yle ler",
            "Ankara Üniversitesi": "nde nden ne ni nin yle ler",
            "Türkiye Cumhuriyeti": "nde nden ne ni nin yle ler",
            "BOĞAZİÇİ KÖPRÜSÜ": "nde nden ne nü nün yle ler",
            "Beyoğlu": "nda ndan na nu nun yla lar",
            "Kuşadası": "nda ndan na nı nın yla lar",
            # ünlüyle bitse de iyelik eki taşımayanlar
            "Ağrı": "da dan ya yı nın yla lar",
            "Ordu": "da dan ya yu nun yla lar",
            "Kasımpaşa Mahalle": "de den ye yi nin yle ler",
        })
        self.assertEqual(t.ek("Topkapı", "e", iyelikli=True), "Topkapı'na")
        self.assertEqual(t.ek("Van Gölü", "e", iyelikli=False), "Van Gölü'ye")
        self.assertEqual([t.ek("çocuğun kitabı", tur, kesme=False, iyelikli=True) for tur in ("e", "de", "i")],
                         ["çocuğun kitabına", "çocuğun kitabında", "çocuğun kitabını"])
        self.assertEqual(t.ek("evleri", "den", kesme=False, iyelikli=True), "evlerinden")

    def test_unlu_dusmesi_alintilar(self):
        beklenen = {"izin": "izni izne izinde", "şekil": "şekli şekle şekilde", "emir": "emri emre emirde",
                    "asıl": "aslı asla asılda", "ufuk": "ufku ufka ufukta", "lütuf": "lütfu lütfa lütufta",
                    "keşif": "keşfi keşfe keşifte", "hüzün": "hüznü hüzne hüzünde", "vakit": "vakti vakte vakitte",
                    "şahıs": "şahsı şahsa şahısta", "özür": "özrü özre özürde", "tavır": "tavrı tavra tavırda",
                    "mühür": "mührü mühre mühürde", "asır": "asrı asra asırda", "ritim": "ritmi ritme ritimde",
                    "nefis": "nefsi nefse nefiste", "beyit": "beyti beyte beyitte", "fesih": "feshi feshe fesihte",
                    "meyil": "meyli meyle meyilde", "geniz": "genzi genze genizde", "atıf": "atfı atfa atıfta",
                    # ünlü düşerken ünsüz de yumuşar
                    "lahit": "lahdi lahde lahitte",
                    "kayıt": "kaydı kayda kayıtta", "kayıp": "kaybı kayba kayıpta",
                    "kutup": "kutbu kutba kutupta", "nakit": "nakdi nakde nakitte", "akit": "akdi akde akitte"}
        for sozcuk, bicimler in beklenen.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual([t.ek(sozcuk, tur, kesme=False) for tur in ("i", "e", "de")], bicimler.split())
        self.assertEqual(t.ek("nüfus kayıt", "iyelik", kesme=False), "nüfus kaydı")
        self.assertEqual(t.ek("kayıt", "i", kesme=False, yumusama=False), "kaytı")

    def test_su(self):
        self.assertEqual([t.ek("su", tur, kesme=False) for tur in ("ilgi", "iyelik", "i", "e", "de", "le")],
                         ["suyun", "suyu", "suyu", "suya", "suda", "suyla"])
        self.assertEqual(t.ek("içme su", "iyelik", kesme=False), "içme suyu")
        self.assertEqual(t.ek("akarsu", "in", kesme=False), "akarsuyun")
        self.assertEqual(t.ek("koşu", "in", kesme=False), "koşunun")  # yalnızca listedekiler

    def test_zamirler(self):
        turler = ("i", "e", "de", "den", "in", "le")
        for zamir, beklenen in {
            "ben": "beni bana bende benden benim benimle",
            "sen": "seni sana sende senden senin seninle",
            "o": "onu ona onda ondan onun onunla",
            "bu": "bunu buna bunda bundan bunun bununla",
            "şu": "şunu şuna şunda şundan şunun şununla",
            "biz": "bizi bize bizde bizden bizim bizimle",
            "siz": "sizi size sizde sizden sizin sizinle",
            "onlar": "onları onlara onlarda onlardan onların onlarla",
            "kim": "kimi kime kimde kimden kimin kiminle",
            "ne": "neyi neye nede neden neyin neyle",
            "kendi": "kendini kendine kendinde kendinden kendinin kendiyle",
            "hepsi": "hepsini hepsine hepsinde hepsinden hepsinin hepsiyle",
            "öteki": "ötekini ötekine ötekinde ötekinden ötekinin ötekiyle",
        }.items():
            with self.subTest(zamir=zamir):
                self.assertEqual([t.ek(zamir, tur, kesme=False) for tur in turler], beklenen.split())
        self.assertEqual(t.ek("bu", "ler", kesme=False), "bunlar")
        self.assertEqual(t.ek("o", "siz", kesme=False), "onsuz")
        self.assertEqual(t.ek("o", "dir", kesme=False), "odur")

    def test_zamir_yazimi(self):
        self.assertEqual(t.ek("Ben", "e", kesme=False), "Bana")
        self.assertEqual(t.ek("Şu", "i", kesme=False), "Şunu")
        self.assertEqual(t.ek("O", "e", kesme=False), "Ona")
        self.assertEqual(t.ek("işte bu", "e", kesme=False), "işte buna")
        # Kesmeyle ek alan yazı özel addır, zamir değil.
        self.assertEqual(t.ek("Ben", "e"), "Ben'e")
        # Zamirle biten başka sözcükler etkilenmez.
        self.assertEqual(t.ek("beden", "e", kesme=False), "bedene")
        self.assertEqual(t.ek("tabu", "i", kesme=False), "tabuyu")

    def test_ozel_adlarda_yumusama_yazilmaz(self):
        self.assertEqual(t.ek("Mehmet", "e"), "Mehmet'e")
        self.assertEqual(t.ek("Sinop", "i"), "Sinop'u")
        self.assertEqual(t.ek("Mehmet", "e", kesme=False, yumusama=False), "Mehmete")
        self.assertEqual(t.ek("kitap", "i", kesme=False, yumusama=False), "kitapı")

    def test_okunus(self):
        self.assertEqual(t.okunus("2023"), "iki bin yirmi üç")
        self.assertEqual(t.okunus("TDK"), "ke")
        self.assertEqual(t.okunus("NATO"), "nato")


class AyriYazilanlar(unittest.TestCase):
    def test_soru_eki(self):
        beklenen = {
            "hazır": "mı", "güzel": "mi", "doğru": "mu", "ölçü": "mü", "geliyor": "mu",
            "saat": "mi", "Kemal": "mi", "rol": "mü", "rüzgâr": "mı", "TBMM": "mi", "2023": "mü",
            "2026": "mı", "17:00": "mi", "Van Gölü": "mü",
        }
        for sozcuk, son in beklenen.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual(t.soru_eki(sozcuk), f"{sozcuk} {son}")
        self.assertEqual(t.soru_eki("ABD", kisaltma=True), "ABD mi")
        self.assertEqual(t.soru_eki("  hazır "), "hazır mı")

    def test_de_baglaci(self):
        for sozcuk, son in {"Mehmet": "de", "kitap": "da", "Ankara": "da", "saat": "de",
                            "TDK": "de", "2024": "de", "40": "da"}.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual(t.de_baglaci(sozcuk), f"{sozcuk} {son}")
        # Bulunma ekiyle karışmasın: o bitişiktir ve sertleşir.
        self.assertEqual((t.ek("Mehmet", "de"), t.de_baglaci("Mehmet")), ("Mehmet'te", "Mehmet de"))

    def test_bos(self):
        for islem in (t.soru_eki, t.de_baglaci, lambda s: t.ek(s, "de")):
            for bos in ("", "  ", "?"):
                with self.subTest(bos=bos), self.assertRaises(ValueError):
                    islem(bos)


class Ondalik(unittest.TestCase):
    ORNEKLER = {"3,5": "üç virgül beş", "0,05": "sıfır virgül sıfır beş", "2,50": "iki virgül elli",
                "-1.250,125": "eksi bin iki yüz elli virgül yüz yirmi beş", "7,00": "yedi virgül sıfır sıfır",
                "12": "on iki", "0": "sıfır"}

    def test_yazi(self):
        for sayi, yazi in self.ORNEKLER.items():
            with self.subTest(sayi=sayi):
                self.assertEqual(t.ondalik_yazi(sayi), yazi)
        self.assertEqual(t.ondalik_yazi(0.1), "sıfır virgül bir")  # kayan nokta artığı görünmez
        self.assertEqual(t.ondalik_yazi(3.0), "üç")
        self.assertEqual(t.ondalik_yazi(1e-7), "sıfır virgül sıfır sıfır sıfır sıfır sıfır sıfır bir")
        self.assertEqual(t.ondalik_yazi(Decimal("-0.5")), "eksi sıfır virgül beş")

    def test_oku(self):
        for sayi, yazi in self.ORNEKLER.items():
            with self.subTest(yazi=yazi):
                okunan = t.ondalik_oku(yazi)
                self.assertEqual(str(okunan), sayi.replace(".", "").replace(",", "."))
        self.assertEqual(t.ondalik_oku("ÜÇVİRGÜLSIFIRBEŞ"), Decimal("3.05"))

    def test_gidis_donus(self):
        for n in range(-1500, 1500, 7):
            deger = Decimal(n).scaleb(-2)
            with self.subTest(deger=deger):
                self.assertEqual(t.ondalik_oku(t.ondalik_yazi(deger)), deger)

    def test_hatalar(self):
        for yanlis in ("", "elma", "3,5,1", "3,"):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.ondalik_yazi(yanlis)
        for sonsuz in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                t.ondalik_yazi(sonsuz)
        for yanlis in ("", "virgül beş", "üç virgül", "üç virgül eksi beş", "eksi eksi üç",
                       "üç virgül beş virgül bir", "eksi sıfır virgül sıfır"):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.ondalik_oku(yanlis)
        with self.assertRaises(TypeError):
            t.ondalik_oku(3.5)


class SayiBicimle(unittest.TestCase):
    def test_ornekler(self):
        beklenen = {0: "0", 999: "999", 1000: "1.000", -1234567: "-1.234.567", 1234567.5: "1.234.567,5",
                    3.0: "3", 0.1: "0,1", 1e-7: "0,0000001", "1250,50": "1.250,50", "1.250": "1.250",
                    Decimal("2.50"): "2,50", 10 ** 30: "1" + ".000" * 10}
        for sayi, yazi in beklenen.items():
            with self.subTest(sayi=sayi):
                self.assertEqual(t.sayi_bicimle(sayi), yazi)

    def test_basamak(self):
        for sayi, basamak, yazi in [(1250, 2, "1.250,00"), (1234.565, 2, "1.234,57"), (999.995, 2, "1.000,00"),
                                    (2.5, 0, "3"), (-2.5, 0, "-3"), (-0.001, 2, "0,00"), (0.05, 1, "0,1"),
                                    (10 ** 30, 1, "1" + ".000" * 10 + ",0")]:
            with self.subTest(sayi=sayi, basamak=basamak):
                self.assertEqual(t.sayi_bicimle(sayi, basamak), yazi)

    def test_bicimlenen_metin_ayni_degere_okunur(self):
        for n in range(-2_000_000, 2_000_000, 7919):
            yazi = t.sayi_bicimle(Decimal(n).scaleb(-2))
            with self.subTest(yazi=yazi):
                self.assertEqual(t.sayi_bicimle(yazi), yazi)
                self.assertEqual(Decimal(yazi.replace(".", "").replace(",", ".")), Decimal(n).scaleb(-2))

    def test_hatalar(self):
        for yanlis in ("", "elma", "1.25.0", float("nan"), float("inf")):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.sayi_bicimle(yanlis)
        for basamak in (-1, 1.5, True):
            with self.subTest(basamak=basamak), self.assertRaises(ValueError):
                t.sayi_bicimle(5, basamak)


class Ulestirme(unittest.TestCase):
    def test_ornekler(self):
        beklenen = {
            1: "birer", 2: "ikişer", 3: "üçer", 4: "dörder", 5: "beşer", 6: "altışar", 7: "yedişer",
            8: "sekizer", 9: "dokuzar", 10: "onar", 20: "yirmişer", 30: "otuzar", 40: "kırkar",
            50: "ellişer", 60: "altmışar", 70: "yetmişer", 80: "seksener", 90: "doksanar",
            14: "on dörder", 100: "yüzer", 200: "iki yüzer", 150: "yüz ellişer",
            1000: "biner", 2000: "ikişer bin", 2500: "iki bin beş yüzer", 25_000: "yirmi beşer bin",
            100_000: "yüzer bin", 1_000_000: "birer milyon", 1_001_000: "bir milyon biner",
            5_000_000_000: "beşer milyar",
        }
        for sayi, yazi in beklenen.items():
            with self.subTest(sayi=sayi):
                self.assertEqual(t.ulestirme_sayi(sayi), yazi)

    def test_hatalar(self):
        for yanlis in (0, -3):
            with self.assertRaises(ValueError):
                t.ulestirme_sayi(yanlis)
        for yanlis in (2.5, "3", True):
            with self.assertRaises(TypeError):
                t.ulestirme_sayi(yanlis)


class Harf(unittest.TestCase):
    def test_buyuk_kucuk(self):
        self.assertEqual(t.kucuk_harf("IŞIK İZMİR"), "ışık izmir")
        self.assertEqual(t.buyuk_harf("ışık izmir"), "IŞIK İZMİR")
        self.assertEqual(t.buyuk_harf(t.kucuk_harf("Iğdır İl")), "IĞDIR İL")
        self.assertNotEqual("İ".lower(), "i")  # Python'un kendisi yanlış yapar

    def test_baslik(self):
        self.assertEqual(t.baslik("istanbul'da IĞDIR (ırmak)"), "İstanbul'da Iğdır (Irmak)")
        self.assertEqual(t.baslik("  iki   boşluk "), "  İki   Boşluk ")

    def test_baslik_baglac_kucuk(self):
        for metin, beklenen in {
            "suç ve ceza": "Suç ve Ceza",
            "SAVAŞ VE BARIŞ": "Savaş ve Barış",
            "ya hep ya hiç": "Ya Hep ya Hiç",
            "ve çanlar kimin için çalıyor": "Ve Çanlar Kimin İçin Çalıyor",
            "küçük kara balık mı?": "Küçük Kara Balık mı?",
            "cumhuriyet: ve sonrası": "Cumhuriyet: Ve Sonrası",
            "- de ki": "- De ki",
            "veda  ile\nkimse": "Veda  ile\nKimse",
        }.items():
            with self.subTest(metin=metin):
                self.assertEqual(t.baslik(metin, baglac_kucuk=True), beklenen)
        self.assertEqual(t.baslik("suç ve ceza"), "Suç Ve Ceza")
        self.assertEqual(t.baslik("", baglac_kucuk=True), "")

    def test_sirala(self):
        karisik = ["şeker", "çay", "cam", "dal", "ıhlamur", "incir", "Zeytin", "sabun",
                   "öğle", "ot", "uzay", "ülke", "Çiçek", "ağaç", "gül", "ğ", "hece"]
        self.assertEqual(t.sirala(karisik), [
            "ağaç", "cam", "çay", "Çiçek", "dal", "gül", "ğ", "hece", "ıhlamur", "incir",
            "ot", "öğle", "sabun", "şeker", "uzay", "ülke", "Zeytin"])
        self.assertEqual(t.sirala(["b", "a", "c"], ters=True), ["c", "b", "a"])
        self.assertEqual(t.sirala(["Ali Veli", "Alican", "Ali"]), ["Ali", "Ali Veli", "Alican"])
        self.assertEqual(t.sirala(["10", "2", "a"])[-1], "a")

    def test_ayrisik_harfler(self):
        """macOS dosya adlarındaki gibi harfle işareti ayrı duran yazım da tanınır."""
        def ayir(metin):
            return unicodedata.normalize("NFD", metin)
        self.assertNotEqual(ayir("ş"), "ş")
        self.assertEqual(t.kucuk_harf(ayir("IŞIK İZMİR")), "ışık izmir")
        self.assertEqual(t.buyuk_harf(ayir("ışık izmir")), "IŞIK İZMİR")
        sirali = ["cam", "çay", "dal", "sabun", "şeker"]
        self.assertEqual(t.sirala([ayir(s) for s in reversed(sirali)]), [ayir(s) for s in sirali])
        self.assertEqual(t.ek(ayir("ağaç"), "i", kesme=False), "ağacı")
        self.assertEqual(t.ek(ayir("Gümüş"), "de"), "Gümüş'te")
        self.assertEqual(t.hecele(ayir("Güneş")), ["Gü", "neş"])
        self.assertEqual(t.slug(ayir("Iğdır İli")), "igdir-ili")

    def test_slug(self):
        self.assertEqual(t.slug("Çok Güzel Şehir: İstanbul & Iğdır!"),
                         "cok-guzel-sehir-istanbul-igdir")
        self.assertEqual(t.slug("Café — Ünlü", "_"), "cafe_unlu")
        self.assertEqual(t.slug("!!!"), "")


class Dogrula(unittest.TestCase):
    def test_tckn(self):
        self.assertTrue(t.tckn_gecerli("10000000146"))
        self.assertTrue(t.tckn_gecerli(10000000146))
        for yanlis in ("10000000147", "10000000156", "00000000146", "1000000014", "1000000014a", ""):
            with self.subTest(yanlis=yanlis):
                self.assertFalse(t.tckn_gecerli(yanlis))

    def test_vkn(self):
        self.assertTrue(t.vkn_gecerli("1234567890"))
        self.assertTrue(t.vkn_gecerli(" 1234567890 "))
        for yanlis in ("123456789", "12345678901", "123456789a", "0000000000", "", "١٢٣٤٥٦٧٨٩٠"):
            with self.subTest(yanlis=yanlis):
                self.assertFalse(t.vkn_gecerli(yanlis))

    def test_vkn_tek_hane_hatasini_yakalar(self):
        """Hangi hane hangi rakamla değişirse değişsin sağlama tutmaz."""
        dogru = "1234567890"
        for i, hane in enumerate(dogru):
            for rakam in set("0123456789") - {hane}:
                with self.subTest(i=i, rakam=rakam):
                    self.assertFalse(t.vkn_gecerli(dogru[:i] + rakam + dogru[i + 1:]))

    def test_iban(self):
        iban = "TR330006100519786457841326"
        self.assertTrue(t.iban_gecerli(iban))
        self.assertTrue(t.iban_gecerli("tr33 0006 1005 1978 6457 8413 26"))
        self.assertTrue(t.iban_gecerli("DE89370400440532013000"))
        self.assertFalse(t.iban_gecerli(iban[:-1] + "7"))
        self.assertFalse(t.iban_gecerli("TR33000610051978645784132"))
        self.assertFalse(t.iban_gecerli("TR33A006100519786457841326"))
        self.assertEqual(t.iban_bicimle(iban), "TR33 0006 1005 1978 6457 8413 26")


class Telefon(unittest.TestCase):
    def test_bicimle(self):
        for yazi in ("05321234567", "5321234567", "+905321234567", "00905321234567", "905321234567",
                     "+90 (532) 123 45 67", " 0532-123-45-67 ", "0(532) 123.45.67", 5321234567):
            with self.subTest(yazi=yazi):
                self.assertTrue(t.telefon_gecerli(yazi))
                self.assertEqual(t.telefon_bicimle(yazi), "0532 123 45 67")
                self.assertEqual(t.telefon_bicimle(yazi, uluslararasi=True), "+90 532 123 45 67")
        self.assertEqual(t.telefon_bicimle("0850 123 45 67"), "0850 123 45 67")
        # Biçimlenmiş numara yeniden biçimlenince değişmez.
        self.assertEqual(t.telefon_bicimle("+90 212 123 45 67"), "0212 123 45 67")

    def test_gecersiz(self):
        for yazi in ("", "0532 123 45 6", "0532 123 45 678", "0132 123 45 67", "0632 123 45 67",
                     "112", "444 0 123", "+49 5321234567", "0532 123 45 6a", "0+532 123 45 67",
                     "٠٥٣٢١٢٣٤٥٦٧", None):
            with self.subTest(yazi=yazi):
                self.assertFalse(t.telefon_gecerli(yazi))
                with self.assertRaises(ValueError):
                    t.telefon_bicimle(yazi)


class Tarih(unittest.TestCase):
    def test_kisa(self):
        self.assertEqual(t.tarih_yazi(date(2026, 12, 16)), "16 Aralık 2026 Çarşamba")
        self.assertEqual(t.tarih_yazi(date(2024, 2, 29)), "29 Şubat 2024 Perşembe")
        self.assertEqual(t.tarih_yazi(date(2026, 8, 30), gun_adi=False), "30 Ağustos 2026")

    def test_uzun(self):
        self.assertEqual(t.tarih_yazi(date(2026, 12, 16), uzun=True),
                         "on altı aralık iki bin yirmi altı çarşamba")
        self.assertEqual(t.tarih_yazi(date(1923, 10, 29), uzun=True, gun_adi=False),
                         "yirmi dokuz ekim bin dokuz yüz yirmi üç")

    def test_butun_gunler_ve_aylar(self):
        gunler = {t.tarih_yazi(date(2026, 1, g)).split()[-1] for g in range(5, 12)}
        self.assertEqual(gunler, set(t.tarih.GUNLER))
        self.assertEqual([t.tarih_yazi(date(2026, a, 1)).split()[1] for a in range(1, 13)],
                         t.tarih.AYLAR)

    def test_datetime_ve_hata(self):
        self.assertEqual(t.tarih_yazi(datetime(2026, 4, 23, 15, 0)), "23 Nisan 2026 Perşembe")
        with self.assertRaises(TypeError):
            t.tarih_yazi("2026-12-16")

    def test_aralik(self):
        for bas, son, yazi in [
            (date(2026, 12, 13), date(2026, 12, 20), "13-20 Aralık 2026"),
            (date(2026, 11, 30), date(2026, 12, 2), "30 Kasım - 2 Aralık 2026"),
            (date(2026, 12, 30), date(2027, 1, 2), "30 Aralık 2026 - 2 Ocak 2027"),
            (date(2025, 12, 1), date(2026, 12, 2), "1 Aralık 2025 - 2 Aralık 2026"),  # ay aynı, yıl farklı
            (date(2026, 12, 13), date(2026, 12, 13), "13 Aralık 2026"),
            (datetime(2026, 12, 13, 9), date(2026, 12, 14), "13-14 Aralık 2026"),
        ]:
            with self.subTest(yazi=yazi):
                self.assertEqual(t.tarih_araligi(bas, son), yazi)
        with self.assertRaises(ValueError):
            t.tarih_araligi(date(2026, 12, 20), date(2026, 12, 13))
        with self.assertRaises(TypeError):
            t.tarih_araligi("2026-12-13", date(2026, 12, 20))

    def test_oku_gidis_donus(self):
        for sira in range(date(2023, 12, 1).toordinal(), date(2025, 1, 31).toordinal()):
            gun = date.fromordinal(sira)
            for secenek in ({}, {"uzun": True}, {"gun_adi": False}, {"uzun": True, "gun_adi": False}):
                with self.subTest(gun=gun, **secenek):
                    self.assertEqual(t.tarih_oku(t.tarih_yazi(gun, **secenek)), gun)

    def test_oku_yazim(self):
        for yazi in ("16.12.2026", "16/12/2026", "16-12-2026", "2026-12-16", " 16  ARALIK 2026 ",
                     "16.12.2026 Çarşamba", "on altı aralık 2026"):
            with self.subTest(yazi=yazi):
                self.assertEqual(t.tarih_oku(yazi), date(2026, 12, 16))
        self.assertEqual(t.tarih_oku("3.4.2026"), date(2026, 4, 3))  # gün önce yazılır

    def test_oku_hatalar(self):
        for yanlis in ("", "Çarşamba", "Aralık 2026", "16 Aralık", "16 Aralik 2026", "16.12-2026",
                       "16.12.26", "29 Şubat 2026", "31.4.2026", "16 Aralık 2026 Perşembe",
                       "16 Aralık 20261", "0 Ocak 2026"):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.tarih_oku(yanlis)
        with self.assertRaises(TypeError):
            t.tarih_oku(date(2026, 12, 16))


class Hece(unittest.TestCase):
    def test_ornekler(self):
        beklenen = {
            "kalem": "ka-lem", "elma": "el-ma", "türkçe": "türk-çe", "saat": "sa-at",
            "Türkiye": "Tür-ki-ye", "İstanbul": "İs-tan-bul", "Ankara": "An-ka-ra",
            "kırk": "kırk", "trafik": "tra-fik", "strateji": "stra-te-ji",
            "okul": "o-kul", "araba": "a-ra-ba", "Iğdır": "Iğ-dır",
            "kahramanmaraş": "kah-ra-man-ma-raş", "elektrik": "e-lek-trik",
            "kontrol": "kon-trol", "Kırkpınar": "Kırk-pı-nar", "Kırklareli": "Kırk-la-re-li",
            "Türkler": "Türk-ler", "elektronik": "e-lek-tro-nik",
        }
        for sozcuk, heceler in beklenen.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual("-".join(t.hecele(sozcuk)), heceler)

    def test_kesme_isareti_heceyi_bolmez(self):
        beklenen = {
            "Muş'un": "Mu-ş'un", "Van’ın": "Va-n’ın", "Türk'ün": "Tür-k'ün",
            "Ankara'ya": "An-ka-ra'-ya", "İstanbul'da": "İs-tan-bul'-da", "Ali'nin": "A-li'-nin",
        }
        for sozcuk, heceler in beklenen.items():
            with self.subTest(sozcuk=sozcuk):
                self.assertEqual("-".join(t.hecele(sozcuk)), heceler)

    def test_tire_sozcugu_boler(self):
        self.assertEqual(t.hecele("Van-Erciş"), ["Van-", "Er", "ciş"])
        self.assertEqual(t.hecele("Kars-Tiflis"), ["Kars-", "Tif", "lis"])

    def test_unlusuz_ve_bos(self):
        self.assertEqual(t.hecele("TBMM"), ["TBMM"])
        self.assertEqual(t.hecele(""), [])


class Saat(unittest.TestCase):
    def test_ornekler(self):
        beklenen = {"14:30": "on dört otuz", "09:05": "dokuz sıfır beş", "07:00": "yedi",
                    "00:00": "sıfır", "23:59": "yirmi üç elli dokuz", "8.15": "sekiz on beş"}
        for saat, yazi in beklenen.items():
            with self.subTest(saat=saat):
                self.assertEqual(t.saat_yazi(saat), yazi)

    def test_konusma(self):
        beklenen = {
            "14:00": "iki", "14:30": "iki buçuk", "14:45": "üçe çeyrek var",
            "09:05": "dokuzu beş geçiyor", "15:15": "üçü çeyrek geçiyor",
            "00:30": "yarım", "12:30": "yarım", "00:00": "on iki", "23:50": "on ikiye on var",
            "12:40": "bire yirmi var", "16:10": "dördü on geçiyor", "03:55": "dörde beş var",
            "11:29": "on biri yirmi dokuz geçiyor", "11:31": "on ikiye yirmi dokuz var",
        }
        for saat, yazi in beklenen.items():
            with self.subTest(saat=saat):
                self.assertEqual(t.saat_yazi(saat, konusma=True), yazi)
        haller = [t.saat_yazi(f"{s}:20", konusma=True).removesuffix(" yirmi geçiyor") for s in range(1, 13)]
        self.assertEqual(haller, ["biri", "ikiyi", "üçü", "dördü", "beşi", "altıyı", "yediyi",
                                  "sekizi", "dokuzu", "onu", "on biri", "on ikiyi"])

    def test_time_ve_datetime(self):
        from datetime import time
        self.assertEqual(t.saat_yazi(time(12, 40)), "on iki kırk")
        self.assertEqual(t.saat_yazi(datetime(2026, 1, 1, 6, 1)), "altı sıfır bir")

    def test_hatalar(self):
        for yanlis in ("24:00", "12:60", "12", "on iki", 1230):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.saat_yazi(yanlis)

    def test_oku_gidis_donus(self):
        from datetime import time
        for s in range(24):
            for d in range(60):
                saat = time(s, d)
                self.assertEqual(t.saat_oku(t.saat_yazi(saat)), saat)
                soylenis = t.saat_yazi(saat, konusma=True)
                self.assertEqual(t.saat_oku(soylenis), time(s % 12 or 12, d))
                if s >= 12:
                    self.assertEqual(t.saat_oku(soylenis, ogleden_sonra=True), saat)

    def test_oku_yazim(self):
        from datetime import time
        for yazi, saat in {" Saat ON DÖRT  otuz ": time(14, 30), "14:30": time(14, 30), "8.05": time(8, 5),
                           "üçe çeyrek kala": time(2, 45), "dokuzu beş geçe": time(9, 5),
                           "yarım": time(12, 30), "bire yirmi var": time(12, 40)}.items():
            with self.subTest(yazi=yazi):
                self.assertEqual(t.saat_oku(yazi), saat)
        self.assertEqual(t.saat_oku("on dört otuz", ogleden_sonra=True), time(14, 30))

    def test_oku_hatalar(self):
        for yanlis in ("", "saat", "yirmi dört", "24:00", "12:60", "üçe var", "üçü çeyrek var",
                       "on dört buçuk", "dokuz beş", "elma"):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.saat_oku(yanlis)
        with self.assertRaises(TypeError):
            t.saat_oku(1430)


class Sure(unittest.TestCase):
    def test_ornekler(self):
        for sure, beklenen in {
            0: "0 saniye", 59: "59 saniye", 60: "1 dakika", 3600: "1 saat", 3601: "1 saat 1 saniye",
            8100: "2 saat 15 dakika", 86399: "23 saat 59 dakika 59 saniye", 86400: "1 gün",
            timedelta(days=10, hours=3): "10 gün 3 saat",
            timedelta(minutes=5, milliseconds=900): "5 dakika",
            timedelta(milliseconds=5): "0 saniye",
        }.items():
            with self.subTest(sure=sure):
                self.assertEqual(t.sure_yazi(sure), beklenen)

    def test_uzun_ve_en_fazla(self):
        self.assertEqual(t.sure_yazi(8100, uzun=True), "iki saat on beş dakika")
        self.assertEqual(t.sure_yazi(0, uzun=True), "sıfır saniye")
        self.assertEqual(t.sure_yazi(93784, en_fazla=2), "1 gün 2 saat")
        self.assertEqual(t.sure_yazi(3601, en_fazla=9), "1 saat 1 saniye")

    def test_hatalar(self):
        for yanlis in (-1, timedelta(seconds=-5), timedelta(milliseconds=-1)):
            with self.subTest(yanlis=yanlis), self.assertRaises(ValueError):
                t.sure_yazi(yanlis)
        with self.assertRaises(ValueError):
            t.sure_yazi(60, en_fazla=0)
        for yanlis in ("60", 1.5, True, None):
            with self.subTest(yanlis=yanlis), self.assertRaises(TypeError):
                t.sure_yazi(yanlis)


class Komut(unittest.TestCase):
    def calistir(self, *argv):
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(io.StringIO()):
            kod = main(list(argv))
        return kod, cikti.getvalue().strip()

    def test_komutlar(self):
        self.assertEqual(self.calistir("sayi", "1234"), (0, "bin iki yüz otuz dört"))
        self.assertEqual(self.calistir("sayi", "1234", "--bitisik"), (0, "binikiyüzotuzdört"))
        self.assertEqual(self.calistir("sayi", "3,5"), (0, "üç virgül beş"))
        self.assertEqual(self.calistir("sayi", "-21"), (0, "eksi yirmi bir"))
        self.assertEqual(self.calistir("sayi", "elma")[0], 2)
        self.assertEqual(self.calistir("oku", "üç", "virgül", "beş"), (0, "3,5"))
        self.assertEqual(self.calistir("bicimle", "1234567.5"), (0, "1.234.567,5"))
        self.assertEqual(self.calistir("bicimle", "1250", "--basamak", "2"), (0, "1.250,00"))
        self.assertEqual(self.calistir("sira", "4"), (0, "dördüncü"))
        self.assertEqual(self.calistir("ulestir", "6"), (0, "altışar"))
        self.assertEqual(self.calistir("ulestir", "0")[0], 2)
        self.assertEqual(self.calistir("oku", "bin", "iki", "yüz", "otuz", "dört"), (0, "1234"))
        self.assertEqual(self.calistir("oku", "iki", "elma")[0], 2)
        self.assertEqual(self.calistir("oku", "yüz", "dördüncü"), (0, "104"))
        self.assertEqual(self.calistir("oku", "iki", "lira", "elli", "kuruş"), (0, "2,50"))
        self.assertEqual(self.calistir("para", "12,50"), (0, "on iki lira elli kuruş"))
        self.assertEqual(self.calistir("para", "1.250,50"), (0, "bin iki yüz elli lira elli kuruş"))
        self.assertEqual(self.calistir("ek", "İstanbul", "de"), (0, "İstanbul'da"))
        self.assertEqual(self.calistir("ek", "ABD", "e", "--kisaltma"), (0, "ABD'ye"))
        self.assertEqual(self.calistir("ek", "İstanbul", "li"), (0, "İstanbullu"))
        self.assertEqual(self.calistir("ek", "ağaç", "i", "--kesmesiz"), (0, "ağacı"))
        self.assertEqual(self.calistir("ek", "kitap", "benim", "--kesmesiz"), (0, "kitabım"))
        self.assertEqual(self.calistir("ek", "Van Gölü", "e"), (0, "Van Gölü'ne"))
        self.assertEqual(self.calistir("ek", "kitabı", "e", "--kesmesiz", "--iyelikli"), (0, "kitabına"))
        self.assertEqual(self.calistir("soru", "her", "şey", "hazır"), (0, "her şey hazır mı"))
        self.assertEqual(self.calistir("dahi", "Mehmet"), (0, "Mehmet de"))
        self.assertEqual(self.calistir("baslik", "ırmak", "kıyısı"), (0, "Irmak Kıyısı"))
        self.assertEqual(self.calistir("baslik", "suç", "ve", "ceza", "--baglac-kucuk"), (0, "Suç ve Ceza"))
        self.assertEqual(self.calistir("slug", "Şirin Köy"), (0, "sirin-koy"))
        self.assertEqual(self.calistir("tckn", "10000000146"), (0, "geçerli"))
        self.assertEqual(self.calistir("tckn", "10000000147"), (1, "geçersiz"))
        self.assertEqual(self.calistir("vkn", "1234567890"), (0, "geçerli"))
        self.assertEqual(self.calistir("vkn", "1234567891"), (1, "geçersiz"))
        self.assertEqual(self.calistir("telefon", "+90", "532", "1234567"), (0, "0532 123 45 67"))
        self.assertEqual(self.calistir("telefon", "5321234567", "--uluslararasi"), (0, "+90 532 123 45 67"))
        self.assertEqual(self.calistir("telefon", "0532")[0], 2)
        self.assertEqual(self.calistir("ek", "İstanbul", "xyz")[0], 2)
        self.assertEqual(self.calistir("tarih", "2026-12-16"), (0, "16 Aralık 2026 Çarşamba"))
        self.assertEqual(self.calistir("tarih", "1923-10-29", "--uzun"),
                         (0, "yirmi dokuz ekim bin dokuz yüz yirmi üç pazartesi"))
        self.assertEqual(self.calistir("tarih", "2026-11-30", "2.12.2026"), (0, "30 Kasım - 2 Aralık 2026"))
        self.assertEqual(self.calistir("tarih", "2026-12-20", "2026-12-13")[0], 2)
        self.assertEqual(self.calistir("tarih", "2026-12-13", "2026-12-20", "--uzun")[0], 2)
        self.assertEqual(self.calistir("tarih", "16.12.2026"), (0, "16 Aralık 2026 Çarşamba"))
        self.assertEqual(self.calistir("oku", "16", "Aralık", "2026"), (0, "2026-12-16"))
        self.assertEqual(self.calistir("oku", "30", "Şubat", "2026")[0], 2)
        self.assertEqual(self.calistir("oku", "üçe", "çeyrek", "var"), (0, "02:45"))
        self.assertEqual(self.calistir("oku", "saat", "on", "dört", "otuz"), (0, "14:30"))
        self.assertEqual(self.calistir("tarih")[1], t.tarih_yazi(date.today()))
        self.assertEqual(self.calistir("saat", "14:30"), (0, "on dört otuz"))
        self.assertEqual(self.calistir("saat", "14:45", "--konusma"), (0, "üçe çeyrek var"))
        self.assertEqual(self.calistir("saat", "25:00")[0], 2)
        self.assertEqual(self.calistir("sure", "8100"), (0, "2 saat 15 dakika"))
        self.assertEqual(self.calistir("sure", "93784", "--en-fazla", "1", "--uzun"), (0, "bir gün"))
        self.assertEqual(self.calistir("sure", "-5")[0], 2)
        self.assertEqual(self.calistir("hecele", "elma", "Türkiye"), (0, "el-ma Tür-ki-ye"))


class Readme(unittest.TestCase):
    def test_ornekler_dogru(self):
        """README'deki her örnek gerçekten çalıştırılıp çıktısı karşılaştırılır."""
        metin = (KOK / "README.md").read_text(encoding="utf-8")
        bloklar = re.findall(r"```pycon\n(.*?)```", metin, re.S)
        self.assertGreater(len(bloklar), 3)
        test = doctest.DocTestParser().get_doctest(
            "\n".join(bloklar), {}, "README.md", "README.md", 0)
        cikti = io.StringIO()
        sonuc = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS).run(test, out=cikti.write)
        self.assertEqual(sonuc.failed, 0, cikti.getvalue())
        self.assertGreater(sonuc.attempted, 10)


if __name__ == "__main__":
    unittest.main()
