# Daha önce kullanılmamış BBOB örneğinde doğrulama

Örnek 7'deki keşif taramasında, her ağ topluluğu için üç koşulu sağlayan noktalar içinden en çok öneriyi kabul eden beta sabitlendi. Bu eşikler ve mevcut ağ ağırlıkları örnek 11 sonuçları görülmeden belirlendi. Örnek 11'de eşikler yeniden ayarlanmadı. Kilitli 8–10 örnekleri kullanılmadı.

Dört işlev (f1, f2, f8, f15) ve beş tohum (21–25) kullanıldı. Her koşudan 20 durum alındı. Toplam 400 durum için eşlenmiş kısa denemeler üretildi. Her tam çalıştırma 224.000 amaç değerlendirmesi (80.000 taşıyıcı + 144.000 kısa dal) kullandı. Ağ yeniden eğitilmedi.

| Topluluk | Öneri / kabul | Net yarar koruma | Korumasız zarar | Seçici zarar | Rastgele beklenen zarar | Geçti |
|---|---:|---:|---:|---:|---:|---|
| 1 | 307 / 218 | %95,09 | 64 | 39 | 45,11 | Evet |
| 2 | 258 / 225 | %98,60 | 61 | 52 | 52,87 | Evet |
| 3 | 346 / 346 | %100 | 70 | 70 | 70,00 | Hayır |

Koşullar: en az %20 aday kabulü, korumasız net yararın en az %90'ını koruma ve koşu başına eşit sayıda rastgele kabulün ürettiği toplam zarar beklentisinin altına inme. Ek betimleyici karşılaştırmada, her koşuda yerine koymadan rastgele seçim için zarar dağılımları birleştirildi. Rastgele seçimin gözlenen kadar veya daha az zarar verme olasılığı sırasıyla 0,0386, 0,4253 ve 1,0000 oldu. Bu olasılıklar aynı durum havuzuna koşulludur ve farklı BBOB örneklerine genelleme ölçüsü değildir. Üçüncü grup tüm adayları kabul ettiği için kontrolün davranışı korumasız sürümle aynı kaldı. Üç grubun tamamı geçmediğinden kilitli test kapalı. Bu bir sabit durum doğrulamasıdır; tam optimizasyon koşularındaki başarıyı ölçmez.

Depo kökünden çalıştırma:

```shell
python haftalik/2026-12-02-bagimsiz-dogrulama/bagimsiz.py --weights deney_seti/sonuclar/model/agirliklar.npz --output ornek11_tekrar
```
