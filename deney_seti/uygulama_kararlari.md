# Deney uygulanırken sabitlenen ayrıntılar

Bu not, 30 Ekim 2026 tarihli protokolün uygulama ayrıntılarını kaydeder. Aşağıdaki kararlar ana eğitim ve doğrulama sonuçları görülmeden, 10 Kasım 2026'da yazıldı.

- Kapsam: pasif CMA-ES + CSA, 5 boyut, 8 aday, 4.000 amaç fonksiyonu değerlendirmesi, yeniden başlatma yok. Başlangıç kontrolü f1, f2, f8 ve f15, örnek 1, tohumlar 11–13 ile yapılır. Bu 48.000 değerlendirme, ana protokolün maliyetine ek bir kurulum kontrolüdür.
- H1 iki risk farkının da negatif olmasıdır: seçici eksi korumasız ve seçici eksi tam eşlenmiş rastgele. H0 en az birinin sıfır veya pozitif olmasıdır. Yüzde 90 toplam yararı koruma şartı, doğrulama sırasında beta seçmek için kullanılır.
- Doğrulama ve testte zarar olayı, normalize edilmiş gerçek yararın −0,001'den küçük olmasıdır. Uygulanmayan eylemin yararı ve zarar göstergesi sıfırdır.
- Yarar tahmininde en yüksek değer 0 veya negatifse ya da iki müdahale eşitse çarpan 1 seçilir. Diğer durumda en yüksek tahminli çarpan aday olur. Seçici kural, aynı adayı ancak ortalama tahmin − beta × ağlar arası örnek standart sapması pozitifse kabul eder.
- Önce örnek 6'da ağırlıkların hangi eğitim döneminde tutulacağı seçilir. Ardından örnek 7'de, her üç ağ topluluğu için beta ayrı ayarlanır. Korumasız toplam yarar pozitif olmalı; beta > 0 en az yüzde 20 öneriyi kabul etmeli ve net toplam yararın en az yüzde 90'ını korumalıdır. Uygun adaylardan kabul edilen öneriler içinde zarar payı en düşük olan seçilir; eşitlikte yüksek toplam yarar, ardından düşük beta tercih edilir.
- Rapordaki “belirsizlik hatalı önerileri ayıramıyorsa” şartının karşılığı: doğrulamada seçilen beta, her taşıyıcı koşuda aynı sayıda rastgele kabulün beklenen toplam zarar olayından daha az zarar olayı üretmelidir. Beklenti, koşu başına kabul sayısı × (zararlı aday sayısı / aday sayısı) ile hesaplanır. Üç topluluğun da şartları sağlaması gerekir; aksi durumda kilitli test açılmaz. Başarısız topluluğu sonradan çıkarıp kalanları raporlamak yoktur.
- Eşlenmiş örnekleme tohumları işlev, örnek, taşıyıcı tohum, nesil ve tekrar kimliğinden belirlenir. Bir durum ve tekrar içinde üç çarpan aynı normal örnekleme akışını kullanır.
- Kapalı döngüde hedefe erişim: en iyi amaç değeri − COCO optimumu ≤ 10 üzeri −8. Optimum yalnızca performans hesabında kullanılır; ilk erişim nesil sonunda değil, tekil amaç değerlendirmesi sırasıyla sayılır.

