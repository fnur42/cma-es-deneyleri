# 16–22 Kasım 2026 · 18 Kasım deney kaydı

**Soru:** Aynı sayıda öneriyi kabul ettiğimizde, ağların ne kadar hemfikir olduğunu hesaba katmak zararlı seçimleri azaltıyor mu?

Mevcut dokuz ağ ve yalnızca doğrulama örneği 7 kullanıldı. Her topluluk, beta ve koşu için mevcut kuralın kabul ettiği öneri sayısı K olarak alındı. Karşılaştırma kuralı aynı aday havuzundan tahmin edilen yararı en yüksek K öneriyi seçti. Tahminler eşitse kayıt sırası kullanıldı. Rastgele karşılık, aynı koşuda K öneriyi yerine koymadan seçmenin beklenen zarar sayısıdır. Gerçekleşen yararı −0,001'den küçük öneriler zararlı sayıldı. Korunan yarar, kabul edilenlerin net gerçekleşen yararının korumasız önerilerin net yararına oranıdır; bu oran %100'ü aşabilir.

**Sonuç:** Belirsizliği kullanan seçim, incelenen 9 ayarın tamamında yalnızca tahmin edilen yarara göre sıralamadan daha az zararlı öneri kabul etti. Buna karşın 9 ayarın 7'sinde daha az net yarar korudu. Örneğin topluluk 3, beta 0,5: aynı 264 kabulde zarar 55'ten 39'a indi; korunan yarar %90,47'den %67,59'a düştü. Rastgele karşılık 48,26 zarardır. İlk protokolün doğrulama kararı değiştirilmedi. Bu keşifsel karşılaştırma, tam optimizasyon koşusunda üstünlük göstermez. Yeni ağ eğitilmedi; test örnekleri 8–10 kullanılmadı.

[Çıktı CSV](sonuclar.csv) · [Hesaplama kodu](karsilastir.py)

Depo kökünden tekrar çalıştırmak için (NumPy gerekir):

```bash
python haftalik/2026-11-16/karsilastir.py deney_seti/sonuclar/gelistirme_verisi/gate_calibration/veri.npz deney_seti/sonuclar/model/agirliklar.npz tekrar.csv
```
