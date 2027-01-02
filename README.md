# Türkçe Araçları

[![Testler](https://github.com/ardammutlu/turkce-araclar/actions/workflows/test.yml/badge.svg)](https://github.com/ardammutlu/turkce-araclar/actions/workflows/test.yml)

Python'un Türkçede yanlış yaptığı ya da hiç yapmadığı işler için bağımlılığı olmayan küçük bir kütüphane ve komut satırı aracı.

- **Ek getirme:** `İstanbul'da`, `Ankara'ya`, `2023'te`, `TBMM'nin`. Ünlü uyumu, ünsüz benzeşmesi ve kaynaştırma harfleri kurala göre seçilir. Sayılar ve kısaltmalar okunuşlarına göre ek alır.
- **Soru eki ve "de" bağlacı:** `hazır mı`, `doğru mu`, `Mehmet de`. Ayrı yazılır, ünlü uyumuna uyar.
- **Sayıyı yazıya çevirme:** `1234` → `bin iki yüz otuz dört`, sıra sayıları (`dördüncü`), üleştirme sayıları (`dörder`) ve tutarlar (`on iki lira elli kuruş`).
- **Yazıyla sayıyı okuma:** `bin iki yüz otuz dört` → `1234`, `dördüncü` → `4`, `üç virgül beş` → `3.5`, `iki lira elli kuruş` → `2.50`.
- **Tarihi yazıya çevirme:** `16 Aralık 2026 Çarşamba` ya da `on altı aralık iki bin yirmi altı`.
- **Tarihi okuma:** `16 Aralık 2026`, `16.12.2026` ya da yazıyla yazılmışı → `date(2026, 12, 16)`.
- **Saati yazıya çevirme:** `14:30` → `on dört otuz` ya da konuşmadaki gibi `iki buçuk`.
- **Saati okuma:** `on dört otuz` → `time(14, 30)`, `üçe çeyrek var` → `time(2, 45)`.
- **Süreyi yazma:** `8100` saniye ya da `timedelta` → `2 saat 15 dakika`.
- **Heceleme:** `kahramanmaraş` → `kah-ra-man-ma-raş`.
- **Doğru büyük/küçük harf:** `I` → `ı`, `i` → `İ`.
- **Türk alfabesine göre sıralama:** `c, ç, d … ı, i … s, ş …`
- **Slug:** `Çok Güzel Şehir` → `cok-guzel-sehir`
- **TCKN, VKN ve IBAN sağlama denetimi**
- **Telefon numarası:** `+90 (532) 1234567` → `0532 123 45 67`

README'deki bütün örnekler testlerde gerçekten çalıştırılır; çıktı tutmazsa testler kırmızıya döner.

## Kurulum

```bash
pip install git+https://github.com/ardammutlu/turkce-araclar
```

Python 3.10 ve üstü yeterli, başka paket gerekmez.

## Neden gerekli?

Python'un kendi işlevleri Türkçeyi bilmez:

```pycon
>>> "IŞIK".lower()
'işik'
>>> "izmir".upper()
'IZMIR'
>>> sorted(["şeker", "çay", "dal", "cam", "sabun"])
['cam', 'dal', 'sabun', 'çay', 'şeker']
```

macOS dosya adlarında ve bazı PDF'lerde Türkçe harfler iki parça halinde (`s` + `¸`) gelir. Ekranda aynı görünür ama Python eşit saymaz; bu kütüphane ikisini de tanır.

Aynı işler bu kütüphaneyle:

```pycon
>>> import turkce
>>> turkce.kucuk_harf("IŞIK")
'ışık'
>>> turkce.buyuk_harf("izmir")
'İZMİR'
>>> turkce.sirala(["şeker", "çay", "dal", "cam", "sabun"])
['cam', 'çay', 'dal', 'sabun', 'şeker']
```

## Ek getirme

Şablonlarda `f"{sehir}'de"` yazmak her şehirde doğru çıkmaz. `ek()` eki sözcüğün okunuşuna göre seçer:

```pycon
>>> from turkce import ek
>>> [ek(sehir, "de") for sehir in ["İstanbul", "İzmir", "Kars", "Ordu", "Mehmet"]]
["İstanbul'da", "İzmir'de", "Kars'ta", "Ordu'da", "Mehmet'te"]
>>> [ek("Ankara", tur) for tur in ["e", "i", "in", "den", "le"]]
["Ankara'ya", "Ankara'yı", "Ankara'nın", "Ankara'dan", "Ankara'yla"]
```

Dağ, göl, üniversite, belediye gibi tamlama adları iyelik ekiyle bittiği için araya `n` girer. Yaygın adlar kendiliğinden tanınır, ötekiler `iyelikli=True` ile belirtilir:

```pycon
>>> ek("Ağrı Dağı", "e"), ek("Ankara Üniversitesi", "de"), ek("Beyoğlu", "den")
("Ağrı Dağı'na", "Ankara Üniversitesi'nde", "Beyoğlu'ndan")
>>> ek("çocuğun kitabı", "e", kesme=False, iyelikli=True)
'çocuğun kitabına'
```

"Bir şeydir" demek için bildirme eki de aynı kurallara uyar:

```pycon
>>> ek("Türkiye'nin başkenti Ankara", "dir"), ek("1923", "dir"), ek("kitap", "dir", kesme=False)
("Türkiye'nin başkenti Ankara'dır", "1923'tür", 'kitaptır')
```

Yeni sözcük türeten `li`, `siz`, `lik`, `ci`, `ce` ekleri özel addan kesmeyle ayrılmaz; yalnızca rakam ve kısaltmadan sonra kesme konur:

```pycon
>>> [ek(sehir, "li") for sehir in ["Ankara", "İstanbul", "İzmir", "Ürgüp"]]
['Ankaralı', 'İstanbullu', 'İzmirli', 'Ürgüplü']
>>> ek("Türk", "ce"), ek("simit", "ci"), ek("şeker", "siz"), ek("5", "li")
('Türkçe', 'simitçi', 'şekersiz', "5'li")
```

Sayılar okunuşlarının son sözcüğüne göre ek alır (iki bin yirmi **üç** → `'te`):

```pycon
>>> [ek(yil, "de") for yil in ["2023", "2024", "2025", "2026"]]
["2023'te", "2024'te", "2025'te", "2026'da"]
>>> ek("40", "e"), ek("1.000.000", "i"), ek("3,5", "e")
("40'a", "1.000.000'u", "3,5'e")
```

Sayıyla biten tarih, saat, yüzde ve adlarda ek sondaki sayının okunuşuna uyar:

```pycon
>>> ek("29 Ekim 1923", "de"), ek("A4", "e"), ek("COVID-19", "in")
("29 Ekim 1923'te", "A4'e", "COVID-19'un")
>>> [ek(saat, "de") for saat in ["14:30", "17:00", "09:05"]]
["14:30'da", "17:00'de", "09:05'te"]
```

Ünlüsü olmayan kısaltmalar harf harf okunur (TBMM → te-be-me-**me**). Tek ünlüsü başta olup sözcük gibi okunamayanlar (ATM, İBB, ÖSYM) ve noktalı yazılanlar (A.Ş.) da öyledir. Ötekiler sözcük gibi ek alır. Kural tutmadığında `kisaltma=` ile belirtilir:

```pycon
>>> ek("TBMM", "e"), ek("TDK", "de"), ek("NATO", "in")
("TBMM'ye", "TDK'de", "NATO'nun")
>>> ek("ATM", "den"), ek("İBB", "in"), ek("Örnek Gıda A.Ş.", "e")
("ATM'den", "İBB'nin", "Örnek Gıda A.Ş.'ye")
>>> ek("SEO", "de"), ek("SEDAŞ", "e"), ek("AÖF", "e", kisaltma=True)
("SEO'da", "SEDAŞ'a", "AÖF'ye")
```

Küçük harfli birim kısaltmaları ise kısalttıkları sözcük gibi okunur (km → kilometre, kg → kilogram):

```pycon
>>> ek("5 km", "e"), ek("3 kg", "den"), ek("120 m²", "lik"), ek("20 dk", "de")
("5 km'ye", "3 kg'dan", "120 m²'lik", "20 dk'da")
```

Son ünlüsü kalın olduğu halde ince ek alan sözcükler de bilinir:

```pycon
>>> ek("Kemal", "e"), ek("saat", "i", kesme=False)
("Kemal'e", 'saati')
```

Şapkalı ünlüler de tanınır:

```pycon
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["rüzgâr", "dükkân", "hâl"]]
['rüzgârı', 'dükkânı', 'hâli']
```

Rakamla yazılan sıra sayıları da kesmeyle ek alır:

```pycon
>>> [ek(n, "inci") for n in ["1", "2", "3", "6", "10", "40"]]
["1'inci", "2'nci", "3'üncü", "6'ncı", "10'uncu", "40'ıncı"]
```

Ek, yazılışıyla (`"de"`, `"ta"`, `"e"`, `"ya"`, `"i"`, `"in"`, `"den"`, `"le"`, `"ler"`, `"si"`) ya da adıyla (`"bulunma"`, `"yönelme"`, `"belirtme"`, `"ilgi"`, `"ayrılma"`, `"vasıta"`, `"çoğul"`, `"iyelik"`, `"sıra"`) verilebilir. `"i"` belirtme ekidir; iyelik eki (`masası`, `kitabı`) adıyla ya da `"si"` diye istenir:

```pycon
>>> [ek(sozcuk, "iyelik", kesme=False) for sozcuk in ["masa", "kalem", "kitap", "ağız"]]
['masası', 'kalemi', 'kitabı', 'ağzı']
>>> ek("Ankara", "i"), ek("Ankara", "si")
("Ankara'yı", "Ankara'sı")
```

Öteki kişilerin iyelik ekleri kişinin adıyla istenir:

```pycon
>>> [ek("kitap", kisi, kesme=False) for kisi in ["benim", "senin", "bizim", "sizin", "onların"]]
['kitabım', 'kitabın', 'kitabımız', 'kitabınız', 'kitapları']
>>> ek("araba", "benim", kesme=False), ek("şehir", "bizim", kesme=False), ek("Ankara", "bizim")
('arabam', 'şehrimiz', "Ankara'mız")
```

`su` kurala uymaz; ilgi ve iyelik ekinde `n` ve `s` yerine `y` alır:

```pycon
>>> ek("su", "in", kesme=False), ek("su", "iyelik", kesme=False)
('suyun', 'suyu')
```

Zamirler de kurala uymaz; `kesme=False` ile doğru çekilir:

```pycon
>>> [ek(zamir, "e", kesme=False) for zamir in ["ben", "sen", "o", "bu", "kendi", "hepsi"]]
['bana', 'sana', 'ona', 'buna', 'kendine', 'hepsine']
>>> ek("ben", "in", kesme=False), ek("biz", "le", kesme=False), ek("kim", "le", kesme=False)
('benim', 'bizimle', 'kiminle')
```

Cins adlar `kesme=False` ile ek alır. O zaman ünlüyle başlayan eklerde ünsüz yumuşaması da yapılır. Özel adlarda yumuşama yazıya geçmez (`Mehmet'e`), bu yüzden kesmeli kullanımda uygulanmaz:

```pycon
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["kitap", "ağaç", "çocuk", "renk", "kanat"]]
['kitabı', 'ağacı', 'çocuğu', 'rengi', 'kanadı']
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["top", "saç", "devlet", "hukuk"]]
['topu', 'saçı', 'devleti', 'hukuku']
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["cep", "grup", "senet", "katalog", "psikolog"]]
['cebi', 'grubu', 'senedi', 'kataloğu', 'psikoloğu']
```

Son ünlüsü kalın olduğu halde ince ek alan yaygın alıntılar bir listeden tanınır:

```pycon
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["kalp", "harf", "dikkat", "seyahat", "futbol"]]
['kalbi', 'harfi', 'dikkati', 'seyahati', 'futbolü']
```

Son hecesindeki ünlüyü düşüren sözcükler de bilinir (ünlü düşmesi). Ünsüzle başlayan eklerde ünlü yerinde kalır:

```pycon
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["ağız", "burun", "oğul", "şehir", "isim"]]
['ağzı', 'burnu', 'oğlu', 'şehri', 'ismi']
>>> ek("şehir", "de", kesme=False), ek("şehir", "e", kesme=False)
('şehirde', 'şehre')
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["izin", "şekil", "kayıt", "kayıp"]]
['izni', 'şekli', 'kaydı', 'kaybı']
>>> [ek(sozcuk, "benim", kesme=False) for sozcuk in ["özür", "tavır", "şahıs", "mühür"]]
['özrüm', 'tavrım', 'şahsım', 'mührüm']
```

Bazı sözcüklerde aynı durumda son ünsüz ikizleşir (ünsüz türemesi):

```pycon
>>> [ek(sozcuk, "i", kesme=False) for sozcuk in ["hak", "his", "af", "tıp", "ret"]]
['hakkı', 'hissi', 'affı', 'tıbbı', 'reddi']
>>> ek("hak", "de", kesme=False), ek("telif hak", "iyelik", kesme=False)
('hakta', 'telif hakkı')
```

**Sınırı:** Yumuşama kurala değil sözcüğe bağlıdır. Çok heceli sözcüklerde `p`, `ç`, `k` yumuşar, tek hecelilerde ve `t` ile bitenlerde yumuşamaz; `-log` ve `-gog` ile bitenlerin `g`'si `ğ` olur. Bunun dışında kalan sözcükler (`kap` → `kabı`, `umut` → `umudu`, `merak` → `merakı`) bir listede tutulur. Listede olmayan bir istisnada `yumusama=False` ya da `True` verilebilir.

### Ayrı yazılanlar: soru eki ve "de" bağlacı

Soru eki `mi` ile "dahi" anlamındaki `de` ayrı yazılır ama yine ünlü uyumuna girer. Bağlaç olan `de`, bulunma ekinden farklı olarak `te`/`ta` olmaz:

```pycon
>>> from turkce import de_baglaci, soru_eki
>>> [soru_eki(sozcuk) for sozcuk in ["hazır", "güzel", "doğru", "saat", "2023"]]
['hazır mı', 'güzel mi', 'doğru mu', 'saat mi', '2023 mü']
>>> de_baglaci("Mehmet"), ek("Mehmet", "de")
('Mehmet de', "Mehmet'te")
```

## Sayılar

```pycon
>>> from turkce import sayi_yazi, sira_sayi, para_yazi
>>> sayi_yazi(1234)
'bin iki yüz otuz dört'
>>> sayi_yazi(1_001_000), sayi_yazi(-21)
('bir milyon bin', 'eksi yirmi bir')
>>> sayi_yazi(1234, bitisik=True)
'binikiyüzotuzdört'
>>> [sira_sayi(n) for n in [1, 3, 4, 40, 100]]
['birinci', 'üçüncü', 'dördüncü', 'kırkıncı', 'yüzüncü']
>>> para_yazi(1250.5)
'bin iki yüz elli lira elli kuruş'
>>> para_yazi("0.75")
'yetmiş beş kuruş'
>>> para_yazi("1.250,50"), para_yazi("1.250")
('bin iki yüz elli lira elli kuruş', 'bin iki yüz elli lira')
```

Metin olarak verilen tutarda Türkçe yazım tanınır: virgül kuruşu, üçlü gruplardaki nokta binlikleri ayırır.

`ulestirme_sayi` "kişi başı kaçar" sorusuna yanıt verir. Bin ve üstü basamaklarda eki basamağın önündeki sayı alır:

```pycon
>>> from turkce import ulestirme_sayi
>>> [ulestirme_sayi(n) for n in [1, 2, 4, 6, 150, 1000, 2000]]
['birer', 'ikişer', 'dörder', 'altışar', 'yüz ellişer', 'biner', 'ikişer bin']
```

`para_yazi` kuruşu yarısı yukarı yuvarlar ve kayan nokta hatasına düşmemek için `Decimal` kullanır.

`sayi_oku` tersini yapar: yazıyla yazılmış sayıyı rakama çevirir. Büyük harfli ve bitişik yazılanları da okur, sırası bozuk ya da Türkçede söylenmeyen biçimleri (`bir bin`, `on yüz`) `ValueError` ile reddeder:

```pycon
>>> from turkce import sayi_oku
>>> sayi_oku("bin iki yüz otuz dört"), sayi_oku("EKSİ YİRMİ BİR")
(1234, -21)
>>> sayi_oku("binikiyüzotuzdört"), sayi_oku("bir milyon bin")
(1234, 1001000)
>>> sayi_oku("bir bin")
Traceback (most recent call last):
...
ValueError: 'bir bin' denmez, 'bin' yazılır: 'bir bin'
```

`sira_oku` da sıra sayılarını okur:

```pycon
>>> from turkce import sira_oku
>>> sira_oku("dördüncü"), sira_oku("yüz yirminci"), sira_oku("Bininci")
(4, 120, 1000)
```

`para_oku` yazıyla yazılmış tutarı kuruşu kuruşuna `Decimal` olarak verir:

```pycon
>>> from turkce import para_oku
>>> para_oku("bin iki yüz elli lira elli kuruş"), para_oku("yetmiş beş kuruş")
(Decimal('1250.50'), Decimal('0.75'))
```

Ondalık sayılar için `ondalik_yazi` ve tersi `ondalik_oku` vardır. Virgülden sonraki baştaki sıfırlar tek tek söylenir:

```pycon
>>> from turkce import ondalik_oku, ondalik_yazi
>>> ondalik_yazi("3,5"), ondalik_yazi("0,05"), ondalik_yazi(-1.25)
('üç virgül beş', 'sıfır virgül sıfır beş', 'eksi bir virgül yirmi beş')
>>> ondalik_oku("üç virgül sıfır beş")
Decimal('3.05')
```

`sayi_bicimle` sayıyı Türkçedeki gibi yazar: binlikler noktayla, kesir virgülle ayrılır. Sunucunun dil ayarına bağlı değildir:

```pycon
>>> from turkce import sayi_bicimle
>>> f"{1234567.5:,}", sayi_bicimle(1234567.5)
('1,234,567.5', '1.234.567,5')
>>> sayi_bicimle(1250, basamak=2), sayi_bicimle("0,125", basamak=2)
('1.250,00', '0,13')
```

## Tarih

```pycon
>>> from datetime import date
>>> from turkce import tarih_yazi
>>> tarih_yazi(date(2026, 12, 16))
'16 Aralık 2026 Çarşamba'
>>> tarih_yazi(date(1923, 10, 29), uzun=True, gun_adi=False)
'yirmi dokuz ekim bin dokuz yüz yirmi üç'
```

Python'un `strftime("%B")` çağrısı sistemin diline bağlıdır; çoğu sunucuda `December` verir.

`tarih_araligi` iki tarihin arasını, ortak ay ve yılı yinelemeden yazar:

```pycon
>>> from turkce import tarih_araligi
>>> tarih_araligi(date(2026, 12, 13), date(2026, 12, 20))
'13-20 Aralık 2026'
>>> tarih_araligi(date(2026, 11, 30), date(2026, 12, 2))
'30 Kasım - 2 Aralık 2026'
```

`tarih_oku`, `tarih_yazi`'nin tersini yapar. Takvimde olmayan günü ve tarihle tutmayan gün adını `ValueError` ile reddeder:

```pycon
>>> from turkce import tarih_oku
>>> tarih_oku("16 Aralık 2026 Çarşamba")
datetime.date(2026, 12, 16)
>>> tarih_oku("yirmi dokuz ekim bin dokuz yüz yirmi üç"), tarih_oku("16.12.2026")
(datetime.date(1923, 10, 29), datetime.date(2026, 12, 16))
>>> tarih_oku("16 Aralık 2026 Perşembe")
Traceback (most recent call last):
...
ValueError: 16 Aralık 2026 Çarşamba günüdür: '16 Aralık 2026 Perşembe'
```

## Saat

```pycon
>>> from turkce import saat_yazi
>>> saat_yazi("14:30"), saat_yazi("09:05"), saat_yazi("07:00")
('on dört otuz', 'dokuz sıfır beş', 'yedi')
```

`konusma=True` saati günlük konuşmadaki gibi söyler. Bu söyleyiş 12 saatliktir:

```pycon
>>> [saat_yazi(s, konusma=True) for s in ["14:30", "09:05", "14:45", "16:10"]]
['iki buçuk', 'dokuzu beş geçiyor', 'üçe çeyrek var', 'dördü on geçiyor']
```

`saat_oku` ikisinin de tersini yapar. Konuşmadaki söyleyiş sabahı akşamdan ayırmadığı için öğleden sonrası ayrıca belirtilir:

```pycon
>>> from turkce import saat_oku
>>> saat_oku("on dört otuz"), saat_oku("üçe çeyrek var")
(datetime.time(14, 30), datetime.time(2, 45))
>>> saat_oku("iki buçuk", ogleden_sonra=True), saat_oku("saat dokuzu beş geçe")
(datetime.time(14, 30), datetime.time(9, 5))
```

`sure_yazi` bir `timedelta`'yı ya da saniye sayısını süre olarak yazar. Sıfır olan birimler atlanır, `en_fazla` yalnızca en büyük birimleri bırakır:

```pycon
>>> from datetime import timedelta
>>> from turkce import sure_yazi
>>> str(timedelta(days=1, hours=2, minutes=15)), sure_yazi(timedelta(days=1, hours=2, minutes=15))
('1 day, 2:15:00', '1 gün 2 saat 15 dakika')
>>> sure_yazi(8100, uzun=True), sure_yazi(93784, en_fazla=2)
('iki saat on beş dakika', '1 gün 2 saat')
```

## Heceleme

```pycon
>>> from turkce import hecele
>>> hecele("Türkiye"), hecele("elektrik")
(['Tür', 'ki', 'ye'], ['e', 'lek', 'trik'])
>>> hecele("Muş'un")
['Mu', "ş'un"]
```

## Başlık ve slug

```pycon
>>> from turkce import baslik, slug
>>> baslik("istanbul'da IĞDIR (ırmak)")
"İstanbul'da Iğdır (Irmak)"
>>> baslik("suç ve ceza", baglac_kucuk=True)
'Suç ve Ceza'
>>> slug("Çok Güzel Şehir: İstanbul & Iğdır!")
'cok-guzel-sehir-istanbul-igdir'
```

Python'un `"istanbul'da".title()` çağrısı `"Istanbul'Da"` verir. `baglac_kucuk=True` kitap ve film adlarının kuralını uygular: `ve`, `ile`, `ya`, `ki`, `de` gibi bağlaçlar ve soru eki, ilk sözcük değilse küçük yazılır.

## TCKN, VKN ve IBAN

```pycon
>>> from turkce import tckn_gecerli, vkn_gecerli, iban_gecerli, iban_bicimle
>>> tckn_gecerli("10000000146"), tckn_gecerli("10000000147")
(True, False)
>>> vkn_gecerli("1234567890"), vkn_gecerli("1234567980")
(True, False)
>>> iban_gecerli("TR33 0006 1005 1978 6457 8413 26")
True
>>> iban_bicimle("TR330006100519786457841326")
'TR33 0006 1005 1978 6457 8413 26'
```

Bunlar yalnızca sağlama hanelerini denetler, yani yazım hatasını yakalar. Numaranın gerçekten birine, bir firmaya ya da bir hesaba ait olduğunu göstermez.

## Telefon numarası

Formlara her biçimde yazılan Türkiye numaralarını tek biçime getirir. Sabit, cep ve 8'li numaralar tanınır; 112 ve 444'lü kısa numaralar kapsam dışıdır:

```pycon
>>> from turkce import telefon_bicimle, telefon_gecerli
>>> telefon_bicimle("+90 (532) 1234567"), telefon_bicimle("0212-123-45-67")
('0532 123 45 67', '0212 123 45 67')
>>> telefon_bicimle("5321234567", uluslararasi=True)
'+90 532 123 45 67'
>>> telefon_gecerli("0532 123 45 6")
False
```

## Komut satırı

```bash
turkce sayi 2026                 # iki bin yirmi altı
turkce sayi 3,5                  # üç virgül beş
turkce bicimle 1234567.5         # 1.234.567,5 (--basamak 2: 1.234.567,50)
turkce oku bin iki yüz otuz dört  # 1234
turkce oku yüz dördüncü          # 104
turkce oku iki lira elli kuruş   # 2,50
turkce oku üç virgül beş         # 3,5
turkce oku 16 Aralık 2026        # 2026-12-16
turkce oku üçe çeyrek var        # 02:45
turkce sira 4                    # dördüncü
turkce ulestir 6                 # altışar
turkce para 1.250,50             # bin iki yüz elli lira elli kuruş
turkce tarih 2026-12-16          # 16 Aralık 2026 Çarşamba (tarih verilmezse bugün)
turkce tarih 2026-12-13 2026-12-20  # 13-20 Aralık 2026
turkce saat 14:30                # on dört otuz
turkce saat 14:45 --konusma      # üçe çeyrek var
turkce sure 8100                 # 2 saat 15 dakika
turkce hecele elma Türkiye       # el-ma Tür-ki-ye
turkce ek İstanbul de            # İstanbul'da
turkce ek İstanbul li            # İstanbullu
turkce ek 3 inci                 # 3'üncü
turkce ek AÖF e --kisaltma       # AÖF'ye
turkce ek ağaç i --kesmesiz      # ağacı
turkce ek kitap benim --kesmesiz  # kitabım
turkce ek "Van Gölü" e           # Van Gölü'ne
turkce soru her şey hazır        # her şey hazır mı
turkce dahi Mehmet               # Mehmet de
turkce baslik ırmak kıyısı       # Irmak Kıyısı
turkce baslik suç ve ceza --baglac-kucuk  # Suç ve Ceza
turkce slug "Şirin Köy"          # sirin-koy
turkce sirala isimler.txt        # satırları Türk alfabesine göre dizer
turkce tckn 10000000146          # geçerli (çıkış kodu 0)
turkce vkn 1234567890           # geçerli (vergi kimlik numarası)
turkce telefon 5321234567        # 0532 123 45 67 (--uluslararasi: +90 532 123 45 67)
turkce iban TR33 0006 1005 1978 6457 8413 26
```

## Geliştirme

```bash
python -m unittest -v
```

Testler sayıları (0'dan kentilyona, yazıdan sayıya gidiş-dönüş dahil), 40'tan fazla sözcük ve sayıya 7 ekin getirilmesini, cins adlarda ünsüz yumuşamasını ve ünlü düşmesini, sıralamayı, doğrulamayı, komut satırını ve bu README'deki örnekleri kapsar. GitHub Actions her gönderimde Python 3.10–3.14 ile çalıştırır.

## Lisans

MIT
