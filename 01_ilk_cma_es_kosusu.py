"""Tek bir standart CMA-ES koşusu: Sphere, 5 boyut, 4.000 değerlendirme."""
import cma
import cocoex
import numpy as np

# Test problemi: bir çözüm verildiğinde amaç puanını hesaplar.
testler = cocoex.Suite("bbob", "instances: 1", "dimensions: 5 function_indices: 1")
problem = testler[0]

# Önceki deneyle aynı başlangıç ve aynı rastgele sayı akışı.
baslangic = np.random.RandomState(11).uniform(-4, 4, 5)
rastgele = np.random.RandomState(10011)
algoritma = cma.CMAEvolutionStrategy(baslangic, 1.0, {
    "popsize": 8,
    "CMA_active": False,
    "CMA_mirrors": 0,
    "seed": np.nan,
    "randn": rastgele.randn,
    "verbose": -9,
    "verb_log": 0,
})

en_iyi_puan = float("inf")
for nesil in range(1, 501):
    adaylar = algoritma.ask()                      # 8 aday al.
    puanlar = [problem(aday) for aday in adaylar]  # Her adayı puanla.
    algoritma.tell(adaylar, puanlar)               # Puanları geri ver.

    en_iyi_puan = min(en_iyi_puan, min(puanlar))
    if nesil in (1, 10, 100, 500):
        print(f"Nesil {nesil:3d} | en iyi puan: {en_iyi_puan:.8f} | sigma: {algoritma.sigma:.6g}")

print(f"Toplam değerlendirme: {problem.evaluations}")
problem.free()

