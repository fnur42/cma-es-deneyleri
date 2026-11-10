"""Eğitim ve iki doğrulama bölümü için eşlenmiş kısa deneme verisi üret."""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from cma_temel import (
    BUDGET, EPS, GENERATIONS, POP, PROTOCOL, State, ask_tell, generation, new_state, np, open_problem,
)

ACTIONS = tuple(PROTOCOL["actions"])
CHECKPOINTS = tuple(PROTOCOL["checkpoints"])
HORIZON = PROTOCOL["branch_horizon_generations"]
REPEATS = PROTOCOL["branch_sampling_replicates"]
PER_STATE_COST = len(ACTIONS) * REPEATS * HORIZON * POP
FEATURE_NAMES = (
    "log_sigma_ilk", "log_sigma_bes_nesil", "bir_nesil_ilerleme", "bes_nesil_ilerleme",
    "duraklama", "log_iqr_orani", "bes_nesil_iyilesme_payi", "kalan_butce",
)


@dataclass(frozen=True)
class Case:
    fid: int
    instance: int
    seed: int
    explore: bool = False


def should_act(completed_generations: int) -> bool:
    return (completed_generations >= PROTOCOL["warmup_generations"]
            and completed_generations % PROTOCOL["decision_interval_generations"] == 0)


def features(state: State) -> np.ndarray:
    """Geçmişten sekiz sayı çıkar. Bu sırada yeni amaç değerlendirmesi yapılmaz."""
    t = len(state.best)
    assert t >= 5
    best, sigma, iqr = state.best, state.sigma, state.iqr
    scale = max(iqr[-1], EPS)
    x = np.asarray([
        np.clip(np.log(sigma[t] / sigma[0]), -8, 8),
        np.clip(np.log(sigma[t] / sigma[t - 5]), -8, 8),
        np.clip((best[t - 2] - best[t - 1]) / scale, 0, 10),
        np.clip((best[max(1, t - 5) - 1] - best[t - 1]) / scale, 0, 10),
        min((t - state.last_improvement) / 25, 1),
        np.clip(np.log(scale / max(iqr[0], EPS)), -8, 8),
        np.mean(state.improved[-5:]),
        1 - t * POP / BUDGET,
    ], dtype=np.float64)
    assert x.shape == (8,) and np.isfinite(x).all()
    return x


def short_branch(state: State, problem, factor: float, random_key: list[int]):
    """Aynı duruma dön; sigma'yı bir kez çarp ve CSA'yı beş nesil çalıştır."""
    es = copy.deepcopy(state.es)
    rng = np.random.RandomState(random_key)
    es.sm.randn = rng.randn
    es.opts["randn"] = rng.randn
    es.sigma *= factor
    best = state.best[-1]
    before = problem.evaluations
    for _ in range(HORIZON):
        best = min(best, float(ask_tell(es, problem).min()))
    calls = int(problem.evaluations - before)
    assert calls == HORIZON * POP
    return best, calls


def case_data(case: Case):
    suite, problem = open_problem(case.fid, case.instance)
    state = new_state(case.seed)
    exploration_rng = np.random.RandomState(case.seed + 90000)
    xs, ys, trials, scales, before_bests, sigma_values = [], [], [], [], [], []
    carrier_calls = branch_calls = 0
    initial_calls = problem.evaluations
    try:
        for t in range(GENERATIONS):
            if t in CHECKPOINTS:
                x = features(state)
                scale = max(state.iqr[-1], EPS)
                paired = np.empty((REPEATS, len(ACTIONS)))
                for rep in range(REPEATS):
                    key = [5234, case.fid, case.instance, case.seed, t, rep]
                    for j, action in enumerate(ACTIONS):
                        paired[rep, j], calls = short_branch(state, problem, action, key)
                        branch_calls += calls
                means = paired.mean(axis=0)
                # Minimizasyonda küçük değer daha iyidir. Pozitif etiket yarar demektir.
                label = np.clip((means[1] - means[[0, 2]]) / scale, -5, 5)
                xs.append(x)
                ys.append(label)
                trials.append(paired)
                scales.append(scale)
                before_bests.append(state.best[-1])
                sigma_values.append(state.es.sigma)
            if case.explore and should_act(t):
                state.es.sigma *= float(exploration_rng.choice(ACTIONS))
            before = problem.evaluations
            generation(state, problem)
            carrier_calls += int(problem.evaluations - before)
        assert len(xs) == len(CHECKPOINTS)
        assert carrier_calls == BUDGET
        assert branch_calls == len(CHECKPOINTS) * PER_STATE_COST
        assert problem.evaluations - initial_calls == carrier_calls + branch_calls
    finally:
        problem.free()
        del suite
    return dict(case=case, X=np.asarray(xs), Y=np.asarray(ys), branches=np.asarray(trials),
                scale=np.asarray(scales), initial_best=np.asarray(before_bests),
                sigma=np.asarray(sigma_values), carrier_calls=carrier_calls, branch_calls=branch_calls)


def cases_for(split: str) -> list[Case]:
    cfg = PROTOCOL[split]
    seeds = list(range(31, 51)) if split == "test" else cfg["optimizer_seeds"]
    explore = [] if split == "test" else seeds[-2:]
    cases = [Case(fid, instance, seed, seed in explore)
             for fid in cfg["functions"] for instance in cfg["instances"] for seed in seeds]
    assert len(cases) == cfg["carrier_runs"]
    return cases


def write_rows(path: Path, rows: list[dict]):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def generate(split: str, output: Path, executor=None):
    cfg = PROTOCOL[split]
    cases = cases_for(split)
    iterator = map(case_data, cases) if executor is None else executor.map(case_data, cases)
    results = []
    for i, result in enumerate(iterator, 1):
        results.append(result)
        if i == len(cases) or i % 20 == 0:
            print(f"{split}: {i}/{len(cases)} taşıyıcı koşu hazır.", flush=True)

    X = np.concatenate([r["X"] for r in results])
    Y = np.concatenate([r["Y"] for r in results])
    branches = np.concatenate([r["branches"] for r in results])
    scales = np.concatenate([r["scale"] for r in results])
    groups = np.repeat(np.arange(len(cases)), len(CHECKPOINTS))
    case_ids = np.asarray([[c.fid, c.instance, c.seed] for c in cases], dtype=np.int32)
    assert X.shape == (cfg["states"], 8) and Y.shape == (cfg["states"], 2)
    assert np.isfinite(X).all() and np.isfinite(Y).all() and np.isfinite(branches).all()
    means = branches.mean(axis=1)
    assert np.allclose(Y, np.clip((means[:, [1]] - means[:, [0, 2]]) / scales[:, None], -5, 5))

    output.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(output / "veri.npz", X=X, Y=Y, branches=branches,
                        scales=scales, groups=groups, case_ids=case_ids,
                        generations=np.tile(CHECKPOINTS, len(cases)))
    rows, branch_rows = [], []
    for group, r in enumerate(results):
        case = r["case"]
        for i, t in enumerate(CHECKPOINTS):
            state_id = group * len(CHECKPOINTS) + i
            common = {"durum": state_id, "kosu": group, "islev": case.fid, "ornek": case.instance,
                      "tohum": case.seed, "nesil": t}
            rows.append(dict(common, tasiyici="rastgele" if case.explore else "CSA",
                             durum_olcegi=float(r["scale"][i]), sigma=float(r["sigma"][i]),
                             onceki_en_iyi=float(r["initial_best"][i]),
                             **dict(zip(FEATURE_NAMES, r["X"][i])),
                             yarar_08=float(r["Y"][i, 0]), yarar_125=float(r["Y"][i, 1])))
            for rep in range(REPEATS):
                for j, a in enumerate(ACTIONS):
                    branch_rows.append(dict(common, tekrar=rep + 1, carpan=a,
                                            son_en_iyi=float(r["branches"][i, rep, j]),
                                            degerlendirme=HORIZON * POP))
    write_rows(output / "durumlar_ve_etiketler.csv", rows)
    write_rows(output / "eslenmis_kisa_denemeler.csv", branch_rows)

    summary = {
        "bolum": split, "kosu_sayisi": len(cases), "durum_sayisi": len(X),
        "kisa_dal_sayisi": len(branch_rows),
        "tasiyici_degerlendirme": sum(r["carrier_calls"] for r in results),
        "dal_degerlendirme": sum(r["branch_calls"] for r in results),
        "girdi_boyutu": list(X.shape), "etiket_boyutu": list(Y.shape),
        "ornekler": cfg["instances"], "islevler": cfg["functions"],
        "etiket_yarar_sayisi": (Y > 0.001).sum(axis=0).tolist(),
        "etiket_zarar_sayisi": (Y < -0.001).sum(axis=0).tolist(),
    }
    summary["toplam_degerlendirme"] = summary["tasiyici_degerlendirme"] + summary["dal_degerlendirme"]
    cost_key = {"train": "training", "early_stop": "early_stopping",
                "gate_calibration": "gate_calibration", "test": "fixed_state_test"}[split]
    assert summary["toplam_degerlendirme"] == PROTOCOL["research_evaluation_costs"][cost_key]
    (output / "ozet.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def main(output: Path, workers: int):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    summaries = []
    with ProcessPoolExecutor(max_workers=workers) as executor:
        for split in ("train", "early_stop", "gate_calibration"):
            summaries.append(generate(split, output / split, executor))
    totals = {
        "bolumler": summaries,
        "toplam_durum": sum(r["durum_sayisi"] for r in summaries),
        "toplam_degerlendirme": sum(r["toplam_degerlendirme"] for r in summaries),
        "sure_saniye": time.perf_counter() - started,
        "kilitli_test_acildi": False,
    }
    assert totals["toplam_durum"] == 2800 and totals["toplam_degerlendirme"] == 1568000
    (output / "veri_ozeti.json").write_text(json.dumps(totals, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Veri tamamlandı: {totals['toplam_durum']} durum, {totals['toplam_degerlendirme']} değerlendirme.",
          flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("sonuclar/gelistirme_verisi"))
    parser.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 1))
    args = parser.parse_args()
    main(args.output, args.workers)

