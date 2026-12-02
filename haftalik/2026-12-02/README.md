# 2 Aralık 2026 · Seçici sigma kontrolü: doğrulama incelemesi

Önceden belirlenen beta adayları 0, 0.5, 1 ve 2 idi. Pozitif adayların hiçbiri aynı anda yeterli kapsamı ve net yararın %90'ını korumadı. Kilitli test (BBOB örnekleri 8–10) kapalı kaldı.

Bu hafta dokuz ağın kayıtlı ağırlıklarını ve 400 durumdan oluşan örnek 7 doğrulama verisini yeniden kullandık. Yeni ağ eğitimi ve amaç fonksiyonu değerlendirmesi yapılmadı. Ağların tahmini ve aralarındaki fark sabit kaldı. Önerilerin kabul edildiği eşikleri daha sık taradık. Hücreler bağımsız test sonucu olarak yorumlanmamalıdır.

| Ağ topluluğu | Tarama noktası | Üç koşulu sağlayan nokta |
| --- | ---: | ---: |
| 1 | 313 | 40 |
| 2 | 270 | 3 |
| 3 | 357 | 82 |

Üç koşul: önerilerin en az %20'sini kabul etmek, korumasız yöntemin doğrulamadaki net yararının en az %90'ını korumak ve her bağımsız koşu içinde aynı sayıda rastgele kabulün beklenen toplam zararından daha az zarar görmek. Beklentiye karşı küçük bir fark, istatistiksel üstünlük kanıtı değildir. Örneğin ikinci grupta en yüksek kapsamı veren uygun noktada 55 zarar gözlendi ve rastgele beklenen değer 55.57 idi.

Yorum: İlk dört eşikle yapılan doğrulama kararı geçerlidir. Daha sık tarama, eşik seçiminin sonucu etkileyebildiğini gösteren bir keşiftir. Bu taramayla seçilen eşikler örnek 7'ye uyarlanmıştır. Sonraki adım, eşik aralığını ve seçme ölçütünü önceden yazıp daha önce kullanılmamış bir doğrulama örneğinde kontrol etmektir. Test örnekleri 8–10 bu iş için kullanılmayacaktır.

Yeniden çalıştırma: `dogrulama_incele.py` dosyasına komut satırından `deney_seti/sonuclar/model/agirliklar.npz` ve `deney_seti/sonuclar/gelistirme_verisi/gate_calibration/veri.npz` dosyalarının aynı adla kopyalandığı klasörü verin. Betik NumPy ile çalışır ve o klasöre `kesif.csv` yazar.
