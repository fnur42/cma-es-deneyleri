# CMA-ES deneyleri

Bu projede, CMA-ES'in adım büyüklüğünü değiştiren sinir ağı önerilerini karşılaştırıyorum. Odak noktası, hangi öneriyi uygulayacağımıza karar verirken ağların tahmin farkının işe yarayıp yaramadığı.

İlk deneme için `01_ilk_cma_es_kosusu.py` dosyasını kullan. Standart CMA-ES'i Sphere probleminde çalıştırır.

Python 3.12 ile Windows PowerShell'de:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\deney_seti\requirements.txt
.\.venv\Scripts\python.exe .\01_ilk_cma_es_kosusu.py
```

[Deney yönergesinde](deney_seti/README.md) veri üretme ve ağı eğitme komutları var. [Deney notunda](deney_seti/deney_notu.md) ise sonuç tabloları ve bir yarar etiketi hesabı var.

İlk beta taramasında korunan net yarar en fazla %88,92 oldu. Başta koyduğumuz %90 koşulu karşılanmadığı için ayrılmış son testi açmadık.

[Proje adımları](haftalik/README.md) · [Duyarlılık analizi ve çıktıları](haftalik/2026-12-24-duyarlilik/README.md)
