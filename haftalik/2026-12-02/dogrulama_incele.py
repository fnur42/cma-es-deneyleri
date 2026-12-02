"""Kayıtlı örnek 7 üzerinde seçim kuralının keşif amaçlı analizi."""
import argparse
import csv
from pathlib import Path

import numpy as np


def main(folder):
    with np.load(folder / "veri.npz", allow_pickle=False) as data:
        x, y, groups = (data[key] for key in ("X", "Y", "groups"))
        assert set(data["case_ids"][:, 1]) == {7}
    with np.load(folder / "agirliklar.npz", allow_pickle=False) as net:
        x = (x - net["scaler_mean"]) / net["scaler_scale"]
        pred = x
        for j in range(3):
            pred = pred @ net[f"W{j}"] + net[f"b{j}"][:, None, :]
            if j < 2:
                pred = np.maximum(pred, 0)
    rows = []
    for number, ensemble in enumerate(np.split(pred, 3), 1):
        mean = ensemble.mean(axis=0)
        choice = mean.argmax(axis=1)
        ii = np.arange(len(y))
        gain = mean[ii, choice]
        spread = ensemble.std(axis=0, ddof=1)[ii, choice]
        eligible = (gain > 0) & (mean[:, 0] != mean[:, 1])
        actual = y[ii, choice]
        harm = actual < -0.001
        baseline = actual[eligible].sum()
        assert baseline > 0
        def measure(beta):
            accept = eligible & (gain - beta * spread > 0)
            coverage = accept.sum() / eligible.sum()
            retention = actual[accept].sum() / baseline
            expected = 0.
            for group in np.unique(groups[eligible]):
                pool = eligible & (groups == group)
                expected += (accept & pool).sum() * harm[pool].mean()
            observed = int((accept & harm).sum())
            return dict(topluluk=number, beta=float(beta), kabul=int(accept.sum()),
                        kapsam=float(coverage), korunan_yarar=float(retention),
                        zarar=observed, rastgele_beklenen_zarar=float(expected),
                        uc_kosul=bool(beta > 0 and coverage >= .2 and retention >= .9 and observed < expected - 1e-12))
        # Kabul kümesi yalnızca tahmin / belirsizlik sınırlarında değişir.
        # beta=0 özgün karşılaştırma; diğer özgün değerler kontrol için tutulur.
        varying = eligible & (spread > 0)
        edges = np.unique(gain[varying] / spread[varying])
        edges = np.concatenate(([0.], edges))
        intervals = (edges[:-1] + edges[1:]) / 2
        probes = np.unique(np.r_[0, .5, 1, 2, intervals, edges[-1] * 2 + 1])
        result = [measure(beta) for beta in probes]
        rows.extend(result)
        feasible = [r for r in result if r["uc_kosul"]]
        print(number, "durum", len(y), "aday", eligible.sum(), "eşik", len(probes),
              "üç koşulu karşılayan tarama noktası", len(feasible))
        for r in [measure(b) for b in (0, .5, 1, 2)]:
            print(r)
        if feasible:
            print("En yüksek kapsam:", max(feasible, key=lambda r: r["kapsam"]))
    with (folder / "kesif.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
