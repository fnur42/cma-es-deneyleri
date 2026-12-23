# CMA-ES’te eşit müdahale bütçesiyle öneri seçimi

Bu ek deney, belirsizlik bilgisinin öneri sıralamasına katkısını ölçtü. Beş yeni BBOB örneğindeki (14–18) 2.000 arama durumunda 1.120.000 amaç değerlendirmesi yapıldı. Her kural aynı aday havuzundan koşu ve ağ grubu başına tam olarak aynı sayıda müdahale seçti. Deney düzeni [protokolde](PROTOKOL.md), ham kayıtlar ve özetler [çıktılarda](ciktilar/) yer alır.

| Seçim ölçütü | Müdahale | Zararlı müdahale | Zarar oranı | Müdahale başına ortalama normalize yarar |
|---|---:|---:|---:|---:|
| Rastgele, analitik beklenti | 2.246 | 430,58 | %19,17 | 0,00953 |
| Yalnız tahmini yarar | 2.246 | 626 | %27,87 | 0,01996 |
| Tahmini yarar ve ağlar arası belirsizlik | 2.246 | 575 | %25,60 | 0,02160 |

Belirsizlik bilgisi eklendiğinde yalnız yarara göre **51 daha az zararlı müdahale** gözlendi. Fark **−2,27 yüzde puan** oldu (%97,5 eşlenmiş bootstrap aralığı −3,43 ile −1,12). Böylece ana karşılaştırmada önceden belirlenen zarar ölçütü karşılandı. Ortalama gerçekleşen yarar farkı +0,00164’tü. Rastgele seçime karşı ise zarar oranı **+6,43 yüzde puan** daha yüksekti (%97,5 aralık +4,78 ile +8,13). Buna karşılık belirsizlikli sıralamanın ortalama gerçekleşen yararı rastgele beklentiden +0,01206 yüksek çıktı. Yarar farkları betimleyicidir.

**Makale çıkarımı.** Aynı sayıda öneri seçildiğinde belirsizlik cezası, yalnızca yüksek yarar tahminine göre sıralama yapmanın zarar oranını azaltmıştır. Rastgele seçim daha az zarar verirken ortalama yararı daha düşüktür. Sonuçlar beş nesillik eşlenmiş denemelere ve dört işlevdeki beş BBOB örneğine aittir. Karar noktalarında sıralama geriye dönük yapılmıştır. Dolayısıyla buradan bir yöntemin tam CMA-ES koşusunda daha iyi son çözüme ulaşacağı sonucuna varılamaz. Kilitli 8–10 örnekleri kullanılmamıştır.

Depo kökünden, mevcut eğitilmiş ağırlıklarla ve yeni bir çıktı klasörü adıyla çalıştırma

```shell
python haftalik/2026-12-23-esit-butce/deney.py --weights deney_seti/sonuclar/model/agirliklar.npz --output esit_butce_tekrar
```
