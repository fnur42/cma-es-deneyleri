# CMA-ES’te Öğrenilmiş Adım Büyüklüğü Kontrolünün Seçici Kullanımı

**Derin Öğrenme dersi · Fatma Nur Uzun · 23 Aralık 2026**

## Araştırma sorusu ve karar

Küçük bir sinir ağının adım büyüklüğü önerilerini tahmini yarara ve ağlar arasındaki tahmin farklılığına göre elemek, CMA-ES’in kötü sonuç verme sıklığını düşürüyor mu? Hipotez, seçici denetleyicinin hem her pozitif öneriyi uygulayan sürüme hem de benzer sıklıkta rastgele müdahale eden sürüme kıyasla zararları azaltırken kısa vadeli toplam yararın en az %90’ını koruyacağıydı. Yapılan deneyler bu hipotezi tutarlı biçimde desteklemedi. Önceden belirlenen doğrulama şartı sağlanmadığı için 8–10 numaralı asıl test örnekleri açılmadı.

## Deney düzeni

CMA-ES, her nesilde mevcut arama merkezi etrafında sekiz aday üretir. Sigma bu örnekleme dağılımının adım ölçeğini belirler. Standart yöntemde sigma, CSA kuralıyla güncellenir. Öğrenilmiş denetleyici son nesillerdeki iyileşme, sigma değişimi ve kalan bütçe gibi sekiz sayıyı kullanarak sigma’yı 0,8 veya 1,25 ile çarpmanın yararını tahmin eder. Eylem değerleri, aynı arama durumundan başlatılan beş nesillik eşlenmiş kısa dalların sonuçlarından öğrenilmiştir. Her ağ grubunda üç adet 8→32→32→2 ağ vardır. Seçici yöntemde üç tahminin ortalamasından, önceden sabitlenmiş beta ile ağırlıklandırılan örnek standart sapma çıkarılmıştır. Sonuç pozitifse önerilen çarpan uygulanmıştır. Ağırlıklar ve eşikler kapanış deneylerinde güncellenmemiştir.

Dört BBOB işlevi (f1 Sphere, f2 ayrılabilir Ellipsoid, f8 özgün Rosenbrock, f15 döndürülmüş Rastrigin), beş boyut ve 21–25 tohumları kullanılmıştır. Tam koşularda bütçe 4.000 amaç değerlendirmesidir. Bir tam koşu, protokoldeki alt ve üst sınırlardan sonra son hatası eşlenmiş standart CSA hatasının iki katını aştığında zararlı sayılmıştır. Rastgele yöntem, örnek 7’den alınan sabit olasılıklarla pozitif önerileri kabul eder. Tam koşularda yöntemlerin arama yolları farklılaştığı için müdahale sayıları ancak yaklaşık olarak eşleşir. Sabit durum deneyindeyse rastgele yöntem aynı aday havuzundan koşu başına tam olarak aynı sayıda öneri seçer.

## 1. Pilot farkının kaynağı

Önceki beş nesillik aralıkta, CSA’ya göre zararların tamamı f8 ve f15’te gözlendi. Örnek 11’de seçici yöntemin korumasız yönteme göre üç daha az zarar kaydının ikisi f15’ten, biri f8’den geldi. Örnek 12’de seçici yöntemin iki ek zarar kaydı f8 ve f15’e birer tane dağıldı. Bu sonuç, farkın nerede gözlendiğini gösterir. İşlevin hangi özelliğinin farka yol açtığı bu düzenle ayrıştırılamaz. Tam işlev tablosu [islev_ve_siklik.csv](islev_ve_siklik.csv) dosyasındadır.

## 2. Müdahale sıklığı

Aynı 40 işlev–örnek–tohum birleşimi, her beş nesilde karar veren önceki pilotla karşılaştırmak üzere 25 nesillik aralıkla yeniden çalıştırıldı. Her iki düzende ilk karar beşinci nesilden sonra verildi. Öğrenilmiş yöntemler beş nesillik düzende koşu başına 99, 25 nesillik düzende 20 karar fırsatına sahipti.

| Örnek | Karar aralığı | Korumasız zarar | Seçici zarar | Rastgele zarar |
|---|---:|---:|---:|---:|
| 11 | 5 nesil | 6 | 3 | 2 |
| 11 | 25 nesil | 3 | 3 | 2 |
| 12 | 5 nesil | 2 | 4 | 5 |
| 12 | 25 nesil | 2 | 1 | 0 |

Her hücrede örnek ve yöntem başına 60 eşlenmiş kayıt vardır. Bunlar aynı 20 işlev–tohum birleşiminde üç ağ grubundan gelir ve 60 bağımsız tekrar olarak yorumlanmaz. Seyrek düzende seçici yöntemin toplam zarar sayısı 7’den 4’e indi. Rastgele yöntemin zarar sayısı da 7’den 2’ye indi. Bu pilotta seçici yöntemin kendi zarar sayısı azalmış olsa da seyrek müdahalede rastgele yöntem daha az zarar üretti. Bu nedenle seyrek aralık, seçicilik kuralının özgül faydasını doğrulayan bir ayar olarak seçilmedi.

## 3. Bağımsız kontrol ve durdurma

Örnek 13’te, örnek 7’de belirlenen orijinal beta değerleri 400 arama durumunda tekrar değerlendirildi. Bu değerlendirme orijinal sabit durum protokolünü kullanır. Seyrek aralığın bağımsız tam koşu testi değildir.

| Ağ grubu | Kabul / aday | Korunan net yarar | Seçici zarar | Eş sayıda rastgele seçimde beklenen zarar | Geçti |
|---|---:|---:|---:|---:|---:|
| 1 | 223 / 314 | %66,23 | 38 | 41,70 | Hayır |
| 2 | 235 / 259 | %94,49 | 60 | 57,77 | Hayır |
| 3 | 348 / 348 | %100,00 | 67 | 67,00 | Hayır |

Birinci grup, korumasız net yararın yalnızca %66,23’ünü korudu. İkinci grup rastgele zarar beklentisinin üstünde kaldı. Üçüncü grup bütün adayları kabul ettiği için rastgele referansla eşit sonuç verdi. Böylece örnek 11, 12 ve 13’te koşulları sağlayan grup sayısı sırasıyla 2, 1 ve 0 oldu. Bu sonuç, kilitli testleri açmak için yeterli değildir.

## Sonuç ve sınırlar

Bu ders projesi, kısa vadede yararlı görünen sigma önerilerini seçmenin optimizasyon sonunda daha az kayıp sağlayacağını garanti eden bir yöntem ortaya koymamıştır. Olumlu pilot işaretler örnekler ve karşılaştırmalar arasında değişmiştir. Çalışmanın katkısı, aynı ağdan gelen önerileri müdahale sıklığı ve rastgele kabul ile birlikte sınayarak bu farkı görünür kılmasıdır. Bulgular dört işlev, beş boyut ve kullanılan arama bütçesiyle sınırlıdır. Ağlar arası tahmin dağılımı bir belirsizlik göstergesidir. Kalibre edilmiş bir güven aralığı olarak yorumlanamaz.

Kapanışta 400 seyrek tam koşu ve örnek 13 kontrolü için sırasıyla 1.600.000 ve 224.000 amaç değerlendirmesi yapılmıştır. Kontrol amaçlı yazılım tekrarları bu araştırma maliyetine dahil edilmemiştir. Önceki pilotla birlikte iki geliştirme paketinin araştırma maliyeti 3.648.000 değerlendirmedir.

## Yeniden çalıştırma

Aşağıdaki komutlarda çıktı klasörleri yeni olmalıdır. Gereksinimler ve eğitilmiş ağırlıklar [deney setinde](../../deney_seti/README.md) yer alır.

```shell
python haftalik/2026-12-23-kapanis/deney.py sparse --weights deney_seti/sonuclar/model/agirliklar.npz --output seyrek_tekrar
python haftalik/2026-12-23-kapanis/deney.py independent --weights deney_seti/sonuclar/model/agirliklar.npz --output ornek13_tekrar
python haftalik/2026-12-23-kapanis/analiz.py haftalik/2026-12-23/02_tam_kosu/ciktilar/kosular.csv seyrek_tekrar/kosular.csv islev_ve_siklik_tekrar.csv
```
