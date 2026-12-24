# Düşük IQR’li durumlara duyarlılık

Bu ek analiz sonuçlar görüldükten sonra yapılmıştır. İlk değerlendirmede amaç değerlerinin çeyrekler arası açıklığı (IQR) düşük olan durumlar çıkarılır ve kotalar yeniden hesaplanır. İkinci değerlendirmede küçük ham amaç değeri farkları etiket hesaplanmadan önce sıfırlanır. Düşük IQR, adayların amaç değerlerinin birbirine yakın olduğunu gösterir.

Depo kökünden, Python 3.12 ile çalıştırma:

```shell
python -m pip install -r deney_seti/requirements.txt
python duyarlilik.py --output duyarlilik_tekrar
```

Yeni bir çıktı klasörü adı verin. Betik, değerlendirmelerin ardından üç toleransla ağı yeniden eğitir ve örnek 7’deki doğrulama kararlarını hesaplar.

- [Tüm durumlar](ciktilar/tum_durumlar/ozet.csv) — Kural başına 2.246 müdahale.
- [IQR ≥ 10⁻⁹](ciktilar/olcek_1e-09/ozet.csv) — 861 durum ve kural başına 901 müdahale. [Zarar oranı farkı](ciktilar/olcek_1e-09/farklar.csv) −0,55 yüzde puan, %97,5 bootstrap aralığı −2,82 ile +1,46.
- [Yeniden eğitim](ciktilar/yeniden_egitim.csv) — Örnek 7’de doğrulamayı geçen ağ grupları. Boş hücre, hiçbir grubun geçmediğini gösterir.

CSV oranları yüzdeye veya yüzde puana çevirmek için 100 ile çarpılır. Kilitli 8–10 numaralı örnekler kullanılmamıştır.
