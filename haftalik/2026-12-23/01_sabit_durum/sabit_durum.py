"""Örnek 12: örnek 7'de seçilmiş eşiklerin ileriye dönük kontrolü."""
import argparse
import csv
import importlib
import sys
from math import comb
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

# GitHub ve yerel çalışma ağacındaki ortak deney kodunu bul.
for folder in Path(__file__).resolve().parents:
    for candidate in (folder / "deney_seti", folder):
        if (candidate / "02_veri_uret.py").is_file():
            sys.path.insert(0, str(candidate))
            break
    else:
        continue
    break

from cma_temel import np

generator = importlib.import_module("02_veri_uret")
FROZEN_BETAS = (0.34218743929228185, 0.13399061323257092, 0.0058181650994100186)


def main(weights, output, instance=12):
    if instance not in (12, 13):
        raise ValueError("Bu geliştirme aracı yalnızca 12 ve 13 numaralı örnekleri açar.")
    cases = [generator.Case(fid, instance, seed, seed >= 24)
             for fid in (1, 2, 8, 15) for seed in range(21, 26)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        runs = list(pool.map(generator.case_data, cases))
    x = np.concatenate([run["X"] for run in runs])
    y = np.concatenate([run["Y"] for run in runs])
    groups = np.repeat(np.arange(len(runs)), len(generator.CHECKPOINTS))
    cost = sum(run["carrier_calls"] + run["branch_calls"] for run in runs)
    assert x.shape == (400, 8) and y.shape == (400, 2) and cost == 224000
    with np.load(weights, allow_pickle=False) as net:
        pred = (x - net["scaler_mean"]) / net["scaler_scale"]
        for layer in range(3):
            pred = pred @ net[f"W{layer}"] + net[f"b{layer}"][:, None, :]
            if layer < 2:
                pred = np.maximum(pred, 0)
    rows = []
    details = []
    for number, (ensemble, beta) in enumerate(zip(np.split(pred, 3), FROZEN_BETAS), 1):
        mean, spread = ensemble.mean(axis=0), ensemble.std(axis=0, ddof=1)
        ix, choice = np.arange(len(y)), mean.argmax(axis=1)
        gain, uncertainty = mean[ix, choice], spread[ix, choice]
        eligible = (gain > 0) & (mean[:, 0] != mean[:, 1])
        accepted = eligible & (gain - beta * uncertainty > 0)
        actual = y[ix, choice]
        harm = actual < -.001
        raw, selected = actual[eligible].sum(), actual[accepted].sum()
        coverage = accepted.sum() / eligible.sum() if eligible.any() else 0.
        expected = 0.
        random_distribution = np.array([1.0])
        for group, case in enumerate(cases):
            pool = eligible & (groups == group)
            chosen = accepted & pool
            random_harms = chosen.sum() * harm[pool].mean() if pool.any() else 0.
            expected += random_harms
            # Eş sayıda rastgele kabul: koşu içi yerine koymadan örnekleme.
            population, draws = int(pool.sum()), int(chosen.sum())
            bad = int((harm & pool).sum())
            probabilities = np.zeros(draws + 1)
            for k in range(max(0, draws - (population - bad)), min(draws, bad) + 1):
                probabilities[k] = comb(bad, k) * comb(population - bad, draws - k) / comb(population, draws)
            random_distribution = np.convolve(random_distribution, probabilities)
            details.append([number, case.fid, case.seed, int(pool.sum()), int(chosen.sum()),
                            int((harm & pool).sum()), int((harm & chosen).sum()), float(random_harms)])
        observed = int((accepted & harm).sum())
        assert np.isclose(random_distribution.sum(), 1.0)
        lower_tail = float(random_distribution[:observed + 1].sum())
        rows.append([number, beta, int(eligible.sum()), int(accepted.sum()), float(coverage),
                     float(raw), float(selected), float(selected / raw) if raw > 0 else "",
                     int((eligible & harm).sum()), observed, float(expected), lower_tail,
                     bool(raw > 0 and coverage >= .2 and selected >= .9 * raw and observed < expected - 1e-12)])
    output.mkdir(exist_ok=False)
    for name, header, values in [
        ("ozet.csv", "topluluk beta aday kabul kapsam korumasiz_yarar secici_yarar korunan_yarar korumasiz_zarar secici_zarar rastgele_beklenen_zarar rastgele_alt_kuyruk_olasiligi gecti", rows),
        ("kosu_bazinda.csv", "topluluk islev tohum aday kabul korumasiz_zarar secici_zarar rastgele_beklenen_zarar", details),
    ]:
        with (output / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(header.split())
            writer.writerows(values)
    np.savez_compressed(output / f"ornek{instance}.npz", X=x, Y=y, groups=groups,
                        case_ids=np.array([[c.fid,c.instance,c.seed] for c in cases]))
    print("Amaç değerlendirmesi:", cost)
    for row in rows:
        print(row)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--weights", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    main(args.weights, args.output)
