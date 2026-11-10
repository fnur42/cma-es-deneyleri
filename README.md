# CMA-ES deneyleri

Derin Öğrenme dersi için hazırlanan, CMA-ES'in adım büyüklüğüne ilişkin seçici kontrol çalışması.

**İlk dosya:** 01_ilk_cma_es_kosusu.py. Tek bir Sphere probleminde standart CMA-ES'i çalıştırır. Üç temel işlem aday üretmek, adayları puanlamak ve puanları algoritmaya geri vermektir.

Python 3.12 ile Windows PowerShell'de:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\deney_seti\requirements.txt
.\.venv\Scripts\python.exe .\01_ilk_cma_es_kosusu.py
```

**Tam çalışma:** [deney_seti](deney_seti/) klasörü, 10 Kasım 2026 deney paketinin birebir açılmış kopyasıdır. Çalıştırma sırası [deney yönergesinde](deney_seti/README.md), sayılar ve örnek etiket hesabı [deney notunda](deney_seti/deney_notu.md) yer alır. Kod, protokol, ham kayıtlar, grafikler ve eğitilmiş ağırlıklar birlikte saklanır.

**Kayıtlı durum:** Standart başlangıç koşuları, ağ eğitimi ve doğrulama tamamlandı. Pozitif beta değerlerinde en yüksek yarar koruma oranı %88,92 oldu; %90 koşulu sağlanmadığı için kilitli test açılmadı.

