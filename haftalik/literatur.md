# CMA-ES ve seçici öğrenilmiş müdahale: literatür

İlk kaynak incelemesi Ekim raporunda yapıldı; bu tablo 18 Kasım'da genişletildi. Bu odaklı inceleme, kapsamlı yenilik veya yayın garantisi değildir.

| Kaynak | Ne yaptı? | Projeyle ilişkisi |
|---|---|---|
| [Hansen (2016), CMA-ES Tutorial](https://arxiv.org/abs/1604.00772) | CMA-ES ve adım büyüklüğü uyarlamasını açıklar. | Standart CSA karşılaştırmasının temeli. |
| [Shala vd. (2020), Learning Step-Size Adaptation in CMA-ES](https://www.tnt.uni-hannover.de/papers/data/1469/20-PPSN-LTO-CMA.pdf) | Pekiştirmeli öğrenmeyle CMA-ES'in adım büyüklüğünü ayarlayan politika öğrendi. | En yakın çalışma. Burada kısa eşlenmiş dallardan öğrenilen önerilerin hangilerinin uygulanacağı inceleniyor. |
| [Prémont-Schwarz vd. (2022), A Simple Guard for Learned Optimizers](https://proceedings.mlr.press/v162/premont-schwarz22a.html) | Beklenen gelecek kaybına göre öğrenilmiş ve klasik yöntem arasında seçim yaptı. | Seçici müdahale için dayanak; makaledeki yakınsama garantisi bu projeye aktarılmaz. |
| [Lakshminarayanan vd. (2017), Deep Ensembles](https://proceedings.neurips.cc/paper_files/paper/2017/hash/9ef2ed4b7fd2c810847ffa5fa85bce38-Abstract.html) | Ağ topluluklarıyla tahmin belirsizliğini kestirdi. | Ağların tahmin farkını belirsizlik işareti olarak kullanmaya dayanak; burada kalibrasyonu ispatlanmadı. |
| [Nomura vd., CMA-ES with Learning Rate Adaptation](https://doi.org/10.1145/3698203) | CMA-ES dağılım güncellemelerinin öğrenme hızını uyarladı. | İlgili bir uyarlama yöntemi; dağılımın öğrenme hızı ile örnekleme adımı sigma aynı parametre değildir. |
| [Hansen vd. (2021), COCO](https://coco-platform.org/) | Kara kutu optimizasyon kıyaslama altyapısı geliştirdi. | BBOB problem örneklerini ve standart ölçüm altyapısını sağlar. |
