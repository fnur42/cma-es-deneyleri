"""CMA-ES deneylerinde ortak ayarlar ve bir neslin nasıl çalıştığı."""
from __future__ import annotations

import json
import os
import re
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

# Küçük matrislerde çok sayıda BLAS iş parçacığı kullanmak gerekmez.
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import cma
import cocoex
import numpy as np


ROOT = Path(__file__).resolve().parent
PROTOCOL = json.loads((ROOT / "protokol_2026-10-30.json").read_text(encoding="utf-8"))
DIM = PROTOCOL["dimension"]
POP = PROTOCOL["population"]
BUDGET = PROTOCOL["main_budget"]
GENERATIONS = BUDGET // POP
FUNCTION_NAMES = {1: "Sphere", 2: "Separable Ellipsoid", 8: "Rosenbrock",
                  10: "Ellipsoid", 15: "Rastrigin", 21: "Gallagher 101 Peaks"}
TARGET = 1e-8
EPS = 1e-12


@dataclass
class State:
    es: cma.CMAEvolutionStrategy
    best: list[float] = field(default_factory=list)
    sigma: list[float] = field(default_factory=lambda: [1.0])
    iqr: list[float] = field(default_factory=list)
    improved: list[bool] = field(default_factory=list)
    last_improvement: int = 0


def new_state(seed: int) -> State:
    """İlk arama merkezi ve örnekleme akışı tohumla tekrar üretilebilir."""
    center = np.random.RandomState(seed).uniform(-4.0, 4.0, DIM)
    sample_rng = np.random.RandomState(seed + 10000)
    es = cma.CMAEvolutionStrategy(center, PROTOCOL["initial_sigma"], {
        "popsize": POP,
        "CMA_active": False,
        "CMA_mirrors": 0,
        "verbose": -9,
        "verb_log": 0,
        "seed": np.nan,
        "randn": sample_rng.randn,
    })
    assert type(es.adapt_sigma).__name__ == "CMAAdaptSigmaCSA"
    return State(es)


def ask_tell(es, problem) -> np.ndarray:
    """Sekiz aday üret, değerlendir ve CMA-ES'e geri bildir."""
    candidates = es.ask()
    values = np.asarray([problem(x) for x in candidates], dtype=np.float64)
    if values.shape != (POP,) or not np.isfinite(values).all():
        raise FloatingPointError("Amaç fonksiyonu sonlu olmayan değer üretti.")
    es.tell(candidates, values.tolist())
    sigma = float(es.sigma)
    if not np.isfinite(sigma) or sigma <= 0:
        raise FloatingPointError("Sigma pozitif ve sonlu olmalı.")
    return values


def generation(state: State, problem) -> np.ndarray:
    """Bir nesil çalıştır ve ağın kullanabileceği geçmişi kaydet."""
    values = ask_tell(state.es, problem)
    sigma = float(state.es.sigma)
    previous = state.best[-1] if state.best else float("inf")
    best = min(previous, float(values.min()))
    improved = best < previous
    state.best.append(best)
    state.sigma.append(sigma)
    quartiles = np.quantile(values, [0.25, 0.75])
    state.iqr.append(float(quartiles[1] - quartiles[0]))
    state.improved.append(improved)
    if improved:
        state.last_improvement = len(state.best)
    return values


def open_problem(fid: int, instance: int):
    suite = cocoex.Suite(
        "bbob", f"instances: {instance}", f"dimensions: {DIM} function_indices: {fid}"
    )
    problem = suite[0]
    expected = f"bbob_f{fid:03d}_i{instance:02d}_d{DIM:02d}"
    if problem.id != expected:
        raise RuntimeError(f"İstenen problem {expected}; açılan problem {problem.id}")
    return suite, problem


@contextmanager
def working_directory(path: Path):
    """COCO günlüklerini koşuya özel klasöre yazar."""
    path.mkdir(parents=True, exist_ok=False)
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def read_fopt(log_dir: Path) -> float:
    """Optimumu yalnızca değerlendirmeden sonra COCO gözlemci başlığından okur."""
    files = list(log_dir.rglob("*.dat"))
    if len(files) != 1:
        raise RuntimeError(f"Bir COCO .dat kaydı bekleniyordu: {log_dir}")
    with files[0].open(encoding="utf-8") as stream:
        header = stream.readline()
    match = re.search(r"Fopt \(([^)]+)\)", header)
    if not match:
        raise RuntimeError("COCO kaydında Fopt bilgisi bulunamadı.")
    return float(match.group(1))


def standard_run(fid: int, instance: int, seed: int, log_dir: Path):
    """Öğrenme olmadan standart CSA ile tam bütçe koşusu."""
    with working_directory(log_dir):
        suite, problem = open_problem(fid, instance)
        observer = cocoex.Observer("bbob", "result_folder: csa algorithm_name: CSA")
        problem.observe_with(observer)
        state = new_state(seed)
        raw = np.concatenate([generation(state, problem) for _ in range(GENERATIONS)])
        evaluations = int(problem.evaluations)
        problem.free()
        del observer, suite
    assert evaluations == BUDGET == len(raw)
    # Bu bilgi optimizasyon ve ağ girdilerinde kullanılmaz.
    fopt = read_fopt(log_dir)
    return state, raw, fopt


def error_and_hit(raw: np.ndarray, fopt: float):
    errors = np.maximum(np.minimum.accumulate(raw) - fopt, 0.0)
    hits = np.flatnonzero(errors <= TARGET)
    return errors, int(hits[0] + 1) if hits.size else None

