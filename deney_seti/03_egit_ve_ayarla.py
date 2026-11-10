"""Dokuz küçük ağı eğit; doğrulama verisinde beta seç ve test kararını kaydet."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import time
from pathlib import Path

from cma_temel import PROTOCOL, ROOT, cma, cocoex, np

import sklearn
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


HARM_THRESHOLD = -0.001
MODEL = PROTOCOL["model"]
GATE = PROTOCOL["gate"]


def read_split(data: Path, split: str):
    with np.load(data / split / "veri.npz", allow_pickle=False) as file:
        content = {name: file[name] for name in ("X", "Y", "groups", "case_ids")}
    cfg = PROTOCOL[split]
    assert content["X"].shape == (cfg["states"], 8)
    assert content["Y"].shape == (cfg["states"], 2)
    assert set(content["case_ids"][:, 1]) == set(cfg["instances"])
    assert set(content["case_ids"][:, 0]) == set(cfg["functions"])
    assert set(content["case_ids"][:, 2]) == set(cfg["optimizer_seeds"])
    assert np.isfinite(content["X"]).all() and np.isfinite(content["Y"]).all()
    return content


def write_csv(path: Path, rows: list[dict]):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def forward(x: np.ndarray, coefs, intercepts) -> np.ndarray:
    """İki ReLU katmanı ve iki doğrusal çıktı."""
    for w, b in zip(coefs[:-1], intercepts[:-1]):
        x = np.maximum(x @ w + b, 0)
    return x @ coefs[-1] + intercepts[-1]


def fit_one(train_x, train_y, valid_x, valid_y, groups, seed, ensemble):
    # Tekil satırlar yerine taşıyıcı koşuları örnekle. Bir koşunun 20 durumu birlikte kalır.
    unique = np.unique(groups)
    sampled = np.random.RandomState(seed).choice(unique, len(unique), replace=True)
    row_ids = np.concatenate([np.flatnonzero(groups == group) for group in sampled])
    train_x, train_y = train_x[row_ids], train_y[row_ids]
    net = MLPRegressor(
        hidden_layer_sizes=tuple(MODEL["layers"][1:-1]), activation="relu", solver="adam",
        learning_rate_init=MODEL["learning_rate"], batch_size=MODEL["batch_size"],
        alpha=MODEL["l2"], max_iter=1, early_stopping=False,
        random_state=np.random.RandomState(seed),
    )

    best_epoch = 0
    best_error = float("inf")
    best_coefs, best_intercepts, best_pred = None, None, None
    history = []
    for epoch in range(1, MODEL["max_epochs"] + 1):
        net.partial_fit(train_x, train_y)
        if epoch % MODEL["validation_interval_epochs"] != 0:
            continue
        pred = net.predict(valid_x)
        error = float(np.mean((pred - valid_y) ** 2))
        if not np.isfinite(error):
            raise FloatingPointError("Doğrulama hatası sonlu değil.")
        better = error < best_error
        if better:
            best_epoch, best_error = epoch, error
            best_coefs = [w.copy() for w in net.coefs_]
            best_intercepts = [b.copy() for b in net.intercepts_]
            best_pred = pred.copy()
        history.append({"topluluk": ensemble, "ag_tohumu": seed, "donem": epoch,
                        "ornek_6_ortalama_kare_hata": error, "yeni_en_iyi": better})
        if epoch - best_epoch >= MODEL["early_stop_patience_epochs"]:
            break

    params = sum(a.size for a in best_coefs + best_intercepts)
    assert params == 1410
    assert np.allclose(forward(valid_x, best_coefs, best_intercepts), best_pred)
    detail = {"topluluk": ensemble, "ag_tohumu": seed, "en_iyi_donem": best_epoch,
              "son_donem": epoch, "ornek_6_ortalama_kare_hata": best_error,
              "parametre_sayisi": int(params), "yeniden_orneklenen_kosu": len(sampled),
              "farkli_kosu": int(len(np.unique(sampled)))}
    return (best_coefs, best_intercepts), detail, history


def proposal_stats(preds):
    mean = preds.mean(axis=0)
    spread = preds.std(axis=0, ddof=1)
    choice = np.argmax(mean, axis=1)
    rows = np.arange(len(choice))
    gain = mean[rows, choice]
    uncertainty = spread[rows, choice]
    eligible = (gain > 0) & (mean[:, 0] != mean[:, 1])
    return choice, gain, uncertainty, eligible


def matched_random_expected_harms(eligible, accepted, harmful, groups):
    """Koşu içinde tam K rastgele kabulün beklenen zarar sayısı."""
    proposals = np.bincount(groups, weights=eligible)
    selected = np.bincount(groups, weights=accepted)
    harmful_proposals = np.bincount(groups, weights=eligible & harmful)
    rates = np.divide(harmful_proposals, proposals, out=np.zeros_like(proposals), where=proposals > 0)
    return float(np.sum(selected * rates))


def calibrate(preds, y, groups, ensemble):
    choice, gain, uncertainty, eligible = proposal_stats(preds)
    actual_gain = y[np.arange(len(choice)), choice]
    harm = actual_gain < HARM_THRESHOLD
    proposed = int(eligible.sum())
    raw_gain = float(actual_gain[eligible].sum())
    rows = []
    for beta in GATE["beta_grid"]:
        accept = eligible & (gain - beta * uncertainty > 0)
        count = int(accept.sum())
        coverage = count / proposed if proposed else 0.0
        measured_gain = float(actual_gain[accept].sum())
        harmful_count = int(np.sum(accept & harm))
        expected_random = matched_random_expected_harms(eligible, accept, harm, groups)
        retained = measured_gain / raw_gain if raw_gain > 0 else None
        feasible = bool(beta > 0 and raw_gain > 0 and coverage >= GATE["minimum_eligible_coverage"]
                        and measured_gain >= GATE["retained_total_gain_fraction"] * raw_gain)
        rows.append({
            "topluluk": ensemble, "beta": beta, "toplam_durum": len(y),
            "aday_sayisi": proposed, "kabul_sayisi": count, "aday_kabul_orani": coverage,
            "net_toplam_yarar": measured_gain, "korunan_yarar_orani": retained,
            "zarar_sayisi": harmful_count, "tum_durumlarda_zarar_orani": harmful_count / len(y),
            "kabul_edilenlerde_zarar_payi": harmful_count / count if count else None,
            "esit_sayida_rastgele_kabul_beklenen_zarar": expected_random,
            "yarar_ve_kapsam_kosulu": feasible, "secilen": False,
        })
    feasible_rows = [row for row in rows if row["yarar_ve_kapsam_kosulu"]]
    result = {"topluluk": ensemble, "aday_sayisi": proposed, "korumasiz_net_yarar": raw_gain,
              "beta": None, "rastgele_kabul_olasiligi": None,
              "dogrulama_gecti": False, "gerekce": ""}
    if raw_gain <= 0:
        result["gerekce"] = "Korumasız önerilerin doğrulamadaki net toplam yararı pozitif değil."
    elif not feasible_rows:
        result["gerekce"] = "Pozitif beta adaylarından hiçbiri yararı ve kabul oranını birlikte korumadı."
    else:
        chosen = min(feasible_rows, key=lambda row: (row["kabul_edilenlerde_zarar_payi"],
                                                     -row["net_toplam_yarar"], row["beta"]))
        chosen["secilen"] = True
        less_harm = chosen["zarar_sayisi"] < chosen["esit_sayida_rastgele_kabul_beklenen_zarar"] - 1e-12
        result.update(beta=chosen["beta"], rastgele_kabul_olasiligi=chosen["aday_kabul_orani"],
                      dogrulama_gecti=bool(less_harm), secilen_satir=chosen,
                      gerekce=("Yarar, kapsam ve eşit sayıda rastgele kabulden daha az zarar koşulları sağlandı."
                               if less_harm else
                               "Seçici kural eşit sayıda rastgele kabulden daha az zarar göstermedi."))
    return result, rows


def main(data: Path, output: Path):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    train, stop, gate = [read_split(data, s) for s in ("train", "early_stop", "gate_calibration")]
    assert set(train["case_ids"][:, 1]).isdisjoint(set(stop["case_ids"][:, 1]))
    assert set(train["case_ids"][:, 1]).isdisjoint(set(gate["case_ids"][:, 1]))
    assert set(stop["case_ids"][:, 1]).isdisjoint(set(gate["case_ids"][:, 1]))
    scaler = StandardScaler().fit(train["X"])
    train_x, stop_x, gate_x = [scaler.transform(part["X"]) for part in (train, stop, gate)]
    all_weights, histories, details, gate_results, gate_rows = [], [], [], [], []
    for ensemble, seeds in enumerate(MODEL["seeds"], 1):
        preds = []
        for seed in seeds:
            weights, detail, trace = fit_one(
                train_x, train["Y"], stop_x, stop["Y"], train["groups"], seed, ensemble
            )
            all_weights.append(weights)
            details.append(detail)
            histories.extend(trace)
            preds.append(forward(gate_x, *weights))
            print(f"Ağ {seed}: seçilen dönem {detail['en_iyi_donem']}, "
                  f"örnek 6 hata {detail['ornek_6_ortalama_kare_hata']:.5g}", flush=True)
        decision, grid = calibrate(np.stack(preds), gate["Y"], gate["groups"], ensemble)
        gate_results.append(decision)
        gate_rows.extend(grid)
        print(f"Topluluk {ensemble}: {decision['gerekce']}", flush=True)

    weights_file = dict(scaler_mean=scaler.mean_, scaler_scale=scaler.scale_,
                        seeds=np.asarray(MODEL["seeds"]))
    for layer in range(3):
        weights_file[f"W{layer}"] = np.stack([w[0][layer] for w in all_weights])
        weights_file[f"b{layer}"] = np.stack([w[1][layer] for w in all_weights])
    np.savez_compressed(output / "agirliklar.npz", **weights_file)
    write_csv(output / "egitim_izleme.csv", histories)
    write_csv(output / "ag_ozetleri.csv", details)
    write_csv(output / "beta_karsilastirma.csv", gate_rows)
    result = {
        "egitim_tamamlandi": True, "ag_sayisi": len(all_weights),
        "ag_basina_parametre": 1410, "topluluk_basina_parametre": 4230,
        "aglar": details, "dogrulama_kararlari": gate_results,
        "test_izni": all(r["dogrulama_gecti"] for r in gate_results),
        "kilitli_test_acildi": False,
        "surumler": {"python": platform.python_version(), "numpy": np.__version__,
                     "scikit_learn": sklearn.__version__, "cma": cma.__version__,
                     "coco_experiment": cocoex.__version__},
        "uygulama_kararlari_sha256": hashlib.sha256((ROOT / "uygulama_kararlari.md").read_bytes()).hexdigest(),
        "sure_saniye": time.perf_counter() - started,
        "ek_amac_degerlendirme": 0,
    }
    (output / "model_ve_dogrulama_ozeti.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("Kilitli test kararı:", "GEÇ" if result["test_izni"] else "DUR", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("sonuclar/gelistirme_verisi"))
    parser.add_argument("--output", type=Path, default=Path("sonuclar/model"))
    args = parser.parse_args()
    main(args.data, args.output)

