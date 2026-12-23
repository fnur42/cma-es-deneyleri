"""Daha önce ayrılmış 8–10 numaralı örnekleri kullanmadan tam koşu pilotu."""
import argparse
import csv
import importlib
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01_sabit_durum"))
from sabit_durum import FROZEN_BETAS
from cma_temel import BUDGET, GENERATIONS, generation, new_state, np
from cma_temel import cocoex, error_and_hit, open_problem, read_fopt, working_directory

generator = importlib.import_module("02_veri_uret")
CALIBRATION = (0.6948051948051948, 0.8830188679245283, 0.9971590909090909)
POLICIES = ("CSA", "korumasiz", "secici", "rastgele")


def predict(features, network, ensemble):
    layers = slice(3 * ensemble, 3 * ensemble + 3)
    values = (features - network["scaler_mean"]) / network["scaler_scale"]
    for index in range(3):
        values = np.einsum("ni,nij->nj", np.broadcast_to(values, (3, values.shape[-1])),
                           network[f"W{index}"][layers]) + network[f"b{index}"][layers]
        if index < 2:
            values = np.maximum(values, 0)
    return values.mean(axis=0), values.std(axis=0, ddof=1)


def run(fid, instance, seed, policy, ensemble, network, directory, interval):
    state = new_state(seed)
    rng = np.random.RandomState([742, instance, fid, seed, ensemble])
    eligible = accepted = opportunities = 0
    values = []
    # Örnek 7'deki sabit betanın kabul oranı, adaylar arasındaki olasılıktır.
    probability = CALIBRATION[ensemble]
    with working_directory(directory):
        suite, problem = open_problem(fid, instance)
        observer = cocoex.Observer("bbob", "result_folder: run algorithm_name: pilot")
        problem.observe_with(observer)
        for t in range(GENERATIONS):
            if (t >= 5 and (t - 5) % interval == 0 and policy != "CSA"):
                opportunities += 1
                mean, uncertainty = predict(generator.features(state), network, ensemble)
                index = int(mean.argmax())
                gain = mean[index]
                if gain > 0 and mean[0] != mean[1]:
                    eligible += 1
                    apply = (policy == "korumasiz"
                             or (policy == "secici" and gain > FROZEN_BETAS[ensemble] * uncertainty[index])
                             or (policy == "rastgele" and rng.rand() < probability))
                    if apply:
                        state.es.sigma *= (0.8, 1.25)[index]
                        accepted += 1
            values.extend(generation(state, problem))
        calls = int(problem.evaluations)
        problem.free()
        del observer, suite
    assert calls == BUDGET == len(values)
    errors, hit = error_and_hit(np.asarray(values), read_fopt(directory))
    loss = math.log10(float(np.clip(errors[-1], 1e-8, 1e12)))
    return [fid, instance, seed, ensemble + 1, policy, calls, opportunities,
            eligible, accepted, float(errors[-1]), hit, loss]


def paired_runs(task):
    fid, instance, seed, weights, interval = task
    with np.load(weights, allow_pickle=False) as archive:
        network = dict(archive)
    rows = []
    with TemporaryDirectory() as temporary:
        directory = Path(temporary)
        baseline = run(fid, instance, seed, "CSA", 0, network, directory / "CSA", interval)
        for ensemble in range(3):
            csa = baseline.copy()
            csa[3] = ensemble + 1
            for row in [csa] + [run(fid, instance, seed, policy, ensemble, network,
                                    directory / f"{policy}_{ensemble}", interval)
                               for policy in POLICIES[1:]]:
                difference = row[-1] - csa[-1]
                rows.append(row + [difference, difference > math.log10(2)])
    return rows


def main(weights, output, interval=5):
    tasks = [(fid, instance, seed, weights, interval) for instance in (11, 12)
             for fid in (1, 2, 8, 15) for seed in range(21, 26)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = [row for group in pool.map(paired_runs, tasks) for row in group]
    assert len(tasks) == 40 and len(rows) == 480
    output.mkdir(parents=True, exist_ok=False)
    header = ("islev ornek tohum topluluk yontem degerlendirme firsat aday kabul "
              "son_hata hedefe_ilk_ulasim log_kayip csa_farki csa_zarar").split()
    with (output / "kosular.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)
    with (output / "ozet.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow("ornek yontem eslesmis_kayit hedefe_ulasan csa_zarar medyan_csa_farki kabul aday firsat".split())
        for instance in (11, 12):
            for policy in POLICIES:
                part = [row for row in rows if row[1] == instance and row[4] == policy]
                writer.writerow([instance, policy, len(part), sum(row[10] is not None for row in part),
                                 sum(row[13] for row in part), np.median([row[12] for row in part]),
                                 *[sum(row[i] for row in part) for i in (8, 7, 6)]])
    print("Bağımsız yürütülen koşu:", len(tasks) * 10)
    print("Amaç değerlendirmesi:", len(tasks) * 10 * BUDGET)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(args.weights, args.output)
