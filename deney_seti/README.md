# CMA-ES deney seti

Konu: CMA-ES'in adım büyüklüğü için öğrenilen önerilerin seçici kullanımı. Bu klasör, 10 Kasım 2026'da çalıştırılan başlangıç deneylerini, veriyi ve doğrulama sonuçlarını içerir. Önce tek koşuyu kendi bilgisayarında tekrar ederek başla.

## Windows'ta ilk koşu

ZIP'i çıkar. İçindeki CMA_ES_deney_seti klasöründe PowerShell aç. Python 3.12 ile:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\01_standart_cma_es.py --tek --output .\benim_ilk_kosum
```

İlk komut ayrı bir Python ortamı açar. İkinci komut bu deneyde kullanılan paketleri kurar. Son komut yalnızca f1 (Sphere), örnek 1 ve tohum 11 için standart CMA-ES'i çalıştırır. Bu koşuda sinir ağı devrede değildir.

Bizim başlangıç kontrolünde bu koşu 4.000 değerlendirme kullandı. İlk nesilde optimuma kalan en iyi hata yaklaşık 13,34'tü. Hata ilk kez 616. değerlendirmede 10 üzeri −8 eşiğinin altına indi. Kendi çalıştırmanda sayıların küçük farklılıklar göstermesi mümkündür; ilk olarak bütçeyi ve hata eğrisini kontrol et.

- kosu_ozeti.csv: koşunun sonunda elde edilen değer ve hedefe ilk ulaşılan değerlendirme.
- nesil_kayitlari.csv: nesil başına en iyi değer ve sigma.
- standart_cma_es_yakinsama.png: hata eğrisi. Yatay eksen değerlendirme sayısı; düşey eksen optimuma kalan en iyi hata. Çok küçük veya sıfır hatalar grafikte 10 üzeri −12 düzeyinde çizilir.
- coco/: optimumun okunduğu COCO gözlemci kayıtları.

Çıktı klasörü zaten varsa başka bir ad ver. Böylece önceki çalıştırman korunur.

## Kodda takip edeceğin üç adım

1. cma_temel.py dosyasındaki ask_tell fonksiyonu: CMA-ES sekiz aday üretir (ask), amaç fonksiyonu her adaya puan verir, puanlar CMA-ES'e iletilir (tell).
2. Sigma, adayların mevcut arama merkezi etrafında ne kadar geniş bir bölgeye yayılacağını belirler. Standart koşuda bu değeri CMA-ES'in CSA kuralı günceller. Burada 500 nesil × 8 aday = 4.000 amaç değerlendirmesi kullanılır.
3. 02_veri_uret.py dosyasındaki short_branch fonksiyonu: bir arama durumunu kopyalar, sigma'yı bir kez 0,8, 1 veya 1,25 ile çarpar ve beş nesil devam eder. Her dal 40 değerlendirme kullanır. Üç eylem aynı tekrar içinde aynı rastgele örnekleme akışıyla eşlenir.

Ağ, “Bu durumda sigma'yı küçültmek veya büyütmek, CSA'yı olduğu gibi sürdürmeye göre ne kadar yarar sağlar?” sorusuna iki sayı ile yanıt verir. Çarpan 1 referanstır; onun yararı sıfır olarak tanımlıdır. Ağın tahmini belirsiz olduğunda seçim kuralı müdahaleyi kabul etmeyebilir.

## Bütün yapılan aşamaları yeniden çalıştır

İlk koşunun çıktısını gördükten sonra:

```powershell
.\.venv\Scripts\python.exe .\01_standart_cma_es.py --output .\benim_sonuclar\baslangic
.\.venv\Scripts\python.exe .\02_veri_uret.py --workers 4 --output .\benim_sonuclar\gelistirme_verisi
.\.venv\Scripts\python.exe .\03_egit_ve_ayarla.py --data .\benim_sonuclar\gelistirme_verisi --output .\benim_sonuclar\model
```

02 kodu, eğitim için örnek 1–5'i, ağırlık seçimi için örnek 6'yı ve beta ayarı için örnek 7'yi kullanır. Çıktılar durumlar_ve_etiketler.csv ve eslenmis_kisa_denemeler.csv dosyalarındadır. Veri üretimi ilk koşudan daha uzun sürer; işlemciye göre --workers 2 veya --workers 4 kullanılabilir.

03 kodu, üç toplulukta toplam dokuz ağ eğitir ve beta_karsilastirma.csv tablosunu üretir. Her ağ 8 → 32 → 32 → 2 yapısındadır. Paket içindeki koşuda hiçbir pozitif beta gerekli yarar eşiğini koruyamadı; bu yüzden kilitli test örnekleri 8–10 kullanılmadı.

## Dosyalar

- deney_notu.md: yapılan işler, gerçek sayılar ve bir etiket örneği.
- uygulama_kararlari.md: eğitimden önce sabitlenen uygulama kararları ve testin durma kuralı.
- protokol_2026-10-30.json: önceki raporun özgün planı; dosyanın içindeki durum bilgisi 30 Ekim'e aittir.
- sonuclar/baslangic: başlangıç kontrolünün 12 koşusu.
- sonuclar/gelistirme_verisi: eğitim ve iki doğrulama bölümünün ham kayıtları.
- sonuclar/model: eğitim izleme, ağırlıklar, beta tablosu ve doğrulama grafiği.
- MANIFEST.json: paket içindeki dosyaların kontrol özetleri.

Buradaki çalıştırmalar Python 3.12.14 ile bu çalışma ortamında yapıldı. Kendi bilgisayarında yürüttüğün tekrar için ayrı bir klasör kullan. Deney notuna neyi çalıştırdığını, hangi çıktıyı gördüğünü ve grafikten ne anladığını kendi cümlelerinle ekle.

Kullanılan araçlar: [COCO](https://coco-platform.org/), [pycma](https://cma-es.github.io/apidocs-pycma/cma.evolution_strategy.CMAEvolutionStrategy.html), [scikit-learn MLPRegressor 1.8](https://scikit-learn.org/1.8/modules/generated/sklearn.neural_network.MLPRegressor.html).

