# Deney notu · 10 Kasım 2026

**Durum:** Başlangıç koşuları, veri üretimi, ağ eğitimi ve doğrulama tamamlandı. Kilitli test açılmadı.

## İlk olarak standart algoritma

Hepsi 5 boyutlu BBOB örnek 1'de, tohumlar 11, 12 ve 13 ile çalıştı. Her koşunun bütçesi 4.000 amaç fonksiyonu değerlendirmesi. Hedef, optimuma kalan hatanın 10 üzeri −8 veya daha küçük olmasıdır.

| İşlev | Hedefe erişen koşu | Son hata, tohum 11 / 12 / 13 |
|---|---:|---|
| f1 Sphere | 3/3 | 0 / 0 / 0 |
| f2 Separable Ellipsoid | 3/3 | 0 / 0 / 0 |
| f8 Rosenbrock | 1/3 | 0 / 3,93084 / 0,0000470594 |
| f15 Rastrigin | 0/3 | 2,98488 / 17,90922 / 4,97479 |

Sıfırlar, kaydedilen amaç değeri ile bilinen optimum arasındaki farkın bu sayısal hassasiyette sıfır olduğunu gösterir. Üç tohum ve tek örnekle yapılan bu koşular başlangıç kontrolüdür. Dört işlev için ayrı ayrı kaydedilen 12 koşunun maliyeti toplam 48.000 değerlendirmedir.

## Yarar etiketini bir gerçek satırdan oku

Eğitim verisinde f1, örnek 1, tohum 11, nesil 30'daki durum:

| Sigma çarpanı | Üç tekrarın ortalama son en iyi değeri | CSA'ya göre normalize yarar |
|---|---:|---:|
| 0,8 | 79,482928 | +0,021268 |
| 1,0 (CSA) | 79,483685 | 0 |
| 1,25 | 79,488886 | −0,146266 |

Bu bir minimizasyon problemi. 0,8 çarpanı bu durumda daha küçük amaç değeri verdi. Etiketi hesaplarken CSA değerinden o çarpanın değerini çıkarıp durumun ölçeğine (0,035561) bölüyoruz. Bu satır, tek bir durumun ağ için nasıl eğitim örneğine dönüştüğünü gösterir. Tüm koşuda hangi yöntemin üstün olduğunu söylemez.

## Eğitim ve doğrulama maliyeti

| Bölüm | Taşıyıcı koşu | Durum | Kısa dal | Amaç değerlendirmesi |
|---|---:|---:|---:|---:|
| Eğitim (örnek 1–5) | 100 | 2.000 | 18.000 | 1.120.000 |
| Ağırlık seçimi (örnek 6) | 20 | 400 | 3.600 | 224.000 |
| Beta ayarı (örnek 7) | 20 | 400 | 3.600 | 224.000 |
| **Toplam** | **140** | **2.800** | **25.200** | **1.568.000** |

Bu toplam, 560.000 taşıyıcı ve 1.008.000 kısa dal değerlendirmesinden oluşur. Dokuz ağın eğitimi önceden üretilmiş veriyi kullandığı için ek amaç değerlendirmesi yapmadı. Başlangıç koşuları dahil bu çalıştırmada harcanan toplam 1.616.000 değerlendirmedir.

## Neden test açılmadı?

Beta 0, korumasız kontrolü gösterir. Pozitif beta ile tahminin belirsizliği arttıkça kabul puanı düşer. Devam etmek için pozitif bir beta, adayların en az %20'sini kabul etmeli ve korumasız sürümün net yararının en az %90'ını korumalıydı.

| Ağ topluluğu | Pozitif beta adaylarında en yüksek korunan yarar | Bu orandaki beta | Kabul edilen aday |
|---|---:|---:|---:|
| 1 | %88,92 | 0,5 | 180/308 |
| 2 | %51,04 | 0,5 | 140/265 |
| 3 | %67,59 | 0,5 | 264/352 |

Örneğin birinci toplulukta beta 0,5 ile zarar sayısı 55'ten 35'e düştü, fakat daha az öneri kabul edildi. Aynı sayıda rastgele kabulün beklenen zarar sayısı yaklaşık 34,05'ti. Dolayısıyla 55'ten 35'e düşüş tek başına seçimin yararlı olduğunu göstermez. Ayrıca net yararın korunan kısmı %90'ın altında kaldı.

Dokuz ağın eğitildiği ve doğrulamanın tamamlandığı kontrol edildi. Doğrulama şartı sağlanmadığı için test verileri üretilmedi ve kapalı döngü karşılaştırması çalıştırılmadı. Hipotez, kilitli testte henüz sınanmış değildir. Bu aşamadaki sonuç, denenen seçim kuralının doğrulamada belirlenen yarar şartını karşılayamamasıdır.

İncelenecek kayıt: sonuclar/model/beta_karsilastirma.csv. İlk dört satır birinci topluluğa, sonraki dört satırlar sırasıyla ikinci ve üçüncü topluluğa aittir.

