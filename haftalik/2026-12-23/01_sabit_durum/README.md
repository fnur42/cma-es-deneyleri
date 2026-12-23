# 1. hafta — Sabit eşiklerin BBOB örnek 12'de kontrolü

Bu çalışma 23 Aralık 2026'da yürütüldü. Örnek 7'de belirlenmiş üç beta ve daha önce eğitilmiş ağ ağırlıkları kullanıldı. Örnek 11'deki kontrol, 5 boyutlu örnek 12 için tekrarlandı. Dört işlev (f1, f2, f8, f15), 21–25 tohumları ve koşu başına 20 durum kullanıldı. 400 durumun ölçümü 80.000 taşıyıcı ve 144.000 kısa dal değerlendirmesi gerektirdi.

| Ağ grubu | Kabul / aday | Korunan net yarar | Korumasız zarar | Seçici zarar | Eş sayıda rastgele kabulde beklenen zarar | Ölçütleri sağladı |
|---|---:|---:|---:|---:|---:|---|
| 1 | 217 / 311 | %99,26 | 46 | 31 | 32,49 | Evet |
| 2 | 222 / 243 | %82,71 | 51 | 47 | 46,69 | Hayır |
| 3 | 338 / 339 | %100,00 | 51 | 51 | 50,94 | Hayır |

Koşullar en az %20 kabul, pozitif korumasız net yararın en az %90'ını koruma ve eş sayıda rastgele kabulün zarar beklentisinin altında kalmaydı. Birinci grubun 31 zararı, rastgele seçimin 32,49 beklentisinin altında kaldı. Aynı durum havuzunda rastgele seçimin 31 veya daha az zarar verme olasılığı yaklaşık %35,46 olduğundan bu fark güçlü bir üstünlük kanıtı sağlamıyor. Örnek 11'de iki grup, örnek 12'de bir grup ölçütleri karşıladı. Bu nedenle eşiklerin farklı örneklerde tutarlı biçimde işe yaradığı henüz gösterilemedi. Kilitli 8–10 örnekleri açılmadı.

Depo kökünden yeniden çalıştırma

```shell
python haftalik/2026-12-23/01_sabit_durum/sabit_durum.py --weights deney_seti/sonuclar/model/agirliklar.npz --output ornek12_yeni
```
