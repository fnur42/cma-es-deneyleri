"""Eş aday ve eş müdahale kotasında üç öneri seçme kuralı."""
import argparse
import csv
import importlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for parent in Path(__file__).resolve().parents:
    for folder in (parent / "deney_seti", parent):
        if (folder / "02_veri_uret.py").is_file():
            sys.path.insert(0, str(folder))
            break
    else:
        continue
    break

generator = importlib.import_module("02_veri_uret")
np = generator.np
FUNCTIONS = (1, 2, 8, 15)
INSTANCES = tuple(range(14, 19))
SEEDS = tuple(range(31, 36))
BETAS = (0.34218743929228185, 0.13399061323257092, 0.0058181650994100186)


def evaluate(run, network):
    features, actual = run["X"], run["Y"]
    predictions = (features - network["scaler_mean"]) / network["scaler_scale"]
    for layer in range(3):
        predictions = predictions @ network[f"W{layer}"] + network[f"b{layer}"][:, None, :]
        if layer < 2:
            predictions = np.maximum(predictions, 0)
    for group, (models, beta) in enumerate(zip(np.split(predictions, 3), BETAS), 1):
        mean, spread = models.mean(axis=0), models.std(axis=0, ddof=1)
        choice = mean.argmax(axis=1)
        indexes = np.arange(len(mean))
        best = mean[indexes, choice]
        candidates = np.flatnonzero((best > 0) & (mean[:, 0] != mean[:, 1]))
        quota = len(candidates) // 2
        uncertainty_score = best - beta * spread[indexes, choice]
        reward = actual[indexes, choice]
        harm = reward < -.001
        by_mean = candidates[np.argsort(-best[candidates], kind="stable")[:quota]]
        by_uncertainty = candidates[np.argsort(-uncertainty_score[candidates], kind="stable")[:quota]]
        assert len(by_mean) == len(by_uncertainty) == quota
        random_weight = quota / len(candidates) if len(candidates) else 0.
        yield [group, len(candidates), quota, harm[candidates].sum() * random_weight,
               int(harm[by_mean].sum()), int(harm[by_uncertainty].sum()),
               reward[candidates].sum() * random_weight, reward[by_mean].sum(),
               reward[by_uncertainty].sum()]


def report(rows, output):
    units = np.zeros((len(INSTANCES), len(SEEDS), 7))
    for fid, instance, seed, group, count, quota, *totals in rows:
        units[INSTANCES.index(instance), SEEDS.index(seed)] += [quota, *totals]
    totals = units.sum(axis=(0, 1))
    assert totals[0] > 0
    rng = np.random.default_rng(20261224)
    instance_draws = rng.integers(len(INSTANCES), size=(10000, len(INSTANCES), 1))
    seed_draws = rng.integers(len(SEEDS), size=(10000, len(INSTANCES), len(SEEDS)))
    samples = units[instance_draws, seed_draws].sum(axis=(1, 2))
    assert (samples[:, 0] > 0).all()
    with (output / "ozet.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["yontem", "mudahale", "zarar", "zarar_orani", "ortalama_yarar"])
        for i, method in enumerate(("rastgele", "yalniz_yarar", "yarar_ve_belirsizlik"), 1):
            writer.writerow([method, int(totals[0]), totals[i], totals[i]/totals[0],
                             totals[i+3]/totals[0]])
    with (output / "farklar.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["karsilastirma", "zarar_orani_farki", "alt_975", "ust_975", "yarar_farki"])
        for target, name in ((2, "yalniz_yarar"), (1, "rastgele")):
            effect = (samples[:, 3] - samples[:, target]) / samples[:, 0]
            bounds = np.quantile(effect, [0.0125, 0.9875])
            writer.writerow([name, (totals[3]-totals[target])/totals[0], *bounds,
                             (totals[6]-totals[target+3])/totals[0]])


def main(weights, output):
    cases = [generator.Case(fid, instance, seed, seed >= 34)
             for fid in FUNCTIONS for instance in INSTANCES for seed in SEEDS]
    with np.load(weights, allow_pickle=False) as archive:
        network = dict(archive)
    rows = []
    carrier = branches = 0
    with ProcessPoolExecutor(max_workers=4) as pool:
        for case, run in zip(cases, pool.map(generator.case_data, cases), strict=True):
            rows.extend([case.fid, case.instance, case.seed, *row] for row in evaluate(run, network))
            carrier += run["carrier_calls"]
            branches += run["branch_calls"]
    assert len(rows) == 300 and carrier == 400000 and branches == 720000
    output.mkdir(parents=True, exist_ok=False)
    with (output / "kosu_bazinda.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow("islev ornek tohum grup aday kota rastgele_zarar yarar_zarar belirsizlik_zarar rastgele_net yalniz_yarar_net belirsizlik_net".split())
        writer.writerows(rows)
    report(rows, output)
    print(f"{carrier + branches} değerlendirme, {len(rows)} eşlenmiş koşu-grup kaydı.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    main(args.weights, args.output)
