# 2. hafta — Sigma seçiminin tam koşu pilotu

23 Aralık 2026'da örnek 11 ve 12'de dört yaklaşım karşılaştırıldı. Standart CSA kendi adım büyüklüğü kuralını kullandı. Korumasız sürüm, ağın yarar tahmini pozitif olduğunda öneriyi uyguladı. Seçici sürüm, beklenen yarardan beta ile çarpılan ağlar arası tahmin sapmasını çıkarıp kalan değer pozitifse öneriyi uyguladı. Rastgele sürüm pozitif öneriyi, örnek 7'de sabitlenmiş kabul olasılığıyla uyguladı. Bu olasılıklar üç ağ grubu için sırasıyla yaklaşık %69,48, %88,30 ve %99,72 idi. Tam koşuda yöntemlerin izlediği arama durumları farklılaştığından gerçekleşen müdahale sayıları eşit değildir.

Düzen 5 boyut, f1/f2/f8/f15, 21–25 tohumları, 8 aday, 500 nesil ve koşu başına 4.000 amaç değerlendirmesidir. Öneriler 5. nesilden başlayarak her beş nesilde bir değerlendirildi. Ağlar yeniden eğitilmedi. Optimum değeri, yalnızca koşu bittikten sonra hata ölçümü için COCO kaydından okundu. 40 eşlenmiş işlev–örnek–tohum birleşimi vardı. Her birleşimde bir CSA ile üç ağ grubuna ait üçer yöntem çalıştı. Böylece 400 gerçek koşu ve 1.600.000 amaç değerlendirmesi yapıldı. CSV'de her CSA sonucu eşleme için üç ağ grubunun yanında gösterildiğinden 480 satır vardır.

| BBOB örneği | CSA'ya göre zarar sayısı, korumasız | Seçici | Rastgele | Seçici kabul / fırsat | Rastgele kabul / fırsat |
|---|---:|---:|---:|---:|---:|
| 11 | 6 | 3 | 2 | 3.996 / 5.940 | 3.927 / 5.940 |
| 12 | 2 | 4 | 5 | 3.890 / 5.940 | 3.848 / 5.940 |

Her yöntem için örnek başına üç grup üzerinden 60 eşlenmiş kayıt vardır. Zarar, son hata protokoldeki sınırlar içine alındıktan sonra CSA hatasının iki katını aşma olarak tanımlandı. Seçici sürüm örnek 11'de korumasız sürüme göre daha az, örnek 12'de daha fazla zarar kaydı üretti. Rastgele sürüme karşı sıralama da örneğe göre değişti. Bu sayılar betimleyicidir ve ortak tohumları paylaşan ağ grupları bağımsız tekrar sayılmaz. Örnek 11 ve 12 geliştirme amaçlı pilot örneklerdir. Orijinal protokolde kilitli tutulan 8–10 örneklerine erişilmedi.

Depo kökünden yeniden çalıştırma

```shell
python haftalik/2026-12-23/02_tam_kosu/tam_kosu.py --weights deney_seti/sonuclar/model/agirliklar.npz --output tam_kosu_yeni
```
